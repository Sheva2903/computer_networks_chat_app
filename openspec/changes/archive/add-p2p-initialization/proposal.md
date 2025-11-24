# Add P2P Initialization Phase

## Why

The WeApRous project needs to evolve from a pure client-server architecture to support peer-to-peer (P2P) communication. Currently, there is no mechanism for peers to discover each other or establish direct connections. This change introduces a centralized tracker server that manages peer registration and discovery, enabling peers to initiate direct P2P connections while maintaining the educational value of the project.

## What Changes

- Add peer registration functionality where new peers submit their IP address and port to a centralized tracker server
- Implement tracker update mechanism to maintain an active list of registered peers
- Add peer discovery endpoint allowing peers to request the current list of active peers from the tracker
- Enable connection setup where peers use the tracking list to initiate direct P2P connections
- Maintain compatibility with existing HTTP proxy and web framework functionality

## Impact

- **Affected specs**: None (new capability)
- **New specs**: `p2p-tracker` - Peer registration, discovery, and tracking functionality
- **Affected code**: 
  - New module: `daemon/tracker.py` - Centralized tracker server implementation
  - New module: `daemon/peer.py` - P2P peer client functionality
  - New entry point: `start_tracker.py` - Script to launch tracker server
  - Configuration: May need new config file for tracker settings
- **Educational value**: Demonstrates hybrid P2P architecture with centralized discovery
- **Backward compatibility**: Fully compatible - adds new functionality without modifying existing modules
