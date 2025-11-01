# Implementation Tasks

## 1. Cookie Parsing Implementation
- [ ] 1.1 Locate TODO comment in `daemon/request.py` at line ~142
- [ ] 1.2 Implement cookie parsing logic in `prepare()` method
  - Parse `Cookie:` header from `self.headers.get('cookie', '')`
  - Split cookie string by semicolon `;` to get individual pairs
  - Split each pair by `=` to get key and value
  - Strip whitespace from keys and values
  - Store in `self.cookies` dictionary
- [ ] 1.3 Handle edge cases:
  - Empty cookie header → empty dict
  - Malformed cookies → skip or empty dict
  - Multiple cookies → parse all pairs
- [ ] 1.4 Test cookie parsing with curl:
  ```bash
  curl -v -H "Cookie: auth=true" http://127.0.0.1:8000/
  curl -v -H "Cookie: auth=true; session=xyz" http://127.0.0.1:8000/
  curl -v http://127.0.0.1:8000/  # No cookie
  ```

## 2. Root Path Route Handler
- [ ] 2.1 Add GET `/` route handler in `start_sampleapp.py`
  - Use decorator: `@app.route('/', methods=['GET'])`
  - Handler function signature: `def index(req)` or similar
- [ ] 2.2 Implement authentication check logic:
  - Access cookies from request: `req.cookies` or pass as parameter
  - Check if `'auth'` key exists in cookies dict
  - Validate cookie value equals `"true"` (exact string match, case-sensitive)
- [ ] 2.3 Return appropriate response configuration:
  - Authenticated: `{'status': 200, 'content_path': '/index.html'}`
  - Unauthenticated: `{'status': 401}`
- [ ] 2.4 Add debug print statements:
  ```python
  print("[SampleApp] GET / - Cookies: {}".format(req.cookies))
  print("[SampleApp] Auth check: {}".format(req.cookies.get('auth') == 'true'))
  ```

## 3. HttpAdapter Cookie Integration
- [ ] 3.1 Verify `handle_client` in `daemon/httpadapter.py` passes request object to handlers
- [ ] 3.2 Check that handlers can access `req.cookies` attribute
- [ ] 3.3 Ensure GET requests trigger route handlers correctly (already implemented for POST)
- [ ] 3.4 Verify response builder processes handler return dict for GET requests
- [ ] 3.5 Test that 401 responses use existing `build_unauthorized()` method

## 4. Request Object Cookie Attribute
- [ ] 4.1 Verify `Request.__init__()` in `daemon/request.py` initializes `self.cookies = {}`
- [ ] 4.2 Confirm `cookies` is populated during `prepare()` method call
- [ ] 4.3 Ensure `cookies` attribute is accessible after parsing
- [ ] 4.4 Add print statement in `prepare()` for debugging:
  ```python
  print("[Request] Parsed cookies: {}".format(self.cookies))
  ```

## 5. Testing and Validation
- [ ] 5.1 Test authenticated access (should succeed):
  ```bash
  # First login to get cookie
  curl -v -c cookies.txt -X POST http://127.0.0.1:8000/login \
       -d "username=admin&password=password"
  # Then access root with cookie
  curl -v -b cookies.txt http://127.0.0.1:8000/
  # Should return 200 OK with index.html
  ```
- [ ] 5.2 Test unauthenticated access (should fail):
  ```bash
  curl -v http://127.0.0.1:8000/
  # Should return 401 Unauthorized
  ```
- [ ] 5.3 Test invalid cookie value:
  ```bash
  curl -v -H "Cookie: auth=false" http://127.0.0.1:8000/
  # Should return 401 Unauthorized
  ```
- [ ] 5.4 Test wrong cookie name:
  ```bash
  curl -v -H "Cookie: token=true" http://127.0.0.1:8000/
  # Should return 401 Unauthorized
  ```
- [ ] 5.5 Test browser flow:
  - Start server: `python3 start_sampleapp.py`
  - Open browser to `http://127.0.0.1:8000/`
  - Should redirect or show 401
  - Navigate to `http://127.0.0.1:8000/login.html`
  - Submit credentials (admin/password)
  - Should receive index.html with Set-Cookie header
  - Navigate to `http://127.0.0.1:8000/` again
  - Should see index.html (authenticated)
  - Open DevTools → Application → Cookies to verify `auth=true`

## 6. Concurrency Testing
- [ ] 6.1 Test multiple simultaneous requests:
  ```bash
  # Terminal 1
  curl -v -H "Cookie: auth=true" http://127.0.0.1:8000/ &
  # Terminal 2
  curl -v http://127.0.0.1:8000/ &
  # Both should return correct responses independently
  ```
- [ ] 6.2 Verify server doesn't crash with concurrent requests
- [ ] 6.3 Verify each request gets independent cookie state
- [ ] 6.4 Check server logs show correct request handling per thread

## 7. Error Handling
- [ ] 7.1 Test malformed cookie header:
  ```bash
  curl -v -H "Cookie: malformed_no_equals" http://127.0.0.1:8000/
  # Should handle gracefully, return 401
  ```
- [ ] 7.2 Test empty cookie header:
  ```bash
  curl -v -H "Cookie:" http://127.0.0.1:8000/
  # Should handle gracefully, return 401
  ```
- [ ] 7.3 Test with multiple cookies including malformed ones:
  ```bash
  curl -v -H "Cookie: auth=true; bad; session=xyz" http://127.0.0.1:8000/
  # Should parse valid cookies, skip malformed
  ```
- [ ] 7.4 Verify no unhandled exceptions in server output
- [ ] 7.5 Verify server continues running after errors

## 8. Code Quality and Documentation
- [ ] 8.1 Add docstrings to new functions:
  - Root path handler in `start_sampleapp.py`
  - Cookie parsing section in `request.py`
- [ ] 8.2 Add comments explaining cookie validation logic
- [ ] 8.3 Follow existing code style (4-space indent, snake_case)
- [ ] 8.4 Keep print statements for debugging (educational value)
- [ ] 8.5 Verify all changes maintain Python 3.6+ compatibility

## 9. Integration with Task 1A
- [ ] 9.1 Verify login flow still works (POST `/login`)
- [ ] 9.2 Verify `Set-Cookie` header still sent on successful login
- [ ] 9.3 Test complete flow: login → get cookie → access root → success
- [ ] 9.4 Verify 401 responses use same formatting as Task 1A
- [ ] 9.5 Ensure no regression in existing functionality

## 10. Documentation and Completion
- [ ] 10.1 Create completion summary document
- [ ] 10.2 Document all test cases and results
- [ ] 10.3 Create quick reference for Task 1B demonstration
- [ ] 10.4 Update README with Task 1B completion status
- [ ] 10.5 Prepare presentation materials for Task 1B

## Dependencies
- Tasks 1.1-1.4 must complete before 2.1-2.4 (need cookie parsing before handler)
- Tasks 2.1-2.4 and 3.1-3.5 can be done in parallel
- Tasks 5.1-5.5 depend on all implementation tasks (1-4)
- Tasks 6.1-6.4 and 7.1-7.5 can be done in parallel after task 5
- Tasks 9.1-9.5 should be done after all core implementation
- Task 10 is final step after all testing complete

## Validation Checklist
Before marking complete, verify:
- [ ] All curl test commands return expected results
- [ ] Browser demonstration works end-to-end
- [ ] Concurrent requests handled correctly
- [ ] Error cases handled gracefully
- [ ] No server crashes or unhandled exceptions
- [ ] Code follows project conventions
- [ ] Integration with Task 1A preserved
- [ ] All requirements from spec.md satisfied
