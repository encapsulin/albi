from libs.my_screen import grab_screenshot
from libs.yolomain import main_yolo
from market.fn_select_class import select_class
import pyautogui
import time

def click_class(boxes,params,class_name):
    btn = select_class(boxes,class_name)
    if btn is None:
        return
    xy = btn['center']
    pyautogui.moveTo(params['xywh']['x']+xy[0],params['xywh']['y']+xy[1],1)
    pyautogui.click()
    time.sleep(1)
    return 1