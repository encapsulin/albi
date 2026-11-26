
import os
import time
from datetime import datetime
import cv2
import numpy as np
import pyautogui
from PIL import Image

# from find.lib.my_img import convert_to_N_color_palette


# from lib.my_img import convert_to_N_color_palette

def my_screen_save_to(dir="log"):
    print(f"my_screen_save_to({dir})")
    """
    Сохраняет скриншот в формате 'log/ymd/screen_hms.png'
    с текущей датой и временем. Возвращает путь к сохраненному файлу.
    """
    now = datetime.now()
    ymd = now.strftime("%Y-%m-%d")  # Год-Месяц-День (например, 2026-11-09)
    hms = now.strftime("%H-%M-%S")  # Часы-Минуты-Секунды (например, 21-31-00)

    # Формируем путь: log/2026-11-09/
    dir_path = os.path.join(dir, ymd)
    os.makedirs(dir_path, exist_ok=True)  # Создаем папки, если их нет

    # Полный путь к файлу
    filename = os.path.join(dir_path, f"screen_{hms}.png")
    print(filename)

    pyautogui.screenshot(filename)

    # convert_to_N_color_palette(filename, 16)
    # convert_to_N_color_palette(filename, 32)
    # convert_to_N_color_palette(filename, 64)

    return filename

def main(logdir):
    my_screen_save_to(logdir)

if __name__ == "__main__":
    cnt=100
    while cnt > 0:
        cnt=cnt-1
        time.sleep(1)
        main("log")