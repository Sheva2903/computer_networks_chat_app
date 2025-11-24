# Design: Unified Chat Application

## Context

Requirements from Section 2.2 and 2.3 mandate combining:
- HTTP cookie-based authentication
- WeApRous RESTful framework
- Hybrid P2P architecture (centralized discovery + decentralized messaging)
- Channel management with real-time notifications

The lecturer emphasizes simple, clear code that demonstrates understanding of networking fundamentals.

## Goals

- Single unified server for all centralized operations
- Clear separation between client-server (discovery) and P2P (messaging)
- Reuse existing components (WeApRous, authentication, simplified tracker logic)
- Keep code under 300 lines per file for clarity

## Non-Goals

- Database persistence
- Advanced UI
- Message encryption
- Complex access control

## Architecture

### Component Overview

```
┌──────────────────────────────────────────────────────────┐
│                   Chat Server (Port 9000)                 │
│  ┌────────────────────────────────────────────────────┐  │
│  │ WeApRous Router                                     │  │
│  │  /login/ → authenticate, set cookie                │  │
│  │  /submit-info/ → store peer IP:port                │  │
│  │  /peers/ → return online peers                     │  │
│  │  /add-list/ → create/join channel                  │  │
│  │  /get-list/ → list user's channels                 │  │
│  └────────────────────────────────────────────────────┘  │
│                                                           │
│  In-Memory Storage:                                       │
│  - users = {username: {password, peer_ip, peer_port}}   │
│  - channels = {channel: {members: [], messages: []}}    │
└──────────────────────────────────────────────────────────┘
                            ↑
                            │ HTTP (authentication, discovery)
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   ┌────▼────┐         ┌────▼────┐       ┌────▼────┐
   │ Peer A  │◄────────►│ Peer B  │◄──────►│ Peer C  │
   │ :9001   │   P2P    │ :9002   │  P2P   │ :9003   │
   └─────────┘  (TCP)   └─────────┘ (TCP)  └─────────┘
   
   Direct messaging bypasses server
```

### Data Structures

**Server State:**
```python
users = {
    "alice": {
        "password": "pass123",
        "peer_ip": "127.0.0.1",
        "peer_port": 9001,
        "online": True
    }
}

channels = {
    "general": {
        "members": ["alice", "bob"],
        "messages": []  # Not stored server-side (P2P only)
    }
}
```

**Peer State:**
```python
{
    "username": "alice",
    "my_port": 9001,
    "connected_peers": [("127.0.0.1", 9002), ("127.0.0.1", 9003)],
    "channels": ["general", "project"],
    "auth_cookie": "auth=true"
}
```

### Message Protocol (P2P)

Simple JSON over TCP:
```json
{
    "type": "message",
    "from": "alice",
    "channel": "general",
    "text": "Hello everyone!",
    "timestamp": 1700000000
}
```

### Threading Model

**Server:**
- Main thread: accept connections
- Per-request thread: handle HTTP request (WeApRous pattern)

**Peer:**
- Main thread: CLI interface
- Listener thread: accept incoming P2P messages
- Per-message thread: handle incoming message

## Decisions

### Decision 1: Single Server vs Separate Tracker

**Chosen:** Single unified server

**Rationale:**
- Requirements say "combine HTTP Cookies work and WeApRous"
- Simpler for demo (1 process vs 2)
- Tracker logic is simple enough (~20 lines) to include

**Alternatives considered:**
- Separate tracker + chat server: More modular but requires coordinating 2 processes

### Decision 2: Message Storage

**Chosen:** No server-side message storage

**Rationale:**
- Requirement says "Direct peer communication without routing through server"
- Real-time P2P messaging doesn't need history
- Keeps server simple

**Trade-off:** No offline message delivery

### Decision 3: Authentication Mechanism

**Chosen:** Reuse Task 1 cookie-based auth

**Rationale:**
- Requirement explicitly says "combine HTTP Cookies work"
- Simple hardcoded credentials (admin/password) sufficient for demo
- Cookie validates subsequent requests

### Decision 4: P2P Connection Management

**Chosen:** Peer maintains list of connected peers

**Rationale:**
- Each peer decides who to connect to
- Broadcast = iterate through connected list
- No need for server to track connections (P2P is autonomous)

## Implementation Patterns

### Server Endpoint Pattern

```python
@app.route('/endpoint/', methods=['POST'])
def handler(headers, body):
    # 1. Check authentication (cookie)
    cookies = parse_cookies(headers.get('Cookie', ''))
    if cookies.get('auth') != 'true':
        return error_response(401, "Unauthorized")
    
    # 2. Parse body
    data = json.loads(body)
    
    # 3. Validate input
    if not data.get('required_field'):
        return error_response(400, "Missing field")
    
    # 4. Update state with lock
    with state_lock:
        # modify global state
        pass
    
    # 5. Return JSON response
    return {"status": "success", "data": result}
```

### Peer Messaging Pattern

```python
def send_message(peer_ip, peer_port, message):
    """Send message to one peer"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((peer_ip, peer_port))
    sock.sendall(json.dumps(message).encode())
    sock.close()

def broadcast_message(message):
    """Send message to all connected peers"""
    for ip, port in connected_peers:
        try:
            send_message(ip, port, message)
        except:
            print(f"Failed to reach {ip}:{port}")
```

## Risks & Mitigations

**Risk 1:** Race conditions in server state

**Mitigation:** Use threading.Lock() for all state modifications

**Risk 2:** Peer disconnection not detected

**Mitigation:** Acceptable for demo - peers manually reconnect

**Risk 3:** Message loss in P2P

**Mitigation:** Acceptable for real-time chat demo (no persistence required)

## Open Questions

None - requirements are clear for educational demo.
