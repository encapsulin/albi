def select_class(items, class_name):
    return select_class_item(items, class_name)

def select_class_items(items, class_name):
    if items is None:
        return []
    return [item for item in items if item["class"] == class_name]

def select_class_item(items, class_name):
    if items is None:
        return None
    return next(iter(select_class_items(items, class_name)), None)