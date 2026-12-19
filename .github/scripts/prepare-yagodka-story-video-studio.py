#!/usr/bin/env python3
"""Install original YAGODKA NEXT Story Studio and local Video Studio screens."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def patch(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one anchor, found {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

presentation = root / "app/src/main/kotlin/dev/meloda/fast/presentation"
presentation.mkdir(parents=True, exist_ok=True)

story = r'''package dev.meloda.fast.presentation

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas as AndroidCanvas
import android.graphics.Color as AndroidColor
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.Typeface
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import java.io.File
import java.io.FileOutputStream

private val storyBackgrounds = listOf("#24132F", "#401B35", "#182B42", "#26352B")
private val storyStickers = listOf("✨", "💜", "🍓", "🌙", "🫧", "⭐")

@Composable
fun YagodkaStoryStudioScreen() {
    val context = LocalContext.current
    var source by remember { mutableStateOf<Bitmap?>(null) }
    var caption by remember { mutableStateOf("") }
    var sticker by remember { mutableStateOf("✨") }
    var backgroundIndex by remember { mutableIntStateOf(0) }
    var status by remember { mutableStateOf("Создай историю из фотографии или выбери цветной фон.") }
    var pendingExport by remember { mutableStateOf<Bitmap?>(null) }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        if (uri == null) {
            status = "Выбор фотографии отменён."
        } else {
            runCatching {
                context.contentResolver.openInputStream(uri)?.use { stream ->
                    BitmapFactory.decodeStream(stream) ?: error("Не удалось прочитать изображение.")
                } ?: error("Файл недоступен.")
            }.onSuccess { bitmap ->
                val ratio = minOf(1f, 1600f / maxOf(bitmap.width, bitmap.height).toFloat())
                source = if (ratio < 1f) Bitmap.createScaledBitmap(bitmap, (bitmap.width * ratio).toInt(), (bitmap.height * ratio).toInt(), true) else bitmap
                status = "Фото добавлено в макет истории."
            }.onFailure { status = it.message ?: "Не удалось открыть фотографию." }
        }
    }

    val exportLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("image/jpeg")) { uri ->
        val bitmap = pendingExport
        pendingExport = null
        if (uri == null || bitmap == null) {
            status = "Экспорт отменён."
        } else {
            runCatching {
                context.contentResolver.openOutputStream(uri)?.use { output ->
                    if (!bitmap.compress(Bitmap.CompressFormat.JPEG, 94, output)) error("Не удалось экспортировать историю.")
                } ?: error("Не удалось открыть файл для записи.")
            }.onSuccess { status = "Макет истории экспортирован. Он ещё не опубликован в VK." }
                .onFailure { status = it.message ?: "Ошибка экспорта." }
        }
    }

    val preview = remember(source, caption, sticker, backgroundIndex) {
        val width = 1080
        val height = 1920
        val result = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
        val canvas = AndroidCanvas(result)
        canvas.drawColor(AndroidColor.parseColor(storyBackgrounds[backgroundIndex]))
        source?.let { image ->
            val scale = maxOf(width.toFloat() / image.width, height.toFloat() / image.height)
            val drawWidth = (image.width * scale).toInt()
            val drawHeight = (image.height * scale).toInt()
            val left = (width - drawWidth) / 2
            val top = (height - drawHeight) / 2
            val paint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
            canvas.drawBitmap(image, null, Rect(left, top, left + drawWidth, top + drawHeight), paint)
        }
        val overlay = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = AndroidColor.WHITE
            textAlign = Paint.Align.CENTER
            typeface = Typeface.create("sans-serif-medium", Typeface.BOLD)
            setShadowLayer(12f, 2f, 3f, AndroidColor.BLACK)
        }
        overlay.textSize = 108f
        canvas.drawText(sticker, width / 2f, height * 0.22f, overlay)
        if (caption.isNotBlank()) {
            overlay.textSize = 66f
            val lines = caption.take(180).chunked(26).take(5)
            val lineHeight = 82f
            val firstY = height * 0.78f - (lines.size - 1) * lineHeight / 2f
            lines.forEachIndexed { index, line ->
                canvas.drawText(line, width / 2f, firstY + index * lineHeight, overlay)
            }
        }
        result
    }

    fun saveDraft() {
        runCatching {
            val directory = File(context.filesDir, "yagodka-story-studio").apply { mkdirs() }
            val name = "story-" + System.currentTimeMillis()
            FileOutputStream(File(directory, name + ".jpg")).use { output ->
                if (!preview.compress(Bitmap.CompressFormat.JPEG, 94, output)) error("Не удалось сохранить черновик.")
            }
            File(directory, name + ".txt").writeText(caption + "\n" + sticker + "\n" + storyBackgrounds[backgroundIndex])
        }.onSuccess { status = "Черновик сохранён локально. Публикация в VK пока не выполняется." }
            .onFailure { status = it.message ?: "Не удалось сохранить черновик." }
    }

    Column(
        modifier = Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(24.dp),
            color = MaterialTheme.colorScheme.primaryContainer
        ) {
            Column(modifier = Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("YAGODKA NEXT  /  CREATIVE", color = MaterialTheme.colorScheme.onPrimaryContainer, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
                Text("Редактор историй", color = MaterialTheme.colorScheme.onPrimaryContainer, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                Text("Вертикальные макеты, подписи и стикеры. Черновики остаются на устройстве.", color = MaterialTheme.colorScheme.onPrimaryContainer, style = MaterialTheme.typography.bodyMedium)
            }
        }
        Button(onClick = { picker.launch("image/*") }, modifier = Modifier.fillMaxWidth()) { Text("Добавить фотографию") }
        Card(shape = RoundedCornerShape(24.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
            Image(
                bitmap = preview.asImageBitmap(),
                contentDescription = "Предпросмотр истории",
                modifier = Modifier.fillMaxWidth().heightIn(max = 560.dp).padding(8.dp),
                contentScale = ContentScale.Fit
            )
        }
        OutlinedTextField(
            value = caption,
            onValueChange = { caption = it.take(180) },
            modifier = Modifier.fillMaxWidth(),
            label = { Text("Текст истории") },
            supportingText = { Text(caption.length.toString() + "/180") },
            maxLines = 4
        )
        Text("Стикеры", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            storyStickers.take(3).forEach { item ->
                if (sticker == item) Button(onClick = { sticker = item }) { Text(item) }
                else OutlinedButton(onClick = { sticker = item }) { Text(item) }
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            storyStickers.drop(3).forEach { item ->
                if (sticker == item) Button(onClick = { sticker = item }) { Text(item) }
                else OutlinedButton(onClick = { sticker = item }) { Text(item) }
            }
        }
        Text("Фон", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            storyBackgrounds.indices.forEach { index ->
                if (backgroundIndex == index) Button(onClick = { backgroundIndex = index }) { Text("Фон " + (index + 1)) }
                else OutlinedButton(onClick = { backgroundIndex = index }) { Text("Фон " + (index + 1)) }
            }
        }
        Button(onClick = ::saveDraft) { Text("Сохранить черновик") }
        OutlinedButton(onClick = {
            pendingExport = preview
            exportLauncher.launch("Yagodka-story-" + System.currentTimeMillis() + ".jpg")
        }) { Text("Экспортировать изображение") }
        Text("Публикация в VK не имитируется: для неё отдельно подключается и проверяется официальный сценарий загрузки историй.", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
        Text(status, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
    }
}
'''
(presentation / "YagodkaStoryStudioScreen.kt").write_text(story, encoding="utf-8")

video = r'''package dev.meloda.fast.presentation

import android.media.MediaPlayer
import android.net.Uri
import android.widget.MediaController
import android.widget.VideoView
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView

@Composable
fun YagodkaVideoStudioScreen() {
    val context = LocalContext.current
    var selectedVideo by remember { mutableStateOf<Uri?>(null) }
    var durationMs by remember { mutableStateOf<Long?>(null) }
    var status by remember { mutableStateOf("Выбери видео на устройстве для предпросмотра.") }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri == null) {
            status = "Выбор видео отменён."
        } else {
            runCatching {
                context.contentResolver.takePersistableUriPermission(uri, android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            selectedVideo = uri
            durationMs = null
            status = "Видео выбрано. Используй системные элементы управления для воспроизведения."
        }
    }

    Column(
        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(24.dp),
            color = MaterialTheme.colorScheme.primaryContainer
        ) {
            Column(modifier = Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("YAGODKA NEXT  /  VIDEO", color = MaterialTheme.colorScheme.onPrimaryContainer, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.Bold)
                Text("Видеостудия", color = MaterialTheme.colorScheme.onPrimaryContainer, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                Text("Просмотр и подготовка локальных видеоматериалов. Исходный файл остаётся без изменений.", color = MaterialTheme.colorScheme.onPrimaryContainer, style = MaterialTheme.typography.bodyMedium)
            }
        }
        Button(onClick = { picker.launch(arrayOf("video/*")) }, modifier = Modifier.fillMaxWidth()) { Text("Выбрать видео") }
        selectedVideo?.let { uri ->
            Card(shape = RoundedCornerShape(22.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                AndroidView(
                    modifier = Modifier.fillMaxWidth().heightIn(min = 220.dp, max = 420.dp).padding(8.dp),
                    factory = { viewContext ->
                        VideoView(viewContext).apply {
                            val controls = MediaController(viewContext)
                            controls.setAnchorView(this)
                            setMediaController(controls)
                            setOnPreparedListener { player: MediaPlayer ->
                                durationMs = player.duration.toLong()
                                status = "Видео готово к просмотру."
                            }
                            setOnErrorListener { _, _, _ ->
                                status = "Не удалось воспроизвести этот формат или файл недоступен."
                                true
                            }
                            tag = uri
                            setVideoURI(uri)
                        }
                    },
                    update = { videoView ->
                        if (videoView.tag != uri) {
                            videoView.tag = uri
                            videoView.setVideoURI(uri)
                        }
                    }
                )
            }
            durationMs?.let { duration ->
                val seconds = duration / 1000
                Text("Длительность: " + (seconds / 60) + ":" + (seconds % 60).toString().padStart(2, '0'))
            }
            OutlinedButton(onClick = {
                runCatching {
                    val intent = android.content.Intent(android.content.Intent.ACTION_VIEW).apply {
                        setDataAndType(uri, "video/*")
                        addFlags(android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    }
                    context.startActivity(intent)
                }.onFailure { status = it.message ?: "Не найдено приложение для видео." }
            }) { Text("Открыть во внешнем плеере") }
        }
        Text("Монтаж, обрезка и публикация в VK будут добавлены отдельным этапом после проверки поддерживаемых форматов и API.", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
        Text(status, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
    }
}
'''
(presentation / "YagodkaVideoStudioScreen.kt").write_text(video, encoding="utf-8")

media = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
import re

media_source = (root / media).read_text(encoding="utf-8")
media_source, tab_count = re.subn(
    r'listOf\("Фото",\s*"Видео",\s*"Музыка",\s*"Документы"(?:,\s*"Редактор")?\)\.forEachIndexed \{ index, title ->',
    'listOf("Фото", "Видео", "Музыка", "Документы", "Редактор", "Истории", "Видеостудия").forEachIndexed { index, title ->',
    media_source,
    count=1
)
if tab_count != 1:
    raise RuntimeError("Media Hub tab list anchor not found exactly once")
# Preserve the real Music Center route installed earlier in the workflow.
# Normalize only the following Documents/Editor fallback and append Story/Video.
media_lines = media_source.splitlines()
music_index = next(
    (i for i, line in enumerate(media_lines)
     if line.lstrip().startswith("2 -> ") and "YagodkaMusicCenterScreen()" in line),
    -1
)
if music_index < 0:
    raise RuntimeError("Media Hub Music Center route anchor not found")
route_end = next(
    (i for i in range(music_index + 1, len(media_lines))
     if media_lines[i].lstrip().startswith("else ->")),
    -1
)
if route_end < 0:
    raise RuntimeError("Media Hub fallback route anchor not found")
indent = media_lines[music_index][:len(media_lines[music_index]) - len(media_lines[music_index].lstrip())]
music_route = media_lines[music_index].strip()
media_lines[music_index:route_end + 1] = [
    indent + music_route,
    indent + '3 -> MediaUnavailable("Документы", "Общий каталог документов пока не подключён. Доступные документы открываются из материалов конкретной беседы.")',
    indent + '4 -> YagodkaEditorScreen()',
    indent + '5 -> YagodkaStoryStudioScreen()',
    indent + 'else -> YagodkaVideoStudioScreen()'
]
media_source = "\n".join(media_lines) + "\n"
(root / media).write_text(media_source, encoding="utf-8")

print("YAGODKA NEXT Story Studio and local Video Studio installed.")
