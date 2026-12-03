import math
import numpy

def map_angle_from_to(
    start,
    end,
    ref_vec=(-1.0, 0.0),
    degrees=True,
    normalize_360=True,
    invert=True,
):
  """Вычисляет угол между опорным вектором ref_vec и вектором (end - start)."""
  if start is None or end is None:
    return None
  if start[0] is None or start[1] is None or end[0] is None or end[1] is None:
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

  print(f"Угол из {start} в {end}: {angle:.2f}°")
  return angle

def map_angle_from_to2(
    start,
    end):
    x1,y1 = start
    x2,y2 = end

    dx = x2 - x1
    dy = y2 - y1

    angle_deg = math.degrees(math.atan2(dy, dx))  # -66.80...
    angle_360 = angle_deg % 360  # 293.20...
    azimuth_deg = math.degrees(math.atan2(dx, dy)) % 360  # 156.80...

    print(f"map_angle_from_to({start},{end}): {angle_360}")
    return angle_360

def map_distance(mapgrid1, mapgrid2):
    """Расстояние между двумя точками на сетке карты (в клетках).

    Сетка квадратная, ромб на экране является её проекцией, поэтому
    считаем евклидово расстояние по клеткам, а не по пикселям.
    Возвращает None, если любая точка не задана.
    """
    if mapgrid1 is None or mapgrid2 is None:
        return None
    if any(v is None for v in (*mapgrid1, *mapgrid2)):
        return None
    result = math.hypot(mapgrid2[0] - mapgrid1[0], mapgrid2[1] - mapgrid1[1])
    print(f"map_distance():{result}")
    return result

def map_to_px(grid_xy, corners, grid_size=100):
    print(f"map_to_px({grid_xy})")
    """Переводит координаты сетки (grid_x, grid_y) обратно в пиксели экрана (x, y).
    
    corners: [top, right, bottom, left].
    """
    if corners is None:
      return

    _, right, bottom, left = [numpy.array(pt, dtype=float) for pt in corners]

    alpha = grid_xy[0] / float(grid_size)
    beta = grid_xy[1] / float(grid_size)

    px = bottom + alpha * (right - bottom) + beta * (left - bottom)
    return int(round(px[0])), int(round(px[1]))

def px_to_map(cursor_xy, corners, grid_size=10, clamp=True):
  """Переводит координаты курсора (x, y) в координаты сетки ромба (gx, gy).

  corners: массив/список из 4 точек в порядке [top, right, bottom, left].
  grid_size: количество ячеек по каждой оси (по умолчанию 10 -> от 0 до 9).
  clamp: ограничивать ли значения рамками [0, grid_size - 1].
  """
  top, right, bottom, left = [numpy.array(pt, dtype=float) for pt in corners]
  p = numpy.array(cursor_xy, dtype=float)

  # Базисные векторы из нижнего угла: вправо (X) и влево-вверх (Y)
  vx = right - bottom
  vy = left - bottom
  dp = p - bottom

  # Решаем систему [vx, vy] * [alpha, beta]^T = dp
  # Матрица столбцов [vx_x, vy_x; vx_y, vy_y]
  basis = numpy.column_stack((vx, vy))
  det = numpy.linalg.det(basis)
  if abs(det) < 1e-6:
    return None

  alpha, beta = numpy.linalg.solve(basis, dp)

  gx = alpha * grid_size
  gy = beta * grid_size

  if clamp:
    gx = numpy.clip(gx, 0, grid_size - 1e-9)
    gy = numpy.clip(gy, 0, grid_size - 1e-9)

  return int(gx), int(gy)

def get_diamond_corners_from_box(box):
    x1, y1, x2, y2 = box

    top_pt = ((x1 + x2) // 2, y1)
    right_pt = (x2, (y1 + y2) // 2)
    bottom_pt = ((x1 + x2) // 2, y2)
    left_pt = (x1, (y1 + y2) // 2)

    # return numpy.array([top_pt, right_pt, bottom_pt, left_pt])
    return [top_pt, right_pt, bottom_pt, left_pt]


import math


def map_calc_ray_from_grid1(angle, map_size=100):
    point_character_map = (map_size/2,map_size/2)
    print(f"map_calc_ray_from_grid({point_character_map},{angle})")
    """
    angle:
        0°   = влево
        90°  = вверх
        180° = вправо
        270° = вниз
    """

    if angle is None:
        return None

    rad = math.radians(angle)

    dx = -math.cos(rad)
    dy = math.sin(rad)

    distances = []
    x, y = point_character_map

    if dx > 0:
        distances.append((map_size - x) / dx)
    elif dx < 0:
        distances.append((0 - x) / dx)

    if dy > 0:
        distances.append((map_size - y) / dy)
    elif dy < 0:
        distances.append((0 - y) / dy)

    t = min(d for d in distances if d >= 0)

    end_x = x + t * dx
    end_y = y + t * dy

    return [round(end_x, 3), round(end_y, 3)]

def map_calc_ray_from_grid(
    angle,
    center=(50.0, 50.0),
    radius=50.0,
):
    print(f"map_calc_ray_from_grid({angle})")
    """
    Находит точку пересечения луча из point_character_map под углом angle
    с окружностью (center, radius).

    angle:
        0°   = влево
        90°  = вверх
        180° = вправо
        270° = вниз
    """
    point_character_map = center
    if angle is None or point_character_map is None:
        return None

    rad = math.radians(angle)
    dx = -math.cos(rad)
    dy = math.sin(rad)

    x0, y0 = float(point_character_map[0]), float(point_character_map[1])
    cx, cy = float(center[0]), float(center[1])
    r = float(radius)

    fx = x0 - cx
    fy = y0 - cy

    b = fx * dx + fy * dy
    c = (fx * fx + fy * fy) - r * r

    discriminant = b * b - c
    if discriminant < 0:
        return None

    sqrt_d = math.sqrt(discriminant)
    t1 = -b - sqrt_d
    t2 = -b + sqrt_d

    # Выбираем ближайшее пересечение в направлении луча (t >= 0)
    candidates = [t for t in (t1, t2) if t >= 0.0]
    if not candidates:
        return None

    t = min(candidates)
    end_x = x0 + t * dx
    end_y = y0 + t * dy

    result = [round(end_x, 3), round(end_y, 3)]
    print(result)
    return result

def test1():
    map_angle_from_to([50, 50],[0, 50])
    map_angle_from_to([50, 50],[50, 100])
    map_angle_from_to([50, 50],[100, 100])
    map_angle_from_to([50, 50],[100, 50])
    map_angle_from_to([50, 50],[100, 0])
    map_angle_from_to([50, 50],[50, 0])
    map_angle_from_to([50, 50],[0, 0])

    map_angle_from_to([68, 88],[68, 78])

# console output:
# Угол из [50, 50] в [0, 50]: 0.00°
# Угол из [50, 50] в [50, 100]: 90.00°
# Угол из [50, 50] в [100, 100]: 135.00°
# Угол из [50, 50] в [100, 50]: 180.00°
# Угол из [50, 50] в [100, 0]: 225.00°
# Угол из [50, 50] в [50, 0]: 270.00°
# Угол из [50, 50] в [0, 0]: 315.00°
# Угол из [68, 88] в [68, 78]: 270.00°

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


# road — упорядоченный список точек маршрута [(x, y),()...].
# current_point — текущее положение объекта на карте (x, y).
# Объект может появиться в любой точке маршрута.
# Движение всегда происходит вперёд по маршруту.
# Предыдущего индекса нет.
def map_find_next_checkpoint(
    road=None,
    current_point=None,
    final_diff=1.0,
    reach_radius=1.0,
):
    print(f"road:{road}")
    print(f"current_point:{current_point}")
    if not road or current_point is None:
        return None

    # Объект уже достиг конечной точки
    if math.dist(current_point, road[-1]) <= final_diff:
        return None

    if len(road) == 1:
        return None

    px, py = current_point

    def distance_to_segment(a, b):
        ax, ay = a
        bx, by = b

        dx = bx - ax
        dy = by - ay

        length_sq = dx * dx + dy * dy
        if length_sq == 0:
            return math.dist(current_point, a)

        t = ((px - ax) * dx + (py - ay) * dy) / length_sq
        t = max(0.0, min(1.0, t))

        projection = (ax + t * dx, ay + t * dy)
        return math.dist(current_point, projection)

    nearest_segment_index = min(
        range(len(road) - 1),
        key=lambda i: (distance_to_segment(road[i], road[i + 1]), -i),
    )

    next_index = nearest_segment_index + 1

    # Пропускаем все точки, которые уже находятся в пределах reach_radius
    while next_index < len(road) - 1 and math.dist(current_point, road[next_index]) <= reach_radius:
        next_index += 1

    # Если даже последняя точка попала в reach_radius / final_diff — маршрут завершён
    if next_index == len(road) - 1 and math.dist(current_point, road[next_index]) <= max(reach_radius, final_diff):
        return None

    next_pt = road[next_index]
    print(f"next checkpoint:{next_pt}")
    return next_pt

def test():
    road = [(58, 52), (56, 51), (54, 51), (54, 52)]
    current = (58,51)
    map_find_next_checkpoint(road, current)

def test2():
    map_calc_ray_from_grid(0)
    map_calc_ray_from_grid(45)
    map_calc_ray_from_grid(90)
    map_calc_ray_from_grid(180)
    # map_calc_ray_from_grid(270)


if __name__ == "__main__":
    test2()

