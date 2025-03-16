import pytest
from unittest.mock import MagicMock, patch
from can import BusABC, Message
from abc import ABC

from canbus_visualizer.can_interface import CANInterface
from canbus_visualizer.config import (
    ChannelConfig, 
    BitTimingConfig,
    BitRatePreset,
    ChannelMode
)

class MockBusABC(BusABC, ABC):
    """Mock class for BusABC to provide proper type hints for mocked methods."""
    def __init__(self) -> None:
        super().__init__(channel='', interface='')
        self.recv = MagicMock()  # type: ignore
        self.shutdown = MagicMock()  # type: ignore
        self.send = MagicMock()  # type: ignore

    def recv(self, timeout: float | None = None) -> Message | None:
        """Mock implementation of recv."""
        raise NotImplementedError

    def send(self, msg: Message, timeout: float | None = None) -> None:
        """Mock implementation of send."""
        raise NotImplementedError

    def shutdown(self) -> None:
        """Mock implementation of shutdown."""
        raise NotImplementedError

class TestCANInterface:
    def test_init_requires_interface(self) -> None:
        """Test that interface must be explicitly specified."""
        with pytest.raises(ValueError, match="Interface must be explicitly specified"):
            _ = CANInterface(channel_config=ChannelConfig(name='test', interface=''))

    def test_init_with_interface(self) -> None:
        """Test initialization with explicit interface."""
        interface = CANInterface(channel_config=ChannelConfig(name='test', interface='socketcan'))
        assert interface.interface == 'socketcan'

    @patch('can.interface.Bus')
    def test_connect_success(self, mock_bus: MagicMock) -> None:
        """Test successful connection to CAN bus."""
        mock_bus_instance = MagicMock(spec=MockBusABC)
        mock_bus.return_value = mock_bus_instance

        config = ChannelConfig(name='test', interface='socketcan', channel_id='vcan0')
        interface = CANInterface(channel_config=config)
        interface.connect()

        mock_bus.assert_called_once_with(
            channel='vcan0', 
            interface='socketcan',
            bitrate=500000
        )
        assert interface.is_connected()

    @patch('can.interface.Bus')
    def test_connect_failure(self, mock_bus: MagicMock) -> None:
        """Test connection failure."""
        mock_bus.side_effect = Exception("Connection error")

        config = ChannelConfig(name='test', interface='socketcan')
        interface = CANInterface(channel_config=config)
        
        with pytest.raises(ConnectionError, match="Failed to connect to CAN bus"):
            interface.connect()
        
        assert not interface.is_connected()

    def test_is_connected(self) -> None:
        """Test is_connected method."""
        config = ChannelConfig(name='test', interface='socketcan')
        interface = CANInterface(channel_config=config)
        assert not interface.is_connected()

    @patch('can.interface.Bus')
    def test_receive_frame_not_connected(self, mock_bus: MagicMock) -> None:
        """Test receive_frame when not connected."""
        mock_bus_instance = MagicMock(spec=MockBusABC)
        mock_bus.return_value = mock_bus_instance

        config = ChannelConfig(name='test', interface='socketcan')
        interface = CANInterface(channel_config=config)
        assert interface.receive_frame() is None

    @patch('can.interface.Bus')
    def test_receive_frame_success(self, mock_bus: MagicMock) -> None:
        """Test successful frame reception."""
        mock_bus_instance = MagicMock(spec=MockBusABC)
        mock_frame: Message = MagicMock()
        mock_bus_instance.recv = MagicMock(return_value=mock_frame)
        mock_bus.return_value = mock_bus_instance

        config = ChannelConfig(name='test', interface='socketcan')
        interface = CANInterface(channel_config=config)
        interface.connect()
        frame = interface.receive_frame()
        assert frame == mock_frame

    @patch('can.interface.Bus')
    def test_receive_frame_timeout(self, mock_bus: MagicMock) -> None:
        """Test frame reception timeout."""
        mock_bus_instance = MagicMock(spec=MockBusABC)
        mock_bus_instance.recv = MagicMock(return_value=None)
        mock_bus.return_value = mock_bus_instance

        config = ChannelConfig(name='test', interface='socketcan')
        interface = CANInterface(channel_config=config)
        interface.connect()
        frame = interface.receive_frame(timeout=0.1)
        assert frame is None

    @patch('can.interface.Bus')
    def test_close_connection(self, mock_bus: MagicMock) -> None:
        """Test closing the connection."""
        mock_bus_instance = MagicMock(spec=MockBusABC)
        mock_bus_instance.shutdown = MagicMock()
        mock_bus.return_value = mock_bus_instance

        config = ChannelConfig(name='test', interface='socketcan')
        interface = CANInterface(channel_config=config)
        interface.connect()
        assert interface.is_connected()

        interface.close()
        assert not interface.is_connected()
        mock_bus_instance.shutdown.assert_called_once()

    @patch('can.interface.Bus')
    def test_multiple_interfaces(self, mock_bus: MagicMock) -> None:
        """Test creating multiple CAN interfaces."""
        mock_bus_instance1 = MagicMock(spec=MockBusABC)
        mock_bus_instance2 = MagicMock(spec=MockBusABC)
        mock_bus.side_effect = [mock_bus_instance1, mock_bus_instance2]

        config1 = ChannelConfig(name='can1', channel_id='vcan0', interface='socketcan')
        config2 = ChannelConfig(name='can2', channel_id='vcan1', interface='socketcan')

        interface1 = CANInterface(channel_config=config1)
        interface2 = CANInterface(channel_config=config2)

        _ = interface1.connect()
        _ = interface2.connect()

        assert interface1.is_connected()
        assert interface2.is_connected()
        assert mock_bus.call_count == 2

    @patch('can.interface.Bus')
    def test_capture_multiple_frames(self, mock_bus: MagicMock) -> None:
        """Test capturing multiple CAN frames."""
        mock_bus_instance = MagicMock(spec=MockBusABC)
        mock_frames: list[Message] = [MagicMock(), MagicMock(), None]
        mock_bus_instance.recv = MagicMock(side_effect=mock_frames)
        mock_bus.return_value = mock_bus_instance

        config = ChannelConfig(name='test', interface='socketcan')
        interface = CANInterface(channel_config=config)
        interface.connect()

        frames = [interface.receive_frame() for _ in range(3)]
        assert frames[0] is not None
        assert frames[1] is not None
        assert frames[2] is None

    @patch('can.interface.Bus')
    def test_can_fd_support(self, mock_bus: MagicMock) -> None:
        """Test CAN FD specific configuration."""
        mock_bus_instance = MagicMock(spec=MockBusABC)
        mock_bus.return_value = mock_bus_instance

        # Test CAN FD configuration
        config = ChannelConfig(
            name='can_fd', 
            interface='socketcan', 
            channel_id='vcan0',
            is_fd=True, 
            bit_timing=BitTimingConfig(bit_rate=2_000_000)  # 2 Mbps data bitrate
        )
        _ = CANInterface(channel_config=config)
        interface = CANInterface(channel_config=config)
        interface.connect()

        mock_bus.assert_called_once_with(
            channel='vcan0', 
            interface='socketcan', 
            bitrate=2_000_000,
            fd=True
        )

    def test_can_fd_settings_validation(self) -> None:
        """Test validation of CAN FD settings."""
        # Test invalid data bitrate
        with pytest.raises(ValueError, match="Bit rate must be positive"):
            _ = ChannelConfig(
                name='bad_can', 
                interface='socketcan', 
                is_fd=True, 
                bit_timing=BitTimingConfig(bit_rate=-1_000_000)
            )

    @patch('can.interface.Bus')
    def test_can_fd_frame_reception(self, mock_bus: MagicMock) -> None:
        """Test reception of CAN FD frames."""
        # Simulate a CAN FD frame
        mock_frame: Message = MagicMock(
            arbitration_id=0x123,
            data=bytes([0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08]),
            is_fd=True,
            dlc=8  # Data Length Code
        )
        mock_bus_instance = MagicMock(spec=MockBusABC)
        mock_bus_instance.recv = MagicMock(return_value=mock_frame)
        mock_bus.return_value = mock_bus_instance

        config = ChannelConfig(
            name='can_fd', 
            interface='socketcan', 
            is_fd=True, 
            bit_timing=BitTimingConfig(bit_rate=2_000_000)
        )
        interface = CANInterface(channel_config=config)
        interface.connect()
        frame = interface.receive_frame()
        assert frame is not None
        assert frame.is_fd is True

    def test_invalid_channel_configuration(self) -> None:
        """Test handling of invalid channel configurations."""
        # Test with no interface
        with pytest.raises(ValueError, match="Interface must be explicitly specified"):
            _ = ChannelConfig(name='bad_config', interface='')

    def test_channel_mode_configuration(self) -> None:
        """Test channel mode configuration."""
        config_normal = ChannelConfig(
            name='normal_mode', 
            interface='socketcan', 
            mode=ChannelMode.NORMAL
        )
        config_listen = ChannelConfig(
            name='listen_mode', 
            interface='socketcan', 
            mode=ChannelMode.LISTEN_ONLY
        )
        config_loopback = ChannelConfig(
            name='loopback_mode', 
            interface='socketcan', 
            mode=ChannelMode.LOOPBACK
        )

        assert config_normal.mode == ChannelMode.NORMAL
        assert config_listen.mode == ChannelMode.LISTEN_ONLY
        assert config_loopback.mode == ChannelMode.LOOPBACK

    def test_bit_timing_configuration(self) -> None:
        """Test bit timing configuration."""
        config_default = ChannelConfig(
            name='default_timing', 
            interface='socketcan'
        )
        config_custom = ChannelConfig(
            name='custom_timing', 
            interface='socketcan', 
            bit_timing=BitTimingConfig(
                bit_rate=1_000_000, 
                sample_point=0.8, 
                sjw=2, 
                prop_seg=1, 
                phase_seg1=2, 
                phase_seg2=3
            )
        )

        assert config_default.bit_timing.bit_rate == BitRatePreset.STANDARD_500K
        assert config_custom.bit_timing.bit_rate == 1_000_000
        assert abs(config_custom.bit_timing.sample_point - 0.8) < 1e-6

    def test_extended_frame_filtering(self) -> None:
        """Test extended frame filtering configuration."""
        config_standard = ChannelConfig(
            name='standard_filter', 
            interface='socketcan', 
            filter_extended=False
        )
        config_extended = ChannelConfig(
            name='extended_filter', 
            interface='socketcan', 
            filter_extended=True,
            filter_ids=[0x123, 0x456]
        )

        assert config_standard.filter_extended is False
        assert config_extended.filter_extended is True
        assert config_extended.filter_ids == [0x123, 0x456]
