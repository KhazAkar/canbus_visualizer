import can
from can import BusABC
from typing import TypedDict, NotRequired

from .config import (
    ChannelConfig, 
    BitRatePreset, 
    BitTimingConfig,
    create_default_config
)

class CANFilterDict(TypedDict):
    can_id: int
    can_mask: int
    extended: bool

class BusParams(TypedDict):
    channel: str
    interface: str
    bitrate: int
    fd: NotRequired[bool]
    can_filters: NotRequired[list[CANFilterDict]]

class CANInterface:
    def __init__(
        self, 
        channel_config: ChannelConfig | None = None,
        channel: str | None = None,
        interface: str | None = None,
        bitrate: int | None = None
    ) -> None:
        """
        Initialize CAN interface with comprehensive configuration.
        
        :param channel_config: Configuration for the CAN channel
        :param channel: CAN channel to use (legacy support)
        :param interface: CAN bus type (legacy support)
        :param bitrate: CAN bus bitrate in bps (legacy support)
        """
        # Legacy constructor support
        if channel is not None or interface is not None or bitrate is not None:
            if channel_config is not None:
                raise ValueError("Cannot specify both channel_config and individual parameters")
            
            # Create a configuration from legacy parameters
            channel_config = ChannelConfig(
                name='legacy_config',
                channel_id=channel or 'vcan0',
                interface=interface or 'socketcan',
                bit_timing=BitTimingConfig(bit_rate=bitrate or BitRatePreset.STANDARD_500K)
            )
        
        # Create a default configuration if none is provided
        if channel_config is None:
            channel_config = create_default_config().channels[0]
        
        # Validate channel configuration
        if not channel_config.interface:
            raise ValueError("Interface must be explicitly specified. No auto-detection available.")
        
        # Public attributes to match test expectations
        self.channel: str = channel_config.channel_id or 'vcan0'
        self.interface: str = str(channel_config.interface)
        
        # Private implementation details
        self._channel_config: ChannelConfig = channel_config
        self._is_fd: bool = channel_config.is_fd  # Use configuration's is_fd flag
        
        # Bit timing configuration
        bit_timing = channel_config.bit_timing
        self._bitrate: int = (
            bit_timing.bit_rate.value 
            if isinstance(bit_timing.bit_rate, BitRatePreset) 
            else int(bit_timing.bit_rate)
        )
        
        # Additional configuration
        self._data_bitrate: int | None = None
        self._bus: BusABC | None = None
        
        # Optional filtering configuration
        self._filter_ids: list[int] = channel_config.filter_ids
        self._filter_extended: bool = channel_config.filter_extended

    def connect(self) -> None:
        """
        Establish connection to CAN bus with comprehensive configuration support.
        
        Supports cross-platform connection via python-can library.
        Handles case where no interface is available.
        """
        if not self.interface:
            raise ConnectionError("No CAN interface available")

        try:
            # Prepare bus parameters with configuration support
            bus_params: BusParams = {
                'channel': str(self.channel), 
                'interface': str(self.interface),
                'bitrate': int(self._bitrate)
            }
            
            # Add filtering if configured
            if self._filter_ids:
                bus_params['can_filters'] = [
                    {
                        'can_id': int(can_id), 
                        'can_mask': 0x7FF if not self._filter_extended else 0x1FFFFFFF,
                        'extended': bool(self._filter_extended)
                    } for can_id in self._filter_ids
                ]
            
            # Add CAN FD specific parameters if needed
            if self._is_fd:
                bus_params['fd'] = True

            self._bus = can.interface.Bus(**bus_params)
        except Exception as e:
            raise ConnectionError(f"Failed to connect to CAN bus: {e}")

    def is_connected(self) -> bool:
        """
        Check if CAN bus is connected.
        
        :return: Connection status
        """
        return self._bus is not None

    def receive_frame(self, timeout: float = 1.0) -> can.Message | None:
        """
        Receive a single CAN frame, with support for CAN FD.
        
        :param timeout: Timeout for frame reception
        :return: Received CAN frame or None
        """
        if not self.is_connected():
            return None

        assert self._bus is not None  # For type checking
        frame = self._bus.recv(timeout)
        return frame

    def close(self) -> None:
        """
        Close the CAN bus connection.
        """
        if self._bus is not None:
            self._bus.shutdown()
            self._bus = None  # Explicitly set to None to reset connection state
