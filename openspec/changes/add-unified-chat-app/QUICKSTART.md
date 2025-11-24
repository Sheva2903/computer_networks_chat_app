# Unified Chat Application - Quick Start

## Overview

Complete hybrid P2P chat application combining:
- **Task 1**: HTTP cookie authentication
- **Task 2A**: Peer discovery (tracker functionality)
- **Task 2B**: P2P messaging
- **Task 2C**: Channel management

## Architecture

```
┌──────────────────────────────────────┐
│   Chat Server (Port 9000)            │
│   - Authentication (cookies)         │
│   - Peer registry                    │
│   - Channel management               │
└──────────────────────────────────────┘
              ↑ HTTP
              │
    ┌─────────┼─────────┐
    │         │         │
┌───▼───┐ ┌──▼────┐ ┌──▼────┐
│Peer A │◄►│Peer B │◄►│Peer C│
│ :9001 │  │ :9002 │  │ :9003 │
└───────┘  └───────┘  └───────┘
    Direct P2P messaging (TCP)
```

## Quick Demo (3 Terminals)

### Terminal 1: Start Server
```bash
python3 start_chatserver.py
# Listening on 0.0.0.0:9000
```

### Terminal 2: Peer Alice
```bash
python3 start_chatpeer.py --username admin --port 9001

# Commands:
> peers                      # See who's online
> join general               # Join channel
> connect 127.0.0.1 9002     # Connect to Bob
> send 127.0.0.1 9002 Hello Bob!
> broadcast Hi everyone!
```

### Terminal 3: Peer Bob
```bash
python3 start_chatpeer.py --username admin --port 9002

# Commands:
> peers
> join general
> connect 127.0.0.1 9001     # Connect to Alice
> send 127.0.0.1 9001 Hey Alice!
```

## API Endpoints

### Server Endpoints (HTTP)

| Endpoint | Method | Purpose | Auth Required |
|----------|--------|---------|---------------|
| `/login/` | POST | Authenticate user, get cookie | No |
| `/submit-info/` | POST | Register peer IP:port | Yes |
| `/peers/` | GET | List online peers | Yes |
| `/add-list/` | POST | Create/join channel | Yes |
| `/get-list/` | GET | List user's channels | Yes |

### Example: Login
```bash
curl -c cookies.txt -X POST http://localhost:9000/login/ \
     -d "username=admin&password=password"
```

### Example: Register Peer
```bash
curl -b cookies.txt -X POST http://localhost:9000/submit-info/ \
     -H "Content-Type: application/json" \
     -d '{"username":"admin","ip":"127.0.0.1","port":9001}'
```

### Example: Get Peers
```bash
curl -b cookies.txt http://localhost:9000/peers/
```

### Example: Join Channel
```bash
curl -b cookies.txt -X POST http://localhost:9000/add-list/ \
     -H "Content-Type: application/json" \
     -d '{"username":"admin","channel":"general"}'
```

## P2P Message Format

Messages sent directly between peers (no server):

```json
{
    "type": "message",
    "from": "alice",
    "channel": "general",
    "text": "Hello everyone!",
    "timestamp": 1700000000
}
```

## CLI Commands

| Command | Description | Example |
|---------|-------------|---------|
| `help` | Show commands | `help` |
| `peers` | List online peers | `peers` |
| `channels` | List your channels | `channels` |
| `join <channel>` | Join a channel | `join general` |
| `connect <ip> <port>` | Connect to peer | `connect 127.0.0.1 9002` |
| `send <ip> <port> <msg>` | Send to peer | `send 127.0.0.1 9002 Hello!` |
| `broadcast <msg>` | Send to all connected | `broadcast Hi all!` |
| `quit` | Exit | `quit` |

## Testing Scenarios

### Scenario 1: Basic Authentication
```bash
# Terminal 1: Server
python3 start_chatserver.py

# Terminal 2: Test login
curl -v -c cookies.txt -X POST http://localhost:9000/login/ \
     -d "username=admin&password=password"
# Should see: Set-Cookie: auth=true

# Test authenticated request
curl -v -b cookies.txt http://localhost:9000/peers/
# Should see: 200 OK with peer list
```

### Scenario 2: Peer Discovery
```bash
# Terminal 1: Server running

# Terminal 2: Alice
python3 start_chatpeer.py --username admin --port 9001
> peers  # Should see empty list initially

# Terminal 3: Bob
python3 start_chatpeer.py --username admin --port 9002
> peers  # Should see Alice in list

# Terminal 2: Alice again
> peers  # Should see Bob in list
```

### Scenario 3: P2P Messaging
```bash
# Terminals 1-3 already running from Scenario 2

# Terminal 2 (Alice):
> connect 127.0.0.1 9002
> send 127.0.0.1 9002 Hello Bob!

# Terminal 3 (Bob): Should see:
# [INCOMING] From 127.0.0.1:9001 - admin: Hello Bob!
```

### Scenario 4: Broadcast
```bash
# Add Terminal 4: Charlie
python3 start_chatpeer.py --username admin --port 9003

# Terminal 2 (Alice):
> connect 127.0.0.1 9002
> connect 127.0.0.1 9003
> broadcast Hello everyone!

# Both Bob and Charlie should receive the message
```

### Scenario 5: Channel Management
```bash
# Any peer terminal:
> join general
> join project
> channels
# Should see: general, project
```

## Code Structure

```
daemon/
├── chatserver.py       # Unified server (250 lines)
│   ├── Authentication
│   ├── Peer registry
│   └── Channel management
│
└── chatpeer.py         # Peer client (350 lines)
    ├── Server communication
    ├── P2P listener
    └── Message sending

start_chatserver.py     # Server entry point
start_chatpeer.py       # Peer CLI interface
```

## Key Features Demonstrated

### Task 1: Cookie Authentication ✓
- POST /login/ validates credentials
- Server sets Set-Cookie: auth=true
- All protected endpoints check cookie

### Task 2A: Peer Discovery ✓
- POST /submit-info/ registers peer IP:port
- GET /peers/ returns online peers
- Thread-safe peer registry

### Task 2B: P2P Messaging ✓
- Direct peer-to-peer TCP connections
- send_message() for direct messaging
- broadcast_message() for multi-peer
- Background listener thread

### Task 2C: Channel Management ✓
- POST /add-list/ creates/joins channels
- GET /get-list/ lists user channels
- In-memory channel membership

## For Demo Presentation

**5-Minute Flow:**
1. Start server → show endpoints
2. Start Peer A → login + register
3. Start Peer B → login + register
4. Peer A: `peers` → sees Peer B
5. Peer A: `connect` to B
6. Peer A: `send` message → B receives (P2P!)
7. Show: No server involved in message delivery
8. Explain: Hybrid = centralized discovery + decentralized messaging

## Production Considerations

Current implementation is educational - for production you'd add:
- Database for persistence
- Encryption (TLS/SSL)
- Better authentication (JWT, OAuth)
- Message history
- Offline message queuing
- Connection recovery
- Access control
- Rate limiting
