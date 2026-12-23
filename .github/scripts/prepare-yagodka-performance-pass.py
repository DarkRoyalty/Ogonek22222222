#!/usr/bin/env python3
"""Stabilize the generated five-tab graph, defer avatar preloads and add performance metrics."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def read(path):
    target = root / path
    if not target.is_file():
        raise RuntimeError(f"Missing generated source: {path}")
    return target.read_text(encoding="utf-8")


def write(path, source):
    (root / path).write_text(source, encoding="utf-8")


def replace_once(source, old, new, label):
    count = source.count(old)
    if count == 0 and new in source:
        return source
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {count}")
    return source.replace(old, new, 1)


def ensure_import(source, import_line):
    if import_line in source:
        return source
    package_end = source.find("\n")
    if package_end < 0:
        raise RuntimeError("Kotlin package declaration is missing")
    return source[:package_end + 1] + "\n" + import_line + source[package_end + 1:]


main_path = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main = read(main_path)
for line in (
    "import android.os.SystemClock",
    "import android.util.Log",
    "import androidx.compose.runtime.LaunchedEffect",
    "import androidx.compose.runtime.withFrameNanos",
    "import dev.meloda.fast.network.YagodkaNetworkMetrics",
    "import kotlinx.coroutines.delay",
):
    main = ensure_import(main, line)
main = main.replace("import coil.compose.SubcomposeAsyncImage\n", "")

# The generated YAGODKA five-tab MainScreen already saves/restores tab stacks.
# Its only graph-rebuild trigger is a startDestination tied to mutable selectedItemIndex.
main = replace_once(
    main,
    "startDestination = navigationItems[selectedItemIndex].route,",
    "startDestination = YagodkaHome,",
    "Stable MainGraph start destination"
)

# Capture all bottom-tab, drawer-tab and Home shortcut transitions without changing their routes.
state_anchor = "    var selectedItemIndex by rememberSaveable { mutableIntStateOf(homeIndex) }\n"
state_block = state_anchor + """
    var pendingTabPerfSample by remember {
        mutableStateOf<Triple<String, Long, Long>?>(null)
    }

    fun recordTabNavigation(route: Any) {
        pendingTabPerfSample = Triple(
            route.toString(),
            SystemClock.elapsedRealtime(),
            YagodkaNetworkMetrics.snapshot()
        )
    }

    LaunchedEffect(pendingTabPerfSample) {
        val sample = pendingTabPerfSample ?: return@LaunchedEffect
        withFrameNanos { }
        val firstFrameMs = SystemClock.elapsedRealtime() - sample.second
        Log.i("YAGODKA_PERF", "tab_first_frame_ms=" + firstFrameMs + " route=" + sample.first)
        delay(220)
        withFrameNanos { }
        val settledMs = SystemClock.elapsedRealtime() - sample.second
        Log.i("YAGODKA_PERF", "tab_transition_settled_ms=" + settledMs + " route=" + sample.first)
        delay(780)
        val requestDelta = YagodkaNetworkMetrics.snapshot() - sample.third
        Log.i("YAGODKA_PERF", "tab_vk_api_requests_1s=" + requestDelta + " route=" + sample.first)
        pendingTabPerfSample = null
    }
"""
main = replace_once(main, state_anchor, state_block, "Tab transition performance sampler")

main = replace_once(
    main,
    "            selectedItemIndex = homeIndex\n            navController.navigate(navigationItems[homeIndex].route) {",
    "            recordTabNavigation(navigationItems[homeIndex].route)\n            selectedItemIndex = homeIndex\n            navController.navigate(navigationItems[homeIndex].route) {",
    "BackHandler tab timing"
)

tab_pattern = re.compile(r"(?m)^([ \t]*)selectedItemIndex = index\n[ \t]*navController\.navigate\(item\.route\) \{")
main, tab_count = tab_pattern.subn(
    lambda match: match.group(1) + "recordTabNavigation(item.route)\n" + match.group(0),
    main
)
if tab_count == 0 and main.count("recordTabNavigation(item.route)") >= 2:
    pass
elif tab_count != 2:
    raise RuntimeError(f"Expected two drawer/bottom tab navigation anchors, found {tab_count}")

for index_name in ("friendsIndex", "messagesIndex", "profileIndex"):
    anchor = f"                                        selectedItemIndex = {index_name}\n                                        navController.navigate(navigationItems[{index_name}].route) {{"
    replacement = f"                                        recordTabNavigation(navigationItems[{index_name}].route)\n                                        selectedItemIndex = {index_name}\n                                        navController.navigate(navigationItems[{index_name}].route) {{"
    main = replace_once(main, anchor, replacement, f"Home shortcut timing: {index_name}")

write(main_path, main)

# Count logical VK REST calls; Long Poll and image CDN traffic are excluded.
metrics_path = "core/network/src/main/kotlin/dev/meloda/fast/network/YagodkaNetworkMetrics.kt"
metrics = r'''package dev.meloda.fast.network

import okhttp3.Interceptor
import okhttp3.Request
import okhttp3.Response
import java.util.concurrent.atomic.AtomicLong

/** Counts logical VK REST calls; Long Poll and image CDN traffic are excluded. */
object YagodkaNetworkMetrics {
    private val vkRestRequests = AtomicLong(0L)

    fun snapshot(): Long = vkRestRequests.get()

    internal fun record(request: Request) {
        if (request.url.encodedPath.startsWith("/method/")) {
            vkRestRequests.incrementAndGet()
        }
    }
}

class YagodkaMetricsInterceptor : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request()
        YagodkaNetworkMetrics.record(request)
        return chain.proceed(request)
    }
}
'''
metrics_file = root / metrics_path
metrics_file.parent.mkdir(parents=True, exist_ok=True)
metrics_file.write_text(metrics, encoding="utf-8")

network_path = "core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt"
network = ensure_import(read(network_path), "import dev.meloda.fast.network.YagodkaMetricsInterceptor")
network = replace_once(
    network,
    "        .addInterceptor(get<LanguageInterceptor>())\n",
    "        .addInterceptor(get<LanguageInterceptor>())\n        .addInterceptor(YagodkaMetricsInterceptor())\n",
    "VK REST metrics interceptor"
)
write(network_path, network)

# Time the existing conversations request; no repository or VK API behavior is changed.
convos_path = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt"
convos = ensure_import(read(convos_path), "import android.os.SystemClock")
convos = replace_once(
    convos,
    "    private fun loadConvos(offset: Int = currentOffset) {\n        convoUseCase.getConvos(",
    "    private fun loadConvos(offset: Int = currentOffset) {\n        val requestStartedAtMs = SystemClock.elapsedRealtime()\n        convoUseCase.getConvos(",
    "Conversation request timer"
)
convos = replace_once(
    convos,
    "                success = { response ->\n                    val newConvos = if (offset == 0) {",
    """                success = { response ->
                    logger.debug(
                        this@ConvosViewModel::class,
                        "YAGODKA_PERF conversations_load_ms=" + (SystemClock.elapsedRealtime() - requestStartedAtMs) + " offset=" + offset + " count=" + response.size
                    )
                    val newConvos = if (offset == 0) {""",
    "Conversation load duration"
)
if "imagesToPreload.forEach" in convos:
    convos = convos.replace("imagesToPreload.forEach", "imagesToPreload.take(6).forEach", 1)
    print("Conversation avatar eager preload capped at six.")
elif "imagesToPreload.take(6).forEach" in convos:
    print("Conversation avatar eager preload already capped.")
else:
    print("No matching eager conversation avatar preload loop in generated ViewModel; visible Lazy items retain Coil loading.")
write(convos_path, convos)

# Coil still loads every image when its LazyColumn item becomes visible; only eager preloading is bounded.
friends_screen_path = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsScreen.kt"
friends_screen = read(friends_screen_path)
friend_preload_anchor = "imagesToPreload.forEach { url ->"
if friends_screen.count(friend_preload_anchor) == 1:
    friends_screen = friends_screen.replace(friend_preload_anchor, "imagesToPreload.take(6).forEach { url ->", 1)
elif "imagesToPreload.take(6).forEach" not in friends_screen:
    raise RuntimeError(f"Friend avatar preload anchor count: {friends_screen.count(friend_preload_anchor)}")
write(friends_screen_path, friends_screen)

friends_vm_path = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/FriendsViewModel.kt"
friends_vm = ensure_import(read(friends_vm_path), "import android.os.SystemClock")
friends_vm = ensure_import(friends_vm, "import android.util.Log")
friends_vm = replace_once(
    friends_vm,
    "    override fun loadFriends(offset: Int) {\n        friendsUseCase.getFriends(",
    "    override fun loadFriends(offset: Int) {\n        val requestStartedAtMs = SystemClock.elapsedRealtime()\n        friendsUseCase.getFriends(",
    "Friends request timer"
)
friends_vm = replace_once(
    friends_vm,
    "                success = { response ->\n                    val itemsCountSufficient = response.size == LOAD_COUNT",
    """                success = { response ->
                    Log.i("YAGODKA_PERF", "friends_load_ms=" + (SystemClock.elapsedRealtime() - requestStartedAtMs) + " offset=" + offset + " count=" + response.size)
                    val itemsCountSufficient = response.size == LOAD_COUNT""",
    "Friends load duration"
)
friends_vm = replace_once(
    friends_vm,
    "    override fun loadFriends(offset: Int) {\n        friendsUseCase.getOnlineFriends(null, null)",
    "    override fun loadFriends(offset: Int) {\n        val requestStartedAtMs = SystemClock.elapsedRealtime()\n        friendsUseCase.getOnlineFriends(null, null)",
    "Online friends request timer"
)
friends_vm = replace_once(
    friends_vm,
    "                                success = { onlineFriends ->\n                                    screenState.setValue { old ->",
    """                                success = { onlineFriends ->
                                    Log.i("YAGODKA_PERF", "online_friends_load_ms=" + (SystemClock.elapsedRealtime() - requestStartedAtMs) + " ids=" + userIds.size + " loaded=" + onlineFriends.size)
                                    screenState.setValue { old ->""",
    "Online friends load duration"
)
write(friends_vm_path, friends_vm)

print("YAGODKA performance pass: stable five-tab graph, transition/API counters, timed list loads, bounded avatar preloading.")
