"""Расширение каталога моделей: ноутбуки (и далее телефоны, планшеты).

Файл подключается из device_catalog.py (extend) и repair_ui.py (prices).
Всё, что здесь описано, попадает в те же структуры, что и tools/device_index.json:
страницы моделей, сетки «Выберите модель», поиск, sitemap. Существующие модели не
перезаписываются: дубли отсеиваются по ключу norm(название) и по адресу.

Фото: для новых моделей нейтральные иллюстрации assets/dev/d-laptop.svg, d-tablet.svg,
d-phone.svg. Реальные фото добавляются позже файлом assets/dev/<имя> и заменой
поля photo в списке PHOTOS (ключ — norm(название)).
"""
import re

PHOTO = {'remont-noutbukov': 'd-laptop.svg', 'remont-planshetov': 'd-tablet.svg', 'remont-telefonov': 'd-phone.svg'}
PHOTOS = {}   # norm(название) -> имя файла в assets/dev/ (реальное фото модели)

# (slug бренда, название бренда, префикс в названиях моделей, [модели])
LAPTOPS = [
    ('acer', 'Acer', 'Acer', ['Aspire 1', 'Aspire 7', 'Aspire Go 15', 'Aspire Lite 15', 'Extensa 15', 'Nitro 16', 'Nitro V 16',
        'Predator Helios 300', 'Predator Helios Neo 16', 'Predator Triton 14', 'Swift 3', 'Swift 14', 'Swift Go 14', 'Swift X 14',
        'TravelMate P2', 'TravelMate P4']),
    ('dell', 'Dell', 'Dell', ['Inspiron 14', 'Inspiron 16', 'Vostro 14', 'Vostro 3520', 'G15', 'G16', 'XPS 13', 'XPS 15', 'XPS 17',
        'Alienware m16', 'Alienware m18', 'Alienware x16', 'Latitude 5440', 'Latitude 7440', 'Precision 3581']),
    ('hp', 'HP', 'HP', ['14s', '17', 'Laptop 15-fd', 'Pavilion 14', 'Pavilion Gaming 15', 'Victus 15', 'OMEN 15', 'OMEN Transcend 14',
        'ProBook 440', 'ProBook 450', 'EliteBook 650', 'EliteBook 840', 'Envy 16', 'Envy x360', 'Spectre x360 14', 'ZBook Firefly 14',
        'Dragonfly G4']),
    ('msi', 'MSI', 'MSI', ['Modern 15', 'Thin 15', 'Katana 15', 'Katana A15 AI', 'Cyborg 15', 'Sword 16 HX', 'Bravo 15', 'Pulse 15',
        'Stealth 14 Studio', 'Stealth 16 AI Studio', 'Raider GE78 HX', 'Titan 18 HX', 'Vector 16 HX', 'Prestige 14', 'Prestige 16',
        'Creator Z16', 'Summit E16']),
    ('samsung', 'Samsung', 'Samsung', ['Galaxy Book Go', 'Galaxy Book S', 'Galaxy Book2', 'Galaxy Book2 360', 'Galaxy Book2 Pro',
        'Galaxy Book2 Pro 360', 'Galaxy Book3', 'Galaxy Book3 360', 'Galaxy Book3 Pro', 'Galaxy Book3 Pro 360', 'Galaxy Book3 Ultra',
        'Galaxy Book4', 'Galaxy Book4 Pro', 'Galaxy Book4 Pro 360', 'Galaxy Book4 Ultra', 'Galaxy Book4 Edge', 'Galaxy Book5 Pro',
        'Galaxy Book5 Pro 360', 'Notebook 9 Pro']),
    ('toshiba', 'Toshiba', 'Toshiba', ['Satellite C660', 'Satellite C850', 'Satellite L50', 'Satellite L850', 'Satellite P50',
        'Satellite S50', 'Satellite U940', 'Satellite Pro C50', 'Satellite Pro L50', 'Satellite Pro R50', 'Tecra A50', 'Tecra Z50',
        'Portege X30', 'Portege Z30', 'Qosmio X70']),
    ('huawei', 'Huawei', 'Huawei', ['MateBook 13', 'MateBook 14', 'MateBook 14s', 'MateBook 16', 'MateBook 16s', 'MateBook D 16',
        'MateBook B3', 'MateBook E', 'MateBook X', 'MateBook X Pro']),
    ('honor', 'Honor', 'Honor', ['MagicBook 15', 'MagicBook 16', 'MagicBook 14 Pro', 'MagicBook Pro 16', 'MagicBook X14',
        'MagicBook X 14 Pro', 'MagicBook X 16 Pro', 'MagicBook Art 14']),
    ('lenovo', 'Lenovo', 'Lenovo', ['IdeaPad 1', 'IdeaPad Slim 3', 'IdeaPad Slim 5', 'IdeaPad Flex 5', 'V14', 'V15', 'V17', 'LOQ 16',
        'Legion 5i', 'Legion 7', 'Legion 9i', 'Legion Pro 5', 'Legion Pro 7', 'Legion Slim 5', 'ThinkPad E14', 'ThinkPad L14',
        'ThinkPad L15', 'ThinkPad T14', 'ThinkPad T14s', 'ThinkPad T16', 'ThinkPad X13', 'ThinkPad X1 Carbon', 'ThinkPad X1 Yoga',
        'ThinkPad P1', 'ThinkPad P14s', 'ThinkBook 14', 'ThinkBook 16', 'Yoga 7', 'Yoga 9i', 'Yoga Slim 7']),
    ('asus', 'ASUS', 'ASUS', ['Vivobook 14', 'Vivobook 17', 'Vivobook Go 14', 'Vivobook Pro 15', 'Vivobook S 14', 'Vivobook S 15',
        'X515', 'X540', 'Zenbook 15', 'Zenbook Duo', 'Zenbook Pro 14', 'Zenbook S 13', 'ROG Zephyrus G14', 'ROG Zephyrus G16',
        'ROG Strix Scar 16', 'ROG Strix Scar 18', 'ROG Flow X13', 'ROG Flow Z13', 'TUF Gaming A15', 'TUF Gaming A17', 'TUF Gaming F16',
        'ExpertBook B1', 'ExpertBook B5', 'ExpertBook B9', 'ProArt Studiobook 16']),
    ('xiaomi', 'Xiaomi', 'Xiaomi', ['RedmiBook 14', 'RedmiBook 15', 'RedmiBook Pro 14', 'RedmiBook Pro 15', 'Redmi G 16',
        'Redmi G Pro 14', 'Book Air 13', 'Book Pro 14', 'Book Pro 16', 'Book S 12.4']),
    ('microsoft', 'Microsoft Surface', 'Microsoft', ['Surface Laptop 3', 'Surface Laptop 4', 'Surface Laptop 5', 'Surface Laptop 6',
        'Surface Laptop 7', 'Surface Laptop Go 2', 'Surface Laptop Go 3', 'Surface Laptop Studio', 'Surface Laptop Studio 2',
        'Surface Book 3']),
    ('gigabyte', 'Gigabyte', 'Gigabyte', ['G5', 'G6', 'G7', 'A16', 'Aorus 15', 'Aorus 16X', 'Aero 14', 'Aero 16']),
    ('razer', 'Razer', 'Razer', ['Blade 14', 'Blade 15', 'Blade 16', 'Blade 17', 'Blade 18', 'Blade Stealth 13']),
    ('lg', 'LG', 'LG', ['gram 14', 'gram 15', 'gram 16', 'gram 17', 'gram Pro 16', 'gram Style']),
    ('infinix', 'Infinix', 'Infinix', ['INBook X1', 'INBook X2', 'INBook X3', 'INBook Y1 Plus', 'INBook Y2 Plus', 'INBook Air Pro']),
    ('tecno', 'Tecno', 'Tecno', ['Megabook T1', 'Megabook K15S', 'Megabook S1']),
    ('realme', 'Realme', 'Realme', ['Book', 'Book Prime']),
    ('chuwi', 'Chuwi', 'Chuwi', ['HeroBook Pro', 'GemiBook Plus', 'CoreBook X', 'MiniBook X']),
]
GAMING = re.compile(r'nitro|predator|tuf|rog|legion|loq|victus|omen|katana|thin 15|cyborg|stealth|raider|titan|vector|sword|alienware|'
                    r'\bg1[56]\b|aorus|blade|\bg[567]\b|strix|zephyrus|helios|bravo|pulse|gaming|redmi g', re.I)


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower().replace('+', '-plus-')).strip('-')


def extend(devices, brands, by_parent, by_name, norm):
    """Добавляет новые модели и бренды. Возвращает список добавленных путей."""
    added = []
    root = '/remont-noutbukov/'
    have_keys = {k for (g, k) in by_name if g == 'remont-noutbukov'}
    for bslug, bname, prefix, models in LAPTOPS:
        parent = root + bslug + '/'
        if parent not in brands:
            brands[parent] = [bname, PHOTO['remont-noutbukov'], False]
        elif not brands[parent][1]:
            brands[parent][1] = PHOTO['remont-noutbukov']
        for m in models:
            name = f'{prefix} {m}'
            key = norm(name)
            dest = parent + slug(m) + '/'
            if key in have_keys or dest in devices:
                continue
            photo = PHOTOS.get(key) or PHOTO['remont-noutbukov']
            devices[dest] = [parent, name, photo, False, key]
            by_parent[parent].append(dest)
            by_name['remont-noutbukov', key] = dest
            have_keys.add(key)
            added.append(dest)
    return added


def prices(pages, devices, added):
    """Таблица цен для новых моделей: как у модели того же класса (игровые / обычные)."""
    std = pages.get('/remont-noutbukov/acer/aspire-3/')
    game = pages.get('/remont-noutbukov/acer/nitro-5/')
    brand_rows = pages.get('/remont-noutbukov/dell/')
    for dest in added:
        name = devices[dest][1]
        if dest.startswith('/remont-noutbukov/') and std and game:
            pages[dest] = list(game if GAMING.search(name) else std)
    for dest in {d.rsplit('/', 2)[0] + '/' for d in added}:
        if dest.startswith('/remont-noutbukov/') and dest not in pages and brand_rows:
            pages[dest] = list(brand_rows)


# ---------- тексты для страниц новых моделей ----------
_CLASSES = [
    ('gaming', GAMING, 'игровой ноутбук',
     'Игровые ноутбуки работают под высокой нагрузкой, поэтому чаще всего к нам приходят с перегревом, шумом кулеров и выключением в играх. '
     'Начинаем с диагностики системы охлаждения: чистим радиатор и вентиляторы, меняем термопасту и при необходимости термопрокладки.',
     ['Перегрев и троттлинг в играх', 'Шумят или не крутятся кулеры', 'Артефакты и пропадает изображение', 'Не работает клавиатура или подсветка', 'Не заряжается, быстро садится батарея']),
    ('convertible', re.compile(r'360|x360|flex|flow|yoga|spin|duo|surface (?:book|laptop studio)', re.I), 'ноутбук-трансформер',
     'У трансформеров нагрузка приходится на шарниры и сенсорную матрицу: чаще всего приходят с разболтанными петлями, трещинами стекла и сбоями касаний. '
     'Проверяем крепления корпуса, шлейф матрицы и работу стилуса и сенсора.',
     ['Люфт или хруст в петлях', 'Трещина на экране, не работает сенсор', 'Не заряжается или быстро разряжается', 'Не включается после падения', 'Залили жидкостью']),
    ('business', re.compile(r'thinkpad|thinkbook|elitebook|probook|latitude|vostro|travelmate|expertbook|precision|zbook|dragonfly|\bv1[457]\b|extensa|summit|prestige|tecra|portege|satellite pro|matebook b|galaxy book\d? ?pro(?! 360)', re.I), 'ноутбук для работы',
     'Рабочие ноутбуки обычно используются каждый день, поэтому изнашиваются клавиатура, разъёмы, петли и аккумулятор. '
     'Сохраняем ваши данные: перед ремонтом согласуем, нужна ли резервная копия диска.',
     ['Не включается или перезагружается', 'Не работает клавиатура или тачпад', 'Не заряжается или не держит заряд', 'Не видит порты и док-станцию', 'Разбит или мерцает экран']),
    ('slim', re.compile(r'zenbook|xps|gram|swift|surface laptop|matebook (?:13|14|16|x|e)|galaxy book|magicbook|book (?:air|pro|s)|stealth|aero|blade|aspire (?:1|go)|lite|go \d|ideapad slim|yoga slim|vivobook s|vivobook go|megabook|hero|gemibook|minibook|corebook|inbook|spectre|envy|aspire 7', re.I), 'тонкий и лёгкий ноутбук',
     'В тонких ноутбуках компоненты плотно уложены, а аккумулятор часто приклеен, поэтому важно подобрать правильную деталь и аккуратно вскрыть корпус. '
     'Типичные обращения — износ батареи, пятна и полосы на матрице, залипающие клавиши.',
     ['Быстро разряжается аккумулятор', 'Полосы, пятна или трещина на матрице', 'Не работает клавиша или тачпад', 'Не включается', 'Греется и шумит вентилятор']),
]
_DEFAULT = ('универсальный ноутбук',
            'Это ноутбук для учёбы, работы и дома. Обычно к нам приносят его после падения, из-за износа аккумулятора или из-за загрязнения системы охлаждения. '
            'Сначала проводим диагностику, затем называем стоимость и срок.',
            ['Не включается или зависает', 'Не заряжается, быстро садится батарея', 'Разбит экран или полосы на матрице', 'Не работает клавиатура или тачпад', 'Шумит и перегревается'])


def laptop_class(name):
    for _k, rx, label, intro, issues in _CLASSES:
        if rx.search(name):
            return label, intro, issues
    return _DEFAULT


def seo_block(name, brand_name, path):
    """HTML + FAQPage JSON-LD для страницы новой модели ноутбука."""
    import html, json
    label, intro, issues = laptop_class(name)
    e = html.escape
    faq = [
        (f'Сколько стоит ремонт {name} в Гомеле?',
         f'Стоимость зависит от неисправности и наличия детали. Ориентировочные цены на основные работы указаны в таблице выше. Точную сумму называем после диагностики, а при ремонте диагностика бесплатна.'),
        (f'Можно ли отремонтировать {name} без потери данных?',
         'В большинстве случаев да: замена матрицы, клавиатуры, аккумулятора и чистка не затрагивают диск. Если нужна работа с платой или накопителем, мы заранее предупредим и предложим сохранить данные.'),
        (f'Что принести на диагностику {name}?',
         'Принесите ноутбук и зарядное устройство. Расскажите, когда появилась проблема, падал ли ноутбук и заливали ли его. Это помогает быстрее найти причину.'),
    ]
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    li = ''.join(f'<li>{e(x)}</li>' for x in issues)
    qa = ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in faq)
    return (f'<h2>О ремонте {e(name)}</h2><p>{e(name)} — {label} бренда {e(brand_name)}. {e(intro)}</p>'
            f'<h2>С чем обращаются владельцы {e(name)}</h2><ul>{li}</ul>'
            f'<p>Не нашли свою проблему? Опишите её мастеру через форму или по телефону: подскажем, возможен ли ремонт и сколько он займёт.</p>'
            f'<h2>Вопросы и ответы</h2>{qa}'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>')
