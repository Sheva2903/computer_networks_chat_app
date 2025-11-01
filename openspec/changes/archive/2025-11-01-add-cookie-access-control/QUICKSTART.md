# 🚀 Task 1B Quick Start Implementation Guide

**Change ID:** `2025-11-01-add-cookie-access-control`  
**Status:** Ready to Implement  
**Time Estimate:** 4-6 hours

---

## 📋 Pre-Implementation Checklist

Before you start coding:

- [ ] Task 1A is complete and working
- [ ] You can successfully log in via POST `/login`
- [ ] Browser stores `auth=true` cookie after login
- [ ] You have test environment ready (curl, browser)
- [ ] You understand the complete flow diagram
- [ ] Proposal has been reviewed and approved

---

## 🎯 Implementation in 3 Main Steps

### Step 1: Cookie Parsing (30 minutes)

**File:** `daemon/request.py`

**Location:** Line ~142 (look for TODO comment)

**What to do:**
```python
# Find this code (around line 140-143):
cookies = self.headers.get('cookie', '')
    #
    #  TODO: implement the cookie function here
    #        by parsing the header

# Replace with:
cookies = self.headers.get('cookie', '')
if cookies:
    # Parse cookie header: "auth=true; session=xyz"
    for pair in cookies.split(';'):
        pair = pair.strip()
        if '=' in pair:
            key, value = pair.split('=', 1)
            self.cookies[key.strip()] = value.strip()
    print("[Request] Parsed cookies: {}".format(self.cookies))
```

**Also find and fix:** Line ~61 (initialization)
```python
# Change from:
self.cookies = None

# To:
self.cookies = {}
```

**Test it:**
```bash
# Start server
python3 start_sampleapp.py

# In another terminal, send request with cookie
curl -v -H "Cookie: auth=true" http://127.0.0.1:8000/login
```

**Expected:** You should see `[Request] Parsed cookies: {'auth': 'true'}` in server logs

---

### Step 2: Add Root Path Handler (20 minutes)

**File:** `start_sampleapp.py`

**Location:** After the `login()` function (around line 75)

**What to add:**
```python
@app.route('/', methods=['GET'])
def index(req):
    """
    Serve index page to authenticated users only.

    Checks for presence and value of 'auth' cookie. Returns index.html
    if authentication is valid, otherwise returns 401 Unauthorized.

    :param req: Request object with parsed cookies.
    :rtype: dict: Response configuration with status code and optional content path.
    """
    print("[SampleApp] GET / - Cookies: {}".format(req.cookies))
    
    # Check authentication cookie
    auth_cookie = req.cookies.get('auth', '')
    is_authenticated = (auth_cookie == 'true')
    
    if is_authenticated:
        print("[SampleApp] Access granted - authenticated user")
        return {
            'status': 200,
            'content_path': '/index.html'
        }
    else:
        print("[SampleApp] Access denied - authentication required")
        return {
            'status': 401
        }
```

**Test it:**
```bash
# Test WITHOUT cookie (should fail)
curl -v http://127.0.0.1:8000/

# Test WITH cookie (should succeed)
curl -v -H "Cookie: auth=true" http://127.0.0.1:8000/
```

**Expected:**
- Without cookie: `HTTP/1.1 401 Unauthorized`
- With cookie: `HTTP/1.1 200 OK` + HTML content

---

### Step 3: Integration Testing (30 minutes)

**Complete authentication flow:**

```bash
# Step 1: Try to access root (should fail)
curl -v http://127.0.0.1:8000/
# Expected: 401 Unauthorized

# Step 2: Login and save cookie
curl -v -c cookies.txt -X POST http://127.0.0.1:8000/login \
     -d "username=admin&password=password"
# Expected: 200 OK + Set-Cookie: auth=true

# Step 3: Access root with saved cookie (should succeed)
curl -v -b cookies.txt http://127.0.0.1:8000/
# Expected: 200 OK + index.html content
```

**Browser test:**
1. Start server: `python3 start_sampleapp.py`
2. Open browser: `http://127.0.0.1:8000/`
   - Expected: 401 Unauthorized page
3. Navigate to: `http://127.0.0.1:8000/login.html`
4. Submit form: username=admin, password=password
   - Expected: See index page + cookie set
5. Open DevTools → Application → Cookies
   - Expected: See `auth=true` cookie
6. Navigate to: `http://127.0.0.1:8000/` again
   - Expected: See index page (authenticated!)

---

## 🧪 Testing Checklist

Run all these tests before marking complete:

### Basic Functionality
- [ ] Unauthenticated GET `/` returns 401
- [ ] Authenticated GET `/` returns 200 + index.html
- [ ] Invalid cookie value (`auth=false`) returns 401
- [ ] Wrong cookie name (`token=true`) returns 401
- [ ] Empty cookie header returns 401
- [ ] Multiple cookies parsed correctly

### Integration
- [ ] Task 1A login still works
- [ ] Cookie set by login is recognized by root handler
- [ ] Complete flow: unauthenticated → login → authenticated
- [ ] Browser stores and sends cookie correctly

### Concurrency
- [ ] Multiple simultaneous requests work
- [ ] Server doesn't crash under concurrent load
- [ ] Each request gets correct response (no mixing)

### Error Handling
- [ ] Malformed cookies don't crash server
- [ ] Missing cookies handled gracefully
- [ ] Server continues running after errors

---

## 📝 Test Commands Reference

Copy-paste these commands:

```bash
# ============================================
# Test 1: Unauthenticated Access (Should Fail)
# ============================================
curl -v http://127.0.0.1:8000/
# Expected: HTTP/1.1 401 Unauthorized


# ============================================
# Test 2: Login and Get Cookie
# ============================================
curl -v -c cookies.txt -X POST http://127.0.0.1:8000/login \
     -d "username=admin&password=password"
# Expected: HTTP/1.1 200 OK
#           Set-Cookie: auth=true


# ============================================
# Test 3: Authenticated Access (Should Succeed)
# ============================================
curl -v -b cookies.txt http://127.0.0.1:8000/
# Expected: HTTP/1.1 200 OK
#           Content-Type: text/html
#           <html>...</html>


# ============================================
# Test 4: Manual Cookie Header (Should Succeed)
# ============================================
curl -v -H "Cookie: auth=true" http://127.0.0.1:8000/
# Expected: HTTP/1.1 200 OK


# ============================================
# Test 5: Invalid Cookie Value (Should Fail)
# ============================================
curl -v -H "Cookie: auth=false" http://127.0.0.1:8000/
# Expected: HTTP/1.1 401 Unauthorized


# ============================================
# Test 6: Wrong Cookie Name (Should Fail)
# ============================================
curl -v -H "Cookie: token=true" http://127.0.0.1:8000/
# Expected: HTTP/1.1 401 Unauthorized


# ============================================
# Test 7: Multiple Cookies (Should Parse All)
# ============================================
curl -v -H "Cookie: auth=true; session=abc123" http://127.0.0.1:8000/
# Expected: HTTP/1.1 200 OK
# Server logs should show: {'auth': 'true', 'session': 'abc123'}


# ============================================
# Test 8: Malformed Cookie (Should Handle Gracefully)
# ============================================
curl -v -H "Cookie: malformed_no_equals" http://127.0.0.1:8000/
# Expected: HTTP/1.1 401 Unauthorized (server doesn't crash)


# ============================================
# Test 9: Empty Cookie Header (Should Handle Gracefully)
# ============================================
curl -v -H "Cookie:" http://127.0.0.1:8000/
# Expected: HTTP/1.1 401 Unauthorized


# ============================================
# Test 10: Concurrent Requests
# ============================================
# Terminal 1:
curl -v -H "Cookie: auth=true" http://127.0.0.1:8000/ &

# Terminal 2 (immediately):
curl -v http://127.0.0.1:8000/ &

# Expected: Both return correct independent responses
#           - Terminal 1: 200 OK
#           - Terminal 2: 401 Unauthorized
```

---

## 🐛 Common Issues & Solutions

### Issue 1: AttributeError: 'Request' object has no attribute 'cookies'
**Cause:** Forgot to initialize `self.cookies = {}` in `__init__`  
**Fix:** Add `self.cookies = {}` around line 61 in `daemon/request.py`

### Issue 2: Handler doesn't receive cookies
**Cause:** Cookie parsing code not reached, or returns early  
**Fix:** Check that `prepare()` method runs cookie parsing after header parsing

### Issue 3: All requests return 401 even with valid cookie
**Cause:** Cookie parsing error, or condition check wrong  
**Fix:** 
- Check server logs for `[Request] Parsed cookies: ...`
- Verify condition is `auth_cookie == 'true'` (string comparison)
- Check cookie value is exactly `"true"` (lowercase, no spaces)

### Issue 4: Server crashes with malformed cookie
**Cause:** No error handling in parsing code  
**Fix:** Wrap parsing in try-except or check for `'='` before split

### Issue 5: GET `/` returns 404 Not Found
**Cause:** Route handler not registered properly  
**Fix:** 
- Check decorator is exactly `@app.route('/', methods=['GET'])`
- Verify handler function is defined after decorator
- Restart server to reload routes

### Issue 6: Browser doesn't send cookie
**Cause:** Cookie not set properly during login, or different domain/port  
**Fix:**
- Check DevTools → Application → Cookies
- Verify `Set-Cookie: auth=true` in login response
- Use same hostname/port (127.0.0.1:8000) consistently

---

## 📊 Progress Tracking

Mark each section complete:

### Implementation
- [ ] Cookie parsing added to `daemon/request.py`
- [ ] Cookie initialization added to `Request.__init__`
- [ ] Root path handler added to `start_sampleapp.py`
- [ ] Code follows style guide (4-space indent, docstrings)
- [ ] Debug print statements added

### Testing
- [ ] All 10 test commands pass
- [ ] Browser flow works end-to-end
- [ ] Concurrent requests tested
- [ ] Error cases handled gracefully
- [ ] Task 1A still works (no regression)

### Documentation
- [ ] Code comments added
- [ ] Docstrings complete
- [ ] Test results documented
- [ ] Any deviations from spec noted

---

## ✅ Definition of Done

Task 1B is complete when:

1. ✅ Cookie parsing extracts `auth=true` from headers
2. ✅ GET `/` with `auth=true` returns 200 + index.html
3. ✅ GET `/` without cookie returns 401 Unauthorized
4. ✅ GET `/` with wrong cookie returns 401 Unauthorized
5. ✅ All 10 test commands pass
6. ✅ Browser demonstration works
7. ✅ Concurrent requests work correctly
8. ✅ Malformed cookies handled gracefully
9. ✅ Task 1A login flow still works
10. ✅ Code is clean and documented

---

## 🎯 Expected Server Output

When everything works correctly, your server logs should look like:

```
[Backend] Server started on 127.0.0.1:8000
[Backend] Listening for connections...
[Backend] Accepted connection from ('127.0.0.1', 54321)
[Request] HTTP Method: GET
[Request] Path: /
[Request] Parsed cookies: {}
[SampleApp] GET / - Cookies: {}
[SampleApp] Access denied - authentication required
[Response] Building 401 Unauthorized response

[Backend] Accepted connection from ('127.0.0.1', 54322)
[Request] HTTP Method: POST
[Request] Path: /login
[Request] Parsing POST body...
[Request] Parsed body: {'username': 'admin', 'password': 'password'}
[SampleApp] Login attempt with body: {'username': 'admin', 'password': 'password'}
[SampleApp] Login successful for user: admin
[Response] Setting cookie: auth=true
[Response] Loading content from: /index.html

[Backend] Accepted connection from ('127.0.0.1', 54323)
[Request] HTTP Method: GET
[Request] Path: /
[Request] Parsed cookies: {'auth': 'true'}
[SampleApp] GET / - Cookies: {'auth': 'true'}
[SampleApp] Access granted - authenticated user
[Response] Loading content from: /index.html
[Response] Status: 200 OK
```

---

## 📚 Files Modified Summary

At the end, you will have modified exactly 2 files:

### 1. `daemon/request.py` (2 locations)
- **Line ~61:** `self.cookies = {}`
- **Line ~142-150:** Cookie parsing implementation

### 2. `start_sampleapp.py` (1 location)
- **After line ~75:** New `index()` route handler

**Total lines added:** ~30-40 lines  
**Total lines changed:** ~2 lines

---

## 🎓 Key Concepts Review

Before you start, make sure you understand:

### HTTP Cookies
- **Set-Cookie:** Server → Browser (set cookie)
- **Cookie:** Browser → Server (send cookie)
- Format: `Cookie: key1=value1; key2=value2`

### Authentication vs Authorization
- **Authentication:** Who are you? (Task 1A - login)
- **Authorization:** What can you access? (Task 1B - access control)

### Stateful Sessions over Stateless HTTP
- HTTP is stateless (each request independent)
- Cookies provide state (client stores, sends with each request)
- Server validates cookie to determine authentication status

### Thread Safety
- Each connection = separate thread
- Each thread = own Request/Response objects
- No shared state = naturally thread-safe

---

## 🚀 Ready to Start?

1. ✅ Read this entire guide
2. ✅ Understand the flow
3. ✅ Have test commands ready
4. ✅ Backup your code (`git commit`)
5. ✅ Start with Step 1 (cookie parsing)

**Good luck! You've got this!** 💪

---

**Pro Tip:** Test after each step before moving to the next. It's easier to debug small changes than trying to fix everything at once.

**Time Management:**
- Step 1 (Cookie Parsing): 30 min
- Step 2 (Route Handler): 20 min
- Step 3 (Testing): 30 min
- Debugging & Polish: 1-2 hours
- Documentation: 30 min
- **Total: 3-4 hours** (plus buffer)

---

**Need Help?** Refer to:
- `SUMMARY.md` - Overview and architecture
- `design.md` - Technical decisions and rationale
- `tasks.md` - Detailed task breakdown
- `specs/access-control/spec.md` - All requirements
- `VALIDATION.md` - Quality checks

**Questions?** Review the proposal documents or ask your instructor!

---

**Created:** November 1, 2025  
**For:** CO3094 Computer Network Project - Task 1B  
**Change ID:** `2025-11-01-add-cookie-access-control`
