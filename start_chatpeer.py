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
start_chatpeer
~~~~~~~~~~~~~~~~~

This module provides a simple CLI interface for the chat peer client.
Users can interact with the chat server and send P2P messages to other peers.

Features:
- Login and authentication
- Peer registration
- Channel management
- Direct P2P messaging
- Broadcast messaging
"""

import sys
import argparse
import time

# Check Python version
if sys.version_info < (3, 6):
    print("Error: This application requires Python 3.6 or higher")
    print("You are running Python {}.{}".format(sys.version_info.major, sys.version_info.minor))
    sys.exit(1)

from daemon.chatpeer import ChatPeer

def message_handler(addr, message):
    """Callback for incoming P2P messages."""
    print("\n[INCOMING] From {}:{} - {}: {}".format(
        addr[0], addr[1],
        message.get('from', 'unknown'),
        message.get('text', '')
    ))
    print("> ", end='', flush=True)

def print_help():
    """Print available commands."""
    print("\nAvailable commands:")
    print("  help             - Show this help")
    print("  peers            - List online peers")
    print("  channels         - List your channels")
    print("  discover-channels - List all available channels")
    print("  join <channel>   - Join a channel")
    print("  channel-peers <channel> - List peers in a channel")
    print("  connect-all      - Auto-connect to all online peers")
    print("  connect <ip> <port> - Connect to a peer")
    print("  send <ip> <port> <message> - Send to specific peer")
    print("  send-channel <channel> <message> - Send to channel")
    print("  broadcast <message> - Send to all connected peers")
    print("  quit             - Exit")
    print()

if __name__ == "__main__":
    """
    Entry point for the chat peer client.
    
    Provides an interactive CLI for chatting with other peers.
    """
    
    parser = argparse.ArgumentParser(
        prog='Chat Peer',
        description='Chat peer client with P2P messaging',
        epilog='Chat peer for WeApRous P2P network'
    )
    
    parser.add_argument(
        '--server',
        type=str,
        default='http://localhost:9000',
        help='Chat server URL (default: http://localhost:9000)'
    )
    
    parser.add_argument(
        '--username',
        type=str,
        default='admin',
        help='Username for login (default: admin)'
    )
    
    parser.add_argument(
        '--password',
        type=str,
        default='password',
        help='Password for login (default: password)'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=9001,
        help='Port for P2P listener (default: 9001)'
    )
    
    parser.add_argument(
        '--ip',
        type=str,
        default='127.0.0.1',
        help='IP address for P2P (default: 127.0.0.1)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("WeApRous Chat Peer Client")
    print("=" * 60)
    print("Server: {}".format(args.server))
    print("Username: {}".format(args.username))
    print("P2P Address: {}:{}".format(args.ip, args.port))
    print("=" * 60)
    print()
    
    # Initialize peer
    peer = ChatPeer(args.server)
    
    # Login
    print("Logging in...")
    if not peer.login(args.username, args.password):
        print("Login failed. Exiting.")
        sys.exit(1)
    
    # Register peer
    print("Registering peer...")
    if not peer.register_peer(args.ip, args.port):
        print("Peer registration failed. Exiting.")
        sys.exit(1)
    
    # Start P2P listener
    print("Starting P2P listener...")
    peer.start_listener(args.port, callback=message_handler)
    
    print("\nReady! Type 'help' for commands.\n")
    
    # Interactive CLI
    try:
        while True:
            try:
                command = input("> ").strip()
                
                if not command:
                    continue
                
                parts = command.split(None, 3)
                cmd = parts[0].lower()
                
                if cmd == 'help':
                    print_help()
                
                elif cmd == 'peers':
                    peers = peer.get_peers()
                    print("\nOnline peers:")
                    for p in peers:
                        print("  - {}: {}:{}".format(
                            p['username'], p['ip'], p['port']))
                    print()
                
                elif cmd == 'channels':
                    channels = peer.list_channels()
                    print("\nYour channels:")
                    for ch in channels:
                        print("  - {}".format(ch))
                    print()
                
                elif cmd == 'discover-channels':
                    channels = peer.get_all_channels()
                    print("\nAvailable channels:")
                    for ch in channels:
                        print("  - {} ({} members)".format(ch['name'], ch['members']))
                    print()
                
                elif cmd == 'join' and len(parts) >= 2:
                    channel = parts[1]
                    if peer.join_channel(channel):
                        print("Joined channel: {}".format(channel))
                    else:
                        print("Failed to join channel")
                
                elif cmd == 'channel-peers' and len(parts) >= 2:
                    channel = parts[1]
                    channel_peers = peer.get_channel_members(channel)
                    print("\nPeers in channel '{}':".format(channel))
                    for p in channel_peers:
                        print("  - {}: {}:{}".format(
                            p['username'], p['ip'], p['port']))
                    print()
                
                elif cmd == 'send-channel' and len(parts) >= 3:
                    channel = parts[1]
                    message = ' '.join(parts[2:])
                    count = peer.send_to_channel(channel, message)
                    print("Sent to {} peers in channel '{}'".format(count, channel))
                
                elif cmd == 'connect-all':
                    count = peer.connect_to_all_peers()
                    print("Connected to {} peers".format(count))
                
                elif cmd == 'connect' and len(parts) >= 3:
                    target_ip = parts[1]
                    target_port = int(parts[2])
                    if peer.connect_peer(target_ip, target_port):
                        print("Connected to {}:{}".format(target_ip, target_port))
                    else:
                        print("Already connected")
                
                elif cmd == 'send' and len(parts) >= 4:
                    target_ip = parts[1]
                    target_port = int(parts[2])
                    message = parts[3]
                    peer.send_message(target_ip, target_port, message)
                
                elif cmd == 'broadcast' and len(parts) >= 2:
                    message = ' '.join(parts[1:])
                    count = peer.broadcast_message(message)
                    print("Broadcast to {} peers".format(count))
                
                elif cmd in ['quit', 'exit']:
                    print("Exiting...")
                    break
                
                else:
                    print("Unknown command. Type 'help' for available commands.")
            
            except KeyboardInterrupt:
                print("\nUse 'quit' to exit.")
            except Exception as e:
                print("Error: {}".format(e))
    
    finally:
        print("\nCleaning up...")
        peer.unregister()
        peer.stop_listener()
        print("Goodbye!")
