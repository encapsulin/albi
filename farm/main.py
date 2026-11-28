import pyautogui
from farm.my_mouse import *
from libs.my_screen import *
from libs.yolomain import main_yolo
import time

# from lib.SAM.main import main as get_bottom_center
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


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
        'pine': 0,
        'nut': 1,
        'birch': 2
    }
    # Если какого-то класса нет в словаре, ему                 присваивается высокий индекс 99 (в конец)
    sorted_boxes = sorted(boxes, key=lambda x: class_priority.get(x['class'], 99))
    print("sorted:")
    print(sorted_boxes)

    # Так как элементы boxes — это словари, б          ерем координаты из ключа 'box'
    x1, y1, x2, y2 = sorted_boxes[0]['box']
    return (int((x1 + x2) / 2), int(y2) - 20)

def farm_sort_pine_nut_birch(boxes):
    if boxes is None or len(boxes) == 0:
        return None

    # Задаем приоритет классов (чем меньше число, тем выше приоритет)
    class_priority = {
        'pine': 0,
        'nut': 1,
        'birch': 2
    }
    # Если какого-то класса нет в словаре, ему                 присваивается высокий индекс 99 (в конец)
    sorted_boxes = sorted(boxes, key=lambda x: class_priority.get(x['class'], 99))
    print("sorted:")
    print(sorted_boxes)
    return sorted_boxes

    # # Так как элементы boxes — это словари, берем координаты из ключа 'box'
    # x1, y1, x2, y2 = sorted_boxes[0]['box']
    # return (int((x1 + x2) / 2), int(y2) - 20)



    # Так как элементы boxes — это словари, б          ерем координаты из ключа 'box'
    # x1, y1, x2, y2 = sorted_boxes[0]['box']
    # return (int((x1 + x2) / 2), int(y2) - 20)

# def farm_sort_nearby()

screen_file = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/app/log/2026-11-18/screen_16-15-30.png"
boxes = [
    {'class': 'nut', 'confidence': 0.96, 'box': [504, 131, 796, 510]},
    {'class': 'nut', 'confidence': 0.95, 'box': [711, 71, 951, 440]}
]

def go_home():
    time.sleep(2)
    pyautogui.press("a")
    time.sleep(5)
    pyautogui.press("r")

def call_mount_if_count_huge(count):
    if count % 40 == 0:
        pyautogui.press('a')
        time.sleep(5)
        pyautogui.press('a')

    pyautogui.press('space')

def cursor_is_target():
    pass


def mouse_move_to_result_coordinates(results, index=0):
    x,y,x2,y2 = results[index]['box']
    my_mouse_move(int((x + x2) / 2), int(y2) - 20)
    my_mouse_click()

def wait_for_resource_depleted():
    time.sleep(6)

def stuck_or_blocked(target_xy, target_xy_previous):
    x, y = target_xy
    x_old, y_old = target_xy_previous
    return abs(x - x_old) < 10 and abs(y - y_old) < 10

YOLO_MODEL = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/git/farm/best.pt"

def mouse_cursor_is_changed_in_position():
    x,y = my_mouse_xy()
    img = grab_screen_part(x-50,y-50,50,50)
    boxes = main_yolo(fn=img, model=YOLO_MODEL)
    return len(boxes) > 0


def main():
    time_start = time.time()
    count = 0
    target_xy = None
    target_xy_previous = None

    while count<500:
        count += 1
        print(count)

        # screen_file = grab_screenshot()
        screen_file = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/yolo/data-bnpmm-1/images/val/184709.803188.jpg"

        boxes = main_yolo(fn=screen_file,model=YOLO_MODEL)
        results = farm_sort_pine_nut_birch(boxes)

        target_xy = mouse_move_to_result_coordinates(results,0)

        #TODO
        if mouse_cursor_is_changed_in_position():
            my_mouse_click()
            wait_for_resource_depleted()
        else:
            my_mouse_click()
            time.sleep(1)

        #TODO
        if stuck_or_blocked(target_xy,target_xy_previous):
            mouse_move_to_result_coordinates(results,1)
            my_mouse_click()

        target_xy_previous = target_xy

        call_mount_if_count_huge(count)

    go_home()

    print(f"Время: {(time.time() - time_start) / 60:.4f} мин = {time.time() - time_start:.4f} сек.")

if __name__ == "__main__":
    main()
