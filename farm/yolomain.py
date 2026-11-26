from ultralytics import YOLO
import time
import json
import os

# Загружаем вашу обученную модель (укажите реальный путь к весам best.pt)
fn="/home/user/Desktop/dev/workspace.py/PythonProject3/find/git/farm/best.pt"
model=YOLO(fn)
#model = YOLO("/home/user/Desktop/dev/workspace.py/PythonProject3/find/lib/yolo/runs/detect/train-12/weights/best.pt")

# Загружаем модель (желательно экспортированную в TensorRT или ONNX для еще большей скорости)
#model = YOLO("yolov8n.pt")

def results_gather(data, coords):
    """Добавляет координаты одного бокса [x1, y1, x2, y2] в общий список data."""
    data.append([int(round(v)) for v in coords])  # целые пиксели, как в print
    return data


# def main2(fn):
#     print(f"main({fn})")
#     # Запускаем предсказание на новом изображении
#     # save=True автоматически сохранит результат в папку runs/detect/predict/
#     results = model(fn, save=True, conf=0.5,exist_ok=True)
#
#     all_coords = []  # координаты всех найденных боксов
#
#     # Вывод информации об обнаруженных объектах в консоль
#     for r in results:
#         boxes = r.boxes  # Блоки с координатами
#         print(f"Найдено объектов: {len(boxes)}")
#         for box in boxes:
#             cls_id = int(box.cls[0])  # ID класса
#             conf = float(box.conf[0])  # Уверенность модели (confidence)
#             class_name = model.names[cls_id]  # Название класса
#             x1, y1, x2, y2 = box.xyxy[0].tolist()  # координаты в пикселях: левый верх и правый низ
#
#             print(f"Класс: {class_name}, Уверенность: {conf:.2f}", end=" ")
#             print(f"координаты: x1={x1:.0f} y1={y1:.0f} x2={x2:.0f} y2={y2:.0f}")
#             results_gather(all_coords, [x1, y1, x2, y2])
#
#     # return all_coords
#     if not all_coords:  # ничего не найдено
#         return None
#     # return get_bottom_center(all_coords[0])
#     return all_coords

def main(fn):
    print(f"main({fn})")
    # Запускаем предсказание на новом изображении
    results = model(fn, save=True, conf=0.5, exist_ok=True)

    # saved_path = results[0].save_dir / results[0].path.split("/")[-1]
    saved_path = os.path.join(
        str(results[0].save_dir),
        results[0].path.split("/")[-1]
    )
    print(f"Результат сохранён: {saved_path}")

    detections = []  # Список для хранения объектов в формате JSON-массива

    # Вывод информации об обнаруженных объектах в консоль
    for r in results:
        boxes = r.boxes  # Блоки с координатами
        print(f"Найдено объектов: {len(boxes)}")
        for box in boxes:
            cls_id = int(box.cls[0])  # ID класса
            conf = float(box.conf[0])  # Уверенность модели (confidence)
            class_name = model.names[cls_id]  # Название класса
            x1, y1, x2, y2 = box.xyxy[0].tolist()  # координаты в пикселях

            # Превращаем координаты в целые числа для box [x1, y1, x2, y2]
            box_coords = [int(round(v)) for v in [x1, y1, x2, y2]]

            print(f"Класс: {class_name}, Уверенность: {conf:.2f}, координаты: x1={box_coords[0]} y1={box_coords[1]} x2={box_coords[2]} y2={box_coords[3]}")

            # Формируем объект и добавляем в общий список
            detections.append({
                "class": class_name,
                "confidence": round(conf, 2),
                "box": box_coords
            })

    if not detections:
        return []

    print("detections:")
    print(detections)
    return detections

if __name__ == "__main__":
    cnt = 1
    fn = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/app/img/chestnut/screen_16-49-04.png"

    while cnt > 0:
        cnt = cnt - 1
        # time.sleep(1)
        res = main(fn)
        print(res)

