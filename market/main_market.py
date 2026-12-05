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

YOLO_MODEL = "/opt/albi/best-market.pt"
screen_file = "/home/user/Pictures/Screenshots/market/Screenshot from 2026-12-04 01-05-55.png"

def calc_center(box):
    x1, y1, x2, y2 = box
    return (round((x1 + x2) / 2), round((y1 + y2) / 2))

def select_class(items, class_name):
    return next((item for item in items if item["class"] == class_name), None)

# def click_btn_sellsect(boxes):
#     btn = select_class(boxes,"btn_sellsection")
#     xy = calc_center(btn['box'])
#     pyautogui.moveTo(xy[0],xy[1],1)
#     pyautogui.click()

def get_screen_params(img):
    height, width = img.shape[:2]
    return (width // 2, height // 2)

def click_btn_grey(boxes):
    btn = select_class(boxes,"btm_grey")
    if btn is None:
        return
    xy = calc_center(btn['box'])
    pyautogui.moveTo(xy[0],xy[1],1)
    pyautogui.click()
    time.sleep(1)
    return 1

def go_market_in(center_xy):
    pyautogui.moveTo(center_xy[0]+100,center_xy[1]-300,1)
    pyautogui.rightClick()
    time.sleep(7)

    pyautogui.moveTo(center_xy[0]+ center_xy[0],center_xy[1],1)
    pyautogui.rightClick()
    time.sleep(1)

    pyautogui.moveTo(center_xy[0]+ center_xy[0]/2,center_xy[1],1)
    pyautogui.click()
    time.sleep(1)

def select_sell_section():
    img = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    btn = select_class(boxes, "btn_sellsection")
    xy = calc_center(btn['box'])
    pyautogui.moveTo(xy[0], xy[1], 1)
    pyautogui.click()
    time.sleep(1)

def click_repair_if_any():
    img = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    if click_btn_grey(boxes):
        img = grab_screenshot()  # real screenshot
        boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
        click_btn_grey(boxes)

def find_a_line(boxes, box, threshold=20):
    target_y = (box[1] + box[3]) / 2

    candidates = [
        item for item in boxes
        if abs((item["box"][1] + item["box"][3]) / 2 - target_y) <= threshold
    ]

    # return min(
    #     candidates,
    #     key=lambda item: abs(
    #         (item["box"][1] + item["box"][3]) / 2 - target_y
    #     ),
    #     default=None
    # )
    return candidates

def sell_logs():
    img = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    # print(boxes)
    btn_logs = select_class(boxes,"btn_logs")
    if btn_logs is None:
        return
    results = find_a_line(boxes, btn_logs['box'])
    btn_sell = select_class(results, "btn_red")
    if btn_sell is None:
        return
    xy = calc_center(btn_sell['box'])
    pyautogui.moveTo(xy[0],xy[1],1)
    pyautogui.click()
    time.sleep(1)

    img = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    btn_sell = select_class(boxes, "btn_red")
    xy = calc_center(btn_sell['box'])
    pyautogui.moveTo(xy[0],xy[1],1)
    pyautogui.click()
    time.sleep(1)
    return 1

def test():
    boxes = [{'class': 'btn_logs', 'confidence': 0.88, 'box': [575, 660, 660, 738]}, {'class': 'btn_red', 'confidence': 0.78, 'box': [1200, 683, 1308, 725]}, {'class': 'btn_red', 'confidence': 0.76, 'box': [1201, 592, 1310, 637]}, {'class': 'btn_red', 'confidence': 0.75, 'box': [1201, 412, 1310, 457]}, {'class': 'btn_red', 'confidence': 0.75, 'box': [1200, 502, 1309, 546]}, {'class': 'btn_sellsection', 'confidence': 0.73, 'box': [1358, 383, 1421, 454]}]
    btn_logs = select_class(boxes,"btn_logs")
    results = find_a_line(boxes, btn_logs['box'])
    btn_sell = select_class(results,"btn_red")
    print(btn_sell)

def go_market_out(center_xy):
    pyautogui.moveTo(100,center_xy[1],1)
    pyautogui.rightClick()
    time.sleep(2)
    pyautogui.moveTo(center_xy[0]-300,1,1)
    pyautogui.rightClick()
    time.sleep(2)
    pyautogui.moveTo(center_xy[0]-300,1,1)
    pyautogui.rightClick()
    time.sleep(7)
    pyautogui.press('a')
    time.sleep(5)


def main():
    img = grab_screenshot()  # real screenshot
    center_x, center_y = get_screen_params(img)

    go_market_in((center_x, center_y))
    select_sell_section()
    click_repair_if_any()
    while sell_logs():
        pass
    go_market_out((center_x, center_y))

if __name__ == "__main__":
    if len(sys.argv) > 1:
        func = globals()[sys.argv[1]]

        if len(sys.argv) > 2:
            func(sys.argv[2])
        else:
            func()
    else:
        main()
    #test()