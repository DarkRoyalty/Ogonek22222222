#!/usr/bin/env python3
"""Connect VK voice-message waveforms to a lightweight MediaPlayer control."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
attachments = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/Attachments.kt"
source = attachments.read_text(encoding="utf-8")
old = """                    AudioMessage(
                        waveform = audioMessage.waveform
                            .let(::downsampleWaveform)
                            .let(::downsampleWaveform)
                            .let { amplifyWaveform(it, audioMessage.waveform.max()) }
                            .map(::WaveForm)
                            .toImmutableList(),
                        isPlaying = false,
                        onPlayClick = {}
                    )"""
new = """                    AudioMessage(
                        waveform = audioMessage.waveform
                            .let(::downsampleWaveform)
                            .let(::downsampleWaveform)
                            .let { amplifyWaveform(it, audioMessage.waveform.max()) }
                            .map(::WaveForm)
                            .toImmutableList(),
                        audioUrl = audioMessage.linkOgg.ifBlank { audioMessage.linkMp3 },
                        durationSeconds = audioMessage.duration
                    )"""
if source.count(old) != 1:
    raise RuntimeError("AudioMessage call anchor missing or ambiguous")
attachments.write_text(source.replace(old, new, 1), encoding="utf-8")

audio = root / "feature/messageshistory/src/main/kotlin/dev/meloda/fast/messageshistory/presentation/attachments/AudioMessage.kt"
audio.write_text(r'''package dev.meloda.fast.messageshistory.presentation.attachments

import android.media.MediaPlayer
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import dev.meloda.fast.ui.R
import dev.meloda.fast.ui.components.FastIconButton
import dev.meloda.fast.common.ImmutableList
import kotlinx.coroutines.delay

@Composable
fun AudioMessage(
    waveform: ImmutableList<WaveForm>,
    audioUrl: String,
    durationSeconds: Int,
    modifier: Modifier = Modifier,
    shape: Shape = RoundedCornerShape(22.dp),
    backgroundColor: Color = Color.White.copy(alpha = 0.07f),
    strokeWidth: Dp = 2.dp,
    spacer: Dp = 1.dp,
    strokeColor: Color = MaterialTheme.colorScheme.onPrimaryContainer,
) {
    val context = LocalContext.current
    var player by remember(audioUrl) { mutableStateOf<MediaPlayer?>(null) }
    var prepared by remember(audioUrl) { mutableStateOf(false) }
    var playing by remember(audioUrl) { mutableStateOf(false) }
    var failed by remember(audioUrl) { mutableStateOf(false) }
    var positionMs by remember(audioUrl) { mutableStateOf(0) }
    var totalMs by remember(audioUrl) { mutableStateOf(durationSeconds.coerceAtLeast(0) * 1_000) }

    DisposableEffect(audioUrl) {
        if (audioUrl.isBlank()) {
            failed = true
            onDispose { }
        } else {
            val media = MediaPlayer()
            player = media
            media.setOnPreparedListener {
                prepared = true
                totalMs = it.duration.coerceAtLeast(0)
            }
            media.setOnCompletionListener {
                playing = false
                positionMs = 0
                runCatching { it.seekTo(0) }
            }
            media.setOnErrorListener { _, _, _ ->
                failed = true
                prepared = false
                playing = false
                true
            }
            runCatching {
                media.setDataSource(audioUrl)
                media.prepareAsync()
            }.onFailure {
                failed = true
            }
            onDispose {
                playing = false
                player = null
                runCatching { media.stop() }
                runCatching { media.release() }
            }
        }
    }

    LaunchedEffect(playing, prepared, audioUrl) {
        while (playing && prepared) {
            player?.let { media ->
                positionMs = runCatching { media.currentPosition }.getOrDefault(positionMs)
            }
            delay(120)
        }
    }

    val progress = if (totalMs > 0) (positionMs.toFloat() / totalMs).coerceIn(0f, 1f) else 0f
    val playedColor = MaterialTheme.colorScheme.primary
    val remainingColor = strokeColor.copy(alpha = 0.52f)

    Box(
        modifier = modifier
            .shadow(12.dp, shape, ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73FF4DB8))
            .clip(shape)
            .background(
                Brush.verticalGradient(listOf(Color.White.copy(alpha = 0.06f), backgroundColor))
            )
            .border(1.dp, Color(0x29FF8CDC), shape)
            .height(66.dp)
            .widthIn(min = 220.dp)
            .padding(horizontal = 10.dp, vertical = 7.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically
        ) {
            FastIconButton(
                onClick = {
                    val media = player ?: return@FastIconButton
                    if (!prepared || failed) return@FastIconButton
                    runCatching {
                        if (playing) {
                            media.pause()
                            playing = false
                        } else {
                            if (positionMs >= totalMs && totalMs > 0) media.seekTo(0)
                            media.start()
                            playing = true
                        }
                    }.onFailure {
                        failed = true
                        playing = false
                    }
                },
                modifier = Modifier
                    .size(38.dp)
                    .shadow(12.dp, CircleShape, ambientColor = Color(0x73FF4DB8), spotColor = Color(0x73FF4DB8))
                    .clip(CircleShape)
                    .background(Brush.linearGradient(listOf(Color(0xFFFF4DB8), Color(0xFFB03AE0), Color(0xFF7A2BD9))))
                    .align(Alignment.CenterVertically)
            ) {
                Icon(
                    painter = painterResource(
                        if (playing) R.drawable.ic_pause_round_24
                        else R.drawable.ic_play_arrow_fill_round_24
                    ),
                    contentDescription = if (playing) "Пауза" else "Воспроизвести"
                )
            }

            Column(
                modifier = Modifier.weight(1f).padding(start = 9.dp),
                verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(2.dp)
            ) {
                Canvas(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(34.dp)
                        .pointerInput(totalMs, prepared, failed) {
                            detectTapGestures { tap ->
                                if (prepared && !failed && totalMs > 0) {
                                    val fraction = (tap.x / size.width).coerceIn(0f, 1f)
                                    val target = (totalMs * fraction).toInt()
                                    runCatching {
                                        player?.seekTo(target)
                                        positionMs = target
                                    }.onFailure {
                                        failed = true
                                        playing = false
                                    }
                                }
                            }
                        }
                ) {
                    if (waveform.isNotEmpty()) {
                        val step = size.width / waveform.size
                        waveform.forEachIndexed { index, form ->
                            val x = index * step + step / 2f
                            val amplitude = form.value.toFloat().coerceAtLeast(3f)
                            val half = (amplitude * 0.22f).coerceIn(2f, size.height / 2f)
                            drawLine(
                                color = if ((index + 1f) / waveform.size <= progress) playedColor else remainingColor,
                                start = Offset(x, size.height / 2f - half),
                                end = Offset(x, size.height / 2f + half),
                                strokeWidth = strokeWidth.toPx(),
                                cap = StrokeCap.Round
                            )
                        }
                    }
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        if (failed) "Недоступно" else if (playing || positionMs > 0) formatAudioTime(positionMs) else formatAudioTime(totalMs),
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onPrimaryContainer,
                        fontWeight = FontWeight.Medium
                    )
                    if (!prepared && !failed) {
                        Text("  Загрузка…", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onPrimaryContainer.copy(alpha = 0.7f))
                    }
                }
            }
        }
    }
}

private fun formatAudioTime(milliseconds: Int): String {
    val seconds = (milliseconds / 1_000).coerceAtLeast(0)
    return "%d:%02d".format(seconds / 60, seconds % 60)
}

data class WaveFormState(
    val lines: List<WaveForm>,
    val isPlaying: Boolean = false
)

data class WaveForm(
    val value: Int,
    val played: Boolean = false
)
''', encoding="utf-8")
print("VK voice messages now use the server waveform and a MediaPlayer-backed play/pause/progress state.")
