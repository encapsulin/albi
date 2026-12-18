import random
import pyautogui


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

import math
def my_mouse_move(target_xy_rel, params_abs):
    if not target_xy_rel:
        return False
    target_x, target_y = target_xy_rel

    # центр окна (координаты относительно окна)
    cx = params_abs["w"] / 2
    cy = params_abs["h"] / 2
    max_len = params_abs["h"] / 3

    # вектор от центра окна до цели
    dx = target_x - cx
    dy = target_y - cy
    length = math.hypot(dx, dy)

    # если цель дальше h/3 от центра, укорачиваем вектор до h/3, сохраняя направление
    if length > max_len:
        k = max_len / length
        dx *= k
        dy *= k

    target_x = cx + dx
    target_y = cy + dy

    pyautogui.moveTo(
        target_x + params_abs["x"],
        target_y + params_abs["y"],
        duration=0.5,
    )
    return True

def my_mouse_xy():
    x,y = pyautogui.position()
    return x,y

from libs.my_config import my_config_read
from libs.my_screen import calc_center_xywh
def my_mouse_move_direct_click(direction=None):
    if direction:
        config = my_config_read()
        params_abs = {}
        params_abs['xywh'] = config["window"]
        params_abs['center'] = calc_center_xywh(config["window"])
        shift = params_abs["xywh"]["h"] / 4
        match direction:
            case "N":
                x = params_abs["center"][0]
                y = params_abs["center"][1] - shift - shift / 4
            case "S":
                x = params_abs["center"][0]
                y = params_abs["center"][1] + shift
            case "W":
                x = params_abs["center"][0] - shift - shift / 2
                y = params_abs["center"][1]
            case "E":
                x = params_abs["center"][0] + shift + shift / 2
                y = params_abs["center"][1]
            case _:
                x, y = params_abs["center"]
        pyautogui.moveTo(x, y, 0.5)
        pyautogui.rightClick()
        time.sleep(2)

import time
def test():
    while True:
        pyautogui.rightClick()
        time.sleep(2)

if __name__ == "__main__":
    test()