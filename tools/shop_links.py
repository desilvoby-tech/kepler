"""Ссылки на магазин запчастей shop.kandix.by (24.12.2026, владелец): блок перед подвалом, статикой в HTML.
На странице раздела — нужные разделы магазина, на странице модели телефона — та же модель.
Список страниц моделей магазина: content/shop_models.json. Обновить: python3 tools/shop_links.py ../kandix-shop
Из этого же файла берут блок kandix.by и kandix.com."""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = 'https://shop.kandix.by'
MODELS = os.path.join(ROOT, 'content', 'shop_models.json')
A, X, S, H, Z, N = ('apple_iphone_moduli_zashchitnye_stekla_akkumulyatory', 'xiaomi_moduli_zashchitnye_stekla_akkumulyatory', 'samsung_moduli_akkumulyatory',
                    'huawei_moduli_akkumulyatory', 'zte_moduli_akkumulyatory', 'nokia_akkumulyatory_dlya_telefonov')
PHONE = [('Запчасти для iPhone', A), ('для Samsung', S), ('для Xiaomi', X), ('для Huawei и Honor', H), ('для Realme, Tecno, Infinix', Z)]
LAP = [('Клавиатуры для ноутбуков', 'klaviatury_noutbukov'), ('Матрицы', 'matritsy_noutbukov'), ('Аккумуляторы', 'akkumulyatory_noutbukov'),
       ('Блоки питания', 'bloki_pitaniya_noutbukov'), ('Кулеры', 'kulery_ventilyatory_noutbukov')]
HOME = [('Запчасти для телефонов', '/modeli.html'), ('Запчасти для ноутбуков', 'klaviatury_noutbukov'), ('Детали стиральных машин', 'stiralnye_mashiny'), ('Детали холодильников', 'kholodilniki')]
# начало адреса страницы → ссылки (первое совпадение)
RULES = [
    ('/remont-telefonov/samsung/', [('Запчасти для Samsung', S), ('Дисплеи Samsung', S + '/moduli_samsung'), ('Аккумуляторы Samsung', S + '/akkumulyatory_samsung')]),
    ('/remont-telefonov/xiaomi/', [('Запчасти для Xiaomi, Redmi, Poco', X), ('Дисплеи Xiaomi', X + '/moduli_xiaomi_90'), ('Аккумуляторы Xiaomi', X + '/akkumulyatory_xiaomi')]),
    ('/remont-telefonov/poco/', [('Запчасти для Poco и Xiaomi', X), ('Дисплеи Xiaomi', X + '/moduli_xiaomi_90')]),
    ('/remont-telefonov/roso/', [('Запчасти для Poco и Xiaomi', X), ('Дисплеи Xiaomi', X + '/moduli_xiaomi_90')]),
    ('/remont-telefonov/huawei/', [('Запчасти для Huawei', H), ('Дисплеи Huawei и Honor', H + '/moduli_huawei'), ('Аккумуляторы Huawei', H + '/akkumulyatory_huawei')]),
    ('/remont-telefonov/honor/', [('Запчасти для Honor', H), ('Дисплеи Honor и Huawei', H + '/moduli_huawei'), ('Аккумуляторы Honor', H + '/akkumulyatory_huawei')]),
    ('/remont-telefonov/remont-aifonov-v-gomele/', [('Запчасти для iPhone', A), ('Дисплеи iPhone', A + '/moduli_apple_iphone'), ('Аккумуляторы iPhone', A + '/akkumulyatory_apple_iphone')]),
    ('/remont-telefonov/realme/', [('Запчасти для Realme, Vivo, Tecno, Infinix', Z), ('Дисплеи', Z + '/moduli_zte')]),
    ('/remont-telefonov/zte/', [('Запчасти для ZTE и Realme', Z)]),
    ('/remont-telefonov/lenovo/', [('Детали для Lenovo, Nokia, LG', N)]), ('/remont-telefonov/sony/', [('Детали для Sony, Nokia, Lenovo', N)]),
    ('/remont-telefonov/', PHONE), ('/remont-planshetov/', PHONE),
    ('/remont-noutbukov/', LAP), ('/remont-kompyuterov/', [('SSD и HDD', 'privody_hdd_ssd_optibay_noutbukov'), ('Термопаста и расходники', 'raskhodnye_materialy_dlya_payki_i_remonta_tekhniki_1'), ('Инструмент', 'instrument')]),
    ('/remont-stiralnyh-mashin/', [('Запчасти для стиральных машин', 'stiralnye_mashiny')]), ('/remont-sushilnyh-mashin/', [('Запчасти для стиральных машин', 'stiralnye_mashiny')]),
    ('/remont-holodilnikov/', [('Запчасти для холодильников', 'kholodilniki')]),
    ('/remont-posudomoechnyh-mashin/', [('Запчасти для посудомоечных машин', 'posudomoechnye_mashiny')]), ('/remont-duhovyh-shkafov/', [('Запчасти для плит и духовок', 'plity_i_dukhovki')]),
    ('/remont-kofemashin/', [('Запчасти для кофемашин', 'kofemashiny')]), ('/remont-pylesosov/', [('Запчасти для пылесосов', 'pylesosy')]),
    ('/remont-mikrovolnovok/', [('Запчасти для микроволновок', 'mikrovolnovki')]), ('/remont-hlebopechek/', [('Запчасти для хлебопечек', 'khlebopechki')]),
    ('/remont-televizorov/', [('Подсветка для телевизоров', 'led_podsvetka_dlya_tv')]), ('/remont-monitorov/', [('Инструмент и расходники для ремонта', 'instrument')]),
    ('/kompyuternaya-pomosh', LAP)]
CSS = ('<style>.kshop{box-sizing:border-box;max-width:1140px;margin:28px auto;padding:20px 22px;border:1px solid #d9dfe5;border-radius:12px;background:#fff;color:#1d2a33;font:16px/1.5 Arial,sans-serif}'
       '.kshop b{display:block;font-size:19px;margin-bottom:4px}.kshop p{margin:0 0 12px}.kshop div{display:flex;flex-wrap:wrap;gap:8px}.kshop a{display:inline-flex;align-items:center;min-height:40px;padding:6px 14px;'
       'border:1px solid #0f6e62;border-radius:8px;color:#0f6e62!important;text-decoration:none!important}.kshop a:hover{background:#0f6e62;color:#fff!important}@media(max-width:1180px){.kshop{margin:24px 14px}}</style>')
_m = None


def models():
    global _m
    if _m is None: _m = set(json.load(open(MODELS, encoding='utf-8'))) if os.path.exists(MODELS) else set()
    return _m


def model(path):
    """/remont-telefonov/<бренд>/<модель>/… → страница этой модели в магазине."""
    m = re.match(r'/remont-telefonov/([^/]+)/([^/]+)/', path)
    if not m: return ''
    s = re.sub(r'^galaxy-', 'samsung-', m[2])
    c = [s, 'xiaomi-' + s, 'samsung-' + s, 'huawei-' + s, 'iphone-' + s, s + '-4g']
    return next((x for x in c if x in models()), '')


_n = {}


def name(path):
    if not _n:
        d = json.load(open(os.path.join(ROOT, 'content', 'models.json'), encoding='utf-8'))
        _n.update({(x['b'], x['s']): x['n'] for x in d['items'] + d['more']})
    return _n.get(tuple(path.split('/')[2:4]), 'этой модели')


def block(path):
    path = re.sub(r'^/remont-tehniki/(?=.)', '/', path)          # адреса kandix.com
    u = lambda x: SHOP + (x if x.startswith('/') else f'/c/{x}/')
    links = next((l for p, l in RULES if path.startswith(p)), HOME)
    mid = model(path)
    if mid:
        links = [('Запчасти для ' + name(path), f'/modeli/{mid}.html')] + links[:1]
        t = 'Нужна только деталь? В нашем магазине собраны запчасти для этой модели с ценами.'
    else:
        t = 'Нужна только деталь? Купите её в нашем магазине: самовывоз в Гомеле, доставка по Беларуси.'
    links = links + ([('Весь каталог', '/')] if len(links) < 5 else [])
    return (CSS + f'<aside class="kshop" aria-label="Магазин запчастей"><b>Магазин запчастей Kandix</b><p>{t}</p><div>' +
            ''.join(f'<a href="{u(x)}">{html.escape(n)}</a>' for n, x in links) + '</div></aside>')


def inject(path, h):
    """Блок перед подвалом. Повторный запуск заменяет старый блок."""
    h = re.sub(r'<style>\.kshop\{.*?</style><aside class="kshop".*?</aside>\n?', '', h, flags=re.S)
    m = re.search(r'<(footer|div|section)\b[^>]*data-elementor-type="footer"', h) or re.search(r'<footer\b', h)
    return h[:m.start()] + block(path) + '\n' + h[m.start():] if m else h


if __name__ == '__main__':
    l = sorted(f[:-5] for f in os.listdir(os.path.join(sys.argv[1], 'modeli')) if f.endswith('.html') and not re.search(r'-(displey|akkumulyator)\.html$', f))
    json.dump(l, open(MODELS, 'w', encoding='utf-8'), indent=0)
    print('моделей:', len(l), 'нет разделов:', [x for _, r in RULES + [('', HOME)] for _, x in r if not x.startswith('/') and not os.path.isdir(os.path.join(sys.argv[1], 'c', x))])
