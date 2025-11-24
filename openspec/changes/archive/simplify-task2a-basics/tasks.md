# Implementation Tasks

## 1. Simplify Tracker Server

- [ ] 1.1 Remove `/unregister` endpoint and handler
- [ ] 1.2 Remove `/peer/{peer_id}` endpoint and handler
- [ ] 1.3 Remove `/peers/count` endpoint and handler
- [ ] 1.4 Remove query parameter parsing logic
- [ ] 1.5 Remove timestamp tracking from peer data
- [ ] 1.6 Simplify error handling (basic 400/500 only)
- [ ] 1.7 Remove port validation logic
- [ ] 1.8 Keep code under 150 lines total

## 2. Simplify Peer Client

- [ ] 2.1 Remove `unregister()` method
- [ ] 2.2 Remove `get_peer_count()` method
- [ ] 2.3 Remove `get_peer_status()` method
- [ ] 2.4 Remove `exclude` parameter from `discover_peers()`
- [ ] 2.5 Simplify `_send_http_request()` method
- [ ] 2.6 Keep code under 100 lines total

## 3. Update Tests

- [ ] 3.1 Remove tests for deleted features
- [ ] 3.2 Keep only basic registration test
- [ ] 3.3 Keep only basic discovery test
- [ ] 3.4 Test P2P connection establishment

## 4. Update Documentation

- [ ] 4.1 Update QUICKSTART.md with simplified API
- [ ] 4.2 Remove references to removed features
- [ ] 4.3 Focus on 4 core concepts: register, update, discover, connect
- [ ] 4.4 Add simple 3-terminal demo flow

## 5. Validation

- [ ] 5.1 Test basic registration flow
- [ ] 5.2 Test peer discovery
- [ ] 5.3 Test P2P connection between two peers
- [ ] 5.4 Verify code is explainable in 5 minutes
