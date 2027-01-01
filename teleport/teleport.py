from pathlib import Path
import sys

import pyautogui

PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from farm.my_mouse import *
from libs.my_screen import *
from libs.yolomain import main_yolo
# from market.main_market import select_class
from libs.fn_select_class import select_class_item

MODEL_PATH = "/opt/albi/best_farm.pt"
HOME_ATTEMPTS = 3        # максимум попыток телепорта
TELEPORT_TIME = 11       # busy должен быть на экране не менее стольких секунд
BUSY_GRACE = 5           # сколько ещё ждать появления busy, если его не видно
FIGHT_CHECKS = 15        # максимум проверок в режиме защиты


# ---------------------------------------------------------------- логирование
class _TimestampWriter:
    """Добавляет время в начало каждой строки stdout (в том числе из libs.*)."""

    def __init__(self, stream):
        self._stream = stream
        self._at_line_start = True

    def write(self, text):
        out = []
        for part in text.splitlines(keepends=True):
            if self._at_line_start:
                out.append(datetime.now().strftime("%H:%M:%S.%f")[:-3] + " ")
            out.append(part)
            self._at_line_start = part.endswith("\n")
        if out:
            self._stream.write("".join(out))
        return len(text)

    def flush(self):
        self._stream.flush()

    def __getattr__(self, name):
        return getattr(self._stream, name)


def install_timestamps():
    """Включает время в логе. Безопасно вызывать несколько раз."""
    if not isinstance(sys.stdout, _TimestampWriter):
        sys.stdout = _TimestampWriter(sys.stdout)


# ------------------------------------------------------------------ телепорт
def detect(*class_names):
    """Делает скриншот и возвращает список bool: найден ли каждый класс."""
    img, params_abs = grab_screenshot()
    boxes_rel = main_yolo(img=img, model=MODEL_PATH, imgsz=960)
    return [bool(select_class_item(boxes_rel, name)) for name in class_names]


def start_teleport():
    """Запускает телепорт и возвращает момент старта (time.monotonic())."""
    pyautogui.press('a')
    time.sleep(5)
    pyautogui.press('r')
    return time.monotonic()

from libs.wait_for_screen_reload import *

def wait_teleport(t0):
    """
    Следит за телепортом, начавшимся в момент t0.

    Успехом считается только телепорт, при котором индикатор busy был на экране
    не менее TELEPORT_TIME секунд. fight можно не успеть заметить, поэтому
    слишком раннее исчезновение busy тоже считается прерыванием.

    Возвращает:
      "done"        - busy продержался TELEPORT_TIME секунд
      "fight"       - виден fight
      "interrupted" - busy пропал раньше времени или так и не появился
    """
    busy_seen = False

    while True:
        busy, fight = detect("busy", "fight")
        elapsed = time.monotonic() - t0
        print(f"wait_teleport: t={elapsed:.1f}s busy={busy} fight={fight} "
              f"busy_seen={busy_seen}")

        if fight:
            return "fight"

        if busy:
            busy_seen = True
            # if elapsed >= TELEPORT_TIME:
            #     return "done"
        elif busy_seen:
            # if elapsed >= TELEPORT_TIME:
            r = wait_for_screen_reload()
            return f"done {r}"

            print(f"busy disappeared after {elapsed:.1f}s "
                  f"(< {TELEPORT_TIME}s): teleport interrupted")
            pyautogui.press('a')
            pyautogui.press('space')

            return "interrupted"
        elif elapsed >= TELEPORT_TIME + BUSY_GRACE:
            print("busy was never seen: teleport not confirmed")
            pyautogui.press('a')
            pyautogui.press('space')
            return "interrupted"
        # elif check_for_black_state(True):
        #     wait_for_screen_reload()

        time.sleep(1)


def defend_until_safe():
    """Режим защиты: space + перепроверка. Возвращает True, если опасность ушла."""
    for i in range(1, FIGHT_CHECKS + 1):
        pyautogui.press("space")
        time.sleep(1)
        (fight,) = detect("fight")
        print(f"defend {i}/{FIGHT_CHECKS}: fight={fight}")
        if not fight:
            return True
    return False

from libs.fn_mouse import *
def main(param=None):
    install_timestamps()
    print("go_home()")
    pyautogui.press("a")
    time.sleep(3)

    window = my_config_read()["window"]
    center_x = window["x"] + window["w"] / 2
    center_y = window["y"] + window["h"] / 2
    fn_mouse_move_click((center_x, center_y), LR="R")

    time.sleep(2)
    pyautogui.press("a")
    time.sleep(1)
    pyautogui.press("space")

    for attempt in range(1, HOME_ATTEMPTS + 1):
        print(f"teleport attempt {attempt}/{HOME_ATTEMPTS}")

        x = random.randint(-1, 1)
        y = random.randint(-1, 1)
        fn_mouse_move_click((center_x + x * 200, center_y + y * 200), LR = "R")
        time.sleep(2)

        t0 = start_teleport()

        result = wait_teleport(t0)
        print(f"teleport result: {result}")
        if result == "done":
            time.sleep(2)
            return True

        print(f"teleport interrupted ({result})")
        if defend_until_safe():
            print("fight cleared")
        else:
            print("fight did not stop after max checks")

        if attempt < HOME_ATTEMPTS:
            count = 30
            while count > 0:
                count = count - 1
                print(f"waiting {count}s before next teleport attempt")
                time.sleep(1)
                pyautogui.press("space")

    print("FAILED **********")
    return False


if __name__ == "__main__":
    if len(sys.argv) > 1:
        param = None
        if len(sys.argv) > 2:
            param = sys.argv[2]
        globals()[sys.argv[1]](param)
    else:
        main()