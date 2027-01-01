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
edit(gradle, 'versionCode = 10', 'versionCode = 101')
edit(gradle, 'versionName = "1.0.8"', 'versionName = "1.0.8-hz1"')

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
            text = "تطوير HZ"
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

        mark.animate()
            .alpha(1f).scaleX(1f).scaleY(1f).setDuration(520)
            .setInterpolator(OvershootInterpolator()).start()
        credit.animate().alpha(1f).setStartDelay(280).setDuration(420).start()

        root.setOnClickListener { openMain() }
        Handler(Looper.getMainLooper()).postDelayed({ openMain() }, 1500)
    }

    private fun openMain() {
        if (isFinishing) return
        startActivity(Intent(this, MainActivity::class.java))
        finish()
    }
}
''')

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

print("HZ stage 1 identity patch applied")
