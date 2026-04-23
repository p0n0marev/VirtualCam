# VirtualCam

Небольшой Python-проект для замены фона с веб-камеры в реальном времени и вывода результата в виртуальную камеру Linux (`v4l2`).

## Что делает проект

- читает поток с реальной камеры;
- сегментирует человека через MediaPipe Selfie Segmenter;
- подставляет фон из файла `background.jpg`;
- отправляет итоговый поток в виртуальную камеру (`/dev/video10`) через `ffmpeg`.

## Требования

- Linux
- Python 3.10+
- `ffmpeg`
- `v4l2loopback` (должно быть создано устройство, например `/dev/video10`)

## Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Подготовка виртуальной камеры

Пример загрузки `v4l2loopback`:

```bash
sudo modprobe -r v4l2loopback
sudo modprobe v4l2loopback devices=1 video_nr=10 card_label="VirtualCam" exclusive_caps=1
```

Проверь, что есть устройство:

```bash
ls /dev/video10
```

## Запуск

Положи `background.jpg` в корень проекта и запусти:

```bash
python main.py
```

При первом запуске модель сегментации будет автоматически скачана в `/tmp/selfie_segmenter.tflite`.

## Настройка

Параметры в `virtual_cam.py`:

- `REAL_CAM` — индекс реальной камеры (по умолчанию `0`);
- `VIRT_CAM` — путь к виртуальной камере (по умолчанию `/dev/video10`);
- `WIDTH`, `HEIGHT`, `FPS` — параметры видеопотока.
