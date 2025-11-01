TASK 1A:
- Test:
Correct:
curl -v -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=password"
-> Response:
< HTTP/1.1 200 OK
< Accept: */*
< Accept-Language: en-US,en;q=0.9
< Authorization: Basic <credentials>
< Cache-Control: no-cache
< Content-Type: text/html
< Content-Length: 554
< Date: Sat, 01 Nov 2025 05:57:21 GMT
< Max-Forward: 10
< Pragma: no-cache
< Proxy-Authorization: Basic dXNlcjpwYXNz
< Warning: 199 Miscellaneous warning
< User-Agent: curl/8.5.0
< Set-Cookie: auth=true

Wrong:
 curl -v -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=wrong&password=wrong" 
-> Response:
< HTTP/1.1 401 Unauthorized
< Content-Type: text/html
< Content-Length: 17
< Connection: close

# 1. CLIENT SENDS REQUEST
POST /login HTTP/1.1
Host: 127.0.0.1:8000
Content-Type: application/x-www-form-urlencoded
Content-Length: 29
username=admin&password=password

# 2. start_sampleapp.py:__main__
app = WeApRous()
app.prepare_address('127.0.0.1', 8000)
app.run()  # ───────────────┐
                            │
# 3. weaprous.py:run()      │
create_backend(ip, port, routes)  # ───┐
                                       │
# 4. backend.py:create_backend()       │
run_backend(ip, port, routes)  # ──────┤
│                                      │
# 5. backend.py:run_backend()          │
server.bind((ip, port))                │
server.listen(50)                      │
conn, addr = server.accept()  #  ◄─────┘ SOCKET LAYER
│                                      
# Create thread for each client       
handle_client(ip, port, conn, addr, routes)
│
# 6. backend.py:handle_client()
daemon = HttpAdapter(ip, port, conn, addr, routes)
daemon.handle_client(conn, addr, routes)
│
# 7. httpadapter.py:handle_client() ◄─── MAIN LOGIC HERE
msg = conn.recv(1024).decode()  # Read HTTP headers
│
# Extract body for POST requests
if 'content-length' in msg:
    content_length = int(...)
    body_data = conn.recv(content_length).decode()
│
# 8. request.py:prepare()
req.prepare(msg, routes, body_data)
│   ├─► extract_request_line()  # GET method, /login path
│   ├─► prepare_headers()       # Parse headers
│   └─► parse_form_body()       # {'username':'admin', 'password':'password'}
│
# 9. Find route handler
req.hook = routes.get(('POST', '/login'))  # Your login() function
│
# 10. Call your handler in start_sampleapp.py
handler_result = req.hook(req.body)  # ◄─── YOUR CODE RUNS
│                                         login({'username': 'admin', ...})
│                                         Returns: {'status': 200, 
│                                                   'cookies': {'auth': 'true'},
│                                                   'content_path': '/index.html'}
│
# 11. Configure response based on result
if handler_result:
    resp.status_code = 200
    resp.set_cookie('auth', 'true')
    req.path = '/index.html'
│
# 12. response.py:build_response()
mime_type = get_mime_type('/index.html')  # text/html
base_dir = prepare_content_type()         # www/
c_len, content = build_content()          # Read index.html
header = build_response_header()          # HTTP/1.1 200 OK\r\n...
│                                          # Set-Cookie: auth=true\r\n
│
# 13. Send back to client
response = header + content
conn.sendall(response)  # ◄─── SOCKET LAYER
conn.close()

### HTTP Protocal Layer ###
def handle_client(conn, addr, routes):
    # 1. READ from socket
    msg = conn.recv(1024).decode()
    
    # 2. PARSE HTTP request
    req.prepare(msg, routes, body_data)
    
    # 3. ROUTE to handler
    handler_result = req.hook(req.body)
    
    # 4. BUILD response
    response = resp.build_response(req)
    
    # 5. WRITE to socket
    conn.sendall(response)

