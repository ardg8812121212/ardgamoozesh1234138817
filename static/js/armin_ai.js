/**
 * Armin AI - Core JavaScript
 * Designed by Armin Dehghan
 * Smart Education for Iranian Minds
 */

class ArminAI {
    constructor() {
        this.apiBaseUrl = '/api/';
        this.currentExpertMode = 'general';
        this.messageHistory = [];
        this.settings = this.loadSettings();
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadSavedChat();
        this.applySettings();
        this.showWelcomeMessage();
    }

    setupEventListeners() {
        // تنظیمات پایه
        this.setupChatInterface();
        this.setupSettings();
        this.setupNotifications();
        this.setupKeyboardShortcuts();
    }

    setupChatInterface() {
        const messageInput = document.getElementById('messageInput');
        const sendButton = document.getElementById('sendButton');

        // ارسال پیام با Enter
        messageInput?.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // تغییر وضعیت دکمه ارسال
        messageInput?.addEventListener('input', () => {
            sendButton.disabled = !messageInput.value.trim();
        });

        // کلیک دکمه ارسال
        sendButton?.addEventListener('click', () => this.sendMessage());

        // انتخاب حالت متخصص
        document.querySelectorAll('.expert-mode-item').forEach(item => {
            item.addEventListener('click', () => {
                this.setExpertMode(item.dataset.mode);
            });
        });

        // پاک کردن چت
        document.getElementById('clearChat')?.addEventListener('click', () => {
            this.clearChat();
        });

        // ذخیره چت
        document.getElementById('exportChat')?.addEventListener('click', () => {
            this.exportChat();
        });

        // جستجوی گوگل
        document.getElementById('googleSearch')?.addEventListener('click', () => {
            this.showGoogleSearchModal();
        });

        // ویرایش پیام‌ها
        this.setupMessageEditing();

        // اسکرول خودکار
        this.setupAutoScroll();
    }

    async sendMessage(message = null, editMode = false, messageId = null) {
        const messageInput = document.getElementById('messageInput');
        const content = message || messageInput.value.trim();

        if (!content) return;

        // نمایش پیام کاربر
        if (!editMode) {
            this.addMessage('user', content);
        } else {
            this.updateMessage(messageId, content);
        }

        // پاک کردن ورودی
        if (!editMode) {
            messageInput.value = '';
            document.getElementById('sendButton').disabled = true;
        }

        // نمایش نشانگر تایپ
        this.showTypingIndicator();

        try {
            const response = await this.callAPI('send-message/', {
                message: content,
                expert_mode: this.currentExpertMode,
                context: this.messageHistory.slice(-10),
                show_steps: document.getElementById('showSteps')?.checked || false
            });

            // پنهان کردن نشانگر تایپ
            this.hideTypingIndicator();

            if (response.success) {
                this.addMessage('ai', response.response, {
                    model: response.model,
                    temperature: response.temperature,
                    expert_mode: response.expert_mode,
                    steps: response.steps
                });

                // ذخیره در تاریخچه
                this.messageHistory.push({
                    role: 'user',
                    content: content
                });
                this.messageHistory.push({
                    role: 'assistant',
                    content: response.response
                });

                this.saveChatHistory();
            } else {
                this.showError(response.error || response.fallback_response);
            }

        } catch (error) {
            this.hideTypingIndicator();
            this.showError('خطا در ارتباط با سرور. لطفاً دوباره تلاش کنید.');
            console.error('Send message error:', error);
        }
    }

    addMessage(type, content, metadata = {}) {
        const messagesContainer = document.getElementById('chatMessages');
        const messageWrapper = document.createElement('div');
        messageWrapper.className = `message-wrapper ${type}-message fade-in`;

        const avatarIcon = type === 'ai' ? 'bi-robot' : 'bi-person-circle';
        const authorName = type === 'ai' ? 'Armin AI' : 'شما';

        messageWrapper.innerHTML = `
            <div class="message-avatar">
                <i class="bi ${avatarIcon}"></i>
            </div>
            <div class="message-content">
                <div class="message-header">
                    <span class="message-author">${authorName}</span>
                    <span class="message-time">${this.getCurrentTime()}</span>
                </div>
                <div class="message-body">
                    ${this.formatMessage(content)}
                </div>
                <div class="message-actions">
                    ${this.getMessageActions(type, metadata)}
                </div>
            </div>
        `;

        messagesContainer.appendChild(messageWrapper);
        this.scrollToBottom();

        // اضافه کردن event listeners برای اکشن‌ها
        this.attachMessageActions(messageWrapper, type, content, metadata);
    }

    formatMessage(content) {
        // تبدیل متن ساده به HTML
        let formatted = content
            .replace(/\n/g, '<br>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/```(\w+)?\n?([\s\S]*?)```/g, (match, lang, code) => {
                return `<div class="code-block">
                    <div class="code-header">
                        <span class="code-language">${lang || 'code'}</span>
                        <button class="code-copy-btn" onclick="copyCode(this)">
                            <i class="bi bi-clipboard"></i> کپی
                        </button>
                    </div>
                    <pre><code class="language-${lang || 'text'}">${this.escapeHtml(code.trim())}</code></pre>
                </div>`;
            });

        // پردازش فرمول‌های ریاضی (اگر MathJax فعال باشد)
        if (window.MathJax) {
            formatted = formatted.replace(/\$(.*?)\$/g, '\\($1\\)');
            formatted = formatted.replace(/\$\$([\s\S]*?)\$\$/g, '\\[$1\\]');
        }

        return formatted;
    }

    getMessageActions(type, metadata) {
        if (type === 'user') {
            return `
                <button class="btn btn-sm btn-outline-secondary edit-btn">
                    <i class="bi bi-pencil"></i> ویرایش
                </button>
            `;
        } else {
            let actions = '';

            if (metadata.steps) {
                actions += `
                    <button class="btn btn-sm btn-outline-primary show-steps-btn">
                        <i class="bi bi-list-ol"></i> نمایش مراحل
                    </button>
                `;
            }

            actions += `
                <button class="btn btn-sm btn-outline-info details-btn">
                    <i class="bi bi-info-circle"></i> جزئیات
                </button>
                <button class="btn btn-sm btn-outline-success copy-btn">
                    <i class="bi bi-clipboard"></i> کپی
                </button>
            `;

            return actions;
        }
    }

    attachMessageActions(messageWrapper, type, content, metadata) {
        if (type === 'user') {
            const editBtn = messageWrapper.querySelector('.edit-btn');
            editBtn?.addEventListener('click', () => {
                this.showEditModal(messageWrapper, content);
            });
        } else {
            const showStepsBtn = messageWrapper.querySelector('.show-steps-btn');
            const detailsBtn = messageWrapper.querySelector('.details-btn');
            const copyBtn = messageWrapper.querySelector('.copy-btn');

            showStepsBtn?.addEventListener('click', () => {
                this.showStepsModal(metadata.steps);
            });

            detailsBtn?.addEventListener('click', () => {
                this.showDetailsModal(metadata);
            });

            copyBtn?.addEventListener('click', () => {
                this.copyToClipboard(content);
            });
        }
    }

    showEditModal(messageWrapper, currentContent) {
        const modal = document.getElementById('editModal');
        const input = document.getElementById('editMessageInput');
        const saveBtn = document.getElementById('saveEdit');

        input.value = currentContent;

        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();

        saveBtn.onclick = () => {
            const newContent = input.value.trim();
            if (newContent && newContent !== currentContent) {
                // به‌روزرسانی پیام در UI
                const messageBody = messageWrapper.querySelector('.message-body');
                messageBody.innerHTML = this.formatMessage(newContent);

                // ارسال مجدد به AI
                this.sendMessage(newContent, true, messageWrapper.id);
            }
            bsModal.hide();
        };
    }

    showStepsModal(steps) {
        if (!steps || !Array.isArray(steps)) return;

        const modalHtml = `
            <div class="modal fade" id="stepsModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">مراحل حل مسئله</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="steps-container">
                                ${steps.map((step, index) => `
                                    <div class="step-item mb-3 p-3 border rounded">
                                        <div class="step-number badge bg-primary mb-2">${index + 1}</div>
                                        <div class="step-content">${step}</div>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('stepsModal'));
        modal.show();

        document.getElementById('stepsModal').addEventListener('hidden.bs.modal', function() {
            this.remove();
        });
    }

    showDetailsModal(metadata) {
        const details = {
            'مدل هوش مصنوعی': metadata.model || 'نامشخص',
            'دما (Creativity)': metadata.temperature || 'نامشخص',
            'حالت متخصص': this.getExpertModeName(metadata.expert_mode || 'general'),
            'زمان پاسخ': new Date().toLocaleTimeString('fa-IR')
        };

        const modalHtml = `
            <div class="modal fade" id="detailsModal" tabindex="-1">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">جزئیات پاسخ</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            ${Object.entries(details).map(([key, value]) => `
                                <div class="mb-2">
                                    <strong>${key}:</strong> ${value}
                                </div>
                            `).join('')}
                        </div>
                    </div>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('detailsModal'));
        modal.show();

        document.getElementById('detailsModal').addEventListener('hidden.bs.modal', function() {
            this.remove();
        });
    }

    setExpertMode(mode) {
        this.currentExpertMode = mode;

        // به‌روزرسانی UI
        document.querySelectorAll('.expert-mode-item').forEach(item => {
            item.classList.remove('active');
        });

        document.querySelector(`[data-mode="${mode}"]`).classList.add('active');

        // نمایش اعلان
        this.showNotification(`حالت متخصص تغییر کرد به: ${this.getExpertModeName(mode)}`, 'info');
    }

    getExpertModeName(mode) {
        const names = {
            'general': 'چت عمومی',
            'teacher': 'معلم فرازمینی',
            'math': 'متخصص ریاضی',
            'physics': 'متخصص فیزیک',
            'chemistry': 'متخصص شیمی',
            'programming': 'متخصص برنامه‌نویسی',
            'doctor': 'پزشک پیشرفته',
            'software_engineer': 'مهندس نرم‌افزار',
            'hardware_engineer': 'مهندس سخت‌افزار'
        };
        return names[mode] || mode;
    }

    showTypingIndicator() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) indicator.style.display = 'flex';
    }

    hideTypingIndicator() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) indicator.style.display = 'none';
    }

    scrollToBottom() {
        const messages = document.getElementById('chatMessages');
        if (messages && document.getElementById('autoScroll').checked) {
            messages.scrollTo({
                top: messages.scrollHeight,
                behavior: 'smooth'
            });
        }
    }

    setupAutoScroll() {
        const messages = document.getElementById('chatMessages');
        if (messages) {
            messages.addEventListener('scroll', () => {
                const isAtBottom = messages.scrollTop + messages.clientHeight >= messages.scrollHeight - 10;
                // می‌توان از این برای کنترل اسکرول خودکار استفاده کرد
            });
        }
    }

    async callAPI(endpoint, data) {
        const response = await fetch(`${this.apiBaseUrl}${endpoint}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    }

    getCSRFToken() {
        const token = document.querySelector('[name=csrfmiddlewaretoken]');
        return token ? token.value : '';
    }

    showNotification(message, type = 'info', duration = 5000) {
        const container = document.getElementById('notificationContainer');
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;

        const icon = this.getNotificationIcon(type);

        notification.innerHTML = `
            <div class="d-flex align-items-center">
                <i class="bi ${icon} me-2"></i>
                <div class="flex-grow-1">${message}</div>
                <button type="button" class="btn-close" onclick="this.parentElement.parentElement.remove()"></button>
            </div>
        `;

        container.appendChild(notification);

        // حذف خودکار
        if (duration > 0) {
            setTimeout(() => {
                if (notification.parentElement) {
                    notification.remove();
                }
            }, duration);
        }
    }

    getNotificationIcon(type) {
        const icons = {
            'success': 'bi-check-circle-fill',
            'error': 'bi-exclamation-circle-fill',
            'warning': 'bi-exclamation-triangle-fill',
            'info': 'bi-info-circle-fill'
        };
        return icons[type] || 'bi-info-circle-fill';
    }

    showError(message) {
        this.showNotification(message, 'error');
        this.addMessage('ai', `❌ خطا: ${message}`);
    }

    setupSettings() {
        // تغییر دما
        const temperatureSlider = document.getElementById('temperature');
        const temperatureValue = document.querySelector('.temperature-value');

        temperatureSlider?.addEventListener('input', (e) => {
            const value = e.target.value;
            temperatureValue.textContent = value;
            this.settings.temperature = parseFloat(value);
            this.saveSettings();
        });

        // تغییر مدل
        document.getElementById('aiModel')?.addEventListener('change', (e) => {
            this.settings.aiModel = e.target.value;
            this.saveSettings();
            this.showNotification('مدل هوش مصنوعی تغییر کرد', 'info');
        });
    }

    loadSettings() {
        const defaultSettings = {
            aiModel: 'gemini-1.5-flash',
            temperature: 0.7,
            theme: 'light',
            language: 'fa',
            notifications: true,
            autoScroll: true
        };

        try {
            const saved = localStorage.getItem('arminAI_settings');
            return saved ? { ...defaultSettings, ...JSON.parse(saved) } : defaultSettings;
        } catch {
            return defaultSettings;
        }
    }

    saveSettings() {
        try {
            localStorage.setItem('arminAI_settings', JSON.stringify(this.settings));
        } catch (error) {
            console.error('Error saving settings:', error);
        }
    }

    applySettings() {
        // اعمال تنظیمات ذخیره شده
        document.getElementById('aiModel').value = this.settings.aiModel;
        document.getElementById('temperature').value = this.settings.temperature;
        document.querySelector('.temperature-value').textContent = this.settings.temperature;
        document.getElementById('autoScroll').checked = this.settings.autoScroll;
    }

    loadSavedChat() {
        try {
            const saved = localStorage.getItem('arminAI_chat');
            if (saved) {
                this.messageHistory = JSON.parse(saved);
                // نمایش پیام‌های ذخیره شده
                this.messageHistory.forEach(msg => {
                    this.addMessage(msg.role === 'user' ? 'user' : 'ai', msg.content);
                });
            }
        } catch (error) {
            console.error('Error loading chat:', error);
        }
    }

    saveChatHistory() {
        try {
            localStorage.setItem('arminAI_chat', JSON.stringify(this.messageHistory));
        } catch (error) {
            console.error('Error saving chat:', error);
        }
    }

    clearChat() {
        if (confirm('آیا مطمئن هستید که می‌خواهید چت را پاک کنید؟')) {
            document.getElementById('chatMessages').innerHTML = '';
            this.messageHistory = [];
            localStorage.removeItem('arminAI_chat');
            this.showWelcomeMessage();
            this.showNotification('چت پاک شد', 'success');
        }
    }

    exportChat() {
        const chatContent = this.messageHistory.map(msg => {
            const role = msg.role === 'user' ? 'شما' : 'Armin AI';
            return `${role}: ${msg.content}`;
        }).join('\n\n');

        const blob = new Blob([chatContent], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `armin-ai-chat-${new Date().toISOString().split('T')[0]}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        this.showNotification('چت ذخیره شد', 'success');
    }

    showGoogleSearchModal() {
        const modalHtml = `
            <div class="modal fade" id="googleSearchModal" tabindex="-1">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">جستجوی گوگل</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="mb-3">
                                <label class="form-label">عبارت جستجو:</label>
                                <input type="text" class="form-control" id="searchQuery" placeholder="سوال خود را وارد کنید...">
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">انصراف</button>
                            <button type="button" class="btn btn-primary" id="performSearch">جستجو</button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('googleSearchModal'));
        modal.show();

        document.getElementById('performSearch').addEventListener('click', async () => {
            const query = document.getElementById('searchQuery').value.trim();
            if (query) {
                modal.hide();
                await this.performGoogleSearch(query);
            }
        });

        document.getElementById('googleSearchModal').addEventListener('hidden.bs.modal', function() {
            this.remove();
        });
    }

    async performGoogleSearch(query) {
        this.showTypingIndicator();

        try {
            const response = await this.callAPI('google-search/', { query });

            this.hideTypingIndicator();

            if (response.success) {
                let searchResults = `نتایج جستجوی گوگل برای "${query}":\n\n`;
                response.results.forEach((result, index) => {
                    searchResults += `${index + 1}. **${result.title}**\n`;
                    searchResults += `${result.snippet}\n`;
                    searchResults += `🔗 ${result.link}\n\n`;
                });

                this.addMessage('ai', searchResults);
                this.messageHistory.push({
                    role: 'user',
                    content: `جستجوی گوگل: ${query}`
                });
                this.messageHistory.push({
                    role: 'assistant',
                    content: searchResults
                });
                this.saveChatHistory();
            } else {
                this.showError(response.error || 'خطا در جستجوی گوگل');
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.showError('خطا در ارتباط با گوگل');
        }
    }

    copyToClipboard(text) {
        navigator.clipboard.writeText(text).then(() => {
            this.showNotification('متن کپی شد', 'success');
        }).catch(() => {
            // fallback
            const textArea = document.createElement('textarea');
            textArea.value = text;
            document.body.appendChild(textArea);
            textArea.select();
            document.execCommand('copy');
            document.body.removeChild(textArea);
            this.showNotification('متن کپی شد', 'success');
        });
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    getCurrentTime() {
        return new Date().toLocaleTimeString('fa-IR', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    showWelcomeMessage() {
        // پیام خوش آمدگویی در ابتدای چت
    }

    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + K: فوکوس روی ورودی
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                document.getElementById('messageInput').focus();
            }

            // Ctrl/Cmd + L: پاک کردن چت
            if ((e.ctrlKey || e.metaKey) && e.key === 'l') {
                e.preventDefault();
                this.clearChat();
            }

            // Escape: بستن مودال‌ها
            if (e.key === 'Escape') {
                const modals = document.querySelectorAll('.modal.show');
                modals.forEach(modal => {
                    bootstrap.Modal.getInstance(modal).hide();
                });
            }
        });
    }

    setupNotifications() {
        // درخواست اجازه اعلان
        if ('Notification' in window && Notification.permission === 'default') {
            Notification.requestPermission();
        }
    }

    setupMessageEditing() {
        // قابلیت drag & drop فایل‌ها
        const messages = document.getElementById('chatMessages');
        if (messages) {
            messages.addEventListener('dragover', (e) => {
                e.preventDefault();
                e.currentTarget.classList.add('drag-over');
            });

            messages.addEventListener('dragleave', (e) => {
                e.preventDefault();
                e.currentTarget.classList.remove('drag-over');
            });

            messages.addEventListener('drop', (e) => {
                e.preventDefault();
                e.currentTarget.classList.remove('drag-over');

                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    this.handleFileDrop(files);
                }
            });
        }
    }

    handleFileDrop(files) {
        // پردازش فایل‌های دراپ شده
        Array.from(files).forEach(file => {
            this.showNotification(`فایل "${file.name}" دریافت شد`, 'info');
            // اینجا می‌توان فایل را برای تحلیل ارسال کرد
        });
    }
}

// راه‌اندازی Armin AI
document.addEventListener('DOMContentLoaded', () => {
    window.arminAI = new ArminAI();
});

// توابع کمکی جهانی
function copyCode(button) {
    const codeBlock = button.closest('.code-block');
    const code = codeBlock.querySelector('code').textContent;
    navigator.clipboard.writeText(code).then(() => {
        button.innerHTML = '<i class="bi bi-check"></i> کپی شد';
        setTimeout(() => {
            button.innerHTML = '<i class="bi bi-clipboard"></i> کپی';
        }, 2000);
    });
}

// مدیریت خطاها
window.addEventListener('error', (e) => {
    console.error('JavaScript Error:', e.error);
    if (window.arminAI) {
        window.arminAI.showError('خطای جاوا اسکریپت رخ داده است');
    }
});

window.addEventListener('unhandledrejection', (e) => {
    console.error('Unhandled Promise Rejection:', e.reason);
    if (window.arminAI) {
        window.arminAI.showError('خطای غیرمنتظره رخ داده است');
    }
});
