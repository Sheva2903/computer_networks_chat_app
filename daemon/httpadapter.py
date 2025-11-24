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
daemon.httpadapter
~~~~~~~~~~~~~~~~~

This module provides a http adapter object to manage and persist 
http settings (headers, bodies). The adapter supports both
raw URL paths and RESTful route definitions, and integrates with
Request and Response objects to handle client-server communication.
"""

from .request import Request
from .response import Response
from .dictionary import CaseInsensitiveDict

class HttpAdapter:
    """
    A mutable :class:`HTTP adapter <HTTP adapter>` for managing client connections
    and routing requests.

    The `HttpAdapter` class encapsulates the logic for receiving HTTP requests,
    dispatching them to appropriate route handlers, and constructing responses.
    It supports RESTful routing via hooks and integrates with :class:`Request <Request>` 
    and :class:`Response <Response>` objects for full request lifecycle management.

    Attributes:
        ip (str): IP address of the client.
        port (int): Port number of the client.
        conn (socket): Active socket connection.
        connaddr (tuple): Address of the connected client.
        routes (dict): Mapping of route paths to handler functions.
        request (Request): Request object for parsing incoming data.
        response (Response): Response object for building and sending replies.
    """

    __attrs__ = [
        "ip",
        "port",
        "conn",
        "connaddr",
        "routes",
        "request",
        "response",
    ]

    def __init__(self, ip, port, conn, connaddr, routes):
        """
        Initialize a new HttpAdapter instance.

        :param ip (str): IP address of the client.
        :param port (int): Port number of the client.
        :param conn (socket): Active socket connection.
        :param connaddr (tuple): Address of the connected client.
        :param routes (dict): Mapping of route paths to handler functions.
        """

        #: IP address.
        self.ip = ip
        #: Port.
        self.port = port
        #: Connection
        self.conn = conn
        #: Conndection address
        self.connaddr = connaddr
        #: Routes
        self.routes = routes
        #: Request
        self.request = Request()
        #: Response
        self.response = Response()

    def handle_client(self, conn, addr, routes):
        """
        Handle an incoming client connection.

        This method reads the request from the socket, prepares the request object,
        invokes the appropriate route handler if available, builds the response,
        and sends it back to the client.

        :param conn (socket): The client socket connection.
        :param addr (tuple): The client's address.
        :param routes (dict): The route mapping for dispatching requests.
        """

        # Connection handler.
        self.conn = conn        
        # Connection address.
        self.connaddr = addr
        # Request handler
        req = self.request
        # Response handler
        resp = self.response

        # Handle the request - read headers
        msg = conn.recv(1024).decode()
        
        # Extract body data if POST request with Content-Length
        body_data = None
        if 'content-length' in msg.lower():
            # Find Content-Length header
            for line in msg.split('\r\n'):
                if line.lower().startswith('content-length:'):
                    content_length = int(line.split(':', 1)[1].strip())
                    # Check if body is already in msg (after \r\n\r\n)
                    if '\r\n\r\n' in msg:
                        parts = msg.split('\r\n\r\n', 1)
                        existing_body = parts[1] if len(parts) > 1 else ''
                        remaining = content_length - len(existing_body)
                        if remaining > 0:
                            # Read remaining body bytes
                            body_data = existing_body + conn.recv(remaining).decode()
                        else:
                            body_data = existing_body[:content_length]
                    break
        
        req.prepare(msg, routes, body_data)

        # Handle request hook
        handler_result = None
        print("[HttpAdapter] Looking for route: {} {}".format(req.method, req.path))
        print("[HttpAdapter] Hook found: {}".format(req.hook is not None))
        if req.hook:
            print("[HttpAdapter] hook in route-path METHOD {} PATH {}".format(req.hook._route_path, req.hook._route_methods))
            # Call handler based on HTTP method
            # For GET requests, pass the request object (for cookie access)
            # For POST requests, pass the parsed body (for form data)
            if req.method == 'GET':
                handler_result = req.hook(req)
            else:
                handler_result = req.hook(req.body)
            print("[HttpAdapter] Handler returned: {}".format(handler_result))

        # Configure response based on handler result
        if handler_result:
            # If handler returns a raw HTTP response string, send it directly
            if isinstance(handler_result, str):
                # print("[HttpAdapter] Handler returned raw HTTP response, sending directly")
                response = handler_result.encode('utf-8') if isinstance(handler_result, str) else handler_result
                conn.sendall(response)
                conn.close()
                return
            
            # Otherwise, process as dict (original behavior)
            if isinstance(handler_result, dict):
                # Set status code
                if 'status' in handler_result:
                    resp.status_code = handler_result['status']
                
                # Set cookies
                if 'cookies' in handler_result:
                    for key, value in handler_result['cookies'].items():
                        resp.set_cookie(key, value)
                
                # Set content path if provided (for 200 responses)
                if 'content_path' in handler_result and resp.status_code == 200:
                    req.path = handler_result['content_path']

        # Build response
        response = resp.build_response(req)

        #print(response)
        conn.sendall(response)
        conn.close()

    # These methods are placeholders for advanced proxy/connection features
    
    # @property
    # def extract_cookies(self, req, resp):
    #     """Build cookies from the Request headers."""
    #     cookies = {}
    #     for header in headers:
    #         if header.startswith("Cookie:"):
    #             cookie_str = header.split(":", 1)[1].strip()
    #             for pair in cookie_str.split(";"):
    #                 key, value = pair.strip().split("=")
    #                 cookies[key] = value
    #     return cookies
    
    # def build_response(self, req, resp):
    #     """Builds a Response object (advanced version)"""
    #     response = Response()
    #     response.encoding = get_encoding_from_headers(response.headers)
    #     response.raw = resp
    #     response.reason = response.raw.reason
    #     if isinstance(req.url, bytes):
    #         response.url = req.url.decode("utf-8")
    #     else:
    #         response.url = req.url
    #     response.cookies = extract_cookies(req)
    #     response.request = req
    #     response.connection = self
    #     return response
    
    # def get_connection(self, url, proxies=None):
    #     """Returns a url connection for the given URL."""
    #     # Commented out - complex proxy connection management
    #     pass
    
    def add_headers(self, request):
        """
        Add headers to the request.

        This method is intended to be overridden by subclasses to inject
        custom headers. It does nothing by default.

        
        :param request: :class:`Request <Request>` to add headers to.
        """
        pass

    
    # def build_proxy_headers(self, proxy):
    #     """Returns a dictionary of the headers to add to any request sent
    #     through a proxy."""
    #     headers = {}
    #     username, password = ("user1", "password")  # Dummy auth
    #     if username:
    #         headers["Proxy-Authorization"] = (username, password)
    #     return headers