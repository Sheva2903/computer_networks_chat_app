# Proposal: Unified Chat Application (Task 2B/2C)

## Why

The project requires combining:
1. HTTP cookie authentication (Task 1A/1B)
2. WeApRous framework (RESTful routing)
3. Peer discovery (Task 2A tracker functionality)
4. P2P messaging (Task 2B)
5. Channel management (Task 2C)

Instead of running separate tracker and chat servers, we create a single unified server that handles all centralized operations, while peers communicate directly for message exchange.

## What Changes

- **NEW**: `daemon/chatserver.py` - Unified server combining authentication + peer registry + channel management
- **NEW**: `daemon/chatpeer.py` - Peer client with P2P messaging capabilities
- **NEW**: `start_chatserver.py` - Server entry point
- **NEW**: `start_chatpeer.py` - Peer client entry point
- **REUSE**: Task 1 authentication logic with cookies
- **REUSE**: Task 2A peer registration concept (simplified)
- **REUSE**: WeApRous framework for routing

### API Endpoints (Server)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/login/` | POST | Authenticate user, set cookie |
| `/submit-info/` | POST | Register peer IP:port |
| `/peers/` | GET | List online peers |
| `/add-list/` | POST | Create/join channel |
| `/get-list/` | GET | List user's channels |

### P2P Operations (Peer-to-Peer)

- Direct TCP connections between peers
- `send_message(peer_ip, peer_port, msg)` - Send to specific peer
- `broadcast_message(msg)` - Send to all connected peers
- Background listener thread for receiving messages

## Impact

**Affected specs:**
- NEW: `chat-server` - Centralized services
- NEW: `chat-peer` - P2P messaging

**Affected code:**
- Reuses: `daemon/weaprous.py`, `daemon/httpadapter.py`, `daemon/request.py` (cookie parsing)
- New files: `daemon/chatserver.py`, `daemon/chatpeer.py`, `start_chatserver.py`, `start_chatpeer.py`

**Architecture simplification:**
- Single server process instead of separate tracker + chat server
- Clear separation: Server = centralized services, Peer = P2P messaging
- Simpler demo: Start 1 server + N peers

## Non-Goals

- Persistent storage (in-memory only for demo)
- Message history (real-time only)
- Encryption or advanced security
- GUI (terminal-based is sufficient)
