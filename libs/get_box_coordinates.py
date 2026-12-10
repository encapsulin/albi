def get_box_coordinates_old(result, key):
  for i, box in enumerate(result.boxes):
    cls_id = int(box.cls[0])
    label = result.names[cls_id]

    if label == key:
      xyxy = box.xyxy[0].cpu().numpy().astype(int).tolist()
      xywh = box.xywh[0].cpu().numpy().astype(int).tolist()

      return {
        "box": xyxy,
        "center": xywh[:2],
        "width": xywh[2],
        "height": xywh[3]
      }

  return None

def get_box_coordinates(result, key):
    for detection in result:
        if detection['class'] == key:
            x1, y1, x2, y2 = detection['box']

            width = x2 - x1
            height = y2 - y1

            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2

            return {
                "box": [x1, y1, x2, y2],
                "center": [center_x, center_y],
                "width": width,
                "height": height,
                "confidence": detection['confidence']
            }

    return None