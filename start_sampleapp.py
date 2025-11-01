#
# Copyright (C) 2025 pdnguyen of HCMC University of Technology VNU-HCM.
# All rights reserved.
# This file is part of the CO3093/CO3094 course,
# and is released under the "MIT License Agreement". Please see the LICENSE
# file that should have been included as part of this package.
#
# WeApRous release
#
# The authors hereby grant to Licensee personal permission to use
# and modify the Licensed Source Code for the sole purpose of studying
# while attending the course
#


"""
start_sampleapp
~~~~~~~~~~~~~~~~~

This module provides a sample RESTful web application using the WeApRous framework.

It defines basic route handlers and launches a TCP-based backend server to serve
HTTP requests. The application includes a login endpoint and a greeting endpoint,
and can be configured via command-line arguments.
"""

import sys
import json
import socket
import argparse

# Check Python version
if sys.version_info < (3, 6):
    print("Error: This application requires Python 3.6 or higher")
    print("You are running Python {}.{}".format(sys.version_info.major, sys.version_info.minor))
    sys.exit(1)

from daemon.weaprous import WeApRous

PORT = 8000  # Default port

app = WeApRous()

@app.route('/login', methods=['POST'])
def login(body):
    """
    Handle user login via POST request.

    This route validates submitted credentials and returns appropriate response
    configuration based on authentication result.

    :param body (dict): Parsed POST body containing username and password.
    :rtype dict: Response configuration with status, cookies, and content_path.
    """
    print("[SampleApp] Login attempt with body: {}".format(body))
    
    # Extract credentials from body
    username = body.get('username', '')
    password = body.get('password', '')
    
    # Validate credentials (hardcoded for Task 1A)
    if username == 'admin' and password == 'password':
        print("[SampleApp] Login successful for user: {}".format(username))
        # Return success configuration
        return {
            'status': 200,
            'cookies': {'auth': 'true'},
            'content_path': '/index.html'
        }
    else:
        print("[SampleApp] Login failed for user: {}".format(username))
        # Return failure configuration
        return {
            'status': 401
        }

@app.route('/', methods=['GET'])
def index(req):
    """
    Serve index page to authenticated users only.

    Checks for presence and value of 'auth' cookie. Returns index.html
    if authentication is valid, otherwise returns 401 Unauthorized.

    :param req: Request object with parsed cookies.
    :rtype: dict: Response configuration with status code and optional content path.
    """
    print("[SampleApp] GET / - Cookies: {}".format(req.cookies))
    
    # Check authentication cookie
    auth_cookie = req.cookies.get('auth', '')
    is_authenticated = (auth_cookie == 'true')
    
    print("[SampleApp] Auth check: {}".format(is_authenticated))
    
    if is_authenticated:
        print("[SampleApp] Access granted - authenticated user")
        return {
            'status': 200,
            'content_path': '/index.html'
        }
    else:
        print("[SampleApp] Access denied - authentication required")
        return {
            'status': 401
        }

@app.route('/hello', methods=['PUT'])
def hello(headers, body):
    """
    Handle greeting via PUT request.

    This route prints a greeting message to the console using the provided headers
    and body.

    :param headers (str): The request headers or user identifier.
    :param body (str): The request body or message payload.
    """
    print("[SampleApp] ['PUT'] Hello in {} to {}".format(headers, body))

if __name__ == "__main__":
    # Parse command-line arguments to configure server IP and port
    parser = argparse.ArgumentParser(prog='Backend', description='', epilog='Beckend daemon')
    parser.add_argument('--server-ip', default='0.0.0.0')
    parser.add_argument('--server-port', type=int, default=PORT)
 
    args = parser.parse_args()
    ip = args.server_ip
    port = args.server_port

    # Prepare and launch the RESTful application
    app.prepare_address(ip, port)
    app.run()