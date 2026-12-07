from ultralytics import YOLO
import time
import json
import os
import cv2
# from screenlib import grab_screenshot


def results_gather(data, coords):
    """Добавляет координаты одного бокса [x1, y1, x2, y2] в общий список data."""
    data.append([int(round(v)) for v in coords])  # целые пиксели, как в print
    return data


# Загружаем вашу обученную модель (укажите реальный путь к весам best.pt)
# fn="/home/user/Desktop/dev/workspace.py/PythonProject3/find/git/farm/best.pt"
# model=YOLO(fn)

# Загружаем модель (желательно экспортированную в TensorRT или ONNX для еще большей скорости)
#model = YOLO("yolov8n.pt")
from functools import lru_cache
@lru_cache(maxsize=1)
def load_model(path):
    """Модель грузится один раз, а не на каждом кадре."""
    return YOLO(path)

def calc_center_x1y1x2y2(box):
    x1, y1, x2, y2 = box
    return (round((x1 + x2) / 2), round((y1 + y2) / 2))

def calc_center_xywh(box):
    x1, y1, w, h = box
    return (round(x1 + w / 2), round(y1 + h / 2))

from datetime import datetime
from libs.my_img import img_save

def main_yolo(img="", model="", imgsz=640):
    print(f"main_yolo(model={model})")
    # Запускаем предсказание на новом изображении

    model = load_model(model)

    results = model(img, imgsz=imgsz, conf=0.5, verbose=False, save=False, exist_ok=True)

    # if DEBUG:
    #     day = datetime.now().strftime("%Y%m%d")
    #     time = datetime.now().strftime("%H%M%S.%f")
    #     time_H = datetime.now().strftime("%H")
    #     output_path = f"log/{day}/{time_H}/{time}.predict.jpg"
    #     os.makedirs(os.path.dirname(output_path), exist_ok=True)
    #     result_img = results[0].plot()
    #     cv2.imwrite(output_path, result_img)
    #     print(f"Predict: {output_path}")
    img_save(results[0].plot(),"predict.jpg")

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
                "box": box_coords,
                "center": calc_center_x1y1x2y2(box_coords)
            })

    if not detections:
        return []

    print("detections:")
    print(detections)
    return detections

if __name__ == "__main__":
    cnt = 0
    fn = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/yolo/screen/birch/223400.097241.screen.jpg"
    # model = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/app/maps/best.pt"
    model = "/tmp/best.pt"

    while cnt < 1:
        cnt = cnt + 1
        #fn = grab_screenshot()
        # res = main_yolo(fn=fn, imgsz=640, model=model)
        res = main_yolo(img=fn, imgsz=960, model=model)
        # res = main(fn="",imgsz=960,model=model_maps)
        print(res)

