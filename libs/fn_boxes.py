def fn_boxes_sort_vert(boxes):
    if boxes is None:
        return []
    return sorted(boxes, key=lambda box: box["center"][1])

#boxes = [{'class': 'btn_item', 'confidence': 0.93, 'box': [1810, 483, 1880, 550], 'center': (1845, 516)}, {'class': 'btn_item', 'confidence': 0.91, 'box': [1718, 260, 1789, 327], 'center': (1754, 294)}, {'class': 'btn_item', 'confidence': 0.91, 'box': [1678, 485, 1745, 551], 'center': (1712, 518)}, {'class': 'btn_item', 'confidence': 0.91, 'box': [1608, 484, 1678, 551], 'center': (1643, 518)}, {'class': 'btn_item', 'confidence': 0.9, 'box': [1674, 550, 1744, 619], 'center': (1709, 584)}, {'class': 'btn_item', 'confidence': 0.89, 'box': [1746, 484, 1812, 549], 'center': (1779, 516)}, {'class': 'btn_item', 'confidence': 0.89, 'box': [1608, 552, 1676, 618], 'center': (1642, 585)}, {'class': 'btn_item', 'confidence': 0.88, 'box': [1814, 551, 1880, 620], 'center': (1847, 586)}, {'class': 'btn_item', 'confidence': 0.88, 'box': [1744, 550, 1813, 619], 'center': (1778, 584)}]
import math

def fn_boxes_sort_(boxes, TLRBC, window_center=None):
    """
    T — сверху вниз (по y1)
    L — слева направо (по x1)
    R — справа налево (по x2, крайний правый первым)
    B — снизу вверх (по y2, крайний нижний первым)
    C — по расстоянию центра бокса до центра окна (ближе первым)
    Порядок букв = приоритет ключей.
    """
    if not boxes or not TLRBC:
        return list(boxes or [])

    sides = TLRBC.upper()
    for s in sides:
        if s not in "TLRBC":
            raise ValueError(f"Неизвестная сторона: {s!r}, допустимы T, L, R, B, C")
    if "C" in sides and window_center is None:
        raise ValueError("для сортировки по C нужен window_center=(cx, cy)")

    def key_for(side, b):
        x1, y1, x2, y2 = b["box"]
        if side == "T":
            return y1
        if side == "L":
            return x1
        if side == "R":
            return -x2
        if side == "B":
            return -y2
        # side == "C"
        cx, cy = b["center"]
        wx, wy = window_center
        return math.hypot(cx - wx, cy - wy)

    return sorted(boxes, key=lambda b: tuple(key_for(s, b) for s in sides))
# сортировать боксы сверху вниз, слева направо (если центры боксов на одной горизонтальной линии в пределах высоты боксов
def fn_boxes_sort_vert_horiz(boxes):
    if not boxes:
        return []

    rows = []
    for box in fn_boxes_sort_vert(boxes):
        cy = box["center"][1]
        h = box["box"][3] - box["box"][1]

        for row in rows:
            ref = row[0]                       # самый верхний бокс строки
            ref_cy = ref["center"][1]
            ref_h = ref["box"][3] - ref["box"][1]
            if abs(cy - ref_cy) <= min(h, ref_h) / 2:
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
#boxes = [{'class': 'btn_item', 'confidence': 0.93, 'box': [1810, 483, 1880, 550], 'center': (1845, 516)}, {'class': 'btn_item', 'confidence': 0.91, 'box': [1718, 260, 1789, 327], 'center': (1754, 294)}, {'class': 'btn_item', 'confidence': 0.91, 'box': [1678, 485, 1745, 551], 'center': (1712, 518)}, {'class': 'btn_item', 'confidence': 0.91, 'box': [1608, 484, 1678, 551], 'center': (1643, 518)}, {'class': 'btn_item', 'confidence': 0.9, 'box': [1674, 550, 1744, 619], 'center': (1709, 584)}, {'class': 'btn_item', 'confidence': 0.89, 'box': [1746, 484, 1812, 549], 'center': (1779, 516)}, {'class': 'btn_item', 'confidence': 0.89, 'box': [1608, 552, 1676, 618], 'center': (1642, 585)}, {'class': 'btn_item', 'confidence': 0.88, 'box': [1814, 551, 1880, 620], 'center': (1847, 586)}, {'class': 'btn_item', 'confidence': 0.88, 'box': [1744, 550, 1813, 619], 'center': (1778, 584)}]
#отфильтровать только самые верхние/левые/правые/нижние TLRB Top/Left/Right/Bottom
# край, по которому сравниваем (меньшее значение = ближе к краю)


def fn_boxes_filter_(boxes, TLRB=None, tol=0):
    if not boxes or not TLRB:
        return []

    EDGE_KEY = {
        "T": lambda b: b["box"][1],  # верхний край: min y1
        "L": lambda b: b["box"][0],  # левый край:   min x1
        "R": lambda b: -b["box"][2],  # правый край:  max x2
        "B": lambda b: -b["box"][3],  # нижний край:  max y2
    }
    chosen = set()
    for side in TLRB.upper():
        if side not in EDGE_KEY:
            raise ValueError(f"Неизвестная сторона: {side!r}, допустимы T, L, R, B")
        key = EDGE_KEY[side]
        best = min(key(b) for b in boxes)
        for i, b in enumerate(boxes):
            if key(b) <= best + tol:       # все боксы на крайней линии (с допуском tol)
                chosen.add(i)

    return [boxes[i] for i in sorted(chosen)]

def box_center_xywh(box):
    x = box["x"] + box["w"] / 2
    y = box["y"] + box["h"] / 2
    return (x,y)

def box_calc_center(box):
    x1, y1, x2, y2 = box
    return (round((x1 + x2) / 2), round((y1 + y2) / 2))