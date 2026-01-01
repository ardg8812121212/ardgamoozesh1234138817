/**
 * Armin AI Expert Assistant JavaScript
 * Specialized expert tutoring functionality
 */

class ExpertChat {
    constructor(expertType, expertColor) {
        this.expertType = expertType;
        this.expertColor = expertColor;
        this.messageHistory = [];
        this.isProcessing = false;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupAutoResize();
        this.loadSavedChat();
    }

    setupEventListeners() {
        const messageInput = document.getElementById('expertMessageInput');
        const sendButton = document.getElementById('expertSendButton');
        const clearBtn = document.getElementById('clearExpertChat');
        const exportBtn = document.getElementById('exportExpertChat');

        // Send message on Enter
        messageInput?.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Update send button state
        messageInput?.addEventListener('input', () => {
            sendButton.disabled = !messageInput.value.trim();
            this.updateCharCount();
        });

        // Send button click
        sendButton?.addEventListener('click', () => this.sendMessage());

        // Clear chat
        clearBtn?.addEventListener('click', () => this.clearChat());

        // Export chat
        exportBtn?.addEventListener('click', () => this.exportChat());

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                e.preventDefault();
                this.sendMessage();
            }
        });
    }

    setupAutoResize() {
        const textarea = document.getElementById('expertMessageInput');
        if (textarea) {
            textarea.addEventListener('input', function() {
                this.style.height = 'auto';
                this.style.height = Math.min(this.scrollHeight, 120) + 'px';
            });
        }
    }

    updateCharCount() {
        const input = document.getElementById('expertMessageInput');
        const maxLength = input?.getAttribute('maxlength') || 2000;
        const currentLength = input?.value.length || 0;
        const remaining = maxLength - currentLength;

        // You can add a character counter display here if needed
    }

    async sendMessage() {
        const messageInput = document.getElementById('expertMessageInput');
        const message = messageInput.value.trim();

        if (!message || this.isProcessing) return;

        // Add user message
        this.addMessage('user', message);

        // Clear input
        messageInput.value = '';
        document.getElementById('expertSendButton').disabled = true;

        // Show typing indicator
        this.showTypingIndicator();

        // Reset height
        messageInput.style.height = 'auto';

        this.isProcessing = true;

        try {
            const response = await this.callExpertAPI(message);

            this.hideTypingIndicator();

            if (response.success) {
                this.addMessage('expert', response.response, {
                    steps: response.steps,
                    educational_content: response.educational_content,
                    expert_type: this.expertType
                });

                // Save to history
                this.messageHistory.push({
                    role: 'user',
                    content: message
                });
                this.messageHistory.push({
                    role: 'expert',
                    content: response.response
                });

                this.saveChatHistory();

                // Show steps if available and requested
                if (response.steps && document.getElementById('expertShowSteps')?.checked) {
                    setTimeout(() => this.showStepsModal(response.steps), 500);
                }

                // Show educational content if available
                if (response.educational_content) {
                    setTimeout(() => this.showEducationalContent(response.educational_content), 1000);
                }

            } else {
                this.showError(response.error || 'خطا در دریافت پاسخ');
            }

        } catch (error) {
            this.hideTypingIndicator();
            this.showError('خطا در ارتباط با سرور متخصص');
            console.error('Expert chat error:', error);
        } finally {
            this.isProcessing = false;
        }
    }

    async callExpertAPI(message) {
        const showSteps = document.getElementById('expertShowSteps')?.checked || false;

        return await fetch('/expert-assistant/api/chat/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': this.getCSRFToken()
            },
            body: JSON.stringify({
                expert_type: this.expertType,
                message: message,
                context: this.messageHistory.slice(-10),
                show_steps: showSteps
            })
        }).then(response => response.json());
    }

    addMessage(type, content, metadata = {}) {
        const messagesContainer = document.getElementById('expertChatMessages');
        if (!messagesContainer) return;

        const messageWrapper = document.createElement('div');
        messageWrapper.className = `message-wrapper ${type}-message fade-in`;

        const isUser = type === 'user';
        const avatarIcon = isUser ? 'bi-person-circle' : 'bi-robot';
        const authorName = isUser ? 'شما' : this.getExpertDisplayName();
        const avatarStyle = isUser ? '' : `style="background: ${this.expertColor}; color: white;"`;

        messageWrapper.innerHTML = `
            <div class="message-avatar" ${avatarStyle}>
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

        // Attach action handlers
        this.attachMessageActions(messageWrapper, type, content, metadata);
    }

    getExpertDisplayName() {
        const names = {
            'math': 'استاد ریاضی فرازمینی',
            'physics': 'استاد فیزیک فرازمینی',
            'chemistry': 'استاد شیمی فرازمینی',
            'programming': 'استاد برنامه‌نویسی فرازمینی',
            'life_coaching': 'مربی زندگی فرازمینی'
        };
        return names[this.expertType] || 'استاد متخصص';
    }

    formatMessage(content) {
        // Format the message content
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

            if (metadata.educational_content) {
                actions += `
                    <button class="btn btn-sm btn-outline-info content-btn">
                        <i class="bi bi-book"></i> محتوای آموزشی
                    </button>
                `;
            }

            actions += `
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
            const contentBtn = messageWrapper.querySelector('.content-btn');
            const copyBtn = messageWrapper.querySelector('.copy-btn');

            showStepsBtn?.addEventListener('click', () => {
                this.showStepsModal(metadata.steps);
            });

            contentBtn?.addEventListener('click', () => {
                this.showEducationalContent(metadata.educational_content);
            });

            copyBtn?.addEventListener('click', () => {
                this.copyToClipboard(content);
            });
        }
    }

    showStepsModal(steps) {
        if (!steps || !Array.isArray(steps)) return;

        const modal = document.getElementById('expertStepsModal');
        const content = document.getElementById('expertStepsContent');

        content.innerHTML = `
            <div class="steps-container">
                ${steps.map((step, index) => `
                    <div class="step-item d-flex align-items-start mb-3 p-3 border rounded">
                        <div class="step-number badge bg-primary me-3 mt-1">${index + 1}</div>
                        <div class="step-content flex-grow-1">
                            <div class="step-text">${step}</div>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;

        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
    }

    showEducationalContent(content) {
        if (!content) return;

        const modal = document.getElementById('expertContentModal');
        const display = document.getElementById('expertContentDisplay');

        let html = '';

        if (content.formulas && content.formulas.length > 0) {
            html += `
                <div class="content-section mb-4">
                    <h6 class="text-primary mb-3">
                        <i class="bi bi-calculator"></i> فرمول‌های مهم
                    </h6>
                    <div class="formulas-list">
                        ${content.formulas.map(formula => `
                            <div class="formula-item p-2 bg-light rounded mb-2">
                                <code>${formula}</code>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        }

        if (content.tips && content.tips.length > 0) {
            html += `
                <div class="content-section mb-4">
                    <h6 class="text-success mb-3">
                        <i class="bi bi-lightbulb"></i> نکات مفید
                    </h6>
                    <div class="tips-list">
                        ${content.tips.map(tip => `
                            <div class="tip-item p-2 border rounded mb-2">
                                <i class="bi bi-check-circle text-success me-2"></i>
                                ${tip}
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        }

        if (content.code_examples && content.code_examples.length > 0) {
            html += `
                <div class="content-section mb-4">
                    <h6 class="text-warning mb-3">
                        <i class="bi bi-code-slash"></i> مثال‌های کد
                    </h6>
                    <div class="code-examples">
                        ${content.code_examples.map(example => `
                            <div class="code-example mb-3">
                                <pre><code>${this.escapeHtml(example)}</code></pre>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        }

        if (content.best_practices && content.best_practices.length > 0) {
            html += `
                <div class="content-section">
                    <h6 class="text-info mb-3">
                        <i class="bi bi-star"></i> بهترین روش‌ها
                    </h6>
                    <div class="practices-list">
                        ${content.best_practices.map(practice => `
                            <div class="practice-item p-2 border rounded mb-2">
                                <i class="bi bi-star-fill text-warning me-2"></i>
                                ${practice}
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        }

        display.innerHTML = html || '<p class="text-muted">هیچ محتوای آموزشی اضافی موجود نیست.</p>';

        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
    }

    showEditModal(messageWrapper, currentContent) {
        // Create edit modal
        const modalHtml = `
            <div class="modal fade" id="editExpertModal" tabindex="-1">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">ویرایش پیام</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <textarea class="form-control" id="editExpertMessageInput" rows="4">${currentContent}</textarea>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">انصراف</button>
                            <button type="button" class="btn btn-primary" id="saveExpertEdit">ذخیره تغییرات</button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('editExpertModal'));
        modal.show();

        document.getElementById('saveExpertEdit').addEventListener('click', () => {
            const newContent = document.getElementById('editExpertMessageInput').value.trim();
            if (newContent && newContent !== currentContent) {
                // Update message in UI
                const messageBody = messageWrapper.querySelector('.message-body');
                messageBody.innerHTML = this.formatMessage(newContent);

                // Send updated message
                this.sendMessage(newContent, true, messageWrapper.id);
            }
            modal.hide();
            document.getElementById('editExpertModal').remove();
        });

        document.getElementById('editExpertModal').addEventListener('hidden.bs.modal', function() {
            this.remove();
        });
    }

    showTypingIndicator() {
        const indicator = document.getElementById('expertTypingIndicator');
        if (indicator) indicator.style.display = 'flex';
    }

    hideTypingIndicator() {
        const indicator = document.getElementById('expertTypingIndicator');
        if (indicator) indicator.style.display = 'none';
    }

    scrollToBottom() {
        const messages = document.getElementById('expertChatMessages');
        if (messages) {
            messages.scrollTo({
                top: messages.scrollHeight,
                behavior: 'smooth'
            });
        }
    }

    clearChat() {
        if (confirm('آیا مطمئن هستید که می‌خواهید چت را پاک کنید؟')) {
            document.getElementById('expertChatMessages').innerHTML = '';
            this.messageHistory = [];
            localStorage.removeItem(`expertChat_${this.expertType}`);
            window.arminAI.showNotification('چت پاک شد', 'success');
        }
    }

    exportChat() {
        const chatContent = this.messageHistory.map(msg => {
            const role = msg.role === 'user' ? 'شما' : this.getExpertDisplayName();
            return `${role}: ${msg.content}`;
        }).join('\n\n');

        const blob = new Blob([chatContent], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `expert-chat-${this.expertType}-${new Date().toISOString().split('T')[0]}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        window.arminAI.showNotification('چت ذخیره شد', 'success');
    }

    loadSavedChat() {
        try {
            const saved = localStorage.getItem(`expertChat_${this.expertType}`);
            if (saved) {
                this.messageHistory = JSON.parse(saved);
                // Load last 10 messages
                this.messageHistory.slice(-10).forEach(msg => {
                    this.addMessage(msg.role === 'user' ? 'user' : 'expert', msg.content);
                });
            }
        } catch (error) {
            console.error('Error loading expert chat:', error);
        }
    }

    saveChatHistory() {
        try {
            localStorage.setItem(`expertChat_${this.expertType}`, JSON.stringify(this.messageHistory));
        } catch (error) {
            console.error('Error saving expert chat:', error);
        }
    }

    copyToClipboard(text) {
        navigator.clipboard.writeText(text).then(() => {
            window.arminAI.showNotification('متن کپی شد', 'success');
        }).catch(() => {
            // Fallback
            const textArea = document.createElement('textarea');
            textArea.value = text;
            document.body.appendChild(textArea);
            textArea.select();
            document.execCommand('copy');
            document.body.removeChild(textArea);
            window.arminAI.showNotification('متن کپی شد', 'success');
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

    getCSRFToken() {
        const token = document.querySelector('[name=csrfmiddlewaretoken]');
        return token ? token.value : '';
    }

    showError(message) {
        if (window.arminAI && window.arminAI.showNotification) {
            window.arminAI.showNotification(message, 'error');
        } else {
            alert(message);
        }
    }
}

// Global function for copying code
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
