#!/usr/bin/env python3
"""Render existing VK call attachments as read-only history cards; no VK API calls."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(
            f"{relative}: expected exactly one anchor, found {count}: {old[:120]!r}"
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


attachments = (
    "feature/messageshistory/src/main/kotlin/dev/meloda/fast/"
    "messageshistory/presentation/attachments/Attachments.kt"
)

patch(attachments, "import androidx.compose.foundation.layout.Box\n", """import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.width
""")
patch(attachments, "import androidx.compose.foundation.shape.CircleShape\n",
      "import androidx.compose.foundation.shape.CircleShape\nimport androidx.compose.foundation.shape.RoundedCornerShape\n")
patch(attachments, "import androidx.compose.material3.MaterialTheme\n",
      "import androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.Surface\n")
patch(attachments, "import androidx.compose.ui.Modifier\n",
      "import androidx.compose.ui.Modifier\nimport androidx.compose.ui.Alignment\n")
patch(attachments, "import dev.meloda.fast.model.api.domain.VkAudioDomain\n", """import dev.meloda.fast.data.UserConfig
import dev.meloda.fast.model.api.domain.VkCallDomain
import dev.meloda.fast.model.api.domain.VkGroupCallDomain
import dev.meloda.fast.model.api.domain.VkAudioDomain
""")
patch(attachments, "import dev.meloda.fast.common.ImmutableList\n", """import dev.meloda.fast.common.ImmutableList
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
""")
patch(attachments, """            when (attachment.type) {
                AttachmentType.AUDIO -> {
""", """            when (attachment.type) {
                AttachmentType.CALL -> {
                    CallHistory(
                        item = attachment as VkCallDomain,
                        currentUserId = UserConfig.userId
                    )
                }

                AttachmentType.GROUP_CALL_IN_PROGRESS -> {
                    GroupCallHistory(
                        item = attachment as VkGroupCallDomain,
                        currentUserId = UserConfig.userId
                    )
                }

                AttachmentType.AUDIO -> {
""")

path = root / attachments
source = path.read_text(encoding="utf-8")
anchor = "fun VkAttachment.asUiPhoto(): UiPreview {"
if source.count(anchor) != 1:
    raise RuntimeError(f"{attachments}: expected one asUiPhoto insertion point")

components = r"""
@Composable
private fun CallHistory(
    item: VkCallDomain,
    currentUserId: Long
) {
    val isOutgoing = currentUserId > 0L && item.initiatorId == currentUserId
    val isIncoming = currentUserId > 0L && item.receiverId == currentUserId
    val title = when {
        isOutgoing -> "Исходящий звонок"
        isIncoming -> "Входящий звонок"
        else -> "Звонок"
    }
    val mediaLabel = if (item.isVideo) "Видеозвонок" else "Аудиозвонок"
    val dateTime = remember(item.time) {
        if (item.time > 0) {
            SimpleDateFormat("d MMM yyyy, HH:mm", Locale.getDefault())
                .format(Date(item.time.toLong() * 1000L))
        } else {
            null
        }
    }
    val duration = remember(item.duration) { formatCallDuration(item.duration) }
    val stateLabel = remember(item.state) { formatCallState(item.state) }

    Surface(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 4.dp),
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.72f),
        tonalElevation = 1.dp
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Surface(
                modifier = Modifier.size(38.dp),
                shape = CircleShape,
                color = MaterialTheme.colorScheme.primary.copy(alpha = 0.16f)
            ) {
                Box(contentAlignment = Alignment.Center) {
                    Text(
                        text = when {
                            isOutgoing -> "↗"
                            isIncoming -> "↙"
                            else -> "☎"
                        },
                        color = MaterialTheme.colorScheme.primary,
                        style = MaterialTheme.typography.titleMedium
                    )
                }
            }
            Spacer(modifier = Modifier.width(10.dp))
            Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(title, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                Text(
                    mediaLabel,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                val metadata = listOfNotNull(stateLabel, dateTime, duration)
                if (metadata.isNotEmpty()) {
                    Text(
                        metadata.joinToString(" · "),
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
        }
    }
}

@Composable
private fun GroupCallHistory(
    item: VkGroupCallDomain,
    currentUserId: Long
) {
    val initiatorLabel = when {
        item.initiatorId <= 0L -> null
        currentUserId > 0L && item.initiatorId == currentUserId -> "Инициатор: вы"
        else -> "Инициатор: VK ID ${item.initiatorId}"
    }

    Surface(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 4.dp),
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.72f),
        tonalElevation = 1.dp
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Surface(
                modifier = Modifier.size(38.dp),
                shape = CircleShape,
                color = MaterialTheme.colorScheme.primary.copy(alpha = 0.16f)
            ) {
                Box(contentAlignment = Alignment.Center) {
                    Text("◉", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.titleMedium)
                }
            }
            Spacer(modifier = Modifier.width(10.dp))
            Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text("Групповой звонок", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
                if (initiatorLabel != null) {
                    Text(
                        initiatorLabel,
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
        }
    }
}

private fun formatCallDuration(durationSeconds: Int): String? {
    if (durationSeconds <= 0) return null
    val hours = durationSeconds / 3600
    val minutes = (durationSeconds % 3600) / 60
    val seconds = durationSeconds % 60
    return if (hours > 0) "%d:%02d:%02d".format(hours, minutes, seconds)
    else "%d:%02d".format(minutes, seconds)
}

private fun formatCallState(state: String): String? {
    val value = state.trim()
    if (value.isEmpty()) return null
    return when (value.lowercase(Locale.ROOT)) {
        "reached" -> "Состоялся"
        "missed" -> "Пропущен"
        "cancelled", "canceled" -> "Отменён"
        "rejected", "declined" -> "Отклонён"
        "timeout", "no_answer" -> "Нет ответа"
        "active" -> "В процессе"
        else -> value
    }
}

"""
path.write_text(source.replace(anchor, components + anchor, 1), encoding="utf-8")
print("Read-only call history cards generated from existing VkCallDomain/VkGroupCallDomain fields.")
