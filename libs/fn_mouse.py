import pyautogui
import time
from libs.my_config import my_config_read

def fn_mouse_move(xy, delay=0.5):
    x,y = xy
    print(f"fn_mouse_move   ({x},{y})")
    if not coords_in_window(x,y):
        return False

    print(f"pyautogui.moveTo({x},{y})")

    pyautogui.moveTo(x,y)
    time.sleep(delay)
    return True

# def clamp_mouse(x, y):
#     window = my_config_read()["window"]
#     x = max(window["x"], min(x, window["x"] + window["w"] - 50))
#     y = max(window["y"], min(y, window["y"] + window["h"] - 50))
#     return x, y

def coords_in_window(x, y):
    window = my_config_read()["window"]
    if x > window["x"]+50 and x < window["x"] + window["w"] - 50 and y > window["y"]+50 and y < window["y"] + window["h"] - 50:
        return True

    print(f"*** NOT coords_in_window({x},{y})")
    return False

def fn_mouse_click(LR="L",delay=0.5):
    print("fn_mouse_click()",end="")
    x,y = pyautogui.position()
    print(f"({x},{y})")
    if LR == "L":
        pyautogui.click()
    elif LR == "R":
        pyautogui.rightClick()
    else:
        raise ValueError("LR must be 'L' or 'R'")
    time.sleep(delay)

def fn_mouse_move_click(xy, delay=0.5,LR="L"):
    if xy is None:
        fn_mouse_click(LR)
        return

    x,y = xy
    if not fn_mouse_move((x,y),delay):
        return None

    fn_mouse_click(LR)
    time.sleep(delay)
    pass