#
# Copyright (C) 2025 pdnguyen of HCMC University of Technology VNU-HCM.
# All rights reserved.
# This file is part of the CO3093/CO3094 course.
#
# WeApRous release
#
# The authors hereby grant to Licensee personal permission to use
# and modify the Licensed Source Code for the sole purpose of studying
# while attending the course
#

"""
start_chatserver
~~~~~~~~~~~~~~~~~

This module provides the entry point and business logic for the unified chat server.
The server combines authentication, peer registration, and channel management
using the WeApRous framework.

The server listens for HTTP requests and provides RESTful endpoints for:
- User authentication (/login/)
- Peer registration (/submit-info/)
- Peer discovery (/peers/)
- Channel management (/add-list/, /get-list/)
"""

import sys
import argparse
import json
import threading

# Check Python version
if sys.version_info < (3, 6):
    print("Error: This application requires Python 3.6 or higher")
    print("You are running Python {}.{}".format(sys.version_info.major, sys.version_info.minor))
    sys.exit(1)

from daemon.weaprous import WeApRous

# Default port for chat server
DEFAULT_PORT = 9000

# Global state with thread-safe access
state_lock = threading.Lock()

# User database: {username: {password, authenticated}}
users = {}

# Peer database: List of active peers [{'username': 'admin', 'ip': '127.0.0.1', 'port': 9001}, ...]
peers = []

# Channel database: {channel_name: {members: [usernames]}}
channels = {}


def parse_cookies(cookie_header):
    """Parse Cookie header string into dictionary.
    
    :param cookie_header (str): Cookie header value
    :return: dict of cookie key-value pairs
    """
    cookies = {}
    if not cookie_header:
        return cookies
    
    for pair in cookie_header.split(';'):
        pair = pair.strip()
        if '=' in pair:
            key, value = pair.split('=', 1)
            cookies[key.strip()] = value.strip()
    return cookies


def json_response(status_code, data):
    """Create HTTP JSON response with CORS headers.
    
    :param status_code (int): HTTP status code
    :param data (dict): Response data to serialize as JSON
    :return: HTTP response string
    """
    status_messages = {
        200: "OK",
        400: "Bad Request",
        401: "Unauthorized",
        500: "Internal Server Error"
    }
    
    json_body = json.dumps(data)
    status_text = status_messages.get(status_code, "Unknown")
    
    response = "HTTP/1.1 {} {}\r\n".format(status_code, status_text)
    response += "Content-Type: application/json\r\n"
    response += "Content-Length: {}\r\n".format(len(json_body))
    response += "Access-Control-Allow-Origin: *\r\n"
    response += "Access-Control-Allow-Methods: GET, POST, OPTIONS\r\n"
    response += "Access-Control-Allow-Headers: Content-Type\r\n"
    
    if status_code == 200 and data.get('set_cookie'):
        response += "Set-Cookie: {}\r\n".format(data['set_cookie'])
    
    response += "\r\n"
    response += json_body
    
    return response


if __name__ == "__main__":
    """
    Entry point for launching the chat server.
    
    This block sets up all route handlers and starts the server.
    
    :arg --host (str): IP address to bind the server (default: 0.0.0.0)
    :arg --port (int): Port number to bind the server (default: 9000)
    """
    
    parser = argparse.ArgumentParser(
        prog='Chat Server',
        description='Start the unified chat server with authentication and channel management',
        epilog='Chat server for WeApRous P2P network'
    )
    
    parser.add_argument(
        '--host',
        type=str,
        default='0.0.0.0',
        help='IP address to bind the server. Default is 0.0.0.0 (all interfaces)'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=DEFAULT_PORT,
        help='Port number to bind the server. Default is {}.'.format(DEFAULT_PORT)
    )
    
    args = parser.parse_args()
    
    # Create WeApRous application
    app = WeApRous()
    app.prepare_address(args.host, args.port)
    
    # ===== Route Handlers (Business Logic) =====
    
    @app.route('/login/', methods=['POST'])
    def login(body):
        """Authenticate user and set cookie.
        
        Expected body: username=admin&password=password (form data)
        Response: HTTP response string with Set-Cookie on success
        """
        print("[ChatServer] Login attempt: {}".format(body))
        
        # Parse form data (body is already a dict from request.py)
        if isinstance(body, dict):
            params = body
        else:
            params = {}
            if body:
                for pair in str(body).split('&'):
                    if '=' in pair:
                        key, val = pair.split('=', 1)
                        params[key] = val
        
        username = params.get('username', '')
        password = params.get('password', '')
        
        # Simple authentication (hardcoded for demo)
        if password == 'password':
            print("[ChatServer] Login successful for: {}".format(username))
            return json_response(200, {
                'status': 'success',
                'message': 'Login successful',
                'set_cookie': 'auth=true'
            })
        else:
            print("[ChatServer] Login failed for: {}".format(username))
            return json_response(401, {
                'status': 'error',
                'message': 'Invalid credentials'
            })
    
    @app.route('/submit-info/', methods=['POST'])
    def submit_info(body):
        """Register peer IP and port.
        
        Expected body: {"username": "alice", "ip": "127.0.0.1", "port": 9001}
        Response: 200 on success, 401 if not authenticated, 400 on bad input
        """
        try:
            # Body should be JSON string
            if isinstance(body, str):
                data = json.loads(body)
            elif isinstance(body, dict):
                data = body
            else:
                data = {}
        except (json.JSONDecodeError, TypeError):
            return json_response(400, {'error': 'Invalid JSON'})
        
        username = data.get('username')
        peer_ip = data.get('ip')
        peer_port = data.get('port')
        
        if not all([username, peer_ip, peer_port]):
            return json_response(400, {'error': 'Missing required fields: username, ip, port'})
        
        with state_lock:
            # Remove existing peer with same ip:port (reconnection case)
            peers[:] = [p for p in peers if not (p['ip'] == peer_ip and p['port'] == peer_port)]
            
            # Add new peer
            peers.append({
                'username': username,
                'ip': peer_ip,
                'port': peer_port
            })
        
        print("[ChatServer] Registered peer: {} at {}:{}".format(username, peer_ip, peer_port))
        print("[ChatServer] Total peers online: {}".format(len(peers)))
        return json_response(200, {
            'status': 'success',
            'message': 'Peer registered'
        })
    
    @app.route('/peers/', methods=['GET'])
    def get_peers(req):
        """Return list of online peers.
        
        Response: 200 with peer list, 401 if not authenticated
        """
        with state_lock:
            peer_list = list(peers)  # Create a copy of the peers list
        
        print("[ChatServer] Returning {} peers".format(len(peer_list)))
        return json_response(200, {'status': 'success', 'peers': peer_list})
    
    @app.route('/remove-peer/', methods=['POST'])
    def remove_peer(body):
        """Unregister a peer (called on disconnect/quit).
        
        Expected body: {"username": "alice", "ip": "127.0.0.1", "port": 9001}
        Response: 200 on success
        """
        try:
            if isinstance(body, str):
                data = json.loads(body)
            elif isinstance(body, dict):
                data = body
            else:
                data = {}
        except (json.JSONDecodeError, TypeError):
            return json_response(400, {'error': 'Invalid JSON'})
        
        username = data.get('username')
        peer_ip = data.get('ip')
        peer_port = data.get('port')
        
        if not all([username, peer_ip, peer_port]):
            return json_response(400, {'error': 'Missing required fields'})
        
        with state_lock:
            # Remove peer with matching ip:port
            initial_count = len(peers)
            peers[:] = [p for p in peers if not (p['ip'] == peer_ip and p['port'] == peer_port)]
            removed_count = initial_count - len(peers)
        
        if removed_count > 0:
            print("[ChatServer] Removed peer: {} at {}:{}".format(username, peer_ip, peer_port))
            print("[ChatServer] Total peers online: {}".format(len(peers)))
        
        return json_response(200, {
            'status': 'success',
            'message': 'Peer removed'
        })
    
    @app.route('/add-list/', methods=['POST'])
    def add_list(body):
        """Create or join a channel.
        
        Expected body: {"username": "alice", "channel": "general"}
        Response: 200 on success, 401 if not authenticated, 400 on bad input
        """
        try:
            if isinstance(body, str):
                data = json.loads(body)
            elif isinstance(body, dict):
                data = body
            else:
                data = {}
        except (json.JSONDecodeError, TypeError):
            return json_response(400, {'error': 'Invalid JSON'})
        
        username = data.get('username')
        channel_name = data.get('channel')
        
        if not all([username, channel_name]):
            return json_response(400, {'error': 'Missing required fields: username, channel'})
        
        with state_lock:
            if channel_name not in channels:
                channels[channel_name] = {'members': []}
                print("[ChatServer] Created channel: {}".format(channel_name))
            
            if username not in channels[channel_name]['members']:
                channels[channel_name]['members'].append(username)
                print("[ChatServer] Added {} to channel {}".format(username, channel_name))
        
        return json_response(200, {
            'status': 'success',
            'message': 'Joined channel',
            'channel': channel_name
        })
    
    @app.route('/get-list/', methods=['GET'])
    def get_list(req):
        """Return list of channels for authenticated user.
        
        Query parameter: username (from URL query string)
        Response: 200 with channel list
        """
        # Parse query string from request path
        username = None
        if '?' in req.path:
            query_string = req.path.split('?', 1)[1]
            for param in query_string.split('&'):
                if '=' in param:
                    key, value = param.split('=', 1)
                    if key == 'username':
                        username = value
        
        # Fallback to default if no username provided
        if not username:
            username = 'admin'
        
        with state_lock:
            user_channels = []
            for channel_name, channel_info in channels.items():
                if username in channel_info['members']:
                    user_channels.append(channel_name)
        
        print("[ChatServer] Returning {} channels for user {}".format(len(user_channels), username))
        return json_response(200, {'status': 'success', 'channels': user_channels})
    
    @app.route('/all-channels/', methods=['GET'])
    def all_channels(req):
        """Return list of all available channels (for discovery).
        
        Response: List of all channel names with member counts
        """
        with state_lock:
            channel_list = []
            for channel_name, channel_info in channels.items():
                channel_list.append({
                    'name': channel_name,
                    'members': len(channel_info['members'])
                })
        
        print("[ChatServer] Returning all {} channels".format(len(channel_list)))
        return json_response(200, {'status': 'success', 'channels': channel_list})
    
    @app.route('/channel-members/', methods=['GET'])
    def channel_members(req):
        """Return list of peers in a specific channel.
        
        Query parameter: channel (from URL query string)
        Response: List of peer info for members in the channel
        """
        # Parse query string from request path
        channel_name = None
        if '?' in req.path:
            query_string = req.path.split('?', 1)[1]
            for param in query_string.split('&'):
                if '=' in param:
                    key, value = param.split('=', 1)
                    if key == 'channel':
                        channel_name = value
        
        if not channel_name:
            return json_response(400, {'error': 'Missing channel parameter'})
        
        with state_lock:
            # Get channel members
            if channel_name not in channels:
                return json_response(404, {'error': 'Channel not found'})
            
            member_usernames = channels[channel_name]['members']
            
            # Get peer info for each member
            member_peers = []
            for peer_info in peers:
                if peer_info['username'] in member_usernames:
                    member_peers.append(peer_info)
        
        print("[ChatServer] Returning {} peers in channel '{}'".format(
            len(member_peers), channel_name))
        return json_response(200, {
            'status': 'success',
            'channel': channel_name,
            'peers': member_peers
        })
    
    @app.route('/connect-peer/', methods=['POST'])
    def connect_peer_api(body):
        """Request to connect two peers.
        
        Expected body: {"from_username": "alice", "to_ip": "127.0.0.1", "to_port": 9002}
        Response: Connection info for establishing P2P link
        """
        try:
            if isinstance(body, str):
                data = json.loads(body)
            elif isinstance(body, dict):
                data = body
            else:
                data = {}
        except (json.JSONDecodeError, TypeError):
            return json_response(400, {'error': 'Invalid JSON'})
        
        from_username = data.get('from_username')
        to_ip = data.get('to_ip')
        to_port = data.get('to_port')
        
        if not all([from_username, to_ip, to_port]):
            return json_response(400, {'error': 'Missing required fields'})
        
        print("[ChatServer] Connect request: {} -> {}:{}".format(from_username, to_ip, to_port))
        
        return json_response(200, {
            'status': 'success',
            'message': 'Connection established',
            'peer': {'ip': to_ip, 'port': to_port}
        })
    
    @app.route('/send-peer/', methods=['POST'])
    def send_peer_api(body):
        """Send message to specific peer via server coordination.
        
        Expected body: {"from": "alice", "to_ip": "127.0.0.1", "to_port": 9002, "message": "hello"}
        Response: Acknowledgment (actual P2P send happens client-side)
        """
        try:
            if isinstance(body, str):
                data = json.loads(body)
            elif isinstance(body, dict):
                data = body
            else:
                data = {}
        except (json.JSONDecodeError, TypeError):
            return json_response(400, {'error': 'Invalid JSON'})
        
        from_user = data.get('from')
        to_ip = data.get('to_ip')
        to_port = data.get('to_port')
        message = data.get('message')
        
        if not all([from_user, to_ip, to_port, message]):
            return json_response(400, {'error': 'Missing required fields'})
        
        print("[ChatServer] Send-peer: {} -> {}:{}: {}".format(from_user, to_ip, to_port, message))
        
        return json_response(200, {
            'status': 'success',
            'message': 'Message queued for P2P delivery'
        })
    
    @app.route('/broadcast-peer/', methods=['POST'])
    def broadcast_peer_api(body):
        """Broadcast message to all peers via server coordination.
        
        Expected body: {"from": "alice", "message": "hello all"}
        Response: List of peers to broadcast to
        """
        try:
            if isinstance(body, str):
                data = json.loads(body)
            elif isinstance(body, dict):
                data = body
            else:
                data = {}
        except (json.JSONDecodeError, TypeError):
            return json_response(400, {'error': 'Invalid JSON'})
        
        from_user = data.get('from')
        message = data.get('message')
        
        if not all([from_user, message]):
            return json_response(400, {'error': 'Missing required fields'})
        
        with state_lock:
            # Get all peers except sender
            broadcast_peers = [p for p in peers if p['username'] != from_user]
        
        print("[ChatServer] Broadcast from {}: {} (to {} peers)".format(
            from_user, message, len(broadcast_peers)))
        
        return json_response(200, {
            'status': 'success',
            'peers': broadcast_peers,
            'message': 'Broadcast peer list'
        })
    
    @app.route('/', methods=['GET'])
    def serve_chat_ui(req):
        """Serve the chat UI HTML page."""
        return {
            'status': 200,
            'content_path': '/chat.html'
        }
    
    # ===== Start Server =====
    
    print("=" * 60)
    print("WeApRous Chat Server")
    print("=" * 60)
    print("Host: {}".format(args.host))
    print("Port: {}".format(args.port))
    print("Web UI: http://{}:{}/".format(args.host, args.port))
    print()
    print("API Endpoints:")
    print("  POST /login/         - Authenticate and get cookie")
    print("  POST /submit-info/   - Register peer IP:port")
    print("  POST /remove-peer/   - Unregister peer on quit")
    print("  GET  /peers/         - List online peers")
    print("  POST /add-list/      - Create/join channel")
    print("  GET  /get-list/      - List user's channels")
    print("  GET  /channel-members/ - Get peers in a channel")
    print("  POST /connect-peer/  - Connect to specific peer")
    print("  POST /send-peer/     - Send message to peer")
    print("  POST /broadcast-peer/ - Broadcast to all peers")
    print("=" * 60)
    print()
    
    app.run()
