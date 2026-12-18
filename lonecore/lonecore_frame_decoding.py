try:  # Package import
    from ..st_python_wrapper import SensorDll, BITS_10, BITS_8
except ImportError:  # Fallback when run as a loose script
    try:
        from st_python_wrapper import SensorDll, BITS_10, BITS_8  # type: ignore
    except ImportError:
        print("Warning: image decoding will not work because st_python_wrapper is not available. Please install the st_python_wrapper package.")
try:
    from ..lonecore import *
except ImportError:  # Fallback when run as a loose script
    try:
        from lonecore import *  # type: ignore
    except ImportError:
        print("Warning: image decoding will not work because lonecore is not available. Please install the lonecore package.")
from math import gcd

def decode_frame(raw_frame, *args):
    # Decode status line
    meta_struct = ISL_TOP_STRUCTURE
    meta_names = meta_struct.names
    meta_itemsize = meta_struct.itemsize
    meta_vals = np.frombuffer(raw_frame[:0x1d0][:meta_itemsize], dtype=meta_struct)[0]
    metadata = {k: int(v) if isinstance(v, np.integer) else v for k, v in zip(meta_names, meta_vals)}

    x_size = metadata['out_roi_width']
    y_size = metadata['out_roi_height']
    bits_per_pixel = metadata['format_ctrl']
    temperature = metadata['temperature_0_int']
    exposure = metadata['applied_coarse_exposure']
    analog_gain = metadata['applied_analog_gain']
    digital_gain = metadata['applied_digital_gain']

    assert bits_per_pixel in [BITS_8, BITS_10], f"Unsupported bits per pixel: {bits_per_pixel}"

    # Check that the frame width can be sent by 4-bytes packet
    cx3_limits = gcd(bits_per_pixel, 32)
    assert (x_size * bits_per_pixel) % 32 == 0, (f"frame width must be a multiple of {32 // cx3_limits} "
                                                 f"when working with {bits_per_pixel} bits due to cx3 limitations")

    x_size_in_bytes = int(bits_per_pixel * x_size / 8)
    status_line_number = 512 // x_size_in_bytes + 1

    image_buffer = raw_frame[status_line_number*x_size_in_bytes:].reshape((-1, x_size_in_bytes))

    if bits_per_pixel == BITS_10:
        decoded_image = SensorDll.decode_raw_10(image_buffer)
    else:
        decoded_image = image_buffer

    # Generate metadata
    metadata.update({
        'width': x_size,
        'height': y_size,
        'bits_per_pixel': bits_per_pixel,
        'temperature': temperature,
        'exposure': exposure,
        'analog_gain': analog_gain,
        'digital_gain': digital_gain,
    })

    return metadata, decoded_image

class LonecoreFrameDecoder:

    def __init__(self, sensor_dll: SensorDll = None):
        self._sensor_dll = None
        if sensor_dll is not None:
            self.decoder_init(sensor_dll)

    def decoder_init(self, sensor_dll: SensorDll):
        self._sensor_dll = sensor_dll

    def decoder_update(self):
        pass

    def decode_frame(self, raw_frame, *args):
        # Decode status line
        meta_struct = ISL_TOP_STRUCTURE
        meta_names = meta_struct.names
        meta_itemsize = meta_struct.itemsize
        meta_vals = np.frombuffer(raw_frame[:0x1d0][:meta_itemsize], dtype=meta_struct)[0]
        metadata = {k: int(v) if isinstance(v, np.integer) else v for k, v in zip(meta_names, meta_vals)}

        x_size = metadata['out_roi_width']
        y_size = metadata['out_roi_height']
        bits_per_pixel = metadata['format_ctrl']
        temperature = metadata['temperature_0_int']
        exposure = metadata['applied_coarse_exposure']
        analog_gain = metadata['applied_analog_gain']
        digital_gain = metadata['applied_digital_gain']

        assert bits_per_pixel in [BITS_8, BITS_10], f"Unsupported bits per pixel: {bits_per_pixel}"

        # Check that the frame width can be sent by 4-bytes packet
        cx3_limits = gcd(bits_per_pixel, 32)
        assert (x_size * bits_per_pixel) % 32 == 0, (f"frame width must be a multiple of {32 // cx3_limits} "
                                                     f"when working with {bits_per_pixel} bits due to cx3 limitations")

        x_size_in_bytes = int(bits_per_pixel * x_size / 8)
        status_line_number = 512 // x_size_in_bytes + 1

        image_buffer = raw_frame[status_line_number * x_size_in_bytes:].reshape((-1, x_size_in_bytes))

        if bits_per_pixel == BITS_10:
            decoded_image = self._sensor_dll.decode_raw_10(image_buffer)
        else:
            decoded_image = image_buffer

        # Generate metadata
        metadata.update({
            'width': x_size,
            'height': y_size,
            'bits_per_pixel': bits_per_pixel,
            'temperature': temperature,
            'exposure': exposure,
            'analog_gain': analog_gain,
            'digital_gain': digital_gain,
        })

        return metadata, decoded_image