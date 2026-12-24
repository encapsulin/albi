#[{'class': 'btn_red', 'confidence': 0.93, 'box': [1082, 691, 1160, 716], 'center': (1121, 704)}, {'class': 'btn_red', 'confidence': 0.93, 'box': [1082, 624, 1160, 649], 'center': (1121, 636)}, {'class': 'btn_red', 'confidence': 0.93, 'box': [1083, 422, 1161, 447], 'center': (1122, 434)}, {'class': 'btn_item', 'confidence': 0.92, 'box': [599, 668, 664, 730], 'center': (632, 699)}, {'class': 'btn_item', 'confidence': 0.9, 'box': [601, 534, 664, 595], 'center': (632, 564)}, {'class': 'btn_item', 'confidence': 0.9, 'box': [599, 601, 664, 662], 'center': (632, 632)}, {'class': 'btn_red', 'confidence': 0.88, 'box': [1082, 489, 1161, 514], 'center': (1122, 502)}, {'class': 'btn_red', 'confidence': 0.86, 'box': [1083, 757, 1159, 783], 'center': (1121, 770)}, {'class': 'btn_red', 'confidence': 0.85, 'box': [1082, 557, 1160, 582], 'center': (1121, 570)}, {'class': 'btn_item', 'confidence': 0.84, 'box': [599, 736, 663, 794], 'center': (631, 765)}, {'class': 'btn_item', 'confidence': 0.8, 'box': [600, 400, 664, 460], 'center': (632, 430)}, {'class': 'btn_item', 'confidence': 0.78, 'box': [601, 468, 664, 528], 'center': (632, 498)}, {'class': 'btn_x', 'confidence': 0.72, 'box': [1168, 234, 1193, 255], 'center': (1180, 244)}, {'class': 'btn_sellsection', 'confidence': 0.63, 'box': [1190, 399, 1226, 447], 'center': (1208, 423)}, {'class': 'btn_grey', 'confidence': 0.62, 'box': [247, 897, 304, 911], 'center': (276, 904)}]
def fn_boxes_sort_vert(boxes_predict):
    if boxes_predict is None:
        return []
    return sorted(boxes_predict, key=lambda box: box["center"][1])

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