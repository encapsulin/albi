import cv2
import mss
import os
from datetime import datetime

import sys
from pathlib import Path
# sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# from libs import my_screen_capture
# from travel.maplib import *


def calc_center_x1y1x2y2(box):
    x1, y1, x2, y2 = box
    return (round((x1 + x2) / 2), round((y1 + y2) / 2))

def calc_center_xywh(box):
    return (round(box['x'] + box['w'] / 2), round(box['y'] + box['h'] / 2))

from libs.my_screen_window import main as cut_window
from libs.my_screen_capture import my_screen_capture
from libs.my_img import img_crop,img_save

def grab_screenshot(path_in="",params=None):
    print(f"grab_screenshot()")
    """
    Возвращает изображение BGR (как у cv2.imread).

    path_out: папка для сохранения скриншота.
             Если указана — сохраняет скриншот и возвращает путь к файлу.
    path_in: путь к существующему изображению для чтения.
    """
    img = None
    if path_in:
        img = cv2.imread(path_in)
        if img is None:
            raise FileNotFoundError(f"Не удалось прочитать изображение: {path_in}")

        return img
    else:
        img = my_screen_capture()

    fn = img_save(img,'screen.jpg')

        # return filepath
    if params is None:
        img, xywh = cut_window(img)
        params = {}
        params['xywh'] = xywh
        params['center'] = calc_center_xywh(xywh)
    else:
        img = img_crop(img,params)

    fn = img_save(img,'window.jpg')

    return img, params


# Map: {'box': [781, 261, 1762, 970], 'center': [1271, 615], 'width': 980, 'height': 708}
# Diamond corners [top, right, bottom, left]: [[1271  261]
#  [1762  615]
#  [1271  970]
#  [ 781  615]]
map_corners = [
    [1271, 261],
    [1762, 615],
    [1271, 970],
    [781, 615]]


def test():
    # img = grab_screenshot(path_out="runs")
    img = grab_screenshot(path_out="")
    point1_map = [50,50]
    point2_map = [0,50]

    point1_px = map_to_px(point1_map, map_corners)
    point2_px = map_to_px(point2_map, map_corners)

    if isinstance(img, str):
        img = cv2.imread(img)
    cv2.line(img, point1_px, point2_px, color=(0, 255, 0), thickness=2)

    angle = map_angle_from_to(point1_map,point2_map)
    print(angle)

    point_character_map = [87,87]
    point_ray_map = map_calc_ray_from_grid(point_character_map, angle, map_corners)
    cv2.line(img,
             map_to_px(point_character_map, map_corners),
             map_to_px(point_ray_map, map_corners), color=(0, 0, 255), thickness=2)


    cv2.imwrite("log/detected_result.out.jpg", img)
    # Map: {'box': [781, 261, 1762, 970], 'center': [1271, 615], 'width': 980, 'height': 708}
    # Diamond
    # corners[top, right, bottom, left]: [[1271  261]
    #                                     [1762  615]
    # [1271
    # 970]
    # [781  615]]

import numpy
from libs.my_img import img_crop,img_save

def my_screen_grab_part(x, y, w, h):
    with mss.MSS(with_cursor=True) as sct:
        monitor = {
            "left": x,
            "top": y,
            "width": w,
            "height": h
        }

        shot = sct.grab(monitor)

    img = cv2.cvtColor(numpy.array(shot), cv2.COLOR_BGRA2BGR)

    img_save(img,"mouse.jpg")
    return img

    # BGRA -> BGR
    img = cv2.cvtColor(numpy.array(shot), cv2.COLOR_BGRA2BGR)

import time
def test_screen():
    while True:
        r  = grab_screenshot()
        print(r)
        time.sleep(2)

if __name__ == "__main__":
    test_screen()
