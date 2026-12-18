#!/usr/bin/python3

from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from libs.my_config import my_config_read


import requests
import os
import sys

def send_image(image_path, caption=""):
    config = my_config_read()
    token = config["telepy"]["token"]
    chat_id = config["telepy"]["chat_id"]

    url = f"https://api.telegram.org/bot{token}/sendPhoto"

    with open(image_path, "rb") as photo:
        files = {
            "photo": photo
        }

        data = {
            "chat_id": chat_id,
            "caption": caption
        }

        result = requests.post(url, data=data, files=files)

    print(result.json())

def send_image(image_path, caption=""):
    config = my_config_read("./gitignore/config.json")
    token = config["telepy"]["token"]
    chat_id = config["telepy"]["chat_id"]

    url = f"https://api.telegram.org/bot{token}/sendPhoto"

    with open(image_path, "rb") as photo:
        files = {
            "photo": photo
        }

        data = {
            "chat_id": chat_id,
            "caption": caption
        }

        result = requests.post(url, data=data, files=files)

    print(result.json())

def send_msg(text):
    print(text)
    print(os.getcwd())
    config = my_config_read("./gitignore/config.json")
    token = config["telepy"]["token"]
    chat_id = config["telepy"]["chat_id"]
    url_req = "https://api.telegram.org/bot" + token + "/sendMessage?chat_id=" + chat_id + "&text=" + text
    result = requests.get(url_req)
    print(result.json)

if __name__ == "__main__":
    param_app = "send_msg"
    param_text = ""
    param_img = ""

    if len(sys.argv) > 1:
        param_app = sys.argv[1]
    if len(sys.argv) > 2:
        param_text = sys.argv[2]
    if len(sys.argv) > 3:
        param_img = sys.argv[3]

    if param_app == "send_msg":
        send_msg(param_text)

    elif param_app == "send_image":
        send_image(param_img, param_text)

    else:
        # send_msg(text)
        send_image(param_img, param_text)
        pass