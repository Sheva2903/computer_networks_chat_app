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
daemon.chatpeer
~~~~~~~~~~~~~~~~~

This module provides a chat peer client with both server communication
and peer-to-peer messaging capabilities.

Server Communication:
- login() - Authenticate and receive cookie
- register_peer() - Submit IP:port to server
- get_peers() - Discover other online peers
- join_channel() - Create/join a channel
- list_channels() - List user's channels

P2P Communication:
- start_listener() - Background thread accepting incoming messages
- send_message() - Send to specific peer
- broadcast_message() - Send to all connected peers
- connect_peer() - Add peer to connection list

Usage Example:
--------------
>>> from daemon.chatpeer import ChatPeer
>>> peer = ChatPeer("http://localhost:9000")
>>> peer.login("admin", "password")
>>> peer.register_peer("127.0.0.1", 9001)
>>> peer.start_listener(9001)
>>> peers = peer.get_peers()
>>> peer.send_message("127.0.0.1", 9002, {"text": "Hello!"})
"""

import socket
import json
import threading
import time


class ChatPeer:
    """Chat peer client with server communication and P2P messaging."""
    
    def __init__(self, server_url):
        """Initialize chat peer.
        
        :param server_url (str): Chat server URL (e.g., "http://localhost:9000")
        """
        self.server_url = server_url.rstrip('/')
        self.auth_cookie = None
        self.username = None
        self.my_ip = None
        self.my_port = None
        self.connected_peers = []  # List of (ip, port) tuples
        self.listener_socket = None
        self.listener_thread = None
        self.message_callback = None
        self.running = False
    
    def _send_http_request(self, method, path, body=None, content_type='application/json'):
        """Send HTTP request to server.
        
        :param method (str): HTTP method (GET, POST)
        :param path (str): Request path
        :param body (str): Request body (for POST)
        :param content_type (str): Content-Type header
        :return: Response body as string
        """
        # Parse server URL
        url = self.server_url.replace('http://', '')
        if ':' in url:
            host, port = url.split(':', 1)
            port = int(port)
        else:
            host = url
            port = 80
        
        # Build HTTP request
        request = "{} {} HTTP/1.1\r\n".format(method, path)
        request += "Host: {}:{}\r\n".format(host, port)
        
        if self.auth_cookie:
            request += "Cookie: {}\r\n".format(self.auth_cookie)
        
        if body:
            request += "Content-Type: {}\r\n".format(content_type)
            request += "Content-Length: {}\r\n".format(len(body))
        
        request += "\r\n"
        
        if body:
            request += body
        
        # Send request
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.connect((host, port))
            sock.sendall(request.encode())
            
            # Receive response
            response = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
                # Check if we have complete response
                if b"\r\n\r\n" in response:
                    # Check if we've received all the body based on Content-Length
                    try:
                        header_end = response.index(b"\r\n\r\n")
                        headers_part = response[:header_end].decode()
                        body_part = response[header_end + 4:]
                        
                        # Look for Content-Length
                        content_length = None
                        for line in headers_part.split('\r\n'):
                            if line.lower().startswith('content-length:'):
                                content_length = int(line.split(':', 1)[1].strip())
                                break
                        
                        # If we know content length and have it all, break
                        if content_length is not None and len(body_part) >= content_length:
                            break
                        # If no content-length and chunk is small, assume complete
                        elif content_length is None and len(chunk) < 4096:
                            break
                    except:
                        # If parsing fails, just wait for small chunk
                        if len(chunk) < 4096:
                            break
        finally:
            sock.close()
        
        # Parse response
        response_str = response.decode('utf-8', errors='ignore')
        
        # Split headers and body
        if '\r\n\r\n' in response_str:
            headers_part, body_part = response_str.split('\r\n\r\n', 1)
            
            # Check for Set-Cookie in response
            for line in headers_part.split('\r\n'):
                if line.lower().startswith('set-cookie:'):
                    cookie = line.split(':', 1)[1].strip()
                    self.auth_cookie = cookie
                    print("[ChatPeer] Received cookie: {}".format(cookie))
            
            # Extract only Content-Length bytes from body
            content_length = None
            for line in headers_part.split('\r\n'):
                if line.lower().startswith('content-length:'):
                    content_length = int(line.split(':', 1)[1].strip())
                    break
            
            if content_length is not None:
                return body_part[:content_length]
            
            return body_part.strip()
        
        return ""
    
    def login(self, username, password):
        """Authenticate with server.
        
        :param username (str): Username
        :param password (str): Password
        :return: True on success, False on failure
        """
        print("[ChatPeer] Logging in as {}...".format(username))
        
        body = "username={}&password={}".format(username, password)
        
        try:
            response = self._send_http_request('POST', '/login/', body, content_type='application/x-www-form-urlencoded')
            
            if not response:
                print("[ChatPeer] Login failed: Empty response")
                return False
            
            data = json.loads(response)
            
            if data.get('status') == 'success':
                self.username = username
                print("[ChatPeer] Login successful")
                return True
            else:
                print("[ChatPeer] Login failed: {}".format(data.get('message')))
                return False
        except json.JSONDecodeError as e:
            print("[ChatPeer] Login error: Failed to parse JSON response")
            print("[ChatPeer] Response was: {}".format(response[:200]))
            return False
        except Exception as e:
            print("[ChatPeer] Login error: {}".format(e))
            return False
    
    def register_peer(self, my_ip, my_port):
        """Register peer endpoint with server.
        
        :param my_ip (str): This peer's IP address
        :param my_port (int): This peer's listening port
        :return: True on success, False on failure
        """
        if not self.auth_cookie:
            print("[ChatPeer] Error: Must login first")
            return False
        
        self.my_ip = my_ip
        self.my_port = my_port
        
        print("[ChatPeer] Registering peer at {}:{}...".format(my_ip, my_port))
        
        body = json.dumps({
            'username': self.username,
            'ip': my_ip,
            'port': my_port
        })
        
        try:
            response = self._send_http_request('POST', '/submit-info/', body)
            data = json.loads(response) if response else {}
            
            if data.get('status') == 'success':
                print("[ChatPeer] Peer registration successful")
                return True
            else:
                print("[ChatPeer] Peer registration failed")
                return False
        except Exception as e:
            print("[ChatPeer] Registration error: {}".format(e))
            return False
    
    def get_peers(self):
        """Get list of online peers from server.
        
        :return: List of peer dictionaries with username, ip, port
        """
        if not self.auth_cookie:
            print("[ChatPeer] Error: Must login first")
            return []
        
        print("[ChatPeer] Fetching peer list...")
        
        try:
            response = self._send_http_request('GET', '/peers/')
            data = json.loads(response) if response else {}
            
            peers = data.get('peers', [])
            print("[ChatPeer] Found {} peers".format(len(peers)))
            return peers
        except Exception as e:
            print("[ChatPeer] Error fetching peers: {}".format(e))
            return []
    
    def join_channel(self, channel_name):
        """Create or join a channel.
        
        :param channel_name (str): Channel name to join
        :return: True on success, False on failure
        """
        if not self.auth_cookie:
            print("[ChatPeer] Error: Must login first")
            return False
        
        print("[ChatPeer] Joining channel '{}'...".format(channel_name))
        
        body = json.dumps({
            'username': self.username,
            'channel': channel_name
        })
        
        try:
            response = self._send_http_request('POST', '/add-list/', body)
            data = json.loads(response) if response else {}
            
            if data.get('status') == 'success':
                print("[ChatPeer] Joined channel '{}'".format(channel_name))
                return True
            else:
                print("[ChatPeer] Failed to join channel")
                return False
        except Exception as e:
            print("[ChatPeer] Error joining channel: {}".format(e))
            return False
    
    def list_channels(self):
        """List channels this user has joined.
        
        :return: List of channel names
        """
        if not self.auth_cookie:
            print("[ChatPeer] Error: Must login first")
            return []
        
        print("[ChatPeer] Fetching channel list...")
        
        try:
            path = '/get-list/?username={}'.format(self.username)
            response = self._send_http_request('GET', path)
            data = json.loads(response) if response else {}
            
            channels = data.get('channels', [])
            print("[ChatPeer] Found {} channels".format(len(channels)))
            return channels
        except Exception as e:
            print("[ChatPeer] Error fetching channels: {}".format(e))
            return []
    
    def get_all_channels(self):
        """Get list of all available channels for discovery.
        
        :return: List of channel info dictionaries with name and member count
        """
        if not self.auth_cookie:
            print("[ChatPeer] Error: Must login first")
            return []
        
        print("[ChatPeer] Discovering all channels...")
        
        try:
            response = self._send_http_request('GET', '/all-channels/')
            data = json.loads(response) if response else {}
            
            channels = data.get('channels', [])
            print("[ChatPeer] Found {} available channels".format(len(channels)))
            return channels
        except Exception as e:
            print("[ChatPeer] Error fetching all channels: {}".format(e))
            return []
    
    def get_channel_members(self, channel_name):
        """Get list of peers in a specific channel.
        
        :param channel_name (str): Channel name
        :return: List of peer dictionaries with username, ip, port
        """
        if not self.auth_cookie:
            print("[ChatPeer] Error: Must login first")
            return []
        
        print("[ChatPeer] Fetching members for channel '{}'...".format(channel_name))
        
        try:
            path = '/channel-members/?channel={}'.format(channel_name)
            response = self._send_http_request('GET', path)
            data = json.loads(response) if response else {}
            
            if data.get('status') == 'success':
                peers = data.get('peers', [])
                print("[ChatPeer] Found {} peers in channel '{}'".format(
                    len(peers), channel_name))
                return peers
            else:
                print("[ChatPeer] Error: {}".format(data.get('error', 'Unknown error')))
                return []
        except Exception as e:
            print("[ChatPeer] Error fetching channel members: {}".format(e))
            return []
    
    def _handle_incoming_message(self, conn, addr):
        """Handle incoming P2P message in separate thread.
        
        :param conn: Socket connection
        :param addr: Peer address tuple
        """
        try:
            data = conn.recv(4096).decode()
            if data:
                message = json.loads(data)
                print("[ChatPeer] Received from {}:{}: {}".format(
                    addr[0], addr[1], message.get('text', '')))
                
                if self.message_callback:
                    self.message_callback(addr, message)
        except Exception as e:
            print("[ChatPeer] Error handling message: {}".format(e))
        finally:
            conn.close()
    
    def start_listener(self, port, callback=None):
        """Start background thread to listen for incoming P2P messages.
        
        :param port (int): Port to listen on
        :param callback (function): Optional callback(addr, message) for received messages
        """
        self.message_callback = callback
        self.my_port = port
        
        def listen():
            self.listener_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.listener_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.listener_socket.bind(("0.0.0.0", port))
            self.listener_socket.listen(10)
            self.running = True
            
            print("[ChatPeer] Listening for P2P messages on port {}".format(port))
            
            while self.running:
                try:
                    self.listener_socket.settimeout(1.0)
                    conn, addr = self.listener_socket.accept()
                    threading.Thread(
                        target=self._handle_incoming_message,
                        args=(conn, addr),
                        daemon=True
                    ).start()
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        print("[ChatPeer] Listener error: {}".format(e))
                    break
        
        self.listener_thread = threading.Thread(target=listen, daemon=True)
        self.listener_thread.start()
        time.sleep(0.1)  # Give listener time to start
    
    def stop_listener(self):
        """Stop the background listener thread."""
        self.running = False
        if self.listener_socket:
            self.listener_socket.close()
    
    def connect_to_all_peers(self):
        """Auto-connect to all online peers from server (excluding self).
        
        :return: Number of peers connected
        """
        peers = self.get_peers()
        if not peers:
            return 0
        
        connected_count = 0
        for peer_info in peers:
            peer_ip = peer_info['ip']
            peer_port = peer_info['port']
            
            # Skip self
            if peer_ip == self.my_ip and peer_port == self.my_port:
                continue
            
            peer_tuple = (peer_ip, peer_port)
            if peer_tuple not in self.connected_peers:
                self.connected_peers.append(peer_tuple)
                print("[ChatPeer] Auto-connected to {}:{}".format(peer_ip, peer_port))
                connected_count += 1
        
        return connected_count
    
    def connect_peer(self, peer_ip, peer_port):
        """Manually add peer to connected peers list.
        
        :param peer_ip (str): Peer IP address
        :param peer_port (int): Peer port
        :return: True if added, False if already connected
        """
        peer_tuple = (peer_ip, peer_port)
        if peer_tuple not in self.connected_peers:
            self.connected_peers.append(peer_tuple)
            print("[ChatPeer] Connected to peer {}:{}".format(peer_ip, peer_port))
            return True
        return False
    
    def disconnect_peer(self, peer_ip, peer_port):
        """Remove peer from connected peers list.
        
        :param peer_ip (str): Peer IP address
        :param peer_port (int): Peer port
        """
        peer_tuple = (peer_ip, peer_port)
        if peer_tuple in self.connected_peers:
            self.connected_peers.remove(peer_tuple)
            print("[ChatPeer] Disconnected from peer {}:{}".format(peer_ip, peer_port))
    
    def send_message(self, peer_ip, peer_port, message_text, channel="general"):
        """Send message to specific peer via direct P2P connection.
        
        :param peer_ip (str): Target peer IP
        :param peer_port (int): Target peer port
        :param message_text (str): Message text
        :param channel (str): Channel name
        :return: True on success, False on failure
        """
        peer_tuple = (peer_ip, peer_port)
        
        # Check if peer is connected
        if peer_tuple not in self.connected_peers:
            print("[ChatPeer] Error: Not connected to {}:{}. Use 'connect-all' first.".format(peer_ip, peer_port))
            return False
        
        message = {
            'type': 'message',
            'from': self.username or 'anonymous',
            'channel': channel,
            'text': message_text,
            'timestamp': int(time.time())
        }
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((peer_ip, peer_port))
            sock.sendall(json.dumps(message).encode())
            sock.close()
            
            print("[ChatPeer] Sent to {}:{}: {}".format(peer_ip, peer_port, message_text))
            return True
        except Exception as e:
            print("[ChatPeer] Failed to send to {}:{}: {}".format(peer_ip, peer_port, e))
            return False
    
    def broadcast_message(self, message_text, channel="general"):
        """Broadcast message to all connected peers.
        
        :param message_text (str): Message text
        :param channel (str): Channel name
        :return: Number of successful sends
        """
        if not self.connected_peers:
            print("[ChatPeer] Error: No connected peers. Use 'connect-all' first.")
            return 0
        
        print("[ChatPeer] Broadcasting to {} peers: {}".format(
            len(self.connected_peers), message_text))
        
        success_count = 0
        for peer_ip, peer_port in self.connected_peers:
            # Temporarily remove connection check for broadcast
            peer_tuple = (peer_ip, peer_port)
            message = {
                'type': 'message',
                'from': self.username or 'anonymous',
                'channel': channel,
                'text': message_text,
                'timestamp': int(time.time())
            }
            
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((peer_ip, peer_port))
                sock.sendall(json.dumps(message).encode())
                sock.close()
                print("[ChatPeer] Sent to {}:{}: {}".format(peer_ip, peer_port, message_text))
                success_count += 1
            except Exception as e:
                print("[ChatPeer] Failed to send to {}:{}: {}".format(peer_ip, peer_port, e))
        
        return success_count
    
    def send_to_channel(self, channel_name, message_text):
        """Send message to all peers in a specific channel.
        
        :param channel_name (str): Channel name
        :param message_text (str): Message text
        :return: Number of successful sends
        """
        # Get channel members from server
        channel_peers = self.get_channel_members(channel_name)
        
        if not channel_peers:
            print("[ChatPeer] No peers found in channel '{}'".format(channel_name))
            return 0
        
        print("[ChatPeer] Sending to {} peers in channel '{}': {}".format(
            len(channel_peers), channel_name, message_text))
        
        success_count = 0
        for peer_info in channel_peers:
            peer_ip = peer_info['ip']
            peer_port = peer_info['port']
            peer_username = peer_info['username']
            
            # Skip self
            if peer_ip == self.my_ip and peer_port == self.my_port:
                continue
            
            message = {
                'type': 'message',
                'from': self.username or 'anonymous',
                'channel': channel_name,
                'text': message_text,
                'timestamp': int(time.time())
            }
            
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2.0)  # Add timeout
                sock.connect((peer_ip, peer_port))
                sock.sendall(json.dumps(message).encode())
                sock.close()
                print("[ChatPeer] Sent to {} ({}:{})".format(
                    peer_username, peer_ip, peer_port))
                success_count += 1
            except Exception as e:
                print("[ChatPeer] Failed to send to {} ({}:{}): {}".format(
                    peer_username, peer_ip, peer_port, e))
        
        return success_count
    
    def unregister(self):
        """Unregister this peer from the server.
        
        :return: True on success, False on failure
        """
        if not self.my_ip or not self.my_port:
            return False
        
        body = json.dumps({
            'username': self.username,
            'ip': self.my_ip,
            'port': self.my_port
        })
        
        try:
            response = self._send_http_request('POST', '/remove-peer/', body)
            data = json.loads(response) if response else {}
            
            if data.get('status') == 'success':
                print("[ChatPeer] Unregistered from server")
                return True
            else:
                return False
        except Exception as e:
            print("[ChatPeer] Unregister error: {}".format(e))
            return False
