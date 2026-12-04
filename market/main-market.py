import sys
import time
from pathlib import Path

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

def get_screen_center(img):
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

def open_market_window():
    img = grab_screenshot()  # real screenshot
    center_x, center_y = get_screen_center(img)
    pyautogui.moveTo(center_x + center_x / 2,center_y - center_y/2,1)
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

def test():
    boxes = [{'class': 'btn_logs', 'confidence': 0.88, 'box': [575, 660, 660, 738]}, {'class': 'btn_red', 'confidence': 0.78, 'box': [1200, 683, 1308, 725]}, {'class': 'btn_red', 'confidence': 0.76, 'box': [1201, 592, 1310, 637]}, {'class': 'btn_red', 'confidence': 0.75, 'box': [1201, 412, 1310, 457]}, {'class': 'btn_red', 'confidence': 0.75, 'box': [1200, 502, 1309, 546]}, {'class': 'btn_sellsection', 'confidence': 0.73, 'box': [1358, 383, 1421, 454]}]
    btn_logs = select_class(boxes,"btn_logs")
    results = find_a_line(boxes, btn_logs['box'])
    btn_sell = select_class(results,"btn_red")
    print(btn_sell)

def main():
    open_market_window()
    select_sell_section()
    click_repair_if_any()
    sell_logs()

if __name__ == "__main__":
    main()
    #test()