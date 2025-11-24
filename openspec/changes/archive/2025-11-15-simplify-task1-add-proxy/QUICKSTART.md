# Quick Start: Task 1A/1B with Proxy

## Architecture Overview

```
┌─────────┐         ┌─────────────┐         ┌──────────────┐
│ Browser │ :8080   │   Proxy     │ :9000   │   Backend    │
│         │────────>│   Server    │────────>│   Server     │
└─────────┘         └─────────────┘         └──────────────┘
                         ↓                         ↓
                    Forward HTTP            [Login Handler]
                    Request                 [Cookie Check]
                                           [Static Files]
```

## What This Demonstrates

**Task 1A: Authentication Handling**
- POST /login validates credentials (admin/password)
- Sets `auth=true` cookie on success
- Returns 401 on failure

**Task 1B: Cookie-Based Access Control**
- GET / checks for `auth=true` cookie
- Serves index.html if authenticated
- Returns 401 if not authenticated

**Proxy Layer**
- Reverse proxy at port 8080
- Forwards all requests to backend at port 9000
- User accesses via proxy (port 8080)

## Simple Startup - 3 Terminals

Open 3 separate terminal windows on the same machine:

**Terminal 1: Backend Server**
```bash
cd /home/sheva/hcmut/sem_251/computer_network/prj_01/CO3094-weaprous
python3 start_sampleapp.py --server-ip 127.0.0.1 --server-port 9000
```

**Terminal 2: Proxy Server**
```bash
cd /home/sheva/hcmut/sem_251/computer_network/prj_01/CO3094-weaprous
python3 start_proxy.py --server-ip 127.0.0.1 --server-port 8080
```

**Terminal 3: Client (Testing)**
```bash
cd /home/sheva/hcmut/sem_251/computer_network/prj_01/CO3094-weaprous
# Use curl commands or open browser here
```

## Testing Commands

### Test Through Proxy (Port 8080)

**1. Try accessing root without authentication (should fail):**
```bash
curl -v http://127.0.0.1:8080/
# Expected: 401 Unauthorized
```

**2. Login with correct credentials:**
```bash
curl -v -c cookies.txt -X POST http://127.0.0.1:8080/login \
     -d "username=admin&password=password"
# Expected: 200 OK, Set-Cookie: auth=true, returns index.html
```

**3. Access root with cookie (should succeed):**
```bash
curl -v -b cookies.txt http://127.0.0.1:8080/
# Expected: 200 OK, returns index.html
```

**4. Try with wrong cookie (should fail):**
```bash
curl -v -H "Cookie: auth=false" http://127.0.0.1:8080/
# Expected: 401 Unauthorized
```

### Browser Demo

1. Open browser: `http://127.0.0.1:8080/`
   - Should see 401 Unauthorized

2. Navigate to: `http://127.0.0.1:8080/login.html`
   - Enter: username=admin, password=password
   - Click Submit

3. After login:
   - Should redirect to index.html
   - Cookie `auth=true` is set

4. Try accessing: `http://127.0.0.1:8080/`
   - Now should see index.html (authenticated)

5. Clear cookies and try again:
   - Should get 401 Unauthorized

## How It Works

### Request Flow
1. Browser sends request to proxy (port 8080)
2. Proxy receives request
3. Proxy extracts `Host` header
4. Proxy looks up backend in config (127.0.0.1:9000)
5. Proxy forwards request to backend
6. Backend processes request (login/cookie check)
7. Backend sends response to proxy
8. Proxy sends response to browser

### Cookie Flow
1. POST /login with valid credentials
2. Backend validates credentials
3. Backend creates response with `Set-Cookie: auth=true`
4. Proxy forwards response (including Set-Cookie)
5. Browser stores cookie
6. Next request includes `Cookie: auth=true`
7. Proxy forwards request (including Cookie header)
8. Backend checks cookie value
9. Backend grants or denies access

## Key Files

**Proxy Server:**
- `daemon/proxy.py` - Proxy server implementation
- `start_proxy.py` - Proxy startup script
- `config/proxy.conf` - Proxy routing configuration

**Backend Server:**
- `daemon/backend.py` - Backend server implementation
- `start_sampleapp.py` - Application with login/cookie handlers
- `daemon/httpadapter.py` - HTTP request/response handler
- `daemon/request.py` - HTTP request parser (cookie parsing)
- `daemon/response.py` - HTTP response builder

**Web Content:**
- `www/login.html` - Login form
- `www/index.html` - Protected welcome page
- `static/css/styles.css` - Styling

## What Makes This Simple

1. **Cookie Parsing**: Simple string splitting on `;` and `=`
2. **Authentication**: Simple username/password check
3. **Access Control**: Simple dictionary lookup `cookies.get('auth')`
4. **Proxy**: Simple forwarding based on Host header
5. **Threading**: Simple thread-per-request model

## For Presentation

**Key Points to Explain:**
1. Proxy receives request on port 8080
2. Proxy forwards to backend on port 9000
3. Backend parses Cookie header into dictionary
4. Backend checks `auth=true` for protected routes
5. Backend returns 200 or 401 based on authentication
6. Each connection handled by separate thread

**Demo Flow:**
1. Show `config/proxy.conf` - routing configuration
2. Start proxy and backend
3. Show curl commands with -v flag (see headers)
4. Show successful login (gets cookie)
5. Show accessing root with cookie (success)
6. Show accessing without cookie (failure)
7. Open browser inspector to show cookies

**Code to Walk Through:**
1. `daemon/proxy.py:123` - Thread creation for client
2. `daemon/request.py:142` - Cookie parsing logic
3. `start_sampleapp.py:42` - Login handler
4. `start_sampleapp.py:68` - Cookie check handler
