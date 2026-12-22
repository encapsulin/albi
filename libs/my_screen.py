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

def my_screen_capture():
    with mss.MSS(with_cursor=True) as sct:
        shot = sct.grab(sct.monitors[1])

    # BGRA -> BGR
    img = cv2.cvtColor(np.array(shot), cv2.COLOR_BGRA2BGR)
    # cv2.imwrite("log/screen.png", img)
    img_save(img, 'screen.png')
    #(1080, 1920, 3)
    return img

def calc_center_x1y1x2y2(box):
    x1, y1, x2, y2 = box
    return (round((x1 + x2) / 2), round((y1 + y2) / 2))

def calc_center_xywh(box):
    return (round(box['x'] + box['w'] / 2), round(box['y'] + box['h'] / 2))

from libs.my_img import *

def grab_screenshot(path_in="",params=None,crop=True):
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

    else:
        img = my_screen_capture()

    if params is None:
        # img, xywh = cut_window(img)
        config = my_config_read()
        if crop:
            img = my_img_crop(img,config["window"])
        params = {}
        params['xywh'] = config["window"]
        params['center'] = calc_center_xywh(config["window"])
    else:
        if crop:
            img = img_crop(img,params)

    img_save(img,'window.png')

    return img, params


import numpy
from libs.my_img import img_crop,img_save
from libs.my_config import my_config_read

def my_screen_grab_part(x, y, w, h,relative=True):
    window = {
        "x": x,
        "y": y,
        "w": w,
        "h": h
    }

    if relative:
        config = my_config_read()
        if x < config['window']['x'] :
            window['x']= config['window']['x']+1
        if y < config['window']['y'] :
            window['y'] = config['window']['y'] + 1
        if x + w > config['window']['x'] + config['window']['w'] :
            window['w'] = config['window']['w'] - 1
        if y + h > config['window']['y'] + config['window']['h'] :
            window['h'] = config['window']['h'] - 1


    print(f"window:{window}")
    fullscreen = my_screen_capture()
    img = my_img_crop(fullscreen,window)
    return img

import time
def test_screen():
    while True:
        r  = grab_screenshot()
        print(r)
        time.sleep(2)

import math
def find_B(window, x2y2):
    x, y = window['center']
    x2, y2 = x2y2
    x2 = x2 + window['xywh']['x']
    y2 = y2 + window['xywh']['y']

    dx = x2 - x
    dy = y2 - y

    length = math.sqrt(dx**2 + dy**2)

    if length == 0:
        raise ValueError("Точки C и T совпадают")

    bx = x - 100 * dx / length
    by = y - 100 * dy / length

    print(f"find_B1:({bx},{by})")
    return bx, by

import random
import math
# {'xywh': {'x': 639, 'y': 68, 'w': 1280, 'h': 683}, 'center': (1279, 410)}
def find_B2(window, txty):

    bx,by = window['center']
    tx,ty = txty
    tx = tx + window['xywh']['x']
    ty = ty + window['xywh']['y']

    dx = tx - bx
    dy = ty - by

    length = math.hypot(dx, dy)

    if length == 0:
        raise ValueError("Точки B и T совпадают")

    # Случайная сторона перпендикуляра
    direction = random.choice([-1, 1])
    print(f"find_B2(): {direction} = random.choice([-1, 1])")
    # Перпендикулярный вектор
    px = -dy / length * direction
    py = dx / length * direction

    # Смещение
    b2x = bx + px * 100
    b2y = by + py * 100

    print(f"find_B2:({b2x},{b2y})")
    return b2x, b2y

def find_B3(window, target_xy):
    x,y = target_xy[0]+ window['xywh']['x'],target_xy[1]+ window['xywh']['y']
    print(f"find_B3:({x},{y})")
    return x,y

import mss
import mss.tools

def screen_capture_xywh(xywh):

    x,y,w,h = xywh

    # Define the region box around the mouse
    monitor = {
        "top": x,
        "left": y,
        "width": w,
        "height": h
    }

    # with_cursor=True captures the live system cursor
    sct_img = None
    with mss.MSS(with_cursor=False) as sct:
        sct_img = sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size)
    return sct_img

def test():
    # params = {"center":(1200,400)}
    # target_xy = (1300,400)
    # x, y = find_B(params, target_xy)
    img = my_screen_capture()

if __name__ == "__main__":
    print(sys.argv) #['libs/my_screen.py', 'my_screen_capture']
    if len(sys.argv) > 1:
        argv_fn = sys.argv[1]
        if len(sys.argv) > 2:
            argv_param = sys.argv[2]
            globals()[argv_fn](argv_param)
        else:
            globals()[argv_fn]()
    else:
        test()
        pass
