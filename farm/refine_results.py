# Data remains a list of dictionaries
import random
import time
from lib.find_texture.find_texture import main as get_coords
import pyautogui

objects = [
    {
      "id": 1,
      "area": 77691,
      "bbox": {"x": 838, "y": 276, "w": 346, "h": 322},
      "center": {"x": 1011, "y": 437},
      "color_share_percent": [48.7, 5.2, 0.6],
      "bottom_point": [1106, 597]
    },
    {
      "id": 2,
      "area": 48620,
      "bbox": {"x": 298, "y": 85, "w": 303, "h": 292},
      "center": {"x": 449, "y": 231},
      "color_share_percent": [52.2, 8.5, 0.9],
      "bottom_point": [492, 376]
    },
    {
      "id": 3,
      "area": 42694,
      "bbox": {"x": 675, "y": 36, "w": 226, "h": 311},
      "center": {"x": 788, "y": 191},
      "color_share_percent": [1.7, 43.5, 5.9],
      "bottom_point": [785, 346]
    }

]

import os
import shutil
import pyautogui

import mss
import mss.tools

def save_screen_around_mouse(id, logdir_):
    time.sleep(2)
    # Note: mss uses absolute coordinates, so we find the mouse position first
    import pyautogui
    mouse_x, mouse_y = pyautogui.position()

    bar_size = 50
    # Define the region box around the mouse
    monitor = {
        "top": mouse_y - bar_size,
        "left": mouse_x - bar_size,
        "width": bar_size * 2,
        "height": bar_size * 2
    }

    fn = f"{logdir_}/screen_mouse.{id}.png"
    # with_cursor=True captures the live system cursor
    with mss.MSS(with_cursor=True) as sct:
        sct_img = sct.grab(monitor)
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=fn)
    return fn
    # time.sleep(1)


def main(results):
    logdir = "log/refine"
    if os.path.exists(logdir):
        shutil.rmtree(logdir)
    os.makedirs(logdir, exist_ok=True)

    for obj in results:
        # Use dictionary bracket notation instead of dot notation
        print(obj["bottom_point"])
        pyautogui.moveTo(obj["bottom_point"][0], obj["bottom_point"][1],1)
        fn = save_screen_around_mouse(obj["id"],logdir)
        result = get_coords(fn, "img/axe.png")
        print(result)
        if result is not None:
            return obj["bottom_point"]
    return results[0]["bottom_point"]

def refine_result(result, result_old):
    if abs(result.x-result_old.x) < 50 and abs(result.y-result_old.y) < 50:
        result.x = 1024/2 + random.randint(-200,200)
        result.y = 768/2 + random.randint(-200,200)
    result_old = result
    return result

if __name__ == "__main__":
    print("refine_results.main()")
    results = main(objects)