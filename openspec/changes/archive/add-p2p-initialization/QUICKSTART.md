# Quick Reference: Simplified P2P Initialization

## Overview
This demonstrates the **4 core concepts** of P2P initialization using a client-server paradigm.

## The 4 Core Concepts

1. **Peer Registration** - Peer submits IP and port to tracker
2. **Tracker Update** - Tracker maintains list of registered peers
3. **Peer Discovery** - Peer requests list from tracker
4. **Connection Setup** - Peer uses list to connect to other peers

## Simplified API (Only 2 Endpoints!)

| Method | Endpoint | Purpose | Request | Response |
|--------|----------|---------|---------|----------|
| POST | `/register` | Register peer | `{"ip": "...", "port": 9001}` | `{"status": "registered", "ip": "...", "port": 9001}` |
| GET | `/peers` | Get all peers | - | `[{"ip": "...", "port": 9001}, ...]` |

**Note:** Peers are identified by `(ip, port)` - no separate ID needed!

## Peer Client API (Only 3 Methods!)

```python
from daemon.peer import PeerClient

client = PeerClient()

# 1. Register with tracker
client.register("http://localhost:8000", "127.0.0.1", 9001)

# 2. Discover other peers
peers = client.discover_peers("http://localhost:8000")
# Returns: [{"ip": "127.0.0.1", "port": 9001}, {"ip": "127.0.0.1", "port": 9002}, ...]

# 3. Connect to a peer
sock = client.connect_to_peer("127.0.0.1", 9002)
```

## Simple Demo (3 Terminals)

**Terminal 1: Tracker**
```bash
python3 start_tracker.py --port 8000
```

**Terminal 2: Peer A (Python REPL)**
```python
from daemon.peer import PeerClient
client = PeerClient()

# Register
client.register("http://localhost:8000", "127.0.0.1", 9001)
print("I am at 127.0.0.1:9001")

# Discover others
peers = client.discover_peers("http://localhost:8000")
print("Found {} peers".format(len(peers)))
for p in peers:
    print("  - {}:{}".format(p['ip'], p['port']))

# Connect to peer B (after B registers)
# sock = client.connect_to_peer("127.0.0.1", 9002)
# sock.sendall(b"Hello from Peer A!")
```

**Terminal 3: Peer B (Python REPL)**
```python
from daemon.peer import PeerClient
client = PeerClient()

# Register
client.register("http://localhost:8000", "127.0.0.1", 9002)
print("I am at 127.0.0.1:9002")

# Peer A can now discover and connect to me!
```

## What's Different (Simplified!)

Compared to the original implementation, we **removed**:
- ❌ `/unregister` endpoint
- ❌ `/peer/{id}` endpoint  
- ❌ `/peers/count` endpoint
- ❌ Query parameters (`?exclude=...`)
- ❌ `peer_id` concept
- ❌ `unregister()` method
- ❌ `get_peer_count()` method
- ❌ `get_peer_status()` method
- ❌ ~400 lines of code

We **kept** only:
- ✅ Peer registration (POST /register)
- ✅ Tracker maintains list
- ✅ Peer discovery (GET /peers)
- ✅ P2P connection setup

## Code Size

- **Tracker**: ~120 lines (down from ~430)
- **Peer Client**: ~100 lines (down from ~270)
- **Total**: ~220 lines vs ~700 lines original

## For Presentation

**Explain in 5 minutes:**
1. "Tracker keeps a dictionary of peers: `{'127.0.0.1:9001': {'ip': '...', 'port': 9001}}`"
2. "Peer sends POST /register with IP and port"
3. "Tracker stores it thread-safely with a lock"
4. "Peer sends GET /peers to see who's online"
5. "Peer opens direct TCP socket to another peer's IP:port"
6. "Now they can talk directly (Task 2B)"

**Demo flow:**
1. Start tracker
2. Peer A registers → tracker shows it
3. Peer B registers → tracker shows both
4. Peer A discovers → sees peer B in list
5. Peer A connects to B → direct P2P connection ✓

