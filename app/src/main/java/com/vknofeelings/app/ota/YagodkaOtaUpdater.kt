package com.vknofeelings.app.ota

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.util.Base64
import androidx.appcompat.app.AlertDialog
import androidx.core.content.FileProvider
import com.vknofeelings.app.BuildConfig
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlinx.serialization.json.longOrNull
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.bouncycastle.crypto.params.Ed25519PublicKeyParameters
import org.bouncycastle.crypto.signers.Ed25519Signer
import java.io.File
import java.security.MessageDigest
import java.util.UUID
import java.util.concurrent.TimeUnit

/**
 * OTA delivery is deliberately opt-in at build time:
 * set YAGODKA_OTA_BASE_URL and YAGODKA_OTA_MANIFEST_PUBLIC_KEY_B64 in Gradle properties.
 * The app never installs silently; Android's package installer always owns confirmation.
 */
object YagodkaOtaUpdater {
    private const val PREFS = "yagodka_ota_state"
    private const val KEY_INSTALL_ID = "installation_id"
    private const val KEY_PENDING_VERSION = "pending_version_code"
    private const val KEY_PENDING_ARTIFACT = "pending_artifact_id"
    private const val KEY_PENDING_CHANNEL = "pending_channel_id"
    private const val KEY_LAST_CHECK = "last_manifest_check"
    private const val KEY_ID = "primary"
    private const val MAX_APK_BYTES = 300L * 1024L * 1024L

    private val json = Json { ignoreUnknownKeys = true }
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val client = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(90, TimeUnit.SECONDS)
        .callTimeout(3, TimeUnit.MINUTES)
        .build()

    fun onAppStarted(activity: Activity) {
        if (BuildConfig.YAGODKA_OTA_BASE_URL.isBlank() ||
            BuildConfig.YAGODKA_OTA_MANIFEST_PUBLIC_KEY_B64.isBlank()
        ) return

        reportPendingInstall(activity.applicationContext)
        val prefs = activity.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val now = System.currentTimeMillis()
        if (now - prefs.getLong(KEY_LAST_CHECK, 0L) < TimeUnit.HOURS.toMillis(12)) return
        prefs.edit().putLong(KEY_LAST_CHECK, now).apply()
        checkForUpdate(activity)
    }

    private fun checkForUpdate(activity: Activity) {
        scope.launch {
            val candidate = withContext(Dispatchers.IO) {
                runCatching { fetchEligibleManifest(activity.applicationContext) }.getOrNull()
            } ?: return@launch
            if (activity.isFinishing || activity.isDestroyed) return@launch
            AlertDialog.Builder(activity)
                .setTitle("YAGODKA NEXT · обновление")
                .setMessage("Доступна версия ${candidate.versionName} (build ${candidate.versionCode}). Скачать проверенный APK и открыть системный установщик Android?")
                .setNegativeButton("Позже", null)
                .setPositiveButton("Обновить") { _, _ ->
                    scope.launch {
                        val apk = withContext(Dispatchers.IO) {
                            runCatching { downloadAndVerify(activity.applicationContext, candidate) }
                                .onFailure { report(activity.applicationContext, candidate.artifactId, candidate.channelId, "failed", "download_or_verify") }
                                .getOrNull()
                        } ?: return@launch
                        launchSystemInstaller(activity, apk, candidate)
                    }
                }
                .show()
        }
    }

    private data class Candidate(
        val artifactId: String,
        val versionName: String,
        val versionCode: Long,
        val packageId: String,
        val variant: String,
        val sizeBytes: Long,
        val sha256: String,
        val signerSha256: String,
        val downloadPath: String,
        val channelId: String
    )

    private fun fetchEligibleManifest(context: Context): Candidate? {
        val base = BuildConfig.YAGODKA_OTA_BASE_URL.trimEnd('/')
        require(base.startsWith("https://", ignoreCase = true)) { "OTA requires HTTPS" }
        val manifestUrl = "$base/api/v1/manifest/${BuildConfig.YAGODKA_OTA_CHANNEL}"
        val request = Request.Builder().url(manifestUrl).get().build()
        val envelopeText = client.newCall(request).execute().use { response ->
            check(response.isSuccessful) { "Manifest request failed: ${response.code}" }
            response.body?.string() ?: error("Empty manifest")
        }
        val envelope = json.parseToJsonElement(envelopeText).jsonObject
        require(envelope["key_id"]?.jsonPrimitive?.content == KEY_ID) { "Unknown manifest signing key" }
        val signedBytes = Base64.decode(envelope["signed_payload_b64"]!!.jsonPrimitive.content, Base64.DEFAULT)
        val signature = Base64.decode(envelope["signature"]!!.jsonPrimitive.content, Base64.DEFAULT)
        verifyEd25519(signedBytes, signature, BuildConfig.YAGODKA_OTA_MANIFEST_PUBLIC_KEY_B64)
        val payload = json.parseToJsonElement(signedBytes.toString(Charsets.UTF_8)).jsonObject
        require(payload.string("channel_id") == BuildConfig.YAGODKA_OTA_CHANNEL)
        require(payload.string("package_id") == BuildConfig.APPLICATION_ID)
        require(payload.string("variant") == BuildConfig.YAGODKA_OTA_VARIANT)
        val versionCode = payload.long("version_code")
        require(versionCode > BuildConfig.VERSION_CODE.toLong()) { "No newer build" }
        val rollout = payload["rollout"]?.jsonObject ?: error("Missing rollout policy")
        val status = rollout.string("status")
        val stage = rollout.string("stage")
        val percent = rollout.long("percent").toInt().coerceIn(0, 100)
        if (status == "paused" || status == "rolled_back") return null
        if (status !in setOf("active", "completed", "not_started")) return null
        val inCohort = if (stage == "internal") BuildConfig.DEBUG
            else isInCohort(context, payload.string("channel_id"), rollout.string("cohort_salt"), percent)
        if (!inCohort) return null

        return Candidate(
            artifactId = payload.string("artifact_id"),
            versionName = payload.string("version_name"),
            versionCode = versionCode,
            packageId = payload.string("package_id"),
            variant = payload.string("variant"),
            sizeBytes = payload.long("size_bytes"),
            sha256 = payload.string("sha256").lowercase(),
            signerSha256 = payload.string("signing_certificate_sha256").lowercase(),
            downloadPath = payload.string("download_path"),
            channelId = payload.string("channel_id")
        )
    }

    private fun isInCohort(context: Context, channelId: String, salt: String, percent: Int): Boolean {
        if (percent >= 100) return true
        if (percent <= 0 || salt.isBlank()) return false
        val installId = installationId(context)
        val input = "$installId:$channelId:$salt".toByteArray(Charsets.UTF_8)
        val digest = MessageDigest.getInstance("SHA-256").digest(input)
        val bucket = ((digest[0].toInt() and 0xff) shl 24) or
            ((digest[1].toInt() and 0xff) shl 16) or
            ((digest[2].toInt() and 0xff) shl 8) or
            (digest[3].toInt() and 0xff)
        val stableBucket = (bucket.toLong() and 0xffffffffL) % 100L
        return stableBucket < percent
    }

    private fun downloadAndVerify(context: Context, candidate: Candidate): File {
        require(candidate.sizeBytes in 1..MAX_APK_BYTES) { "APK size is outside allowed bounds" }
        val base = BuildConfig.YAGODKA_OTA_BASE_URL.trimEnd('/')
        val url = okhttp3.HttpUrl.get(base).resolve(candidate.downloadPath)
            ?: error("Invalid artifact download URL")
        require(url.isHttps && url.host == okhttp3.HttpUrl.get(base).host) { "Artifact URL host mismatch" }
        val request = Request.Builder().url(url).get().build()
        val directory = File(context.cacheDir, "ota").apply { mkdirs() }
        val destination = File(directory, "${candidate.artifactId}.apk")
        val digest = MessageDigest.getInstance("SHA-256")
        var written = 0L
        client.newCall(request).execute().use { response ->
            check(response.isSuccessful) { "APK download failed: ${response.code}" }
            val body = response.body ?: error("Empty APK response")
            require(body.contentLength() < 0 || body.contentLength() == candidate.sizeBytes) {
                "APK content length mismatch"
            }
            body.byteStream().use { input ->
                destination.outputStream().buffered().use { output ->
                    val buffer = ByteArray(64 * 1024)
                    while (true) {
                        val count = input.read(buffer)
                        if (count < 0) break
                        written += count
                        require(written <= MAX_APK_BYTES && written <= candidate.sizeBytes) { "APK exceeds declared size" }
                        digest.update(buffer, 0, count)
                        output.write(buffer, 0, count)
                    }
                }
            }
        }
        require(written == candidate.sizeBytes) { "APK size verification failed" }
        val actualHash = digest.digest().joinToString("") { "%02x".format(it) }
        require(actualHash == candidate.sha256) { "APK SHA-256 verification failed" }
        verifyApkIdentity(context, destination, candidate)
        report(context, candidate.artifactId, candidate.channelId, "downloaded")
        return destination
    }

    @Suppress("DEPRECATION")
    private fun verifyApkIdentity(context: Context, apk: File, candidate: Candidate) {
        val info = context.packageManager.getPackageArchiveInfo(
            apk.absolutePath,
            PackageManager.GET_SIGNING_CERTIFICATES
        ) ?: error("Downloaded file is not a valid APK")
        require(info.packageName == candidate.packageId) { "APK package ID mismatch" }
        val signatures = if (Build.VERSION.SDK_INT >= 28) {
            info.signingInfo?.apkContentsSigners
        } else {
            info.signatures
        } ?: error("APK signer information is missing")
        val signerHashes = signatures.map {
            MessageDigest.getInstance("SHA-256").digest(it.toByteArray())
                .joinToString("") { byte -> "%02x".format(byte) }
        }
        require(signerHashes.any { it.equals(candidate.signerSha256, ignoreCase = true) }) {
            "APK signing certificate mismatch"
        }
    }

    private fun launchSystemInstaller(activity: Activity, apk: File, candidate: Candidate) {
        val prefs = activity.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        prefs.edit()
            .putLong(KEY_PENDING_VERSION, candidate.versionCode)
            .putString(KEY_PENDING_ARTIFACT, candidate.artifactId)
            .putString(KEY_PENDING_CHANNEL, candidate.channelId)
            .apply()
        val uri: Uri = FileProvider.getUriForFile(
            activity,
            "${BuildConfig.APPLICATION_ID}.provider",
            apk
        )
        val intent = Intent(Intent.ACTION_VIEW).apply {
            setDataAndType(uri, "application/vnd.android.package-archive")
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)
        }
        runCatching { activity.startActivity(intent) }
            .onFailure {
                report(activity.applicationContext, candidate.artifactId, candidate.channelId, "failed", "installer_launch")
                prefs.edit().remove(KEY_PENDING_VERSION).remove(KEY_PENDING_ARTIFACT).remove(KEY_PENDING_CHANNEL).apply()
            }
    }

    private fun reportPendingInstall(context: Context) {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val pendingVersion = prefs.getLong(KEY_PENDING_VERSION, -1L)
        val artifact = prefs.getString(KEY_PENDING_ARTIFACT, null) ?: return
        val channel = prefs.getString(KEY_PENDING_CHANNEL, null) ?: return
        if (pendingVersion > 0 && BuildConfig.VERSION_CODE.toLong() >= pendingVersion) {
            report(context, artifact, channel, "installed")
            prefs.edit().remove(KEY_PENDING_VERSION).remove(KEY_PENDING_ARTIFACT).remove(KEY_PENDING_CHANNEL).apply()
        }
    }

    private fun report(context: Context, artifactId: String, channelId: String, event: String, failureCode: String? = null) {
        scope.launch(Dispatchers.IO) {
            runCatching {
                val installId = installationId(context)
                val fields = mutableMapOf(
                    "install_id" to installId,
                    "channel_id" to channelId,
                    "artifact_id" to artifactId,
                    "event" to event
                )
                if (failureCode != null) fields["failure_code"] = failureCode
                val body = JsonObject(fields.mapValues { kotlinx.serialization.json.JsonPrimitive(it.value) })
                    .toString().toRequestBody("application/json".toMediaType())
                val request = Request.Builder()
                    .url(BuildConfig.YAGODKA_OTA_BASE_URL.trimEnd('/') + "/api/v1/telemetry/rollout")
                    .post(body)
                    .build()
                client.newCall(request).execute().close()
            }
        }
    }

    private fun installationId(context: Context): String {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        return prefs.getString(KEY_INSTALL_ID, null) ?: UUID.randomUUID().toString().also {
            prefs.edit().putString(KEY_INSTALL_ID, it).commit()
        }
    }

    private fun verifyEd25519(message: ByteArray, signature: ByteArray, publicKeyB64: String) {
        val publicKey = Base64.decode(publicKeyB64, Base64.DEFAULT)
        require(publicKey.size == 32 && signature.size == 64) { "Invalid Ed25519 key or signature" }
        val verifier = Ed25519Signer()
        verifier.init(false, Ed25519PublicKeyParameters(publicKey, 0))
        verifier.update(message, 0, message.size)
        require(verifier.verifySignature(signature)) { "Manifest signature verification failed" }
    }

    private fun JsonObject.string(name: String): String =
        this[name]?.jsonPrimitive?.content ?: error("Missing manifest field: $name")

    private fun JsonObject.long(name: String): Long =
        this[name]?.jsonPrimitive?.longOrNull ?: error("Invalid manifest field: $name")
}
