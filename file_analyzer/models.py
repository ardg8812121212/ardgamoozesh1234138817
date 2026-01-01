from django.db import models
from django.contrib.auth.models import User
import os


class UploadedFile(models.Model):
    """مدل فایل‌های آپلود شده"""

    FILE_TYPES = [
        ('pdf', 'PDF'),
        ('docx', 'Word Document'),
        ('xlsx', 'Excel Spreadsheet'),
        ('pptx', 'PowerPoint Presentation'),
        ('csv', 'CSV File'),
        ('json', 'JSON File'),
        ('txt', 'Text File'),
        ('png', 'PNG Image'),
        ('jpg', 'JPEG Image'),
        ('gif', 'GIF Image'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    file = models.FileField(upload_to='uploads/%Y/%m/%d/')
    filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=10, choices=FILE_TYPES)
    file_size = models.PositiveIntegerField()
    uploaded_at = models.DateTimeField(auto_now_add=True)
    analyzed_at = models.DateTimeField(null=True, blank=True)
    is_analyzed = models.BooleanField(default=False)
    content_extracted = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'فایل آپلود شده'
        verbose_name_plural = 'فایل‌های آپلود شده'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.filename} ({self.file_type})"

    def get_file_size_display(self):
        """نمایش اندازه فایل به صورت خوانا"""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return ".1f"
            size /= 1024.0
        return ".1f"

    def get_icon_class(self):
        """کلاس آیکون مناسب برای نوع فایل"""
        icons = {
            'pdf': 'bi-file-earmark-pdf',
            'docx': 'bi-file-earmark-word',
            'xlsx': 'bi-file-earmark-excel',
            'pptx': 'bi-file-earmark-ppt',
            'csv': 'bi-file-earmark-spreadsheet',
            'json': 'bi-file-earmark-code',
            'txt': 'bi-file-earmark-text',
            'png': 'bi-file-earmark-image',
            'jpg': 'bi-file-earmark-image',
            'gif': 'bi-file-earmark-image',
        }
        return icons.get(self.file_type, 'bi-file-earmark')

    def delete(self, *args, **kwargs):
        """حذف فایل فیزیکی هنگام حذف رکورد"""
        if self.file:
            if os.path.isfile(self.file.path):
                os.remove(self.file.path)
        super().delete(*args, **kwargs)


class FileAnalysis(models.Model):
    """مدل تحلیل فایل‌ها"""

    file = models.ForeignKey(UploadedFile, on_delete=models.CASCADE, related_name='analyses')
    question = models.TextField()
    analysis_result = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    processing_time = models.FloatField(null=True, blank=True)  # زمان پردازش به ثانیه

    class Meta:
        verbose_name = 'تحلیل فایل'
        verbose_name_plural = 'تحلیل‌های فایل'
        ordering = ['-created_at']

    def __str__(self):
        return f"تحلیل {self.file.filename}: {self.question[:50]}"


class FileChat(models.Model):
    """مدل چت با فایل‌ها"""

    file = models.ForeignKey(UploadedFile, on_delete=models.CASCADE, related_name='chats')
    message = models.TextField()
    response = models.TextField()
    is_user_message = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'چت فایل'
        verbose_name_plural = 'چت‌های فایل'
        ordering = ['created_at']

    def __str__(self):
        return f"چت با {self.file.filename}: {'سوال' if self.is_user_message else 'پاسخ'}"