package com.vknofeelings.app

import android.webkit.CookieManager
import android.webkit.WebStorage
import android.webkit.WebView

/** Manages the official VK website session; it never exposes cookies as API credentials. */
internal object VkWebSessionManager {
    fun configure(webView: WebView) {
        CookieManager.getInstance().apply {
            setAcceptCookie(true)
            setAcceptThirdPartyCookies(webView, true)
        }
    }

    fun persist() {
        CookieManager.getInstance().flush()
    }

    fun clear(onCleared: () -> Unit) {
        CookieManager.getInstance().removeAllCookies {
            CookieManager.getInstance().flush()
            WebStorage.getInstance().deleteAllData()
            onCleared()
        }
    }
}
