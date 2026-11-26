import time
import cv2
import mss
import numpy as np
from ultralytics import YOLO
import json

# def print_results(results, model):
#     r = results[0]
#     output = []
#
#     for box in r.boxes:
#         x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
#
#         cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
#
#         conf = float(box.conf[0])
#         cls_id = int(box.cls[0])
#         label = model.names[cls_id]
#
#         output.append({
#             "label": label,
#             "confidence": round(conf, 2),
#             "box": [int(x1), int(y1), int(x2), int(y2)],
#             "center": [cx, cy]
#         })
#
#     # print(json.dumps(output, ensure_ascii=False, indent=2))
#     print(output)
#     return output

def main():
  result = None
  # Загружаем модель (желательно экспортированную в TensorRT или ONNX для еще большей скорости)
  # model = YOLO("yolov8n.pt")
  model = YOLO("yolo/train-01-cursor/weights/best.pt")

  # Координаты области экрана для захвата (left, top, width, height)
  # monitor = {"top": 100, "left": 100, "width": 800, "height": 600}
  #sct.monitors[0] — все мониторы вместе (общий виртуальный экран, если у вас несколько дисплеев).

  with mss.MSS() as sct:
    monitor = sct.monitors[1]  # — основной монитор (обычно то, что нужно).
    print(
      "Захват монитора:",
      f"{monitor['width']}x{monitor['height']} (left={monitor['left']},"
      f" top={monitor['top']})",
    )

    cnt=1
    while True and cnt >0:
      cnt -= 1

      start_time = time.time()

      # 1. Захват экрана напрямую в RAM (работает в разы быстрее ImageGrab)
      screenshot = sct.grab(monitor)

      # 2. Конвертация в NumPy массив (формат RGB, который принимает OpenCV/YOLO)
      # frame = np.array(screenshot)

      # mss возвращает BGRA (4 канала), убираем альфа-канал (4-й) для чистого BGR/RGB
      frame = np.array(screenshot)[:, :, :3]

      # 3. Инференс YOLO (передаем массив напрямую, без путей к файлам)
      # results = model(frame, verbose=False)

      # Передаем в YOLO (укажите imgsz, если нужно ускорить обработку полного экрана)
      results = model(frame, imgsz=640, verbose=False)
      # print(results[0].to_json())
      result = results[0].to_json()
      # print(results[0].summary())
      # result =print_results(results, model)

      # Вывод FPS для контроля
      fps = 1.0 / (time.time() - start_time)
      print(f"FPS: {fps:.2f}", end="\r")

      # (Опционально) Отображение результата
      # annotated_frame = results[0].plot()
      # cv2.imshow("Screen", annotated_frame)
      # if cv2.waitKey(1) & 0xFF == ord('q'):
      #     break


  cv2.destroyAllWindows()
  return result

if __name__ == "__main__":
  while True:
    r = main()
    print(r)