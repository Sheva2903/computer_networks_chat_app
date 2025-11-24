# Implementation Tasks

## 1. Review and Simplify Existing Code

- [ ] 1.1 Review `daemon/request.py` - Remove or comment out unused TODO methods
- [ ] 1.2 Review `daemon/httpadapter.py` - Remove or comment out unused methods
- [ ] 1.3 Verify cookie parsing is simple and clear (should already be good)
- [ ] 1.4 Verify authentication logic is simple and clear (should already be good)

## 2. Complete Proxy Implementation

- [ ] 2.1 Complete the TODO in `daemon/proxy.py` `run_proxy()` function
  - Create thread for each incoming connection
  - Use daemon threads
  - Call `handle_client()` with proper arguments
- [ ] 2.2 Test proxy forwards requests correctly to backend

## 3. Update Configuration

- [ ] 3.1 Update `config/proxy.conf` to match localhost setup:
  ```
  host "127.0.0.1:8080" {
      proxy_pass http://127.0.0.1:9000;
  }
  ```

## 4. Create Deployment Script

- [ ] 4.1 Create `start_all.sh` script that:
  - Starts backend on port 9000 in background
  - Starts proxy on port 8080 in foreground
  - Handles cleanup on exit
- [ ] 4.2 Make script executable
- [ ] 4.3 Test script works correctly

## 5. Testing

- [ ] 5.1 Test direct backend access (port 9000)
  - Login flow works
  - Cookie authentication works
- [ ] 5.2 Test proxy access (port 8080)
  - Proxy forwards to backend
  - Login flow works through proxy
  - Cookie authentication works through proxy
- [ ] 5.3 Test concurrent requests through proxy

## 6. Documentation

- [ ] 6.1 Update README.md with correct startup instructions
- [ ] 6.2 Create QUICKSTART.md for simple demo
- [ ] 6.3 Document the architecture clearly
- [ ] 6.4 Add testing commands for presentation

## 7. Validation

- [ ] 7.1 Verify all curl commands from SUMMARY_task1.md work through proxy
- [ ] 7.2 Verify browser demo works through proxy
- [ ] 7.3 Ensure code is easy to explain (simplicity check)
- [ ] 7.4 Practice explaining the flow for presentation
