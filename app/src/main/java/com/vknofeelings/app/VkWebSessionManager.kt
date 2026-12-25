package com.vknofeelings.app

import android.webkit.CookieManager
import android.webkit.WebStorage
import android.webkit.WebView
import com.vknofeelings.app.diagnostics.YagodkaDiagnostics

/** Manages the official VK website session; it never exposes cookies as API credentials. */
internal object VkWebSessionManager {
    fun configure(webView: WebView) {
        YagodkaDiagnostics.record("WEB_SESSION", "Configure Android WebView cookie storage; cookies remain inside WebView")
        CookieManager.getInstance().apply {
            setAcceptCookie(true)
            setAcceptThirdPartyCookies(webView, true)
        }
    }

    fun persist() {
        YagodkaDiagnostics.record("WEB_SESSION", "Flush WebView cookie store")
        CookieManager.getInstance().flush()
    }

    fun clear(onCleared: () -> Unit) {
        YagodkaDiagnostics.record("WEB_SESSION", "User initiated WebView session clear")
        CookieManager.getInstance().removeAllCookies {
            CookieManager.getInstance().flush()
            WebStorage.getInstance().deleteAllData()
            onCleared()
        }
    }
}
