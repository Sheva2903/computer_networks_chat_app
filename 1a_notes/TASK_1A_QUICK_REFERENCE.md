# Task 1A Quick Reference Card

**KEEP THIS VISIBLE DURING PRESENTATION** 📋

---

## ⏱️ Timing (10-12 minutes total)
- Overview: 30 sec
- Objectives: 1 min
- Architecture: 2 min
- Implementation: 3 min
- Demo: 2 min
- Theory: 2 min
- Verification: 1 min
- Q&A: Variable

---

## 🎯 Key Points to Emphasize

1. **HTTP Status Codes** - 200 vs 401 semantic meaning
2. **Cookies** - Solving HTTP's stateless nature
3. **Layered Architecture** - Separation of concerns
4. **Socket Programming** - TCP foundation
5. **Multi-threading** - Concurrent client handling

---

## 💻 Demo Commands (COPY-PASTE READY)

### Terminal 1: Start Server
```bash
cd /home/sheva/hcmut/sem_251/computer_network/prj_01/CO3094-weaprous
python3 start_sampleapp.py --server-ip 127.0.0.1 --server-port 8000
```

### Terminal 2: Test Success
```bash
curl -v -X POST http://127.0.0.1:8000/login -H "Content-Type: application/x-www-form-urlencoded" -d "username=admin&password=password"
```

**Look for:**
- `< HTTP/1.1 200 OK`
- `< Set-Cookie: auth=true`
- HTML content

### Terminal 2: Test Failure
```bash
curl -v -X POST http://127.0.0.1:8000/login -d "username=wrong&password=wrong"
```

**Look for:**
- `< HTTP/1.1 401 Unauthorized`
- NO Set-Cookie
- "401 Unauthorized" message

### Browser Test
```
http://127.0.0.1:8000/login.html
```
- Open DevTools (F12) → Network tab
- Submit form with admin/password
- Show response headers

---

## 🔑 Credentials
- **Username:** `admin`
- **Password:** `password`

---

## 📂 Files Modified

1. **daemon/response.py** - Status codes, cookies, 401 response
2. **daemon/httpadapter.py** - Body extraction, handler integration
3. **daemon/request.py** - Form body parsing
4. **start_sampleapp.py** - Login handler logic

---

## 🔄 Request-Response Flow (Quick Diagram)

```
Browser → Socket → HttpAdapter → Request Parser
                                      ↓
                                 Login Handler
                                      ↓
                              Response Builder → Socket → Browser
```

---

## ✅ Task 1A Checklist (All Done!)

- [x] 1.1 Status code attribute
- [x] 1.2 build_unauthorized() method
- [x] 1.3 set_cookie() method
- [x] 1.4 Set-Cookie in headers
- [x] 1.5 Status-based response building

---

## 🎤 Opening Statement

"Good morning/afternoon. Today I'll present Task 1A: Response Enhancement with Authentication. This task demonstrates HTTP authentication using status codes, cookies, and form-based credential validation."

---

## 🏁 Closing Statement

"Task 1A successfully enhanced the Response class with authentication capabilities. The implementation demonstrates proper HTTP semantics and clean architecture. Thank you for your attention. Do you have any questions?"

---

## 💡 Common Questions & Answers

**Q: Why use cookies instead of sending credentials every time?**
A: Security and convenience. Credentials only travel once, reducing exposure. Cookies enable stateful sessions over stateless HTTP.

**Q: What's the difference between 401 and 403?**
A: 401 = "You're not authenticated" (need to login). 403 = "You're authenticated but not authorized" (permission denied).

**Q: Why multi-threading?**
A: To handle multiple clients simultaneously. Without threads, server would block on each request, making it unusable for concurrent users.

**Q: How is this different from Flask?**
A: Same concepts! Flask abstracts away the socket/threading details. We implement them manually to understand the fundamentals.

**Q: What about security?**
A: Production needs: password hashing (bcrypt), HTTPS, CSRF tokens, session expiration, secure cookie flags (HttpOnly, Secure).

**Q: Can you explain the status line?**
A: Format is `HTTP/1.1 [CODE] [REASON]`. Example: `HTTP/1.1 200 OK`. The browser reads this to determine request success.

---

## 🚨 Troubleshooting

### If demo fails:

**Port already in use:**
```bash
# Check for running process
ps aux | grep start_sampleapp
# Kill if needed
kill [PID]
```

**Module not found:**
```bash
# Check you're in correct directory
pwd
# Should be: /home/sheva/hcmut/sem_251/computer_network/prj_01/CO3094-weaprous
```

**Connection refused:**
- Check server is running (Terminal 1)
- Verify IP: 127.0.0.1
- Verify Port: 8000

---

## 📝 Whiteboard Sketch (if needed)

Draw this flow diagram:

```
┌─────────┐
│ Browser │ POST /login
└────┬────┘    username=admin&password=password
     │
     ▼
┌─────────────┐
│   Socket    │ TCP Connection
└──────┬──────┘
       │
       ▼
┌──────────────┐
│ HttpAdapter  │ Parse HTTP, Extract Body
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   Request    │ parse_form_body()
└──────┬───────┘     → {'username': 'admin', 'password': 'password'}
       │
       ▼
┌──────────────┐
│Login Handler │ Validate credentials
└──────┬───────┘     → {'status': 200, 'cookies': {'auth': 'true'}}
       │
       ▼
┌──────────────┐
│   Response   │ build_response()
└──────┬───────┘     → HTTP/1.1 200 OK + Set-Cookie + HTML
       │
       ▼
┌─────────┐
│ Browser │ Receives response, stores cookie
└─────────┘
```

---

## 🎯 Confidence Boosters

✅ You understand the code completely
✅ All tests pass successfully
✅ Architecture is clean and well-designed
✅ You can explain every line of code
✅ Theory is solid and presentation-ready

**YOU'VE GOT THIS!** 💪🚀

---

**Print this card and keep it visible during your presentation!**
