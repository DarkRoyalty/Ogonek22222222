#!/usr/bin/env python3
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def read(p):
    f = root / p
    if not f.is_file(): raise RuntimeError(f"Missing generated source: {p}")
    return f.read_text(encoding="utf-8")

def write(p, s):
    (root / p).write_text(s, encoding="utf-8")

def once(s, old, new, label):
    n = s.count(old)
    if n == 0 and new in s: return s
    if n != 1: raise RuntimeError(f"{label}: expected one anchor, found {n}")
    return s.replace(old, new, 1)

def imp(s, line):
    if line in s: return s
    i = s.find("\n")
    if i < 0: raise RuntimeError("Missing package declaration")
    return s[:i+1] + "\n" + line + s[i+1:]

p = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
s = read(p)
for line in (
    "import android.os.SystemClock",
    "import android.util.Log",
    "import androidx.compose.runtime.LaunchedEffect",
    "import androidx.compose.runtime.withFrameNanos",
    "import androidx.compose.ui.layout.ContentScale",
    "import coil.compose.AsyncImage",
    "import dev.meloda.fast.convos.navigation.ConvoGraph",
    "import dev.meloda.fast.network.YagodkaNetworkMetrics",
    "import kotlinx.coroutines.delay",
):
    s = imp(s, line)
s = s.replace("import androidx.compose.ui.draw.alpha\n", "")
s = s.replace("import coil.compose.SubcomposeAsyncImage\n", "")
s = once(s, "startDestination = navigationItems[selectedItemIndex].route",
          "startDestination = ConvoGraph", "static nested graph start")
s = once(s, """        val currentRoute = navigationItems[selectedItemIndex].route

        selectedItemIndex = 1
        navController.navigate(navigationItems[selectedItemIndex].route) {
            popUpTo(route = currentRoute) {
                inclusive = true
            }
        }""",
"""        pendingTabPerfSample = TabTransitionSample(
            route = ConvoGraph.toString(),
            startedAtMs = SystemClock.elapsedRealtime(),
            requestCountAtStart = YagodkaNetworkMetrics.snapshot()
        )
        selectedItemIndex = 1
        navController.navigate(ConvoGraph) {
            popUpTo(route = MainGraph) { saveState = true }
            launchSingleTop = true
            restoreState = true
        }""", "BackHandler saved tab")
s = once(s, """                                val currentRoute = navigationItems[selectedItemIndex].route

                                selectedItemIndex = index
                                navController.navigate(item.route) {
                                    popUpTo(route = currentRoute) {
                                        inclusive = true
                                    }
                                }""",
"""                                pendingTabPerfSample = TabTransitionSample(
                                    route = item.route.toString(),
                                    startedAtMs = SystemClock.elapsedRealtime(),
                                    requestCountAtStart = YagodkaNetworkMetrics.snapshot()
                                )
                                selectedItemIndex = index
                                navController.navigate(item.route) {
                                    popUpTo(route = MainGraph) { saveState = true }
                                    launchSingleTop = true
                                    restoreState = true
                                }""", "bottom tab saved state")
anchor = """    var selectedItemIndex by rememberSaveable {
        mutableIntStateOf(1)
    }
"""
telemetry = anchor + """
    var pendingTabPerfSample by remember {
        mutableStateOf<TabTransitionSample?>(null)
    }

    LaunchedEffect(pendingTabPerfSample) {
        val sample = pendingTabPerfSample ?: return@LaunchedEffect
        withFrameNanos { }
        val firstFrameMs = SystemClock.elapsedRealtime() - sample.startedAtMs
        Log.i("YAGODKA_PERF", "tab_first_frame_ms=" + firstFrameMs + " route=" + sample.route)
        delay(220)
        withFrameNanos { }
        val settledMs = SystemClock.elapsedRealtime() - sample.startedAtMs
        Log.i("YAGODKA_PERF", "tab_transition_settled_ms=" + settledMs + " route=" + sample.route)
        delay(780)
        val requestDelta = YagodkaNetworkMetrics.snapshot() - sample.requestCountAtStart
        Log.i("YAGODKA_PERF", "tab_vk_api_requests_1s=" + requestDelta + " route=" + sample.route)
        pendingTabPerfSample = null
    }
"""
s = once(s, anchor, telemetry, "tab transition telemetry")
s = once(s, """                            if (index == navigationItems.size - 1) {
                                var isLoading by remember {
                                    mutableStateOf(true)
                                }
                                if (isLoading) {
                                    Icon(
                                        painter = painterResource(
                                            id = if (selectedItemIndex == index) item.selectedIconResId
                                            else item.unselectedIconResId
                                        ),
                                        contentDescription = null
                                    )
                                }
                                SubcomposeAsyncImage(
                                    model = profileImageUrl,
                                    contentDescription = "Profile Image",
                                    modifier = Modifier
                                        .size(24.dp)
                                        .clip(CircleShape)
                                        .alpha(if (isLoading) 0f else 1f),
                                    onSuccess = { isLoading = false }
                                )
                            } else {""",
"""                            if (index == navigationItems.size - 1) {
                                val profilePlaceholder = painterResource(
                                    id = if (selectedItemIndex == index) item.selectedIconResId
                                    else item.unselectedIconResId
                                )
                                AsyncImage(
                                    model = profileImageUrl,
                                    contentDescription = "Profile Image",
                                    modifier = Modifier
                                        .size(24.dp)
                                        .clip(CircleShape),
                                    contentScale = ContentScale.Crop,
                                    placeholder = profilePlaceholder,
                                    error = profilePlaceholder
                                )
                            } else {""", "profile tab async image")
marker = "@OptIn(ExperimentalHazeMaterialsApi::class)"
if "private data class TabTransitionSample(" not in s:
    s = once(s, marker, """private data class TabTransitionSample(
    val route: String,
    val startedAtMs: Long,
    val requestCountAtStart: Long
)

""" + marker, "sample data class")
write(p, s)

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
        if (request.url.encodedPath.startsWith("/method/")) vkRestRequests.incrementAndGet()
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

p = "core/network/src/main/kotlin/dev/meloda/fast/network/di/NetworkModule.kt"
s = imp(read(p), "import dev.meloda.fast.network.YagodkaMetricsInterceptor")
s = once(s, "        .addInterceptor(get<LanguageInterceptor>())\n",
          "        .addInterceptor(get<LanguageInterceptor>())\n        .addInterceptor(YagodkaMetricsInterceptor())\n",
          "VK REST metrics interceptor")
write(p, s)

p = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/ConvosViewModel.kt"
s = imp(read(p), "import android.os.SystemClock")
s = once(s, """    private fun loadConvos(offset: Int = currentOffset) {
        convoUseCase.getConvos(""",
"""    private fun loadConvos(offset: Int = currentOffset) {
        val requestStartedAtMs = SystemClock.elapsedRealtime()
        convoUseCase.getConvos(""", "convo request timer")
s = once(s, """                success = { response ->
                    val newConvos = if (offset == 0) {""",
"""                success = { response ->
                    logger.debug(
                        this@ConvosViewModel::class,
                        "YAGODKA_PERF conversations_load_ms=" + (SystemClock.elapsedRealtime() - requestStartedAtMs) + " offset=" + offset + " count=" + response.size
                    )
                    val newConvos = if (offset == 0) {""", "convo load duration")
s = s.replace("                    imagesToPreload.forEach { url ->", "                    imagesToPreload.take(6).forEach { url ->")
if "imagesToPreload.take(6).forEach" not in s: raise RuntimeError("Convo preload cap missing")
write(p, s)

p = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsScreen.kt"
s = once(read(p), "        imagesToPreload.forEach { url ->",
          "        imagesToPreload.take(6).forEach { url ->", "friend avatar preload cap")
write(p, s)

p = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/FriendsViewModel.kt"
s = imp(read(p), "import android.os.SystemClock")
s = imp(s, "import android.util.Log")
s = once(s, """    override fun loadFriends(offset: Int) {
        friendsUseCase.getFriends(""",
"""    override fun loadFriends(offset: Int) {
        val requestStartedAtMs = SystemClock.elapsedRealtime()
        friendsUseCase.getFriends(""", "friends request timer")
s = once(s, """                success = { response ->
                    val itemsCountSufficient = response.size == LOAD_COUNT""",
"""                success = { response ->
                    Log.i("YAGODKA_PERF", "friends_load_ms=" + (SystemClock.elapsedRealtime() - requestStartedAtMs) + " offset=" + offset + " count=" + response.size)
                    val itemsCountSufficient = response.size == LOAD_COUNT""", "friends load duration")
s = once(s, """    override fun loadFriends(offset: Int) {
        friendsUseCase.getOnlineFriends(null, null)""",
"""    override fun loadFriends(offset: Int) {
        val requestStartedAtMs = SystemClock.elapsedRealtime()
        friendsUseCase.getOnlineFriends(null, null)""", "online friends request timer")
s = once(s, """                                success = { onlineFriends ->
                                    screenState.setValue { old ->""",
"""                                success = { onlineFriends ->
                                    Log.i("YAGODKA_PERF", "online_friends_load_ms=" + (SystemClock.elapsedRealtime() - requestStartedAtMs) + " ids=" + userIds.size + " loaded=" + onlineFriends.size)
                                    screenState.setValue { old ->""", "online friends load duration")
write(p, s)

print("YAGODKA performance pass: stable saved tab stacks, transition/API counters, timed list loads, bounded avatar preloading.")
