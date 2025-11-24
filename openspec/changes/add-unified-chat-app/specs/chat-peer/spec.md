# Chat Peer Specification

## ADDED Requirements

### Requirement: Server Communication

The peer client SHALL communicate with centralized server for authentication, registration, and discovery.

#### Scenario: Login to server
- **WHEN** peer calls login(username, password)
- **THEN** peer SHALL send POST to server /login/ and store auth cookie on success

#### Scenario: Register peer endpoint
- **WHEN** peer calls register_peer(my_ip, my_port)
- **THEN** peer SHALL send POST to server /submit-info/ with authenticated request

#### Scenario: Discover other peers
- **WHEN** peer calls get_peers()
- **THEN** peer SHALL send GET to server /peers/ and return list of online peers

### Requirement: P2P Message Listener

The peer SHALL run background listener thread to accept incoming P2P messages from other peers.

#### Scenario: Start listener
- **WHEN** peer starts with start_listener(port)
- **THEN** peer SHALL bind TCP socket to port and accept connections in background thread

#### Scenario: Receive message
- **WHEN** another peer connects and sends message
- **THEN** listener SHALL parse message and invoke callback handler

#### Scenario: Concurrent message handling
- **WHEN** multiple peers send messages simultaneously
- **THEN** listener SHALL handle each in separate thread without blocking

### Requirement: Direct Peer Messaging

The peer SHALL send messages directly to other peers without routing through server.

#### Scenario: Send message to specific peer
- **WHEN** peer calls send_message(peer_ip, peer_port, message)
- **THEN** peer SHALL establish TCP connection and transmit message to target peer

#### Scenario: Connection failure
- **WHEN** target peer is unreachable
- **THEN** send_message SHALL raise exception and not block indefinitely

### Requirement: Broadcast Messaging

The peer SHALL support broadcasting messages to multiple connected peers.

#### Scenario: Broadcast to all connected peers
- **WHEN** peer calls broadcast_message(message)
- **THEN** peer SHALL send message to each peer in connected_peers list

#### Scenario: Partial broadcast failure
- **WHEN** some peers in connected_peers are unreachable
- **THEN** broadcast SHALL attempt all peers and report failures without stopping

### Requirement: Connection Management

The peer SHALL maintain list of connected peers for P2P communication.

#### Scenario: Connect to peer
- **WHEN** peer calls connect_peer(ip, port)
- **THEN** peer SHALL add (ip, port) to connected_peers list if not already present

#### Scenario: Disconnect from peer
- **WHEN** peer calls disconnect_peer(ip, port)
- **THEN** peer SHALL remove (ip, port) from connected_peers list

### Requirement: Message Protocol

The peer SHALL use JSON format for P2P messages over TCP.

#### Scenario: Message serialization
- **WHEN** sending P2P message
- **THEN** peer SHALL encode message as JSON with fields: type, from, channel, text, timestamp

#### Scenario: Message deserialization
- **WHEN** receiving P2P message
- **THEN** peer SHALL parse JSON and extract message fields

### Requirement: Channel Operations

The peer SHALL support channel creation, joining, and listing via server API.

#### Scenario: Create or join channel
- **WHEN** peer calls join_channel(channel_name)
- **THEN** peer SHALL send POST to server /add-list/ with authenticated request

#### Scenario: List channels
- **WHEN** peer calls list_channels()
- **THEN** peer SHALL send GET to server /get-list/ and return channel names
