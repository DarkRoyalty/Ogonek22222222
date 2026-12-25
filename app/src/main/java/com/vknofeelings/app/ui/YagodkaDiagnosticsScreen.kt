package com.vknofeelings.app.ui

import android.content.Intent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Share
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.AnnotatedString
import androidx.core.content.FileProvider
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.vknofeelings.app.diagnostics.YagodkaDiagnostics
import com.vknofeelings.app.data.YagodkaCapabilityRegistry
import com.vknofeelings.app.data.CapabilityStatus
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@androidx.compose.runtime.Composable
fun YagodkaDiagnosticsScreen(onBack: () -> Unit) {
    val context = LocalContext.current
    val clipboard = LocalClipboardManager.current
    val scope = rememberCoroutineScope()
    var logText by remember { mutableStateOf("") }
    var count by remember { mutableStateOf(0) }

    suspend fun reload() {
        logText = withContext(Dispatchers.IO) { YagodkaDiagnostics.readRecent(1000) }
        count = withContext(Dispatchers.IO) { YagodkaDiagnostics.lineCount() }
    }

    LaunchedEffect(Unit) { reload() }

    Column(Modifier.fillMaxSize().padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Row {
                IconButton(onClick = onBack) { Icon(Icons.Default.ArrowBack, contentDescription = "Назад") }
                Column(Modifier.padding(top = 8.dp)) {
                    Text("Диагностика приложения", color = MaterialTheme.colorScheme.onBackground, fontSize = 19.sp)
                    Text("$count записей · показаны последние 1000", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 11.sp)
                }
            }
            IconButton(onClick = { scope.launch { reload() } }) {
                Icon(Icons.Default.Refresh, contentDescription = "Обновить")
            }
        }

        Text(
            "Журнал содержит события приложения, навигации, авторизации без секретов, сетевые статусы и ошибки WebView. " +
                "Пароли, токены, cookies и содержимое переписок не записываются.",
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            fontSize = 12.sp
        )

        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(
                modifier = Modifier.weight(1f),
                onClick = {
                    val logFile = YagodkaDiagnostics.exportFile(context)
                    val logUri = FileProvider.getUriForFile(context, context.packageName + ".provider", logFile)
                    val send = Intent(Intent.ACTION_SEND).apply {
                        type = "text/plain"
                        putExtra(Intent.EXTRA_SUBJECT, "YAGODKA NEXT diagnostics")
                        putExtra(Intent.EXTRA_STREAM, logUri)
                        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    }
                    context.startActivity(Intent.createChooser(send, "Отправить диагностический журнал"))
                }
            ) {
                Icon(Icons.Default.Share, contentDescription = null)
                Text("Экспорт")
            }
            OutlinedButton(
                modifier = Modifier.weight(1f),
                onClick = { clipboard.setText(AnnotatedString(YagodkaDiagnostics.readAll())) }
            ) {
                Icon(Icons.Default.ContentCopy, contentDescription = null)
                Text("Копировать")
            }
            IconButton(onClick = {
                YagodkaDiagnostics.clear()
                scope.launch { reload() }
            }) {
                Icon(Icons.Default.Delete, contentDescription = "Очистить журнал")
            }
        }

        Surface(
            modifier = Modifier.fillMaxSize(),
            color = MaterialTheme.colorScheme.surface,
            shape = MaterialTheme.shapes.medium
        ) {
            SelectionContainer {
                LazyColumn(
                    modifier = Modifier.fillMaxSize().padding(10.dp),
                    verticalArrangement = Arrangement.spacedBy(3.dp)
                ) {
                    val capabilities = YagodkaCapabilityRegistry.all
                    item {
                        Text("КАРТА ВОЗМОЖНОСТЕЙ", color = MaterialTheme.colorScheme.primary, fontSize = 12.sp)
                        Text(
                            "Всего: ${capabilities.size} · нативно: ${YagodkaCapabilityRegistry.count(CapabilityStatus.AVAILABLE_NATIVE)} · локально: ${YagodkaCapabilityRegistry.count(CapabilityStatus.AVAILABLE_LOCAL)} · fallback: ${YagodkaCapabilityRegistry.count(CapabilityStatus.FALLBACK_AVAILABLE)}",
                            color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 10.sp
                        )
                    }
                    items(capabilities, key = { it.id }) { capability ->
                        Column(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                Text(capability.title, color = MaterialTheme.colorScheme.onSurface, fontSize = 12.sp, modifier = Modifier.weight(1f))
                                Text(
                                    when (capability.status) {
                                        CapabilityStatus.AVAILABLE_NATIVE -> "NATIVE"
                                        CapabilityStatus.AVAILABLE_LOCAL -> "LOCAL"
                                        CapabilityStatus.FALLBACK_AVAILABLE -> "FALLBACK"
                                        CapabilityStatus.ACCESS_RESTRICTED -> "RESTRICTED"
                                        CapabilityStatus.NOT_IMPLEMENTED -> "TODO"
                                        CapabilityStatus.TEMPORARILY_UNAVAILABLE -> "CHECK"
                                    },
                                    color = MaterialTheme.colorScheme.primary, fontSize = 9.sp
                                )
                            }
                            Text(capability.implementation, color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 10.sp)
                            capability.limitation?.let { Text(it, color = MaterialTheme.colorScheme.error, fontSize = 10.sp) }
                        }
                    }
                    item { Text("ЖУРНАЛ СОБЫТИЙ · ПОСЛЕДНИЕ 1000", color = MaterialTheme.colorScheme.primary, fontSize = 12.sp) }
                    val lines = logText.lineSequence().filter { it.isNotBlank() }.toList()
                    items(lines) { line ->
                        Text(line, color = MaterialTheme.colorScheme.onSurface, fontSize = 10.sp, lineHeight = 13.sp)
                    }
                    if (lines.isEmpty()) {
                        item { Text("Событий пока нет. Откройте нужный раздел и воспроизведите проблему, затем нажмите обновить.", color = MaterialTheme.colorScheme.onSurfaceVariant) }
                    }
                }
            }
        }
    }
}
