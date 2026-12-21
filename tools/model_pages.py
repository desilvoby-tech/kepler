# -*- coding: utf-8 -*-
"""Страницы моделей телефонов: /remont-telefonov/<бренд>/<модель>/ (22.12.2026).
Данные и фото — content/models.json, assets/models/ (tools/models_from_shop.py). Цены работ — из таблицы /remont-telefonov/.
Вызывает tools/extra_pages.py."""
import html as H, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = json.load(open(ROOT + '/content/models.json', encoding='utf-8'))
E = H.escape
T = '/remont-telefonov/'
BR = {'remont-aifonov-v-gomele': 'iPhone', 'samsung': 'Samsung', 'xiaomi': 'Xiaomi и Redmi', 'roso': 'Poco', 'huawei': 'Huawei', 'honor': 'Honor', 'realme': 'Realme, Tecno, Infinix'}
p2 = lambda x: f'{x:.2f}'.replace('.', ',').replace(',00', '')
rng = lambda a, b: f'{p2(a)} BYN' if a == b else f'{p2(a)}–{p2(b)} BYN'
nat = lambda s: [int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)', s)]
by = {}
for r in DB['items']: by.setdefault(r['b'], []).append(r)
IMG = lambda k, alt='', n=320: f'<img src="/assets/models/{k}.webp" width="{n}" height="{n}" loading="lazy" alt="{E(alt)}">'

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
        'realme': 'Названия этих моделей легко перепутать, а экраны у них разные. Проверим код модели, прежде чем заказывать деталь.'}


def path(r): return f"{T}{r['b']}/{r['s']}/"


def tile(r):
    lo = r['k']['screen']['lo']
    return f'<a class="kpm" href="{path(r)}">{IMG(r["img"], "", 160)}<b>{E(r["n"].replace("Samsung ", "").replace("Xiaomi ", ""))}</b></a>'


def grid(b, skip=None, n=None):
    L = [r for r in by.get(b, []) if r is not skip]
    if n: return '<div class="kpm-g">' + ''.join(map(tile, L[:n])) + '</div>'
    top, more = L[:18], sorted(L[18:], key=lambda r: nat(r['n']), reverse=True)          # сначала ходовые: для них больше всего деталей
    h = '<div class="kpm-g">' + ''.join(map(tile, top)) + '</div>'
    return h + (f'<details class="kpm-d"><summary>Показать ещё {len(more)}</summary><div class="kpm-g">{"".join(map(tile, more))}</div></details>' if more else '')


CSS = '''<style id="kpm-css">.kpm-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}.kpc a.kpm{display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;background:#fff;border:1px solid #e3e7ee;border-radius:14px;padding:12px 10px;color:#1f2230;text-decoration:none;box-shadow:none;font-size:15px;line-height:1.35}.kpc a.kpm:hover{border-color:#088023}.kpm img,.kpm svg{width:110px;height:110px;object-fit:contain}.kpm svg{fill:none;stroke:#1f2230;stroke-width:6;stroke-linecap:round;stroke-linejoin:round}.kpm svg .g{stroke:#088023}
.kpc details.kpm-d{max-width:none;border:0;padding:0;margin:14px 0 0}.kpm-d summary{display:inline-block;padding:12px 20px;border:1px solid #088023;border-radius:10px;color:#08791f;margin-bottom:12px}.kpc .kpm-h{background:#fff;border-radius:20px;padding:14px}.kpm-h img{display:block;width:100%;height:auto}
.kpc .kpm-w{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px}.kpm-w>div{display:grid;grid-template-columns:84px minmax(0,1fr);gap:14px;border:1px solid #e3e7ee;border-radius:14px;padding:14px;align-items:start}.kpm-w img,.kpm-w svg{width:84px;height:84px;object-fit:contain}.kpm-w svg{fill:none;stroke:#1f2230;stroke-width:6;stroke-linecap:round;background:#f3f5f8;border-radius:10px;padding:12px}.kpm-w svg .g{stroke:#088023}.kpm-w p{font-size:15px;margin:0 0 8px}.kpm-w dl{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:0;font-size:15px}.kpm-w dt{color:#5b6472}.kpm-w dd{margin:0;font-weight:700}
@media(max-width:760px){.kpm-g{grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:8px}.kpm img,.kpm svg{width:84px;height:84px}.kpc a.kpm{font-size:14px;padding:10px 6px}.kpc .kpm-h{max-width:200px;margin:0 auto}}</style>'''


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
    work = ''
    for key, nm, row, sign in WORK:
        if key not in k: continue
        v = k[key]
        work += (f'<div>{IMG(v["p"], f"{nm}: деталь для {n}", 84) if v["p"] else f"<svg viewBox={chr(34)}0 0 220 190{chr(34)} aria-hidden={chr(34)}true{chr(34)}>{art}</svg>"}<div><h3>{nm}</h3><p>{sign}</p>'
                 f'<dl><dt>Деталь</dt><dd>{rng(v["lo"], v["hi"])}</dd><dt>Работа</dt><dd>{w[row] if row else "после осмотра"}</dd></dl></div></div>')
    q = sc['q']
    scr = '<table>' + ''.join(f'<tr><td>{E(a)}</td><td>{rng(x, y)}</td></tr>' for a, x, y in q) + '</table>' + ''.join(f'<p>{E(QUAL[a])}</p>' for a, _, _ in q)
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
    faq = [(f'Сколько стоит поменять экран на {n}?', f'Сам дисплей стоит {rng(sc["lo"], sc["hi"])}, работа — {pn}. ' + (f'Варианты отличаются качеством: {", ".join(a for a, _, _ in q)}. ' if len(q) > 1 else '') + 'Итог назовём до начала ремонта.')]
    if 'glass' in k: faq.append((f'Можно ли на {n} заменить только стекло?', f'Да, если изображение и сенсор работают без дефектов. Стекло стоит {rng(k["glass"]["lo"], k["glass"]["hi"])}, работа {w["Замена стекла дисплея"]}.'))
    faq.append((f'Сколько стоит аккумулятор для {n}?', f'Батарея стоит {rng(ba["lo"], ba["hi"])}, замена {w["Замена аккумулятора"]}.' + (f' Маркировка подходящей батареи: {ba["m"]}.' if ba.get('m') else '')))
    faq.append(('Сохранятся ли мои данные?', 'При замене экрана, батареи и разъёма память не трогаем. Копию важных данных всё равно лучше сделать заранее.'))
    html = f'''<div class="kpc" role="main"><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>
<div class="kpc-h"><div><h1>{E(h1)}</h1><p>{E(lead)}</p><div class="kpc-b"><a class="kpc-a" href="{POPUP}">Заказать ремонт</a><a class="kpc-a o" href="tel:{TEL}">{PH}</a></div></div><div class="kpm-h">{IMG(r["img"], n).replace(' loading="lazy"', '')}</div></div>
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
