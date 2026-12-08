#!/usr/bin/python3

from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from libs.my_config import my_config_read

import requests

def send_msg(text,token,chat_id):
    print(text)
    url_req = "https://api.telegram.org/bot" + token + "/sendMessage?chat_id=" + chat_id + "&text=" + text
    result = requests.get(url_req)
    print(result.json)

if __name__ == "__main__":
    param = "."
    if len(sys.argv) > 1:
        param = sys.argv[1]
    config = my_config_read()
    send_msg(param,config["telepy"]["token"],config["telepy"]["chat_id"])