# def click_class(boxes,params,class_name):
#     btn = select_class(boxes,class_name)
#     if btn is None:
#         return
#     xy = btn['center']
#     pyautogui.moveTo(params['xywh']['x']+xy[0],params['xywh']['y']+xy[1],1)
#     pyautogui.click()
#     time.sleep(1)
#     return 1