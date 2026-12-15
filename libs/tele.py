#!/usr/bin/python3

from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import requests

def send_msg(text):
    print(text)
    token = "6193917785:AAFx8QNrlp_eRvrRJsRVV6EQ-OOlsuFYfpQ"
    chat_id = "1036225140"
    url_req = "https://api.telegram.org/bot" + token + "/sendMessage?chat_id=" + chat_id + "&text=" + text
    result = requests.get(url_req)
    print(result.json)

if __name__ == "__main__":
    send_msg("asdf")