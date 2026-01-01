from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class ContentTemplate(models.Model):
    """الگوهای محتوا"""

    CONTENT_TYPES = [
        ('pdf', 'PDF Document'),
        ('word', 'Word Document'),
        ('excel', 'Excel Spreadsheet'),
        ('powerpoint', 'PowerPoint Presentation'),
        ('code', 'Code File'),
    ]

    CATEGORIES = [
        ('educational', 'آموزشی'),
        ('business', 'کسب و کار'),
        ('personal', 'شخصی'),
        ('technical', 'فنی'),
        ('creative', 'خلاقانه'),
    ]

    name = models.CharField(max_length=200, verbose_name='نام الگو')
    description = models.TextField(verbose_name='توضیحات')
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES, verbose_name='نوع محتوا')
    category = models.CharField(max_length=20, choices=CATEGORIES, verbose_name='دسته‌بندی')
    template_data = models.JSONField(verbose_name='داده‌های الگو')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    usage_count = models.PositiveIntegerField(default=0, verbose_name='تعداد استفاده')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'الگوی محتوا'
        verbose_name_plural = 'الگوهای محتوا'
        ordering = ['-usage_count', '-created_at']

    def __str__(self):
        return f"{self.name} ({self.get_content_type_display()})"


class GeneratedContent(models.Model):
    """محتواهای تولید شده"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=300, verbose_name='عنوان')
    content_type = models.CharField(max_length=20, choices=ContentTemplate.CONTENT_TYPES, verbose_name='نوع محتوا')
    category = models.CharField(max_length=20, choices=ContentTemplate.CATEGORIES, verbose_name='دسته‌بندی')
    prompt = models.TextField(verbose_name='پرامپت تولید')
    file = models.FileField(upload_to='generated_content/%Y/%m/%d/', null=True, blank=True, verbose_name='فایل تولید شده')
    file_url = models.URLField(null=True, blank=True, verbose_name='لینک فایل')
    file_size = models.PositiveIntegerField(null=True, blank=True, verbose_name='حجم فایل')
    processing_time = models.FloatField(null=True, blank=True, verbose_name='زمان پردازش')
    success = models.BooleanField(default=False, verbose_name='موفقیت')
    error_message = models.TextField(null=True, blank=True, verbose_name='پیام خطا')
    created_at = models.DateTimeField(auto_now_add=True)
    downloaded_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان دانلود')

    class Meta:
        verbose_name = 'محتوای تولید شده'
        verbose_name_plural = 'محتواهای تولید شده'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_content_type_display()})"

    def get_file_size_display(self):
        """نمایش اندازه فایل به صورت خوانا"""
        if not self.file_size:
            return "نامشخص"

        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return ".1f"
            size /= 1024.0
        return ".1f"


class ContentStyle(models.Model):
    """سبک‌های محتوا"""

    name = models.CharField(max_length=100, verbose_name='نام سبک')
    description = models.TextField(verbose_name='توضیحات')
    css_styles = models.JSONField(verbose_name='استایل‌های CSS')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    preview_image = models.ImageField(upload_to='style_previews/', null=True, blank=True, verbose_name='تصویر پیش‌نمایش')

    class Meta:
        verbose_name = 'سبک محتوا'
        verbose_name_plural = 'سبک‌های محتوا'

    def __str__(self):
        return self.name


class ContentElement(models.Model):
    """عناصر محتوا"""

    ELEMENT_TYPES = [
        ('text', 'متن'),
        ('heading', 'عنوان'),
        ('list', 'لیست'),
        ('table', 'جدول'),
        ('image', 'تصویر'),
        ('chart', 'نمودار'),
        ('code', 'کد برنامه‌نویسی'),
        ('formula', 'فرمول ریاضی'),
    ]

    template = models.ForeignKey(ContentTemplate, on_delete=models.CASCADE, related_name='elements')
    element_type = models.CharField(max_length=20, choices=ELEMENT_TYPES, verbose_name='نوع عنصر')
    title = models.CharField(max_length=200, verbose_name='عنوان عنصر')
    content = models.JSONField(verbose_name='محتوای عنصر')
    order = models.PositiveIntegerField(default=0, verbose_name='ترتیب')
    is_required = models.BooleanField(default=False, verbose_name='الزامی')

    class Meta:
        verbose_name = 'عنصر محتوا'
        verbose_name_plural = 'عناصر محتوا'
        ordering = ['order']

    def __str__(self):
        return f"{self.title} ({self.get_element_type_display()})"