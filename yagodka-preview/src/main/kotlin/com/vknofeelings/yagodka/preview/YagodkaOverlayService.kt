package com.vknofeelings.yagodka.preview

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Intent
import android.content.pm.ServiceInfo
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.os.IBinder
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.widget.LinearLayout
import android.widget.TextView
import dev.yagodka.ui.YagodkaSettingsActivity
import com.vknofeelings.yagodka.voice.VoiceStudioActivity

/**
 * User-started YAGODKA shortcut panel.
 *
 * It draws only its own clearly-labelled window. It does not inspect, click,
 * cover, or modify controls belonging to other applications.
 */
class YagodkaOverlayService : Service() {
    private lateinit var windowManager: WindowManager
    private var bubble: View? = null
    private var panel: View? = null

    override fun onCreate() {
        super.onCreate()
        windowManager = getSystemService(WINDOW_SERVICE) as WindowManager
        startAsForegroundService()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopSelf()
            return START_NOT_STICKY
        }
        if (!android.provider.Settings.canDrawOverlays(this)) {
            stopSelf()
            return START_NOT_STICKY
        }
        showBubble()
        return START_STICKY
    }

    private fun startAsForegroundService() {
        val manager = getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            manager.createNotificationChannel(
                NotificationChannel(
                    CHANNEL_ID,
                    "YAGODKA floating panel",
                    NotificationManager.IMPORTANCE_LOW,
                ),
            )
        }

        val openApp = PendingIntent.getActivity(
            this,
            0,
            Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        val notification = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, CHANNEL_ID)
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
        }
            .setSmallIcon(android.R.drawable.ic_menu_view)
            .setContentTitle("YAGODKA активна")
            .setContentText("Плавающая панель включена. Нажмите, чтобы открыть приложение.")
            .setContentIntent(openApp)
            .setOngoing(true)
            .build()

        if (Build.VERSION.SDK_INT >= 34) {
            startForeground(
                NOTIFICATION_ID,
                notification,
                ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE,
            )
        } else {
            startForeground(NOTIFICATION_ID, notification)
        }
    }

    private fun showBubble() {
        removePanel()
        if (bubble != null) return

        val view = TextView(this).apply {
            text = "Y"
            textSize = 19f
            gravity = Gravity.CENTER
            setTextColor(0xFFFFFFFF.toInt())
            setPadding(dp(16), dp(12), dp(16), dp(12))
            background = roundedBackground(0xFFFF4DB8.toInt(), 100f)
            contentDescription = "Открыть панель YAGODKA"
            setOnClickListener { showPanel() }
        }
        bubble = view
        windowManager.addView(view, overlayParams(dp(54), dp(54)))
    }

    private fun showPanel() {
        removeBubble()
        if (panel != null) return

        val container = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(16), dp(16), dp(16))
            background = roundedBackground(0xF21A101D.toInt(), 22f).apply {
                setStroke(dp(1), 0x66FF8CDC)
            }
        }
        container.addView(label("YAGODKA", 19f, 0xFFFF8CDC.toInt()))
        container.addView(label("Быстрый доступ к нашим функциям", 12f, 0xFFB8AABF.toInt()))
        container.addView(action("Настройки YAGODKA") {
            openFeature(YagodkaSettingsActivity.createIntent(this))
        })
        container.addView(action("Voice Studio") {
            openFeature(VoiceStudioActivity.createIntent(this))
        })
        container.addView(action("Свернуть", 0xFFFF8CDC.toInt()) { showBubble() })
        container.addView(action("Выключить панель", 0xFFFF8A9B.toInt()) { stopSelf() })

        panel = container
        windowManager.addView(container, overlayParams(dp(260), WindowManager.LayoutParams.WRAP_CONTENT))
    }

    private fun label(value: String, size: Float, color: Int) = TextView(this).apply {
        text = value
        textSize = size
        setTextColor(color)
        setPadding(0, dp(4), 0, dp(6))
    }

    private fun action(
        value: String,
        color: Int = 0xFFF9F2FA.toInt(),
        onClick: () -> Unit,
    ) = TextView(this).apply {
        text = value
        textSize = 14f
        setTextColor(color)
        gravity = Gravity.CENTER_VERTICAL
        setPadding(dp(10), dp(12), dp(10), dp(12))
        isClickable = true
        isFocusable = false
        setOnClickListener { onClick() }
    }

    private fun openFeature(intent: Intent) {
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        startActivity(intent)
        showBubble()
    }

    private fun overlayParams(width: Int, height: Int) =
        WindowManager.LayoutParams(
            width,
            height,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
            PixelFormat.TRANSLUCENT,
        ).apply {
            gravity = Gravity.END or Gravity.CENTER_VERTICAL
            x = dp(8)
        }

    private fun roundedBackground(color: Int, radius: Float) =
        GradientDrawable().apply {
            setColor(color)
            cornerRadius = dp(radius.toInt()).toFloat()
        }

    private fun dp(value: Int): Int =
        (value * resources.displayMetrics.density).toInt()

    private fun removeBubble() {
        bubble?.let { runCatching { windowManager.removeView(it) } }
        bubble = null
    }

    private fun removePanel() {
        panel?.let { runCatching { windowManager.removeView(it) } }
        panel = null
    }

    override fun onDestroy() {
        removeBubble()
        removePanel()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
            stopForeground(STOP_FOREGROUND_REMOVE)
        } else {
            @Suppress("DEPRECATION")
            stopForeground(true)
        }
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        const val ACTION_STOP = "com.vknofeelings.yagodka.preview.action.STOP_OVERLAY"
        private const val CHANNEL_ID = "yagodka_overlay"
        private const val NOTIFICATION_ID = 7301
    }
}
