package com.vknofeelings.app

import android.app.Application
import com.vk.id.VKID

class NoFeelingsApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        if (BuildConfig.VKID_CONFIGURED) {
            VKID.init(this)
        }
    }
}
