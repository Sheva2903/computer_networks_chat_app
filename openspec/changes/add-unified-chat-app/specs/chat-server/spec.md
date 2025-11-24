# Chat Server Specification

## ADDED Requirements

### Requirement: User Authentication with Cookies

The server SHALL authenticate users via POST requests to `/login/` and maintain session state using HTTP cookies.

#### Scenario: Successful login
- **WHEN** a POST request to `/login/` contains valid credentials (username=admin, password=password)
- **THEN** the server SHALL respond with status 200 and Set-Cookie: auth=true header

#### Scenario: Invalid credentials
- **WHEN** a POST request to `/login/` contains invalid credentials
- **THEN** the server SHALL respond with status 401 Unauthorized

#### Scenario: Authenticated access
- **WHEN** a request includes Cookie: auth=true header
- **THEN** the server SHALL allow access to protected endpoints

#### Scenario: Unauthenticated access
- **WHEN** a request to protected endpoint lacks auth=true cookie
- **THEN** the server SHALL respond with status 401 Unauthorized

### Requirement: Peer Registration

The server SHALL accept peer registration via POST to `/submit-info/` to maintain a directory of online peers.

#### Scenario: Register peer information
- **WHEN** authenticated user POSTs to `/submit-info/` with {ip, port}
- **THEN** server SHALL store peer's IP and port associated with username

#### Scenario: Registration requires authentication
- **WHEN** unauthenticated user POSTs to `/submit-info/`
- **THEN** server SHALL respond with 401 Unauthorized

### Requirement: Peer Discovery

The server SHALL provide peer discovery via GET to `/peers/` returning list of online peers.

#### Scenario: Retrieve peer list
- **WHEN** authenticated user GETs `/peers/`
- **THEN** server SHALL return JSON array of {username, ip, port} for all online peers

#### Scenario: Discovery requires authentication
- **WHEN** unauthenticated user GETs `/peers/`
- **THEN** server SHALL respond with 401 Unauthorized

### Requirement: Channel Management

The server SHALL support channel creation and membership via `/add-list/` and `/get-list/` endpoints.

#### Scenario: Create new channel
- **WHEN** authenticated user POSTs to `/add-list/` with {channel: "general"}
- **THEN** server SHALL create channel and add user as member

#### Scenario: Join existing channel
- **WHEN** authenticated user POSTs to `/add-list/` with existing channel name
- **THEN** server SHALL add user to channel members if not already member

#### Scenario: List user channels
- **WHEN** authenticated user GETs `/get-list/`
- **THEN** server SHALL return JSON array of channel names user belongs to

#### Scenario: Channel operations require authentication
- **WHEN** unauthenticated user accesses channel endpoints
- **THEN** server SHALL respond with 401 Unauthorized

### Requirement: Concurrent Request Handling

The server SHALL handle multiple concurrent client connections using thread-per-request model.

#### Scenario: Multiple simultaneous requests
- **WHEN** multiple clients send requests simultaneously
- **THEN** server SHALL process each request in separate thread without blocking

#### Scenario: Thread-safe state management
- **WHEN** concurrent requests modify shared state
- **THEN** server SHALL use locking to prevent race conditions

### Requirement: Error Handling

The server SHALL provide appropriate HTTP error responses for invalid requests.

#### Scenario: Malformed JSON
- **WHEN** request body contains invalid JSON
- **THEN** server SHALL respond with 400 Bad Request

#### Scenario: Missing required fields
- **WHEN** request lacks required fields
- **THEN** server SHALL respond with 400 Bad Request and error message

#### Scenario: Server error
- **WHEN** unexpected server error occurs
- **THEN** server SHALL respond with 500 Internal Server Error
