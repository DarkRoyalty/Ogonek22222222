package dev.yagodka.host;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;

/**
 * Minimal native YAGODKA settings surface for the VK 10.2 host integration.
 * It has no network, account, token, cookie, or VK API dependencies.
 */
public final class VkYagodkaSettingsActivity extends Activity {
    private static final int BG = Color.rgb(14, 8, 16);
    private static final int PANEL = Color.argb(18, 255, 255, 255);
    private static final int BORDER = Color.argb(41, 255, 140, 220);
    private static final int PINK = Color.rgb(255, 77, 184);
    private static final int TEXT = Color.rgb(248, 238, 247);
    private static final int MUTED = Color.rgb(184, 164, 183);

    public static void open(Context context) {
        Intent intent = new Intent(context, VkYagodkaSettingsActivity.class);
        if (!(context instanceof Activity)) {
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        }
        context.startActivity(intent);
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);
        getWindow().getDecorView().setSystemUiVisibility(0);

        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(BG);

        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(20), dp(28), dp(20), dp(28));
        scroll.addView(page);

        TextView title = text("YAGODKA", 30, PINK, true);
        page.addView(title, matchWrap());
        TextView subtitle = text("Настройки дополнительного оформления", 14, MUTED, false);
        LinearLayout.LayoutParams subParams = matchWrap();
        subParams.topMargin = dp(6);
        page.addView(subtitle, subParams);

        TextView section = text("Внешний вид", 19, TEXT, true);
        LinearLayout.LayoutParams sectionParams = matchWrap();
        sectionParams.topMargin = dp(28);
        page.addView(section, sectionParams);

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(16), dp(16), dp(16), dp(16));
        GradientDrawable surface = new GradientDrawable();
        surface.setColor(PANEL);
        surface.setCornerRadius(dp(18));
        surface.setStroke(dp(1), BORDER);
        card.setBackground(surface);
        LinearLayout.LayoutParams cardParams = matchWrap();
        cardParams.topMargin = dp(12);
        page.addView(card, cardParams);

        card.addView(text("YAGODKA Neon", 17, TEXT, true), matchWrap());
        TextView description = text(
            "Тёмная сливовая основа с розово-фиолетовыми акцентами. Оригинальные экраны VK не изменяются.",
            14, MUTED, false
        );
        LinearLayout.LayoutParams descParams = matchWrap();
        descParams.topMargin = dp(8);
        card.addView(description, descParams);

        Switch glow = new Switch(this);
        glow.setText("Свечение фона");
        glow.setTextColor(TEXT);
        glow.setTextSize(15);
        boolean glowEnabled = getPreferences(MODE_PRIVATE).getBoolean("glow", true);
        glow.setChecked(glowEnabled);
        applyGlow(page, glowEnabled);
        glow.setOnCheckedChangeListener((button, checked) -> {
            getPreferences(MODE_PRIVATE).edit().putBoolean("glow", checked).apply();
            applyGlow(page, checked);
        });
        LinearLayout.LayoutParams glowParams = matchWrap();
        glowParams.topMargin = dp(18);
        card.addView(glow, glowParams);

        TextView back = text("Вернуться в VK", 16, PINK, true);
        back.setGravity(Gravity.CENTER);
        back.setPadding(dp(16), dp(14), dp(16), dp(14));
        back.setOnClickListener(v -> finish());
        GradientDrawable button = new GradientDrawable();
        button.setColor(Color.argb(28, 255, 77, 184));
        button.setCornerRadius(dp(14));
        button.setStroke(dp(1), BORDER);
        back.setBackground(button);
        LinearLayout.LayoutParams backParams = matchWrap();
        backParams.topMargin = dp(24);
        page.addView(back, backParams);

        setContentView(scroll);
    }

    private void applyGlow(LinearLayout page, boolean enabled) {
        if (enabled) {
            GradientDrawable background = new GradientDrawable(
                GradientDrawable.Orientation.TOP_BOTTOM,
                new int[] { Color.rgb(43, 13, 38), BG }
            );
            page.setBackground(background);
        } else {
            page.setBackgroundColor(BG);
        }
    }

    private TextView text(String value, float size, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(color);
        if (bold) view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return view;
    }

    private LinearLayout.LayoutParams matchWrap() {
        return new LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        );
    }

    private int dp(int value) {
        return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
    }
}
