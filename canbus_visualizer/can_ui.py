import sys
from PyQt6.QtWidgets import (
    QApplication, 
    QMainWindow, 
    QPushButton, 
    QVBoxLayout, 
    QTextEdit, 
    QWidget
)
from PyQt6.QtCore import QTimer

from canbus_visualizer.can_interface import CANInterface

class CANDataVisualizerApp(QMainWindow):
    def __init__(self, channel: str = 'vcan0', interface: str = 'socketcan'):
        """
        Initialize the CAN Data Visualizer UI.
        
        :param channel: CAN channel to use (default: 'vcan0')
        :param interface: CAN bus type (default: 'socketcan')
        """
        super().__init__()
        
        # Set up window properties
        self.setWindowTitle("CAN Data Visualizer")
        self.resize(600, 400)
        
        # Create central widget and layout
        central_widget = QWidget()
        layout = QVBoxLayout()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)
        
        # Create CAN interface
        self.can_interface = CANInterface(channel, interface)
        
        # Create connection button
        self.connect_button = QPushButton("Connect")
        self.connect_button.setCheckable(True)
        self.connect_button.clicked.connect(self.toggle_connection)
        layout.addWidget(self.connect_button)
        
        # Create data display area
        self.data_display = QTextEdit()
        self.data_display.setReadOnly(True)
        layout.addWidget(self.data_display)
        
        # Setup timer for periodic CAN data updates
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_can_data)
        
    def toggle_connection(self):
        """
        Toggle CAN interface connection.
        """
        if not self.can_interface.is_connected():
            try:
                self.can_interface.connect()
                self.connect_button.setText("Disconnect")
                self.connect_button.setChecked(True)
                
                # Start periodic updates when connected
                self.update_timer.start(1000)  # Update every second
            except Exception as e:
                self.data_display.append(f"Connection Error: {str(e)}")
        else:
            self.can_interface.close()
            self.connect_button.setText("Connect")
            self.connect_button.setChecked(False)
            
            # Stop periodic updates when disconnected
            self.update_timer.stop()
    
    def update_can_data(self):
        """
        Receive and display CAN frame data.
        """
        if not self.can_interface.is_connected():
            return
        
        frame = self.can_interface.receive_frame()
        if frame:
            # Format and display the CAN frame
            frame_text = (
                f"ID: 0x{frame.arbitration_id:03X}, "
                f"Data: {' '.join(f'{b:02X}' for b in frame.data)}"
            )
            self.data_display.append(frame_text)

def main():
    """
    Main entry point for the CAN Data Visualizer application.
    """
    app = QApplication(sys.argv)
    window = CANDataVisualizerApp()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
