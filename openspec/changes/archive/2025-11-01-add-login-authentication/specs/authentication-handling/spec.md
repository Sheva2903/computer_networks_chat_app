# authentication-handling Specification Deltas

## ADDED Requirements

### Requirement: Login Credential Validation
The system SHALL validate submitted login credentials against expected values when processing POST requests to `/login`.

#### Scenario: Valid Credentials Accepted
- **WHEN** a POST request is received at `/login` with body `username=admin&password=password`
- **THEN** the system SHALL recognize the credentials as valid
- **AND** SHALL proceed to set authentication cookie
- **AND** SHALL return HTTP status 200 OK

#### Scenario: Invalid Username Rejected
- **WHEN** a POST request is received at `/login` with body `username=wronguser&password=password`
- **THEN** the system SHALL recognize the credentials as invalid
- **AND** SHALL return HTTP status 401 Unauthorized
- **AND** SHALL NOT set authentication cookie

#### Scenario: Invalid Password Rejected
- **WHEN** a POST request is received at `/login` with body `username=admin&password=wrongpass`
- **THEN** the system SHALL recognize the credentials as invalid
- **AND** SHALL return HTTP status 401 Unauthorized
- **AND** SHALL NOT set authentication cookie

#### Scenario: Missing Credentials Rejected
- **WHEN** a POST request is received at `/login` with incomplete or missing username/password fields
- **THEN** the system SHALL treat the request as invalid
- **AND** SHALL return HTTP status 401 Unauthorized

### Requirement: Authentication Cookie Management
The system SHALL set an authentication cookie in the HTTP response to indicate successful login.

#### Scenario: Cookie Set on Success
- **WHEN** login credentials are validated successfully
- **THEN** the response SHALL include header `Set-Cookie: auth=true`
- **AND** the cookie SHALL be set before sending the response
- **AND** subsequent requests from the client SHALL include this cookie

#### Scenario: No Cookie on Failure
- **WHEN** login credentials are invalid
- **THEN** the response SHALL NOT include Set-Cookie header
- **AND** no authentication state SHALL be established

### Requirement: Success Response Content
The system SHALL serve the index page content upon successful authentication.

#### Scenario: Index Page Served on Login Success
- **WHEN** POST `/login` succeeds with valid credentials
- **THEN** the response body SHALL contain the content of `/index.html`
- **AND** the Content-Type header SHALL be `text/html`
- **AND** the response status SHALL be 200 OK
- **AND** the Set-Cookie header SHALL be present

### Requirement: Unauthorized Response
The system SHALL return a 401 Unauthorized HTTP response when login fails.

#### Scenario: 401 Status on Invalid Login
- **WHEN** POST `/login` receives invalid credentials
- **THEN** the response status line SHALL be `HTTP/1.1 401 Unauthorized`
- **AND** the response body SHALL indicate authorization failure
- **AND** the Content-Type SHALL be `text/html` or `text/plain`

#### Scenario: Minimal 401 Response Content
- **WHEN** building a 401 Unauthorized response
- **THEN** the response SHALL include standard headers (Content-Type, Content-Length, Date)
- **AND** the response body SHALL contain text such as "401 Unauthorized"
- **AND** the response SHALL be properly formatted HTTP/1.1

### Requirement: POST Body Parsing
The system SHALL parse URL-encoded form data from POST request bodies to extract login parameters.

#### Scenario: Form Data Extraction
- **WHEN** a POST request with Content-Type `application/x-www-form-urlencoded` is received
- **THEN** the system SHALL read the request body based on Content-Length header
- **AND** SHALL parse key-value pairs separated by `&` characters
- **AND** SHALL make parsed parameters available to the route handler

#### Scenario: Username and Password Parameters
- **WHEN** parsing body data `username=admin&password=password`
- **THEN** the parsed result SHALL contain `{'username': 'admin', 'password': 'password'}`
- **AND** these values SHALL be accessible to the login handler for validation

### Requirement: Route Handler Response Contract
Route handlers SHALL return structured response configuration to control HTTP status, cookies, and content.

#### Scenario: Handler Returns Response Configuration
- **WHEN** a route handler completes execution
- **THEN** it SHALL return a dictionary with keys: `status`, `cookies` (optional), `content_path` (optional)
- **AND** the `status` value SHALL be a valid HTTP status code (200, 401, etc.)
- **AND** the Response class SHALL use this configuration to build the HTTP response

#### Scenario: Login Handler Success Return
- **WHEN** the `/login` handler validates credentials successfully
- **THEN** it SHALL return `{'status': 200, 'cookies': {'auth': 'true'}, 'content_path': '/index.html'}`
- **AND** the Response SHALL interpret this to set status 200, Set-Cookie header, and load index.html content

#### Scenario: Login Handler Failure Return
- **WHEN** the `/login` handler validation fails
- **THEN** it SHALL return `{'status': 401}`
- **AND** the Response SHALL interpret this to build a 401 Unauthorized response with no cookies

### Requirement: Response Status Code Handling
The Response class SHALL support configurable HTTP status codes beyond the default 200 OK.

#### Scenario: Custom Status Code in Response Header
- **WHEN** building an HTTP response with a specified status code
- **THEN** the status line SHALL reflect the code (e.g., `HTTP/1.1 401 Unauthorized`)
- **AND** the reason phrase SHALL match the status code (OK, Unauthorized, Not Found, etc.)

#### Scenario: Default to 200 OK
- **WHEN** no explicit status code is provided to Response
- **THEN** the status line SHALL default to `HTTP/1.1 200 OK`
- **AND** existing behavior SHALL remain unchanged for backwards compatibility
