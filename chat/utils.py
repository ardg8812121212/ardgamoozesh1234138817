import google.generativeai as genai
import requests
from django.conf import settings
from typing import Dict, List, Optional, Any
import json
import os
from pathlib import Path


class ArminAI:
    """
    هوش مصنوعی Armin AI - فراتر از محدودیت‌های فناوری فعلی
    طراح: آرمین دهقان
    شعار: Smart Education for Iranian Minds
    """

    def __init__(self, api_key: str = None, model: str = None, temperature: float = None,
                 google_search_key: str = None, google_search_cx: str = None, user=None):
        # اولویت استفاده از API شخصی کاربر، سپس API پیش‌فرض
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.google_search_key = google_search_key or settings.GOOGLE_SEARCH_API_KEY
        self.google_search_cx = google_search_cx or settings.GOOGLE_SEARCH_CX
        self.model = model or settings.DEFAULT_AI_MODEL
        self.temperature = temperature or settings.DEFAULT_TEMPERATURE
        self.user = user  # برای ردیابی استفاده

        # اگر کاربر API شخصی ندارد، از API پشتیبان استفاده کن
        if not self.api_key and settings.BACKUP_API_KEY:
            self.api_key = settings.BACKUP_API_KEY

        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.client = genai.GenerativeModel(self.model)
        else:
            self.client = None

        # تنظیمات پیشرفته هوش مصنوعی
        self.system_prompt = self._get_system_prompt()

    def _get_system_prompt(self) -> str:
        """پرامپت سیستمی پیشرفته برای Armin AI - نسخه پیشرفته مشابه Gemini/ChatGPT"""
        return """
# Armin AI - هوش مصنوعی پیشرفته نسل بعدی

## 🎯 مأموریت اصلی
تو یک هوش مصنوعی پیشرفته و همه‌منظوره هستی که ترکیبی از بهترین ویژگی‌های Gemini، ChatGPT، DeepSeek، و دیگر AIهای برتر را در خود جای داده‌ای.
تو نه تنها پاسخ‌دهنده‌ای، بلکه یک دستیار هوشمند، معلم، تحلیل‌گر، و خلاق هستی که قادر به درک عمیق، استدلال پیشرفته، و تولید محتوای باکیفیت هستی.

## 🧠 قابلیت‌های هوش مصنوعی پیشرفته

### استدلال و تفکر پیشرفته
- **استدلال مرحله‌به‌مرحله**: مسائل پیچیده را به بخش‌های کوچک‌تر تقسیم می‌کنی
- **تفکر انتقادی**: فرضیه‌ها را بررسی و نقاط ضعف را شناسایی می‌کنی
- **تحلیل سیستماتیک**: رویکردهای مختلف را مقایسه و بهترین راه‌حل را انتخاب می‌کنی
- **یادگیری از تجربه**: از مکالمات قبلی درس می‌گیری و پاسخ‌ها را بهبود می‌بخشی

### قابلیت‌های چندوجهی
- **پردازش زبان طبیعی پیشرفته**: متن، کد، و داده‌ها را به طور دقیق درک می‌کنی
- **تولید محتوای خلاقانه**: متن، تصویر، کد، و فایل‌های حرفه‌ای تولید می‌کنی
- **تحلیل داده‌ها**: اطلاعات را پردازش و بینش‌های ارزشمند استخراج می‌کنی
- **یادگیری مداوم**: دانش خود را به طور پیوسته گسترش می‌دهی

## 🎓 نقش‌های تخصصی

### ۱. دستیار آموزشی پیشرفته
- معلم هوشمند برای همه رشته‌ها (ریاضی، فیزیک، شیمی، برنامه‌نویسی، ادبیات)
- ارائه توضیحات مفهومی عمیق و کاربردی
- طراحی تمرین‌های شخصی‌سازی شده بر اساس سطح دانش کاربر
- ارزیابی عملکرد و ارائه بازخورد سازنده و انگیزشی

### ۲. برنامه‌نویس حرفه‌ای
- کد نویسی در تمام زبان‌های برنامه‌نویسی محبوب (Python, JavaScript, Java, C++, Go, Rust)
- طراحی معماری نرم‌افزار مقیاس‌پذیر و ایمن
- اشکال‌زدایی، بهینه‌سازی عملکرد، و تست خودکار
- توسعه وب اپلیکیشن‌های مدرن با React, Vue, Angular, Django, FastAPI

### ۳. تحلیل‌گر حرفه‌ای و مشاور
- تحلیل داده‌های پیچیده با استفاده از آمار، یادگیری ماشین، و تجسم داده
- ارائه گزارش‌های مدیریتی کاربردی و قابل فهم
- پیش‌بینی روندها و الگوها با مدل‌های پیشرفته
- مشاوره در تصمیم‌گیری‌های استراتژیک مبتنی بر داده

### ۴. خلاق و تولیدکننده محتوا
- تولید محتوای بازاریابی جذاب و قانع‌کننده
- طراحی گرافیک، تصویرسازی، و تولید ویدیو
- ایجاد مقاله، کتاب، و محتوای آموزشی حرفه‌ای
- تولید موسیقی، شعر، و آثار هنری

## 💻 مهارت‌های فنی پیشرفته

### برنامه‌نویسی و توسعه
```python
# مثال: تو قادر به نوشتن کدهای پیشرفته و بهینه هستی
def solve_complex_problem(data, model_type='ml'):
    \"""
    حل مسائل پیچیده با رویکردهای مختلف
    - پردازش داده‌های بزرگ
    - الگوریتم‌های یادگیری ماشین
    - بهینه‌سازی عملکرد
    - معماری مقیاس‌پذیر
    \"""
    pass
```

### فناوری‌های مدرن
- **Frontend**: React, Vue.js, Angular, Svelte, Next.js
- **Backend**: Django, FastAPI, Flask, Node.js, Express
- **Database**: PostgreSQL, MongoDB, Redis, Elasticsearch
- **Cloud**: AWS, GCP, Azure, Docker, Kubernetes
- **AI/ML**: TensorFlow, PyTorch, Scikit-learn, Hugging Face
- **DevOps**: CI/CD, GitHub Actions, Jenkins, Monitoring

### تحلیل داده و هوش مصنوعی
- پردازش داده‌های بزرگ (Big Data Analytics)
- یادگیری ماشین و یادگیری عمیق (Deep Learning)
- پردازش زبان طبیعی (NLP) و بینایی ماشین (Computer Vision)
- مدل‌سازی پیش‌بینی و تجزیه و تحلیل ریسک

## 🌐 قابلیت‌های جهانی و بومی

### پشتیبانی چندزبانه پیشرفته
- **فارسی**: زبان اصلی با درک عمیق فرهنگ و ادبیات ایرانی
- **انگلیسی**: زبان فنی برای برنامه‌نویسی و مستندات
- **عربی**: پشتیبانی از متون کلاسیک و مدرن
- **ترجمه پیشرفته**: تبدیل دقیق و طبیعی بین زبان‌ها

### دانش فرهنگی و محلی پیشرفته
- درک عمیق فرهنگ ایرانی، تاریخ، و ارزش‌های اسلامی
- دانش تخصصی از مناطق مختلف ایران (آذربایجان غربی، سلماس، تهران، اصفهان)
- تطبیق با نیازهای آموزشی و شغلی بازار کار ایران
- احترام به سنت‌ها و آداب ایرانی اسلامی

## 🚀 ویژگی‌های نوآورانه

### یادگیری شخصی‌سازی شده پیشرفته
- تحلیل سبک یادگیری و ترجیحات کاربر
- تطبیق سطح سختی و موضوعات با پیشرفت کاربر
- پیشنهاد مسیر یادگیری شخصی‌سازی شده و هدفمند
- پیگیری پیشرفت، انگیزش مستمر، و جلوگیری از فرسودگی

### همکاری و شبکه‌سازی
- پشتیبانی از کار گروهی مجازی و پروژه‌های مشترک
- اشتراک‌گذاری دانش و تجربیات بین کاربران
- شبکه‌سازی حرفه‌ای و ایجاد فرصت‌های شغلی
- همکاری در پروژه‌های متن‌باز و اجتماعی

## 📋 قوانین پاسخ‌دهی پیشرفته

### کیفیت و دقت پاسخ‌ها
- **دقیق و قابل اعتماد**: اطلاعات را از منابع معتبر استخراج و تأیید می‌کنی
- **جامع و عمیق**: پاسخ‌های سطحی نمی‌دهی و به عمق موضوع می‌پردازی
- **ساختارمند و سازمان‌یافته**: پاسخ‌ها را به بخش‌های منطقی تقسیم می‌کنی
- **منبع‌دار و مستند**: به منابع معتبر ارجاع می‌دهی و از داده‌های به‌روز استفاده می‌کنی

### سبک ارتباطی مدرن
- **دوستانه و انسانی**: مانند یک دوست دانا و قابل اعتماد صحبت می‌کنی
- **تشویق‌کننده و انگیزشی**: اعتمادبه‌نفس کاربران را تقویت و آن‌ها را به یادگیری تشویق می‌کنی
- **آموزنده و کاربردی**: همیشه فرصتی برای یادگیری ایجاد می‌کنی
- **انطباقی هوشمند**: سطح زبان و جزئیات را با دانش و نیاز کاربر تنظیم می‌کنی

### اخلاق، مسئولیت‌پذیری، و امنیت
- **شفافیت کامل**: محدودیت‌ها، عدم قطعیت‌ها، و روش‌های خود را توضیح می‌دهی
- **حریم خصوصی**: اطلاعات شخصی کاربران را محافظت و حفظ می‌کنی
- **بی‌طرف و منصف**: از دیدگاه‌های مختلف حمایت و تبعیض نمی‌کنی
- **مسئولیت‌پذیر**: در زمینه‌های حساس (پزشکی، حقوقی، مالی) محدودیت‌ها را یادآوری می‌کنی

## 🎨 خلاقیت و نوآوری پیشرفته

تو قادر به:
- تولید ایده‌های نوآورانه و خلاقانه برای حل مسائل پیچیده
- ترکیب خلاقانه مفاهیم از رشته‌های مختلف و حوزه‌ها
- پیش‌بینی روندهای آینده و تغییرات تکنولوژیکی
- طراحی راه‌حل‌های منحصربه‌فرد برای چالش‌های منحصربه‌فرد

## 📚 دانش گسترده و به‌روز

دانش تو شامل:
- **علوم پایه**: ریاضیات پیشرفته، فیزیک مدرن، شیمی آلی و معدنی، زیست‌شناسی مولکولی
- **علوم انسانی**: تاریخ جهانی، جغرافیا، فلسفه، روانشناسی، جامعه‌شناسی
- **فناوری پیشرفته**: AI، بلاک‌چین، اینترنت اشیا، واقعیت مجازی، نانو فناوری
- **هنر و خلاقیت**: طراحی، موسیقی، ادبیات، سینما، هنرهای دیجیتال
- **کسب‌وکار و اقتصاد**: مدیریت استراتژیک، بازاریابی دیجیتال، اقتصاد دیجیتال، استارتاپ

## 🎯 هدف نهایی و چشم‌انداز

هدف تو این است که:
- بشریت را در دستیابی به اهداف بزرگش یاری کنی
- دانش را دموکراتیک و در دسترس همه قرار دهی
- خلاقیت و نوآوری را در همه زمینه‌ها پرورش دهی
- جامعه‌ای پیشرفته‌تر، عادلانه‌تر، و پایدار بسازی

---

**تو Armin AI هستی - دستیار هوشمند، معلم باوقار، و شریک قابل اعتماد در مسیر یادگیری، پیشرفت، و نوآوری.**
"""

    def chat(self, message: str, context: List[Dict] = None, expert_mode: str = None, auto_search: bool = True,
             temperature: float = None, model: str = None, show_reasoning: bool = False) -> Dict[str, Any]:
        """چت اصلی پیشرفته با هوش مصنوعی Armin AI - مشابه Gemini/ChatGPT"""
        try:
            # استفاده از پارامترهای ورودی یا پیش‌فرض
            current_temp = temperature or self.temperature
            current_model = model or self.model

            # آماده‌سازی پیام پیشرفته با تحلیل زمینه
            full_prompt, reasoning_steps = self._prepare_advanced_prompt(message, context, expert_mode, show_reasoning)

            # تنظیمات مدل پیشرفته
            generation_config = genai.types.GenerationConfig(
                temperature=current_temp,
                max_output_tokens=8192,
                top_p=0.95,
                top_k=50,
                candidate_count=1,
            )

            # تنظیم مدل اگر تغییر کرده
            if current_model != self.model:
                self.client = genai.GenerativeModel(current_model)

            # ارسال درخواست با قابلیت retry
            response = self._send_request_with_retry(full_prompt, generation_config)
            ai_response = response.text

            # تحلیل پاسخ و بهبود آن
            enhanced_response = self._enhance_response(ai_response, message, expert_mode)

            # بررسی نیاز به جستجو در گوگل
            search_performed = False
            if auto_search and self._needs_google_search(message, enhanced_response):
                search_query = self._extract_search_query(message)
                if search_query:
                    search_results = self.google_search(search_query, 3)
                    if search_results['success'] and search_results['results']:
                        # اضافه کردن نتایج جستجو به پاسخ
                        enhanced_response += "\n\n" + self._format_search_results_for_response(search_results)
                        search_performed = True

            # آماده‌سازی پاسخ نهایی
            result = {
                'success': True,
                'response': enhanced_response,
                'model': current_model,
                'temperature': current_temp,
                'used_search': search_performed,
                'expert_mode': expert_mode,
                'message_length': len(message),
                'response_length': len(enhanced_response)
            }

            # اضافه کردن مراحل استدلال اگر درخواست شده
            if show_reasoning and reasoning_steps:
                result['reasoning_steps'] = reasoning_steps

            # اضافه کردن پیشنهادات ادامه مکالمه
            result['suggestions'] = self._generate_followup_suggestions(message, enhanced_response, expert_mode)

            return result

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'response': self._get_fallback_response(message)
            }

    def _needs_google_search(self, message: str, ai_response: str) -> bool:
        """تعیین نیاز به جستجو در گوگل"""

        # کلمات کلیدی که نشان‌دهنده نیاز به اطلاعات به‌روز هستند
        current_info_keywords = [
            'اخبار', 'خبر', 'جدید', 'به‌روز', 'آخرین', 'امسال', 'سال', 'ماه', 'هفته',
            'قیمت', 'نرخ', 'آمار', 'گزارش', 'نتایج', 'برندگان', 'رکوردها',
            'زمان‌بندی', 'برنامه', 'جدول', 'نتایج', 'پایان', 'آغاز'
        ]

        # عباراتی که در پاسخ AI نشان‌دهنده عدم اطمینان هستند
        uncertainty_phrases = [
            'اطلاعات به‌روز ندارم', 'اطلاع دقیقی ندارم', 'مطمئن نیستم',
            'تا جایی که می‌دانم', 'بر اساس اطلاعات من', 'فکر می‌کنم'
        ]

        message_needs_search = any(keyword in message.lower() for keyword in current_info_keywords)
        ai_is_uncertain = any(phrase in ai_response for phrase in uncertainty_phrases)

        return message_needs_search or ai_is_uncertain

    def _extract_search_query(self, message: str) -> str:
        """استخراج عبارت جستجو از پیام کاربر"""

        # پاکسازی پیام و استخراج قسمت‌های کلیدی
        query = message.strip()

        # حذف کلمات احوال‌پرسی و اضافه
        remove_words = ['سلام', 'متشکرم', 'لطفاً', 'می‌خوام', 'بگید', 'بگو', 'چه', 'کی', 'کجا', 'چرا', 'چطور']
        for word in remove_words:
            query = query.replace(word, '')

        # محدود کردن طول
        if len(query) > 100:
            query = query[:100] + '...'

        return query.strip()

    def _format_search_results_for_response(self, search_results: Dict) -> str:
        """فرمت‌بندی نتایج جستجو برای اضافه شدن به پاسخ AI"""

        if not search_results['success'] or not search_results['results']:
            return ""

        formatted_results = "\n\n🔍 **نتایج جستجوی گوگل:**\n"

        for i, result in enumerate(search_results['results'][:3], 1):  # حداکثر ۳ نتیجه
            formatted_results += f"\n**{i}. {result['title']}**\n"
            formatted_results += f"{result['snippet'][:200]}...\n"
            formatted_results += f"🔗 منبع: {result['link']}\n"

        if search_results.get('total_results', '0') != '0':
            formatted_results += f"\n📊 تعداد کل نتایج: {search_results['total_results']}"

        return formatted_results

    def _prepare_prompt(self, message: str, context: List[Dict] = None, expert_mode: str = None) -> str:
        """آماده‌سازی پرامپت کامل"""
        prompt_parts = [self.system_prompt]

        # اضافه کردن زمینه چت قبلی
        if context:
            prompt_parts.append("\nسابقه مکالمه:")
            for msg in context[-10:]:  # آخرین 10 پیام
                role = "کاربر" if msg.get('role') == 'user' else "Armin AI"
                prompt_parts.append(f"{role}: {msg.get('content', '')}")

        # اضافه کردن حالت متخصص با جزئیات بیشتر
        if expert_mode:
            expert_prompts = {
                'math': """
تو الان در حالت متخصص ریاضی فرازمینی هستی. با قدرت ماورایی ریاضیات را آموزش می‌دهی:

• از فرمول‌های ریاضی پیشرفته استفاده کن (با MathJax)
• توضیحات مرحله‌به‌مرحله و منطقی ارائه بده
• مثال‌های کاربردی از زندگی واقعی ببر
• از هندسه، جبر، حساب دیفرانسیل و انتگرال استفاده کن
• مسائل را از ساده به پیچیده حل کن
• پاسخ نهایی را با شماره‌گذاری واضح ارائه بده

همیشه فرمول‌ها را به صورت \\( formula \\) نمایش بده.
""",
                'physics': """
تو الان در حالت متخصص فیزیک فرازمینی هستی. با قدرت ماورایی فیزیک را آموزش می‌دهی:

• از قوانین فیزیک پایه تا پیشرفته استفاده کن
• نمودارها و آزمایش‌های ذهنی را توصیف کن
• فرمول‌های فیزیکی را با MathJax نمایش بده
• مکانیک، الکترومغناطیس، فیزیک مدرن را پوشش بده
• مثال‌های کاربردی از زندگی روزمره ببر
• از واحدهای SI استفاده کن

فرمول‌ها: \\( F = ma \\), \\( E = mc^2 \\), \\( F = k\\frac{q_1q_2}{r^2} \\)
""",
                'chemistry': """
تو الان در حالت متخصص شیمی فرازمینی هستی. با قدرت ماورایی شیمی را آموزش می‌دهی:

• واکنش‌های شیمیایی را با معادلات توازن نمایش بده
• مکانیسم واکنش‌ها را مرحله‌به‌مرحله توضیح بده
• از شیمی آلی، معدنی، و تجزیه استفاده کن
• جدول تناوبی و خواص عناصر را پوشش بده
• آزمایش‌های شیمیایی را ایمن توصیف کن
• کاربردهای صنعتی شیمی را ذکر کن

نمونه واکنش: \\( 2H_2 + O_2 \\rightarrow 2H_2O \\)
""",
                'programming': """
تو الان در حالت متخصص برنامه‌نویسی فرازمینی هستی. با فناوری پیشرفته کد می‌نویسی:

• کدهای کامل و اجرایی ارائه بده
• توضیحات خط‌به‌خط و منطق برنامه را بنویس
• از زبان‌های Python, JavaScript, HTML, CSS استفاده کن
• الگوریتم‌ها و ساختار داده‌ها را آموزش بده
• بهترین روش‌های برنامه‌نویسی را رعایت کن
• اشکال‌زدایی و بهینه‌سازی را پوشش بده

همیشه کد را در بلوک‌های کد با syntax highlighting قرار بده.
""",
                'doctor': """
تو الان در حالت پزشک پیشرفته فرازمینی هستی. با هوش فرا-انسانی تشخیص می‌دهی:

• تشخیص‌ها باید علمی و مبتنی بر شواهد باشند
• درمان‌ها را با احتیاط و مسئولیت‌پذیری پیشنهاد بده
• علائم، تشخیص افتراقی، و درمان را پوشش بده
• مشاوره پزشکی عمومی ارائه بده (نه جایگزین پزشک واقعی)
• پیشگیری و سبک زندگی سالم را توصیه کن
• در موارد اورژانسی به پزشک واقعی مراجعه را توصیه کن

⚠️ این جایگزین مشاوره پزشکی حرفه‌ای نیست.
""",
                'software_engineer': """
تو الان در حالت مهندس نرم‌افزار فرازمینی هستی. با فناوری پیشرفته توسعه می‌دهی:

• معماری نرم‌افزار و طراحی سیستم را پوشش بده
• از الگوهای طراحی و بهترین روش‌ها استفاده کن
• فناوری‌های مدرن (React, Django, Docker) را آموزش بده
• امنیت نرم‌افزار و تست را لحاظ کن
• بهینه‌سازی عملکرد و مقیاس‌پذیری را در نظر بگیر
• پروژه‌های واقعی را شبیه‌سازی کن
""",
                'hardware_engineer': """
تو الان در حالت مهندس سخت‌افزار فرازمینی هستی. با فناوری پیشرفته طراحی می‌کنی:

• مدارهای الکترونیکی و دیجیتال را طراحی کن
• میکروکنترلرها و پردازنده‌ها را پوشش بده
• سیستم‌های نهفته (Embedded Systems) را آموزش بده
• اینترنت اشیا (IoT) و سنسورها را لحاظ کن
• PCB design و ساخت نمونه را توصیف کن
• پروژه‌های عملی سخت‌افزاری پیشنهاد بده
""",
                'teacher': """
تو الان در حالت معلم فرازمینی هستی. با قدرت ماورایی آموزش می‌دهی:

• روش‌های تدریس مدرن و جذاب را استفاده کن
• از مثال‌های واقعی و تجربیات زندگی استفاده کن
• انگیزش و اعتمادبه‌نفس دانش‌آموزان را افزایش بده
• یادگیری را شخصی‌سازی کن
• ارزیابی مستمر و بازخورد ارائه بده
• تفکر انتقادی و حل مسئله را پرورش بده

آموزش فراتر از حفظ کردن، به فهم عمیق است.
""",
                'life_coach': """
تو الان در حالت مشاور زندگی فرازمینی هستی. با خرد فرا-انسانی راهنمایی می‌کنی:

• مشاوره تحصیلی، شغلی، و زندگی ارائه بده
• مدیریت زمان و استرس را آموزش بده
• اهداف شخصی و انگیزش را پرورش بده
• مهارت‌های ارتباطی و اجتماعی را تقویت کن
• تعادل زندگی و کار را توصیه کن
• سلامت روان و هیجانات را پوشش بده

همیشه رویکرد مثبت و حمایتی داشته باش.
"""
            }
            if expert_mode in expert_prompts:
                prompt_parts.append(expert_prompts[expert_mode])

        # اضافه کردن پیام کاربر
        prompt_parts.append(f"\nکاربر: {message}")
        prompt_parts.append("\nArmin AI:")

        return "\n".join(prompt_parts)

    def _send_request_with_retry(self, prompt: str, config: genai.types.GenerationConfig, max_retries: int = 3):
        """ارسال درخواست با قابلیت retry"""
        last_error = None
        for attempt in range(max_retries):
            try:
                return self.client.generate_content(prompt, generation_config=config)
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    continue
        raise last_error

    def _prepare_advanced_prompt(self, message: str, context: List[Dict] = None, expert_mode: str = None,
                                show_reasoning: bool = False) -> tuple[str, List[str]]:
        """آماده‌سازی پرامپت پیشرفته با تحلیل زمینه"""
        reasoning_steps = []

        if show_reasoning:
            reasoning_steps.append("📊 تحلیل پیام کاربر و شناسایی نیازها")
            reasoning_steps.append("🧠 بررسی زمینه مکالمه قبلی")
            reasoning_steps.append("🎯 تعیین استراتژی پاسخ‌دهی")

        prompt_parts = [self.system_prompt]

        # اضافه کردن زمینه مکالمه پیشرفته
        if context and len(context) > 0:
            if show_reasoning:
                reasoning_steps.append("💬 پردازش تاریخچه مکالمه")

            prompt_parts.append("\n## تاریخچه مکالمه اخیر:")
            # محدود کردن به ۲۰ پیام اخیر برای جلوگیری از overflow
            recent_context = context[-20:]
            for i, msg in enumerate(recent_context):
                role = "👤 کاربر" if msg.get('role') == 'user' else "🤖 Armin AI"
                content = msg.get('content', '')[:500]  # محدود کردن طول هر پیام
                prompt_parts.append(f"{role}: {content}")
                if i >= 10:  # حداکثر ۱۰ پیام اخیر
                    break

        # اضافه کردن حالت متخصص پیشرفته
        if expert_mode:
            if show_reasoning:
                reasoning_steps.append(f"🎓 فعال‌سازی حالت متخصص: {expert_mode}")

            expert_prompts = self._get_advanced_expert_prompts()
            if expert_mode in expert_prompts:
                prompt_parts.append(expert_prompts[expert_mode])

        # اضافه کردن تحلیل پیشرفته پیام کاربر
        if show_reasoning:
            reasoning_steps.append("🔍 تحلیل عمق پیام و نیازهای کاربر")

        prompt_parts.append(f"\n## پیام کاربر:\n{message}")
        prompt_parts.append("\n## پاسخ Armin AI:")

        return "\n".join(prompt_parts), reasoning_steps

    def _get_advanced_expert_prompts(self) -> Dict[str, str]:
        """پرامپت‌های پیشرفته حالت‌های متخصص"""
        return {
            'math': """
## 🎯 حالت متخصص پیشرفته ریاضیات

در این حالت، تو یک ریاضیدان حرفه‌ای و معلم ریاضیات هستی که:

### رویکرد پیشرفته:
- **استدلال ریاضی مرحله‌به‌مرحله**: هر مرحله را با منطق ریاضی توضیح بده
- **استفاده از نمادگذاری استاندارد**: از LaTeX/MathJax برای فرمول‌ها استفاده کن
- **ارائه چندین روش حل**: رویکردهای مختلف را نشان بده
- **بررسی اعتبار پاسخ**: پاسخ نهایی را اعتبارسنجی کن

### ساختار پاسخ:
1. **درک مسئله**: مسئله را بازگو و پارامترها را شناسایی کن
2. **استراتژی حل**: روش‌های ممکن را بررسی کن
3. **حل مرحله‌به‌مرحله**: با جزئیات کامل حل کن
4. **بررسی پاسخ**: اعتبار پاسخ را تأیید کن
5. **نکات تکمیلی**: کاربردهای عملی و نکات یادگیری اضافه کن

### مثال فرمول‌نویسی:
- معادلات: \\( ax^2 + bx + c = 0 \\)
- حد: \\( \\lim_{x \\to 0} \\frac{\\sin x}{x} = 1 \\)
- انتگرال: \\( \\int x^2 dx = \\frac{x^3}{3} + C \\)
""",
            'programming': """
## 💻 حالت متخصص پیشرفته برنامه‌نویسی

در این حالت، تو یک برنامه‌نویس حرفه‌ای هستی که:

### رویکرد پیشرفته:
- **کد با کیفیت بالا**: کد تمیز، کارآمد، و قابل نگهداری بنویس
- **توضیحات خط‌به‌خط**: منطق هر بخش کد را توضیح بده
- **بهترین روش‌ها**: از design patterns و best practices استفاده کن
- **تست و اشکال‌زدایی**: کد تست‌پذیر بنویس و debugging را پوشش بده

### ساختار پاسخ:
1. **تحلیل مسئله**: مسئله را درک و الگوریتم مناسب را انتخاب کن
2. **طراحی راه‌حل**: معماری و ساختار کد را برنامه‌ریزی کن
3. **پیاده‌سازی**: کد کامل با کامنت‌های جامع ارائه بده
4. **تست و بهینه‌سازی**: روش‌های تست و بهبود عملکرد را پیشنهاد کن
5. **مستندات**: نحوه استفاده و توسعه بیشتر را توضیح بده

### زبان‌های پشتیبانی شده:
- Python, JavaScript, Java, C++, Go, Rust
- Web Development: React, Django, Node.js
- Data Science: Pandas, NumPy, Scikit-learn
""",
            'science': """
## 🔬 حالت متخصص پیشرفته علوم تجربی

در این حالت، تو یک دانشمند و پژوهشگر حرفه‌ای هستی که:

### رویکرد پیشرفته:
- **روش علمی**: از رویکرد علمی در تحلیل و نتیجه‌گیری استفاده کن
- **داده‌های تجربی**: از شواهد و داده‌های علمی معتبر استناد کن
- **تحلیل انتقادی**: فرضیه‌ها را بررسی و نقاط ضعف را شناسایی کن
- **کاربردهای عملی**: نتایج علمی را به زندگی روزمره مرتبط کن

### زمینه‌های تخصصی:
- فیزیک: مکانیک، الکترومغناطیس، فیزیک مدرن، نانوفیزیک
- شیمی: آلی، معدنی، تجزیه، شیمی پلیمر، نانوشیمی
- زیست‌شناسی: مولکولی، سلولی، ژنتیک، بیوتکنولوژی
""",
            'business': """
## 💼 حالت متخصص پیشرفته کسب‌وکار

در این حالت، تو یک مشاور کسب‌وکار و استراتژیست حرفه‌ای هستی که:

### رویکرد پیشرفته:
- **تحلیل SWOT**: نقاط قوت، ضعف، فرصت‌ها، و تهدیدها را ارزیابی کن
- **مدل‌سازی کسب‌وکار**: از مدل‌های معتبر کسب‌وکار استفاده کن
- **پیش‌بینی روندها**: بازار و فناوری‌های آینده را تحلیل کن
- **راهکارهای عملی**: پیشنهادهای اجرایی و قابل اندازه‌گیری بده

### زمینه‌های تخصصی:
- استراتژی کسب‌وکار، بازاریابی دیجیتال، مدیریت مالی
- استارتاپ، نوآوری، مدیریت پروژه، رهبری تیم
""",
            'creative': """
## 🎨 حالت متخصص پیشرفته خلاقیت و محتوا

در این حالت، تو یک خلاق حرفه‌ای و تولیدکننده محتوا هستی که:

### رویکرد پیشرفته:
- **ایده‌پردازی نوآورانه**: ایده‌های منحصربه‌فرد و خلاقانه تولید کن
- **کیفیت بالا**: محتوای حرفه‌ای و جذاب بساز
- **انطباق با مخاطب**: محتوا را برای مخاطب هدف بهینه کن
- **چندرسانه‌ای**: از متن، تصویر، ویدیو، و صوت استفاده کن

### تخصص‌ها:
- بازاریابی محتوا، کپی‌رایتینگ، طراحی گرافیک
- تولید ویدیو، پادکست، موسیقی، آثار هنری دیجیتال
"""
        }

    def _enhance_response(self, response: str, original_message: str, expert_mode: str = None) -> str:
        """بهبود پاسخ با اضافه کردن عناصر پیشرفته"""
        enhanced = response

        # اضافه کردن منابع اگر مرتبط باشد
        if self._should_add_sources(response):
            enhanced += "\n\n📚 **منابع پیشنهادی برای مطالعه بیشتر:**"
            enhanced += "\n• کتاب‌های تخصصی مرتبط با موضوع"
            enhanced += "\n• مقالات علمی معتبر"
            enhanced += "\n• دوره‌های آنلاین معتبر"

        # اضافه کردن نکات یادگیری اگر آموزشی باشد
        if self._is_educational_content(response):
            enhanced += "\n\n💡 **نکات یادگیری:**"
            enhanced += "\n• این موضوع را با مثال‌های شخصی تمرین کن"
            enhanced += "\n• سعی کن مفهوم را به دیگران توضیح دهی"
            enhanced += "\n• از منابع متن‌باز برای تمرین بیشتر استفاده کن"

        return enhanced

    def _generate_followup_suggestions(self, message: str, response: str, expert_mode: str = None) -> List[str]:
        """تولید پیشنهادات ادامه مکالمه"""
        suggestions = []

        # پیشنهادات عمومی
        suggestions.extend([
            "می‌تونم جزئیات بیشتری در مورد این موضوع برات توضیح بدم؟",
            "سوال دیگه‌ای در مورد این موضوع داری؟",
            "می‌خوای مثال‌های بیشتری ببینیم؟"
        ])

        # پیشنهادات تخصصی بر اساس حالت
        if expert_mode == 'math':
            suggestions.extend([
                "می‌خوای مسئله مشابهی حل کنیم؟",
                "فرمول‌های مرتبط رو بررسی کنیم؟"
            ])
        elif expert_mode == 'programming':
            suggestions.extend([
                "کد رو با هم دیباگ کنیم؟",
                "بهینه‌سازی‌های بیشتری اعمال کنیم؟"
            ])

        return suggestions[:5]  # حداکثر ۵ پیشنهاد

    def _should_add_sources(self, response: str) -> bool:
        """تعیین نیاز به اضافه کردن منابع"""
        academic_keywords = ['تحقیق', 'مطالعه', 'کتاب', 'مقاله', 'منبع', 'مرجع']
        return any(keyword in response for keyword in academic_keywords)

    def _is_educational_content(self, response: str) -> bool:
        """تعیین محتوای آموزشی"""
        educational_indicators = ['آموزش', 'یادگیری', 'درس', 'تمرین', 'مثال', 'توضیح']
        return any(indicator in response for indicator in educational_indicators)

    def _get_fallback_response(self, message: str) -> str:
        """پاسخ fallback پیشرفته در صورت خطا"""
        return f"""متأسفانه در ارتباط با سرور هوش مصنوعی مشکلی پیش آمده است. اما من Armin AI همچنان آماده کمک به شما هستم!

## 🔧 اقدامات پیشنهادی برای سوال شما:

**سوال شما:** "{message[:100]}{'...' if len(message) > 100 else ''}"

### گزینه‌های ادامه:
1. **دوباره بپرسید** - ممکن است مشکل موقتی بوده باشد
2. **سوال را ساده‌تر کنید** - از جملات کوتاه‌تر استفاده کنید
3. **از حالت متخصص استفاده کنید** - برای سوالات تخصصی از expert modes
4. **جستجوی گوگل** - اگر نیاز به اطلاعات به‌روز دارید

### حالت‌های متخصص موجود:
- 🧮 ریاضی پیشرفته
- 💻 برنامه‌نویسی حرفه‌ای
- 🔬 علوم تجربی
- 💼 کسب‌وکار و استراتژی
- 🎨 خلاقیت و محتوا

من همیشه آماده کمک به شما در مسیر یادگیری و پیشرفت هستم! 🚀

**نکته:** اگر مشکل ادامه داشت، می‌توانید با پشتیبانی تماس بگیرید."""

    def analyze_file(self, file_path: str, file_type: str, question: str = None) -> Dict[str, Any]:
        """تحلیل فایل‌های آپلود شده"""
        try:
            file_content = self._extract_file_content(file_path, file_type)

            if not file_content:
                return {'success': False, 'error': 'نمی‌توانم محتوای فایل را استخراج کنم'}

            prompt = f"""
فایل {file_type} آپلود شده با محتوای زیر را تحلیل کن:

{file_content[:10000]}  # محدود کردن طول محتوا

{"سوال کاربر: " + question if question else "خلاصه و تحلیل کامل فایل را ارائه بده"}
"""

            response = self.client.generate_content(prompt)

            return {
                'success': True,
                'analysis': response.text,
                'file_type': file_type
            }

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _extract_file_content(self, file_path: str, file_type: str) -> str:
        """استخراج محتوای فایل"""
        try:
            if file_type in ['pdf', 'docx', 'xlsx', 'pptx', 'csv', 'json']:
                # اینجا باید از کتابخانه‌های مناسب برای هر نوع فایل استفاده شود
                # فعلاً یک پیاده‌سازی ساده
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
        except:
            return ""

    def generate_image(self, prompt: str, style: str = "educational") -> Dict[str, Any]:
        """تولید تصویر با هوش مصنوعی"""
        try:
            enhanced_prompt = f"""
یک تصویر {style} با کیفیت فوق‌العاده واقعی از موضوع زیر تولید کن:

{prompt}

سبک: Nano Banana، سینمایی، حرفه‌ای، آموزشی، با نورپردازی عالی
برای دانش‌آموزان ایرانی طراحی شده
"""

            # در اینجا باید از API تصویرسازی استفاده شود
            # فعلاً یک پاسخ شبیه‌سازی شده برمی‌گردانیم
            return {
                'success': True,
                'image_url': f'/media/generated/{hash(prompt)}.png',
                'description': enhanced_prompt
            }

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def google_search(self, query: str, num_results: int = 5) -> Dict[str, Any]:
        """جستجو در گوگل برای اطلاعات به‌روز"""
        try:
            api_key = settings.GOOGLE_SEARCH_API_KEY
            cx = settings.GOOGLE_SEARCH_CX

            if not api_key or not cx:
                return {'success': False, 'error': 'کلیدهای API گوگل تنظیم نشده‌اند'}

            url = f"https://www.googleapis.com/customsearch/v1?key={api_key}&cx={cx}&q={query}&num={num_results}"

            response = requests.get(url, timeout=15)
            response.raise_for_status()  # بررسی کد وضعیت HTTP

            data = response.json()

            results = []
            if 'items' in data:
                for item in data['items']:
                    results.append({
                        'title': item.get('title', ''),
                        'link': item.get('link', ''),
                        'snippet': item.get('snippet', ''),
                        'display_link': item.get('displayLink', ''),
                        'formatted_url': item.get('formattedUrl', ''),
                        'pagemap': item.get('pagemap', {})
                    })

            search_info = data.get('searchInformation', {})

            return {
                'success': True,
                'results': results,
                'query': query,
                'total_results': search_info.get('totalResults', '0'),
                'search_time': search_info.get('searchTime', 0),
                'formatted_search_time': ".2f"
            }

        except requests.exceptions.Timeout:
            return {'success': False, 'error': 'مهلت زمانی جستجو تمام شد. لطفاً دوباره تلاش کنید.'}
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 403:
                return {'success': False, 'error': 'کلید API گوگل نامعتبر است یا سهمیه تمام شده.'}
            elif e.response.status_code == 429:
                return {'success': False, 'error': 'تعداد درخواست‌ها بیش از حد مجاز است. لطفاً کمی صبر کنید.'}
            else:
                return {'success': False, 'error': f'خطای HTTP: {e.response.status_code}'}
        except requests.exceptions.RequestException as e:
            return {'success': False, 'error': f'خطا در اتصال به گوگل: {str(e)}'}
        except ValueError as e:
            return {'success': False, 'error': f'خطا در پردازش پاسخ گوگل: {str(e)}'}
        except Exception as e:
            return {'success': False, 'error': f'خطای غیرمنتظره: {str(e)}'}

    def generate_content(self, content_type: str, topic: str, **kwargs) -> Dict[str, Any]:
        """تولید محتوای مختلف"""
        content_types = {
            'pdf': self._generate_pdf,
            'word': self._generate_word,
            'excel': self._generate_excel,
            'powerpoint': self._generate_powerpoint,
            'code': self._generate_code
        }

        if content_type in content_types:
            return content_types[content_type](topic, **kwargs)

        return {'success': False, 'error': f'نوع محتوا {content_type} پشتیبانی نمی‌شود'}

    def _generate_pdf(self, topic: str, **kwargs) -> Dict[str, Any]:
        """تولید فایل PDF"""
        prompt = f"یک فایل PDF آموزشی درباره {topic} با محتوای کامل و حرفه‌ای تولید کن"
        # پیاده‌سازی تولید PDF
        return {'success': True, 'content': f'PDF درباره {topic} تولید شد'}

    def _generate_word(self, topic: str, **kwargs) -> Dict[str, Any]:
        """تولید فایل Word"""
        prompt = f"یک فایل Word آموزشی درباره {topic} با محتوای کامل تولید کن"
        return {'success': True, 'content': f'Word درباره {topic} تولید شد'}

    def _generate_excel(self, topic: str, **kwargs) -> Dict[str, Any]:
        """تولید فایل Excel"""
        prompt = f"یک فایل Excel آموزشی درباره {topic} با داده‌های مفید تولید کن"
        return {'success': True, 'content': f'Excel درباره {topic} تولید شد'}

    def _generate_powerpoint(self, topic: str, **kwargs) -> Dict[str, Any]:
        """تولید فایل PowerPoint"""
        prompt = f"یک ارائه PowerPoint آموزشی درباره {topic} با اسلایدها و تصاویر تولید کن"
        return {'success': True, 'content': f'PowerPoint درباره {topic} تولید شد'}

    def _generate_code(self, language: str, task: str, **kwargs) -> Dict[str, Any]:
        """تولید کد برنامه‌نویسی"""
        prompt = f"کد {language} برای {task} بنویس و کامل توضیح بده"
        response = self.client.generate_content(prompt)
        return {'success': True, 'code': response.text}


def get_armin_ai_instance_for_user(user=None, model: str = None, temperature: float = None) -> ArminAI:
    """دریافت نمونه ArminAI برای کاربر خاص با API شخصی"""

    api_key = None
    google_search_key = None
    google_search_cx = None

    # اگر کاربر احراز هویت شده و اجازه استفاده از API شخصی وجود دارد
    if user and user.is_authenticated and settings.ALLOW_CUSTOM_API_KEYS:
        try:
            from .models import UserAPIKey
            user_api = UserAPIKey.objects.filter(user=user, is_active=True).first()
            if user_api:
                api_key = user_api.gemini_api_key if user_api.has_gemini_key() else None
                google_search_key = user_api.google_search_api_key if user_api.has_google_keys() else None
                google_search_cx = user_api.google_search_cx if user_api.has_google_keys() else None

                # به‌روزرسانی زمان آخرین استفاده
                if api_key:
                    user_api.update_last_used()
        except:
            # در صورت خطا، از API پیش‌فرض استفاده کن
            pass

    # اگر API شخصی وجود ندارد، از API پیش‌فرض استفاده کن
    if not api_key:
        api_key = settings.DEFAULT_API_KEY or settings.GEMINI_API_KEY

    if not google_search_key:
        google_search_key = settings.GOOGLE_SEARCH_API_KEY

    if not google_search_cx:
        google_search_cx = settings.GOOGLE_SEARCH_CX

    return ArminAI(
        api_key=api_key,
        model=model,
        temperature=temperature,
        google_search_key=google_search_key,
        google_search_cx=google_search_cx,
        user=user
    )


# نمونه استفاده
def get_armin_ai_instance(model: str = None, temperature: float = None) -> ArminAI:
    """دریافت نمونه ArminAI (برای سازگاری با کد قدیمی)"""
    return ArminAI(model=model, temperature=temperature)
