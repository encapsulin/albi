import cv2
import numpy as np
from sklearn.cluster import KMeans


def extract_palette_from_image(image_path, k=3, tolerance_h=10, tolerance_sv=40):
  """Автоматически извлекает палитру (диапазоны HSV и проценты) из изображения."""
  img = cv2.imread(image_path)
  if img is None:
    print(f'Не удалось загрузить изображение: {image_path}')
    return None

  hsv_img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
  pixels = hsv_img.reshape(-1, 3)

  kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
  kmeans.fit(pixels)

  colors = kmeans.cluster_centers_
  labels = kmeans.labels_
  label_counts = np.bincount(labels)
  total_pixels = len(pixels)

  target_palette = {}

  for i, center in enumerate(colors):
    h, s, v = center
    percentage = label_counts[i] / total_pixels

    lower_h = max(0, int(h - tolerance_h))
    upper_h = min(179, int(h + tolerance_h))

    lower_s = max(0, int(s - tolerance_sv))
    upper_s = min(255, int(s + tolerance_sv))

    lower_v = max(0, int(v - tolerance_sv))
    upper_v = min(255, int(v + tolerance_sv))

    lower_bound = (lower_h, lower_s, lower_v)
    upper_bound = (upper_h, upper_s, upper_v)

    color_name = f'color_{i+1}'
    target_palette[color_name] = (lower_bound, upper_bound, round(percentage, 2))

    print(
        f'Кластер {i+1}: HSV({int(h)}, {int(s)}, {int(v)}) — Процент:'
        f' {percentage * 100:.1f}%'
    )

  return target_palette


def find_matching_object(image_path, target_ratios, tolerance=0.15):
  """Ищет на изображении объект с заданным процентным соотношением цветов и сохраняет результат в файл."""
  img = cv2.imread(image_path)
  if img is None:
    print('Не удалось загрузить изображение.')
    return

  hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
  height, width, _ = img.shape

  combined_mask = np.zeros((height, width), dtype=np.uint8)
  color_masks = {}

  for color_name, (lower, upper, _) in target_ratios.items():
    lower_np = np.array(lower, dtype=np.uint8)
    upper_np = np.array(upper, dtype=np.uint8)

    mask = cv2.inRange(hsv, lower_np, upper_np)
    color_masks[color_name] = mask
    combined_mask = cv2.bitwise_or(combined_mask, mask)

  contours, _ = cv2.findContours(
      combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
  )

  result_img = img.copy()
  found_count = 0

  for cnt in contours:
    area = cv2.contourArea(cnt)
    if area < 500:
      continue

    contour_mask = np.zeros((height, width), dtype=np.uint8)
    cv2.drawContours(contour_mask, [cnt], -1, 255, -1)

    total_contour_pixels = cv2.countNonZero(contour_mask)
    if total_contour_pixels == 0:
      continue

    match_flag = True
    current_ratios = {}

    for color_name, (_, _, target_pct) in target_ratios.items():
      color_intersect = cv2.bitwise_and(
          color_masks[color_name], color_masks[color_name], mask=contour_mask
      )
      color_pixels = cv2.countNonZero(color_intersect)

      actual_pct = color_pixels / total_contour_pixels
      current_ratios[color_name] = actual_pct

      if abs(actual_pct - target_pct) > tolerance:
        match_flag = False
        break

    if match_flag:
      found_count += 1
      x, y, w, h = cv2.boundingRect(cnt)
      cv2.rectangle(result_img, (x, y), (x + w, y + h), (0, 255, 0), 2)
      print(f'Найден объект #{found_count} с пропорциями: {current_ratios}')

  # Сохраняем результат в файл image_path + ".result.png"
  output_path = image_path + '.result.png'
  cv2.imwrite(output_path, result_img)
  print(f'Результат: {output_path}')

import cv2
import numpy as np


def find_matching_object_flexi1(image_path, target_ratios, tolerance=0.15):
  """Упрощенный и надежный поиск: детектит любые объекты,

  внутри которых присутствуют все 3 ключевых цвета палитры.
  """
  img = cv2.imread(image_path)
  if img is None:
    print('Не удалось загрузить изображение.')
    return

  hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
  height, width, _ = img.shape

  # 1. Создаем маски для каждого цвета палитры
  color_masks = {}
  combined_mask = np.zeros((height, width), dtype=np.uint8)

  for color_name, (lower, upper, _) in target_ratios.items():
    lower_np = np.array(lower, dtype=np.uint8)
    upper_np = np.array(upper, dtype=np.uint8)
    mask = cv2.inRange(hsv, lower_np, upper_np)
    color_masks[color_name] = mask
    combined_mask = cv2.bitwise_or(combined_mask, mask)

  # (Опционально) Небольшое сглаживание маски, чтобы убрать шум
  kernel = np.ones((3, 3), np.uint8)
  combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel)

  # 2. Находим все контуры по общей маске
  contours, _ = cv2.findContours(
    combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
  )

  result_img = img.copy()
  found_count = 0

  for cnt in contours:
    # Отсекаем мелкие объекты (интерфейс, иконки, мелкий мусор)
    area = cv2.contourArea(cnt)
    if area < 1500:  # Порог можно настроить
      continue

    # Создаем маску конкретного контура
    contour_mask = np.zeros((height, width), dtype=np.uint8)
    cv2.drawContours(contour_mask, [cnt], -1, 255, -1)
    total_contour_pixels = cv2.countNonZero(contour_mask)

    if total_contour_pixels == 0:
      continue

    # 3. Проверяем наличие ВСЕХ 3 цветов внутри объекта
    has_all_colors = True
    current_ratios = {}

    for color_name in target_ratios.keys():
      color_intersect = cv2.bitwise_and(
        color_masks[color_name], color_masks[color_name], mask=contour_mask
      )
      color_pixels = cv2.countNonZero(color_intersect)
      actual_pct = color_pixels / total_contour_pixels
      current_ratios[color_name] = actual_pct

      # Если какого-то из ключевых цветов вообще нет внутри объекта (< 1%), считаем, что это не дерево
      if actual_pct < 0.01:
        has_all_colors = False
        break

    # 4. Если присутствуют все 3 цвета — это искомый объект, обводим его по контуру!
    if has_all_colors:
      found_count += 1
      cv2.drawContours(result_img, [cnt], -1, (0, 255, 0), thickness=2)

      top_point = tuple(cnt[cnt[:, :, 1].argmin()][0])
      cv2.putText(
        result_img,
        f'#{found_count}',
        (top_point[0], max(15, top_point[1] - 5)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 0),
        2,
      )

      print(f'Найден объект #{found_count} с долями цветов: {current_ratios}')

  output_path = image_path + '.result.png'
  cv2.imwrite(output_path, result_img)
  print(f'Результат сохранен в файл: {output_path}')

####################################################
def find_matching_object_flexi(image_path, target_ratios, tolerance=0.15):
  """Максимально гибкий поиск: детектит все объекты, содержащие все 3 цвета

  палитры в минимальных пропорциях, исключая однородные стволы и фон.
  """
  img = cv2.imread(image_path)
  if img is None:
    print('Не удалось загрузить изображение.')
    return

  hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
  height, width, _ = img.shape

  # 1. Создаем маски для каждого цвета палитры
  color_masks = {}
  combined_mask = np.zeros((height, width), dtype=np.uint8)

  for color_name, (lower, upper, _) in target_ratios.items():
    lower_np = np.array(lower, dtype=np.uint8)
    upper_np = np.array(upper, dtype=np.uint8)
    mask = cv2.inRange(hsv, lower_np, upper_np)
    color_masks[color_name] = mask
    combined_mask = cv2.bitwise_or(combined_mask, mask)

  # 2. Находим контуры по общей маске
  contours, _ = cv2.findContours(
    combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
  )

  result_img = img.copy()
  found_count = 0

  for cnt in contours:
    # Отсекаем мелкий мусор и элементы интерфейса
    area = cv2.contourArea(cnt)
    if area < 1500:
      continue

    contour_mask = np.zeros((height, width), dtype=np.uint8)
    cv2.drawContours(contour_mask, [cnt], -1, 255, -1)
    total_contour_pixels = cv2.countNonZero(contour_mask)

    if total_contour_pixels == 0:
      continue

    has_all_colors = True
    current_ratios = {}

    for color_name in target_ratios.keys():
      color_intersect = cv2.bitwise_and(
        color_masks[color_name], color_masks[color_name], mask=contour_mask
      )
      color_pixels = cv2.countNonZero(color_intersect)
      actual_pct = color_pixels / total_contour_pixels
      current_ratios[color_name] = actual_pct

      # ПРАВИЛО 1: Каждый из 3 ключевых цветов должен присутствовать хотя бы на 2%
      if actual_pct < 0.02:
        has_all_colors = False
        break

    # ПРАВИЛО 2 (Защита от стволов): Ни один из цветов не должен занимать
    # больше 85% площади объекта (у голого ствола коричневый цвет занимает почти 95-100%)
    if has_all_colors:
      max_single_color_pct = max(current_ratios.values())
      if max_single_color_pct > 0.85:
        has_all_colors = False

    # 3. Если все условия выполнены — обводим дерево точно по контуру!
    if has_all_colors:
      found_count += 1
      cv2.drawContours(result_img, [cnt], -1, (0, 255, 0), thickness=2)

      top_point = tuple(cnt[cnt[:, :, 1].argmin()][0])
      cv2.putText(
        result_img,
        f'#{found_count}',
        (top_point[0], max(15, top_point[1] - 5)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 0),
        2,
      )

      print(f'Найдено дерево #{found_count} с долями цветов: {current_ratios}')

  output_path = image_path + '.result.png'
  cv2.imwrite(output_path, result_img)
  print(f'Результат сохранен в файл: {output_path}')

def find_matching_object_on_screen(img_what, img_where):
  target_palette = extract_palette_from_image(img_what, k=3)
  find_matching_object_flexi(img_where, target_palette, 0.30)

if __name__ == "__main__":
  find_matching_object_on_screen('../img/birch/sample.32.png','../img/birch/screen.32.png')