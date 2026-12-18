import os
from lonecore import *

bits_per_pixel = BITS_10

# Init the board
sensor_dll = SensorDll(LIB_PATH, decode_frame)
sensor_dll.init_board()

# --- Direct register settings from script ---
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_0_CONFIG, 0x00)  # UI.STREAM_STATICS.GPIO_0_CONFIG.Mode
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_1_CONFIG, 0x02)  # UI.STREAM_STATICS.GPIO_1_CONFIG.Mode
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_2_CONFIG, 0x06)  # UI.STREAM_STATICS.GPIO_2_CONFIG.Mode
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_GPIO_CONFIG, 0x0F)  # UI.STREAM_CTX0.GPIO_CONFIG.GPIO_ENABLE_0..3

sensor_dll.Write16(LONECORE_REG_CLOCK_SETTINGS_OIF_CSI_BITRATE, 0x0352)  # UI.CLOCK_SETTINGS.OIF_CSI_BITRATE.BIT_RATE (850)
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OUT_ROI_WIDTH_OFFSET_CTX0, 0x0000)  # UI.STREAM_STATICS.OUT_ROI_WIDTH_OFFSET_CTX0
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OUT_ROI_WIDTH_CTX0, 0x0480)  # UI.STREAM_STATICS.OUT_ROI_WIDTH_CTX0 (1152)
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OUT_ROI_HEIGHT_OFFSET_CTX0, 0x0000)  # UI.STREAM_STATICS.OUT_ROI_HEIGHT_OFFSET_CTX0
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OUT_ROI_HEIGHT_CTX0, 0x0398)  # UI.STREAM_STATICS.OUT_ROI_HEIGHT_CTX0 (920)
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_LINE_LENGTH, 0x0510)  # UI.STREAM_STATICS.LINE_LENGTH
sensor_dll.Write16(LONECORE_REG_STREAM_CTX0_FRAME_LENGTH, 0x07D8)  # UI.STREAM_CTX0.FRAME_LENGTH
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OIF_CTRL, 0x0082)  # UI.STREAM_STATICS.OIF_CTRL.DATALANE_NB (2 lanes)
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_READOUT_CTRL_CTX0, 0x00)  # UI.STREAM_STATICS.READOUT_CTRL_CTX0.CFG
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_FORMAT_CTRL_CTX0, 0x0A)  # UI.STREAM_STATICS.FORMAT_CTRL_CTX0 (RAW10)

# Auto exposure settings
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_EXP_MODE_CTX0, LONECORE_REG_LUT_AUTO)  # STREAM_CTX0.AE_MODE
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_AE_TARGET_PERCENTAGE, 20)  # STREAM_CTX0.AE_TARGET_PERCENTAGE
# --------------------------------------------


# Start the stream
sensor_dll.start_stream()

# Init window for stream
smart_imshow = SmartImshow(os.path.basename(__file__))

try:
    while 1:
        metadata, image = sensor_dll.get_image()

        #print(metadata.keys())
        print({k: metadata[k] for k in ['frame_counter','width','height','bits_per_pixel','exposure','analog_gain']})

        k = smart_imshow.set_image(image, bits_per_pixel)
        if k == 27:
            break
finally:
    sensor_dll.stop_stream()
    sensor_dll.deinit_board()
