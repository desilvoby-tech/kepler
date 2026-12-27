"""Страницы отдельных работ /<раздел>/<работа>/ (28.12.2026): «Замена тэна духового шкафа», «Заправка кондиционера фреоном» и т. д.

Тексты — tools/work_texts.txt (работа|когда нужна|что делаем). Название работы совпадает со строкой прайса: цена берётся из таблицы
раздела (brand_hubs.hub_info) или из seo_articles.PRICES; если её нет — «после диагностики». Новая работа = новая строка в файле.
"""
import html, json, os, re
import brand_hubs as B, seo_articles as S

E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
# названия, которые не складываются из «работа + техника»
NAME = {
    ('remont-gejmpadov', 'Чистка после залития'): 'Чистка геймпада после залития',
    ('remont-gejmpadov', 'Замена стика (устранение дрейфа)'): 'Замена стика геймпада, устранение дрейфа',
    ('remont-igrovyh-pristavok', 'Ремонт после залития'): 'Ремонт игровой приставки после залития',
    ('remont-igrovyh-pristavok', 'Чистка от пыли и замена термопасты'): 'Чистка игровой приставки и замена термопасты',
    ('remont-ibp', 'Ремонт после перегрузки'): 'Ремонт ИБП после перегрузки',
    ('remont-kondicionerov', 'Заправка фреоном'): 'Заправка кондиционера фреоном',
    ('remont-holodilnikov', 'Заправка фреоном'): 'Заправка холодильника фреоном',
    ('remont-boylerov', 'Очистка бака от накипи'): 'Очистка бойлера от накипи',
    ('remont-varochnyh-panelej', 'Устранение ошибок панели'): 'Устранение ошибок варочной панели',
    ('remont-pylesosov-v-gomele', 'Чистка и промывка системы'): 'Чистка и промывка пылесоса',
    ('remont-stiralnyh-mashin', 'Извлечение предметов'): 'Извлечение предметов из стиральной машины',
    ('remont-stiralnyh-mashin', 'Ремонт/замена электронного модуля'): 'Ремонт и замена модуля стиральной машины',
    ('remont-kofemashin', 'Чистка от кофейных масел'): 'Чистка кофемашины от кофейных масел',
    ('remont-plit', 'Ремонт таймера и электронного блока'): 'Ремонт таймера и электронного блока электроплиты',
    ('remont-varochnyh-panelej', 'Замена сенсорной панели'): 'Замена сенсора варочной панели',
    ('remont-kondicionerov', 'Устранение утечки фреона'): 'Устранение утечки фреона в кондиционере',
    ('remont-holodilnikov', 'Устранение утечки хладагента'): 'Устранение утечки фреона в холодильнике',
    ('remont-stiralnyh-mashin', 'Устранение течи'): 'Устранение течи стиральной машины',
    ('remont-posudomoechnyh-mashin', 'Замена сливного насоса (помпа)'): 'Замена помпы посудомоечной машины',
    ('remont-televizorov', 'Настройка ТВ'): 'Настройка телевизора',
    ('remont-printerov', 'Ремонт снпч принтера'): 'Ремонт СНПЧ принтера',
}
GEN = {'remont-elektrotransporta': 'электросамоката', 'remont-plit': 'электроплиты'}
_c = {}


def works():
    """раздел -> [(адрес, название, строка прайса, когда, что делаем, цена)]"""
    if _c:
        return _c
    sec = None
    for l in open(os.path.join(HERE, 'work_texts.txt'), encoding='utf-8'):
        l = l.strip()
        if not l or l[0] == '#':
            continue
        if l[0] == '@':
            sec = l[1:]
            _c[sec] = []
            continue
        key, when, do = l.split('|')
        gen = GEN.get(sec, B.CATS[sec][1])
        name = NAME.get((sec, key))
        if not name:
            stem = gen.split()[-1][:6].lower()
            has = stem in key.lower() or (sec == 'remont-duhovyh-shkafov' and 'духов' in key)
            name = key if has else f'{key} {gen}'
        own = dict(B.hub_info(sec)[1])
        p = own.get(key) or (f'от {S.PRICES[sec][key]} BYN' if key in S.PRICES.get(sec, {}) else '')
        _c[sec].append((f'/{sec}/{B.slug(key)}/', name, key, when, do, p))
    return _c


def grid(items):
    return '<div class="ke-exchange">' + ''.join(f'<a href="{u}"><b>{E(t)}</b>{f"<br>{E(p)}" if p else ""}</a>' for t, u, p in items) + '</div>'


def low(s):
    return s if s[:2].isupper() else s[0].lower() + s[1:]


def pages(render, ctx, model_index, seen):
    ex, popup, tel = ctx['EX_STYLE'], ctx['POPUP'], ctx['TEL']
    cat = B.catalog(model_index)
    for sec, items in works().items():
        nom = B.NOM[sec]
        root = f'/{sec}/'
        hub = nom if nom[:2].isupper() else nom[0].upper() + nom[1:]
        brands = [(b['name'], f'{root}{b["slug"]}/', '') for b in cat.get(sec, [])[:16]]
        brands = [x for x in brands if x[1] in seen]
        img = B.hub_info(sec)[0]
        for url, name, key, when, do, price in items:
            if url in seen:
                continue
            h1 = f'{name} в Гомеле'
            ttl = f'{h1} — цена {price} | Kepler' if price else f'{h1} — цена и сроки | Kepler'
            desc = f'{h1}{": " + price if price else ""}. {when} Диагностика при ремонте бесплатно, ул. Рогачёвская, 13.'
            parts = sec in S.WITH_PARTS and key in S.PRICES.get(sec, {})
            cost = (f'Ориентировочно {price}. Входит ли в эту сумму деталь для вашей модели, скажем после диагностики.' if price and parts else f'Работа стоит {price}, деталь считается отдельно.' if price else 'Точной цены заранее нет: она зависит от модели и детали.')
            faq = [(f'Сколько стоит {low(name)}?' if name.startswith(('Замена', 'Чистка', 'Очистка', 'Заправка', 'Настройка', 'Прочистка', 'Декальц')) else f'Какая цена на {low(name)}?',
                    cost + ' Сумму называем после диагностики, до начала работ.'),
                   ('Как понять, что нужна именно эта работа?', when + ' Похожие признаки бывают и у других поломок, поэтому сначала проводим диагностику.'),
                   ('Есть ли гарантия?', 'Да, на выполненную работу и установленные детали действует гарантия. Срок назовём при выдаче.')]
            chain = [('Главная', '/'), (hub, root), (name, url)]
            crumbs = f'<a href="/">Главная</a> › <a href="{root}">{E(hub)}</a> › {E(name)}'
            others = [(n, u, p) for u, n, k, w, d, p in items if u != url]
            i = [x[0] for x in items].index(url)
            other = (others[i:] + others[:i])[:9]
            ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}, ensure_ascii=False).replace('</', '<\\/')
            body = (f'{ex}{B.COST_CSS}<main class="kpc" data-work><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>'
                    f'<div class="kpc-h"><div><h1>{E(h1)}</h1><p>{E(when)}</p>'
                    f'<div class="kpc-b"><a class="kpc-a" href="{popup}">Записаться на ремонт</a><a class="kpc-a o" href="tel:{tel}">Позвонить</a></div></div></div>'
                    f'<h2>Цена работы</h2><table class="bh-price"><tr><th>Вид работы</th><th>Стоимость</th></tr><tr><td>{E(name)}</td><td>{E(price) or "После диагностики"}</td></tr>'
                    f'<tr><td>Диагностика</td><td>Бесплатно при ремонте</td></tr></table>'
                    f'<p>{"Цена ориентировочная" if parts else "Цена указана за работу без запчастей"}. Итог зависит от модели и детали, его согласуем до начала ремонта.</p>'
                    f'<h2>Когда это нужно</h2><p>{E(when)}</p><h2>Что делаем</h2><p>{E(do)}</p>'
                    + (f'<h2>Выберите марку</h2>{grid(brands)}' if brands else '')
                    + (f'<h2>Другие работы</h2>{grid(other)}' if other else '')
                    + '<h2>Как сдать в ремонт</h2><p>Привезите технику на ул. Рогачёвскую, 13 (Пн–Пт 10:00–18:30, Сб–Вс 10:00–16:00) или позвоните, чтобы уточнить доставку курьером или выезд. Назовите марку и модель с наклейки.</p>'
                    + '<h2>Вопросы и ответы</h2>' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq)
                    + f'<script type="application/ld+json">{ld}</script></main>')
            h = render(url, h1, ttl, desc, body, chain, name)
            n = low(name)
            kw = f'{n}, {n} в Гомеле, {n} цена, {n} стоимость, {n} недорого, {B.CATS[sec][0]} ремонт Гомель, сервисный центр Гомель'
            yield url, B.polish_head(h, ttl, desc, kw, img, h1)


def hub_block(path, h):
    """Ссылки на страницы работ в разделе."""
    items = works().get(path.strip('/'))
    if not items or 'data-works' in h or '<footer' not in h:
        return h
    p = h.find('<footer')
    css = '<style>.ke-exchange{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:10px;margin:18px 0}.ke-exchange a{background:#fff;border:1px solid #c9dfce;border-radius:12px;padding:14px;color:#304338!important;text-decoration:none}</style>'
    return h[:p] + css + f'<div class="kpc" data-works data-more-pages><h2>Отдельные работы и цены</h2>{grid([(n, u, pr) for u, n, k, w, d, pr in items])}</div>' + h[p:]
