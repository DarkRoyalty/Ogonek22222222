#!/usr/bin/env python3
"""Fix YAGODKA NEXT create-conversation picker contrast without changing behavior."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


screen = "feature/createchat/src/main/kotlin/dev/meloda/fast/convos/presentation/CreateChatScreen.kt"
item = "feature/createchat/src/main/kotlin/dev/meloda/fast/convos/presentation/CreateChatItem.kt"

patch(
    screen,
    '''                        Text(
                            text = stringResource(
                                id = if (screenState.isLoading) R.string.title_loading
                                else R.string.title_create_chat
                            ),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.headlineSmall
                        )
''',
    '''                        Text(
                            text = stringResource(
                                id = if (screenState.isLoading) R.string.title_loading
                                else R.string.title_create_chat
                            ),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            style = MaterialTheme.typography.headlineSmall,
                            color = Color(0xFFFFF7FF)
                        )
''',
    "create-chat title color"
)

patch(
    screen,
    '''                    colors = TextFieldDefaults.colors(
                        unfocusedIndicatorColor = Color.Transparent,
                        focusedIndicatorColor = Color.Transparent,
                    )
''',
    '''                    colors = TextFieldDefaults.colors(
                        focusedTextColor = Color(0xFFFFF7FF),
                        unfocusedTextColor = Color(0xFFFFF7FF),
                        disabledTextColor = Color(0xFFBFAFC5),
                        cursorColor = Color(0xFFFF8CDC),
                        focusedLabelColor = Color(0xFFFF8CDC),
                        unfocusedLabelColor = Color(0xFFD8C7DE),
                        focusedPlaceholderColor = Color(0xFFBFAFC5),
                        unfocusedPlaceholderColor = Color(0xFFBFAFC5),
                        focusedContainerColor = Color(0xFF1A101E),
                        unfocusedContainerColor = Color(0xFF1A101E),
                        unfocusedIndicatorColor = Color.Transparent,
                        focusedIndicatorColor = Color.Transparent,
                    )
''',
    "create-chat title field contrast"
)

patch(
    screen,
    '''                                image = friend.photo50,
                                userName = friend.firstName,
                                onCloseClick = {
''',
    '''                                image = friend.photo50,
                                userName = friend.firstName,
                                containerColor = Color(0xFF3A1836),
                                contentColor = Color(0xFFFFF7FF),
                                onCloseClick = {
''',
    "selected friend chip colors"
)

patch(
    item,
    "import androidx.compose.ui.graphics.ColorFilter\\n",
    "import androidx.compose.ui.graphics.Color\\nimport androidx.compose.ui.graphics.ColorFilter\\n",
    "friend row color import"
)

patch(
    item,
    '''            style = MaterialTheme.typography.headlineSmall.copy(fontSize = 20.sp),
            modifier = Modifier.weight(1f)
''',
    '''            style = MaterialTheme.typography.titleMedium.copy(
                fontSize = 16.sp,
                fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold
            ),
            color = Color(0xFFFFF7FF),
            modifier = Modifier.weight(1f)
''',
    "friend name contrast"
)

print("YAGODKA create-conversation picker contrast fixed: friend names, title, input and selected-user chips.")
