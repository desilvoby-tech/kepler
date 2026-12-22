#!/usr/bin/env python3
"""Миниатюры моделей assets/thumbs/<slug>.webp из фото задних крышек (или экранов) магазина (assets/models).
Запуск после models_from_shop.py: python3 tools/model_thumbs.py  (нужны opencv и numpy)."""
import json, pathlib, cv2, numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT, S = ROOT / 'assets/models', ROOT / 'assets/thumbs', 320


def parts(img, close=5, holes=True):
    m = (img.min(axis=2) < 246).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    res = []
    for c in cs:
        x, y, w, h = cv2.boundingRect(c)
        area = cv2.contourArea(c)
        if h < img.shape[0] * .6 or area < .55 * w * h or not .35 < w / h < .72:
            continue
        f = np.zeros(m.shape, np.uint8)
        cv2.drawContours(f, [c], -1, 255, -1)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        inner = cv2.erode(f, np.ones((9, 9), np.uint8))
        inner[y + h * 4 // 10:, :] &= 255
        detail = np.abs(cv2.Laplacian(g, cv2.CV_32F))[inner > 0].mean()
        res.append((detail if holes else g[f > 0].mean(), x, y, w, h, f))
    return res


def lens(img, cx, cy, r):
    for k, col in ((1.0, (58, 52, 48)), (.86, (22, 18, 16)), (.55, (48, 34, 28)), (.3, (20, 12, 10))):
        cv2.circle(img, (cx, cy), max(1, int(r * k)), col, -1, cv2.LINE_AA)
    cv2.circle(img, (cx - r // 4, cy - r // 4), max(1, r // 8), (190, 170, 150), -1, cv2.LINE_AA)


def cameras(img, mask):
    """Белые отверстия под камеры на фото крышки закрываем нарисованными объективами."""
    inner = cv2.erode(mask, np.ones((5, 5), np.uint8))
    white = ((img.min(axis=2) > 236) & (inner > 0)).astype(np.uint8) * 255
    if white.sum() / 255 > .12 * (mask > 0).sum():        # белый телефон — не трогаем
        return
    cs, _ = cv2.findContours(white, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    ys = np.where(mask.any(axis=1))[0]
    light = np.median(img.min(axis=2)[mask > 0]) > 190    # светлая крышка: закрашиваем только круглые отверстия
    for c in cs:
        x, y, w, h = cv2.boundingRect(c)
        a = cv2.contourArea(c)
        if a < 30 or y > ys[0] + (ys[-1] - ys[0]) * .45:
            continue
        if .75 < w / h < 1.33 and a > .65 * w * h and w < img.shape[1] * .14:
            lens(img, x + w // 2, y + h // 2, max(w, h) // 2 + 1)
        elif not light and a > .72 * w * h:               # большое окно блока камер
            cv2.drawContours(img, [c], -1, (30, 26, 24), -1, cv2.LINE_AA)
            r = int(min(w, h) * (.2 if min(w, h) > 30 else .32))
            if r > 3:
                pts = [(x + w // 2, y + h // 3), (x + w // 2, y + h * 2 // 3)] if h >= w else [(x + w // 3, y + h // 2), (x + w * 2 // 3, y + h // 2)]
                for px, py in pts:
                    lens(img, px, py, r)


def thumb(path, holes=True, close=5):
    img = cv2.imread(str(path))
    if img is None:
        return None
    img = cv2.resize(img, (640, 640), interpolation=cv2.INTER_CUBIC)
    p = parts(img, close, holes)
    if not p:
        return None
    _, x, y, w, h, mask = min(p, key=lambda t: t[0])
    if holes:
        cameras(img, mask)
    a = cv2.GaussianBlur(cv2.erode(mask, np.ones((3, 3), np.uint8)), (3, 3), 0)
    rgba = np.dstack([img, a])[y:y + h, x:x + w]
    k = (S - 24) / h
    rgba = cv2.resize(rgba, (max(1, round(w * k)), S - 24), interpolation=cv2.INTER_AREA)
    canvas = np.zeros((S, S, 4), np.uint8)
    cv2.circle(canvas, (S // 2, S // 2), S // 2 - 14, (248, 243, 240, 255), -1, cv2.LINE_AA)
    th, tw = rgba.shape[:2]
    ox, oy = (S - tw) // 2, (S - th) // 2
    al = rgba[..., 3:4].astype(np.float32) / 255
    dst = canvas[oy:oy + th, ox:ox + tw]
    dst[..., :3] = (rgba[..., :3] * al + dst[..., :3] * (1 - al)).astype(np.uint8)
    dst[..., 3] = np.maximum(dst[..., 3], rgba[..., 3])
    return canvas


def main():
    OUT.mkdir(exist_ok=True)
    items = json.loads((ROOT / 'content/models.json').read_text(encoding='utf-8'))['items']
    miss = []
    for r in items:
        t = None
        # сначала задняя крышка, если не вырезается — экран (вид спереди)
        for key, holes in (('cover', True), ('case', True), ('screen', False)):
            p = r['k'].get(key, {}).get('p')
            for close in (5, 1):
                if p and t is None:
                    t = thumb(SRC / f'{p}.webp', holes, close)
        if t is None:
            miss.append(r['s'])
            continue
        cv2.imwrite(str(OUT / f"{r['s']}.webp"), t, [cv2.IMWRITE_WEBP_QUALITY, 86])
    print(len(items) - len(miss), 'миниатюр; не получились:', len(miss), miss)


if __name__ == '__main__':
    main()
