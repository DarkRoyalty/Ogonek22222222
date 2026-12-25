[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [string]$ApkPath = ".\local-input\com.vkontakte.android_62837_rs.apk",

    [Parameter(Mandatory = $false)]
    [string]$OutputDirectory = ".\vk-host-analysis"
)

$ErrorActionPreference = "Stop"
$JadxVersion = "1.5.7"
$JadxSha256 = "1755e4242ade71a077438723689f404079592ec7764a3a0572f98fef94ebcbf3"
$JadxUrl = "https://github.com/skylot/jadx/releases/download/v$JadxVersion/jadx-$JadxVersion.zip"

$ApktoolVersion = "3.0.3"
$ApktoolSha256 = "dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423"
$ApktoolUrl = "https://github.com/iBotPeaches/Apktool/releases/download/v$ApktoolVersion/apktool_$ApktoolVersion.jar"

$Root = (Get-Location).Path
$Apk = (Resolve-Path -LiteralPath $ApkPath).Path
$Out = Join-Path $Root $OutputDirectory
$Tools = Join-Path $Root ".tools\vk-apk-inspection"
$JadxZip = Join-Path $Tools "jadx-$JadxVersion.zip"
$JadxHome = Join-Path $Tools "jadx-$JadxVersion"
$ApktoolJar = Join-Path $Tools "apktool-$ApktoolVersion.jar"

if (-not (Get-Command java -ErrorAction SilentlyContinue)) {
    throw "Java 11+ x64 is required. Install a supported JDK and add java.exe to PATH."
}
$JavaVersion = (& java -version 2>&1 | Select-Object -First 1).ToString()
if ($JavaVersion -notmatch '"(?<major>\d+)') {
    throw "Unable to determine Java version: $JavaVersion"
}
if ([int]$Matches.major -lt 11) {
    throw "Java 11 or newer is required. Detected: $JavaVersion"
}

New-Item -ItemType Directory -Force -Path $Tools, $Out | Out-Null

function Get-VerifiedDownload {
    param(
        [string]$Url,
        [string]$Path,
        [string]$ExpectedSha256
    )

    if (-not (Test-Path -LiteralPath $Path)) {
        Write-Host "Downloading $Url"
        Invoke-WebRequest -Uri $Url -OutFile $Path
    }

    $Actual = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($Actual -ne $ExpectedSha256.ToLowerInvariant()) {
        Remove-Item -LiteralPath $Path -Force
        throw "SHA-256 mismatch for $Path. Expected $ExpectedSha256, got $Actual"
    }
}

Get-VerifiedDownload -Url $JadxUrl -Path $JadxZip -ExpectedSha256 $JadxSha256
Get-VerifiedDownload -Url $ApktoolUrl -Path $ApktoolJar -ExpectedSha256 $ApktoolSha256

$JadxBat = Join-Path $JadxHome "bin\jadx.bat"
if (-not (Test-Path -LiteralPath $JadxBat)) {
    if (Test-Path -LiteralPath $JadxHome) {
        Remove-Item -LiteralPath $JadxHome -Recurse -Force
    }
    Expand-Archive -LiteralPath $JadxZip -DestinationPath $JadxHome -Force
}
if (-not (Test-Path -LiteralPath $JadxBat)) {
    throw "jadx.bat was not found in the verified JADX archive."
}

$Decoded = Join-Path $Out "apktool"
$MenuSources = Join-Path $Out "jadx-menulist"
$MainSources = Join-Path $Out "jadx-mainactivity"
$Report = Join-Path $Out "host-entrypoint-evidence.txt"
$EvidenceZip = Join-Path $Out "host-entrypoint-evidence.zip"

Write-Host "Decoding manifest/resources with Apktool..."
& java -jar $ApktoolJar d -f $Apk -o $Decoded
if ($LASTEXITCODE -ne 0) { throw "Apktool failed with exit code $LASTEXITCODE" }

Write-Host "Decompiling only the two audited host classes with JADX..."
& $JadxBat -d $MenuSources --single-class "com.vkontakte.android.ui.widget.MenuListView" --show-bad-code $Apk
if ($LASTEXITCODE -ne 0) { throw "JADX MenuListView decompilation failed with exit code $LASTEXITCODE" }
& $JadxBat -d $MainSources --single-class "com.vkontakte.android.MainActivity" --show-bad-code $Apk
if ($LASTEXITCODE -ne 0) { throw "JADX MainActivity decompilation failed with exit code $LASTEXITCODE" }

$Lines = [System.Collections.Generic.List[string]]::new()
$Lines.Add("VK host entry-point evidence")
$Lines.Add("APK: $Apk")
$Lines.Add("JADX: $JadxVersion (SHA-256 verified)")
$Lines.Add("Apktool: $ApktoolVersion (SHA-256 verified)")
$Lines.Add("")
$Lines.Add("=== MenuListView source matches ===")

$MenuSourceRoot = Join-Path $MenuSources "sources"
$MainSourceRoot = Join-Path $MainSources "sources"
$MenuMatches = Get-ChildItem -LiteralPath $MenuSourceRoot -Recurse -File -Filter "*MenuListView*.java" -ErrorAction SilentlyContinue
$MainMatches = Get-ChildItem -LiteralPath $MainSourceRoot -Recurse -File -Filter "MainActivity.java" -ErrorAction SilentlyContinue
foreach ($File in $MenuMatches) {
    $Lines.Add("")
    $Lines.Add("--- $($File.FullName) ---")
    $Lines.Add((Get-Content -LiteralPath $File.FullName -Raw))
}

$Lines.Add("")
$Lines.Add("=== References to MenuListView / getMenuInflater ===")
$SmaliRoots = Get-ChildItem -LiteralPath $Decoded -Directory -Filter "smali*" -ErrorAction SilentlyContinue
$ReferenceMatches = foreach ($SmaliRoot in $SmaliRoots) {
    Get-ChildItem -LiteralPath $SmaliRoot.FullName -Recurse -File -Filter "*.smali" |
        Select-String -Pattern "Lcom/vkontakte/android/ui/widget/MenuListView;|MenuListView|getMenuInflater|onNavigationItemSelected|onOptionsItemSelected" |
        Select-Object -First 500
}
foreach ($Match in ($ReferenceMatches | Select-Object -First 500)) {
    $Lines.Add("$($Match.Path):$($Match.LineNumber): $($Match.Line.Trim())")
}

$Lines.Add("")
$Lines.Add("=== Decoded menu resources ===")
$MenuRoot = Join-Path $Decoded "res\menu"
if (Test-Path -LiteralPath $MenuRoot) {
    Get-ChildItem -LiteralPath $MenuRoot -File -Recurse | ForEach-Object {
        $Lines.Add("--- $($_.FullName) ---")
        $Lines.Add((Get-Content -LiteralPath $_.FullName -Raw))
    }
} else {
    $Lines.Add("No res/menu directory was emitted by Apktool.")
}

$Lines.Add("")
$Lines.Add("=== Manifest activity/application declarations ===")
$ManifestPath = Join-Path $Decoded "AndroidManifest.xml"
if (Test-Path -LiteralPath $ManifestPath) {
    $Lines.Add((Get-Content -LiteralPath $ManifestPath -Raw))
}

$Lines | Set-Content -LiteralPath $Report -Encoding UTF8

$Evidence = Join-Path $Out "evidence"
New-Item -ItemType Directory -Force -Path $Evidence | Out-Null
Copy-Item -LiteralPath $Report -Destination $Evidence
if (Test-Path -LiteralPath $MenuRoot) {
    Copy-Item -LiteralPath $MenuRoot -Destination (Join-Path $Evidence "res-menu") -Recurse -Force
}
foreach ($MainActivity in $MainMatches) {
    Copy-Item -LiteralPath $MainActivity.FullName -Destination $Evidence
}
foreach ($File in $MenuMatches) {
    Copy-Item -LiteralPath $File.FullName -Destination $Evidence
}
if (Test-Path -LiteralPath $ManifestPath) {
    Copy-Item -LiteralPath $ManifestPath -Destination $Evidence
}
if (Test-Path -LiteralPath $EvidenceZip) {
    Remove-Item -LiteralPath $EvidenceZip -Force
}
Compress-Archive -Path (Join-Path $Evidence "*") -DestinationPath $EvidenceZip -Force

Write-Host ""
Write-Host "Inspection completed."
Write-Host "Full decoded project: $Out"
Write-Host "Evidence report: $Report"
Write-Host "Compact evidence archive: $EvidenceZip"
Write-Host "Only share host-entrypoint-evidence.zip; do not share the full decoded APK project."
