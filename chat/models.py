from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid


class UserAPIKey(models.Model):
    """کلیدهای API شخصی کاربران"""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='api_key')
    gemini_api_key = models.CharField(max_length=500, blank=True, null=True, verbose_name='کلید Gemini API')
    google_search_api_key = models.CharField(max_length=500, blank=True, null=True, verbose_name='کلید Google Search API')
    google_search_cx = models.CharField(max_length=500, blank=True, null=True, verbose_name='Google Search CX')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_used = models.DateTimeField(null=True, blank=True, verbose_name='آخرین استفاده')

    class Meta:
        verbose_name = 'کلید API کاربر'
        verbose_name_plural = 'کلیدهای API کاربران'

    def __str__(self):
        return f"API Key for {self.user.username}"

    def has_gemini_key(self):
        """بررسی وجود کلید Gemini"""
        return bool(self.gemini_api_key and self.gemini_api_key.strip())

    def has_google_keys(self):
        """بررسی وجود کلیدهای گوگل"""
        return bool(
            self.google_search_api_key and
            self.google_search_api_key.strip() and
            self.google_search_cx and
            self.google_search_cx.strip()
        )

    def update_last_used(self):
        """به‌روزرسانی زمان آخرین استفاده"""
        self.last_used = timezone.now()
        self.save(update_fields=['last_used'])


class APIUsage(models.Model):
    """آمار استفاده از API"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='api_usage')
    api_type = models.CharField(max_length=50, choices=[
        ('gemini', 'Gemini AI'),
        ('google_search', 'Google Search'),
    ], verbose_name='نوع API')
    tokens_used = models.PositiveIntegerField(default=0, verbose_name='توکن‌های مصرف شده')
    requests_count = models.PositiveIntegerField(default=0, verbose_name='تعداد درخواست‌ها')
    cost_estimate = models.DecimalField(max_digits=10, decimal_places=4, default=0, verbose_name='هزینه تخمینی')
    date = models.DateField(default=timezone.now, verbose_name='تاریخ')

    class Meta:
        verbose_name = 'آمار استفاده API'
        verbose_name_plural = 'آمار استفاده API'
        unique_together = ['user', 'api_type', 'date']

    def __str__(self):
        return f"{self.user.username} - {self.api_type} - {self.date}"


class Conversation(models.Model):
    """گفتگوهای کاربران"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    title = models.CharField(max_length=200, verbose_name='عنوان گفتگو')
    expert_mode = models.CharField(max_length=50, default='general', verbose_name='حالت متخصص')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        verbose_name = 'گفتگو'
        verbose_name_plural = 'گفتگوها'
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username}: {self.title}"


class Message(models.Model):
    """پیام‌های گفتگو"""

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    content = models.TextField(verbose_name='محتوا')
    is_user = models.BooleanField(default=True, verbose_name='پیام کاربر')
    created_at = models.DateTimeField(auto_now_add=True)
    tokens_used = models.PositiveIntegerField(default=0, verbose_name='توکن‌های مصرف شده')
    api_used = models.CharField(max_length=20, default='default', verbose_name='API استفاده شده')

    class Meta:
        verbose_name = 'پیام'
        verbose_name_plural = 'پیام‌ها'
        ordering = ['created_at']

    def __str__(self):
        sender = "کاربر" if self.is_user else "Armin AI"
        return f"{sender}: {self.content[:50]}"


class UserSettings(models.Model):
    """تنظیمات شخصی کاربران"""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    theme = models.CharField(max_length=20, default='light', choices=[
        ('light', 'روشن'),
        ('dark', 'تاریک'),
        ('auto', 'خودکار'),
    ], verbose_name='تم')
    language = models.CharField(max_length=10, default='fa', choices=[
        ('fa', 'فارسی'),
        ('en', 'English'),
    ], verbose_name='زبان')
    ai_model = models.CharField(max_length=50, default='gemini-1.5-flash', verbose_name='مدل هوش مصنوعی')
    temperature = models.FloatField(default=0.7, validators=[MinValueValidator(0.1), MaxValueValidator(1.0)], verbose_name='میزان خلاقیت')
    auto_search = models.BooleanField(default=True, verbose_name='جستجوی خودکار گوگل')
    notifications = models.BooleanField(default=True, verbose_name='اعلان‌ها')
    max_tokens = models.PositiveIntegerField(default=4096, verbose_name='حداکثر توکن')
    save_history = models.BooleanField(default=True, verbose_name='ذخیره تاریخچه')

    class Meta:
        verbose_name = 'تنظیمات کاربر'
        verbose_name_plural = 'تنظیمات کاربران'

    def __str__(self):
        return f"Settings for {self.user.username}"