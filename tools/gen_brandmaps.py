"""Карты «марка -> страница марки» для поиска по марке и модели (assets/dev/brandmap-*.json).
Запуск после сборки: python3 tools/gen_brandmaps.py  (читает dist/ и каталог моделей)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brand_hubs
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEV = os.path.join(ROOT, 'assets', 'dev')
n = 0
for f in sorted(os.listdir(DEV)):
    m = re.fullmatch(r'models-(.+)\.json', f)
    if not m or re.search(r'\.\d+\.json$', f): continue
    base = m[1]
    sec = '/remont-' + base.replace('remont-', '') + '/' if not base.startswith('remont-') else '/' + base + '/'
    sec = '/remont-' + base + '/' if os.path.isdir(os.path.join(ROOT, 'dist', 'remont-' + base)) else '/' + base + '/'
    d = os.path.join(ROOT, 'dist', sec.strip('/'))
    if not os.path.isdir(d): continue
    have = {x for x in os.listdir(d) if os.path.exists(os.path.join(d, x, 'index.html'))}
    rows = json.load(open(os.path.join(DEV, f), encoding='utf-8'))
    out = {}
    for b in sorted({r[0] for r in rows}):
        for s in (brand_hubs.slug(re.sub(r'\s*\(.*?\)', '', b).strip()), brand_hubs.slug(b)):
            if s in have:
                out[b] = sec + s + '/'; break
    if out:
        json.dump(out, open(os.path.join(DEV, f'brandmap-{base}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        n += 1; print(base, len(out), 'из', len({r[0] for r in rows}))
print('файлов', n)
