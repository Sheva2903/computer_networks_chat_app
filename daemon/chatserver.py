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
daemon.chatserver
~~~~~~~~~~~~~~~~~

This module previously provided the unified chat server logic.
The business logic has been moved to start_chatserver.py following the
WeApRous pattern used in start_sampleapp.py.

This file is kept for backwards compatibility but the create_chatserver
function is now deprecated. Use start_chatserver.py directly instead.

Usage Example:
--------------
# Old way (deprecated):
>>> from daemon.chatserver import create_chatserver
>>> create_chatserver("0.0.0.0", 9000)

# New way (recommended):
>>> python3 start_chatserver.py --host 0.0.0.0 --port 9000
"""

def create_chatserver(ip, port):
    """
    DEPRECATED: This function is kept for backwards compatibility only.
    
    The business logic has been moved to start_chatserver.py.
    Please use start_chatserver.py directly instead.
    
    :param ip (str): IP address to bind the server
    :param port (int): Port number to listen on
    """
    print("=" * 60)
    print("DEPRECATION WARNING")
    print("=" * 60)
    print("The create_chatserver() function is deprecated.")
    print("Business logic has been moved to start_chatserver.py")
    print("Please run: python3 start_chatserver.py")
    print("=" * 60)
    print()
    
    import sys
    sys.exit(1)

