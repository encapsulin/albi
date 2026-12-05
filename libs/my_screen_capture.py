import cv2
import mss
import numpy
from datetime import datetime

def my_screen_capture():

    with mss.MSS(with_cursor=True) as sct:
        shot = sct.grab(sct.monitors[1])

    # BGRA -> BGR
    img = cv2.cvtColor(numpy.array(shot), cv2.COLOR_BGRA2BGR)
    return img

