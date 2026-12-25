package com.vknofeelings.app

import android.annotation.SuppressLint
import android.net.Uri
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.WebChromeClient
import android.webkit.ConsoleMessage
import android.webkit.RenderProcessGoneDetail
import android.webkit.SslErrorHandler
import android.net.http.SslError
import com.vknofeelings.app.diagnostics.YagodkaDiagnostics
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Logout
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView

private fun isVkHost(host: String?): Boolean {
    val value = host?.lowercase() ?: return false
    return value == "vk.com" || value.endsWith(".vk.com") ||
        value == "vk.ru" || value.endsWith(".vk.ru")
}

private fun isAllowedVkUrl(url: String): Boolean {
    val uri = Uri.parse(url)
    return uri.scheme == "https" && isVkHost(uri.host)
}

@SuppressLint("SetJavaScriptEnabled")
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun VkWebLoginScreen(
    onBack: () -> Unit,
    initialUrl: String = "https://vk.com/login",
    pageTitle: String = "VK",
    onSessionChanged: () -> Unit = {},
    onUrlChanged: (String) -> Unit = {}
) {
    var showLogoutConfirmation by remember { mutableStateOf(false) }
    var isLoading by remember { mutableStateOf(true) }
    var loadError by remember { mutableStateOf<String?>(null) }
    val context = androidx.compose.ui.platform.LocalContext.current
    val webView = remember(context) {
        WebView(context).apply {
            YagodkaDiagnostics.recordUrl("WEBVIEW", "Create WebView initial URL", initialUrl)
            VkWebSessionManager.configure(this)
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.javaScriptCanOpenWindowsAutomatically = false
            settings.setSupportMultipleWindows(false)
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            settings.mixedContentMode = android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW
            settings.safeBrowsingEnabled = true
            webChromeClient = object : WebChromeClient() {
                override fun onProgressChanged(view: WebView, newProgress: Int) {
                    if (newProgress == 0 || newProgress == 25 || newProgress == 50 || newProgress == 75 || newProgress == 100) {
                        YagodkaDiagnostics.record("WEBVIEW", "Load progress=$newProgress titlePresent=${!view.title.isNullOrBlank()}")
                    }
                }

                override fun onConsoleMessage(message: ConsoleMessage): Boolean {
                    YagodkaDiagnostics.recordUrl("WEBVIEW_JS", "Console level=${message.messageLevel()} source", message.sourceId()); YagodkaDiagnostics.record("WEBVIEW_JS", "Console line=${message.lineNumber()}; message content and URL parameters omitted")
                    return true
                }
            }
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                    YagodkaDiagnostics.recordUrl("WEBVIEW_NAV", "Navigation request mainFrame=${request.isForMainFrame}", request.url.toString())
                    if (isAllowedVkUrl(request.url.toString())) return false
                    if (request.isForMainFrame) {
                        isLoading = false
                        val host = request.url.host ?: "неизвестный адрес"
                        loadError = "VK перенаправил страницу на адрес вне разрешённых доменов ($host). Переход остановлен для безопасности."
                        YagodkaDiagnostics.record("WEBVIEW_SECURITY", "Blocked external main-frame navigation host=$host")
                    }
                    return true
                }

                override fun onPageStarted(view: WebView, url: String?, favicon: android.graphics.Bitmap?) {
                    isLoading = true
                    loadError = null
                    YagodkaDiagnostics.recordUrl("WEBVIEW", "Page started", url)
                }

                override fun onPageFinished(view: WebView, url: String?) {
                    isLoading = false
                    loadError = null
                    YagodkaDiagnostics.recordUrl("WEBVIEW", "Page finished", url)
                    YagodkaDiagnostics.record("WEBVIEW", "Page titlePresent=${!view.title.isNullOrBlank()} canGoBack=${view.canGoBack()}")
                    if (url != null && isAllowedVkUrl(url)) onUrlChanged(url)
                    VkWebSessionManager.persist()
                    onSessionChanged()
                }

                override fun onReceivedError(
                    view: WebView,
                    request: WebResourceRequest,
                    error: WebResourceError
                ) {
                    if (!request.isForMainFrame) return
                    isLoading = false
                    loadError = "Не удалось загрузить страницу VK (код ${error.errorCode}): ${error.description}."
                    YagodkaDiagnostics.record("WEBVIEW_ERROR", "Main-frame load error code=${error.errorCode} category=${error.description}")
                }

                override fun onReceivedSslError(view: WebView, handler: SslErrorHandler, error: SslError) {
                    YagodkaDiagnostics.record("WEBVIEW_SSL", "TLS certificate error primary=${error.primaryError}; request cancelled")
                    isLoading = false
                    loadError = "Не удалось безопасно установить защищённое соединение с VK. Проверьте дату, время и сеть устройства."
                    handler.cancel()
                }

                override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
                    YagodkaDiagnostics.record("WEBVIEW_RENDER", "Renderer process gone didCrash=${detail.didCrash()}; priorityAtExit=${detail.rendererPriorityAtExit()}")
                    isLoading = false
                    loadError = "Компонент отображения веб-страницы VK аварийно завершился. Попробуйте открыть страницу повторно."
                    return true
                }

                override fun onReceivedHttpError(
                    view: WebView,
                    request: WebResourceRequest,
                    errorResponse: android.webkit.WebResourceResponse
                ) {
                    if (!request.isForMainFrame) return
                    isLoading = false
                    loadError = "VK вернул HTTP ${errorResponse.statusCode}. Попробуйте обновить страницу."
                    YagodkaDiagnostics.recordUrl("WEBVIEW_HTTP", "HTTP ${errorResponse.statusCode} mainFrame=${request.isForMainFrame}", request.url.toString())
                }
            }
            loadUrl(if (isAllowedVkUrl(initialUrl)) initialUrl else "https://vk.com/login")
        }
    }

    BackHandler(enabled = true) {
        if (webView.canGoBack()) webView.goBack() else onBack()
    }

    DisposableEffect(webView) {
        onDispose {
            webView.stopLoading()
            VkWebSessionManager.persist()
            webView.destroy()
        }
    }

    if (showLogoutConfirmation) {
        AlertDialog(
            onDismissRequest = { showLogoutConfirmation = false },
            title = { Text("Выйти из VK?") },
            text = {
                Text("Будет очищена сохранённая веб-сессия VK на этом устройстве. Для следующего входа потребуется авторизация на официальном сайте.")
            },
            confirmButton = {
                TextButton(onClick = {
                    showLogoutConfirmation = false
                    isLoading = true
                    loadError = null
                    webView.stopLoading()
                    VkWebSessionManager.clear {
                        webView.clearHistory()
                        webView.clearCache(true)
                        webView.loadUrl("https://vk.com/login")
                    }
                }) { Text("Выйти") }
            },
            dismissButton = {
                TextButton(onClick = { showLogoutConfirmation = false }) { Text("Отмена") }
            }
        )
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(pageTitle) },
                navigationIcon = {
                    IconButton(onClick = {
                        if (webView.canGoBack()) webView.goBack() else onBack()
                    }) { Icon(Icons.Default.ArrowBack, contentDescription = "Назад") }
                },
                actions = {
                    IconButton(onClick = { loadError = null; isLoading = true; webView.reload() }) {
                        Icon(Icons.Default.Refresh, contentDescription = "Обновить")
                    }
                    IconButton(onClick = { showLogoutConfirmation = true }) {
                        Icon(Icons.Default.Logout, contentDescription = "Выйти из VK")
                    }
                }
            )
        },
        bottomBar = {
            Surface(color = MaterialTheme.colorScheme.surface, tonalElevation = 3.dp) {
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    Icon(Icons.Default.Lock, contentDescription = null, tint = MaterialTheme.colorScheme.primary)
                    Text(
                        "Официальный сайт VK открыт внутри приложения. Веб-сессия хранится средствами Android WebView; пароль и данные сессии приложение не извлекает. Это не OAuth-токен и не даёт нативного доступа к VK API.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
        }
    ) { padding ->
        Box(Modifier.fillMaxSize().padding(padding)) {
            AndroidView(factory = { webView }, modifier = Modifier.fillMaxSize(), update = { })

            val message = loadError
            if (message != null) {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    Column(
                        modifier = Modifier.fillMaxSize().padding(24.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Icon(Icons.Default.Lock, contentDescription = null, tint = MaterialTheme.colorScheme.primary)
                        Spacer(Modifier.height(14.dp))
                        Text("Страница VK не открылась", style = MaterialTheme.typography.titleLarge)
                        Spacer(Modifier.height(8.dp))
                        Text(message, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Spacer(Modifier.height(18.dp))
                        Button(onClick = {
                            loadError = null
                            isLoading = true
                            webView.loadUrl(initialUrl)
                        }) { Text("Повторить") }
                        TextButton(onClick = onBack) { Text("Назад") }
                    }
                }
            } else if (isLoading) {
                LinearProgressIndicator(Modifier.fillMaxWidth().align(Alignment.TopCenter))
            }
        }
    }
}
