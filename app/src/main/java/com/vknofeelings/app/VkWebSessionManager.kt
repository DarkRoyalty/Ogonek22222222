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

    /** Detects VK website session-cookie names without exposing or storing cookie values. */
    fun hasSessionCookies(): Boolean {
        val manager = CookieManager.getInstance()
        return listOf("https://vk.com", "https://vk.ru").any { url ->
            manager.getCookie(url).orEmpty().split(';').any { cookie ->
                val name = cookie.substringBefore('=').trim().lowercase()
                name == "remixsid" || name == "remixsid6"
            }
        }
    }

    fun clear(onCleared: () -> Unit) {
        CookieManager.getInstance().removeAllCookies {
            CookieManager.getInstance().flush()
            WebStorage.getInstance().deleteAllData()
            onCleared()
        }
    }
}
