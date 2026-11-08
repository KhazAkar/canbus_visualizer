# CAN Bus Visualizer

## Overview
A cross-platform visualization tool for CAN (Controller Area Network) bus data, designed to help developers and automotive engineers analyze and monitor CAN communication.

## Features
- Real-time CAN bus data capture
- Interactive data visualization
- Cross-platform support (Linux, Windows)

## Prerequisites
- Python 3.11+
- uv package manager

## Setup
1. Clone the repository
2. Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
3. Set up project environment:
   ```bash
   cd canbus-visualizer
   uv venv
   uv pip install -e .
   ```

## Running the Application
```bash
uv run canbus-visualizer
```

## Development
### Running Tests
```bash
uv run pytest
```

### Linting
```bash
uv run ruff check
```

## Contributing
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push and create a Pull Request

## License
GPL-3.0-or-later
## Disclaimer
This tool is for development and diagnostic purposes. Always follow safety guidelines when working with vehicle systems.

Unless otherwise noted, the original material in this repository is licensed
under the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version (SPDX: `GPL-3.0-or-later`).
See [LICENSE](LICENSE) for the full license text.

Third-party material retains its own copyright notices and license terms.
