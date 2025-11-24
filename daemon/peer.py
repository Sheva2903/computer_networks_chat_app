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
daemon.peer
~~~~~~~~~~~~~~~~~

This module provides a simple peer client for interacting with the centralized
tracker server. It demonstrates basic P2P initialization concepts.

The peer client supports:
- Registering with the tracker
- Discovering other peers
- Establishing direct P2P connections

Requirements:
--------------
- socket: Provides socket networking interface
- json: JSON parsing for request/response bodies
- urllib.parse: URL parsing utilities

Usage Example:
--------------
>>> client = PeerClient()
>>> client.register("http://localhost:8000", "192.168.1.100", 9001)
>>> peers = client.discover_peers("http://localhost:8000")
>>> sock = client.connect_to_peer(peers[0]['ip'], peers[0]['port'])
"""

import socket
import json
try:
    from urllib.parse import urlparse
except ImportError:
    from urlparse import urlparse


class PeerClient:
    """
    A simple client for interacting with the centralized P2P tracker server.
    
    Provides methods to register, discover peers, and establish P2P connections.
    Peers are identified by (ip, port) - no separate ID needed.
    """
    
    def __init__(self):
        """Initialize a new PeerClient instance."""
        pass
    
    def _send_http_request(self, url, method, body=None):
        """
        Send an HTTP request and return the parsed response.
        
        :param url (str): Full URL (e.g., "http://localhost:8000/register")
        :param method (str): HTTP method (GET, POST)
        :param body (dict): Request body to send as JSON (optional)
        
        :rtype tuple: (status_code, response_data)
        """
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port or 80
        path = parsed.path or '/'
        
        # Build HTTP request
        request = "{} {} HTTP/1.1\r\n".format(method, path)
        request += "Host: {}:{}\r\n".format(host, port)
        
        if body:
            body_json = json.dumps(body)
            request += "Content-Type: application/json\r\n"
            request += "Content-Length: {}\r\n".format(len(body_json))
            request += "\r\n"
            request += body_json
        else:
            request += "\r\n"
        
        # Send request
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.connect((host, port))
            sock.sendall(request.encode('utf-8'))
            
            # Receive response
            response = sock.recv(4096).decode('utf-8')
            
            # Parse response
            lines = response.split('\r\n')
            status_code = int(lines[0].split()[1])
            
            # Extract body
            if '\r\n\r\n' in response:
                body_str = response.split('\r\n\r\n', 1)[1]
                response_data = json.loads(body_str) if body_str else None
            else:
                response_data = None
            
            return status_code, response_data
        finally:
            sock.close()
    
    def register(self, tracker_url, my_ip, my_port):
        """
        Register with the tracker server.
        
        :param tracker_url (str): Base URL of tracker (e.g., "http://localhost:8000")
        :param my_ip (str): This peer's IP address
        :param my_port (int): This peer's listening port
        
        :rtype bool: True if registration successful
        """
        url = tracker_url + '/register'
        body = {'ip': my_ip, 'port': my_port}
        
        status_code, response_data = self._send_http_request(url, 'POST', body)
        
        if status_code == 200:
            print("[PeerClient] Registered at {}:{}".format(my_ip, my_port))
            return True
        else:
            error = response_data.get('error', 'Unknown error') if response_data else 'Registration failed'
            raise Exception("Registration failed: {}".format(error))
    
    def discover_peers(self, tracker_url):
        """
        Discover other peers from the tracker.
        
        :param tracker_url (str): Base URL of tracker (e.g., "http://localhost:8000")
        
        :rtype list: List of peer dictionaries with 'ip', 'port'
        """
        url = tracker_url + '/peers'
        
        status_code, response_data = self._send_http_request(url, 'GET')
        
        if status_code == 200:
            print("[PeerClient] Discovered {} peer(s)".format(len(response_data)))
            return response_data
        else:
            error = response_data.get('error', 'Unknown error') if response_data else 'Discovery failed'
            raise Exception("Peer discovery failed: {}".format(error))
    
    def connect_to_peer(self, peer_ip, peer_port):
        """
        Establish a direct P2P TCP connection to another peer.
        
        :param peer_ip (str): Target peer's IP address
        :param peer_port (int): Target peer's listening port
        
        :rtype socket.socket: Connected socket object
        """
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.connect((peer_ip, peer_port))
            print("[PeerClient] Connected to peer at {}:{}".format(peer_ip, peer_port))
            return sock
        except socket.error as e:
            sock.close()
            raise Exception("Failed to connect to {}:{}: {}".format(peer_ip, peer_port, e))
