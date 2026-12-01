import time
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pyautogui
from travel.maplib import *

def get_box_coordinates_old(result, key):
  for i, box in enumerate(result.boxes):
    cls_id = int(box.cls[0])
    label = result.names[cls_id]

    if label == key:
      xyxy = box.xyxy[0].cpu().numpy().astype(int).tolist()
      xywh = box.xywh[0].cpu().numpy().astype(int).tolist()

      return {
        "box": xyxy,
        "center": xywh[:2],
        "width": xywh[2],
        "height": xywh[3]
      }

  return None

# result = [
#     {'class': 'map', 'confidence': 0.93, 'box': [761, 78, 1756, 765]},
#     {'class': 'pointer', 'confidence': 0.69, 'box': [1273, 386, 1295, 404]}
# ]

def get_box_coordinates(result, key):
    for detection in result:
        if detection['class'] == key:
            x1, y1, x2, y2 = detection['box']

            width = x2 - x1
            height = y2 - y1

            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2

            return {
                "box": [x1, y1, x2, y2],
                "center": [center_x, center_y],
                "width": width,
                "height": height,
                "confidence": detection['confidence']
            }

    return None



# def map_get_screenpx_for_direction_mapgrid1_mapgrid21(pointer_coordinates_mapgrid,new_coordinates_mapgrid,map_corners):
#     ang = map_angle_from_to(pointer_coordinates_mapgrid, new_coordinates_mapgrid)
#     point_map = map_calc_ray_from_grid([50,50],ang,map_corners)
#     return map_to_px(point_map, map_corners)

import random

def map_random(map_corners):
    top, right, bottom, left = map_corners

    min_x = min(p[0] for p in map_corners)
    max_x = max(p[0] for p in map_corners)
    min_y = min(p[1] for p in map_corners)
    max_y = max(p[1] for p in map_corners)

    while True:
        x = random.randint(min_x, max_x)
        y = random.randint(min_y, max_y)

        # Проверяем, что точка находится внутри ромба
        if point_in_polygon((x, y), map_corners):
            return x, y


import pyautogui

from libs.my_screen import grab_screenshot
from libs.yolomain import main_yolo
YOLO_MODEL = "/opt/albi/best.travel.pt"
def map_get_all_details():
    # img = "/home/user/Pictures/Screenshots/Screenshot from 2026-11-29 21-23-21.png"
    img = grab_screenshot()

    results = main_yolo(
        img=img,
        model=YOLO_MODEL,
        imgsz=960
    )

    map_data = get_box_coordinates(results, "map")
    pointer_data = get_box_coordinates(results, "pointer")

    if map_data and pointer_data:
        print("Map:", map_data)

        map_center_in_pixels = map_data["center"]
        map_corners = get_diamond_corners_from_box(map_data["box"])

        pointer_coordinates_on_map = px_to_map(
            pointer_data["box"][:2],
            map_corners,
            grid_size=100
        )

        print(pointer_coordinates_on_map, map_center_in_pixels)

        # {
        #     "map": {
        #         "class": "map",
        #         "confidence": 0.95,
        #         "box": [...],
        #         "center": [...],
        #         "corners": [...]
        #     },
        #     "pointer": [x, y]
        # }
        return {
            "map": {
                **map_data,
                "corners": map_corners,
            },
            "pointer": pointer_coordinates_on_map,
        }

    return None


def map_travel(road):
    checkpoint = road[0]
    while checkpoint is not None:
        map_details = map_get_all_details()
        if map_details is None:
            next()

        checkpoint = map_find_next_checkpoint(road, map_details['pointer'])
        ang = map_angle_from_to( map_details['pointer'], checkpoint)
        mouse_map = map_calc_ray_from_grid([50, 50], ang,  map_details['map']['corners'])
        mouse_px = map_to_px(mouse_map, map_details['map']['corners'])
        print(f"Mouse:{mouse_map};{mouse_px}")
        pyautogui.moveTo(mouse_px[0],mouse_px[1],1)
        pyautogui.click()
        time.sleep(2)

def test_travel():
    road = [[67,79],[63,79],[63,71],[74,69],]
    road_lymhurst = [[59,55],[50,50],]
    map_travel(road_lymhurst)

def test():
    # while True:
    #   map = map_get_all_details()
    #print(map)

    test_travel()

##########################
if __name__ == "__main__":
    test()
