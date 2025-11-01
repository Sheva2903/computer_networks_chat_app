# WeApRous - Web Application Proxy Server

A custom HTTP proxy server and backend framework built from scratch using Python's socket programming. This project is part of the CO3093/CO3094 Computer Networks course at HCMC University of Technology (VNU-HCM).

## 🚀 Features

- **Custom HTTP Server**: Built from the ground up using Python sockets
- **Reverse Proxy**: Load balancing with configurable routing policies
- **Virtual Host Support**: Route requests based on hostname/IP
- **Cookie-Based Authentication**: Session management with login system
- **Static File Serving**: Support for HTML, CSS, images, and more
- **RESTful Routing**: Flexible request handling with custom route definitions
- **Multi-threaded**: Concurrent client connection handling

## 📋 Requirements

- Python 3.6 or higher
- No external dependencies required (uses only Python standard library)

## 🏗️ Project Structure

```
CO3094-weaprous/
├── daemon/               # Core server modules
│   ├── backend.py       # Backend server implementation
│   ├── proxy.py         # Proxy server implementation
│   ├── httpadapter.py   # HTTP request/response handler
│   ├── request.py       # HTTP request parser
│   ├── response.py      # HTTP response builder
│   ├── dictionary.py    # Case-insensitive dictionary utilities
│   └── utils.py         # Helper functions
├── apps/                # Application handlers
│   └── sampleApp.py     # Sample application with login
├── www/                 # HTML files
│   ├── index.html       # Welcome page
│   └── login.html       # Login page
├── static/              # Static assets
│   ├── css/            # Stylesheets
│   └── images/         # Images and media
├── config/              # Configuration files
│   └── proxy.conf      # Proxy routing configuration
├── cert/                # SSL certificates (optional)
├── start_backend.py     # Backend server launcher
├── start_proxy.py       # Proxy server launcher
└── start_sampleapp.py   # Sample app launcher
```

## 🎯 Quick Start

### 1. Start the Backend Server

```bash
python3 start_backend.py --server-ip 127.0.0.1 --server-port 9000
```

### 2. Start the Proxy Server

```bash
python3 start_proxy.py --server-ip 127.0.0.1 --server-port 8080
```

### 3. Start the Sample Application (with authentication)

```bash
python3 start_sampleapp.py --server-ip 127.0.0.1 --server-port 8000
```

### 4. Access the Application

Open your browser and navigate to:
- `http://127.0.0.1:8000/` - Welcome page
- `http://127.0.0.1:8000/login.html` - Login page

**Default credentials:**
- Username: `admin`
- Password: `password`

## 🔧 Configuration

### Proxy Configuration (`config/proxy.conf`)

Configure virtual hosts and load balancing:

```conf
host "192.168.56.103:8080" {
    proxy_pass http://192.168.56.103:9000;
}

host "app1.local" {
    proxy_pass http://192.168.56.103:9001;
}

host "app2.local" {
    proxy_set_header Host $host;
    proxy_pass http://192.168.56.210:9002;
    proxy_pass http://192.168.56.220:9002;
    dist_policy round-robin
}
```

## 🧪 Testing

### Test Login Endpoint

```bash
curl -v -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=password"
```

### Test Cookie Authentication

```bash
curl -v http://127.0.0.1:8000/ \
  -H "Cookie: session_id=your_session_id"
```

## 📚 Key Components

### HTTP Adapter
- Handles incoming HTTP requests
- Routes requests to appropriate handlers
- Manages request/response lifecycle

### Request Parser
- Parses HTTP headers and body
- Extracts cookies and form data
- Supports GET and POST methods

### Response Builder
- Constructs HTTP responses
- MIME type detection
- Cookie management
- Status code handling (200, 401, 404)

### Proxy Server
- Virtual host routing
- Load balancing (round-robin)
- Request forwarding
- Header manipulation

## 🎓 Educational Purpose

This project is designed for educational purposes as part of the Computer Networks course. It demonstrates:

- Low-level socket programming
- HTTP protocol implementation
- Client-server architecture
- Proxy server design patterns
- Session management
- RESTful API design

## 🤝 Contributing

This is a course project. Modifications should be made according to the course requirements and professor's guidance.

## 📄 License

Copyright (C) 2025 pdnguyen of HCMC University of Technology VNU-HCM.

Released under the MIT License Agreement for educational purposes only. The authors grant personal permission to use and modify the source code solely for studying while attending the course.

## 🔗 Repository

[GitHub Repository](https://github.com/Sheva2903/computer_networks_chat_app)

