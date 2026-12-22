import cv2
import numpy as np

def estimate_world_shift(prev_bgr, curr_bgr, center_mask_radius=90):
    if prev_bgr is None or curr_bgr is None:
        return

    h, w = prev_bgr.shape[:2]
    prev_g = cv2.GaussianBlur(cv2.cvtColor(prev_bgr, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    curr_g = cv2.GaussianBlur(cv2.cvtColor(curr_bgr, cv2.COLOR_BGR2GRAY), (5, 5), 0)

    # Маска: исключаем центр (сам персонаж) и при необходимости края под HUD
    mask = np.ones((h, w), dtype=np.uint8) * 255
    cv2.circle(mask, (w // 2, h // 2), center_mask_radius, 0, -1)

    pts = cv2.goodFeaturesToTrack(
        prev_g, maxCorners=400, qualityLevel=0.01, minDistance=12, mask=mask
    )
    if pts is None or len(pts) < 15:
        return 0.0, 0

    nxt, status, _ = cv2.calcOpticalFlowPyrLK(prev_g, curr_g, pts, None)
    if nxt is None or status is None:
        return 0.0, 0

    good_prev = pts[status.flatten() == 1]
    good_nxt = nxt[status.flatten() == 1]
    if len(good_prev) < 10:
        return 0.0, len(good_prev)

    disp = np.linalg.norm(good_nxt - good_prev, axis=1)
    return float(np.median(disp)), len(good_prev)

from libs.my_screen import grab_screenshot
import time
from travel.main_travel import set_screen_mouse_angle_dist
import pyautogui
import random
from libs.yolomain import main_yolo
from libs.my_img import img_save
from libs.get_box_coordinates import get_box_coordinates

class ScanTracker:
    def __init__(self):
        self.angle =  0

def main(what="nut"):
    img, prev_img = None, None
    # angle = 0
    count = 1
    while count >0:
        count -= 1

        prev_img = img
        img, params = grab_screenshot()
        r = estimate_world_shift(prev_img,img,center_mask_radius=200)
        print(r)

        if r is not None and r[0] < 0.05:
            angle = random.randint(0, 360)
        set_screen_mouse_angle_dist((angle, 1), params)
        pyautogui.rightClick()

        boxes_rel = main_yolo(img=img, model="/opt/albi/best_farm.pt", imgsz=960)
        if get_box_coordinates(boxes_rel, what):
            img_save(img, f"{what}.png")

        pyautogui.press("space")
        time.sleep(2)

    pass

##########################
import sys
if __name__ == "__main__":
    if len(sys.argv) > 1:
        param = None
        if len(sys.argv) > 2:
            param = sys.argv[2]
        globals()[sys.argv[1]](param)
    else:
        scanner = ScanTracker()
        scanner.main()
        pass