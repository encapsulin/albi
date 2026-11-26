import cv2
import numpy as np

fn = "screen_16-00-11.png"
# fn = 'screen_17-11-38.png'
img = cv2.imread(fn)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# Более узкий и точный диапазон ТОЛЬКО для розоватой листвы (исключаем коричневые стволы и тусклые скалы)
# H: оттенок (розово-фиолетовый), S: насыщенность (повыше, чтобы убрать серые камни), V: яркость
lower_bound = np.array([140, 60, 60])
upper_bound = np.array([175, 255, 255])

mask = cv2.inRange(hsv, lower_bound, upper_bound)

# Морфология для объединения листьев в кроны и удаления шума
kernel = np.ones((5, 5), np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

# ЗАЩИТА: Принудительно закрашиваем черным центр экрана (где персонаж, бык и повозка),
# так как они портят результат в центре
h, w = mask.shape
center_box_x1, center_box_y1 = int(w * 0.35), int(h * 0.3)
center_box_x2, center_box_y2 = int(w * 0.65), int(h * 0.7)
mask[center_box_y1:center_box_y2, center_box_x1:center_box_x2] = 0

# Применяем маску
result = cv2.bitwise_and(img, img, mask=mask)
cv2.imwrite('strict_result.png', result)
print("Готово! Проверьте strict_result.png")