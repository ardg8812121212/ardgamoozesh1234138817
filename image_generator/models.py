from django.db import models
from django.contrib.auth.models import User
import os


class GeneratedImage(models.Model):
    """مدل تصاویر تولید شده"""

    STYLE_CHOICES = [
        ('educational', 'آموزشی'),
        ('realistic', 'واقعی'),
        ('cinematic', 'سینمایی'),
        ('cartoon', 'کارتون'),
        ('minimal', 'مینیمال'),
        ('nano_banana', 'نانو بانانا'),
        ('scientific', 'علمی'),
        ('historical', 'تاریخی'),
        ('cultural', 'فرهنگی'),
    ]

    QUALITY_CHOICES = [
        ('standard', 'استاندارد'),
        ('high', 'بالا'),
        ('ultra', '超 بالا'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    prompt = models.TextField(verbose_name='پرامپت تصویر')
    enhanced_prompt = models.TextField(blank=True, verbose_name='پرامپت بهبود یافته')
    style = models.CharField(max_length=20, choices=STYLE_CHOICES, default='educational')
    quality = models.CharField(max_length=10, choices=QUALITY_CHOICES, default='standard')
    image_file = models.ImageField(upload_to='generated_images/%Y/%m/%d/', blank=True, null=True)
    image_url = models.URLField(blank=True, verbose_name='URL تصویر')
    is_educational = models.BooleanField(default=True, verbose_name='آموزشی')
    generated_at = models.DateTimeField(auto_now_add=True)
    processing_time = models.FloatField(null=True, blank=True, verbose_name='زمان پردازش')
    success = models.BooleanField(default=False, verbose_name='موفقیت')

    class Meta:
        verbose_name = 'تصویر تولید شده'
        verbose_name_plural = 'تصاویر تولید شده'
        ordering = ['-generated_at']

    def __str__(self):
        return f"تصویر: {self.prompt[:50]}..."

    def get_image_display_size(self):
        """اندازه نمایش تصویر"""
        if self.quality == 'ultra':
            return 'max-width: 100%; height: auto;'
        elif self.quality == 'high':
            return 'max-width: 800px; height: auto;'
        else:
            return 'max-width: 600px; height: auto;'

    def delete(self, *args, **kwargs):
        """حذف فایل تصویر هنگام حذف رکورد"""
        if self.image_file:
            if os.path.isfile(self.image_file.path):
                os.remove(self.image_file.path)
        super().delete(*args, **kwargs)


class ImagePromptTemplate(models.Model):
    """الگوهای پرامپت تصویر"""

    CATEGORY_CHOICES = [
        ('math', 'ریاضی'),
        ('physics', 'فیزیک'),
        ('chemistry', 'شیمی'),
        ('programming', 'برنامه‌نویسی'),
        ('history', 'تاریخ'),
        ('biology', 'زیست'),
        ('geography', 'جغرافیا'),
        ('literature', 'ادبیات'),
        ('general', 'عمومی'),
    ]

    name = models.CharField(max_length=100, verbose_name='نام الگو')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    template = models.TextField(verbose_name='الگوی پرامپت')
    description = models.TextField(blank=True, verbose_name='توضیحات')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    usage_count = models.PositiveIntegerField(default=0, verbose_name='تعداد استفاده')

    class Meta:
        verbose_name = 'الگوی پرامپت تصویر'
        verbose_name_plural = 'الگوهای پرامپت تصویر'
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"

    def increment_usage(self):
        """افزایش شمارنده استفاده"""
        self.usage_count += 1
        self.save(update_fields=['usage_count'])


class ImageStyle(models.Model):
    """سبک‌های تصویر"""

    name = models.CharField(max_length=50, verbose_name='نام سبک')
    slug = models.SlugField(unique=True, verbose_name='اسلاگ')
    description = models.TextField(verbose_name='توضیحات')
    prompt_modifier = models.TextField(verbose_name='تغییر دهنده پرامپت')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    preview_image = models.ImageField(upload_to='style_previews/', blank=True, null=True)

    class Meta:
        verbose_name = 'سبک تصویر'
        verbose_name_plural = 'سبک‌های تصویر'
        ordering = ['name']

    def __str__(self):
        return self.name