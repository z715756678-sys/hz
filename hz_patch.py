import re, pathlib
A = pathlib.Path('android/app'); M = A/'src/main'; J = M/'java/app/phonedive'
def edit(p, old, new, count=1):
    s = p.read_text()
    assert old in s, f'{p.name}: {old!r} not found'
    p.write_text(s.replace(old, new, count))

# colors follow the chosen theme
hexpat = re.compile(r'0x[0-9A-Fa-f]{8}\.toInt\(\)')
for p in J.glob('*.kt'):
    s = p.read_text()
    s = re.sub(r'const val (\w+) = (0x[0-9A-Fa-f]{8}\.toInt\(\))', r'val \1: Int get() = HzTheme.c(\2)', s)
    s = re.sub(r'(?<!HzTheme\.c\()' + hexpat.pattern, lambda m: f'HzTheme.c({m[0]})', s)
    p.write_text(s)

(J/'Hz.kt').write_text('''package app.phonedive

import android.animation.ObjectAnimator
import android.animation.ValueAnimator
import android.app.Activity
import android.content.ContentProvider
import android.content.ContentValues
import android.content.Context
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView

object HzTheme {
    var app: Context? = null
    val names = listOf("🟢 زمردي", "🌿 نعناعي", "🌊 سماوي", "🟣 بنفسجي")
    private val hues = floatArrayOf(145f, 168f, -1f, 265f)
    private val sp get() = app?.getSharedPreferences("hz", Context.MODE_PRIVATE)
    var index: Int
        get() = sp?.getInt("theme", 0) ?: 0
        set(v) { sp?.edit()?.putInt("theme", v)?.apply() }

    fun c(color: Int): Int {
        val hue = hues[index]
        val hsv = FloatArray(3)
        Color.colorToHSV(color, hsv)
        if (hue < 0 || hsv[0] !in 180f..250f) return color
        hsv[0] = hue
        return Color.HSVToColor(Color.alpha(color), hsv)
    }

    /** Reveals a reply a few characters at a time. */
    fun type(view: TextView, text: String) {
        ValueAnimator.ofInt(0, text.length).apply {
            duration = (text.length * 12L).coerceAtMost(1500L)
            addUpdateListener { view.text = text.substring(0, it.animatedValue as Int) }
            start()
        }
    }

    fun robot(context: Context) = TextView(context).apply {
        text = "🤖"
        textSize = 26f
        ObjectAnimator.ofFloat(this, "rotation", -12f, 12f).apply {
            duration = 600
            repeatCount = 5
            repeatMode = ValueAnimator.REVERSE
            start()
        }
    }
}

class HzInit : ContentProvider() {
    override fun onCreate(): Boolean { HzTheme.app = context?.applicationContext; return true }
    override fun query(u: Uri, p: Array<String>?, s: String?, a: Array<String>?, o: String?) = null
    override fun getType(u: Uri): String? = null
    override fun insert(u: Uri, v: ContentValues?): Uri? = null
    override fun delete(u: Uri, s: String?, a: Array<String>?) = 0
    override fun update(u: Uri, v: ContentValues?, s: String?, a: Array<String>?) = 0
}

class HzThemeActivity : Activity() {
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(48, 160, 48, 48)
        }
        box.addView(HzTheme.robot(this))
        HzTheme.names.forEachIndexed { i, name ->
            box.addView(Button(this).apply {
                text = if (i == HzTheme.index) "$name ✓" else name
                setOnClickListener { HzTheme.index = i; recreate() }
            })
        }
        box.addView(TextView(this).apply { text = "أغلق HZ وافتحه لتطبيق الثيم. تطوير HZ" })
        setContentView(box)
    }
}
''')

o = J/'Overlay.kt'
edit(o, 'box.addView(header)\n\n        // Scrollable', 'box.addView(header)\n        box.addView(HzTheme.robot(svc))\n\n        // Scrollable')
edit(o, '                this.text = text\n                textSize = 16f', '                HzTheme.type(this, text)\n                textSize = 16f')

# faster replies, free default
edit(J/'Prefs.kt', 'else "deepseek"', 'else "gemini_live"')
edit(J/'Prefs.kt', 'int("pause_ms", 800)', 'int("pause_ms", 600)')
edit(J/'OpenAIRealtime.kt', '"silence_duration_ms", 550', '"silence_duration_ms", 400')
edit(J/'GeminiLive.kt', 'END_SENSITIVITY_LOW', 'END_SENSITIVITY_HIGH')
edit(J/'OpenRouterCatalog.kt', '"deepseek/deepseek-v4.1-flash-1214"', '"openrouter/free"') if (J/'OpenRouterCatalog.kt').exists() else None
s = (J/'Updates.kt').read_text()
(J/'Updates.kt').write_text(s.replace('https://github.com/tamtom/phonedive/releases', 'http://127.0.0.1:9'))

# name, package, version
g = A/'build.gradle.kts'
edit(g, 'applicationId = "app.phonedive"', 'applicationId = "app.hz.assistant"')
edit(g, 'versionCode = 10', 'versionCode = 100')
for p in M.glob('res/values*/strings.xml'):
    p.write_text(p.read_text().replace('PhoneDive', 'HZ'))

edit(M/'AndroidManifest.xml', '</application>', '''    <provider android:name=".HzInit" android:authorities="app.hz.assistant.init" android:exported="false" />
        <activity android:name=".HzThemeActivity" android:exported="true" android:label="ثيمات HZ">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>''')
print('HZ patch applied')
