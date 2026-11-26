import cv2
import numpy as np

fn='screen_16-00-11.png'
fn='screen_17-11-38.png'
# Загружаем изображение
img = cv2.imread(fn)

# Переводим в HSV
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# Примерные диапазоны для розово-красноватой листвы деревьев (нужно будет точнее подогнать под ваши скриншоты)
lower_bound = np.array([140, 50, 50])   # Нижний порог оттенка, насыщенности, яркости
upper_bound = np.array([180, 255, 255]) # Верхний порог

# Создаем маску
mask = cv2.inRange(hsv, lower_bound, upper_bound)

# Опционально: убираем мелкий шум морфологией
kernel = np.ones((3,3), np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

# Применяем маску к оригинальному изображению (фон станет черным)
result = cv2.bitwise_and(img, img, mask=mask)

cv2.imwrite(fn+'result.png', result)