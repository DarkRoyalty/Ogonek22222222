#!/usr/bin/env python3
"""Install the opt-in VK API gateway foundation without migrating existing calls."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
network_root = root / "core/network/src/main/kotlin/dev/meloda/fast/network"
target = network_root / "VkApiGateway.kt"
source = r'''package dev.meloda.fast.network

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.delay
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit
import java.util.LinkedHashMap

/**
 * Opt-in coordinator for VK API calls.
 * Existing Retrofit services remain unchanged until a repository opts in.
 * Cache keys must contain stable non-secret identifiers only.
 */
class VkApiGateway(
    private val requestQueue: VkRequestQueue = VkRequestQueue(),
    private val responseCache: VkResponseCache = VkResponseCache(),
    private val journal: VkApiJournal = VkApiJournal(),
    private val maxRetries: Int = 2
) {
    init { require(maxRetries in 0..3) }

    suspend fun <T : Any> execute(
        method: String,
        cacheKey: String? = null,
        cacheTtlMs: Long = 0L,
        retrySafe: Boolean = false,
        request: suspend () -> T
    ): T {
        require(method.matches(Regex("[a-zA-Z][a-zA-Z0-9.]*"))) { "Invalid VK API method name" }
        require(cacheTtlMs >= 0L)
        require(cacheTtlMs == 0L || !cacheKey.isNullOrBlank())

        if (cacheTtlMs > 0L) {
            responseCache.get<T>(cacheKey!!)?.let {
                journal.append(VkApiJournalEntry(method, System.currentTimeMillis(), 0L, 0, "cache_hit"))
                return it
            }
        }

        val startedAt = System.currentTimeMillis()
        var attempts = 0
        try {
            return requestQueue.withPermit {
                while (true) {
                    attempts += 1
                    try {
                        val value = request()
                        if (cacheTtlMs > 0L) responseCache.put(cacheKey!!, value, cacheTtlMs)
                        journal.append(VkApiJournalEntry(
                            method, startedAt, System.currentTimeMillis() - startedAt, attempts, "success"
                        ))
                        return@withPermit value
                    } catch (cancelled: CancellationException) {
                        throw cancelled
                    } catch (error: VkTransientApiException) {
                        if (!retrySafe || attempts > maxRetries) throw error
                        val fallback = (250L shl (attempts - 1)).coerceAtMost(2_000L)
                        delay((error.retryAfterMs ?: fallback).coerceIn(0L, 30_000L))
                    }
                }
                @Suppress("UNREACHABLE_CODE")
                error("Unreachable")
            }
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (error: Throwable) {
            journal.append(VkApiJournalEntry(
                method, startedAt, System.currentTimeMillis() - startedAt, attempts, "failure"
            ))
            throw error
        }
    }

    fun invalidateCache(cacheKey: String? = null) {
        if (cacheKey == null) responseCache.clear() else responseCache.remove(cacheKey)
    }

    fun journalSnapshot(): List<VkApiJournalEntry> = journal.snapshot()
}

/** Retry is explicit and intended only for idempotent reads. */
class VkTransientApiException(message: String, val retryAfterMs: Long? = null) : Exception(message)

class VkRequestQueue(maxConcurrentRequests: Int = 3) {
    private val semaphore = Semaphore(maxConcurrentRequests)
    init { require(maxConcurrentRequests in 1..8) }
    suspend fun <T> withPermit(block: suspend () -> T): T {
        semaphore.acquire()
        try {
            return block()
        } finally {
            semaphore.release()
        }
    }
}

/** Bounded, process-memory-only TTL cache. */
class VkResponseCache(private val maxEntries: Int = 256) {
    private data class Entry(val value: Any, val expiresAtMs: Long)
    private val entries = LinkedHashMap<String, Entry>(16, 0.75f, true)
    init { require(maxEntries > 0) }

    @Suppress("UNCHECKED_CAST")
    @Synchronized fun <T : Any> get(key: String): T? {
        val entry = entries[key] ?: return null
        if (entry.expiresAtMs <= System.currentTimeMillis()) {
            entries.remove(key)
            return null
        }
        return entry.value as? T
    }

    @Synchronized fun put(key: String, value: Any, ttlMs: Long) {
        if (ttlMs <= 0L) return
        entries[key] = Entry(value, System.currentTimeMillis() + ttlMs)
        while (entries.size > maxEntries) entries.remove(entries.entries.iterator().next().key)
    }

    @Synchronized fun remove(key: String) { entries.remove(key) }
    @Synchronized fun clear() { entries.clear() }
}

/** Metadata-only rolling journal: no tokens, parameters, message text or bodies. */
data class VkApiJournalEntry(
    val method: String,
    val timestampMs: Long,
    val durationMs: Long,
    val attempts: Int,
    val outcome: String
)

class VkApiJournal(private val capacity: Int = 200) {
    private val entries = ArrayDeque<VkApiJournalEntry>()
    init { require(capacity > 0) }

    @Synchronized fun append(entry: VkApiJournalEntry) {
        entries.addLast(entry)
        while (entries.size > capacity) entries.removeFirst()
    }

    @Synchronized fun snapshot(): List<VkApiJournalEntry> = entries.toList()
}
'''
if target.exists():
    if target.read_text(encoding="utf-8") != source:
        raise RuntimeError("VkApiGateway.kt exists with different content; refusing overwrite.")
else:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(source, encoding="utf-8")

module_path = network_root / "di/NetworkModule.kt"
module = module_path.read_text(encoding="utf-8")
if "import dev.meloda.fast.network.VkApiGateway\n" not in module:
    anchor = "import dev.meloda.fast.network.ResponseConverterFactory\n"
    if module.count(anchor) != 1: raise RuntimeError("NetworkModule import anchor missing.")
    module = module.replace(anchor, anchor + "import dev.meloda.fast.network.VkApiGateway\n", 1)
if "single { VkApiGateway() }" not in module:
    anchor = "    singleOf(::Error14HandlingInterceptor)\n"
    if module.count(anchor) != 1: raise RuntimeError("NetworkModule DI anchor missing.")
    module = module.replace(anchor, anchor + "    // Opt-in gateway; repositories migrate in separate PRs.\n    single { VkApiGateway() }\n", 1)
module_path.write_text(module, encoding="utf-8")

gradle_path = root / "core/network/build.gradle.kts"
gradle = gradle_path.read_text(encoding="utf-8")
dependency = "    implementation(libs.kotlinx.coroutines.core)\n"
if dependency not in gradle:
    anchor = "    implementation(libs.koin.android)\n"
    if gradle.count(anchor) != 1: raise RuntimeError("Network Gradle dependency anchor missing.")
    gradle = gradle.replace(anchor, anchor + dependency, 1)
gradle_path.write_text(gradle, encoding="utf-8")
print("VK API foundation installed: opt-in gateway, bounded queue, TTL cache, metadata-only journal and explicit retry. Existing service calls unchanged.")
