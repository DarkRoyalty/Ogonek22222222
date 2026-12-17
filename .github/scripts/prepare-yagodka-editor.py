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

import android.content.ContentValues
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.ColorMatrix
import android.graphics.ColorMatrixColorFilter
import android.graphics.Matrix
import android.graphics.Paint
import android.os.Build
import android.provider.MediaStore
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
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private enum class EditorFilter { Original, Mono, Warm }

@Composable
fun YagodkaEditorScreen() {
    val context = LocalContext.current
    var source by remember { mutableStateOf<Bitmap?>(null) }
    var rotation by remember { mutableStateOf(0f) }
    var filter by remember { mutableStateOf(EditorFilter.Original) }
    var status by remember { mutableStateOf("Выбери фотографию из галереи.") }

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
                status = "Фото загружено. Изменения применяются локально."
            }.onFailure { status = it.message ?: "Не удалось открыть фото." }
        }
    }

    val preview = remember(source, rotation, filter) {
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
            Canvas(output).drawBitmap(rotated, 0f, 0f, paint)
            if (rotated !== original) rotated.recycle()
            output
        }
    }

    fun saveImage() {
        val bitmap = preview ?: return
        runCatching {
            val name = "Yagodka-" + SimpleDateFormat("yyyyMMdd-HHmmss", Locale.US).format(Date()) + ".jpg"
            val values = ContentValues().apply {
                put(MediaStore.Images.Media.DISPLAY_NAME, name)
                put(MediaStore.Images.Media.MIME_TYPE, "image/jpeg")
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/Yagodka")
                    put(MediaStore.Images.Media.IS_PENDING, 1)
                }
            }
            val uri = context.contentResolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values)
                ?: error("Не удалось создать файл в галерее.")
            context.contentResolver.openOutputStream(uri)?.use { output ->
                if (!bitmap.compress(Bitmap.CompressFormat.JPEG, 94, output)) error("Не удалось сохранить изображение.")
            } ?: error("Не удалось открыть файл для записи.")
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                values.clear()
                values.put(MediaStore.Images.Media.IS_PENDING, 0)
                context.contentResolver.update(uri, values, null, null)
            }
            status = "Готово: фото сохранено в Pictures/Yagodka."
        }.onFailure { status = it.message ?: "Ошибка сохранения." }
    }

    Column(
        modifier = Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text("Редактор фото", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        Text("Оригинальные локальные инструменты: поворот, квадратная обрезка и цветовые фильтры. Исходный файл не изменяется.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        Button(onClick = { picker.launch("image/*") }) { Text("Выбрать фото") }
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
