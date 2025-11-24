# P2P Tracker Specification

## ADDED Requirements

### Requirement: Peer Registration
The tracker server SHALL accept peer registration requests where peers submit their IP address and port information to be tracked as active peers in the network.

#### Scenario: Successful peer registration
- **WHEN** a peer sends POST request to `/register` with valid IP and port in JSON body
- **THEN** the tracker SHALL generate a unique peer_id
- **AND** store the peer information (peer_id, IP, port, timestamp) in the active peer registry
- **AND** return HTTP 200 with JSON response containing the assigned peer_id

#### Scenario: Registration with custom peer_id
- **WHEN** a peer sends POST request to `/register` with IP, port, and custom peer_id
- **THEN** the tracker SHALL use the provided peer_id if not already taken
- **AND** store the peer information with the custom peer_id
- **AND** return HTTP 200 with confirmation

#### Scenario: Registration with duplicate peer_id
- **WHEN** a peer attempts to register with a peer_id that already exists in the registry
- **THEN** the tracker SHALL update the existing peer entry with new IP, port, and timestamp
- **AND** return HTTP 200 with message indicating the peer was updated

#### Scenario: Invalid registration data
- **WHEN** a peer sends registration request with missing or malformed IP/port
- **THEN** the tracker SHALL reject the request
- **AND** return HTTP 400 with JSON error message describing the validation failure

### Requirement: Tracker Update
The tracker server SHALL maintain a list of registered peers and ensure thread-safe concurrent access to the peer registry.

#### Scenario: Peer registry maintains active peers
- **WHEN** multiple peers register successfully
- **THEN** the tracker SHALL store all peers in the registry
- **AND** the registry SHALL be accessible for peer discovery requests

#### Scenario: Thread-safe registry updates
- **WHEN** multiple peers attempt to register concurrently
- **THEN** the tracker SHALL use locking mechanisms to ensure thread-safe updates to the registry
- **AND** all registration operations SHALL complete without data corruption

### Requirement: Peer Discovery
The tracker server SHALL provide an endpoint for peers to request and receive the current list of registered peers, enabling them to discover other peers for establishing P2P connections.

#### Scenario: List all registered peers
- **WHEN** a peer sends GET request to `/peers`
- **THEN** the tracker SHALL return HTTP 200 with JSON array of registered peers
- **AND** each peer entry SHALL include peer_id, IP address, and port number

#### Scenario: Empty peer list
- **WHEN** a peer requests the peer list and no other peers are registered
- **THEN** the tracker SHALL return HTTP 200 with an empty JSON array

#### Scenario: Exclude requesting peer from list
- **WHEN** a peer sends GET request to `/peers?exclude={peer_id}`
- **THEN** the tracker SHALL return the list of active peers excluding the specified peer_id
- **AND** this allows a peer to discover other peers without seeing itself

#### Scenario: Peer count query
- **WHEN** a peer sends GET request to `/peers/count`
- **THEN** the tracker SHALL return HTTP 200 with JSON object containing the count of registered peers

### Requirement: Connection Setup Support
The tracker server SHALL provide sufficient peer information to enable peers to initiate direct P2P TCP connections using the IP addresses and ports obtained from the tracking list.

#### Scenario: Peer information contains connection details
- **WHEN** a peer retrieves the peer list from the tracker
- **THEN** each peer entry SHALL include the IP address and port required for TCP connection establishment
- **AND** the information SHALL be in a format directly usable for socket connection

#### Scenario: Peer establishes P2P connection using discovered information
- **WHEN** a peer obtains another peer's IP and port from the tracker
- **THEN** the peer SHALL be able to create a TCP socket connection to that IP:port
- **AND** establish direct P2P communication without further tracker involvement

### Requirement: Graceful Peer Unregistration
The tracker server SHALL allow peers to explicitly unregister when leaving the network, enabling immediate removal from the peer list.

#### Scenario: Successful unregistration
- **WHEN** a peer sends DELETE request to `/unregister` with its peer_id
- **THEN** the tracker SHALL immediately remove the peer from the registry
- **AND** return HTTP 200 with confirmation
- **AND** the peer SHALL NOT appear in subsequent peer discovery responses

#### Scenario: Unregister non-existent peer
- **WHEN** a peer attempts to unregister a peer_id that does not exist
- **THEN** the tracker SHALL return HTTP 404 with error message
- **AND** indicate the peer was not found in the registry

### Requirement: Peer Status Query
The tracker server SHALL provide an endpoint to query the status and details of a specific registered peer by its peer_id.

#### Scenario: Query existing peer status
- **WHEN** a client sends GET request to `/peer/{peer_id}`
- **THEN** the tracker SHALL return HTTP 200 with JSON object containing peer details
- **AND** the response SHALL include peer_id, IP, and port

#### Scenario: Query non-existent peer
- **WHEN** a client requests status for a peer_id not in the registry
- **THEN** the tracker SHALL return HTTP 404 with error message

### Requirement: Tracker Server Configuration
The tracker server SHALL support configuration of critical parameters including listening host and port through command-line arguments.

#### Scenario: Start tracker with default settings
- **WHEN** the tracker is started via `python start_tracker.py` without arguments
- **THEN** the tracker SHALL listen on default host (0.0.0.0) and port (8000)

#### Scenario: Start tracker with custom port
- **WHEN** the tracker is started with `python start_tracker.py --port 9000`
- **THEN** the tracker SHALL listen on port 9000
- **AND** be accessible at `http://{host}:9000`

#### Scenario: Python version validation
- **WHEN** the tracker is started with Python version less than 3.6
- **THEN** the tracker SHALL print error message indicating Python 3.6+ is required
- **AND** exit with non-zero status code

### Requirement: Peer Client API
The peer client module SHALL provide a Python API for peers to register with the tracker, discover other peers, maintain heartbeat, and unregister when leaving the network.

#### Scenario: Peer client registration
- **WHEN** a peer client calls `register(tracker_url, my_ip, my_port)`
- **THEN** the client SHALL send POST request to tracker's `/register` endpoint
- **AND** return the assigned peer_id on success
- **AND** raise exception on failure

#### Scenario: Peer client discovery
- **WHEN** a peer client calls `discover_peers(tracker_url, my_peer_id)`
- **THEN** the client SHALL send GET request to tracker's `/peers?exclude={my_peer_id}`
- **AND** return list of peer dictionaries with IP and port
- **AND** exclude the requesting peer from the list

#### Scenario: Peer client unregistration
- **WHEN** a peer client calls `unregister(tracker_url, peer_id)`
- **THEN** the client SHALL send DELETE request to tracker's `/unregister` endpoint
- **AND** remove the peer from tracker's registry immediately

#### Scenario: Establish P2P connection
- **WHEN** a peer client calls `connect_to_peer(peer_ip, peer_port)`
- **THEN** the client SHALL create a TCP socket connection to the specified IP and port
- **AND** return the connected socket on success
- **AND** raise exception if connection fails

### Requirement: Error Handling and Logging
The tracker server SHALL implement comprehensive error handling and logging to aid debugging and provide visibility into tracker operations.

#### Scenario: Log peer registrations
- **WHEN** a peer successfully registers
- **THEN** the tracker SHALL log the event with peer_id, IP, and port

#### Scenario: Handle socket errors gracefully
- **WHEN** a socket error occurs during request handling
- **THEN** the tracker SHALL log the error with details
- **AND** return HTTP 500 error to the client
- **AND** continue accepting other requests (do not crash)

#### Scenario: Handle malformed HTTP requests
- **WHEN** the tracker receives a malformed HTTP request
- **THEN** the tracker SHALL log the error
- **AND** return HTTP 400 with error message
- **AND** close the connection gracefully
