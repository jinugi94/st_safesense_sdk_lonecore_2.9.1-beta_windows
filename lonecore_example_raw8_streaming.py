'''
This example shows how to set the board for streaming and display the RAW8 frames in a window.
Press ESC to exit the stream.
'''

import time
import cv2
import numpy as np
from lonecore import *

bits_per_pixel = BITS_8

# Init the board
sensor_dll = SensorDll(LIB_PATH, decode_frame)
sensor_dll.init_board()


# configure the image sensor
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

# Set output format to RAW8
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_FORMAT_CTRL_CTX0, LONECORE_REG_LUT_RAW8)


# Auto exposure settings
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_EXP_MODE_CTX0, LONECORE_REG_LUT_AUTO)  # STREAM_CTX0.AE_MODE
sensor_dll.Write16(LONECORE_REG_STREAM_CTX0_AE_TARGET_PERCENTAGE, 20)  # STREAM_CTX0.AE_TARGET_PERCENTAGE


# Start the stream
sensor_dll.start_stream()

# RAW image viewer (no stylizing)
smart_imshow = SmartImshow("LoneCore RAW8 Viewer")

last_time = time.perf_counter()
fps = 0.0


def draw_histogram_overlay(display_image):
    if display_image.ndim == 2:
        gray = display_image
        bg_color = 20
        border_color = 120
        bar_color = 255
        text_color = 255
    else:
        gray = display_image[:, :, 0]
        bg_color = (20, 20, 20)
        border_color = (120, 120, 120)
        bar_color = (0, 255, 255)
        text_color = (0, 255, 255)

    h, w = gray.shape[:2]

    panel_w = 260
    panel_h = 110
    panel_x = 12
    panel_y = h - panel_h - 12

    cv2.rectangle(display_image, (panel_x, panel_y), (panel_x + panel_w, panel_y + panel_h), bg_color, -1)
    cv2.rectangle(display_image, (panel_x, panel_y), (panel_x + panel_w, panel_y + panel_h), border_color, 1)

    hist = cv2.calcHist([gray], [0], None, [64], [0, 256]).flatten()
    hist = hist / (np.max(hist) + 1e-6)

    graph_x = panel_x + 6
    graph_y = panel_y + 20
    graph_w = panel_w - 12
    graph_h = panel_h - 26
    bin_w = max(1, graph_w // 64)

    for i, v in enumerate(hist):
        x0 = graph_x + i * bin_w
        y1 = graph_y + graph_h
        y0 = int(y1 - v * graph_h)
        cv2.line(display_image, (x0, y1), (x0, y0), bar_color, 1, cv2.LINE_AA)

    cv2.putText(display_image, "Histogram", (panel_x + 8, panel_y + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, text_color, 1, cv2.LINE_AA)


try:
    while 1:
        metadata, image = sensor_dll.get_image()

        now = time.perf_counter()
        dt = now - last_time
        last_time = now
        if dt > 0:
            instant_fps = 1.0 / dt
            fps = instant_fps if fps == 0.0 else (fps * 0.90 + instant_fps * 0.10)

        display_image = image.copy()

        if display_image.ndim == 2:
            text_color = 255
        else:
            text_color = (0, 255, 255)

        cv2.putText(
            display_image,
            f"FPS: {fps:5.1f}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            text_color,
            2,
            cv2.LINE_AA
        )

        draw_histogram_overlay(display_image)

        k = smart_imshow.set_image(display_image, bits_per_pixel)
        if k == 27:
            break
finally:
    sensor_dll.stop_stream()
    sensor_dll.deinit_board()
