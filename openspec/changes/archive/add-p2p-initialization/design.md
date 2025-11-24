# Design: P2P Initialization Phase

## Context

WeApRous currently implements a pure client-server HTTP proxy and web application framework. To support P2P file sharing or distributed computing scenarios, we need a hybrid architecture where:
- A centralized tracker server handles peer discovery (client-server paradigm for initialization)
- Peers establish direct connections for data exchange (P2P paradigm for communication)

This design follows the educational constraints of building networking components from scratch using Python's socket and threading libraries, without external frameworks.

## Goals / Non-Goals

### Goals
- Enable peer registration with centralized tracker
- Maintain active peer list with automatic cleanup of stale peers
- Provide peer discovery mechanism for establishing P2P connections
- Preserve existing WeApRous functionality (proxy, web framework)
- Maintain educational value with clear, understandable code
- Use only Python standard library (socket, threading, json)

### Non-Goals
- Not implementing full DHT or decentralized tracker
- Not implementing actual file sharing protocol (future work)
- Not implementing NAT traversal or hole-punching (simplified P2P for educational purposes)
- Not adding external dependencies or frameworks

## Decisions

### 1. Tracker Server Architecture
**Decision**: Separate tracker server process with REST-like API over custom HTTP

**Rationale**: 
- Maintains separation of concerns (tracker vs proxy vs application)
- Reuses existing HTTP parsing knowledge from WeApRous framework
- Allows tracker to run independently on different port
- Educational: demonstrates building multiple networked components

**Alternatives considered**:
- Integrate tracker into existing proxy server - rejected due to tight coupling
- Use raw TCP protocol instead of HTTP - rejected as HTTP provides better learning continuity

### 2. Peer Data Model
**Decision**: Store peers with (peer_id, ip, port) where peer_id = str(port)

**Rationale**:
- peer_id: Use port number as ID for simplicity (e.g., peer "9001" listens on port 9001)
- ip/port: Required for P2P connection establishment
- Keeps model simple and focused on learning basics
- Easy to debug: "Peer 9001" is immediately meaningful
- Sufficient for educational scenarios (no port conflicts in typical lab setup)

### 3. Concurrency Model
**Decision**: Thread-per-request model with shared registry protected by threading.Lock

**Rationale**:
- Consistent with existing WeApRous threading model
- Simple to understand for students
- Lock protects peer registry from concurrent modification
- Acceptable performance for educational scenarios (not optimizing for thousands of peers)

### 4. API Design
**Decision**: RESTful-style endpoints using existing WeApRous routing patterns

Endpoints:
- `POST /register` - Register peer, returns peer_id
- `GET /peers` - List registered peers
- `DELETE /unregister` - Graceful removal

**Rationale**:
- Familiar HTTP methods and conventions
- Demonstrates REST principles in educational context
- JSON request/response bodies for easy parsing
- Stateless design (no session management required)

### 6. Error Handling
**Decision**: Return HTTP status codes with JSON error messages

**Rationale**:
- Consistent with HTTP semantics (400, 404, 500)
- JSON error format matches success response format
- Educational value in proper error handling patterns

## Risks / Trade-offs

### Risk: Peers remain in registry after crash
**Trade-off**: Peers that crash without calling unregister stay in the list
**Mitigation**: Document that peers should call unregister() for clean shutdown. For learning purposes, manual cleanup via tracker restart is acceptable.

### Risk: Centralized tracker single point of failure
**Trade-off**: Accepted for educational simplicity. Tracker restart clears registry.
**Mitigation**: Document that this is simplified P2P model. Future enhancement could add persistent storage.

### Risk: No peer authentication
**Trade-off**: Any client can register any IP/port
**Mitigation**: Document security limitation. Future enhancement could integrate with existing WeApRous authentication.

### Risk: No NAT traversal support
**Trade-off**: Peers behind NAT cannot accept inbound connections
**Mitigation**: Document that setup requires publicly accessible IPs or same LAN. Sufficient for educational lab environment.

### Risk: Thread-per-request doesn't scale to thousands of peers
**Trade-off**: Acceptable for educational scenarios with ~10-100 peers
**Mitigation**: Document scalability limitations. Future enhancement could use thread pool or async I/O.

## Migration Plan

### Implementation Order
1. Create tracker server with registration endpoint
2. Add peer discovery endpoint
3. Create peer client module
4. Integrate P2P connection establishment

### Testing Strategy
1. Manual testing with curl/browser for tracker API
2. Multiple peer instances on different ports
3. Test concurrent registrations
4. Test P2P connection establishment between discovered peers

### Deployment
- Tracker runs as separate process: `python start_tracker.py --port 8000`
- Peers run as separate processes and connect to tracker
- No changes to existing proxy/backend deployment
- Can run tracker, proxy, and peers all on same machine (different ports)

### Rollback
- Simply stop tracker server
- Existing proxy and web framework functionality unaffected
- No database migrations or schema changes

## Open Questions

1. **Should tracker persist peer registry to disk?**
   - Current design: in-memory only (clears on restart)
   - Consider: JSON file persistence for production-like behavior
   - Decision: Start with in-memory, add TODO comment for persistence as optional enhancement

2. **How should peers discover the tracker address?**
   - Current design: tracker address passed as command-line argument
   - Consider: configuration file or discovery protocol
   - Decision: Command-line argument sufficient for educational purposes
