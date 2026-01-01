# ✅ چک‌لیست دیپلوی Armin AI

## قبل از دیپلوی

- [ ] تست برنامه: `python test_app.py`
- [ ] کلید Gemini API دریافت شده
- [ ] کلید Google Search API (اختیاری)
- [ ] فایل .env تنظیم شده
- [ ] Static files جمع‌آوری شده: `python manage.py collectstatic`
- [ ] Migrationها اجرا شده: `python manage.py migrate`
- [ ] برنامه به صورت محلی کار می‌کند

## مراحل دیپلوی

### ۱. گیت‌هاب
- [ ] ریپازیتوری ایجاد شده: https://github.com/YOUR_USERNAME/armin-ai
- [ ] کد push شده به main branch
- [ ] .gitignore تنظیم شده

### ۲. Render (پیشنهادی)
- [ ] حساب Render ایجاد شده
- [ ] Web Service جدید ساخته شده
- [ ] تنظیمات زیر وارد شده:
  - Runtime: Python 3
  - Build Command: `pip install -r requirements.txt && python manage.py collectstatic --noinput --clear && python manage.py migrate --noinput`
  - Start Command: `gunicorn armin_ai.wsgi:application --bind 0.0.0.0:$PORT`
- [ ] متغیرهای محیطی تنظیم شده:
  - DJANGO_SETTINGS_MODULE=armin_ai.settings
  - DEBUG=False
  - SECRET_KEY=your-secret-key
  - ALLOWED_HOSTS=your-app-name.onrender.com
  - GEMINI_API_KEY=your-api-key
- [ ] دیپلوی موفق شده

### ۳. تست نهایی
- [ ] برنامه آنلاین است
- [ ] همه صفحات کار می‌کنند:
  - [ ] صفحه اصلی (/)
  - [ ] چت (/chat/)
  - [ ] متخصصین (/expert-assistant/)
  - [ ] تولید تصویر (/image-generator/)
  - [ ] ایجاد محتوا (/content-creator/)
  - [ ] تحلیل فایل (/file-analyzer/)

## اشتراک‌گذاری

- [ ] لینک برنامه کپی شده
- [ ] پست در شبکه‌های اجتماعی آماده شده
- [ ] گروه‌های تلگرامی آموزشی شناسایی شده
- [ ] کانال‌های آموزشی مطلع شده

## مانیتورینگ

- [ ] برنامه را روزانه چک کنید
- [ ] Logs را بررسی کنید
- [ ] بازخورد کاربران را جمع‌آوری کنید
- [ ] به‌روزرسانی‌های لازم را اعمال کنید

---

## 🚀 برنامه آماده اشتراک‌گذاری است!

**لینک برنامه:** https://armin-ai.onrender.com

**پیام اشتراک‌گذاری:**
```
🎓 هوش مصنوعی آموزشی Armin AI

پلتفرم پیشرفته هوش مصنوعی برای دانش‌آموزان ایرانی:

✨ چت با هوش مصنوعی پیشرفته
🧮 متخصصین درسی (ریاضی، فیزیک، شیمی، برنامه‌نویسی)
🎨 تولید تصویر آموزشی
📄 ایجاد فایل‌های آموزشی
🔍 جستجوی هوشمند

طراحی: آرمین دهقان
شعار: Smart Education for Iranian Minds

🌐 دسترسی: https://armin-ai.onrender.com

#هوش_مصنوعی #آموزش #دانشجو #معلم
```

**موفق باشید! 🎉**

