#!/usr/bin/env python3
"""YAGODKA NEXT friends: persistent important contacts on top of the existing VK search."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:100]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

item = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendItem.kt"
patch(item,
"""    onPhotoClicked: (url: String) -> Unit,
    onMessageClicked: (userid: Long) -> Unit
""",
"""    onPhotoClicked: (url: String) -> Unit,
    onMessageClicked: (userid: Long) -> Unit,
    isImportant: Boolean = false,
    onToggleImportant: (Long) -> Unit = {}
""")
patch(item,
"""        IconButton(
            onClick = {
                onMessageClicked(friend.userId)
            }
        ) {
""",
"""        Text(
            text = if (isImportant) "★" else "☆",
            color = if (isImportant) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
            style = MaterialTheme.typography.titleLarge,
            modifier = Modifier.clickable { onToggleImportant(friend.userId) }.padding(horizontal = 7.dp)
        )

        IconButton(
            onClick = {
                onMessageClicked(friend.userId)
            }
        ) {
""")

friends = "feature/friends/src/main/kotlin/dev/meloda/fast/friends/presentation/FriendsList.kt"
patch(friends,
"""import androidx.compose.ui.res.painterResource
""",
"""import androidx.compose.ui.res.painterResource
import androidx.compose.ui.platform.LocalContext
""")
patch(friends,
"""    val coroutineScope = rememberCoroutineScope()
    var searchQuery by remember { mutableStateOf("") }
""",
"""    val coroutineScope = rememberCoroutineScope()
    val context = LocalContext.current
    val preferences = remember(context) {
        context.getSharedPreferences("yagodka_friends_local", android.content.Context.MODE_PRIVATE)
    }
    var importantIds by remember {
        mutableStateOf(preferences.getStringSet("important_ids", emptySet())?.toSet().orEmpty())
    }
    LaunchedEffect(importantIds) {
        preferences.edit().putStringSet("important_ids", importantIds.toSet()).apply()
    }
    val toggleImportant: (Long) -> Unit = { id ->
        val key = id.toString()
        importantIds = if (key in importantIds) importantIds - key else importantIds + key
    }
    var searchQuery by remember { mutableStateOf("") }
""")
patch(friends,
"""    val filteredFriends = allFriends.filter { friend ->
        val fullName = "${friend.firstName} ${friend.lastName} ${friend.title}".trim()
        (searchQuery.isBlank() || fullName.contains(searchQuery.trim(), ignoreCase = true)) &&
            (!onlyOnline || friend.onlineStatus.isOnline())
    }

    LazyColumn(
""",
"""    val filteredFriends = allFriends.filter { friend ->
        val fullName = "${friend.firstName} ${friend.lastName} ${friend.title}".trim()
        (searchQuery.isBlank() || fullName.contains(searchQuery.trim(), ignoreCase = true)) &&
            (!onlyOnline || friend.onlineStatus.isOnline())
    }
    val importantFriends = filteredFriends.filter { it.userId.toString() in importantIds }
    val regularFriends = filteredFriends.filterNot { it.userId.toString() in importantIds }

    LazyColumn(
""")
patch(friends,
"""        items(
            items = filteredFriends,
            key = UiFriend::userId,
        ) { friend ->
            FriendItem(
                friend = friend,
                maxLines = maxLines,
                onPhotoClicked = onPhotoClicked,
                onMessageClicked = onMessageClicked
            )

            Spacer(modifier = Modifier.height(16.dp))
        }
""",
"""        if (importantFriends.isNotEmpty()) {
            item {
                Text(
                    "Важные",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 8.dp),
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                )
            }
            items(
                items = importantFriends,
                key = { "important_" + it.userId },
            ) { friend ->
                FriendItem(
                    friend = friend,
                    maxLines = maxLines,
                    onPhotoClicked = onPhotoClicked,
                    onMessageClicked = onMessageClicked,
                    isImportant = true,
                    onToggleImportant = toggleImportant
                )
                Spacer(modifier = Modifier.height(12.dp))
            }
        }

        item {
            Text(
                if (importantFriends.isEmpty()) "Все друзья" else "Остальные друзья",
                modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 8.dp),
                style = MaterialTheme.typography.titleMedium,
                fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
            )
        }

        items(
            items = regularFriends,
            key = UiFriend::userId,
        ) { friend ->
            FriendItem(
                friend = friend,
                maxLines = maxLines,
                onPhotoClicked = onPhotoClicked,
                onMessageClicked = onMessageClicked,
                isImportant = false,
                onToggleImportant = toggleImportant
            )

            Spacer(modifier = Modifier.height(16.dp))
        }
""")

# Use the canonical YAGODKA panel for every real VK friend row.
patch(friends,
"""import androidx.compose.ui.platform.LocalContext
""",
"""import androidx.compose.ui.platform.LocalContext
import dev.meloda.fast.ui.components.YagodkaPanel
""")
patch(friends,
"""                FriendItem(
                    friend = friend,
                    maxLines = maxLines,
                    onPhotoClicked = onPhotoClicked,
                    onMessageClicked = onMessageClicked,
                    isImportant = true,
                    onToggleImportant = toggleImportant
                )
                Spacer(modifier = Modifier.height(12.dp))
""",
"""                YagodkaPanel(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp),
                    contentPadding = PaddingValues(horizontal = 4.dp, vertical = 6.dp)
                ) {
                    FriendItem(
                        friend = friend,
                        maxLines = maxLines,
                        onPhotoClicked = onPhotoClicked,
                        onMessageClicked = onMessageClicked,
                        isImportant = true,
                        onToggleImportant = toggleImportant
                    )
                }
                Spacer(modifier = Modifier.height(10.dp))
""")
patch(friends,
"""            FriendItem(
                friend = friend,
                maxLines = maxLines,
                onPhotoClicked = onPhotoClicked,
                onMessageClicked = onMessageClicked,
                isImportant = false,
                onToggleImportant = toggleImportant
            )

            Spacer(modifier = Modifier.height(16.dp))
""",
"""            YagodkaPanel(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp),
                contentPadding = PaddingValues(horizontal = 4.dp, vertical = 6.dp)
            ) {
                FriendItem(
                    friend = friend,
                    maxLines = maxLines,
                    onPhotoClicked = onPhotoClicked,
                    onMessageClicked = onMessageClicked,
                    isImportant = false,
                    onToggleImportant = toggleImportant
                )
            }

            Spacer(modifier = Modifier.height(10.dp))
""")

print("Friends screen enhanced: existing VK search/online filters retained; important contacts persist locally.")
