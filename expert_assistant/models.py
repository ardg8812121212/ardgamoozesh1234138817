from django.db import models
from django.contrib.auth.models import User


class ExpertSession(models.Model):
    """مدل جلسه متخصص"""

    EXPERT_TYPES = [
        ('math', 'متخصص ریاضی'),
        ('physics', 'متخصص فیزیک'),
        ('chemistry', 'متخصص شیمی'),
        ('programming', 'متخصص برنامه‌نویسی'),
        ('doctor', 'پزشک پیشرفته'),
        ('software_engineer', 'مهندس نرم‌افزار'),
        ('hardware_engineer', 'مهندس سخت‌افزار'),
        ('teacher', 'معلم فرازمینی'),
        ('life_coach', 'مشاور زندگی'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    expert_type = models.CharField(max_length=20, choices=EXPERT_TYPES)
    topic = models.CharField(max_length=200, blank=True)
    difficulty_level = models.CharField(max_length=20, choices=[
        ('beginner', 'مبتدی'),
        ('intermediate', 'متوسط'),
        ('advanced', 'پیشرفته'),
        ('expert', 'کارشناس'),
    ], default='intermediate')
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'جلسه متخصص'
        verbose_name_plural = 'جلسات متخصص'
        ordering = ['-last_activity']

    def __str__(self):
        return f"{self.get_expert_type_display()} - {self.topic or 'بدون موضوع'}"


class ExpertMessage(models.Model):
    """مدل پیام‌های جلسه متخصص"""

    session = models.ForeignKey(ExpertSession, on_delete=models.CASCADE, related_name='messages')
    content = models.TextField()
    is_user_message = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    message_type = models.CharField(max_length=20, choices=[
        ('question', 'سوال'),
        ('explanation', 'توضیح'),
        ('solution', 'حل مسئله'),
        ('example', 'مثال'),
        ('feedback', 'بازخورد'),
        ('advice', 'مشاوره'),
    ], default='question')
    metadata = models.JSONField(null=True, blank=True)  # ذخیره اطلاعات اضافی مانند فرمول‌ها، کد، etc.

    class Meta:
        verbose_name = 'پیام متخصص'
        verbose_name_plural = 'پیام‌های متخصص'
        ordering = ['created_at']

    def __str__(self):
        return f"{'کاربر' if self.is_user_message else 'متخصص'}: {self.content[:50]}"


class LearningProgress(models.Model):
    """مدل پیشرفت یادگیری"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    subject = models.CharField(max_length=50, choices=[
        ('math', 'ریاضی'),
        ('physics', 'فیزیک'),
        ('chemistry', 'شیمی'),
        ('programming', 'برنامه‌نویسی'),
        ('life_skills', 'مهارت‌های زندگی'),
    ])
    topic = models.CharField(max_length=100)
    proficiency_level = models.IntegerField(default=1, choices=[
        (1, 'آشنا'),
        (2, 'متوسط'),
        (3, 'خوب'),
        (4, 'عالی'),
        (5, 'ماهر'),
    ])
    total_sessions = models.IntegerField(default=0)
    successful_sessions = models.IntegerField(default=0)
    average_score = models.FloatField(default=0.0)
    last_practiced = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'پیشرفت یادگیری'
        verbose_name_plural = 'پیشرفت‌های یادگیری'
        unique_together = ['user', 'subject', 'topic']
        ordering = ['-last_practiced']

    def __str__(self):
        return f"{self.subject} - {self.topic} (سطح {self.proficiency_level})"