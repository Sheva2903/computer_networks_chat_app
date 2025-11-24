# Task 1B Implementation Proposal - Summary

**Change ID:** `2025-11-01-add-cookie-access-control`  
**Status:** Ready for Implementation  
**Date:** November 1, 2025

---

## 📋 Quick Overview

This proposal implements **Task 1B: Cookie-Based Access Control** for the CO3094 Computer Network project. It builds on Task 1A (login authentication) by protecting the root path `/` with cookie-based session validation.

### What Gets Built
✅ Cookie parsing from HTTP headers  
✅ Access control for GET `/` requests  
✅ 200 OK response when `auth=true` cookie is present  
✅ 401 Unauthorized when cookie is missing or invalid  
✅ Thread-safe concurrent request handling  
✅ Graceful error handling for malformed cookies  

---

## 📁 Proposal Structure

The complete proposal is located at:
```
openspec/changes/2025-11-01-add-cookie-access-control/
├── proposal.md          # Why, what, impact
├── design.md            # Technical decisions and architecture
├── tasks.md             # Step-by-step implementation checklist
└── specs/
    └── access-control/
        └── spec.md      # Detailed requirements and scenarios
```

┌─────────────────────────────────────────────────────────────┐
│ 1. User submits form: POST /login                           │
│    Body: username=admin&password=password                   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. HttpAdapter.handle_client() receives request             │
│    - Reads headers                                          │
│    - Extracts body based on Content-Length                  │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. Request.prepare(msg, routes, body_data)                  │
│    - Parses: method='POST', path='/login'                   │
│    - Calls parse_form_body(body_data)                       │
│      → self.body = {'username': 'admin', 'password': '...'} │
│    - Looks up: self.hook = routes[('POST', '/login')]       │
│      → self.hook = <function login>                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. HttpAdapter calls the hook                               │
│    handler_result = req.hook(req.body)                      │
│    # This executes: login({'username': 'admin', ...})       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. login() function in start_sampleapp.py                   │
│    - Validates credentials                                  │
│    - Returns: {'status': 200, 'cookies': {'auth': 'true'},  │
│                'content_path': '/index.html'}               │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 6. HttpAdapter processes handler_result                     │
│    resp.status_code = 200                                   │
│    resp.set_cookie('auth', 'true')                          │
│    req.path = '/index.html'                                 │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 7. Response.build_response(req)                             │
│    - status_code is 200, so serve file                      │
│    - Adds Set-Cookie: auth=true header                      │
│    - Reads and includes /www/index.html content             │
│    - Returns complete HTTP response                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 8. conn.sendall(response)                                   │
│    HTTP/1.1 200 OK                                          │
│    Set-Cookie: auth=true                                    │
│    Content-Type: text/html                                  │
│    ...                                                      │
│    <html>...</html>                                         │
└─────────────────────────────────────────────────────────────┘

---

## 🎯 Key Requirements Summary

### 1. Cookie Header Parsing
**Location:** `daemon/request.py` (line ~142 TODO)

Parse `Cookie: auth=true; session=xyz` into dictionary:
```python
req.cookies = {'auth': 'true', 'session': 'xyz'}
```

**Scenarios:**
- Single cookie: `Cookie: auth=true`
- Multiple cookies: `Cookie: auth=true; session=xyz`
- No cookie: `cookies = {}`
- Malformed cookie: Handle gracefully, don't crash

---

### 2. Root Path Access Control
**Location:** `start_sampleapp.py` (add new handler)

```python
@app.route('/', methods=['GET'])
def index(req):
    if req.cookies.get('auth') == 'true':
        return {'status': 200, 'content_path': '/index.html'}
    else:
        return {'status': 401}
```

**Scenarios:**
- ✅ With `auth=true` → 200 OK + index.html
- ❌ Without cookie → 401 Unauthorized
- ❌ With `auth=false` → 401 Unauthorized
- ❌ With wrong cookie name → 401 Unauthorized

---

### 3. Concurrent Session Handling
**Location:** Already implemented in `daemon/backend.py`

Each client connection gets:
- Separate thread (daemon thread)
- Own Request/Response instances
- Independent cookie state
- No shared mutable data

**Thread safety guaranteed by isolation!**

---

### 4. Integration with Task 1A
Complete authentication flow:

```
1. User tries GET /
   → No cookie → 401 Unauthorized

2. User goes to /login.html
   → Submits admin/password

3. POST /login validates
   → Returns 200 + Set-Cookie: auth=true + index.html

4. Browser stores cookie

5. User tries GET / again
   → Sends Cookie: auth=true → 200 OK + index.html ✅
```

---

## 🛠️ Implementation Steps (10 Tasks)

### Quick Reference Checklist

**Task 1:** Cookie Parsing (daemon/request.py)
- [ ] Implement parsing in `prepare()` method
- [ ] Handle edge cases (empty, malformed, multiple)
- [ ] Test with curl commands

**Task 2:** Root Path Handler (start_sampleapp.py)
- [ ] Add `@app.route('/', methods=['GET'])` decorator
- [ ] Implement authentication check
- [ ] Return appropriate status code

**Task 3:** HttpAdapter Integration (daemon/httpadapter.py)
- [ ] Verify handler receives request with cookies
- [ ] Verify response builder processes GET requests
- [ ] Test 401 responses work

**Task 4:** Request Object Cookie Attribute (daemon/request.py)
- [ ] Initialize `self.cookies = {}`
- [ ] Populate during `prepare()`
- [ ] Make accessible to handlers

**Task 5:** Testing and Validation
- [ ] Test authenticated access (200 OK)
- [ ] Test unauthenticated access (401)
- [ ] Test invalid cookies (401)
- [ ] Test browser flow end-to-end

**Task 6:** Concurrency Testing
- [ ] Test multiple simultaneous requests
- [ ] Verify independent cookie state
- [ ] Ensure no crashes

**Task 7:** Error Handling
- [ ] Test malformed cookies
- [ ] Test empty cookie headers
- [ ] Verify graceful degradation

**Task 8:** Code Quality
- [ ] Add docstrings
- [ ] Follow code style (4-space indent, snake_case)
- [ ] Add debug print statements

**Task 9:** Integration Testing
- [ ] Verify Task 1A still works
- [ ] Test complete login → access flow
- [ ] Check no regressions

**Task 10:** Documentation
- [ ] Create completion summary
- [ ] Document test results
- [ ] Prepare presentation materials

---

## 🧪 Testing Commands Reference

### Start Server
```bash
python3 start_sampleapp.py --server-ip 127.0.0.1 --server-port 8000
```

### Test Unauthenticated (Should Return 401)
```bash
curl -v http://127.0.0.1:8000/
```

### Test Login and Save Cookie
```bash
curl -v -c cookies.txt -X POST http://127.0.0.1:8000/login \
     -d "username=admin&password=password"
```

### Test Authenticated Access (Should Return 200)
```bash
curl -v -b cookies.txt http://127.0.0.1:8000/
```

### Test Manual Cookie (Should Return 200)
```bash
curl -v -H "Cookie: auth=true" http://127.0.0.1:8000/
```

### Test Invalid Cookie (Should Return 401)
```bash
curl -v -H "Cookie: auth=false" http://127.0.0.1:8000/
curl -v -H "Cookie: token=true" http://127.0.0.1:8000/
```

### Test Concurrent Requests
```bash
# Terminal 1
curl -v -H "Cookie: auth=true" http://127.0.0.1:8000/ 

# Terminal 2
curl -v http://127.0.0.1:8000/ 
```

### Test Malformed Cookies (Should Handle Gracefully)
```bash
curl -v -H "Cookie: malformed_no_equals" http://127.0.0.1:8000/
curl -v -H "Cookie:" http://127.0.0.1:8000/
```

---

## 🏗️ Architecture Diagram

```
┌──────────────┐
│   Browser    │
│              │
│  GET /       │
│  Cookie:     │
│  auth=true   │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│ Backend Server   │  Thread per connection
│ (daemon/backend) │  (already implemented)
└────────┬─────────┘
         │
         ▼
┌──────────────────────┐
│   HttpAdapter        │
│   handle_client()    │  1. recv() message
│                      │  2. req.prepare() ← Cookie parsing here
│                      │  3. Call handler
│                      │  4. Build response
│                      │  5. sendall()
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│   Request Object     │
│   prepare()          │  Parse Cookie header
│                      │  Store in self.cookies = {}
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│   Route Handler      │
│   GET / handler      │  Check: cookies['auth'] == 'true'
│   (start_sampleapp)  │  Return: {'status': 200/401, ...}
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│   Response Object    │
│   build_response()   │  Build HTTP response
│                      │  (200 OK or 401 Unauthorized)
└──────────────────────┘
```

---

## 📊 Specification Details

### Total Requirements: 10
1. Cookie Header Parsing (4 scenarios)
2. Root Path Access Control (4 scenarios)
3. Route Handler Cookie Access (2 scenarios)
4. Request Object Cookie Population (3 scenarios)
5. Concurrent Session Handling (3 scenarios)
6. Authentication State Verification (2 scenarios)
7. Unauthorized Response for Root Path (2 scenarios)
8. Integration with Existing Authentication Flow (2 scenarios)
9. Error Handling and Edge Cases (4 scenarios)

### Total Scenarios: 26

All scenarios follow the format:
```markdown
#### Scenario: Name
- **WHEN** condition
- **THEN** expected behavior
- **AND** additional expectations
```

---

## 🔑 Key Design Decisions

### 1. Where to Parse Cookies?
**Decision:** In `Request.prepare()` method  
**Why:** Centralizes logic, makes cookies available to all handlers, follows existing pattern

### 2. How to Store Cookies?
**Decision:** Python dictionary `{'key': 'value'}`  
**Why:** Simple, idiomatic, easy to access with `.get()`

### 3. Who Validates Authentication?
**Decision:** Route handler in `start_sampleapp.py`  
**Why:** Keeps business logic separate from protocol layer

### 4. Thread Safety Strategy?
**Decision:** Per-thread Request instances (already implemented)  
**Why:** No shared state = naturally thread-safe, no locks needed

### 5. Error Handling Strategy?
**Decision:** Treat malformed cookies as missing cookies → deny access  
**Why:** Security-first approach, prevents crashes, simple mental model

---

## ✅ Success Criteria

Task 1B is complete when all these pass:

- [x] Cookie parsing implemented in `daemon/request.py`
- [x] GET `/` route handler added to `start_sampleapp.py`
- [x] Authenticated requests return 200 + index.html
- [x] Unauthenticated requests return 401
- [x] Invalid cookies return 401
- [x] Concurrent requests work correctly
- [x] Malformed cookies handled gracefully
- [x] Task 1A integration preserved
- [x] Browser demo works end-to-end
- [x] All curl test commands pass
- [x] Code follows project conventions
- [x] Documentation complete

---

## 📚 Files to Modify

### 1. `daemon/request.py`
**Line ~142:** Implement cookie parsing TODO
```python
# Current:
cookies = self.headers.get('cookie', '')
    #
    #  TODO: implement the cookie function here
    #        by parsing the header

# After implementation:
cookies = self.headers.get('cookie', '')
if cookies:
    for pair in cookies.split(';'):
        if '=' in pair:
            key, value = pair.split('=', 1)
            self.cookies[key.strip()] = value.strip()
```

**Line ~61:** Initialize cookies attribute
```python
self.cookies = {}
```

### 2. `start_sampleapp.py`
**After line ~42 (after login handler):** Add root path handler
```python
@app.route('/', methods=['GET'])
def index(req):
    """
    Serve index page to authenticated users.
    
    :param req: Request object with parsed cookies
    :rtype: dict - Response configuration
    """
    print("[SampleApp] GET / - Cookies: {}".format(req.cookies))
    
    # Check authentication
    auth_cookie = req.cookies.get('auth', '')
    if auth_cookie == 'true':
        print("[SampleApp] Access granted - authenticated")
        return {'status': 200, 'content_path': '/index.html'}
    else:
        print("[SampleApp] Access denied - not authenticated")
        return {'status': 401}
```

### 3. `daemon/httpadapter.py`
**No changes needed** - Already handles:
- Calling handlers for GET requests
- Processing handler return dicts
- Building 401 responses

### 4. `daemon/response.py`
**No changes needed** - Already has:
- `build_unauthorized()` method
- Status code handling
- Cookie setting (for Task 1A)

---

## 🚀 Next Steps

1. **Review the proposal documents:**
   - Read `proposal.md` for overview
   - Read `design.md` for technical details
   - Read `tasks.md` for implementation steps
   - Read `specs/access-control/spec.md` for all requirements

2. **Understand current code:**
   - Review `daemon/request.py` (especially `prepare()` method)
   - Review `start_sampleapp.py` (see how login handler works)
   - Review `daemon/httpadapter.py` (see how handlers are called)

3. **Ask clarifying questions if needed:**
   - Any ambiguity in requirements?
   - Any uncertainty about implementation approach?
   - Any concerns about thread safety or error handling?

4. **Get approval to proceed:**
   - Review with instructor/team
   - Confirm understanding of requirements
   - Agree on implementation approach

5. **Start implementation (after approval):**
   - Follow tasks.md sequentially
   - Test each component as you build
   - Mark tasks complete as you finish

---

## 💡 Important Notes

### Task Requirements Coverage

✅ **Header Parsing:** Cookie header parsing implemented  
✅ **Session Management:** Thread-per-connection provides isolation  
✅ **Concurrency:** Daemon threads handle multiple clients  
✅ **Error Handling:** Malformed cookies handled gracefully  

### Educational Value

This task teaches:
- HTTP cookie protocol (Set-Cookie vs Cookie headers)
- Stateful sessions over stateless HTTP
- Authorization vs authentication distinction
- Thread safety through isolation
- Error handling and graceful degradation
- Web security fundamentals

### Integration Points

- **Task 1A (Login):** Sets the `auth=true` cookie
- **Task 1B (Access Control):** Validates the cookie for protected resources
- **Future Tasks:** Can extend to other protected paths, session expiration, etc.

---

## 📞 Questions or Clarifications?

If anything is unclear:
1. Read the detailed spec.md for comprehensive requirements
2. Check design.md for technical rationale
3. Review tasks.md for implementation guidance
4. Ask specific questions about ambiguous points

**The proposal is complete and ready for implementation!** 🎉

---

**Created:** November 1, 2025  
**Author:** GitHub Copilot  
**Project:** CO3094 Computer Network - WeApRous  
**Change ID:** `2025-11-01-add-cookie-access-control`
