import math

from libs.my_config import my_config_read


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    return list(value)


def farm_sort_center_filter1(boxes_rel, params_abs, raw_skip=None, priority=None):
    """
    Фильтрует и сортирует найденные объекты.

    1. Удаляет классы из raw_skip.
    2. Классы из priority идут первыми, в порядке списка priority.
    3. Внутри группы - по возрастанию расстояния от нижнего центра бокса
       ((x1 + x2) / 2, y2) до центра окна (w / 2, h / 2).

    Возвращает отсортированный список или None, если ничего не осталось.
    """
    if not boxes_rel:
        return None

    skip = set(_as_list(raw_skip))
    prio_map = {cls: idx for idx, cls in enumerate(_as_list(priority))}

    filtered = [b for b in boxes_rel if b.get("class") not in skip]
    if not filtered:
        return None

    # Центр окна в координатах скриншота (совпадает с center - (x, y) из params_abs)
    cx = params_abs["xywh"]["w"] / 2.0
    cy = params_abs["xywh"]["h"] / 2.0

    def sort_key(item):
        x1, _, x2, y2 = item["box"]
        in_priority = item["class"] in prio_map
        return (
            0 if in_priority else 1,                  # приоритетные первыми
            prio_map.get(item["class"], 0),           # порядок внутри priority
            math.hypot((x1 + x2) / 2.0 - cx, y2 - cy),  # ближе к центру - раньше
        )

    r = sorted(filtered, key=sort_key)
    print(r)
    return r

def farm_sort_center_filter(boxes_rel, params_abs, priority=None):
    """
    Фильтрует и сортирует найденные объекты.

    1. Удаляет классы из raw_skip.
    2. Если волков меньше, чем орехов — 'wolf' идёт раньше 'nut'.
       Если орехов меньше, чем волков — 'nut' идёт раньше 'wolf'.
       При равенстве сохраняется переданный priority (или обычный порядок).
    3. Внутри группы — по возрастанию расстояния от нижнего центра бокса
       ((x1 + x2) / 2, y2) до центра окна (w / 2, h / 2).

    Возвращает отсортированный список или None, если ничего не осталось.
    """
    if not boxes_rel:
        return None

    farm_skip = my_config_read()["farm_skip"]
    skip = set(_as_list(farm_skip))
    filtered = [b for b in boxes_rel if b.get("class") not in skip]
    if not filtered:
        return None

    # Базовый приоритет (если передан)
    base_priority = list(_as_list(priority))
    prio_map = {cls: idx for idx, cls in enumerate(base_priority)}

    # Динамический приоритет между wolf и nut по количеству в отфильтрованном списке
    wolf_count = sum(1 for b in filtered if b.get("class") == "wolf")
    nut_count = sum(1 for b in filtered if b.get("class") == "nut")

    # if wolf_count != nut_count:
    #     rare_first = ["wolf", "nut"] if wolf_count < nut_count else ["nut", "wolf"]
    #     # Убираем старые позиции wolf/nut, чтобы задать новый порядок между ними
    #     remaining = [cls for cls in base_priority if cls not in ("wolf", "nut")]
    #     ordered = rare_first + remaining
    #     prio_map = {cls: idx for idx, cls in enumerate(ordered)}

    # Центр окна в координатах скриншота (совпадает с center - (x, y) из params_abs)
    cx = params_abs["xywh"]["w"] / 2.0
    cy = params_abs["xywh"]["h"] / 2.0

    def sort_key(item):
        x1, _, x2, y2 = item["box"]
        cls = item.get("class")
        in_priority = cls in prio_map
        return (
            0 if in_priority else 1,                      # приоритетные первыми
            prio_map.get(cls, 0),                         # порядок внутри priority
            math.hypot((x1 + x2) / 2.0 - cx, y2 - cy),    # ближе к центру — раньше
        )

    r = sorted(filtered, key=sort_key)
    print(r)
    return r

if __name__ == "__main__":
    boxes_rel = [
        {'class': 'wolf', 'confidence': 0.9, 'box': [341, 695, 965, 757], 'center': (653, 726)},
        {'class': 'nut', 'confidence': 0.84, 'box': [1086, 417, 1293, 747], 'center': (1190, 582)},
        {'class': 'wolf', 'confidence': 0.77, 'box': [787, 239, 1077, 561], 'center': (932, 400)},
        {'class': 'birch', 'confidence': 0.69, 'box': [1057, 150, 1293, 440], 'center': (1175, 295)},
    ]
    params_abs = {'xywh': {'x': 626, 'y': 20, 'w': 1308, 'h': 786}, 'center': (1280, 413)}

    result = farm_sort_center_filter(boxes_rel, params_abs, ["birch"], ["nut"])
    for r in result:
        print(r["class"], r["box"])

    # Проверки
    assert [r["class"] for r in result] == ["nut", "wolf", "wolf"]
    assert result[1]["box"] == [787, 239, 1077, 561]   # ближе к центру
    assert result[2]["box"] == [341, 695, 965, 757]
    assert farm_sort_center_filter([], params_abs) is None
    assert farm_sort_center_filter(boxes_rel, params_abs, "wolf", ["nut", "birch"])[0]["class"] == "nut"
    print("OK")