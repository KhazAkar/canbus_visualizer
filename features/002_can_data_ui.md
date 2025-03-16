# CAN Data Visualizer UI Feature


## Objective

Create a PyQt6-based UI for visualizing CAN bus data, integrating with the existing `CANInterface` class.


## Current Implementation

- [x] Basic UI with connection toggle button
- [x] Displays received CAN frames
- [x] Periodic data update mechanism
- [x] Cross-platform support (Linux and Windows)
- [x] Basic frame parsing and display
- [x] Initial filtering of CAN frames
- [x] Real-time graphing of signals


## Test Cases

- [x] UI Initialization
- [x] Connection Button State
- [x] Connection/Disconnection Functionality
- [x] CAN Frame Display
- [x] Frame Filtering
- [x] Data Export Functionality
- [x] Real-time Signal Graphing


## Next Tasks

1. ~~Enhance frame parsing with more detailed views~~ (COMPLETED)
2. Improve filtering capabilities
3. Add advanced data visualization
4. ~~Implement real-time graphing~~ (COMPLETED)
5. ~~Create more comprehensive configuration options~~ (COMPLETED)
   - [x] Channel configuration with detailed settings
   - [x] Bit timing configuration
   - [x] Flexible interface for adding and managing channels
   - [x] Support for different CAN interface modes
   - [x] Predefined bit rate presets


## Configuration Features

- Supports multiple CAN channels with individual configurations
- Configurable bit timing parameters
  - Bit rate (with predefined presets)
  - Sample point
  - Synchronization Jump Width (SJW)
  - Propagation and Phase Segments
- Channel modes: Normal, Listen-Only, Loopback
- Optional frame filtering by ID and frame type


## Detailed Frame Parsing Implementation

- [x] Create `CANFrameParser` class
- [x] Implement detailed frame parsing methods
  - [x] Binary representation conversion
  - [x] Hex representation conversion
  - [x] ASCII representation conversion
- [x] Add comprehensive test cases for different frame types
  - [x] Standard frame parsing
  - [x] Extended frame parsing
  - [x] Empty frame handling


## Known Limitations

- Basic visualization capabilities
- Limited advanced data analysis features
- Currently using simulated data for graphing


## Potential Improvements

- Support for multiple CAN interfaces simultaneously
- Configurable graph signals
- Enhanced filtering and search capabilities
- Machine learning-based anomaly detection
- Real-time signal parsing from actual CAN frames
