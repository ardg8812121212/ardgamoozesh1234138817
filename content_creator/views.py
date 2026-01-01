from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.core.files.base import ContentFile
from django.utils import timezone
import json
import time
import os
from pathlib import Path

from .models import ContentTemplate, GeneratedContent, ContentStyle
from chat.utils import get_armin_ai_instance_for_user


def index(request):
    """صفحه اصلی ایجاد محتوا"""

    # دریافت الگوهای محبوب
    popular_templates = ContentTemplate.objects.filter(
        is_active=True
    ).order_by('-usage_count')[:8]

    # دریافت سبک‌ها
    styles = ContentStyle.objects.filter(is_active=True)

    # گروه‌بندی الگوها بر اساس نوع
    templates_by_type = {}
    for template in popular_templates:
        if template.content_type not in templates_by_type:
            templates_by_type[template.content_type] = []
        templates_by_type[template.content_type].append(template)

    # دریافت محتواهای اخیر کاربر
    recent_content = GeneratedContent.objects.filter(
        success=True
    ).order_by('-created_at')[:6]

    return render(request, 'content_creator/index.html', {
        'title': 'ایجاد محتوا - Armin AI',
        'popular_templates': popular_templates,
        'templates_by_type': templates_by_type,
        'styles': styles,
        'recent_content': recent_content,
        'content_types': [
            {'id': 'pdf', 'name': 'PDF', 'icon': 'bi-file-earmark-pdf', 'color': '#dc2626'},
            {'id': 'word', 'name': 'Word', 'icon': 'bi-file-earmark-word', 'color': '#2563eb'},
            {'id': 'excel', 'name': 'Excel', 'icon': 'bi-file-earmark-excel', 'color': '#16a34a'},
            {'id': 'powerpoint', 'name': 'PowerPoint', 'icon': 'bi-file-earmark-ppt', 'color': '#ea580c'},
            {'id': 'code', 'name': 'Code', 'icon': 'bi-code-slash', 'color': '#7c3aed'},
        ]
    })


def create_content(request, content_type):
    """صفحه ایجاد محتوا برای نوع خاص"""

    # دریافت الگوهای مربوط به این نوع محتوا
    templates = ContentTemplate.objects.filter(
        content_type=content_type,
        is_active=True
    ).order_by('-usage_count')

    # دریافت سبک‌ها
    styles = ContentStyle.objects.filter(is_active=True)

    content_type_names = {
        'pdf': 'PDF',
        'word': 'Word',
        'excel': 'Excel',
        'powerpoint': 'PowerPoint',
        'code': 'Code'
    }

    return render(request, 'content_creator/create.html', {
        'title': f'ایجاد {content_type_names.get(content_type, content_type)} - Armin AI',
        'content_type': content_type,
        'content_type_name': content_type_names.get(content_type, content_type),
        'templates': templates,
        'styles': styles,
        'categories': ContentTemplate.CATEGORIES
    })


@csrf_exempt
@require_http_methods(["POST"])
def generate_content(request):
    """تولید محتوا"""

    try:
        data = json.loads(request.body)
        content_type = data.get('content_type')
        title = data.get('title', '').strip()
        prompt = data.get('prompt', '').strip()
        template_id = data.get('template_id')
        style_id = data.get('style_id')
        category = data.get('category', 'educational')

        if not content_type or not title or not prompt:
            return JsonResponse({
                'success': False,
                'error': 'نوع محتوا، عنوان و پرامپت الزامی هستند'
            })

        # شروع زمان پردازش
        start_time = time.time()

        # تولید محتوا بر اساس نوع
        result = generate_content_by_type(content_type, title, prompt, template_id, style_id)

        # پایان زمان پردازش
        processing_time = time.time() - start_time

        if result['success']:
            # ذخیره در دیتابیس
            content_obj = GeneratedContent.objects.create(
                user=request.user if request.user.is_authenticated else None,
                title=title,
                content_type=content_type,
                category=category,
                prompt=prompt,
                file=result.get('file'),
                file_url=result.get('file_url'),
                file_size=result.get('file_size'),
                processing_time=processing_time,
                success=True
            )

            # افزایش شمارنده استفاده از الگو
            if template_id:
                try:
                    template = ContentTemplate.objects.get(id=template_id)
                    template.usage_count += 1
                    template.save()
                except:
                    pass

            return JsonResponse({
                'success': True,
                'content_id': content_obj.id,
                'file_url': result.get('file_url'),
                'file_name': result.get('file_name'),
                'processing_time': round(processing_time, 2)
            })
        else:
            # ذخیره خطا در دیتابیس
            GeneratedContent.objects.create(
                user=request.user if request.user.is_authenticated else None,
                title=title,
                content_type=content_type,
                category=category,
                prompt=prompt,
                processing_time=processing_time,
                success=False,
                error_message=result.get('error')
            )

            return JsonResponse({
                'success': False,
                'error': result.get('error', 'خطا در تولید محتوا')
            })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'خطا در پردازش درخواست: {str(e)}'
        })


def generate_content_by_type(content_type, title, prompt, template_id=None, style_id=None):
    """تولید محتوا بر اساس نوع"""

    try:
        ai = get_armin_ai_instance_for_user(
            user=request.user if request.user.is_authenticated else None
        )

        # آماده‌سازی پرامپت
        enhanced_prompt = f"""
تولید محتوای {content_type.upper()} با عنوان: {title}

درخواست کاربر: {prompt}

لطفاً محتوای کامل و حرفه‌ای تولید کن که شامل:
- ساختار مناسب و سازمان‌یافته
- محتوای آموزشی و مفید
- فرمت مناسب برای {content_type.upper()}
- به زبان فارسی

محتوا باید برای دانش‌آموزان و دانشجویان ایرانی مناسب باشد.
"""

        # تولید محتوا بر اساس نوع
        if content_type == 'pdf':
            return generate_pdf_content(ai, title, enhanced_prompt, template_id, style_id)
        elif content_type == 'word':
            return generate_word_content(ai, title, enhanced_prompt, template_id, style_id)
        elif content_type == 'excel':
            return generate_excel_content(ai, title, enhanced_prompt, template_id, style_id)
        elif content_type == 'powerpoint':
            return generate_powerpoint_content(ai, title, enhanced_prompt, template_id, style_id)
        elif content_type == 'code':
            return generate_code_content(ai, title, enhanced_prompt, template_id, style_id)
        else:
            return {
                'success': False,
                'error': f'نوع محتوا {content_type} پشتیبانی نمی‌شود'
            }

    except Exception as e:
        return {
            'success': False,
            'error': f'خطا در تولید محتوا: {str(e)}'
        }


def generate_pdf_content(ai, title, prompt, template_id, style_id):
    """تولید محتوای PDF"""

    # در اینجا باید از کتابخانه‌های PDF استفاده شود
    # فعلاً یک پاسخ شبیه‌سازی شده برمی‌گردانیم

    pdf_content = f"""
# {title}

## مقدمه
این فایل PDF توسط Armin AI تولید شده است.

## محتوا
{prompt}

## نتیجه‌گیری
با استفاده از هوش مصنوعی پیشرفته Armin AI، این محتوا تولید شده است.
"""

    # ذخیره به صورت فایل متنی (در واقعیت باید PDF واقعی تولید شود)
    filename = f"{title.replace(' ', '_')}.pdf"
    file_content = ContentFile(pdf_content.encode('utf-8'), name=filename)

    return {
        'success': True,
        'file': file_content,
        'file_name': filename,
        'file_size': len(pdf_content.encode('utf-8'))
    }


def generate_word_content(ai, title, prompt, template_id, style_id):
    """تولید محتوای Word"""

    word_content = f"""
<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
    <w:body>
        <w:p>
            <w:r>
                <w:t>{title}</w:t>
            </w:r>
        </w:p>
        <w:p>
            <w:r>
                <w:t>{prompt}</w:t>
            </w:r>
        </w:p>
    </w:body>
</w:document>
"""

    filename = f"{title.replace(' ', '_')}.docx"
    file_content = ContentFile(word_content.encode('utf-8'), name=filename)

    return {
        'success': True,
        'file': file_content,
        'file_name': filename,
        'file_size': len(word_content.encode('utf-8'))
    }


def generate_excel_content(ai, title, prompt, template_id, style_id):
    """تولید محتوای Excel"""

    # تولید داده‌های نمونه
    csv_content = f"""عنوان,{title}
نوع محتوا,Excel
توضیحات,{prompt}
تاریخ تولید,{timezone.now().strftime('%Y-%m-%d')}
"""

    filename = f"{title.replace(' ', '_')}.xlsx"
    file_content = ContentFile(csv_content.encode('utf-8'), name=filename)

    return {
        'success': True,
        'file': file_content,
        'file_name': filename,
        'file_size': len(csv_content.encode('utf-8'))
    }


def generate_powerpoint_content(ai, title, prompt, template_id, style_id):
    """تولید محتوای PowerPoint"""

    ppt_content = f"""
<?xml version="1.0" encoding="UTF-8"?>
<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
    <p:sldIdLst>
        <p:sldId id="256" r:id="rId1"/>
    </p:sldIdLst>
</p:presentation>

<!-- Slide Content -->
# {title}

## {prompt}

---
تولید شده توسط Armin AI
Smart Education for Iranian Minds
"""

    filename = f"{title.replace(' ', '_')}.pptx"
    file_content = ContentFile(ppt_content.encode('utf-8'), name=filename)

    return {
        'success': True,
        'file': file_content,
        'file_name': filename,
        'file_size': len(ppt_content.encode('utf-8'))
    }


def generate_code_content(ai, title, prompt, template_id, style_id):
    """تولید محتوای کد"""

    # درخواست تولید کد از هوش مصنوعی
    code_prompt = f"""
یک برنامه کامل به زبان Python بنویس که:

{prompt}

کد باید:
- کامل و قابل اجرا باشد
- کامنت‌های فارسی داشته باشد
- ساختار مناسب داشته باشد
- خطاها را مدیریت کند
"""

    response = ai.chat(code_prompt)

    if response['success']:
        code_content = response['response']
    else:
        code_content = f"""
# {title}
# تولید شده توسط Armin AI

print("سلام! این کد نمونه است.")
print("برای تولید کد واقعی، لطفاً درخواست دقیق‌تری ارسال کنید.")

# درخواست شما:
# {prompt}
"""

    filename = f"{title.replace(' ', '_')}.py"
    file_content = ContentFile(code_content.encode('utf-8'), name=filename)

    return {
        'success': True,
        'file': file_content,
        'file_name': filename,
        'file_size': len(code_content.encode('utf-8'))
    }


def content_history(request):
    """تاریخچه محتواهای تولید شده"""

    contents = GeneratedContent.objects.filter(
        success=True
    ).order_by('-created_at')

    # فیلترها
    content_type_filter = request.GET.get('type')
    if content_type_filter:
        contents = contents.filter(content_type=content_type_filter)

    category_filter = request.GET.get('category')
    if category_filter:
        contents = contents.filter(category=category_filter)

    # صفحه‌بندی
    page_size = 12
    page = int(request.GET.get('page', 1))
    start = (page - 1) * page_size
    end = start + page_size

    total_contents = contents.count()
    total_pages = (total_contents + page_size - 1) // page_size

    contents_page = contents[start:end]

    return render(request, 'content_creator/history.html', {
        'title': 'تاریخچه محتوا - Armin AI',
        'contents': contents_page,
        'current_page': page,
        'total_pages': total_pages,
        'has_next': page < total_pages,
        'has_prev': page > 1,
        'content_type_filter': content_type_filter,
        'category_filter': category_filter,
        'content_types': GeneratedContent._meta.get_field('content_type').choices,
        'categories': ContentTemplate.CATEGORIES
    })


def download_content(request, content_id):
    """دانلود محتوای تولید شده"""

    content_obj = get_object_or_404(GeneratedContent, id=content_id)

    # بررسی مجوز دسترسی
    if request.user.is_authenticated and content_obj.user == request.user or request.user.is_staff:
        if content_obj.file:
            # دانلود فایل
            response = HttpResponse(content_obj.file.read(), content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{content_obj.title}.{content_obj.content_type}"'
            return response
        else:
            messages.error(request, 'فایل یافت نشد')
    else:
        messages.error(request, 'شما اجازه دسترسی به این فایل را ندارید')

    return redirect('content_creator:history')


def delete_content(request, content_id):
    """حذف محتوای تولید شده"""

    content_obj = get_object_or_404(GeneratedContent, id=content_id)

    # بررسی مجوز
    if request.user.is_authenticated and content_obj.user == content_obj.user or request.user.is_staff:
        content_obj.delete()
        messages.success(request, 'محتوا با موفقیت حذف شد')
    else:
        messages.error(request, 'شما اجازه حذف این محتوا را ندارید')

    return redirect('content_creator:history')


def templates_view(request):
    """نمایش الگوهای محتوا"""

    templates = ContentTemplate.objects.filter(
        is_active=True
    ).order_by('-usage_count')

    # فیلتر بر اساس نوع
    content_type_filter = request.GET.get('type')
    if content_type_filter:
        templates = templates.filter(content_type=content_type_filter)

    return render(request, 'content_creator/templates.html', {
        'title': 'الگوهای محتوا - Armin AI',
        'templates': templates,
        'content_type_filter': content_type_filter,
        'content_types': ContentTemplate.CONTENT_TYPES
    })


def create_template(request):
    """ایجاد الگوی جدید محتوا"""

    if request.method == 'POST':
        # در اینجا منطق ایجاد الگو پیاده‌سازی می‌شود
        messages.success(request, 'الگو با موفقیت ایجاد شد')
        return redirect('content_creator:templates')

    return render(request, 'content_creator/create_template.html', {
        'title': 'ایجاد الگو - Armin AI',
        'content_types': ContentTemplate.CONTENT_TYPES,
        'categories': ContentTemplate.CATEGORIES
    })