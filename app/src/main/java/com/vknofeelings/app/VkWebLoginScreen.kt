package com.vknofeelings.app

import android.annotation.SuppressLint
import android.net.Uri
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Logout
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
    onSessionChanged: () -> Unit = {}
) {
    var showLogoutConfirmation by remember { mutableStateOf(false) }
    val context = androidx.compose.ui.platform.LocalContext.current
    val webView = remember(context) {
        WebView(context).apply {
            VkWebSessionManager.configure(this)
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.javaScriptCanOpenWindowsAutomatically = false
            settings.setSupportMultipleWindows(false)
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            settings.mixedContentMode = android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW
            settings.safeBrowsingEnabled = true
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                    return !isAllowedVkUrl(request.url.toString())
                }

                override fun onPageFinished(view: WebView, url: String?) {
                    VkWebSessionManager.persist()
                    onSessionChanged()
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
        AndroidView(factory = { webView }, modifier = Modifier.fillMaxSize().padding(padding), update = { })
    }
}
