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
daemon.tracker
~~~~~~~~~~~~~~~~~

This module provides a simple centralized tracker server for P2P peer registration
and discovery. It demonstrates the basic client-server paradigm for P2P initialization.

The tracker supports only 2 endpoints:
- POST /register - Peer submits IP and port
- GET /peers - Peer gets list of all registered peers

Requirements:
--------------
- socket: Provides socket networking interface
- threading: Enables concurrent client handling via threads
- json: JSON parsing for request/response bodies

Notes:
------
- Uses thread-per-request model
- Peer registry is in-memory (cleared on restart)
- Thread-safe operations using threading.Lock
- Peers identified by (ip, port) tuple - no separate ID needed

Usage Example:
--------------
>>> create_tracker("0.0.0.0", 8000)
"""

import socket
import threading
import json


class TrackerServer:
    """
    A simple centralized tracker server for P2P peer registration and discovery.
    
    The TrackerServer maintains an in-memory registry of active peers.
    Peers are identified by their (ip, port) combination.
    
    Attributes:
        ip (str): IP address the server is bound to
        port (int): Port number the server listens on
        peers (dict): Registry of active peers {"ip:port": {"ip": "...", "port": 9000}}
        registry_lock (threading.Lock): Lock for thread-safe registry access
    """
    
    def __init__(self, ip, port):
        """
        Initialize a new TrackerServer instance.
        
        :param ip (str): IP address to bind the server
        :param port (int): Port number to listen on
        """
        self.ip = ip
        self.port = port
        self.peers = {}  # {"127.0.0.1:9001": {"ip": "127.0.0.1", "port": 9001}}
        self.registry_lock = threading.Lock()
    
    def handle_client(self, conn, addr):
        """
        Handle an incoming client connection.
        
        :param conn (socket): Client connection socket
        :param addr (tuple): Client address (IP, port)
        """
        try:
            request_data = conn.recv(4096).decode('utf-8')
            if not request_data:
                conn.close()
                return
            
            lines = request_data.split('\r\n')
            if not lines:
                self.send_error_response(conn, 400, "Bad Request")
                return
            
            # Parse request line
            try:
                method, path, version = lines[0].split()
            except ValueError:
                self.send_error_response(conn, 400, "Malformed request")
                return
            
            # Extract body for POST
            body_data = None
            if method == 'POST':
                if '\r\n\r\n' in request_data:
                    body_data = request_data.split('\r\n\r\n', 1)[1]
            
            print("[Tracker] {} {} from {}".format(method, path, addr))
            
            # Route to handler
            if method == 'POST' and path == '/register':
                self.handle_register(conn, body_data)
            elif method == 'GET' and path == '/peers':
                self.handle_list_peers(conn)
            else:
                self.send_error_response(conn, 404, "Not Found")
            
        except Exception as e:
            print("[Tracker] Error: {}".format(e))
            self.send_error_response(conn, 500, "Internal Server Error")
        finally:
            conn.close()
    
    def handle_register(self, conn, body_data):
        """
        Handle peer registration (POST /register).
        
        Request body: {"ip": "192.168.1.100", "port": 9001}
        Response: {"status": "registered", "ip": "192.168.1.100", "port": 9001}
        
        :param conn (socket): Client connection socket
        :param body_data (str): JSON request body
        """
        try:
            data = json.loads(body_data)
            peer_ip = data.get('ip')
            peer_port = data.get('port')
            
            if not peer_ip or not peer_port:
                self.send_error_response(conn, 400, "Missing ip or port")
                return
            
            # Use "ip:port" as the key
            peer_key = "{}:{}".format(peer_ip, peer_port)
            
            # Register peer (thread-safe)
            with self.registry_lock:
                self.peers[peer_key] = {
                    'ip': peer_ip,
                    'port': peer_port
                }
            
            print("[Tracker] Registered peer at {}:{}".format(peer_ip, peer_port))
            
            response_data = {
                'status': 'registered',
                'ip': peer_ip,
                'port': peer_port
            }
            self.send_json_response(conn, 200, response_data)
            
        except (json.JSONDecodeError, ValueError) as e:
            self.send_error_response(conn, 400, "Invalid JSON")
        except Exception as e:
            print("[Tracker] Registration error: {}".format(e))
            self.send_error_response(conn, 500, "Internal Server Error")
    
    def handle_list_peers(self, conn):
        """
        Handle peer listing (GET /peers).
        
        Response: [{"ip": "192.168.1.100", "port": 9001}, ...]
        
        :param conn (socket): Client connection socket
        """
        try:
            with self.registry_lock:
                peer_list = list(self.peers.values())
            
            self.send_json_response(conn, 200, peer_list)
            
        except Exception as e:
            print("[Tracker] List peers error: {}".format(e))
            self.send_error_response(conn, 500, "Internal Server Error")
    
    def send_json_response(self, conn, status_code, data):
        """Send a JSON HTTP response."""
        status_messages = {200: 'OK', 400: 'Bad Request', 404: 'Not Found', 500: 'Internal Server Error'}
        status_message = status_messages.get(status_code, 'Unknown')
        body = json.dumps(data)
        
        response = "HTTP/1.1 {} {}\r\n".format(status_code, status_message)
        response += "Content-Type: application/json\r\n"
        response += "Content-Length: {}\r\n".format(len(body))
        response += "\r\n"
        response += body
        
        conn.sendall(response.encode('utf-8'))
    
    def send_error_response(self, conn, status_code, message):
        """Send an error HTTP response."""
        error_data = {'error': message}
        self.send_json_response(conn, status_code, error_data)
    
    def start(self):
        """Start the tracker server."""
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            server.bind((self.ip, self.port))
            server.listen(50)
            print("[Tracker] Server started on {}:{}".format(self.ip, self.port))
            
            while True:
                conn, addr = server.accept()
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(conn, addr),
                    daemon=True
                )
                client_thread.start()
                
        except socket.error as e:
            print("[Tracker] Socket error: {}".format(e))
        except KeyboardInterrupt:
            print("\n[Tracker] Server shutting down...")
        finally:
            server.close()


def create_tracker(ip, port):
    """Create and start a tracker server."""
    tracker = TrackerServer(ip, port)
    tracker.start()
