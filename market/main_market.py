import time
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pyautogui

# sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from libs.my_screen import *
from libs.yolomain import main_yolo

YOLO_MODEL = "/opt/albi/best_sell.pt"

def calc_center(box):
    x1, y1, x2, y2 = box
    return (round((x1 + x2) / 2), round((y1 + y2) / 2))

def select_class(items, class_name):
    return next((item for item in items if item["class"] == class_name), None)

# def get_screen_params(img):
#     height, width = img.shape[:2]
#     return (width // 2, height // 2)

def click_btn_grey(boxes,params):
    btn = select_class(boxes,"btn_grey")
    if btn is None:
        return
    xy = btn['center']
    pyautogui.moveTo(params['xywh']['x']+xy[0],params['xywh']['y']+xy[1],1)
    pyautogui.click()
    time.sleep(1)
    return 1

#params = {'xywh': {'x': 639, 'y': 68, 'w': 1280, 'h': 683}, 'center': (1279, 410)}
def go_market_in(params):
    pyautogui.click()
    time.sleep(1)
    return

    center_xy = params['center']
    w = params['xywh']['w']-10
    h = params['xywh']['h']

    pyautogui.moveTo(center_xy[0]+ w/2,center_xy[1],1)
    pyautogui.rightClick()
    time.sleep(1)

    pyautogui.moveTo(center_xy[0]+w/4,center_xy[1],1)
    pyautogui.click()
    time.sleep(2)

def select_sell_section():
    img,params = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    btn = select_class(boxes, "btn_sellsection")
    if not btn:
        return False
    xy = calc_center(btn['box'])
    pyautogui.moveTo(params['xywh']['x']+xy[0], params['xywh']['y']+xy[1], 1)
    pyautogui.click()
    time.sleep(1)
    return True

def click_repair_if_any():
    img,params = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    if click_btn_grey(boxes,params):
        img,params = grab_screenshot()  # real screenshot
        boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
        click_btn_grey(boxes,params)

def find_a_line(boxes, box, threshold=20):
    target_y = (box[1] + box[3]) / 2

    candidates = [
        item for item in boxes
        if abs((item["box"][1] + item["box"][3]) / 2 - target_y) <= threshold
    ]

    return candidates

def sell_logs():
    img,params = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    # print(boxes)
    btn_logs = select_class(boxes,"btn_logs")
    if btn_logs is None :
        btn_logs = select_class(boxes, "btn_hide")
        if btn_logs is None:
            return

    results = find_a_line(boxes, btn_logs['box'])
    btn_sell = select_class(results, "btn_red")
    if btn_sell is None:
        return
    xy = btn_sell['center']
    pyautogui.moveTo(params['xywh']['x'] + xy[0],params['xywh']['y'] +xy[1],1)
    pyautogui.click()
    time.sleep(1)

    img,params = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    btn_sell = select_class(boxes, "btn_red")
    xy = calc_center(btn_sell['box'])
    pyautogui.moveTo(params['xywh']['x'] +xy[0],params['xywh']['y'] +xy[1],1)
    pyautogui.click()
    time.sleep(1)
    return 1

def go_market_out(params):
    center_xy = params['center']
    center_abs_x = params['center'][0]
    center_abs_y = params['center'][1]
    top_y = params['xywh']['y']+100
    w = params['xywh']['w']

    pyautogui.moveTo(center_abs_x - w / 4 - 50, center_abs_y, 1)
    pyautogui.rightClick()
    time.sleep(2)
    pyautogui.press('a')
    # time.sleep(5)
    return

def test():
    img, params = grab_screenshot()  # real screenshot
    go_market_in(params)
    # select_sell_section()
    # click_repair_if_any()
    # while sell_logs():
    #     pass
    go_market_out(params)

def detect_move_click(box_selector="", sleep=1):
    img, params = grab_screenshot()
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    box = select_class(boxes, box_selector)
    if box:
        xy = calc_center(box['box'])
        pyautogui.moveTo(params['xywh']['x'] + xy[0], params['xywh']['y'] + xy[1], 0.5)
        pyautogui.click()
        time.sleep(sleep)
        return True
    return False

def if_login():
    count = 3
    while count > 0:
        if not detect_move_click("btn_red", 6):
            count = 0
    pass

def main():
    # img,params = grab_screenshot()
    # go_market_in(params)
    if not select_sell_section():
        sys.exit(1)
    click_repair_if_any()
    while sell_logs():
        pass
    # go_market_out(params)
    sys.exit(0)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        func = globals()[sys.argv[1]]

        if len(sys.argv) > 2:
            func(sys.argv[2])
        else:
            func()
    else:
        main()
        # if_login()
        # test()