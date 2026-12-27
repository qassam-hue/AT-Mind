# TA-Mind Relay — الخدمة الوسيطة

خدمة FastAPI صغيرة تحتفظ بمفتاح Gemini الخاص بصاحب المشروع **على الخادم فقط** وتطبّق حدود استخدام يومية،
حتى يستطيع الطالب/المعيد استخدام `TA-Mind.exe` مباشرةً **بدون إدخال أي مفتاح**.

```
TA-Mind.exe (جهاز المستخدم)  →  TA-Mind Relay (Render)  →  Gemini
      لا يحتوي أي مفتاح            المفتاح في متغيّر بيئة سرّي        بمفتاح المالك
```

## نقاط النهاية

| Method | Path | الوصف |
|---|---|---|
| GET | `/health` | فحص الحياة (`{"status":"ok","service":"ta-mind-relay"}`) |
| GET | `/relay/status?device_id=...` | حالة الخدمة + حدود الاستخدام المتبقية لهذا الجهاز/الشبكة/العموم |
| POST | `/relay/generate` | `{device_id, prompt, images:[{mime_type,data}], output_schema?, app_version?}` → `{text, usage}` |
| GET | `/docs` | Swagger UI |

## متغيّرات البيئة

| المتغيّر | الافتراضي | الوصف |
|---|---|---|
| `GEMINI_API_KEY` | — (سرّي) | مفتاح المالك — يُضبط في لوحة Render فقط ولا يُكتب في الكود |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | الموديل المستخدم |
| `DEVICE_DAILY_LIMIT` | `3` | حد التقييمات الحقيقية اليومية لكل جهاز (`-1` = بلا حد) |
| `IP_DAILY_LIMIT` | `5` | حد يومي لكل عنوان IP (`-1` = بلا حد) |
| `GLOBAL_DAILY_LIMIT` | `30` | سقف يومي عام للخدمة كلها (`-1` = بلا حد) |
| `TZ_OFFSET_HOURS` | `3` | إزاحة المنطقة الزمنية لتحديد بداية اليوم (UTC+3) |
| `MAX_IMAGES` | `12` | أقصى عدد صفحات (صور) للطلب الواحد |
| `MAX_BODY_MB` | `45` | أقصى حجم لطلب JSON |
| `MAX_OUTPUT_TOKENS` | `4096` | حد إخراج Gemini |
| `GEMINI_TIMEOUT_SECONDS` | `105` | مهلة نداء Gemini |
| `RELAY_DB_PATH` | `relay/data/relay_usage.sqlite3` | ملف عدّادات SQLite (قرص Render مؤقت — قد تُصفَّر عند إعادة التشغيل) |

> عند فشل نداء Gemini لأي سبب (شبكة/مهلة/ضغط) **يُعاد الحجز تلقائياً** فلا تُخصم المحاولة الفاشلة من حصة المستخدم.

## النشر على Render (مرة واحدة)

1. ادخل إلى [dashboard.render.com](https://dashboard.render.com) بحساب GitHub (`qassam-hue`).
2. **New → Blueprint** → اختر مستودع `qassam-hue/TA-Mind` → Render يقرأ `render.yaml` من جذر المستودع.
3. عند الطلب أدخل قيمة `GEMINI_API_KEY` (مفتاحك من Google AI Studio). لا يُحفظ في Git أبداً.
4. اضغط **Apply** وانتظر انتهاء أول بناء (Docker، دقائق قليلة).
5. الرابط المتوقع: `https://ta-mind-relay.onrender.com` (إن كان الاسم محجوزاً سيعطيك Render اسماً آخر — حدّث `RELAY_URL` في `backend/app/core/config.py` وأعد بناء الـ exe).

### ملاحظات الخطة المجانية

- الخدمة تنام بعد ~15 دقيقة خمول؛ أول طلب بعدها قد يأخذ 30–60 ثانية (الـ exe يعرض تنبيهاً بذلك).
- القرص مؤقت: عدّادات SQLite قد تُصفَّر عند إعادة النشر/التشغيل. حصة Gemini المجانية نفسها تبقى الحدّ الأدنى للحماية.
- لتغيير الحدود لاحقاً: عدّل متغيّرات البيئة في لوحة Render (Environment) — **بدون إعادة بناء الـ exe**.

## تشغيل واختبار محلياً

```powershell
cd relay
pip install -r requirements.txt
$env:GEMINI_API_KEY = "ضع مفتاحك هنا"
$env:RELAY_DB_PATH  = "$env:TEMP\ta-mind-relay-test.sqlite3"
uvicorn relay_server:app --host 127.0.0.1 --port 8787
```

الاختبارات (بدون شبكة):

```powershell
# من جذر المستودع
backend\.venv\Scripts\python.exe -m pytest relay/tests -q
```
