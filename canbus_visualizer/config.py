from dataclasses import dataclass, field
from enum import Enum, auto

class BitRatePreset(Enum):
    """Predefined bit rate presets for CAN bus."""
    STANDARD_500K = 500_000
    STANDARD_250K = 250_000
    STANDARD_125K = 125_000
    HIGH_SPEED_1M = 1_000_000
    LOW_SPEED_50K = 50_000

class ChannelMode(Enum):
    """Operational modes for CAN channels."""
    NORMAL = auto()
    LISTEN_ONLY = auto()
    LOOPBACK = auto()

@dataclass
class BitTimingConfig:
    """Comprehensive bit timing configuration for CAN bus."""
    bit_rate: int | BitRatePreset = BitRatePreset.STANDARD_500K
    sample_point: float = 0.875  # 87.5% sample point
    sjw: int = 1  # Synchronization Jump Width
    prop_seg: int = 1  # Propagation Time Segment
    phase_seg1: int = 2  # Phase Buffer Segment 1
    phase_seg2: int = 2  # Phase Buffer Segment 2

    def __post_init__(self):
        """Validate bit timing configuration."""
        # Ensure bit rate is positive
        if isinstance(self.bit_rate, int) and self.bit_rate <= 0:
            raise ValueError("Bit rate must be positive")

@dataclass
class ChannelConfig:
    """Configuration for a single CAN channel."""
    name: str
    interface: str
    channel_id: str | None = None
    mode: ChannelMode = ChannelMode.NORMAL
    bit_timing: BitTimingConfig = field(default_factory=BitTimingConfig)
    
    # Optional filtering configuration
    filter_ids: list[int] = field(default_factory=list)
    filter_extended: bool = False
    is_fd: bool = False  # CAN FD support flag

    def __post_init__(self):
        """Validate channel configuration."""
        # Ensure interface is specified
        if not self.interface:
            raise ValueError("Interface must be explicitly specified")

        # Validate CAN FD configuration
        if self.is_fd and not isinstance(self.bit_timing.bit_rate, int):
            raise ValueError("CAN FD requires a specific bit rate")

@dataclass
class CANVisualizerConfig:
    """Top-level configuration for CAN bus visualizer."""
    channels: list[ChannelConfig] = field(default_factory=list)
    
    def add_channel(self, channel: ChannelConfig):
        """Add a channel to the configuration."""
        self.channels.append(channel)
    
    def get_channel_by_name(self, name: str) -> ChannelConfig | None:
        """Retrieve a channel configuration by name."""
        return next((ch for ch in self.channels if ch.name == name), None)

def create_default_config() -> CANVisualizerConfig:
    """Create a default CAN visualizer configuration."""
    default_config = CANVisualizerConfig()
    
    # Add a default channel configuration
    default_channel = ChannelConfig(
        name='can0',
        channel_id='can0',
        interface='socketcan',
        bit_timing=BitTimingConfig(bit_rate=BitRatePreset.STANDARD_500K)
    )
    default_config.add_channel(default_channel)
    
    return default_config
