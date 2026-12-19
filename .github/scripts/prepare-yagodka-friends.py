#!/usr/bin/env python3
"""YAGODKA NEXT friends screen: local search, important friends and compact stats."""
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
patch(item, "import androidx.compose.foundation.clickable\n",
"""import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
""")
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
patch(friends, "import androidx.compose.foundation.layout.Column\n",
"""import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.clickable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
""")
patch(friends, "import kotlinx.coroutines.launch\n",
"""import kotlinx.coroutines.launch
import androidx.compose.runtime.LaunchedEffect
""")
# Avoid duplicate LaunchedEffect import if it already existed.
p = root / friends
s = p.read_text(encoding="utf-8")
s = s.replace("import androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.LaunchedEffect\n",
              "import androidx.compose.runtime.LaunchedEffect\n")
p.write_text(s, encoding="utf-8")

patch(friends,
"""    val coroutineScope = rememberCoroutineScope()

    LazyColumn(
""",
"""    val coroutineScope = rememberCoroutineScope()
    val context = LocalContext.current
    val preferences = remember(context) { context.getSharedPreferences("yagodka_friends_local", android.content.Context.MODE_PRIVATE) }
    var searchText by remember { mutableStateOf("") }
    var importantIds by remember {
        mutableStateOf(preferences.getStringSet("important_ids", emptySet())?.toSet().orEmpty())
    }
    LaunchedEffect(importantIds) {
        preferences.edit().putStringSet("important_ids", importantIds.toSet()).apply()
    }
    val matchingFriends = uiFriends.toList().filter {
        searchText.isBlank() || it.title.contains(searchText.trim(), ignoreCase = true)
    }
    val importantFriends = matchingFriends.filter { it.userId.toString() in importantIds }
    val regularFriends = matchingFriends.filterNot { it.userId.toString() in importantIds }
    val toggleImportant: (Long) -> Unit = { id ->
        val key = id.toString()
        importantIds = if (key in importantIds) importantIds - key else importantIds + key
    }

    LazyColumn(
""")
patch(friends,
"""        item {
            Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
            Spacer(modifier = Modifier.height(16.dp))
        }

        items(
            items = uiFriends.toList(),
""",
"""        item {
            Spacer(modifier = Modifier.height(padding.calculateTopPadding()))
            Spacer(modifier = Modifier.height(12.dp))
            Text(
                "Друзья",
                modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp),
                style = MaterialTheme.typography.headlineMedium,
                fontWeight = FontWeight.Bold
            )
            OutlinedTextField(
                value = searchText,
                onValueChange = { searchText = it },
                modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 12.dp),
                singleLine = true,
                shape = RoundedCornerShape(16.dp),
                placeholder = { Text("Поиск друзей") }
            )
            Surface(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                shape = RoundedCornerShape(18.dp),
                color = MaterialTheme.colorScheme.surfaceVariant
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 13.dp),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text(matchingFriends.size.toString(), style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                        Text("НАЙДЕНО", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    Column(verticalArrangement = Arrangement.spacedBy(2.dp), horizontalAlignment = Alignment.End) {
                        Text(matchingFriends.count { it.onlineStatus.isOnline() }.toString(), style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.primary)
                        Text("В СЕТИ", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }
            Spacer(modifier = Modifier.height(16.dp))
        }

        if (importantFriends.isNotEmpty()) {
            item {
                Text(
                    "Важные",
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 6.dp),
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold
                )
            }
            items(importantFriends, key = { "important_" + it.userId }) { friend ->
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
                modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 6.dp),
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold
            )
        }

        items(
            items = regularFriends,
""")
patch(friends,
"""                onMessageClicked = onMessageClicked
            )
""",
"""                onMessageClicked = onMessageClicked,
                isImportant = false,
                onToggleImportant = toggleImportant
            )
""")
print("Friends screen enhanced: searchable real friend list, persistent local important list, and online/count summary.")
