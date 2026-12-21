import json
import sys
from pathlib import Path


def deep_merge(base: dict, override: dict) -> dict:
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def _get_by_path(data: dict, key: str, default=None):
    if key in data:
        return data[key]
    cur = data
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def resolve_refs(config: dict, prefix: str = "@ref:", max_depth: int = 16) -> dict:
    root = config

    def _resolve(value, seen: set, depth: int):
        if depth > max_depth:
            raise ValueError(f"Превышена глубина раскрытия ссылок ({max_depth})")

        if isinstance(value, str) and value.startswith(prefix):
            target_key = value[len(prefix):].strip()
            if target_key in seen:
                raise ValueError(f"Обнаружен цикл в ссылках конфига: {target_key}")

            target_val = _get_by_path(root, target_key, default=None)
            if target_val is None:
                return None

            return _resolve(target_val, seen | {target_key}, depth + 1)

        if isinstance(value, dict):
            return {k: _resolve(v, seen, depth + 1) for k, v in value.items()}

        if isinstance(value, list):
            return [_resolve(item, seen, depth + 1) for item in value]

        return value

    return {k: _resolve(v, set(), 0) for k, v in root.items()}


def _resolve_config_path(path_str: str) -> Path | None:
    path = Path(path_str)
    if path.exists():
        return path
    parent_path = Path("..") / path_str
    if parent_path.exists():
        return parent_path
    return None


def my_config_read(
    base_path: str = "config.json",
    local_path: str = "gitignore/config.json",
    ref_prefix: str = "@ref:",
) -> dict:
    data = {}

    base_file = _resolve_config_path(base_path)
    if base_file is not None:
        with base_file.open("r", encoding="utf-8") as f:
            data = json.load(f)

    local_file = _resolve_config_path(local_path)
    if local_file is not None:
        with local_file.open("r", encoding="utf-8") as f:
            local_data = json.load(f)
        data = deep_merge(data, local_data)

    return resolve_refs(data, prefix=ref_prefix)


def test():
    config = my_config_read()
    # config = {
    #     "road_farm": "@ref:road_stagborne_nut1",
    #     "road_stagborne_nut1": [
    #         [0, 1], "a", [270, 0.9], [320, 4], [0, 2],
    #         [315, 7], [1, 0.6], [315, 3], [1, 5], [350, 2], "a", [45, 1], "space"
    #     ],
    # }
    print(config)


if __name__ == "__main__":
    print(sys.argv)  # ['libs/my_screen.py', 'my_screen_capture']
    if len(sys.argv) > 1:
        argv_fn = sys.argv[1]
        if len(sys.argv) > 2:
            argv_param = sys.argv[2]
            globals()[argv_fn](argv_param)
        else:
            globals()[argv_fn]()
    else:
        test()