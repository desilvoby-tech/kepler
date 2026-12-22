# -*- coding: utf-8 -*-
"""Данные и фото для страниц моделей телефонов: content/models.json и assets/models/*.webp.
    python3 tools/models_from_shop.py ../kandix-shop
Берёт товары магазина shop.kandix.by (репозиторий kandix-shop): какие детали есть для модели, цены, маркировку, фото.
Запускать, когда в магазине обновились цены, затем собрать сайт (tools/mirror.py)."""
import collections, datetime, glob, hashlib, io, json, os, re, sys
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = os.path.abspath(sys.argv[1])
CATS = [('apple_iphone_moduli_zashchitnye_stekla_akkumulyatory', 12), ('samsung_moduli_akkumulyatory', 15),
        ('xiaomi_moduli_zashchitnye_stekla_akkumulyatory', 18), ('huawei_moduli_akkumulyatory', 15), ('zte_moduli_akkumulyatory', 12)]
OUTDIR = HERE + '/assets/models'
TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', 'a b v g d e e zh z i y k l m n o p r s t u f h c ch sh sch  y  e yu ya'.split(' ')))


def brand(m):
    """(страница бренда, имя модели, конец адреса)"""
    a = m.split()[0]
    if a == 'iPhone': b, n = 'remont-aifonov-v-gomele', m
    elif a == 'Samsung': b, n = 'samsung', 'Samsung Galaxy ' + m[8:].replace('CORE', 'Core')
    elif m.startswith('Xiaomi Poco'): b, n = 'roso', m[7:]
    elif a == 'Xiaomi': b, n = 'xiaomi', m.replace('Redmi Note 7/Note 7 Pro', 'Redmi Note 7')
    elif a in ('Huawei', 'Honor'): b, n = a.lower(), m
    else: b, n = 'realme', m.split(',')[0]
    s = n.replace('Samsung Galaxy ', 'galaxy ').lower().replace('+', ' plus ')
    if b in ('xiaomi', 'huawei', 'honor'): s = s.split(' ', 1)[1] if b != 'honor' else s
    return b, n, re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def screen(t):
    t = t.lower()
    if re.search(r'переклей|\bref\b', t): return 'Восстановленный оригинал'
    if re.search(r'сервисн|оригинал|service|\(sp\)', t): return 'Оригинал'
    if 'soft' in t: return 'Soft OLED'
    if 'hard' in t: return 'Hard OLED'
    if 'oled' in t: return 'OLED'
    if re.search(r'in-?cell|tft', t): return 'In-Cell'
    return 'Аналог'


KIND = [  # (ключ, раздел магазина, что должно быть в названии)
    ('screen', r'Дисплеи', r'^модул'), ('glass', r'Стёкла для переклейки', r'^стекло'), ('battery', r'Аккумуляторы', r'аккумулятор'),
    ('port', r'Шлейфы', r'системн\w+ раз'), ('cover', r'Задние', r'^задняя крышка'), ('case', r'Задние', r'^корпус'),
    ('camera', r'Камеры', r'^камера.*(задн|основн)'), ('camglass', r'Стёкла камер', r'^стекл\w+ (линзы |)камеры'),
    ('buzzer', r'Динамики', r'звонок|buzzer'), ('speaker', r'Динамики', r'^динамик'), ('button', r'Шлейфы', r'кнопк\w+ (включ|громк)')]
COLORS = [('чёрный', r'ч[её]рн|black'), ('белый', r'бел(ый|ая)|white'), ('синий', r'син(ий|яя)|blue'), ('голубой', r'голуб'), ('зелёный', r'зел[её]н|green'), ('красный', r'красн|\bred\)'),
          ('розовый', r'розов|pink'), ('фиолетовый', r'фиолет|purple|сирен'), ('жёлтый', r'ж[её]лт|yellow'), ('серый', r'сер(ый|ая)\b|графит'), ('золотой', r'золот|gold'), ('серебристый', r'серебр|silver')]
saved = {}


def photo(slug, fn):
    f = f'{SHOP}/img/{slug}/{fn}'
    if not fn or not os.path.exists(f): return ''
    raw = open(f, 'rb').read()
    k = hashlib.md5(raw).hexdigest()[:12]
    if k not in saved:
        im = Image.open(io.BytesIO(raw)).convert('RGB')
        box = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).convert('L').point(lambda v: 255 if v > 14 else 0).getbbox()   # белые поля
        if box: im = im.crop(box)
        im.thumbnail((300, 300), Image.LANCZOS)
        c = Image.new('RGB', (320, 320), 'white'); c.paste(im, ((320 - im.width) // 2, (320 - im.height) // 2))
        c.save(f'{OUTDIR}/{k}.webp', quality=74, method=6)
        saved[k] = 1
    return k


os.makedirs(OUTDIR, exist_ok=True)
for f in glob.glob(OUTDIR + '/*.webp'): os.remove(f)
out = []
for cat, least in CATS:
    d = json.load(open(f'{SHOP}/c/{cat}/items.json', encoding='utf-8'))
    cnt = collections.Counter(m for i in d['i'] for m in i[3])
    for mi, n in cnt.items():
        if n < least: continue
        b, name, slug = brand(d['m'][mi])
        its = [(d['t'][i[5]] if i[5] >= 0 else '', i[1], float(i[2].replace(',', '.')), len(i[3]), i[0], i[8]) for i in d['i'] if mi in i[3]]
        rec = dict(b=b, n=name, s=slug, cnt=n, k={})
        for key, sec, pat in KIND:
            L = sorted((x for x in its if re.search(sec, x[0]) and re.search(pat, x[1], re.I) and not re.search(r'упаковк|\d+ ?шт|защитн', x[1], re.I)), key=lambda x: (x[3], x[2]))
            if key == 'battery': L = [x for x in its if x in L and not re.search(r'ячейка|скотч|плата', x[1], re.I)]
            if not L: continue
            v = dict(lo=min(x[2] for x in L), hi=max(x[2] for x in L), c=len(L))
            v['p'] = next((p for x in sorted(L, key=lambda x: x[3]) for p in [photo(x[4], x[5])] if p), '')
            if key == 'screen':
                q = collections.defaultdict(list)
                for x in L: q[screen(x[1])].append(x)
                v['q'] = sorted([[a, min(y[2] for y in z), max(y[2] for y in z), next((p for y in sorted(z, key=lambda y: y[3]) for p in [photo(y[4], y[5])] if p), '')] for a, z in q.items()], key=lambda x: x[1])
            if key == 'battery':
                mk = collections.Counter(m[0] for x in L if x[3] <= 6 for m in [re.match(r'(?=[^ ]*\d)[A-Z][A-Za-z0-9-]{3,17}\b', x[1])] if m).most_common(2)
                v['m'] = mk[0][0] if mk and (len(mk) == 1 or mk[0][1] > mk[1][1]) else ''
                v['a'] = sorted({int(m) for x in L if x[3] <= 6 for m in re.findall(r'\b([2-7]\d{3}) ?m[aA]h', x[1])})
            if key == 'cover': v['col'] = [c for c, r in COLORS if any(re.search(r, x[1], re.I) for x in L)]
            rec['k'][key] = v
        codes = collections.Counter(c for x in its if x[3] == 1 for par in re.findall(r'\(([^()]*)\)', x[1])
                                    for c in set(re.findall(r'\b(?:A\d{4}|[A-Z]\d{3}[A-Z]{1,2}|RMX\d{4}|[A-Z]{3}-[A-Z]{1,2}\d{1,2}[A-Z]?|[A-Z0-9]{8,12}[A-Z]|[A-Z]{2}\d[a-z])\b', par)))
        rec['codes'] = [('SM-' + c if b == 'samsung' else c) for c, z in codes.most_common(4) if z >= 2]
        rec['img'] = next((rec['k'][k]['p'] for k in ('cover', 'case', 'screen', 'battery') if rec['k'].get(k, {}).get('p')), '')
        if {'screen', 'battery'} <= set(rec['k']) and rec['img']: out.append(rec)
# все остальные модели из магазина (отдельной страницы нет): для поиска и списков «все модели»
more = {}
for cat, _ in CATS:
    d = json.load(open(f'{SHOP}/c/{cat}/items.json', encoding='utf-8'))
    for mi in sorted({m for i in d['i'] for m in i[3]}):
        b, name, slug = brand(d['m'][mi])
        if '"' in name: name = re.sub(r' *[0-9.]+"', '', name)
        lo = {}
        for i in d['i']:
            if mi not in i[3]: continue
            t = d['t'][i[5]] if i[5] >= 0 else ''
            for key, sec, pat in KIND[:3:2]:
                if re.search(sec, t) and re.search(pat, i[1], re.I) and not re.search(r'упаковк|\d+ ?шт|защитн|ячейка|скотч|плата', i[1], re.I):
                    x = float(i[2].replace(',', '.')); lo[key] = min(x, lo.get(key, x))
        if not lo: continue
        v = more.setdefault((b, slug), dict(b=b, n=name, s=slug, lo=lo))
        for key, sec, pat in (KIND[4], KIND[5], KIND[0]):          # фото: крышка, корпус, экран
            if 'im' in v: break
            L = sorted((i for i in d['i'] if mi in i[3] and i[5] >= 0 and re.search(sec, d['t'][i[5]]) and re.search(pat, i[1], re.I)), key=lambda i: len(i[3]))
            p = next((p for i in L for p in [photo(i[0], i[8])] if p), '')
            if p: v['im'] = [key, p]
seen = {}
for r in sorted(out, key=lambda r: -r['cnt']): seen.setdefault((r['b'], r['s']), r)
out = sorted(seen.values(), key=lambda r: (r['b'], -r['cnt'], r['n']))
more = [v for k, v in sorted(more.items()) if k not in {(r['b'], r['s']) for r in out}]
json.dump(dict(date=datetime.date.today().isoformat(), items=out, more=more), open(HERE + '/content/models.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0, separators=(',', ':'))
print('в списках ещё', len(more), collections.Counter(r['b'] for r in more))
print('моделей', len(out), collections.Counter(r['b'] for r in out), 'фото', len(saved), 'КБ', sum(os.path.getsize(f) for f in glob.glob(OUTDIR + '/*.webp')) // 1024)
