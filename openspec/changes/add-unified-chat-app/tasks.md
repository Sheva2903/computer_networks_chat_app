# Implementation Tasks

## 1. Server Implementation

- [x] 1.1 Create `daemon/chatserver.py` with WeApRous framework
- [x] 1.2 Implement `/login/` endpoint with cookie authentication
- [x] 1.3 Implement `/submit-info/` for peer registration
- [x] 1.4 Implement `/peers/` for peer discovery
- [x] 1.5 Implement `/add-list/` for channel creation/joining
- [x] 1.6 Implement `/get-list/` for listing channels
- [x] 1.7 Create `start_chatserver.py` entry point

## 2. Peer Client Implementation

- [x] 2.1 Create `daemon/chatpeer.py` extending basic socket operations
- [x] 2.2 Implement server communication methods (login, register, get peers)
- [x] 2.3 Implement P2P listener thread for incoming messages
- [x] 2.4 Implement `send_message()` for direct peer communication
- [x] 2.5 Implement `broadcast_message()` for multi-peer messaging
- [x] 2.6 Create `start_chatpeer.py` CLI interface

## 3. Testing

- [ ] 3.1 Test authentication flow with cookies
- [ ] 3.2 Test peer registration and discovery
- [ ] 3.3 Test channel creation and listing
- [ ] 3.4 Test direct P2P messaging between 2 peers
- [ ] 3.5 Test broadcast messaging to multiple peers
- [ ] 3.6 Test concurrent peer connections

## 4. Documentation

- [x] 4.1 Create QUICKSTART.md with usage examples
- [x] 4.2 Document API endpoints
- [x] 4.3 Document P2P message protocol
