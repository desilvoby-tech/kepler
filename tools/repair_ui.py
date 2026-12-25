"""Build-time repair estimates, navigation and per-page metadata for Kepler."""
import html, json, os, re
from collections import defaultdict
import device_catalog as dc

E = html.escape
BASE = 'https://kepler.by'
def load(name):
    with open(os.path.join(os.path.dirname(__file__), name+'.json'), encoding='utf8') as f:
        return json.load(f)
rates = load('repair_rates')
pages = load('repair_map')
import more_devices
more_devices.prices(pages, dc.devices, dc.ADDED)
families = {'remont-telefonov':'телефонов', 'remont-noutbukov':'ноутбуков', 'remont-planshetov':'планшетов'}
css = """<style id="kr-rates">
.kr-scope .kpc-h:has(.kpm-h img){grid-template-columns:32% minmax(0,1fr);background:#f4f6ff!important;border-radius:26px;padding:32px;gap:32px}
.kr-scope .kpc-h .kpm-h:has(img){order:-1}
.kr-scope .kpc-h h1{font-size:clamp(26px,3vw,38px);line-height:1.13;color:#111536!important}
.kr-scope .kpc-h:has(.kpm-h img) p{color:#4b5270!important}
.kr-scope .kpc-h:not(:has(.kpm-h img)) h1{color:white!important}
.kr-scope .kpc-h .kpc-a:not(.o),.kr-rates .kr-book{background:#088023;color:white;border:0}
.kr-rates{box-sizing:border-box;max-width:1168px;margin:32px auto;padding:0 12px;color:#121740;font:16px/1.45 Arial,sans-serif;scroll-margin-top:96px}
.kr-rates *{box-sizing:border-box}
.kr-rates h2{color:#101337;font-size:clamp(24px,3vw,34px);line-height:1.15;letter-spacing:-.02em;margin:0 0 12px}
.kr-rates p{color:#545974;margin:8px 0 20px;font-size:16px;max-width:850px}
.kr-rates .kr-tabs{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 22px}
.kr-rates button{font:600 14px/1.25 Arial,sans-serif;color:#07651d;background:#f1faf3;border:1px solid #cce5d1;border-radius:24px;padding:11px 16px;cursor:pointer;min-height:42px}
.kr-rates button:hover,.kr-rates button[aria-pressed=true],.kr-rates .kr-book:hover{background:#088023;color:#fff}
.kr-rates :focus-visible{outline:3px solid #00776a;outline-offset:3px}
.kr-list{border:1px solid #dfe3ef;border-radius:22px;overflow:hidden;background:white}
.kr-rates h3{background:#f3f5ff;color:#181d4a;font-size:19px;line-height:1.25;margin:0;padding:16px 22px}
.kr-rates h4{font-size:16px;font-weight:bold;margin:0;padding:16px 22px 4px;color:#171c3a}
.kr-row{display:grid;grid-template-columns:minmax(0,1fr) 126px 170px 123px;align-items:center;gap:12px;padding:15px 22px;border-bottom:1px solid #edf0f7}
.kr-row:last-child{border:0}.kr-row small{color:#585f7c;font-size:14px}.kr-row strong{text-align:right;font-size:17px}
.kr-rates .kr-book{font-size:14px;line-height:1.25;text-align:center;padding:11px 10px;border-radius:12px;text-decoration:none;font-weight:bold}
.kr-rates .kr-label{display:flex;align-items:center;gap:12px;min-width:0;line-height:1.45;overflow-wrap:anywhere;white-space:normal}
.kr-rates .kr-icon{flex:0 0 34px;width:34px;height:34px;padding:6px;border-radius:10px;background:#e9f6ec;color:#003d24;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.kr-rates .kr-level{display:block;color:#003d24;font-size:17px;font-weight:700}
.kr-rates .kr-note{display:block;margin-top:3px;color:#51655c;font-size:14px}
#repair-prices h3,#repair-prices h4,#repair-prices .kr-row{height:auto;max-height:none;white-space:normal;overflow:visible;overflow-wrap:anywhere;line-height:1.5}
#repair-prices h4{display:flex;align-items:center;min-height:64px;padding:18px 22px 14px;font-size:18px;color:#003d24}
#repair-prices .kr-row{min-height:76px}
@media(max-width:760px){#repair-prices h4{min-height:62px;padding:16px 14px;font-size:17px}}
.kr-rates [hidden]{display:none!important}.kr-rates .kr-book:hover,.kr-scope .kpc-h .kpc-a:not(.o):hover{background:#06651c}
@media(max-width:760px){.kr-scope .kpc-h:has(.kpm-h img){grid-template-columns:1fr;padding:20px;gap:12px}.kr-scope .kpc-h .kpm-h img{height:170px}.kr-rates{padding:0 4px}.kr-row{grid-template-columns:minmax(0,1fr) auto;gap:8px;padding:14px}.kr-row>span{grid-column:1/-1}.kr-row strong{grid-row:2;grid-column:1;text-align:left}.kr-row small{grid-row:3;grid-column:1}.kr-row .kr-book{grid-row:2/4;grid-column:2;align-self:center}.kr-rates h3,.kr-rates h4{padding-left:14px}.kr-rates button{padding:9px 12px}}
</style>"""
script = """<script>(function(){const box=document.getElementById('repair-prices');if(!box)return;const nav=box.querySelector('.kr-tabs');if(!nav)return;nav.hidden=false;nav.addEventListener('click',function(e){const btn=e.target.closest('button[data-tab]');if(!btn)return;nav.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(btn===b)));box.querySelectorAll('[data-group]').forEach(s=>s.hidden=btn.dataset.tab!=='all'&&s.dataset.group!==btn.dataset.tab)})})();</script>"""

def clean(s):
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', s)).split())

LEVELS={
    'Эконом':('M5 18V12M12 18V8M19 18V4','Бюджетный вариант'),
    'Стандарт':('M4 4H20V20H4ZM8 12L11 15L16 9','Баланс цены и качества'),
    'Улучшенный':('M5 12L12 5L19 12M5 19L12 12L19 19','Уровень выше стандартного'),
    'Премиум':('M3 9L7 4H17L21 9L12 20ZM3 9H21M9 9L12 20L15 9M9 9L12 4L15 9','Высшая категория в линейке'),
    'Аналог':('M4 4H15V15H4ZM9 15V20H20V9H15','Совместимая запчасть'),
    'Оригинал':('M12 2L21 6V12Q20 19 12 22Q4 19 3 12V6ZM8 12L11 15L16 9','Деталь производителя')
}

def rate_label(name,level):
    if level:
        path,note=LEVELS[level]
        text=f'<span><span class="kr-level">{E(level)}</span><span class="kr-note">{E(note)}</span></span>'
    else:
        text='<span>'+E(name)+'</span>'
        path=next((p for pattern,p in (
            ('стекл|экран|диспле|матриц','M5 2H19V22H5ZM9 18H15M9 2L12 8L10 11L14 14'),
            ('заряд|аккум|питани','M3 6H19V18H3ZM22 10V14M12 8L9 12H13L10 16'),
            ('камер','M2 7H7L9 4H15L17 7H22V20H2ZM16 13A4 4 0 1 1 8 13A4 4 0 1 1 16 13'),
            ('микрофон|динамик|звук','M3 9H7L12 5V19L7 15H3ZM16 9Q19 12 16 15M19 6Q25 12 19 18'),
            ('диагност','M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10M15 15L21 21'),
            ('кнопк|корпус|крышк','M6 2H18V22H6ZM9 5H11V7H9ZM20 8V12'),
            ('данных|настроек|программ','M8 6L2 12L8 18M16 6L22 12L16 18M14 4L10 20')
        ) if re.search(pattern,name,re.I)), 'M14 6A5 5 0 0 0 7 12L2 17L6 21L11 16A5 5 0 0 0 18 9L15 12L11 8Z')
    return f'<span class="kr-label"><svg class="kr-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="{path}"/></svg>{text}</span>'

def panel(rows,popup,local=False):
    groups=defaultdict(list)
    for g,name,term,val in rows:
        groups[g].append((name,term,val))
    out=['<section class="kr-rates" id="repair-prices" aria-label="Стоимость ремонта"><h2>Варианты ремонта и цены</h2>']
    note='Цены и сроки ориентировочные. Стоимость с учётом работы и детали зависит от версии устройства и наличия запчастей. Уточните итоговую сумму до записи.'
    if local:
        note='Для работ с расчётом Kepler используйте цены в разделе выше. Ниже — дополнительные варианты с ориентировочной стоимостью работы и детали. Складывать суммы из двух разделов не нужно.'
    out.append('<p>'+note+'</p>')
    if len(groups)>1:
        out.append('<b>Что сломалось?</b><div class="kr-tabs" role="group" aria-label="Выберите неисправность" hidden><button type="button" aria-pressed="true" data-tab="all">Все</button>')
        out.extend(f'<button type="button" aria-pressed="false" data-tab="{i}">{E(g)}</button>' for i,g in enumerate(groups))
        out.append('</div>')
    out.append('<div class="kr-list">')
    for i,(g,items) in enumerate(groups.items()):
        out.append(f'<section data-group="{i}"><h3>{E(g)}</h3>')
        previous=''
        for name,term,value in items:
            base,sep,level=name.rpartition(', ')
            tier=sep and level in ('Эконом','Стандарт','Улучшенный','Премиум','Аналог','Оригинал')
            if tier and base!=previous:
                out.append('<h4>'+E(base)+'</h4>')
            previous=base if tier else ''
            label=rate_label(name,level if tier else None)
            out.append(f'<div class="kr-row">{label}<small>{E(term)}</small><strong>{E(value)}</strong><a class="kr-book" aria-label="Уточнить: {E(name)}" href="{E(popup)}">Уточнить</a></div>')
        out.append('</section>')
    return ''.join(out)+ '</div></section>'+script

def meta(h,key,value):
    attr='property' if key.startswith('og:') else 'name'
    tag=f'<meta {attr}="{key}" content="{E(value)}" />'
    rx=rf"""<meta\s+{attr}=['"]{re.escape(key)}['"][^>]*>"""
    h,count=re.subn(rx,lambda m:tag,h,count=1,flags=re.I)
    return h if count else h.replace('</head>',tag+'\n</head>',1)

def enhance(path,h,popup):
    if path in ('/ceny-na-remont/','/garantiya/','/kontakty/','/o-nas/','/otzyvy/','/rekvizity/') and not re.search(r'<h1\b',h):
        h=re.sub(r'<h2\b([^>]*)>(.*?)</h2>',r'<h1\1>\2</h1>',h,count=1,flags=re.S)
    if path=='/remont-monitorov/':
        h=re.sub(r'<h1\b([^>]*)>(.*?)</h1>',lambda m:'<h2'+m[1]+'>'+m[2]+'</h2>' if 'решение всех проблем' in m[2] else m[0],h,flags=re.S)
    if path=='/kompyuternaya-pomoshh/ustanovka-programm/':
        h=re.sub(r'(<h1\b[^>]*>).*?</h1>',r'\1Установка и настройка программ для ПК и ноутбуков в Гомеле</h1>',h,count=1,flags=re.S)
    if path not in pages:
        return h
    rows=[rates[i] for i in pages[path]]
    parent=path.rstrip('/').rsplit('/',1)[0]+'/'
    device=dc.devices.get(path) or dc.devices.get(parent)
    brand=dc.brands.get(path)
    group=path.split('/')[1]
    if brand and not brand[2] and group in families:
        heading=f'Ремонт {families[group]} {brand[0]} в Гомеле'
        h=re.sub(r'<h1>.*?</h1>',lambda m:'<h1>'+E(heading)+'</h1>',h,count=1)
    match=re.search(r'<h1\b[^>]*>(.*?)</h1>',h,re.S)
    if not match:
        return h
    h1=clean(match[1]).rstrip('!.')
    local='class="kpm-w"' in h or 'class="kpm-qa"' in h or '<table' in h
    data=panel(rows,popup,local)
    if path in dc.devices:
        data=data.replace('Варианты ремонта и цены</h2>','Цены на ремонт '+E(device[1])+'</h2>',1)
    h=h.replace('<div class="kpc">','<div class="kpc kr-scope">',1)
    pos=-1
    if device:
        hero=re.search(r'<div class="kpc-h[^"]*">.*?</div></div><div class="kpm-h">.*?</div></div>',h,re.S)
        if hero:
            pos=hero.end()
        if local:
            marker=re.search(r'<h2>(?:Как узнать свою модель|Когда это нужно|Что проверяем перед выдачей)',h)
            if marker:pos=marker.start()
        if pos<0:
            pos=h.find('<h2>Стоимость и сроки')
    if pos<0:
        pos=h.find('<footer')
        if pos<0 and '<div class="kpc' in h:
            pos=h.rfind('</div>')
    if pos<0:return h
    h=h[:pos]+data+h[pos:]
    h=h.replace('</head>',css+'\n</head>',1)
    if not (brand or device):
        return h
    title=h1+(' — цены | Kepler' if len(h1)<51 else ' | Kepler')
    if path in dc.devices or brand:
        topics=list(dict.fromkeys(r[0].lower() for r in rows if r[0] not in ('Работы','Другие работы','Диагностика и чистка')))
        summary=', '.join(topics[:3])
        if len(summary)>78:summary=topics[0]
        desc=h1+'. '+('Цены и сроки по категориям: '+summary+'. ' if summary else 'Варианты работ, ориентировочная стоимость и сроки. ' )+'Запись в Kepler, ул. Рогачёвская, 13.'
    else:
        desc=h1+'. Сравните варианты ремонта, стоимость и сроки. Уточните наличие деталей в Kepler по телефону +375 29 321-33-33.'
    h=re.sub('<title>.*?</title>',lambda m:'<title>'+E(title)+'</title>',h,count=1,flags=re.S)
    pic=brand[1] if brand else device[2]
    attrs={'description':desc,'og:title':title,'og:description':desc,'og:url':BASE+path,'twitter:title':title,'twitter:description':desc,'og:type':'website'}
    if pic:
        url=BASE+'/assets/dev/'+pic+'?v=eg3'
        h=re.sub(r'<meta property="og:image:(?:width|height|type|secure_url)"[^>]*>','',h)
        attrs.update({'og:image':url,'twitter:image':url,'og:image:alt':h1,'twitter:image:alt':h1})
    for key,val in attrs.items():
        h=meta(h,key,val)
    def schema(m):
        obj=json.loads(m[2])
        for item in obj.get('@graph',[]):
            if item.get('@type')=='WebPage':
                item.update(name=title,description=desc)
                if pic:item['image']=url
            if item.get('@type')=='Service':
                item.update(name=h1,description=desc)
                if pic:item['image']=url
        return m[1]+json.dumps(obj,ensure_ascii=False).replace('</','<\\/')+'</script>'
    return re.sub(r'(<script type="application/ld\+json">)(\{.*?\})</script>',schema,h,count=1,flags=re.S)
