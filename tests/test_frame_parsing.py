import pytest
from canbus_visualizer.can_frame_parser import CANFrameParser

def test_detailed_frame_parsing():
    # Test parsing a standard CAN frame with detailed information
    frame_data = {
        'id': 0x123,
        'data': [0x01, 0x23, 0x45, 0x67, 0x89, 0xAB, 0xCD, 0xEF],
        'dlc': 8,
        'extended': False
    }
    
    parser = CANFrameParser()
    parsed_frame = parser.parse_frame(frame_data)
    
    # Check basic frame information
    assert parsed_frame['id'] == 0x123
    assert parsed_frame['dlc'] == 8
    assert parsed_frame['extended'] is False
    
    # Check detailed parsing
    assert 'binary_representation' in parsed_frame
    assert 'hex_representation' in parsed_frame
    assert 'ascii_representation' in parsed_frame
    
    # Verify specific parsing details
    # Convert input data to binary and compare
    expected_binary = ''.join(format(byte, '08b') for byte in frame_data['data'])
    assert parsed_frame['binary_representation'] == expected_binary
    
    # Verify hex representation
    expected_hex = ''.join(format(byte, '02X') for byte in frame_data['data'])
    assert parsed_frame['hex_representation'] == expected_hex
    
    # Verify ASCII representation
    expected_ascii = ''.join(chr(byte) for byte in frame_data['data'])
    assert parsed_frame['ascii_representation'] == expected_ascii

def test_extended_frame_parsing():
    # Test parsing an extended CAN frame
    frame_data = {
        'id': 0x18FF50E5,
        'data': [0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF],
        'dlc': 6,
        'extended': True
    }
    
    parser = CANFrameParser()
    parsed_frame = parser.parse_frame(frame_data)
    
    # Check extended frame information
    assert parsed_frame['id'] == 0x18FF50E5
    assert parsed_frame['dlc'] == 6
    assert parsed_frame['extended'] is True

def test_empty_frame_parsing():
    # Test parsing an empty frame
    frame_data = {
        'id': 0x100,
        'data': [],
        'dlc': 0,
        'extended': False
    }
    
    parser = CANFrameParser()
    parsed_frame = parser.parse_frame(frame_data)
    
    assert parsed_frame['id'] == 0x100
    assert parsed_frame['dlc'] == 0
    assert parsed_frame['data'] == []
    assert parsed_frame['binary_representation'] == ''
    assert parsed_frame['hex_representation'] == ''
    assert parsed_frame['ascii_representation'] == ''
