# -*- coding: utf-8 -*-
"""Страницы моделей телефонов: /remont-telefonov/<бренд>/<модель>/ (22.12.2026).
Данные и фото — content/models.json, assets/models/ (tools/models_from_shop.py). Цены работ — из таблицы /remont-telefonov/.
Вызывает tools/extra_pages.py."""
import html as H, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = json.load(open(ROOT + '/content/models.json', encoding='utf-8'))
E = H.escape
T = '/remont-telefonov/'
BR = {'remont-aifonov-v-gomele': 'iPhone', 'samsung': 'Samsung', 'xiaomi': 'Xiaomi и Redmi', 'roso': 'Poco', 'huawei': 'Huawei', 'honor': 'Honor', 'realme': 'Realme', 'tecno': 'Tecno', 'infinix': 'Infinix', 'oppo': 'Oppo'}
p2 = lambda x: f'{x:.2f}'.replace('.', ',').replace(',00', '')
rng = lambda a, b: f'{p2(a)} BYN' if a == b else f'от {p2(a)} BYN'   # только «от», без верхней цены (владелец, 28.12.2026)
nat = lambda s: [int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)', s)]
# Realme, Tecno, Infinix и Oppo — отдельные страницы (владелец, 22.12.2026); в данных магазина они лежат вместе под 'realme'.
MOVED = []                                              # (старый адрес модели, новый) — для перенаправлений
for r in DB['items'] + DB.get('more', []):
    if r['b'] != 'realme': continue
    k = r['n'].split()[0].lower()
    k = {'tecno': 'tecno', 'infinix': 'infinix', 'oppo': 'oppo', 'vivo': 'oppo'}.get(k, 'realme')
    if k != 'realme':
        if 's' in r and r in DB['items']: MOVED.append((r, f"{T}realme/{r['s']}/"))
        r['b'] = k
by = {}
for r in DB['items']: by.setdefault(r['b'], []).append(r)
# Фото моделей и категорий ремонта — без фото запчастей (владелец, 22.12.2026): настоящее фото устройства из медиатеки
# сайта (assets/dev/*.webp), только если модель совпадает; иначе свой нейтральный рисунок телефона (assets/dev/d-*.svg).
REAL = {'iphone 12 pro': 'iphone-12-pro', 'galaxy s25': 'galaxy-s25', 'galaxy s25 ultra': 'galaxy-s25-ultra', 'honor 90 lite': 'honor-90-lite', 'honor 10': 'honor-10', 'honor 10 lite': 'honor-10-lite', 'honor 10x lite': 'honor-10x-lite', 'honor 10i': 'honor-10i', 'honor 20': 'honor-20', 'honor 20 pro': 'honor-20-pro', 'honor 200': 'honor-200', 'honor 200 lite': 'honor-200-lite', 'honor 200 pro': 'honor-200-pro', 'honor 20s': 'honor-20s', 'honor 20e': 'honor-20e', 'honor 30': 'honor-30', 'honor 30i': 'honor-30i', 'honor 400': 'honor-400', 'honor 400 lite': 'honor-400-lite', 'honor 4c pro': 'honor-4c-pro', 'honor 4x': 'honor-4x', 'honor 5': 'honor-5', 'honor 50': 'honor-50', 'honor 50 lite': 'honor-50-lite', 'honor 50 se': 'honor-50-se', 'honor 5a': 'honor-5a', 'honor 5x': 'honor-5x', 'honor 6': 'honor-6', 'honor 60': 'honor-60', 'honor 6a': 'honor-6a', 'honor 6c': 'honor-6c', 'honor 70': 'honor-70', 'honor 7a': 'honor-7a', 'honor 7a pro': 'honor-7a-pro', 'honor 7c': 'honor-7c', 'honor 7s': 'honor-7s', 'honor 7x': 'honor-7x', 'honor 8': 'honor-8', 'honor 8 lite': 'honor-8-lite', 'honor 8a': 'honor-8a', 'honor 8a pro': 'honor-8a-pro', 'honor 8c': 'honor-8c', 'honor 8s': 'honor-8s', 'honor 8s prime': 'honor-8s-prime', 'honor 8x': 'honor-8x', 'honor 9': 'honor-9', 'honor 9 lite': 'honor-9-lite', 'honor 9 premium': 'honor-9-premium', 'honor 90': 'honor-90', 'honor 90 smart': 'honor-90-smart', 'honor 9a': 'honor-9a', 'honor 9c': 'honor-9c', 'honor 9s': 'honor-9s', 'honor 9x': 'honor-9x', 'honor 9x lite': 'honor-9x-lite', 'honor 9x premium': 'honor-9x-premium', 'honor x5': 'honor-x5', 'honor x5 plus': 'honor-x5-plus', 'honor x5b': 'honor-x5b', 'honor x5b plus': 'honor-x5b-plus', 'honor x5c': 'honor-x5c', 'honor x5c plus': 'honor-x5c-plus', 'honor x5d plus': 'honor-x5d-plus', 'honor x6': 'honor-x6', 'honor x6a': 'honor-x6a', 'honor x6b': 'honor-x6b', 'honor x6c': 'honor-x6c', 'honor x7': 'honor-x7', 'honor x7a': 'honor-x7a', 'honor x7a plus': 'honor-x7a-plus', 'honor x7b': 'honor-x7b', 'honor x7c': 'honor-x7c', 'honor x7d 4g': 'honor-x7d-4g', 'honor x7e': 'honor-x7e', 'honor x8 5g': 'honor-x8-5g', 'honor x8a': 'honor-x8a', 'honor x8b': 'honor-x8b', 'honor x8c': 'honor-x8c', 'honor x8d': 'honor-x8d', 'honor x9': 'honor-x9', 'honor x9a 5g': 'honor-x9a-5g', 'huawei g350, y300, y511, y520': 'huawei-g350-y300-y511-y520', 'huawei g521, g615, g620, y550': 'huawei-g521-g615-g620-y550', 'huawei g7plus, g8, g8x': 'huawei-g7plus-g8-g8x', 'huawei gr3': 'huawei-gr3', 'huawei magic 4 lite 4g': 'huawei-magic-4-lite-4g', 'huawei magic 4 lite 5g': 'huawei-magic-4-lite-5g', 'huawei magic 5 lite': 'huawei-magic-5-lite', 'huawei mate 10': 'huawei-mate-10', 'huawei mate 10 lite': 'huawei-mate-10-lite', 'huawei mate 20': 'huawei-mate-20', 'huawei mate 20 lite': 'huawei-mate-20-lite', 'huawei mate 20 pro': 'huawei-mate-20-pro', 'huawei mate 30': 'huawei-mate-30', 'huawei mate 50 pro': 'huawei-mate-50-pro', 'huawei mate 8': 'huawei-mate-8', 'huawei mate 9 lite': 'huawei-mate-9-lite', 'huawei nova': 'huawei-nova', 'huawei nova 10': 'huawei-nova-10', 'huawei nova 10 pro': 'huawei-nova-10-pro', 'huawei nova 10 se': 'huawei-nova-10-se', 'huawei nova 11': 'huawei-nova-11', 'huawei nova 11 pro': 'huawei-nova-11-pro', 'huawei nova 11i': 'huawei-nova-11i', 'huawei nova 12 se': 'huawei-nova-12-se', 'huawei nova 12i': 'huawei-nova-12i', 'huawei nova 12s': 'huawei-nova-12s', 'huawei nova 13': 'huawei-nova-13', 'huawei nova 13i': 'huawei-nova-13i', 'huawei nova 2': 'huawei-nova-2', 'huawei nova 2i': 'huawei-nova-2i', 'huawei nova 3': 'huawei-nova-3', 'huawei nova 3e': 'huawei-nova-3e', 'huawei nova 3i': 'huawei-nova-3i', 'huawei nova 4': 'huawei-nova-4', 'huawei nova 5t': 'huawei-nova-5t', 'huawei nova 6 5g': 'huawei-nova-6-5g', 'huawei nova 7i': 'huawei-nova-7i', 'huawei nova 8': 'huawei-nova-8', 'huawei nova 8i': 'huawei-nova-8i', 'huawei nova 9': 'huawei-nova-9', 'huawei nova 9 se': 'huawei-nova-9-se', 'huawei nova y61': 'huawei-nova-y61', 'huawei nova y63': 'huawei-nova-y63', 'huawei nova y70': 'huawei-nova-y70', 'huawei nova y71': 'huawei-nova-y71', 'huawei nova y72': 'huawei-nova-y72', 'huawei nova y72s': 'huawei-nova-y72s', 'huawei nova y73': 'huawei-nova-y73', 'huawei nova y90': 'huawei-nova-y90', 'huawei nova y91': 'huawei-nova-y91', 'huawei p smart': 'huawei-p-smart', 'huawei p smart 2019': 'huawei-p-smart-2019', 'huawei p smart 2021': 'huawei-p-smart-2021', 'huawei p smart s': 'huawei-p-smart-s', 'huawei p20': 'huawei-p20', 'huawei p20 lite': 'huawei-p20-lite', 'huawei p20 pro': 'huawei-p20-pro', 'huawei p30': 'huawei-p30', 'huawei p30 lite': 'huawei-p30-lite', 'huawei p30 pro': 'huawei-p30-pro', 'huawei p40': 'huawei-p40', 'huawei p40 lite': 'huawei-p40-lite', 'huawei p40 lite e': 'huawei-p40-lite-e', 'huawei p50': 'huawei-p50', 'huawei p60': 'huawei-p60', 'huawei p60 pro': 'huawei-p60-pro', 'huawei p8 lite': 'huawei-p8-lite', 'huawei y3 2017': 'huawei-y3-2017', 'huawei y5 (2017)': 'huawei-y5-2017', 'huawei y5 (2018)': 'huawei-y5-2018', 'huawei y5 (2019)': 'huawei-y5-2019', 'huawei y5 ii': 'huawei-y5-ii', 'huawei y5 lite': 'huawei-y5-lite', 'huawei y5 prime (2018)': 'huawei-y5-prime-2018', 'huawei y5p': 'huawei-y5p', 'huawei y6': 'huawei-y6', 'huawei y6 (2018)': 'huawei-y6-2018', 'huawei y6 (2019)': 'huawei-y6-2019', 'huawei y6 ii': 'huawei-y6-ii', 'huawei y6 pro': 'huawei-y6-pro', 'huawei y6p': 'huawei-y6p', 'huawei y6s': 'huawei-y6s', 'huawei y7 (2017)': 'huawei-y7-2017', 'huawei y7 (2019)': 'huawei-y7-2019', 'huawei y7a': 'huawei-y7a', 'huawei y8p': 'huawei-y8p', 'huawei y9 (2018)': 'huawei-y9-2018', 'huawei y9 prime (2019)': 'huawei-y9-prime-2019', 'huawei y9s': 'huawei-y9s', 'huawei nova 14': 'huawei-nova-14', 'huawei nova 14i': 'huawei-nova-14i', 'infinix hot 10 lite': 'infinix-hot-10-lite', 'infinix hot 10s': 'infinix-hot-10s', 'infinix hot 11': 'infinix-hot-11', 'infinix hot 11s': 'infinix-hot-11s', 'infinix hot 12': 'infinix-hot-12', 'infinix hot 12 play': 'infinix-hot-12-play', 'infinix hot 12 pro': 'infinix-hot-12-pro', 'infinix hot 12i': 'infinix-hot-12i', 'infinix hot 20 4g': 'infinix-hot-20-4g', 'infinix hot 20s': 'infinix-hot-20s', 'infinix hot 20i': 'infinix-hot-20i', 'infinix hot 30': 'infinix-hot-30', 'infinix hot 30 play': 'infinix-hot-30-play', 'infinix hot 30i': 'infinix-hot-30i', 'infinix hot 40': 'infinix-hot-40', 'infinix hot 40 pro': 'infinix-hot-40-pro', 'infinix hot 40i': 'infinix-hot-40i', 'infinix hot 50 4g': 'infinix-hot-50-4g', 'infinix hot 50 pro': 'infinix-hot-50-pro', 'infinix hot 50i': 'infinix-hot-50i', 'infinix hot 60i': 'infinix-hot-60i', 'infinix note 10 pro': 'infinix-note-10-pro', 'infinix note 11': 'infinix-note-11', 'infinix note 11 pro': 'infinix-note-11-pro', 'infinix note 12': 'infinix-note-12', 'infinix note 12 2023': 'infinix-note-12-2023', 'infinix note 12 pro': 'infinix-note-12-pro', 'infinix note 30 4g': 'infinix-note-30-4g', 'infinix note 30 pro': 'infinix-note-30-pro', 'infinix note 30 vip': 'infinix-note-30-vip', 'infinix note 30i': 'infinix-note-30i', 'infinix note 40 pro+ 5g': 'infinix-note-40-proplus-5g', 'infinix smart 6': 'infinix-smart-6', 'infinix smart 6 hd': 'infinix-smart-6-hd', 'infinix smart 6 plus': 'infinix-smart-6-plus', 'infinix smart 7': 'infinix-smart-7', 'infinix smart 7 hd': 'infinix-smart-7-hd', 'infinix smart 7 plus': 'infinix-smart-7-plus', 'infinix smart 8': 'infinix-smart-8', 'infinix smart 8 plus': 'infinix-smart-8-plus', 'infinix smart 8 pro': 'infinix-smart-8-pro', 'infinix smart 9': 'infinix-smart-9', 'infinix zero 20': 'infinix-zero-20', 'infinix zero 30 4g': 'infinix-zero-30-4g', 'infinix zero 30 5g': 'infinix-zero-30-5g', 'infinix zero x pro': 'infinix-zero-x-pro', 'oppo a15': 'oppo-a15', 'oppo a15s': 'oppo-a15s', 'oppo a1k': 'oppo-a1k', 'oppo a31': 'oppo-a31', 'oppo a5 (2020)': 'oppo-a5-2020', 'oppo a53': 'oppo-a53', 'oppo a57': 'oppo-a57', 'oppo a57s': 'oppo-a57s', 'oppo a58 4g': 'oppo-a58-4g', 'oppo a9 (2020)': 'oppo-a9-2020', 'oppo reno 12 f 4g': 'oppo-reno-12-f-4g', 'oneplus 3': 'oneplus-3', 'oneplus nord 2 5g': 'oneplus-nord-2-5g', 'oneplus nord n20 se': 'oneplus-nord-n20-se', 'realme 10': 'realme-10', 'realme 10 pro 5g': 'realme-10-pro-5g', 'realme 11 pro 5g': 'realme-11-pro-5g', 'realme 11 pro+ 5g': 'realme-11-proplus-5g', 'realme 12 4g': 'realme-12-4g', 'realme 12 5g': 'realme-12-5g', 'realme 12 pro 5g': 'realme-12-pro-5g', 'realme 13 5g': 'realme-13-5g', 'realme 14 pro 5g': 'realme-14-pro-5g', 'realme 6 pro': 'realme-6-pro', 'realme 6s': 'realme-6s', 'realme 6i': 'realme-6i', 'realme 8': 'realme-8', 'realme 8 pro': 'realme-8-pro', 'realme 8i': 'realme-8i', 'realme 9': 'realme-9', 'realme 9 5g': 'realme-9-5g', 'realme 9 pro': 'realme-9-pro', 'realme 9 pro+': 'realme-9-proplus', 'realme 9i': 'realme-9i', 'realme c11': 'realme-c11', 'realme c20': 'realme-c20', 'realme c21': 'realme-c21', 'realme c21y': 'realme-c21y', 'realme c25': 'realme-c25', 'realme c25s': 'realme-c25s', 'realme c25y': 'realme-c25y', 'realme c3': 'realme-c3', 'realme c30': 'realme-c30', 'realme c30s': 'realme-c30s', 'realme c31': 'realme-c31', 'realme c33': 'realme-c33', 'realme c35': 'realme-c35', 'realme c51': 'realme-c51', 'realme c53': 'realme-c53', 'realme c55': 'realme-c55', 'realme c61': 'realme-c61', 'realme c63': 'realme-c63', 'realme c65 4g': 'realme-c65-4g', 'realme c67 4g': 'realme-c67-4g', 'realme c71': 'realme-c71', 'realme c75 4g': 'realme-c75-4g', 'realme gt 5g': 'realme-gt-5g', 'realme gt master edition': 'realme-gt-master-edition', 'realme gt neo': 'realme-gt-neo', 'realme narzo 30 5g': 'realme-narzo-30-5g', 'realme narzo 30a': 'realme-narzo-30a', 'realme narzo 50 4g': 'realme-narzo-50-4g', 'realme narzo 50a': 'realme-narzo-50a', 'realme narzo 50i': 'realme-narzo-50i', 'realme narzo 50i prime': 'realme-narzo-50i-prime', 'realme note 50': 'realme-note-50', 'realme note 60': 'realme-note-60', 'realme note 60x': 'realme-note-60x', 'realme p3 lite 4g': 'realme-p3-lite-4g', 'realme q5': 'realme-q5', 'tcl 20 se': 'tcl-20-se', 'tcl 20b': 'tcl-20b', 'tcl 30 se': 'tcl-30-se', 'tcl 30e': 'tcl-30e', 'tcl 40 se': 'tcl-40-se', 'tcl 408': 'tcl-408', 'tcl 50 pro nxtpaper 5g': 'tcl-50-pro-nxtpaper-5g', 'tecno camon 12': 'tecno-camon-12', 'tecno camon 15 air': 'tecno-camon-15-air', 'tecno camon 17p': 'tecno-camon-17p', 'tecno camon 18': 'tecno-camon-18', 'tecno camon 18p': 'tecno-camon-18p', 'tecno camon 19': 'tecno-camon-19', 'tecno camon 19 neo': 'tecno-camon-19-neo', 'tecno camon 19 pro': 'tecno-camon-19-pro', 'tecno camon 20': 'tecno-camon-20', 'tecno camon 20 premier 5g': 'tecno-camon-20-premier-5g', 'tecno camon 20 pro 5g': 'tecno-camon-20-pro-5g', 'tecno camon 20 pro+': 'tecno-camon-20-proplus', 'tecno camon 30 4g': 'tecno-camon-30-4g', 'tecno camon 30 5g': 'tecno-camon-30-5g', 'tecno camon 30s': 'tecno-camon-30s', 'tecno pop 5 lte': 'tecno-pop-5-lte', 'tecno pop 6 pro': 'tecno-pop-6-pro', 'tecno pop 7': 'tecno-pop-7', 'tecno phantom x2 pro': 'tecno-phantom-x2-pro', 'tecno pouvoir 4': 'tecno-pouvoir-4', 'tecno pova 2': 'tecno-pova-2', 'tecno pova 3': 'tecno-pova-3', 'tecno pova 4': 'tecno-pova-4', 'tecno pova 4 pro': 'tecno-pova-4-pro', 'tecno pova 5': 'tecno-pova-5', 'tecno pova 5 pro 5g': 'tecno-pova-5-pro-5g', 'tecno pova 6 pro 5g': 'tecno-pova-6-pro-5g', 'tecno pova 7': 'tecno-pova-7', 'tecno pova 7 neo': 'tecno-pova-7-neo', 'tecno pova neo 2': 'tecno-pova-neo-2', 'tecno pova neo 3': 'tecno-pova-neo-3', 'tecno spark 10 4g': 'tecno-spark-10-4g', 'tecno spark 10 pro': 'tecno-spark-10-pro', 'tecno spark 10c': 'tecno-spark-10c', 'tecno spark 20 pro': 'tecno-spark-20-pro', 'tecno spark 20 pro+': 'tecno-spark-20-proplus', 'tecno spark 20c': 'tecno-spark-20c', 'tecno spark 4': 'tecno-spark-4', 'tecno spark 40': 'tecno-spark-40', 'tecno spark 40c': 'tecno-spark-40c', 'tecno spark 5 air': 'tecno-spark-5-air', 'tecno spark 6 go': 'tecno-spark-6-go', 'tecno spark 7': 'tecno-spark-7', 'tecno spark 8c': 'tecno-spark-8c', 'tecno spark 8p': 'tecno-spark-8p', 'tecno spark 8t': 'tecno-spark-8t', 'tecno spark 9 pro': 'tecno-spark-9-pro', 'tecno spark go 1': 'tecno-spark-go-1', 'tecno spark go 2': 'tecno-spark-go-2', 'tecno spark go 2020': 'tecno-spark-go-2020', 'tecno spark go 2022': 'tecno-spark-go-2022', 'tecno spark go 2023': 'tecno-spark-go-2023', 'tecno spark go 2024': 'tecno-spark-go-2024', 'vivo t2 4g': 'vivo-t2-4g', 'vivo v17': 'vivo-v17', 'vivo v20': 'vivo-v20', 'vivo v20 se': 'vivo-v20-se', 'vivo v21': 'vivo-v21', 'vivo v21e': 'vivo-v21e', 'vivo v23e': 'vivo-v23e', 'vivo v25': 'vivo-v25', 'vivo v25e': 'vivo-v25e', 'vivo v27 5g': 'vivo-v27-5g', 'vivo v27e': 'vivo-v27e', 'vivo v29': 'vivo-v29', 'vivo v29e': 'vivo-v29e', 'vivo v30 lite 4g': 'vivo-v30-lite-4g', 'vivo v40 lite 4g': 'vivo-v40-lite-4g', 'vivo v40 lite 5g': 'vivo-v40-lite-5g', 'vivo v9': 'vivo-v9', 'vivo y02': 'vivo-y02', 'vivo y03': 'vivo-y03', 'vivo y04': 'vivo-y04', 'vivo y04s': 'vivo-y04s', 'vivo y11 (1906)': 'vivo-y11-1906', 'vivo y12 (1904)': 'vivo-y12-1904', 'vivo y16': 'vivo-y16', 'vivo y17 (1902)': 'vivo-y17-1902', 'vivo y17s': 'vivo-y17s', 'vivo y18': 'vivo-y18', 'vivo y19 (1915)': 'vivo-y19-1915', 'vivo y1s': 'vivo-y1s', 'vivo y20': 'vivo-y20', 'vivo y21 2021': 'vivo-y21-2021', 'vivo y22': 'vivo-y22', 'vivo y27 4g': 'vivo-y27-4g', 'vivo y27s': 'vivo-y27s', 'vivo y29 4g': 'vivo-y29-4g', 'vivo y30': 'vivo-y30', 'vivo y31 2021': 'vivo-y31-2021', 'vivo y33s': 'vivo-y33s', 'vivo y35': 'vivo-y35', 'vivo y36 4g': 'vivo-y36-4g', 'vivo y36 5g': 'vivo-y36-5g', 'vivo y53s': 'vivo-y53s', 'vivo y81 (1803)': 'vivo-y81-1803', 'vivo y91': 'vivo-y91', 'vivo y91c': 'vivo-y91c', 'vivo y93': 'vivo-y93', 'vivo y93 lite': 'vivo-y93-lite', 'zte blade a3 2019': 'zte-blade-a3-2019', 'zte blade a3 2020': 'zte-blade-a3-2020', 'zte blade a5 2020': 'zte-blade-a5-2020', 'zte blade a510': 'zte-blade-a510', 'zte blade a520': 'zte-blade-a520', 'zte blade a7 2020': 'zte-blade-a7-2020', 'zte blade a71': 'zte-blade-a71', 'zte blade a910': 'zte-blade-a910', 'zte blade l5': 'zte-blade-l5', 'zte blade l5 plus': 'zte-blade-l5-plus', 'zte blade l7': 'zte-blade-l7', 'zte blade l8': 'zte-blade-l8', 'zte blade v10 vita': 'zte-blade-v10-vita', 'zte blade v2020 smart': 'zte-blade-v2020-smart', 'zte blade v30 vita': 'zte-blade-v30-vita', 'zte blade v7': 'zte-blade-v7', 'zte blade v7 lite': 'zte-blade-v7-lite', 'zte blade v8': 'zte-blade-v8', 'itel a60s': 'itel-a60s', 'iphone 11 pro max': 'iphone-11-pro-max', 'iphone 12': 'iphone-12', 'iphone 12 pro max': 'iphone-12-pro-max', 'iphone 12 mini': 'iphone-12-mini', 'iphone 13': 'iphone-13', 'iphone 13 pro': 'iphone-13-pro', 'iphone 13 pro max': 'iphone-13-pro-max', 'iphone 13 mini': 'iphone-13-mini', 'iphone 14': 'iphone-14', 'iphone 14 plus': 'iphone-14-plus', 'iphone 14 pro': 'iphone-14-pro', 'iphone 14 pro max': 'iphone-14-pro-max', 'iphone 15': 'iphone-15', 'iphone 15 plus': 'iphone-15-plus', 'iphone 15 pro': 'iphone-15-pro', 'iphone 15 pro max': 'iphone-15-pro-max', 'iphone 16': 'iphone-16', 'iphone 16 pro': 'iphone-16-pro', 'iphone 16 pro max': 'iphone-16-pro-max', 'iphone 16e': 'iphone-16e', 'iphone 17': 'iphone-17', 'iphone 17 pro': 'iphone-17-pro', 'iphone 17 pro max': 'iphone-17-pro-max', 'iphone 5': 'iphone-5', 'iphone 5s': 'iphone-5s', 'iphone 6': 'iphone-6', 'iphone 6 plus': 'iphone-6-plus', 'iphone 6s': 'iphone-6s', 'iphone 6s plus': 'iphone-6s-plus', 'iphone 7 plus': 'iphone-7-plus', 'iphone 8': 'iphone-8', 'iphone 8 plus': 'iphone-8-plus', 'iphone se': 'iphone-se', 'iphone se 2020': 'iphone-se-2020', 'iphone se 2022': 'iphone-se-2022', 'iphone se 2023': 'iphone-se-2023', 'iphone x': 'iphone-x', 'iphone xr': 'iphone-xr', 'iphone xs': 'iphone-xs', 'iphone xs max': 'iphone-xs-max', 'poco c40': 'poco-c40', 'poco c51': 'poco-c51', 'poco c61': 'poco-c61', 'poco c65': 'poco-c65', 'poco c71': 'poco-c71', 'poco c75': 'poco-c75', 'poco c85': 'poco-c85', 'poco f2 pro': 'poco-f2-pro', 'poco f3': 'poco-f3', 'poco f4': 'poco-f4', 'poco f4 gt': 'poco-f4-gt', 'poco f5': 'poco-f5', 'poco f5 pro': 'poco-f5-pro', 'poco f6': 'poco-f6', 'poco f6 pro': 'poco-f6-pro', 'poco f7': 'poco-f7', 'poco m2 pro': 'poco-m2-pro', 'poco m3': 'poco-m3', 'poco m3 pro': 'poco-m3-pro', 'poco m3 pro 5g': 'poco-m3-pro-5g', 'poco m4 5g': 'poco-m4-5g', 'poco m4 pro 4g': 'poco-m4-pro-4g', 'poco m4 pro 5g': 'poco-m4-pro-5g', 'poco m5': 'poco-m5', 'poco m5s': 'poco-m5s', 'poco m6 pro 4g': 'poco-m6-pro-4g', 'poco m7': 'poco-m7', 'poco m7 pro 5g': 'poco-m7-pro-5g', 'poco m8 5g': 'poco-m8-5g', 'poco x3': 'poco-x3', 'poco x3 gt': 'poco-x3-gt', 'poco x3 nfc': 'poco-x3-nfc', 'poco x3 pro': 'poco-x3-pro', 'poco x4 gt': 'poco-x4-gt', 'poco x4 pro 5g': 'poco-x4-pro-5g', 'poco x5 5g': 'poco-x5-5g', 'poco x5 pro 5g': 'poco-x5-pro-5g', 'poco x6 pro 5g': 'poco-x6-pro-5g', 'poco x7': 'poco-x7', 'poco x7 pro': 'poco-x7-pro', 'pocophone f1': 'pocophone-f1', 'galaxy a01': 'galaxy-a01', 'galaxy a01 core': 'galaxy-a01-core', 'galaxy a02': 'galaxy-a02', 'galaxy a02s': 'galaxy-a02s', 'galaxy a03': 'galaxy-a03', 'galaxy a03 core': 'galaxy-a03-core', 'galaxy a03s': 'galaxy-a03s', 'galaxy a04': 'galaxy-a04', 'galaxy a04e': 'galaxy-a04e', 'galaxy a04s': 'galaxy-a04s', 'galaxy a05': 'galaxy-a05', 'galaxy a05s': 'galaxy-a05s', 'galaxy a06': 'galaxy-a06', 'galaxy a07': 'galaxy-a07', 'galaxy a10': 'galaxy-a10', 'galaxy a10s': 'galaxy-a10s', 'galaxy a11': 'galaxy-a11', 'galaxy a12': 'galaxy-a12', 'galaxy a12 nacho': 'galaxy-a12-nacho', 'galaxy a13': 'galaxy-a13', 'galaxy a14 4g': 'galaxy-a14-4g', 'galaxy a14 5g': 'galaxy-a14-5g', 'galaxy a15 4g': 'galaxy-a15-4g', 'galaxy a15 5g': 'galaxy-a15-5g', 'galaxy a16 4g': 'galaxy-a16-4g', 'galaxy a16 5g': 'galaxy-a16-5g', 'galaxy a17 4g': 'galaxy-a17-4g', 'galaxy a20': 'galaxy-a20', 'galaxy a20s': 'galaxy-a20s', 'galaxy a21s': 'galaxy-a21s', 'galaxy a22': 'galaxy-a22', 'galaxy a22 5g': 'galaxy-a22-5g', 'galaxy a22s 5g': 'galaxy-a22s-5g', 'galaxy a23': 'galaxy-a23', 'galaxy a24 4g': 'galaxy-a24-4g', 'galaxy a26 5g': 'galaxy-a26-5g', 'galaxy a3 2016': 'galaxy-a3-2016', 'galaxy a3 2017': 'galaxy-a3-2017', 'galaxy a30': 'galaxy-a30', 'galaxy a30s': 'galaxy-a30s', 'galaxy a31': 'galaxy-a31', 'galaxy a32 4g': 'galaxy-a32-4g', 'galaxy a33': 'galaxy-a33', 'galaxy a33 5g': 'galaxy-a33-5g', 'galaxy a34 5g': 'galaxy-a34-5g', 'galaxy a37 5g': 'galaxy-a37-5g', 'galaxy a40': 'galaxy-a40', 'galaxy a41': 'galaxy-a41', 'galaxy a5': 'galaxy-a5', 'galaxy a5 2016': 'galaxy-a5-2016', 'galaxy a5 2017': 'galaxy-a5-2017', 'galaxy a50': 'galaxy-a50', 'galaxy a50s': 'galaxy-a50s', 'galaxy a51': 'galaxy-a51', 'galaxy a52': 'galaxy-a52', 'galaxy a52 5g': 'galaxy-a52-5g', 'galaxy a52s': 'galaxy-a52s', 'galaxy a53 5g': 'galaxy-a53-5g', 'galaxy a54 5g': 'galaxy-a54-5g', 'galaxy a57 5g': 'galaxy-a57-5g', 'galaxy a6 2018': 'galaxy-a6-2018', 'galaxy a6+ 2018': 'galaxy-a6plus-2018', 'galaxy a60': 'galaxy-a60', 'galaxy a7 2016': 'galaxy-a7-2016', 'galaxy a7 2017': 'galaxy-a7-2017', 'galaxy a7 2018': 'galaxy-a7-2018', 'galaxy a70': 'galaxy-a70', 'galaxy a71': 'galaxy-a71', 'galaxy a72': 'galaxy-a72', 'galaxy a73 5g': 'galaxy-a73-5g', 'galaxy a8 2018': 'galaxy-a8-2018', 'galaxy a8+': 'galaxy-a8plus', 'galaxy a80': 'galaxy-a80', 'galaxy g310': 'galaxy-g310', 'galaxy g318h': 'galaxy-g318h', 'galaxy g350e': 'galaxy-g350e', 'galaxy g355h': 'galaxy-g355h', 'galaxy g360h': 'galaxy-g360h', 'galaxy g530h': 'galaxy-g530h', 'galaxy g531h': 'galaxy-g531h', 'galaxy g850': 'galaxy-g850', 'galaxy g981f': 'galaxy-g981f', 'galaxy j1 2016': 'galaxy-j1-2016', 'galaxy j1 mini': 'galaxy-j1-mini', 'galaxy j2 2015': 'galaxy-j2-2015', 'galaxy j2 2018': 'galaxy-j2-2018', 'galaxy j2 core': 'galaxy-j2-core', 'galaxy j2 prime': 'galaxy-j2-prime', 'galaxy j3 2016': 'galaxy-j3-2016', 'galaxy j3 2017': 'galaxy-j3-2017', 'galaxy j5 2015': 'galaxy-j5-2015', 'galaxy j5 2016': 'galaxy-j5-2016', 'galaxy j5 2017': 'galaxy-j5-2017', 'galaxy j5 prime': 'galaxy-j5-prime', 'galaxy j7 2016': 'galaxy-j7-2016', 'galaxy j7 2017': 'galaxy-j7-2017', 'galaxy j7 neo': 'galaxy-j7-neo', 'galaxy m01': 'galaxy-m01', 'galaxy m02': 'galaxy-m02', 'galaxy m10': 'galaxy-m10', 'galaxy m11': 'galaxy-m11', 'galaxy m12': 'galaxy-m12', 'galaxy m13': 'galaxy-m13', 'galaxy m14 5g': 'galaxy-m14-5g', 'galaxy m21': 'galaxy-m21', 'galaxy m22': 'galaxy-m22', 'galaxy m23 5g': 'galaxy-m23-5g', 'galaxy m30': 'galaxy-m30', 'galaxy m30s': 'galaxy-m30s', 'galaxy m31': 'galaxy-m31', 'galaxy m31s': 'galaxy-m31s', 'galaxy m32': 'galaxy-m32', 'galaxy m33 5g': 'galaxy-m33-5g', 'galaxy m51': 'galaxy-m51', 'galaxy m52': 'galaxy-m52', 'galaxy m53 5g': 'galaxy-m53-5g', 'galaxy m54': 'galaxy-m54', 'galaxy note 10+': 'galaxy-note-10plus', 'galaxy note 3': 'galaxy-note-3', 'galaxy note 4': 'galaxy-note-4', 'galaxy note 5': 'galaxy-note-5', 'galaxy s10+': 'galaxy-s10plus', 'galaxy s10e': 'galaxy-s10e', 'galaxy s20': 'galaxy-s20', 'galaxy s20 fe': 'galaxy-s20-fe', 'galaxy s20 fe 5g': 'galaxy-s20-fe-5g', 'galaxy s20 ultra': 'galaxy-s20-ultra', 'galaxy s20+': 'galaxy-s20plus', 'galaxy s21': 'galaxy-s21', 'galaxy s21 ultra': 'galaxy-s21-ultra', 'galaxy s21+': 'galaxy-s21plus', 'galaxy s21fe': 'galaxy-s21fe', 'galaxy s22': 'galaxy-s22', 'galaxy s22 ultra': 'galaxy-s22-ultra', 'galaxy s22+': 'galaxy-s22plus', 'galaxy s23': 'galaxy-s23', 'galaxy s23 fe': 'galaxy-s23-fe', 'galaxy s23 ultra': 'galaxy-s23-ultra', 'galaxy s23+': 'galaxy-s23plus', 'galaxy s24': 'galaxy-s24', 'galaxy s24 fe': 'galaxy-s24-fe', 'galaxy s24 ultra': 'galaxy-s24-ultra', 'galaxy s24+': 'galaxy-s24plus', 'galaxy s25 fe': 'galaxy-s25-fe', 'galaxy s25+': 'galaxy-s25plus', 'galaxy s4': 'galaxy-s4', 'galaxy s4 mini': 'galaxy-s4-mini', 'galaxy s5': 'galaxy-s5', 'galaxy s5 mini': 'galaxy-s5-mini', 'galaxy s6': 'galaxy-s6', 'galaxy s6 edge+': 'galaxy-s6-edgeplus', 'galaxy s7': 'galaxy-s7', 'galaxy s7 edge': 'galaxy-s7-edge', 'galaxy s8': 'galaxy-s8', 'galaxy s8+': 'galaxy-s8plus', 'galaxy s9': 'galaxy-s9', 'galaxy s9+': 'galaxy-s9plus', 'galaxy i8160': 'galaxy-i8160', 'galaxy i8260': 'galaxy-i8260', 'galaxy i8552': 'galaxy-i8552', 'galaxy i9060': 'galaxy-i9060', 'xiaomi 11 lite 5g ne': 'xiaomi-11-lite-5g-ne', 'xiaomi 11t': 'xiaomi-11t', 'xiaomi 11t pro': 'xiaomi-11t-pro', 'xiaomi 12': 'xiaomi-12', 'xiaomi 12 lite': 'xiaomi-12-lite', 'xiaomi 12 pro': 'xiaomi-12-pro', 'xiaomi 12s ultra': 'xiaomi-12s-ultra', 'xiaomi 12t': 'xiaomi-12t', 'xiaomi 12t pro': 'xiaomi-12t-pro', 'xiaomi 12x': 'xiaomi-12x', 'xiaomi 13 4g': 'xiaomi-13-4g', 'xiaomi 13 lite': 'xiaomi-13-lite', 'xiaomi 13 pro': 'xiaomi-13-pro', 'xiaomi 13t': 'xiaomi-13t', 'xiaomi 13t pro': 'xiaomi-13t-pro', 'xiaomi 14': 'xiaomi-14', 'xiaomi 14t': 'xiaomi-14t', 'xiaomi 14t pro': 'xiaomi-14t-pro', 'xiaomi 15': 'xiaomi-15', 'xiaomi 15t': 'xiaomi-15t', 'xiaomi mi 10t': 'xiaomi-mi-10t', 'xiaomi mi 10t lite': 'xiaomi-mi-10t-lite', 'xiaomi mi 10t pro': 'xiaomi-mi-10t-pro', 'xiaomi mi 11': 'xiaomi-mi-11', 'xiaomi mi 11 lite': 'xiaomi-mi-11-lite', 'xiaomi mi 11 lite 5g': 'xiaomi-mi-11-lite-5g', 'xiaomi mi 11 pro': 'xiaomi-mi-11-pro', 'xiaomi mi 11 ultra': 'xiaomi-mi-11-ultra', 'xiaomi mi 11t': 'xiaomi-mi-11t', 'xiaomi mi 11x pro': 'xiaomi-mi-11x-pro', 'xiaomi mi 11i': 'xiaomi-mi-11i', 'xiaomi mi 12s ultra 5g': 'xiaomi-mi-12s-ultra-5g', 'xiaomi mi 12t pro': 'xiaomi-mi-12t-pro', 'xiaomi mi 4c': 'xiaomi-mi-4c', 'xiaomi mi 8': 'xiaomi-mi-8', 'xiaomi mi 8 lite': 'xiaomi-mi-8-lite', 'xiaomi mi 8 se': 'xiaomi-mi-8-se', 'xiaomi mi 9 lite': 'xiaomi-mi-9-lite', 'xiaomi mi 9 se': 'xiaomi-mi-9-se', 'xiaomi mi 9t': 'xiaomi-mi-9t', 'xiaomi mi 9t pro': 'xiaomi-mi-9t-pro', 'xiaomi mi a2': 'xiaomi-mi-a2', 'xiaomi mi a2 lite': 'xiaomi-mi-a2-lite', 'xiaomi mi a3': 'xiaomi-mi-a3', 'xiaomi mi max': 'xiaomi-mi-max', 'xiaomi mi max 2': 'xiaomi-mi-max-2', 'xiaomi mi max 3': 'xiaomi-mi-max-3', 'xiaomi mi mix 2': 'xiaomi-mi-mix-2', 'xiaomi mi mix 2s': 'xiaomi-mi-mix-2s', 'xiaomi mi note 10': 'xiaomi-mi-note-10', 'xiaomi mi note 10 lite': 'xiaomi-mi-note-10-lite', 'xiaomi mi note 10 pro': 'xiaomi-mi-note-10-pro', 'xiaomi mi note 2': 'xiaomi-mi-note-2', 'xiaomi mi note 3': 'xiaomi-mi-note-3', 'xiaomi mi play': 'xiaomi-mi-play', 'xiaomi redmi 10': 'xiaomi-redmi-10', 'xiaomi redmi 10 2022': 'xiaomi-redmi-10-2022', 'xiaomi redmi 10 prime': 'xiaomi-redmi-10-prime', 'xiaomi redmi 10a': 'xiaomi-redmi-10a', 'xiaomi redmi 10c': 'xiaomi-redmi-10c', 'xiaomi redmi 12': 'xiaomi-redmi-12', 'xiaomi redmi 12c': 'xiaomi-redmi-12c', 'xiaomi redmi 13 4g': 'xiaomi-redmi-13-4g', 'xiaomi redmi 13c 4g': 'xiaomi-redmi-13c-4g', 'xiaomi redmi 14c': 'xiaomi-redmi-14c', 'xiaomi redmi 15 4g': 'xiaomi-redmi-15-4g', 'xiaomi redmi 15c 4g': 'xiaomi-redmi-15c-4g', 'xiaomi redmi 3x': 'xiaomi-redmi-3x', 'xiaomi redmi 4a': 'xiaomi-redmi-4a', 'xiaomi redmi 4x': 'xiaomi-redmi-4x', 'xiaomi redmi 5 plus': 'xiaomi-redmi-5-plus', 'xiaomi redmi 5.': 'xiaomi-redmi-5', 'xiaomi redmi 6': 'xiaomi-redmi-6', 'xiaomi redmi 6a': 'xiaomi-redmi-6a', 'xiaomi redmi 7a': 'xiaomi-redmi-7a', 'xiaomi redmi 8': 'xiaomi-redmi-8', 'xiaomi redmi 8a': 'xiaomi-redmi-8a', 'xiaomi redmi 9': 'xiaomi-redmi-9', 'xiaomi redmi 9 prime': 'xiaomi-redmi-9-prime', 'xiaomi redmi 9a': 'xiaomi-redmi-9a', 'xiaomi redmi 9c': 'xiaomi-redmi-9c', 'xiaomi redmi 9t': 'xiaomi-redmi-9t', 'xiaomi redmi a1': 'xiaomi-redmi-a1', 'xiaomi redmi a1+': 'xiaomi-redmi-a1plus', 'xiaomi redmi a2+': 'xiaomi-redmi-a2plus', 'xiaomi redmi a3': 'xiaomi-redmi-a3', 'xiaomi redmi a3x': 'xiaomi-redmi-a3x', 'xiaomi redmi a5 4g': 'xiaomi-redmi-a5-4g', 'xiaomi redmi k20': 'xiaomi-redmi-k20', 'xiaomi redmi k20 pro': 'xiaomi-redmi-k20-pro', 'xiaomi redmi k60': 'xiaomi-redmi-k60', 'xiaomi redmi note 10 5g': 'xiaomi-redmi-note-10-5g', 'xiaomi redmi note 10 pro': 'xiaomi-redmi-note-10-pro', 'xiaomi redmi note 10s': 'xiaomi-redmi-note-10s', 'xiaomi redmi note 10t 4g': 'xiaomi-redmi-note-10t-4g', 'xiaomi redmi note 11': 'xiaomi-redmi-note-11', 'xiaomi redmi note 11 pro 5g': 'xiaomi-redmi-note-11-pro-5g', 'xiaomi redmi note 11 pro+ 5g': 'xiaomi-redmi-note-11-proplus-5g', 'xiaomi redmi note 11s 4g': 'xiaomi-redmi-note-11s-4g', 'xiaomi redmi note 11s 5g': 'xiaomi-redmi-note-11s-5g', 'xiaomi redmi note 12 4g': 'xiaomi-redmi-note-12-4g', 'xiaomi redmi note 12 5g': 'xiaomi-redmi-note-12-5g', 'xiaomi redmi note 12 pro 4g': 'xiaomi-redmi-note-12-pro-4g', 'xiaomi redmi note 12 pro 5g': 'xiaomi-redmi-note-12-pro-5g', 'xiaomi redmi note 12 pro speed': 'xiaomi-redmi-note-12-pro-speed', 'xiaomi redmi note 12 pro+': 'xiaomi-redmi-note-12-proplus', 'xiaomi redmi note 12s': 'xiaomi-redmi-note-12s', 'xiaomi redmi note 13 4g': 'xiaomi-redmi-note-13-4g', 'xiaomi redmi note 13 5g': 'xiaomi-redmi-note-13-5g', 'xiaomi redmi note 13 pro 4g': 'xiaomi-redmi-note-13-pro-4g', 'xiaomi redmi note 13 pro 5g': 'xiaomi-redmi-note-13-pro-5g', 'xiaomi redmi note 13 pro+ 5g': 'xiaomi-redmi-note-13-proplus-5g', 'xiaomi redmi note 14': 'xiaomi-redmi-note-14', 'xiaomi redmi note 14 pro 4g': 'xiaomi-redmi-note-14-pro-4g', 'xiaomi redmi note 14 pro 5g': 'xiaomi-redmi-note-14-pro-5g', 'xiaomi redmi note 14 pro+ 5g': 'xiaomi-redmi-note-14-proplus-5g', 'xiaomi redmi note 14s': 'xiaomi-redmi-note-14s', 'xiaomi redmi note 15 4g': 'xiaomi-redmi-note-15-4g', 'xiaomi redmi note 15 5g': 'xiaomi-redmi-note-15-5g', 'xiaomi redmi note 15 pro 4g': 'xiaomi-redmi-note-15-pro-4g', 'xiaomi redmi note 15 pro 5g': 'xiaomi-redmi-note-15-pro-5g', 'xiaomi redmi note 15 pro+ 5g': 'xiaomi-redmi-note-15-proplus-5g', 'xiaomi redmi note 3/note 3 pro': 'xiaomi-redmi-note-3-note-3-pro', 'xiaomi redmi note 4': 'xiaomi-redmi-note-4', 'xiaomi redmi note 4x': 'xiaomi-redmi-note-4x', 'xiaomi redmi note 5': 'xiaomi-redmi-note-5', 'xiaomi redmi note 5a': 'xiaomi-redmi-note-5a', 'xiaomi redmi note 5a prime': 'xiaomi-redmi-note-5a-prime', 'xiaomi redmi note 6 pro': 'xiaomi-redmi-note-6-pro', 'xiaomi redmi note 7': 'xiaomi-redmi-note-7', 'xiaomi redmi note 8': 'xiaomi-redmi-note-8', 'xiaomi redmi note 8 (2021)': 'xiaomi-redmi-note-8-2021', 'xiaomi redmi note 8 pro': 'xiaomi-redmi-note-8-pro', 'xiaomi redmi note 8t': 'xiaomi-redmi-note-8t', 'xiaomi redmi note 9': 'xiaomi-redmi-note-9', 'xiaomi redmi note 9 pro': 'xiaomi-redmi-note-9-pro', 'xiaomi redmi note 9s': 'xiaomi-redmi-note-9s', 'xiaomi redmi note 9t': 'xiaomi-redmi-note-9t', 'xiaomi redmi pro': 'xiaomi-redmi-pro', 'xiaomi redmi s2': 'xiaomi-redmi-s2'}
# E-Group model photographs, keyed by exact Kepler names.
REAL.update({
    "honor 20 lite": "eg-honor20lite",
    "honor x9b": "eg-honorx9b",
    "huawei p smart z": "eg-huaweipsmartz",
    "tecno spark 20": "eg-tecnospark20",
    "iphone 11": "eg-iphone11",
    "iphone 11 pro": "eg-iphone11pro",
    "iphone 7": "eg-iphone7",
    "xiaomi redmi note 10 4g": "eg-redminote104g",
    "xiaomi redmi 7": "eg-redmi7",
    "honor pad 8": "eg-honorpad8",
    "honor pad 9": "eg-honorpad9",
    "honor x9c": "eg-honorx9c",
    "huawei mediapad t3": "eg-huaweimediapadt3",
    "huawei mediapad t5": "eg-huaweimediapadt5",
    "huawei y6 prime (2018)": "eg-huaweiy6prime2018",
    "realme 6": "eg-realme6",
    "poco c55": "eg-pococ55",
    "galaxy a21": "eg-galaxya21",
    "galaxy note 10": "eg-galaxynote10",
    "galaxy note 10 lite": "eg-galaxynote10lite",
    "galaxy note 20": "eg-galaxynote20",
    "galaxy note 20 ultra": "eg-galaxynote20ultra",
    "galaxy note 8": "eg-galaxynote8",
    "galaxy note 9": "eg-galaxynote9",
    "galaxy s10": "eg-galaxys10",
    "galaxy s6 edge": "eg-galaxys6edge",
    "xiaomi mi 10": "eg-xiaomimi10",
    "xiaomi mi 6": "eg-xiaomimi6",
    "xiaomi mi 6x": "eg-xiaomimi6x",
    "xiaomi mi 9": "eg-xiaomimi9",
    "xiaomi pad 5": "eg-xiaomipad5",
    "xiaomi pad 6": "eg-xiaomipad6",
    "xiaomi pad 7": "eg-xiaomipad7",
    "xiaomi redmi 4.": "eg-redmi4",
    "xiaomi redmi k40": "eg-redmik40",
    "xiaomi redmi k40 pro": "eg-redmik40pro",
    "xiaomi redmi note 5 pro": "eg-redminote5pro",
    "xiaomi redmi pad se": "eg-redmipadse",
    "galaxy a55 5g": "eg-galaxya555g",
    "poco x6 5g": "eg-pocox65g",
    "galaxy a25 5g": "eg-galaxya255g",
    "galaxy a35 5g": "eg-galaxya355g",
    "galaxy a36 5g": "eg-galaxya365g",
    "galaxy a56 5g": "eg-galaxya565g",
    "galaxy j4 2018": "eg-galaxyj42018",
    "galaxy j4+ 2018": "eg-galaxyj4plus2018",
    "galaxy j6 2018": "eg-galaxyj62018",
    "galaxy j6+ 2018": "eg-galaxyj62018",
    "galaxy j8 2018": "eg-galaxyj82018",
    "lenovo tab m8": "eg-lenovotabm8",
    "lenovo tab m10": "eg-lenovotabm10",
    "ipad air": "eg-ipadair",
    "ipad air 2": "eg-ipadair2",
    "ipad mini 2": "eg-ipadmini2",
    "ipad mini 3": "eg-ipadmini3",
    "ipad mini 4": "eg-ipadmini4",
    "ipad pro 10,5": "eg-ipadpro105",
    "ipad pro 9,7": "eg-ipadpro97",
    "ipad mini 7": "eg-ipadmini7",
    "honor x8 4g": "eg-honorx84g",
    "xiaomi redmi pad se wi-fi": "eg-redmipadse",
    "galaxy tab s6 lite 2022 lte/wi-fi": "eg-galaxytabs6lite2022ltewifi",
    "ipad 10 (2022)": "eg-ipad102022",
    "ipad air 5": "eg-ipadair5",
    "ipad 9 (2021)": "eg-ipad92021",
    "ipad mini 6": "eg-ipadmini6",
    "ipad 8 (2020)": "eg-ipad82020",
    "ipad air 4": "eg-ipadair4",
    "ipad 7 (2019)": "eg-ipad72019",
    "ipad mini 5": "eg-ipadmini5",
    "ipad air 3": "eg-ipadair3",
    "ipad 6 (2018)": "eg-ipad62018",
    "ipad 5 (2017)": "eg-ipad52017",
    "galaxy t220": "eg-galaxyt220",
    "galaxy t225": "eg-galaxyt220",
    "galaxy t500": "eg-galaxyt500",
    "galaxy t505": "eg-galaxyt500",
    "galaxy x205": "eg-galaxyx205",
    "galaxy x210": "eg-galaxyx210",
    "galaxy x510n": "eg-galaxyx510n",
    "galaxy x516b": "eg-galaxyx510n",
    "galaxy x610n": "eg-galaxyx610n",
    "galaxy x616b": "eg-galaxyx610n",
    "galaxy x700": "eg-galaxyx700",
    "galaxy x706": "eg-galaxyx700",
    "zte blade z10": "eg-ztebladez10",
    "asus vivobook": "eg-asusvivobook",
    "asus zenbook": "eg-asuszenbook",
    "asus tuf gaming": "eg-asustufgaming",
    "asus rog strix": "eg-asusrogstrix",
    "hp 250 и 255": "eg-hp250255",
    "hp pavilion": "eg-hppavilion",
    "hp victus": "eg-hpvictus",
    "lenovo ideapad 5": "eg-lenovoideapad5",
    "lenovo thinkpad e": "eg-lenovothinkpade",
    "lenovo legion": "eg-lenovolegion",
    "lenovo loq": "eg-lenovoloq",
    "acer aspire": "eg-aceraspire",
    "acer nitro": "eg-acernitro",
    "dell inspiron": "eg-dellinspiron",
    "dell vostro": "eg-dellvostro",
    "msi katana": "eg-msikatana",
    "huawei matebook": "eg-huaweimatebook",
    "honor magicbook": "eg-honormagicbook"
})

# Дополнительные фото (Onliner/e-group, 23.12.2026): только для моделей, которых нет выше.
REAL.update({
    "honor x9 5g": "honor-x9-5g",
    "honor x9d 5g": "honor-x9d-5g",
    "infinix note 40 pro 4g": "infinix-note-40-pro-4g",
    "realme 11 4g": "realme-11-4g",
    "tecno pova 6 4g": "tecno-pova-6-4g",
    "tecno spark 30c 4g": "tecno-spark-30c-4g",
    "poco m6 4g": "poco-m6-4g",
    "xiaomi redmi a2": "xiaomi-redmi-a2",
    "xiaomi redmi note 11 pro 4g": "xiaomi-redmi-note-11-pro-4g"
})


def dev(name, b, alt='', n=320):
    k = REAL.get(re.sub(r'^(apple|samsung) ', '', name.lower().strip()))
    if not k: k = 'd-' + (b if os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'assets', 'dev', f'd-{b}.svg')) else 'phone')
    return f'<img src="/assets/dev/{k}.{"svg" if k.startswith("d-") else "webp?v=eg3"}" width="{n}" height="{n}" loading="lazy" alt="{E(alt)}">'


def TH(r, alt='', n=320):
    return dev(r['n'], r['b'], alt, n)

# (ключ, работа, строка в таблице цен, подпись)
WORK = [('screen', 'Замена экрана', 'Замена модуля дисплея / LCD (ЖК) экрана', 'Полосы, пятна, не работает сенсор'),
        ('glass', 'Замена стекла экрана', 'Замена стекла дисплея', 'Стекло разбито, но картинка и сенсор в порядке'),
        ('battery', 'Замена аккумулятора', 'Замена аккумулятора', 'Быстро садится, выключается на морозе'),
        ('port', 'Замена разъёма зарядки', 'Замена разъема питания', 'Кабель шатается, зарядка пропадает'),
        ('cover', 'Замена задней крышки', 'Замена задней крышки', 'Крышка треснула или отошла'),
        ('case', 'Замена корпуса', 'Замена / ремонт корпуса', 'Корпус погнут или разбит'),
        ('camera', 'Замена основной камеры', 'Замена камеры фронтальной/основной', 'Снимки мутные, камера не открывается'),
        ('camglass', 'Замена стекла камеры', '', 'Стекло над камерой разбито'),
        ('speaker', 'Замена разговорного динамика', 'Ремонт слухового динамика', 'Плохо слышно собеседника'),
        ('buzzer', 'Замена громкого динамика', 'Замена динамика звонка', 'Звонок и музыка хрипят или молчат'),
        ('button', 'Ремонт кнопок', 'Замена кнопки включения', 'Кнопка запала или не нажимается')]
QUAL = {'In-Cell': 'In-Cell — бюджетный ЖК-дисплей: сенсор встроен в матрицу. Чёрный цвет светлее, чем у OLED.',
        'Hard OLED': 'Hard OLED — матрица на твёрдой основе: цвета близки к родным, но к ударам она чувствительнее.',
        'Soft OLED': 'Soft OLED — гибкая матрица, по устройству ближе всего к заводской.', 'OLED': 'OLED — насыщенные цвета и настоящий чёрный, как у родного экрана.',
        'Оригинал': 'Оригинал — сервисный дисплей производителя.', 'Восстановленный оригинал': 'Восстановленный оригинал — родная матрица, на которой заменили стекло.',
        'Аналог': 'Аналог — дисплей стороннего производителя. Качество зависит от партии, перед установкой проверяем изображение и сенсор.'}
# год, экран, разъём
FACT = {'5S': (2013, '4″ IPS'), '6': (2014, '4,7″ IPS'), '6 Plus': (2014, '5,5″ IPS'), '6S': (2015, '4,7″ IPS'), '6S Plus': (2015, '5,5″ IPS'), '7': (2016, '4,7″ IPS'), '7 Plus': (2016, '5,5″ IPS'),
        '8': (2017, '4,7″ IPS'), '8 Plus': (2017, '5,5″ IPS'), 'X': (2017, '5,8″ OLED'), 'XR': (2018, '6,1″ IPS'), 'XS': (2018, '5,8″ OLED'), 'XS Max': (2018, '6,5″ OLED'), '11': (2019, '6,1″ IPS'),
        '11 Pro': (2019, '5,8″ OLED'), '11 Pro Max': (2019, '6,5″ OLED'), 'SE 2020': (2020, '4,7″ IPS'), '12 mini': (2020, '5,4″ OLED'), '12': (2020, '6,1″ OLED'), '12 Pro': (2020, '6,1″ OLED'), '12 Pro Max': (2020, '6,7″ OLED'),
        '13 mini': (2021, '5,4″ OLED'), '13': (2021, '6,1″ OLED'), '13 Pro': (2021, '6,1″ OLED'), '13 Pro Max': (2021, '6,7″ OLED'), 'SE 2022': (2022, '4,7″ IPS'), '14': (2022, '6,1″ OLED'), '14 Plus': (2022, '6,7″ OLED'),
        '14 Pro': (2022, '6,1″ OLED'), '14 Pro Max': (2022, '6,7″ OLED'), '15': (2023, '6,1″ OLED'), '15 Plus': (2023, '6,7″ OLED'), '15 Pro': (2023, '6,1″ OLED'), '15 Pro Max': (2023, '6,7″ OLED'),
        '16': (2024, '6,1″ OLED'), '16 Pro': (2024, '6,3″ OLED'), '16 Pro Max': (2024, '6,9″ OLED'), '17': (2025, '6,3″ OLED'), '17 Pro': (2025, '6,3″ OLED'), '17 Pro Max': (2025, '6,9″ OLED')}
NOTE = {'remont-aifonov-v-gomele': 'После замены экрана или батареи iPhone может показать сообщение о неизвестной детали. На работу телефона оно не влияет. Предупредим заранее, если для вашей модели это возможно.',
        'samsung': 'У Galaxy с одним номером бывают версии 4G и 5G, экраны и платы у них разные. Посмотрите полный код в настройках: «Сведения о телефоне».',
        'xiaomi': 'У Redmi одно название часто носят разные телефоны, а отличает их код модели. Он есть в настройках: «О телефоне» → «Все параметры».',
        'roso': 'Многие Poco — близнецы моделей Redmi, поэтому детали часто подходят от обеих. Проверим по коду, до заказа.',
        'huawei': 'Код модели Huawei состоит из трёх букв и конца вида LX1. По нему подбираем дисплей: внешне похожие телефоны одного года часто несовместимы.',
        'honor': 'У Honor похожие имена у очень разных телефонов: X8, X8a и X8b разбираются и чинятся по-разному. Назовите код модели из настроек.',
        **{k: 'Названия этих моделей легко перепутать, а экраны у них разные. Проверим код модели, прежде чем заказывать деталь.' for k in ('realme', 'tecno', 'infinix', 'oppo')}}


def path(r): return f"{T}{r['b']}/{r['s']}/"


# свои значки услуг: линии, акцент — зелёный класс g
_PH = '<rect x="14" y="5" width="20" height="38" rx="4"/>'
ICON = {'screen': _PH + '<path class="g" d="M26 12l-5 9h6l-5 11"/>',
        'glass': _PH + '<path class="g" d="M14 22l8 3 3-7 3 8 6-2M25 26l-2 9"/>',
        'battery': '<rect x="12" y="10" width="24" height="33" rx="4"/><path d="M19 5h10v5H19z"/><path class="g" d="M26 17l-6 11h8l-6 10"/>',
        'port': '<path d="M10 40h28M16 40v-7h16v7"/><path class="g" d="M20 33V22h8v11M18 22v-8h12v8M22 14V7M26 14V7"/>',
        'cover': _PH + '<circle class="g" cx="21" cy="13" r="3"/><path class="g" d="M21 30h6"/>',
        'case': _PH + '<path class="g" d="M14 16h20M14 33h20"/>',
        'camera': '<rect x="6" y="14" width="36" height="26" rx="5"/><path d="M17 14l3-6h8l3 6"/><circle class="g" cx="24" cy="27" r="8"/>',
        'camglass': '<circle cx="24" cy="24" r="18"/><circle cx="24" cy="24" r="8"/><path class="g" d="M13 14l9 9-4 4 8 9"/>',
        'speaker': '<path d="M8 19h7l10-9v28l-10-9H8z"/><path class="g" d="M31 17a10 10 0 010 14M36 11a18 18 0 010 26"/>',
        'buzzer': '<path d="M12 35h24l-3-5V20a9 9 0 00-18 0v10z"/><path class="g" d="M20 40a4 4 0 008 0M7 17a18 18 0 016-9M41 17a18 18 0 00-6-9"/>',
        'work': '<path d="M30 7a10 10 0 00-9 14L7 35a4 4 0 006 6l14-14a10 10 0 0014-9l-7 6-7-2-2-7z"/><circle class="g" cx="10.5" cy="37.500" r="1.5"/>',
        'button': '<rect x="10" y="5" width="22" height="38" rx="4"/><path class="g" d="M38 14v12M38 32v3"/>'}
ico = lambda k: f'<svg class="kpi" viewBox="0 0 48 48" aria-hidden="true">{ICON[k]}</svg>'
# отдельные страницы услуг: ключ → адрес, заголовок, что это, признаки, что проверяем
SVC = {'screen': ('zamena-ekrana', 'Замена экрана', 'дисплей', ['На экране полосы, пятна или чёрные области', 'Сенсор не реагирует или нажимает сам', 'Экран не светится, а телефон звонит и вибрирует'], 'изображение, сенсор по всей площади, яркость и датчик приближения'),
       'battery': ('zamena-akkumulyatora', 'Замена аккумулятора', 'аккумулятор', ['Заряда не хватает до вечера', 'Телефон выключается на холоде или при остатке заряда', 'Задняя крышка или экран приподнялись: батарея вздулась'], 'зарядку, расход в покое и нагрев'),
       'cover': ('zamena-zadney-kryshki', 'Замена задней крышки', 'крышку', ['Крышка треснула или разбита', 'Крышка отклеилась, видна щель', 'Корпус пропускает пыль'], 'прилегание крышки, кнопки, вспышку и беспроводную зарядку, если она есть'),
       'port': ('remont-razema-zaryadki', 'Замена разъёма зарядки', 'разъём', ['Кабель держится слабо и выпадает', 'Зарядка идёт только в одном положении', 'Компьютер не видит телефон'], 'зарядку разными кабелями, передачу данных и микрофон'),
       'glass': ('zamena-stekla', 'Замена стекла экрана', 'стекло', ['Стекло треснуло, а изображение целое', 'Сенсор работает по всей площади', 'Под стеклом нет пятен и полос'], 'изображение, сенсор и чистоту под стеклом'),
       'camera': ('zamena-kamery', 'Замена основной камеры', 'камеру', ['Снимки мутные или в пятнах', 'Камера не открывается или показывает чёрный экран', 'Фокус не наводится, изображение дрожит'], 'фокус, вспышку и видеозапись')}


SHORT = {'screen': 'Экран', 'battery': 'Аккумулятор', 'cover': 'Задняя крышка', 'port': 'Разъём зарядки', 'glass': 'Стекло экрана', 'camera': 'Камера'}


def spath(r, k): return path(r) + SVC[k][0] + "/"


def tile(r):
    pr = ' · '.join(f'{t} от {p2(r["k"][key]["lo"])}' for key, t in (('screen', 'Экран'), ('battery', 'АКБ')) if key in r['k'])
    name = E(r["n"].replace("Samsung ", "").replace("Xiaomi ", ""))
    return f'<a class="kpm kpm-m" href="{path(r)}">{TH(r, "", 160)}<span><b>{name}</b>{f"<small>Деталь: {pr} BYN</small>" if pr else ""}</span></a>'


TABLET = re.compile(r'(?i)\bpad\b|mediapad|matepad|\btab\b|^samsung galaxy [tpx]\d{3}')
MORE = [r for r in DB.get('more', []) if not TABLET.search(r['n'])]
_tabs = {}
for r in DB.get('more', []) + DB['items']:
    if not TABLET.search(r['n']): continue
    name = re.sub(r'^Samsung Galaxy (?=[TPX]\d)', 'Samsung ', r['n'])     # одно имя — одна строка, цена минимальная
    t = _tabs.setdefault(name.lower(), dict(b=r['b'], n=name, lo={}))
    pic = r.get('im') or [None, r.get('img')]
    if pic[1] and not t.get('im'): t.update(s=r['s'], im=pic)
    for key, x in (r.get('lo') or {k: v['lo'] for k, v in r['k'].items() if k in ('screen', 'battery')}).items():
        t['lo'][key] = min(x, t['lo'].get(key, x))
TABS = list(_tabs.values())
_PHONE = '<svg class="kpm-ph" viewBox="0 0 48 48" aria-hidden="true"><rect x="13" y="4" width="22" height="40" rx="5"/><path d="M21 9h6M21 39h6"/></svg>'


def series(b, n):
    """Кнопка серии на странице бренда."""
    s = n.replace('Samsung Galaxy ', '')
    if b == 'samsung':
        for pat, nm in (('Note', 'Galaxy Note'), ('S\\d', 'Galaxy S'), ('Z |F\\d', 'Galaxy Z'), ('A\\d', 'Galaxy A'), ('M\\d', 'Galaxy M'), ('J\\d', 'Galaxy J'), ('C\\d', 'Galaxy C'), ('E\\d', 'Galaxy E')):
            if re.match(pat, s): return nm
    elif b == 'remont-aifonov-v-gomele':
        m = re.match(r'iPhone (\d+|SE|X)', n)
        if m: return 'iPhone ' + m[1] if m[1] in ('SE', 'X') or int(m[1]) >= 11 else 'iPhone 5–8'
    elif b in ('realme', 'tecno', 'infinix', 'oppo'): return {'vivo': 'Vivo'}.get(n.split()[0].lower(), BR[b])
    else:
        for pat, nm in {'xiaomi': (('Redmi Note', 'Redmi Note'), ('Redmi', 'Redmi'), ('Mi ', 'Xiaomi Mi'), (r'(Xiaomi )?\d', 'Xiaomi 11–15')),
                        'roso': (('Poco X', 'Poco X'), ('Poco M', 'Poco M'), ('Poco F', 'Poco F'), ('Poco C', 'Poco C')),
                        'huawei': (('Huawei P Smart', 'P Smart'), (r'Huawei P\d', 'Huawei P'), ('Huawei Nova', 'Nova'), ('Huawei Mate', 'Mate'), ('Huawei Y', 'Huawei Y')),
                        'honor': (('Honor X', 'Honor X'), (r'Honor \d[ACS]', 'Honor A, C, S'), (r'Honor [A-Z]', 'Другие'), (r'Honor \d', 'Honor с номером'))}.get(b, ()):
            if re.match(pat, n.replace('Xiaomi Redmi', 'Redmi').replace('Xiaomi Mi ', 'Mi ')): return nm
    return 'Другие'


ORDER = ['Galaxy S', 'Galaxy Z', 'Galaxy A', 'Galaxy M', 'Galaxy J', 'Galaxy Note', 'Galaxy C', 'Galaxy E', 'Redmi Note', 'Redmi', 'Xiaomi Mi', 'Xiaomi 11–15',
         'iPad', 'Samsung', 'Huawei и Honor', 'Xiaomi', 'Lenovo']
LAST = {'iPhone X': 100, 'iPhone SE': 101, 'iPhone 5–8': 102, 'Другие': 200}
JS = """<script>(function(r){var q=r.querySelector('input'),b=r.querySelectorAll('.kpf-c button'),t=r.querySelectorAll('[data-s]'),z=r.querySelector('.kpf-0'),cur=b[0].dataset.f;
function norm(x){return x.toLowerCase().replace(/ё/g,'е').replace(/[^a-zа-я0-9+]/g,'')}
function show(){var v=norm(q.value),n=0;t.forEach(function(e){var ok=v?norm(e.dataset.n).indexOf(v)>-1:cur=='*'||(cur=='+'?e.hasAttribute('data-p'):e.dataset.s==cur);e.style.display=ok?'':'none';n+=ok});z.hidden=n>0;
b.forEach(function(x){x.setAttribute('aria-pressed',!v&&x.dataset.f==cur)})}
b.forEach(function(x){x.onclick=function(){cur=x.dataset.f;q.value='';show()}});q.oninput=show;show()})(document.currentScript.parentElement)</script>"""


def short_ex(n, size=24):
    """Короткое начало названия модели для примера в поле: помещается на телефоне и находится поиском."""
    n = re.split(r' \(|, | и ', n)[0].strip()
    while len(n) > size and ' ' in n:
        n = n.rsplit(' ', 1)[0]
    return n


def picker(items, label='Найти модель'):
    """Поиск и кнопки серий. items: [(название, серия, популярная, html плитки с {a} на месте атрибутов)]"""
    ser = sorted({x[1] for x in items}, key=lambda s: (LAST.get(s, ORDER.index(s) if s in ORDER else 99), [-v if isinstance(v, int) else 0 for v in nat(s)], s))
    chips = ([('+', 'Популярные')] if any(x[2] for x in items) else []) + ([(s, s) for s in ser] if len(ser) > 1 else []) + [('*', f'Все · {len(items)}')]
    tiles = ''.join(h.replace('{a}', f' data-n="{E(n)}" data-s="{E(s)}"' + (' data-p' if p else '')) for n, s, p, h in items)
    ex = next((x[0] for x in items if x[2]), items[0][0] if items else '')  # пример ввода — настоящая модель из списка
    ph = f'Например, {short_ex(ex)}' if ex else label
    return (f'<div class="kpf"><input type="search" placeholder="{E(ph)}" aria-label="{label}"><div class="kpf-c">'
            + ''.join(f'<button type="button" data-f="{E(f)}">{E(t)}</button>' for f, t in chips)
            + f'</div><div class="kpm-g">{tiles}</div><p class="kpf-0" hidden>Такой модели в списке нет. Позвоните или оставьте заявку: проверим.</p>{JS}</div>')


def card(name, href, small='', pic=''):
    return f'<a class="kpm kpm-m"{{a}} href="{href}">{pic or _PHONE}<span><b>{E(name)}</b>{f"<small>{small}</small>" if small else ""}</span></a>'


def extra(r, popup, pic=None):
    pr = ' · '.join(f'{t} от {p2(r["lo"][k])}' for k, t in (('screen', 'Экран'), ('battery', 'АКБ')) if k in r.get('lo', {}))
    name = r['n'].replace('Samsung Galaxy ', 'Galaxy ')
    if pic is None: pic = '' if TABLET.search(r['n']) else dev(r['n'], r['b'], '', 160)
    return card(name, popup, f'Деталь: {pr} BYN' if pr else '', pic)


def grid(b, skip=None, n=None, popup='#online-zapis'):
    L = [r for r in by.get(b, []) if r is not skip]
    if n: return '<div class="kpm-g">' + ''.join(map(tile, L[:n])) + '</div>'
    items = [(r['n'], series(b, r['n']), i < 18, tile(r).replace('<a ', '<a{a} ', 1)) for i, r in enumerate(L)]
    items.sort(key=lambda x: (not x[2], [-v if isinstance(v, int) else 0 for v in nat(x[0])]) if not x[2] else (False, []))
    rest = sorted((r for r in MORE if r['b'] == b), key=lambda r: [(-v, '') if isinstance(v, int) else (0, v) for v in nat(r['n'])])
    return picker(items + [(r['n'], series(b, r['n']), False, extra(r, popup)) for r in rest])


CSS = '''<style id="kpm-css">.kpm-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}.kpc a.kpm{display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;background:#fff;border:1px solid #e3e7ee;border-radius:14px;padding:12px 10px;color:#1f2230;text-decoration:none;box-shadow:none;font-size:15px;line-height:1.35}.kpc a.kpm:hover{border-color:#088023}.kpc a.kpm-m{flex-direction:row;text-align:left;gap:12px;background:#f3f5f8;border-color:transparent;padding:10px 12px}.kpc a.kpm-m>img,.kpc a.kpm-m>svg.kpm-ph{display:block;width:44px!important;height:56px!important;flex:0 0 44px;object-fit:contain;object-position:center;align-self:center;margin:0;padding:0;border:0;border-radius:0}.kpc a.kpm-m>span{min-width:0;overflow-wrap:anywhere}.kpm-m b{display:block}.kpm-m small{display:block;font-size:13px;color:#08791f;margin-top:4px}.kpm-g:has(.kpm-m){grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}.kpm img,.kpm svg{width:110px;height:110px;object-fit:contain}.kpm svg{fill:none;stroke:#1f2230;stroke-width:6;stroke-linecap:round;stroke-linejoin:round}.kpm svg .g{stroke:#088023}
.kpf input{width:100%;max-width:520px;min-height:48px;padding:10px 16px;font-size:16px;border:1px solid #c9d0da;border-radius:12px;margin:0 0 12px;background:#fff}.kpf-c{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.kpc .kpf-c button{min-height:40px;padding:6px 16px;border:1px solid #c9d0da;border-radius:999px;background:#fff;color:#1f2230;font-size:15px;font-weight:700;cursor:pointer;line-height:1.3}.kpc .kpf-c button[aria-pressed=true]{background:#088023;border-color:#088023;color:#fff}.kpc svg.kpm-ph{width:48px;height:64px;flex:none;fill:none;stroke:#9aa3b2;stroke-width:2.4;stroke-linecap:round}.kpc details.kpm-d{max-width:none;border:0;padding:0;margin:14px 0 0}.kpm-d summary{display:inline-block;padding:12px 20px;border:1px solid #088023;border-radius:10px;color:#08791f;margin-bottom:12px}.kpc .kpm-h{background:transparent;border-radius:0;padding:0}.kpc img[src^="/assets/dev/"]{background:transparent!important;border:0!important;box-shadow:none!important;padding:0!important}.kpc a.kpm:has(img[src^="/assets/dev/"]){background:#f3f5f8;border-color:transparent;isolation:isolate}.kpc a.kpm:has(img[src^="/assets/dev/"]):hover{border-color:#088023}.kpc .kpc-h:has(.kpm-h img[src^="/assets/dev/"]){background:#f3f5f8;color:#1f2230;isolation:isolate}.kpc .kpc-h:has(.kpm-h img[src^="/assets/dev/"]) h1{color:#1f2230}.kpc .kpc-h:has(.kpm-h img[src^="/assets/dev/"]) p{color:#424b5a}.kpc a.kpm>img[src^="/assets/dev/"],.kpc .kpm-h img[src^="/assets/dev/"]{mix-blend-mode:multiply}.kpm-h img{display:block;width:100%;height:clamp(180px,23vw,300px);object-fit:contain;object-position:center}
.kpc .kpm-w{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px}.kpm-w>div{display:grid;grid-template-columns:84px minmax(0,1fr);gap:14px;border:1px solid #e3e7ee;border-radius:14px;padding:14px;align-items:start}.kpm-w img,.kpm-w>div>svg{width:84px!important;height:84px!important;object-fit:contain}.kpm-w>div>svg{fill:none;stroke:#1f2230;stroke-width:6;stroke-linecap:round;background:#f3f5f8;border-radius:10px;padding:12px}.kpm-w svg .g{stroke:#088023}.kpm-w p{font-size:15px;margin:0 0 8px}.kpm-w dl{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;margin:0;font-size:15px}.kpm-w dt{color:#5b6472}.kpm-w dd{margin:0;font-weight:700}
.kpc svg.kpi{width:40px;height:40px;flex:none;fill:none;stroke:#1f2230;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}.kpc svg.kpi .g{stroke:#088023}.kpc .kpm-q{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin:18px 0}.kpc .kpm-qa{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid #e3e7ee;border-radius:14px;padding:12px 14px;color:#1f2230;text-decoration:none;box-shadow:none;line-height:1.35}.kpc a.kpm-qa:hover{border-color:#088023}.kpm-qa b{display:block;font-size:18px;color:#08791f}.kpm-qa small{display:block;font-size:14px;color:#5b6472}.kpm-w h3 a{color:inherit}.kpm-w .kpm-t{display:flex;gap:8px;align-items:center;margin:0 0 4px}.kpm-w .kpm-t svg{width:28px;height:28px;background:none;padding:0;stroke-width:2.8}.kpm-w .kpm-t h3{margin:0}
@media(max-width:760px){.kpc .kpm-q{grid-template-columns:1fr 1fr;gap:8px}.kpc .kpm-qa{flex-direction:column;align-items:flex-start;gap:6px;padding:10px}.kpm-qa b{font-size:16px}.kpm-g{grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:8px}.kpm img,.kpm svg{width:84px;height:84px}.kpc a.kpm{font-size:14px;padding:10px 6px}.kpc .kpm-h{max-width:200px;margin:0 auto}}@media(max-width:760px){.kpc a.kpm-m{padding:8px 12px}}</style>'''


def body(r, rows, art, POPUP, TEL, PH, DOMAIN):
    """(h1, заголовок, описание, html, цепочка)"""
    n, k, w = r['n'], r['k'], dict(rows)
    miss = [x[2] for x in WORK if x[2] and x[2] not in w]
    if miss: raise SystemExit(f'ОШИБКА: в таблице цен телефонов нет строк {miss}')
    h1 = f'Ремонт {n} в Гомеле'
    chain = [('Главная', '/'), ('Телефоны', T), (BR[r['b']], T + r['b'] + '/'), (n, path(r))]
    crumbs = ' › '.join(f'<a href="{DOMAIN}{u}">{E(a)}</a>' for a, u in chain[:-1]) + f' › {E(n)}'
    sc, ba = k['screen'], k['battery']
    have = [x[1].lower().replace('замена ', '') for x in WORK if x[0] in k]
    lead = f'Меняем экран, аккумулятор{", разъём зарядки" if "port" in k else ""}{", заднюю крышку" if "cover" in k else ""} на {n}. Дисплей от {p2(sc["lo"])} BYN, аккумулятор от {p2(ba["lo"])} BYN, работа отдельно.'
    link = lambda key, nm: f'<a href="{DOMAIN}{spath(r, key)}">{nm}</a>' if key in SVC else nm
    quick = ''.join(f'<a class="kpm-qa" href="{DOMAIN}{spath(r, key)}">{ico(key)}<span>{SHORT[key]}<b>{rng(k[key]["lo"], k[key]["hi"])}</b><small>деталь, работа отдельно</small></span></a>' for key in SVC if key in k)
    work = ''
    for key, nm, row, sign in WORK:
        if key not in k: continue
        v = k[key]
        work += (f'<div>{ico(key)}<div><div class="kpm-t"><h3>{link(key, nm)}</h3></div><p>{sign}</p>'
                 f'<dl><dt>Деталь</dt><dd>{rng(v["lo"], v["hi"])}</dd><dt>Работа</dt><dd>{w[row] if row else "после осмотра"}</dd></dl></div></div>')
    q = sc['q']
    scr = '<table>' + ''.join(f'<tr><td>{E(a)}</td><td>{rng(x, y)}</td></tr>' for a, x, y, _ in q) + '</table>' + ''.join(f'<p>{E(QUAL[a])}</p>' for a, *_ in q)
    facts = []
    if r['b'] == 'remont-aifonov-v-gomele':
        y, d = FACT[n.replace('iPhone ', '')]
        facts += [('Год выхода', y), ('Экран', d), ('Разъём', 'USB-C' if y >= 2023 else 'Lightning')]
    if r['codes']: facts.append(('Коды модели', ', '.join(r['codes'])))
    if ba.get('m'): facts.append(('Маркировка аккумулятора', ba['m']))
    if ba.get('a'): facts.append(('Ёмкость батарей в продаже', (f'{ba["a"][0]} мА·ч' if len(ba['a']) == 1 else f'{ba["a"][0]}–{ba["a"][-1]} мА·ч')))
    if k.get('cover', {}).get('col'): facts.append(('Цвета задних крышек', ', '.join(k['cover']['col'])))
    ft = '<table>' + ''.join(f'<tr><td>{a}</td><td style="white-space:normal">{E(str(b))}</td></tr>' for a, b in facts) + '</table>' if facts else ''
    pn = w['Замена модуля дисплея / LCD (ЖК) экрана']
    faq = [(f'Сколько стоит поменять экран на {n}?', f'Сам дисплей стоит {rng(sc["lo"], sc["hi"])}, работа — {pn}. ' + (f'Варианты отличаются качеством: {", ".join(a for a, *_ in q)}. ' if len(q) > 1 else '') + 'Итог назовём до начала ремонта.')]
    if 'glass' in k: faq.append((f'Можно ли на {n} заменить только стекло?', f'Да, если изображение и сенсор работают без дефектов. Стекло стоит {rng(k["glass"]["lo"], k["glass"]["hi"])}, работа {w["Замена стекла дисплея"]}.'))
    faq.append((f'Сколько стоит аккумулятор для {n}?', f'Батарея стоит {rng(ba["lo"], ba["hi"])}, замена {w["Замена аккумулятора"]}.' + (f' Маркировка подходящей батареи: {ba["m"]}.' if ba.get('m') else '')))
    faq.append(('Сохранятся ли мои данные?', 'При замене экрана, батареи и разъёма память не трогаем. Копию важных данных всё равно лучше сделать заранее.'))
    html = f'''<div class="kpc" role="main"><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>
<div class="kpc-h"><div><h1>{E(h1)}</h1><p>{E(lead)}</p><div class="kpc-b"><a class="kpc-a" href="{POPUP}">Заказать ремонт</a><a class="kpc-a o" href="tel:{TEL}">{PH}</a></div></div><div class="kpm-h">{TH(r, n).replace(' loading="lazy"', '')}</div></div>
<div class="kpm-q">{quick}</div>
<h2>Что чиним и сколько стоит</h2><div class="kpm-w">{work}</div>
<p style="margin-top:14px">Цены на детали на {'.'.join(DB['date'].split('-')[::-1])}. Наличие подтвердим по телефону. Диагностика при заказе ремонта бесплатна, итоговую сумму согласуем до начала работ.</p>
<h2>Какие экраны есть для {E(n)}</h2>{scr}
<h2>Как узнать свою модель</h2><p>{E(NOTE[r['b']])}</p>{ft}
<h2>Как проходит ремонт</h2><p>1. Позвоните или <a href="#online-zapis">запишитесь онлайн</a>. 2. Привезите телефон на ул. Рогачёвскую, 13 (Пн–Пт 10:00–18:30, Сб–Вс 10:00–16:00) или вызовите курьера. 3. Мастер находит причину, вы согласуете цену. 4. Ремонтируем, проверяем и выдаём с гарантией до 2 лет, срок зависит от вида работ.</p>
<h2>Вопросы и ответы</h2>{''.join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in faq)}
<h2>Другие модели</h2>{grid(r['b'], r, 12)}<p style="margin-top:16px"><a href="{DOMAIN}{T}{r['b']}/">Все модели {E(BR[r['b']])}</a></p></div>'''
    title = next(t for t in (f'Ремонт {n} в Гомеле — цены на экран и аккумулятор | Kepler', f'Ремонт {n} в Гомеле — цены | Kepler', f'Ремонт {n} в Гомеле | Kepler') if len(t) <= 66 or t.endswith('Гомеле | Kepler'))
    desc = f'Ремонт {n} в Гомеле: экран от {p2(sc["lo"])} BYN, аккумулятор от {p2(ba["lo"])} BYN плюс работа. Гарантия до 2 лет, ул. Рогачёвская, 13. {PH}'
    return h1, title, desc, html, chain


def service(r, key, rows, POPUP, TEL, PH, DOMAIN):
    """Страница услуги модели: (h1, заголовок, описание, html, цепочка)"""
    n, k, w = r['n'], r['k'], dict(rows)
    v = k[key]
    slug, nm, what, signs, check = SVC[key]
    row = next(x[2] for x in WORK if x[0] == key)
    work = w[row]
    h1 = f'{nm} {n} в Гомеле'
    chain = [('Главная', '/'), ('Телефоны', T), (BR[r['b']], T + r['b'] + '/'), (n, path(r)), (nm, spath(r, key))]
    crumbs = ' › '.join(f'<a href="{DOMAIN}{u}">{E(a)}</a>' for a, u in chain[:-1]) + f' › {E(nm)}'
    price = rng(v['lo'], v['hi'])
    lead = f'{nm} на {n}: деталь {price}, работа {work}. Точную сумму согласуем до начала ремонта.'
    opts = ''
    if key == 'screen':
        opts = '<h2>Варианты экранов</h2><div class="kpm-w">' + ''.join(
            f'<div>{ico("screen")}<div><h3>{E(a)}</h3><p>{E(QUAL[a])}</p><dl><dt>Деталь</dt><dd>{rng(x, y)}</dd><dt>Работа</dt><dd>{work}</dd></dl></div></div>' for a, x, y, p in v['q']) + '</div>'
    facts = []
    if key == 'battery':
        if v.get('m'): facts.append(('Маркировка аккумулятора', v['m']))
        if v.get('a'): facts.append(('Ёмкость батарей в продаже', f'{v["a"][0]} мА·ч' if len(v['a']) == 1 else f'{v["a"][0]}–{v["a"][-1]} мА·ч'))
    if key == 'cover' and v.get('col'): facts.append(('Цвета крышек', ', '.join(v['col'])))
    if r['codes']: facts.append(('Коды модели', ', '.join(r['codes'])))
    ft = '<table>' + ''.join(f'<tr><td>{a}</td><td style="white-space:normal">{E(str(b))}</td></tr>' for a, b in facts) + '</table>' if facts else ''
    faq = [(f'{nm} {n}: сколько это стоит?', f'Деталь — {price}, работа — {work}. Итоговую сумму назовём до начала ремонта.')]
    faq.append(('Сохранятся ли мои данные?', 'При этой работе память телефона не трогаем. Копию важных данных всё равно лучше сделать заранее.'))
    others = ''.join(f'<a class="kpm-qa" href="{DOMAIN}{spath(r, o)}">{ico(o)}<span>{SVC[o][1]}<b>{rng(k[o]["lo"], k[o]["hi"])}</b><small>деталь, работа отдельно</small></span></a>' for o in SVC if o in k and o != key)
    pic = TH(r, n).replace(' loading="lazy"', '')
    html = f'''<div class="kpc" role="main"><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>
<div class="kpc-h"><div><h1>{E(h1)}</h1><p>{E(lead)}</p><div class="kpc-b"><a class="kpc-a" href="{POPUP}">Заказать ремонт</a><a class="kpc-a o" href="tel:{TEL}">{PH}</a></div></div><div class="kpm-h">{pic}</div></div>
<div class="kpm-q"><div class="kpm-qa">{ico(key)}<span>Деталь<b>{price}</b><small>цены на {'.'.join(DB['date'].split('-')[::-1])}</small></span></div><div class="kpm-qa">{ico('work')}<span>Работа<b>{work}</b><small>{nm.lower()}</small></span></div></div>
<h2>Когда это нужно</h2><ul>{''.join(f'<li>{E(x)}</li>' for x in signs)}</ul>
{opts}{ft}
<h2>Что проверяем перед выдачей</h2><p>После ремонта проверяем {check}. Гарантия до 2 лет, срок зависит от вида работ. {E(NOTE[r['b']]) if key in ('screen', 'battery') else ''}</p>
<h2>Вопросы и ответы</h2>{''.join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in faq)}
<h2>Другие работы для {E(n)}</h2><div class="kpm-q">{others}</div><p><a href="{DOMAIN}{path(r)}">Все цены на {E(n)}</a></p></div>'''
    title = next(t for t in (f'{nm} {n} в Гомеле — цена | Kepler', f'{nm} {n} в Гомеле | Kepler', f'{nm} {n} | Kepler') if len(t) <= 66 or t.endswith(f'{n} | Kepler'))
    desc = f'{nm} {n} в Гомеле: деталь {price}, работа {work}. Диагностика при заказе ремонта бесплатна, ул. Рогачёвская, 13.'
    return h1, title, desc, html, chain
