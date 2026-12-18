'''
This example shows how to set the strobe settings for the stream of RAW10 frames.
The strobe is triggered on GPIO1.
The frames are displayed in a window.
Press ESC to exit the stream.
'''

from lonecore import *

bits_per_pixel = BITS_10

# Init the board
sensor_dll = SensorDll(LIB_PATH, decode_frame)
sensor_dll.init_board()

# GPIO controls for strobe
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_1_CONFIG, LONECORE_REG_LUT_STROBE_MODE)   # (val=2) / UI.STREAM_STATICS.GPIO_1_CONFIG
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_GPIO_CONFIG, 0x2)        # (val=1) / UI.STREAM_CTX0.GPIO_CONFIG.GPIO_ENABLE_0

# Set integration time and gain
sensor_dll.Write16(LONECORE_REG_STREAM_CTX0_MANUAL_COARSE_EXPOSURE, 122)   # STREAM_CTX0.MANUAL_COARSE_EXPOSURE
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_MANUAL_ANALOG_GAIN, 0x10)        # STREAM_CTX0.MANUAL_ANALOG_GAIN

# Start the stream
sensor_dll.start_stream()

# Init window for stream
smart_imshow = SmartImshow(os.path.basename(__file__))

# Loop on frames
while 1:
    # Get frames
    metadata, image = sensor_dll.get_image()

    # Show frames
    k = smart_imshow.set_image(image, bits_per_pixel)
    # Press ESC to Exit
    if k == 27:
        break

sensor_dll.stop_stream()
sensor_dll.deinit_board()
