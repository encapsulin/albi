from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pyautogui
from ultralytics import YOLO
from functools import lru_cache
from maps.maplib import *
from maps.screenlib import *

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
# DEBUG=True
# from datetime import datetime
# import os
# def map_load_and_return_results(fn=""):
#     results = load_model()(grab_screenshot(fn), imgsz=960, conf=0.5, verbose=False)
#     r = results[0]
#
#     # Получаем изображение с нарисованными детекциями
#     annotated_img = r.plot()
#     # Сохраняем изображение
#     if DEBUG:
#         day = datetime.now().strftime("%Y%m%d")
#         time_H = datetime.now().strftime("%H")
#         time = datetime.now().strftime("%H%M%S.%f")
#         path_out = f"log/{day}/{time_H}/"
#         os.makedirs(path_out, exist_ok=True)
#         cv2.imwrite(f"{path_out}/detected_result.jpg", annotated_img)
#
#     map_data = get_box_coordinates(r, "map")
#     pointer_data = get_box_coordinates(r, "pointer")
#
#     if map_data and pointer_data:
#         print("Map:", map_data)
#         map_center = map_data["center"]
#         map_corners = get_diamond_corners_from_box(map_data["box"])
#         print(f"Diamond corners [top, right, bottom, left]: {map_corners}")
#
#         # print("Pointer:", pointer_data)
#         pointer = pointer_data["center"]
#
#         cell = px_to_map(pointer, map_corners, grid_size=100)
#         print(f"pointer: [{cell}]")
#         # print(f"Координаты map: [{map_corners}]")
#         return cell,map_corners, annotated_img
#
#     return None, None,None


def test(mapcell1=None,mapcell2=None):
    pass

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


def point_in_polygon(point, polygon):
    x, y = point
    inside = False

    for i in range(len(polygon)):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % len(polygon)]

        if (y1 > y) != (y2 > y):
            cross_x = (x2 - x1) * (y - y1) / (y2 - y1) + x1

            if x < cross_x:
                inside = not inside

    return inside

fn = None
# fn = "./images/Screenshot from 2026-11-19 12-22-22.png"

def map_step(new_coord,random=None):

    pointer_coord, map_corners, annotated_img = map_load_and_return_results(fn)

    # pointer_coord = [68,88]
    # new_coord = [68, 78]

    ang = map_angle_from_to(pointer_coord, new_coord)
    mouse_map = map_calc_ray_from_grid([50,50],ang,map_corners)
    mouse_px = map_to_px(mouse_map, map_corners)
    print(f"Mouse:{mouse_map};{mouse_px}")



    if mouse_px is None:
        return None

    if random:
        mouse_px = map_random(map_corners)

    pyautogui.moveTo(mouse_px[0],mouse_px[1],1)
    pyautogui.click()

    return pointer_coord

import math

def map_find_nearest_checkpoint_index(road=None, current_point=None):
    if not road or current_point is None:
        return None

    i = min(
        range(len(road)),
        key=lambda i: math.dist(road[i], current_point)
    )

    return i

def map_steps1(road=None):
    distance_old = 0
    distance_same_i = 0
    use_random = False

    road_i = 0
    #map_find_nearest_checkpoint_index(road,)

    while road_i < len(road):
        pointer_coord = map_step(road[road_i], use_random)
        distance = map_distance(pointer_coord, road[road_i])
        use_random = False

        if distance is not None and distance <= 2:
            road_i += 1

        if distance is not None and distance_old is not None:
            if abs(distance - distance_old) < 2:
                distance_same_i += 1
            else:
                distance_same_i = 0
                use_random = False

            if distance_same_i >= 3:
                use_random = True
                distance_same_i = 0
        else:
            distance_same_i = 0

        distance_old = distance
        pyautogui.press('space')

import pyautogui


def map_steps(road=None, stuck_limit=3, eps=0.5):
    if not road:
        return

    distance_old = None
    distance_same_i = 0
    use_random = False
    road_i = 0

    while road_i < len(road):
        pointer_coord = map_step(road[road_i], use_random)
        distance = map_distance(pointer_coord, road[road_i])

        # road_i = map_find_nearest_checkpoint_index(road,pointer_coord)
        # if road_i is None:
        #     road_i = 0

        # Если этот шаг делали в случайном режиме — сбрасываем флаг и счётчик,
        # чтобы дать персонажу сдвинуться с места
        if use_random:
            use_random = False
            distance_same_i = 0
            distance_old = distance
            pyautogui.press("space")
            continue

        if distance is not None and distance <= 2:
            road_i += 1
            distance_old = None
            distance_same_i = 0
            pyautogui.press("space")
            continue

        if distance is not None and distance_old is not None:
            if abs(distance - distance_old) <= eps:
                distance_same_i += 1
            else:
                distance_same_i = 0
        else:
            distance_same_i = 0

        if distance_same_i >= stuck_limit:
            use_random = True
            distance_same_i = 0

        distance_old = distance
        pyautogui.press("space")

def test_go():
    road = [
        [67,79],
        [63,79],
        [63,71],
        [74,69],
    ]
    map_steps(road)

from libs.yolomain import main_yolo
YOLO_MODEL = "/opt/albi/best.travel.pt"
def map_get_pointer_coordinates():
    img = f"/home/user/Pictures/Screenshots/Screenshot from 2026-11-29 21-23-21.png"
    # img = grab_screenshot()
    results = main_yolo(img=img, model=YOLO_MODEL ,imgsz=960)

    map_data = get_box_coordinates(results, "map")
    pointer_data = get_box_coordinates(results, "pointer")

    if map_data and pointer_data:
        print("Map:", map_data)
        map_center_in_pixels = map_data["center"]
        map_corners = get_diamond_corners_from_box(map_data["box"])

        # pointer_data={'class': 'pointer', 'confidence': 0.69, 'box': [1273, 386, 1295, 404]}
        pointer_coordinates_on_map = px_to_map(pointer_data["box"][:2], map_corners, grid_size=100)
        print(pointer_coordinates_on_map,map_center_in_pixels)
        return pointer_coordinates_on_map,map_center_in_pixels

##########################
if __name__ == "__main__":
    while True:
        map_get_pointer_coordinates()
