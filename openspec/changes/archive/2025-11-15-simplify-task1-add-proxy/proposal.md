# Simplify Task 1A/1B and Add Proxy Setup

## Why

The requirement document shows that the system should have:
1. **Proxy server at port 8080** - Acts as a reverse proxy forwarding requests
2. **Backend server at port 9000** - Serves the actual web application with login/authentication

Currently, we're running `start_sampleapp.py` directly on port 8000, which works but doesn't match the project requirement architecture shown in Figure 2. We need to simplify the implementation to basics and add the proper proxy layer as required.

The requirement explicitly states:
> "A proxy is started at port 8080 and a backend is started at port 9000. User browser surf the webpage at http://IP:8080 and is redirected to be served at backend http://IP:9000 address"

## What Changes

- **Simplify Task 1A/1B implementation** - Review and remove any unnecessary complexity
- **Add proper proxy setup** - Complete the TODO in `proxy.py` to spawn threads for client connections
- **Create simple deployment script** - Make it easy to start both proxy and backend together
- **Update documentation** - Clear instructions matching the requirement document

### Key Simplifications:
- Remove unused/incomplete methods in `httpadapter.py` and `request.py`
- Keep cookie parsing simple (already good)
- Keep authentication logic simple (already good)
- Focus on what's actually needed for the requirements

### Architecture:
```
Browser (port 8080) → Proxy Server → Backend (port 9000)
                                    ↓
                              [Login Handler]
                              [Cookie Check Handler]
                              [Static Files]
```

## Impact

- **Affected specs**: None (Task 1A/1B already implemented correctly)
- **New functionality**: Proxy layer properly integrated
- **Code changes**:
  - `daemon/proxy.py` - Complete the TODO for threading
  - `config/proxy.conf` - Update to match localhost:9000 backend
  - New: `start_all.sh` - Simple script to start proxy + backend
  - Clean up: Remove unused TODO methods in `httpadapter.py`, `request.py`
- **Educational value**: Demonstrates clear separation between proxy and application layers
- **Backward compatibility**: Fully compatible - existing sampleapp still works standalone
