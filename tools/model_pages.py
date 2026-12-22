# -*- coding: utf-8 -*-
"""Страницы моделей телефонов: /remont-telefonov/<бренд>/<модель>/ (22.12.2026).
Данные и фото — content/models.json, assets/models/ (tools/models_from_shop.py). Цены работ — из таблицы /remont-telefonov/.
Вызывает tools/extra_pages.py."""
import html as H, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = json.load(open(ROOT + '/content/models.json', encoding='utf-8'))
E = H.escape
T = '/remont-telefonov/'
BR = {'remont-aifonov-v-gomele': 'iPhone', 'samsung': 'Samsung', 'xiaomi': 'Xiaomi и Redmi', 'roso': 'Poco', 'huawei': 'Huawei', 'honor': 'Honor', 'realme': 'Realme', 'tecno': 'Tecno', 'infinix': 'Infinix', 'oppo': 'Oppo'}
p2 = lambda x: f'{x:.2f}'.replace('.', ',').replace(',00', '')
rng = lambda a, b: f'{p2(a)} BYN' if a == b else f'{p2(a)}–{p2(b)} BYN'
nat = lambda s: [int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)', s)]
# Realme, Tecno, Infinix и Oppo — отдельные страницы (владелец, 22.12.2026); в данных магазина они лежат вместе под 'realme'.
MOVED = []                                              # (старый адрес модели, новый) — для перенаправлений
for r in DB['items'] + DB.get('more', []):
    if r['b'] != 'realme': continue
    k = r['n'].split()[0].lower()
    k = {'tecno': 'tecno', 'infinix': 'infinix', 'oppo': 'oppo', 'vivo': 'oppo'}.get(k, 'realme')
    if k != 'realme':
        if 's' in r and r in DB['items']: MOVED.append((r, f"{T}realme/{r['s']}/"))
        r['b'] = k
by = {}
for r in DB['items']: by.setdefault(r['b'], []).append(r)
# Фото моделей и категорий ремонта — без фото запчастей (владелец, 22.12.2026): настоящее фото устройства из медиатеки
# сайта (assets/dev/*.webp), только если модель совпадает; иначе свой нейтральный рисунок телефона (assets/dev/d-*.svg).
REAL = {'iphone 12 pro': 'iphone-12-pro', 'galaxy s25': 'galaxy-s25', 'galaxy s25 ultra': 'galaxy-s25-ultra', 'honor 90 lite': 'honor-90-lite'}
def dev(name, b, alt='', n=320):
    k = REAL.get(re.sub(r'^(apple|samsung) ', '', name.lower().strip()))
    if not k: k = 'd-' + (b if os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'assets', 'dev', f'd-{b}.svg')) else 'phone')
    return f'<img src="/assets/dev/{k}.{"svg" if k.startswith("d-") else "webp"}" width="{n}" height="{n}" loading="lazy" alt="{E(alt)}">'


def TH(r, alt='', n=320):
    return dev(r['n'], r['b'], alt, n)

# (ключ, работа, строка в таблице цен, подпись)
WORK = [('screen', 'Замена экрана', 'Замена модуля дисплея / LCD (ЖК) экрана', 'Полосы, пятна, не работает сенсор'),
        ('glass', 'Замена стекла экрана', 'Замена стекла дисплея', 'Стекло разбито, но картинка и сенсор в порядке'),
        ('battery', 'Замена аккумулятора', 'Замена аккумулятора', 'Быстро садится, выключается на морозе'),
        ('port', 'Замена разъёма зарядки', 'Замена разъема питания', 'Кабель шатается, зарядка пропадает'),
        ('cover', 'Замена задней крышки', 'Замена задней крышки', 'Крышка треснула или отошла'),
        ('case', 'Замена корпуса', 'Замена / ремонт корпуса', 'Корпус погнут или разбит'),
        ('camera', 'Замена основной камеры', 'Замена камеры фронтальной/основной', 'Снимки мутные, камера не открывается'),
        ('camglass', 'Замена стекла камеры', '', 'Стекло над камерой разбито'),
        ('speaker', 'Замена разговорного динамика', 'Ремонт слухового динамика', 'Плохо слышно собеседника'),
        ('buzzer', 'Замена громкого динамика', 'Замена динамика звонка', 'Звонок и музыка хрипят или молчат'),
        ('button', 'Ремонт кнопок', 'Замена кнопки включения', 'Кнопка запала или не нажимается')]
QUAL = {'In-Cell': 'In-Cell — бюджетный ЖК-дисплей: сенсор встроен в матрицу. Чёрный цвет светлее, чем у OLED.',
        'Hard OLED': 'Hard OLED — матрица на твёрдой основе: цвета близки к родным, но к ударам она чувствительнее.',
        'Soft OLED': 'Soft OLED — гибкая матрица, по устройству ближе всего к заводской.', 'OLED': 'OLED — насыщенные цвета и настоящий чёрный, как у родного экрана.',
        'Оригинал': 'Оригинал — сервисный дисплей производителя.', 'Восстановленный оригинал': 'Восстановленный оригинал — родная матрица, на которой заменили стекло.',
        'Аналог': 'Аналог — дисплей стороннего производителя. Качество зависит от партии, перед установкой проверяем изображение и сенсор.'}
# год, экран, разъём
FACT = {'5S': (2013, '4″ IPS'), '6': (2014, '4,7″ IPS'), '6 Plus': (2014, '5,5″ IPS'), '6S': (2015, '4,7″ IPS'), '6S Plus': (2015, '5,5″ IPS'), '7': (2016, '4,7″ IPS'), '7 Plus': (2016, '5,5″ IPS'),
        '8': (2017, '4,7″ IPS'), '8 Plus': (2017, '5,5″ IPS'), 'X': (2017, '5,8″ OLED'), 'XR': (2018, '6,1″ IPS'), 'XS': (2018, '5,8″ OLED'), 'XS Max': (2018, '6,5″ OLED'), '11': (2019, '6,1″ IPS'),
        '11 Pro': (2019, '5,8″ OLED'), '11 Pro Max': (2019, '6,5″ OLED'), 'SE 2020': (2020, '4,7″ IPS'), '12 mini': (2020, '5,4″ OLED'), '12': (2020, '6,1″ OLED'), '12 Pro': (2020, '6,1″ OLED'), '12 Pro Max': (2020, '6,7″ OLED'),
        '13 mini': (2021, '5,4″ OLED'), '13': (2021, '6,1″ OLED'), '13 Pro': (2021, '6,1″ OLED'), '13 Pro Max': (2021, '6,7″ OLED'), 'SE 2022': (2022, '4,7″ IPS'), '14': (2022, '6,1″ OLED'), '14 Plus': (2022, '6,7″ OLED'),
        '14 Pro': (2022, '6,1″ OLED'), '14 Pro Max': (2022, '6,7″ OLED'), '15': (2023, '6,1″ OLED'), '15 Plus': (2023, '6,7″ OLED'), '15 Pro': (2023, '6,1″ OLED'), '15 Pro Max': (2023, '6,7″ OLED'),
        '16': (2024, '6,1″ OLED'), '16 Pro': (2024, '6,3″ OLED'), '16 Pro Max': (2024, '6,9″ OLED'), '17': (2025, '6,3″ OLED'), '17 Pro': (2025, '6,3″ OLED'), '17 Pro Max': (2025, '6,9″ OLED')}
NOTE = {'remont-aifonov-v-gomele': 'После замены экрана или батареи iPhone может показать сообщение о неизвестной детали. На работу телефона оно не влияет. Предупредим заранее, если для вашей модели это возможно.',
        'samsung': 'У Galaxy с одним номером бывают версии 4G и 5G, экраны и платы у них разные. Посмотрите полный код в настройках: «Сведения о телефоне».',
        'xiaomi': 'У Redmi одно название часто носят разные телефоны, а отличает их код модели. Он есть в настройках: «О телефоне» → «Все параметры».',
        'roso': 'Многие Poco — близнецы моделей Redmi, поэтому детали часто подходят от обеих. Проверим по коду, до заказа.',
        'huawei': 'Код модели Huawei состоит из трёх букв и конца вида LX1. По нему подбираем дисплей: внешне похожие телефоны одного года часто несовместимы.',
        'honor': 'У Honor похожие имена у очень разных телефонов: X8, X8a и X8b разбираются и чинятся по-разному. Назовите код модели из настроек.',
        **{k: 'Названия этих моделей легко перепутать, а экраны у них разные. Проверим код модели, прежде чем заказывать деталь.' for k in ('realme', 'tecno', 'infinix', 'oppo')}}


def path(r): return f"{T}{r['b']}/{r['s']}/"


# свои значки услуг: линии, акцент — зелёный класс g
_PH = '<rect x="14" y="5" width="20" height="38" rx="4"/>'
ICON = {'screen': _PH + '<path class="g" d="M26 12l-5 9h6l-5 11"/>',
        'glass': _PH + '<path class="g" d="M14 22l8 3 3-7 3 8 6-2M25 26l-2 9"/>',
        'battery': '<rect x="12" y="10" width="24" height="33" rx="4"/><path d="M19 5h10v5H19z"/><path class="g" d="M26 17l-6 11h8l-6 10"/>',
        'port': '<path d="M10 40h28M16 40v-7h16v7"/><path class="g" d="M20 33V22h8v11M18 22v-8h12v8M22 14V7M26 14V7"/>',
        'cover': _PH + '<circle class="g" cx="21" cy="13" r="3"/><path class="g" d="M21 30h6"/>',
        'case': _PH + '<path class="g" d="M14 16h20M14 33h20"/>',
        'camera': '<rect x="6" y="14" width="36" height="26" rx="5"/><path d="M17 14l3-6h8l3 6"/><circle class="g" cx="24" cy="27" r="8"/>',
        'camglass': '<circle cx="24" cy="24" r="18"/><circle cx="24" cy="24" r="8"/><path class="g" d="M13 14l9 9-4 4 8 9"/>',
        'speaker': '<path d="M8 19h7l10-9v28l-10-9H8z"/><path class="g" d="M31 17a10 10 0 010 14M36 11a18 18 0 010 26"/>',
        'buzzer': '<path d="M12 35h24l-3-5V20a9 9 0 00-18 0v10z"/><path class="g" d="M20 40a4 4 0 008 0M7 17a18 18 0 016-9M41 17a18 18 0 00-6-9"/>',
        'work': '<path d="M30 7a10 10 0 00-9 14L7 35a4 4 0 006 6l14-14a10 10 0 0014-9l-7 6-7-2-2-7z"/><circle class="g" cx="10.5" cy="37.500" r="1.5"/>',
        'button': '<rect x="10" y="5" width="22" height="38" rx="4"/><path class="g" d="M38 14v12M38 32v3"/>'}
ico = lambda k: f'<svg class="kpi" viewBox="0 0 48 48" aria-hidden="true">{ICON[k]}</svg>'
# отдельные страницы услуг: ключ → адрес, заголовок, что это, признаки, что проверяем
SVC = {'screen': ('zamena-ekrana', 'Замена экрана', 'дисплей', ['На экране полосы, пятна или чёрные области', 'Сенсор не реагирует или нажимает сам', 'Экран не светится, а телефон звонит и вибрирует'], 'изображение, сенсор по всей площади, яркость и датчик приближения'),
       'battery': ('zamena-akkumulyatora', 'Замена аккумулятора', 'аккумулятор', ['Заряда не хватает до вечера', 'Телефон выключается на холоде или при остатке заряда', 'Задняя крышка или экран приподнялись: батарея вздулась'], 'зарядку, расход в покое и нагрев'),
       'cover': ('zamena-zadney-kryshki', 'Замена задней крышки', 'крышку', ['Крышка треснула или разбита', 'Крышка отклеилась, видна щель', 'Корпус пропускает пыль'], 'прилегание крышки, кнопки, вспышку и беспроводную зарядку, если она есть'),
       'port': ('remont-razema-zaryadki', 'Замена разъёма зарядки', 'разъём', ['Кабель держится слабо и выпадает', 'Зарядка идёт только в одном положении', 'Компьютер не видит телефон'], 'зарядку разными кабелями, передачу данных и микрофон'),
       'glass': ('zamena-stekla', 'Замена стекла экрана', 'стекло', ['Стекло треснуло, а изображение целое', 'Сенсор работает по всей площади', 'Под стеклом нет пятен и полос'], 'изображение, сенсор и чистоту под стеклом'),
       'camera': ('zamena-kamery', 'Замена основной камеры', 'камеру', ['Снимки мутные или в пятнах', 'Камера не открывается или показывает чёрный экран', 'Фокус не наводится, изображение дрожит'], 'фокус, вспышку и видеозапись')}


SHORT = {'screen': 'Экран', 'battery': 'Аккумулятор', 'cover': 'Задняя крышка', 'port': 'Разъём зарядки', 'glass': 'Стекло экрана', 'camera': 'Камера'}


def spath(r, k): return path(r) + SVC[k][0] + "/"


def tile(r):
    pr = ' · '.join(f'{t} от {p2(r["k"][key]["lo"])}' for key, t in (('screen', 'Экран'), ('battery', 'АКБ')) if key in r['k'])
    name = E(r["n"].replace("Samsung ", "").replace("Xiaomi ", ""))
    return f'<a class="kpm kpm-m" href="{path(r)}">{TH(r, "", 160)}<span><b>{name}</b>{f"<small>Деталь: {pr} BYN</small>" if pr else ""}</span></a>'


TABLET = re.compile(r'(?i)\bpad\b|mediapad|matepad|\btab\b|^samsung galaxy [tpx]\d{3}')
MORE = [r for r in DB.get('more', []) if not TABLET.search(r['n'])]
_tabs = {}
for r in DB.get('more', []) + DB['items']:
    if not TABLET.search(r['n']): continue
    name = re.sub(r'^Samsung Galaxy (?=[TPX]\d)', 'Samsung ', r['n'])     # одно имя — одна строка, цена минимальная
    t = _tabs.setdefault(name.lower(), dict(b=r['b'], n=name, lo={}))
    pic = r.get('im') or [None, r.get('img')]
    if pic[1] and not t.get('im'): t.update(s=r['s'], im=pic)
    for key, x in (r.get('lo') or {k: v['lo'] for k, v in r['k'].items() if k in ('screen', 'battery')}).items():
        t['lo'][key] = min(x, t['lo'].get(key, x))
TABS = list(_tabs.values())
_PHONE = '<svg class="kpm-ph" viewBox="0 0 48 48" aria-hidden="true"><rect x="13" y="4" width="22" height="40" rx="5"/><path d="M21 9h6M21 39h6"/></svg>'


def series(b, n):
    """Кнопка серии на странице бренда."""
    s = n.replace('Samsung Galaxy ', '')
    if b == 'samsung':
        for pat, nm in (('Note', 'Galaxy Note'), ('S\\d', 'Galaxy S'), ('Z |F\\d', 'Galaxy Z'), ('A\\d', 'Galaxy A'), ('M\\d', 'Galaxy M'), ('J\\d', 'Galaxy J'), ('C\\d', 'Galaxy C'), ('E\\d', 'Galaxy E')):
            if re.match(pat, s): return nm
    elif b == 'remont-aifonov-v-gomele':
        m = re.match(r'iPhone (\d+|SE|X)', n)
        if m: return 'iPhone ' + m[1] if m[1] in ('SE', 'X') or int(m[1]) >= 11 else 'iPhone 5–8'
    elif b in ('realme', 'tecno', 'infinix', 'oppo'): return {'vivo': 'Vivo'}.get(n.split()[0].lower(), BR[b])
    else:
        for pat, nm in {'xiaomi': (('Redmi Note', 'Redmi Note'), ('Redmi', 'Redmi'), ('Mi ', 'Xiaomi Mi'), (r'(Xiaomi )?\d', 'Xiaomi 11–15')),
                        'roso': (('Poco X', 'Poco X'), ('Poco M', 'Poco M'), ('Poco F', 'Poco F'), ('Poco C', 'Poco C')),
                        'huawei': (('Huawei P Smart', 'P Smart'), (r'Huawei P\d', 'Huawei P'), ('Huawei Nova', 'Nova'), ('Huawei Mate', 'Mate'), ('Huawei Y', 'Huawei Y')),
                        'honor': (('Honor X', 'Honor X'), (r'Honor \d[ACS]', 'Honor A, C, S'), (r'Honor [A-Z]', 'Другие'), (r'Honor \d', 'Honor с номером'))}.get(b, ()):
            if re.match(pat, n.replace('Xiaomi Redmi', 'Redmi').replace('Xiaomi Mi ', 'Mi ')): return nm
    return 'Другие'


ORDER = ['Galaxy S', 'Galaxy Z', 'Galaxy A', 'Galaxy M', 'Galaxy J', 'Galaxy Note', 'Galaxy C', 'Galaxy E', 'Redmi Note', 'Redmi', 'Xiaomi Mi', 'Xiaomi 11–15',
         'iPad', 'Samsung', 'Huawei и Honor', 'Xiaomi', 'Lenovo']
LAST = {'iPhone X': 100, 'iPhone SE': 101, 'iPhone 5–8': 102, 'Другие': 200}
JS = """<script>(function(r){var q=r.querySelector('input'),b=r.querySelectorAll('.kpf-c button'),t=r.querySelectorAll('[data-s]'),z=r.querySelector('.kpf-0'),cur=b[0].dataset.f;
function norm(x){return x.toLowerCase().replace(/ё/g,'е').replace(/[^a-zа-я0-9+]/g,'')}
function show(){var v=norm(q.value),n=0;t.forEach(function(e){var ok=v?norm(e.dataset.n).indexOf(v)>-1:cur=='*'||(cur=='+'?e.hasAttribute('data-p'):e.dataset.s==cur);e.style.display=ok?'':'none';n+=ok});z.hidden=n>0;
b.forEach(function(x){x.setAttribute('aria-pressed',!v&&x.dataset.f==cur)})}
b.forEach(function(x){x.onclick=function(){cur=x.dataset.f;q.value='';show()}});q.oninput=show;show()})(document.currentScript.parentElement)</script>"""


def picker(items, label='Найти модель'):
    """Поиск и кнопки серий. items: [(название, серия, популярная, html плитки с {a} на месте атрибутов)]"""
    ser = sorted({x[1] for x in items}, key=lambda s: (LAST.get(s, ORDER.index(s) if s in ORDER else 99), [-v if isinstance(v, int) else 0 for v in nat(s)], s))
    chips = ([('+', 'Популярные')] if any(x[2] for x in items) else []) + ([(s, s) for s in ser] if len(ser) > 1 else []) + [('*', f'Все · {len(items)}')]
    tiles = ''.join(h.replace('{a}', f' data-n="{E(n)}" data-s="{E(s)}"' + (' data-p' if p else '')) for n, s, p, h in items)
    return (f'<div class="kpf"><input type="search" placeholder="{label}" aria-label="{label}"><div class="kpf-c">'
            + ''.join(f'<button type="button" data-f="{E(f)}">{E(t)}</button>' for f, t in chips)
            + f'</div><div class="kpm-g">{tiles}</div><p class="kpf-0" hidden>Такой модели в списке нет. Позвоните или оставьте заявку: проверим.</p>{JS}</div>')


def card(name, href, small='', pic=''):
    return f'<a class="kpm kpm-m"{{a}} href="{href}">{pic or _PHONE}<span><b>{E(name)}</b>{f"<small>{small}</small>" if small else ""}</span></a>'


def extra(r, popup, pic=None):
    pr = ' · '.join(f'{t} от {p2(r["lo"][k])}' for k, t in (('screen', 'Экран'), ('battery', 'АКБ')) if k in r.get('lo', {}))
    name = r['n'].replace('Samsung Galaxy ', 'Galaxy ')
    if pic is None: pic = '' if TABLET.search(r['n']) else dev(r['n'], r['b'], '', 160)
    return card(name, popup, f'Деталь: {pr} BYN' if pr else '', pic)


def grid(b, skip=None, n=None, popup='#online-zapis'):
    L = [r for r in by.get(b, []) if r is not skip]
    if n: return '<div class="kpm-g">' + ''.join(map(tile, L[:n])) + '</div>'
    items = [(r['n'], series(b, r['n']), i < 18, tile(r).replace('<a ', '<a{a} ', 1)) for i, r in enumerate(L)]
    items.sort(key=lambda x: (not x[2], [-v if isinstance(v, int) else 0 for v in nat(x[0])]) if not x[2] else (False, []))
    rest = sorted((r for r in MORE if r['b'] == b), key=lambda r: [(-v, '') if isinstance(v, int) else (0, v) for v in nat(r['n'])])
    return picker(items + [(r['n'], series(b, r['n']), False, extra(r, popup)) for r in rest])


CSS = '''<style id="kpm-css">.kpm-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}.kpc a.kpm{display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;background:#fff;border:1px solid #e3e7ee;border-radius:14px;padding:12px 10px;color:#1f2230;text-decoration:none;box-shadow:none;font-size:15px;line-height:1.35}.kpc a.kpm:hover{border-color:#088023}.kpc a.kpm-m{flex-direction:row;text-align:left;gap:12px;background:#f3f5f8;border-color:transparent;padding:10px 12px}.kpm-m img{width:96px;height:96px;flex:none}.kpm-m b{display:block}.kpm-m small{display:block;font-size:13px;color:#08791f;margin-top:4px}.kpm-g:has(.kpm-m){grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}.kpm img,.kpm svg{width:110px;height:110px;object-fit:contain}.kpm svg{fill:none;stroke:#1f2230;stroke-width:6;stroke-linecap:round;stroke-linejoin:round}.kpm svg .g{stroke:#088023}
.kpf input{width:100%;max-width:520px;min-height:48px;padding:10px 16px;font-size:16px;border:1px solid #c9d0da;border-radius:12px;margin:0 0 12px;background:#fff}.kpf-c{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.kpc .kpf-c button{min-height:40px;padding:6px 16px;border:1px solid #c9d0da;border-radius:999px;background:#fff;color:#1f2230;font-size:15px;font-weight:700;cursor:pointer;line-height:1.3}.kpc .kpf-c button[aria-pressed=true]{background:#088023;border-color:#088023;color:#fff}.kpc svg.kpm-ph{width:48px;height:64px;flex:none;fill:none;stroke:#9aa3b2;stroke-width:2.4;stroke-linecap:round}.kpc details.kpm-d{max-width:none;border:0;padding:0;margin:14px 0 0}.kpm-d summary{display:inline-block;padding:12px 20px;border:1px solid #088023;border-radius:10px;color:#08791f;margin-bottom:12px}.kpc .kpm-h{background:#fff;border-radius:20px;padding:14px}.kpm-h img{display:block;width:100%;height:auto}
.kpc .kpm-w{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px}.kpm-w>div{display:grid;grid-template-columns:84px minmax(0,1fr);gap:14px;border:1px solid #e3e7ee;border-radius:14px;padding:14px;align-items:start}.kpm-w img,.kpm-w>div>svg{width:84px!important;height:84px!important;object-fit:contain}.kpm-w>div>svg{fill:none;stroke:#1f2230;stroke-width:6;stroke-linecap:round;background:#f3f5f8;border-radius:10px;padding:12px}.kpm-w svg .g{stroke:#088023}.kpm-w p{font-size:15px;margin:0 0 8px}.kpm-w dl{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:0;font-size:15px}.kpm-w dt{color:#5b6472}.kpm-w dd{margin:0;font-weight:700}
.kpc svg.kpi{width:40px;height:40px;flex:none;fill:none;stroke:#1f2230;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}.kpc svg.kpi .g{stroke:#088023}.kpc .kpm-q{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin:18px 0}.kpc .kpm-qa{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid #e3e7ee;border-radius:14px;padding:12px 14px;color:#1f2230;text-decoration:none;box-shadow:none;line-height:1.35}.kpc a.kpm-qa:hover{border-color:#088023}.kpm-qa b{display:block;font-size:18px;color:#08791f}.kpm-qa small{display:block;font-size:14px;color:#5b6472}.kpm-w h3 a{color:inherit}.kpm-w .kpm-t{display:flex;gap:8px;align-items:center;margin:0 0 4px}.kpm-w .kpm-t svg{width:28px;height:28px;background:none;padding:0;stroke-width:2.8}.kpm-w .kpm-t h3{margin:0}
@media(max-width:760px){.kpc .kpm-q{grid-template-columns:1fr 1fr;gap:8px}.kpc .kpm-qa{flex-direction:column;align-items:flex-start;gap:6px;padding:10px}.kpm-qa b{font-size:16px}.kpm-g{grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:8px}.kpm img,.kpm svg{width:84px;height:84px}.kpc a.kpm{font-size:14px;padding:10px 6px}.kpc .kpm-h{max-width:200px;margin:0 auto}}@media(max-width:760px){.kpc a.kpm-m{padding:8px 12px}.kpm-m img{width:84px;height:84px}}</style>'''


def body(r, rows, art, POPUP, TEL, PH, DOMAIN):
    """(h1, заголовок, описание, html, цепочка)"""
    n, k, w = r['n'], r['k'], dict(rows)
    miss = [x[2] for x in WORK if x[2] and x[2] not in w]
    if miss: raise SystemExit(f'ОШИБКА: в таблице цен телефонов нет строк {miss}')
    h1 = f'Ремонт {n} в Гомеле'
    chain = [('Главная', '/'), ('Телефоны', T), (BR[r['b']], T + r['b'] + '/'), (n, path(r))]
    crumbs = ' › '.join(f'<a href="{DOMAIN}{u}">{E(a)}</a>' for a, u in chain[:-1]) + f' › {E(n)}'
    sc, ba = k['screen'], k['battery']
    have = [x[1].lower().replace('замена ', '') for x in WORK if x[0] in k]
    lead = f'Меняем экран, аккумулятор{", разъём зарядки" if "port" in k else ""}{", заднюю крышку" if "cover" in k else ""} на {n}. Дисплей от {p2(sc["lo"])} BYN, аккумулятор от {p2(ba["lo"])} BYN, работа отдельно.'
    link = lambda key, nm: f'<a href="{DOMAIN}{spath(r, key)}">{nm}</a>' if key in SVC else nm
    quick = ''.join(f'<a class="kpm-qa" href="{DOMAIN}{spath(r, key)}">{ico(key)}<span>{SHORT[key]}<b>{rng(k[key]["lo"], k[key]["hi"])}</b><small>деталь, работа отдельно</small></span></a>' for key in SVC if key in k)
    work = ''
    for key, nm, row, sign in WORK:
        if key not in k: continue
        v = k[key]
        work += (f'<div>{ico(key)}<div><div class="kpm-t"><h3>{link(key, nm)}</h3></div><p>{sign}</p>'
                 f'<dl><dt>Деталь</dt><dd>{rng(v["lo"], v["hi"])}</dd><dt>Работа</dt><dd>{w[row] if row else "после осмотра"}</dd></dl></div></div>')
    q = sc['q']
    scr = '<table>' + ''.join(f'<tr><td>{E(a)}</td><td>{rng(x, y)}</td></tr>' for a, x, y, _ in q) + '</table>' + ''.join(f'<p>{E(QUAL[a])}</p>' for a, *_ in q)
    facts = []
    if r['b'] == 'remont-aifonov-v-gomele':
        y, d = FACT[n.replace('iPhone ', '')]
        facts += [('Год выхода', y), ('Экран', d), ('Разъём', 'USB-C' if y >= 2023 else 'Lightning')]
    if r['codes']: facts.append(('Коды модели', ', '.join(r['codes'])))
    if ba.get('m'): facts.append(('Маркировка аккумулятора', ba['m']))
    if ba.get('a'): facts.append(('Ёмкость батарей в продаже', (f'{ba["a"][0]} мА·ч' if len(ba['a']) == 1 else f'{ba["a"][0]}–{ba["a"][-1]} мА·ч')))
    if k.get('cover', {}).get('col'): facts.append(('Цвета задних крышек', ', '.join(k['cover']['col'])))
    ft = '<table>' + ''.join(f'<tr><td>{a}</td><td style="white-space:normal">{E(str(b))}</td></tr>' for a, b in facts) + '</table>' if facts else ''
    pn = w['Замена модуля дисплея / LCD (ЖК) экрана']
    faq = [(f'Сколько стоит поменять экран на {n}?', f'Сам дисплей стоит {rng(sc["lo"], sc["hi"])}, работа — {pn}. ' + (f'Варианты отличаются качеством: {", ".join(a for a, *_ in q)}. ' if len(q) > 1 else '') + 'Итог назовём до начала ремонта.')]
    if 'glass' in k: faq.append((f'Можно ли на {n} заменить только стекло?', f'Да, если изображение и сенсор работают без дефектов. Стекло стоит {rng(k["glass"]["lo"], k["glass"]["hi"])}, работа {w["Замена стекла дисплея"]}.'))
    faq.append((f'Сколько стоит аккумулятор для {n}?', f'Батарея стоит {rng(ba["lo"], ba["hi"])}, замена {w["Замена аккумулятора"]}.' + (f' Маркировка подходящей батареи: {ba["m"]}.' if ba.get('m') else '')))
    faq.append(('Сохранятся ли мои данные?', 'При замене экрана, батареи и разъёма память не трогаем. Копию важных данных всё равно лучше сделать заранее.'))
    html = f'''<div class="kpc" role="main"><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>
<div class="kpc-h"><div><h1>{E(h1)}</h1><p>{E(lead)}</p><div class="kpc-b"><a class="kpc-a" href="{POPUP}">Заказать ремонт</a><a class="kpc-a o" href="tel:{TEL}">{PH}</a></div></div><div class="kpm-h">{TH(r, n).replace(' loading="lazy"', '')}</div></div>
<div class="kpm-q">{quick}</div>
<h2>Что чиним и сколько стоит</h2><div class="kpm-w">{work}</div>
<p style="margin-top:14px">Цены на детали на {'.'.join(DB['date'].split('-')[::-1])}. Наличие подтвердим по телефону. Диагностика при заказе ремонта бесплатна, итоговую сумму согласуем до начала работ.</p>
<h2>Какие экраны есть для {E(n)}</h2>{scr}
<h2>Как узнать свою модель</h2><p>{E(NOTE[r['b']])}</p>{ft}
<h2>Как проходит ремонт</h2><p>1. Позвоните или <a href="#online-zapis">запишитесь онлайн</a>. 2. Привезите телефон на ул. Рогачёвскую, 13 (Пн–Пт 10:00–18:30, Сб–Вс 10:00–16:00) или вызовите курьера. 3. Мастер находит причину, вы согласуете цену. 4. Ремонтируем, проверяем и выдаём с гарантией до 2 лет, срок зависит от вида работ.</p>
<h2>Вопросы и ответы</h2>{''.join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in faq)}
<h2>Другие модели</h2>{grid(r['b'], r, 12)}<p style="margin-top:16px"><a href="{DOMAIN}{T}{r['b']}/">Все модели {E(BR[r['b']])}</a></p></div>'''
    title = next(t for t in (f'Ремонт {n} в Гомеле — цены на экран и аккумулятор | Kepler', f'Ремонт {n} в Гомеле — цены | Kepler', f'Ремонт {n} в Гомеле | Kepler') if len(t) <= 66 or t.endswith('Гомеле | Kepler'))
    desc = f'Ремонт {n} в Гомеле: экран от {p2(sc["lo"])} BYN, аккумулятор от {p2(ba["lo"])} BYN плюс работа. Гарантия до 2 лет, ул. Рогачёвская, 13. {PH}'
    return h1, title, desc, html, chain


def service(r, key, rows, POPUP, TEL, PH, DOMAIN):
    """Страница услуги модели: (h1, заголовок, описание, html, цепочка)"""
    n, k, w = r['n'], r['k'], dict(rows)
    v = k[key]
    slug, nm, what, signs, check = SVC[key]
    row = next(x[2] for x in WORK if x[0] == key)
    work = w[row]
    h1 = f'{nm} {n} в Гомеле'
    chain = [('Главная', '/'), ('Телефоны', T), (BR[r['b']], T + r['b'] + '/'), (n, path(r)), (nm, spath(r, key))]
    crumbs = ' › '.join(f'<a href="{DOMAIN}{u}">{E(a)}</a>' for a, u in chain[:-1]) + f' › {E(nm)}'
    price = rng(v['lo'], v['hi'])
    lead = f'{nm} на {n}: деталь {price}, работа {work}. Точную сумму согласуем до начала ремонта.'
    opts = ''
    if key == 'screen':
        opts = '<h2>Варианты экранов</h2><div class="kpm-w">' + ''.join(
            f'<div>{ico("screen")}<div><h3>{E(a)}</h3><p>{E(QUAL[a])}</p><dl><dt>Деталь</dt><dd>{rng(x, y)}</dd><dt>Работа</dt><dd>{work}</dd></dl></div></div>' for a, x, y, p in v['q']) + '</div>'
    facts = []
    if key == 'battery':
        if v.get('m'): facts.append(('Маркировка аккумулятора', v['m']))
        if v.get('a'): facts.append(('Ёмкость батарей в продаже', f'{v["a"][0]} мА·ч' if len(v['a']) == 1 else f'{v["a"][0]}–{v["a"][-1]} мА·ч'))
    if key == 'cover' and v.get('col'): facts.append(('Цвета крышек', ', '.join(v['col'])))
    if r['codes']: facts.append(('Коды модели', ', '.join(r['codes'])))
    ft = '<table>' + ''.join(f'<tr><td>{a}</td><td style="white-space:normal">{E(str(b))}</td></tr>' for a, b in facts) + '</table>' if facts else ''
    faq = [(f'{nm} {n}: сколько это стоит?', f'Деталь — {price}, работа — {work}. Итоговую сумму назовём до начала ремонта.')]
    faq.append(('Сохранятся ли мои данные?', 'При этой работе память телефона не трогаем. Копию важных данных всё равно лучше сделать заранее.'))
    others = ''.join(f'<a class="kpm-qa" href="{DOMAIN}{spath(r, o)}">{ico(o)}<span>{SVC[o][1]}<b>{rng(k[o]["lo"], k[o]["hi"])}</b><small>деталь, работа отдельно</small></span></a>' for o in SVC if o in k and o != key)
    pic = TH(r, n).replace(' loading="lazy"', '')
    html = f'''<div class="kpc" role="main"><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>
<div class="kpc-h"><div><h1>{E(h1)}</h1><p>{E(lead)}</p><div class="kpc-b"><a class="kpc-a" href="{POPUP}">Заказать ремонт</a><a class="kpc-a o" href="tel:{TEL}">{PH}</a></div></div><div class="kpm-h">{pic}</div></div>
<div class="kpm-q"><div class="kpm-qa">{ico(key)}<span>Деталь<b>{price}</b><small>цены на {'.'.join(DB['date'].split('-')[::-1])}</small></span></div><div class="kpm-qa">{ico('work')}<span>Работа<b>{work}</b><small>{nm.lower()}</small></span></div></div>
<h2>Когда это нужно</h2><ul>{''.join(f'<li>{E(x)}</li>' for x in signs)}</ul>
{opts}{ft}
<h2>Что проверяем перед выдачей</h2><p>После ремонта проверяем {check}. Гарантия до 2 лет, срок зависит от вида работ. {E(NOTE[r['b']]) if key in ('screen', 'battery') else ''}</p>
<h2>Вопросы и ответы</h2>{''.join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in faq)}
<h2>Другие работы для {E(n)}</h2><div class="kpm-q">{others}</div><p><a href="{DOMAIN}{path(r)}">Все цены на {E(n)}</a></p></div>'''
    title = next(t for t in (f'{nm} {n} в Гомеле — цена | Kepler', f'{nm} {n} в Гомеле | Kepler', f'{nm} {n} | Kepler') if len(t) <= 66 or t.endswith(f'{n} | Kepler'))
    desc = f'{nm} {n} в Гомеле: деталь {price}, работа {work}. Диагностика при заказе ремонта бесплатна, ул. Рогачёвская, 13.'
    return h1, title, desc, html, chain
