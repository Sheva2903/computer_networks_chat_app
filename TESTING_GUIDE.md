# Chat Application Testing Guide

## ✅ Task 2C Requirements Coverage

### 1. **Channel listing** ✓
- Users can view channels they've joined
- Left sidebar shows all user's channels
- API: `GET /get-list/?username=<username>`

### 2. **Message display** ✓
- Each channel has a scrollable message window
- Main content area with auto-scroll
- Messages show sender, text, and timestamp

### 3. **Message submission** ✓
- UI has text input field
- "Send" button for channel messages
- "Broadcast to All" button for P2P broadcast
- Enter key support

### 4. **No edit/delete** ✓
- Messages are immutable once sent
- No edit/delete buttons on messages
- Messages are display-only

### 5. **Notification system** ✓
- Browser notifications when new messages arrive
- Visual notification for background messages
- Permission request on first use

### 6. **Access control** (Optional)
- Basic authentication via login
- Cookie-based session management

---

## 🚀 How to Test

### Step 1: Start the Chat Server

```bash
cd /home/sheva/hcmut/sem_251/computer_network/prj_01/CO3094-weaprous
python3 start_chatserver.py --port 9000
```

Expected output:
```
============================================================
WeApRous Chat Server
============================================================
Web UI: http://0.0.0.0:9000/

API Endpoints:
  POST /login/         - Authenticate and get cookie
  POST /submit-info/   - Register peer IP:port
  POST /remove-peer/   - Unregister peer on quit
  GET  /peers/         - List online peers
  POST /add-list/      - Create/join channel
  GET  /get-list/      - List user's channels
  POST /connect-peer/  - Connect to specific peer
  POST /send-peer/     - Send message to peer
  POST /broadcast-peer/ - Broadcast to all peers
============================================================
```

### Step 2: Open Web UI

Open browser: **http://localhost:9000/**

You should see:
- Login screen with username, password, and peer port fields
- Clean gradient background

### Step 3: Login

Use default credentials:
- **Username**: `admin`
- **Password**: `password`
- **Peer Port**: `9001` (or any available port)

Click "Login"

### Step 4: Test Channel Management

1. **Create/Join Channel**:
   - Click the "+" button in sidebar
   - Enter channel name (e.g., "general", "random")
   - Click "Join"

2. **View Channels**:
   - All joined channels appear in left sidebar
   - Click a channel to switch to it
   - Active channel is highlighted

### Step 5: Test Messaging

1. **Send Message**:
   - Select a channel
   - Type message in input field
   - Press Enter or click "Send"
   - Message appears in scrollable window
   - Shows your username, text, and timestamp

2. **Broadcast Message**:
   - Type message
   - Click "Broadcast to All"
   - Message appears in orange (broadcast style)
   - Sends to all connected peers

### Step 6: Test Notifications

1. Switch to another browser tab
2. Have another user send you a message
3. Browser notification should appear (if permissions granted)

### Step 7: Test Multiple Users (Optional)

Open another browser window (incognito mode):
1. Login with same credentials but different port (e.g., 9002)
2. Both users should see each other in peer list
3. Test sending messages between them

---

## 📋 API Endpoints Testing

### Using Terminal/curl

```bash
# 1. Login
curl -X POST http://localhost:9000/login/ \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=password"

# 2. Register Peer
curl -X POST http://localhost:9000/submit-info/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","ip":"127.0.0.1","port":9001}'

# 3. List Peers
curl http://localhost:9000/peers/

# 4. Create Channel
curl -X POST http://localhost:9000/add-list/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","channel":"general"}'

# 5. List Channels
curl "http://localhost:9000/get-list/?username=admin"

# 6. Connect to Peer
curl -X POST http://localhost:9000/connect-peer/ \
  -H "Content-Type: application/json" \
  -d '{"from_username":"admin","to_ip":"127.0.0.1","to_port":9002}'

# 7. Send Message
curl -X POST http://localhost:9000/send-peer/ \
  -H "Content-Type: application/json" \
  -d '{"from":"admin","to_ip":"127.0.0.1","to_port":9002,"message":"hello"}'

# 8. Broadcast
curl -X POST http://localhost:9000/broadcast-peer/ \
  -H "Content-Type: application/json" \
  -d '{"from":"admin","message":"hello all"}'
```

---

## 🎯 Task 2 Completion Checklist

### Task 2A: Initialization ✅
- [x] Peer registration (`/submit-info/`)
- [x] Tracker update (server maintains peer list)
- [x] Peer discovery (`/peers/`)
- [x] Connection setup (`/connect-peer/`)

### Task 2B: Peer Chatting ✅
- [x] Broadcast connection (`/broadcast-peer/`)
- [x] Direct peer communication (`/send-peer/`)

### Task 2C: Channel Management ✅
- [x] Channel listing (sidebar UI + `/get-list/`)
- [x] Message display (scrollable window)
- [x] Message submission (text input + buttons)
- [x] No edit/delete (immutable messages)
- [x] Notification system (browser notifications)
- [x] Access control (login + cookies)

### Task Requirements ✅
- [x] Client-server programming (HTTP server + client)
- [x] Protocol design (RESTful APIs)
- [x] All required API endpoints implemented
- [x] Concurrency (threading in server)
- [x] Error handling (try-catch blocks)

---

## 🐛 Known Limitations

1. **P2P Implementation**: Current version uses server coordination. Full P2P socket communication between peers is implemented in the terminal client (`start_chatpeer.py`) but not fully integrated into the web UI.

2. **Message Persistence**: Messages are not stored in a database. They only exist in the current session.

3. **Scalability**: In-memory storage (no database) limits scalability.

---

## 📝 Files Overview

- **Server**: `daemon/chatserver.py` - Unified chat server with all APIs
- **Web UI**: `www/chat.html`, `static/css/chat.css`, `static/js/chat.js`
- **Terminal Client**: `daemon/chatpeer.py`, `start_chatpeer.py` - Full P2P implementation
- **Entry Points**: `start_chatserver.py` - Start the server

---

## 🎓 Demonstration Script

For your presentation:

```bash
# Terminal 1: Start server
python3 start_chatserver.py --port 9000

# Terminal 2: Open browser
# Navigate to http://localhost:9000/
# Show login screen
# Login with admin/password
# Create channel "demo"
# Send messages to show scrollable window
# Show message submission
# Show immutable messages (no edit/delete)
# Switch tabs to demonstrate notifications

# Optional: Terminal 3 - CLI client for P2P demo
python3 start_chatpeer.py --port 9001
# Show: peers, connect, send, broadcast commands
```

Good luck with your project! 🚀
