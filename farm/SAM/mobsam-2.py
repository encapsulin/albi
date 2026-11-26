from ultralytics import SAM

# Загружаем модель SAM (она сама найдет все объекты на кадре)
model = SAM("mobile_sam.pt")

# Запускаем предсказание без подсказок (режим поиска всего)
results = model.predict("screen_17-11-38.png")

# results[0].masks содержит маски абсолютно для всех найденных объектов
res = results[0]
if res.masks is not None:
    for i, mask in enumerate(res.masks.data):
        # Каждую маску можно сохранить отдельно или проанализировать её размер
        binary_mask = (mask.cpu().numpy() * 255).astype(bool)
        # Здесь можно отсечь фоновую маску по площади (если её площадь > 50% экрана)
        print(f"Объект {i} найден")