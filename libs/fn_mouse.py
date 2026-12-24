import pyautogui
import time

def fn_mouse_move(xy, delay=0.5):
    x,y = xy
    print(f"fn_mouse_move({x},{y})")
    pyautogui.moveTo(x,y)
    time.sleep(delay)
    pass

def fn_mouse_click(LR="L"):
    print("fn_mouse_click()")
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