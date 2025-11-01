# Authentication Handling Design

## Context
WeApRous is an educational HTTP framework built from scratch. Currently, the `/login` endpoint exists but lacks actual authentication functionality. This change introduces basic form-based authentication to teach students about:
- Credential validation patterns
- Cookie-based session management
- HTTP status codes (200 OK, 401 Unauthorized)
- Secure response handling

This is a student assignment (Task 1A) requiring implementation of authentication without external frameworks.

## Goals / Non-Goals

**Goals:**
- Implement working credential validation (username=admin, password=password)
- Set authentication cookie (`auth=true`) on successful login
- Return proper HTTP status codes (200 for success, 401 for failure)
- Serve index.html on successful authentication
- Maintain educational clarity and simplicity

**Non-Goals:**
- Production-grade security (bcrypt, JWT, HTTPS)
- Database-backed user management
- Session expiration or token refresh
- CSRF protection or rate limiting
- Multi-user support beyond single hardcoded credential

## Decisions

### Decision 1: Hardcoded Credentials
**Choice:** Use hardcoded username=admin, password=password  
**Rationale:** Simplifies implementation for educational purposes, matches assignment requirements  
**Alternatives considered:**
- Dictionary-based user store: Adds complexity without educational value for this assignment
- File-based credentials: Requires file I/O, out of scope

### Decision 2: Simple Cookie Value
**Choice:** Use `auth=true` as cookie value  
**Rationale:** Boolean flag sufficient for basic auth demonstration  
**Alternatives considered:**
- Session tokens: Requires token generation/storage, too advanced for Task 1A
- Encrypted cookies: Security out of scope for this assignment

### Decision 3: Handler Return Contract
**Choice:** Route handlers return dict with `status`, `cookies`, `content_path` keys  
**Rationale:** Provides clean separation between handler logic and response building  
**Example:**
```python
def login(body):
    username = body.get('username')
    password = body.get('password')
    if username == 'admin' and password == 'password':
        return {
            'status': 200,
            'cookies': {'auth': 'true'},
            'content_path': '/index.html'
        }
    else:
        return {
            'status': 401
        }
```

**Alternatives considered:**
- Direct Response object manipulation: Requires handler to import Response, breaks abstraction
- String-based returns: Too simplistic, can't specify status or cookies

### Decision 4: Body Parsing Strategy
**Choice:** Parse URL-encoded form data in `Request.prepare()` method  
**Rationale:** Centralizes parsing logic, available to all handlers via request object  
**Implementation:**
```python
def parse_form_body(self, body_str):
    # Parse "username=admin&password=password" format
    params = {}
    for pair in body_str.split('&'):
        if '=' in pair:
            key, val = pair.split('=', 1)
            params[key] = val
    return params
```

**Alternatives considered:**
- Parse in handler: Duplicates logic, error-prone
- Use urllib.parse.parse_qs: More robust but hides implementation for students

## Architecture

### Request Flow
```
1. Client POSTs to /login with form data
   ↓
2. HttpAdapter.handle_client() reads socket data
   ↓
3. Request.prepare() parses headers + body
   ↓
4. HttpAdapter invokes route hook: handler(request.body)
   ↓
5. Handler validates credentials, returns response config
   ↓
6. Response.build_response() uses config to create HTTP response
   ↓
7. Socket sends response with status + cookies
```

### Component Responsibilities

**Request (`daemon/request.py`):**
- Extract Content-Length from headers
- Read body bytes from socket
- Parse URL-encoded form data
- Store parsed body as dict

**Response (`daemon/response.py`):**
- Accept status code parameter (default 200)
- Store cookies list
- Build Set-Cookie headers
- Generate 401 response when status=401

**HttpAdapter (`daemon/httpadapter.py`):**
- Read full request including body
- Pass parsed body to route handler
- Interpret handler return value
- Configure Response based on handler output

**Login Handler (`start_sampleapp.py`):**
- Receive parsed body dict
- Validate username/password
- Return response configuration

## Data Structures

### Request Body
```python
# After parsing "username=admin&password=secret"
request.body = {
    'username': 'admin',
    'password': 'secret'
}
```

### Handler Return Value
```python
{
    'status': 200 | 401,           # HTTP status code
    'cookies': {'key': 'value'},    # Optional cookies to set
    'content_path': '/path.html'   # Optional content path (for 200)
}
```

### Response Cookie Storage
```python
response.cookies = [
    ('auth', 'true'),
    # Future: ('session_id', 'abc123')
]
```

## Risks / Trade-offs

**Risk:** Plaintext password comparison  
**Mitigation:** Document as educational limitation, note production would use hashing  
**Impact:** Low - assignment scope, not production system

**Risk:** Simple cookie vulnerable to tampering  
**Mitigation:** Acceptable for learning; TODO comment suggests future enhancement  
**Impact:** Low - demonstrates concept, security lecture separate

**Risk:** No Content-Length validation could cause hang on malformed POST  
**Mitigation:** Read exactly Content-Length bytes, timeout on socket  
**Impact:** Medium - edge case handling deferred to future task

**Trade-off:** Hardcoded credentials vs. flexible user management  
**Decision:** Hardcoded for Task 1A simplicity  
**Future:** Task 1B could extend to multi-user with database

## Migration Plan

**Step 1:** Enhance Response class (backwards compatible - defaults maintain current behavior)

**Step 2:** Update Request to parse body (only affects POST requests)

**Step 3:** Modify HttpAdapter hook invocation (changes handler contract - breaking)

**Step 4:** Update login handler implementation

**Rollback:** Revert commit, no data migration needed (stateless system)

## Open Questions

1. **Q:** Should cookie have attributes (Path, HttpOnly, SameSite)?  
   **A:** For Task 1A, simple `auth=true` sufficient. Future task can add attributes.

2. **Q:** How to test 401 response in browser vs. curl?  
   **A:** Browser shows default 401 page. Curl shows full response. Both valid tests.

3. **Q:** Should GET /login serve login.html?  
   **A:** Current `/login` route is POST-only. GET /login.html already works via static file serving. No change needed.

4. **Q:** What if Content-Length header missing on POST?  
   **A:** Return 400 Bad Request. Add validation in HttpAdapter before parsing body.
