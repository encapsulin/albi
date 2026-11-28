import pyautogui
from farm.my_mouse import my_mouse_move_to
from libs.screenlib import grab_screenshot
from libs.yolomain import main as get_coords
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

    # Так как элементы boxes — это словари, берем координаты из ключа 'box'
    x1, y1, x2, y2 = sorted_boxes[0]['box']
    return (int((x1 + x2) / 2), int(y2) - 20)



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

def call_mount(count):
    if count % 40 == 0:
        pyautogui.press('a')
        time.sleep(5)
        pyautogui.press('a')

    pyautogui.press('space')

def cursor_is_target():
    pass

def main():
    time_start = time.time()
    result = None
    count = 0
    result_old = None
    model = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/git/farm/best.pt"

    while count<500:
        count += 1
        print(count)

        # screen_file = "sdgf.png"
        screen_file = grab_screenshot()
        boxes = get_coords(fn=screen_file,model=model)
        result = farm_sort_pine_nut_birch(boxes)

        if result is not None:
            my_mouse_move_to(result, result_old)
            result_old = result
            if cursor_is_target():
                time.sleep(6)

        call_mount(count)

    go_home()

    print(f"Время: {(time.time() - time_start) / 60:.4f} мин.")
    print(f"Время: {time.time() - time_start:.4f} сек.")

if __name__ == "__main__":
    # time.sleep(1)
    main()
