// 聊天客户端功能模块
class ChatClient {
    constructor(socket, nickname, room) {
        this.socket = socket;
        this.nickname = nickname;
        this.room = room;
        this.isConnected = false;
        this.sseConnection = null;
        
        // DOM元素缓存
        this.elements = {
            chatMessages: document.getElementById('chat-messages'),
            messageInput: document.getElementById('message-input'),
            sendBtn: document.getElementById('send-btn'),
            logoutBtn: document.getElementById('logout-btn'),
            showEmojiBtn: document.getElementById('show-emoji'),
            emojiPicker: document.getElementById('emoji-picker'),
            emojiItems: document.querySelectorAll('.emoji-item'),
            showSidebarBtn: document.getElementById('show-sidebar'),
            sidebar: document.getElementById('sidebar'),
            onlineUsersContainer: document.getElementById('online-users-container'),
            onlineCount: document.getElementById('online-count'),
            historyBtn: document.getElementById('history-btn'),
            notification: document.getElementById('notification'),
            notificationMessage: document.getElementById('notification-message'),
            currentTime: document.getElementById('current-time'),
            commandHint: document.getElementById('command-hint'),
            functionButtons: document.querySelectorAll('.function-btn')
        };
        
        // 初始化事件监听
        this.initializeEventListeners();
        // 初始化socket事件处理
        this.initializeSocketHandlers();
    }
    
    // 初始化事件监听
    initializeEventListeners() {
        // 发送按钮点击事件
        this.elements.sendBtn.addEventListener('click', () => this.sendMessage());
        
        // 输入框回车事件
        this.elements.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
        
        // 退出按钮点击事件
        this.elements.logoutBtn.addEventListener('click', () => this.logout());
        
        // 表情按钮点击事件
        this.elements.showEmojiBtn.addEventListener('click', () => {
            this.elements.emojiPicker.classList.toggle('hidden');
        });
        
        // 表情选择事件
        this.elements.emojiItems.forEach(item => {
            item.addEventListener('click', () => {
                this.elements.messageInput.value += item.textContent;
                this.elements.messageInput.focus();
            });
        });
        
        // 侧边栏显示/隐藏事件
        this.elements.showSidebarBtn.addEventListener('click', () => {
            this.elements.sidebar.classList.toggle('hidden');
        });
        
        // 历史记录按钮点击事件
        this.elements.historyBtn.addEventListener('click', () => {
            this.requestHistory();
        });
        
        // 点击其他地方关闭emoji选择器
        document.addEventListener('click', (e) => {
            if (!this.elements.showEmojiBtn.contains(e.target) && 
                !this.elements.emojiPicker.contains(e.target)) {
                this.elements.emojiPicker.classList.add('hidden');
            }
        });
        
        // 功能按钮点击事件
        this.elements.functionButtons.forEach(button => {
            button.addEventListener('click', () => {
                const command = button.getAttribute('data-command');
                if (command) {
                    let inputValue = command;
                    let cursorPosition = command.length;
                    
                    // 对于@电影[]命令，将光标定位到中括号中间
                    if (command === '@电影[]') {
                        // 设置输入框内容为@电影[]，不添加额外空格
                        this.elements.messageInput.value = inputValue;
                        cursorPosition = 3; // 在@电影[后面，]前面
                    } else {
                        // 其他命令保持原逻辑，添加空格
                        this.elements.messageInput.value = command + ' ';
                        cursorPosition = this.elements.messageInput.value.length;
                    }
                    
                    // 设置光标位置并聚焦
                    this.elements.messageInput.focus();
                    this.elements.messageInput.setSelectionRange(cursorPosition, cursorPosition);
                }
            });
        });
    }
    
    // 初始化Socket事件处理
    initializeSocketHandlers() {
        // 连接成功
        this.socket.on('connect', () => {
            console.log('已连接到服务器');
            this.isConnected = true;
            
            // 加入聊天室
            this.socket.emit('join_room', {
                nickname: this.nickname,
                room: this.room
            });
            
            this.updateCurrentTime();
            
            // 尝试建立SSE连接以获取实时更新
            this.connectToSSE();
        });
        
        // 接收消息
        this.socket.on('message', (data) => {
            this.addMessage(data);
            
            // 如果不是自己的消息，显示通知
            if (data.type === 'user' && data.nickname !== this.nickname) {
                this.showNotification(`${data.nickname}: ${data.content}`);
            }
        });
        
        // 接收历史消息
        this.socket.on('history', (data) => {
            if (data.messages && data.messages.length > 0) {
                data.messages.forEach(msg => this.addMessage(msg));
            }
        });
        
        // 更新在线用户
        this.socket.on('update_users', (data) => {
            this.updateOnlineUsers(data.users);
        });
        
        // 历史记录响应
        this.socket.on('history_response', (data) => {
            this.showNotification(data.message);
        });
        
        // 连接断开
        this.socket.on('disconnect', () => {
            console.log('与服务器断开连接');
            this.isConnected = false;
            this.closeSSEConnection();
            this.showNotification('与服务器断开连接，请刷新页面重试');
        });
        
        // 连接错误
        this.socket.on('connect_error', (error) => {
            console.error('连接错误:', error);
            this.showNotification('连接服务器失败，请稍后重试');
        });
    }
    
    // 更新当前时间
    updateCurrentTime() {
        const now = new Date();
        const hours = now.getHours().toString().padStart(2, '0');
        const minutes = now.getMinutes().toString().padStart(2, '0');
        this.elements.currentTime.textContent = `今天 ${hours}:${minutes}`;
    }
    
    // 显示通知
    showNotification(message) {
        this.elements.notificationMessage.textContent = message;
        this.elements.notification.classList.remove('translate-x-full');
        
        setTimeout(() => {
            this.elements.notification.classList.add('translate-x-full');
        }, 3000);
    }
    
    // 添加消息到聊天区域
    addMessage(data) {
        const messageDiv = document.createElement('div');
        
        if (data.type === 'system') {
            // 系统消息
            messageDiv.className = 'flex justify-center';
            messageDiv.innerHTML = `
                <span class="text-xs bg-dark text-muted px-3 py-1 rounded-full">
                    ${data.content} (${data.time})
                </span>
            `;
        } else if (data.type === 'user') {
            // 用户消息
            const isMe = data.nickname === this.nickname;
            
            if (isMe) {
                // 自己的消息
                messageDiv.className = 'flex items-end justify-end space-x-3';
                messageDiv.innerHTML = `
                    <div class="max-w-[70%]">
                        <div class="flex justify-end items-center mb-1">
                            <span class="text-xs text-muted">${data.time}</span>
                            <span class="text-xs text-accent ml-2">我</span>
                        </div>
                        <div class="bg-accent rounded-t-lg rounded-bl-lg p-3">
                            <p class="text-sm">${this.formatMessageContent(data.content)}</p>
                        </div>
                        <span class="text-xs text-muted mt-1 inline-block">已发送</span>
                    </div>
                    <img src="https://ui-avatars.com/api/?name=${this.nickname}&background=0D8ABC&color=fff" alt="${this.nickname}" class="w-8 h-8 rounded-full object-cover">
                `;
            } else {
                // 他人的消息
                messageDiv.className = 'flex items-end space-x-3';
                messageDiv.innerHTML = `
                    <img src="https://ui-avatars.com/api/?name=${data.nickname}&background=1A3A5F&color=fff" alt="${data.nickname}" class="w-8 h-8 rounded-full object-cover">
                    <div class="max-w-[70%]">
                        <div class="flex items-center mb-1">
                            <span class="text-xs text-accent mr-2">${data.nickname}</span>
                            <span class="text-xs text-muted">${data.time}</span>
                        </div>
                        <div class="bg-card rounded-t-lg rounded-br-lg p-3">
                            <p class="text-sm">${this.formatMessageContent(data.content)}</p>
                        </div>
                    </div>
                `;
            }
        }
        
        this.elements.chatMessages.appendChild(messageDiv);
        
        // 为关闭按钮添加事件监听
        const closeButtons = messageDiv.querySelectorAll('.close-movie-btn');
        closeButtons.forEach(button => {
            button.addEventListener('click', () => {
                // 找到父容器并隐藏
                const movieContainer = button.closest('.movie-container');
                if (movieContainer) {
                    movieContainer.style.display = 'none';
                }
            });
        });
        
        // 滚动到底部
        this.elements.chatMessages.scrollTop = this.elements.chatMessages.scrollHeight;
    }
    
    // 格式化消息内容
    formatMessageContent(content) {
        // 检查是否包含音乐卡片或iframe代码
        if (content.includes('<div class="music-card"') || content.includes('<iframe')) {
            // 如果是音乐卡片或电影iframe代码，直接返回不转义
            return content;
        }
        
        // 处理@提及
        let formattedContent = content.replace(/@(\S+)/g, (match, p1) => {
            const specialMentions = ['成小理', '音乐一下', '电影', '天气', '新闻', '小视频'];
            if (specialMentions.includes(p1)) {
                return `<span class="text-accent font-medium">@${p1}</span>`;
            }
            return `<span class="text-accent">@${p1}</span>`;
        });
        
        // HTML转义，防止XSS攻击
        formattedContent = formattedContent
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
        
        return formattedContent;
    }
    
    // 更新在线用户列表
    updateOnlineUsers(users) {
        this.elements.onlineUsersContainer.innerHTML = '';
        this.elements.onlineCount.textContent = `${users.length}人在线`;
        
        users.forEach(user => {
            const userDiv = document.createElement('div');
            // 检查是否是当前用户
            const isCurrentUser = user === this.nickname;
            const userClass = isCurrentUser ? 'online-user-item current-user' : 'online-user-item';
            userDiv.className = userClass;
            userDiv.innerHTML = `
                <div class="relative">
                    <img src="https://ui-avatars.com/api/?name=${user}&background=1A3A5F&color=fff" alt="${user}" class="w-6 h-6 rounded-full object-cover">
                    <span class="absolute bottom-0 right-0 w-2 h-2 bg-success rounded-full border-2 border-dark"></span>
                </div>
                <span class="ml-2">${user}</span>
            `;
            this.elements.onlineUsersContainer.appendChild(userDiv);
        });
    }
    
    // 发送消息
    sendMessage() {
        const message = this.elements.messageInput.value.trim();
        if (!message || !this.isConnected) return;
        
        // 检查是否包含特殊@命令
        if (message.includes('@成小理') || 
            message.includes('@音乐一下') || 
            message.includes('@电影') || 
            message.includes('@天气') || 
            message.includes('@新闻') || 
            message.includes('@小视频')) {
            // 发送特殊命令消息
            this.socket.emit('special_command', {
                nickname: this.nickname,
                message: message,
                room: this.room
            });
            
            // 为@成小理命令添加特殊反馈
            if (message.includes('@成小理')) {
                this.elements.messageInput.value = '';
                this.elements.messageInput.placeholder = '成小理正在回复中...';
                setTimeout(() => {
                    this.elements.messageInput.placeholder = '输入消息...';
                }, 2000);
            } else {
                this.elements.messageInput.value = '';
            }
        } else {
            // 发送普通消息
            this.socket.emit('send_message', {
                nickname: this.nickname,
                message: message,
                room: this.room
            });
            this.elements.messageInput.value = '';
        }
    }
    
    // 建立SSE连接
    connectToSSE() {
        try {
            // 获取socket id（简化实现，实际项目中可能需要从服务器获取）
            const socketId = this.socket.id;
            
            if (socketId) {
                this.sseConnection = new EventSource(`/stream/${socketId}`);
                
                this.sseConnection.onmessage = (event) => {
                    try {
                        const data = JSON.parse(event.data);
                        if (data && data.type) {
                            this.addMessage(data);
                        }
                    } catch (e) {
                        console.error('处理SSE消息失败:', e);
                    }
                };
                
                this.sseConnection.addEventListener('heartbeat', () => {
                    // 心跳消息，保持连接活跃
                });
                
                this.sseConnection.onerror = (error) => {
                    console.error('SSE连接错误:', error);
                    // SSE连接错误时自动关闭，不需要手动重连
                    this.closeSSEConnection();
                };
            }
        } catch (e) {
            console.error('建立SSE连接失败:', e);
        }
    }
    
    // 关闭SSE连接
    closeSSEConnection() {
        if (this.sseConnection) {
            this.sseConnection.close();
            this.sseConnection = null;
        }
    }
    
    // 请求历史记录
    requestHistory() {
        if (this.isConnected) {
            this.socket.emit('get_history');
        } else {
            this.showNotification('无法获取历史记录，连接已断开');
        }
    }
    
    // 退出登录
    logout() {
        if (this.isConnected) {
            this.socket.disconnect();
        }
        this.closeSSEConnection();
        window.location.href = '/login';
    }
    
    // 错误处理
    handleError(error) {
        console.error('聊天客户端错误:', error);
        this.showNotification('发生错误，请刷新页面重试');
    }
}

// 当DOM加载完成后初始化聊天客户端
document.addEventListener('DOMContentLoaded', async () => {
    // 获取用户信息
    const nickname = document.getElementById('message-input') ? document.getElementById('message-input').getAttribute('data-nickname') : '{{ nickname }}';
    const room = 'general';
    
    // 获取当前服务器URL（从URL中解析或使用默认）
    let serverUrl = '';
    
    try {
        // 加载配置文件
        const response = await fetch('/config.json');
        const config = await response.json();
        
        // 获取当前页面的主机名，确定使用哪个服务器
        const currentHost = window.location.hostname;
        
        // 查找匹配的服务器配置
        let serverConfig = config.servers.find(server => {
            // 尝试从服务器URL中提取主机名进行匹配
            try {
                const serverUrlObj = new URL(server.url);
                return serverUrlObj.hostname === currentHost;
            } catch (e) {
                return false;
            }
        });
        
        // 如果找不到匹配的服务器配置，使用主服务器
        if (!serverConfig) {
            serverConfig = config.servers[0]; // 使用主服务器作为默认
        }
        
        serverUrl = serverConfig.url;
        console.log(`使用服务器: ${serverConfig.name}, URL: ${serverUrl}`);
    } catch (error) {
        console.error('加载服务器配置失败:', error);
        // 使用默认连接
        serverUrl = '';
    }
    
    // 初始化Socket.IO连接，使用正确的服务器URL
    const socket = io(serverUrl);
    
    // 创建聊天客户端实例
    try {
        const chatClient = new ChatClient(socket, nickname, room);
        // 暴露到全局，方便调试
        window.chatClient = chatClient;
    } catch (error) {
        console.error('初始化聊天客户端失败:', error);
        // 显示错误通知
        const notification = document.getElementById('notification');
        const notificationMessage = document.getElementById('notification-message');
        if (notification && notificationMessage) {
            notificationMessage.textContent = '聊天客户端初始化失败，请刷新页面重试';
            notification.classList.remove('translate-x-full');
            setTimeout(() => {
                notification.classList.add('translate-x-full');
            }, 3000);
        }
    }
});