'''
This example shows how to capture a defined number of RAW8 frames and save them to disk after the capture is complete.
The strobe is triggered on GPIO1, and the auto exposure is set to target 27% of the pixels at saturation.
Press ESC to exit the stream.
'''

# jushin test

from lonecore import *

import os
from typing import Any, Optional

# Number of frames to capture
number_frames_to_save = 10

# Save images after capture
save_images = True
folder = "C:/Temp/ST_SDK/lonecore_images_raw8"
os.makedirs(folder, exist_ok=True)
base_name = "lonecore_frame"

bits_per_pixel = BITS_8

# Image formats to save after capture. Supported values: "jpg", "png", "raw", "pgm", "ppm", "pbm".
save_image_format = "png"

# Init the board
sensor_dll = SensorDll(LIB_PATH, decode_frame)
sensor_dll.init_board()

# Set output format to RAW8
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_FORMAT_CTRL_CTX0, LONECORE_REG_LUT_RAW8)

# GPIO controls for strobe
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_1_CONFIG, LONECORE_REG_LUT_STROBE_MODE)   # (val=2) / UI.STREAM_STATICS.GPIO_1_CONFIG
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_GPIO_CONFIG, 0x2)        # (val=1) / UI.STREAM_CTX0.GPIO_CONFIG.GPIO_ENABLE_0

# Auto exposure settings
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_EXP_MODE_CTX0, LONECORE_REG_LUT_AUTO)   # STREAM_CTX0.AE_MODE
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_AE_TARGET_PERCENTAGE, 20)   # STREAM_CTX0.AE_TARGET_PERCENTAGE

# Start the stream
sensor_dll.start_stream()

# Preallocate containers to reduce overhead in the grabbing loop.
image_list: list[Optional[np.ndarray]] = [None] * number_frames_to_save
metadata_list: list[Optional[dict[str, Any]]] = [None] * number_frames_to_save


# Loop on frames to save
for i in range(len(image_list)):
    metadata, image = sensor_dll.get_image()
    image_list[i] = image
    metadata_list[i] = metadata

sensor_dll.stop_stream()
sensor_dll.deinit_board()

# Save after capture
if not save_images:
    exit(0)

writer = ImageMetadataWriter(
    make="STMicroelectronics",
    model="LONECORE",
    software="Python SDK",
)

for i, (image, metadata) in enumerate(zip(image_list, metadata_list)):
    if image is None or metadata is None:
        continue

    frame_counter = metadata.get("frame_counter", i)

    image_path = os.path.join(folder, f"{base_name}_{frame_counter}.{save_image_format}")
    writer.save(
        image=image,
        output_path=image_path,
        metadata=metadata,
        bit_depth=bits_per_pixel,
        write_summary_json=False,
    )

    if i % 1 == 0 or i == number_frames_to_save - 1:
        print(f"Saved frame {frame_counter}:  {i + 1}/{number_frames_to_save} frames saved...")
