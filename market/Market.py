import re
import time

from libs.my_screen import *
from libs.my_config import my_config_read
from libs.yolomain import main_yolo
from libs.fn_mouse import *
from libs.fn_boxes import *
from market.fn_select_class import *
from market.fn_find_a_line import *
import cv2
from rapidocr_onnxruntime import RapidOCR


class Market:
    def __init__(self):
        self.YOLO_MODEL = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/yolo/runs/detect/train-38/weights/best.pt"

    def main(self):
        # self.marketOpen()
        # self.sellAll()
        # self.marketClose()
        #
        # self.inventoryOpen()
        # self.undress()
        # self.inventoryClose()

        # self.marketOpen()
        # self.repairAll()
        # self.marketClose()

        # self.inventoryOpen()
        self.dress()
        self.inventoryClose()




    def boxes(self, class_name=None):
        img, params = grab_screenshot(crop=False)
        boxes = main_yolo(img=img, model=self.YOLO_MODEL, imgsz=960)
        if class_name is not None:
            boxes = select_class_items(boxes, class_name)
        return boxes

    def sellAll(self):
        print("sellAll()")
        boxes = self.boxes()
        box_sell = select_class_item(boxes,"btn_sellsection")
        fn_mouse_move_click(box_sell["center"],delay=1)

        count = 5
        while count > 0:
            count -= 1
            boxes = self.boxes()
            boxes = fn_boxes_sort_vert(boxes)
            boxes_item = select_class_items(boxes, "btn_item")

            if len(boxes_item) <=2:
                break
            # sell
            box_item = boxes_item[2]
            boxes = find_a_line(boxes,box_item)
            box = select_class_item(boxes, "btn_red")
            if box:
                fn_mouse_move_click(box["center"],delay=1)
                #confirm
                boxes = self.boxes()
                fn_mouse_move_click(select_class_item(boxes, "btn_red")["center"],delay=1)

        pass

    def marketClose(self):
        print("marketClose()")
        boxes = self.boxes("btn_x")
        fn_mouse_move_click(boxes[0]["center"], delay=1)

    def inventoryOpen(self):
        print("infoOpen()")
        pyautogui.press("i")
        time.sleep(1)

    def undress(self):
        print("undress()")
        boxes = self.boxes("btn_item")
        boxes = fn_boxes_sort_vert_horiz(boxes)
        boxes = boxes[:-2]
        for box in boxes:
            fn_mouse_move_click(box["center"],delay=0.1,LR="R")

    def marketOpen(self):
        print("marketOpen()")
        window = my_config_read()["window"]
        x = window["x"] + window["w"] / 2
        y = window["y"] + window["h"] / 4
        fn_mouse_move_click((x,y))

        # boxes = self.boxes()
        # box_sell = select_class_item(boxes,"btn_sellsection")
        # fn_mouse_move_click(box_sell["center"],delay=1)


    def repairAll(self):
        print("repairAll()")
        boxes = self.boxes("btn_grey")
        boxes = fn_boxes_sort_vert(boxes)
        boxes = fn_boxes_filter_(boxes,TLRB="R")
        box = boxes[-1]
        fn_mouse_move_click(box["center"], delay=1, LR="L")
        time.sleep(2)

        #confirm
        boxes = self.boxes("btn_grey")
        boxes = fn_boxes_filter_(boxes,TLRB="T")
        box = boxes[0]
        fn_mouse_move_click(box["center"], delay=1, LR="L")

    def dress(self):
        print("dress()")
        boxes = self.boxes("btn_item")
        boxes = fn_boxes_sort_vert_horiz(boxes)
        boxes = boxes[2:]
        for box in boxes:
            fn_mouse_move_click(box["center"],delay=0.1,LR="R")

    def inventoryClose(self):
        print("infoClose()")
        pyautogui.press("i")


    def image_to_string(self, img):
        ocr = RapidOCR()
        _last_hash = None
        _last_text = ""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        h = hash(gray.tobytes())
        if h != _last_hash:
            result, _ = ocr(gray)
            _last_text = " ".join(item[1] for item in result) if result else ""
            _last_hash = h

if __name__ == "__main__":
    Market().main()
