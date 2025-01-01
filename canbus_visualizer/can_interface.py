import can
import typing

class CANInterface:
    def __init__(self, channel: str = 'vcan0', interface: str = 'socketcan'):
        """
        Initialize CAN interface.
        
        :param channel: CAN channel to use (default: 'vcan0')
        :param interface: CAN bus type (default: 'socketcan')
        """
        self.channel = channel
        self.interface = interface
        self._bus = None

    def connect(self):
        """
        Establish connection to CAN bus.
        
        Supports cross-platform connection via python-can library.
        """
        try:
            self._bus = can.interface.Bus(channel=self.channel, interface=self.interface)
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
