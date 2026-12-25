import math
from libs.fn_mouse import *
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

    fn_mouse_move((target_x + params_abs["x"],target_y + params_abs["y"]))
    return True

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

        fn_mouse_move_click((x, y),LR="R")
        time.sleep(2)

import time
def test():
    pass

if __name__ == "__main__":
    test()