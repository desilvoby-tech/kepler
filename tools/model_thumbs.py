#!/usr/bin/env python3
"""Миниатюры моделей assets/thumbs/<slug>.webp (вид сзади и спереди) из фото задних крышек (или экранов) магазина (assets/models).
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
    # хвосты шлейфов сверху/снизу отрезаем
    wide = np.where((mask[y:y + h, x:x + w] > 0).sum(axis=1) > w * .72)[0]
    if len(wide):
        y, h = y + wide[0], wide[-1] - wide[0] + 1
        mask[:y] = 0
        mask[y + h:] = 0
    # белый телефон на белом фоне вырезается с дырами — берём ровный скруглённый прямоугольник
    if (mask[y:y + h, x:x + w] > 0).mean() < .9 or (holes and np.median(img.min(axis=2)[mask > 0]) > 215):
        r = w // 8
        mask[:] = 0
        cv2.rectangle(mask, (x + r, y), (x + w - r - 1, y + h - 1), 255, -1)
        cv2.rectangle(mask, (x, y + r), (x + w - 1, y + h - r - 1), 255, -1)
        for cx in (x + r, x + w - r - 1):
            for cy in (y + r, y + h - r - 1):
                cv2.circle(mask, (cx, cy), r, 255, -1, cv2.LINE_AA)
    if holes:
        cameras(img, mask)
    a = cv2.GaussianBlur(cv2.erode(mask, np.ones((3, 3), np.uint8)), (3, 3), 0)
    rgba = np.dstack([img, a])[y:y + h, x:x + w]
    k = (S - 16) / h
    size = (max(1, round(w * k)), S - 16)
    back = cv2.resize(rgba, size, interpolation=cv2.INTER_AREA)
    body = back[..., 3]
    tone = np.median(back[..., :3][body > 200], axis=0)
    face = front(body, tone)
    if not holes:                       # крышки нет: только вид спереди
        return paste([(face, (S - size[0]) // 2, 8)])
    fw, fh = round(size[0] * .94), round(size[1] * .94)
    face = cv2.resize(face, (fw, fh), interpolation=cv2.INTER_AREA)
    shift = round(size[0] * .52)
    x0 = max(0, (S - size[0] - shift) // 2)
    return paste([(face, x0 + size[0] + shift - fw, 8 + (size[1] - fh) // 2), (back, x0, 8)])


def front(alpha, tone):
    """Вид спереди по контуру крышки: тёмная рамка и цветные обои в тон корпуса."""
    h, w = alpha.shape
    hsv = cv2.cvtColor(np.uint8([[tone]]), cv2.COLOR_BGR2HSV)[0, 0]
    hue = int(hsv[0]) if hsv[1] > 40 else 110
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (xx / w * .55 + yy / h * .75) / 1.3
    wave = np.sin((t * 2.2 + .25 * np.sin(yy / h * 6)) * np.pi)
    wall = np.dstack([(hue + t * 34 - 12 + wave * 6) % 180, 150 + 70 * t, 90 + 130 * np.clip(.5 + .5 * wave, 0, 1)]).astype(np.uint8)
    wall = cv2.cvtColor(wall, cv2.COLOR_HSV2BGR)
    b = max(3, w // 28)
    screen = cv2.erode(np.where(alpha > 128, 255, 0).astype(np.uint8), np.ones((b * 2 + 1, b * 2 + 1), np.uint8),
                       borderType=cv2.BORDER_CONSTANT, borderValue=0)
    img = np.full((h, w, 3), (20, 17, 16), np.uint8)
    img[screen > 0] = wall[screen > 0]
    cv2.circle(img, (w // 2, b * 3), max(2, w // 34), (12, 10, 10), -1, cv2.LINE_AA)
    return np.dstack([img, alpha])


def paste(layers):
    canvas = np.zeros((S, S, 4), np.float32)
    for rgba, ox, oy in layers:
        h, w = rgba.shape[:2]
        w = min(w, S - ox)
        src = rgba[:, :w].astype(np.float32)
        dst = canvas[oy:oy + h, ox:ox + w]
        al, ad = src[..., 3:4] / 255, dst[..., 3:4] / 255
        out = al + ad * (1 - al)
        dst[..., :3] = (src[..., :3] * al + dst[..., :3] * ad * (1 - al)) / np.maximum(out, 1e-6)
        dst[..., 3:4] = out * 255
    return canvas.round().astype(np.uint8)


def main():
    OUT.mkdir(exist_ok=True)
    db = json.loads((ROOT / 'content/models.json').read_text(encoding='utf-8'))
    items, extra = db['items'], 0
    for r in db.get('more', []):                        # модели без своей страницы: <бренд>-<модель>.webp
        key, p = r.get('im') or ('', '')
        for close in (5, 1):
            t = thumb(SRC / f'{p}.webp', key != 'screen', close) if p else None
            if t is not None:
                cv2.imwrite(str(OUT / f"{r['b']}-{r['s']}.webp"), t, [cv2.IMWRITE_WEBP_QUALITY, 86])
                extra += 1
                break
    print('для списков', extra, 'из', len(db.get('more', [])))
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
