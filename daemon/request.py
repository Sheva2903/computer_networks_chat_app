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
daemon.request
~~~~~~~~~~~~~~~~~

This module provides a Request object to manage and persist 
request settings (cookies, auth, proxies).
"""
from .dictionary import CaseInsensitiveDict

class Request():
    """The fully mutable "class" `Request <Request>` object,
    containing the exact bytes that will be sent to the server.

    Instances are generated from a "class" `Request <Request>` object, and
    should not be instantiated manually; doing so may produce undesirable
    effects.

    Usage::

      >>> import deamon.request
      >>> req = request.Request()
      ## Incoming message obtain aka. incoming_msg
      >>> r = req.prepare(incoming_msg)
      >>> r
      <Request>
    """
    __attrs__ = [
        "method",
        "url",
        "headers",
        "body",
        "reason",
        "cookies",
        "body",
        "routes",
        "hook",
    ]

    def __init__(self):
        #: HTTP verb to send to the server.
        self.method = None
        #: HTTP URL to send the request to.
        self.url = None
        #: dictionary of HTTP headers.
        self.headers = None
        #: HTTP path
        self.path = None        
        # The cookies set used to create Cookie header
        self.cookies = {}
        #: request body to send to the server.
        self.body = None
        #: Routes
        self.routes = {}
        #: Hook point for routed mapped-path
        self.hook = None

    def extract_request_line(self, request):
        try:
            lines = request.splitlines()
            first_line = lines[0]
            method, path, version = first_line.split()

        except Exception:
            return None, None

        return method, path, version
             
    def prepare_headers(self, request):
        """Prepares the given HTTP headers."""
        lines = request.split('\r\n')
        headers = {}
        for line in lines[1:]:
            if ': ' in line:
                key, val = line.split(': ', 1)
                headers[key.lower()] = val
        return headers

    def parse_form_body(self, body_str):
        """
        Parses URL-encoded form data from POST request body.

        :params body_str (str): URL-encoded body data (e.g., "username=admin&password=secret")

        :rtype dict: Dictionary of parsed key-value pairs
        """
        params = {}
        if not body_str:
            return params
        
        for pair in body_str.split('&'):
            if '=' in pair:
                key, val = pair.split('=', 1)
                params[key] = val
        return params

    def prepare(self, request, routes=None, body_data=None):
        """Prepares the entire request with the given parameters."""

        # Prepare the request line from the request header
        self.method, self.path, self.version = self.extract_request_line(request)
        print("[Request] {} path {} version {}".format(self.method, self.path, self.version))

        #
        # @bksysnet Preapring the webapp hook with WeApRous instance
        # The default behaviour with HTTP server is empty routed
        #
        # TODO manage the webapp hook in this mounting point
        #
        
        if not routes == {}:
            self.routes = routes
            # Strip query parameters for route matching
            path_for_routing = self.path.split('?')[0]
            self.hook = routes.get((self.method, path_for_routing))
            #
            # self.hook manipulation goes here
            # ...
            #

        self.headers = self.prepare_headers(request)
        
        # Parse POST body if present
        if self.method == 'POST' and body_data:
            content_type = self.headers.get('content-type', '')
            if 'application/json' in content_type:
                # Parse as JSON
                try:
                    import json
                    self.body = json.loads(body_data)
                    print("[Request] Parsed JSON body: {}".format(self.body))
                except json.JSONDecodeError:
                    print("[Request] Failed to parse JSON body")
                    self.body = {}
            else:
                # Parse as form data
                self.body = self.parse_form_body(body_data)
        else:
            self.body = {}
        
        # Parse Cookie header
        cookies = self.headers.get('cookie', '')
        if cookies:
            # Parse cookie string: "auth=true; session=xyz"
            for pair in cookies.split(';'):
                pair = pair.strip()
                if '=' in pair:
                    key, value = pair.split('=', 1)
                    self.cookies[key.strip()] = value.strip()
            print("[Request] Parsed cookies: {}".format(self.cookies))

        return

    # These methods are placeholders for future enhancements
    
    # def prepare_body(self, data, files, json=None):
    #     self.prepare_content_length(self.body)
    #     self.body = body
    #     return
    
    # def prepare_content_length(self, body):
    #     self.headers["Content-Length"] = "0"
    #     return
    
    # def prepare_auth(self, auth, url=""):
    #     # For basic auth implementation in future
    #     return
    
    def prepare_cookies(self, cookies):
        self.headers["Cookie"] = cookies
