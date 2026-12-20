package com.vknofeelings.app.data

import android.content.Context

/** Small local preference store. No credentials or VK tokens are stored here. */
class AppPreferences(context: Context) {
    private val prefs = context.getSharedPreferences("vk_no_feelings", Context.MODE_PRIVATE)

    var profileName: String
        get() = prefs.getString("profile_name", "YAGODKA NEXT") ?: "No Feelings"
        set(value) = prefs.edit().putString("profile_name", value).apply()

    var profileBio: String
        get() = prefs.getString("profile_bio", "Гостевой профиль") ?: "Гостевой профиль"
        set(value) = prefs.edit().putString("profile_bio", value).apply()

    var darkTheme: Boolean
        get() = prefs.getBoolean("dark_theme", true)
        set(value) = prefs.edit().putBoolean("dark_theme", value).apply()

    var compactMode: Boolean
        get() = prefs.getBoolean("compact_mode", false)
        set(value) = prefs.edit().putBoolean("compact_mode", value).apply()

    var hideStories: Boolean
        get() = prefs.getBoolean("hide_stories", false)
        set(value) = prefs.edit().putBoolean("hide_stories", value).apply()

    var hideRecommendations: Boolean
        get() = prefs.getBoolean("hide_recommendations", false)
        set(value) = prefs.edit().putBoolean("hide_recommendations", value).apply()

    var quietNotifications: Boolean
        get() = prefs.getBoolean("quiet_notifications", false)
        set(value) = prefs.edit().putBoolean("quiet_notifications", value).apply()

    var showMessagePreviews: Boolean
        get() = prefs.getBoolean("message_previews", true)
        set(value) = prefs.edit().putBoolean("message_previews", value).apply()

    var saveMediaEnabled: Boolean
        get() = prefs.getBoolean("save_media_enabled", true)
        set(value) = prefs.edit().putBoolean("save_media_enabled", value).apply()
}
