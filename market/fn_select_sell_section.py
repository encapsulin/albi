from libs.my_screen import grab_screenshot
from libs.yolomain import main_yolo
from market.fn_select_class import select_class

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