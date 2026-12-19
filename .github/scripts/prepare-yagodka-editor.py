#!/usr/bin/env python3
"""Add an original local photo editor using Android Photo Picker/SAF and MediaStore."""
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

editor = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaEditorScreen.kt"
editor.parent.mkdir(parents=True, exist_ok=True)
editor.write_text(r'''package dev.meloda.fast.presentation

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.ColorMatrix
import android.graphics.ColorMatrixColorFilter
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Typeface
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.mutableIntStateOf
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

private enum class EditorFilter { Original, Mono, Warm }

@Composable
fun YagodkaEditorScreen() {
    val context = LocalContext.current
    var source by remember { mutableStateOf<Bitmap?>(null) }
    var rotation by remember { mutableStateOf(0f) }
    var filter by remember { mutableStateOf(EditorFilter.Original) }
    var overlayText by remember { mutableStateOf("") }
    val draftDirectory = remember { File(context.filesDir, "yagodka-story-drafts").apply { mkdirs() } }
    var draftsCount by remember { mutableIntStateOf(draftDirectory.listFiles()?.count { it.extension == "jpg" } ?: 0) }
    var status by remember { mutableStateOf("Выбери фотографию из галереи.") }
    var pendingSave by remember { mutableStateOf<Bitmap?>(null) }

    val saveLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("image/jpeg")) { uri ->
        val bitmap = pendingSave
        pendingSave = null
        if (uri == null || bitmap == null) {
            status = "Сохранение отменено."
        } else {
            runCatching {
                context.contentResolver.openOutputStream(uri)?.use { output ->
                    if (!bitmap.compress(Bitmap.CompressFormat.JPEG, 94, output)) error("Не удалось сохранить изображение.")
                } ?: error("Не удалось открыть файл для записи.")
            }.onSuccess { status = "Готово: копия фотографии сохранена." }
                .onFailure { status = it.message ?: "Ошибка сохранения." }
        }
    }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        if (uri == null) {
            status = "Выбор отменён."
        } else {
            runCatching {
                context.contentResolver.openInputStream(uri)?.use { stream ->
                    BitmapFactory.decodeStream(stream) ?: error("Не удалось прочитать изображение.")
                } ?: error("Файл недоступен.")
            }.onSuccess { bitmap ->
                val scale = minOf(1f, 2048f / maxOf(bitmap.width, bitmap.height).toFloat())
                source = if (scale < 1f) Bitmap.createScaledBitmap(bitmap, (bitmap.width * scale).toInt(), (bitmap.height * scale).toInt(), true) else bitmap
                rotation = 0f
                filter = EditorFilter.Original
                overlayText = ""
                status = "Фото загружено. Изменения применяются локально."
            }.onFailure { status = it.message ?: "Не удалось открыть фото." }
        }
    }

    val preview = remember(source, rotation, filter, overlayText) {
        source?.let { original ->
            val matrix = Matrix().apply { postRotate(rotation) }
            val rotated = Bitmap.createBitmap(original, 0, 0, original.width, original.height, matrix, true)
            val output = Bitmap.createBitmap(rotated.width, rotated.height, Bitmap.Config.ARGB_8888)
            val paint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
            when (filter) {
                EditorFilter.Original -> Unit
                EditorFilter.Mono -> paint.colorFilter = ColorMatrixColorFilter(ColorMatrix().apply { setSaturation(0f) })
                EditorFilter.Warm -> {
                    val warm = ColorMatrix(floatArrayOf(
                        1.08f, 0f, 0f, 0f, 8f,
                        0f, 1.02f, 0f, 0f, 3f,
                        0f, 0f, 0.92f, 0f, 0f,
                        0f, 0f, 0f, 1f, 0f
                    ))
                    paint.colorFilter = ColorMatrixColorFilter(warm)
                }
            }
            val canvas = Canvas(output)
            canvas.drawBitmap(rotated, 0f, 0f, paint)
            if (overlayText.isNotBlank()) {
                val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    color = Color.WHITE
                    textSize = minOf(output.width, output.height) * 0.065f
                    textAlign = Paint.Align.CENTER
                    typeface = Typeface.DEFAULT_BOLD
                    setShadowLayer(8f, 2f, 2f, Color.BLACK)
                }
                val lines = overlayText.take(90).split("\n").take(3)
                val lineHeight = textPaint.textSize * 1.2f
                val firstY = output.height / 2f - (lines.size - 1) * lineHeight / 2f
                lines.forEachIndexed { index, line ->
                    canvas.drawText(line.take(40), output.width / 2f, firstY + index * lineHeight, textPaint)
                }
            }
            if (rotated !== original) rotated.recycle()
            output
        }
    }

    fun saveImage() {
        val bitmap = preview ?: return
        pendingSave = bitmap
        saveLauncher.launch("Yagodka-" + System.currentTimeMillis() + ".jpg")
    }

    Column(
        modifier = Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.78f)),
            elevation = CardDefaults.cardElevation(defaultElevation = 5.dp)
        ) {
            Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text("YAGODKA NEXT  /  CREATIVE", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.1.sp)
                Text("Редактор фото", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold)
                Text("Поворот, квадратная обрезка, цветовые фильтры и подписи. Оригинал остаётся без изменений.", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
            }
        }
        Button(onClick = { picker.launch("image/*") }) { Text("Выбрать фото") }
        OutlinedTextField(
            value = overlayText,
            onValueChange = { overlayText = it.take(90) },
            modifier = Modifier.fillMaxWidth(),
            label = { Text("Текст на фото (до 90 символов)") },
            maxLines = 3
        )
        preview?.let { bitmap ->
            Card(shape = RoundedCornerShape(20.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                Image(
                    bitmap = bitmap.asImageBitmap(),
                    contentDescription = "Предпросмотр отредактированного фото",
                    modifier = Modifier.fillMaxWidth().heightIn(max = 420.dp).padding(8.dp),
                    contentScale = ContentScale.Fit
                )
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { rotation = (rotation + 90f) % 360f }) { Text("Повернуть") }
                OutlinedButton(onClick = {
                    val current = preview
                    val side = minOf(current.width, current.height)
                    val left = (current.width - side) / 2
                    val top = (current.height - side) / 2
                    source = Bitmap.createBitmap(current, left, top, side, side)
                    rotation = 0f
                    status = "Применена квадратная обрезка."
                }) { Text("Квадрат") }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                OutlinedButton(onClick = { filter = EditorFilter.Original }) { Text("Оригинал") }
                OutlinedButton(onClick = { filter = EditorFilter.Mono }) { Text("Ч/Б") }
                OutlinedButton(onClick = { filter = EditorFilter.Warm }) { Text("Тёплый") }
            }
            Button(onClick = ::saveImage) { Text("Сохранить копию") }
            OutlinedButton(onClick = {
                runCatching {
                    val draftFile = File(draftDirectory, "story-" + System.currentTimeMillis() + ".jpg")
                    FileOutputStream(draftFile).use { output ->
                        if (!bitmap.compress(Bitmap.CompressFormat.JPEG, 94, output)) error("Не удалось сохранить черновик.")
                    }
                    File(draftDirectory, draftFile.nameWithoutExtension + ".txt").writeText(overlayText)
                    draftsCount = draftDirectory.listFiles()?.count { it.extension == "jpg" } ?: 0
                    status = "Черновик истории сохранён локально. Отправка в VK появится при подключении поддерживаемого API."
                }.onFailure { status = it.message ?: "Не удалось сохранить черновик истории." }
            }) { Text("Сохранить черновик истории") }
            Text("Локальных черновиков историй: " + draftsCount, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Text(status, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
    }
}
''', encoding="utf-8")

screen = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
patch(screen,
'''            listOf("Фото", "Видео", "Музыка", "Документы").forEachIndexed { index, title ->
''',
'''            listOf("Фото", "Видео", "Музыка", "Документы", "Редактор").forEachIndexed { index, title ->
''')
patch(screen,
'''            else -> MediaUnavailable("Документы", "Общий каталог документов пока не подключён. Доступные документы открываются из материалов конкретной беседы.")
''',
'''            3 -> MediaUnavailable("Документы", "Общий каталог документов пока не подключён. Доступные документы открываются из материалов конкретной беседы.")
            else -> YagodkaEditorScreen()
''')
print("Yagodka original photo editor installed.")
