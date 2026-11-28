import random

import cv2
import numpy as np
import os
import time
from datetime import datetime
import pyautogui
from PIL import Image

# def refine_result(result, result_old=None):
    # if result is None:
    #     return None
    #
    # if result_old is None:
    #     return result
    #
    # result_x, result_y = result
    # result_old_x, result_old_y = result_old
    #
    # if abs(result_x - result_old_x) < 50 and abs(result_y - result_old_y) < 50:
    #     result = (
    #         512 + random.randint(-200, 200),
    #         384 + random.randint(-200, 200)
    #     )
    #
    # return result

def my_mouse_move_to(result, result_old):
    print(f"my_mouse_move_to{result}")
    if result is not None:
        x, y = result

        if result_old is not None:
            x_old, y_old = result_old
            if abs(x - x_old) < 10 and abs(y - y_old) <10:
                #TODO: stuck? move to another tree
                print("stuck? move_")
                for _ in range(3):
                    rand_x = 1200 + random.randint(-50, 50)
                    rand_y = 500 + random.randint(-50, 50)
                    pyautogui.moveTo(rand_x, rand_y, 0.5)
                    pyautogui.click()

        pyautogui.moveTo(x, y - 5, 0.5)
        pyautogui.click()
        time.sleep(2)

    # time.sleep(1)

def my_mouse_click():
    print("my_mouse_click()#############################", flush=True)
    pyautogui.click()
    time.sleep(2)

def my_mouse_move(x,y):
    pyautogui.moveTo(x,y,1)

def my_mouse_move_click(xy):
    pyautogui.moveTo(xy[0],xy[1],1)

def my_mouse_xy():
    x,y = pyautogui.position()
    return x,y