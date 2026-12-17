#!/usr/bin/env python3
"""Yagodka NEXT visual refresh and voice-send diagnostics."""
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def rep(path: str, old: str, new: str) -> None:
    target = root / path
    content = target.read_text(encoding="utf-8")
    count = content.count(old)
    if count != 1:
        raise RuntimeError(f"{path}: expected exactly one anchor, found {count}: {old[:100]!r}")
    target.write_text(content.replace(old, new, 1), encoding="utf-8")

# A coherent plum / strawberry palette drives Material 3 surfaces and controls.
palette = "core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/ClassicColorScheme.kt"
colors = [
    ("Color(0xFF405F90)", "Color(0xFF9B456B)"),
    ("Color(0xFFD6E3FF)", "Color(0xFFFFD9E5)"),
    ("Color(0xFF001B3D)", "Color(0xFF3A1026)"),
    ("Color(0xFF555F71)", "Color(0xFF72566C)"),
    ("Color(0xFFDAE2F9)", "Color(0xFFF2DCEB)"),
    ("Color(0xFF121C2B)", "Color(0xFF321D30)"),
    ("Color(0xFF6F5575)", "Color(0xFFB36B8C)"),
    ("Color(0xFFF9D8FD)", "Color(0xFFFFE0EC)"),
    ("Color(0xFF28132F)", "Color(0xFF42182E)"),
    ("Color(0xFFF9F9FF)", "Color(0xFFFFF8FB)"),
    ("Color(0xFF191C20)", "Color(0xFF261923)"),
    ("Color(0xFFE0E2EC)", "Color(0xFFF0E1EA)"),
    ("Color(0xFF44474E)", "Color(0xFF66515F)"),
    ("Color(0xFFA9C7FF)", "Color(0xFFFFA9C6)"),
    ("Color(0xFF08305F)", "Color(0xFF40172C)"),
    ("Color(0xFF274777)", "Color(0xFF6E294B)"),
    ("Color(0xFFBDC7DC)", "Color(0xFFE0BFD0)"),
    ("Color(0xFF283141)", "Color(0xFF351D2D)"),
    ("Color(0xFF3E4758)", "Color(0xFF543348)"),
    ("Color(0xFFDCBCE1)", "Color(0xFFFFC1D8)"),
    ("Color(0xFF3F2845)", "Color(0xFF4A2035)"),
    ("Color(0xFF563E5C)", "Color(0xFF71354F)"),
    ("Color(0xFF111318)", "Color(0xFF130E16)"),
    ("Color(0xFFE2E2E9)", "Color(0xFFF6EAF0)"),
    ("Color(0xFFC4C6CF)", "Color(0xFFD8BFCB)"),
    ("Color(0xFF8E9099)", "Color(0xFFAA899A)"),
    ("Color(0xFF0C0E13)", "Color(0xFF0D0910)"),
    ("Color(0xFF1D2024)", "Color(0xFF241622)"),
    ("Color(0xFF282A2F)", "Color(0xFF30202D)"),
    ("Color(0xFF33353A)", "Color(0xFF3C2938)"),
]
file_path = root / palette
source = file_path.read_text(encoding="utf-8")
for old, new in colors:
    if old in source:
        source = source.replace(old, new, 1)
file_path.write_text(source, encoding="utf-8")

# Softer geometry for message cards.
bubble = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/MessageBubble.kt"
rep(bubble, "topStart = if (replyTitle == null) 24.dp else 0.dp,", "topStart = if (replyTitle == null) 22.dp else 0.dp,")
rep(bubble, "topEnd = if (replyTitle == null) 24.dp else 0.dp,", "topEnd = if (replyTitle == null) 22.dp else 0.dp,")

# The composer gets a quieter inset surface.
input_bar = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/InputBar.kt"
rep(input_bar,
    ".background(\n                        if (theme.enableBlur) Color.Transparent\n                        else MaterialTheme.colorScheme.surfaceColorAtElevation(5.dp)\n                    )",
    ".background(\n                        if (theme.enableBlur) Color.Transparent\n                        else MaterialTheme.colorScheme.surfaceColorAtElevation(3.dp)\n                    )")

# Keep VK's actual error code and message instead of a generic toast.
view_model = "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/MessagesHistoryViewModelImpl.kt"
rep(view_model,
    """                messagesUseCase.sendMessage(peerId, Random.nextInt().toLong(), null, null, listOf(audioMessage), null)
                    .listenValue(viewModelScope) { state ->
                        state.processState(any = {}, error = {
                            Toast.makeText(applicationContext, "VK не смог отправить голосовое сообщение", Toast.LENGTH_LONG).show()
                        }, success = { loadMessagesHistory() })
                    }
""",
    """                messagesUseCase.sendMessage(
                    peerId,
                    Random.nextInt(1, Int.MAX_VALUE).toLong(),
                    null,
                    null,
                    listOf(audioMessage),
                    null
                ).listenValue(viewModelScope) { state ->
                    state.processState(
                        any = {},
                        error = { sendError ->
                            val detail = when (sendError) {
                                is State.Error.ApiError ->
                                    "VK " + sendError.errorCode.code + ": " + sendError.errorMessage
                                State.Error.ConnectionError -> "Нет соединения с VK."
                                State.Error.UnknownError -> "VK вернул неизвестную ошибку."
                                State.Error.InternalError -> "Внутренняя ошибка приложения."
                                else -> "Не удалось отправить аудиосообщение."
                            }
                            Toast.makeText(
                                applicationContext,
                                "Голосовое не отправлено: " + detail,
                                Toast.LENGTH_LONG
                            ).show()
                        },
                        success = { loadMessagesHistory() }
                    )
                }
""")
print("Yagodka NEXT visual refresh and voice-send diagnostics applied.")
