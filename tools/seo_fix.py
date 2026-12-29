"""SEO-правки страниц kepler.by из WordPress-копии и статья «Чистка ноутбука от пыли» (29.12.2026).

Раньше эти правки клали прямо на сервер, и сборка их стирала. Теперь они часть сборки:
- apply() — title/description и FAQPage (только из вопросов, видимых на странице). Меняется только <head>;
- article() и card() — статья ART_PATH и её карточка в /category/vse-stati/.
Цен в title/description нет намеренно: прайс меняется отдельно. Цена чистки в статье «от 60 BYN» — решение владельца 29.12.2026.
Где ремонтируем (на дому / в сервисе) — как в service_mode.py. Если место для правки не нашлось,
страница остаётся как была, в журнал сборки пишется «SEO: …».
"""
import html, json, re

TEL = '☎ +375 (29) 321-33-33'
# путь: (title или None, description или None, добавлять ли FAQPage)
PAGES = {
    '/ceny-na-remont/': ('Цены на ремонт техники в Гомеле — прайс-лист | Kepler', None, True),
    '/remont-noutbukov/': ('Ремонт ноутбуков в Гомеле с гарантией до 2 лет | Kepler', None, True),
    '/remont-kompyuterov/': (None,
        'Ремонт компьютеров ASUS, Acer, HP, Lenovo, Dell, MSI, Apple в Гомеле. Диагностика бесплатна при ремонте, гарантия до 2 лет. Сервис Kepler. ' + TEL, True),
    '/remont-televizorov/': ('Ремонт телевизоров в Гомеле — в сервисе и на дому | Kepler',
        'Ремонт телевизоров Samsung, LG, Philips, Horizon, Sony, Xiaomi в Гомеле. Бесплатная диагностика, в сервисе Kepler или на дому. ' + TEL, True),
    '/remont-stiralnyh-mashin/': (None,
        'Ремонт стиральных машин LG, Samsung, Beko, Indesit в Гомеле на дому. Бесплатная диагностика, гарантия. Сервис Kepler, звоните ' + TEL, True),
    '/remont-kofemashin/': ('Ремонт кофемашин в Гомеле — DeLonghi, Saeco, Philips | Kepler',
        'Ремонт кофемашин Philips, Saeco, DeLonghi, Nespresso в Гомеле. Бесплатная диагностика, приём в сервисе Kepler или курьером. ' + TEL, True),
    '/remont-posudomoechnyh-mashin/': (None,
        'Ремонт посудомоечных машин Bosch, Beko, Ariston, Electrolux в Гомеле. Бесплатная диагностика, выезд мастера на дом. Сервис Kepler. ' + TEL, True),
    '/remont-duhovyh-shkafov/': ('Ремонт духовых шкафов в Гомеле — выезд на дом | Kepler',
        'Ремонт духовых шкафов Bosch, Samsung, Electrolux, Gorenje в Гомеле. Выезд мастера на дом, бесплатная диагностика. Сервис Kepler. ' + TEL, True),
    '/kompyuternaya-pomoshh/ustanovka-antivirusa/': ('Установка антивируса в Гомеле на ПК и ноутбук | Kepler',
        'Установка антивируса на компьютер и ноутбук в Гомеле: подбор защиты, удаление вирусов, настройка. Сервис Kepler, звоните ' + TEL, False),
    '/remont-printerov/': ('Ремонт принтеров в Гомеле — HP, Canon, Epson | Kepler', None, True),
    '/o-nas/': ('О сервисном центре Kepler — ремонт техники в Гомеле', None, False),
    '/rekvizity/': ('Реквизиты сервисного центра Kepler (Кеплер), Гомель', None, False),
    '/remont-monitorov/': (None, None, True),
    '/remont-telefonov/': (None, None, True),
    '/remont-telefonov/remont-aifonov-v-gomele/': (None, None, True),
    '/remont-telefonov/samsung/': (None, None, True),
    '/remont-telefonov/xiaomi/': (None, None, True),
    '/kompyuternaya-pomoshh/': (None, None, True),
}


def _clean(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def _meta(head, attr, name, new):
    rx = re.compile(r'(<meta\s+%s="%s"\s+content=")[^"]*(")' % (attr, re.escape(name)))
    return rx.sub(lambda m: m.group(1) + html.escape(new, quote=True) + m.group(2), head)


def _dump(d):
    return json.dumps(d, ensure_ascii=False).replace('</', '<\\/')


def _graph(head, fix):
    """Правка узлов графа Yoast."""
    def one(m):
        try:
            d = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        for n in d.get('@graph', []):
            t = n.get('@type')
            fix(n, t if isinstance(t, list) else [t])
        return m.group(1) + _dump(d) + m.group(3)
    return re.sub(r'(<script type="application/ld\+json" class="yoast-schema-graph">)(.*?)(</script>)', one, head, flags=re.S)


def _head(head, title, desc):
    if title:
        head = re.sub(r'<title>.*?</title>', lambda m: '<title>' + html.escape(title, quote=False) + '</title>', head, flags=re.S)
        head = _meta(head, 'property', 'og:title', title)
    if desc:
        head = _meta(head, 'name', 'description', desc)
        head = _meta(head, 'property', 'og:description', desc)

    def fix(n, t):
        if 'WebPage' in t:
            if title:
                n['name'] = title
            if desc:
                n['description'] = desc
    return _graph(head, fix) if title or desc else head


def _faq_ld(pairs):
    return '<script type="application/ld+json">' + _dump({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in pairs]}) + '</script>\n'


def _faq(body):
    """FAQPage — только из вопросов и ответов, видимых на странице."""
    i = body.find('wpr-advanced-accordion')
    if i < 0:
        return None
    end = body.find('</section>', i)
    seg = body[i:end if end > 0 else len(body)]
    pairs = re.findall(r'wpr-acc-title-text">(.*?)</span>.*?wpr-acc-panel-content">(.*?)</div>', seg, re.S)
    pairs = [(q, a) for q, a in ((_clean(q), _clean(a)) for q, a in pairs) if q and a]
    return _faq_ld(pairs) if 2 <= len(pairs) <= 15 else None


def apply(path, h):
    if path == '/category/vse-stati/':
        return card(h)
    if path not in PAGES:
        return h
    title, desc, faq = PAGES[path]
    k = h.find('</head>')
    if k < 0 or h[:k].count('<title>') != 1:
        print('SEO: пропуск', path, '(нет </head> или <title> не один)')
        return h
    head, body = _head(h[:k], title, desc), h[k:]
    if faq and 'FAQPage' not in h:
        ld = _faq(body)
        if ld:
            head += ld
        else:
            print('SEO: FAQ не добавлен', path)
    return head + body


# ---------- статья «Чистка ноутбука от пыли» (цена «от 60 BYN» — решение владельца 29.12.2026) ----------
HOST = 'https://kepler.by'
OLD_SLUG = 'kak-uskorit-noutbuk-i-sekonomit-pochemu-apgrejd-vygodnee'   # статья-образец: та же вёрстка
NEW_SLUG = 'chistka-noutbuka-ot-pyli-gomel'
TPL_PATH, ART_PATH = f'/vse-stati/{OLD_SLUG}/', f'/vse-stati/{NEW_SLUG}/'
ART_DATE = '2026-12-29'
OLD_H = 'Как ускорить ноутбук и сэкономить: почему апгрейд выгоднее'
ART_TITLE = 'Чистка ноутбука от пыли в Гомеле: признаки и цена - Kepler'
ART_H1 = 'Чистка ноутбука от пыли в Гомеле: когда нужна и сколько стоит'
ART_DESC = 'Чистка ноутбука от пыли в Гомеле — от 60 BYN: признаки перегрева, как часто чистить, что входит в работу. Сервис Kepler.'
ART_FAQ = [
    ('Как понять, что ноутбук пора чистить от пыли?', 'Вентилятор шумит громче обычного даже при простых задачах, корпус над клавиатурой и снизу сильно греется, ноутбук тормозит в играх и тяжёлых программах или сам выключается. Это признаки перегрева, чаще всего из-за пыли в системе охлаждения.'),
    ('Как часто нужно чистить ноутбук от пыли?', 'В среднем один раз в год. Если в доме есть кошки или собаки, ноутбук часто стоит на кровати или диване или на нём много играют — раз в 6–12 месяцев.'),
    ('Сколько стоит чистка ноутбука в Гомеле?', 'В сервисе Kepler чистка ноутбука от пыли — от 60 BYN. Точную стоимость мастер назовёт после осмотра, диагностика при заказе ремонта бесплатная.'),
    ('Можно ли почистить ноутбук самому, продув решётки?', 'Продувка через решётки убирает только часть пыли, а войлок между вентилятором и радиатором остаётся. Без разборки не заменить высохшую термопасту. Если нет опыта, легко повредить шлейфы и защёлки корпуса, поэтому полную чистку лучше доверить мастеру.'),
]


def _p(t):
    return f'<p class="wp-block-paragraph">{t}</p>\n'


def _h2(t):
    return f'<div style="height:10px" aria-hidden="true" class="wp-block-spacer"></div>\n<h2 class="wp-block-heading">{t}</h2>\n'


def _list(items, tag='ul'):
    return f'<{tag} class="wp-block-list">\n' + ''.join(f'<li>{i}</li>\n' for i in items) + f'</{tag}>\n'


def _note(t, c='#efffeb'):
    return f'<p class="has-background wp-block-paragraph" style="background-color:{c}">{t}</p>\n'


def _table(head, rows):
    return ('<figure class="wp-block-table"><table class="has-fixed-layout"><thead><tr>' + ''.join(f'<th>{x}</th>' for x in head) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows) + '</tbody></table></figure>\n')


ART_BODY = (
    _p(f'Ноутбук стал шуметь, как пылесос, корпус обжигает колени, а игры и браузер начали подтормаживать? Чаще всего виновата обычная пыль. За год-два она забивает радиатор и вентилятор, горячий воздух перестаёт выходить наружу, и процессор с видеокартой перегреваются. Разбираемся, как понять, что ноутбуку нужна чистка, как часто её делать, что входит в работу мастера и сколько стоит <a href="{HOST}/remont-noutbukov/">чистка ноутбука в Гомеле</a>.')
    + _h2('Признаки, что ноутбуку нужна чистка от пыли')
    + _p('Обратите внимание на поведение ноутбука в обычной работе. Если совпадает хотя бы два пункта из списка — пора заглянуть внутрь:')
    + _list(['Вентилятор постоянно шумит, даже когда открыт только браузер или документ.',
             'Корпус над клавиатурой, у решёток или снизу сильно нагревается.',
             'Из вентиляционной решётки выходит слабый поток воздуха или видна пыль.',
             'Ноутбук тормозит в играх и тяжёлых программах, а через 10–20 минут становится ещё медленнее.',
             'Ноутбук сам выключается или перезагружается под нагрузкой.',
             'Последняя чистка была больше года назад или не делалась никогда.'])
    + _h2('Чем опасен перегрев ноутбука')
    + _p('Когда система охлаждения забита, процессор снижает частоту, чтобы не сгореть, — отсюда тормоза. Если ничего не делать, последствия становятся дороже:')
    + _list(['быстрее изнашивается вентилятор: подшипник разбивается, появляется гул и треск;',
             'высыхает термопаста и теряет свойства, температура растёт ещё сильнее;',
             'от постоянного нагрева страдают аккумулятор и материнская плата;',
             'в тяжёлых случаях отходят контакты чипов и требуется серьёзный ремонт платы.'])
    + _note('<strong>Важно</strong>: регулярная чистка стоит в разы дешевле ремонта материнской платы или видеочипа после перегрева.')
    + _h2('Как часто чистить ноутбук от пыли')
    + _p('Точный срок зависит от того, где и как используется ноутбук. Ориентируйтесь на таблицу:')
    + _table(['Условия использования', 'Как часто чистить'],
             [['Офис или дом, ноутбук стоит на столе', 'раз в 12–18 месяцев'],
              ['Дома есть кошки или собаки', 'раз в 6–12 месяцев'],
              ['Ноутбук часто стоит на кровати, диване, коленях', 'раз в 6–12 месяцев'],
              ['Игры, монтаж видео, долгая нагрузка', 'раз в 6–12 месяцев'],
              ['Появились шум, нагрев, выключения', 'сразу, не дожидаясь срока']])
    + _h2('Как проходит профессиональная чистка ноутбука')
    + _p('Полная чистка — это не продувка решёток, а работа с разборкой корпуса. Основные этапы:')
    + _list(['Разборка корпуса и снятие системы охлаждения.',
             'Очистка радиатора от слоя пыли и войлока между вентилятором и рёбрами.',
             'Чистка и проверка вентилятора, при износе — рекомендация по замене.',
             'При необходимости — замена высохшей термопасты на процессоре и видеочипе.',
             'Проверка термопрокладок, чистка платы и разъёмов от пыли.',
             'Сборка и проверка температуры под нагрузкой.'], 'ol')
    + _p(f'После чистки ноутбук работает тише, а корпус греется меньше. Если он при этом всё равно медленный, стоит подумать про апгрейд — об этом в статье <a href="{HOST}{TPL_PATH}">как ускорить ноутбук и почему апгрейд выгоднее</a>.')
    + _h2('Можно ли почистить ноутбук самостоятельно')
    + _p('Продуть решётки баллоном со сжатым воздухом можно и дома, но это лишь временная мера. Основная пыль скапливается в виде войлока между вентилятором и радиатором, и снаружи её не достать, а высохшую термопасту без разборки не заменить. При самостоятельной разборке легко сломать защёлки корпуса, порвать шлейф клавиатуры или тачпада и потерять гарантию. Если опыта нет, надёжнее доверить чистку мастеру.')
    + _h2('Сколько стоит чистка ноутбука в Гомеле')
    + _table(['Услуга', 'Стоимость'],
             [['Чистка ноутбука от пыли', 'от 60 BYN'],
              ['Чистка с заменой термопасты', f'<a href="{HOST}/remont-noutbukov/">по прайсу на ремонт ноутбуков</a>'],
              ['Диагностика ноутбука', 'бесплатно при заказе ремонта']])
    + _p(f'Остальные работы — на странице <a href="{HOST}/ceny-na-remont/">цены на ремонт</a>. Итоговую сумму мастер согласует с вами до начала работы.')
    + _note('<strong>Гарантия</strong>: на все виды работ — до 2 лет. Если нет возможности привезти ноутбук самим, его заберёт курьер.', '#eeeeee')
    + _p(f'Чистку часто совмещают с другим обслуживанием: заменой диска на SSD, добавлением оперативной памяти или <a href="{HOST}/remont-kompyuterov/">ремонтом компьютера</a>, если перегревается и настольный ПК.')
    + _h2('Частые вопросы')
    + ''.join(f'<h3 class="wp-block-heading">{q}</h3>\n' + _p(a) for q, a in ART_FAQ)
    + _h2('Заключение')
    + _p(f'Чистка ноутбука от пыли раз в год — простой способ избежать перегрева, шума и дорогого ремонта платы. Если ноутбук стал греться и шуметь, не откладывайте: обращайтесь в <a href="{HOST}/">сервис Kepler в Гомеле</a>.')
)


def article(t):
    """Страница статьи из HTML статьи-образца. None — вёрстка образца изменилась, статью не выкладываем."""
    try:
        m = 'data-widget_type="theme-post-content.default">'
        a = t.index(m) + len(m)
        e = t.index('elementor-element-57f3dd17', a)        # следующий блок после текста статьи
        e = t.rindex('</p>', a, e) + len('</p>')            # конец последнего абзаца
    except ValueError:
        print('SEO: статья не собрана — не найдены границы текста образца')
        return None
    old = t[a:e]
    if 'Заключение' not in old or 'Поделиться' in old or 'elementor-column' in old:
        print('SEO: статья не собрана — границы текста образца изменились')
        return None
    t = t[:a] + '\n@@BODY@@\n' + t[e:]
    t = t.replace(OLD_SLUG, NEW_SLUG).replace(OLD_H + ' - Kepler', ART_TITLE).replace(OLD_H, ART_H1)
    t = re.sub(r'2026-05-19T\d\d:\d\d:\d\d\+00:00', ART_DATE + 'T07:00:00+00:00', t)
    t = t.replace('<time>19 мая, 2026</time>', '<time>29 декабря, 2026</time>').replace(HOST + '/2026/05/19/', HOST + '/category/vse-stati/')
    t = re.sub(r'<time>\d+:\d+ [пд]п</time>', '<time>10:00 дп</time>', t)
    k = t.index('</head>')
    head, body = _head(t[:k], ART_TITLE, ART_DESC), t[k:]

    def fix(n, ty):
        if 'Article' in ty:
            n['headline'] = ART_H1
            n['wordCount'] = len(_clean(ART_BODY).split())
            n['keywords'] = ['Чистка ноутбука', 'Ремонт ноутбуков']
    h = _graph(head, fix) + _faq_ld(ART_FAQ) + body.replace('@@BODY@@', ART_BODY)
    if h.count('<h1') != 1 or OLD_H in h or h.count(HOST + ART_PATH) < 3:
        print('SEO: статья не собрана — остался текст образца')
        return None
    return h


def card(h):
    """Карточка статьи — первой в списке /category/vse-stati/."""
    m = re.search(r'<article class="elementor-post elementor-grid-item post-5330 .*?</article>', h, re.S)
    first = h.find('<article class="elementor-post elementor-grid-item')
    if not m or NEW_SLUG in h:
        print('SEO: карточка статьи не добавлена')
        return h
    c = m.group(0).replace(OLD_SLUG, NEW_SLUG).replace(OLD_H, ART_H1).replace('19.05.2026', '29.12.2026').replace('post-5330 ', 'post-990001 ')
    return h[:first] + c + ' ' + h[first:]
