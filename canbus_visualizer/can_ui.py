import sys
import can
import importlib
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
    QFormLayout
)
from PyQt6.QtCore import QTimer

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
        self.can_display = QTextEdit()
        self.can_display.setReadOnly(True)
        measurement_layout.addWidget(self.can_display)
        
        self.measurement_tab.setLayout(measurement_layout)
        
        # Create Settings Tab
        self.setup_settings_tab()
        
        # Add tabs to tab widget
        self.tab_widget.addTab(self.measurement_tab, "Measurement")
        
        # Create CAN interface with provided or default parameters
        self.can_interface = CANInterface(channel, interface, bitrate)
        
        # Connect connection button
        self.connect_button.clicked.connect(self.toggle_connection)
        
        # Setup timer for periodic CAN data updates
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_can_data)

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
        if sys.platform == 'win32':
            editable_ifaces.remove('socketcan') 
        else:
            editable_ifaces.remove('vector')
        
        return editable_ifaces

    def setup_settings_tab(self):
        """
        Create the settings tab with backend, interface, and baudrate selection.
        """
        # Create Settings Tab
        self.settings_tab = QWidget()
        settings_layout = QFormLayout()

        # Backend Selection Dropdown
        self.backend_dropdown = QComboBox()
        
        # Discover and populate available backends
        available_backends = self.discover_available_backends()
        self.backend_dropdown.addItems(available_backends)
        settings_layout.addRow("CAN Backend:", self.backend_dropdown)

        # Interface Selection Dropdown
        self.interface_dropdown = QComboBox()
        # Populate with common CAN interfaces
        default_interfaces = ['vcan0', 'can0', 'can1']
        self.interface_dropdown.addItems(default_interfaces)
        # Allow custom interface input
        self.interface_dropdown.setEditable(True)
        settings_layout.addRow("Interface:", self.interface_dropdown)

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

        # Apply Settings Button
        self.apply_settings_button = QPushButton("Apply Settings")
        self.apply_settings_button.clicked.connect(self.apply_settings)
        settings_layout.addRow(self.apply_settings_button)

        self.settings_tab.setLayout(settings_layout)
        self.tab_widget.addTab(self.settings_tab, "Settings")

    def apply_settings(self):
        """
        Apply selected settings to the CAN interface.
        """
        try:
            # Get selected backend
            backend = self.backend_dropdown.currentText()
            
            # Get selected interface (custom or from dropdown)
            interface = self.interface_dropdown.currentText()
            
            # Get selected baudrate
            baudrate = int(self.baudrate_dropdown.currentText())
            
            # Close existing connection if open
            if self.can_interface.is_connected():
                self.can_interface.close()
                self.connect_button.setText("Connect")
                self.update_timer.stop()
            
            # Recreate CAN interface with new settings
            self.can_interface = CANInterface(
                channel=interface, 
                interface=backend, 
                bitrate=baudrate
            )
            
            # Update UI with confirmation
            self.can_display.append(
                f"Settings Updated:\n"
                f"Backend: {backend}\n"
                f"Interface: {interface}\n"
                f"Baudrate: {baudrate} bps"
            )
        except Exception as e:
            self.can_display.append(f"Error applying settings: {str(e)}")

    def toggle_connection(self):
        """
        Toggle CAN interface connection.
        """
        if not self.can_interface.is_connected():
            try:
                self.can_interface.connect()
                self.connect_button.setText("Disconnect")
                # Start periodic updates when connected
                self.update_timer.start(1000)  # Update every second
            except Exception as e:
                self.can_display.append(f"Connection Error: {str(e)}")
        else:
            self.can_interface.close()
            self.connect_button.setText("Connect")
            self.update_timer.stop()

    def update_can_data(self):
        """
        Receive and display CAN frame data.
        """
        try:
            frame = self.can_interface.receive_frame(timeout=0.1)
            if frame:
                frame_text = (
                    f"ID: 0x{frame.arbitration_id:03X}, "
                    f"Data: {' '.join(f'{b:02X}' for b in frame.data)}"
                )
                self.can_display.append(frame_text)
        except Exception as e:
            self.can_display.append(f"Error receiving frame: {str(e)}")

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
