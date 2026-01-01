/**
 * Armin AI Modern Chat Interface
 * ChatGPT/Gemini-like interface
 */

class ModernChatInterface {
    constructor() {
        this.messageQueue = [];
        this.isProcessing = false;
        this.currentExpertMode = 'general';
        this.conversationHistory = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupMessageInput();
        this.setupSidebar();
        this.setupExpertModes();
        this.setupSettings();
        this.loadSettings();
        this.showWelcomeScreen();
    }

    setupEventListeners() {
        // Send message
        document.getElementById('sendButton')?.addEventListener('click', () => this.sendMessage());
        document.getElementById('messageInput')?.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Sidebar toggle
        document.getElementById('toggleSidebar')?.addEventListener('click', () => this.toggleSidebar());

        // New chat
        document.getElementById('newChat')?.addEventListener('click', () => this.newChat());

        // Settings
        document.getElementById('settingsBtn')?.addEventListener('click', () => this.showSettings());

        // Quick actions
        document.getElementById('clearChat')?.addEventListener('click', () => this.clearChat());
        document.getElementById('exportChat')?.addEventListener('click', () => this.exportChat());
        document.getElementById('googleSearch')?.addEventListener('click', () => this.googleSearch());
        document.getElementById('fileAnalyzer')?.addEventListener('click', () => this.fileAnalyzer());
        document.getElementById('imageGenerator')?.addEventListener('click', () => this.imageGenerator());
    }

    setupMessageInput() {
        const input = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');

        // Auto-resize textarea
        input?.addEventListener('input', () => {
            this.autoResizeTextarea(input);
            this.updateSendButton();
            this.updateCharCount();
        });

        // Character counter and input validation
        input?.addEventListener('input', () => {
            this.updateCharCount();
            this.updateSendButton();
        });

        // Handle paste events
        input?.addEventListener('paste', (e) => {
            this.handlePaste(e);
        });
    }

    setupSidebar() {
        // Close sidebar when clicking outside on mobile
        document.getElementById('modalOverlay')?.addEventListener('click', () => this.closeSidebar());
        document.getElementById('closeSettings')?.addEventListener('click', () => this.closeSettings());
    }

    setupExpertModes() {
        document.querySelectorAll('.expert-mode-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                this.setExpertMode(btn.dataset.mode);
            });
        });
    }

    setupSettings() {
        // Temperature slider
        document.getElementById('temperature')?.addEventListener('input', (e) => {
            document.getElementById('temperatureValue').textContent = e.target.value;
        });

        // Save settings on change
        document.querySelectorAll('.setting-select, .setting-slider, .toggle-switch input').forEach(element => {
            element.addEventListener('change', () => this.saveSettings());
        });
    }

    // Core functionality methods
    autoResizeTextarea(textarea) {
        textarea.style.height = 'auto';
        textarea.style.height = Math.min(textarea.scrollHeight, 200) + 'px';
    }

    updateSendButton() {
        const input = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');
        const hasContent = input && input.value.trim().length > 0;

        if (sendButton) {
            sendButton.disabled = !hasContent || this.isProcessing;
        }
    }

    updateCharCount() {
        const input = document.getElementById('messageInput');
        const counter = document.getElementById('charCount');

        if (input && counter) {
            const length = input.value.length;
            counter.textContent = `${length}/4000`;
        }
    }

    handlePaste(e) {
            const items = e.clipboardData.items;
            for (let i = 0; i < items.length; i++) {
                if (items[i].type.indexOf('image') !== -1) {
                    const blob = items[i].getAsFile();
                    this.handleImagePaste(blob);
                    break;
                }
            }
    }

    async sendMessage() {
        const input = document.getElementById('messageInput');
        if (!input || !input.value.trim() || this.isProcessing) return;

        const message = input.value.trim();
        input.value = '';
        this.autoResizeTextarea(input);
        this.updateSendButton();
        this.updateCharCount();

        // Hide welcome screen and show messages
        this.hideWelcomeScreen();
        this.addMessage(message, 'user');
        this.showTypingIndicator();

        this.isProcessing = true;
        this.updateSendButton();

        try {
            const response = await this.callAI(message);
            this.hideTypingIndicator();
            this.addMessage(response.response, 'ai', response);

            // Add suggestions if available
            if (response.suggestions && response.suggestions.length > 0) {
                this.addSuggestions(response.suggestions);
            }

        } catch (error) {
            this.hideTypingIndicator();
            this.showError('خطا در ارسال پیام. لطفاً دوباره تلاش کنید.');
        } finally {
            this.isProcessing = false;
            this.updateSendButton();
        }
    }

    async callAI(message) {
        const response = await fetch('/chat/send_message/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify({
                message: message,
                expert_mode: this.currentExpertMode,
                context: this.conversationHistory.slice(-10),
                show_steps: document.getElementById('showReasoning')?.checked || false,
                auto_search: document.getElementById('autoSearch')?.checked !== false,
                temperature: parseFloat(document.getElementById('temperature')?.value || 0.7),
                model: document.getElementById('aiModel')?.value || 'gemini-1.5-flash'
            })
        });

        if (!response.ok) {
            throw new Error('Network response was not ok');
        }

        const data = await response.json();
        if (!data.success) {
            throw new Error(data.error || 'Unknown error');
        }

        return data;
    }

    addMessage(content, type, metadata = null) {
        const template = document.getElementById(type === 'user' ? 'userMessageTemplate' : 'aiMessageTemplate');
        const clone = template.content.cloneNode(true);

        const messageBody = clone.querySelector('.message-body');
        messageBody.textContent = content;

        // Update timestamp
        const timeElement = clone.querySelector('.message-time');
        timeElement.textContent = new Date().toLocaleTimeString('fa-IR', {
            hour: '2-digit',
            minute: '2-digit'
        });

        // Add to conversation history
        this.conversationHistory.push({
            role: type,
            content: content,
            timestamp: new Date(),
            metadata: metadata
        });

        // Add reasoning steps if available
        if (metadata && metadata.reasoning_steps) {
            const reasoningTemplate = document.getElementById('reasoningTemplate');
            const reasoningClone = reasoningTemplate.content.cloneNode(true);
            const stepsContainer = reasoningClone.querySelector('.reasoning-steps');

            metadata.reasoning_steps.forEach(step => {
                const stepElement = document.createElement('div');
                stepElement.className = 'reasoning-step';
                stepElement.textContent = step;
                stepsContainer.appendChild(stepElement);
            });

            clone.querySelector('.message-content').appendChild(reasoningClone);
        }

        const messagesContainer = document.getElementById('messagesContainer');
        messagesContainer.appendChild(clone);
        this.scrollToBottom();
    }

    addSuggestions(suggestions) {
        const template = document.getElementById('suggestionsTemplate');
        const clone = template.content.cloneNode(true);
        const listContainer = clone.querySelector('.suggestions-list');

        suggestions.forEach(suggestion => {
            const suggestionElement = document.createElement('button');
            suggestionElement.className = 'suggestion-btn';
            suggestionElement.textContent = suggestion;
            suggestionElement.addEventListener('click', () => {
                document.getElementById('messageInput').value = suggestion;
                this.updateSendButton();
                this.updateCharCount();
            });
            listContainer.appendChild(suggestionElement);
        });

        const messagesContainer = document.getElementById('messagesContainer');
        messagesContainer.appendChild(clone);
        this.scrollToBottom();
    }

    showTypingIndicator() {
        document.getElementById('typingIndicator').style.display = 'flex';
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        document.getElementById('typingIndicator').style.display = 'none';
    }

    showWelcomeScreen() {
        document.getElementById('welcomeScreen').style.display = 'flex';
        document.getElementById('messagesContainer').style.display = 'none';
    }

    hideWelcomeScreen() {
        document.getElementById('welcomeScreen').style.display = 'none';
        document.getElementById('messagesContainer').style.display = 'flex';
    }

    setExpertMode(mode) {
        this.currentExpertMode = mode;

        // Update UI
        document.querySelectorAll('.expert-mode-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.mode === mode);
        });

        this.showNotification(`حالت متخصص تغییر کرد به: ${this.getExpertModeName(mode)}`);
    }

    getExpertModeName(mode) {
        const names = {
            'general': 'عمومی',
            'math': 'ریاضی',
            'programming': 'برنامه‌نویسی',
            'science': 'علوم',
            'business': 'کسب‌وکار',
            'creative': 'خلاقیت'
        };
        return names[mode] || mode;
    }

    toggleSidebar() {
        const sidebar = document.getElementById('chatSidebar');
        const overlay = document.getElementById('modalOverlay');

        if (window.innerWidth <= 768) {
            sidebar.classList.toggle('open');
            overlay.style.display = sidebar.classList.contains('open') ? 'block' : 'none';
        }
    }

    closeSidebar() {
        document.getElementById('chatSidebar').classList.remove('open');
        document.getElementById('modalOverlay').style.display = 'none';
    }

    newChat() {
        if (confirm('آیا مطمئن هستید که می‌خواهید چت جدیدی شروع کنید؟')) {
            this.conversationHistory = [];
            document.getElementById('messagesContainer').innerHTML = '';
            this.showWelcomeScreen();
            this.showNotification('چت جدید شروع شد');
        }
    }

    clearChat() {
        if (confirm('آیا مطمئن هستید که می‌خواهید تمام پیام‌ها را پاک کنید؟')) {
            this.conversationHistory = [];
            document.getElementById('messagesContainer').innerHTML = '';
            this.showWelcomeScreen();
            this.showNotification('چت پاک شد');
        }
    }

    showSettings() {
        document.getElementById('settingsModal').style.display = 'block';
        document.getElementById('modalOverlay').style.display = 'block';
    }

    closeSettings() {
        document.getElementById('settingsModal').style.display = 'none';
        document.getElementById('modalOverlay').style.display = 'none';
    }

    exportChat() {
        const messages = this.conversationHistory.map(msg => {
            const time = msg.timestamp.toLocaleString('fa-IR');
            return `${msg.role === 'user' ? 'شما' : 'Armin AI'} (${time}):\n${msg.content}\n`;
        }).join('\n');

        const blob = new Blob([messages], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `armin-ai-chat-${new Date().toISOString().split('T')[0]}.txt`;
        a.click();
        URL.revokeObjectURL(url);

        this.showNotification('چت با موفقیت ذخیره شد');
    }

    showNotification(message, type = 'info') {
        const container = document.getElementById('notificationContainer');
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <i class="bi bi-info-circle"></i>
            <span>${message}</span>
            <button class="notification-close">&times;</button>
        `;

        container.appendChild(notification);

        // Auto remove after 5 seconds
        setTimeout(() => {
            notification.remove();
        }, 5000);

        // Close button
        notification.querySelector('.notification-close').addEventListener('click', () => {
            notification.remove();
        });
    }

    showError(message) {
        this.showNotification(message, 'error');
    }

    scrollToBottom() {
        const messagesArea = document.getElementById('chatMessagesArea');
        setTimeout(() => {
            messagesArea.scrollTop = messagesArea.scrollHeight;
        }, 100);
    }

    getCSRFToken() {
        return document.querySelector('[name=csrfmiddlewaretoken]')?.value ||
               document.cookie.split('; ').find(row => row.startsWith('csrftoken='))?.split('=')[1];
    }

    loadSettings() {
        // Load settings from localStorage
        const settings = {
            aiModel: localStorage.getItem('arminAI_model') || 'gemini-1.5-flash',
            temperature: localStorage.getItem('arminAI_temperature') || '0.7',
            showReasoning: localStorage.getItem('arminAI_showReasoning') === 'true',
            autoSearch: localStorage.getItem('arminAI_autoSearch') !== 'false'
        };

        // Apply settings to UI
        document.getElementById('aiModel').value = settings.aiModel;
        document.getElementById('temperature').value = settings.temperature;
        document.getElementById('temperatureValue').textContent = settings.temperature;
        document.getElementById('showReasoning').checked = settings.showReasoning;
        document.getElementById('autoSearch').checked = settings.autoSearch;
    }

    saveSettings() {
        // Save settings to localStorage
        const settings = {
            aiModel: document.getElementById('aiModel').value,
            temperature: document.getElementById('temperature').value,
            showReasoning: document.getElementById('showReasoning').checked,
            autoSearch: document.getElementById('autoSearch').checked
        };

        Object.entries(settings).forEach(([key, value]) => {
            localStorage.setItem(`arminAI_${key}`, value);
        });
    }

    // Placeholder methods for additional features
    handleImagePaste(blob) {
        this.showNotification('ویژگی چسباندن تصویر به زودی اضافه خواهد شد');
    }

    googleSearch() {
        const query = prompt('عبارت جستجو را وارد کنید:');
        if (query) {
            this.addMessage(query, 'user');
            // Implement Google search functionality
            this.showNotification('ویژگی جستجوی گوگل در حال توسعه است');
        }
    }

    fileAnalyzer() {
        this.showNotification('ویژگی تحلیل فایل به زودی اضافه خواهد شد');
    }

    imageGenerator() {
        const prompt = prompt('توضیح تصویر را وارد کنید:');
        if (prompt) {
            this.addMessage(`تولید تصویر: ${prompt}`, 'user');
            this.showNotification('ویژگی تولید تصویر در حال توسعه است');
        }
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.chatInterface = new ModernChatInterface();

    // Handle prompt buttons
    document.querySelectorAll('.prompt-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const prompt = btn.dataset.prompt;
            document.getElementById('messageInput').value = prompt;
            window.chatInterface.updateSendButton();
            window.chatInterface.updateCharCount();
        });
    });
});

    setupFileUpload() {
        const fileInput = document.getElementById('attachFile');

        fileInput?.addEventListener('click', () => {
            const input = document.createElement('input');
            input.type = 'file';
            input.multiple = true;
            input.accept = '.pdf,.docx,.doc,.xlsx,.xls,.pptx,.ppt,.csv,.json,.txt,.png,.jpg,.jpeg,.gif';

            input.addEventListener('change', (e) => {
                this.handleFileSelection(e.target.files);
            });

            input.click();
        });

        // Drag and drop
        const dropZone = document.getElementById('chatMessages');
        if (dropZone) {
            dropZone.addEventListener('dragover', (e) => {
                e.preventDefault();
                dropZone.classList.add('drag-over');
            });

            dropZone.addEventListener('dragleave', (e) => {
                e.preventDefault();
                dropZone.classList.remove('drag-over');
            });

            dropZone.addEventListener('drop', (e) => {
                e.preventDefault();
                dropZone.classList.remove('drag-over');
                this.handleFileSelection(e.dataTransfer.files);
            });
        }
    }

    handleFileSelection(files) {
        Array.from(files).forEach(file => {
            if (this.validateFile(file)) {
                this.uploadFile(file);
            }
        });
    }

    validateFile(file) {
        const allowedTypes = [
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
        ];

        const maxSize = 10 * 1024 * 1024; // 10MB

        if (!allowedTypes.includes(file.type)) {
            window.arminAI.showNotification(`نوع فایل "${file.name}" پشتیبانی نمی‌شود`, 'error');
            return false;
        }

        if (file.size > maxSize) {
            window.arminAI.showNotification(`فایل "${file.name}" بسیار بزرگ است (حداکثر ۱۰ مگابایت)`, 'error');
            return false;
        }

        return true;
    }

    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        try {
            window.arminAI.showNotification(`در حال آپلود فایل "${file.name}"...`, 'info');

            const response = await fetch('/api/upload-file/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': window.arminAI.getCSRFToken()
                },
                body: formData
            });

            const result = await response.json();

            if (result.success) {
                window.arminAI.showNotification('فایل با موفقیت آپلود شد', 'success');

                // اضافه کردن فایل به چت
                const fileMessage = `
📎 فایل "${file.name}" آپلود شد
نوع: ${this.getFileTypeName(file.type)}
حجم: ${this.formatFileSize(file.size)}

می‌توانید درباره محتوای این فایل سوال بپرسید.
                `;

                window.arminAI.addMessage('system', fileMessage, {
                    file_id: result.file_id,
                    file_name: file.name,
                    file_type: file.type
                });

            } else {
                window.arminAI.showError(result.error || 'خطا در آپلود فایل');
            }

        } catch (error) {
            window.arminAI.showError('خطا در آپلود فایل');
            console.error('File upload error:', error);
        }
    }

    getFileTypeName(mimeType) {
        const types = {
            'application/pdf': 'PDF',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'Word',
            'application/msword': 'Word',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'Excel',
            'application/vnd.ms-excel': 'Excel',
            'application/vnd.openxmlformats-officedocument.presentationml.presentation': 'PowerPoint',
            'application/vnd.ms-powerpoint': 'PowerPoint',
            'text/csv': 'CSV',
            'application/json': 'JSON',
            'text/plain': 'متن',
            'image/png': 'تصویر PNG',
            'image/jpeg': 'تصویر JPEG',
            'image/gif': 'تصویر GIF',
            'image/webp': 'تصویر WebP'
        };
        return types[mimeType] || 'نامشخص';
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    setupVoiceInput() {
        const voiceBtn = document.getElementById('voiceInput');

        voiceBtn?.addEventListener('click', () => {
            if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
                this.startVoiceRecognition();
            } else {
                window.arminAI.showError('مرورگر شما از ورودی صوتی پشتیبانی نمی‌کند');
            }
        });
    }

    startVoiceRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();

        recognition.lang = 'fa-IR'; // زبان فارسی
        recognition.continuous = false;
        recognition.interimResults = false;

        recognition.onstart = () => {
            window.arminAI.showNotification('در حال گوش دادن...', 'info');
            document.getElementById('voiceInput').classList.add('recording');
        };

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            document.getElementById('messageInput').value += transcript;
            window.arminAI.showNotification('گفتار تبدیل به متن شد', 'success');
        };

        recognition.onerror = (event) => {
            window.arminAI.showError('خطا در تشخیص صوت: ' + event.error);
        };

        recognition.onend = () => {
            document.getElementById('voiceInput').classList.remove('recording');
        };

        recognition.start();
    }

    setupImageGeneration() {
        const imageBtn = document.getElementById('imageGen');

        imageBtn?.addEventListener('click', () => {
            this.showImageGenerationModal();
        });
    }

    showImageGenerationModal() {
        const modalHtml = `
            <div class="modal fade" id="imageGenModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">
                                <i class="bi bi-image"></i> تولید تصویر با هوش مصنوعی
                            </h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="mb-3">
                                <label class="form-label">توضیح تصویر:</label>
                                <textarea class="form-control" id="imagePrompt" rows="3"
                                    placeholder="تصویر یک دانش‌آموز ایرانی در حال برنامه‌نویسی در شب..."></textarea>
                            </div>
                            <div class="row">
                                <div class="col-md-6">
                                    <label class="form-label">سبک:</label>
                                    <select class="form-select" id="imageStyle">
                                        <option value="educational">آموزشی</option>
                                        <option value="realistic">واقعی</option>
                                        <option value="cinematic">سینمایی</option>
                                        <option value="cartoon">کارتون</option>
                                        <option value="minimal">مینیمال</option>
                                    </select>
                                </div>
                                <div class="col-md-6">
                                    <label class="form-label">کیفیت:</label>
                                    <select class="form-select" id="imageQuality">
                                        <option value="standard">استاندارد</option>
                                        <option value="high">بالا</option>
                                        <option value="ultra">超 بالا</option>
                                    </select>
                                </div>
                            </div>
                            <div class="mt-3">
                                <div class="form-check">
                                    <input class="form-check-input" type="checkbox" id="includeEducational" checked>
                                    <label class="form-check-label" for="includeEducational">
                                        شامل عناصر آموزشی
                                    </label>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">انصراف</button>
                            <button type="button" class="btn btn-primary" id="generateImage">
                                <i class="bi bi-magic"></i> تولید تصویر
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('imageGenModal'));
        modal.show();

        document.getElementById('generateImage').addEventListener('click', async () => {
            const prompt = document.getElementById('imagePrompt').value.trim();
            const style = document.getElementById('imageStyle').value;
            const quality = document.getElementById('imageQuality').value;
            const educational = document.getElementById('includeEducational').checked;

            if (prompt) {
                modal.hide();
                await this.generateImage(prompt, style, quality, educational);
            } else {
                window.arminAI.showNotification('لطفاً توضیح تصویر را وارد کنید', 'warning');
            }
        });

        document.getElementById('imageGenModal').addEventListener('hidden.bs.modal', function() {
            this.remove();
        });
    }

    async generateImage(prompt, style, quality, educational) {
        try {
            window.arminAI.showNotification('در حال تولید تصویر...', 'info');

            const enhancedPrompt = this.enhanceImagePrompt(prompt, style, educational);

            const response = await window.arminAI.callAPI('generate-image/', {
                prompt: enhancedPrompt,
                style: style,
                quality: quality,
                educational: educational
            });

            if (response.success) {
                const imageMessage = `
🎨 تصویر تولید شده:

![تصویر تولید شده](${response.image_url})

**پرامپت:** ${prompt}
**سبک:** ${style}
**کیفیت:** ${quality}
                `;

                window.arminAI.addMessage('ai', imageMessage, {
                    image_url: response.image_url,
                    prompt: prompt,
                    style: style
                });

                window.arminAI.showNotification('تصویر با موفقیت تولید شد', 'success');
            } else {
                window.arminAI.showError(response.error || 'خطا در تولید تصویر');
            }

        } catch (error) {
            window.arminAI.showError('خطا در تولید تصویر');
            console.error('Image generation error:', error);
        }
    }

    enhanceImagePrompt(prompt, style, educational) {
        let enhanced = prompt;

        // اضافه کردن عناصر آموزشی
        if (educational) {
            enhanced += ', educational atmosphere, learning environment, Iranian student context';
        }

        // تنظیم سبک
        const stylePrompts = {
            'educational': 'educational illustration, clear and informative, pedagogical design',
            'realistic': 'photorealistic, high detail, professional lighting',
            'cinematic': 'cinematic lighting, dramatic composition, movie-like quality',
            'cartoon': 'cartoon style, colorful, fun and engaging',
            'minimal': 'minimalist design, clean lines, simple composition'
        };

        if (stylePrompts[style]) {
            enhanced += `, ${stylePrompts[style]}`;
        }

        // اضافه کردن سبک Nano Banana برای کیفیت بالا
        enhanced += ', Nano Banana style, ultra-detailed, professional quality, cinematic realism';

        return enhanced;
    }

    setupMessageQueue() {
        // سیستم صف پیام برای جلوگیری از ارسال همزمان چند پیام
        this.processQueue = async () => {
            if (this.isProcessing || this.messageQueue.length === 0) return;

            this.isProcessing = true;
            const messageData = this.messageQueue.shift();

            try {
                await window.arminAI.sendMessage(messageData.content, messageData.editMode, messageData.messageId);
            } finally {
                this.isProcessing = false;
                this.processQueue(); // پردازش پیام بعدی
            }
        };
    }

    addToQueue(content, editMode = false, messageId = null) {
        this.messageQueue.push({ content, editMode, messageId });
        this.processQueue();
    }

    handleImagePaste(blob) {
        // تبدیل تصویر paste شده به فایل و آپلود
        const file = new File([blob], `pasted-image-${Date.now()}.png`, { type: 'image/png' });
        this.uploadFile(file);
    }

    // قابلیت تایپ خودکار برای نمایش پاسخ
    async typeWriter(element, text, speed = 30) {
        element.innerHTML = '';
        for (let i = 0; i < text.length; i++) {
            element.innerHTML += text.charAt(i);
            await new Promise(resolve => setTimeout(resolve, speed));
        }
    }

    // قابلیت مکث و ادامه در تایپ
    pauseTyping() {
        this.typingPaused = true;
    }

    resumeTyping() {
        this.typingPaused = false;
    }

    // قابلیت لغو تولید پاسخ
    cancelResponse() {
        if (this.currentTypingController) {
            this.currentTypingController.abort();
        }
    }

    // ذخیره و بارگذاری تنظیمات پیشرفته
    saveAdvancedSettings(settings) {
        const currentSettings = window.arminAI.loadSettings();
        const newSettings = { ...currentSettings, ...settings };
        window.arminAI.saveSettings(newSettings);
    }

    loadAdvancedSettings() {
        return window.arminAI.loadSettings();
    }
}

// راه‌اندازی رابط چت
document.addEventListener('DOMContentLoaded', () => {
    window.chatInterface = new ChatInterface();
});

// قابلیت syntax highlighting برای کد
document.addEventListener('DOMContentLoaded', () => {
    // اگر Prism.js موجود باشد
    if (typeof Prism !== 'undefined') {
        Prism.highlightAll();
    }
});

// قابلیت تم تاریک/روشن
function toggleTheme() {
    const html = document.documentElement;
    const currentTheme = html.getAttribute('data-bs-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

    html.setAttribute('data-bs-theme', newTheme);
    localStorage.setItem('theme', newTheme);

    window.arminAI.showNotification(`تم به ${newTheme === 'dark' ? 'تاریک' : 'روشن'} تغییر کرد`, 'info');
}

// بارگذاری تم ذخیره شده
document.addEventListener('DOMContentLoaded', () => {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-bs-theme', savedTheme);
});

// قابلیت تمام صفحه برای چت
function toggleFullscreen() {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen();
    } else {
        document.exitFullscreen();
    }
}

// میانبرهای صفحه کلید پیشرفته
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + Shift + F: تمام صفحه
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'F') {
        e.preventDefault();
        toggleFullscreen();
    }

    // Ctrl/Cmd + Shift + T: تغییر تم
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'T') {
        e.preventDefault();
        toggleTheme();
    }

    // Ctrl/Cmd + Shift + C: پاک کردن چت
    if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'C') {
        e.preventDefault();
        if (confirm('آیا مطمئن هستید که می‌خواهید چت را پاک کنید؟')) {
            window.arminAI.clearChat();
        }
    }
});

// قابلیت لرزش برای اعلان‌های مهم
function shakeElement(element) {
    element.classList.add('shake');
    setTimeout(() => {
        element.classList.remove('shake');
    }, 500);
}

// اضافه کردن کلاس shake به CSS در صورت نیاز
const shakeStyle = `
@keyframes shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-5px); }
    75% { transform: translateX(5px); }
}
.shake {
    animation: shake 0.5s ease-in-out;
}
`;

// اضافه کردن استایل shake
const styleSheet = document.createElement('style');
styleSheet.textContent = shakeStyle;
document.head.appendChild(styleSheet);
