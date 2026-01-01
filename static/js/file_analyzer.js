/**
 * Armin AI File Analyzer JavaScript
 * File upload, analysis, and chat functionality
 */

class FileAnalyzer {
    constructor() {
        this.currentFile = null;
        this.isAnalyzing = false;
        this.init();
    }

    init() {
        this.setupFileUpload();
        this.setupDragAndDrop();
        this.setupAnalysis();
        this.setupChat();
    }

    setupFileUpload() {
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');
        const selectFileBtn = document.getElementById('selectFileBtn');

        // کلیک روی دکمه انتخاب فایل
        selectFileBtn?.addEventListener('click', () => {
            fileInput?.click();
        });

        // کلیک روی ناحیه آپلود
        uploadArea?.addEventListener('click', () => {
            fileInput?.click();
        });

        // تغییر فایل انتخاب شده
        fileInput?.addEventListener('change', (e) => {
            const files = e.target.files;
            if (files.length > 0) {
                this.handleFileSelection(files[0]);
            }
        });
    }

    setupDragAndDrop() {
        const uploadArea = document.getElementById('uploadArea');

        uploadArea?.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea?.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });

        uploadArea?.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');

            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.handleFileSelection(files[0]);
            }
        });
    }

    handleFileSelection(file) {
        if (this.validateFile(file)) {
            this.currentFile = file;
            this.showUploadPreview(file);
            this.uploadFile(file);
        }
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
            this.showError(`نوع فایل "${file.name}" پشتیبانی نمی‌شود`);
            return false;
        }

        if (file.size > maxSize) {
            this.showError(`حجم فایل "${file.name}" بسیار بزرگ است (حداکثر ۱۰ مگابایت)`);
            return false;
        }

        return true;
    }

    showUploadPreview(file) {
        const uploadArea = document.getElementById('uploadArea');
        const fileSize = this.formatFileSize(file.size);
        const fileIcon = this.getFileIcon(file.type);

        uploadArea.innerHTML = `
            <div class="upload-preview">
                <div class="file-icon mb-3">
                    <i class="bi ${fileIcon} display-1 text-success"></i>
                </div>
                <h5 class="file-name">${file.name}</h5>
                <p class="file-size text-muted">${fileSize}</p>
                <div class="upload-status">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">در حال آپلود...</span>
                    </div>
                    <p class="mt-2">در حال آپلود و پردازش...</p>
                </div>
            </div>
        `;

        uploadArea.classList.add('upload-processing');
    }

    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('csrfmiddlewaretoken', this.getCSRFToken());

        try {
            const response = await fetch('/file-analyzer/upload/', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok && result.success) {
                window.location.href = result.redirect_url || `/file-analyzer/analyze/${result.file_id}/`;
            } else {
                this.showError(result.error || 'خطا در آپلود فایل');
                this.resetUploadArea();
            }
        } catch (error) {
            this.showError('خطا در اتصال به سرور');
            this.resetUploadArea();
            console.error('Upload error:', error);
        }
    }

    resetUploadArea() {
        const uploadArea = document.getElementById('uploadArea');
        uploadArea.innerHTML = `
            <div class="upload-content text-center">
                <div class="upload-icon mb-3">
                    <i class="bi bi-cloud-upload display-1 text-primary"></i>
                </div>
                <h5>فایل خود را اینجا بکشید یا کلیک کنید</h5>
                <p class="text-muted">پشتیبانی از فرمت‌های PDF، Word، Excel، PowerPoint، CSV، JSON</p>
                <button class="btn btn-primary btn-lg" id="selectFileBtn">
                    <i class="bi bi-folder"></i> انتخاب فایل
                </button>
            </div>
        `;
        uploadArea.classList.remove('upload-processing');

        // Re-attach event listeners
        this.setupFileUpload();
    }

    setupAnalysis() {
        const analyzeBtn = document.getElementById('analyzeBtn');
        const questionInput = document.getElementById('questionInput');

        analyzeBtn?.addEventListener('click', () => {
            this.performAnalysis();
        });

        questionInput?.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.performAnalysis();
            }
        });
    }

    async performAnalysis() {
        const questionInput = document.getElementById('questionInput');
        const question = questionInput.value.trim();
        const fileId = document.getElementById('fileId')?.value;

        if (!question) {
            this.showError('لطفاً سوال خود را وارد کنید');
            return;
        }

        if (!fileId) {
            this.showError('شناسه فایل یافت نشد');
            return;
        }

        if (this.isAnalyzing) return;

        this.isAnalyzing = true;
        this.showAnalysisLoading();

        try {
            const response = await fetch('/file-analyzer/api/analyze/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCSRFToken()
                },
                body: JSON.stringify({
                    file_id: fileId,
                    question: question
                })
            });

            const result = await response.json();

            this.hideAnalysisLoading();

            if (result.success) {
                this.addAnalysisResult(question, result.analysis, result.processing_time);
                questionInput.value = '';
            } else {
                this.showError(result.error || 'خطا در تحلیل فایل');
            }

        } catch (error) {
            this.hideAnalysisLoading();
            this.showError('خطا در اتصال به سرور');
            console.error('Analysis error:', error);
        } finally {
            this.isAnalyzing = false;
        }
    }

    showAnalysisLoading() {
        const analyzeBtn = document.getElementById('analyzeBtn');
        if (analyzeBtn) {
            analyzeBtn.disabled = true;
            analyzeBtn.innerHTML = '<i class="bi bi-arrow-repeat spinning"></i> در حال تحلیل...';
        }
    }

    hideAnalysisLoading() {
        const analyzeBtn = document.getElementById('analyzeBtn');
        if (analyzeBtn) {
            analyzeBtn.disabled = false;
            analyzeBtn.innerHTML = '<i class="bi bi-search"></i> تحلیل';
        }
    }

    addAnalysisResult(question, analysis, processingTime) {
        const resultsContainer = document.getElementById('analysisResults');
        if (!resultsContainer) return;

        const resultDiv = document.createElement('div');
        resultDiv.className = 'analysis-result mb-4 p-4 border rounded fade-in';

        resultDiv.innerHTML = `
            <div class="question-section mb-3">
                <h6 class="text-primary">
                    <i class="bi bi-question-circle"></i> سوال شما:
                </h6>
                <p class="mb-0">${question}</p>
            </div>

            <div class="answer-section">
                <h6 class="text-success">
                    <i class="bi bi-robot"></i> پاسخ Armin AI:
                </h6>
                <div class="analysis-content">${this.formatAnalysisContent(analysis)}</div>
                <div class="analysis-meta mt-3 pt-3 border-top">
                    <small class="text-muted">
                        <i class="bi bi-clock"></i> زمان پردازش: ${processingTime} ثانیه
                        <span class="ms-3">
                            <i class="bi bi-calendar"></i> ${new Date().toLocaleString('fa-IR')}
                        </span>
                    </small>
                </div>
            </div>
        `;

        resultsContainer.insertBefore(resultDiv, resultsContainer.firstChild);

        // اسکرول به نتیجه جدید
        resultDiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    formatAnalysisContent(content) {
        // فرمت‌بندی محتوای تحلیل
        return content
            .replace(/\n/g, '<br>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>');
    }

    setupChat() {
        const chatBtn = document.getElementById('sendChatBtn');
        const chatInput = document.getElementById('chatInput');

        chatBtn?.addEventListener('click', () => {
            this.sendChatMessage();
        });

        chatInput?.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendChatMessage();
            }
        });
    }

    async sendChatMessage() {
        const chatInput = document.getElementById('chatInput');
        const message = chatInput.value.trim();
        const fileId = document.getElementById('chatFileId')?.value;

        if (!message) {
            this.showError('لطفاً پیام خود را وارد کنید');
            return;
        }

        if (!fileId) {
            this.showError('شناسه فایل یافت نشد');
            return;
        }

        // نمایش پیام کاربر
        this.addChatMessage('user', message);
        chatInput.value = '';

        // نمایش نشانگر تایپ
        this.showChatTyping();

        try {
            const response = await fetch('/file-analyzer/api/chat/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCSRFToken()
                },
                body: JSON.stringify({
                    file_id: fileId,
                    message: message,
                    context: this.getChatContext()
                })
            });

            const result = await response.json();

            this.hideChatTyping();

            if (result.success) {
                this.addChatMessage('ai', result.response);
            } else {
                this.showError(result.error || 'خطا در چت با فایل');
            }

        } catch (error) {
            this.hideChatTyping();
            this.showError('خطا در اتصال به سرور');
            console.error('Chat error:', error);
        }
    }

    addChatMessage(type, content) {
        const chatMessages = document.getElementById('chatMessages');
        if (!chatMessages) return;

        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${type}-message mb-3 fade-in`;

        const avatar = type === 'ai' ? 'bi-robot' : 'bi-person-circle';
        const sender = type === 'ai' ? 'Armin AI' : 'شما';

        messageDiv.innerHTML = `
            <div class="d-flex">
                <div class="chat-avatar me-3">
                    <i class="bi ${avatar}"></i>
                </div>
                <div class="chat-content flex-grow-1">
                    <div class="chat-header mb-2">
                        <span class="fw-bold">${sender}</span>
                        <small class="text-muted">${this.getCurrentTime()}</small>
                    </div>
                    <div class="chat-body">
                        ${this.formatChatContent(content)}
                    </div>
                </div>
            </div>
        `;

        chatMessages.appendChild(messageDiv);
        this.scrollToBottom(chatMessages);
    }

    showChatTyping() {
        const chatMessages = document.getElementById('chatMessages');
        if (!chatMessages) return;

        const typingDiv = document.createElement('div');
        typingDiv.className = 'chat-message ai-message typing-message';
        typingDiv.id = 'chatTyping';
        typingDiv.innerHTML = `
            <div class="d-flex">
                <div class="chat-avatar me-3">
                    <i class="bi bi-robot"></i>
                </div>
                <div class="chat-content flex-grow-1">
                    <div class="chat-typing">
                        <div class="typing-dots">
                            <span></span>
                            <span></span>
                            <span></span>
                        </div>
                        <span>Armin AI در حال تایپ است...</span>
                    </div>
                </div>
            </div>
        `;

        chatMessages.appendChild(typingDiv);
        this.scrollToBottom(chatMessages);
    }

    hideChatTyping() {
        const typingDiv = document.getElementById('chatTyping');
        if (typingDiv) {
            typingDiv.remove();
        }
    }

    getChatContext() {
        // دریافت ۵ پیام اخیر برای زمینه
        const messages = document.querySelectorAll('.chat-message');
        const context = [];

        for (let i = Math.max(0, messages.length - 5); i < messages.length; i++) {
            const message = messages[i];
            const isUser = message.classList.contains('user-message');
            const content = message.querySelector('.chat-body').textContent;

            context.push({
                role: isUser ? 'user' : 'assistant',
                content: content
            });
        }

        return context;
    }

    formatChatContent(content) {
        return content
            .replace(/\n/g, '<br>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>');
    }

    scrollToBottom(container) {
        container.scrollTo({
            top: container.scrollHeight,
            behavior: 'smooth'
        });
    }

    getFileIcon(mimeType) {
        const icons = {
            'application/pdf': 'bi-file-earmark-pdf',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'bi-file-earmark-word',
            'application/msword': 'bi-file-earmark-word',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'bi-file-earmark-excel',
            'application/vnd.ms-excel': 'bi-file-earmark-excel',
            'application/vnd.openxmlformats-officedocument.presentationml.presentation': 'bi-file-earmark-ppt',
            'application/vnd.ms-powerpoint': 'bi-file-earmark-ppt',
            'text/csv': 'bi-file-earmark-spreadsheet',
            'application/json': 'bi-file-earmark-code',
            'text/plain': 'bi-file-earmark-text',
            'image/png': 'bi-file-earmark-image',
            'image/jpeg': 'bi-file-earmark-image',
            'image/gif': 'bi-file-earmark-image'
        };
        return icons[mimeType] || 'bi-file-earmark';
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    getCurrentTime() {
        return new Date().toLocaleTimeString('fa-IR', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    getCSRFToken() {
        const token = document.querySelector('[name=csrfmiddlewaretoken]');
        return token ? token.value : '';
    }

    showError(message) {
        // استفاده از سیستم اعلان سراسری
        if (window.arminAI && window.arminAI.showNotification) {
            window.arminAI.showNotification(message, 'error');
        } else {
            alert(message);
        }
    }
}

// راه‌اندازی تحلیل‌گر فایل
document.addEventListener('DOMContentLoaded', () => {
    window.fileAnalyzer = new FileAnalyzer();
});

// قابلیت syntax highlighting برای کد در تحلیل
document.addEventListener('DOMContentLoaded', () => {
    if (typeof Prism !== 'undefined') {
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('copy-code-btn')) {
                const codeBlock = e.target.closest('.code-block');
                const code = codeBlock.querySelector('code').textContent;
                navigator.clipboard.writeText(code).then(() => {
                    e.target.textContent = 'کپی شد!';
                    setTimeout(() => {
                        e.target.textContent = 'کپی';
                    }, 2000);
                });
            }
        });
    }
});
