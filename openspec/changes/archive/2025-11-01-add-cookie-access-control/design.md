# Design Document: Cookie-Based Access Control

## Context
This design implements Task 1B of the CO3094 Computer Networks project, building upon Task 1A's login authentication system. Task 1A established credential validation and cookie-setting mechanisms; Task 1B extends this to enforce access control on protected resources.

**Background:**
- HTTP is stateless - each request is independent
- Cookies provide stateful sessions by storing client-side data
- The login endpoint (Task 1A) sets `auth=true` cookie upon successful authentication
- The root path `/` must be protected to allow only authenticated access

**Constraints:**
- Must use raw socket programming (no Flask/Django)
- Must maintain educational clarity for students
- Must integrate with existing WeApRous framework
- Python 3.6+ compatibility required
- Thread-per-connection architecture already implemented

**Stakeholders:**
- Students learning web security fundamentals
- Course instructors evaluating protocol implementation
- Users accessing the web application

## Goals / Non-Goals

**Goals:**
1. Implement cookie parsing from HTTP request headers
2. Enforce authentication check on GET `/` requests
3. Serve index.html only when `auth=true` cookie is present
4. Return 401 Unauthorized for missing/invalid cookies
5. Maintain thread safety for concurrent connections
6. Handle malformed cookie headers gracefully
7. Integrate seamlessly with Task 1A authentication flow

**Non-Goals:**
- Cookie expiration or timeout mechanisms
- Session storage or server-side session management
- Secure cookie flags (HttpOnly, Secure, SameSite)
- HTTPS/TLS encryption
- CSRF protection
- Multiple authentication methods (OAuth, JWT, etc.)
- User session persistence across server restarts
- Cookie signing or encryption
- Advanced authorization (roles, permissions)

## Decisions

### Decision 1: Cookie Parsing Location
**Choice:** Parse cookies in `Request.prepare()` method  
**Rationale:**
- Centralizes cookie parsing logic in Request class
- Makes cookies available to all route handlers via `req.cookies`
- Follows existing pattern of request parsing during `prepare()`
- Separates concerns: Request handles parsing, handlers handle logic

**Alternatives considered:**
- Parse in HttpAdapter: Violates separation of concerns
- Parse in route handlers: Code duplication, error-prone
- Use external library: Against project constraints (no external deps)

### Decision 2: Cookie Storage Format
**Choice:** Store parsed cookies as Python dictionary `{'key': 'value'}`  
**Rationale:**
- Simple, idiomatic Python data structure
- Easy lookup: `req.cookies.get('auth')`
- Aligns with HTTP cookie format (key-value pairs)
- No need for custom data structures (educational simplicity)

**Alternatives considered:**
- List of tuples: Harder to access, requires iteration
- Custom Cookie class: Over-engineering for simple use case
- CaseInsensitiveDict: Cookie names are case-sensitive per RFC 6265

### Decision 3: Access Control Implementation Pattern
**Choice:** Route handler performs cookie validation and returns status code  
**Rationale:**
- Keeps business logic in application layer (start_sampleapp.py)
- HttpAdapter remains protocol-agnostic
- Easy to add different access control rules per route
- Consistent with Task 1A pattern (handler returns response config dict)

**Alternatives considered:**
- Middleware/decorator pattern: Too complex for educational project
- HttpAdapter-level checking: Mixes protocol and business logic
- Separate authorization service: Over-engineering for one protected route

### Decision 4: Concurrent Request Handling
**Choice:** Rely on existing thread-per-connection architecture with independent Request objects  
**Rationale:**
- Already implemented in `daemon/backend.py` (daemon threads)
- Each thread creates its own HttpAdapter → Request → Response chain
- No shared mutable state between requests
- Python dict operations on local variables are naturally thread-safe

**Alternatives considered:**
- Thread synchronization (locks): Not needed, no shared state
- Connection pooling: Out of scope, would complicate implementation
- Async/await: Not compatible with existing socket-based architecture

### Decision 5: Error Handling Strategy
**Choice:** Graceful degradation - treat malformed cookies as missing cookies  
**Rationale:**
- Security-first: deny access on parse error
- Prevents server crashes from malicious input
- Simple mental model: "if not valid, treat as unauthenticated"
- Maintains server availability

**Alternatives considered:**
- Return 400 Bad Request: Leaks information about cookie format
- Crash server: Unacceptable for availability
- Log and proceed: Chosen approach includes optional logging

### Decision 6: Cookie Value Validation
**Choice:** Exact string match `cookie_value == "true"` (case-sensitive)  
**Rationale:**
- Explicit and predictable behavior
- Matches Task 1A cookie value: `Set-Cookie: auth=true`
- No ambiguity about "TRUE", "True", "1", etc.
- Simple to implement and test

**Alternatives considered:**
- Case-insensitive: Could accept "True", "TRUE" but adds complexity
- Boolean conversion: Strings don't auto-convert to bool in Python
- Truthy check: Too permissive (any non-empty value would pass)

## Technical Design

### Architecture Flow

```
┌─────────────┐
│   Browser   │
│             │
│ Cookie:     │
│ auth=true   │
└──────┬──────┘
       │ GET / HTTP/1.1
       │ Cookie: auth=true
       ▼
┌──────────────────┐
│  Backend Server  │
│  (daemon/backend)│
│                  │
│  Thread Pool     │
└────────┬─────────┘
         │ spawn thread
         ▼
┌──────────────────────┐
│   HttpAdapter        │
│   handle_client()    │
│                      │
│   1. recv() HTTP msg │
│   2. req.prepare()   │─────┐
│   3. Call handler    │     │
│   4. Build response  │     │
│   5. sendall()       │     │
└──────────────────────┘     │
                              │
         ┌────────────────────┘
         ▼
┌──────────────────────────┐
│   Request Object         │
│   prepare(msg, routes)   │
│                          │
│   Parse headers          │
│   Extract Cookie header  │────┐
│   Parse cookie string    │    │
│   Store in self.cookies  │◄───┘
└────────┬─────────────────┘
         │ cookies populated
         ▼
┌──────────────────────────┐
│   Route Handler          │
│   GET / (start_sampleapp)│
│                          │
│   1. Get req.cookies     │
│   2. Check auth == true  │
│   3. Return config dict  │
│      - 200 + index.html  │
│      - OR 401            │
└────────┬─────────────────┘
         │ response config
         ▼
┌──────────────────────────┐
│   Response Object        │
│   build_response(req)    │
│                          │
│   - Set status code      │
│   - Load content         │
│   - Format headers       │
│   - Return HTTP bytes    │
└──────────────────────────┘
```

### Data Flow

**1. Cookie Parsing (Request.prepare)**
```python
# Input: Raw HTTP message
"""
GET / HTTP/1.1
Host: 127.0.0.1:8000
Cookie: auth=true; session=xyz
"""

# Process:
cookie_header = headers.get('cookie', '')  # "auth=true; session=xyz"
pairs = cookie_header.split(';')            # ["auth=true", " session=xyz"]
for pair in pairs:
    if '=' in pair:
        key, value = pair.split('=', 1)    # "auth", "true"
        self.cookies[key.strip()] = value.strip()

# Output: self.cookies = {'auth': 'true', 'session': 'xyz'}
```

**2. Access Control Check (Route Handler)**
```python
# Input: Request object with cookies
def index(req):
    # Check authentication
    auth_cookie = req.cookies.get('auth', '')
    is_authenticated = (auth_cookie == 'true')
    
    # Return decision
    if is_authenticated:
        return {'status': 200, 'content_path': '/index.html'}
    else:
        return {'status': 401}
```

**3. Response Building (HttpAdapter.handle_client)**
```python
# Input: Handler return value
handler_result = req.hook(req)  # {'status': 401}

# Process:
if handler_result and isinstance(handler_result, dict):
    if 'status' in handler_result:
        resp.status_code = handler_result['status']  # 401
    if 'content_path' in handler_result:
        req.path = handler_result['content_path']    # (not present)

# Build response
response = resp.build_response(req)  # Calls build_unauthorized() for 401

# Output: HTTP/1.1 401 Unauthorized\r\n...
```

### Thread Safety Analysis

**Per-Request Isolation:**
```
Thread 1:                     Thread 2:
HttpAdapter instance 1        HttpAdapter instance 2
  ├─ Request instance 1         ├─ Request instance 2
  │   └─ cookies = {}           │   └─ cookies = {}
  └─ Response instance 1        └─ Response instance 2

No shared state between threads!
```

**Why it's thread-safe:**
1. Each `handle_client()` call runs in separate thread (daemon thread)
2. Each thread creates its own `Request()` and `Response()` instances
3. `self.cookies` is a local instance variable, not shared
4. No global state or class variables used for cookie data
5. Python dict operations on local vars don't need locks

**What could break thread safety (and we avoid):**
- ❌ Global `cookies = {}` variable (we use `self.cookies`)
- ❌ Class variable `Request.cookies = {}` (we use instance variable)
- ❌ Shared dictionary modified by multiple threads (we don't share)

## Risks / Trade-offs

### Risk 1: Cookie Tampering
**Risk:** Client can modify cookie value to `auth=true` without logging in  
**Likelihood:** High (trivial with browser DevTools or curl)  
**Impact:** Unauthorized access to protected resources  
**Mitigation (out of scope for Task 1B):**
- Cookie signing/encryption (requires secret key)
- Server-side session storage (requires session database)
- HTTPS only + secure cookies
**Current approach:** Accept risk for educational project demonstrating concepts

### Risk 2: Malformed Cookie Header DoS
**Risk:** Client sends malformed cookies to crash server  
**Likelihood:** Medium (requires malicious intent)  
**Impact:** Server thread crashes, connection fails  
**Mitigation:**
- Try-except around cookie parsing
- Treat parse errors as empty cookies (deny access)
- Server continues running (only affected thread exits)
- Log errors for debugging

### Risk 3: Performance with Large Cookie Headers
**Risk:** Very large cookie headers slow down parsing  
**Likelihood:** Low (browsers limit cookie size to ~4KB)  
**Impact:** Slight delay in request processing  
**Mitigation:**
- Accept limitation (educational project, not production)
- Could add header size limits in future
- Python string operations efficient for small inputs

### Trade-off 1: Simplicity vs Security
**Chosen:** Simple string comparison for authentication  
**Benefit:** Easy to understand and implement  
**Cost:** No cryptographic protection against cookie forgery  
**Justification:** Educational focus on protocol mechanics, not production security

### Trade-off 2: Parse Location (Request class) vs Lazy Parsing
**Chosen:** Parse cookies eagerly in `prepare()`  
**Benefit:** Cookies always available, consistent behavior  
**Cost:** Parses even when route doesn't need cookies (small overhead)  
**Justification:** Predictable behavior, small performance cost acceptable

### Trade-off 3: Dictionary vs Custom Cookie Object
**Chosen:** Plain Python dictionary for `self.cookies`  
**Benefit:** Simple, familiar, no new concepts for students  
**Cost:** No type safety, no methods like `.get_secure()`  
**Justification:** Keeps code simple and educational

## Migration Plan

### Implementation Steps (Order Matters)
1. **Cookie Parsing** (`daemon/request.py`)
   - Implement parsing logic in existing TODO location
   - No breaking changes (adds functionality)
   - Rollback: Comment out parsing code

2. **Root Handler** (`start_sampleapp.py`)
   - Add new route handler for GET `/`
   - No changes to existing routes
   - Rollback: Remove route decorator

3. **Testing** (curl + browser)
   - Verify end-to-end flow works
   - Check both success and failure cases
   - Rollback: Restore previous version if critical bugs

### Deployment Order
1. Deploy cookie parsing (enables functionality, doesn't break anything)
2. Deploy root handler (enforces access control)
3. Test with multiple clients
4. Monitor server logs for errors

### Rollback Strategy
**If critical bug found:**
1. Comment out GET `/` route handler in `start_sampleapp.py`
   - Returns to "no access control" state
   - Login still works, but root path unprotected
2. If cookie parsing causes crashes:
   - Set `self.cookies = {}` without parsing
   - Effectively disables access control
3. Restart server to apply changes

**Testing before full deployment:**
- Test locally with curl scripts
- Test in browser with DevTools monitoring
- Test concurrent requests with multiple curl calls
- Verify no crashes with malformed input

### Backward Compatibility
**Preserved:**
- Task 1A login flow unchanged
- Existing POST `/login` handler works identically
- Response status codes and cookie setting unchanged
- All existing imports and dependencies unchanged

**New behavior:**
- GET `/` now requires authentication (was not previously implemented)
- Request object now has `cookies` attribute populated
- No breaking changes to existing functionality

## Open Questions

1. **Should we implement cookie expiration?**
   - **Current answer:** No, out of scope for Task 1B
   - Task focuses on basic cookie-based access control
   - Expiration adds complexity without addressing core learning objectives
   - Could be future enhancement (Task 1C?)

2. **How to handle case sensitivity of cookie names?**
   - **Current answer:** Preserve original case, match exactly
   - RFC 6265 specifies cookie names are case-sensitive
   - Keeps implementation simple and correct per spec

3. **Should we log cookie parsing errors?**
   - **Current answer:** Optional, print to console for debugging
   - Helps students understand what's happening
   - Production systems would use proper logging
   - Use print statements consistent with existing code style

4. **What if client sends duplicate cookie names?**
   - **Current answer:** Last value wins (dict behavior)
   - Example: `Cookie: auth=false; auth=true` → `cookies['auth'] = 'true'`
   - Acceptable for educational project
   - Real-world: HTTP spec says this is undefined behavior

5. **Should GET `/` redirect to `/login.html` instead of 401?**
   - **Current answer:** Return 401 per task requirements
   - Task explicitly requires 401 Unauthorized response
   - Redirect would be 302 Found (different concept)
   - Could mention alternative approach in documentation

## Implementation Notes

### Key Files and Line Numbers
- `daemon/request.py:142` - TODO comment for cookie parsing
- `daemon/request.py:~61` - Initialize `self.cookies = None` or `{}`
- `daemon/httpadapter.py:100-120` - `handle_client()` method
- `start_sampleapp.py:~42` - Add GET `/` route handler after login handler

### Testing Commands Reference
```bash
# Start server
python3 start_sampleapp.py --server-ip 127.0.0.1 --server-port 8000

# Test unauthenticated (should fail)
curl -v http://127.0.0.1:8000/

# Test login + cookie file
curl -v -c cookies.txt -X POST http://127.0.0.1:8000/login \
     -d "username=admin&password=password"

# Test authenticated (should succeed)
curl -v -b cookies.txt http://127.0.0.1:8000/

# Test manual cookie (should succeed)
curl -v -H "Cookie: auth=true" http://127.0.0.1:8000/

# Test wrong value (should fail)
curl -v -H "Cookie: auth=false" http://127.0.0.1:8000/
```

### Code Style Reminders
- 4-space indentation
- snake_case for functions/variables
- Use `.format()` for string formatting (Python 3.6 compatible)
- Add docstrings with `:param` and `:rtype` notation
- Print debug messages with `[ComponentName]` prefix
- Handle both bytes and strings properly (encode/decode)

## Success Criteria

Task 1B is complete when:
- ✅ Cookie header parsing implemented and tested
- ✅ GET `/` route handler added with authentication check
- ✅ Authenticated requests (with `auth=true` cookie) return 200 + index.html
- ✅ Unauthenticated requests return 401 Unauthorized
- ✅ Invalid cookie values return 401 Unauthorized
- ✅ Concurrent requests handled correctly
- ✅ Malformed cookies handled gracefully (no crashes)
- ✅ Integration with Task 1A preserved (login flow works)
- ✅ Browser demonstration works end-to-end
- ✅ All test cases pass (curl scripts)
- ✅ Code follows project conventions
- ✅ Documentation and comments added
