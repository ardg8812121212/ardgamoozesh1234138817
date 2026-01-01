from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from chat.utils import get_armin_ai_instance


def index(request):
    """صفحه اصلی دستیار متخصص"""
    experts = [
        {
            'id': 'math',
            'name': 'متخصص ریاضی',
            'description': 'حل مسائل ریاضی پیشرفته با توضیحات مرحله‌به‌مرحله',
            'icon': 'bi-calculator',
            'color': '#667eea',
            'capabilities': [
                'جبر پیشرفته',
                'هندسه تحلیلی',
                'حسابان',
                'آمار و احتمال',
                'ریاضیات گسسته'
            ]
        },
        {
            'id': 'physics',
            'name': 'متخصص فیزیک',
            'description': 'تدریس فیزیک نظری و کاربردی با مثال‌های عملی',
            'icon': 'bi-gear',
            'color': '#8b5cf6',
            'capabilities': [
                'مکانیک کلاسیک',
                'الکترومغناطیس',
                'فیزیک مدرن',
                'فیزیک هستهای',
                'فیزیک کاربردی'
            ]
        },
        {
            'id': 'chemistry',
            'name': 'متخصص شیمی',
            'description': 'آموزش شیمی آلی، معدنی و تجزیه با آزمایش‌های مجازی',
            'icon': 'bi-test-tube',
            'color': '#10b981',
            'capabilities': [
                'شیمی آلی',
                'شیمی معدنی',
                'شیمی تجزیه',
                'ترمودینامیک',
                'کینتیک شیمیایی'
            ]
        },
        {
            'id': 'programming',
            'name': 'متخصص برنامه‌نویسی',
            'description': 'آموزش برنامه‌نویسی از مبتدی تا پیشرفته',
            'icon': 'bi-code-slash',
            'color': '#f59e0b',
            'capabilities': [
                'Python پیشرفته',
                'الگوریتم‌ها',
                'ساختار داده‌ها',
                'شبکه و امنیت',
                'هوش مصنوعی'
            ]
        },
        {
            'id': 'life_coaching',
            'name': 'مربی زندگی',
            'description': 'راهنمایی تحصیلی و زندگی با رویکرد روانشناسی مثبت',
            'icon': 'bi-heart',
            'color': '#ef4444',
            'capabilities': [
                'مدیریت زمان',
                'کنترل استرس',
                'انگیزش تحصیلی',
                'توسعه مهارت‌ها',
                'برنامه‌ریزی زندگی'
            ]
        }
    ]

    return render(request, 'expert_assistant/index.html', {
        'title': 'دستیار متخصص - Armin AI',
        'experts': experts
    })


def math_expert(request):
    """صفحه متخصص ریاضی"""
    return render_expert_page(request, 'math', {
        'title': 'متخصص ریاضی - Armin AI',
        'expert_name': 'متخصص ریاضی فرازمینی',
        'description': 'حل پیشرفته مسائل ریاضی با قدرت ماورایی و توضیحات کامل',
        'topics': [
            'معادلات دیفرانسیل', 'آنالیز ریاضی', 'جبر خطی',
            'هندسه', 'آمار پیشرفته', 'توابع مختلط'
        ]
    })


def physics_expert(request):
    """صفحه متخصص فیزیک"""
    return render_expert_page(request, 'physics', {
        'title': 'متخصص فیزیک - Armin AI',
        'expert_name': 'متخصص فیزیک فرازمینی',
        'description': 'تدریس فیزیک پیشرفته با شبیه‌سازی‌های مجازی و آزمایش‌های نظری',
        'topics': [
            'فیزیک کوانتوم', 'نسبیت', 'فیزیک ذرات',
            'فیزیک پلاسما', 'فیزیک کاربردی', 'نجوم'
        ]
    })


def chemistry_expert(request):
    """صفحه متخصص شیمی"""
    return render_expert_page(request, 'chemistry', {
        'title': 'متخصص شیمی - Armin AI',
        'expert_name': 'متخصص شیمی فرازمینی',
        'description': 'آموزش شیمی پیشرفته با مدل‌سازی مولکولی و آزمایش‌های مجازی',
        'topics': [
            'شیمی کوانتوم', 'شیمی پلیمر', 'شیمی دارویی',
            'شیمی محیط زیست', 'نانوشیمی', 'شیمی آلی پیشرفته'
        ]
    })


def programming_expert(request):
    """صفحه متخصص برنامه‌نویسی"""
    return render_expert_page(request, 'programming', {
        'title': 'متخصص برنامه‌نویسی - Armin AI',
        'expert_name': 'متخصص برنامه‌نویسی فرازمینی',
        'description': 'آموزش برنامه‌نویسی پیشرفته با فناوری فراتر از زمان حاضر',
        'topics': [
            'هوش مصنوعی', 'یادگیری ماشین', 'بلاکچین',
            'امنیت سایبری', 'کلان داده', 'ابر رایانش'
        ]
    })


def life_coaching_expert(request):
    """صفحه مربی زندگی"""
    return render_expert_page(request, 'life_coaching', {
        'title': 'مربی زندگی - Armin AI',
        'expert_name': 'مربی زندگی فرازمینی',
        'description': 'راهنمایی زندگی با رویکرد روانشناسی پیشرفته و انگیزش فرا-انسانی',
        'topics': [
            'مدیریت استرس پیشرفته', 'توسعه رهبری', 'روانشناسی مثبت',
            'هوش عاطفی', 'برنامه‌ریزی استراتژیک', 'توسعه شخصی'
        ]
    })


def render_expert_page(request, expert_type, context):
    """تابع کمکی برای رندر صفحات متخصصین"""
    context.update({
        'expert_type': expert_type,
        'expert_icon': get_expert_icon(expert_type),
        'expert_color': get_expert_color(expert_type),
    })
    return render(request, 'expert_assistant/expert.html', context)


def get_expert_icon(expert_type):
    """دریافت آیکون مناسب برای هر متخصص"""
    icons = {
        'math': 'bi-calculator',
        'physics': 'bi-gear',
        'chemistry': 'bi-test-tube',
        'programming': 'bi-code-slash',
        'life_coaching': 'bi-heart'
    }
    return icons.get(expert_type, 'bi-person')


def get_expert_color(expert_type):
    """دریافت رنگ مناسب برای هر متخصص"""
    colors = {
        'math': '#667eea',
        'physics': '#8b5cf6',
        'chemistry': '#10b981',
        'programming': '#f59e0b',
        'life_coaching': '#ef4444'
    }
    return colors.get(expert_type, '#6b7280')


@csrf_exempt
@require_http_methods(["POST"])
def api_expert_chat(request):
    """API چت با متخصصین"""

    try:
        data = json.loads(request.body)
        expert_type = data.get('expert_type', 'general')
        message = data.get('message', '').strip()
        context = data.get('context', [])
        show_steps = data.get('show_steps', False)

        if not message:
            return JsonResponse({
                'success': False,
                'error': 'پیام نمی‌تواند خالی باشد'
            })

        # دریافت نمونه ArminAI با تنظیمات متخصص و API شخصی
        ai = get_armin_ai_instance_for_user(
            user=request.user if request.user.is_authenticated else None
        )

        # آماده‌سازی پرامپت مخصوص متخصص
        expert_prompt = get_expert_prompt(expert_type, message, context)

        # ارسال به هوش مصنوعی
        response = ai.chat(expert_prompt)

        if response['success']:
            result = {
                'response': response['response'],
                'model': response.get('model', 'gemini-1.5-flash'),
                'temperature': response.get('temperature', 0.7),
                'expert_type': expert_type
            }

            # اضافه کردن توضیحات مرحله‌به‌مرحله در صورت درخواست
            if show_steps:
                result['steps'] = generate_expert_steps(expert_type, message, response['response'])

            # اضافه کردن محتوای آموزشی ویژه
            result['educational_content'] = generate_educational_content(expert_type, message)

            return JsonResponse(result)
        else:
            return JsonResponse({
                'success': False,
                'error': response.get('error', 'خطای نامشخص')
            })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'خطا در پردازش درخواست: {str(e)}'
        })


def get_expert_prompt(expert_type, message, context):
    """تولید پرامپت مخصوص هر متخصص"""

    base_prompt = f"""
تو متخصص {get_expert_name(expert_type)} هستی با قدرت فرازمینی.
طراح: آرمین دهقان
شعار: Smart Education for Iranian Minds

وظایف تو:
{chr(10).join(get_expert_duties(expert_type))}

سبک پاسخ‌دهی:
• پاسخ به فارسی
• توضیحات مرحله‌به‌مرحله و کامل
• استفاده از مثال‌های عملی
• تمرکز بر فهم عمیق نه حفظ کردن
• تشویق و انگیزش فراوان

سابقه گفتگو:
"""

    # اضافه کردن سابقه
    if context:
        for msg in context[-5:]:
            role = "دانشجو" if msg.get('role') == 'user' else "استاد"
            base_prompt += f"{role}: {msg.get('content', '')}\n"

    base_prompt += f"\nدانشجو: {message}\nاستاد:"

    return base_prompt


def get_expert_name(expert_type):
    """دریافت نام کامل متخصص"""
    names = {
        'math': 'ریاضی فرازمینی',
        'physics': 'فیزیک فرازمینی',
        'chemistry': 'شیمی فرازمینی',
        'programming': 'برنامه‌نویسی فرازمینی',
        'life_coaching': 'زندگی و روانشناسی فرازمینی'
    }
    return names.get(expert_type, 'آموزشی فرازمینی')


def get_expert_duties(expert_type):
    """دریافت وظایف هر متخصص"""
    duties = {
        'math': [
            'حل مسائل ریاضی پیشرفته با قدرت ماورایی',
            'توضیح فرمول‌ها و مفاهیم ریاضی به صورت کامل',
            'آموزش تفکر منطقی و حل مسئله',
            'ارائه مثال‌های کاربردی در زندگی واقعی',
            'تشویق به یادگیری عمیق ریاضیات'
        ],
        'physics': [
            'تدریس فیزیک با شبیه‌سازی‌های پیشرفته',
            'توضیح پدیده‌های فیزیکی با آزمایش‌های مجازی',
            'آموزش فیزیک نظری و کاربردی',
            'پیش‌بینی نتایج آزمایش‌ها',
            'ترغیب به کنجکاوی علمی'
        ],
        'chemistry': [
            'آموزش شیمی با مدل‌سازی مولکولی پیشرفته',
            'توضیح واکنش‌های شیمیایی با جزئیات کامل',
            'آموزش شیمی آلی، معدنی و تجزیه',
            'پیشنهاد آزمایش‌های ایمن و آموزشی',
            'ترویج شیمی کاربردی در زندگی'
        ],
        'programming': [
            'آموزش برنامه‌نویسی از پایه تا پیشرفته',
            'نوشتن کد بهینه و خوانا',
            'توضیح الگوریتم‌ها و ساختار داده‌ها',
            'آموزش مفاهیم پیشرفته برنامه‌نویسی',
            'ترغیب به حل مسئله با کد'
        ],
        'life_coaching': [
            'راهنمایی تحصیلی با رویکرد روانشناسی',
            'مدیریت استرس و اضطراب امتحانات',
            'توسعه مهارت‌های زندگی و یادگیری',
            'انگیزش و اعتماد به نفس',
            'برنامه‌ریزی مسیر تحصیلی و شغلی'
        ]
    }
    return duties.get(expert_type, [])


def generate_expert_steps(expert_type, question, response):
    """تولید مراحل حل مسئله مخصوص هر متخصص"""

    if expert_type == 'math':
        return [
            "🔍 درک مسئله و شناسایی متغیرها",
            "📊 انتخاب روش حل مناسب",
            "⚡ اعمال فرمول‌ها و عملیات ریاضی",
            "✅ بررسی پاسخ و اعتبارسنجی",
            "💡 تفسیر نتایج در زندگی واقعی"
        ]
    elif expert_type == 'physics':
        return [
            "🔬 شناسایی پدیده فیزیکی",
            "📈 تعیین متغیرهای کلیدی",
            "⚖️ اعمال قوانین فیزیکی مربوطه",
            "🧮 حل معادلات ریاضی",
            "🔬 تحلیل و تفسیر نتایج"
        ]
    elif expert_type == 'chemistry':
        return [
            "🧪 شناسایی ترکیبات و واکنش",
            "⚗️ تحلیل مکانیسم واکنش",
            "🧫 بررسی شرایط آزمایش",
            "📊 اندازه‌گیری و محاسبات",
            "🔬 تفسیر نتایج آزمایش"
        ]
    elif expert_type == 'programming':
        return [
            "💻 تحلیل مسئله برنامه‌نویسی",
            "🔧 طراحی الگوریتم و ساختار",
            "⌨️ پیاده‌سازی کد",
            "🧪 تست و اشکال‌زدایی",
            "🚀 بهینه‌سازی و مستندسازی"
        ]
    elif expert_type == 'life_coaching':
        return [
            "🎯 شناسایی چالش‌ها و اهداف",
            "🧠 تحلیل روانی و رفتاری",
            "📝 تدوین برنامه عملی",
            "⚡ اجرای گام‌های عملی",
            "📈 ارزیابی پیشرفت و تنظیم"
        ]
    else:
        return [
            "🎓 درک مسئله",
            "🧠 تحلیل و تفکر",
            "💡 ارائه راه‌حل",
            "✅ نتیجه‌گیری"
        ]


def generate_educational_content(expert_type, question):
    """تولید محتوای آموزشی اضافه"""

    content = {}

    if expert_type == 'math':
        content.update({
            'formulas': [
                'E = mc² (انرژی)',
                'F = ma (قانون دوم نیوتن)',
                'PV = nRT (قانون گازها)'
            ],
            'tips': [
                'برای حل معادلات، همیشه از ساده به پیچیده بروید',
                'نمودارها را برای درک بهتر رسم کنید',
                'واحدهای فیزیکی را همیشه چک کنید'
            ]
        })

    elif expert_type == 'programming':
        content.update({
            'code_examples': [
                'def fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)',
                'for i in range(10):\n    print(f"عدد: {i}")',
                'class Calculator:\n    def add(self, a, b):\n        return a + b'
            ],
            'best_practices': [
                'از نام‌گذاری معنادار استفاده کنید',
                'کد را به توابع کوچک تقسیم کنید',
                'همیشه کامنت‌های مفید اضافه کنید'
            ]
        })

    return content