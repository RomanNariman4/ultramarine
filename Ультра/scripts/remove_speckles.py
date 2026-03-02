# -*- coding: utf-8 -*-
"""
Удаляет мелкие элементы (точечки, крапинки) с фонового изображения.
Вариант 1: только Pillow — медианный фильтр (без доп. установок, если уже есть Pillow).
Вариант 2: OpenCV — точный инпейнтинг только мелких точек: pip install opencv-python
Запуск: python scripts/remove_speckles.py
"""

from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ASSETS = PROJECT / "assets"
INPUT_NAME = "background.jpg"
OUTPUT_NAME = "background_clean.jpg"
# Радиус медианного фильтра (3 = убирает точечки, почти не размывая крупные штрихи)
MEDIAN_RADIUS = 3

def main_pillow():
    from PIL import Image, ImageFilter
    src = ASSETS / INPUT_NAME
    if not src.exists():
        print(f"Файл не найден: {src}")
        return
    img = Image.open(src).convert("RGB")
    out_img = img.filter(ImageFilter.MedianFilter(size=MEDIAN_RADIUS * 2 + 1))
    out = ASSETS / OUTPUT_NAME
    out_img.save(out, "JPEG", quality=92)
    print(f"Сохранено (Pillow): {out}")

def main_opencv():
    import numpy as np
    import cv2
    src = ASSETS / INPUT_NAME
    if not src.exists():
        print(f"Файл не найден: {src}")
        return
    img = cv2.imread(str(src))
    if img is None:
        print("Не удалось загрузить изображение")
        return
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    opened = cv2.morphologyEx(gray, cv2.MORPH_OPEN, kernel)
    diff = cv2.absdiff(gray, opened)
    _, mask = cv2.threshold(diff, 18, 255, cv2.THRESH_BINARY)
    kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel_small)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    clean_mask = np.zeros_like(mask)
    for i in range(1, num_labels):
        if stats[i, cv2.CC_STAT_AREA] < 80:
            clean_mask[labels == i] = 255
    result = cv2.inpaint(img, clean_mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
    out = ASSETS / OUTPUT_NAME
    cv2.imwrite(str(out), result)
    print(f"Сохранено (OpenCV): {out}")

if __name__ == "__main__":
    try:
        import cv2
        main_opencv()
    except ImportError:
        try:
            from PIL import Image
            main_pillow()
        except ImportError:
            print("Установите Pillow: pip install Pillow (или opencv-python для лучшего результата)")
            exit(1)
    print("В index.html замените фон на: url('assets/background_clean.jpg')")
