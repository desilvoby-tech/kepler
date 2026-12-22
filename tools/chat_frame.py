# -*- coding: utf-8 -*-
"""Страница /chat-frame/ — тот же онлайн-чат, что на kepler.by и kandix, для встраивания в shop.kandix.by (22.12.2026).
Магазин лежит на GitHub Pages и не может сам обращаться к /?rest_route=/kpl/v1, поэтому показывает чат с kepler.by в окне (iframe).
Виджет и оформление — без изменений (assets/kplc-widget.html, assets/kplc-mobile.*); здесь только прозрачный фон,
кнопка «Позвонить» в шапке открытого чата и сообщение магазину «закрыть»."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXTRA = '''<style>html,body{margin:0;height:100%;background:transparent;overflow:hidden}
#kp-call{margin-left:auto;flex:0 0 auto;display:flex;align-items:center;gap:6px;background:#3a9a35;color:#fff;border-radius:18px;padding:7px 12px;font:700 13px/1 Arial,sans-serif;text-decoration:none}
#kp-call svg{width:15px;height:15px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
#kp-call+#kplc-x{margin-left:0!important}</style>
<a id="kp-call" href="tel:+375293213333" target="_top" aria-label="Позвонить +375 (29) 321-33-33"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3h4l2 5-2.500 1.500a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/></svg>Позвонить</a>
<script>(function(){var b=document.getElementById('kplc-btn'),p=document.getElementById('kplc-panel'),was=false,H='https://shop.kandix.by';
new MutationObserver(function(){var on=p.classList.contains('open');if(was&&!on)parent.postMessage('kplc-close',H);was=on}).observe(p,{attributes:true,attributeFilter:['class']});
var x=document.getElementById('kplc-x');x.parentNode.insertBefore(document.getElementById('kp-call'),x);
function open(){if(!p.classList.contains('open'))b.click()}
addEventListener('message',function(e){if(e.origin===H&&e.data==='kplc-open')open()});
document.addEventListener('click',function(e){if(p.classList.contains('open')&&(e.target===document.body||e.target===document.documentElement))b.click()});
open();parent.postMessage('kplc-ready',H)})()</script>'''


def page():
    w = open(os.path.join(ROOT, 'assets', 'kplc-widget.html'), encoding='utf-8').read()
    return ('<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="robots" content="noindex, nofollow"><title>Чат Kepler</title>'
            '<link rel="stylesheet" href="/assets/kplc-mobile.css?v=2"></head><body>' + w + EXTRA +
            '<script src="/assets/kplc-mobile.js?v=2" defer></script><script src="/assets/kepler-forms.js" defer></script></body></html>')
