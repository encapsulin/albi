import pyautogui
import time

def fn_mouse_move(xy, delay=0.5):
    x,y = xy
    print(f"fn_mouse_move({x},{y})")
    pyautogui.moveTo(x,y)
    time.sleep(delay)
    pass

def fn_mouse_click(LR="L"):
    pyautogui.click()
    pass

def fn_mouse_move_click(xy, delay=0.5,LR="L"):
    x,y = xy
    fn_mouse_move((x,y),delay)
    fn_mouse_click(LR)
    time.sleep(delay)
    pass