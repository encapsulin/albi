import cv2
import numpy as np
from ultralytics import SAM

# 1. Загружаем модель MobileSAM (веса скачаются автоматически при первом запуске)
model = SAM("mobile_sam.pt")

image_path = "screen_16-09-28.png"

img = cv2.imread(image_path)

# 2. Подготавливаем рамки (bbox) в формате [x1, y1, x2, y2]
# Если у вас формат [x, y, w, h] из словаря, конвертируем его:
# x1 = x, y1 = y, x2 = x + w, y2 = y + h
boxes = [
    [600, 2, 1200, 400],  # Пример для дерева id=3
    # [500,1,1000, 700],
    # Сюда можно добавить координаты других деревьев из вашего цикла
]

# 3. Делаем предсказание
results = model.predict(image_path, bboxes=boxes)

# 4. Как использовать results:
res = results[0]

if res.masks is not None:
    # res.masks.data — это PyTorch тензор с формой [N, H, W], где N — количество масок
    masks_tensor = res.masks.data

    # Переводим тензор в NumPy массив
    masks_np = masks_tensor.cpu().numpy()  # значения от 0.0 до 1.0

    # Создаем пустую общую маску размером с исходное изображение
    combined_mask = np.zeros(img.shape[:2], dtype=np.uint8)

    # Проходим по всем полученным маскам и объединяем их
    for mask in masks_np:
        # Приводим к типу uint8 (0 и 255)
        binary_mask = (mask * 255).astype(np.uint8)

        # Если масок несколько, объединяем через логическое ИЛИ
        combined_mask = cv2.bitwise_or(combined_mask, binary_mask)

    # 5. Применяем итоговую маску к картинке (всё вне маски станет черным)
    result_img = cv2.bitwise_and(img, img, mask=combined_mask)

    # Сохраняем результат
    cv2.imwrite(image_path+"mobilesam.png", result_img)
    print("Готово! Деревья успешно выделены с помощью MobileSAM.")
else:
    print("MobileSAM не смогла построить маски для указанных координат.")