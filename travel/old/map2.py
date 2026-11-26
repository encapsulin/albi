"""Карта Albion: поиск ромба-карты и указателя (YOLO), перевод координат
экран <-> сетка карты и вычисление экранной точки в сторону нужной клетки.

Геометрия:
    corners = [top, right, bottom, left] - вершины ромба на экране (пиксели).
    Сетка карты: начало (0, 0) в нижнем углу, ось X идёт к правому углу,
    ось Y идёт к левому углу, размер GRID_SIZE x GRID_SIZE клеток.
"""

import logging
import math
import time
from functools import lru_cache

import cv2
import mss
import numpy
from ultralytics import YOLO

log = logging.getLogger(__name__)

# --- Настройки модели и сетки ---
MODEL_PATH = "./best.pt"
DEBUG_IMAGE_PATH = "detected_result.jpg"
GRID_SIZE = 100

# --- Параметры луча ---
RAY_ORIGIN_GRID = (75, 75)   # центр верхней четверти ромба
RAY_LENGTH_PX = 200.0

# --- Параметры запуска ---
SOURCE_FILE = ""             # "" -> скриншот экрана через mss, иначе путь к картинке
TARGET_MAPGRID = (50, 50)
LOOP_DELAY_S = 0.1
DEBUG = False                # рисовать отладочные линии и сохранять картинку


# ---------------------------------------------------------------------------
# Геометрия: экран <-> сетка карты
# ---------------------------------------------------------------------------

def _split_corners(corners):
    """[top, right, bottom, left] -> четыре float-вектора."""
    return [numpy.asarray(pt, dtype=float) for pt in corners]


def screenpx_to_mapgrid(cursor_xy, corners, grid_size=GRID_SIZE, clamp=True):
    """Переводит координаты курсора (x, y) в координаты сетки ромба (gx, gy).

    corners: массив/список из 4 точек в порядке [top, right, bottom, left].
    grid_size: количество ячеек по каждой оси (0 .. grid_size - 1).
    clamp: ограничивать ли значения рамками [0, grid_size - 1].
    Возвращает None, если ромб вырожденный.
    """
    _, right, bottom, left = _split_corners(corners)
    p = numpy.asarray(cursor_xy, dtype=float)

    # Базисные векторы из нижнего угла: вправо (X) и влево-вверх (Y).
    # Решаем систему [vx, vy] * [alpha, beta]^T = p - bottom
    basis = numpy.column_stack((right - bottom, left - bottom))
    if abs(numpy.linalg.det(basis)) < 1e-6:
        return None

    alpha, beta = numpy.linalg.solve(basis, p - bottom)
    gx, gy = alpha * grid_size, beta * grid_size

    if clamp:
        gx = numpy.clip(gx, 0, grid_size - 1e-9)
        gy = numpy.clip(gy, 0, grid_size - 1e-9)

    return int(gx), int(gy)


def mapgrid_to_screenpx(grid_xy, corners, grid_size=GRID_SIZE):
    """Переводит координаты сетки (grid_x, grid_y) обратно в пиксели экрана (x, y).

    corners: [top, right, bottom, left].
    """
    _, right, bottom, left = _split_corners(corners)

    alpha = grid_xy[0] / float(grid_size)
    beta = grid_xy[1] / float(grid_size)

    px = bottom + alpha * (right - bottom) + beta * (left - bottom)
    return int(round(px[0])), int(round(px[1]))


def map_angle_from_to(
    start,
    end,
    ref_vec=(-1.0, 0.0),
    degrees=True,
    normalize_360=True,
    invert=True,
):
    """Вычисляет угол между опорным вектором ref_vec и вектором (end - start).

    start, end: точки на сетке карты. None, если любая координата не задана.
    """
    if start is None or end is None:
        return None
    if any(v is None for v in (*start, *end)):
        return None

    vx = float(end[0]) - float(start[0])
    vy = float(end[1]) - float(start[1])

    rx, ry = float(ref_vec[0]), float(ref_vec[1])
    if math.hypot(vx, vy) == 0.0 or math.hypot(rx, ry) == 0.0:
        return 0.0

    dot = rx * vx + ry * vy
    cross = rx * vy - ry * vx
    angle = math.atan2(cross, dot)

    if invert:
        angle = -angle

    if degrees:
        angle = math.degrees(angle)
        if normalize_360:
            angle %= 360.0

    return angle


def ray_screenpx(
    corners,
    angle_deg,
    length=RAY_LENGTH_PX,
    origin_grid=RAY_ORIGIN_GRID,
    grid_size=GRID_SIZE,
    clockwise=True,
):
    """Луч из точки origin_grid. Угол задаётся в плоскости квадрата.

    0° = направление TOP->LEFT, 90° = TOP->RIGHT (при clockwise=False).
    При clockwise=True отсчёт идёт в другую сторону, и 270° идёт параллельно
    ребру TOP->RIGHT.
    corners: [top, right, bottom, left].

    Возвращает ((x0, y0), (x1, y1)) в пикселях экрана или None, если угол
    или углы ромба не заданы / направление не определено.
    """
    if corners is None or len(corners) == 0 or angle_deg is None:
        return None

    top, right, _, left = _split_corners(corners)
    a = left - top    # ось "0°"  (TOP->LEFT)
    b = right - top   # ось "90°" (TOP->RIGHT)

    theta = math.radians(angle_deg)
    s = -1.0 if clockwise else 1.0

    # Поворот в системе координат квадрата, затем перенос на экран
    d = math.cos(theta) * a + s * math.sin(theta) * b
    n = numpy.hypot(d[0], d[1])
    if n == 0.0:
        return None
    d = d / n

    start_pt = mapgrid_to_screenpx(origin_grid, corners, grid_size=grid_size)
    end_pt = (
        int(round(start_pt[0] + d[0] * length)),
        int(round(start_pt[1] + d[1] * length)),
    )
    return start_pt, end_pt


def map_ray_for_direction(pointer_mapgrid, target_mapgrid, corners):
    """Луч на экране в сторону клетки target_mapgrid (или None)."""
    angle = map_angle_from_to(pointer_mapgrid, target_mapgrid)
    log.debug("Угол из %s в %s: %s", pointer_mapgrid, target_mapgrid, angle)
    return ray_screenpx(corners, angle)


def map_get_screenpx_for_direction_mapgrid1_mapgrid2(
    pointer_coordinates_mapgrid, new_coordinates_mapgrid, map_corners
):
    """Экранная точка (x, y) на конце луча в сторону new_coordinates_mapgrid."""
    ray = map_ray_for_direction(
        pointer_coordinates_mapgrid, new_coordinates_mapgrid, map_corners
    )
    return None if ray is None else ray[1]


# ---------------------------------------------------------------------------
# Детекция
# ---------------------------------------------------------------------------

def get_box_coordinates(result, key):
    """Первый бокс с меткой key: {"box", "center", "width", "height"} или None."""
    for box in result.boxes:
        if result.names[int(box.cls[0])] != key:
            continue

        xywh = box.xywh[0].cpu().numpy().astype(int).tolist()
        return {
            "box": box.xyxy[0].cpu().numpy().astype(int).tolist(),
            "center": xywh[:2],
            "width": xywh[2],
            "height": xywh[3],
        }

    return None


def get_diamond_corners_from_box(box):
    """Ромб, вписанный в бокс [x1, y1, x2, y2] -> [top, right, bottom, left]."""
    x1, y1, x2, y2 = box

    top_pt = ((x1 + x2) // 2, y1)
    right_pt = (x2, (y1 + y2) // 2)
    bottom_pt = ((x1 + x2) // 2, y2)
    left_pt = (x1, (y1 + y2) // 2)

    return numpy.array([top_pt, right_pt, bottom_pt, left_pt])


def grab_screenshot(fn="", monitor_index=1):
    """Возвращает изображение в формате BGR (как у cv2.imread).

    fn: путь к файлу. Если пустой или None, делается скриншот через mss.
    monitor_index: 1 = основной монитор, 0 = все мониторы вместе.
    """
    if fn:
        img = cv2.imread(fn)
        if img is None:
            raise FileNotFoundError(f"Не удалось прочитать изображение: {fn}")
        return img

    with mss.MSS() as sct:
        shot = sct.grab(sct.monitors[monitor_index])
    # mss отдаёт BGRA, а модели и cv2 нужен BGR без альфа-канала
    return cv2.cvtColor(numpy.array(shot), cv2.COLOR_BGRA2BGR)


@lru_cache(maxsize=1)
def load_model(path=MODEL_PATH):
    """Модель грузится один раз, а не на каждом кадре."""
    return YOLO(path)


def map_get(fn="", save_debug=True):
    """Находит карту и указатель.

    Возвращает (pointer_cell, map_corners, annotated_img) или (None, None, None),
    если карта или указатель не найдены. pointer_cell может быть None, если
    ромб вырожденный.
    """
    results = load_model()(grab_screenshot(fn), imgsz=640, conf=0.5, verbose=False)
    r = results[0]

    # Изображение с нарисованными детекциями
    annotated_img = r.plot()
    if save_debug:
        cv2.imwrite(DEBUG_IMAGE_PATH, annotated_img)

    map_data = get_box_coordinates(r, "map")
    pointer_data = get_box_coordinates(r, "pointer")
    if not (map_data and pointer_data):
        return None, None, None

    map_corners = get_diamond_corners_from_box(map_data["box"])
    cell = screenpx_to_mapgrid(pointer_data["center"], map_corners, grid_size=GRID_SIZE)
    log.info("Координаты pointer на map: %s", cell)
    log.debug("Углы map [top, right, bottom, left]: %s", map_corners.tolist())
    return cell, map_corners, annotated_img


# ---------------------------------------------------------------------------
# Запуск
# ---------------------------------------------------------------------------

def draw_debug_overlay(img, pointer_mapgrid, target_mapgrid, corners, ray):
    """Красная линия pointer -> цель и зелёный луч направления."""
    pointer_px = mapgrid_to_screenpx(pointer_mapgrid, corners)
    target_px = mapgrid_to_screenpx(target_mapgrid, corners)
    cv2.line(img, pointer_px, target_px, color=(0, 0, 255), thickness=3)

    if ray is not None:
        cv2.line(img, ray[0], ray[1], color=(0, 255, 0), thickness=3)


def run_once(fn="", target_mapgrid=TARGET_MAPGRID, debug=False):
    """Один кадр: детекция -> экранная точка в сторону target_mapgrid.

    Возвращает (x, y) в пикселях экрана или None, если карта/указатель не найдены.
    """
    pointer, corners, annotated_img = map_get(fn, save_debug=debug)
    if pointer is None or corners is None:
        log.warning("map или pointer не найдены")
        return None

    ray = map_ray_for_direction(pointer, target_mapgrid, corners)
    if debug:
        draw_debug_overlay(annotated_img, pointer, target_mapgrid, corners, ray)
        cv2.imwrite(DEBUG_IMAGE_PATH, annotated_img)

    return None if ray is None else ray[1]


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        while True:
            print(run_once(SOURCE_FILE, TARGET_MAPGRID, debug=DEBUG))
            time.sleep(LOOP_DELAY_S)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()