# -*- coding: utf-8 -*-
"""
Увеличивает разрешение фонового изображения для более чёткого отображения на экране.
Требуется: pip install Pillow
Запуск: python scripts/upscale_image.py
"""

import os
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("Установите Pillow: pip install Pillow")
    exit(1)

# Папка проекта (скрипт в scripts/)
PROJECT = Path(__file__).resolve().parent.parent
ASSETS = PROJECT / "assets"
INPUT_NAME = "background.jpg"
OUTPUT_NAME = "background_hq.jpg"
SCALE = 2  # во сколько раз увеличить (2 = в 2 раза больше по ширине и высоте)

def main():
    src = ASSETS / INPUT_NAME
    if not src.exists():
        print(f"Файл не найден: {src}")
        return
    img = Image.open(src)
    # Конвертируем в RGB, если JPEG с режимом RGBA или P
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    w, h = img.size
    new_size = (w * SCALE, h * SCALE)
    # Lanczos даёт лучшее качество при увеличении
    upscaled = img.resize(new_size, Image.Resampling.LANCZOS)
    out = ASSETS / OUTPUT_NAME
    upscaled.save(out, "JPEG", quality=95, optimize=True)
    print(f"Сохранено: {out} ({w}x{h} -> {new_size[0]}x{new_size[1]})")
    print("В index.html замените фон на: url('assets/background_hq.jpg')")

if __name__ == "__main__":
    main()
