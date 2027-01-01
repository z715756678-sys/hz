import pathlib

A = pathlib.Path("app") if pathlib.Path("app").exists() else pathlib.Path("android/app")
M = A / "src/main"
J = M / "java/app/phonedive"


def edit(path: pathlib.Path, old: str, new: str) -> None:
    text = path.read_text()
    if old not in text:
        raise RuntimeError(f"{path}: expected text not found: {old!r}")
    path.write_text(text.replace(old, new, 1))


# Stage 1 identity: application ID, visible name, and launcher.
gradle = A / "build.gradle.kts"
edit(gradle, 'applicationId = "app.phonedive"', 'applicationId = "app.hz.assistant"')
edit(gradle, 'versionCode = 10', 'versionCode = 102')
edit(gradle, 'versionName = "1.0.8"', 'versionName = "1.0.8-hz2"')

for strings in M.glob("res/values*/strings.xml"):
    strings.write_text(strings.read_text().replace("PhoneDive", "HZ"))

manifest = M / "AndroidManifest.xml"
manifest_text = manifest.read_text()
main_launcher = '''        <activity android:name=".MainActivity" android:exported="true" android:launchMode="singleTask"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
'''
splash_activity = '''        <activity android:name=".HzSplashActivity" android:exported="true"
            android:theme="@style/Theme.PhoneDive">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>

        <activity android:name=".MainActivity" android:exported="true" android:launchMode="singleTask"
            android:windowSoftInputMode="adjustResize"/>
'''
if main_launcher not in manifest_text:
    raise RuntimeError("MainActivity launcher block not found")
manifest.write_text(manifest_text.replace(main_launcher, splash_activity, 1))

# Refresh visible product attribution while retaining upstream license files verbatim.
default_strings = M / "res/values/strings.xml"
arabic_strings = M / "res/values-ar/strings.xml"
for path in (default_strings, arabic_strings):
    text = path.read_text()
    if path == default_strings:
        extra = '''    <string name="theme_section_title">Appearance</string>
    <string name="theme_emerald">Emerald</string>
    <string name="theme_night">Night</string>
    <string name="theme_mint">Mint</string>
    <string name="theme_sky">Sky</string>
    <string name="theme_violet">Violet</string>
    <string name="theme_font_size">Text size</string>
    <string name="theme_font_small">Small</string>
    <string name="theme_font_normal">Default</string>
    <string name="theme_font_large">Large</string>
    <string name="theme_reduce_motion">Reduce animation</string>
    <string name="theme_developer">Developed by Hamza Sittin</string>
    <string name="perm_notifications_runtime">Notifications</string>
'''
    else:
        extra = '''    <string name="theme_section_title">المظهر</string>
    <string name="theme_emerald">زمردي</string>
    <string name="theme_night">ليلي</string>
    <string name="theme_mint">نعناعي</string>
    <string name="theme_sky">سماوي</string>
    <string name="theme_violet">بنفسجي</string>
    <string name="theme_font_size">حجم النص</string>
    <string name="theme_font_small">صغير</string>
    <string name="theme_font_normal">عادي</string>
    <string name="theme_font_large">كبير</string>
    <string name="theme_reduce_motion">تقليل الحركة</string>
    <string name="theme_developer">تطوير حمزه ستين</string>
    <string name="perm_notifications_runtime">الإشعارات</string>
'''
    if 'name="theme_section_title"' not in text:
        text = text.replace("</resources>", extra + "</resources>")
    path.write_text(text.replace("تطوير HZ", "تطوير حمزه ستين"))

# Keep original notices and license in the distributable assets.
assets = M / "assets"
assets.mkdir(parents=True, exist_ok=True)
license_source = pathlib.Path("../LICENSE")
notice_source = pathlib.Path("../NOTICE.md")
if license_source.exists():
    (assets / "HZ-LICENSE").write_text(license_source.read_text())
elif (assets / "PHONEDIVE-LICENSE").exists():
    (assets / "HZ-LICENSE").write_text((assets / "PHONEDIVE-LICENSE").read_text())
if notice_source.exists():
    (assets / "HZ-NOTICE.md").write_text(notice_source.read_text())

(J / "HzSplashActivity.kt").write_text('''package app.phonedive

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.animation.OvershootInterpolator
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView

class HzSplashActivity : Activity() {
    override fun onCreate(saved: Bundle?) {
        super.onCreate(saved)
        HzTheme.load(this)
        val root = FrameLayout(this).apply {
            setBackgroundColor(Color.parseColor("#18A765"))
            isClickable = true
        }
        val mark = TextView(this).apply {
            text = "HZ"
            textSize = 56f
            typeface = Typeface.DEFAULT_BOLD
            setTextColor(Color.WHITE)
            gravity = Gravity.CENTER
            alpha = 0f
            scaleX = 0.72f
            scaleY = 0.72f
        }
        val credit = TextView(this).apply {
            text = "تطوير حمزه ستين"
            textSize = 18f
            setTextColor(Color.WHITE)
            gravity = Gravity.CENTER
            alpha = 0f
        }
        val brand = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            addView(mark)
            addView(credit)
        }
        root.addView(brand, FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.WRAP_CONTENT,
            Gravity.CENTER
        ))
        setContentView(root)

        if (HzTheme.reduceMotion) {
            mark.alpha = 1f
            mark.scaleX = 1f
            mark.scaleY = 1f
            credit.alpha = 1f
        } else {
            mark.animate()
                .alpha(1f).scaleX(1f).scaleY(1f).setDuration(520)
                .setInterpolator(OvershootInterpolator()).start()
            credit.animate().alpha(1f).setStartDelay(280).setDuration(420).start()
        }

        root.setOnClickListener { openMain() }
        Handler(Looper.getMainLooper()).postDelayed({ openMain() }, if (HzTheme.reduceMotion) 250L else 1500L)
    }

    private fun openMain() {
        if (isFinishing) return
        startActivity(Intent(this, MainActivity::class.java))
        finish()
    }
}
''')

(J / "HzTheme.kt").write_text('''package app.phonedive

import android.content.Context
import android.content.res.Configuration
import android.graphics.Color
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.os.Handler
import android.os.Looper
import android.view.View

class HzRobotView(context: Context) : View(context) {
    var live = false
        set(value) { field = value; invalidate() }
    var alert = false
        set(value) { field = value; invalidate() }
    private var blink = false
    private val handler = Handler(Looper.getMainLooper())
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val blinkTask = object : Runnable {
        override fun run() {
            if (!isAttachedToWindow || HzTheme.reduceMotion) return
            blink = true
            invalidate()
            handler.postDelayed({
                blink = false
                invalidate()
                handler.postDelayed(this, 2900L)
            }, 130L)
        }
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        if (!HzTheme.reduceMotion) handler.postDelayed(blinkTask, 1200L)
    }

    override fun onDetachedFromWindow() {
        handler.removeCallbacksAndMessages(null)
        super.onDetachedFromWindow()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val side = minOf(width, height).toFloat()
        if (side <= 0f) return
        val save = canvas.save()
        canvas.translate((width - side) / 2f, (height - side) / 2f)
        canvas.scale(side / 200f, side / 200f)

        paint.style = Paint.Style.FILL
        paint.color = if (live) 0x4437D99A else 0x2237D99A
        canvas.drawCircle(100f, 104f, 94f, paint)
        paint.color = if (alert) 0xFFEF6A63.toInt() else HzTheme.accentForTheme()
        canvas.drawRoundRect(RectF(27f, 56f, 54f, 132f), 13f, 13f, paint)
        canvas.drawRoundRect(RectF(146f, 56f, 173f, 132f), 13f, 13f, paint)
        paint.color = 0xFFFFFFFF.toInt()
        canvas.drawRoundRect(RectF(36f, 34f, 164f, 155f), 40f, 40f, paint)
        paint.color = if (alert) 0xFFEF6A63.toInt() else HzTheme.accentForTheme()
        canvas.drawRoundRect(RectF(92f, 18f, 108f, 43f), 8f, 8f, paint)
        canvas.drawCircle(100f, 16f, 8f, paint)
        paint.color = 0xFF143126.toInt()
        if (blink) {
            paint.strokeWidth = 5f
            paint.strokeCap = Paint.Cap.ROUND
            canvas.drawLine(65f, 91f, 82f, 91f, paint)
            canvas.drawLine(118f, 91f, 135f, 91f, paint)
        } else {
            canvas.drawCircle(73f, 90f, 7f, paint)
            canvas.drawCircle(127f, 90f, 7f, paint)
        }
        paint.color = if (alert) 0xFFEF6A63.toInt() else 0xFF20A874.toInt()
        val mouth = if (live) RectF(83f, 112f, 117f, 135f) else RectF(87f, 116f, 113f, 122f)
        canvas.drawRoundRect(mouth, 10f, 10f, paint)
        canvas.restoreToCount(save)
    }
}

object HzTheme {
    private val colors = intArrayOf(
        Color.rgb(24, 153, 99),
        Color.rgb(110, 125, 255),
        Color.rgb(22, 166, 139),
        Color.rgb(35, 136, 232),
        Color.rgb(150, 94, 220),
    )
    @Volatile var index = 0
        private set
    @Volatile var reduceMotion = false
        private set
    @Volatile var fontIndex = 1
        private set

    fun load(context: Context) {
        val prefs = context.getSharedPreferences("phonedive", Context.MODE_PRIVATE)
        index = prefs.getInt("hz_theme", 0).coerceIn(0, colors.lastIndex)
        reduceMotion = prefs.getBoolean("hz_reduce_motion", false)
        fontIndex = prefs.getInt("hz_font", 1).coerceIn(0, 2)
    }

    fun setTheme(context: Context, value: Int) {
        index = value.coerceIn(0, colors.lastIndex)
        context.getSharedPreferences("phonedive", Context.MODE_PRIVATE)
            .edit().putInt("hz_theme", index).apply()
    }

    fun setReduceMotion(context: Context, value: Boolean) {
        reduceMotion = value
        context.getSharedPreferences("phonedive", Context.MODE_PRIVATE)
            .edit().putBoolean("hz_reduce_motion", value).apply()
    }

    fun setFont(context: Context, value: Int) {
        fontIndex = value.coerceIn(0, 2)
        context.getSharedPreferences("phonedive", Context.MODE_PRIVATE)
            .edit().putInt("hz_font", fontIndex).apply()
    }

    fun scaledContext(context: Context): Context {
        val scale = floatArrayOf(0.92f, 1f, 1.15f)[fontIndex]
        val config = Configuration(context.resources.configuration)
        config.fontScale = (config.fontScale * scale).coerceIn(0.8f, 1.4f)
        return context.createConfigurationContext(config)
    }

    fun accent(original: Int): Int {
        if (index == 1) {
            val hsv = FloatArray(3)
            Color.colorToHSV(original, hsv)
            if (hsv[1] > 0.22f && hsv[0] in 150f..255f) {
                val target = FloatArray(3)
                Color.colorToHSV(colors[index], target)
                hsv[0] = target[0]
                return Color.HSVToColor(Color.alpha(original), hsv)
            }
            return original
        }
        val hsv = FloatArray(3)
        Color.colorToHSV(original, hsv)
        if (hsv[1] < 0.18f || hsv[0] !in 150f..255f) return original
        val target = FloatArray(3)
        Color.colorToHSV(colors[index], target)
        hsv[0] = target[0]
        return Color.HSVToColor(Color.alpha(original), hsv)
    }

    fun ink(original: Int): Int = if (index == 1) Color.rgb(239, 242, 250) else original
    fun detail(original: Int): Int = if (index == 1) Color.rgb(184, 194, 214) else accent(original)
    fun muted(original: Int): Int = if (index == 1) Color.rgb(146, 160, 185) else accent(original)
    fun page(original: Int): Int = if (index == 1) Color.rgb(18, 24, 38) else accent(original)
    fun calmPage(original: Int): Int = if (index == 1) Color.rgb(25, 32, 49) else accent(original)
    fun sheet(original: Int): Int = if (index == 1) Color.rgb(20, 27, 42) else accent(original)
    fun card(original: Int): Int = if (index == 1) 0xE0273044.toInt() else original
    fun field(original: Int): Int = if (index == 1) 0xF01B2437.toInt() else original
    fun line(original: Int): Int = if (index == 1) 0x447F8CA7 else accent(original)
    fun accentForTheme(): Int = colors[index]
}
''')

# Make the existing palette respond to the saved appearance preference.
theme_source = M / "java/app/phonedive/DiveTheme.kt"
theme_text = theme_source.read_text()
for old, new in (
    ("const val INK = 0xFF0C1E38.toInt()", "val INK get() = HzTheme.ink(0xFF0C1E38.toInt())"),
    ("const val DETAIL = 0xFF47607F.toInt()", "val DETAIL get() = HzTheme.detail(0xFF47607F.toInt())"),
    ("const val MUTED = 0xFF69819E.toInt()", "val MUTED get() = HzTheme.muted(0xFF69819E.toInt())"),
    ("const val HAIRLINE = 0x180C1E38", "val HAIRLINE get() = HzTheme.line(0x180C1E38)"),
    ("const val SKY_TOP = 0xFFCEEAFF.toInt()", "val SKY_TOP get() = HzTheme.page(0xFFCEEAFF.toInt())"),
    ("const val SKY_CALM_TOP = 0xFFE2F2FF.toInt()", "val SKY_CALM_TOP get() = HzTheme.calmPage(0xFFE2F2FF.toInt())"),
    ("const val SKY_SHEET = 0xFFEFF7FE.toInt()", "val SKY_SHEET get() = HzTheme.sheet(0xFFEFF7FE.toInt())"),
    ("const val CARD_FILL = 0xDCFFFFFF.toInt()", "val CARD_FILL get() = HzTheme.card(0xDCFFFFFF.toInt())"),
    ("const val FIELD_FILL = 0xEEFFFFFF.toInt()", "val FIELD_FILL get() = HzTheme.field(0xEEFFFFFF.toInt())"),
    ("const val SKY_BLUE = 0xFF218DFA.toInt()", "val SKY_BLUE get() = HzTheme.accent(0xFF218DFA.toInt())"),
    ("const val SKY_START = 0xFF2693FC.toInt()", "val SKY_START get() = HzTheme.accent(0xFF2693FC.toInt())"),
    ("const val SKY_DEEP = 0xFF106CE2.toInt()", "val SKY_DEEP get() = HzTheme.accent(0xFF106CE2.toInt())"),
    ("const val SKY_CYAN = 0xFF4CC2F9.toInt()", "val SKY_CYAN get() = HzTheme.accent(0xFF4CC2F9.toInt())"),
    ("const val SEA = 0xFF0D9488.toInt()", "val SEA get() = HzTheme.accent(0xFF0D9488.toInt())"),
    ("const val SEA_LIGHT = 0xFF14B8A6.toInt()", "val SEA_LIGHT get() = HzTheme.accent(0xFF14B8A6.toInt())"),
    ("enum class Hue(val start: Int, val end: Int) {", "enum class Hue(private val rawStart: Int, private val rawEnd: Int) {"),
    ("        TEAL(0xFFC2F7ED.toInt(), 0xFF7FE0D4.toInt()),\n    }", "        TEAL(0xFFC2F7ED.toInt(), 0xFF7FE0D4.toInt());\n        val start get() = HzTheme.accent(rawStart)\n        val end get() = HzTheme.accent(rawEnd)\n    }"),
):
    if old not in theme_text:
        raise RuntimeError(f"DiveTheme.kt: expected palette entry missing: {old}")
    theme_text = theme_text.replace(old, new, 1)
theme_text = theme_text.replace(
    "Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) > 0f",
    "!HzTheme.reduceMotion && Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) > 0f",
    1,
)
theme_source.write_text(theme_text)

# Apply appearance preferences before the native activity caches its palette fields.
main_activity = J / "MainActivity.kt"
main_text = main_activity.read_text()
main_text = main_text.replace(
    "    private val bgPage = DivePalette.SKY_SHEET\n"
    "    private val bgCard = DivePalette.CARD_FILL\n"
    "    private val bgField = DivePalette.FIELD_FILL\n"
    "    private val strokeSubtle = DivePalette.HAIRLINE\n"
    "    private val textPrimary = DivePalette.INK\n"
    "    private val textMuted = DivePalette.DETAIL\n"
    "    private val textHint = DivePalette.MUTED\n"
    "    private val accentBlue = DivePalette.SKY_BLUE\n"
    "    private val accentBlueDeep = DivePalette.SKY_DEEP\n"
    "    private val accentGreen = DivePalette.SEA\n"
    "    private val accentRed = DivePalette.CORAL_DEEP",
    "    private val bgPage get() = DivePalette.SKY_SHEET\n"
    "    private val bgCard get() = DivePalette.CARD_FILL\n"
    "    private val bgField get() = DivePalette.FIELD_FILL\n"
    "    private val strokeSubtle get() = DivePalette.HAIRLINE\n"
    "    private val textPrimary get() = DivePalette.INK\n"
    "    private val textMuted get() = DivePalette.DETAIL\n"
    "    private val textHint get() = DivePalette.MUTED\n"
    "    private val accentBlue get() = DivePalette.SKY_BLUE\n"
    "    private val accentBlueDeep get() = DivePalette.SKY_DEEP\n"
    "    private val accentGreen get() = DivePalette.SEA\n"
    "    private val accentRed get() = DivePalette.CORAL_DEEP",
    1,
)
main_text = main_text.replace(
    "        val lang = Prefs(newBase).appLanguage\n"
    "        super.attachBaseContext(Strings.localizedContext(newBase, lang))",
    "        HzTheme.load(newBase)\n"
    "        val lang = Prefs(newBase).appLanguage\n"
    "        super.attachBaseContext(HzTheme.scaledContext(Strings.localizedContext(newBase, lang)))",
    1,
)
main_text = main_text.replace(
    "    private lateinit var appLangHint: TextView\n",
    "    private lateinit var appLangHint: TextView\n"
    "    private lateinit var themeBar: LinearLayout\n"
    "    private lateinit var fontBar: LinearLayout\n",
    1,
)
main_text = main_text.replace(
    "    private lateinit var heroCloud: DiveCloudView\n",
    "    private lateinit var heroCloud: HzRobotView\n",
    1,
)
main_text = main_text.replace(
    "        heroCloud = DiveCloudView(this)\n",
    "        heroCloud = HzRobotView(this)\n",
    1,
)
main_text = main_text.replace(
    "        settingsPage.addView(appLangCard, lp(bottom = 18))\n",
    '''        settingsPage.addView(appLangCard, lp(bottom = 18))

        settingsPage.addView(sectionLabel(getString(R.string.theme_section_title)), lp(bottom = 8))
        val appearanceCard = card()
        appearanceCard.addView(rowLabel(getString(R.string.theme_section_title)), lp(bottom = 6))
        themeBar = segmentedContainer()
        appearanceCard.addView(themeBar, lp(bottom = 10))
        appearanceCard.addView(rowLabel(getString(R.string.theme_font_size)), lp(bottom = 6))
        fontBar = segmentedContainer()
        appearanceCard.addView(fontBar, lp(bottom = 8))
        appearanceCard.addView(switchRow(getString(R.string.theme_reduce_motion), HzTheme.reduceMotion) {
            HzTheme.setReduceMotion(this, it)
            recreate()
        }, lp(bottom = 8))
        appearanceCard.addView(mutedText(getString(R.string.theme_developer)))
        settingsPage.addView(appearanceCard, lp(bottom = 18))
''',
    1,
)
main_text = main_text.replace(
    "        renderAppLanguageControls()\n",
    "        renderAppLanguageControls()\n        renderThemeControls()\n",
    1,
)
theme_controls = '''    private fun renderThemeControls() {
        themeBar.removeAllViews()
        listOf(
            R.string.theme_emerald,
            R.string.theme_night,
            R.string.theme_mint,
            R.string.theme_sky,
            R.string.theme_violet,
        ).forEachIndexed { index, label ->
            themeBar.addView(segmentBtn(getString(label), HzTheme.index == index) {
                if (HzTheme.index == index) return@segmentBtn
                HzTheme.setTheme(this, index)
                recreate()
            })
        }
        fontBar.removeAllViews()
        listOf(
            R.string.theme_font_small,
            R.string.theme_font_normal,
            R.string.theme_font_large,
        ).forEachIndexed { index, label ->
            fontBar.addView(segmentBtn(getString(label), HzTheme.fontIndex == index) {
                if (HzTheme.fontIndex == index) return@segmentBtn
                HzTheme.setFont(this, index)
                recreate()
            })
        }
    }

'''
if "private fun renderThemeControls()" not in main_text:
    main_text = main_text.replace("    private fun renderAppLanguageControls() {", theme_controls + "    private fun renderAppLanguageControls() {", 1)

main_text = main_text.replace(
    "        optionalPermList.addView(accessRow(getString(R.string.allow_screens), prefs.screenshotConsent) {",
    '''        if (Build.VERSION.SDK_INT >= 33) {
            val notifications = checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
            optionalPermList.addView(accessRow(getString(R.string.perm_notifications_runtime), notifications) {
                if (!notifications) requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 45)
            })
            optionalPermList.addView(divider())
        }
        optionalPermList.addView(accessRow(getString(R.string.allow_screens), prefs.screenshotConsent) {''',
    1,
)
main_activity.write_text(main_text)

# Keep Android-native permission prompts user-controlled and make free voice the first-run path.
prefs_source = J / "Prefs.kt"
edit(
    prefs_source,
    'get() = sp.getString("provider", null) ?: if (!geminiKey.isNullOrBlank()) "gemini_live" else "deepseek"',
    'get() = sp.getString("provider", null) ?: "gemini_live"',
)
edit(prefs_source, 'int("pause_ms", 800)', 'int("pause_ms", 600)')
openrouter_source = J / "OpenRouter.kt"
edit(openrouter_source, 'const val DEFAULT_MODEL = "deepseek/deepseek-v4.1-flash-1214"', 'const val DEFAULT_MODEL = "openrouter/free"')
edit(
    openrouter_source,
    '        OpenRouterModelInfo("deepseek/deepseek-v4.1-flash-1214", "DeepSeek V4.1 Flash", true, "", 0),\n',
    '        OpenRouterModelInfo("deepseek/deepseek-v4.1-flash-1214", "DeepSeek V4.1 Flash", true, "", 0),\n'
    '        OpenRouterModelInfo("openrouter/free", "Free model router", true, "Free", 0),\n',
)
edit(
    main_activity,
    'val pauses = listOf(800, 1200, 1800, 2500)',
    'val pauses = listOf(400, 600, 800, 1200, 1800, 2500)',
)

# Match system surfaces to the green HZ identity while retaining per-theme in-app colors.
styles = M / "res/values/styles.xml"
styles_text = styles.read_text().replace(
    '<item name="colorPrimary">#218DFA</item>',
    '<item name="colorPrimary">#189963</item>',
    1,
).replace(
    '<item name="colorSecondary">#0D9488</item>',
    '<item name="colorSecondary">#16A68B</item>',
    1,
)
(styles).write_text(styles_text)

theme_text = theme_source.read_text().replace(
    "val flags = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS or\n"
    "                    WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS\n"
    "                w.insetsController?.setSystemBarsAppearance(flags, flags)",
    "val mask = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS or\n"
    "                    WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS\n"
    "                val flags = if (HzTheme.index == 1) 0 else mask\n"
    "                w.insetsController?.setSystemBarsAppearance(flags, mask)",
    1,
)
theme_source.write_text(theme_text)

# Green launcher icon for adaptive and legacy resources.
drawable = M / "res/drawable"
drawable.mkdir(parents=True, exist_ok=True)
(drawable / "ic_launcher_background_hz.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:angle="270" android:startColor="#20C77A" android:centerColor="#18A765" android:endColor="#087A49" android:type="linear"/>
</shape>
''')
(drawable / "ic_launcher_foreground_hz.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#FFFFFF" android:pathData="M27,25h10v24h20V25h10v58H57V59H37v24H27z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M72,25h25v8L79,73h18v10H70v-8l18-40H72z"/>
</vector>
''')

for icon in (M / "res/mipmap-anydpi-v26").glob("ic_launcher*.xml"):
    icon.write_text('''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background_hz"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground_hz"/>
</adaptive-icon>
''')

(drawable / "ic_launcher_hz.xml").write_text('''<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:drawable="@drawable/ic_launcher_background_hz"/>
    <item android:drawable="@drawable/ic_launcher_foreground_hz"/>
</layer-list>
''')
edit(manifest, 'android:icon="@mipmap/ic_launcher"', 'android:icon="@drawable/ic_launcher_hz"')
edit(manifest, 'android:roundIcon="@mipmap/ic_launcher_round"', 'android:roundIcon="@drawable/ic_launcher_hz"')

print("HZ stage 2 branding, permissions UX and appearance patch applied")
