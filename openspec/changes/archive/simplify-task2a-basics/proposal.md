# Simplify Task 2A to Basic Theory

## Why

The current Task 2A implementation (tracker + peer client) has many advanced features that complicate the learning experience:
- Multiple endpoints (register, unregister, peer status, count)
- Query parameter parsing
- Complex error handling and validation
- Advanced peer client with multiple methods

The requirement says: **"Initialization phase (Client-Server paradigm)"** with just 4 basic concepts:
1. Peer registration - peer sends IP and port
2. Tracker update - tracker keeps a list
3. Peer discovery - peer asks for the list
4. Connection setup - peer connects to another peer

We should strip this down to the **absolute minimum** to demonstrate the basic P2P theory clearly for presentation.

## What Changes

**Simplify Tracker Server:**
- Keep only 2 endpoints: `POST /register` and `GET /peers`
- Remove: `/unregister`, `/peer/{id}`, `/peers/count`, query parameters
- Simplify error handling - just basic 400/500
- Remove advanced validation
- Keep the code under 150 lines total

**Simplify Peer Client:**
- Keep only 2 methods: `register()` and `discover_peers()`
- Remove: `unregister()`, `get_peer_count()`, `get_peer_status()`
- Simplify HTTP request building
- Keep the code under 100 lines total

**Keep Simple:**
- In-memory peer list (no persistence)
- Simple threading (thread-per-request)
- Basic JSON format
- Port number as peer_id

## Impact

- **Affected code**:
  - `daemon/tracker.py` - Remove ~200 lines of advanced features
  - `daemon/peer.py` - Remove ~150 lines of extra methods
  - `test_peer_client.py` - Simplify to test only basic flow
- **Educational value**: Focus on core P2P concepts without distraction
- **Presentation**: Much easier to explain in 5-10 minutes
- **Backward compatibility**: Breaking (removing features), but nothing depends on removed features yet
