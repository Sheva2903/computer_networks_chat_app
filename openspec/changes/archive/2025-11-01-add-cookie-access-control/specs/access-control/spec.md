# access-control Specification Deltas

## ADDED Requirements

### Requirement: Cookie Header Parsing
The system SHALL parse incoming Cookie headers from HTTP requests and make cookie values accessible to route handlers.

#### Scenario: Single Cookie Parsing
- **WHEN** a GET request is received with header `Cookie: auth=true`
- **THEN** the system SHALL parse the Cookie header
- **AND** SHALL extract key-value pair `{'auth': 'true'}`
- **AND** SHALL store parsed cookies in the request object's `cookies` dictionary
- **AND** the value SHALL be accessible as `req.cookies['auth']`

#### Scenario: Multiple Cookies Parsing
- **WHEN** a request includes `Cookie: auth=true; session=abc123; theme=dark`
- **THEN** the system SHALL parse all cookie pairs separated by semicolons
- **AND** SHALL extract `{'auth': 'true', 'session': 'abc123', 'theme': 'dark'}`
- **AND** SHALL strip whitespace from keys and values
- **AND** all cookies SHALL be accessible via the `cookies` dictionary

#### Scenario: No Cookie Header
- **WHEN** a request is received without a Cookie header
- **THEN** the request object's `cookies` dictionary SHALL be empty `{}`
- **AND** accessing non-existent cookie keys SHALL return `None` or raise KeyError (per dict behavior)
- **AND** the request SHALL still be processed normally

#### Scenario: Malformed Cookie Graceful Handling
- **WHEN** a Cookie header contains malformed data (missing `=`, invalid format)
- **THEN** the system SHALL handle the error gracefully
- **AND** SHALL NOT crash or raise unhandled exceptions
- **AND** SHALL either skip the malformed pair or set `cookies` to empty dict
- **AND** SHALL log or print warning about malformed cookie (optional)

### Requirement: Root Path Access Control
The system SHALL enforce authentication for GET requests to the root path `/` by validating the presence and value of the `auth` cookie.

#### Scenario: Authenticated Access Granted
- **WHEN** a GET request to `/` includes `Cookie: auth=true`
- **THEN** the system SHALL validate the cookie value equals `"true"`
- **AND** SHALL return HTTP status 200 OK
- **AND** SHALL serve the content of `/index.html`
- **AND** SHALL set Content-Type header to `text/html`

#### Scenario: Missing Cookie Denied
- **WHEN** a GET request to `/` arrives without any Cookie header
- **THEN** the system SHALL detect the absence of the `auth` cookie
- **AND** SHALL return HTTP status 401 Unauthorized
- **AND** SHALL NOT serve the index page
- **AND** SHALL return a 401 error page/message

#### Scenario: Invalid Cookie Value Denied
- **WHEN** a GET request to `/` includes `Cookie: auth=false` or `Cookie: auth=invalid`
- **THEN** the system SHALL validate the cookie value
- **AND** SHALL determine the value is not `"true"`
- **AND** SHALL return HTTP status 401 Unauthorized
- **AND** SHALL NOT serve the index page

#### Scenario: Wrong Cookie Name Denied
- **WHEN** a GET request to `/` includes `Cookie: token=true` or other cookie names without `auth`
- **THEN** the system SHALL detect the `auth` cookie is missing
- **AND** SHALL return HTTP status 401 Unauthorized
- **AND** SHALL NOT serve the index page

### Requirement: Route Handler Cookie Access
Route handlers registered for path `/` SHALL have access to parsed cookie data from the request object.

#### Scenario: Handler Receives Request with Cookies
- **WHEN** the route handler for GET `/` is invoked
- **THEN** it SHALL receive the request object (or cookies dict) as a parameter
- **AND** SHALL be able to access `req.cookies['auth']` or equivalent
- **AND** SHALL perform validation logic based on cookie values
- **AND** SHALL return appropriate response configuration

#### Scenario: Handler Returns Access Decision
- **WHEN** the `/` handler validates cookies
- **THEN** it SHALL return response configuration dict with `status` key
- **AND** SHALL return `{'status': 200, 'content_path': '/index.html'}` for authenticated requests
- **AND** SHALL return `{'status': 401}` for unauthenticated requests
- **AND** the Response builder SHALL use this configuration

### Requirement: Request Object Cookie Population
The Request class SHALL populate its `cookies` attribute during the `prepare()` method by parsing Cookie headers.

#### Scenario: Cookies Populated During Prepare
- **WHEN** `Request.prepare()` is called with raw HTTP message
- **THEN** it SHALL extract the Cookie header from `req.headers`
- **AND** SHALL parse the Cookie header value into key-value pairs
- **AND** SHALL populate `self.cookies` dictionary with parsed values
- **AND** cookies SHALL be accessible after `prepare()` completes

#### Scenario: Cookie Header Case Insensitivity
- **WHEN** Cookie header appears as `Cookie:`, `cookie:`, or `COOKIE:`
- **THEN** the system SHALL recognize it using case-insensitive header lookup
- **AND** SHALL parse the cookie value correctly regardless of header case
- **AND** cookie names and values SHALL preserve their original case

#### Scenario: Empty Cookie Header
- **WHEN** a request includes `Cookie:` header with empty value
- **THEN** the system SHALL set `cookies` to empty dictionary `{}`
- **AND** SHALL NOT raise an error or exception
- **AND** request processing SHALL continue normally

### Requirement: Concurrent Session Handling
The system SHALL handle multiple concurrent client requests with independent cookie state using thread-per-connection architecture.

#### Scenario: Isolated Request State
- **WHEN** multiple clients send simultaneous GET requests to `/`
- **THEN** each request SHALL have its own Request object instance
- **AND** each Request SHALL have its own independent `cookies` dictionary
- **AND** one client's cookie state SHALL NOT affect another client's cookies
- **AND** thread-per-connection model SHALL ensure isolation

#### Scenario: Concurrent Authenticated and Unauthenticated Requests
- **WHEN** Client A sends GET `/` with `Cookie: auth=true` (authenticated)
- **AND** Client B sends GET `/` without Cookie header (unauthenticated)
- **AND** both requests arrive concurrently
- **THEN** Client A SHALL receive 200 OK with index.html
- **AND** Client B SHALL receive 401 Unauthorized
- **AND** responses SHALL be independent and correct for each client

#### Scenario: Thread Safety of Request Handling
- **WHEN** backend server accepts multiple connections
- **THEN** each connection SHALL be handled in a separate daemon thread
- **AND** each thread SHALL create its own HttpAdapter instance
- **AND** each HttpAdapter SHALL have its own Request and Response objects
- **AND** no shared mutable state SHALL exist between threads (for cookie data)

### Requirement: Authentication State Verification
The system SHALL verify authentication state by checking the exact cookie value `auth=true` with no tolerance for variations.

#### Scenario: Exact Value Match Required
- **WHEN** validating the `auth` cookie for access to `/`
- **THEN** the system SHALL accept ONLY the exact value `"true"` (string)
- **AND** SHALL reject `"True"`, `"TRUE"`, `"1"`, or any other variation
- **AND** comparison SHALL be case-sensitive
- **AND** SHALL use string equality check `cookie_value == "true"`

#### Scenario: Cookie Persistence Across Requests
- **WHEN** a client successfully logs in via POST `/login`
- **THEN** the server SHALL send `Set-Cookie: auth=true`
- **AND** the browser SHALL store this cookie
- **WHEN** the same client sends GET `/` subsequently
- **THEN** the browser SHALL include `Cookie: auth=true` in the request
- **AND** the server SHALL parse and validate this cookie
- **AND** SHALL grant access if cookie value is `"true"`

### Requirement: Unauthorized Response for Root Path
The system SHALL return a properly formatted 401 Unauthorized response when access to `/` is denied due to missing or invalid authentication cookie.

#### Scenario: 401 Response for Unauthenticated Root Access
- **WHEN** GET request to `/` fails authentication check
- **THEN** the response status line SHALL be `HTTP/1.1 401 Unauthorized`
- **AND** the response SHALL include standard headers (Content-Type, Content-Length, Date)
- **AND** the response body SHALL contain text indicating "401 Unauthorized"
- **AND** the response SHALL be properly formatted as HTTP/1.1

#### Scenario: No Set-Cookie on 401 for Root
- **WHEN** returning 401 Unauthorized for GET `/` due to missing auth cookie
- **THEN** the response SHALL NOT include Set-Cookie headers
- **AND** no new cookies SHALL be created
- **AND** client's existing cookies SHALL remain unchanged

### Requirement: Integration with Existing Authentication Flow
Cookie-based access control SHALL integrate seamlessly with the existing login authentication from Task 1A.

#### Scenario: Complete Authentication Flow
- **WHEN** an unauthenticated user attempts GET `/`
- **THEN** SHALL receive 401 Unauthorized
- **WHEN** the user navigates to `/login.html` and submits valid credentials
- **THEN** POST `/login` SHALL validate and return 200 with `Set-Cookie: auth=true`
- **AND** browser SHALL store the cookie
- **WHEN** user then attempts GET `/` again
- **THEN** browser SHALL include stored cookie in request
- **AND** server SHALL parse cookie and grant access
- **AND** SHALL return 200 OK with index.html content

#### Scenario: Direct Root Access After Login
- **WHEN** user successfully logs in via POST `/login`
- **THEN** the login response SHALL include both Set-Cookie header AND index.html content
- **AND** subsequent GET requests to `/` SHALL be validated via cookie
- **AND** SHALL NOT require re-login as long as cookie is present

### Requirement: Error Handling and Edge Cases
The system SHALL handle various error conditions gracefully without crashing when processing cookies for access control.

#### Scenario: Request Object Without Cookies Attribute
- **WHEN** accessing `req.cookies` before parsing
- **THEN** SHALL either return empty dict `{}` or raise AttributeError
- **AND** SHALL be handled gracefully in route handler
- **AND** SHALL treat as unauthenticated request

#### Scenario: Cookie Header Parsing Exception
- **WHEN** Cookie header contains unexpected characters or format
- **THEN** the parsing logic SHALL catch exceptions
- **AND** SHALL log or print error message (optional)
- **AND** SHALL set `req.cookies` to empty dictionary
- **AND** SHALL continue request processing (treat as unauthenticated)

#### Scenario: None or Empty String Cookie Values
- **WHEN** Cookie header is `Cookie: auth=` (empty value)
- **THEN** the parsed value SHALL be empty string `""`
- **AND** validation SHALL fail (`"" != "true"`)
- **AND** SHALL return 401 Unauthorized

#### Scenario: Route Handler Exception Handling
- **WHEN** the `/` route handler encounters an error during cookie validation
- **THEN** the system SHALL catch exceptions in `handle_client`
- **AND** SHALL return 500 Internal Server Error or 401 Unauthorized
- **AND** SHALL NOT crash the server thread
- **AND** SHALL log error details for debugging
