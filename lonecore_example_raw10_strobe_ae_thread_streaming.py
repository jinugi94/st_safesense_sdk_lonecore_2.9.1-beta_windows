from lonecore import *

bits_per_pixel = BITS_10

# Init the board
sensor_dll = SensorDllThreaded(LIB_PATH, frame_decoder=LonecoreFrameDecoder)
sensor_dll.init_board()

# GPIO controls for strobe
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_1_CONFIG, LONECORE_REG_LUT_STROBE_MODE)   # (val=2) / UI.STREAM_STATICS.GPIO_1_CONFIG
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_GPIO_CONFIG, 0x2)        # (val=1) / UI.STREAM_CTX0.GPIO_CONFIG.GPIO_ENABLE_0

# Auto exposure settings
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_EXP_MODE_CTX0, LONECORE_REG_LUT_AUTO)   # STREAM_CTX0.AE_MODE
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_AE_TARGET_PERCENTAGE, 20)   # STREAM_CTX0.AE_TARGET_PERCENTAGE


# Start the stream
sensor_dll.start_stream()

### Initialize decoder
sensor_dll.configure_decoder()
sensor_dll.init_threads(wait_delay=0)

# Init window for stream
smart_imshow = SmartImshow(os.path.basename(__file__))

# Loop on frames
while 1:
    # Get frames
    metadata, image = sensor_dll.get_image()
    # Show frames
    k = smart_imshow.set_image(image, metadata["bits_per_pixel"])
    # Press ESC to Exit
    if k == 27:
        break

sensor_dll.stop_stream()
sensor_dll.deinit_board()