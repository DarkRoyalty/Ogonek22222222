package com.vknofeelings.app.diagnostics

import android.content.Context
import android.net.Uri
import android.os.Build
import java.util.concurrent.atomic.AtomicBoolean
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * App-owned diagnostic journal. It deliberately does not collect Logcat,
 * credentials, cookies, message bodies, or arbitrary WebView JavaScript output.
 */
object YagodkaDiagnostics {
    private const val FILE_NAME = "yagodka-diagnostics.log"
    private const val MAX_LINES = 5000
    private const val MAX_BYTES = 2 * 1024 * 1024
    private val lock = Any()
    @Volatile private var appContext: Context? = null
    private val crashHandlerInstalled = AtomicBoolean(false)
    private val timeFormat = ThreadLocal.withInitial {
        SimpleDateFormat("yyyy-MM-dd HH:mm:ss.SSS", Locale.US)
    }

    fun initialize(context: Context) {
        appContext = context.applicationContext
        record("APP", "Diagnostic journal initialized; sdk=" + Build.VERSION.SDK_INT + "; release=" + Build.VERSION.RELEASE + "; device=" + Build.MANUFACTURER + "/" + Build.MODEL)
        if (crashHandlerInstalled.compareAndSet(false, true)) {
            val previous = Thread.getDefaultUncaughtExceptionHandler()
            Thread.setDefaultUncaughtExceptionHandler { thread, error ->
                recordException("FATAL", "Uncaught exception on " + thread.name, error)
                previous?.uncaughtException(thread, error)
            }
        }
    }

    fun record(area: String, message: String) {
        val context = appContext ?: return
        val safeArea = sanitize(area).take(32)
        val safeMessage = sanitize(message).take(1200)
        val line = "${timeFormat.get().format(Date())} [${safeArea}] ${safeMessage}\n"
        synchronized(lock) {
            runCatching {
                val file = File(context.filesDir, FILE_NAME)
                file.parentFile?.mkdirs()
                if (file.exists() && file.length() > MAX_BYTES) {
                    val tail = file.readLines().takeLast(MAX_LINES / 2)
                    file.writeText(tail.joinToString("\n", postfix = if (tail.isEmpty()) "" else "\n"))
                }
                file.appendText(line)
                if (file.length() > MAX_BYTES) {
                    val tail = file.readLines().takeLast(MAX_LINES)
                    file.writeText(tail.joinToString("\n", postfix = if (tail.isEmpty()) "" else "\n"))
                }
            }
        }
    }

    fun recordUrl(area: String, label: String, rawUrl: String?) {
        val safeLocation = runCatching {
            val uri = Uri.parse(rawUrl.orEmpty())
            "${uri.scheme ?: "?"}://${uri.host ?: "?"}${uri.path.orEmpty()}"
        }.getOrDefault("[invalid-url]")
        record(area, "$label: $safeLocation")
    }

    fun recordException(area: String, label: String, error: Throwable) {
        val frames = error.stackTrace.take(12).joinToString(" <- ") {
            "${it.className.substringAfterLast('.') }.${it.methodName}:${it.lineNumber}"
        }
        record(area, "$label: ${error.javaClass.name}; frames=$frames")
    }

    fun readAll(): String = synchronized(lock) {
        val file = appContext?.let { File(it.filesDir, FILE_NAME) }
        if (file?.isFile != true) return@synchronized ""
        runCatching {
            val original = file.readText()
            val cleaned = original.lineSequence().joinToString("\\n") { sanitize(it) }
            if (cleaned != original) file.writeText(cleaned)
            cleaned
        }.getOrDefault("")
    }

    fun readRecent(limit: Int = 1000): String =
        readAll().lineSequence().toList().takeLast(limit).joinToString("\n")

    fun lineCount(): Int = readAll().lineSequence().count { it.isNotBlank() }

    fun exportFile(context: Context): File {
        val directory = File(context.cacheDir, "diagnostics").apply { mkdirs() }
        return File(directory, "yagodka-diagnostics.txt").apply { writeText(readAll()) }
    }

    fun clear() {
        synchronized(lock) {
            appContext?.let { File(it.filesDir, FILE_NAME).delete() }
        }
        record("APP", "Diagnostic journal cleared")
    }

    private fun sanitize(input: String): String {
        var value = input.replace(Regex("[\\r\\n\\t]+"), " ")
        // A WebView console source can contain an entire authentication URL.
        // Never retain its query string, even when it contains opaque payloads.
        value = value.replace(Regex("(?i)(source=)[^ ]+")) { "${it.groupValues[1]}[URL_REDACTED]" }
        value = value.replace(Regex("(?i)(https?://[^ ?#]+)[?#][^ ]+")) { it.groupValues[1] + "[QUERY_REDACTED]" }
        val secretPatterns = listOf(
            Regex("(?i)(access_token|refresh_token|id_token|token|client_secret|authorization|cookie|set-cookie|password|code_verifier|device_id|session|sid|code|state)[\\"']?\\s*[:=]\\s*[\\"']?([^&\\s,\\"'}]+)"),
            Regex("(?i)(Bearer\\s+)[A-Za-z0-9._~+/-]+=*"),
            Regex("(?i)(vk1\\.[A-Za-z0-9._-]+)")
        )
        secretPatterns.forEach { pattern ->
            value = value.replace(pattern) { match ->
                val prefix = match.groupValues.getOrNull(1).orEmpty()
                if (prefix.isBlank()) "[REDACTED]" else "$prefix=[REDACTED]"
            }
        }
        return value
    }
}
