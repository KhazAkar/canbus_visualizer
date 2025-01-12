import pytest
from unittest.mock import MagicMock, patch

from canbus_visualizer.can_interface import CANInterface

class TestCANInterface:
    def test_init_requires_interface(self):
        """Test that interface must be explicitly specified."""
        with pytest.raises(ValueError, match="Interface must be explicitly specified"):
            CANInterface()

    def test_init_with_interface(self):
        """Test initialization with explicit interface."""
        interface = CANInterface(interface='socketcan')
        assert interface.interface == 'socketcan'

    @patch('can.interface.Bus')
    def test_connect_success(self, mock_bus):
        """Test successful connection to CAN bus."""
        mock_bus_instance = MagicMock()
        mock_bus.return_value = mock_bus_instance

        interface = CANInterface(interface='socketcan')
        interface.connect()

        mock_bus.assert_called_once_with(channel='vcan0', interface='socketcan')  
        assert interface.is_connected()

    @patch('can.interface.Bus')
    def test_connect_failure(self, mock_bus):
        """Test connection failure."""
        mock_bus.side_effect = Exception("Connection error")

        interface = CANInterface(interface='socketcan')
        
        with pytest.raises(ConnectionError, match="Failed to connect to CAN bus"):
            interface.connect()
        
        assert not interface.is_connected()

    def test_is_connected(self):
        """Test is_connected method."""
        interface = CANInterface(interface='socketcan')
        assert not interface.is_connected()

    @patch('can.interface.Bus')
    def test_receive_frame_not_connected(self, mock_bus):
        """Test receive_frame when not connected."""
        interface = CANInterface(interface='socketcan')
        assert interface.receive_frame() is None

    @patch('can.interface.Bus')
    def test_receive_frame_success(self, mock_bus):
        """Test successful frame reception."""
        mock_bus_instance = MagicMock()
        mock_frame = MagicMock()
        mock_bus_instance.recv.return_value = mock_frame
        mock_bus.return_value = mock_bus_instance

        interface = CANInterface(interface='socketcan')
        interface.connect()
        frame = interface.receive_frame()
        assert frame == mock_frame

    @patch('can.interface.Bus')
    def test_receive_frame_timeout(self, mock_bus):
        """Test frame reception timeout."""
        mock_bus_instance = MagicMock()
        mock_bus_instance.recv.return_value = None
        mock_bus.return_value = mock_bus_instance

        interface = CANInterface(interface='socketcan')
        interface.connect()
        frame = interface.receive_frame(timeout=0.1)
        assert frame is None

    @patch('can.interface.Bus')
    def test_close_connection(self, mock_bus):
        """Test closing the connection."""
        mock_bus_instance = MagicMock()
        mock_bus.return_value = mock_bus_instance

        interface = CANInterface(interface='socketcan')
        interface.connect()
        assert interface.is_connected()

        interface.close()
        assert not interface.is_connected()
        mock_bus_instance.shutdown.assert_called_once()

    @patch('can.interface.Bus')
    def test_multiple_interfaces(self, mock_bus):
        """Test creating multiple CAN interfaces."""
        mock_bus_instance1 = MagicMock()
        mock_bus_instance2 = MagicMock()
        mock_bus.side_effect = [mock_bus_instance1, mock_bus_instance2]

        interface1 = CANInterface(channel='vcan0', interface='socketcan')
        interface2 = CANInterface(channel='vcan1', interface='socketcan')

        interface1.connect()
        interface2.connect()

        assert interface1.is_connected()
        assert interface2.is_connected()
        assert mock_bus.call_count == 2

    @patch('can.interface.Bus')
    def test_capture_multiple_frames(self, mock_bus):
        """Test capturing multiple CAN frames."""
        mock_bus_instance = MagicMock()
        mock_frames = [MagicMock(), MagicMock(), None]
        mock_bus_instance.recv.side_effect = mock_frames
        mock_bus.return_value = mock_bus_instance

        interface = CANInterface(interface='socketcan')
        interface.connect()

        frames = [interface.receive_frame() for _ in range(3)]
        assert frames[0] is not None
        assert frames[1] is not None
        assert frames[2] is None

    @patch('can.interface.Bus')
    def test_can_fd_support(self, mock_bus):
        """Test CAN FD specific configuration."""
        mock_bus_instance = MagicMock()
        mock_bus.return_value = mock_bus_instance

        # Test CAN FD configuration
        interface = CANInterface(
            interface='socketcan', 
            is_fd=True, 
            data_bitrate=2000000  # 2 Mbps data bitrate
        )
        interface.connect()

        mock_bus.assert_called_once_with(
            channel='vcan0', 
            interface='socketcan', 
            fd=True, 
            data_bitrate=2000000
        )

    def test_can_fd_settings_validation(self):
        """Test validation of CAN FD settings."""
        # Test invalid data bitrate
        with pytest.raises(ValueError, match="Data bitrate must be positive"):
            CANInterface(
                interface='socketcan', 
                is_fd=True, 
                data_bitrate=-1000000
            )

        # Test data bitrate with non-FD interface
        with pytest.raises(ValueError, match="Data bitrate can only be set for CAN FD"):
            CANInterface(
                interface='socketcan', 
                is_fd=False, 
                data_bitrate=2000000
            )

    @patch('can.interface.Bus')
    def test_can_fd_frame_reception(self, mock_bus):
        """Test reception of CAN FD frames."""
        # Simulate a CAN FD frame
        mock_frame = MagicMock(
            arbitration_id=0x123,
            data=bytes([0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08]),
            is_fd=True,
            dlc=8  # Data Length Code
        )
        mock_bus_instance = MagicMock()
        mock_bus_instance.recv.return_value = mock_frame
        mock_bus.return_value = mock_bus_instance

        interface = CANInterface(
            interface='socketcan', 
            is_fd=True, 
            data_bitrate=2000000
        )
        interface.connect()

        frame = interface.receive_frame()
        assert frame is not None
        assert frame.is_fd
        assert frame.data_length == 8
        assert frame.arbitration_id == 0x123
