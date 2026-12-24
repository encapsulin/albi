from libs.my_screen import grab_screenshot
from libs.yolomain import main_yolo
from libs.fn_mouse import fn_mouse_move_click
from libs.fn_boxes import fn_boxes_sort_vert
from market.fn_select_class import *
from market.fn_find_a_line import *
import time

class Market:
    def __init__(self):
        self.market_list = []

    def boxes(self):
        img, params = grab_screenshot(crop=False)
        self.YOLO_MODEL = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/yolo/runs/detect/train-38/weights/best.pt"
        boxes = main_yolo(img=img, model=self.YOLO_MODEL, imgsz=960)
        return boxes

    def sellAll(self):
        print("sellAll()")
        boxes = self.boxes()
        fn_mouse_move_click(select_class_item(boxes, "btn_sellsection")["center"],delay=1)

        count = 1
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
            print(boxes)
            fn_mouse_move_click(select_class_item(boxes, "btn_red")["center"],delay=1)
            #confirm
            boxes = self.boxes()
            fn_mouse_move_click(select_class_item(boxes, "btn_red")["center"],delay=1)



        pass

    def marketClose(self):
        print("marketClose()")
        img, params = grab_screenshot()  # real screenshot
        boxes = main_yolo(img=img, model=self.YOLO_MODEL, imgsz=960)
        btn = select_class(boxes, "btn_sellsection")
        if not btn:
            return False
        # xy = calc_center(btn['box'])
        # pyautogui.moveTo(params['xywh']['x'] + xy[0], params['xywh']['y'] + xy[1], 1)
        # pyautogui.click()
        # time.sleep(1)
        return True

    def infoOpen(self):
        print("infoOpen()")

    def undress(self):
        print("undress()")

    def marketOpen(self):
        print("marketOpen()")

    def repairAll(self):
        print("repairAll()")

    def dress(self):
        print("dress()")

    def infoClose(self):
        print("infoClose()")

    def main(self):
        market.sellAll()
        # market.marketClose()
        # market.infoOpen()
        # market.undress()
        # market.marketOpen()
        # market.repairAll()
        # market.dress()
        # market.infoClose()

if __name__ == "__main__":
    market = Market()
    market.main()