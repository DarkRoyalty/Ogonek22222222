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


# Profile: replace the legacy avatar-and-name placeholder with a complete VK identity page.
profile = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
profile_path = root / profile
profile_source = profile_path.read_text(encoding="utf-8")

profile_extra_imports = [
    "import androidx.compose.foundation.border\n",
    "import androidx.compose.foundation.verticalScroll\n",
    "import androidx.compose.foundation.layout.fillMaxSize\n",
    "import androidx.compose.foundation.layout.calculateStartPadding\n",
    "import androidx.compose.foundation.layout.calculateEndPadding\n",
    "import androidx.compose.ui.unit.LayoutDirection\n",
    "import androidx.compose.foundation.shape.RoundedCornerShape\n",
    "import androidx.compose.material3.Button\n",
    "import androidx.compose.material3.Icon\n",
    "import androidx.compose.material3.IconButton\n",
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
new_screen = """@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileScreen(
    screenState: ProfileScreenState = ProfileScreenState.EMPTY,
    onSettingsButtonClicked: () -> Unit = {},
    onPhotoClicked: (url: String) -> Unit = {}
) {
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
                                "Твоя страница.\\nТвои правила.",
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
                            "ТВОЙ АККАУНТ",
                            color = MaterialTheme.colorScheme.primary,
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.ExtraBold,
                            letterSpacing = 1.2.sp
                        )
                        Text(
                            screenState.fullName.orEmpty().ifBlank { "Имя не загружено" },
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.SemiBold
                        )
                        Text(
                            "Аватар и имя отображаются из подключённого профиля VK. Здесь нет выдуманных данных или демонстрационной статистики.",
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            style = MaterialTheme.typography.bodyMedium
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
