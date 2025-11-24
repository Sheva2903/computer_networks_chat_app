# Design: Simplify Task 2A to Basic Theory

## Context

Current implementation has ~400 lines in tracker.py and ~250 lines in peer.py with many advanced features. For educational purposes and presentation clarity, we need to demonstrate only the core P2P initialization concepts from basic networking theory.

## Goals / Non-Goals

### Goals
- **Maximum simplicity** - Explain in 5 minutes
- **Match basic theory** - Client-server for discovery, P2P for communication
- **Easy to demo** - 3 terminals: tracker, peer A, peer B
- **Focus on concepts** - Registration, discovery, connection

### Non-Goals
- Not implementing graceful shutdown (unregister)
- Not implementing health checks (peer status, count)
- Not implementing advanced error handling
- Not optimizing for production

## What Gets Removed

### From Tracker (daemon/tracker.py)

**Remove these endpoints:**
- `DELETE /unregister` - Not in requirement
- `GET /peer/{peer_id}` - Not in requirement
- `GET /peers/count` - Not in requirement
- Query parameter support (`?exclude=...`) - Too advanced

**Keep only:**
- `POST /register` - Peer submits IP and port
- `GET /peers` - Peer gets list of all peers

**Simplify:**
- Remove timestamp tracking
- Remove port validation (trust input)
- Simplify error messages
- Remove comprehensive logging

### From Peer Client (daemon/peer.py)

**Remove these methods:**
- `unregister()` - Not needed for basic demo
- `get_peer_count()` - Not needed for basic demo
- `get_peer_status()` - Not needed for basic demo

**Keep only:**
- `register(tracker_url, my_ip, my_port)` - Register with tracker
- `discover_peers(tracker_url)` - Get peer list
- `connect_to_peer(peer_ip, peer_port)` - Establish P2P connection

**Simplify:**
- Remove exclude_self logic (peer can filter itself)
- Simplify HTTP request building
- Basic error handling only

## Basic Flow

```
1. Start Tracker:
   python3 start_tracker.py --port 8000

2. Peer A Registers:
   client.register("http://localhost:8000", "127.0.0.1", 9001)
   → Tracker stores: {"9001": {"ip": "127.0.0.1", "port": 9001}}

3. Peer B Registers:
   client.register("http://localhost:8000", "127.0.0.1", 9002)
   → Tracker stores: {"9001": {...}, "9002": {"ip": "127.0.0.1", "port": 9002}}

4. Peer A Discovers:
   peers = client.discover_peers("http://localhost:8000")
   → Returns: [{"peer_id": "9001", ...}, {"peer_id": "9002", ...}]

5. Peer A Connects to Peer B:
   sock = client.connect_to_peer("127.0.0.1", 9002)
   → Direct P2P TCP connection established

6. Peer A and B communicate directly (Task 2B)
```

## Code Size Targets

- `tracker.py`: ~150 lines (currently ~430)
- `peer.py`: ~100 lines (currently ~270)
- Total reduction: ~450 lines removed

## What This Demonstrates

**Client-Server Paradigm (Task 2A):**
- ✅ Peer registration with centralized server
- ✅ Tracker maintains peer list
- ✅ Peer discovery from centralized server
- ✅ Connection setup using discovered peers

**P2P Paradigm (Task 2B - future):**
- ✅ Direct peer-to-peer connections
- ✅ No tracker involvement after discovery

## Risks

**Risk**: Fewer features means less "complete" system
**Trade-off**: Simplicity and clarity for learning > feature completeness
**Mitigation**: Document that this is educational minimum, production would need more

**Risk**: Peers stay in list after crash
**Trade-off**: Accepted - just restart tracker for clean slate
**Mitigation**: For demo, this is fine

## Migration

**Step 1**: Create simplified versions
- `tracker_simple.py` - New minimal tracker
- `peer_simple.py` - New minimal client

**Step 2**: Replace current files
- Move current implementations to backup
- Rename simple versions

**Step 3**: Update tests
- Remove tests for removed features
- Keep only basic registration + discovery test
