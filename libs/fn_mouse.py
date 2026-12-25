import pyautogui
import time
from libs.my_config import my_config_read

def fn_mouse_move(xy, delay=0.5):
    x,y = xy
    print(f"fn_mouse_move   ({x},{y})")
    x,y = clamp_mouse(x,y)
    print(f"pyautogui.moveTo({x},{y})")

    pyautogui.moveTo(x,y)
    time.sleep(delay)

def clamp_mouse(x, y):
    window = my_config_read()["window"]
    x = max(window["x"], min(x, window["x"] + window["w"] - 50))
    y = max(window["y"], min(y, window["y"] + window["h"] - 50))
    return x, y

def fn_mouse_click(LR="L"):
    print("fn_mouse_click()")
    x,y = pyautogui.position()
    print(f"pyautogui.position(): ({x},{y})")
    if LR == "L":
        pyautogui.click()
    elif LR == "R":
        pyautogui.rightClick()
    else:
        raise ValueError("LR must be 'L' or 'R'")

def fn_mouse_move_click(xy, delay=0.5,LR="L"):
    if xy is None:
        return
    x,y = xy
    fn_mouse_move((x,y),delay)
    fn_mouse_click(LR)
    time.sleep(delay)
    pass