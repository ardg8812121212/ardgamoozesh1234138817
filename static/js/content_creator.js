/**
 * Armin AI Content Creator JavaScript
 * Content generation and management functionality
 */

class ContentCreator {
    constructor() {
        this.currentContentType = null;
        this.isGenerating = false;
        this.init();
    }

    init() {
        this.setupContentTypeSelection();
        this.setupTemplateSelection();
        this.setupGenerationForm();
        this.setupQuickActions();
    }

    setupContentTypeSelection() {
        // انتخاب نوع محتوا در صفحه اصلی
        document.querySelectorAll('.content-type-card').forEach(card => {
            card.addEventListener('click', () => {
                const contentType = card.dataset.contentType;
                if (contentType) {
                    window.location.href = `/content-creator/create/${contentType}/`;
                }
            });
        });
    }

    setupTemplateSelection() {
        // انتخاب الگو
        document.querySelectorAll('.template-card').forEach(card => {
            card.addEventListener('click', () => {
                const templateId = card.dataset.templateId;

                // برجسته کردن الگو انتخاب شده
                document.querySelectorAll('.template-card').forEach(c => {
                    c.classList.remove('selected');
                });
                card.classList.add('selected');

                // بارگذاری اطلاعات الگو
                this.loadTemplateData(templateId);
            });
        });
    }

    setupGenerationForm() {
        const generateBtn = document.getElementById('generateBtn');
        const generateForm = document.getElementById('generateForm');

        if (generateBtn && generateForm) {
            generateBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.generateContent();
            });
        }
    }

    setupQuickActions() {
        // دکمه‌های سریع در صفحه اصلی
        document.querySelectorAll('.quick-generate').forEach(btn => {
            btn.addEventListener('click', () => {
                const contentType = btn.dataset.contentType;
                const template = btn.dataset.template;

                this.quickGenerate(contentType, template);
            });
        });
    }

    async generateContent() {
        if (this.isGenerating) return;

        const form = document.getElementById('generateForm');
        if (!form) return;

        const formData = new FormData(form);
        const data = {
            content_type: formData.get('content_type') || this.currentContentType,
            title: formData.get('title'),
            prompt: formData.get('prompt'),
            template_id: formData.get('template_id'),
            style_id: formData.get('style_id'),
            category: formData.get('category')
        };

        // اعتبارسنجی
        if (!data.title || !data.prompt) {
            this.showError('عنوان و توضیحات محتوا الزامی هستند');
            return;
        }

        this.isGenerating = true;
        this.showGenerationModal();
        this.updateGenerationProgress('در حال آماده‌سازی...');

        try {
            const response = await fetch('/content-creator/generate/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCSRFToken()
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (result.success) {
                this.showGenerationSuccess(result);
            } else {
                this.showGenerationError(result.error);
            }

        } catch (error) {
            this.showGenerationError('خطا در اتصال به سرور');
            console.error('Content generation error:', error);
        } finally {
            this.isGenerating = false;
        }
    }

    async quickGenerate(contentType, template) {
        const data = {
            content_type: contentType,
            title: `محتوای ${contentType.toUpperCase()} سریع`,
            prompt: `یک محتوای ${contentType.toUpperCase()} مفید و آموزشی در مورد ${template} تولید کن`,
            category: 'educational'
        };

        this.currentContentType = contentType;
        await this.generateContentWithData(data);
    }

    async generateContentWithData(data) {
        this.isGenerating = true;
        this.showGenerationModal();
        this.updateGenerationProgress('در حال تولید محتوا...');

        try {
            const response = await fetch('/content-creator/generate/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCSRFToken()
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (result.success) {
                this.showGenerationSuccess(result);
            } else {
                this.showGenerationError(result.error);
            }

        } catch (error) {
            this.showGenerationError('خطا در تولید محتوا');
            console.error('Quick generation error:', error);
        } finally {
            this.isGenerating = false;
        }
    }

    showGenerationModal() {
        const modal = new bootstrap.Modal(document.getElementById('generateModal'));
        modal.show();
    }

    updateGenerationProgress(message) {
        const progressDiv = document.getElementById('generateProgress');
        const progressBar = progressDiv.querySelector('.progress-bar');
        const messageEl = progressDiv.querySelector('p');

        progressDiv.style.display = 'block';
        messageEl.textContent = message;

        // انیمیشن پیشرفت
        let width = 0;
        const interval = setInterval(() => {
            if (width >= 90) {
                clearInterval(interval);
            } else {
                width += 10;
                progressBar.style.width = width + '%';
            }
        }, 200);
    }

    showGenerationSuccess(result) {
        document.getElementById('generateProgress').style.display = 'none';
        document.getElementById('generateResult').style.display = 'block';

        const resultMessage = document.getElementById('resultMessage');
        const downloadLink = document.getElementById('downloadLink');

        resultMessage.textContent = `محتوای شما با موفقیت تولید شد. زمان پردازش: ${result.processing_time} ثانیه`;

        if (result.file_url) {
            downloadLink.href = result.file_url;
            downloadLink.style.display = 'inline-block';
        } else {
            downloadLink.style.display = 'none';
        }

        // نمایش اعلان موفقیت
        if (window.arminAI && window.arminAI.showNotification) {
            window.arminAI.showNotification('محتوا با موفقیت تولید شد', 'success');
        }

        // رفرش صفحه بعد از 3 ثانیه
        setTimeout(() => {
            window.location.reload();
        }, 3000);
    }

    showGenerationError(error) {
        document.getElementById('generateProgress').style.display = 'none';

        const resultDiv = document.getElementById('generateResult');
        resultDiv.style.display = 'block';
        resultDiv.innerHTML = `
            <div class="alert alert-danger">
                <h6>خطا در تولید محتوا</h6>
                <p>${error}</p>
            </div>
        `;

        // نمایش اعلان خطا
        if (window.arminAI && window.arminAI.showNotification) {
            window.arminAI.showNotification(error, 'error');
        }
    }

    loadTemplateData(templateId) {
        // بارگذاری داده‌های الگو از طریق AJAX
        fetch(`/api/template/${templateId}/`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    this.populateFormFromTemplate(data.template);
                }
            })
            .catch(error => {
                console.error('Error loading template:', error);
            });
    }

    populateFormFromTemplate(template) {
        // پر کردن فرم با داده‌های الگو
        const titleInput = document.getElementById('title');
        const promptInput = document.getElementById('prompt');
        const categorySelect = document.getElementById('category');

        if (titleInput && template.title) {
            titleInput.value = template.title;
        }

        if (promptInput && template.description) {
            promptInput.value = template.description;
        }

        if (categorySelect && template.category) {
            categorySelect.value = template.category;
        }

        // نمایش اعلان
        if (window.arminAI && window.arminAI.showNotification) {
            window.arminAI.showNotification(`الگو "${template.name}" بارگذاری شد`, 'info');
        }
    }

    showError(message) {
        if (window.arminAI && window.arminAI.showNotification) {
            window.arminAI.showNotification(message, 'error');
        } else {
            alert(message);
        }
    }

    getCSRFToken() {
        const token = document.querySelector('[name=csrfmiddlewaretoken]');
        return token ? token.value : '';
    }

    // قابلیت پیش‌نمایش محتوا
    previewContent(contentType, data) {
        const previewModal = document.getElementById('previewModal');
        if (!previewModal) return;

        // ایجاد پیش‌نمایش بر اساس نوع محتوا
        let previewContent = '';

        if (contentType === 'pdf') {
            previewContent = this.generatePDFPreview(data);
        } else if (contentType === 'word') {
            previewContent = this.generateWordPreview(data);
        } else if (contentType === 'excel') {
            previewContent = this.generateExcelPreview(data);
        } else if (contentType === 'powerpoint') {
            previewContent = this.generatePowerPointPreview(data);
        } else if (contentType === 'code') {
            previewContent = this.generateCodePreview(data);
        }

        previewModal.querySelector('.modal-body').innerHTML = previewContent;
        const modal = new bootstrap.Modal(previewModal);
        modal.show();
    }

    generatePDFPreview(data) {
        return `
            <div class="pdf-preview">
                <div class="pdf-header bg-primary text-white p-3">
                    <h5 class="mb-0">${data.title || 'پیش‌نمایش PDF'}</h5>
                </div>
                <div class="pdf-content p-4">
                    <div class="row">
                        <div class="col-12">
                            <h6>محتوای PDF</h6>
                            <div class="border p-3 bg-light">
                                ${data.content || 'محتوای PDF اینجا نمایش داده می‌شود...'}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    generateWordPreview(data) {
        return `
            <div class="word-preview">
                <div class="word-toolbar bg-light p-2 border-bottom">
                    <small class="text-muted">Microsoft Word - پیش‌نمایش</small>
                </div>
                <div class="word-content p-4">
                    <h1>${data.title || 'عنوان سند'}</h1>
                    <p>${data.content || 'محتوای سند Word اینجا نمایش داده می‌شود...'}</p>
                </div>
            </div>
        `;
    }

    generateExcelPreview(data) {
        return `
            <div class="excel-preview">
                <div class="excel-toolbar bg-green text-white p-2">
                    <small>Microsoft Excel - پیش‌نمایش</small>
                </div>
                <div class="excel-content p-3">
                    <table class="table table-bordered">
                        <thead class="table-dark">
                            <tr>
                                <th>ستون ۱</th>
                                <th>ستون ۲</th>
                                <th>ستون ۳</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>داده ۱</td>
                                <td>داده ۲</td>
                                <td>داده ۳</td>
                            </tr>
                            <tr>
                                <td>داده ۴</td>
                                <td>داده ۵</td>
                                <td>داده ۶</td>
                            </tr>
                        </tbody>
                    </table>
                    <small class="text-muted mt-2 d-block">
                        ${data.content || 'داده‌های Excel اینجا نمایش داده می‌شوند...'}
                    </small>
                </div>
            </div>
        `;
    }

    generatePowerPointPreview(data) {
        return `
            <div class="powerpoint-preview">
                <div class="slide-container">
                    <div class="slide bg-gradient-primary text-white text-center p-5">
                        <h2 class="display-4">${data.title || 'عنوان اسلاید'}</h2>
                        <p class="lead">${data.content || 'محتوای اسلاید PowerPoint اینجا نمایش داده می‌شود...'}</p>
                    </div>
                    <div class="slide-nav text-center mt-3">
                        <small class="text-muted">اسلاید ۱ از ۳</small>
                    </div>
                </div>
            </div>
        `;
    }

    generateCodePreview(data) {
        return `
            <div class="code-preview">
                <div class="code-header bg-dark text-light p-2 d-flex justify-content-between">
                    <span>کد برنامه‌نویسی</span>
                    <span class="badge bg-secondary">Python</span>
                </div>
                <div class="code-content p-3">
                    <pre><code class="language-python">${data.content || '# کد Python اینجا نمایش داده می‌شود\nprint("Hello, World!")'}</code></pre>
                </div>
            </div>
        `;
    }

    // قابلیت اشتراک‌گذاری محتوا
    shareContent(contentId) {
        const shareUrl = `${window.location.origin}/content-creator/download/${contentId}/`;

        if (navigator.share) {
            navigator.share({
                title: 'محتوای تولید شده با Armin AI',
                text: 'این محتوا با هوش مصنوعی Armin AI تولید شده است',
                url: shareUrl
            });
        } else {
            // کپی کردن لینک به کلیپ‌بورد
            navigator.clipboard.writeText(shareUrl).then(() => {
                this.showSuccess('لینک دانلود در کلیپ‌بورد کپی شد');
            });
        }
    }

    showSuccess(message) {
        if (window.arminAI && window.arminAI.showNotification) {
            window.arminAI.showNotification(message, 'success');
        }
    }
}

// قابلیت syntax highlighting برای کد
document.addEventListener('DOMContentLoaded', () => {
    if (typeof Prism !== 'undefined') {
        Prism.highlightAll();
    }
});

// قابلیت درگ و دراپ برای آپلود فایل‌های الگو
document.addEventListener('DOMContentLoaded', () => {
    const dropZones = document.querySelectorAll('.template-drop-zone');

    dropZones.forEach(zone => {
        zone.addEventListener('dragover', (e) => {
            e.preventDefault();
            zone.classList.add('drag-over');
        });

        zone.addEventListener('dragleave', () => {
            zone.classList.remove('drag-over');
        });

        zone.addEventListener('drop', (e) => {
            e.preventDefault();
            zone.classList.remove('drag-over');

            const files = e.dataTransfer.files;
            if (files.length > 0) {
                // پردازش فایل‌های دراپ شده
                console.log('Files dropped:', files);
            }
        });
    });
});

// راه‌اندازی Content Creator
document.addEventListener('DOMContentLoaded', () => {
    window.contentCreator = new ContentCreator();
});

// میانبرهای صفحه کلید برای تولید سریع محتوا
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + Shift + P: تولید PDF سریع
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'P') {
        e.preventDefault();
        const pdfBtn = document.querySelector('[data-content-type="pdf"]');
        if (pdfBtn) pdfBtn.click();
    }

    // Ctrl/Cmd + Shift + W: تولید Word سریع
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'W') {
        e.preventDefault();
        const wordBtn = document.querySelector('[data-content-type="word"]');
        if (wordBtn) wordBtn.click();
    }

    // Ctrl/Cmd + Shift + E: تولید Excel سریع
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'E') {
        e.preventDefault();
        const excelBtn = document.querySelector('[data-content-type="excel"]');
        if (excelBtn) excelBtn.click();
    }

    // Ctrl/Cmd + Shift + S: تولید PowerPoint سریع
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'S') {
        e.preventDefault();
        const pptBtn = document.querySelector('[data-content-type="powerpoint"]');
        if (pptBtn) pptBtn.click();
    }
});
