/**
 * Armin AI Image Generator JavaScript
 * Nano Banana style image generation with educational focus
 */

class ImageGenerator {
    constructor() {
        this.currentImage = null;
        this.isGenerating = false;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupTemplateSelection();
        this.setupFormValidation();
    }

    setupEventListeners() {
        const form = document.getElementById('imageGeneratorForm');
        const generateBtn = document.getElementById('generateBtn');

        // Submit form
        form?.addEventListener('submit', (e) => {
            e.preventDefault();
            this.generateImage();
        });

        // Real-time preview
        document.getElementById('imagePrompt')?.addEventListener('input', (e) => {
            this.updatePromptPreview(e.target.value);
        });

        // Style change
        document.getElementById('imageStyle')?.addEventListener('change', (e) => {
            this.updateStylePreview(e.target.value);
        });

        // Quality change
        document.getElementById('imageQuality')?.addEventListener('change', (e) => {
            this.updateQualityPreview(e.target.value);
        });
    }

    setupTemplateSelection() {
        document.querySelectorAll('.use-template-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const template = btn.dataset.template;
                const promptInput = document.getElementById('imagePrompt');
                if (promptInput && template) {
                    promptInput.value = template;
                    promptInput.focus();
                    this.updatePromptPreview(template);

                    // Scroll to form
                    document.querySelector('.card').scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });

                    // Increment template usage (you might want to call an API here)
                    this.showNotification('الگو اعمال شد', 'success');
                }
            });
        });
    }

    setupFormValidation() {
        const promptInput = document.getElementById('imagePrompt');

        promptInput?.addEventListener('blur', () => {
            this.validatePrompt(promptInput.value);
        });
    }

    async generateImage() {
        if (this.isGenerating) return;

        const form = document.getElementById('imageGeneratorForm');
        const formData = new FormData(form);
        const prompt = formData.get('prompt')?.trim();

        if (!prompt) {
            this.showError('لطفاً پرامپت تصویر را وارد کنید');
            return;
        }

        if (prompt.length < 10) {
            this.showError('پرامپت باید حداقل ۱۰ کاراکتر باشد');
            return;
        }

        this.isGenerating = true;
        this.showGeneratingModal();

        try {
            const response = await fetch('/image-generator/api/generate/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCSRFToken()
                },
                body: JSON.stringify({
                    prompt: prompt,
                    style: formData.get('style') || 'nano_banana',
                    quality: formData.get('quality') || 'ultra',
                    educational: formData.get('educational') === 'on'
                })
            });

            const result = await response.json();

            this.hideGeneratingModal();

            if (result.success) {
                this.showGeneratedImage(result);
                this.showNotification('تصویر با موفقیت تولید شد!', 'success');
            } else {
                this.showError(result.error || 'خطا در تولید تصویر');
            }

        } catch (error) {
            this.hideGeneratingModal();
            this.showError('خطا در اتصال به سرور');
            console.error('Image generation error:', error);
        } finally {
            this.isGenerating = false;
        }
    }

    showGeneratingModal() {
        const modal = new bootstrap.Modal(document.getElementById('generatingModal'));
        modal.show();
    }

    hideGeneratingModal() {
        const modal = bootstrap.Modal.getInstance(document.getElementById('generatingModal'));
        if (modal) {
            modal.hide();
        }
    }

    showGeneratedImage(result) {
        const container = document.getElementById('generatedImageContainer');
        const downloadBtn = document.getElementById('downloadImage');
        const shareBtn = document.getElementById('shareImage');

        // Set current image for download/share
        this.currentImage = {
            url: result.image_url,
            prompt: result.enhanced_prompt || 'تصویر تولید شده',
            id: result.image_id
        };

        // Display image
        container.innerHTML = `
            <div class="generated-image mb-4">
                <img src="${result.image_url}"
                     alt="تصویر تولید شده"
                     class="img-fluid rounded shadow"
                     style="max-width: 100%; height: auto;">
            </div>
            <div class="image-info">
                <h6>پرامپت بهبود یافته:</h6>
                <p class="text-muted small">${result.enhanced_prompt}</p>
                <p class="text-muted small">زمان پردازش: ${result.processing_time} ثانیه</p>
            </div>
        `;

        // Setup download button
        downloadBtn.onclick = () => this.downloadImage();

        // Setup share button
        shareBtn.onclick = () => this.shareImage();

        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('imageResultModal'));
        modal.show();
    }

    downloadImage() {
        if (!this.currentImage) return;

        const link = document.createElement('a');
        link.href = this.currentImage.url;
        link.download = `armin-ai-image-${Date.now()}.png`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        this.showNotification('تصویر دانلود شد', 'success');
    }

    shareImage() {
        if (!this.currentImage) return;

        const shareData = {
            title: 'تصویر تولید شده با Armin AI',
            text: this.currentImage.prompt,
            url: window.location.href
        };

        if (navigator.share && navigator.canShare(shareData)) {
            navigator.share(shareData);
        } else {
            // Fallback: copy URL to clipboard
            navigator.clipboard.writeText(window.location.href).then(() => {
                this.showNotification('لینک صفحه در کلیپ‌بورد کپی شد', 'success');
            });
        }
    }

    updatePromptPreview(prompt) {
        // You can add real-time preview functionality here
        const charCount = prompt.length;
        const maxChars = 1000;

        if (charCount > maxChars * 0.8) {
            this.showNotification(`کاراکترهای باقی‌مانده: ${maxChars - charCount}`, 'warning');
        }
    }

    updateStylePreview(style) {
        const descriptions = {
            'educational': 'تصاویر آموزشی با تمرکز بر یادگیری',
            'nano_banana': 'سبک Nano Banana - کیفیت فوق‌العاده و سینمایی',
            'realistic': 'تصاویر کاملاً واقعی و فوتورئالیستی',
            'cinematic': 'سبک سینمایی با نورپردازی حرفه‌ای',
            'cartoon': 'سبک کارتونی رنگارنگ و جذاب',
            'minimal': 'طراحی مینیمال و ساده',
            'scientific': 'تصاویر علمی و دقیق',
            'historical': 'سبک تاریخی و مستند',
            'cultural': 'تصاویر فرهنگی و سنتی'
        };

        if (descriptions[style]) {
            this.showNotification(descriptions[style], 'info', 2000);
        }
    }

    updateQualityPreview(quality) {
        const descriptions = {
            'standard': 'کیفیت استاندارد - مناسب برای وب',
            'high': 'کیفیت بالا - ۸K resolution',
            'ultra': 'کیفیت فوق‌العاده - حداکثر جزئیات'
        };

        if (descriptions[quality]) {
            this.showNotification(descriptions[quality], 'info', 2000);
        }
    }

    validatePrompt(prompt) {
        if (!prompt.trim()) {
            this.showError('پرامپت تصویر نمی‌تواند خالی باشد');
            return false;
        }

        if (prompt.length < 10) {
            this.showError('پرامپت باید حداقل ۱۰ کاراکتر باشد');
            return false;
        }

        if (prompt.length > 1000) {
            this.showError('پرامپت نمی‌تواند بیش از ۱۰۰۰ کاراکتر باشد');
            return false;
        }

        return true;
    }

    showNotification(message, type = 'info', duration = 3000) {
        if (window.arminAI && window.arminAI.showNotification) {
            window.arminAI.showNotification(message, type, duration);
        } else {
            console.log(`${type}: ${message}`);
        }
    }

    showError(message) {
        this.showNotification(message, 'error');
    }

    getCSRFToken() {
        const token = document.querySelector('[name=csrfmiddlewaretoken]');
        return token ? token.value : '';
    }
}

// Enhanced features for image generation
class ImageEnhancer {
    static enhancePrompt(prompt, style, quality, educational) {
        let enhanced = prompt;

        // Add educational elements
        if (educational) {
            enhanced += ', educational context, learning atmosphere, Nano Banana pedagogical style';
        }

        // Add style-specific enhancements
        const styleEnhancements = {
            'nano_banana': ', Nano Banana masterpiece, ultra-detailed, cinematic lighting, professional artwork',
            'educational': ', clear educational diagram, informative labels, pedagogical design',
            'scientific': ', scientific accuracy, technical precision, laboratory quality',
            'realistic': ', photorealistic details, natural lighting, hyperrealistic quality'
        };

        if (styleEnhancements[style]) {
            enhanced += styleEnhancements[style];
        }

        // Add quality enhancements
        const qualityEnhancements = {
            'high': ', 8K resolution, high detail, professional quality',
            'ultra': ', 16K resolution, maximum detail, masterpiece quality, ultra-realistic'
        };

        if (qualityEnhancements[quality]) {
            enhanced += qualityEnhancements[quality];
        }

        return enhanced;
    }

    static generateStyleVariations(style) {
        const variations = {
            'nano_banana': [
                'سینمایی با نورپردازی حرفه‌ای',
                'جزئیات فوق‌العاده دقیق',
                'کیفیت هنری بالا',
                'ترکیب واقعیت و هنر'
            ],
            'educational': [
                'نمودارهای آموزشی واضح',
                'برچسب‌های راهنما',
                'طراحی پدagogical',
                'مناسب برای یادگیری'
            ]
        };

        return variations[style] || [];
    }
}

// Initialize image generator
document.addEventListener('DOMContentLoaded', () => {
    window.imageGenerator = new ImageGenerator();
});

// Additional utility functions
function previewImageStyle(style) {
    const previewContainer = document.getElementById('stylePreview');
    if (!previewContainer) return;

    const styleExamples = {
        'nano_banana': '/static/img/style_previews/nano_banana.jpg',
        'educational': '/static/img/style_previews/educational.jpg',
        'realistic': '/static/img/style_previews/realistic.jpg'
    };

    if (styleExamples[style]) {
        previewContainer.innerHTML = `
            <img src="${styleExamples[style]}" alt="${style} style" class="img-fluid rounded">
        `;
    }
}

function showImageTemplates(category) {
    // This function would load templates based on category
    console.log('Loading templates for category:', category);
}

// Export for use in other scripts
window.ImageEnhancer = ImageEnhancer;
