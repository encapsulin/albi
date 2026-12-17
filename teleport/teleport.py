import time
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import time
import pyautogui
from farm.my_mouse import *
from libs.my_screen import *
from libs.yolomain import main_yolo
import time
from market.main_market import select_class

MODEL_PATH = "/opt/albi/best_farm.pt"
HOME_ATTEMPTS = 3        # максимум попыток телепорта
TELEPORT_TIME = 15       # телепорт занимает до 15 секунд
FIGHT_CHECKS = 15        # максимум проверок в режиме защиты


def detect(*class_names):
    """Делает скриншот и возвращает список bool: найден ли каждый класс."""
    img, params_abs = grab_screenshot()
    boxes_rel = main_yolo(img=img, model=MODEL_PATH, imgsz=960)
    return [bool(select_class(boxes_rel, name)) for name in class_names]


def start_teleport():
    pyautogui.press('a')
    time.sleep(5)
    pyautogui.press('r')


def wait_teleport():
    """
    Ждёт завершения телепорта до TELEPORT_TIME секунд.
    Возвращает "done", если телепорт прошёл, или "fight", если его прервали.
    """
    deadline = time.monotonic() + TELEPORT_TIME
    was_busy = False

    while time.monotonic() < deadline:
        busy, fight = detect("busy", "fight")

        if fight:
            return "fight"
        if busy:
            was_busy = True
        elif was_busy:
            return "done"   # индикатор "busy" исчез, нападения нет

        time.sleep(1)

    return "done"           # 15 секунд прошло без нападения


def defend_until_safe():
    """Режим защиты: space + перепроверка. Возвращает True, если опасность ушла."""
    for _ in range(FIGHT_CHECKS):
        pyautogui.press("space")
        time.sleep(1)
        (fight,) = detect("fight")
        if not fight:
            return True
    return False

from libs.tele import send_msg

def main(param=None):
    print("go_home()")
    pyautogui.moveTo(1200, 400, 1)
    pyautogui.rightClick()

    for attempt in range(1, HOME_ATTEMPTS + 1):
        print(f"teleport attempt {attempt}/{HOME_ATTEMPTS}")
        start_teleport()

        if wait_teleport() == "done":
            return True

        print("fight detected, teleport interrupted")
        if defend_until_safe():
            print("fight cleared")
        else:
            print("fight did not stop after max checks")

        if attempt < HOME_ATTEMPTS:
            count = 30
            x = random.randint(-1, 1)
            y = random.randint(-1, 1)
            pyautogui.move(x*300 , y*300)
            while count > 0:
                count = count - 1
                print(f"waiting {count}s before next teleport attempt")
                time.sleep(1)
                pyautogui.press("space")


    print("FAILED **********")
    send_msg("teleport failed")
    return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        param = None
        if len(sys.argv) > 2:
            param = sys.argv[2]
        globals()[sys.argv[1]](param)
    else:
        main()
        pass