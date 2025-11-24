# Quick Reference: Simplified Task 2A

## The 4 Core Concepts

Task 2A demonstrates **Client-Server paradigm for P2P initialization**:

1. **Peer Registration** - Peer sends IP and port to tracker
2. **Tracker Update** - Tracker maintains list of peers
3. **Peer Discovery** - Peer requests list from tracker
4. **Connection Setup** - Peer uses list to connect to other peers

## Simplified API

### Tracker Endpoints (Only 2!)

| Method | Endpoint | Purpose | Request | Response |
|--------|----------|---------|---------|----------|
| POST | `/register` | Register peer | `{"ip": "...", "port": 9001}` | `{"peer_id": "9001"}` |
| GET | `/peers` | Get all peers | - | `[{"peer_id": "9001", "ip": "...", "port": 9001}, ...]` |

### Peer Client Methods (Only 3!)

```python
from daemon.peer import PeerClient

client = PeerClient()

# 1. Register with tracker
peer_id = client.register("http://localhost:8000", "127.0.0.1", 9001)

# 2. Discover other peers
peers = client.discover_peers("http://localhost:8000")

# 3. Connect to a peer
sock = client.connect_to_peer("127.0.0.1", 9002)
```

## Simple Demo (3 Terminals)

**Terminal 1: Tracker**
```bash
python3 start_tracker.py --port 8000
```

**Terminal 2: Peer A**
```python
from daemon.peer import PeerClient
client = PeerClient()

# Register
peer_id = client.register("http://localhost:8000", "127.0.0.1", 9001)
print(f"I am peer {peer_id}")

# Discover others
peers = client.discover_peers("http://localhost:8000")
print(f"Found {len(peers)} peers")

# Connect to peer B (after B registers)
sock = client.connect_to_peer("127.0.0.1", 9002)
sock.sendall(b"Hello from Peer A!")
```

**Terminal 3: Peer B**
```python
from daemon.peer import PeerClient
client = PeerClient()

# Register
peer_id = client.register("http://localhost:8000", "127.0.0.1", 9002)
print(f"I am peer {peer_id}")

# Listen for connections (Task 2B)
# ...
```

## What's Removed (Compared to Current)

❌ `/unregister` endpoint  
❌ `/peer/{id}` endpoint  
❌ `/peers/count` endpoint  
❌ Query parameters  
❌ `unregister()` method  
❌ `get_peer_count()` method  
❌ `get_peer_status()` method  
❌ Timestamp tracking  
❌ Advanced validation  

## What Remains (Core Only)

✅ Peer registration  
✅ Tracker maintains list  
✅ Peer discovery  
✅ P2P connection  
✅ Thread-per-request  
✅ JSON format  
✅ Port-based peer_id  

## Code Size

- **Tracker**: ~150 lines (down from ~430)
- **Peer Client**: ~100 lines (down from ~270)
- **Total reduction**: ~450 lines removed

## For Presentation

**Explain in 5 minutes:**
1. "Tracker is a centralized server that keeps track of peers"
2. "When a peer joins, it sends POST to /register with IP and port"
3. "Tracker stores this in a dictionary with thread-safe lock"
4. "Peer asks GET /peers to see who's available"
5. "Peer uses that info to open direct TCP connection"
6. "Now peers can talk directly without tracker (Task 2B)"

**Demo flow:**
1. Start tracker
2. Run peer A - show it registers
3. Run peer B - show it registers
4. Peer A discovers - show it sees peer B
5. Peer A connects to peer B - show direct connection
6. Task 2B: they chat directly
