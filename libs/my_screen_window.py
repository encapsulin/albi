import time
from pathlib import Path
import sys

PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import re
import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

from libs.my_screen_capture import my_screen_capture

# from libs.my_screen import grab_screenshot

_OCR_ENGINE = None


def _get_ocr():
    global _OCR_ENGINE
    if _OCR_ENGINE is None:
        _OCR_ENGINE = RapidOCR()
    return _OCR_ENGINE


def _find_edge_1d(
    profile: np.ndarray, start: int, step: int, min_jump: float = 25.0
) -> int:
    """Ищет первый резкий перепад в 1D-профиле яркости от start в направлении step."""
    n = len(profile)
    idx = max(0, min(n - 1, start))
    while 0 <= idx + step < n:
        if abs(float(profile[idx + step]) - float(profile[idx])) >= min_jump:
            return idx + step
        idx += step
    return idx

def _to_rgb_pil(image_source, array_is_bgr: bool = False) -> Image.Image:
    """Приводит PIL.Image, np.ndarray или путь к файлу к RGB без ICC-пересчёта."""
    if isinstance(image_source, Image.Image):
        im = image_source.copy()
        im.info.pop("icc_profile", None)
        if im.mode == "RGBA":
            bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
            return Image.alpha_composite(bg, im).convert("RGB")
        return im.convert("RGB")

    if isinstance(image_source, np.ndarray):
        arr = image_source
        if arr.ndim == 2:
            return Image.fromarray(arr, mode="L").convert("RGB")
        if arr.ndim == 3:
            if arr.shape[2] == 4:
                # BGRA -> RGBA или RGBA -> RGBA
                if array_is_bgr:
                    rgba = arr[..., [2, 1, 0, 3]]
                else:
                    rgba = arr
                pil_rgba = Image.fromarray(rgba, mode="RGBA")
                bg = Image.new("RGBA", pil_rgba.size, (255, 255, 255, 255))
                return Image.alpha_composite(bg, pil_rgba).convert("RGB")
            if arr.shape[2] == 3:
                rgb = arr[..., ::-1] if array_is_bgr else arr
                return Image.fromarray(rgb, mode="RGB")
        raise ValueError(f"Неподдерживаемая форма массива: {arr.shape}")

    with Image.open(image_source) as im:
        im.info.pop("icc_profile", None)
        if im.mode == "RGBA":
            bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
            return Image.alpha_composite(bg, im.convert("RGBA")).convert("RGB")
        return im.convert("RGB")

def _to_rgb_pil_old(image_source, array_is_bgr: bool = False):
    img = image_source.copy()
    if isinstance(image_source, Image.Image):
        img = image_source.convert("RGB")
    elif isinstance(image_source, np.ndarray):
        img = Image.fromarray(image_source).convert("RGB")
    else:
        img = Image.open(image_source).convert("RGB")
    return img

def crop_game_window(
    image_source,
    target_text: str = "Albion *Online *Client",
    jump_threshold: float = 25.0,
    min_ocr_score: float = 0.6,
    exclude_titlebar: bool = False,
    fallback_aspect: float = 0.75,
):
    """Находит игровое окно по заголовку (OCR) при любом разрешении,

    уточняет его границы через NumPy и возвращает кортеж:
    (cropped_pil_image, window_rect_dict) или (None, None), если окно не найдено.

    image_source: путь к файлу (str / Path) или объект PIL.Image.Image.
    exclude_titlebar: если True, обрезает верхнюю полосу заголовка окна.
    """

    img = _to_rgb_pil(image_source, array_is_bgr=False)
    w_img, h_img = img.size

    # 1. Ищем заголовок в верхних 25% экрана
    top_scan_h = max(80, int(h_img * 0.25))
    top_crop = np.array(img.crop((0, 0, w_img, top_scan_h)))

    ocr = _get_ocr()
    ocr_result, _ = ocr(top_crop)
    if not ocr_result:
        return None, None


    pattern = re.compile(target_text, re.IGNORECASE)
    title_box = None
    best_score = -1.0

    for box, text, score in ocr_result:
        if pattern.search(text) and score >= min_ocr_score and score > best_score:
            xs = [pt[0] for pt in box]
            ys = [pt[1] for pt in box]
            title_box = (
                int(min(xs)),
                int(min(ys)),
                int(max(xs)),
                int(max(ys)),
            )
            best_score = float(score)

    if title_box is None:
        return None, None

    tx0, ty0, tx1, ty1 = title_box

    # 2. Уточняем границы всего окна по 1D-профилям яркости
    rgb = np.asarray(img, dtype=np.float32)
    gray = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    # Верхний край окна (идём вверх от текста заголовка)
    col_slice = slice(max(0, tx0), min(w_img, max(tx0 + 1, tx1)))
    row_prof = gray[:, col_slice].mean(axis=1)
    top = _find_edge_1d(row_prof, start=ty0, step=-1, min_jump=jump_threshold)
    top = max(0, min(top, ty0))

    # Область полосы заголовка для поиска левого и правого краёв окна
    bar_y0 = top
    bar_y1 = min(h_img, max(bar_y0 + 1, ty1 + max(2, int((ty1 - ty0) * 0.35))))
    bar_col_prof = gray[bar_y0:bar_y1, :].mean(axis=0)

    # Левый и правый края окна
    left = _find_edge_1d(bar_col_prof, start=tx0, step=-1, min_jump=jump_threshold)
    right = _find_edge_1d(bar_col_prof, start=tx1, step=1, min_jump=jump_threshold)

    if right <= left:
        left = max(0, tx0 - int(w_img * 0.1))
        right = min(w_img, tx1 + int(w_img * 0.1))

    # 3. Нижний край окна: ищем снизу вверх первый сильный перепад
    # ниже минимально разумной высоты окна
    # 3. Нижний край окна: ожидаем 16:9 (клиент Albion), уточняем перепадом рядом с ожидаемым местом
    win_w = max(1, right - left)
    margin_x = max(5, int(win_w * 0.05))
    inner_x0 = min(w_img - 1, left + margin_x)
    inner_x1 = max(inner_x0 + 1, right - margin_x)
    win_row_prof = gray[:, inner_x0:inner_x1].mean(axis=1)
    diffs = np.abs(np.diff(win_row_prof))

    expected_h = int(win_w * 9 / 16)  # 16:9 окно
    tol = max(20, int(expected_h * 0.05))  # допуск ±5%
    lo = min(h_img - 2, top + expected_h - tol)
    hi = min(h_img - 2, top + expected_h + tol)

    bottom = None
    for y in range(lo, hi + 1):  # сверху вниз, ближайший к ожидаемому
        if diffs[y] >= jump_threshold:
            bottom = y + 1
            break

    if bottom is None:
        bottom = min(h_img, top + expected_h)  # если перепада нет — берём пропорцию

    # 4. При необходимости отрезаем полосу заголовка
    if exclude_titlebar:
        bar_bottom = _find_edge_1d(
            row_prof, start=ty1, step=1, min_jump=jump_threshold
        )
        content_top = max(ty1, min(bottom - 10, bar_bottom))
    else:
        content_top = top

    rect = {
        "x": int(left),
        "y": int(content_top),
        "w": int(max(1, right - left)),
        "h": int(max(1, bottom - content_top)),
    }

    cropped = img.crop(
        (rect["x"], rect["y"], rect["x"] + rect["w"], rect["y"] + rect["h"])
    )
    return cropped, rect

import ast
import json
from pathlib import Path


def save(rect_data, out_path="/tmp/screen.json"):
    if isinstance(rect_data, str):
        # Поддерживаем и JSON-строку, и строку с одинарными кавычками вида "{'x': 610, ...}"
        try:
            rect_data = json.loads(rect_data)
        except json.JSONDecodeError:
            rect_data = ast.literal_eval(rect_data)

    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(rect_data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return str(target)

def main(screen=None):
    crop_img, rect = crop_game_window(screen, exclude_titlebar=True)
    if crop_img is not None:
        print("Найдено окно:", rect)
        # crop_img.save("log/screen.png")
        return crop_img, rect
    else:
        print("Окно не найдено")
    return None

def test(image_source):
    if isinstance(image_source, Image.Image):
        img = image_source.convert("RGB")
    elif isinstance(image_source, np.ndarray):
        img = Image.fromarray(image_source).convert("RGB")
    else:
        img = Image.open(image_source).convert("RGB")

    img.save("log/screen.png")

import libs.my_screen_capture
screen = "/home/user/Pictures/Screenshots/Screenshot from 2026-11-29 01-16-47.png"
# screen = "/home/user/Desktop/dev/workspace.py/PythonProject3/find/git/libs/log/200513.329803.screen.jpg"
if __name__ == "__main__":
    # screen = my_screen_capture()
    main(screen)
    # test(screen)