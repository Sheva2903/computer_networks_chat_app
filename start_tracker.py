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
start_tracker
~~~~~~~~~~~~~~~~~

This module provides a simple entry point for deploying the P2P tracker server
using the socket framework. It parses command-line arguments to configure the
server's IP address and port, and then launches the tracker server.
"""

import sys
import argparse

# Check Python version
if sys.version_info < (3, 6):
    print("Error: This application requires Python 3.6 or higher")
    print("You are running Python {}.{}".format(sys.version_info.major, sys.version_info.minor))
    sys.exit(1)

from daemon.tracker import create_tracker

# Default port number for tracker server
DEFAULT_PORT = 8000

if __name__ == "__main__":
    """
    Entry point for launching the tracker server.
    
    This block parses command-line arguments to determine the server's IP address
    and port. It then calls `create_tracker(ip, port)` to start the centralized
    tracker server for P2P peer registration and discovery.
    
    :arg --host (str): IP address to bind the server (default: 0.0.0.0)
    :arg --port (int): Port number to bind the server (default: 8000)
    """
    
    parser = argparse.ArgumentParser(
        prog='P2P Tracker',
        description='Start the centralized P2P tracker server',
        epilog='Tracker server for WeApRous P2P network'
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
    
    print("=" * 60)
    print("WeApRous P2P Tracker Server")
    print("=" * 60)
    print("Host: {}".format(args.host))
    print("Port: {}".format(args.port))
    print("=" * 60)
    print()
    
    # Start the tracker server
    create_tracker(args.host, args.port)
