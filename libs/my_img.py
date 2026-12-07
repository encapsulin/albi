import cv2
import mss
import numpy
from datetime import datetime
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

DEBUG=True

def img_crop(img,params:None):
    x1, y1 = 100, 200
    x2, y2 = 300, 400

    if params is None:
        return img
    elif params['xywh'] is not None:
        x1=params['xywh']['x']
        y1=params['xywh']['y']
        x2=params['xywh']['x'] + params['xywh']['w']
        y2=params['xywh']['y'] + params['xywh']['h']
    elif params['x1y1x2y2'] is not None:
        x1, y1 ,x2, y2=params['x1y1x2y2']

    return img[y1:y2, x1:x2]

import os
import cv2
import numpy as np
from PIL import Image

def img_save(img, fn):
    if not DEBUG:
        return

    day = datetime.now().strftime("%Y%m%d")
    time = datetime.now().strftime("%H%M%S.%f")
    time_H = datetime.now().strftime("%H")
    path_out = f"log/{day}/{time_H}/"
    os.makedirs(path_out, exist_ok=True)

    filename = f"{time}.{fn}"
    filepath = os.path.join(path_out, filename)

    if isinstance(img, np.ndarray):
        cv2.imwrite(filepath, img)

    elif isinstance(img, Image.Image):
        img.save(filepath)

    else:
        raise TypeError(f"Unsupported image type: {type(img)}")

    print(filepath)
    return filepath

import json
from pathlib import Path

def my_img_crop(img):
    window_file = Path("window.json")
    if not window_file.exists():
        window_file = Path("../window.json")

    with window_file.open("r") as f:
        rect = json.load(f)

    x = int(rect["x"])
    y = int(rect["y"])
    w = int(rect["w"])
    h = int(rect["h"])

    if isinstance(img, np.ndarray): #numpy.ndarray (OpenCV)
        cropped = img[y:y+h, x:x+w].copy()
    else:#PIL.Image.Image (Pillow)
        cropped = img.crop((x, y, x+w, y+h))

    return cropped, rect