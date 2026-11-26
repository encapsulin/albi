from datetime import datetime
import os
import time
from datetime import datetime
import cv2
import numpy as np
import pyautogui
from PIL import Image
from lib.my_mouse import my_mouse_move_to
from lib.my_screen import my_screen_save_to

def get_hsv_range_from_image(sample_path, hue_tolerance=20, sat_tolerance=70, val_tolerance=70):
    """
    Загружает sample_sosna.16.png, вычисляет средний цвет и создает широкий диапазон
    с учетом заданного запаса (tolerances).
    """
    sample = cv2.imread(sample_path)
    if sample is None:
        print(f"Ошибка: не удалось загрузить файл образца '{sample_path}'")
        return None, None

    # Конвертируем образец в HSV
    hsv_sample = cv2.cvtColor(sample, cv2.COLOR_BGR2HSV)

    # Находим среднее значение HSV по всему образцу
    mean_hsv = cv2.mean(hsv_sample)[:3]
    h, s, v = mean_hsv

    # Формируем границы с расширенным запасом
    # Hue в OpenCV от 0 до 179
    lower = np.array([
        max(0, int(h - hue_tolerance)),
        max(0, int(s - sat_tolerance)),
        max(0, int(v - val_tolerance))
    ])

    upper = np.array([
        min(179, int(h + hue_tolerance)),
        min(255, int(s + sat_tolerance)),
        min(255, int(v + val_tolerance))
    ])

    return lower, upper


def locate_by_color_from_sample(image_path, sample_path, min_area=30, hue_tol=20, sat_tol=70, val_tol=70):
    # Получаем расширенный диапазон цветов из sample_sosna.16.png
    lower_color, upper_color = get_hsv_range_from_image(sample_path, hue_tol, sat_tol, val_tol)
    if lower_color is None or upper_color is None:
        return None, None, None

    print(f"Диапазон HSV с учетом запаса:")
    print(f"  Lower: {lower_color}")
    print(f"  Upper: {upper_color}")

    # Загружаем основное изображение
    frame = cv2.imread(image_path)
    if frame is None:
        print(f"Ошибка: не удалось загрузить основное изображение '{image_path}'")
        return None, None, None

    # Переводим в HSV и создаем маску
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, lower_color, upper_color)

    # Очищаем маску от шумов
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    # Ищем контуры
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        largest_contour = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest_contour)

        if area >= min_area:
            M = cv2.moments(largest_contour)
            if M["m00"] != 0:
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])
                return (cX, cY), frame, largest_contour

    return None, frame, None




def locate_where_what(image_file_,sample_file_):
    # Запускаем поиск, увеличив запас по оттенку (hue_tol=25) и яркости (val_tol=90)
    pos, frame, contour = locate_by_color_from_sample(
        image_file_,
        sample_file_,
        min_area=20,
        hue_tol=5,  # 25 Увеличить, если цвета сильно отличаются по оттенку
        sat_tol=25,  # Увеличить для большей терпимости к блеклости
        val_tol=75  # 90 Увеличить, если объект может быть светлее/темнее
    )

    if pos:
        x, y = pos
        print(f"Объект найден! Центр: X={x}, Y={y}")

        cv2.circle(frame, (x, y), 8, (0, 255, 0), -1)
        cv2.drawContours(frame, [contour], -1, (0, 0, 255), 2)
        result = image_file_+'.result.png'
        cv2.imwrite(result, frame)
        print(f"Результат сохранен в {result}")
        return x, y
    else:
        print("Объект не найден.")
        return None
