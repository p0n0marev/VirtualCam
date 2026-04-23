import cv2
import numpy as np
import subprocess
import sys
import urllib.request
import os

import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core import base_options as bo

REAL_CAM         = 0
VIRT_CAM         = '/dev/video10'
WIDTH, HEIGHT, FPS = 640, 480, 30

# Скачать модель если нет
MODEL_PATH = '/tmp/selfie_segmenter.tflite'
MODEL_URL  = 'https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite'

def main() -> None:
    if not os.path.exists(MODEL_PATH):
        print("Скачиваю модель...")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        print("Готово.")

    bg_raw = cv2.imread('background.jpg')
    if bg_raw is None:
        sys.exit("Файл background.jpg не найден или поврежден")
    bg = cv2.resize(bg_raw, (WIDTH, HEIGHT))

    cap = cv2.VideoCapture(REAL_CAM)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, FPS)

    if not cap.isOpened():
        sys.exit("Не удалось открыть камеру")

    ffmpeg = subprocess.Popen([
        'ffmpeg', '-loglevel', 'error',
        '-f', 'rawvideo', '-pix_fmt', 'bgr24',
        '-s', f'{WIDTH}x{HEIGHT}', '-r', str(FPS),
        '-i', 'pipe:0',
        '-f', 'v4l2', '-pix_fmt', 'yuv420p',
        VIRT_CAM
    ], stdin=subprocess.PIPE)

    options = vision.ImageSegmenterOptions(
        base_options=bo.BaseOptions(model_asset_path=MODEL_PATH),
        output_category_mask=True
    )
    segmentor = vision.ImageSegmenter.create_from_options(options)

    print("Запущено. Ctrl+C для остановки.")
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.resize(frame, (WIDTH, HEIGHT))
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = segmentor.segment(mp_image)
            mask = (result.category_mask.numpy_view() == 0).astype(np.float32)

            mask = cv2.GaussianBlur(mask, (15, 15), 0)
            mask3 = np.stack([mask] * 3, axis=-1)

            composite = (frame * mask3 + bg * (1 - mask3)).astype(np.uint8)
            ffmpeg.stdin.write(composite.tobytes())

    except KeyboardInterrupt:
        print("\nОстановлено.")
    finally:
        cap.release()
        ffmpeg.stdin.close()
        ffmpeg.wait()
        segmentor.close()


if __name__ == '__main__':
    main()
