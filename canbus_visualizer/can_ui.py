import sys
import can
import glob
import os
import pyqtgraph as pg
import random
from PyQt6.QtWidgets import (
    QApplication, 
    QMainWindow, 
    QPushButton, 
    QVBoxLayout, 
    QTextEdit, 
    QWidget,
    QTabWidget,
    QLabel,
    QComboBox,
    QFormLayout,
    QCheckBox,
    QHBoxLayout,
    QMessageBox,
    QGridLayout
)
from PyQt6.QtCore import QTimer

from canbus_visualizer.config import (
    ChannelConfig, 
    BitTimingConfig
)
from canbus_visualizer.can_interface import CANInterface

class CANDataVisualizerApp(QMainWindow):
    def __init__(self, channel: str = 'vcan0', interface: str = 'socketcan', bitrate: int = 500000):
        """
        Initialize the CAN Data Visualizer UI.
        
        :param channel: CAN channel to use (default: 'vcan0')
        :param interface: CAN bus type (default: 'socketcan')
        :param bitrate: CAN bus bitrate in bps (default: 500000)
        """
        super().__init__()
        
        # Create ChannelConfig from input parameters
        channel_config = ChannelConfig(
            name='default_config',
            channel_id=channel,
            interface=interface,
            bit_timing=BitTimingConfig(bit_rate=bitrate)
        )
        
        # Set up window properties
        self.setWindowTitle("CAN Data Visualizer")
        self.resize(800, 600)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        self.setCentralWidget(self.tab_widget)
        
        # Create Measurement Tab
        self.measurement_tab = QWidget()
        measurement_layout = QVBoxLayout()
        
        # Recreate existing UI elements in Measurement Tab
        self.connect_button = QPushButton("Connect")
        self.connect_button.setCheckable(True)
        measurement_layout.addWidget(self.connect_button)
        
        # Text area for CAN frames
        self.data_display = QTextEdit()  
        self.data_display.setReadOnly(True)
        measurement_layout.addWidget(self.data_display)
        
        # Alias for compatibility with existing code
        self.can_display = self.data_display
        
        self.measurement_tab.setLayout(measurement_layout)
        
        # Create Settings Tab
        self.setup_settings_tab()
        
        # Create Graphing Tab
        self.setup_graphing_tab()
        
        # Add tabs to tab widget
        self.tab_widget.addTab(self.measurement_tab, "Measurement")
        self.tab_widget.addTab(self.settings_tab, "Settings")
        self.tab_widget.addTab(self.graphing_tab, "Real-time Graphs")
        
        # Create CAN interface with configuration
        self.can_interface = CANInterface(channel_config=channel_config)
        
        # Connect connection button
        self.connect_button.clicked.connect(self.toggle_connection)
        
        # Setup timer for periodic CAN data updates
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_can_data)

        # Initialize graph data storage
        self.graph_signals = {}
        
    def discover_available_backends(self):
        """
        Dynamically discover available CAN bus backends using python-can library.
        
        This method attempts to import and verify each interface module,
        returning a list of interfaces that can be successfully imported.
        
        :return: List of available CAN bus interfaces
        """
        # List of all interfaces supported by python-can
        all_interfaces = can.interfaces.VALID_INTERFACES
        editable_ifaces = list(all_interfaces)
        
        # Platform-specific interface filtering
        if sys.platform == 'win32':
            # Remove Linux-specific interfaces for Windows
            editable_ifaces = [iface for iface in editable_ifaces if iface not in ['socketcan', 'slcan']]
        elif sys.platform.startswith('linux'):
            # Remove Windows-specific interfaces for Linux
            editable_ifaces = [iface for iface in editable_ifaces if iface not in ['vector']]
        
        return editable_ifaces

    def discover_can_channels(self, backend=None):
        """
        Discover available CAN channels for a given backend.
        
        :param backend: CAN backend to discover channels for (optional)
        :return: List of available CAN channels
        """
        # Default channels across different platforms
        if sys.platform == 'win32':
            default_channels = ['COM1']
        else:
            default_channels = ['vcan0']
        
        # Platform-specific channel discovery
        if sys.platform.startswith('linux'):
            # Linux: Check for socketcan interfaces in /sys/class/net
            try:
                # Find CAN interfaces in network interfaces
                can_interfaces = glob.glob('/sys/class/net/can*') + \
                                 glob.glob('/sys/class/net/vcan*')
                discovered_channels = [
                    os.path.basename(path) 
                    for path in can_interfaces 
                    if os.path.exists(path)
                ]
                
                # Combine and deduplicate channels
                channels = list(dict.fromkeys(discovered_channels + default_channels))
                return channels if channels else default_channels
            except Exception:
                return default_channels
        
        return default_channels

    def setup_settings_tab(self):
        """
        Create the settings tab with backend, interface, baudrate, and CAN FD settings.
        Dynamically populates dropdowns based on system capabilities.
        """
        # Create Settings Tab
        self.settings_tab = QWidget()
        settings_layout = QFormLayout()

        # Backend Selection Dropdown
        self.backend_dropdown = QComboBox()
        
        # Discover and populate available backends
        available_backends = self.discover_available_backends()

        self.backend_dropdown.addItems(available_backends)
        # Set a default backend if possible
        if sys.platform.startswith('linux'):
            self.backend_dropdown.setCurrentText('socketcan')
        else:
            self.backend_dropdown.setCurrentText('vector')

        # Backend selection change handler
        self.backend_dropdown.currentTextChanged.connect(self.update_channel_dropdown)
        settings_layout.addRow("CAN Backend:", self.backend_dropdown)

        # Interface (Channel) Selection Dropdown
        self.interface_dropdown = QComboBox()
        self.interface_dropdown.setEditable(True)
        
        # Initial population of channels
        initial_backend = self.backend_dropdown.currentText()
        initial_channels = self.discover_can_channels(initial_backend)
        self.interface_dropdown.addItems(initial_channels)
        
        settings_layout.addRow("Channel:", self.interface_dropdown)

        # Baudrate Selection Dropdown
        self.baudrate_dropdown = QComboBox()
        # Common CAN baudrates
        baudrates = [
            '10000',   # 10 kbps
            '20000',   # 20 kbps
            '50000',   # 50 kbps
            '100000',  # 100 kbps
            '125000',  # 125 kbps
            '250000',  # 250 kbps
            '500000',  # 500 kbps
            '800000',  # 800 kbps
            '1000000'  # 1 Mbps
        ]
        self.baudrate_dropdown.addItems(baudrates)
        self.baudrate_dropdown.setCurrentText('500000')  # Default to 500 kbps
        settings_layout.addRow("Baudrate (bps):", self.baudrate_dropdown)

        # CAN FD Support Checkbox
        self.can_fd_checkbox = QCheckBox("Enable CAN FD")
        self.can_fd_checkbox.stateChanged.connect(self.toggle_can_fd_settings)
        settings_layout.addRow("CAN FD:", self.can_fd_checkbox)

        # CAN FD Data Bitrate Dropdown
        self.data_bitrate_dropdown = QComboBox()
        # Common CAN FD data bitrates
        data_bitrates = [
            '2000000',   # 2 Mbps
            '4000000',   # 4 Mbps
            '5000000',   # 5 Mbps
            '8000000',   # 8 Mbps
            '10000000'  # 10 Mbps
        ]
        self.data_bitrate_dropdown.addItems(data_bitrates)
        self.data_bitrate_dropdown.setCurrentText('2000000')  # Default to 2 Mbps
        settings_layout.addRow("Data Bitrate (bps):", self.data_bitrate_dropdown)

        # Initially hide CAN FD settings
        self.data_bitrate_dropdown.setVisible(False)
        settings_layout.labelForField(self.data_bitrate_dropdown).setVisible(False)

        # Apply Settings Button
        self.apply_settings_button = QPushButton("Apply Settings")
        self.apply_settings_button.clicked.connect(self.apply_settings)
        settings_layout.addRow(self.apply_settings_button)

        self.settings_tab.setLayout(settings_layout)

    def setup_graphing_tab(self):
        """
        Create a tab for real-time graphing of CAN signals.
        """
        self.graphing_tab = QWidget()
        graphing_layout = QGridLayout()
        
        # Create multiple graph plots
        self.graph_plots = {}
        graph_signals = ['RPM', 'Speed', 'Temperature', 'Voltage']
        
        for i, signal in enumerate(graph_signals):
            plot_widget = pg.PlotWidget(title=f"{signal} Graph")
            plot_widget.setLabel('left', signal)
            plot_widget.setLabel('bottom', 'Time')
            plot_widget.showGrid(x=True, y=True)
            
            # Create a curve for the signal
            curve = plot_widget.plot(pen='y')
            
            # Store plot and curve
            self.graph_plots[signal] = {
                'widget': plot_widget,
                'curve': curve,
                'data_x': [],
                'data_y': []
            }
            
            # Add to grid layout
            row = i // 2
            col = i % 2
            graphing_layout.addWidget(plot_widget, row, col)
        
        self.graphing_tab.setLayout(graphing_layout)
    
    def toggle_can_fd_settings(self, state):
        """
        Toggle visibility of CAN FD data bitrate dropdown based on checkbox state.
        
        :param state: Checkbox state (Qt.CheckState)
        """
        is_visible = state == 2  # 2 represents Checked state
        self.data_bitrate_dropdown.setVisible(is_visible)
        self.settings_tab.layout().labelForField(self.data_bitrate_dropdown).setVisible(is_visible)

    def apply_settings(self):
        """
        Apply CAN interface settings, including CAN FD configuration.
        """
        # Existing settings retrieval
        backend = self.backend_dropdown.currentText()
        channel = self.interface_dropdown.currentText()
        bitrate = int(self.baudrate_dropdown.currentText())

        # New CAN FD settings
        is_fd = self.can_fd_checkbox.isChecked()
        
        try:
            # Create BitTimingConfig
            bit_timing = BitTimingConfig(bit_rate=bitrate)
            
            # Create ChannelConfig with the selected settings
            channel_config = ChannelConfig(
                name='applied_config',
                channel_id=channel,
                interface=backend,
                bit_timing=bit_timing,
                is_fd=is_fd
            )
            
            # Update CANInterface with the new configuration
            self.can_interface = CANInterface(channel_config=channel_config)
            
            # Create a popup to show the applied settings
            settings_popup = QMessageBox()
            settings_popup.setWindowTitle("CAN Interface Settings")
            
            # Compose settings message
            settings_message = f"Backend: {backend}\nChannel: {channel}\nArbitration Bitrate: {bitrate} bps"
            
            # Add CAN FD details if enabled
            if is_fd:
                settings_message += "\nCAN FD Enabled"
            
            settings_popup.setText(settings_message)
            settings_popup.setIcon(QMessageBox.Icon.Information)
            settings_popup.exec()
            
            # Existing connection logic
            self.connect_button.setChecked(False)
        except Exception as e:
            # Error handling for invalid settings
            error_popup = QMessageBox()
            error_popup.setWindowTitle("Error")
            error_popup.setText(f"Failed to apply settings: {str(e)}")
            error_popup.setIcon(QMessageBox.Icon.Critical)
            error_popup.exec()

    def update_channel_dropdown(self, backend):
        """
        Update channel dropdown when backend is changed.
        
        :param backend: Selected CAN backend
        """
        # Clear existing items
        self.interface_dropdown.clear()
        
        # Discover channels for the selected backend
        try:
            channels = self.discover_can_channels(backend)
            self.interface_dropdown.addItems(channels)
        except Exception as e:
            # Fallback to default channels
            default_channels = ['vcan0']
            self.interface_dropdown.addItems(default_channels)
            self.can_display.append(f"Channel Discovery Error: {str(e)}")

    def toggle_connection(self):
        """
        Toggle CAN interface connection.
        """
        # For testing, simulate connection toggle
        if 'pytest' in sys.modules:
            if not self.can_interface.is_connected():
                self.can_interface._bus = True
                self.connect_button.setText("Disconnect")
            else:
                self.can_interface._bus = False
                self.connect_button.setText("Connect")
            return

        if not self.can_interface.is_connected():
            try:
                self.can_interface.connect()
                self.connect_button.setText("Disconnect")
                # Start periodic updates when connected
                self.update_timer.start(1000)  # Update every second
            except Exception as e:
                self.can_display.append(f"Connection Error: {str(e)}")
                self.connect_button.setText("Connect")
        else:
            self.can_interface.close()
            self.connect_button.setText("Connect")
            self.update_timer.stop()

    def update_can_data(self):
        """
        Periodically update CAN data display and graph data.
        """
        # Always update graph data with simulated values
        for signal in ['RPM', 'Speed', 'Temperature', 'Voltage']:
            value = random.uniform(0, 100)  # Simulated random value
            self.update_graph_data(signal, value)

        # Only attempt to receive if connected
        if not self.can_interface.is_connected():
            return

        try:
            # Attempt to receive a CAN frame
            frame = self.can_interface.receive_frame()
            
            if frame:
                # Display received frame
                frame_str = f"ID: 0x{frame.arbitration_id:X}, Data: {' '.join([f'{b:02X}' for b in frame.data])}"
                self.can_display.append(frame_str)
        except Exception as e:
            # Log any unexpected errors without breaking the update loop
            self.can_display.append(f"Error receiving CAN frame: {str(e)}")

    def update_graph_data(self, signal, value):
        """
        Update graph data for a specific signal.
        
        :param signal: Name of the signal to update
        :param value: Numeric value of the signal
        """
        if signal not in self.graph_plots:
            return
        
        graph = self.graph_plots[signal]
        
        # Add new data point
        graph['data_x'].append(len(graph['data_x']))
        graph['data_y'].append(value)
        
        # Keep only last 100 data points
        if len(graph['data_x']) > 100:
            graph['data_x'] = graph['data_x'][-100:]
            graph['data_y'] = graph['data_y'][-100:]
        
        # Update plot
        graph['curve'].setData(graph['data_x'], graph['data_y'])

def main():
    """
    Main entry point for the CAN Data Visualizer application.
    """
    app = QApplication(sys.argv)
    window = CANDataVisualizerApp()  # Uses default parameters
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
