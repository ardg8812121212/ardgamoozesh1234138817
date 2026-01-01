from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.core.files.base import ContentFile
from django.utils import timezone
import json
import time
import requests
import os

from .models import GeneratedImage, ImagePromptTemplate, ImageStyle
from chat.utils import get_armin_ai_instance_for_user


def index(request):
    """صفحه اصلی تولید تصویر"""

    # دریافت سبک‌های فعال
    styles = ImageStyle.objects.filter(is_active=True)

    # دریافت الگوهای محبوب
    popular_templates = ImagePromptTemplate.objects.filter(
        is_active=True
    ).order_by('-usage_count')[:6]

    # دریافت تصاویر اخیر
    recent_images = GeneratedImage.objects.filter(
        success=True
    ).order_by('-generated_at')[:8]

    return render(request, 'image_generator/index.html', {
        'title': 'تولید تصویر - Armin AI',
        'styles': styles,
        'popular_templates': popular_templates,
        'recent_images': recent_images,
        'categories': [
            {'id': 'math', 'name': 'ریاضی', 'icon': 'bi-calculator'},
            {'id': 'physics', 'name': 'فیزیک', 'icon': 'bi-gear'},
            {'id': 'chemistry', 'name': 'شیمی', 'icon': 'bi-test-tube'},
            {'id': 'programming', 'name': 'برنامه‌نویسی', 'icon': 'bi-code-slash'},
            {'id': 'biology', 'name': 'زیست', 'icon': 'bi-heart'},
            {'id': 'history', 'name': 'تاریخ', 'icon': 'bi-clock-history'},
        ]
    })


def generate_image(request):
    """صفحه تولید تصویر"""

    if request.method == 'POST':
        prompt = request.POST.get('prompt', '').strip()
        style = request.POST.get('style', 'educational')
        quality = request.POST.get('quality', 'standard')
        is_educational = request.POST.get('educational', 'on') == 'on'

        if not prompt:
            messages.error(request, 'لطفاً پرامپت تصویر را وارد کنید')
            return redirect('image_generator:index')

        try:
            # تولید تصویر
            result = generate_ai_image(prompt, style, quality, is_educational)

            if result['success']:
                # ذخیره در دیتابیس
                image_obj = GeneratedImage.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    prompt=prompt,
                    enhanced_prompt=result.get('enhanced_prompt', ''),
                    style=style,
                    quality=quality,
                    image_url=result.get('image_url', ''),
                    is_educational=is_educational,
                    processing_time=result.get('processing_time', 0),
                    success=True
                )

                messages.success(request, 'تصویر با موفقیت تولید شد')
                return redirect('image_generator:history')

            else:
                messages.error(request, result.get('error', 'خطا در تولید تصویر'))
                return redirect('image_generator:index')

        except Exception as e:
            messages.error(request, f'خطا در تولید تصویر: {str(e)}')
            return redirect('image_generator:index')

    return redirect('image_generator:index')


@csrf_exempt
@require_http_methods(["POST"])
def api_generate_image(request):
    """API تولید تصویر"""

    try:
        data = json.loads(request.body)
        prompt = data.get('prompt', '').strip()
        style = data.get('style', 'educational')
        quality = data.get('quality', 'standard')
        is_educational = data.get('educational', True)

        if not prompt:
            return JsonResponse({
                'success': False,
                'error': 'پرامپت تصویر الزامی است'
            })

        # شروع زمان پردازش
        start_time = time.time()

        # تولید تصویر
        result = generate_ai_image(prompt, style, quality, is_educational)

        # پایان زمان پردازش
        processing_time = time.time() - start_time

        if result['success']:
            # ذخیره در دیتابیس
            image_obj = GeneratedImage.objects.create(
                prompt=prompt,
                enhanced_prompt=result.get('enhanced_prompt', ''),
                style=style,
                quality=quality,
                image_url=result.get('image_url', ''),
                is_educational=is_educational,
                processing_time=processing_time,
                success=True
            )

            return JsonResponse({
                'success': True,
                'image_id': image_obj.id,
                'image_url': result.get('image_url', ''),
                'enhanced_prompt': result.get('enhanced_prompt', ''),
                'processing_time': round(processing_time, 2)
            })
        else:
            return JsonResponse({
                'success': False,
                'error': result.get('error', 'خطا در تولید تصویر')
            })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'خطا در پردازش درخواست: {str(e)}'
        })


def generate_ai_image(prompt, style, quality, is_educational):
    """تولید تصویر با هوش مصنوعی"""

    try:
        # بهبود پرامپت
        enhanced_prompt = enhance_image_prompt(prompt, style, quality, is_educational)

        # در اینجا باید از API تصویرسازی استفاده شود
        # فعلاً یک شبیه‌سازی انجام می‌دهیم

        # شبیه‌سازی تولید تصویر
        import hashlib
        import base64

        # ایجاد یک تصویر ساده SVG به عنوان placeholder
        svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="512" height="512" xmlns="http://www.w3.org/2000/svg">
  <rect width="512" height="512" fill="#f0f0f0"/>
  <text x="256" y="250" font-family="Arial" font-size="24" fill="#333" text-anchor="middle">
    تصویر تولید شده
  </text>
  <text x="256" y="280" font-family="Arial" font-size="16" fill="#666" text-anchor="middle">
    سبک: {style}
  </text>
  <text x="256" y="300" font-family="Arial" font-size="16" fill="#666" text-anchor="middle">
    Nano Banana Style
  </text>
</svg>'''

        # تبدیل به base64
        svg_base64 = base64.b64encode(svg_content.encode('utf-8')).decode('utf-8')
        image_url = f"data:image/svg+xml;base64,{svg_base64}"

        # در واقعیت اینجا باید از API مانند DALL-E, Midjourney, یا Stable Diffusion استفاده شود

        return {
            'success': True,
            'image_url': image_url,
            'enhanced_prompt': enhanced_prompt,
            'processing_time': 2.5
        }

    except Exception as e:
        return {
            'success': False,
            'error': f'خطا در تولید تصویر: {str(e)}'
        }


def enhance_image_prompt(prompt, style, quality, is_educational):
    """بهبود پرامپت تصویر"""

    enhanced = prompt

    # اضافه کردن عناصر آموزشی
    if is_educational:
        enhanced += ', educational illustration, clear and informative, Nano Banana style, pedagogical design, Iranian educational context'

    # تنظیم سبک
    style_modifiers = {
        'educational': 'educational diagram, clear labels, professional lighting, high contrast for readability',
        'realistic': 'photorealistic, detailed textures, natural lighting, 8k resolution, hyperrealistic',
        'cinematic': 'cinematic lighting, dramatic composition, movie poster style, professional photography',
        'cartoon': 'cartoon style, colorful, fun and engaging, animated character design',
        'minimal': 'minimalist design, clean lines, simple composition, modern aesthetic',
        'nano_banana': 'Nano Banana style, ultra-detailed, cinematic realism, professional quality, educational focus',
        'scientific': 'scientific illustration, technical accuracy, precise details, laboratory setting',
        'historical': 'historical accuracy, period clothing, authentic setting, documentary style',
        'cultural': 'cultural authenticity, traditional elements, Iranian cultural motifs, respectful representation'
    }

    if style in style_modifiers:
        enhanced += f', {style_modifiers[style]}'

    # تنظیم کیفیت
    quality_modifiers = {
        'standard': 'high quality, detailed',
        'high': 'ultra high quality, extremely detailed, 8k resolution',
        'ultra': 'maximum quality, photorealistic, ultra detailed, 16k resolution, masterpiece'
    }

    if quality in quality_modifiers:
        enhanced += f', {quality_modifiers[quality]}'

    # اضافه کردن سبک پایه Nano Banana
    enhanced += ', Nano Banana artistic style, cinematic composition, professional artwork, inspirational mood'

    return enhanced


def image_history(request):
    """تاریخچه تصاویر تولید شده"""

    images = GeneratedImage.objects.filter(
        success=True
    ).order_by('-generated_at')

    # فیلترها
    style_filter = request.GET.get('style')
    if style_filter:
        images = images.filter(style=style_filter)

    quality_filter = request.GET.get('quality')
    if quality_filter:
        images = images.filter(quality=quality_filter)

    # صفحه‌بندی
    page_size = 12
    page = int(request.GET.get('page', 1))
    start = (page - 1) * page_size
    end = start + page_size

    total_images = images.count()
    total_pages = (total_images + page_size - 1) // page_size

    images_page = images[start:end]

    return render(request, 'image_generator/history.html', {
        'title': 'تاریخچه تصاویر - Armin AI',
        'images': images_page,
        'current_page': page,
        'total_pages': total_pages,
        'has_next': page < total_pages,
        'has_prev': page > 1,
        'style_filter': style_filter,
        'quality_filter': quality_filter,
        'styles': GeneratedImage.STYLE_CHOICES,
        'qualities': GeneratedImage.QUALITY_CHOICES
    })


def delete_image(request, image_id):
    """حذف تصویر"""

    image_obj = get_object_or_404(GeneratedImage, id=image_id)

    # بررسی مجوز (فقط صاحب تصویر یا ادمین)
    if request.user.is_authenticated and image_obj.user == request.user or request.user.is_staff:
        image_obj.delete()
        messages.success(request, 'تصویر با موفقیت حذف شد')
    else:
        messages.error(request, 'شما اجازه حذف این تصویر را ندارید')

    return redirect('image_generator:history')


# توابع کمکی

def get_image_templates_by_category(category):
    """دریافت الگوهای تصویر بر اساس دسته"""

    return ImagePromptTemplate.objects.filter(
        category=category,
        is_active=True
    ).order_by('-usage_count')


def create_image_from_url(image_url, filename):
    """ایجاد فایل تصویر از URL"""

    try:
        response = requests.get(image_url, timeout=30)
        if response.status_code == 200:
            return ContentFile(response.content, name=filename)
    except:
        pass
    return None