# -*- coding: utf-8 -*-
"""Мелкая бытовая техника и швейные машины: 20 страниц (30.12.2026, владелец).

Тексты — tools/small_appliances.txt (одна страница = блок «===»). Цена ремонта «от 21 BYN» — решение владельца 30.12.2026,
как в строке «Мелкая бытовая техника» на /ceny-na-remont/. У настройки швейных машин и двух установок цены нет.
Подключается из extra_pages.py: pages() — сами страницы, hub() — ссылки на них в разделе «Бытовая техника».
"""
import html, json, os, re

E = html.escape
HUB, HUB_NAME = '/remont-bytovoj-tehniki/', 'Бытовая техника'
PRICE = 21
COUNT = 20
_cache = []


def load():
    if _cache:
        return _cache
    p = None
    for n, line in enumerate(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'small_appliances.txt'), encoding='utf-8'), 1):
        line = line.strip()
        if line.startswith('==='):
            slug, h1, name = [x.strip() for x in line[3:].split('|')]
            p = dict(slug=slug, h1=h1, name=name, P=[], Q=[])
            _cache.append(p)
        elif p and line:
            m = re.fullmatch(r'([TDIWLGPQ]): (.+)', line)
            if not m:
                raise SystemExit(f'ОШИБКА: small_appliances.txt, строка {n}')
            if m[1] in 'PQG':
                pair = tuple(x.strip() for x in m[2].split('|'))
                if len(pair) != 2:
                    raise SystemExit(f'ОШИБКА: small_appliances.txt, строка {n}: нужна пара через «|»')
                if m[1] == 'G':
                    p['G'] = pair
                else:
                    p[m[1]].append(pair)
            else:
                p[m[1]] = m[2]
    bad = [p['slug'] for p in _cache if not all(k in p for k in 'TDIWL') or not p['P'] or not p['Q'] or (kind(p) == 'repair' and 'G' not in p)]
    if bad or len(_cache) != COUNT:
        raise SystemExit(f'ОШИБКА: small_appliances.txt: страниц {len(_cache)}, неполные: {bad}')
    return _cache


def kind(p):
    return 'install' if p['slug'].startswith('ustanovka-') else 'setup' if p['slug'].startswith('nastrojka-') else 'repair'


def path(p):
    return '/' + p['slug'] + '/'


# вид страницы -> (кнопка, блок поломок, почему, советы, как проходит)
LABELS = {
    'repair': ('Заказать ремонт', 'Частые поломки', 'Почему ломается', 'Как продлить срок службы', 'Как проходит ремонт'),
    'setup': ('Заказать настройку', 'Когда нужна настройка', 'Почему сбивается настройка', 'Как сохранить настройку', 'Как проходит настройка'),
    'install': ('Заказать установку', 'Что входит в установку', 'Почему важен правильный монтаж', 'Как пользоваться после установки', 'Как проходит установка'),
}
BOOK = 'Позвоните или <a href="#online-zapis">запишитесь онлайн</a>'
SERVICE = 'Привезите {} на ул. Рогачёвскую, 13 (Пн–Пт 10:00–18:30, Сб–Вс 10:00–16:00) или вызовите курьера'
STEPS = {
    'repair': f'1. {BOOK}. 2. {SERVICE.format("устройство")}. 3. Мастер находит причину, вы согласуете цену. '
              '4. Ремонтируем, проверяем и выдаём с гарантией до 2 лет, срок зависит от вида работ.',
    'setup': f'1. {BOOK}. 2. {SERVICE.format("машину")}. 3. Мастер проверяет строчку, вы согласуете цену. '
             '4. Настраиваем и показываем результат на образце ткани.',
    'install': f'1. {BOOK}, назовите модель и размеры. 2. Согласуем стоимость и время. 3. Мастер выполняет установку. '
               '4. Проверяем работу вместе с вами.',
}


def grid(items):
    return '<div class="ke-exchange">' + ''.join(f'<a href="{u}"><b>{E(t)}</b></a>' for t, u in items) + '</div>'


def pages(render, ctx):
    """[(адрес, html)]"""
    import brand_hubs as B
    all_pages = load()
    for p in all_pages:
        k, u = kind(p), path(p)
        button, faults, why, care, how = LABELS[k]
        tail = 'Точную сумму и срок называем до начала работ.'
        if k == 'repair':
            cost = (f'{B.COST_CSS}<h2>Сколько стоит ремонт</h2><table class="bh-price"><caption>Стоимость работы без запчастей</caption>'
                    f'<tr><th>Вид ремонта</th><th>Стоимость</th></tr><tr><td>Ремонт {E(p["G"][0])}, работа</td><td>от {PRICE} BYN</td></tr></table>'
                    f'<p>Цена зависит от модели, причины поломки и стоимости детали. {tail}</p>')
        else:
            cost = f'<h2>Сколько стоит</h2><p>Цена зависит от модели и объёма работ. {tail}</p>'
        others = [(x['name'], path(x)) for x in all_pages if x is not p]
        i = all_pages.index(p)
        others = others[i:] + others[:i]          # у каждой страницы первыми идут соседние
        crumbs = f'<a href="/">Главная</a> › <a href="{HUB}">{HUB_NAME}</a> › {E(p["name"])}'
        body = f'''{ctx['EX_STYLE']}<div class="kpc" role="main" data-small-appliances><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>
<div class="kpc-h"><div><h1>{E(p['h1'])}</h1><p>{E(p['I'])}</p><div class="kpc-b"><a class="kpc-a" href="{ctx['POPUP']}">{button}</a><a class="kpc-a o" href="tel:{ctx['TEL']}">{ctx['PH']}</a></div></div><svg viewBox="0 0 220 190" aria-hidden="true">{ctx['ART']['appliance']}</svg></div>
<h2>{faults}</h2><div class="kpc-g">{''.join(f'<div><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in p['P'])}</div>
{cost}
<h2>{how}</h2><p>{STEPS[k]}</p>
<h2>{why}</h2><p>{E(p['W'])}</p>
<h2>{care}</h2><p>{E(p['L'])}</p>
<h2>Вопросы и ответы</h2>{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in p['Q'])}
<script type="application/ld+json">{B._faq_ld(p['Q'])}</script>
<h2>Другая мелкая техника</h2>{grid(others)}</div>'''
        what = p['G'][1] if k == 'repair' else p['h1'].replace(' в Гомеле', '')
        h = render(u, p['h1'], p['T'], p['D'], body, [('Главная', '/'), (HUB_NAME, HUB), (p['name'], u)], what)
        if k != 'repair':
            h = h.replace(json.dumps('Ремонт ' + what, ensure_ascii=False), json.dumps(what, ensure_ascii=False), 1)
        base = p['h1'].replace(' в Гомеле', '').lower()
        yield u, B.polish_head(h, p['T'], p['D'], f'{base}, {base} в Гомеле, {base} цена, сервисный центр Kepler', B.LOGO, p['h1'])


# в разделе «Бытовая техника» стиля .ke-exchange нет: его ставят только страницы, где есть EX_STYLE
LINK_CSS = ('<style>.ke-exchange{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:10px;margin:18px 0}'
            '.ke-exchange a{background:#fff;border:1px solid #c9dfce;border-radius:12px;padding:14px;color:#304338!important;font-weight:700;text-decoration:none}</style>')


def hub(u, h):
    """Раздел «Бытовая техника»: ссылки на страницы мелкой техники перед «Частыми поломками»."""
    if u != HUB or 'data-small-list' in h:
        return h
    pos = h.find('<h2>Частые поломки')
    if pos < 0:
        raise SystemExit('ОШИБКА: на странице «Бытовая техника» нет блока «Частые поломки»')
    links = ''.join(f'<a href="{path(p)}">{E(p["name"])}</a>' for p in load())
    return h[:pos] + LINK_CSS + f'<h2>Мелкая бытовая техника</h2><nav class="ke-exchange" data-small-list aria-label="Мелкая бытовая техника">{links}</nav>' + h[pos:]
