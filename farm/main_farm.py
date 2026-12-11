import sys
from pathlib import Path
# sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pyautogui
import math
from farm.my_mouse import *
from libs.my_screen import *
from libs.yolomain import main_yolo
import time

# from lib.SAM.main import main as get_bottom_center

def get_bottom_center2(screen_file,boxes):
    if boxes is None or len(boxes)==0:
        return None
    x1, y1, x2, y2 = boxes[0]
    return (int((x1 + x2) / 2), int(y2)-20)



def get_bottom_center(screen_file, boxes):
    if boxes is None or len(boxes) == 0:
        return None

    # Задаем приоритет классов (чем меньше число, тем выше приоритет)
    class_priority = {
        'res4': 0,
        'res3': 1,
        'res2': 2
    }
    # Если какого-то класса нет в словаре, ему                 присваивается высокий индекс 99 (в конец)
    sorted_boxes = sorted(boxes, key=lambda x: class_priority.get(x['class'], 99))
    print("sorted:")
    print(sorted_boxes)

    # Так как элементы boxes — это словари, б          ерем координаты из ключа 'box'
    x1, y1, x2, y2 = sorted_boxes[0]['box']
    return (int((x1 + x2) / 2), int(y2) - 20)

# def farm_sort_pine_nut_birch(boxes):
#     if boxes is None or len(boxes) == 0:
#         return None
#
#     # Задаем приоритет классов (чем меньше число, тем выше приоритет)
#     class_priority = {
#         'pine': 0,
#         'nut': 1,
#         'birch': 2
#     }
#     # Если какого-то класса нет в словаре, ему присваивается высокий индекс 99 (в конец)
#     sorted_boxes = sorted(boxes, key=lambda x: class_priority.get(x['class'], 99))
#     print("sorted:")
#     print(sorted_boxes)
#     return sorted_boxes


    # Сортируем по расстоянию до нижней центральной точки бокса
    #boxes=[{'class': 'pine', 'confidence': 0.91, 'box': [850, 49, 1032, 327], 'center': (941, 188)}, {'class': 'pine', 'confidence': 0.84, 'box': [623, 50, 676, 148], 'center': (650, 99)}, {'class': 'menu', 'confidence': 0.82, 'box': [331, 698, 948, 755], 'center': (640, 726)}]
    # sorted_boxes = sorted(
    #     boxes,
    #     key=lambda item: math.hypot(
    #         (item['box'][0] + item['box'][2]) / 2 - cx,
    #         item['box'][3] - cy
    #     )
    # )

from libs.my_config import my_config_read

#boxes=[{'class': 'menu', 'confidence': 0.9, 'box': [341, 695, 965, 757], 'center': (653, 726)}, {'class': 'res3', 'confidence': 0.84, 'box': [1086, 417, 1293, 747], 'center': (1190, 582)}, {'class': 'res3', 'confidence': 0.77, 'box': [787, 239, 1077, 561], 'center': (932, 400)}, {'class': 'res3', 'confidence': 0.69, 'box': [1057, 150, 1293, 440], 'center': (1175, 295)}]
#params={'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
def farm_sort_center_filter(boxes_rel, params_abs):
    if boxes_rel is None or len(boxes_rel) == 0:
        return None

    config = my_config_read()
    raw_skip = config.get("farm_skip") or []
    if isinstance(raw_skip, str):
        raw_skip = [raw_skip]

    filter_out = set(raw_skip) | {"menu", "busy"}

    # Исключаем указанные классы
    filtered_boxes = [
        box for box in boxes_rel
        if box.get("class") not in filter_out
    ]

    if not filtered_boxes:
        return None

    sort_priority = []  # ["res4", "res3", "res2"]
    prio_map = {cls: idx for idx, cls in enumerate(sort_priority)}

    cx = params_abs["xywh"]["w"] / 2.0
    cy = params_abs["xywh"]["h"] / 2.0

    sorted_boxes = sorted(
        filtered_boxes,
        key=lambda item: (
            0 if item["class"] in prio_map else 1,
            prio_map.get(item["class"], 0),
            math.hypot(
                (item["box"][0] + item["box"][2]) / 2.0 - cx,
                item["box"][3] - cy,
            ),
        ),
    )

    print("sorted:")
    print(sorted_boxes)
    return sorted_boxes

screen_file = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/app/log/2026-11-18/screen_16-15-30.png"
boxes = [
    {'class': 'nut', 'confidence': 0.96, 'box': [504, 131, 796, 510]},
    {'class': 'nut', 'confidence': 0.95, 'box': [711, 71, 951, 440]}
]


def call_mount_if_count_huge(count, huge=50):
    if count != 0 and count % huge == 0:
        pyautogui.press('a')
        time.sleep(5)
        pyautogui.press('a')

    pyautogui.press('space')

# boxes_rel_sorted = [{'class': 'res3', 'confidence': 0.68, 'box': [1039, 121, 1294, 499], 'center': (1166, 310)}, {'class': 'menu', 'confidence': 0.9, 'box': [343, 696, 957, 757], 'center': (650, 726)}]
# params_abs = {'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
def to_result_coordinates(results_relative, index=0, params_abs= None):
    if index >= len(results_relative) :
        index = 0

    if results_relative[index]['class'] == "menu":
        return

    x, y, x2, y2 = results_relative[index]['box']
    target = [int((x + x2) / 2), int(y2) - 30]

    return target # no click here anymore

def stuck_or_blocked(target_xy, target_xy_previous):
    if target_xy is None or target_xy_previous is None:
        return

    x, y = target_xy
    x_old, y_old = target_xy_previous
    return math.hypot(x - x_old, y - y_old) < 15


def is_target_behind_menu(target_xy, results):
    if target_xy is None:
        return 0
    target_x, target_y = target_xy

    for detection in results:
        if detection["class"] != "menu":
            continue

        x1, menu_y1, x2, menu_y2 = detection["box"]

        if x1 <= target_x <= x2 and menu_y1 <= target_y <= menu_y2:
            #target_xy[1] = menu_y1 -  50
            return menu_y1 -  50

    return target_y

from libs.my_screen import find_B
#window={'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
# target [1056, 228]
def unstuck(window,target_xy):
    print(f"unstuck({window},{target_xy})")

    x,y = find_B(window,target_xy)
    # print(f"({x},{y})")
    pyautogui.moveTo(x,y)
    pyautogui.rightClick()

    x,y = find_B2(window,target_xy)
    # print(f"({x},{y})")
    pyautogui.moveTo(x,y,1)
    pyautogui.rightClick()

    x,y = find_B3(window,target_xy)
    pyautogui.moveTo(x,y,1)
    pyautogui.rightClick()
    pass

from libs.get_box_coordinates import *

def main(count=None):
    time_start = time.time()

    target_xy = None
    target_xy_previous = None

    if not count:
        config = my_config_read()
        count = int(config['batch'])

    #pyautogui.press("a")
    screen = None#"/home/user/Desktop/dev/workspace.py/PythonProject3/find/git/farm/log/20261210/12/122133.989529.window.png"
    laizy_tracker = LazyTracker()
    while count > 0:
        print(f"count:{count}")
        count -= 1
        img,params_abs = grab_screenshot(path_in=screen)  # real screenshot
        boxes_rel = main_yolo(img=img, model="/opt/albi/best_farm.pt", imgsz=640)
        boxes_rel_sorted = farm_sort_center_filter(boxes_rel,params_abs)
        direction = laizy_tracker.check(boxes_rel_sorted)

        pyautogui.press('space')

        if not boxes_rel_sorted or len(boxes_rel_sorted) == 0:
            print(direction)
            if direction:
                shift = params_abs["xywh"]["h"]/4
                match direction:
                    case "N":
                        x = params_abs["center"][0]
                        y = params_abs["center"][1] - shift - shift/4
                    case "S":
                        x = params_abs["center"][0]
                        y = params_abs["center"][1] + shift
                    case "W":
                        x = params_abs["center"][0] - shift - shift/2
                        y = params_abs["center"][1]
                    case "E":
                        x = params_abs["center"][0] + shift + shift/2
                        y = params_abs["center"][1]
                    case _:
                        x, y = params_abs["center"]
                pyautogui.moveTo(x, y, 0.5)
                pyautogui.rightClick()
                time.sleep(2)
            continue

        if get_box_coordinates(boxes_rel, "busy"):
            print("busy*****")
            time.sleep(2)
            continue

        target_xy = to_result_coordinates(boxes_rel_sorted, 0, params_abs)

        if (len(boxes_rel_sorted) > 0 and stuck_or_blocked(target_xy, target_xy_previous)):
            unstuck(params_abs,target_xy)
            target_xy = to_result_coordinates(boxes_rel_sorted, 1, params_abs)

        target_xy[1] = is_target_behind_menu(target_xy, boxes_rel)

        my_mouse_move(target_xy,params_abs['xywh'])
        my_mouse_click()

        target_xy_previous = target_xy

        call_mount_if_count_huge(count,50)

    # go_home(params['center'])

    print(f"Время: {(time.time() - time_start) / 60:.4f} мин = {time.time() - time_start:.4f} сек.")

def test():
    boxes_rel_sorted = [{'class': 'res3', 'confidence': 0.68, 'box': [1039, 121, 1294, 499], 'center': (1166, 310)}, {'class': 'menu', 'confidence': 0.9, 'box': [343, 696, 957, 757], 'center': (650, 726)}]
    params_abs = {'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
    target_xy = to_result_coordinates(boxes_rel_sorted, 0, params_abs)
    pass

class LazyTracker:
    def __init__(self):
        self.count_lazy = 0
        self.index = 0
        self.random_find = ["N", "S", "S", "N", "W", "E", "E", "W"]

    def check(self, results=None):
        reset = True
        if results is None or len(results)==0:
            reset = False

        if reset:
            self.count_lazy = 0
            self.index = 0
            return None

        self.count_lazy += 1

        if self.count_lazy > 5:
            direction = self.random_find[self.index % len(self.random_find)]
            self.index += 1
            # self.count_lazy = 0
            return direction

        return None

if __name__ == "__main__":
    if len(sys.argv) > 1:
        func = globals()[sys.argv[1]]

        if len(sys.argv) > 2:
            func(sys.argv[2])
        else:
            func()
    else:
        main(50  )
        # test()
    # go_home()