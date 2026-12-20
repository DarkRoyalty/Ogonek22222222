#!/usr/bin/env python3
"""Replace the remaining stock conversation-list presentation with YAGODKA NEXT 2.0 surfaces."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def replace_once(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected exactly one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Conversation list: each real VK dialog becomes an individually surfaced glass row.
convo_item = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvoItem.kt"
item_path = root / convo_item
item_source = item_path.read_text(encoding="utf-8")
if "import androidx.compose.foundation.border\n" not in item_source:
    anchor = "import androidx.compose.foundation.background\n"
    if item_source.count(anchor) != 1:
        raise RuntimeError(f"{convo_item}: background import anchor missing or ambiguous")
    item_source = item_source.replace(anchor, anchor + "import androidx.compose.foundation.border\n", 1)
if "import androidx.compose.ui.text.font.FontWeight\n" not in item_source:
    anchor = "import androidx.compose.ui.text.style.TextOverflow\n"
    if item_source.count(anchor) != 1:
        raise RuntimeError(f"{convo_item}: typography import anchor missing or ambiguous")
    item_source = item_source.replace(anchor, anchor + "import androidx.compose.ui.text.font.FontWeight\n", 1)

box_anchor = """    Box(
        modifier = modifier
            .fillMaxWidth()
            .combinedClickable(
"""
box_replacement = """    Box(
        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 10.dp, vertical = 4.dp)
            .clip(RoundedCornerShape(24.dp))
            .background(MaterialTheme.colorScheme.surface.copy(alpha = 0.78f))
            .border(
                width = 1.dp,
                color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.38f),
                shape = RoundedCornerShape(24.dp)
            )
            .combinedClickable(
"""
if item_source.count(box_anchor) != 1:
    raise RuntimeError(f"{convo_item}: outer conversation row anchor missing or ambiguous")
item_source = item_source.replace(box_anchor, box_replacement, 1)

# Keep the VK unread/expanded signal, but make its tint an accent wash rather than a stock elevation fill.
item_source = item_source.replace(
    ".background(MaterialTheme.colorScheme.surfaceColorAtElevation(5.dp))",
    ".background(MaterialTheme.colorScheme.primary.copy(alpha = 0.075f))",
    1
)
# Reduce the stock list's large vertical rhythm while keeping touch targets comfortable.
item_source = item_source.replace(
    "Spacer(modifier = Modifier.height(8.dp))\n            Row(modifier = Modifier.fillMaxWidth())",
    "Spacer(modifier = Modifier.height(7.dp))\n            Row(modifier = Modifier.fillMaxWidth())",
    1
)
item_source = item_source.replace(
    "Spacer(modifier = Modifier.height(bottomSpacerHeight))",
    "Spacer(modifier = Modifier.height(bottomSpacerHeight))",
    1
)
item_path.write_text(item_source, encoding="utf-8")

# Conversation list toolbar: a two-level YAGODKA identity header replaces the stock title-only bar.
convos = "feature/convos/src/main/kotlin/dev/meloda/fast/convos/presentation/ConvosScreen.kt"
convos_path = root / convos
convos_source = convos_path.read_text(encoding="utf-8")
if "import androidx.compose.foundation.layout.Row\n" not in convos_source:
    row_anchor = "import androidx.compose.foundation.layout.Column\n"
    if convos_source.count(row_anchor) != 1:
        raise RuntimeError(f"{convos}: cannot place Row import")
    convos_source = convos_source.replace(row_anchor, row_anchor + "import androidx.compose.foundation.layout.Row\n", 1)
if "import androidx.compose.ui.unit.sp\n" not in convos_source:
    anchor = "import androidx.compose.ui.unit.dp\n"
    if convos_source.count(anchor) != 1:
        raise RuntimeError(f"{convos}: dp import anchor missing or ambiguous")
    convos_source = convos_source.replace(anchor, anchor + "import androidx.compose.ui.unit.sp\n", 1)
if "import androidx.compose.ui.text.font.FontWeight\n" not in convos_source:
    anchor = "import androidx.compose.ui.text.style.TextOverflow\n"
    if convos_source.count(anchor) != 1:
        raise RuntimeError(f"{convos}: typography import anchor missing or ambiguous")
    convos_source = convos_source.replace(anchor, anchor + "import androidx.compose.ui.text.font.FontWeight\n", 1)

if "YAGODKA NEXT  /  MESSAGES" not in convos_source:
    top_bar_start = convos_source.find("TopAppBar(")
    title_start = convos_source.find("title = {", top_bar_start)
    navigation_start = convos_source.find("navigationIcon = {", title_start)
    if top_bar_start < 0 or title_start < 0 or navigation_start < 0:
        raise RuntimeError(f"{convos}: cannot locate the top-bar title slot")
    title_line_start = convos_source.rfind("\n", 0, title_start) + 1
    navigation_line_start = convos_source.rfind("\n", 0, navigation_start) + 1
    title_indent = convos_source[title_line_start:title_start]
    title_replacement = f"""{title_indent}title = {{
{title_indent}    Column(verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(1.dp)) {{
{title_indent}        Text(
{title_indent}            text = if (isArchive) "ЛИЧНОЕ ПРОСТРАНСТВО  /  АРХИВ" else "YAGODKA NEXT  /  MESSAGES",
{title_indent}            color = MaterialTheme.colorScheme.primary,
{title_indent}            style = MaterialTheme.typography.labelSmall,
{title_indent}            fontWeight = FontWeight.ExtraBold,
{title_indent}            letterSpacing = 1.15.sp
{title_indent}        )
{title_indent}        Text(
{title_indent}            text = stringResource(
{title_indent}                id = when {{
{title_indent}                    networkState == NetworkState.DISCONNECTED -> R.string.title_no_network
{title_indent}                    screenState.isLoading -> R.string.title_loading
{title_indent}                    isArchive -> R.string.title_archive
{title_indent}                    else -> R.string.title_convos
{title_indent}                }}
{title_indent}            ),
{title_indent}            maxLines = 1,
{title_indent}            overflow = TextOverflow.Ellipsis,
{title_indent}            style = MaterialTheme.typography.titleLarge,
{title_indent}            fontWeight = FontWeight.Bold
{title_indent}        )
{title_indent}    }}
{title_indent}}},
"""
    convos_source = convos_source[:title_line_start] + title_replacement + convos_source[navigation_line_start:]

scaffold_anchor = """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        contentWindowInsets = WindowInsets.statusBars,
"""
scaffold_replacement = """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        containerColor = MaterialTheme.colorScheme.background,
        contentWindowInsets = WindowInsets.statusBars,
"""
if convos_source.count(scaffold_anchor) != 1:
    raise RuntimeError(f"{convos}: scaffold surface anchor missing or ambiguous")
convos_source = convos_source.replace(scaffold_anchor, scaffold_replacement, 1)
convos_path.write_text(convos_source, encoding="utf-8")


# Active conversation: add a compact product identity above the live VK dialog title.
chat_topbar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessagesHistoryTopBar.kt"
chat_path = root / chat_topbar
chat_source = chat_path.read_text(encoding="utf-8")
if "import androidx.compose.ui.unit.sp\n" not in chat_source:
    anchor = "import androidx.compose.ui.unit.dp\n"
    if chat_source.count(anchor) != 1:
        raise RuntimeError(f"{chat_topbar}: dp import anchor missing or ambiguous")
    chat_source = chat_source.replace(anchor, anchor + "import androidx.compose.ui.unit.sp\n", 1)

chat_title = """                Text(
                    modifier = Modifier.animateContentSize(),
                    text = title,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    style = MaterialTheme.typography.headlineSmall
                )
"""
chat_title_new = """                androidx.compose.foundation.layout.Column(
                    verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(1.dp)
                ) {
                    Text(
                        "YAGODKA NEXT  /  CONVERSATION",
                        color = MaterialTheme.colorScheme.primary,
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.ExtraBold,
                        letterSpacing = 1.05.sp,
                        maxLines = 1
                    )
                    Text(
                        modifier = Modifier.animateContentSize(),
                        text = title,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
                    )
                }
"""
if chat_source.count(chat_title) != 1:
    raise RuntimeError(f"{chat_topbar}: active dialog title anchor missing or ambiguous")
chat_source = chat_source.replace(chat_title, chat_title_new, 1)
chat_path.write_text(chat_source, encoding="utf-8")

# Friends: turn the live VK friend rows into compact, individually surfaced cards.
friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
friends_path = root / friends
friends_source = friends_path.read_text(encoding="utf-8")
for import_line, after in [
    ("import androidx.compose.foundation.shape.RoundedCornerShape\n", "import androidx.compose.foundation.layout.Column\n"),
    ("import androidx.compose.foundation.BorderStroke\n", "import androidx.compose.foundation.layout.Column\n"),
    ("import androidx.compose.material3.Surface\n", "import androidx.compose.material3.CircularProgressIndicator\n"),
    ("import androidx.compose.material3.MaterialTheme\n", "import androidx.compose.material3.CircularProgressIndicator\n"),
]:
    if import_line not in friends_source:
        if friends_source.count(after) != 1:
            raise RuntimeError(f"{friends}: import anchor missing or ambiguous: {after.strip()}")
        friends_source = friends_source.replace(after, after + import_line, 1)

friend_rows = [
    (
        """                FriendItem(
                    friend = friend,
                    maxLines = maxLines,
                    onPhotoClicked = onPhotoClicked,
                    onMessageClicked = onMessageClicked,
                    isImportant = true,
                    onToggleImportant = toggleImportant,
                    onProfileClicked = { selectedFriend = it }
                )
                Spacer(modifier = Modifier.height(12.dp))
""",
        12
    ),
    (
        """            FriendItem(
                friend = friend,
                maxLines = maxLines,
                onPhotoClicked = onPhotoClicked,
                onMessageClicked = onMessageClicked,
                isImportant = false,
                onToggleImportant = toggleImportant,
                onProfileClicked = { selectedFriend = it }
            )

            Spacer(modifier = Modifier.height(16.dp))
""",
        16
    ),
]
for friend_anchor, spacer in friend_rows:
    friend_replacement = f"""            Surface(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 12.dp),
                shape = RoundedCornerShape(22.dp),
                color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),
                border = BorderStroke(
                    1.dp,
                    MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.38f)
                )
            ) {{
                FriendItem(
                    friend = friend,
                    maxLines = maxLines,
                    onPhotoClicked = onPhotoClicked,
                    onMessageClicked = onMessageClicked,
                    isImportant = {str(spacer == 12).lower()},
                    onToggleImportant = toggleImportant,
                    onProfileClicked = {{ selectedFriend = it }}
                )
            }}

            Spacer(modifier = Modifier.height({spacer}.dp))
"""
    if friends_source.count(friend_anchor) == 1:
        friends_source = friends_source.replace(friend_anchor, friend_replacement, 1)
    else:
        print(f"{friends}: row already differs from the legacy template; keeping the live friend-row layout.")

friends_path.write_text(friends_source, encoding="utf-8")


# Settings: use the same branded title hierarchy as the rest of the new application shell.
settings = "feature/settings/src/main/kotlin/dev/meloda/fast/settings/presentation/SettingsScreen.kt"
settings_path = root / settings
settings_source = settings_path.read_text(encoding="utf-8")
for import_line, after in [
    ("import androidx.compose.foundation.layout.Arrangement\n", "import androidx.compose.foundation.layout.Spacer\n"),
    ("import androidx.compose.foundation.layout.Column\n", "import androidx.compose.foundation.layout.Spacer\n"),
    ("import androidx.compose.foundation.BorderStroke\n", "import androidx.compose.foundation.layout.Spacer\n"),
    ("import androidx.compose.material3.OutlinedTextField\n", "import androidx.compose.material3.Scaffold\n"),
    ("import androidx.compose.ui.graphics.Color\n", "import androidx.compose.ui.Modifier\n"),
    ("import androidx.compose.ui.unit.dp\n", "import androidx.compose.ui.Modifier\n"),
    ("import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n"),
]:
    if import_line not in settings_source:
        if settings_source.count(after) != 1:
            raise RuntimeError(f"{settings}: import anchor missing or ambiguous: {after.strip()}")
        settings_source = settings_source.replace(after, after + import_line, 1)
if "import androidx.compose.ui.text.font.FontWeight\n" not in settings_source:
    anchor = "import androidx.compose.ui.text.style.TextOverflow\n"
    if settings_source.count(anchor) != 1:
        raise RuntimeError(f"{settings}: typography import anchor missing or ambiguous")
    settings_source = settings_source.replace(anchor, anchor + "import androidx.compose.ui.text.font.FontWeight\n", 1)

if "YAGODKA NEXT  /  PERSONAL" not in settings_source:
    top_bar_start = settings_source.find("TopAppBar(")
    title_start = settings_source.find("title = {", top_bar_start)
    navigation_start = settings_source.find("navigationIcon = {", title_start)
    if top_bar_start < 0 or title_start < 0 or navigation_start < 0:
        raise RuntimeError(f"{settings}: cannot locate the top-bar title slot")
    title_line_start = settings_source.rfind("\n", 0, title_start) + 1
    navigation_line_start = settings_source.rfind("\n", 0, navigation_start) + 1
    title_indent = settings_source[title_line_start:title_start]
    title_replacement = f"""{title_indent}title = {{
{title_indent}    Column(verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(1.dp)) {{
{title_indent}        Text(
{title_indent}            "YAGODKA NEXT  /  PERSONAL",
{title_indent}            color = MaterialTheme.colorScheme.primary,
{title_indent}            style = MaterialTheme.typography.labelSmall,
{title_indent}            fontWeight = FontWeight.ExtraBold,
{title_indent}            letterSpacing = 1.15.sp
{title_indent}        )
{title_indent}        Text(
{title_indent}            text = stringResource(id = R.string.title_settings),
{title_indent}            maxLines = 1,
{title_indent}            overflow = TextOverflow.Ellipsis,
{title_indent}            style = MaterialTheme.typography.titleLarge,
{title_indent}            fontWeight = FontWeight.Bold
{title_indent}        )
{title_indent}    }}
{title_indent}}},
"""
    settings_source = settings_source[:title_line_start] + title_replacement + settings_source[navigation_line_start:]

settings_scaffold = """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        contentWindowInsets = WindowInsets.statusBars,
"""
settings_scaffold_new = """    Scaffold(
        modifier = Modifier.fillMaxSize(),
        containerColor = MaterialTheme.colorScheme.background,
        contentWindowInsets = WindowInsets.statusBars,
"""
if settings_source.count(settings_scaffold) != 1:
    raise RuntimeError(f"{settings}: scaffold surface anchor missing or ambiguous")
settings_source = settings_source.replace(settings_scaffold, settings_scaffold_new, 1)

for import_line, after in [
    ("import androidx.compose.foundation.shape.RoundedCornerShape\n", "import androidx.compose.foundation.layout.Spacer\n"),
    ("import androidx.compose.material3.Surface\n", "import androidx.compose.material3.Scaffold\n"),
]:
    if import_line not in settings_source:
        if settings_source.count(after) != 1:
            raise RuntimeError(f"{settings}: import anchor missing or ambiguous: {after.strip()}")
        settings_source = settings_source.replace(after, after + import_line, 1)

settings_rows = [
    (
        """                    is UiItem.TitleText -> {
                        TitleTextItem(
                            item = item,
                            onClick = onSettingsItemClicked,
                            onLongClick = onSettingsItemLongClicked
                        )
                    }
""",
        """                    is UiItem.TitleText -> {
                        Surface(
                            modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp),
                            shape = RoundedCornerShape(20.dp),
                            color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),
                            border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.34f))
                        ) {
                            TitleTextItem(
                                item = item,
                                onClick = onSettingsItemClicked,
                                onLongClick = onSettingsItemLongClicked
                            )
                        }
                    }
"""
    ),
    (
        """                    is UiItem.Switch -> {
                        SwitchItem(
                            item = item,
                            onClick = { onSettingsItemClicked(item.key) },
                            onLongClick = { onSettingsItemLongClicked(item.key) },
                            onChanged = { onSettingsItemValueChanged(item.key, it) }
                        )
                    }
""",
        """                    is UiItem.Switch -> {
                        Surface(
                            modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp),
                            shape = RoundedCornerShape(20.dp),
                            color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),
                            border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.34f))
                        ) {
                            SwitchItem(
                                item = item,
                                onClick = { onSettingsItemClicked(item.key) },
                                onLongClick = { onSettingsItemLongClicked(item.key) },
                                onChanged = { onSettingsItemValueChanged(item.key, it) }
                            )
                        }
                    }
"""
    ),
    (
        """                    is UiItem.TextField -> {
                        TextFieldItem(
                            item = item,
                            onClick = { onSettingsItemClicked(item.key) },
                            onLongClick = { onSettingsItemLongClicked(item.key) },
                            onChanged = { onSettingsItemValueChanged(item.key, it) }
                        )
                    }
""",
        """                    is UiItem.TextField -> {
                        Surface(
                            modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp),
                            shape = RoundedCornerShape(20.dp),
                            color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),
                            border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.34f))
                        ) {
                            TextFieldItem(
                                item = item,
                                onClick = { onSettingsItemClicked(item.key) },
                                onLongClick = { onSettingsItemLongClicked(item.key) },
                                onChanged = { onSettingsItemValueChanged(item.key, it) }
                            )
                        }
                    }
"""
    ),
    (
        """                    is UiItem.List<*> -> {
                        ListItem(
                            item = item,
                            onClick = { onSettingsItemClicked(item.key) },
                            onLongClick = { onSettingsItemLongClicked(item.key) },
                            onChanged = { onSettingsItemValueChanged(item.key, it) }
                        )
                    }
""",
        """                    is UiItem.List<*> -> {
                        Surface(
                            modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp),
                            shape = RoundedCornerShape(20.dp),
                            color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),
                            border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.34f))
                        ) {
                            ListItem(
                                item = item,
                                onClick = { onSettingsItemClicked(item.key) },
                                onLongClick = { onSettingsItemLongClicked(item.key) },
                                onChanged = { onSettingsItemValueChanged(item.key, it) }
                            )
                        }
                    }
"""
    )
]
for old_row, new_row in settings_rows:
    if settings_source.count(old_row) != 1:
        raise RuntimeError(f"{settings}: expected one settings row anchor, found {settings_source.count(old_row)}")
    settings_source = settings_source.replace(old_row, new_row, 1)

settings_path.write_text(settings_source, encoding="utf-8")


# The live profile counters use the shared authenticated VK Retrofit service.
profile_gradle_path = root / "feature/profile/build.gradle.kts"
profile_gradle = profile_gradle_path.read_text(encoding="utf-8")
for dependency in [
    "    implementation(projects.core.network)\n",
    "    implementation(libs.eithernet)\n",
    "    implementation(libs.koin.compose)\n"
]:
    if dependency.strip() not in profile_gradle:
        profile_gradle = profile_gradle.replace("dependencies {\n", "dependencies {\n" + dependency, 1)
profile_gradle_path.write_text(profile_gradle, encoding="utf-8")

# Profile: replace the legacy avatar-and-name placeholder with a complete VK identity page.
profile = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
profile_path = root / profile
profile_source = profile_path.read_text(encoding="utf-8")

profile_extra_imports = [
    "import androidx.compose.foundation.border\n",
    "import androidx.compose.foundation.verticalScroll\n",
    "import androidx.compose.foundation.layout.fillMaxSize\n",
    "import androidx.compose.foundation.layout.heightIn\n",
    "import androidx.compose.foundation.layout.calculateStartPadding\n",
    "import androidx.compose.foundation.layout.calculateEndPadding\n",
    "import androidx.compose.ui.unit.LayoutDirection\n",
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
    "import androidx.compose.material3.Button\n",
    "import androidx.compose.material3.Icon\n",
    "import androidx.compose.material3.IconButton\n",
    "import androidx.compose.material3.AlertDialog\n",
    "import androidx.compose.material3.TextButton\n",
    "import androidx.compose.material3.OutlinedTextField\n",
    "import androidx.compose.material3.OutlinedButton\n",
    "import androidx.compose.foundation.layout.PaddingValues\n",
    "import androidx.compose.runtime.rememberCoroutineScope\n",
    "import kotlinx.coroutines.launch\n",
    "import androidx.compose.ui.window.Dialog\n",
    "import java.text.SimpleDateFormat\n",
    "import java.util.Date\n",
    "import java.util.Locale\n",
    "import androidx.compose.ui.platform.LocalContext\n",
    "import android.content.Intent\n",
    "import android.net.Uri\n",
    "import androidx.compose.runtime.LaunchedEffect\n",
    "import androidx.compose.runtime.getValue\n",
    "import androidx.compose.runtime.mutableStateOf\n",
    "import androidx.compose.runtime.remember\n",
    "import androidx.compose.runtime.setValue\n",
    "import dev.meloda.fast.network.service.newsfeed.NewsfeedService\n",
    "import com.slack.eithernet.successOrElse\n",
    "import org.koin.compose.koinInject\n",
]
for import_line in profile_extra_imports:
    if import_line not in profile_source:
        anchor = "import androidx.compose.foundation.clickable\n"
        if profile_source.count(anchor) != 1:
            raise RuntimeError(f"{profile}: cannot place additional Compose imports")
        profile_source = profile_source.replace(anchor, anchor + import_line, 1)

profile_imports = [
    ("import androidx.compose.foundation.background\n", "import androidx.compose.foundation.clickable\n"),
    ("import androidx.compose.foundation.BorderStroke\n", "import androidx.compose.foundation.background\n"),
    ("import androidx.compose.foundation.shape.RoundedCornerShape\n", "import androidx.compose.foundation.shape.CircleShape\n"),
    ("import androidx.compose.foundation.layout.Arrangement\n", "import androidx.compose.foundation.layout.Box\n"),
    ("import androidx.compose.foundation.layout.fillMaxWidth\n", "import androidx.compose.foundation.layout.fillMaxSize\n"),
    ("import androidx.compose.ui.graphics.Brush\n", "import androidx.compose.ui.graphics.Color\n"),
    ("import androidx.compose.ui.text.font.FontWeight\n", "import androidx.compose.ui.unit.dp\n"),
    ("import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n"),
    ("import androidx.compose.material3.Surface\n", "import androidx.compose.material3.Scaffold\n"),
]
for import_line, after in profile_imports:
    if import_line not in profile_source:
        if profile_source.count(after) != 1:
            raise RuntimeError(f"{profile}: import anchor missing or ambiguous: {after.strip()}")
        profile_source = profile_source.replace(after, after + import_line, 1)

screen_start = profile_source.index("@OptIn(ExperimentalMaterial3Api::class)")
new_screen = """@Composable
private fun ProfileInfoRow(label: String, value: String?) {
    if (value.isNullOrBlank()) return
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(label, color = MaterialTheme.colorScheme.onSurfaceVariant,
            style = MaterialTheme.typography.bodyMedium)
        Spacer(modifier = Modifier.size(12.dp))
        Text(value, color = MaterialTheme.colorScheme.onSurface,
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.SemiBold, maxLines = 2)
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileScreen(
    screenState: ProfileScreenState = ProfileScreenState.EMPTY,
    onSettingsButtonClicked: () -> Unit = {},
    onPhotoClicked: (url: String) -> Unit = {}
) {
    val newsfeedService = koinInject<NewsfeedService>()
    var profileStats by remember(screenState.userId) { mutableStateOf<Map<String, Long?>>(emptyMap()) }
    var wallPosts by remember(screenState.userId) { mutableStateOf<List<Map<String, Any?>>>(emptyList()) }
    var statsLoading by remember(screenState.userId) { mutableStateOf(false) }
    var statsError by remember(screenState.userId) { mutableStateOf<String?>(null) }
    var wallLoading by remember(screenState.userId) { mutableStateOf(false) }
    var wallLoadingMore by remember(screenState.userId) { mutableStateOf(false) }
    var wallTotal by remember(screenState.userId) { mutableIntStateOf(0) }
    var wallOffset by remember(screenState.userId) { mutableIntStateOf(0) }
    var wallError by remember(screenState.userId) { mutableStateOf<String?>(null) }
    var selectedPost by remember(screenState.userId) { mutableStateOf<Map<String, Any?>?>(null) }
    var selectedImageUrls by remember { mutableStateOf<List<String>>(emptyList()) }
    var selectedImageIndex by remember { mutableStateOf(0) }
    var postComments by remember { mutableStateOf<List<Map<String, Any?>>>(emptyList()) }
    var totalPostComments by remember { mutableStateOf(0) }
    var loadingMoreComments by remember { mutableStateOf(false) }
    var commentProfiles by remember { mutableStateOf<List<Map<String, Any?>>>(emptyList()) }
    var commentsLoading by remember { mutableStateOf(false) }
    var commentsError by remember { mutableStateOf<String?>(null) }
    var commentDraft by remember { mutableStateOf("") }
    var replyToCommentId by remember { mutableStateOf<Long?>(null) }
    var replyToAuthor by remember { mutableStateOf<String?>(null) }
    var commentSending by remember { mutableStateOf(false) }
    var profileLikeStates by remember { mutableStateOf<Map<String, Boolean>>(emptyMap()) }
    var profileLikeCounts by remember { mutableStateOf<Map<String, Int>>(emptyMap()) }
    var likingItems by remember { mutableStateOf<Set<String>>(emptySet()) }
    var likeUsersTitle by remember { mutableStateOf("Кто оценил") }
    var likeUsers by remember { mutableStateOf<List<Map<String, Any?>>>(emptyList()) }
    var likeUsersLoading by remember { mutableStateOf(false) }
    var likeUsersError by remember { mutableStateOf<String?>(null) }
    var showLikeUsers by remember { mutableStateOf(false) }
    var profilePeopleTitle by remember { mutableStateOf("Друзья") }
    var profilePeopleQuery by remember { mutableStateOf("") }
    var profilePeopleKind by remember { mutableStateOf("friends") }
    var profilePeopleOwnerId by remember { mutableStateOf<Long?>(null) }
    var profilePeople by remember { mutableStateOf<List<Map<String, Any?>>>(emptyList()) }
    var profilePeopleTotal by remember { mutableStateOf(0) }
    var profilePeopleOffset by remember { mutableIntStateOf(0) }
    var profilePeopleLoading by remember { mutableStateOf(false) }
    var profilePeopleError by remember { mutableStateOf<String?>(null) }
    var showProfilePeople by remember { mutableStateOf(false) }
    var commentSendError by remember { mutableStateOf<String?>(null) }
    val profileScope = rememberCoroutineScope()
    val context = LocalContext.current

    fun loadProfilePeoplePage(reset: Boolean = false) {
        val ownerId = profilePeopleOwnerId ?: return
        if (profilePeopleLoading) return
        val requestOffset = if (reset) 0 else profilePeopleOffset
        profilePeopleLoading = true
        profilePeopleError = null
        profileScope.launch {
            val result = runCatching {
                val params = mapOf(
                    "user_id" to ownerId.toString(),
                    "count" to "1000",
                    "offset" to requestOffset.toString(),
                    "fields" to "photo_100,online,city",
                    "order" to "hints",
                    "extended" to "1"
                )
                val response = if (profilePeopleKind == "friends") {
                    newsfeedService.getProfileFriends(params)
                } else {
                    newsfeedService.getProfileFollowers(params)
                }.successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                val rawItems = response["items"] as? List<*> ?: emptyList<Any>()
                val users = rawItems.mapNotNull { raw ->
                    (raw as? Map<*, *>)?.entries?.associate { it.key.toString() to it.value }
                }
                (response["count"] as? Number)?.toInt()?.let { it to users } ?: (requestOffset + users.size to users)
            }
            result.onSuccess { (total, users) ->
                profilePeopleTotal = total
                profilePeople = if (reset) users else (profilePeople + users).distinctBy { it["id"] }
                profilePeopleOffset = requestOffset + users.size
                if (profilePeople.isEmpty()) {
                    profilePeopleError = "Список пуст или скрыт настройками приватности VK."
                } else if (users.isEmpty() && profilePeopleOffset < profilePeopleTotal) {
                    profilePeopleError = "VK не вернул следующую страницу списка."
                }
            }.onFailure {
                profilePeopleError = it.message ?: "Не удалось загрузить список из VK."
            }
            profilePeopleLoading = false
        }
    }

    fun openProfilePeople(kind: String, ownerId: Long) {
        profilePeopleTitle = if (kind == "friends") "Друзья" else "Подписчики"
        profilePeopleQuery = ""
        profilePeopleKind = kind
        profilePeopleOwnerId = ownerId
        profilePeople = emptyList()
        profilePeopleTotal = 0
        profilePeopleOffset = 0
        profilePeopleError = null
        showProfilePeople = true
        loadProfilePeoplePage(reset = true)
    }

    fun loadMoreWall() {
        val ownerId = screenState.userId ?: return
        if (wallLoadingMore || wallOffset >= wallTotal) return
        wallLoadingMore = true
        wallError = null
        profileScope.launch {
            val result = runCatching {
                val response = newsfeedService.getProfileWall(
                    mapOf("owner_id" to ownerId.toString(), "count" to "10", "offset" to wallOffset.toString(), "filter" to "owner")
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                val rawItems = response["items"] as? List<*> ?: emptyList<Any>()
                val page = rawItems.mapNotNull { raw ->
                    (raw as? Map<*, *>)?.entries?.associate { it.key.toString() to it.value }
                }
                (response["count"] as? Number)?.toInt()?.let { it to page } ?: (wallOffset + page.size to page)
            }
            result.onSuccess { (total, page) ->
                wallTotal = total
                wallPosts = (wallPosts + page).distinctBy { it["id"] }
                wallOffset += page.size
                if (page.isEmpty() && wallOffset < wallTotal) wallError = "VK не вернул следующую страницу записей."
            }.onFailure { wallError = it.message ?: "Не удалось загрузить следующие записи." }
            wallLoadingMore = false
        }
    }

    fun openLikeUsers(type: String, ownerId: Long, itemId: Long, title: String) {
        likeUsersTitle = title
        likeUsers = emptyList()
        likeUsersError = null
        likeUsersLoading = true
        showLikeUsers = true
        profileScope.launch {
            val result = runCatching {
                newsfeedService.getProfileLikeUsers(
                    mapOf(
                        "type" to type,
                        "owner_id" to ownerId.toString(),
                        "item_id" to itemId.toString(),
                        "count" to "100",
                        "extended" to "1"
                    )
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
            }
            result.onSuccess { response ->
                val profiles = response["profiles"] as? List<*> ?: emptyList<Any>()
                likeUsers = profiles.mapNotNull { raw ->
                    (raw as? Map<*, *>)?.entries?.associate { it.key.toString() to it.value }
                }
                if (likeUsers.isEmpty()) likeUsersError = "Пока никто не поставил отметку."
            }.onFailure {
                likeUsersError = it.message ?: "Не удалось загрузить список отметок."
            }
            likeUsersLoading = false
        }
    }

    LaunchedEffect(selectedPost) {
        val post = selectedPost
        if (post != null) {
            commentsLoading = true
            commentsError = null
            commentSendError = null
            commentDraft = ""
            replyToCommentId = null
            replyToAuthor = null
            val result = runCatching {
                val ownerId = (post["owner_id"] as? Number)?.toLong()
                    ?: screenState.userId ?: error("Не удалось определить автора записи")
                val postId = (post["id"] as? Number)?.toLong()
                    ?: error("Не удалось определить ID записи")
                val response = newsfeedService.getProfileWallComments(
                    mapOf("owner_id" to ownerId.toString(), "post_id" to postId.toString(),
                        "count" to "20", "sort" to "asc", "extended" to "1", "need_likes" to "1")
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                totalPostComments = (response["count"] as? Number)?.toInt() ?: 0
                val raw = response["items"] as? List<*> ?: emptyList<Any>()
                postComments = raw.mapNotNull { item ->
                    (item as? Map<*, *>)?.entries?.associate { it.key.toString() to it.value }
                }
                val rawProfiles = response["profiles"] as? List<*> ?: emptyList<Any>()
                commentProfiles = rawProfiles.mapNotNull { item ->
                    (item as? Map<*, *>)?.entries?.associate { it.key.toString() to it.value }
                }
            }
            commentsError = result.exceptionOrNull()?.message
            commentsLoading = false
        } else {
            postComments = emptyList()
            totalPostComments = 0
            loadingMoreComments = false
        }
    }

    LaunchedEffect(screenState.userId) {
        val ownerId = screenState.userId
        if (ownerId != null) {
            statsLoading = true
            statsError = null
            val countersAttempt = runCatching {
                val users = newsfeedService.getProfileCounters(
                    mapOf("user_ids" to ownerId.toString(), "fields" to "counters")
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                val counters = users.firstOrNull()?.get("counters") as? Map<*, *> ?: emptyMap<Any, Any>()
                listOf("friends", "photos", "videos", "audios", "followers", "groups")
                    .associateWith { key -> (counters[key] as? Number)?.toLong() }
            }
            wallLoading = true
            wallOffset = 0
            wallTotal = 0
            wallPosts = emptyList()
            val wallAttempt = runCatching {
                val wall = newsfeedService.getProfileWall(
                    mapOf("owner_id" to ownerId.toString(), "count" to "10", "offset" to "0", "filter" to "owner")
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                val rawItems = wall["items"] as? List<*> ?: emptyList<Any>()
                val page = rawItems.mapNotNull { raw ->
                    (raw as? Map<*, *>)?.entries?.associate { it.key.toString() to it.value }
                }
                wallTotal = (wall["count"] as? Number)?.toInt() ?: page.size
                wallPosts = page.distinctBy { it["id"] }
                wallOffset = page.size
                wallTotal.toLong()
            }
            profileStats = countersAttempt.getOrDefault(emptyMap()) +
                ("wall" to wallAttempt.getOrNull())
            statsError = countersAttempt.exceptionOrNull()?.message ?: wallAttempt.exceptionOrNull()?.message
            wallError = wallAttempt.exceptionOrNull()?.message
            wallLoading = false
            statsLoading = false
        }
    }

    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        topBar = {
            TopAppBar(
                title = {
                    Column(verticalArrangement = Arrangement.spacedBy(1.dp)) {
                        Text(
                            "YAGODKA NEXT  /  IDENTITY",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.ExtraBold,
                            letterSpacing = 1.1.sp
                        )
                        Text(
                            "Моя страница",
                            style = MaterialTheme.typography.titleLarge,
                            fontWeight = FontWeight.Bold
                        )
                    }
                },
                actions = {
                    IconButton(onClick = onSettingsButtonClicked) {
                        Icon(
                            painter = painterResource(R.drawable.ic_settings_round_24),
                            contentDescription = "Настройки"
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.background.copy(alpha = 0.84f)
                )
            )
        }
    ) { padding ->
        if (screenState.isLoading && screenState.fullName == null) {
            Box(
                modifier = Modifier.fillMaxSize().padding(padding),
                contentAlignment = Alignment.Center
            ) {
                CircularProgressIndicator()
            }
        } else {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(
                        start = padding.calculateStartPadding(LayoutDirection.Ltr),
                        top = padding.calculateTopPadding(),
                        end = padding.calculateEndPadding(LayoutDirection.Ltr),
                        bottom = padding.calculateBottomPadding()
                    )
                    .verticalScroll(androidx.compose.foundation.rememberScrollState())
                    .padding(horizontal = 16.dp)
                    .padding(bottom = 28.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(310.dp)
                ) {
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(188.dp)
                            .clip(RoundedCornerShape(30.dp))
                            .background(
                                Brush.linearGradient(
                                    listOf(
                                        MaterialTheme.colorScheme.primary,
                                        MaterialTheme.colorScheme.tertiary,
                                        MaterialTheme.colorScheme.secondary
                                    )
                                )
                            )
                            .padding(22.dp)
                    ) {
                        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text(
                                "YOUR SPACE",
                                color = Color.White.copy(alpha = 0.82f),
                                style = MaterialTheme.typography.labelMedium,
                                fontWeight = FontWeight.Bold,
                                letterSpacing = 2.sp
                            )
                            Text(
                                "Твоя страница.\nТвои правила.",
                                color = Color.White,
                                style = MaterialTheme.typography.headlineMedium,
                                fontWeight = FontWeight.Bold
                            )
                        }
                        Text(
                            "Y / N",
                            modifier = Modifier.align(Alignment.BottomEnd),
                            color = Color.White.copy(alpha = 0.55f),
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Black
                        )
                    }

                    Surface(
                        modifier = Modifier
                            .fillMaxWidth()
                            .align(Alignment.BottomCenter)
                            .padding(top = 72.dp),
                        shape = RoundedCornerShape(28.dp),
                        color = MaterialTheme.colorScheme.surface.copy(alpha = 0.88f),
                        border = BorderStroke(
                            1.dp,
                            MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.42f)
                        ),
                        shadowElevation = 5.dp
                    ) {
                        Column(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(start = 18.dp, end = 18.dp, top = 68.dp, bottom = 20.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.spacedBy(7.dp)
                        ) {
                            Text(
                                text = screenState.fullName.orEmpty().ifBlank { "Профиль VK" },
                                style = MaterialTheme.typography.headlineSmall,
                                fontWeight = FontWeight.Bold,
                                maxLines = 2
                            )
                            Text(
                                text = "ЛИЧНОЕ ПРОСТРАНСТВО",
                                color = MaterialTheme.colorScheme.primary,
                                style = MaterialTheme.typography.labelSmall,
                                fontWeight = FontWeight.Bold,
                                letterSpacing = 1.2.sp
                            )
                            Text(
                                "Профиль подключённого аккаунта VK",
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                style = MaterialTheme.typography.bodyMedium
                            )
                            Row(
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                if (screenState.userId != null) {
                                    Surface(
                                        shape = RoundedCornerShape(50),
                                        color = MaterialTheme.colorScheme.primaryContainer.copy(alpha = 0.72f)
                                    ) {
                                        Text(
                                            "VK ID  ${screenState.userId}",
                                            modifier = Modifier.padding(horizontal = 11.dp, vertical = 6.dp),
                                            color = MaterialTheme.colorScheme.onPrimaryContainer,
                                            style = MaterialTheme.typography.labelMedium,
                                            fontWeight = FontWeight.SemiBold
                                        )
                                    }
                                }
                                if (!screenState.onlineLabel.isNullOrBlank()) {
                                    Surface(
                                        shape = RoundedCornerShape(50),
                                        color = MaterialTheme.colorScheme.secondaryContainer.copy(alpha = 0.72f)
                                    ) {
                                        Text(
                                            screenState.onlineLabel.orEmpty(),
                                            modifier = Modifier.padding(horizontal = 11.dp, vertical = 6.dp),
                                            color = MaterialTheme.colorScheme.onSecondaryContainer,
                                            style = MaterialTheme.typography.labelMedium,
                                            fontWeight = FontWeight.SemiBold
                                        )
                                    }
                                }
                            }
                        }
                    }

                    AsyncImage(
                        modifier = Modifier
                            .align(Alignment.BottomCenter)
                            .padding(bottom = 142.dp)
                            .size(112.dp)
                            .clip(CircleShape)
                            .clickable(enabled = !screenState.avatarUrl.isNullOrBlank()) {
                                screenState.avatarUrl?.let(onPhotoClicked)
                            }
                            .background(MaterialTheme.colorScheme.surface)
                            .border(
                                width = 4.dp,
                                color = MaterialTheme.colorScheme.surface,
                                shape = CircleShape
                            ),
                        model = screenState.avatarUrl,
                        contentDescription = "Аватар профиля",
                        contentScale = ContentScale.Crop,
                        placeholder = painterResource(id = R.drawable.ic_account_circle_fill_round_24)
                    )
                }

                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(24.dp),
                    color = MaterialTheme.colorScheme.surface,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.38f))
                ) {
                    Column(
                        modifier = Modifier.padding(18.dp),
                        verticalArrangement = Arrangement.spacedBy(14.dp)
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                "СТАТИСТИКА VK",
                                color = MaterialTheme.colorScheme.primary,
                                style = MaterialTheme.typography.labelLarge,
                                fontWeight = FontWeight.Bold,
                                letterSpacing = 1.1.sp
                            )
                            if (statsLoading) CircularProgressIndicator(modifier = Modifier.size(18.dp), strokeWidth = 2.dp)
                        }
                        val statItems = listOf(
                            "Друзья" to "friends",
                            "Записи" to "wall",
                            "Фото" to "photos",
                            "Видео" to "videos",
                            "Аудио" to "audios",
                            "Подписчики" to "followers",
                            "Группы" to "groups"
                        )
                        statItems.chunked(2).forEach { rowItems ->
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(9.dp)
                            ) {
                                rowItems.forEach { (label, key) ->
                                    Surface(
                                        modifier = Modifier.weight(1f).clickable(
                                            enabled = key == "friends" || key == "followers"
                                        ) {
                                            screenState.userId?.let { openProfilePeople(key, it) }
                                        },
                                        color = MaterialTheme.colorScheme.surfaceVariant,
                                        shape = RoundedCornerShape(16.dp)
                                    ) {
                                        Column(
                                            modifier = Modifier.padding(horizontal = 12.dp, vertical = 13.dp),
                                            verticalArrangement = Arrangement.spacedBy(4.dp)
                                        ) {
                                            Text(
                                                profileStats[key]?.toString() ?: if (statsLoading) "…" else "—",
                                                style = MaterialTheme.typography.titleLarge,
                                                fontWeight = FontWeight.Bold
                                            )
                                            Text(label, style = MaterialTheme.typography.labelMedium,
                                                color = MaterialTheme.colorScheme.onSurfaceVariant)
                                        }
                                    }
                                }
                                if (rowItems.size == 1) Spacer(modifier = Modifier.weight(1f))
                            }
                        }
                        if (statsError != null) {
                            Text(
                                "Часть статистики недоступна через VK: " + statsError.orEmpty(),
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                style = MaterialTheme.typography.bodySmall
                            )
                        }
                        Text(
                            "Показатели загружаются напрямую из VK.",
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
                }

                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(24.dp),
                    color = MaterialTheme.colorScheme.surface,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.38f))
                ) {
                    Column(
                        modifier = Modifier.padding(18.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                                Text("МОЯ СТЕНА", color = MaterialTheme.colorScheme.primary,
                                    style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold)
                                Text("Последние записи из VK", color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    style = MaterialTheme.typography.bodySmall)
                            }
                            if (wallLoading) CircularProgressIndicator(modifier = Modifier.size(18.dp), strokeWidth = 2.dp)
                        }
                        if (wallPosts.isEmpty() && !wallLoading) {
                            Text(wallError?.let { "Не удалось загрузить стену: $it" } ?: "Пока нет доступных записей.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        wallPosts.forEach { post ->
                            val postText = post["text"] as? String
                            val likes = post["likes"] as? Map<*, *>
                            val comments = post["comments"] as? Map<*, *>
                            val reposts = post["reposts"] as? Map<*, *>
                            val likesCount = (likes?.get("count") as? Number)?.toLong()
                            val postLikeKey = "post_${post["id"]}"
                            val postLiked = profileLikeStates[postLikeKey]
                                ?: ((likes?.get("user_likes") as? Number)?.toInt() == 1)
                            val commentsCount = (comments?.get("count") as? Number)?.toLong()
                            val repostsCount = (reposts?.get("count") as? Number)?.toLong()
                            Surface(
                                modifier = Modifier.fillMaxWidth().clickable { selectedPost = post },
                                color = MaterialTheme.colorScheme.surfaceVariant,
                                shape = RoundedCornerShape(18.dp)
                            ) {
                                Column(modifier = Modifier.padding(14.dp),
                                    verticalArrangement = Arrangement.spacedBy(9.dp)) {
                                    val postDate = (post["date"] as? Number)?.toLong()
                                    val formattedDate = postDate?.let {
                                        SimpleDateFormat("d MMM yyyy, HH:mm", Locale("ru")).format(Date(it * 1000L))
                                    }
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Text("Вы", color = MaterialTheme.colorScheme.primary,
                                            style = MaterialTheme.typography.labelMedium,
                                            fontWeight = FontWeight.Bold)
                                        Text(formattedDate ?: "Дата не указана",
                                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                                            style = MaterialTheme.typography.labelSmall)
                                    }
                                    Text(postText?.takeIf { it.isNotBlank() } ?: "Запись без текста",
                                        style = MaterialTheme.typography.bodyMedium)
                                    val attachments = (post["attachments"] as? List<*>)?.mapNotNull { rawAttachment ->
                                        val attachment = rawAttachment as? Map<*, *> ?: return@mapNotNull null
                                        val type = attachment["type"] as? String ?: return@mapNotNull null
                                        val media = attachment[type] as? Map<*, *> ?: return@mapNotNull null
                                        val previewUrl = when (type) {
                                            "photo" -> {
                                                val sizes = media["sizes"] as? List<*>
                                                sizes?.mapNotNull { (it as? Map<*, *>)?.get("url") as? String }?.lastOrNull()
                                            }
                                            "video" -> {
                                                val images = media["image"] as? List<*>
                                                images?.mapNotNull { (it as? Map<*, *>)?.get("url") as? String }?.lastOrNull()
                                                    ?: media["photo_800"] as? String
                                            }
                                            else -> null
                                        }
                                        previewUrl?.let { type to it }
                                    }.orEmpty()
                                    attachments.forEach { (type, url) ->
                                        AsyncImage(
                                            model = url,
                                            contentDescription = if (type == "video") "Превью видео" else "Фотография в записи",
                                            contentScale = ContentScale.Crop,
                                            modifier = Modifier.fillMaxWidth()
                                                .height(190.dp)
                                                .clip(RoundedCornerShape(14.dp))
                                                .clickable(enabled = type == "photo") {
                                                    selectedImageUrls = attachments.filter { it.first == "photo" }.map { it.second }
                                                    selectedImageIndex = selectedImageUrls.indexOf(url).coerceAtLeast(0)
                                                }
                                        )
                                        if (type == "video") {
                                            Text("ВИДЕО", color = MaterialTheme.colorScheme.primary,
                                                style = MaterialTheme.typography.labelSmall,
                                                fontWeight = FontWeight.Bold)
                                        }
                                    }
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                            TextButton(
                                                onClick = {
                                                    val itemId = (post["id"] as? Number)?.toLong()
                                                    val postOwnerId = (post["owner_id"] as? Number)?.toLong()
                                                        ?: screenState.userId
                                                    if (itemId != null && postOwnerId != null && postLikeKey !in likingItems) {
                                                        profileScope.launch {
                                                            likingItems = likingItems + postLikeKey
                                                            val nextLiked = !postLiked
                                                            val result = runCatching {
                                                                val params = mapOf(
                                                                    "type" to "post",
                                                                    "owner_id" to postOwnerId.toString(),
                                                                    "item_id" to itemId.toString()
                                                                )
                                                                (if (nextLiked) newsfeedService.addProfileLike(params)
                                                                 else newsfeedService.deleteProfileLike(params))
                                                                    .successOrElse { throw IllegalStateException(it.toString()) }
                                                                    .requireResponse()
                                                            }
                                                            result.onSuccess { count ->
                                                                profileLikeStates = profileLikeStates + (postLikeKey to nextLiked)
                                                                profileLikeCounts = profileLikeCounts +
                                                                    (postLikeKey to ((count as? Number)?.toInt()
                                                                        ?: ((profileLikeCounts[postLikeKey]
                                                                            ?: likesCount?.toInt() ?: 0) +
                                                                            if (nextLiked) 1 else -1).coerceAtLeast(0)))
                                                            }
                                                            result.onFailure {
                                                                wallError = it.message ?: "Не удалось изменить отметку"
                                                            }
                                                            likingItems = likingItems - postLikeKey
                                                        }
                                                    }
                                                },
                                                enabled = postLikeKey !in likingItems,
                                                contentPadding = PaddingValues(horizontal = 4.dp, vertical = 0.dp)
                                            ) {
                                                Text(
                                                    (if (postLiked) "♥ " else "♡ ") +
                                                        (profileLikeCounts[postLikeKey] ?: likesCount?.toInt() ?: 0),
                                                    color = if (postLiked) MaterialTheme.colorScheme.primary
                                                        else MaterialTheme.colorScheme.onSurfaceVariant
                                                )
                                            }
                                            TextButton(
                                                enabled = ((post["id"] as? Number)?.toLong()) != null &&
                                                    ((post["owner_id"] as? Number)?.toLong() ?: screenState.userId) != null,
                                                onClick = {
                                                    val itemId = ((post["id"] as? Number)?.toLong())
                                                    val postOwnerId = (post["owner_id"] as? Number)?.toLong()
                                                        ?: screenState.userId
                                                    if (itemId != null && postOwnerId != null) {
                                                        openLikeUsers("post", postOwnerId, itemId, "Кто оценил запись")
                                                    }
                                                },
                                                contentPadding = PaddingValues(horizontal = 2.dp, vertical = 0.dp)
                                            ) { Text("Кто оценил") }
                                        Text("Комментарии " + (commentsCount?.toString() ?: "—"),
                                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                                            style = MaterialTheme.typography.labelMedium)
                                            Text("Репосты " + (repostsCount?.toString() ?: "—"),
                                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                                style = MaterialTheme.typography.labelMedium)
                                        }
                                        Text("Открыть", color = MaterialTheme.colorScheme.primary,
                                            style = MaterialTheme.typography.labelMedium,
                                            fontWeight = FontWeight.Bold)
                                    }
                                }
                            }
                        }
                        if (wallPosts.isNotEmpty()) {
                            Text("Показано " + wallPosts.size + " из " + wallTotal + " записей.",
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                style = MaterialTheme.typography.bodySmall)
                            if (wallOffset < wallTotal || wallLoadingMore) {
                                OutlinedButton(
                                    onClick = { loadMoreWall() },
                                    enabled = !wallLoadingMore,
                                    modifier = Modifier.fillMaxWidth()
                                ) {
                                    if (wallLoadingMore) CircularProgressIndicator(Modifier.size(18.dp), strokeWidth = 2.dp)
                                    else Text("Загрузить ещё записи")
                                }
                            }
                        }
                        if (!wallError.isNullOrBlank()) {
                            Text(wallError.orEmpty(), color = MaterialTheme.colorScheme.error,
                                style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }

                Surface(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(24.dp),
                    color = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f),
                    border = BorderStroke(
                        1.dp,
                        MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.38f)
                    )
                ) {
                    Column(
                        modifier = Modifier.padding(18.dp),
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        Text(
                            "ИНФОРМАЦИЯ ОБ АККАУНТЕ",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.ExtraBold,
                            letterSpacing = 1.2.sp
                        )
                        ProfileInfoRow("Имя", screenState.fullName)
                        ProfileInfoRow("VK ID", screenState.userId?.toString())
                        ProfileInfoRow("Дата рождения", screenState.birthday)
                        ProfileInfoRow("Статус", screenState.onlineLabel)
                        Text(
                            "Данные получены из подключённого профиля VK.",
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
                }

                Button(
                    modifier = Modifier.fillMaxWidth(),
                    onClick = onSettingsButtonClicked,
                    shape = RoundedCornerShape(18.dp)
                ) {
                    Icon(
                        painter = painterResource(R.drawable.ic_settings_round_24),
                        contentDescription = null
                    )
                    Spacer(modifier = Modifier.size(10.dp))
                    Text("Настройки аккаунта")
                }
            }
        }
    }

    selectedPost?.let { post ->
        val ownerId = (post["owner_id"] as? Number)?.toLong() ?: screenState.userId
        val postId = (post["id"] as? Number)?.toLong()
        AlertDialog(
            onDismissRequest = { selectedPost = null },
            title = { Text("Запись VK") },
            text = {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(max = 520.dp)
                        .verticalScroll(androidx.compose.foundation.rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Text((post["text"] as? String).orEmpty().ifBlank { "Запись без текста" })
                    if (commentsLoading) CircularProgressIndicator(modifier = Modifier.size(22.dp))
                    commentsError?.let {
                        Text("Комментарии недоступны: $it", color = MaterialTheme.colorScheme.error)
                    }
                    if (postComments.isEmpty() && !commentsLoading && commentsError == null) {
                        Text("Комментариев пока нет или VK не вернул их.")
                    }
                    postComments.forEach { comment ->
                        val commentId = (comment["id"] as? Number)?.toLong()
                        val commentLikeKey = "comment_${commentId}"
                        val commentLikes = comment["likes"] as? Map<*, *>
                        val commentLiked = profileLikeStates[commentLikeKey]
                            ?: ((commentLikes?.get("user_likes") as? Number)?.toInt() == 1)
                        val fromId = (comment["from_id"] as? Number)?.toLong()
                        val parentCommentId = (comment["reply_to_comment"] as? Number)?.toLong()
                        val parentComment = parentCommentId?.let { parentId ->
                            postComments.firstOrNull {
                                (it["id"] as? Number)?.toLong() == parentId
                            }
                        }
                        val parentAuthorId = (parentComment?.get("from_id") as? Number)?.toLong()
                        val parentProfile = parentAuthorId?.let { parentId ->
                            commentProfiles.firstOrNull {
                                (it["id"] as? Number)?.toLong() == parentId
                            }
                        }
                        val parentAuthor = listOfNotNull(
                            parentProfile?.get("first_name"), parentProfile?.get("last_name")
                        ).joinToString(" ").ifBlank {
                            parentAuthorId?.let { "VK ID $it" } ?: "комментарию"
                        }
                        val profile = commentProfiles.firstOrNull {
                            (it["id"] as? Number)?.toLong() == fromId
                        }
                        val author = listOfNotNull(profile?.get("first_name"), profile?.get("last_name"))
                            .joinToString(" ").ifBlank {
                                fromId?.let { "VK ID $it" } ?: "Пользователь VK"
                            }
                        val avatarUrl = profile?.get("photo_100") as? String
                            ?: profile?.get("photo_50") as? String
                        val commentDate = (comment["date"] as? Number)?.toLong()?.let {
                            SimpleDateFormat("d MMM, HH:mm", Locale("ru")).format(Date(it * 1000L))
                        }
                        Surface(
                            modifier = Modifier.padding(start = if (parentCommentId != null) 18.dp else 0.dp),
                            color = MaterialTheme.colorScheme.surfaceVariant.copy(
                                alpha = if (parentCommentId != null) 0.42f else 0.58f
                            ),
                            shape = RoundedCornerShape(16.dp)
                        ) {
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(12.dp),
                                horizontalArrangement = Arrangement.spacedBy(10.dp),
                                verticalAlignment = Alignment.Top
                            ) {
                                if (!avatarUrl.isNullOrBlank()) {
                                    AsyncImage(
                                        model = avatarUrl,
                                        contentDescription = "Аватар $author",
                                        contentScale = ContentScale.Crop,
                                        modifier = Modifier.size(42.dp).clip(CircleShape)
                                    )
                                } else {
                                    Surface(
                                        modifier = Modifier.size(42.dp),
                                        shape = CircleShape,
                                        color = MaterialTheme.colorScheme.primaryContainer
                                    ) {
                                        Box(contentAlignment = Alignment.Center) {
                                            Text(author.take(1).uppercase(),
                                                color = MaterialTheme.colorScheme.onPrimaryContainer,
                                                fontWeight = FontWeight.Bold)
                                        }
                                    }
                                }
                                Column(
                                    modifier = Modifier.weight(1f),
                                    verticalArrangement = Arrangement.spacedBy(4.dp)
                                ) {
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Text(author, fontWeight = FontWeight.SemiBold,
                                            style = MaterialTheme.typography.labelLarge,
                                            modifier = Modifier.weight(1f))
                                        commentDate?.let {
                                            Text(it, color = MaterialTheme.colorScheme.onSurfaceVariant,
                                                style = MaterialTheme.typography.labelSmall)
                                        }
                                    }
                                    if (parentCommentId != null) {
                                        Text(
                                            "↳ Ответ $parentAuthor",
                                            style = MaterialTheme.typography.labelSmall,
                                            color = MaterialTheme.colorScheme.primary
                                        )
                                    }
                                    Text((comment["text"] as? String).orEmpty(),
                                        style = MaterialTheme.typography.bodyMedium)
                                    TextButton(
                                        onClick = {
                                            if (commentId != null && ownerId != null && commentLikeKey !in likingItems) {
                                                profileScope.launch {
                                                    likingItems = likingItems + commentLikeKey
                                                    val nextLiked = !commentLiked
                                                    val result = runCatching {
                                                        val params = mapOf(
                                                            "type" to "comment",
                                                            "owner_id" to ownerId.toString(),
                                                            "item_id" to commentId.toString()
                                                        )
                                                        (if (nextLiked) newsfeedService.addProfileLike(params)
                                                         else newsfeedService.deleteProfileLike(params))
                                                            .successOrElse { throw IllegalStateException(it.toString()) }
                                                            .requireResponse()
                                                    }
                                                    result.onSuccess { count ->
                                                        profileLikeStates = profileLikeStates + (commentLikeKey to nextLiked)
                                                        profileLikeCounts = profileLikeCounts +
                                                            (commentLikeKey to ((count as? Number)?.toInt()
                                                                ?: ((profileLikeCounts[commentLikeKey]
                                                                    ?: (commentLikes?.get("count") as? Number)?.toInt() ?: 0) +
                                                                    if (nextLiked) 1 else -1).coerceAtLeast(0)))
                                                    }
                                                    result.onFailure {
                                                        commentSendError = it.message ?: "Не удалось изменить отметку"
                                                    }
                                                    likingItems = likingItems - commentLikeKey
                                                }
                                            }
                                        },
                                        enabled = commentId != null && commentLikeKey !in likingItems,
                                        contentPadding = PaddingValues(horizontal = 4.dp, vertical = 0.dp)
                                    ) {
                                        Text(
                                            (if (commentLiked) "♥ " else "♡ ") +
                                                (profileLikeCounts[commentLikeKey]
                                                    ?: (commentLikes?.get("count") as? Number)?.toInt() ?: 0),
                                            color = if (commentLiked) MaterialTheme.colorScheme.primary
                                                else MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                    TextButton(
                                        enabled = commentId != null && ownerId != null,
                                        onClick = {
                                            if (commentId != null && ownerId != null) {
                                                openLikeUsers("comment", ownerId, commentId, "Кто оценил комментарий")
                                            }
                                        },
                                        contentPadding = PaddingValues(horizontal = 2.dp, vertical = 0.dp)
                                    ) { Text("Кто оценил") }
                                    TextButton(
                                        onClick = {
                                            replyToCommentId = (comment["id"] as? Number)?.toLong()
                                            replyToAuthor = author
                                        },
                                        contentPadding = PaddingValues(horizontal = 0.dp, vertical = 0.dp)
                                    ) { Text("Ответить") }
                                }
                            }
                        }
                    }
                    if (postComments.size < totalPostComments) {
                        OutlinedButton(
                            onClick = {
                                if (!loadingMoreComments && ownerId != null && postId != null) {
                                    profileScope.launch {
                                        loadingMoreComments = true
                                        val moreResult = runCatching {
                                            val response = newsfeedService.getProfileWallComments(
                                                mapOf(
                                                    "owner_id" to ownerId.toString(),
                                                    "post_id" to postId.toString(),
                                                    "count" to "20",
                                                    "offset" to postComments.size.toString(),
                                                    "sort" to "asc",
                                                    "extended" to "1", "need_likes" to "1"
                                                )
                                            ).successOrElse { throw IllegalStateException(it.toString()) }
                                                .requireResponse()
                                            val rawItems = response["items"] as? List<*> ?: emptyList<Any>()
                                            val moreComments = rawItems.mapNotNull { item ->
                                                (item as? Map<*, *>)?.entries?.associate {
                                                    it.key.toString() to it.value
                                                }
                                            }
                                            val rawProfiles = response["profiles"] as? List<*> ?: emptyList<Any>()
                                            val moreProfiles = rawProfiles.mapNotNull { item ->
                                                (item as? Map<*, *>)?.entries?.associate {
                                                    it.key.toString() to it.value
                                                }
                                            }
                                            postComments = (postComments + moreComments)
                                                .distinctBy { it["id"] }
                                            commentProfiles = (commentProfiles + moreProfiles)
                                                .distinctBy { it["id"] }
                                        }
                                        moreResult.onFailure {
                                            commentsError = it.message ?: "Не удалось загрузить комментарии"
                                        }
                                        loadingMoreComments = false
                                    }
                                }
                            },
                            enabled = !loadingMoreComments && !commentsLoading && !commentSending,
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            if (loadingMoreComments) {
                                CircularProgressIndicator(modifier = Modifier.size(18.dp),
                                    strokeWidth = 2.dp)
                            } else {
                                Text("Загрузить ещё (${(totalPostComments - postComments.size).coerceAtLeast(0)})")
                            }
                        }
                    }
                    if (commentSendError != null) {
                        Text(commentSendError.orEmpty(), color = MaterialTheme.colorScheme.error,
                            style = MaterialTheme.typography.bodySmall)
                    }
                    replyToAuthor?.let { target ->
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text("Ответ для $target", style = MaterialTheme.typography.labelMedium,
                                color = MaterialTheme.colorScheme.primary)
                            TextButton(onClick = {
                                replyToCommentId = null
                                replyToAuthor = null
                            }) { Text("Отмена") }
                        }
                    }
                    OutlinedTextField(
                        value = commentDraft,
                        onValueChange = { commentDraft = it; commentSendError = null },
                        modifier = Modifier.fillMaxWidth(),
                        enabled = !commentSending,
                        label = { Text(if (replyToCommentId != null) "Ваш ответ" else "Ваш комментарий") },
                        maxLines = 4
                    )
                    Button(
                        onClick = {
                            val message = commentDraft.trim()
                            if (message.isNotEmpty() && ownerId != null && postId != null) {
                                profileScope.launch {
                                    commentSending = true
                                    commentSendError = null
                                    val sendResult = runCatching {
                                        val commentParams = mutableMapOf(
                                            "owner_id" to ownerId.toString(),
                                            "post_id" to postId.toString(),
                                            "message" to message
                                        )
                                        replyToCommentId?.let {
                                            commentParams["reply_to_comment"] = it.toString()
                                        }
                                        newsfeedService.createProfileWallComment(commentParams)
                                            .successOrElse { throw IllegalStateException(it.toString()) }
                                            .requireResponse()
                                        val refreshed = newsfeedService.getProfileWallComments(
                                            mapOf("owner_id" to ownerId.toString(),
                                                "post_id" to postId.toString(),
                                                "count" to maxOf(20, postComments.size).toString(),
                                                "sort" to "asc", "extended" to "1", "need_likes" to "1")
                                        ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                                        totalPostComments = (refreshed["count"] as? Number)?.toInt() ?: totalPostComments
                                        val rawItems = refreshed["items"] as? List<*> ?: emptyList<Any>()
                                        postComments = rawItems.mapNotNull { item ->
                                            (item as? Map<*, *>)?.entries?.associate { it.key.toString() to it.value }
                                        }
                                        val rawProfiles = refreshed["profiles"] as? List<*> ?: emptyList<Any>()
                                        commentProfiles = rawProfiles.mapNotNull { item ->
                                            (item as? Map<*, *>)?.entries?.associate { it.key.toString() to it.value }
                                        }
                                    }
                                    sendResult.onSuccess {
                                        commentDraft = ""
                                        replyToCommentId = null
                                        replyToAuthor = null
                                    }
                                    sendResult.onFailure { commentSendError = it.message ?: "Не удалось отправить комментарий" }
                                    commentSending = false
                                }
                            }
                        },
                        enabled = commentDraft.isNotBlank() && !commentSending,
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        if (commentSending) {
                            CircularProgressIndicator(modifier = Modifier.size(18.dp),
                                color = MaterialTheme.colorScheme.onPrimary, strokeWidth = 2.dp)
                        } else {
                            Text("Отправить комментарий")
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    if (ownerId != null && postId != null) {
                        val url = "https://vk.com/wall" + ownerId + "_" + postId
                        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
                    }
                }) { Text("Открыть в VK") }
            },
            dismissButton = {
                TextButton(onClick = { selectedPost = null }) { Text("Закрыть") }
            }
        )
    }

    if (showProfilePeople) {
        AlertDialog(
            onDismissRequest = { showProfilePeople = false },
            title = { Text(profilePeopleTitle) },
            text = {
                Column(
                    modifier = Modifier.fillMaxWidth()
                        .heightIn(max = 440.dp)
                        .verticalScroll(androidx.compose.foundation.rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    if (profilePeopleLoading) {
                        CircularProgressIndicator(modifier = Modifier.size(24.dp))
                    }
                    profilePeopleError?.let {
                        Text(it, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    Text(
                        "Загружено ${profilePeople.size} из ${profilePeopleTotal}",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.labelSmall
                    )
                    OutlinedTextField(
                        value = profilePeopleQuery,
                        onValueChange = { profilePeopleQuery = it },
                        modifier = Modifier.fillMaxWidth(),
                        singleLine = true,
                        label = { Text("Поиск по имени или VK ID") },
                        placeholder = { Text("Начни вводить имя…") }
                    )
                    val filteredProfilePeople = profilePeople.filter { user ->
                        val firstName = user["first_name"] as? String ?: ""
                        val lastName = user["last_name"] as? String ?: ""
                        val userId = (user["id"] as? Number)?.toString() ?: ""
                        val searchable = "$firstName $lastName $userId"
                        searchable.contains(profilePeopleQuery.trim(), ignoreCase = true)
                    }
                    if (filteredProfilePeople.isEmpty() && profilePeople.isNotEmpty()) {
                        Text(
                            "По запросу ничего не найдено.",
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
                    filteredProfilePeople.forEach { user ->
                        val userId = (user["id"] as? Number)?.toLong()
                        val name = listOf(
                            user["first_name"] as? String ?: "",
                            user["last_name"] as? String ?: ""
                        ).filter { it.isNotBlank() }.joinToString(" ").ifBlank { "Пользователь VK" }
                        Row(
                            modifier = Modifier.fillMaxWidth().clickable(enabled = userId != null) {
                                userId?.let { id ->
                                    context.startActivity(
                                        Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/id$id"))
                                    )
                                }
                            }.padding(vertical = 5.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(12.dp)
                        ) {
                            AsyncImage(
                                model = user["photo_100"] as? String,
                                contentDescription = "Аватар $name",
                                modifier = Modifier.size(44.dp).clip(CircleShape),
                                contentScale = ContentScale.Crop
                            )
                            Column(modifier = Modifier.weight(1f)) {
                                Text(name, style = MaterialTheme.typography.bodyLarge,
                                    fontWeight = FontWeight.SemiBold)
                                userId?.let { Text("VK ID $it", style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant) }
                                Text("Открыть профиль", style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.primary)
                            }
                            Text("↗", color = MaterialTheme.colorScheme.primary)
                        }
                    }
                    if (profilePeople.size < profilePeopleTotal) {
                        OutlinedButton(
                            onClick = { loadProfilePeoplePage() },
                            enabled = !profilePeopleLoading,
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Text(if (profilePeopleLoading) "Загрузка…" else "Загрузить ещё")
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { showProfilePeople = false }) { Text("Закрыть") }
            }
        )
    }

    if (showLikeUsers) {
        AlertDialog(
            onDismissRequest = { showLikeUsers = false },
            title = { Text(likeUsersTitle) },
            text = {
                Column(
                    modifier = Modifier.fillMaxWidth()
                        .heightIn(max = 420.dp)
                        .verticalScroll(androidx.compose.foundation.rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    if (likeUsersLoading) {
                        CircularProgressIndicator(modifier = Modifier.size(24.dp))
                    }
                    likeUsersError?.let {
                        Text(it, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    likeUsers.forEach { user ->
                        val firstName = user["first_name"] as? String ?: ""
                        val lastName = user["last_name"] as? String ?: ""
                        val fullName = listOf(firstName, lastName).filter { it.isNotBlank() }.joinToString(" ")
                            .ifBlank { "Пользователь VK" }
                        val likedUserId = (user["id"] as? Number)?.toLong()
                        Row(
                            modifier = Modifier.fillMaxWidth()
                                .clickable(enabled = likedUserId != null) {
                                    likedUserId?.let { id ->
                                        context.startActivity(
                                            Intent(Intent.ACTION_VIEW, Uri.parse("https://vk.com/id$id"))
                                        )
                                    }
                                },
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            AsyncImage(
                                model = user["photo_100"] as? String ?: user["photo_50"] as? String,
                                contentDescription = null,
                                contentScale = ContentScale.Crop,
                                modifier = Modifier.size(40.dp).clip(CircleShape)
                            )
                            Column(modifier = Modifier.weight(1f)) {
                                Text(fullName, style = MaterialTheme.typography.bodyMedium,
                                    fontWeight = FontWeight.SemiBold)
                                likedUserId?.let {
                                    Text("VK ID $it", style = MaterialTheme.typography.labelSmall,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                                Text(
                                    "Открыть профиль",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.primary
                                )
                            }
                            Text("↗", color = MaterialTheme.colorScheme.primary)
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { showLikeUsers = false }) { Text("Закрыть") }
            }
        )
    }

    if (selectedImageUrls.isNotEmpty()) {
        val safeImageIndex = selectedImageIndex.coerceIn(0, selectedImageUrls.lastIndex)
        Dialog(onDismissRequest = { selectedImageUrls = emptyList() }) {
            Surface(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(20.dp),
                color = MaterialTheme.colorScheme.surface
            ) {
                Column(
                    modifier = Modifier.padding(12.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    AsyncImage(
                        model = selectedImageUrls[safeImageIndex],
                        contentDescription = "Фотография ${safeImageIndex + 1} из ${selectedImageUrls.size}",
                        contentScale = ContentScale.Fit,
                        modifier = Modifier.fillMaxWidth().heightIn(max = 560.dp)
                    )
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        TextButton(
                            enabled = safeImageIndex > 0,
                            onClick = { selectedImageIndex = (safeImageIndex - 1).coerceAtLeast(0) }
                        ) { Text("Назад") }
                        Text(
                            "${safeImageIndex + 1} / ${selectedImageUrls.size}",
                            style = MaterialTheme.typography.labelMedium
                        )
                        TextButton(
                            enabled = safeImageIndex < selectedImageUrls.lastIndex,
                            onClick = {
                                selectedImageIndex = (safeImageIndex + 1).coerceAtMost(selectedImageUrls.lastIndex)
                            }
                        ) { Text("Далее") }
                    }
                    TextButton(
                        onClick = { selectedImageUrls = emptyList() },
                        modifier = Modifier.align(Alignment.End)
                    ) { Text("Закрыть") }
                }
            }
        }
    }
}"""
profile_source = profile_source[:screen_start] + new_screen + "\n"
profile_path.write_text(profile_source, encoding="utf-8")


# Final compile-safety pass for generated screen imports.
def ensure_import(relative: str, import_line: str, anchor: str) -> None:
    target_path = root / relative
    target_source = target_path.read_text(encoding="utf-8")
    if import_line not in target_source:
        if target_source.count(anchor) != 1:
            raise RuntimeError(f"{relative}: cannot place import {import_line.strip()}")
        target_source = target_source.replace(anchor, anchor + import_line, 1)
        target_path.write_text(target_source, encoding="utf-8")

main_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/MainScreen.kt"
ensure_import(main_screen, "import androidx.navigation.compose.composable\n", "import androidx.navigation.compose.NavHost\n")

discovery_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
ensure_import(discovery_screen, "import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n")

editor_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaEditorScreen.kt"
ensure_import(editor_screen, "import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n")

story_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaStoryStudioScreen.kt"
ensure_import(story_screen, "import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n")

video_screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaVideoStudioScreen.kt"
ensure_import(video_screen, "import androidx.compose.ui.text.font.FontWeight\n", "import androidx.compose.ui.Modifier\n")
ensure_import(video_screen, "import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n")

print("YAGODKA NEXT 2.0 full surface pass installed: profile, VK conversations, active chat, friends and settings use the new branded interface.")

# The approved violet palette must be applied after every other design script. It is chained here
# because this is the last design step in the workflow, so the workflow file itself stays unchanged.
import subprocess

subprocess.run(
    [sys.executable, str(Path(__file__).with_name("prepare-yagodka-next-violet-theme.py")), str(root)],
    check=True,
)

# Install shared Compose primitives only after the final palette has been applied.
subprocess.run(
    [sys.executable, str(Path(__file__).with_name("prepare-yagodka-components.py")), str(root)],
    check=True,
)
