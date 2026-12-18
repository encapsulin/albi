import json
from pathlib import Path

def my_config_read(fn="config.json"):
    config_file = Path(fn)
    if not config_file.exists():
        config_file = Path(f"../{fn}")

    config = {}
    with config_file.open("r") as f:
        config = json.load(f)

    return config