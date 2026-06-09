# 🩺 Medivue AI — Intelligent Health Insight System

> Educational AI-powered symptom checker | Not a medical diagnostic tool

---

## 🚀 خطوات الرفع على Streamlit Cloud (موقع مجاني)

### الخطوة 1 — حمّل المشروع على GitHub

1. روح على [github.com](https://github.com) وسجّل دخول (أو أنشئ حساب مجاني)
2. اضغط **New Repository**
3. اسمه: `medivue-ai`
4. اتركه **Public**
5. اضغط **Create repository**

ثم ارفع الملفات:
```bash
cd medivue_ai
git init
git add .
git commit -m "Initial commit - Medivue AI"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/medivue-ai.git
git push -u origin main
```

> **بديل أسهل:** في GitHub، اضغط "uploading an existing file" وارفع كل الملفات يدوياً

---

### الخطوة 2 — ارفع على Streamlit Cloud

1. روح على [share.streamlit.io](https://share.streamlit.io)
2. سجّل دخول بـ GitHub
3. اضغط **New app**
4. اختر الـ repository اللي رفعته
5. في حقل **Main file path** اكتب: `streamlit_app.py`
6. اضغط **Deploy**

✅ **خلال دقيقتين** يطلع لك رابط مثل:
```
https://YOUR_USERNAME-medivue-ai.streamlit.app
```

---

## 📱 تحويله لتطبيق APK للأندرويد

### الطريقة 1 — PWABuilder (الأسهل، مجاني)

بعد ما يطلع رابط موقعك من Streamlit Cloud:

1. روح على [pwabuilder.com](https://www.pwabuilder.com)
2. أدخل رابط موقعك مثلاً:
   ```
   https://YOUR_USERNAME-medivue-ai.streamlit.app
   ```
3. اضغط **Start**
4. لما يحلّل الموقع، اضغط **Package for stores**
5. اختر **Android**
6. اضغط **Generate Package**
7. حمّل الـ `.apk` أو `.aab`

> ⚠️ لتثبيت APK على أندرويد: فعّل **"Unknown Sources"** في الإعدادات

---

### الطريقة 2 — WebAPK عبر Chrome (بدون أي برنامج)

1. افتح رابط موقعك في **Chrome** على أندرويد
2. اضغط **⋮** (ثلاث نقاط) في الأعلى
3. اختر **"Add to Home Screen"** أو **"Install App"**
4. سيتثبت التطبيق على شاشتك مثل أي تطبيق أندرويد عادي

---

### الطريقة 3 — Android Studio (متقدم)

```bash
# تأكد من تثبيت Android Studio + Node.js أولاً
npm install -g @bubblewrap/cli
bubblewrap init --manifest https://YOUR_USERNAME-medivue-ai.streamlit.app/manifest.json
bubblewrap build
# النتيجة: app-release-unsigned.apk
```

---

## 🖥️ تشغيل محلي

```bash
# 1. تثبيت المكتبات
pip install -r requirements.txt

# 2. تشغيل
streamlit run streamlit_app.py
```

**بيانات الدخول:** `demo` / `medivue2024`

---

## 📁 هيكل المشروع

```
medivue_ai/
├── streamlit_app.py          ← نقطة الدخول (للرفع)
├── requirements.txt
├── .streamlit/
│   └── config.toml           ← إعدادات الثيم والسيرفر
├── app/
│   ├── streamlit_app.py      ← الـ app الرئيسي
│   ├── pwa_inject.py         ← دعم التطبيق المحمول
│   ├── static/               ← أيقونات + manifest
│   └── pages/
│       ├── login.py
│       ├── profile.py
│       ├── symptom_checker.py
│       └── disease_explorer.py
├── data/raw/                 ← الداتاسيت
├── data/processed/           ← البيانات المعالجة
├── models/                   ← الموديلات المدربة
├── src/                      ← كود Python النظيف
├── notebooks/                ← Jupyter notebooks
├── visuals/                  ← الرسومات
└── report/report.pdf         ← التقرير
```

---

## ⚠️ تنبيه

هذا النظام **تعليمي فقط** وليس أداة تشخيص طبي.
استشر طبيباً مختصاً لأي قرار صحي.
