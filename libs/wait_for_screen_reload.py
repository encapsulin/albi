import time
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import numpy as np
# from libs.fn_mouse import *
from libs.my_screen import grab_screenshot

BLACK_THRESHOLD = 0.5   # доля чёрных пикселей, начиная с которой экран считается чёрным


def center_black_ratio(size=300):
    """Делает скриншот и возвращает долю чёрных пикселей (0..1) в центре size x size."""
    img, _ = grab_screenshot()
    height, width = img.shape[:2]
    x1 = max(0, (width - size) // 2)
    y1 = max(0, (height - size) // 2)
    center = img[y1:min(height, y1 + size), x1:min(width, x1 + size)]
    if center.ndim == 2:
        return float((center == 0).mean())
    return float(np.all(center == 0, axis=2).mean())


def check_for_black_state(black):
    """True, если текущее состояние экрана совпадает с нужным (black=True/False)."""
    ratio = center_black_ratio()
    is_black = ratio > BLACK_THRESHOLD
    print(f"black_ratio={ratio:.2f} is_black={is_black} want_black={black}", flush=True)
    return is_black == black


def wait_for_black_state(black, timeout=30, poll_interval=0.2):
    """Ждёт нужного состояния. True - дождались, False - вышло время."""
    deadline = time.monotonic() + timeout
    while True:
        if check_for_black_state(black):
            return True
        if time.monotonic() >= deadline:
            state = "black" if black else "non-black"
            print(f"Screen did not become {state} within {timeout}s")
            return False
        time.sleep(poll_interval)


def wait_for_screen_reload():
    print("---wait_for_screen_reload()")
    wait_for_black_state(True)
    time.sleep(4)
    return wait_for_black_state(False)