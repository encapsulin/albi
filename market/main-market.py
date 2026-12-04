import sys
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
    return 1

def open_market_window():
    img = grab_screenshot()  # real screenshot
    center_x, center_y = get_screen_center(img)
    pyautogui.moveTo(center_x + center_x / 2,center_y - center_y/2,1)
    pyautogui.click()

def select_sell_section():
    img = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    btn = select_class(boxes, "btn_sellsection")
    xy = calc_center(btn['box'])
    pyautogui.moveTo(xy[0], xy[1], 1)
    pyautogui.click()

def click_repair_if_any():
    img = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    if click_btn_grey(boxes):
        img = grab_screenshot()  # real screenshot
        boxes = main_yolo(img=screen_file, model=YOLO_MODEL, imgsz=960)
        click_btn_grey(boxes)

def sell_logs():
    img = grab_screenshot()  # real screenshot
    boxes = main_yolo(img=img, model=YOLO_MODEL, imgsz=960)
    print(boxes)

def main():
    open_market_window()

    select_sell_section()

    click_repair_if_any()

    sell_logs()



if __name__ == "__main__":
    main()
    # go_home(