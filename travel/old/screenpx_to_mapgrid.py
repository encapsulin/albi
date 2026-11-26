import numpy as np


def screenpx_to_mapgrid(cursor_xy, corners, grid_size=10, clamp=True):
  """Переводит координаты курсора (x, y) в координаты сетки ромба (gx, gy).

  corners: массив/список из 4 точек в порядке [top, right, bottom, left].
  grid_size: количество ячеек по каждой оси (по умолчанию 10 -> от 0 до 9).
  clamp: ограничивать ли значения рамками [0, grid_size - 1].
  """
  top, right, bottom, left = [np.array(pt, dtype=float) for pt in corners]
  p = np.array(cursor_xy, dtype=float)

  # Базисные векторы из нижнего угла: вправо (X) и влево-вверх (Y)
  vx = right - bottom
  vy = left - bottom
  dp = p - bottom

  # Решаем систему [vx, vy] * [alpha, beta]^T = dp
  # Матрица столбцов [vx_x, vy_x; vx_y, vy_y]
  basis = np.column_stack((vx, vy))
  det = np.linalg.det(basis)
  if abs(det) < 1e-6:
    return None

  alpha, beta = np.linalg.solve(basis, dp)

  gx = alpha * grid_size
  gy = beta * grid_size

  if clamp:
    gx = np.clip(gx, 0, grid_size - 1e-9)
    gy = np.clip(gy, 0, grid_size - 1e-9)

  return int(gx), int(gy)