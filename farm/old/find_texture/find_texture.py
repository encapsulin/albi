#!/usr/bin/env python3
"""
Поиск на скриншоте объектов, похожих по цвету на образец.
Изменён: 2026-11-13 16:32 UTC
1. В sample берутся 3 доминирующих цвета (k-means в пространстве Lab).
2. На скриншоте для каждого цвета строится маска пикселей с допуском
   по яркости (L) и по оттенку/насыщенности (a, b).
3. Маски объединяются, близкие пиксели склеиваются в блобы.
4. Цвета образца делятся на «фоновые» (часто встречаются на скриншоте: земля, тени),
   «различающие» (листва) и «редкие» (белая кора). Точка — кандидат, если вокруг много
   различающих цветов И рядом есть редкий цвет. Так отсеиваются земля, камни, стволы.

Зависимости: pip install opencv-python numpy
Запуск:      python find_texture.py  (параметры задаются в вызове main() внизу файла)
"""
import json
import re
import sys
import os
import cv2
import numpy as np


def dominant_colors(sample_bgr, k=5, alpha=None, min_value=40):
    """Возвращает k доминирующих цветов в Lab (float32), отсортированных по доле.
    Прозрачные и почти чёрные пиксели (фон образца) игнорируются."""
    lab = cv2.cvtColor(sample_bgr, cv2.COLOR_BGR2LAB)
    valid = cv2.cvtColor(sample_bgr, cv2.COLOR_BGR2HSV)[..., 2] >= min_value  # не чёрный
    if alpha is not None:
        valid &= alpha > 127
    pixels = lab[valid].astype(np.float32)
    if len(pixels) < k:
        sys.exit("В образце слишком мало пикселей")

    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.5)
    cv2.setRNGSeed(1)
    _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 5, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.ravel(), minlength=k)
    order = np.argsort(-counts)
    return centers[order], counts[order] / counts.sum()


def color_mask(lab_img, center, tol_l, tol_ab):
    """Маска пикселей, близких к цвету center (допуск по яркости и по оттенку отдельно)."""
    dl = np.abs(lab_img[..., 0] - center[0])
    dab = np.hypot(lab_img[..., 1] - center[1], lab_img[..., 2] - center[2])
    return ((dl <= tol_l) & (dab <= tol_ab)).astype(np.uint8)


def main(
    screen_path="screen.png",  # скриншот, на котором ищем
    sample_path="sample.png",  # образец текстуры
    colors=3,                     # число доминирующих цветов
    sample_min_value=40,          # пиксели образца темнее этого (яркость V, 0..255) считаются чёрным фоном и игнорируются
    tol_l=45,                     # допуск по яркости (шкала 0..255)
    tol_ab=19,                    # допуск по оттенку (шкала Lab a/b)
    min_share=1.0,                # мин. доля КАЖДОГО цвета в окне, %
    win=48,                       # размер скользящего окна, px
    min_total=25.0,               # мин. суммарная доля всех цветов в окне, % (отсекает шум)
    common_share=30.0,            # цвет образца, занимающий на скриншоте больше этого %, считается «фоновым» (земля, тени) и не служит признаком объекта
    min_distinct=30.0,            # мин. суммарная доля НЕ фоновых цветов в окне, % — главный фильтр против земли и прочего фона
    rare_share=10.0,              # различающий цвет, занимающий на скриншоте меньше этого %, считается «редким» (у берёзы — белый ствол)
    min_rare=1.0,                 # мин. доля редких цветов в большом окне (rare_win), % — отсекает красноватые камни и стволы без белой коры
    rare_win=96,                  # размер большого окна для проверки редких цветов, px
    ignore=(),                    # список (x, y, w, h) — зоны, которые не анализируются (HUD и т.п.)
    merge=7,                      # радиус склейки близких областей, px
    min_area=1500,                # мин. площадь рамки объекта, px
    smooth=7,                     # радиус сглаживания контура (больше = контур «мягче» и цельнее), px
    contour_density=35.0,         # порог плотности цвета для границы контура, % (больше = контур уже)
    line_width=1,                 # толщина линии обводки, px
    json_path=None,               # путь для сохранения JSON в файл (None = только вывод в консоль)
    debug=True,                  # сохранить debug_color_mask.png и debug_candidates.png
):
    """Ищет на скриншоте объекты с цветами, доминирующими в образце. Печатает и возвращает результат в виде dict (JSON), объекты отсортированы по площади."""
    screen = cv2.imread(screen_path, cv2.IMREAD_COLOR)
    sample_raw = cv2.imread(sample_path, cv2.IMREAD_UNCHANGED)
    if screen is None or sample_raw is None:
        sys.exit("Не удалось открыть изображения")

    alpha = None
    if sample_raw.ndim == 3 and sample_raw.shape[2] == 4:
        alpha = sample_raw[..., 3]
        sample = sample_raw[..., :3]
    elif sample_raw.ndim == 2:
        sample = cv2.cvtColor(sample_raw, cv2.COLOR_GRAY2BGR)
    else:
        sample = sample_raw

    # 1. доминирующие цвета образца
    centers, shares = dominant_colors(sample, colors, alpha, sample_min_value)
    dominant = []
    for c, sh in zip(centers, shares):
        bgr = cv2.cvtColor(np.uint8([[c]]), cv2.COLOR_LAB2BGR)[0, 0]
        dominant.append({"rgb": [int(bgr[2]), int(bgr[1]), int(bgr[0])],
                         "share_in_sample": round(float(sh), 4)})

    # 2. маски на скриншоте
    lab = cv2.cvtColor(screen, cv2.COLOR_BGR2LAB).astype(np.float32)
    masks = [color_mask(lab, c, tol_l, tol_ab) for c in centers]
    if ignore:
        allowed = np.ones(lab.shape[:2], np.uint8)
        for ix, iy, iw, ih in ignore:
            allowed[iy:iy + ih, ix:ix + iw] = 0
        masks = [m * allowed for m in masks]
    union = np.clip(sum(masks), 0, 1).astype(np.uint8)

    # 3. локальная плотность каждого цвета в скользящем окне win x win
    #    (box-фильтр = доля пикселей цвета вокруг каждой точки)
    wsz = (win, win)
    dens = [cv2.boxFilter(m.astype(np.float32), -1, wsz, normalize=True,
                          borderType=cv2.BORDER_CONSTANT) * 100 for m in masks]
    total = cv2.boxFilter(union.astype(np.float32), -1, wsz, normalize=True,
                          borderType=cv2.BORDER_CONSTANT) * 100

    # «фоновые» цвета образца (коричневый, тёмный) встречаются на скриншоте повсюду — по ним
    # объект не отличить от земли. Различающими считаем цвета, редкие на скриншоте.
    global_share = [float(m.mean() * 100) for m in masks]
    distinct = [i for i, g in enumerate(global_share) if g <= common_share]
    if not distinct:                       # все цвета «частые» — берём самый редкий
        distinct = [int(np.argmin(global_share))]
    print("доли цветов образца на скриншоте, %:", [round(g, 1) for g in global_share],
          "| различающие цвета:", distinct, file=sys.stderr)  # для отладки

    # точка-кандидат: много различающих цветов (листва) И рядом есть редкий цвет (белая кора)
    # И суммарное покрытие >= min_total %
    rare = [i for i in distinct if global_share[i] <= rare_share]
    body = [i for i in distinct if i not in rare] or distinct
    dens_distinct = sum(dens[i] for i in body)
    cand = (dens_distinct >= min_distinct) & (total >= min_total)
    if rare:
        rsz = (rare_win, rare_win)
        dens_rare = sum(cv2.boxFilter(masks[i].astype(np.float32), -1, rsz, normalize=True,
                                      borderType=cv2.BORDER_CONSTANT) * 100 for i in rare)
        cand &= dens_rare >= min_rare
    cand = cand.astype(np.uint8)

    # 4. объекты = связные области кандидатов
    k = 2 * merge + 1
    cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(cand, connectivity=8)

    # контур строится по плотности нужных цветов в небольшом окне внутри области-кандидата
    ks = 2 * smooth + 1
    smooth_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ks, ks))
    dens_small = cv2.boxFilter(union.astype(np.float32), -1, (ks, ks), normalize=True,
                               borderType=cv2.BORDER_CONSTANT) * 100
    zone_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (win, win))

    found = []  # (контур, bbox, доли цветов)
    for i in range(1, n):
        x, y, w, h, _ = stats[i]
        if w * h < min_area:
            continue
        pad = win + 2
        shape = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8)
        shape[pad:pad + h, pad:pad + w] = (labels[y:y + h, x:x + w] == i)
        zone = cv2.dilate(shape, zone_kernel)  # окно win «размазало» область — даём запас
        local = np.zeros(shape.shape, np.float32)
        local[pad:pad + h, pad:pad + w] = dens_small[y:y + h, x:x + w]
        shape = ((local >= contour_density) & (zone > 0)).astype(np.uint8)
        shape = cv2.morphologyEx(shape, cv2.MORPH_CLOSE, smooth_kernel)
        cnts, _ = cv2.findContours(shape, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not cnts:
            continue
        cnt = max(cnts, key=cv2.contourArea)
        if cv2.contourArea(cnt) < min_area / 4:
            continue
        cnt = cnt - pad + np.array([x, y])  # назад в координаты скриншота
        bx, by, bw, bh = cv2.boundingRect(cnt)
        # Фильтр по форме: кроны деревьев ≈ квадратные; тонкие UI-полосы и тулбар отсекаем
        if bw == 0 or bh == 0:
            continue
        aspect = max(bw / bh, bh / bw)
        if aspect > 3.5:          # сильно вытянутые прямоугольники — не деревья
            continue
        # Фильтр по минимальному размеру стороны (отсекает мелкие иконки)
        if bw < 40 or bh < 40:
            continue
        # Фильтр по плотности: доля пикселей контура от площади bbox
        # (UI-прямоугольники занимают почти всю свою рамку, кроны — нет)
        cnt_area = cv2.contourArea(cnt)
        solidity = cnt_area / (bw * bh) if bw * bh > 0 else 0
        if solidity > 0.92:       # почти сплошные прямоугольники — UI-элементы
            continue
        ratios = [m[by:by + bh, bx:bx + bw].sum() / (bw * bh) * 100 for m in masks]
        found.append((cnt, (bx, by, bw, bh), ratios))

    # сортировка объектов по площади контура (по убыванию)
    found.sort(key=lambda f: cv2.contourArea(f[0]), reverse=True)

    # result_path = os.path.dirname(screen_path)
    # cv2.imwrite(os.path.join(result_path, "debug_color_mask.png"), union * 255)
    # cv2.imwrite(os.path.join(result_path, "debug_candidates.png"), cand * 255)

    result_path = screen_path
    if debug:
        cv2.imwrite((result_path+ "debug_color_mask.png"), union * 255)
        cv2.imwrite((result_path+ "debug_candidates.png"), cand * 255)

    # вывод
    vis = screen.copy()
    objects = []
    for idx, (cnt, (bx, by, bw, bh), ratios) in enumerate(found, 1):
        cv2.drawContours(vis, [cnt], -1, (0, 255, 0), line_width, cv2.LINE_AA)
        cv2.putText(vis, str(idx), (bx, max(12, by - 4)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA)
        pts = cnt.reshape(-1, 2)
        low = np.sort(pts[pts[:, 1] == pts[:, 1].max(), 0])  # самые нижние точки контура
        bottom = [int(low[len(low) // 2]), int(pts[:, 1].max())]  # при нескольких — средняя по x
        objects.append({
            "id": idx,
            "area": int(cv2.contourArea(cnt)),
            "bbox": {"x": int(bx), "y": int(by), "w": int(bw), "h": int(bh)},
            "center": {"x": int(bx + bw // 2), "y": int(by + bh // 2)},
            "color_share_percent": [round(float(v), 1) for v in ratios],
            "bottom_point": bottom,  # [x, y] нижней точки объекта
        })

    # out = os.path.join(result_path, "result.png")
    out = result_path+ "result.png"
    cv2.imwrite(out, vis)

    result = {
        "screen": screen_path,
        "sample": sample_path,
        "result_image": out,
        "dominant_colors": dominant,
        "objects": objects,  # отсортированы по площади по убыванию
        "count": len(objects),
    }
    text = json.dumps(result, ensure_ascii=False, indent=2)
    # массивы чисел (rgb, точки контура, доли цветов) — в одну строку
    text = re.sub(r"\[([^\[\]{}\"]*?)\]",
                  lambda m: "[" + re.sub(r"\s*\n\s*", " ", m.group(1)).strip() + "]", text)
    # простые объекты (bbox, center) — тоже в одну строку
    text = re.sub(r"\{([^{}\[\]]*?)\}",
                  lambda m: "{" + re.sub(r"\s*\n\s*", " ", m.group(1)).strip() + "}", text)
    # if json_path:
    #     with open(json_path, "w", encoding="utf-8") as f:
    #         f.write(text)
    print(text)
    # return result
    # только нижняя точка самого большого объекта
    # return tuple(objects[0]["bottom_point"]) if objects else None
    return objects if objects else None


sample_path = "sample.64.png"
screen_path = "screen_17-11-38.png.64.png"
screen_path = "screen_17-00-51.png.64.png"

# screen_path = "screen_mouse.1.png"
# sample_path = "axe.png"

if __name__ == "__main__":
    print("main")
    main(
        screen_path=screen_path,
        sample_path=sample_path,
        colors=5,           # было 5
        sample_min_value=50,
        tol_l=52,           # компромисс: 45 → 52 (было 60 — слишком широко)
        tol_ab=22,          # компромисс: 19 → 22 (было 32 — захватывал грунт)
        min_share=0.5,      # чуть выше 0.4
        win=48,
        min_total=25.0,     # компромисс: 25 → 18 (было 12 — слишком мало)
        common_share=30,    # цвета образца, частые на скриншоте (земля, тени) — не признак
        min_distinct=28,    # доля «листвы» (различающих цветов) в окне, %
        rare_share=10, min_rare=1.5, rare_win=96,   # рядом должна быть белая кора
        merge=9,           # было 7 → 10
        min_area=1000,      # было 1500 → 1200
        smooth=8,
        contour_density=25, # компромисс: 35 → 28 (было 22 — слишком широкие границы)
        line_width=3,
        # json_path="result.json",
        debug=True,
    )