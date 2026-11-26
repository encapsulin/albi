import json

detections = [
    {
        "class": "nut",
        "confidence": 0.96,
        "box": [504, 131, 796, 510]
    },
    {
        "class": "nut",
        "confidence": 0.95,
        "box": [711, 71, 951, 440]
    }
]


def main(data):
    lines = ["["]
    for i, item in enumerate(data):
        # Сериализуем каждый словарь в одну строчку с помощью модуля json
        item_str = json.dumps(item, ensure_ascii=False)
        comma = "," if i < len(data) - 1 else ""
        lines.append(f"  {item_str}{comma}")
    lines.append("]")

    # Объединяем всё в одну текстовую строку
    formatted = "\n".join(lines)
    return formatted


if __name__ == "__main__":
    print(main(detections))