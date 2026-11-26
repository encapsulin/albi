import cv2
import numpy as np

# 1. Загружаем изображение
image_path = '../SAM/screen_17-11-38.png'
# image_path = 'screen_16-00-11.png'
img = cv2.imread(image_path)
original_shape = img.shape

# 2. Подготавливаем данные для K-Means (превращаем картинку в список пикселей)
pixel_values = img.reshape((-1, 3))
pixel_values = np.float32(pixel_values)

# 3. Настраиваем K-Means кластеризацию
# k=4 выделяет основные группы цветов (трава/земля, горы, деревья, интерфейс)
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
k = 4
_, labels, centers = cv2.kmeans(pixel_values, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)

# 4. Находим кластер, который занимает больше всего места (>50% площади)
labels = labels.flatten()
counts = np.bincount(labels)
dominant_cluster = np.argmax(counts)

dominant_percentage = (counts[dominant_cluster] / len(labels)) * 100
print(f"Доминирующий фон занимает: {dominant_percentage:.2f}% экрана.")

# 5. Создаем маску: фоновый кластер закрашиваем черным (0), остальное оставляем (255)
mask = np.ones(labels.shape, dtype=np.uint8) * 255
mask[labels == dominant_cluster] = 0
mask = mask.reshape(original_shape[:2])

# 6. Убираем мелкий визуальный шум с помощью морфологии
# kernel = np.ones((5, 5), np.uint8)
# mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
# mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

# 7. Применяем итоговую маску к изображению
result = cv2.bitwise_and(img, img, mask=mask)

# Сохраняем результат
cv2.imwrite(image_path+'bgr_off.png', result)
print("Готово! Фон успешно удален.")