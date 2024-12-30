import pytest
from canbus_visualizer.can_ui import CANDataVisualizerApp
from canbus_visualizer.can_interface import CANInterface
from PyQt6.QtCore import Qt

class TestCANUI:
    @pytest.fixture
    def app(self, qtbot):
        """
        Fixture to create a QApplication and CANDataVisualizerApp for testing.
        """
        test_app = CANDataVisualizerApp()
        qtbot.addWidget(test_app)
        return test_app

    def test_ui_initialization(self, app):
        """
        Test that the UI initializes correctly with default settings.
        """
        assert app.windowTitle() == "CAN Data Visualizer"
        assert app.can_interface is not None
        assert isinstance(app.can_interface, CANInterface)

    def test_connection_button_initial_state(self, app):
        """
        Test the initial state of the connection button.
        """
        assert app.connect_button.text() == "Connect"
        assert not app.connect_button.isChecked()

    def test_connection_button_toggle(self, app, qtbot):
        """
        Test that clicking the connection button changes its state and connects/disconnects the CAN interface.
        """
        # Initial state
        assert not app.can_interface.is_connected()

        # Simulate button click to connect
        qtbot.mouseClick(app.connect_button, Qt.MouseButton.LeftButton)  # Use Qt.MouseButton
        assert app.connect_button.text() == "Disconnect"
        assert app.can_interface.is_connected()

        # Simulate button click to disconnect
        qtbot.mouseClick(app.connect_button, Qt.MouseButton.LeftButton)
        assert app.connect_button.text() == "Connect"
        assert not app.can_interface.is_connected()

    def test_received_frame_display(self, app, qtbot, monkeypatch):
        """
        Test that received CAN frames are displayed in the UI.
        """
        # Mock a CAN frame
        mock_frame = type('MockCANFrame', (), {
            'arbitration_id': 0x123,
            'data': bytes([0x01, 0x02, 0x03, 0x04]),
            'dlc': 4
        })()

        # Monkeypatch the receive_frame method to return our mock frame
        def mock_receive_frame(self, timeout=1.0):
            return mock_frame
        monkeypatch.setattr(CANInterface, 'receive_frame', mock_receive_frame)

        # Connect the interface
        qtbot.mouseClick(app.connect_button, Qt.MouseButton.LeftButton)

        # Trigger frame reception
        app.update_can_data()

        # Check that the frame is displayed
        assert "0x123" in app.data_display.toPlainText()
        assert "01 02 03 04" in app.data_display.toPlainText()
