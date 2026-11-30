import cv2
import mss
import numpy

from travel.maplib import *
from libs.my_screen import *


# def grab_screenshot(fn="", monitor_index=1):
#     """Возвращает изображение в формате BGR (как у cv2.imread).
#
#     fn: путь к файлу. Если пустой или None, делается скриншот через mss.
#     monitor_index: 1 = основной монитор, 0 = все мониторы вместе.
#     """
#     if fn:
#         img = cv2.imread(fn)
#         if img is None:
#             raise FileNotFoundError(f"Не удалось прочитать изображение: {fn}")
#         return img
#
#     with mss.MSS() as sct:
#         shot = sct.grab(sct.monitors[monitor_index])
#     # mss отдаёт BGRA, а модели и cv2 нужен BGR без альфа-канала
#     return cv2.cvtColor(numpy.array(shot), cv2.COLOR_BGRA2BGR)

# Map: {'box': [781, 261, 1762, 970], 'center': [1271, 615], 'width': 980, 'height': 708}
# Diamond corners [top, right, bottom, left]: [[1271  261]
#  [1762  615]
#  [1271  970]
#  [ 781  615]]
map_corners = [
    [1271, 261],
    [1762, 615],
    [1271, 970],
    [781, 615]]


def test():
    img = grab_screenshot("detected_result.jpg")
    point1_map = [50,50]
    point2_map = [0,50]

    point1_px = map_to_px(point1_map, map_corners)
    point2_px = map_to_px(point2_map, map_corners)
    cv2.line(img, point1_px, point2_px, color=(0, 255, 0), thickness=2)

    angle = map_angle_from_to(point1_map,point2_map)
    print(angle)

    point_character_map = [87,87]
    point_ray_map = map_calc_ray_from_grid(point_character_map, angle, map_corners)
    cv2.line(img,
             map_to_px(point_character_map, map_corners),
             map_to_px(point_ray_map, map_corners), color=(0, 0, 255), thickness=2)


    cv2.imwrite("detected_result.out.jpg", img)
    # Map: {'box': [781, 261, 1762, 970], 'center': [1271, 615], 'width': 980, 'height': 708}
    # Diamond
    # corners[top, right, bottom, left]: [[1271  261]
    #                                     [1762  615]
    # [1271
    # 970]
    # [781  615]]

if __name__ == "__main__":
    test()
