import json
from pathlib import Path

def my_config_read():
    config_file = Path("config.json")
    if not config_file.exists():
        config_file = Path("../config.json")

    config = {}
    with config_file.open("r") as f:
        config = json.load(f)

    return config