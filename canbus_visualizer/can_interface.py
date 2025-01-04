import can
import typing

class CANInterface:
    def __init__(self, channel: str = 'vcan0', interface: str = 'socketcan', bitrate: int = 500000):
        """
        Initialize CAN interface.
        
        :param channel: CAN channel to use (default: 'vcan0')
        :param interface: CAN bus type (default: 'socketcan')
        :param bitrate: CAN bus bitrate in bps (default: 500000)
        """
        self.channel = channel
        self.interface = interface
        self.bitrate = bitrate
        self._bus = None

    def connect(self):
        """
        Establish connection to CAN bus.
        
        Supports cross-platform connection via python-can library.
        """
        try:
            # Include bitrate in bus configuration
            self._bus = can.interface.Bus(
                channel=self.channel, 
                interface=self.interface, 
                bitrate=self.bitrate
            )
        except Exception as e:
            raise ConnectionError(f"Failed to connect to CAN bus: {e}")

    def is_connected(self) -> bool:
        """
        Check if CAN bus is connected.
        
        :return: Connection status
        """
        return self._bus is not None

    def receive_frame(self, timeout: float = 1.0) -> typing.Optional[can.Message]:
        """
        Receive a CAN frame with optional timeout.

        :param timeout: Timeout in seconds
        :return: CAN frame or None
        """
        if not self.is_connected():
            return None  # Return None when not connected instead of raising an exception

        try:
            return self._bus.recv(timeout)
        except Exception:
            return None

    def close(self):
        """
        Close CAN bus connection.
        """
        if self._bus:
            self._bus.shutdown()
            self._bus = None
