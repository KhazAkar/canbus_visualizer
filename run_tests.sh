#!/bin/bash
# Cross-platform test runner for CANBus Visualizer

# Run pytest with coverage
uv run pytest tests/ --cov=src/canbus_visualizer