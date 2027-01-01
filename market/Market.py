from libs.my_screen import *
from libs.yolomain import main_yolo
from libs.fn_mouse import *
from libs.fn_boxes import *
from libs.fn_select_class import *
from market.fn_find_a_line import *

from travel.main_travel import travel

class Market:
    def __init__(self):
        self.YOLO_MODEL = "/opt/albi/best_base.pt"

    def main(self):
        # raise Exception("Something went wrong")

        self.marketOpen()
        self.sellAll()
        self.marketClose()

        self.inventoryOpen()
        self.un_dress()
        self.inventoryClose()

        self.marketOpen()
        self.repairAll()
        self.marketClose()

        self.inventoryOpen()
        self.un_dress()
        self.inventoryClose()

        # sys.exit(0)

    def checkStartOk(self):
        print("---checkStartOk()")
        box_sell = None
        count = 3
        while count > 0 and not box_sell:
            count -= 1
            boxes = self.boxes()
            box_sell = select_class_item(boxes, "btn_sellsection")

            if not box_sell:
                box_red = select_class_item(boxes, "btn_red")
                box_x = select_class_item(boxes, "btn_x")
                box_grey = select_class_item(boxes, "btn_grey")
                if box_red:
                    fn_mouse_move_click(box_red["center"])
                if box_x:
                    fn_mouse_move_click(box_x["center"])
                if box_grey:
                    fn_mouse_move_click(box_grey["center"])
                time.sleep(10)

                self.marketOpen()

        if not box_sell and count < 1:
            raise Exception("Exception: btn_sellsection not found")

    def boxes(self, class_name=None):
        img, params = grab_screenshot(crop=False)
        boxes = main_yolo(img=img, model=self.YOLO_MODEL, imgsz=960)
        if class_name is not None:
            boxes = select_class_items(boxes, class_name)
        return boxes

    def sellAll(self):
        print("---sellAll()")
        # pyautogui.press("a")

        boxes = self.boxes()
        box_sell = select_class_item(boxes,"btn_sellsection")
        fn_mouse_move_click(box_sell["center"],delay=1)

        count = 10
        while count > 0:
            count -= 1
            boxes = self.boxes()
            boxes = fn_boxes_sort_vert(boxes)
            boxes_item = select_class_items(boxes, "btn_item")

            if len(boxes_item) <=3:
                break
            # sell
            box_item = boxes_item[0]
            boxes = find_a_line(boxes,box_item)
            box = select_class_item(boxes, "btn_red")
            if box:
                fn_mouse_move_click(box["center"],delay=1)
                #confirm
                boxes = self.boxes()
                fn_mouse_move_click(select_class_item(boxes, "btn_red")["center"],delay=1)

        pass

    def marketClose(self):
        print("---marketClose()")
        boxes = self.boxes("btn_x")
        fn_mouse_move_click(boxes[0]["center"], delay=0.5)

    def inventoryOpen(self):
        print("---infoOpen()")
        time.sleep(1)
        pyautogui.press("i")
        time.sleep(1)

    def un_dress(self):
        print("---un/dress()")
        boxes = None
        count = 15
        while not boxes and count > 0:
            count -= 1
            boxes = self.boxes("btn_item")
            boxes = fn_boxes_sort_vert_horiz(boxes)
            for box in boxes:
                fn_mouse_move_click(box["center"],delay=0.1,LR="R")

    # def marketOpen(self):
    #     print("---marketOpen()")
    #     window = my_config_read()["window"]
    #     x = window["x"] + window["w"] / 2
    #     y = window["y"] + window["h"] / 4
    #     fn_mouse_move_click((x, y), LR="L")

    def marketOpen(self):
        print("---marketOpen()")
        market = my_config_read()["market_coords"]
        travel(market)
        fn_mouse_move_click(None, LR="L")

    def repairAll(self):
        print("---repairAll()")
        try:

            boxes = self.boxes("btn_grey")
            boxes = fn_boxes_sort_vert(boxes)
            boxes = fn_boxes_filter_(boxes,TLRB="R")
            box = boxes[-1]
            fn_mouse_move_click(box["center"], delay=1, LR="L")
            time.sleep(2)

            #confirm
            boxes = self.boxes("btn_grey")
            window = my_config_read()["window"]
            boxes = fn_boxes_sort_(boxes,TLRBC="C",window_center=box_center_xywh(window))
            if len(boxes) > 0:
                fn_mouse_move_click(boxes[0]["center"], delay=1, LR="L")

        except Exception as e:
            print(f"***Exception: {e}")

    def dress(self):
        print("---dress()")
        boxes = None
        while not boxes:
            boxes = self.boxes("btn_item")
            boxes = fn_boxes_sort_vert_horiz(boxes)
            # boxes = boxes[2:]
            for box in boxes:
                fn_mouse_move_click(box["center"],delay=0.1,LR="R")

    def inventoryClose(self):
        print("---infoClose()")
        pyautogui.press("i")


if __name__ == "__main__":
    Market().checkStartOk()
    # Market().main()
