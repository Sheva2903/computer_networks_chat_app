# Add Login Authentication Proposal

## Why
The current `/login` endpoint in the sample application only logs credentials to the console without performing any validation or authentication. Students need a working authentication system that validates credentials, manages authentication state via cookies, and provides proper HTTP status responses to understand practical web security concepts.

## What Changes
- Add credential validation logic to the `/login` POST handler
- Implement Set-Cookie header mechanism for authenticated sessions
- Create 401 Unauthorized response for invalid credentials
- Return index page with auth cookie on successful login
- Enhance Response class to support custom status codes and cookie setting

## Impact
- Affected specs: `authentication-handling` (new capability)
- Affected code:
  - `start_sampleapp.py`: Modify `/login` route handler to validate credentials
  - `daemon/response.py`: Add support for status codes, Set-Cookie headers, and 401 responses
  - `daemon/request.py`: Parse POST body to extract username/password
  - `daemon/httpadapter.py`: Route hook invocation to return response from handler
- Educational value: Demonstrates form-based authentication, cookie-based sessions, and HTTP status codes
