# HZ

قاعدة Android مبنية من **PhoneDive v1.0.8** مع الحفاظ على GPL-3.0
وعلى روابط التحكم وسير العمل الصوتي الأصلية.

## المرحلة 1

- الاسم المرئي: **HZ**
- معرّف الحزمة: `app.hz.assistant`
- الإصدار الداخلي: `1.0.8-hz1`
- شاشة فتح خضراء متحركة وعبارة «تطوير HZ»
- أيقونة خضراء للأندرويد
- لا تُضمّن مفاتيح API في الكود أو ملف البناء
- حفظ LICENSE وNOTICE من مشروع المصدر

## بناء APK من الهاتف

1. افتح صفحة المستودع واضغط **Settings**.
2. اختر **Secrets and variables** ثم **Actions**.
3. أضف الأسرار التالية:
   - `SIGNING_KEYSTORE_BASE64`
   - `SIGNING_STORE_PASSWORD`
   - `SIGNING_KEY_ALIAS`
   - `SIGNING_KEY_PASSWORD`
4. افتح **Actions** ثم اختر **Build HZ stage 1 APK** واضغط **Run workflow**.
5. عند اكتمال البناء، افتح تشغيل Workflow ونزّل Artifact المسمى `HZ-stage1-رقم التشغيل`.
