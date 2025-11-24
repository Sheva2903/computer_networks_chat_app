# Design: Simplify Task 1A/1B and Add Proxy

## Context

The course requirement explicitly shows a two-tier architecture:
- **Proxy server** (port 8080) - User-facing entry point
- **Backend server** (port 9000) - Application logic and content

Currently, we're running the backend directly without the proxy layer. We need to:
1. Ensure the implementation is as simple as possible for presentation
2. Add the proper proxy layer as shown in the requirement

The student needs to **explain everything clearly** to the teacher, so simplicity is critical.

## Goals / Non-Goals

### Goals
- **Maximum simplicity** - Code should be explainable in 5-10 minutes
- **Match requirements** - Follow Figure 2 architecture exactly
- **Complete proxy layer** - Finish the TODO in proxy.py
- **Easy to demo** - Single script to start everything
- **Remove clutter** - Clean up unused code

### Non-Goals
- Not adding new features beyond requirements
- Not optimizing for performance (keep thread-per-request)
- Not adding authentication complexity
- Not changing the core logic that already works

## Review of Current Implementation

### ✅ What's Already Simple and Good

**1. Cookie Parsing (`daemon/request.py:142`)**
```python
cookies = self.headers.get('cookie', '')
if cookies:
    for pair in cookies.split(';'):
        pair = pair.strip()
        if '=' in pair:
            key, value = pair.split('=', 1)
            self.cookies[key.strip()] = value.strip()
```
**Verdict**: Perfect. Simple string parsing, easy to explain.

**2. Login Handler (`start_sampleapp.py:42`)**
```python
def login(body):
    username = body.get('username', '')
    password = body.get('password', '')
    
    if username == 'admin' and password == 'password':
        return {
            'status': 200,
            'cookies': {'auth': 'true'},
            'content_path': '/index.html'
        }
    else:
        return {'status': 401}
```
**Verdict**: Perfect. Simple credential check, clear return values.

**3. Cookie Check Handler (`start_sampleapp.py:68`)**
```python
def index(req):
    auth_cookie = req.cookies.get('auth', '')
    if auth_cookie == 'true':
        return {'status': 200, 'content_path': '/index.html'}
    else:
        return {'status': 401}
```
**Verdict**: Perfect. Simple dictionary lookup, clear logic.

### ❌ What Needs Cleanup

**1. Unused TODO Methods**
- `daemon/request.py` has several TODO methods that aren't used:
  - `prepare_body()` - Not needed
  - `prepare_content_length()` - Not needed
  - `prepare_auth()` - Not needed
- `daemon/httpadapter.py` has incomplete methods:
  - `build_proxy_headers()` - Has dummy auth, not used
  - `get_connection()` - Commented out, not used

**Decision**: Comment out or remove these to reduce confusion during presentation.

**2. Incomplete Proxy Threading**
- `daemon/proxy.py:159` has TODO for thread creation
- Currently proxy doesn't actually work

**Decision**: Complete this - it's core to the requirement.

## Decisions

### 1. Proxy Threading Model

**Decision**: Use simple thread-per-request, consistent with backend

**Implementation**:
```python
def run_proxy(ip, port, routes):
    proxy = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        proxy.bind((ip, port))
        proxy.listen(50)
        print("[Proxy] Listening on IP {} port {}".format(ip, port))
        while True:
            conn, addr = proxy.accept()
            # Create daemon thread for each client
            client_thread = threading.Thread(
                target=handle_client,
                args=(ip, port, conn, addr, routes),
                daemon=True
            )
            client_thread.start()
    except socket.error as e:
        print("Socket error: {}".format(e))
```

**Rationale**:
- Matches backend threading model exactly
- Simple to explain: "one thread per connection"
- Daemon threads automatically clean up
- Educational: demonstrates basic concurrency

### 2. Proxy Configuration

**Decision**: Use simple localhost routing for demo

**Configuration** (`config/proxy.conf`):
```conf
host "127.0.0.1:8080" {
    proxy_pass http://127.0.0.1:9000;
}
```

**Rationale**:
- Matches requirement document architecture
- Simple single-backend setup
- Easy to test locally
- Clear routing rule

### 3. Startup Process

**Decision**: Create simple shell script for easy demo

**Script** (`start_all.sh`):
```bash
#!/bin/bash
# Start backend in background
python3 start_sampleapp.py --server-ip 127.0.0.1 --server-port 9000 &
BACKEND_PID=$!

# Wait for backend to start
sleep 1

# Start proxy in foreground (can Ctrl+C to stop both)
python3 start_proxy.py --server-ip 127.0.0.1 --server-port 8080

# Cleanup on exit
kill $BACKEND_PID 2>/dev/null
```

**Rationale**:
- Single command to start everything
- Automatic cleanup
- Proxy in foreground (can see logs)
- Easy to stop with Ctrl+C

### 4. Code Cleanup Strategy

**Decision**: Comment out unused code with clear markers

**Example**:
```python
# ===== UNUSED - Not required for Task 1A/1B =====
# def prepare_body(self, data, files, json=None):
#     ...
# ===== END UNUSED =====
```

**Rationale**:
- Keeps code for reference but makes it clear it's not needed
- Reduces confusion during code walkthrough
- Can easily restore if needed later
- Clear separation of what's actually used

### 5. Documentation Strategy

**Decision**: Create presentation-focused documentation

**Files**:
- `QUICKSTART.md` - Simple startup and testing commands
- Updated `README.md` - Clear architecture diagram
- Comments in code - Explain "why" not just "what"

**Rationale**:
- Student can reference during presentation
- Clear flow for demo
- Easy for teacher to follow along

## Request Flow Architecture

### Without Proxy (Current)
```
Browser → Backend (port 8000) → [Login Handler]
                               → [Cookie Check]
                               → [Static Files]
```

### With Proxy (Required)
```
Browser → Proxy (port 8080) → Backend (port 9000) → [Login Handler]
                                                   → [Cookie Check]
                                                   → [Static Files]
```

**Key Points**:
1. Browser only talks to proxy (port 8080)
2. Proxy extracts Host header from request
3. Proxy looks up backend in config (127.0.0.1:9000)
4. Proxy forwards entire HTTP request to backend
5. Backend processes normally (doesn't know about proxy)
6. Proxy forwards entire HTTP response to browser
7. Browser receives response (doesn't know about proxy)

## Thread Safety

**Current Design**: Thread-per-request with no shared state

**Why It's Safe**:
- Each thread has its own Request object
- Each thread has its own Response object
- Each thread has its own socket connection
- No global variables modified during request handling
- Cookies stored in per-request dictionary

**For Presentation**: "Each connection gets its own thread, so there's no shared data between requests. This makes it naturally thread-safe."

## Error Handling

**Keep It Simple**:
- Malformed cookies → treated as missing cookies → 401
- Invalid credentials → 401
- Missing cookie → 401
- Connection errors → print error, close socket
- Parsing errors → print error, return 400

**For Presentation**: "We handle errors by returning appropriate HTTP status codes. If anything goes wrong, we close the connection cleanly."

## Testing Strategy

**Three Levels**:
1. **Unit level** - Test cookie parsing logic in isolation
2. **Integration level** - Test backend directly (port 9000)
3. **System level** - Test through proxy (port 8080)

**Demo Commands**:
```bash
# Test 1: Access without cookie (fail)
curl -v http://127.0.0.1:8080/

# Test 2: Login (success, get cookie)
curl -v -c cookies.txt -X POST http://127.0.0.1:8080/login \
     -d "username=admin&password=password"

# Test 3: Access with cookie (success)
curl -v -b cookies.txt http://127.0.0.1:8080/

# Test 4: Access with wrong cookie (fail)
curl -v -H "Cookie: auth=false" http://127.0.0.1:8080/
```

## Presentation Flow

**1. Architecture Overview (2 minutes)**
- Show diagram
- Explain proxy role
- Explain backend role

**2. Code Walkthrough (5 minutes)**
- Proxy threading: `daemon/proxy.py:159`
- Cookie parsing: `daemon/request.py:142`
- Login handler: `start_sampleapp.py:42`
- Cookie check: `start_sampleapp.py:68`

**3. Live Demo (3 minutes)**
- Start servers
- Show curl commands
- Show browser demo
- Show cookies in browser inspector

## Risks / Trade-offs

### Risk: Proxy adds latency
**Trade-off**: Accepted for educational demonstration
**Mitigation**: Not relevant for localhost testing

### Risk: Thread-per-request doesn't scale
**Trade-off**: Simple to understand vs. performance
**Mitigation**: Sufficient for demo, document limitation

### Risk: No proxy authentication
**Trade-off**: Simplicity vs. security
**Mitigation**: Not required by assignment, can be future enhancement

## Migration Plan

**Phase 1: Cleanup (30 minutes)**
- Comment out unused methods
- Test that nothing breaks

**Phase 2: Complete Proxy (30 minutes)**
- Add threading code to `run_proxy()`
- Update `config/proxy.conf`
- Test proxy forwards requests

**Phase 3: Integration (30 minutes)**
- Create `start_all.sh` script
- Test complete flow
- Run all curl commands

**Phase 4: Documentation (30 minutes)**
- Update README
- Create QUICKSTART
- Add code comments
- Prepare presentation notes

**Total Estimated Time**: 2 hours

## Success Criteria

✅ Backend works standalone on port 9000
✅ Proxy works and forwards to backend
✅ All curl test commands work through proxy
✅ Browser demo works through proxy
✅ Code is simple enough to explain in 10 minutes
✅ No confusing unused code visible
✅ Single script starts everything
✅ Documentation is clear and presentation-ready
