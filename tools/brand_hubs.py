"""Страницы марок с выбором модели для всей техники из каталога моделей (27.12.2026).

Пример: /remont-printerov/xerox/ — «Ремонт принтеров Xerox в Гомеле»: список моделей в HTML
(видно поисковикам), поиск по моделям с уже выбранной маркой, частые поломки, FAQ и FAQPage.
Страниц отдельных моделей здесь нет. Телефоны, планшеты и ноутбуки делает device_catalog.py,
компьютеры (сотни тысяч сборок магазинов) не трогаем.

Подключается из extra_pages.py: pages(), decorate().
"""
import html, json, os, re
from collections import Counter

E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEV = os.path.join(ROOT, 'assets', 'dev')
MIN_MODELS = 3                       # марки с меньшим числом моделей пропускаем
ALWAYS = {('remont-printerov', 'samsung')}   # нужны, даже если моделей в каталоге мало
LIST_LIMIT = 30                      # примеров моделей в HTML

# раздел -> (что ремонтируем, родительный падеж ед. числа, частые поломки)
CATS = {
    'remont-boylerov': ('бойлеров', 'бойлера', ['не греет воду', 'течёт бак или фланец', 'выбивает автомат', 'изношен тэн или магниевый анод']),
    'remont-duhovyh-shkafov': ('духовых шкафов', 'духового шкафа', ['не греет', 'не работает конвекция', 'не держит температуру', 'не горит лампа', 'не включается']),
    'remont-elektrotransporta': ('электротранспорта', 'электротранспорта', ['не включается', 'не едет', 'изношен аккумулятор', 'не работает контроллер или мотор-колесо']),
    'remont-gejmpadov': ('геймпадов', 'геймпада', ['дрейф стиков', 'не работают кнопки', 'не подключается', 'не заряжается']),
    'remont-hlebopechek': ('хлебопечек', 'хлебопечки', ['не месит тесто', 'не печёт', 'подгорает', 'не включается']),
    'remont-holodilnikov': ('холодильников', 'холодильника', ['не морозит', 'течёт', 'сильно шумит', 'постоянно работает компрессор', 'не включается']),
    'remont-ibp': ('ИБП', 'ИБП', ['не держит заряд', 'пищит', 'не включается', 'не переключается на батарею']),
    'remont-igrovyh-pristavok': ('игровых приставок', 'игровой приставки', ['перегревается и шумит', 'не включается', 'не читает диски', 'не работает HDMI', 'не работает геймпад или USB']),
    'remont-kofemashin': ('кофемашин', 'кофемашины', ['не греет', 'течёт', 'не мелет зёрна', 'показывает ошибку', 'чистка от накипи']),
    'remont-kondicionerov': ('кондиционеров', 'кондиционера', ['не охлаждает', 'течёт вода', 'шумит', 'не включается', 'нужна заправка фреоном']),
    'remont-kuhonnyh-kombajnov': ('кухонных комбайнов', 'кухонного комбайна', ['не включается', 'гудит, но не вращает', 'не работает регулятор скорости', 'износ шестерён']),
    'remont-mikrovolnovok-v-gomele': ('микроволновых печей', 'микроволновой печи', ['не греет', 'искрит', 'не вращается тарелка', 'не включается']),
    'remont-monitorov': ('мониторов', 'монитора', ['нет изображения', 'мигает или рябит экран', 'не включается', 'полосы и пятна на матрице', 'не горит подсветка']),
    'remont-myasorubok': ('мясорубок', 'мясорубки', ['гудит, но не крутит', 'не проворачивает мясо', 'перегревается', 'сломалась шестерня']),
    'remont-plit': ('электроплит', 'электроплиты', ['не включается конфорка', 'не работает духовка', 'выбивает автомат', 'не работают переключатели']),
    'remont-posudomoechnyh-mashin': ('посудомоечных машин', 'посудомоечной машины', ['не сливает воду', 'не греет', 'течёт', 'не включается', 'показывает ошибку']),
    'remont-printerov': ('принтеров', 'принтера', ['не печатает', 'жуёт бумагу', 'полосы на отпечатках', 'не видит картридж', 'показывает ошибку']),
    'remont-pylesosov-v-gomele': ('пылесосов', 'пылесоса', ['не включается', 'слабо всасывает', 'выключается во время работы', 'износ аккумулятора', 'робот не едет и не заряжается']),
    'remont-stiralnyh-mashin': ('стиральных машин', 'стиральной машины', ['не сливает воду', 'не отжимает', 'течёт', 'шумит', 'не включается']),
    'remont-sushilnyh-mashin-v-gomele': ('сушильных машин', 'сушильной машины', ['не сушит', 'не греет', 'не вращается барабан', 'течёт', 'показывает ошибку']),
    'remont-televizorov': ('телевизоров', 'телевизора', ['не включается', 'нет изображения', 'нет звука', 'полосы на экране', 'не горит подсветка']),
    'remont-varochnyh-panelej': ('варочных панелей', 'варочной панели', ['не включается конфорка', 'не держит мощность', 'показывает ошибку', 'не реагирует сенсор']),
    'remont-vytyazhek-v-gomele': ('вытяжек', 'вытяжки', ['не включается', 'плохо тянет', 'шумит и вибрирует', 'не горит подсветка']),
}

# именительный падеж мн. числа — для «Ремонтируем …» и «Ремонтируете …»
NOM = {'remont-boylerov': 'бойлеры', 'remont-duhovyh-shkafov': 'духовые шкафы', 'remont-elektrotransporta': 'электротранспорт',
       'remont-gejmpadov': 'геймпады', 'remont-hlebopechek': 'хлебопечки', 'remont-holodilnikov': 'холодильники', 'remont-ibp': 'ИБП',
       'remont-igrovyh-pristavok': 'игровые приставки', 'remont-kofemashin': 'кофемашины', 'remont-kondicionerov': 'кондиционеры',
       'remont-kuhonnyh-kombajnov': 'кухонные комбайны', 'remont-mikrovolnovok-v-gomele': 'микроволновые печи', 'remont-monitorov': 'мониторы',
       'remont-myasorubok': 'мясорубки', 'remont-plit': 'электроплиты', 'remont-posudomoechnyh-mashin': 'посудомоечные машины',
       'remont-printerov': 'принтеры', 'remont-pylesosov-v-gomele': 'пылесосы', 'remont-stiralnyh-mashin': 'стиральные машины',
       'remont-sushilnyh-mashin-v-gomele': 'сушильные машины', 'remont-televizorov': 'телевизоры', 'remont-varochnyh-panelej': 'варочные панели',
       'remont-vytyazhek-v-gomele': 'вытяжки'}


def models_word(n):
    if n % 10 == 1 and n % 100 != 11:
        return f'{n} модель'
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return f'{n} модели'
    return f'{n} моделей'


_TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
               ['a', 'b', 'v', 'g', 'd', 'e', 'e', 'zh', 'z', 'i', 'y', 'k', 'l', 'm', 'n', 'o', 'p', 'r', 's', 't', 'u', 'f', 'h', 'ts', 'ch', 'sh', 'sch', '', 'y', '', 'e', 'yu', 'ya']))


def slug(text):
    t = ''.join(_TR.get(c, c) for c in text.lower())
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


_cache = {}


def catalog(model_index):
    """sec -> [{slug, name, raw, models}], по убыванию числа моделей."""
    if _cache:
        return _cache
    for sec in CATS:
        fn = model_index.get('/' + sec + '/')
        if not fn:
            continue
        rows = json.load(open(os.path.join(DEV, fn), encoding='utf-8'))
        res = {}
        for r in rows:
            name = re.sub(r'\s*\(.*?\)', '', r[0]).strip()
            s = slug(name)
            if s:
                res.setdefault(s, []).append(r)
        out = []
        for s, rr in res.items():
            raw = Counter(r[0] for r in rr).most_common(1)[0][0]
            seen_n, rows_b = set(), []
            for r in sorted((r for r in rr if r[0] == raw), key=lambda x: x[1].lower()):
                if r[1] not in seen_n:
                    seen_n.add(r[1]); rows_b.append(r)
            mine = [r[1] for r in rows_b]
            if len(mine) >= MIN_MODELS or (sec, s) in ALWAYS:
                out.append(dict(slug=s, name=re.sub(r'\s*\(.*?\)', '', raw).strip(), raw=raw, models=mine, rows=rows_b, fn=fn))
        out.sort(key=lambda b: (-len(b['models']), b['name'].lower()))
        _cache[sec] = out
    return _cache


def _faq_ld(faq):
    return json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
        ensure_ascii=False).replace('</', '<\\/')


import seo_articles
import service_mode

WIDTH_CSS = ('<style id="bh-width">.kpc[data-bh-complete],.kpc[data-more-pages],.kpc[data-all-brands],.km-select{max-width:1200px;margin-left:auto;margin-right:auto;'
             'padding-left:16px;padding-right:16px;box-sizing:border-box}.bh-article h3{font-size:19px;margin:20px 0 6px}.bh-article ul{padding-left:20px}</style>')

LOGO = 'https://kepler.by/wp-content/uploads/2023/03/logo.png'
_chunks = {}
_hub = {}


def photo_url(fn, r, remote=False):
    """Адрес фото модели в каталоге Onlíner (как в поиске по моделям) или ''."""
    ref = r[3] if len(r) > 3 else ''
    if isinstance(ref, int):
        n = ref // 800
        key = (fn, n)
        if key not in _chunks:
            f = os.path.join(DEV, fn[:-5] + f'.{n}.json')
            _chunks[key] = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []
        ch = _chunks[key]
        ref = ch[ref % 800] if ref % 800 < len(ch) else ''
    if not (isinstance(ref, str) and ref):
        return ''
    u = 'https://imgproxy.onliner.by/' + ref
    if remote:
        return u
    import hashlib
    h = hashlib.sha1(u.encode()).hexdigest()[:16]
    loc = f'/assets/dev/mp/{h[:2]}/{h}.webp'
    return loc if os.path.exists(os.path.join(ROOT, loc.lstrip('/'))) else u


def _rate(raw):
    """Цена как в самом разделе: то же правило ×0,6 и «от», что в extra_pages.starting_price."""
    m = re.fullmatch(r'(?:от )?(\d+(?:[.,]\d+)?) BYN', raw)
    if not m:
        return raw
    v = f"{round(float(m[1].replace(',', '.')) * 60 + 1e-6) / 100:.2f}".removesuffix('.00').replace('.', ',')
    return f'от {v} BYN'


def hub_info(sec):
    """Картинка для соцсетей и таблица цен со страницы раздела (если у раздела она есть)."""
    if sec in _hub:
        return _hub[sec]
    img, rows = LOGO, []
    f = os.path.join(ROOT, 'src', 'wpmirror', 'html', sec, 'index.html')
    if os.path.exists(f):
        h = open(f, encoding='utf-8').read()
        m = re.search(r'<meta property=.og:image. content=.([^"\']+)', h)
        if m and 'price.png' not in m[1]:
            img = m[1]
        for t in re.findall(r'<table.*?</table>', h, flags=re.S):
            for tr in re.findall(r'<tr.*?</tr>', t, flags=re.S):
                c = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S)]
                c = [x for x in c if x and x != 'Заказать ремонт']
                if len(c) >= 2 and c[0] != 'Поломка/неисправность' and c[1] != '-':
                    rows.append((c[0], _rate(c[1])))
    _hub[sec] = (img, rows)
    return _hub[sec]


def polish_head(h, title, desc, keywords, image, alt):
    """Мета-теги как у страниц телефонов: keywords, Open Graph, Twitter."""
    if 'name="keywords"' in h:
        return h
    h = re.sub(r'<meta property="og:image[^>]*>\s*', '', h)
    h = re.sub(r'<meta name="twitter:(?:title|description|image)[^>]*>\s*', '', h)
    h = h.replace('<meta property="og:type" content="article" />', '<meta property="og:type" content="website" />')
    a = E(alt, quote=True)
    extra = (f'<meta name="keywords" content="{E(keywords, quote=True)}" />\n'
             f'<meta property="og:image" content="{E(image, quote=True)}" />\n<meta property="og:image:alt" content="{a}" />\n'
             f'<meta name="twitter:title" content="{E(title, quote=True)}" />\n<meta name="twitter:description" content="{E(desc, quote=True)}" />\n'
             f'<meta name="twitter:image" content="{E(image, quote=True)}" />\n<meta name="twitter:image:alt" content="{a}" />\n')
    return h.replace('</head>', extra + '</head>', 1)


def _keywords(h1, name, gen, what, faults, models):
    base = f'ремонт {gen} {name}'
    kw = [base, f'{base} в Гомеле', f'сервис {gen} {name} Гомель', f'{name} ремонт Гомель', f'сервисный центр {name} Гомель']
    kw += [f'{gen} {name} {x.lower()}' for x in faults[:3]]
    kw += [f'ремонт {m}' for m in models[:3]]
    return ', '.join(kw)


CSS = ('<style>.bh-models{columns:2 220px;gap:20px;padding-left:18px;margin:12px 0}.bh-models li{margin:3px 0}'
       '.bh-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:14px 0}'
       '.bh-cards a{display:block;background:#fff;border:1px solid #c9dfce;border-radius:12px;padding:10px;color:#304338!important;text-decoration:none;text-align:center;font-size:14px}'
       '.bh-cards img{display:block;width:100%;height:120px;object-fit:contain;margin:0 auto 8px}'
       '.bh-stats{display:flex;flex-wrap:wrap;gap:12px;margin:14px 0}.bh-stats div{background:#f1f8f2;border-radius:12px;padding:12px 16px;min-width:150px}'
       '.bh-stats b{display:block;font-size:18px}.bh-price{width:100%;border-collapse:collapse;margin:12px 0}.bh-price td,.bh-price th{border-bottom:1px solid #d5e4d7;padding:8px;text-align:left}'
       '.bh-steps{counter-reset:s;padding-left:0;list-style:none}.bh-steps li{counter-increment:s;margin:10px 0;padding-left:44px;position:relative}'
       '.bh-steps li:before{content:counter(s);position:absolute;left:0;top:0;width:32px;height:32px;border-radius:50%;background:#088023;color:#fff;text-align:center;line-height:32px;font-weight:bold}</style>')


def _models_html(b, path):
    """Выбор модели: карточки с фото, остальные модели списком (всё в HTML для поисковиков)."""
    cards = []
    for r in b['rows']:
        u = photo_url(b['fn'], r)
        if u:
            cards.append(f'<a href="{path}?model={E(str(r[2]), quote=True)}"><img src="{E(u, quote=True)}" alt="{E(r[1], quote=True)}" loading="lazy" referrerpolicy="no-referrer" width="150" height="120"><span>{E(r[1])}</span></a>')
        if len(cards) >= 12:
            break
    shown = {re.sub(r'.*alt="([^"]*)".*', r'\1', c, flags=re.S) for c in cards}
    rest = [m for m in b['models'] if E(m, quote=True) not in shown][:LIST_LIMIT]
    out = f'{CSS}<div data-brand-models><h2>Выберите модель {E(b["name"])}</h2>'
    if cards:
        out += f'<div class="bh-cards">{"".join(cards)}</div>'
    out += f'<p>В каталоге {models_word(len(b["models"]))} {E(b["name"])}. Не нашли свою — выберите её в поиске ниже или назовите при записи.</p>'
    if rest:
        out += f'<h2>Ещё модели {E(b["name"])}</h2><ul class="bh-models">{"".join(f"<li>{E(m)}</li>" for m in rest)}</ul>'
    return out + '</div>'


def _grid(items):
    return '<div class="ke-exchange">' + ''.join(f'<a href="{u}"><b>{E(t)}</b></a>' for t, u in items) + '</div>'


def _price_html(sec, gen, name):
    img, rows = hub_info(sec)
    if not rows and sec in seo_articles.REPAIRS:
        tr = ''.join(f'<tr><td>{E(x)}</td><td>{(f"от {seo_articles.PRICES[sec][x]} BYN" if x in seo_articles.PRICES.get(sec, {}) else "Бесплатно при ремонте" if x.startswith("Диагностика") else "После диагностики")}</td></tr>' for x in seo_articles.REPAIRS[sec])
        return (f'<h2>Цены на ремонт {E(gen)} {E(name)}</h2><table class="bh-price"><caption>Виды ремонта{" (ориентировочные цены)" if sec in seo_articles.PRICES else ""}</caption>'
                f'<tr><th>Вид ремонта</th><th>Стоимость</th></tr>{tr}</table>'
                f'<p>Стоимость зависит от модели и цены детали: мастер называет точную сумму и срок после диагностики, до начала работ.</p>')
    if not rows:
        return (f'<h2>Цены на ремонт {E(gen)} {E(name)}</h2><p>Стоимость зависит от причины поломки и цены детали. '
                f'Диагностика при ремонте бесплатна, а сумму и срок мы называем до начала работ.</p>')
    tr = ''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td></tr>' for a, b in rows[:40])
    return (f'<h2>Цены на ремонт {E(gen)} {E(name)}</h2><table class="bh-price"><caption>Стоимость работы без запчастей</caption>'
            f'<tr><th>Поломка / неисправность</th><th>Стоимость ремонта</th></tr>{tr}</table>'
            f'<p>Точную сумму и срок называем после диагностики, до начала работ.</p>')


def _min_price(sec):
    nums = [int(float(m[1].replace(',', '.'))) for a, b in hub_info(sec)[1] for m in [re.search(r'(\d+(?:,\d+)?)\s*BYN', b)] if m]
    return min(nums) if nums else 0


def _tail(name, gen, tel, sec=''):
    import service_mode as sm
    return (f'<h2>Этапы работы</h2><ol class="bh-steps">'
            f'<li><b>Бесплатная консультация.</b> Расскажите о проблеме по телефону или онлайн — назовём ориентировочную стоимость.</li>'
            f'<li>{sm.step2(sec, gen)}</li>'
            f'<li><b>Диагностика и согласование.</b> Проведём диагностику (при ремонте бесплатно), согласуем стоимость и срок.</li>'
            f'<li>{sm.step4(sec)}</li></ol>'
            f'<h2>Почему выбирают нас для ремонта {E(name)} в Гомеле</h2><ul>'
            f'<li>Диагностика и ремонт в одном сервисе, стоимость называем до начала работ.</li>'
            f'<li>Подбираем детали под вашу модель {E(name)}.</li>'
            f'<li>Гарантия на выполненную работу и установленные детали.</li>'
            f'<li>{sm.place_bullet(sec)}</li></ul>'
            f'<h2>Как нас найти</h2><p>{sm.find_us(sec)} Телефон: <a href="tel:{tel}">{E(tel)}</a>.</p>')


def pages(render, ctx, model_index, add_picker, seen, wp_paths):
    """Генератор (path, html) для марок, которых ещё нет на сайте."""
    import more_pages
    ex, popup, tel = ctx['EX_STYLE'], ctx['POPUP'], ctx['TEL']
    cat = catalog(model_index)
    for sec, brands in cat.items():
        what, gen, faults = CATS[sec]
        nom = NOM[sec]
        root = f'/{sec}/'
        hub_name = nom[0].upper() + nom[1:]
        fault_pages = more_pages.APPLIANCES.get(sec, {}).get('faults', {})
        img, _rows = hub_info(sec)
        low = _min_price(sec)
        for b in brands:
            path = f'{root}{b["slug"]}/'
            if path in seen or path in wp_paths:
                continue
            name, n = b['name'], len(b['models'])
            h1 = f'Ремонт {gen} {name} в Гомеле'
            title = f'{h1} — цены | Kepler'
            lead = f'Ремонтируем {nom} {name}: диагностика, замена деталей, гарантия. Выберите свою модель или назовите её при записи.'
            examples = ', '.join(b['models'][:3])
            flinks = [(v[0], root + k + '/') for k, v in fault_pages.items()]
            others = [(o['name'], f'{root}{o["slug"]}/') for o in brands if o is not b][:12]
            fl = ''.join(f'<li>{E(x[0].upper() + x[1:])}</li>' for x in faults)
            qa = [(f'Ремонтируете {nom} {name} в Гомеле?', f'Да, ремонтируем {nom} {name} в Гомеле. Перед ремонтом проводим диагностику и называем стоимость.'),
                  (f'Какие модели {name} вы ремонтируете?', f'В каталоге {models_word(n)} {name}, например {examples}. Если вашей модели нет в списке, позвоните: уточним, возьмёмся ли за ремонт.'),
                  (f'Сколько стоит ремонт {gen} {name}?', 'Стоимость зависит от причины поломки и цены детали. Диагностика при ремонте бесплатна, сумму и срок называем до начала работ.'),
                  (f'Сколько занимает ремонт {gen} {name}?', 'Срок зависит от неисправности и наличия детали. Точный срок называем после диагностики.'),
                  ('Даёте ли гарантию на ремонт?', 'Да, на выполненную работу и установленные детали действует гарантия. Условия уточните при записи.')]
            qa.insert(1, service_mode.faq_where(sec, nom, gen))
            if sec == 'remont-plit':
                qa.append(('Ремонтируете газовые плиты?', 'Нет, только электрические плиты.'))
            chain = [('Главная', '/'), (hub_name, root), (name, path)]
            crumbs = f'<a href="/">Главная</a> › <a href="{root}">{E(hub_name)}</a> › {E(name)}'
            stats = ('<div class="bh-stats">' + (f'<div><b>от {low} BYN</b>Стоимость работы</div>' if low else '') +
                     '<div><b>Бесплатно</b>Диагностика при ремонте</div><div><b>Гарантия</b>На работу и детали</div></div>')
            body = (f'{ex}<main class="kpc"><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>'
                    f'<div class="kpc-h"><div><h1>{E(h1)}</h1><p>{E(lead)}</p>'
                    f'<div class="kpc-b"><a class="kpc-a" href="{popup}">Узнать стоимость ремонта</a><a class="kpc-a o" href="tel:{tel}">Позвонить</a></div></div></div>'
                    f'{stats}{_models_html(b, path)}'
                    f'<h2>Частые поломки {E(gen)} {E(name)}</h2><ul>{fl}</ul>' + (_grid(flinks) if flinks else '') +
                    _price_html(sec, gen, name) + _tail(name, gen, tel, sec) +
                    seo_articles.article(sec, name, gen, nom, faults, b['models'], root) +
                    f'<h2>Другие марки</h2>{_grid(others)}'
                    f'<h2>Вопросы и ответы</h2>' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in qa) +
                    f'<script type="application/ld+json">{_faq_ld(qa)}</script></main>')
            desc = f'{h1}. Диагностика, замена деталей, гарантия. Частые поломки: {", ".join(faults[:3])}. Запись в Kepler, ул. Рогачёвская, 13.'
            h = render(path, h1, title, desc, body, chain, what)
            h = polish_head(h, title, desc, _keywords(h1, name, gen, what, faults, b['models']), img, h1)
            yield path, add_picker(path, h, key=root, brand=b['raw'])


def _ins(h, block):
    q = h.find('<h2>Вопросы и ответы')
    pos = q if q > 0 else h.find('<footer')
    return h[:pos] + block + h[pos:]


def decorate(path, h, model_index, add_picker):
    """Страницы, сделанные другими модулями: мета-теги как у телефонов, выбор модели на странице марки,
    список всех марок на странице раздела, SEO-статья; нижние блоки по ширине сайта."""
    import more_pages
    h = _decorate(path, h, model_index, add_picker, more_pages)
    h = fill_head(path, h)
    h = fix_location(path, h)
    h = complete(path, h)
    import work_pages
    h = work_pages.hub_block(path, _cost_table(path, h))
    h = _compact(path, _windows(path, h))
    if '<footer' in h and 'id="bh-width"' not in h and ('data-more-pages' in h or 'data-all-brands' in h or 'km-select' in h or 'bh-article' in h or 'data-bh-complete' in h):
        h = h.replace('</head>', WIDTH_CSS + '</head>', 1)
    return h


COST_RE = re.compile(r'<h2>Сколько стоит(?: ремонт\?)?</h2>(?:<p>[^<]*</p>)?')
COST_CSS = '<style>.bh-price{width:100%;max-width:820px;border-collapse:collapse;margin:12px 0}.bh-price td,.bh-price th{border-bottom:1px solid #d5e4d7;padding:9px 8px;text-align:left}.bh-price caption{text-align:left;padding:4px 8px;color:#56655b}</style>'


CUT_CSS = ('<style id="kp-cut">.kp-cut:not(.kp-open) tr:nth-child(n+8),.kp-cut:not(.kp-open)>a:nth-child(n+7),.kp-cut:not(.kp-open)>li:nth-child(n+13){display:none!important}'
           '.kp-art:not(.kp-open){max-height:170px;overflow:hidden;-webkit-mask-image:linear-gradient(#000 45%,transparent);mask-image:linear-gradient(#000 45%,transparent)}'
           '.kp-more{display:inline-block;margin:4px 0 18px;padding:10px 18px;border:1px solid #c9dfce;border-radius:12px;background:#fff!important;color:#088023!important;font:600 15px/1.2 Arial,sans-serif;cursor:pointer}'
           '@media(max-width:600px){.ke-exchange{grid-template-columns:1fr 1fr!important;gap:8px!important}.ke-exchange a{padding:10px!important;font-size:14px;line-height:1.35;overflow-wrap:anywhere}.ke-exchange a b{display:block}}</style>')


def _more(text, less='Свернуть'):
    return (f'<button type="button" class="kp-more" onclick="var o=this.previousElementSibling.classList.toggle(\'kp-open\');'
            f'this.textContent=o?\'{less}\':\'{text}\'">{text}</button>')


def _cls(tag, name):
    """Добавить класс в открывающий тег."""
    return re.sub(r'class="', f'class="{name} ', tag, count=1) if 'class="' in tag else tag[:-1] + f' class="{name}">'


def _compact(path, h):
    """Длинные прайсы, списки ссылок и статьи: начало + кнопка «Смотреть ещё» (владелец, 28.12.2026). Текст остаётся в странице."""
    if '<footer' not in h or 'id="kp-cut"' in h:
        return h
    n = [0]
    if 'data-all-brands' in h:   # марки уже есть полным списком ниже — короткий повтор убираем
        h = re.sub(r'(<div class="kpc" data-more-pages>)<h2>Ремонт [^<]* по маркам</h2><div class="ke-exchange">(?:(?!</?div).)*</div>', r'\1', h, count=1, flags=re.S)

    def table(m):
        rows = m[0].count('<tr')
        if rows < 10 or not re.search(r'BYN|диагностик', m[0]) or path == '/ceny-na-remont/':
            return m[0]
        n[0] += 1
        return _cls(m[1], 'kp-cut') + m[2] + _more(f'Смотреть ещё ({rows - 7})')

    def links(m):
        k = m[2].count('<a ')
        if k < 8:
            return m[0]
        n[0] += 1
        return _cls(m[1], 'kp-cut') + m[2] + '</div>' + _more(f'Смотреть ещё ({k - 6})')

    def models(m):
        k = m[2].count('<li')
        if k < 16:
            return m[0]
        n[0] += 1
        return _cls(m[1], 'kp-cut') + m[2] + '</ul>' + _more(f'Смотреть ещё ({k - 12})')

    def art(m):
        n[0] += 1
        return _cls(m[1], 'kp-art') + m[2] + '</article>' + _more('Развернуть')

    h = re.sub(r'(<table\b[^>]*>)(.*?</table>)', table, h, flags=re.S)
    h = re.sub(r'(<div class="ke-exchange">)((?:(?!</?div).)*)</div>', links, h, flags=re.S)
    h = re.sub(r'(<ul class="bh-models">)(.*?)</ul>', models, h, flags=re.S)
    h = re.sub(r'(<article class="bh-article"[^>]*>)(.*?)</article>', art, h, flags=re.S)
    return h.replace('</head>', CUT_CSS + '</head>', 1) if n[0] or 'ke-exchange' in h else h


def _windows(path, h):
    """Установка Windows — от 40 BYN на всех страницах (владелец, 28.12.2026)."""
    if path in ('/ustanovka-windows/', '/kompyuternaya-pomoshh/ustanovka-windows/', '/kompyuternaya-pomoshh/ustanovka-programm/', '/kompyuternaya-pomoshh/ustanovka-draiverov/'):
        h = re.sub(r'\b(?:18|24)(?=(?:&nbsp;|\s|<[^>]+>)*BYN)', '40', h)
    return re.sub(r'(Установка (?:операционной системы )?windows(?:(?!BYN|<tr|</tr).){0,260}?)\b(?:72|18|24)(?= BYN)', r'\g<1>40', h, flags=re.I | re.S)


def _cost_table(path, h):
    """Таблица видов ремонта и цен в разделах и на страницах неисправностей, где своей таблицы с ценами нет."""
    parts = path.strip('/').split('/')
    sec = parts[0]
    if len(parts) > 2 or 'bh-price"' in h or re.search(r'<td[^>]*>[^<]*\d\s*BYN', h):
        return h
    if sec == 'remont-bytovoj-tehniki' and len(parts) == 1:
        rows = [(f'<a href="/{k}/">{E(NOM[k][:1].upper() + NOM[k][1:])}</a>', f'от {min(v.values())} BYN') for k, v in seo_articles.PRICES.items()]
        cap, head = 'Ориентировочная стоимость, самая низкая цена по каждому виду техники', 'Техника'
    elif len(parts) == 2 and sec in seo_articles.ART and hub_info(sec)[1]:
        # свои цены раздела
        rows = [(E(a), E(b)) for a, b in hub_info(sec)[1][:40]]
        cap, head = 'Стоимость работы без запчастей', 'Вид ремонта'
    else:
        items = seo_articles.REPAIRS.get(sec) or (seo_articles.REPAIRS_HUB.get(sec) if len(parts) == 1 else None)
        if not items:
            return h
        pr = seo_articles.PRICES.get(sec, {})
        rows = [(E(x), f'от {pr[x]} BYN' if x in pr else 'Бесплатно при ремонте' if x.startswith('Диагностика') else 'После диагностики') for x in items]
        cap, head = ('Ориентировочная стоимость, входит ли деталь — уточним после диагностики' if sec in seo_articles.WITH_PARTS else 'Стоимость работы без запчастей, ориентировочно' if pr else 'Виды работ'), 'Вид ремонта'
    t = (f'{COST_CSS}<h2>Сколько стоит ремонт</h2><table class="bh-price"><caption>{cap}</caption><tr><th>{head}</th><th>Стоимость</th></tr>'
         + ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in rows) + '</table>'
         '<p>Цена зависит от модели, причины поломки и стоимости детали. Точную сумму и срок называем после диагностики, до начала работ.</p>')
    return COST_RE.sub(lambda m: t, h, count=1)


def _decorate(path, h, model_index, add_picker, more_pages):
    cat = catalog(model_index)
    parts = path.strip('/').split('/')
    if len(parts) == 1 and parts[0] in cat and 'data-all-brands' not in h and '<footer' in h:
        sec = parts[0]
        links = [(b['name'], f'/{sec}/{b["slug"]}/') for b in cat[sec]]
        block = (f'<div class="kpc" data-all-brands><h2>Ремонт {CATS[sec][0]} по маркам</h2>{_grid(links)}</div>')
        pos = h.find('<footer')
        return h[:pos] + block + h[pos:]
    if len(parts) == 2 and parts[0] in cat and 'data-ke-models' not in h and '<footer' in h:
        sec = parts[0]
        for b in cat[sec]:
            if b['slug'] == parts[1]:
                what, gen, faults = CATS[sec]
                if '<table' not in h:
                    h = _ins(h, _price_html(sec, gen, b['name']))
                h = _ins(h, _tail(b['name'], gen, '+375293213333', sec))
                h = _ins(h, seo_articles.article(sec, b['name'], gen, NOM[sec], faults, b['models'], f'/{sec}/') if 'data-seo-article' not in h else '')
                f = h.find('<h2>Частые поломки')
                pos = f if f > 0 else h.find('<footer')
                h = h[:pos] + _models_html(b, path) + h[pos:]
                m = re.search(r'<title>(.*?)</title>', h)
                d = re.search(r'<meta name="description" content="([^"]*)"', h)
                h = polish_head(h, html.unescape(m[1]) if m else '', html.unescape(d[1]) if d else '',
                                _keywords('', b['name'], gen, what, faults, b['models']), hub_info(sec)[0], f'Ремонт {gen} {b["name"]} в Гомеле')
                return add_picker(path, h, key=f'/{sec}/', brand=b['raw'])
    if len(parts) == 2 and parts[0] in CATS and 'data-seo-article' not in h and '<footer' in h:
        sec, s = parts
        what, gen, faults = CATS[sec]
        ap = more_pages.APPLIANCES.get(sec, {})
        if s in ap.get('faults', {}):
            v = ap['faults'][s]
            if '<table' not in h:
                h = _ins(h, _price_html(sec, gen, v[0].lower()))
            return _ins(h, seo_articles.fault_article(sec, v[0], v[1], v[2], NOM[sec], gen, f'/{sec}/'))
        for bn in ap.get('brands', {}):
            if re.sub(r'[^a-z0-9]+', '-', bn.lower()).strip('-') == s:
                if '<table' not in h:
                    h = _ins(h, _price_html(sec, gen, bn))
                return _ins(h, seo_articles.article(sec, bn, gen, NOM[sec], faults, [], f'/{sec}/'))
    return h


SKIP = ('remont-telefonov', 'remont-noutbukov', 'remont-planshetov')


def fill_head(path, h):
    """Старые страницы разделов без keywords / og:image: добавить из заголовка (телефоны, ноутбуки, планшеты не трогаем)."""
    parts = path.strip('/').split('/')
    if not parts[0].startswith('remont-') or parts[0] in SKIP or 'name="keywords"' in h:
        return h
    m = re.search(r'<title>(.*?)</title>', h)
    d = re.search(r'<meta name="description" content="([^"]*)"', h)
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    if not m:
        return h
    title = html.unescape(m[1])
    base = re.sub(r'<[^>]+>', '', html.unescape(h1[1])).strip() if h1 else title.split('|')[0].strip(' —')
    kw = f'{base}, {base.lower()} цена, ремонт в Гомеле, сервисный центр Kepler, диагностика, гарантия'
    og = re.search(r'<meta property="og:image" content="([^"]*)"', h)
    return polish_head(h, title, html.unescape(d[1]) if d else '', kw, html.unescape(og[1]) if og else LOGO, base)


EXTRA = {  # разделы вне CATS: (родительный мн., родительный ед., именительный мн.)
    'remont-kompyuterov': ('компьютеров', 'компьютера', 'компьютеры'),
    'remont-promyshlennyh-holodilnikov': ('промышленных холодильников', 'промышленного холодильника', 'промышленные холодильники'),
    'remont-refrizheratorov': ('рефрижераторов', 'рефрижератора', 'рефрижераторы'),
    'remont-yandeks-stancij': ('Яндекс Станций', 'Яндекс Станции', 'Яндекс Станции'),
    'remont-torgovogo-oborudovaniya': ('торгового оборудования', 'торгового оборудования', 'торговое оборудование'),
}


def _info(sec):
    if sec in CATS:
        return CATS[sec][0], CATS[sec][1], NOM[sec]
    return EXTRA.get(sec)


def complete(path, h):
    """Добавляет на старые и служебные страницы недостающие блоки: цены, этапы работы, статью, вопросы и ответы."""
    parts = path.strip('/').split('/')
    sec = parts[0]
    if sec in SKIP or sec not in seo_articles.ART or '<footer' not in h or 'data-bh-complete' in h:
        return h
    info = _info(sec)
    if not info:
        return h
    nom_gen, gen, nom = info
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    title = re.sub(r'<[^>]+>', '', html.unescape(m[1])).strip() if m else f'Ремонт {nom_gen} в Гомеле'
    hub = f'/{sec}/'
    out = ''
    if '<table' not in h and (sec in seo_articles.REPAIRS or hub_info(sec)[1]):
        out += _price_html(sec, gen, title.replace('Ремонт ', '').replace(' в Гомеле', '') if len(parts) > 1 else nom_gen)
    if 'Этапы работы' not in h and 'Как мы работаем' not in h:
        out += _tail(title.replace('Ремонт ', '').replace(' в Гомеле', ''), gen, '+375293213333', sec)
    if 'data-seo-article' not in h and 'что важно знать' not in h and 'Развернуть' not in h:
        out += seo_articles.page_article(sec, title, nom, gen, hub)
    if 'FAQPage' not in h:
        qa = [service_mode.faq_where(sec, nom, gen),
              (f'Сколько стоит {title[0].lower() + title[1:]}?', 'Стоимость зависит от причины поломки и цены детали. Диагностика при ремонте бесплатна, сумму и срок называем до начала работ.'),
              ('Даёте ли гарантию на ремонт?', 'Да, на выполненную работу и установленные детали действует гарантия. Условия уточните при записи.')]
        out += ('<h2>Вопросы и ответы</h2>' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in qa) +
                f'<script type="application/ld+json">{_faq_ld(qa)}</script>')
    if not out:
        return h
    pos = h.find('<footer')
    q = h.find('<h2>Вопросы и ответы')
    if q > 0 and 'FAQPage' in h:
        pos = q
    return h[:pos] + f'<div class="kpc" data-bh-complete>{out}</div>' + h[pos:]


def fix_location(path, h):
    """Старые тексты «Вы привозите технику» на разделах, где мастер выезжает на дом."""
    sec = path.strip('/').split('/')[0]
    m = service_mode.mode(sec)
    if m == 'service' or not sec.startswith('remont-'):
        return h
    if m == 'home':
        new = 'Мастер приезжает к вам домой или в офис и проводит диагностику на месте. Привозить технику не нужно.'
        step = '2. Вызовите мастера на дом или в офис по Гомелю.'
        title = 'Выезд мастера'
    else:
        new = 'Небольшой телевизор можно привезти самим или передать курьеру, а крупный мы ремонтируем у вас дома или в офисе.'
        step = '2. Привезите устройство в сервис, передайте курьеру или вызовите мастера на дом.'
        title = 'Доставка или выезд'
    h = re.sub(r'Если у вас нет возможности привезти [^,]{3,40}? в наш сервис(?:ный центр)?, (?:не беда! )?(?:Мы готовы|мы готовы)( выехать| предложить)',
               lambda m: 'Привозить технику не нужно: мы' + (' выезжаем' if 'выехать' in m[1] else ' предлагаем'), h)
    h = h.replace('Вы привозите технику в ремонт. Если нет возможности Вам это сделать самим, то мы доставим ее сами в удобное для вас время.', new)
    h = re.sub(r'(<span class="wpr-title">)Доставка техники(</span></div><div class="wpr-description"><p>' + re.escape(new) + ')', r'\g<1>' + title + r'\2', h)
    h = re.sub(r'2\. Привезите устройство на ул\. Рогачёвскую, 13 \([^)]*\) или вызовите курьера\.', step, h)
    return h
