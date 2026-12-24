#!/usr/bin/env python3
"""Move YAGODKA Tools Hub to the root NavHost shared by Settings and Services."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# This migration belongs to the retired Fast Messenger RootScreen navigation.
# The canonical YAGODKA app uses MainActivity navigation; do not partially
# rewrite nested legacy screens when the old root host is absent.
legacy_targets = [
    "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt",
    "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt",
    "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaToolsScreen.kt",
]
missing_legacy_targets = [path for path in legacy_targets if not (root / path).is_file()]
if missing_legacy_targets:
    print(
        "Skipping legacy Tools root-navigation migration; "
        "Fast Messenger navigation sources are incomplete: "
        + ", ".join(missing_legacy_targets)
    )
    sys.exit(0)


def read(relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise RuntimeError(f"Missing generated Kotlin source: {relative}")
    return path.read_text(encoding="utf-8")


def write(relative: str, source: str) -> None:
    (root / relative).write_text(source, encoding="utf-8")


def replace_once(source: str, old: str, new: str, label: str, expected: int = 1) -> str:
    count = source.count(old)
    if count == 0 and new in source:
        return source
    if count != expected:
        raise RuntimeError(f"{label}: expected {expected} anchor(s), found {count}")
    return source.replace(old, new)


# MainGraph forwards a callback from RootScreen into the nested MainScreen.
graph_path = "app/src/main/kotlin/dev/meloda/fast/navigation/MainGraph.kt"
graph = read(graph_path)
graph = replace_once(
    graph,
    "    onNavigateToCreateChat: () -> Unit\n",
    "    onNavigateToCreateChat: () -> Unit,\n    onOpenProfile: (Long) -> Unit,\n    onOpenTools: () -> Unit\n",
    "MainGraph tools callback parameter"
)
graph = replace_once(
    graph,
    "            onNavigateToCreateChat = onNavigateToCreateChat\n",
    "            onNavigateToCreateChat = onNavigateToCreateChat,\n            onOpenProfile = onOpenProfile,\n            onOpenTools = onOpenTools\n",
    "MainGraph tools callback forwarding"
)
write(graph_path, graph)

# MainScreen must not register the Tools route in its private nested NavHost.
main_path = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
main = read(main_path)
main = replace_once(
    main,
    "    onNavigateToCreateChat: () -> Unit = {},\n    onOpenProfile: (Long) -> Unit = {}\n",
    "    onNavigateToCreateChat: () -> Unit = {},\n    onOpenProfile: (Long) -> Unit = {},\n    onOpenTools: () -> Unit = {}\n",
    "MainScreen tools callback parameter"
)
tools_route = '''                        composable("yagodka_tools") {
                            YagodkaToolsScreen()
                        }
'''
if tools_route in main:
    main = main.replace(tools_route, "", 1)
elif 'composable("yagodka_tools")' in main:
    raise RuntimeError("Unexpected nested Tools route shape; refusing unsafe removal")
main = replace_once(
    main,
    """                            YagodkaSystemsScreen(
                                onOpenSettings = onSettingsButtonClicked
                            )""",
    """                            YagodkaSystemsScreen(
                                onOpenSettings = onSettingsButtonClicked,
                                onOpenTools = onOpenTools
                            )""",
    "Services callback forwarding"
)
main = replace_once(
    main,
    'navController.navigate("yagodka_tools") { launchSingleTop = true }',
    "onOpenTools()",
    "Drawer Tools navigation",
    expected=2
)
write(main_path, main)

# Services uses the root callback rather than its nested NavController.
services_path = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaSystemsScreen.kt"
services = read(services_path)
services = replace_once(
    services,
    "fun YagodkaSystemsScreen(\n    onOpenSettings: () -> Unit = {}\n)",
    "fun YagodkaSystemsScreen(\n    onOpenSettings: () -> Unit = {},\n    onOpenTools: () -> Unit = {}\n)",
    "Services tools callback parameter"
)
services = replace_once(
    services,
    'YagodkaServiceTile("Ещё", "›", Color(0xFF302637), Color(0xFF1C1521), { navController?.navigate("yagodka_tools") }, round = true)',
    'YagodkaServiceTile("Ещё", "›", Color(0xFF302637), Color(0xFF1C1521), onOpenTools, round = true)',
    "Services More tile callback"
)
write(services_path, services)

# Register Tools at the root graph. SettingsScreen already reads this root
# LocalNavController; the Services callback now reaches the same controller.
root_path = "app/src/main/kotlin/dev/meloda/fast/presentation/RootScreen.kt"
root_screen = read(root_path)
if "import androidx.navigation.compose.composable\n" not in root_screen:
    root_screen = replace_once(
        root_screen,
        "import androidx.navigation.compose.NavHost\n",
        "import androidx.navigation.compose.NavHost\nimport androidx.navigation.compose.composable\n",
        "RootScreen composable import"
    )
root_screen = replace_once(
    root_screen,
    """                                onNavigateToCreateChat = navController::navigateToCreateChat,
                            )""",
    """                                onNavigateToCreateChat = navController::navigateToCreateChat,
                                onOpenProfile = { userId -> navController.navigate("profile/$userId") },
                                onOpenTools = {
                                    navController.navigate("yagodka_tools") { launchSingleTop = true }
                                }
                            )""",
    "RootScreen MainGraph tools callback"
)
root_screen = replace_once(
    root_screen,
    "                            languagePickerScreen(onBack = navController::navigateUp)",
    """                            composable("yagodka_tools") {
                                YagodkaToolsScreen()
                            }

                            languagePickerScreen(onBack = navController::navigateUp)""",
    "Root NavHost Tools destination"
)
write(root_path, root_screen)

# Add an explicit back affordance. The LocalNavController here is the root
# controller because this screen is now hosted by RootScreen.
tools_path = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaToolsScreen.kt"
tools = read(tools_path)
back_item = '''        item {
            androidx.compose.material3.TextButton(
                onClick = { navController?.popBackStack() }
            ) {
                Text("‹  Назад")
            }
        }
'''
tools = replace_once(
    tools,
    """        item {
            Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {""",
    back_item + """        item {
            Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {""",
    "Tools Hub back navigation affordance"
)
write(tools_path, tools)

# Fail immediately if a later generator reintroduces the nested registration
# or leaves a Settings/Services entry wired to the nested controller.
if 'composable("yagodka_tools")' in main:
    raise RuntimeError("Tools route is still registered in nested MainScreen NavHost")
if 'navController?.navigate("yagodka_tools")' in services:
    raise RuntimeError("Services still navigates to Tools through the nested NavController")
if 'composable("yagodka_tools")' not in root_screen:
    raise RuntimeError("Tools route is not registered in the root NavHost")
if 'navController.navigate("yagodka_tools")' not in root_screen:
    raise RuntimeError("Root Tools callback is not wired")

print("YAGODKA Tools Hub registered once in RootScreen NavHost; Settings, Services and drawer use the root route.")
