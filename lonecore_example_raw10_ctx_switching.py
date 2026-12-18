'''
This example shows how to set the strobe settings for the stream of RAW10 frames.
The strobe is triggered on GPIO1.
The frames are displayed in 2 windows.
Press ESC to exit the stream.
'''

from lonecore import *

bits_per_pixel = BITS_10

# Init the board
sensor_dll = SensorDll(LIB_PATH, decode_frame)
sensor_dll.init_board()

sensor_dll.Write32(LONECORE_REG_STREAM_STATICS_CONTEXT_SWITCH_SEQUENCE_VECTOR, 0x01)
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_CONTEXT_SWITCH_LOOP_ELEMENT, 1)

sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_FORMAT_CTRL_CTX0, 10)
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_FORMAT_CTRL_CTX1, 10)

sensor_dll.Write16(LONECORE_REG_STREAM_CTX0_FRAME_LENGTH, 1300)
sensor_dll.Write16(LONECORE_REG_STREAM_CTX1_FRAME_LENGTH, 2008)

sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_EXP_MODE_CTX0, 0)
sensor_dll.Write16(LONECORE_REG_STREAM_CTX0_AE_TARGET_PERCENTAGE, 20)

sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_EXP_MODE_CTX1, 2)
sensor_dll.Write16(LONECORE_REG_STREAM_CTX1_MANUAL_COARSE_EXPOSURE, 100)

sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_GPIO_CONFIG, 0x0)
sensor_dll.Write8(LONECORE_REG_STREAM_CTX1_GPIO_CONFIG, 0x2)

sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_1_CONFIG, 2)

# Start the stream
sensor_dll.start_stream()

# Init window for stream
smart_imshow_ctx0 = SmartImshow(os.path.basename(__file__))
smart_imshow_ctx1 = SmartImshow(os.path.basename(__file__))

k = 0

# Loop on frames
while 1:
    # Get frames
    metadata, image = sensor_dll.get_image()
    context = metadata['current_context']

    if context == 0:
        k = smart_imshow_ctx0.set_image(image, bits_per_pixel)
    elif context == 1:
        k = smart_imshow_ctx1.set_image(image, bits_per_pixel)

    # Press ESC to Exit
    if k == 27:
        break

sensor_dll.stop_stream()
sensor_dll.deinit_board()
