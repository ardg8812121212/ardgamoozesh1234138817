# راهنمای کامل دیپلوی Armin AI

## 🎯 آماده‌سازی نهایی

### ۱. کلیدهای API را دریافت کنید

#### Gemini AI API Key:
1. به [Google AI Studio](https://makersuite.google.com/app/apikey) بروید
2. "Create API Key" را کلیک کنید
3. کلید را کپی کرده و ذخیره کنید

#### Google Search API (اختیاری برای جستجوی پیشرفته):
1. به [Google Cloud Console](https://console.cloud.google.com/) بروید
2. یک پروژه جدید ایجاد کنید
3. APIs & Services > Library را انتخاب کنید
4. "Custom Search API" را فعال کنید
5. APIs & Services > Credentials را انتخاب کنید
6. "Create Credentials" > "API Key" را انتخاب کنید
7. [Custom Search Engine](https://cse.google.com/) را باز کنید
8. یک Search Engine جدید ایجاد کنید
9. CX (Search Engine ID) را کپی کنید

## 🚀 دیپلوی روی Render (پیشنهادی)

### مرحله ۱: ریپازیتوری گیت‌هاب را ایجاد کنید

```bash
# ترمینال را باز کنید و به پوشه پروژه بروید
cd path/to/armin-ai

# اگر هنوز گیت init نکرده‌اید:
git init
git add .
git commit -m "Initial commit"

# ریپازیتوری گیت‌هاب را ایجاد کنید:
# 1. به https://github.com/new بروید
# 2. نام ریپازیتوری: armin-ai
# 3. Public انتخاب کنید
# 4. Create repository را کلیک کنید

# پروژه را به گیت‌هاب push کنید:
git remote add origin https://github.com/YOUR_USERNAME/armin-ai.git
git branch -M main
git push -u origin main
```

### مرحله ۲: دیپلوی روی Render

1. به [Render.com](https://render.com) بروید
2. با گیت‌هاب ثبت‌نام کنید
3. روی "New +" کلیک کنید
4. "Web Service" را انتخاب کنید

5. **تنظیمات Web Service:**
   - **Name**: `armin-ai` یا `armin-ai-edu`
   - **Runtime**: `Python 3`
   - **Build Command**:
     ```bash
     pip install -r requirements.txt
     python manage.py collectstatic --noinput --clear
     python manage.py migrate --noinput
     ```
   - **Start Command**:
     ```bash
     gunicorn armin_ai.wsgi:application --bind 0.0.0.0:$PORT
     ```

6. **متغیرهای محیطی (Environment Variables):**
   ```
   DJANGO_SETTINGS_MODULE=armin_ai.settings
   DEBUG=False
   SECRET_KEY=your-super-secret-key-here-make-it-long-and-random
   ALLOWED_HOSTS=https://armin-ai.onrender.com
   GEMINI_API_KEY=your_gemini_api_key_here
   GOOGLE_SEARCH_API_KEY=your_google_search_key (اختیاری)
   GOOGLE_SEARCH_CX=your_search_engine_cx (اختیاری)
   ```

7. **Database**: SQLite (برای شروع رایگان کافی است)

8. روی "Create Web Service" کلیک کنید

9. **صبر کنید** تا دیپلوی کامل شود (۵-۱۰ دقیقه)

## 🌐 دسترسی به برنامه

پس از دیپلوی موفق، Render یک URL مانند `https://armin-ai.onrender.com` به شما می‌دهد.

### صفحاتی که باید تست کنید:
- `https://your-app-name.onrender.com/` - صفحه اصلی
- `https://your-app-name.onrender.com/chat/` - چت با Armin AI
- `https://your-app-name.onrender.com/expert-assistant/` - حالت‌های متخصص
- `https://your-app-name.onrender.com/image-generator/` - تولید تصویر
- `https://your-app-name.onrender.com/content-creator/` - ایجاد محتوا
- `https://your-app-name.onrender.com/file-analyzer/` - تحلیل فایل

## 🛠️ عیب‌یابی مشکلات رایج

### خطای "Application failed to respond"
```
# بررسی logs در Render dashboard
# معمولاً مشکل در متغیرهای محیطی یا database است
```

### خطای "Static files not loading"
```
# مطمئن شوید collectstatic در Build Command اجرا شده
python manage.py collectstatic --noinput --clear
```

### خطای API
```
# مطمئن شوید GEMINI_API_KEY درست تنظیم شده
# بررسی کنید که API key فعال باشد
```

## 📱 دیپلوی روی پلتفرم‌های دیگر

### Railway (رایگان):
1. به [Railway.app](https://railway.app) بروید
2. با گیت‌هاب connect کنید
3. پروژه را انتخاب کنید
4. Railway به طور خودکار تنظیمات را تشخیص می‌دهد

### Vercel (برای API):
1. به [Vercel.com](https://vercel.com) بروید
2. گیت‌هاب را connect کنید
3. تنظیمات موجود در `vercel.json` استفاده می‌شود

### PythonAnywhere (رایگان):
1. به [PythonAnywhere.com](https://pythonanywhere.com) بروید
2. حساب رایگان ایجاد کنید
3. Web > Add a new web app
4. Django را انتخاب کنید
5. کد را آپلود یا از گیت clone کنید

## 🔧 تنظیمات پیشرفته

### استفاده از PostgreSQL (برای production واقعی):
```bash
# در Render:
# Database > Create > PostgreSQL
# سپس DATABASE_URL را در Environment Variables تنظیم کنید
```

### تنظیم CDN برای فایل‌های استاتیک:
```bash
# از Cloudflare یا AWS CloudFront استفاده کنید
```

### تنظیم HTTPS:
```
# Render به طور خودکار HTTPS را فعال می‌کند
```

## 📢 انتشار و اشتراک‌گذاری

### راه‌های اشتراک‌گذاری با مردم ایران:

1. **شبکه‌های اجتماعی:**
   - پست در تلگرام، اینستاگرام، توییتر
   - اشتراک‌گذاری لینک در گروه‌های آموزشی

2. **کانال‌های آموزشی:**
   - آپلود در آپارات، یوتیوب
   - اشتراک‌گذاری در forums آموزشی

3. **سایت‌های آموزشی:**
   - ثبت در سایت‌های مثل پونیشا، فرادرس
   - اشتراک‌گذاری در شبکه‌های معلمان

### پیام پیشنهادی برای اشتراک‌گذاری:
```
🎓 هوش مصنوعی آموزشی Armin AI

یک پلتفرم پیشرفته هوش مصنوعی برای آموزش و یادگیری:

✨ چت هوشمند با هوش مصنوعی پیشرفته
🧮 متخصصین ریاضی، فیزیک، شیمی، برنامه‌نویسی
🎨 تولید تصویر آموزشی با سبک منحصر به فرد
📄 ایجاد فایل‌های PDF، Word، Excel، PowerPoint
🔍 جستجوی هوشمند در گوگل
📁 تحلیل فایل‌های آموزشی

طراح: آرمین دهقان
شعار: Smart Education for Iranian Minds

🌐 لینک دسترسی: https://armin-ai.onrender.com

#هوش_مصنوعی #آموزش #دانشگاه #کنکور #برنامه_نویسی
```

## 🎯 نکات مهم

1. **کلیدهای API را امن نگه دارید** - هرگز در کد قرار ندهید
2. **پاسخگو بودن** - مطمئن شوید برنامه همیشه آنلاین است
3. **به‌روزرسانی منظم** - کد را بهبود دهید
4. **بازخورد کاربران** - نظرات را جمع‌آوری کنید
5. **قانونی بودن** - اطمینان حاصل کنید که همه چیز قانونی است

## 🆘 پشتیبانی

اگر با مشکل مواجه شدید:

1. Logs را در Render/Railway چک کنید
2. فایل‌های `test_app.py` را اجرا کنید
3. تنظیمات Environment Variables را بررسی کنید
4. مستندات Django و Render را مطالعه کنید

**موفق باشید! 🚀**

Armin AI - Smart Education for Iranian Minds 🇮🇷

