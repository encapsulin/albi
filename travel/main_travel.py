import time
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pyautogui
from travel.maplib import *

from libs.get_box_coordinates import *

# result = [
#     {'class': 'map', 'confidence': 0.93, 'box': [761, 78, 1756, 765]},
#     {'class': 'pointer', 'confidence': 0.69, 'box': [1273, 386, 1295, 404]}
# ]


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
YOLO_MODEL = "/opt/albi/best_travel.pt"
def map_get_all_details():
    # img = "./Screenshot from 2026-11-29 21-23-21.png"
    img = grab_screenshot()

    results = main_yolo(
        img=img,
        model=YOLO_MODEL,
        imgsz=960
    )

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
    result = {"map":{},"pointer":{}}

    result["map"] = get_box_coordinates(results, "map")
    if result["map"]:
        # print("Map:", map_data)
        map_corners = get_diamond_corners_from_box(result["map"]["box"])
        result["map"]["corners"] = map_corners

    result["pointer"] = get_box_coordinates(results, "pointer")

    if result["map"] and result["pointer"]:
        result["pointer"]["xy"] = px_to_map(
            result["pointer"]["box"][:2],
            result["map"]["corners"],
            grid_size=100
        )

    print(result["map"])
    print(result["pointer"])
    return result

def map_travel2(road):
    checkpoint = road[0]
    while checkpoint is not None:
        map_details = map_get_all_details()
        if map_details["pointer"] is None:
            time.sleep(0.1)
            continue

        checkpoint = map_find_next_checkpoint(road, map_details["pointer"]["xy"])
        if not checkpoint:
            return

        ang = map_angle_from_to( map_details["pointer"]["xy"], checkpoint)
        mouse_map = map_calc_ray_from_grid(ang)

        if map_distance(map_details["pointer"]["xy"], checkpoint) <= 3:
            p = map_details["pointer"]["xy"]
            e = map_calc_ray_from_grid(ang)
            mouse_map = ((p[0] + e[0]) / 2, (p[1] + e[1]) / 2)

        mouse_px = map_to_px(mouse_map, map_details["map"]["corners"])
        print(f"Mouse:{mouse_map};{mouse_px}")
        pyautogui.moveTo(mouse_px[0],mouse_px[1],1)
        pyautogui.click()

def get_screen_center(img):
    height, width = img.shape[:2]
    return (width // 2, height // 2)

def get_mouse_angle(center_x, center_y, mouse_x, mouse_y):
    dx = mouse_x - center_x
    dy = mouse_y - center_y

    angle = round(math.degrees(math.atan2(dx, -dy))) %360
    # print(angle, flush=True)
    return angle

def get_screen_mouse_angle_dist():
    img = grab_screenshot()
    center_x, center_y = get_screen_center(img)

    mouse_x, mouse_y = pyautogui.position()

    angle = get_mouse_angle(
        center_x, center_y,
        mouse_x, mouse_y
    )

    distance = math.hypot(
        mouse_x - center_x,
        mouse_y - center_y
    ) / center_y

    distance = round(distance, 3)

    print(f"({angle}, {distance}),", flush=True)
    return (angle, distance)

def set_screen_mouse_angle_dist(angle_dist, params_screen):
    if angle_dist is None:
        return None

    # img = grab_screenshot()
    # height, width = img.shape[:2]
    x = params_screen['xywh']['x']
    y = params_screen['xywh']['y']
    width = params_screen['xywh']['w']
    height = params_screen['xywh']['h']

    center_x, center_y = params_screen['center']

    angle, distance = angle_dist

    # Convert normalized distance to pixels
    distance_px = distance * (height / 2)

    # Convert angle to radians (0 = North, clockwise)
    rad = math.radians(angle % 360)

    dx = distance_px * math.sin(rad)
    dy = -distance_px * math.cos(rad)

    # Calculate target coordinates
    mouse_x = int((center_x + dx))
    mouse_y = int((center_y + dy))

    # Clamp coordinates to screen boundaries
    # mouse_x = max(0, min(mouse_x, width - 1))
    # mouse_y = max(0, min(mouse_y, height - 1))

    pyautogui.moveTo(mouse_x, mouse_y, duration=0.1)

    # time.sleep(0.1)
    print(
        f"({angle % 360}, {distance}) -> "
        f"mouse({mouse_x}, {mouse_y})",
        flush=True
    )

    return mouse_x, mouse_y

def travel(road):
    #pyautogui.press('space')
    img,params = grab_screenshot()
    # config = my_config_read()
    # params = {}
    # params['xywh'] = config["window"]
    for angle_distance_key in road:
        if isinstance(angle_distance_key, str):
            pyautogui.press(angle_distance_key)
            time.sleep(1)
        else:
            angle, distance = angle_distance_key
            set_screen_mouse_angle_dist((angle,distance),params)
            pyautogui.rightClick()
            time.sleep(1.75)
    pyautogui.press('space')

#     print("go_birchcopse")[(125, 1), (60, 0.9), (45, 0.9),(50 , 0.9),(45 , 0.9),(0,0)#exit from lymhurst
#     print("go_farm_point1")
#         (51, 0.8),(62, 0.8),(55, 0.8),(60, 0.8 ),(80, 0.75),(135, 0.9),(135,  0.9) , (135,  0.9),(140,  0.9),(140,  0.9),(140 , 0.9)
#     print("go_farm_point2") road = [(165, 0.8),(165, 0.8),(165, 0.8),(165, 0.8),(165, 0.8),(140, 0.8),(140, 0.8),(150, 0.5)]
# road = [(140,0.7),(150,0.7),(160 ,0.7),#(140 ,0.7)#(225,0.8),#(225,0.8)#,(225,0.8)]
# print("go_farm_point3")  road = [(160, 0.8),(160,  0.8) , (160,  0.8) ,# (160,  0.8),(90, 0.9),(90, 0.9),(10, 0.8),#(80, 0.9),
# def go_market():#     # road = [(250, 0.6), (245, 0.8), (248, 0.8 ), (315, 0.25), (335, 0.6), (335, 0.6), (0, 0)]
# def go_market_out():  road = [ (295, 1),(295,1), (295,1),(0, 0),]


def go_home(param=None):
    print("go_home()")
    center = (1200, 400)
    pyautogui.moveTo(center[0],center[1],1)
    pyautogui.rightClick()
    pyautogui.press('a')
    time.sleep(5)
    pyautogui.press('r')
    time.sleep(20)


from libs.my_config import my_config_read
def go(where):
    config = my_config_read()
    road = config[where]
    travel(road)

def test_go_south():
    road = [
          [135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9]
        , [135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9]
        , [135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9],[135,0.9]
    ]
    travel(road)
    pass

def test_go_north():
    road = [
          [315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9]
        , [315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9]
        , [315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9],[315,0.9]
    ]
    travel(road)
    pass

def test_go_left():
    road = [
          [270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9]
        , [270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9]
        , [270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9],[270,0.9]
    ]
    travel(road)

##########################
if __name__ == "__main__":
    if len(sys.argv) > 1:
        param = None
        if len(sys.argv) > 2:
            param = sys.argv[2]
        globals()[sys.argv[1]](param)
    else:
        # go("road_farm")
        # go("road_market")
        # go_home()
        # go_farm _point2_3()
        # test()
        # test_go_left()
        # go("birchcopse_farm_point1")
        go("road_stagborne_fox")
        # test_go_south()
        pass


