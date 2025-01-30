class CANFrameParser:
    def parse_frame(self, frame_data):
        """
        Parse a CAN frame with detailed representations
        
        :param frame_data: Dictionary containing CAN frame information
        :return: Dictionary with parsed frame details
        """
        parsed_frame = {
            'id': frame_data['id'],
            'dlc': frame_data['dlc'],
            'extended': frame_data['extended'],
            'data': frame_data['data']
        }
        
        # Binary representation
        parsed_frame['binary_representation'] = self._get_binary_representation(frame_data['data'])
        
        # Hex representation
        parsed_frame['hex_representation'] = self._get_hex_representation(frame_data['data'])
        
        # ASCII representation
        parsed_frame['ascii_representation'] = self._get_ascii_representation(frame_data['data'])
        
        return parsed_frame
    
    def _get_binary_representation(self, data):
        """Convert frame data to binary string"""
        if not data:
            return ''
        return ''.join(format(byte, '08b') for byte in data)
    
    def _get_hex_representation(self, data):
        """Convert frame data to hex string"""
        if not data:
            return ''
        return ''.join(format(byte, '02X') for byte in data)
    
    def _get_ascii_representation(self, data):
        """Convert frame data to ASCII string"""
        if not data:
            return ''
        return ''.join(chr(byte) for byte in data)
