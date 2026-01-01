from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.utils import timezone
import os
import time
import json

from .models import UploadedFile, FileAnalysis, FileChat
from chat.utils import get_armin_ai_instance


def index(request):
    """صفحه اصلی تحلیل فایل"""

    # دریافت فایل‌های آپلود شده اخیر
    recent_files = UploadedFile.objects.all().order_by('-uploaded_at')[:10]

    return render(request, 'file_analyzer/index.html', {
        'title': 'تحلیل فایل - Armin AI',
        'recent_files': recent_files,
        'supported_formats': [
            {'ext': 'PDF', 'desc': 'فایل‌های PDF آموزشی'},
            {'ext': 'Word', 'desc': 'اسناد Word'},
            {'ext': 'Excel', 'desc': 'صفحات گسترده'},
            {'ext': 'PowerPoint', 'desc': 'ارائه‌ها'},
            {'ext': 'CSV', 'desc': 'فایل‌های CSV'},
            {'ext': 'JSON', 'desc': 'فایل‌های JSON'},
        ]
    })


@csrf_exempt
@require_http_methods(["POST"])
def upload_file(request):
    """آپلود فایل"""

    if 'file' not in request.FILES:
        messages.error(request, 'فایلی انتخاب نشده است')
        return redirect('file_analyzer:index')

    uploaded_file = request.FILES['file']

    # بررسی نوع فایل
    allowed_types = [
        'application/pdf',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats-officedocument.presentationml.presentation',
        'application/vnd.ms-powerpoint',
        'text/csv',
        'application/json',
        'text/plain',
        'image/png',
        'image/jpeg',
        'image/gif',
        'image/webp'
    ]

    if uploaded_file.content_type not in allowed_types:
        messages.error(request, f'نوع فایل {uploaded_file.content_type} پشتیبانی نمی‌شود')
        return redirect('file_analyzer:index')

    # بررسی اندازه فایل (حداکثر 10MB)
    max_size = 10 * 1024 * 1024  # 10MB
    if uploaded_file.size > max_size:
        messages.error(request, 'حجم فایل نمی‌تواند بیش از ۱۰ مگابایت باشد')
        return redirect('file_analyzer:index')

    # تعیین نوع فایل
    file_extension = os.path.splitext(uploaded_file.name)[1].lower()
    file_type_map = {
        '.pdf': 'pdf',
        '.docx': 'docx',
        '.doc': 'docx',
        '.xlsx': 'xlsx',
        '.xls': 'xlsx',
        '.pptx': 'pptx',
        '.ppt': 'pptx',
        '.csv': 'csv',
        '.json': 'json',
        '.txt': 'txt',
        '.png': 'png',
        '.jpg': 'jpg',
        '.jpeg': 'jpg',
        '.gif': 'gif',
        '.webp': 'png'
    }

    file_type = file_type_map.get(file_extension, 'txt')

    try:
        # ذخیره فایل در مدل
        file_instance = UploadedFile.objects.create(
            user=request.user if request.user.is_authenticated else None,
            file=uploaded_file,
            filename=uploaded_file.name,
            file_type=file_type,
            file_size=uploaded_file.size
        )

        messages.success(request, f'فایل "{uploaded_file.name}" با موفقیت آپلود شد')
        return redirect('file_analyzer:analyze', file_id=file_instance.id)

    except Exception as e:
        messages.error(request, f'خطا در آپلود فایل: {str(e)}')
        return redirect('file_analyzer:index')


def analyze_file(request, file_id):
    """صفحه تحلیل فایل"""

    file_obj = get_object_or_404(UploadedFile, id=file_id)

    # دریافت تحلیل‌های قبلی
    analyses = FileAnalysis.objects.filter(file=file_obj).order_by('-created_at')

    return render(request, 'file_analyzer/analyze.html', {
        'title': f'تحلیل فایل - {file_obj.filename}',
        'file': file_obj,
        'analyses': analyses,
        'analysis_count': analyses.count()
    })


def chat_with_file(request, file_id):
    """صفحه چت با فایل"""

    file_obj = get_object_or_404(UploadedFile, id=file_id)

    # دریافت تاریخچه چت
    chat_history = FileChat.objects.filter(file=file_obj).order_by('created_at')

    return render(request, 'file_analyzer/chat.html', {
        'title': f'چت با فایل - {file_obj.filename}',
        'file': file_obj,
        'chat_history': chat_history
    })


@csrf_exempt
@require_http_methods(["POST"])
def api_analyze_file(request):
    """API تحلیل فایل"""

    try:
        data = json.loads(request.body)
        file_id = data.get('file_id')
        question = data.get('question', '').strip()

        if not file_id or not question:
            return JsonResponse({
                'success': False,
                'error': 'شناسه فایل و سوال الزامی هستند'
            })

        file_obj = get_object_or_404(UploadedFile, id=file_id)

        # شروع زمان پردازش
        start_time = time.time()

        # دریافت نمونه ArminAI
        ai = get_armin_ai_instance()

        # استخراج محتوای فایل
        file_content = extract_file_content(file_obj.file.path, file_obj.file_type)

        if not file_content:
            return JsonResponse({
                'success': False,
                'error': 'نمی‌توان محتوای فایل را استخراج کرد'
            })

        # تحلیل فایل با هوش مصنوعی
        analysis_prompt = f"""
فایل {file_obj.file_type.upper()} با نام "{file_obj.filename}" آپلود شده است.

محتوای فایل:
{file_content[:5000]}  # محدود کردن طول محتوا

سوال کاربر: {question}

لطفاً به زبان فارسی و به صورت کامل و دقیق پاسخ دهید.
اگر سوال درباره بخشی خاص از فایل است، به آن بخش اشاره کنید.
اگر نیاز به اطلاعات بیشتری دارید، مشخص کنید.
"""

        response = ai.chat(analysis_prompt)

        # پایان زمان پردازش
        processing_time = time.time() - start_time

        if response['success']:
            # ذخیره تحلیل در دیتابیس
            analysis = FileAnalysis.objects.create(
                file=file_obj,
                question=question,
                analysis_result=response['response'],
                processing_time=processing_time
            )

            # به‌روزرسانی زمان تحلیل فایل
            file_obj.analyzed_at = timezone.now()
            file_obj.is_analyzed = True
            file_obj.save()

            return JsonResponse({
                'success': True,
                'analysis': response['response'],
                'analysis_id': analysis.id,
                'processing_time': round(processing_time, 2)
            })
        else:
            return JsonResponse({
                'success': False,
                'error': response.get('error', 'خطا در تحلیل فایل')
            })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'خطا در پردازش درخواست: {str(e)}'
        })


@csrf_exempt
@require_http_methods(["POST"])
def api_chat_with_file(request):
    """API چت با فایل"""

    try:
        data = json.loads(request.body)
        file_id = data.get('file_id')
        message = data.get('message', '').strip()
        context = data.get('context', [])

        if not file_id or not message:
            return JsonResponse({
                'success': False,
                'error': 'شناسه فایل و پیام الزامی هستند'
            })

        file_obj = get_object_or_404(UploadedFile, id=file_id)

        # دریافت نمونه ArminAI
        ai = get_armin_ai_instance()

        # استخراج محتوای فایل
        file_content = extract_file_content(file_obj.file.path, file_obj.file_type)

        if not file_content:
            return JsonResponse({
                'success': False,
                'error': 'نمی‌توان محتوای فایل را استخراج کرد'
            })

        # آماده‌سازی پرامپت چت
        chat_prompt = f"""
شما در حال چت با فایل {file_obj.file_type.upper()} هستید.
نام فایل: {file_obj.filename}

محتوای فایل:
{file_content[:3000]}

تاریخچه چت اخیر:
"""

        # اضافه کردن زمینه چت
        for msg in context[-5:]:  # ۵ پیام اخیر
            role = "کاربر" if msg.get('role') == 'user' else "Armin AI"
            chat_prompt += f"{role}: {msg.get('content', '')}\n"

        chat_prompt += f"\nپیام کاربر: {message}\n\nپاسخ شما:"

        response = ai.chat(chat_prompt)

        if response['success']:
            # ذخیره پیام‌ها در دیتابیس
            FileChat.objects.create(
                file=file_obj,
                message=message,
                response=response['response'],
                is_user_message=True
            )

            FileChat.objects.create(
                file=file_obj,
                message=response['response'],
                response='',
                is_user_message=False
            )

            return JsonResponse({
                'success': True,
                'response': response['response']
            })
        else:
            return JsonResponse({
                'success': False,
                'error': response.get('error', 'خطا در چت با فایل')
            })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'خطا در پردازش درخواست: {str(e)}'
        })


def extract_file_content(file_path, file_type):
    """استخراج محتوای فایل"""

    try:
        if file_type in ['pdf']:
            # استخراج متن از PDF
            import PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ''
                for page in pdf_reader.pages[:10]:  # حداکثر ۱۰ صفحه اول
                    text += page.extract_text() + '\n'
                return text

        elif file_type in ['docx']:
            # استخراج متن از Word
            from docx import Document
            doc = Document(file_path)
            text = ''
            for paragraph in doc.paragraphs[:50]:  # حداکثر ۵۰ پاراگراف اول
                text += paragraph.text + '\n'
            return text

        elif file_type in ['xlsx', 'xls']:
            # استخراج داده از Excel
            import pandas as pd
            df = pd.read_excel(file_path, nrows=100)  # حداکثر ۱۰۰ ردیف
            return df.to_string()

        elif file_type in ['csv']:
            # استخراج داده از CSV
            import pandas as pd
            df = pd.read_csv(file_path, nrows=100)  # حداکثر ۱۰۰ ردیف
            return df.to_string()

        elif file_type in ['json']:
            # خواندن فایل JSON
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                return json.dumps(data, indent=2, ensure_ascii=False)

        elif file_type in ['txt']:
            # خواندن فایل متن
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()[:10000]  # حداکثر ۱۰۰۰۰ کاراکتر

        else:
            # برای فایل‌های دیگر، سعی در خواندن به صورت متن
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    return file.read()[:5000]
            except:
                return f"این فایل از نوع {file_type} است و نمی‌توان محتوای متنی از آن استخراج کرد."

    except Exception as e:
        return f"خطا در استخراج محتوای فایل: {str(e)}"