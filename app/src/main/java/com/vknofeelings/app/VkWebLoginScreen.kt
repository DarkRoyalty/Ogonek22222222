package com.vknofeelings.app

import android.annotation.SuppressLint
import android.net.Uri
import android.webkit.JsPromptResult
import android.webkit.ConsoleMessage
import android.webkit.SslErrorHandler
import android.net.http.SslError
import android.webkit.JsResult
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.WebSettings
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Logout
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView

private fun isVkHost(host: String?): Boolean {
    val value = host?.lowercase() ?: return false
    return value == "vk.com" || value.endsWith(".vk.com") ||
        value == "vk.ru" || value.endsWith(".vk.ru") || value == "id.vk.com"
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
    embedded: Boolean = false
) {
    var showLogoutConfirmation by remember { mutableStateOf(false) }
    var showSecurityNotice by remember { mutableStateOf(true) }
    var isLoading by remember { mutableStateOf(true) }
    var loadError by remember { mutableStateOf<String?>(null) }
    var loadProgress by remember { mutableIntStateOf(0) }
    val context = LocalContext.current

    val webView = remember(context, initialUrl) {
        WebView(context).apply {
            VkWebSessionManager.configure(this)
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.databaseEnabled = true
            settings.useWideViewPort = true
            settings.loadWithOverviewMode = true
            settings.javaScriptCanOpenWindowsAutomatically = false
            settings.setSupportMultipleWindows(false)
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            settings.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
            settings.safeBrowsingEnabled = true
            // Keep Android WebView's normal Chrome Mobile user agent; do not impersonate the VK app.
            settings.userAgentString = WebSettings.getDefaultUserAgent(context)

            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                    // External destinations remain blocked until the user explicitly chooses a policy.
                    return !isAllowedVkUrl(request.url.toString())
                }

                override fun onPageStarted(view: WebView, url: String?, favicon: android.graphics.Bitmap?) {
                    isLoading = true
                    loadError = null
                }

                override fun onPageFinished(view: WebView, url: String?) {
                    isLoading = false
                    loadProgress = 100
                    VkWebSessionManager.persist()
                    onSessionChanged()
                }

                override fun onReceivedError(
                    view: WebView,
                    request: WebResourceRequest,
                    error: WebResourceError
                ) {
                    if (request.isForMainFrame) {
                        isLoading = false
                        loadError = "Не удалось загрузить страницу VK. Проверьте подключение и повторите попытку."
                    }
                }

                override fun onReceivedHttpError(
                    view: WebView,
                    request: WebResourceRequest,
                    errorResponse: android.webkit.WebResourceResponse
                ) {
                    if (request.isForMainFrame) {
                        isLoading = false
                        loadError = "VK вернул HTTP ${errorResponse.statusCode}. Попробуйте обновить страницу."
                    }
                }

                override fun onReceivedSslError(
                    view: WebView,
                    handler: SslErrorHandler,
                    error: SslError
                ) {
                    // Never bypass certificate validation. Surface a recoverable error instead.
                    handler.cancel()
                    isLoading = false
                    loadError = "Не удалось проверить защищённое соединение с VK. Проверьте дату устройства, сеть и VPN."
                }
            }

            webChromeClient = object : WebChromeClient() {
                override fun onProgressChanged(view: WebView, newProgress: Int) {
                    loadProgress = newProgress
                    isLoading = newProgress < 100
                }

                override fun onConsoleMessage(consoleMessage: ConsoleMessage): Boolean {
                    // Do not log page console text: it may contain private page/session data.
                    return super.onConsoleMessage(consoleMessage)
                }

                override fun onJsAlert(
                    view: WebView,
                    url: String,
                    message: String,
                    result: JsResult
                ): Boolean = super.onJsAlert(view, url, message, result)

                override fun onJsConfirm(
                    view: WebView,
                    url: String,
                    message: String,
                    result: JsResult
                ): Boolean = super.onJsConfirm(view, url, message, result)

                override fun onJsPrompt(
                    view: WebView,
                    url: String,
                    message: String,
                    defaultValue: String,
                    result: JsPromptResult
                ): Boolean = super.onJsPrompt(view, url, message, defaultValue, result)
            }

            loadUrl(if (isAllowedVkUrl(initialUrl)) initialUrl else "https://vk.com/im")
        }
    }

    BackHandler(enabled = true) {
        if (embedded) {
            // In the Messages tab, system Back returns to the previous app page/tab.
            onBack()
        } else if (webView.canGoBack()) {
            webView.goBack()
        } else {
            onBack()
        }
    }

    DisposableEffect(webView) {
        onDispose {
            webView.stopLoading()
            webView.webChromeClient = WebChromeClient()
            webView.webViewClient = WebViewClient()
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

    val webContent: @Composable (Modifier) -> Unit = { contentModifier ->
        Box(contentModifier.fillMaxSize()) {
            AndroidView(
                factory = { webView },
                modifier = Modifier.fillMaxSize(),
                update = { /* Keep the existing WebView; never reload during recomposition. */ }
            )
            if (isLoading) {
                LinearProgressIndicator(
                    progress = loadProgress.coerceIn(0, 100) / 100f,
                    modifier = Modifier.fillMaxWidth().align(Alignment.TopCenter)
                )
            }
            loadError?.let { message ->
                Surface(
                    modifier = Modifier.align(Alignment.Center).padding(24.dp),
                    color = MaterialTheme.colorScheme.surface,
                    shape = MaterialTheme.shapes.large,
                    tonalElevation = 6.dp
                ) {
                    Column(
                        Modifier.padding(20.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Text(message, style = MaterialTheme.typography.bodyMedium)
                        Button(onClick = {
                            loadError = null
                            isLoading = true
                            webView.reload()
                        }) {
                            Icon(Icons.Default.Refresh, contentDescription = null)
                            Spacer(Modifier.width(8.dp))
                            Text("Повторить")
                        }
                    }
                }
            }
        }
    }

    if (embedded) {
        Column(Modifier.fillMaxSize()) {
            Row(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 2.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                IconButton(onClick = onBack) {
                    Icon(Icons.Default.ArrowBack, contentDescription = "Назад")
                }
                Text(
                    pageTitle,
                    modifier = Modifier.weight(1f),
                    style = MaterialTheme.typography.titleMedium,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
                IconButton(onClick = { showLogoutConfirmation = true }) {
                    Icon(Icons.Default.Logout, contentDescription = "Выйти из VK")
                }
            }
            if (showSecurityNotice) {
                Surface(
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 3.dp),
                    color = MaterialTheme.colorScheme.surfaceVariant,
                    shape = MaterialTheme.shapes.medium
                ) {
                    Row(
                        modifier = Modifier.padding(start = 10.dp, end = 2.dp, top = 2.dp, bottom = 2.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(Icons.Default.Info, contentDescription = null, modifier = Modifier.size(16.dp))
                        Spacer(Modifier.width(7.dp))
                        Text(
                            "Сессия остаётся в WebView; токен не создаётся.",
                            modifier = Modifier.weight(1f),
                            style = MaterialTheme.typography.labelSmall,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis
                        )
                        IconButton(
                            onClick = { showSecurityNotice = false },
                            modifier = Modifier.size(30.dp)
                        ) {
                            Icon(Icons.Default.Close, contentDescription = "Скрыть уведомление", modifier = Modifier.size(16.dp))
                        }
                    }
                }
            }
            webContent(Modifier.weight(1f))
        }
    } else {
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
            webContent(Modifier.padding(padding))
        }
    }
}
