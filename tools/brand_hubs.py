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
            mine = sorted({r[1] for r in rr if r[0] == raw}, key=lambda x: x.lower())
            if len(mine) >= MIN_MODELS or (sec, s) in ALWAYS:
                out.append(dict(slug=s, name=re.sub(r'\s*\(.*?\)', '', raw).strip(), raw=raw, models=mine))
        out.sort(key=lambda b: (-len(b['models']), b['name'].lower()))
        _cache[sec] = out
    return _cache


def _faq_ld(faq):
    return json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
        ensure_ascii=False).replace('</', '<\\/')


def _models_html(b):
    items = ''.join(f'<li>{E(m)}</li>' for m in b['models'][:LIST_LIMIT])
    more = len(b['models']) - LIST_LIMIT
    tail = f'<p>И ещё {models_word(more)} — найдите свою в поиске ниже.</p>' if more > 0 else ''
    return (f'<style>.bh-models{{columns:2 220px;gap:20px;padding-left:18px;margin:12px 0}}.bh-models li{{margin:3px 0}}</style>'
            f'<div data-brand-models><h2>Модели {E(b["name"])}, которые мы ремонтируем</h2>'
            f'<p>В каталоге {models_word(len(b["models"]))} {E(b["name"])}. Примеры:</p><ul class="bh-models">{items}</ul>{tail}</div>')


def _grid(items):
    return '<div class="ke-exchange">' + ''.join(f'<a href="{u}"><b>{E(t)}</b></a>' for t, u in items) + '</div>'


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
        for b in brands:
            path = f'{root}{b["slug"]}/'
            if path in seen or path in wp_paths:
                continue
            name, n = b['name'], len(b['models'])
            h1 = f'Ремонт {what} {name} в Гомеле'
            lead = f'Ремонтируем {nom} {name}: диагностика, замена деталей и гарантия. Выберите свою модель или назовите её при записи.'
            examples = ', '.join(b['models'][:3])
            flinks = [(v[0], root + k + '/') for k, v in fault_pages.items()]
            others = [(o['name'], f'{root}{o["slug"]}/') for o in brands if o is not b][:12]
            fl = ''.join(f'<li>{E(x[0].upper() + x[1:])}</li>' for x in faults)
            qa = [(f'Ремонтируете {nom} {name} в Гомеле?', f'Да, ремонтируем {nom} {name} по адресу: Гомель, ул. Рогачёвская, 13. Перед ремонтом проводим диагностику и называем стоимость.'),
                  (f'Какие модели {name} вы ремонтируете?', f'В каталоге {models_word(n)} {name}, например {examples}. Если вашей модели нет в списке, позвоните: уточним, возьмёмся ли за ремонт.'),
                  (f'Сколько занимает ремонт {gen} {name}?', 'Срок зависит от неисправности и наличия детали. Точный срок называем после диагностики.'),
                  ('Даёте ли гарантию на ремонт?', 'Да, на выполненную работу и установленные детали действует гарантия. Условия уточните при записи.')]
            if sec == 'remont-plit':
                qa.append(('Ремонтируете газовые плиты?', 'Нет, только электрические плиты.'))
            chain = [('Главная', '/'), (hub_name, root), (name, path)]
            crumbs = f'<a href="/">Главная</a> › <a href="{root}">{E(hub_name)}</a> › {E(name)}'
            body = (f'{ex}<main class="kpc"><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>'
                    f'<div class="kpc-h"><div><h1>{E(h1)}</h1><p>{E(lead)}</p>'
                    f'<div class="kpc-b"><a class="kpc-a" href="{popup}">Узнать стоимость ремонта</a><a class="kpc-a o" href="tel:{tel}">Позвонить</a></div></div></div>'
                    f'{_models_html(b)}'
                    f'<h2>Частые поломки</h2><ul>{fl}</ul>' + (_grid(flinks) if flinks else '') +
                    f'<h2>Сколько стоит ремонт?</h2><p>Стоимость зависит от причины поломки и цены детали. Диагностика при ремонте бесплатна, а сумму и срок мы называем до начала работ.</p>'
                    f'<h2>Что подготовить к обращению</h2><p>Назовите марку и модель, опишите, что происходит при включении, и когда появилась неисправность.</p>'
                    f'<h2>Другие марки</h2>{_grid(others)}'
                    f'<h2>Вопросы и ответы</h2>' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in qa) +
                    f'<script type="application/ld+json">{_faq_ld(qa)}</script></main>')
            desc = f'{h1}. {lead} Запись в Kepler, ул. Рогачёвская, 13.'
            h = render(path, h1, h1 + ' | Kepler', desc, body, chain, what)
            yield path, add_picker(path, h, key=root, brand=b['raw'])


def decorate(path, h, model_index, add_picker):
    """Страницы, сделанные другими модулями: добавляем выбор модели на страницу марки и список всех марок на страницу раздела."""
    cat = catalog(model_index)
    parts = path.strip('/').split('/')
    if len(parts) == 1 and parts[0] in cat and 'data-all-brands' not in h and '<footer' in h:
        sec = parts[0]
        links = [(b['name'], f'/{sec}/{b["slug"]}/') for b in cat[sec]]
        block = (f'<div class="kpc" data-all-brands><h2>Ремонт {CATS[sec][0]} по маркам</h2>{_grid(links)}</div>')
        pos = h.find('<footer')
        return h[:pos] + block + h[pos:]
    if len(parts) == 2 and parts[0] in cat and 'data-ke-models' not in h and '<footer' in h:
        for b in cat[parts[0]]:
            if b['slug'] == parts[1]:
                pos = h.find('<footer')
                h = h[:pos] + _models_html(b) + h[pos:]
                return add_picker(path, h, key=f'/{parts[0]}/', brand=b['raw'])
    return h
