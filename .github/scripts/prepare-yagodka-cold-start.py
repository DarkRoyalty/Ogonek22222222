#!/usr/bin/env python3
"""Reduce cold-start main-thread work and expose the real first-frame boundary."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def read(path):
    target = root / path
    if not target.is_file():
        raise RuntimeError(f"Missing cold-start target: {path}")
    return target.read_text(encoding="utf-8")

def write(path, source):
    (root / path).write_text(source, encoding="utf-8")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count == 0 and new in source:
        return source
    if count != 1:
        preview = source[max(0, source.find(old) - 180):source.find(old) + 520] if old in source else "<anchor not present>"
        raise RuntimeError(f"{label}: expected one anchor, found {count}; context={preview!r}")
    return source.replace(old, new, 1)

# The previous ImageLoader singleton performed a synchronous directory listing
# of its entire disk cache during construction. The result was discarded.
app_global_path = "app/src/main/kotlin/dev/meloda/fast/common/AppGlobal.kt"
app_global = read(app_global_path)
app_global = replace_once(
    app_global,
    """        get<NetworkObserver>().start()""",
    """        // Connectivity observation is non-critical for the first rendered frame.
        // Start it immediately after the first frame instead of doing it in Application.onCreate().
        android.view.Choreographer.getInstance().postFrameCallback {
            android.os.Handler(android.os.Looper.getMainLooper()).post {
                get<NetworkObserver>().start()
            }
        }""",
    "Defer network observer until first frame"
)
write(app_global_path, app_global)

# ImageLoader is declared in the Koin application module, not AppGlobal.
# Remove the discarded synchronous full-cache directory listing from its factory.
application_module_path = "app/src/main/kotlin/dev/meloda/fast/common/di/ApplicationModule.kt"
application_module = read(application_module_path)
application_module = replace_once(
    application_module,
    """.build()
            .also {
                it.diskCache?.directory?.toFile()?.listFiles()
            }""",
    """.build()""",
    "Remove synchronous unused Coil cache directory scan"
)
write(application_module_path, application_module)

# Draw the actual UI before creating notification channels or showing the
# Android 13+ permission dialog. The latter must not cover/delay initial UI.
activity_path = "app/src/main/kotlin/dev/meloda/fast/presentation/MainActivity.kt"
activity = read(activity_path)
# Remove the old fixed 1.4-second decorative overlay. It delayed every cold start
# even when the app was already ready; RootScreen now owns the real account-loading state.
old_splash_wrapper = """            CompositionLocalProvider(LocalLogger provides logger) {
                var showYagodkaSplash by remember { mutableStateOf(true) }
                LaunchedEffect(Unit) {
                    delay(1400)
                    showYagodkaSplash = false
                }
                Box(modifier = Modifier.fillMaxSize()) {
                    RootScreen(
                        toggleLongPollService = { enable, inBackground ->
                            toggleLongPollService(
                                enable = enable,
                                inBackground = inBackground
                                    ?: AppSettings.Experimental.longPollInBackground
                            )
                        },
                        toggleOnlineService = ::toggleOnlineService
                    )
                    if (showYagodkaSplash) {
                        YagodkaSplash()
                    }
                }
            }
"""
new_splash_wrapper = """            CompositionLocalProvider(LocalLogger provides logger) {
                RootScreen(
                    toggleLongPollService = { enable, inBackground ->
                        toggleLongPollService(
                            enable = enable,
                            inBackground = inBackground
                                ?: AppSettings.Experimental.longPollInBackground
                        )
                    },
                    toggleOnlineService = ::toggleOnlineService
                )
            }
"""
activity = replace_once(
    activity,
    old_splash_wrapper,
    new_splash_wrapper,
    "Remove fixed 1.4-second startup overlay"
)
activity = replace_once(
    activity,
    """        createNotificationChannels()
        requestNotificationPermissions()

        setContent {""",
    """        setContent {""",
    "Move notification setup out of pre-content startup"
)
activity = replace_once(
    activity,
    """            }
        }
    }

    private fun createNotificationChannels()""",
    """            }
        }

        val decorView = window.decorView
        val processStartedAtMs = android.os.Process.getStartElapsedRealtime()
        decorView.viewTreeObserver.addOnPreDrawListener(
            object : android.view.ViewTreeObserver.OnPreDrawListener {
                override fun onPreDraw(): Boolean {
                    if (decorView.viewTreeObserver.isAlive) {
                        decorView.viewTreeObserver.removeOnPreDrawListener(this)
                    }
                    decorView.post {
                        val firstFrameMs = android.os.SystemClock.elapsedRealtime() - processStartedAtMs
                        android.util.Log.i(
                            "YAGODKA_STARTUP",
                            "process_to_first_frame_ms=$firstFrameMs"
                        )
                        createNotificationChannels()
                        requestNotificationPermissions()
                    }
                    return true
                }
            }
        )
    }

    private fun createNotificationChannels()""",
    "Record first frame and defer notification setup"
)
write(activity_path, activity)

# MainViewModel resolves the persisted account on Dispatchers.IO. Previously
# RootScreen rendered nothing while that query completed; show a tiny native
# branded loading surface so the app responds immediately without guessing auth state.
root_path = "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
root_screen = read(root_path)
for line in (
    "import androidx.compose.ui.Alignment",
    "import androidx.compose.foundation.layout.Arrangement",
    "import androidx.compose.foundation.layout.Column",
    "import androidx.compose.material3.CircularProgressIndicator",
    "import androidx.compose.material3.MaterialTheme",
    "import androidx.compose.material3.Surface",
    "import androidx.compose.ui.unit.dp",
    "import androidx.compose.runtime.withFrameNanos",
):
    if line not in root_screen:
        package_end = root_screen.find("\n")
        root_screen = root_screen[:package_end + 1] + "\n" + line + root_screen[package_end + 1:]

root_screen = replace_once(
    root_screen,
    """            if (startDestination != null) {""",
    """            if (startDestination != null) {""",
    "Keep existing account-based start destination"
)
root_screen = replace_once(
    root_screen,
    """            }
        }
    }
}

fun NavController.navigateToMain()""",
    """            } else {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    Box(
                        modifier = Modifier.fillMaxSize(),
                        contentAlignment = Alignment.Center
                    ) {
                        Column(
                            horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.spacedBy(18.dp)
                        ) {
                            Text(
                                text = "YAGODKA NEXT",
                                style = MaterialTheme.typography.headlineSmall,
                                color = MaterialTheme.colorScheme.primary
                            )
                            CircularProgressIndicator(
                                color = MaterialTheme.colorScheme.primary,
                                strokeWidth = 2.dp
                            )
                        }
                    }
                }
            }
        }
    }
}

fun NavController.navigateToMain()""",
    "Render immediate startup surface while account state loads"
)
# Report fully drawn only after the real authenticated/guest navigation destination is composed.
root_screen = replace_once(
    root_screen,
    """            val startDestination by viewModel.startDestination.collectAsStateWithLifecycle()
            val isNeedToOpenAuth""",
    """            val startDestination by viewModel.startDestination.collectAsStateWithLifecycle()
            LaunchedEffect(startDestination) {
                if (startDestination != null) {
                    withFrameNanos { }
                    activity?.reportFullyDrawn()
                }
            }
            val isNeedToOpenAuth""",
    "Report fully drawn after the real start destination"
)
write(root_path, root_screen)

print("Cold-start pass applied: remove synchronous Coil cache scan, defer non-critical setup, draw startup surface immediately, and log process-to-first-frame.")
