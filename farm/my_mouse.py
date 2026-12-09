import random

import cv2
import numpy as np
import os
import time
from datetime import datetime
import pyautogui
from PIL import Image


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
    print("my_mouse_click()", flush=True)
    pyautogui.click()
    time.sleep(2)

# def my_mouse_move(target_xy_rel,params_abs):
#     #TODO: if target_x > params[w]/2 then target_x /=2
#     # same for y
#     pyautogui.moveTo(target_xy_rel[0] + params_abs['x'], target_xy_rel[1] + params_abs['y'],1)

def my_mouse_move(target_xy_rel, params_abs):
    target_x, target_y = target_xy_rel

    if target_x > params_abs["w"] / 3:
        target_x /= 2
    if target_y > params_abs["h"] / 3:
        target_y /= 2

    pyautogui.moveTo(
        target_x + params_abs["x"],
        target_y + params_abs["y"],
        duration=1,
    )

def my_mouse_xy():
    x,y = pyautogui.position()
    return x,y

import time
def test():
    while True:
        pyautogui.rightClick()
        time.sleep(2)

if __name__ == "__main__":
    test()