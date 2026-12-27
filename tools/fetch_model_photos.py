"""Скачивает фото моделей для карточек на страницах марок на свой сайт: assets/dev/mp/<aa>/<hash>.webp.
Имя файла = первые 16 символов SHA-1 полного адреса (так же считает kepler-models.js).
Запускается в GitHub Actions (.github/workflows/fetch-model-photos.yml): из песочницы Onliner недоступен."""
import hashlib, io, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brand_hubs, extra_pages
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'dev', 'mp')


def local_name(url):
    h = hashlib.sha1(url.encode()).hexdigest()[:16]
    return os.path.join(h[:2], h + '.webp')


def urls():
    s = set()
    for sec, brands in brand_hubs.catalog(extra_pages.MODEL_INDEX).items():
        for b in brands:
            for r in b['rows'][:12]:
                u = brand_hubs.photo_url(b['fn'], r, remote=True)
                if u: s.add(u)
    return sorted(s)


def get(u):
    dst = os.path.join(OUT, local_name(u))
    if os.path.exists(dst): return 'skip'
    for i in range(3):
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36', 'Referer': 'https://catalog.onliner.by/'})
            data = urllib.request.urlopen(req, timeout=30).read()
            im = Image.open(io.BytesIO(data)).convert('RGB')
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            im.save(dst, 'WEBP', quality=72, method=6)
            return 'ok'
        except Exception as e:
            err = str(e)
            time.sleep(1 + i)
    return 'fail ' + err


if __name__ == '__main__':
    L = urls()
    print('фото:', len(L), flush=True)
    res = {}
    with ThreadPoolExecutor(12) as ex:
        for i, r in enumerate(ex.map(get, L)):
            k = r.split(' ')[0]; res[k] = res.get(k, 0) + 1
            if i % 1000 == 0: print(i, res, flush=True)
    print('итого', res)
    if res.get('fail', 0) > len(L) * 0.2:
        sys.exit('слишком много ошибок: Onliner, вероятно, блокирует GitHub')
