[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ApkPath,

    [Parameter(Mandatory = $false)]
    [string]$OutputDirectory = "$env:LOCALAPPDATA\YAGODKA\private\vk-62837-intake",

    [Parameter(Mandatory = $false)]
    [switch]$KeepDecoded
)

$ErrorActionPreference = "Stop"
$ApktoolVersion = "3.0.3"
$ApktoolSha256 = "dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423"
$ApktoolUrl = "https://github.com/iBotPeaches/Apktool/releases/download/v$ApktoolVersion/apktool_$ApktoolVersion.jar"

$RepoRoot = (Get-Location).Path
$Apk = (Resolve-Path -LiteralPath $ApkPath).Path
$Out = [System.IO.Path]::GetFullPath($OutputDirectory)
$ToolRoot = Join-Path $env:LOCALAPPDATA "YAGODKA\tools"
$ApktoolJar = Join-Path $ToolRoot "apktool-$ApktoolVersion.jar"
$Verifier = Join-Path $RepoRoot ".github\scripts\verify-vk-host-apk.py"
$Auditor = Join-Path $RepoRoot ".github\scripts\audit-vk-smali-seams.py"

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python 3 is required and must be available as 'python'."
}
if (-not (Get-Command java -ErrorAction SilentlyContinue)) {
    throw "Java 11+ is required and must be available as 'java'."
}
if (-not (Test-Path -LiteralPath $Verifier)) { throw "Missing verifier: $Verifier" }
if (-not (Test-Path -LiteralPath $Auditor)) { throw "Missing structural auditor: $Auditor" }

New-Item -ItemType Directory -Force -Path $Out, $ToolRoot | Out-Null

function Get-VerifiedDownload {
    param([string]$Url, [string]$Path, [string]$ExpectedSha256)
    if (-not (Test-Path -LiteralPath $Path)) {
        Invoke-WebRequest -Uri $Url -OutFile $Path
    }
    $Actual = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($Actual -ne $ExpectedSha256.ToLowerInvariant()) {
        Remove-Item -LiteralPath $Path -Force
        throw "Tool SHA-256 mismatch. Expected $ExpectedSha256, got $Actual"
    }
}

$IntakeReport = Join-Path $Out "vk-62837-intake.json"
$SeamReport = Join-Path $Out "vk-62837-smali-seams.md"
$Decoded = Join-Path $Out "decoded-private"

Write-Host "[1/4] Verify private APK identity, ZIP, DEX and signer..."
& python $Verifier --apk $Apk --report $IntakeReport
if ($LASTEXITCODE -ne 0) { throw "APK intake verification failed ($LASTEXITCODE)." }

Write-Host "[2/4] Download and pin Apktool $ApktoolVersion..."
Get-VerifiedDownload -Url $ApktoolUrl -Path $ApktoolJar -ExpectedSha256 $ApktoolSha256

Write-Host "[3/4] Decode the verified APK privately..."
if (Test-Path -LiteralPath $Decoded) {
    Remove-Item -LiteralPath $Decoded -Recurse -Force
}
& java -jar $ApktoolJar d -f $Apk -o $Decoded
if ($LASTEXITCODE -ne 0) { throw "Apktool decode failed ($LASTEXITCODE)." }

Write-Host "[4/4] Audit only the approved menu/navigation seam signatures..."
& python $Auditor --root $Decoded --output $SeamReport
if ($LASTEXITCODE -ne 0) { throw "Smali seam audit failed ($LASTEXITCODE)." }

if (-not $KeepDecoded) {
    Remove-Item -LiteralPath $Decoded -Recurse -Force
}

Write-Host ""
Write-Host "Private intake completed."
Write-Host "Intake report: $IntakeReport"
Write-Host "Structural-only seam report: $SeamReport"
if ($KeepDecoded) {
    Write-Host "Private decoded tree retained at: $Decoded"
} else {
    Write-Host "Decoded APK tree removed after audit. Re-run with -KeepDecoded for local patch work."
}
Write-Host "Do not commit the APK, decoded tree, intake output, or Smali source."
