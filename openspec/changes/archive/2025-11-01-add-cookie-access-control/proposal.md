# Add Cookie-Based Access Control Proposal

## Why
Task 1A implemented login authentication that sets an `auth=true` cookie upon successful credential validation. However, the index page at `/` is currently accessible to any client without authentication. Task 1B requires implementing cookie-based access control to protect the root resource, ensuring only authenticated users (those with the `auth=true` cookie) can access the index page, while unauthenticated requests receive a 401 Unauthorized response.

This implements a fundamental web security pattern: authentication (Task 1A) establishes identity, and authorization (Task 1B) controls access to resources based on that identity.

## What Changes
- Add cookie parsing to extract and validate `auth=true` cookie from incoming requests
- Implement access control logic in the root `/` route handler to check authentication status
- Serve `index.html` (200 OK) when `auth=true` cookie is present
- Return 401 Unauthorized when cookie is missing, invalid, or has wrong value
- Enhance request cookie handling with proper header parsing
- Implement thread-safe session management for concurrent client connections
- Add comprehensive error handling for malformed cookies and edge cases

## Impact
- Affected specs: `access-control` (new capability)
- Affected code:
  - `daemon/request.py`: Implement cookie parsing in `prepare()` method to populate `req.cookies` dictionary
  - `daemon/httpadapter.py`: Add access control check for GET `/` before serving content
  - `start_sampleapp.py`: Add route handler for GET `/` with cookie validation logic
  - `daemon/backend.py`: Already implements multi-threading (daemon threads per client)
- Educational value: Demonstrates stateful session management, HTTP cookie protocol, authorization vs authentication distinction, and concurrent request handling
- Security: Implements basic access control protecting resources from unauthorized access
