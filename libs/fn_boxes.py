def fn_boxes_sort_vert(boxes):
    if boxes is None:
        return []
    return sorted(boxes, key=lambda box: box["center"][1])

def fn_boxes_sort_vert_horiz(boxes):
    if not boxes:
        return []

    rows = []
    for box in fn_boxes_sort_vert(boxes):
        _, y1, _, y2 = box["box"]
        for row in rows:
            _, row_y1, _, row_y2 = row[0]["box"]
            if y1 <= row_y2 and y2 >= row_y1:
                row.append(box)
                break
        else:
            rows.append([box])

    return [
        box
        for row in rows
        for box in sorted(row, key=lambda item: item["center"][0])
    ]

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