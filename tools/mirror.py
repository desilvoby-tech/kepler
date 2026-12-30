"""Статическая копия WordPress kepler.by 1:1.

Берёт выгрузку tools/wp_fetch.py (src/wpmirror: готовый HTML страниц и все файлы оформления)
и собирает из неё сайт в dist/. Вид страниц — ровно как в WordPress: та же разметка Elementor,
те же CSS, JS, шрифты и картинки. Меняется только «невидимое»:
- убраны служебные ссылки WordPress (wp-json, xmlrpc, ленты, oEmbed, generator);
- убрана капча Cloudflare Turnstile — формы отправляет assets/kepler-forms.js
  (заявка уходит боту, как из онлайн-чата);
- подключено оформление чата assets/kplc-mobile.css и assets/kplc-mobile.js (см. CLAUDE.md);
- старые адреса меток/архивов ведут на живые страницы, sitemap и robots — свои.

Запуск: python3 tools/mirror.py [--base https://тест-адрес] [--out dist]
"""
import json, os, re, shutil, sys, datetime, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_frame
import extra_pages
import seo_fix
import shop_links
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src', 'wpmirror')
DIST = os.path.join(ROOT, 'dist')
S = json.load(open(os.path.join(ROOT, 'content', 'site.json'), encoding='utf-8'))
DOMAIN = S['domain']
BASE = DOMAIN
for k, a in enumerate(sys.argv):
    if a == '--base' and k + 1 < len(sys.argv):
        BASE = sys.argv[k + 1].rstrip('/')
    if a == '--out' and k + 1 < len(sys.argv):
        DIST = sys.argv[k + 1]
TEST = BASE != DOMAIN

# Обязательные файлы оформления чата. Без них сборка падает — см. CLAUDE.md.
REQUIRED = ['assets/kplc-mobile.css', 'assets/kplc-mobile.js', 'assets/kepler-forms.js']
CHAT_TAGS = ('<link rel="stylesheet" href="{b}/assets/kplc-mobile.css?v=2">'
             '<script src="{b}/assets/kplc-mobile.js?v=2" defer></script>')

DROP_HEAD = [
    r"<link rel='dns-prefetch' href='//challenges\.cloudflare\.com' />\s*",
    r'<link rel="alternate" type="application/rss\+xml"[^>]*>\s*',
    r'<link rel="alternate" title="oEmbed[^>]*>\s*',
    r'<link rel="https://api\.w\.org/"[^>]*>\s*',
    r'<link rel="alternate" title="JSON" type="application/json"[^>]*>\s*',
    r'<link rel="EditURI"[^>]*>\s*',
    r'<meta name="generator"[^>]*>\s*',
    r"<link rel='shortlink'[^>]*>\s*",
    r'<link rel="pingback"[^>]*>\s*',
]
DROP_SCRIPTS = ['cfturnstile-js-before', 'cfturnstile-js', 'cfturnstile-elementor-forms-js-extra',
                'cfturnstile-elementor-forms-js']


def rel_host(s):
    """Тестовая копия: адреса kepler.by → тестовый адрес (кроме API бота)."""
    if not TEST:
        return s
    s = re.sub(r'https://kepler\.by(?=/(?!\?rest_route))', BASE, s)
    s = re.sub(r'https:\\/\\/kepler\.by(?=\\/)', BASE.replace('/', '\\/'), s)
    s = re.sub(r'(["\'(])/(wp-content|wp-includes|assets)/', lambda m: m.group(1) + urlpath(BASE) + '/' + m.group(2) + '/', s)
    return s


def urlpath(b):
    m = re.match(r'https?://[^/]+(/.*)?', b)
    return (m.group(1) or '') if m else ''


# Часы (владелец, 30.12.2026): мастера в сервисе — Пн–Пт 10:00–18:30, Сб–Вс 10:00–16:00;
# выезд мастера, курьер и постамат — ежедневно 9:00–21:00. В старых текстах WordPress стояло «9:00–20:00/21:00».
# Те же часы: content/site.json, extra_pages.py, model_pages.py, work_pages.py, HOURS в assets/kepler-extra.js (онлайн-запись).
HOURS = 'Пн–Пт 10:00–18:30, Сб–Вс 10:00–16:00'
HOURS_FIX = [
    ('<b>звоните ежедневно</b> с 9:00 до 20:00.', '<b>сервис:</b> ' + HOURS + '; <b>выезд, курьер и постамат:</b> Пн–Вс 9:00–21:00.'),
    ('ежедневно с 9:00 до 20:00', HOURS),
    ('Пн–Вс: 09:00–20:00', HOURS),
    ('10:00–21:00 <strong>Постамат</strong>', '09:00–21:00 <strong>Постамат</strong>'),
    ('09:00–21:00 <strong>Курьер</strong>', '09:00–21:00 <strong>Курьер и выезд мастера</strong>'),
    ('"dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "09:00", "closes": "21:00"}',
     '"dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday"], "opens": "10:00", "closes": "18:30"},\n'
     '    {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Saturday","Sunday"], "opens": "10:00", "closes": "16:00"}'),
]


ALT_FIX = {'ЛОГО': 'Логотип сервисного центра Kepler', 'price': 'Цена ремонта', 'time (2)': 'Срок ремонта', 'time': 'Срок ремонта'}


def perf(h):
    """29.12.2026 (ТЗ SEO, п.7): без второго jQuery с CDN, inputmask локально, понятные alt, lazy-loading."""
    # на странице уже есть jQuery WordPress; второй jQuery с code.jquery.com затирал первый и грузился с чужого хоста
    h = re.sub(r'<script src="https://code\.jquery\.com/jquery-3\.6\.4\.min\.js"></script>',
               '<script>window.$=window.$||window.jQuery;</script>', h)
    h = h.replace('https://cdn.jsdelivr.net/npm/inputmask@5.0.9/dist/jquery.inputmask.min.js', 'https://kepler.by/assets/jquery.inputmask.min.js?v=1')
    for a, b_ in ALT_FIX.items():
        h = h.replace(f'alt="{a}"', f'alt="{b_}"')
    # lazy-loading для картинок ниже первого экрана (первые 3 <img> не трогаем)
    n = [0]

    def lazy(m):
        n[0] += 1
        tag = m.group(0)
        if n[0] <= 3 or 'loading=' in tag or 'fetchpriority' in tag:
            return tag
        return tag[:-1].rstrip('/').rstrip() + ' loading="lazy" decoding="async">' if tag.endswith('>') else tag
    h = re.sub(r'<img\b[^>]*>', lazy, h)
    return h


# Примеры ввода в пустых полях (владелец, 30.12.2026): видны, пока поле пустое, значением не становятся.
# aria-label хранит прежнее название поля: по нему kepler-forms.js подписывает строку заявки, если у поля нет <label>.
FIELD_EX = {
    'Номер телефона': '+375 (29) 123-45-67', '+375': '+375 (29) 123-45-67', 'Ваш телефон': '+375 (29) 123-45-67',
    'Адрес:': 'Адрес: ул. Советская, 10', 'Ваше имя': 'Имя, например Анна', 'Ваше имя:': 'Имя, например Анна',
    'Опишите проблему:': 'Опишите проблему, например: ноутбук не включается',
    'Введите сообщение': 'Например: не включается телефон',
}


def field_examples(h):
    def one(m):
        t = m.group(0)
        p = re.search(r' placeholder="([^"]*)"', t)
        if not p or p.group(1) not in FIELD_EX:
            return t
        name = 'Номер телефона' if p.group(1) == '+375' else p.group(1).rstrip(':')
        aria = '' if 'aria-label=' in t else f' aria-label="{name}"'
        return t.replace(p.group(0), f' placeholder="{FIELD_EX[p.group(1)]}"{aria}')
    return re.sub(r'<(?:input|textarea)\b[^>]*(?:name="form_fields|id="kplc-in")[^>]*>', one, h)


def process(h):
    h = field_examples(h)
    for old, new in HOURS_FIX:
        h = h.replace(old, new)
    for p in DROP_HEAD:
        h = re.sub(p, '', h)
    for sid in DROP_SCRIPTS:
        h = re.sub(r'<script[^>]*id="' + re.escape(sid) + r'"[^>]*>.*?</script>\s*', '', h, flags=re.S)
    h = re.sub(r'<div[^>]*class="[^"]*cf-turnstile[^"]*"[^>]*>\s*</div>', '', h)
    # 24.12.2026: виджет «таблица данных» Royal Elementor ждёт PerfectScrollbar, а библиотека на странице не подключена
    # (на главной 10 ошибок «PerfectScrollbar is not defined»). Подключаем её перед скриптом плагина.
    if 'perfect-scrollbar.min.js' not in h:
        h = re.sub(r'(<script[^>]*royal-elementor-addons/assets/js/frontend\.min\.js)',
                   '<script src="https://kepler.by/wp-content/plugins/royal-elementor-addons/assets/js/lib/perfect-scrollbar/perfect-scrollbar.min.js"></script>\n\\1', h, count=1)
    # постраничная навигация рубрики: WordPress отдал её от запроса ?category_name=…
    h = re.sub(r'https://kepler\.by/page/(\d+)/\?category_name=vse-stati', r'https://kepler.by/category/vse-stati/page/\1/', h)
    h = h.replace('https://kepler.by/?category_name=vse-stati', 'https://kepler.by/category/vse-stati/')
    for d in re.findall(r'https://kepler\.by(/20\d\d/\d\d/\d\d/)', h):  # ссылки «дата записи» → архивов нет
        DATE_LINKS.add(d)
    if TEST:
        h = re.sub(r"<meta name='robots' content='[^']*' />", '', h)
        h = h.replace('<meta charset="UTF-8">', '<meta charset="UTF-8"><meta name="robots" content="noindex, nofollow">', 1)
    h = perf(h)
    b = urlpath(BASE) if TEST else ''
    # 28.12.2026 (владелец): вернули прежний значок со звездой (cropped-логотип3 из WordPress) — значок СК-Сервис больше не подставляем
    if not re.search(r"""<link\b[^>]*\srel\s*=\s*['"](?:shortcut\s+)?icon['"]""", h, flags=re.I):  # страницам без значка — тоже звезда
        icon = (f'<link rel="icon" href="{b}/wp-content/uploads/2026/04/cropped-логотип3-32x32.jpg" sizes="32x32" />'
                f'<link rel="icon" href="{b}/wp-content/uploads/2026/04/cropped-логотип3-192x192.jpg" sizes="192x192" />'
                f'<link rel="apple-touch-icon" href="{b}/wp-content/uploads/2026/04/cropped-логотип3-180x180.jpg" />')
        h = re.sub(r'</head>', lambda _: icon + '\n</head>', h, count=1, flags=re.I)
    # пример серый, чтобы не путать с введённым текстом
    tail = '<style>#kplc-in::placeholder,.km-fields input::placeholder{color:#8b94a3!important;opacity:1}</style>' + CHAT_TAGS.format(b=b) + f'<script src="{b}/assets/kepler-forms.js?v=5" defer></script>' + f'<script src="{b}/assets/kepler-extra.js?v=27" defer></script>'  # 23.12.2026: плитки «Что мы ремонтируем?» — кликабельны
    assert h.count('</body>') == 1, 'нет </body>'
    h = h.replace('</body>', tail + '\n</body>')
    return rel_host(h)


def write(path, content):
    fp = os.path.join(DIST, path.strip('/'), 'index.html') if not path.endswith('.html') else os.path.join(DIST, path.strip('/'))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(content)


DATE_LINKS = set()


def redirects():
    extra = {}
    for d in DATE_LINKS:
        extra[d] = extra[d[:9]] = extra[d[:6]] = '/category/vse-stati/'
    for r, old in extra_pages.M.MOVED:      # модели Tecno и Infinix переехали из /realme/ на свои страницы (22.12.2026)
        new = extra_pages.M.path(r)
        extra[old] = new
        for k, v in extra_pages.M.SVC.items():
            if os.path.exists(os.path.join(DIST, new.strip('/'), v[0])):
                extra[old + v[0] + '/'] = new + v[0] + '/'
    for old, new in {**extra, **S.get('redirects', {})}.items():
        fp = os.path.join(DIST, old.strip('/')) if old.endswith('.html') else os.path.join(DIST, old.strip('/'), 'index.html')
        if os.path.exists(fp):
            continue
        to = BASE + quote(new)
        write(old, f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Страница перенесена</title>
<link rel="canonical" href="{DOMAIN + quote(new)}"><meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={to}"><script>location.replace({json.dumps(to)})</script></head>
<body><p>Страница перенесена: <a href="{to}">{H.escape(DOMAIN + new)}</a></p></body></html>''')


def main():
    for r in REQUIRED:
        if not os.path.exists(os.path.join(ROOT, r)) or os.path.getsize(os.path.join(ROOT, r)) == 0:
            sys.exit(f'ОШИБКА: нет {r}. Это оформление чата kepler.by/kandix — восстановите файл (см. CLAUDE.md).')
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    files = os.path.join(SRC, 'files')
    shutil.copytree(files, DIST)
    if TEST:  # абсолютные адреса kepler.by внутри CSS/JS
        for d, _, fs in os.walk(DIST):
            for fn in fs:
                if fn.endswith(('.css', '.js')):
                    fp = os.path.join(d, fn)
                    s = open(fp, encoding='utf-8', errors='surrogateescape').read()
                    s2 = rel_host(s)
                    if s2 != s:
                        open(fp, 'w', encoding='utf-8', errors='surrogateescape').write(s2)
    os.makedirs(os.path.join(DIST, 'assets'), exist_ok=True)
    for fn in os.listdir(os.path.join(ROOT, 'assets')):
        if fn.startswith(('kplc-mobile', 'kepler-forms', 'kepler-extra', 'jquery.inputmask')) or fn in ('logo.png', 'favicon-sk.png'):
            shutil.copy(os.path.join(ROOT, 'assets', fn), os.path.join(DIST, 'assets', fn))
    pages = json.load(open(os.path.join(SRC, 'pages.json'), encoding='utf-8'))
    sm = []
    for p in pages:
        if p['path'] in S.get('redirects', {}):  # дубль: страницы нет, redirects() поставит переход
            continue
        h = open(os.path.join(SRC, 'html', p['path'].strip('/'), 'index.html'), encoding='utf-8').read()
        out = process(seo_fix.apply(p['path'], extra_pages.inject(p['path'], h)))
        write(p['path'], shop_links.inject(p['path'], out))  # ссылки на магазин запчастей
        if not re.search(r"<meta name='robots' content='noindex", h) and '/page/' not in p['path']:
            sm.append((p['path'], (p.get('modified') or '')[:10] or datetime.date.today().isoformat()))
    # разделы «Планшеты», «Гаджеты и приставки» и страницы по брендам — tools/extra_pages.py
    read = lambda slug: open(os.path.join(SRC, 'html', slug, 'index.html'), encoding='utf-8').read()
    art = seo_fix.article(read(seo_fix.TPL_PATH.strip('/')))    # статья «Чистка ноутбука от пыли»
    if art:
        write(seo_fix.ART_PATH, shop_links.inject(seo_fix.ART_PATH, process(extra_pages.inject(seo_fix.ART_PATH, art))))
        sm.append((seo_fix.ART_PATH, seo_fix.ART_DATE))
    for path, h in extra_pages.pages(read):
        assert not os.path.exists(os.path.join(DIST, path.strip('/'), 'index.html')), 'страница уже есть: ' + path
        write(path, shop_links.inject(path, process(h)))
        sm.append((path, extra_pages.DATE))
    write('/chat-frame/', chat_frame.page())                  # чат для shop.kandix.by (в sitemap не нужен)
    shutil.copytree(os.path.join(ROOT, 'assets', 'models'), os.path.join(DIST, 'assets', 'models'), dirs_exist_ok=True)  # фото для страниц моделей
    shutil.copytree(os.path.join(ROOT, 'assets', 'dev'), os.path.join(DIST, 'assets', 'dev'), dirs_exist_ok=True)  # фото и рисунки устройств
    fp = os.path.join(DIST, 'assets', 'kepler-extra.js')
    s = open(fp, encoding='utf-8').read()
    assert '/*MENU*/[]' in s, 'в kepler-extra.js нет места для меню'
    open(fp, 'w', encoding='utf-8').write(s.replace('/*MENU*/[]', json.dumps(extra_pages.menu(), ensure_ascii=False)))
    p404 = os.path.join(SRC, 'html', '404.html')
    if os.path.exists(p404):
        with open(os.path.join(DIST, '404.html'), 'w', encoding='utf-8') as f:
            f.write(process(open(p404, encoding='utf-8', errors='ignore').read()))
    redirects()
    cat = '/category/vse-stati/'
    if cat not in [x[0] for x in sm]:
        sm.append((cat, datetime.date.today().isoformat()))
    xml = ''.join(f'<url><loc>{DOMAIN}{quote(u)}</loc><lastmod>{d}</lastmod></url>' for u, d in sorted(sm))
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{xml}</urlset>'
    for fn in ('sitemap.xml', 'sitemap_index.xml', 'page-sitemap.xml', 'post-sitemap.xml'):
        open(os.path.join(DIST, fn), 'w', encoding='utf-8').write(xml)
    open(os.path.join(DIST, 'robots.txt'), 'w').write(
        'User-agent: *\nDisallow: /\n' if TEST else f'User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n')
    st = os.path.join(ROOT, 'static')
    if os.path.isdir(st):
        for fn in os.listdir(st):
            shutil.copy(os.path.join(st, fn), os.path.join(DIST, fn))
    open(os.path.join(DIST, '.nojekyll'), 'w').write('')
    # проверка: на каждой странице есть оформление чата и обработчик форм
    bad = []
    for d, _, fs in os.walk(DIST):
        for fn in fs:
            if fn.endswith('.html'):
                s = open(os.path.join(d, fn), encoding='utf-8').read()
                if 'http-equiv="refresh"' in s or os.path.exists(os.path.join(ROOT, 'static', fn)):
                    continue
                if 'kplc-mobile.css' not in s or 'kplc-mobile.js' not in s or 'kepler-forms.js' not in s:
                    bad.append(os.path.relpath(os.path.join(d, fn), DIST))
    if bad:
        sys.exit('ОШИБКА: без оформления чата: ' + ', '.join(bad[:10]))
    print('страниц:', len(pages), 'в sitemap:', len(sm), '→', DIST)


if __name__ == '__main__':
    main()
