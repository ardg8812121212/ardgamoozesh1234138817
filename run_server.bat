@echo off
echo ============================================
echo   Armin AI - هوش مصنوعی آموزشی ایرانی
echo   طراح: آرمین دهقان
echo   Smart Education for Iranian Minds
echo ============================================
echo.

echo نصب وابستگی‌ها...
pip install -r requirements.txt
echo.

echo اجرای migrationها...
python manage.py migrate
echo.

echo راه‌اندازی سرور...
python manage.py runserver 0.0.0.0:8000

pause
