import pyautogui
import time

def go_home():
    time.sleep(2)
    pyautogui.press("a")
    time.sleep(5)
    pyautogui.press("r")

if __name__ == "__main__":
    go_home()