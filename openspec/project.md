# Project Context

## Purpose
WeApRous (Web Application Routing System) is an educational HTTP proxy and web framework built from scratch using Python's socket and threading libraries. The project demonstrates fundamental networking concepts including:
- Custom HTTP request/response parsing and handling
- Multi-threaded TCP server implementation
- Reverse proxy with host-based routing and load balancing
- RESTful web application framework with decorator-based routing
- Static file serving with MIME type detection

This is part of the CO3093/CO3094 Computer Networks course at HCMC University of Technology (VNU-HCM).

## Tech Stack
- **Language**: Python 3.6+ (minimum version required)
- **Core Libraries**: socket, threading, os, mimetypes, json, datetime
- **Architecture**: Custom HTTP server/proxy implementation (no Flask/Django/requests)
- **Configuration**: Custom `.conf` file format for proxy routing rules
- **File Structure**:
  - `daemon/` - Core HTTP server and proxy modules
  - `apps/` - Sample web applications using WeApRous framework
  - `www/` - Static HTML files
  - `static/` - CSS, JavaScript, and images
  - `config/` - Proxy configuration files

## Project Conventions

### Code Style
- Python 3.6+ syntax with print() functions
- 4-space indentation
- Docstrings follow reStructuredText format with `:param`, `:rtype`, `:attrs` notation
- Class attributes documented with `#:` inline comments
- File headers include copyright notice from HCMUT
- Naming conventions:
  - Classes: PascalCase (e.g., `HttpAdapter`, `WeApRous`)
  - Functions/methods: snake_case (e.g., `handle_client`, `build_response`)
  - Constants: UPPERCASE (e.g., `PROXY_PASS`, `BASE_DIR`)

### Architecture Patterns
- **Separation of Concerns**: Request, Response, and HttpAdapter are separate classes
- **Decorator Pattern**: Route registration using `@app.route()` decorators
- **Thread-per-Connection**: Each client connection handled in a separate daemon thread
- **Dictionary-based Routing**: Routes stored as `{(METHOD, PATH): handler}` tuples
- **Proxy Pass Configuration**: External config file maps hostnames to backend servers
- **MIME-type Based Directory Resolution**: Different content types served from different base directories

### Testing Strategy
- Manual testing using browser and curl
- Rest client extension to send HTTP request and view the response in Visual Studio Code directly (already installed)
- Test with multiple backend servers on different ports (9000, 9001, 9002)
- Proxy tested with hostname mapping (e.g., `app1.local`, `app2.local`)
- TODO markers indicate incomplete implementations for students to complete

### Git Workflow
- Educational project with iterative development
- Students complete TODO sections as assignments
- Code should maintain compatibility with existing structure

## Domain Context

### HTTP Protocol Implementation
- Custom parsing of HTTP request lines (METHOD, PATH, VERSION)
- Manual header parsing and formatting
- Support for GET and POST methods
- Cookie and authentication header handling (partially implemented)

### Proxy Server Concepts
- **Host-based routing**: Routes requests based on `Host:` header
- **Proxy pass**: Forwards requests to backend servers
- **Load balancing**: Round-robin policy support (TODO for students)
- **Multi-backend routing**: Single hostname can map to multiple backends

### Educational TODOs
The codebase contains multiple TODO comments indicating areas for students to implement:
- Multi-threaded connection handling in `backend.py` and `proxy.py`
- Cookie parsing in `request.py`
- Content loading in `response.py`
- Hook handling in `httpadapter.py`
- Authentication mechanisms
- Additional MIME type support
- Load balancing policies

## Important Constraints
- **Python 3.6+ required** - All entry scripts validate Python version on startup
- No external web frameworks (Flask, Django, etc.)
- No external HTTP libraries (requests, urllib3, etc.)
- Must use raw sockets and manual HTTP parsing
- Thread safety considerations for concurrent connections
- Academic license - code for educational purposes only
- Must maintain compatibility with existing daemon module structure

## External Dependencies
- **Minimal external dependencies** - relies on Python standard library only
- Standard library modules:
  - `socket` - TCP networking
  - `threading` - Concurrent connection handling
  - `os` - File system operations
  - `mimetypes` - Content type detection
  - `json` - JSON parsing for RESTful APIs
  - `datetime` - Timestamp generation
  - `argparse` - Command-line argument parsing
- No external packages (no pip requirements)
