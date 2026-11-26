import cv2
import numpy as np
from ultralytics import SAM


def get_lowest_point(combined_mask: np.ndarray) -> tuple[int, int] | None:
    """Находит самую нижнюю точку (x, y) объекта по бинарной маске."""
    non_zero_points = cv2.findNonZero(combined_mask)

    if non_zero_points is not None:
        # Приводим к единому формату (N, 2), где столбцы — это [x, y]
        points = non_zero_points.reshape(-1, 2)

        # Самая нижняя координата Y (максимальное значение по вертикали)
        lowest_y = int(np.max(points[:, 1]))

        # Находим все точки на этой нижней линии и берем среднюю по X для стабильности
        lowest_points = points[points[:, 1] == lowest_y]
        center_x = int(np.mean(lowest_points[:, 0]))

        print(f"get_lowest_point: x={center_x}, y={lowest_y}")
        return (center_x, lowest_y)

    return None

def main(image_path,boxes):
    # 1. Загружаем модель MobileSAM (веса скачаются автоматически при первом запуске)
    model = SAM("mobile_sam.pt")

    img = cv2.imread(image_path)

    # 2. Подготавливаем рамки (bbox) в формате [x1, y1, x2, y2]
    # Если у вас формат [x, y, w, h] из словаря, конвертируем его:
    # x1 = x, y1 = y, x2 = x + w, y2 = y + h
    # boxes = [
    #     box,  # Пример для дерева id=3
    #     # [500,1,1000, 700],
    #     # Сюда можно добавить координаты других деревьев из вашего цикла
    # ]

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

        # 4. Получаем самую нижнюю точку с помощью вынесенной функции
        lowest_point = get_lowest_point(combined_mask)
        if lowest_point:
            cx, cy = lowest_point
            cv2.circle(img, (cx, cy), 50, (0, 0, 255), 1)  # Красная точка

        # 5. Применяем итоговую маску к картинке (всё вне маски станет черным)
        result_img = cv2.bitwise_and(img, img, mask=combined_mask)

        # Сохраняем результат
        cv2.imwrite(image_path+"sam.png", result_img)
        print("Готово! Деревья успешно выделены с помощью MobileSAM.")
        return lowest_point

    else:
        print("MobileSAM не смогла построить маски для указанных координат.")




if __name__ == "__main__":
    fn = "screen_17-11-38.png"
    fn = "screen_16-00-11.png"
    boxes=[
        [400, 20, 600,200],
        # [900, 200, 1200, 700]
        ]
    bottom_point = main(fn,boxes)
    print(bottom_point)