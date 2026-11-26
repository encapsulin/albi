import cv2
import numpy as np

img = cv2.imread(
    "/lib/maps/yolo/pointer/data/images/Screenshot"
    " from 2026-11-19 11-00-22.png"
)  #[cite: 2]

# 1. Опционально: обрезаем по правой части экрана (окно игры), чтобы не цеплять IDE слева
h, w = img.shape[:2]
x_offset = int(w * 0.3)
roi = img[:, x_offset:]

# 2. Переводим в HSV и выделяем область карты (подстройте пороги под прозрачность/освещение)
hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
# Темноватая/приглушенная область карты (низкая яркость V и умеренная насыщенность S)
mask = cv2.inRange(hsv, (0, 0, 20), (180, 140, 145))

# Замыкаем разрывы внутри карты (текст, иконки, полупрозрачность)
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=3)

contours, _ = cv2.findContours(
    mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
)

if contours:
  # Берём самый крупный контур (карта)
  cnt = max(contours, key=cv2.contourArea)
  hull = cv2.convexHull(cnt).reshape(-1, 2)

  # Находим 4 угла ромба по экстремумам линейных комбинаций (x, y):
  # top (верхний), right (правый), bottom (нижний), left (левый)
  top_pt = hull[np.argmin(hull[:, 1])]
  bottom_pt = hull[np.argmax(hull[:, 1])]
  left_pt = hull[np.argmin(hull[:, 0])]
  right_pt = hull[np.argmax(hull[:, 0])]

  # Возвращаем смещение x_offset обратно к координатам полного скриншота
  corners = (
      np.array([top_pt, right_pt, bottom_pt, left_pt]) + np.array([x_offset, 0])
  )

  print("4 угла ромба [top, right, bottom, left]:\n", corners)

  # Проверка: отрисуем точки и контур на копии исходника
  vis = img.copy()
  cv2.polylines(vis, [corners], isClosed=True, color=(0, 255, 0), thickness=3)
  for idx, (px, py) in enumerate(corners):
    cv2.circle(vis, (int(px), int(py)), 8, (0, 0, 255), -1)
    cv2.putText(
        vis,
        str(idx),
        (int(px) + 10, int(py)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2,
    )

  cv2.imwrite("debug_corners.png", vis)