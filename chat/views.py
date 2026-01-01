from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.utils import timezone
from django.db import models
from .models import UserAPIKey, UserSettings, APIUsage
import json
from .utils import get_armin_ai_instance_for_user


def home(request):
    """صفحه اصلی چت"""
    return render(request, 'chat/home.html', {
        'title': 'Armin AI - هوش مصنوعی آموزشی ایرانی',
    })


def chat_interface(request):
    """رابط چت اصلی"""
    return render(request, 'chat/chat.html', {
        'title': 'چت با آرمین - Armin AI',
    })


@csrf_exempt
@require_http_methods(["POST"])
def send_message(request):
    """ارسال پیام به هوش مصنوعی با قابلیت‌های پیشرفته"""
    try:
        data = json.loads(request.body)
        message = data.get('message', '')
        expert_mode = data.get('expert_mode', 'general')
        context = data.get('context', [])
        show_reasoning = data.get('show_reasoning', False)
        auto_search = data.get('auto_search', True)
        temperature = data.get('temperature', 0.7)
        model = data.get('model', 'gemini-1.5-flash')

        if not message.strip():
            return JsonResponse({'error': 'پیام نمی‌تواند خالی باشد'})

        # دریافت نمونه ArminAI با API شخصی کاربر
        ai = get_armin_ai_instance_for_user(
            user=request.user if request.user.is_authenticated else None,
            model=model,
            temperature=temperature
        )

        # ارسال پیام با قابلیت‌های پیشرفته
        response = ai.chat(message, context, expert_mode, auto_search, temperature, model, show_reasoning)

        if response['success']:
            result = {
                'success': True,
                'response': response['response'],
                'model': response.get('model', 'gemini-1.5-flash'),
                'temperature': response.get('temperature', 0.7),
                'expert_mode': expert_mode,
                'used_search': response.get('used_search', False),
                'message_length': response.get('message_length', 0),
                'response_length': response.get('response_length', 0),
                'suggestions': response.get('suggestions', [])
            }

            # اضافه کردن مراحل استدلال اگر درخواست شده
            if show_reasoning and 'reasoning_steps' in response:
                result['reasoning_steps'] = response['reasoning_steps']

            return JsonResponse(result)
        else:
            return JsonResponse({
                'success': False,
                'error': response.get('error', 'خطای نامشخص'),
                'response': response.get('response', '')
            })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'خطا در پردازش درخواست: {str(e)}'
        })


@csrf_exempt
@require_http_methods(["POST"])
def edit_message(request):
    """ویرایش پیام ارسال شده"""
    try:
        data = json.loads(request.body)
        message_id = data.get('message_id')
        new_content = data.get('new_content', '')
        context = data.get('context', [])
        expert_mode = data.get('expert_mode', 'general')

        if not new_content.strip():
            return JsonResponse({'error': 'محتوای جدید نمی‌تواند خالی باشد'})

        # دریافت نمونه ArminAI با API شخصی کاربر
        ai = get_armin_ai_instance_for_user(
            user=request.user if request.user.is_authenticated else None
        )

        # ارسال پیام ویرایش شده
        response = ai.chat(new_content, context, expert_mode)

        if response['success']:
            return JsonResponse({
                'response': response['response'],
                'edited': True,
                'message_id': message_id
            })
        else:
            return JsonResponse({'error': response.get('error', 'خطای نامشخص')})

    except Exception as e:
        return JsonResponse({'error': f'خطا در ویرایش پیام: {str(e)}'})


@csrf_exempt
@require_http_methods(["POST"])
def google_search(request):
    """جستجو در گوگل"""
    try:
        data = json.loads(request.body)
        query = data.get('query', '')

        if not query.strip():
            return JsonResponse({'error': 'عبارت جستجو نمی‌تواند خالی باشد'})

        ai = get_armin_ai_instance_for_user(
            user=request.user if request.user.is_authenticated else None
        )
        search_results = ai.google_search(query)

        if search_results['success']:
            return JsonResponse({
                'results': search_results['results'],
                'query': query
            })
        else:
            return JsonResponse({'error': search_results.get('error', 'خطا در جستجو')})

    except Exception as e:
        return JsonResponse({'error': f'خطا در جستجوی گوگل: {str(e)}'})


def generate_steps_explanation(response, expert_mode):
    """تولید توضیحات مرحله‌به‌مرحله"""
    steps = []

    if expert_mode == 'math':
        steps = [
            "📊 تحلیل مسئله و شناسایی متغیرها",
            "🔢 اعمال فرمول‌های مربوطه",
            "⚡ انجام محاسبات مرحله‌به‌مرحله",
            "✅ بررسی پاسخ و اعتبارسنجی"
        ]
    elif expert_mode == 'physics':
        steps = [
            "🔍 شناسایی پدیده فیزیکی",
            "📈 تعیین متغیرهای کلیدی",
            "⚖️ اعمال قوانین فیزیکی",
            "🧮 حل معادلات",
            "🔬 تفسیر نتایج"
        ]
    elif expert_mode == 'chemistry':
        steps = [
            "🧪 شناسایی ترکیبات و واکنش",
            "⚗️ تحلیل مکانیسم واکنش",
            "🧫 بررسی شرایط آزمایش",
            "📊 تفسیر نتایج"
        ]
    elif expert_mode == 'programming':
        steps = [
            "💻 تحلیل مسئله برنامه‌نویسی",
            "🔧 طراحی الگوریتم",
            "⌨️ نوشتن کد",
            "🧪 تست و اشکال‌زدایی",
            "🚀 بهینه‌سازی"
        ]
    else:
        steps = [
            "🎯 درک مسئله",
            "🧠 تحلیل و تفکر",
            "💡 ارائه راه‌حل",
            "✅ نتیجه‌گیری"
        ]

    return steps


def settings_view(request):
    """صفحه تنظیمات"""
    return render(request, 'chat/settings.html', {
        'title': 'تنظیمات - Armin AI'
    })


@csrf_exempt
@require_http_methods(["POST"])
def save_settings(request):
    """ذخیره تنظیمات کاربر"""
    try:
        data = json.loads(request.body)
        settings_data = {
            'ai_model': data.get('ai_model', 'gemini-1.5-flash'),
            'temperature': data.get('temperature', 0.7),
            'theme': data.get('theme', 'light'),
            'language': data.get('language', 'fa'),
            'notifications': data.get('notifications', True)
        }

        # در اینجا می‌توان تنظیمات را در دیتابیس ذخیره کرد
        # فعلاً فقط تایید می‌کنیم

        return JsonResponse({
            'success': True,
            'settings': settings_data
        })

    except Exception as e:
        return JsonResponse({'error': f'خطا در ذخیره تنظیمات: {str(e)}'})


def user_api_settings(request):
    """صفحه تنظیمات API کاربر"""

    if not request.user.is_authenticated:
        return redirect('login')

    # دریافت یا ایجاد تنظیمات API کاربر
    user_api, created = UserAPIKey.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        # به‌روزرسانی تنظیمات API
        user_api.gemini_api_key = request.POST.get('gemini_api_key', '').strip()
        user_api.google_search_api_key = request.POST.get('google_search_api_key', '').strip()
        user_api.google_search_cx = request.POST.get('google_search_cx', '').strip()
        user_api.is_active = request.POST.get('is_active', 'on') == 'on'
        user_api.save()

        messages.success(request, 'تنظیمات API با موفقیت ذخیره شد')
        return redirect('chat:api_settings')

    return render(request, 'chat/api_settings.html', {
        'title': 'تنظیمات API - Armin AI',
        'user_api': user_api,
        'has_custom_keys': user_api.has_gemini_key(),
        'has_google_keys': user_api.has_google_keys(),
    })


def home(request):
    """صفحه اصلی چت"""
    return render(request, 'chat/home.html', {
        'title': 'Armin AI - هوش مصنوعی آموزشی ایرانی',
    })


def chat_interface(request):
    """رابط چت اصلی"""
    return render(request, 'chat/chat.html', {
        'title': 'چت با آرمین - Armin AI',
    })


def user_profile_settings(request):
    """صفحه تنظیمات پروفایل کاربر"""

    if not request.user.is_authenticated:
        return redirect('login')

    # دریافت یا ایجاد تنظیمات کاربر
    user_settings, created = UserSettings.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        # به‌روزرسانی تنظیمات
        user_settings.theme = request.POST.get('theme', 'light')
        user_settings.language = request.POST.get('language', 'fa')
        user_settings.ai_model = request.POST.get('ai_model', 'gemini-1.5-flash')
        user_settings.temperature = float(request.POST.get('temperature', 0.7))
        user_settings.auto_search = request.POST.get('auto_search', 'on') == 'on'
        user_settings.notifications = request.POST.get('notifications', 'on') == 'on'
        user_settings.max_tokens = int(request.POST.get('max_tokens', 4096))
        user_settings.save_history = request.POST.get('save_history', 'on') == 'on'
        user_settings.save()

        messages.success(request, 'تنظیمات با موفقیت ذخیره شد')
        return redirect('chat:profile_settings')

    return render(request, 'chat/profile_settings.html', {
        'title': 'تنظیمات پروفایل - Armin AI',
        'user_settings': user_settings,
    })


def api_usage_stats(request):
    """آمار استفاده از API"""

    if not request.user.is_authenticated:
        return redirect('login')

    # آمار استفاده از API
    usage_stats = APIUsage.objects.filter(user=request.user).order_by('-date')[:30]

    # آمار کلی
    total_requests = usage_stats.aggregate(
        total_requests=models.Sum('requests_count'),
        total_cost=models.Sum('cost_estimate')
    )

    return render(request, 'chat/api_stats.html', {
        'title': 'آمار API - Armin AI',
        'usage_stats': usage_stats,
        'total_requests': total_requests['total_requests'] or 0,
        'total_cost': total_requests['total_cost'] or 0,
    })


def about(request):
    """صفحه درباره ما"""
    return render(request, 'chat/about.html', {
        'title': 'درباره Armin AI',
    })


def help_view(request):
    """صفحه راهنما"""
    return render(request, 'chat/help.html', {
        'title': 'راهنمای استفاده از Armin AI'
    })