# 📤 راهنمای آپلود پروژه Django در گیت‌هاب

## مرحله ۱: آماده‌سازی پروژه

### پاک کردن فایل‌های غیرضروری
```bash
# حذف فایل‌های کش و temp
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -name "*.pyc" -delete
find . -name "*.pyo" -delete
find . -name "*.pyd" -delete

# حذف فایل‌های دیتابیس محلی
rm -f db.sqlite3
rm -f db.sqlite3-journal

# حذف فایل‌های رسانه و static جمع‌آوری شده
rm -rf staticfiles/
rm -rf media/
```

### ایجاد فایل .env.example
```bash
# کپی کردن فایل env و پاک کردن کلیدهای واقعی
cp .env .env.example
# ویرایش .env.example و جایگزین کردن کلیدهای واقعی با placeholder
```

## مرحله ۲: ایجاد ریپازیتوری گیت‌هاب

### روش ۱: از طریق وب‌سایت گیت‌هاب
1. به https://github.com/new بروید
2. نام ریپازیتوری: `armin-ai` یا `armin-ai-educational-platform`
3. توضیحات: `هوش مصنوعی آموزشی پیشرفته برای دانش‌آموزان ایرانی - Advanced AI Educational Platform for Iranian Students`
4. انتخاب Public یا Private (برای اشتراک‌گذاری عمومی بهتر است Public)
5. **ایجاد ریپازیتوری بدون README** (چون قبلاً داریم)

### روش ۲: از طریق GitHub CLI (اختیاری)
```bash
# اگر GitHub CLI نصب دارید
gh repo create armin-ai --public --description "هوش مصنوعی آموزشی پیشرفته برای دانش‌آموزان ایرانی"
```

## مرحله ۳: آپلود کد به گیت‌هاب

### تنظیمات اولیه گیت
```bash
# اگر هنوز گیت init نکرده‌اید
git init

# تنظیم نام کاربری و ایمیل
git config --global user.name "آرمین دهقان"
git config --global user.email "armin.dehghan@example.com"

# اضافه کردن فایل‌های مورد نیاز
git add .

# بررسی فایل‌های اضافه شده
git status

# حذف فایل‌های غیرضروری اگر لازم باشد
git reset HEAD .env
git reset HEAD db.sqlite3
git reset HEAD staticfiles/
git reset HEAD media/
```

### ایجاد کامیت اولیه
```bash
git commit -m "Initial commit - Armin AI Educational Platform

🎓 هوش مصنوعی آموزشی پیشرفته برای دانش‌آموزان ایرانی

✨ ویژگی‌های اصلی:
• چت هوشمند با هوش مصنوعی Armin AI
• حالت‌های متخصص (ریاضی، فیزیک، شیمی، برنامه‌نویسی، زندگی)
• تولید تصویر با سبک Nano Banana
• جستجوی هوشمند گوگل
• ایجاد محتوا (PDF, Word, Excel, PowerPoint)
• تحلیل فایل‌های آموزشی

🛠️ تکنولوژی‌ها:
• Django 4.2+
• Google Gemini AI
• Bootstrap RTL
• PostgreSQL/MySQL
• Docker ready

🚀 آماده دیپلوی روی Render, Railway, Vercel

طراحی و توسعه: آرمین دهقان
شعار: Smart Education for Iranian Minds"
```

### اتصال به ریپازیتوری گیت‌هاب
```bash
# جایگزین YOUR_USERNAME با نام کاربری گیت‌هاب خود
git remote add origin https://github.com/YOUR_USERNAME/armin-ai.git

# تغییر نام branch اصلی به main
git branch -M main

# آپلود کد به گیت‌هاب
git push -u origin main
```

## مرحله ۴: تنظیمات ریپازیتوری گیت‌هاب

### اضافه کردن فایل‌های ضروری
```bash
# ایجاد فایل LICENSE
echo "# MIT License

Copyright (c) 2024 آرمین دهقان

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the \"Software\"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE." > LICENSE

# آپلود فایل LICENSE
git add LICENSE
git commit -m "Add MIT License"
git push
```

### ایجاد Issues و Projects (اختیاری)
```bash
# ایجاد issue برای ویژگی‌های آینده
gh issue create --title "اضافه کردن پشتیبانی از چند زبان" --body "پشتیبانی از زبان‌های انگلیسی، عربی و ترکی"
gh issue create --title "بهبود رابط کاربری موبایل" --body "بهینه‌سازی تجربه کاربری برای دستگاه‌های موبایل"
gh issue create --title "اضافه کردن سیستم امتیازدهی" --body "سیستم امتیازدهی و پیشرفت تحصیلی"
```

## مرحله ۵: به‌روزرسانی کد

### اگر تغییری ایجاد کردید
```bash
# بررسی تغییرات
git status

# اضافه کردن تغییرات
git add .

# کامیت تغییرات
git commit -m "Update: اضافه کردن ویژگی جدید

• توضیح ویژگی اضافه شده
• تغییرات اعمال شده
• تست‌های انجام شده"

# آپلود به گیت‌هاب
git push
```

## مرحله ۶: انتشار Release

### ایجاد Release در گیت‌هاب
```bash
# ایجاد tag برای نسخه
git tag -a v1.0.0 -m "نسخه ۱.۰.۰ - انتشار اولیه

🎉 ویژگی‌های نسخه ۱.۰.۰:
• چت کامل با هوش مصنوعی Armin AI
• حالت‌های متخصص در ۵ رشته
• تولید تصویر آموزشی
• جستجوی گوگل هوشمند
• ایجاد محتوای چندفرمتی
• تحلیل فایل‌های آموزشی
• رابط کاربری فارسی کامل

🐛 رفع شده:
• مشکلات امنیتی
• بهینه‌سازی عملکرد
• سازگاری با مرورگرها"

# آپلود tag به گیت‌هاب
git push origin v1.0.0

# یا از طریق GitHub CLI
gh release create v1.0.0 --title "Armin AI v1.0.0" --notes "انتشار نسخه اولیه پلتفرم آموزشی"
```

## 🔧 دستورات مفید گیت

```bash
# مشاهده وضعیت
git status

# مشاهده تاریخچه
git log --oneline

# تغییر به branch دیگر
git checkout -b feature/new-feature

# merge کردن
git checkout main
git merge feature/new-feature

# حذف فایل از گیت (اما نگه داشتن در سیستم)
git rm --cached file.txt

# مشاهده تفاوت‌ها
git diff

# برگرداندن تغییرات
git checkout -- file.txt
```

## 📚 نکات مهم

### فایل‌های ضروری برای آپلود:
- [x] `requirements.txt`
- [x] `README.md`
- [x] `Procfile` (برای Heroku)
- [x] `runtime.txt` (برای Heroku)
- [x] `vercel.json` (برای Vercel)
- [x] `render.yaml` (برای Render)
- [x] `.gitignore`

### فایل‌هایی که نباید آپلود شوند:
- [ ] `.env` (کلیدهای واقعی)
- [ ] `db.sqlite3` (دیتابیس محلی)
- [ ] `staticfiles/` (فایل‌های جمع‌آوری شده)
- [ ] `media/` (فایل‌های آپلود شده)
- [ ] `__pycache__/` (فایل‌های کش Python)
- [ ] `*.pyc` (فایل‌های کامپایل شده)

## 🌟 نکات حرفه‌ای

### استفاده از GitHub Actions
```yaml
# فایل .github/workflows/deploy.yml
name: Deploy to Render
on:
  push:
    branches: [ main ]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Deploy to Render
      run: curl -X POST https://api.render.com/deploy/YOUR_SERVICE_ID
```

### استفاده از GitHub Pages برای مستندات
```bash
# ایجاد branch جداگانه برای مستندات
git checkout --orphan gh-pages
git rm -rf .
echo "# Armin AI Documentation" > README.md
git add README.md
git commit -m "Initial documentation"
git push origin gh-pages
```

---

## ✅ چک‌لیست آپلود

- [ ] پروژه پاک‌سازی شده
- [ ] ریپازیتوری گیت‌هاب ایجاد شده
- [ ] کد کامیت و push شده
- [ ] LICENSE اضافه شده
- [ ] README کامل است
- [ ] فایل‌های غیرضروری در .gitignore
- [ ] Release اولیه ایجاد شده
- [ ] لینک ریپازیتوری آماده اشتراک‌گذاری

---

**موفق باشید! 🚀**

پس از آپلود موفق، لینک ریپازیتوری را در شبکه‌های اجتماعی به اشتراک بگذارید:

```
📂 کد منبع Armin AI روی گیت‌هاب آپلود شد!

هوش مصنوعی آموزشی پیشرفته برای دانش‌آموزان ایرانی

🔗 https://github.com/YOUR_USERNAME/armin-ai

#گیت‌هاب #پایتون #django #هوش_مصنوعی #آموزش
```
