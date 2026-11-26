import os
import time
from datetime import datetime
import cv2
import numpy as np
import pyautogui
from PIL import Image

def convert_to_N_color_palette(image_path, colors=16):
    """Конвертирует изображение в палитру из 16 цветов."""
    img = Image.open(image_path)
    img_quantized = img.quantize(colors).convert("RGB")
    fn=image_path + "."+str(colors) + ".png"
    print(fn)
    img_quantized.save(fn)
    return img_quantized