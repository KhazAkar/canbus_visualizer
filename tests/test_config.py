from canbus_visualizer.config import (
    CANVisualizerConfig, 
    ChannelConfig, 
    BitTimingConfig, 
    BitRatePreset, 
    ChannelMode,
    create_default_config
)
import math

def test_default_config_creation():
    """Test creating a default configuration."""
    config = create_default_config()
    
    assert len(config.channels) == 1
    default_channel = config.channels[0]
    
    assert default_channel.name == 'can0'
    assert default_channel.channel_id == 'can0'
    assert default_channel.bit_timing.bit_rate == BitRatePreset.STANDARD_500K

def test_channel_configuration():
    """Test creating a custom channel configuration."""
    config = CANVisualizerConfig()
    
    channel = ChannelConfig(
        name='custom_can',
        interface='virtual',
        channel_id='vcan0',
        mode=ChannelMode.LISTEN_ONLY,
        bit_timing=BitTimingConfig(
            bit_rate=BitRatePreset.STANDARD_250K,
            sample_point=0.8
        ),
        filter_ids=[0x123, 0x456],
        filter_extended=True
    )
    
    config.add_channel(channel)
    
    assert len(config.channels) == 1
    retrieved_channel = config.get_channel_by_name('custom_can')
    
    assert retrieved_channel is not None
    assert retrieved_channel.name == 'custom_can'
    assert retrieved_channel.interface == 'virtual'
    assert retrieved_channel.mode == ChannelMode.LISTEN_ONLY
    assert retrieved_channel.bit_timing.bit_rate == BitRatePreset.STANDARD_250K
    assert math.isclose(retrieved_channel.bit_timing.sample_point, 0.8, rel_tol=1e-9)
    assert retrieved_channel.filter_ids == [0x123, 0x456]
    assert retrieved_channel.filter_extended is True

def test_bit_timing_configuration():
    """Test bit timing configuration options."""
    bit_timing = BitTimingConfig(
        bit_rate=1_000_000,
        sample_point=0.9,
        sjw=2,
        prop_seg=2,
        phase_seg1=3,
        phase_seg2=2
    )
    
    assert bit_timing.bit_rate == 1_000_000
    assert math.isclose(bit_timing.sample_point, 0.9, rel_tol=1e-9)
    assert bit_timing.sjw == 2
    assert bit_timing.prop_seg == 2
    assert bit_timing.phase_seg1 == 3
    assert bit_timing.phase_seg2 == 2
