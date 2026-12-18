import os
import cv2
import numpy as np
from lonecore import *

bits_per_pixel = BITS_10

# jushin test

# Init the board
sensor_dll = SensorDll(LIB_PATH, decode_frame)
sensor_dll.init_board()


# Sensor configuration
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_0_CONFIG, 0x00)
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_1_CONFIG, 0x02)
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_GPIO_2_CONFIG, 0x06)
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_GPIO_CONFIG, 0x0F)

sensor_dll.Write16(LONECORE_REG_CLOCK_SETTINGS_OIF_CSI_BITRATE, 0x0352)
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OUT_ROI_WIDTH_OFFSET_CTX0, 0x0000)
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OUT_ROI_WIDTH_CTX0, 0x0480)
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OUT_ROI_HEIGHT_OFFSET_CTX0, 0x0000)
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OUT_ROI_HEIGHT_CTX0, 0x0398)
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_LINE_LENGTH, 0x0510)
sensor_dll.Write16(LONECORE_REG_STREAM_CTX0_FRAME_LENGTH, 0x07D8)
sensor_dll.Write16(LONECORE_REG_STREAM_STATICS_OIF_CTRL, 0x0082)
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_READOUT_CTRL_CTX0, 0x00)
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_FORMAT_CTRL_CTX0, 0x0A)  # RAW10

# Auto exposure
sensor_dll.Write8(LONECORE_REG_STREAM_STATICS_EXP_MODE_CTX0, LONECORE_REG_LUT_AUTO)
sensor_dll.Write8(LONECORE_REG_STREAM_CTX0_AE_TARGET_PERCENTAGE, 20)

sensor_dll.start_stream()

smart_imshow = SmartImshow(os.path.basename(__file__))

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
eye_cascade_glass = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye_tree_eyeglasses.xml")
eye_cascade_plain = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))


def to_tracking_bgr(frame):
    if frame.dtype == "uint16":
        frame_u8 = cv2.convertScaleAbs(frame, alpha=(255.0 / 1023.0))
    else:
        frame_u8 = frame.astype("uint8")

    if frame_u8.ndim == 2:
        return np.repeat(frame_u8[:, :, None], 3, axis=2)
    return frame_u8


def preprocess_gray(gray):
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    gray = clahe.apply(gray)
    return gray


def detect_eyes_in_face(face_gray):
    h, w = face_gray.shape[:2]
    upper = face_gray[: int(h * 0.6), :]

    eyes = eye_cascade_glass.detectMultiScale(
        upper,
        scaleFactor=1.05,
        minNeighbors=4,
        minSize=(16, 16),
        maxSize=(w // 2, h // 2),
    )

    if len(eyes) == 0:
        eyes = eye_cascade_plain.detectMultiScale(
            upper,
            scaleFactor=1.05,
            minNeighbors=3,
            minSize=(16, 16),
            maxSize=(w // 2, h // 2),
        )

    eyes = sorted(eyes, key=lambda e: e[0])[:2]
    return eyes


def fallback_eye_regions(face_gray):
    h, w = face_gray.shape[:2]
    ey = int(h * 0.18)
    eh = int(h * 0.22)
    ew = int(w * 0.28)
    left_ex = int(w * 0.16)
    right_ex = int(w * 0.56)
    return [(left_ex, ey, ew, eh), (right_ex, ey, ew, eh)]


def estimate_eye_gaze(eye_gray):
    blur = cv2.GaussianBlur(eye_gray, (7, 7), 0)
    _, th = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    th = cv2.medianBlur(th, 5)
    th = cv2.morphologyEx(th, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

    moments = cv2.moments(th)
    if moments["m00"] < 1:
        return "UNKNOWN", None

    cx = int(moments["m10"] / moments["m00"])
    cy = int(moments["m01"] / moments["m00"])

    ratio = cx / max(eye_gray.shape[1], 1)
    if ratio < 0.38:
        label = "LEFT"
    elif ratio > 0.62:
        label = "RIGHT"
    else:
        label = "CENTER"

    return label, (cx, cy)


try:
    while 1:
        metadata, image = sensor_dll.get_image()

        # RAW preview
        k = smart_imshow.set_image(image, bits_per_pixel)

        # Eye tracking preview
        view = to_tracking_bgr(image)
        gray = cv2.cvtColor(view, cv2.COLOR_BGR2GRAY)
        gray = preprocess_gray(gray)

        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(80, 80))
        gaze_votes = []

        for (x, y, w, h) in faces[:1]:
            cv2.rectangle(view, (x, y), (x + w, y + h), (255, 200, 0), 2)
            face_gray = gray[y:y + h, x:x + w]
            face_bgr = view[y:y + h, x:x + w]

            eyes = detect_eyes_in_face(face_gray)
            if len(eyes) == 0:
                for (ex, ey, ew, eh) in fallback_eye_regions(face_gray):
                    cv2.rectangle(face_bgr, (ex, ey), (ex + ew, ey + eh), (0, 255, 255), 1)
            else:
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(face_bgr, (ex, ey), (ex + ew, ey + eh), (0, 255, 0), 1)
                    eye_gray = face_gray[ey:ey + eh, ex:ex + ew]

                    label, center = estimate_eye_gaze(eye_gray)
                    if label != "UNKNOWN":
                        gaze_votes.append(label)

                    if center is not None:
                        cx, cy = center
                        cv2.circle(face_bgr, (ex + cx, ey + cy), 3, (0, 0, 255), -1)

        if gaze_votes:
            left_count = gaze_votes.count("LEFT")
            right_count = gaze_votes.count("RIGHT")
            center_count = gaze_votes.count("CENTER")
            if left_count >= right_count and left_count >= center_count:
                gaze = "LEFT"
            elif right_count >= left_count and right_count >= center_count:
                gaze = "RIGHT"
            else:
                gaze = "CENTER"
        else:
            gaze = "NO_EYE"

        cv2.putText(view, f"Gaze: {gaze}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 2)
        cv2.imshow("STK Eye Tracking", view)

        if cv2.waitKey(1) & 0xFF == 27:
            break
        if k == 27:
            break
finally:
    cv2.destroyAllWindows()
    sensor_dll.stop_stream()
    sensor_dll.deinit_board()
