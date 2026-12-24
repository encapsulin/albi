def find_a_line(boxes, box_, threshold=20):
    box = box_["box"]
    target_y = (box[1] + box[3]) / 2

    candidates = [
        item for item in boxes
        if abs((item["box"][1] + item["box"][3]) / 2 - target_y) <= threshold
    ]

    return candidates