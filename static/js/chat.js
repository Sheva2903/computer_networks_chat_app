// Chat Application Frontend
// This handles all UI interactions and communicates with the chat server

class ChatApp {
    constructor() {
        this.serverUrl = 'http://localhost:9000';
        this.username = null;
        this.peerPort = null;
        this.currentChannel = null;
        this.channels = new Set();
        this.peers = [];
        this.messagePollingInterval = null;
        
        this.initElements();
        this.attachEventListeners();
    }

    initElements() {
        // Screens
        this.loginScreen = document.getElementById('loginScreen');
        this.chatScreen = document.getElementById('chatScreen');
        
        // Login form
        this.loginForm = document.getElementById('loginForm');
        this.usernameInput = document.getElementById('username');
        this.passwordInput = document.getElementById('password');
        this.peerPortInput = document.getElementById('peerPort');
        this.loginError = document.getElementById('loginError');
        
        // Chat elements
        this.channelList = document.getElementById('channelList');
        this.userList = document.getElementById('userList');
        this.currentChannelHeader = document.getElementById('currentChannel');
        this.messageArea = document.getElementById('messageArea');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.broadcastBtn = document.getElementById('broadcastBtn');
        this.addChannelBtn = document.getElementById('addChannelBtn');
        this.logoutBtn = document.getElementById('logoutBtn');
        this.currentUserSpan = document.getElementById('currentUser');
        this.peerCountSpan = document.getElementById('peerCount');
        
        // Modal
        this.channelModal = document.getElementById('channelModal');
        this.channelNameInput = document.getElementById('channelNameInput');
        this.createChannelBtn = document.getElementById('createChannelBtn');
        this.cancelChannelBtn = document.getElementById('cancelChannelBtn');
    }

    attachEventListeners() {
        // Login
        this.loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        
        // Message sending
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.broadcastBtn.addEventListener('click', () => this.broadcastMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });
        
        // Channel management
        this.addChannelBtn.addEventListener('click', () => this.showChannelModal());
        this.createChannelBtn.addEventListener('click', () => this.createChannel());
        this.cancelChannelBtn.addEventListener('click', () => this.hideChannelModal());
        
        // Logout
        this.logoutBtn.addEventListener('click', () => this.logout());
    }

    async handleLogin(e) {
        e.preventDefault();
        
        const username = this.usernameInput.value;
        const password = this.passwordInput.value;
        const peerPort = this.peerPortInput.value;
        
        this.loginError.textContent = '';
        
        try {
            const response = await fetch(`${this.serverUrl}/login/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: `username=${username}&password=${password}`
            });
            
            const data = await response.json();
            
            if (data.status === 'success') {
                this.username = username;
                this.peerPort = peerPort;
                await this.registerPeer();
                this.showChatScreen();
                this.startPeriodicUpdates();
            } else {
                this.loginError.textContent = data.message || 'Login failed';
            }
        } catch (error) {
            console.error('Login error:', error);
            this.loginError.textContent = 'Cannot connect to server';
        }
    }

    async registerPeer() {
        try {
            const response = await fetch(`${this.serverUrl}/submit-info/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    username: this.username,
                    ip: 'localhost',
                    port: parseInt(this.peerPort)
                })
            });
            
            const data = await response.json();
            console.log('Peer registered:', data);
        } catch (error) {
            console.error('Peer registration error:', error);
        }
    }

    showChatScreen() {
        this.loginScreen.classList.remove('active');
        this.chatScreen.classList.add('active');
        this.currentUserSpan.textContent = this.username;
        
        // Enable broadcast even without channel
        this.messageInput.disabled = false;
        this.broadcastBtn.disabled = false;
        this.sendBtn.disabled = true;  // Disable until channel selected
        
        this.loadChannels();
        this.updatePeerList();
    }

    async loadChannels() {
        try {
            // Load user's joined channels
            const response = await fetch(`${this.serverUrl}/get-list/?username=${this.username}`);
            const data = await response.json();
            
            if (data.status === 'success') {
                this.channels = new Set(data.channels);
                this.renderChannels();
            }
            
            // Also check for new channels created by others
            const allResponse = await fetch(`${this.serverUrl}/all-channels/`);
            const allData = await allResponse.json();
            if (allData.status === 'success') {
                console.log('All available channels:', allData.channels);
            }
        } catch (error) {
            console.error('Load channels error:', error);
        }
    }

    renderChannels() {
        this.channelList.innerHTML = '';
        
        this.channels.forEach(channel => {
            const item = document.createElement('div');
            item.className = 'channel-item';
            const prefix = document.createElement('span');
            prefix.textContent = '# ';
            prefix.style.opacity = '0.7';
            prefix.style.fontWeight = 'bold';
            item.appendChild(prefix);
            item.appendChild(document.createTextNode(channel));
            item.onclick = () => this.selectChannel(channel);
            
            if (channel === this.currentChannel) {
                item.classList.add('active');
            }
            
            this.channelList.appendChild(item);
        });
    }
    
    renderUsers() {
        this.userList.innerHTML = '';
        
        this.peers.forEach(peer => {
            // Don't show self
            if (peer.username === this.username && peer.port === parseInt(this.peerPort)) {
                return;
            }
            
            const item = document.createElement('div');
            item.className = 'channel-item user';
            item.textContent = `${peer.username} (${peer.port})`;
            item.onclick = () => this.selectUser(peer);
            
            this.userList.appendChild(item);
        });
    }
    
    selectUser(peer) {
        // Switch to DM mode with this user
        this.currentChannel = null;
        this.currentChannelHeader.textContent = `DM: ${peer.username}`;
        this.renderChannels();
        this.messageInput.disabled = false;
        this.sendBtn.disabled = false;
        this.broadcastBtn.disabled = true;
        
        // Store selected peer for DM
        this.selectedPeer = peer;
        
        // Clear message area
        this.messageArea.innerHTML = '';
        this.addSystemMessage(`Direct message with ${peer.username}`);
    }

    selectChannel(channel) {
        this.currentChannel = channel;
        this.selectedPeer = null;  // Clear DM mode
        this.currentChannelHeader.textContent = '#' + channel;
        this.renderChannels();
        this.messageInput.disabled = false;
        this.sendBtn.disabled = false;
        this.broadcastBtn.disabled = false;
        
        // Clear message area
        this.messageArea.innerHTML = '';
        this.addSystemMessage(`Joined channel: ${channel}`);
    }

    showChannelModal() {
        this.channelModal.classList.add('active');
        this.channelNameInput.value = '';
        this.channelNameInput.focus();
    }

    hideChannelModal() {
        this.channelModal.classList.remove('active');
    }

    async createChannel() {
        const channelName = this.channelNameInput.value.trim();
        
        if (!channelName) {
            alert('Please enter a channel name');
            return;
        }
        
        try {
            const response = await fetch(`${this.serverUrl}/add-list/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    username: this.username,
                    channel: channelName
                })
            });
            
            const data = await response.json();
            
            if (data.status === 'success') {
                this.channels.add(channelName);
                this.renderChannels();
                this.hideChannelModal();
                this.selectChannel(channelName);
            } else {
                alert(data.message || 'Failed to create channel');
            }
        } catch (error) {
            console.error('Create channel error:', error);
            alert('Cannot connect to server');
        }
    }

    async updatePeerList() {
        try {
            const response = await fetch(`${this.serverUrl}/peers/`);
            const data = await response.json();
            
            if (data.status === 'success') {
                this.peers = data.peers;
                this.peerCountSpan.textContent = `${this.peers.length} peers online`;
                this.renderUsers();  // Update user list
            }
        } catch (error) {
            console.error('Update peers error:', error);
        }
    }

    async sendMessage() {
        const text = this.messageInput.value.trim();
        
        if (!text) {
            return;
        }
        
        // Check if in DM mode or channel mode
        if (this.selectedPeer) {
            // Direct message mode
            this.addMessage(this.username, text, 'sent');
            
            try {
                await fetch(`${this.serverUrl}/send-peer/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        from: this.username,
                        to_ip: this.selectedPeer.ip,
                        to_port: this.selectedPeer.port,
                        message: text
                    })
                });
            } catch (error) {
                console.error('Send DM error:', error);
            }
        } else if (this.currentChannel) {
            // Channel mode
            this.addMessage(this.username, text, 'sent');
            
            try {
                // In channel mode, broadcast to all peers in the channel
                const response = await fetch(`${this.serverUrl}/broadcast-peer/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        from: this.username,
                        message: text,
                        channel: this.currentChannel
                    })
                });
                
                const data = await response.json();
                console.log('Sent to channel, reached', data.peers?.length || 0, 'peers');
            } catch (error) {
                console.error('Send channel message error:', error);
            }
        }
        
        this.messageInput.value = '';
    }

    async broadcastMessage() {
        const text = this.messageInput.value.trim();
        
        if (!text) {
            return;
        }
        
        // Add broadcast message to UI
        this.addMessage(this.username, text, 'broadcast');
        
        // Use broadcast-peer API
        try {
            const response = await fetch(`${this.serverUrl}/broadcast-peer/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    from: this.username,
                    message: text,
                    channel: this.currentChannel
                })
            });
            
            const data = await response.json();
            console.log('Broadcast to', data.peers?.length || 0, 'peers');
        } catch (error) {
            console.error('Broadcast error:', error);
        }
        
        this.messageInput.value = '';
    }

    addMessage(sender, text, type = 'received') {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        
        const senderSpan = document.createElement('div');
        senderSpan.className = 'message-sender';
        senderSpan.textContent = sender;
        
        const textDiv = document.createElement('div');
        textDiv.className = 'message-text';
        textDiv.textContent = text;
        
        const timeSpan = document.createElement('div');
        timeSpan.className = 'message-time';
        timeSpan.textContent = new Date().toLocaleTimeString();
        
        messageDiv.appendChild(senderSpan);
        messageDiv.appendChild(textDiv);
        messageDiv.appendChild(timeSpan);
        
        // Messages are immutable - no edit/delete buttons
        
        this.messageArea.appendChild(messageDiv);
        this.messageArea.scrollTop = this.messageArea.scrollHeight;
        
        // Notification: Show browser notification for new messages
        if (type === 'received' && document.hidden) {
            this.showNotification(sender, text);
        }
    }
    
    showNotification(sender, text) {
        // Browser notification for new messages (Task 2C requirement)
        if ('Notification' in window && Notification.permission === 'granted') {
            new Notification(`New message from ${sender}`, {
                body: text,
                icon: '/images/chat-icon.png'
            });
        } else if ('Notification' in window && Notification.permission !== 'denied') {
            Notification.requestPermission().then(permission => {
                if (permission === 'granted') {
                    new Notification(`New message from ${sender}`, {
                        body: text
                    });
                }
            });
        }
    }

    addSystemMessage(text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'welcome-message';
        messageDiv.textContent = text;
        this.messageArea.appendChild(messageDiv);
    }

    startPeriodicUpdates() {
        // Update peer list and reload channels every 5 seconds
        this.messagePollingInterval = setInterval(() => {
            this.updatePeerList();
            this.loadChannels();  // Refresh channels to see new ones
        }, 5000);
    }
    
    async connectToPeer(peerIp, peerPort) {
        try {
            const response = await fetch(`${this.serverUrl}/connect-peer/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    from_username: this.username,
                    to_ip: peerIp,
                    to_port: peerPort
                })
            });
            
            const data = await response.json();
            if (data.status === 'success') {
                console.log('Connected to peer:', peerIp, peerPort);
                return true;
            }
        } catch (error) {
            console.error('Connect peer error:', error);
        }
        return false;
    }

    logout() {
        if (this.messagePollingInterval) {
            clearInterval(this.messagePollingInterval);
        }
        
        this.username = null;
        this.peerPort = null;
        this.currentChannel = null;
        this.channels.clear();
        
        this.chatScreen.classList.remove('active');
        this.loginScreen.classList.add('active');
        
        this.usernameInput.value = '';
        this.passwordInput.value = '';
    }
}

// Initialize the chat app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});
