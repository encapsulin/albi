import cv2
import mss
import numpy
from datetime import datetime
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from libs.my_img import img_crop,img_save

def my_screen_capture():

    with mss.MSS(with_cursor=True) as sct:
        shot = sct.grab(sct.monitors[1])

    # BGRA -> BGR
    img = cv2.cvtColor(numpy.array(shot), cv2.COLOR_BGRA2BGR)

    img_save(img,"screen.jpg")

    return img

