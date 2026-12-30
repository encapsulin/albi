import sys
from pathlib import Path



# sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pyautogui
import math
import random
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

# #boxes=[{'class': 'menu', 'confidence': 0.9, 'box': [341, 695, 965, 757], 'center': (653, 726)}, {'class': 'wolf', 'confidence': 0.84, 'box': [1086, 417, 1293, 747], 'center': (1190, 582)}, {'class': 'nut', 'confidence': 0.77, 'box': [787, 239, 1077, 561], 'center': (932, 400)}, {'class': 'res3', 'confidence': 0.69, 'box': [1057, 150, 1293, 440], 'center': (1175, 295)}]
# #params={'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
# def farm_sort_center_filter(boxes_rel, params_abs):
#     if boxes_rel is None or len(boxes_rel) == 0:
#         return None
#
#     config = my_config_read()
#     raw_skip = config.get("farm_skip") or []
#     if isinstance(raw_skip, str):
#         raw_skip = [raw_skip]
#
#     filter_out = set(raw_skip) | {"menu", "busy"}
#
#     # Исключаем указанные классы
#     filtered_boxes = [
#         box for box in boxes_rel
#         if box.get("class") not in filter_out
#     ]
#
#     if not filtered_boxes:
#         return None
#
#     sort_priority = []  # ["res4", "res3", "res2"]
#     prio_map = {cls: idx for idx, cls in enumerate(sort_priority)}
#
#     cx = params_abs["xywh"]["w"] / 2.0
#     cy = params_abs["xywh"]["h"] / 2.0
#
#     sorted_boxes = sorted(
#         filtered_boxes,
#         key=lambda item: (
#             0 if item["class"] in prio_map else 1,
#             prio_map.get(item["class"], 0),
#             math.hypot(
#                 (item["box"][0] + item["box"][2]) / 2.0 - cx,
#                 item["box"][3] - cy,
#             ),
#         ),
#     )
#
#     print("sorted:")
#     print(sorted_boxes)
#     return sorted_boxes

screen_file = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/app/log/2026-11-18/screen_16-15-30.png"
boxes = [
    {'class': 'nut', 'confidence': 0.96, 'box': [504, 131, 796, 510]},
    {'class': 'nut', 'confidence': 0.95, 'box': [711, 71, 951, 440]}
]

def call_mount_if_count_huge(count, huge=1000, huge1 = 100):
    if count >= huge and count % huge1 == 0:
        pyautogui.press('a')
        time.sleep(5)
        pyautogui.press('a')
        time.sleep(1)

    return count + 1

    # pyautogui.press('space')

# boxes_rel_sorted = [{'class': 'res3', 'confidence': 0.68, 'box': [1039, 121, 1294, 499], 'center': (1166, 310)}, {'class': 'menu', 'confidence': 0.9, 'box': [343, 696, 957, 757], 'center': (650, 726)}]
# params_abs = {'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
def to_result_coordinates(results_relative, index=0, params_abs= None):
    if not results_relative:
        return
    if index >= len(results_relative) :
        index = 0

    if results_relative[index]['class'] == "menu":
        return

    x, y, x2, y2 = results_relative[index]['box']
    target = [int((x + x2) / 2), int(y2) - 30]

    return target

def stuck_or_blocked(target_xy, target_xy_previous):
    if target_xy is None or target_xy_previous is None:
        return

    x, y = target_xy
    x_old, y_old = target_xy_previous
    return math.hypot(x - x_old, y - y_old) < 20

from libs.my_screen import find_B
# a  window={'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
# target [1056, 228]
def unstuck(window,target_xy):
    print(f"unstuck({window},{target_xy})")

    x,y = find_B(window,target_xy)
    pyautogui.moveTo(x,y)
    pyautogui.rightClick()

    x,y = find_B2(window,target_xy)
    pyautogui.moveTo(x,y,1)
    pyautogui.rightClick()

    x,y = find_B3(window,target_xy)
    pyautogui.moveTo(x,y,1)
    pyautogui.rightClick()
    pass

from libs.get_box_coordinates import *
# box_rel = {'box': [867, 465, 933, 475], 'center': [900, 470], 'width': 66, 'height': 10, 'confidence': 0.86}
# params_abs = {'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
def map_distance(box_rel, params_abs):
    print(box_rel)
    print(params_abs)
    dist = math.dist(
        (box_rel["center"][0], box_rel["center"][1]),
        (params_abs["center"][0]-params_abs["xywh"]["x"], params_abs["center"][1]-params_abs["xywh"]["y"]))
    return dist
    pass

from libs.my_sort_boxes import *
from libs.fn_mouse import *

def main(count=None):
    time_start = time.time()
    time_fight = None

    target_xy = None
    target_xy_previous = None

    if not count:
        config = my_config_read()
        count = int(config['time_limit'])

    screen = None
    # screen = "/home/user/Pictures/Screenshots/Screenshot from 2026-12-16 18-28-50.png"
    laizy_tracker = LazyTracker()
    count_fight = 0
    count_busy = 0
    count_mount = 0
    count_lazy = 0
    count_stuck = 0

    while time.time() - time_start < count:
        remaining = count - (time.time() - time_start)
        print(f"Осталось: {remaining:.1f} сек.")

        # pyautogui.press('space')

        img,params_abs = grab_screenshot(path_in=screen)  # real screenshot
        boxes_rel = main_yolo(img=img, model="/opt/albi/best_farm.pt", imgsz=960)
        boxes_rel_sorted = farm_sort_center_filter(boxes_rel,params_abs,["birch","busy","fox"],["nut?"])

        box_btn = get_box_coordinates(boxes_rel, "btn")
        if box_btn :
            print("BTN*****")
            my_mouse_move(box_btn["center"], params_abs['xywh'])
            fn_mouse_click()
            time.sleep(5)
            continue

        box_busy = get_box_coordinates(boxes_rel, "busy")
        if box_busy:
            count_lazy = 0
        else:
            count_lazy += 1
            print(f"count_lazy =  {count_lazy}")
            if count_lazy >=20 and laizy_tracker.search_target != "rnd":
                print("count_lazy>=20: break")
                break

        if box_busy and count_busy < 3 :
            count_busy += 1
            print("BUSY*****")
            pyautogui.press('space')
            time.sleep(3)
            continue

        box_fight = get_box_coordinates(boxes_rel, "fight")
        if box_fight and count_fight < 20 and map_distance(box_fight,params_abs) < 150:
            print("FIGHT*****")

            count_fight += 1
            count_lazy = 0

            pyautogui.press('space')
            time.sleep(1)
            pyautogui.press('q')
            time.sleep(2)
            pyautogui.press('e')
            time.sleep(2)

            if not time_fight:
                time_fight = time.time()
            if time.time() - time_fight > 10:
                pyautogui.press('r')

            time.sleep(5)
            pyautogui.press('space')

            continue

        else:
            time_fight = None

        # if time_fight is not None and time.time() - time_fight < 10  :#and boxes_rel[0]["class"]=="wolf":
        #     continue

        direction = laizy_tracker.check(boxes_rel_sorted)
        if direction:
            my_mouse_move_direct_click(direction)
            continue
        #relative coords for bottom center
        target_xy = to_result_coordinates(boxes_rel_sorted, 0, params_abs)

        # if (boxes_rel_sorted and len(boxes_rel_sorted) > 0 and stuck_or_blocked(target_xy, target_xy_previous)):
        #     count_stuck += 1
        #     unstuck(params_abs, target_xy)
        # else:
        #     count_stuck = 0
        # if count_stuck > 2 and len(boxes_rel_sorted) > 1:
        #     target_xy = to_result_coordinates(boxes_rel_sorted, 1, params_abs)
        ########################
        if (boxes_rel_sorted and stuck_or_blocked(target_xy, target_xy_previous)):
            count_stuck += 1
            if count_stuck > 2:
                if len(boxes_rel_sorted) > 1:
                    target_xy = to_result_coordinates(boxes_rel_sorted, 1, params_abs)
                elif len(boxes_rel_sorted) > 0:
                    unstuck(params_abs, target_xy)
        else:
            count_stuck = 0
        ############################

        if my_mouse_move(target_xy,params_abs['xywh']):
            fn_mouse_click(delay=2)
            pyautogui.press('space')
            count_fight = 0
            count_busy = 0

        target_xy_previous = target_xy

        count_mount = call_mount_if_count_huge(count_mount,1000, 100)

    pyautogui.press('space')

    elapsed = time.time() - time_start
    minutes = int(elapsed // 60)
    seconds = elapsed % 60
    print(f"Время: {minutes}.{seconds:04.1f} мин")

def test():
    # boxes_rel_sorted = [{'class': 'res3', 'confidence': 0.68, 'box': [1039, 121, 1294, 499], 'center': (1166, 310)}, {'class': 'menu', 'confidence': 0.9, 'box': [343, 696, 957, 757], 'center': (650, 726)}]
    # params_abs = {'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
    # target_xy = to_result_coordinates(boxes_rel_sorted, 0, params_abs)
    boxes_rel = [
        {'class': 'wolf', 'confidence': 0.9, 'box': [341, 695, 965, 757], 'center': (653, 726)},
        {'class': 'nut', 'confidence': 0.84, 'box': [1086, 417, 1293, 747], 'center': (1190, 582)},
        {'class': 'wolf', 'confidence': 0.77, 'box': [787, 239, 1077, 561], 'center': (932, 400)},
        {'class': 'birch', 'confidence': 0.69, 'box': [1057, 150, 1293, 440], 'center': (1175, 295)},
    ]
    params_abs = {'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}
    boxes_rel_sorted = farm_sort_center_filter(boxes_rel, params_abs,["birch","busy"],["nut"])

    pass

class LazyTracker:
    def __init__(self):
        self.count_lazy = 0
        self.random_find = ["N", "S", "S", "N", "W", "E", "E", "W"]
        self.index = random.randint(0, len(self.random_find) - 1)
        self.search_target = my_config_read().get("search_target", "sequence")
        if self.search_target not in {"dir", "rnd"}:
            raise ValueError(
                "config 'search_target' must be either 'dir' or 'rnd'"
            )

    def check(self, results=None):
        reset = True
        if results is None or len(results)==0:
            reset = False

        if reset:
            self.count_lazy = 0
            return None

        self.count_lazy += 1

        if self.count_lazy > 1:
            if self.search_target == "rnd":
                self.index = random.randint(0, len(self.random_find) - 1)
            else:
                self.index += 1
            direction = self.random_find[self.index % len(self.random_find)]
            return direction

        return None

from libs.tele import send_msg

if __name__ == "__main__":
    if len(sys.argv) > 1:
        func = globals()[sys.argv[1]]

        if len(sys.argv) > 2:
            func(sys.argv[2])
        else:
            func()
    else:
        main(3000)
        # test()
    # go_home()