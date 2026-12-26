"""Supplementary Kepler catalogue. Existing URLs and prices take priority."""
import html, json, os, re
from collections import defaultdict

def esc(s):
    return html.escape(s, quote=True)

def norm(n):
    n = re.sub(r'^ремонт (?:ноутбука |планшета |телефона )?| в (минске|гомеле).*', '', n.lower()).strip()
    n = re.sub(r'^(apple |samsung |xiaomi (?=redmi|poco)|huawei (?=honor))', '', n)
    return re.sub('[^a-zа-я0-9]', '', n.replace('+', 'plus'))

with open(os.path.join(os.path.dirname(__file__), 'device_index.json'), encoding='utf8') as f:
    db = json.load(f)
devices = db['devices']
brands = {v[0]: v[1:] for v in db['brands']}
services = db['services']
by_parent = defaultdict(list)
by_name = {}
replaced = {}
for path, (parent, name, photo, exists, key) in devices.items():
    by_parent[parent].append(path)
    by_name[parent.split('/')[1], key] = path

import more_devices
ADDED = more_devices.extend(devices, brands, by_parent, by_name, norm)
ADDED_SET = set(ADDED)

jobs = {
    'zamena-ekrana': ('Замена экрана', 'Появились полосы, пропало изображение или экран не реагирует на касания? Сообщите, работает ли сенсор по всей площади.'),
    'zamena-akkumulyatora': ('Замена аккумулятора', 'Укажите, как быстро разряжается телефон и при каком заряде он выключается. Это поможет отличить износ батареи от неполадок питания.'),
    'zamena-stekla': ('Замена стекла', 'Если изображение без пятен и сенсор работает, уточните у мастера возможность отдельной замены стекла.'),
    'zamena-zadnego-stekla': ('Замена заднего стекла', 'Уточните цвет задней панели и есть ли трещины вокруг камер.'),
    'zamena-zadney-kryshki': ('Замена задней крышки', 'Для подбора крышки укажите цвет корпуса и состояние рамки.'),
    'remont-kamery': ('Ремонт камеры', 'Уточните, какая камера не работает и проявляется ли проблема в режиме видео.'),
    'zamena-kamery': ('Замена камеры', 'Укажите, с каким объективом возникает проблема и фокусируется ли камера.'),
    'zamena-knopok': ('Замена кнопок', 'Расскажите, какая кнопка перестала реагировать и сохранился ли ход при нажатии.'),
    'zamena-korpusa': ('Замена корпуса', 'Укажите цвет и характер повреждения рамки, крышки и креплений.'),
    'zamena-dinamika': ('Замена динамика', 'Уточните, пропадает ли звук во время звонка или при воспроизведении музыки.'),
    'zamena-knopki-home': ('Замена кнопки Home', 'Расскажите, работает ли нажатие и сохранилось ли распознавание отпечатка.'),
    'remont-razema-zaryadki': ('Ремонт разъёма зарядки', 'Сообщите, видит ли телефон подключение кабеля и передаются ли данные.')
}
groups = {'remont-telefonov':'Телефоны','remont-noutbukov':'Ноутбуки','remont-planshetov':'Планшеты','remont-kompyuterov':'Компьютеры','remont-igrovyh-pristavok':'Игровые приставки','remont-gejmpadov':'Геймпады','remont-yandeks-stancij':'Яндекс Станции'}
tips = {
    'remont-telefonov':'Укажите код модели, состояние экрана и то, включается ли телефон. Если важны данные, сообщите об этом перед диагностикой.',
    'remont-planshetov':'Укажите код модели с корпуса и версию планшета — Wi-Fi или с SIM-картой. Расскажите, работает ли сенсор и заряжается ли устройство.',
    'remont-noutbukov':'Для подбора деталей укажите полный индекс с нижней крышки, диагональ и симптомы при включении. Серийный номер не нужен.',
    'remont-kompyuterov':'Опишите конфигурацию компьютера, что отображается на мониторе и когда возникла проблема.',
    'remont-igrovyh-pristavok':'Уточните ревизию консоли и на каком этапе возникает сбой — при запуске, подключении или в игре.',
    'remont-gejmpadov':'Опишите, какие кнопки или стики работают неправильно и как подключается геймпад.',
    'remont-yandeks-stancij':'Уточните поколение станции и что происходит при подключении питания.'
}

def image(photo, name, size=160):
    if not photo:
        return ''
    return f'<img src="/assets/dev/{esc(photo)}?v=eg3" alt="{esc(name)}" width="{size}" height="{size}"' + (' loading="lazy"' if size==160 else '') + '>'

def tile(path):
    _,name,photo,_,_ = devices[path]
    return f'<a class="kpm kpm-m" href="{path}">{image(photo,name)}<span><b>{esc(name)}</b></span></a>'

def grid(parent, hide=()):
    rows = [tile(x) for x in sorted(by_parent.get(parent,()),key=lambda x:devices[x][1].casefold()) if x not in hide]
    return '<div class="kpm-g">' + ''.join(rows) + '</div>' if rows else ''

def worklinks(path):
    links = ''.join(f'<a href="{path}{j}/">{jobs[j][0]}</a>' for j in services.get(path,()))
    return '<div class="kp-work"><h2>Виды ремонта</h2>' + links + '</div>' if links else ''

style = """<style>.kp-work a{display:inline-block;margin:4px 12px 4px 0;padding:10px 14px;border:1px solid #088023;border-radius:12px;color:#07651d}.kpc .kp-crumb{display:flex;flex-wrap:wrap;gap:8px;font-size:14px;margin-bottom:16px}.kpc .kp-crumb a{color:#07651d}.kpc .kp-noimage{grid-template-columns:1fr}</style>"""

def upgrade(path, h, css):
    group = path.split('/')[1]
    if group not in groups:
        return h
    used = set()
    def change(m):
        card = m[0]
        title = re.search(r'<b>([^<>]+)</b>', card)
        if not title:
            return card
        dest = by_name.get((group,norm(html.unescape(title[1]))))
        if not dest:
            return card
        used.add(dest)
        photo = devices[dest][2]
        if photo:
            card = re.sub(r'<img [^>]+>', lambda _:image(photo,devices[dest][1]),card,count=1)
        if 'href="#' in card:
            card = re.sub(r' href="[^"]+"',f' href="{dest}"',card,count=1)
            card = re.sub(r' (?:onclick|data-elementor-open-lightbox)="[^"]*"','',card)
        return card
    h = re.sub(r'<a class="kpm kpm-m"[^>]*>.*?</a>',change,h,flags=re.S)
    parent = path if path in devices else path.rstrip('/').rsplit('/',1)[0]+'/'
    if parent in devices and devices[parent][2]:
        h = re.sub(r'(<div class="kpm-h">)<img [^>]+>',lambda m:m[1]+image(devices[parent][2],devices[parent][1],320),h,count=1)
    extra = grid(path,used)
    if extra:
        extra = '<h2>Ещё модели</h2>' + extra if used else '<h2>Выберите модель</h2>' + extra
    if path in devices:
        extra += worklinks(path)
    if extra:
        pos = h.find('<footer')
        if pos>0:
            h = h[:pos]+css+style+'<div class="kpc">'+extra+'</div>'+h[pos:]
    return h
 
def generate(old, render, popup, tel, phone):
    taken = {p for p,h in old}
    def build(path, parent, name, photo, job=None, brand=False):
        group = path.split('/')[1]
        root = '/'+group+'/'
        label = jobs[job][0] if job else 'Ремонт'
        h1 = f'{label} {name} в Гомеле'
        tip = jobs[job][1] if job else tips[group]
        chain = [('Главная','/'),(groups[group],root)]
        if parent in brands:
            chain.append((brands[parent][0],parent))
        if job:
            chain.append((name,path.rstrip('/').rsplit('/',1)[0]+'/'))
        chain.append((label if job else name,path))
        crumbs = ' / '.join(f'<a href="{u}">{esc(n)}</a>' for n,u in chain[:-1])
        hero = 'kpc-h' if photo else 'kpc-h kp-noimage'
        img = '<div class="kpm-h">'+image(photo,name,320)+'</div>' if photo else ''
        body = style + f'''<div class="kpc"><nav class="kp-crumb" aria-label="Навигация">{crumbs}</nav>
<div class="{hero}"><div><h1>{esc(h1)}</h1><p>{esc(tip)}</p>
<div class="kpc-b"><a class="kpc-a" href="{popup}">Уточнить стоимость</a><a class="kpc-a o" href="tel:{tel}">{phone}</a></div></div>{img}</div>'''
        if brand and by_parent.get(path):
            body += '<h2>Выберите модель</h2>'+grid(path)
        elif not job:
            body += worklinks(path)
        if path in ADDED_SET and not job and path.startswith('/remont-noutbukov/'):
            body += more_devices.seo_block(name, brands[parent][0] if parent in brands else name.split()[0], path)
        body += '<h2>Стоимость и сроки</h2><p>Для '+esc(name)+' стоимость зависит от неисправности и доступности деталей. Уточните возможность ремонта и срок по телефону или через форму выше.</p>'
        body += '<p>Гомель, ул. Рогачёвская, 13</p></div>'
        return path,render(path,h1,h1+' | Kepler',h1+'. '+tip,body,chain,name)
    for path,(name,photo,exists) in brands.items():
        if not exists and path not in taken:
            yield build(path,None,name,photo,brand=True)
    for path,(parent,name,photo,exists,key) in devices.items():
        if not exists and path not in taken:
            yield build(path,parent,name,photo)
        for job in services.get(path,()):
            dest=path+job+'/'
            if dest not in taken:
                yield build(dest,parent,name,photo,job)
