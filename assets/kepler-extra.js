/* kepler.by — статус ремонта по номеру договора и онлайн-запись (21.12.2026, v1).
   Полоса под шапкой на каждой странице: «Статус ремонта: номер договора, например 26-3100» + кнопка «Онлайн-запись».
   Статус — из CRM: https://crm.kepler.by/api/public/web-status?n=26-3100 (без сумм и личных данных).
   Онлайн-запись — окно: техника, неисправность, привезу сам / курьер (+ адрес), день и время, имя, телефон.
   Отправка — тем же путём, что формы сайта (kepler-forms.js): «📝 Заявка с сайта («Онлайн-запись»)…» → бот → заявка в CRM
   + событие в Google Календаре (сам — задача, курьер — «Доставка IN»). Часы — HOURS ниже. */
(function () {
  if (window.__kplExtra) return; window.__kplExtra = 1;
  var CRM = 'https://crm.kepler.by/api/public/web-status?n=';
  var API = '/?rest_route=/kpl/v1/send';
  var GREEN = '#0a9e2a', DARK = '#1f2230';
  var KX = /(^|\.)kandix\./i.test(location.hostname); // kandix.by / kandix.com — всё спрятано под ☰ в шапке
  var HOURS = { 0: ['10:00', '16:00'], 1: ['10:00', '18:30'], 2: ['10:00', '18:30'], 3: ['10:00', '18:30'], 4: ['10:00', '18:30'], 5: ['10:00', '18:30'], 6: ['10:00', '16:00'] }; // 0 — воскресенье
  var COURIER = KX ? null : ['09:00', '21:00']; // kepler.by: курьер — ежедневно 9:00–21:00, сервис — HOURS (владелец, 30.12.2026)
  var CLOSED = KX ? [] : ['2027-01-01', '2027-01-02']; // не работаем (владелец, 29.12.2026)
  var WD = ['Вс', 'Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб'];
  var TYPES = ['Мобильный телефон', 'Ноутбук', 'Компьютер', 'Планшет', 'Телевизор', 'Монитор', 'Принтер', 'Кофемашина', 'Стиральная машина', 'Другое'];

  var css = '' +
    '.kplx-bar{background:#f3f5f8;border-bottom:1px solid #e3e7ee;font:15px/1.35 Montserrat,system-ui,sans-serif;color:' + DARK + '}' +
    '.kplx-in{max-width:1240px;margin:0 auto;padding:10px 16px;display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;justify-content:center}' +
    '.kplx-lbl{font-weight:700}' +
    '.kplx-f{display:flex;gap:8px;align-items:center;flex:0 1 auto}' +
    '.kplx-f input{height:40px;border:1px solid #cfd6e0;border-radius:8px;padding:0 12px;font:inherit;width:440px;max-width:62vw;background:#fff;color:' + DARK + '}' +
    '.kplx-bar .kplx-f input{border:1px solid #cfd6e0!important;border-radius:8px!important;padding:0 12px!important;background:#fff!important;color:' + DARK + '!important;box-shadow:none!important;margin:0!important;font-size:15px!important}' +
    '.kplx-bar input::placeholder,.kplx-m input::placeholder,.kplx-m textarea::placeholder{color:#a7afbb!important;opacity:1}' +
    '.kplx-go{display:none!important}' + /* на компьютере — только «Узнать», без лупы */
    '.kplx-btn{height:40px;border:0;border-radius:8px;padding:0 16px;font:600 15px Montserrat,system-ui,sans-serif;cursor:pointer;background:' + GREEN + ';color:#fff;white-space:nowrap}' +
    '.kplx-btn.o{background:#fff;color:' + DARK + ';border:1px solid ' + DARK + '}' +
    '.kplx-res{flex-basis:100%;text-align:center;font-size:15px}' +
    '.kplx-res b{color:' + GREEN + '}' +
    '.kplx-ov{position:fixed;inset:0;z-index:2147482000;background:rgba(0,0,0,.5);display:flex;align-items:flex-start;justify-content:center;padding:24px 12px;overflow:auto}' +
    '.kplx-m{background:#fff;color:' + DARK + ';border-radius:14px;max-width:520px;width:100%;padding:20px;font:15px/1.4 Montserrat,system-ui,sans-serif;box-shadow:0 12px 40px rgba(0,0,0,.3)}' +
    '.kplx-m h3{margin:0 0 12px;font-size:20px;font-weight:800;color:' + DARK + '}' +
    '.kplx-m label{display:block;margin:10px 0 4px;font-weight:600;font-size:14px}' +
    '.kplx-m input,.kplx-m select,.kplx-m textarea{width:100%;box-sizing:border-box;border:1px solid #cfd6e0;border-radius:8px;padding:9px 11px;font:inherit;color:' + DARK + ';background:#fff}' +
    '.kplx-chips{display:flex;flex-wrap:wrap;gap:6px}' +
    '.kplx-chips button{border:1px solid #cfd6e0;background:#fff;border-radius:8px;padding:7px 10px;font:inherit;font-size:14px;cursor:pointer;color:' + DARK + '}' +
    '.kplx-chips button.on{background:' + GREEN + ';border-color:' + GREEN + ';color:#fff}' +
    '.kplx-chips button:disabled{opacity:.35;cursor:default}' +
    '.kplx-row{display:flex;gap:8px;margin-top:16px}.kplx-row .kplx-btn{flex:1}' +
    '.kplx-msg{margin-top:10px;font-size:14px}.kplx-err{color:#d32f2f}' +
    '.kplx-bar button,.kplx-m button{box-shadow:none!important;text-transform:none!important;letter-spacing:normal!important;min-height:0!important;line-height:1.2!important;margin:0!important}' +
    '.kplx-hd{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:-4px 0 6px}' +
    '.kplx-hd h3{margin:0!important}' +
    '.kplx-m .kplx-x{flex:0 0 auto;width:32px!important;height:32px!important;padding:0!important;border:0!important;border-radius:50%!important;background:#eef1f5!important;color:#555!important;font:400 22px/32px system-ui,sans-serif!important;text-align:center;cursor:pointer}' +
    '.kplx-m .kplx-chips button{padding:6px 10px!important;font-size:14px!important;border-radius:8px!important;background:#fff!important;color:' + DARK + '!important;border:1px solid #cfd6e0!important;height:auto!important}' +
    '.kplx-m .kplx-chips button.on{background:' + GREEN + '!important;border-color:' + GREEN + '!important;color:#fff!important}' +
    '.kplx-bar .kplx-btn,.kplx-m .kplx-btn{height:40px!important;padding:0 16px!important;border-radius:8px!important;font-size:15px!important}' +
    '.kplx-bar .kplx-btn.o{background:#fff!important;color:' + DARK + '!important;border:1px solid ' + DARK + '!important}' +
    '.kplx-bar .kplx-btn:not(.o),.kplx-m .kplx-btn{background:' + GREEN + '!important;color:#fff!important;border:0!important}' +
    '@media(max-width:600px){.kplx-in{padding:6px 8px;gap:6px}.kplx-lbl{display:none}.kplx-f{flex:1 1 100%}.kplx-f input{flex:1;width:auto;height:36px;font-size:14px;max-width:none}'+
    '.kplx-bar .kplx-btn{height:38px!important;padding:0 12px!important;font-size:14px!important}.kplx-bar .kplx-btn.o{flex:1 1 100%}'+
    '.kplx-bar .kplx-f input{height:38px!important;width:100%!important;min-width:0;font-size:14px!important;padding:0 8px!important}.kplx-bar .kplx-f input::placeholder{font-size:14px!important}.kplx-res{font-size:13px}.kplx-f .kplx-btn{width:46px!important;padding:0!important;display:flex!important;align-items:center;justify-content:center}.kplx-gt{display:none!important}.kplx-go{display:block!important}'+
    '.kplx-ov{padding:10px 8px}.kplx-m{padding:14px 14px 16px;font-size:14px}.kplx-m h3{font-size:17px!important}.kplx-m label{margin:8px 0 3px;font-size:13px}.kplx-m .kplx-chips button{padding:5px 8px!important;font-size:13px!important}}';
  /* 22.12.2026: меню под ☰ — и на kepler.by, и на kandix */
  css += '.kplx-navhide{display:none!important}' +
    '.kplx-host{position:relative!important;padding-right:54px!important}' +
    '.kplx-burger{position:absolute!important;right:6px;top:50%;transform:translateY(-50%);z-index:5;display:inline-flex!important;align-items:center;justify-content:center;width:40px!important;height:40px!important;padding:0!important;margin:0!important;border:1px solid #cfd6e0!important;border-radius:8px!important;background:#fff!important;color:' + DARK + '!important;cursor:pointer;box-shadow:none!important}' +
    '.kplx-burger.fix{position:fixed!important;top:10px;right:10px;transform:none;z-index:9998}' +
    '.kplx-burger.on{background:' + DARK + '!important;color:#fff!important;border-color:' + DARK + '!important}' +
    '.kplx-menu{display:none;position:fixed;width:300px;max-width:92vw;z-index:9997;background:#fff;border:1px solid #e3e7ee;border-radius:12px;box-shadow:0 12px 32px rgba(0,0,0,.18);font:15px/1.35 Montserrat,system-ui,sans-serif;overflow:auto;overscroll-behavior:contain}.kplx-menu.open{display:block}' +
    '.kplx-menu ul{list-style:none!important;margin:0!important;padding:6px 0!important}' +
    '.kplx-menu li{display:block!important;margin:0!important;border-top:1px solid #eef1f5;position:relative}' +
    '.kplx-menu a{display:block!important;font-size:15px!important;line-height:1.3!important;padding:12px 56px 12px 16px!important;color:' + DARK + '!important;text-decoration:none!important;font-weight:600;background:none!important}' +
    '.kplx-menu a .sub-arrow{display:none!important}' +
    '.kplx-menu li ul{display:none!important;background:#f7f8fa;margin:0!important}.kplx-menu li.open>ul{display:block!important}' +
    '.kplx-menu li li a{padding-left:30px!important;font-weight:500}.kplx-menu li li li a{padding-left:44px!important}' +
    '.kplx-menu .kplx-sub{position:absolute;right:8px;top:6px;width:36px!important;height:34px!important;padding:0!important;margin:0!important;border:0!important;border-radius:8px!important;background:#eef1f5!important;color:' + DARK + '!important;font:700 15px system-ui!important;cursor:pointer;box-shadow:none!important}' +
    '.kplx-menu li.open>.kplx-sub{transform:rotate(180deg)}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  /* 21.12.2026: телефон в любом формате (+375 / 375 / 00375 / 80 / 8 / 0 / 9 цифр, скобки, пробелы, дефисы) -> +375XXXXXXXXX или null */
  function phone(v) {
    var d = String(v || '').replace(/\D/g, ''), r = '';
    if (/^00/.test(d)) d = d.slice(2);
    if (/^375/.test(d)) r = d.length === 13 && /^3750/.test(d) ? d.slice(4) : d.slice(3);
    else if (d.length === 11 && /^80/.test(d)) r = d.slice(2);
    else if (d.length === 10 && /^[80]/.test(d)) r = d.slice(1);
    else if (d.length === 9) r = d;
    return /^(25|29|33|44|1[5-7]|2[1-3])\d{7}$/.test(r) ? '+375' + r : null;
  }
  window.kplPhone = phone;
  /* поля «Телефон» во всех формах сайта (и на kandix, где своя копия скрипта форм): номер приводится к +375XXXXXXXXX
     при выходе из поля и по Enter — раньше, чем форма проверяет номер */
  function fixTel(e) {
    var t = e.target; if (!t || t.tagName !== 'INPUT' || t.type !== 'tel' || (e.type === 'keydown' && e.key !== 'Enter')) return;
    var p = phone(t.value); if (p && p !== t.value) { t.value = p; try { t.dispatchEvent(new Event('input', { bubbles: true })); } catch (x) {} }
  }
  window.addEventListener('focusout', fixTel, true); window.addEventListener('keydown', fixTel, true);
  function el(tag, attrs, html) { var e = document.createElement(tag); for (var k in attrs || {}) e.setAttribute(k, attrs[k]); if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function goal(n) { try { window.ym && ym(100574248, 'reachGoal', n); } catch (e) {} }

  /* ---------- полоса под шапкой ---------- */
  var bar = el('div', { 'class': 'kplx-bar' },
    '<div class="kplx-in">' +
    '<span class="kplx-lbl">🔎 Статус ремонта:</span>' +
    '<form class="kplx-f" autocomplete="off"><input type="text" inputmode="numeric" placeholder="№ договора (например 26-3100) или телефон" aria-label="Номер договора"><button class="kplx-btn" type="submit" aria-label="Узнать статус"><span class="kplx-gt">Узнать</span><svg class="kplx-go" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg></button></form>' +
    '<button class="kplx-btn o" type="button" data-kplx-book>📅 Онлайн-запись</button>' +
    '<div class="kplx-res" hidden></div></div>');
  /* плитки «Что мы ремонтируем?» — раньше клик обрабатывал премиум-плагин Elementor, в статической копии его JS нет,
     поэтому плитки были некликабельны (только курсор-«рука»). Делаем клик по плитке рабочим (23.12.2026, владелец) */
  function premiumLinks() {
    [].forEach.call(document.querySelectorAll('[data-premium-element-link][link]'), function (el) {
      var url = el.getAttribute('link'); if (!url || el.__kplxLinked) return;
      el.__kplxLinked = 1;
      el.addEventListener('click', function (e) {
        if (e.target.closest('a[href]:not([href="#"])')) return; /* настоящая ссылка внутри плитки — не мешаем ей */
        e.preventDefault();
        location.href = url;
      });
    });
  }
  function place() {
    var h = document.querySelector('header[data-elementor-type="header"]') || document.querySelector('header');
    var home = /^\/(index\.html)?$/.test(location.pathname); /* полоса статуса/записи — только на главной (22.12.2026, владелец) */
    if (home) { if (h && h.parentNode) h.parentNode.insertBefore(bar, h.nextSibling); else document.body.insertBefore(bar, document.body.firstChild); }
    premiumLinks();
    if (!KX) burger(h);
    if (KX) { logoHome(h); burger(h); fixGap(h); window.addEventListener('resize', function () { fixGap(h); }); }
    fitPh();
  }
  /* kandix.com: шапка заходит на первый блок страницы (отступ снизу −20px, у блока +20px). Полоса статуса встаёт между ними —
     без поправки она уезжала под шапку, а под ней оставалась белая полоса */
  function fixGap(h) {
    if (!h || bar.parentNode !== h.parentNode || window.scrollY > 5) return;
    var last = h.lastElementChild, m = last ? Math.max(0, -parseFloat(getComputedStyle(last).marginBottom) || 0) : 0;
    bar.style.marginTop = ''; bar.style.marginBottom = m ? -m + 'px' : '';
    /* полоса — сразу под шапкой: не под её «липкой» (fixed) строкой и без захода шапки на неё */
    var low = 0; [].forEach.call(h.querySelectorAll('.elementor-section'), function (x) { if (getComputedStyle(x).position === 'fixed') low = Math.max(low, x.getBoundingClientRect().bottom); });
    var shift = Math.max(m, low - bar.getBoundingClientRect().top, 0);
    bar.style.marginTop = shift ? shift + 'px' : '';
  }
  /* kandix: логотип KANDIX в шапке — ссылка на главную (в копии сайта он был просто текстом) */
  function logoHome(h) {
    if (!h) return;
    [].forEach.call(h.querySelectorAll('.elementor-widget'), function (w) {
      if (w.querySelector('a') || !/^kandix$/i.test(w.textContent.trim())) return;
      var box = w.querySelector('.elementor-widget-container') || w, a = el('a', { href: '/', 'aria-label': 'KANDIX — на главную', style: 'color:inherit!important;text-decoration:none!important;display:inline-block' });
      while (box.firstChild) a.appendChild(box.firstChild);
      box.appendChild(a);
    });
  }
  /* kepler.by: в шапке три отдельных меню («Ремонт техники», «Компьютерная помощь», «О нас») — собираем в один список, порядок как на kandix.by:
     Главная, разделы (Телефоны, Планшеты, Ноутбуки, Компьютеры, Гаджеты и приставки), Бытовая и офисная техника, Компьютерная помощь, Статьи, Цены, Контакты (О компании, Гарантия, Скидки, Отзывы, Реквизиты) */
  var CATS = /*MENU*/[]; // разделы подставляет tools/mirror.py из tools/extra_pages.py
  function keplerMenu(navs) {
    var out = el('ul'), top = {}, seen = {};
    function path(a) { return a ? a.pathname.replace(/\/+$/, '') + '/' : ''; }
    function link(url, name) { return el('li', {}, '<a href="' + esc(url) + '">' + esc(name) + '</a>'); }
    navs.forEach(function (w) {
      var ul = w.querySelector('ul.elementor-nav-menu') || w.querySelector('ul');
      [].forEach.call(ul ? ul.children : [], function (li) {
        var a = li.querySelector(':scope > a'), k = path(a);
        if (a && !seen[k]) { seen[k] = 1; top[/kompyuternaya-pomoshh/.test(k) ? 'help' : /o-nas/.test(k) ? 'about' : /^\/$|\/kepler\/$/.test(k) ? 'repair' : k] = li.cloneNode(true); }
      });
    });
    out.appendChild(link('/', 'Главная'));
    CATS.forEach(function (c) {
      var li = link(c[1], c[0]), u = el('ul'); c[2].forEach(function (x) { u.appendChild(link(x[1], x[0])); });
      if (c[2].length) li.appendChild(u); out.appendChild(li);
    });
    if (top.repair && CATS.length) { /* в «Ремонте техники» остаётся то, чего нет в разделах выше */
      [].forEach.call(top.repair.querySelectorAll('ul > li'), function (li) { var k = path(li.querySelector('a')); if (CATS.some(function (c) { return c[1] === k; })) li.remove(); });
      top.repair.querySelector('a').textContent = 'Бытовая и офисная техника';
    }
    if (top.repair) out.appendChild(top.repair);
    if (top.help) out.appendChild(top.help);
    var sub = top.about && top.about.querySelector('ul');
    if (sub) {
      var pick = function (re) { return [].filter.call(sub.children, function (li) { return re.test(path(li.querySelector('a'))); })[0]; };
      var art = pick(/vse-stati/), price = pick(/ceny-na-remont/), cont = pick(/kontakty/);
      if (art) { art.querySelector('a').textContent = 'Статьи'; out.appendChild(art); }
      if (price) out.appendChild(price);
      if (cont) { cont.remove(); cont.appendChild(sub); out.appendChild(cont); } else out.appendChild(top.about);
    } else if (top.about) out.appendChild(top.about);
    Object.keys(top).forEach(function (k) { if (!/^(help|repair|about)$/.test(k)) out.appendChild(top[k]); });
    return out;
  }
  /* kandix: меню сайта (Главная, Компьютерная помощь, Ремонт техники, Статьи, Цены, Контакты…) спрятано под ☰ справа в верхней строке шапки */
  function burger(h) {
    if (!h) return;
    var navs = [].slice.call(h.querySelectorAll('.elementor-widget-nav-menu')), ul;
    if (KX) { /* kandix: пункты из всех меню шапки, без повторов */
      var seen = {}; ul = document.createElement('ul');
      navs.forEach(function (w) {
        var src = w.querySelector('ul.elementor-nav-menu') || w.querySelector('ul'); if (!src) return;
        [].forEach.call(src.children, function (li) { var k = (li.firstElementChild || li).textContent.trim(); if (!k || seen[k]) return; seen[k] = 1; ul.appendChild(li.cloneNode(true)); });
      });
      if (!ul.children.length) return;
      if (/(^|\.)kandix\.by$/i.test(location.hostname)) { /* 22.12.2026: «Запчасти» — магазин shop.kandix.by */
        var shop = el('li', {}, '<a href="https://shop.kandix.by/">Запчасти</a>');
        var at = [].filter.call(ul.children, function (li) { return /^Ремонт техники/i.test(li.firstElementChild ? li.firstElementChild.textContent.trim() : ''); })[0];
        ul.insertBefore(shop, at ? at.nextSibling : null);
      }
    } else { if (!navs.length) return; ul = keplerMenu(navs); }
    var menu = el('nav', { 'class': 'kplx-menu', 'aria-label': 'Меню сайта' });
    [].forEach.call(ul.querySelectorAll('[id]'), function (x) { x.removeAttribute('id'); });
    [].forEach.call(ul.querySelectorAll('li'), function (li) {
      var sub = li.querySelector(':scope > ul'); if (!sub) return;
      var t = el('button', { 'class': 'kplx-sub', type: 'button', 'aria-label': 'Открыть подменю' }, '▾');
      t.onclick = function () { li.classList.toggle('open'); };
      li.insertBefore(t, sub);
    });
    menu.appendChild(ul);
    navs.forEach(function (w) {
      w.classList.add('kplx-navhide');
      var sec = w.closest('.elementor-section'); /* строка шапки, где было только меню (kandix.by), — тоже убрать, без пустой полосы */
      if (sec && !sec.querySelector('a[href^="tel:"]') && ![].some.call(sec.querySelectorAll('.elementor-widget'), function (x) { return !x.classList.contains('elementor-widget-nav-menu'); })) sec.classList.add('kplx-navhide');
    });
    document.body.appendChild(menu);
    var b = el('button', { 'class': 'kplx-burger', type: 'button', 'aria-label': 'Меню', 'aria-expanded': 'false' },
      '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>');
    if (!KX) [].forEach.call(h.querySelectorAll('.elementor-widget-icon'), function (w) { if (w.querySelector('.fa-bars')) w.classList.add('kplx-navhide'); }); /* старая ☰ на телефоне и планшете */
    var tel = [].filter.call(h.querySelectorAll('a[href^="tel:"]'), function (a) { return a.offsetParent; })[0];
    var host = tel && tel.closest('.elementor-container');
    if (host) { host.classList.add('kplx-host'); host.appendChild(b); } else { b.classList.add('fix'); document.body.appendChild(b); }
    /* шапка kandix «липкая» — меню открывается прямо под её видимой строкой, где бы ни была прокрутка */
    /* небольшой выпадающий список прямо под значком ☰, не на всю страницу (23.12.2026, владелец) */
    function pos() {
      var br = b.getBoundingClientRect(), t = Math.max(0, Math.round(br.bottom + 8)), right = Math.max(8, Math.round(innerWidth - br.right));
      menu.style.top = t + 'px'; menu.style.right = right + 'px';
      menu.style.maxHeight = Math.max(160, Math.min(innerHeight - t - 16, 520)) + 'px';
    }
    function set(on) { menu.classList.toggle('open', on); b.classList.toggle('on', on); b.setAttribute('aria-expanded', on); if (on) pos(); }
    b.onclick = function (e) { e.stopPropagation(); set(!menu.classList.contains('open')); };
    document.addEventListener('click', function (e) { if (menu.classList.contains('open') && !menu.contains(e.target) && e.target !== b) set(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
    window.addEventListener('resize', function () { if (menu.classList.contains('open')) pos(); });
    window.addEventListener('scroll', function () { if (menu.classList.contains('open')) pos(); }, { passive: true });
  }
  /* на телефоне подсказка в поле должна помещаться целиком: шрифт 14px, при нехватке места — меньше (не меньше 12px) */
  function fitPh() {
    var i = bar.querySelector('.kplx-f input');
    if (!window.matchMedia('(max-width:600px)').matches || !i.clientWidth) return;
    var cs = getComputedStyle(i), c = document.createElement('canvas').getContext('2d'), w = i.clientWidth - 18, f = 14;
    for (; f > 12; f -= 0.5) { c.font = f + 'px ' + cs.fontFamily; if (c.measureText(i.placeholder).width <= w) break; }
    i.style.setProperty('font-size', f + 'px', 'important');
  }
  window.addEventListener('resize', function () { fitPh(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { fitPh(); });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', place); else place();

  try { if (window.matchMedia('(max-width:600px)').matches) bar.querySelector('.kplx-f input').placeholder = 'Статус: № 26-3100 или телефон'; } catch (e) {}
  var res = bar.querySelector('.kplx-res');
  function show(html) { res.hidden = false; res.innerHTML = html; }
  bar.querySelector('form').addEventListener('submit', function (e) {
    e.preventDefault();
    var raw = this.querySelector('input').value.trim(), dg = raw.replace(/\D/g, '');
    if (dg.length < 4) { show('<span class="kplx-err">Введите номер договора (например 26-3100) или телефон</span>'); return; }
    var isPh = dg.length >= 9 || /^\+/.test(raw), ph = isPh ? phone(raw) || dg : '';
    var n = isPh ? '' : dg.length >= 6 ? dg.slice(0, 2) + '-' + dg.slice(2) : String(new Date().getFullYear()).slice(2) + '-' + dg;
    show(isPh ? 'Ищем ремонты по телефону…' : 'Ищем заказ ' + esc(n) + '…'); goal('status_check');
    var url = isPh ? CRM.replace('?n=', '?phone=') + encodeURIComponent(ph) : CRM + encodeURIComponent(n);
    fetch(url, { mode: 'cors' }).then(function (r) { return r.json().catch(function () { return { ok: false, reason: r.status }; }); })
      .then(function (j) {
        if (j && j.ok && j.list) return show((j.active ? '' : 'Ремонтов в работе нет. Последние: ') + j.list.map(function (x) { return 'Заказ <b>' + esc(x.n) + '</b>' + (x.device ? ' · ' + esc(x.device) : '') + (x.date ? ' · принят ' + esc(x.date) : '') + ' — <b>' + esc(x.status || '—') + '</b>'; }).join('<br>'));
        if (j && j.ok && isPh) return show('<span class="kplx-err">Не нашли ремонтов по этому телефону.</span>');
        if (j && j.reason === 'notfound' && isPh) return show('<span class="kplx-err">По этому телефону ремонтов не найдено. Попробуйте номер договора или позвоните: <a href="tel:+375293213333">8 (029) 321-33-33</a></span>');
        if (j && j.ok) return show('Заказ <b>' + esc(j.n) + '</b>' + (j.device ? ' · ' + esc(j.device) : '') + (j.date ? ' · принят ' + esc(j.date) : '') + ' — статус: <b>' + esc(j.status || '—') + '</b>');
        if (j && j.reason === 'notfound') return show('<span class="kplx-err">Заказ ' + esc(n) + ' не найден. Проверьте номер в договоре или позвоните: <a href="tel:+375293213333">8 (029) 321-33-33</a></span>');
        if (j && j.reason === 'limit') return show('<span class="kplx-err">Слишком много запросов. Попробуйте через несколько минут.</span>');
        show('<span class="kplx-err">Не удалось узнать статус. Позвоните: <a href="tel:+375293213333">8 (029) 321-33-33</a></span>');
      }, function () { show('<span class="kplx-err">Не удалось узнать статус. Позвоните: <a href="tel:+375293213333">8 (029) 321-33-33</a></span>'); });
  });

  /* ---------- онлайн-запись ---------- */
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function ymd(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function slots(day, mode) {
    if (CLOSED.indexOf(ymd(day)) >= 0) return [];
    var h = (mode === 'courier' && COURIER) || HOURS[day.getDay()], out = [], t = new Date(day), e = new Date(day), early = Date.now() + 60 * 60e3;
    t.setHours(+h[0].slice(0, 2), +h[0].slice(3), 0, 0); e.setHours(+h[1].slice(0, 2), +h[1].slice(3), 0, 0); e = new Date(e - 30 * 60e3);
    for (; t <= e; t = new Date(+t + 30 * 60e3)) out.push({ hm: pad(t.getHours()) + ':' + pad(t.getMinutes()), ok: +t >= early });
    return out;
  }
  function days(mode) { var out = [], d = new Date(); d.setHours(12, 0, 0, 0); for (var i = 0; out.length < 7 && i < 10; i++) { var x = new Date(+d + i * 864e5); if (slots(x, mode).some(function (s) { return s.ok; })) out.push(x); } return out; }

  function openBook() {
    goal('book_open');
    var S = { mode: 'self', day: null, hm: null, type: '' };
    var ov = el('div', { 'class': 'kplx-ov' });
    var m = el('div', { 'class': 'kplx-m', role: 'dialog', 'aria-label': 'Онлайн-запись' });
    ov.appendChild(m); document.body.appendChild(ov);
    function close() { ov.remove(); }
    ov.addEventListener('click', function (e) { if (e.target === ov) close(); });
    function dayBtns() { return days(S.mode).map(function (d, i) { return '<button type="button" data-v="' + ymd(d) + '"' + (S.day === ymd(d) ? ' class="on"' : '') + '>' + (i === 0 && ymd(d) === ymd(new Date()) ? 'Сегодня' : WD[d.getDay()]) + ' ' + pad(d.getDate()) + '.' + pad(d.getMonth() + 1) + '</button>'; }).join(''); }
    m.innerHTML = '<div class="kplx-hd"><h3>📅 Онлайн-запись</h3><button class="kplx-x" type="button" aria-label="Закрыть">×</button></div>' +
      '<label>Что ремонтируем</label><div class="kplx-chips" data-k="type">' + TYPES.map(function (t) { return '<button type="button" data-v="' + esc(t) + '">' + esc(t) + '</button>'; }).join('') + '</div>' +
      '<label for="kplx-prob">Что случилось</label><textarea id="kplx-prob" rows="2" placeholder="например: не включается, разбит экран"></textarea>' +
      '<label>Как передадите технику</label><div class="kplx-chips" data-k="mode"><button type="button" data-v="self" class="on">Привезу сам</button><button type="button" data-v="courier">Нужен курьер</button></div>' +
      '<div data-adr hidden><label for="kplx-adr">Адрес, откуда забрать</label><input id="kplx-adr" placeholder="например: ул. Советская, 10, кв. 5"></div>' +
      '<label data-when-lbl>День</label><div class="kplx-chips" data-k="day">' + dayBtns() + '</div>' +
      '<label>Время</label><div class="kplx-chips" data-k="hm"><span style="color:#888;font-size:14px">сначала выберите день</span></div>' +
      '<label for="kplx-nm">Имя</label><input id="kplx-nm" autocomplete="name" placeholder="например: Анна">' +
      '<label for="kplx-tel">Телефон</label><input id="kplx-tel" type="tel" autocomplete="tel" placeholder="+375 (29) 123-45-67">' +
      '<div class="kplx-msg" data-msg></div>' +
      '<div class="kplx-row"><button class="kplx-btn" type="button" data-send>Записаться</button></div>';
    m.querySelector('.kplx-x').onclick = close;
    function chips(k) { return m.querySelector('[data-k="' + k + '"]'); }
    function drawHm() {
      var box = chips('hm'); if (!S.day) return;
      var d = new Date(S.day + 'T12:00:00');
      box.innerHTML = slots(d, S.mode).map(function (s) { return '<button type="button" data-v="' + s.hm + '"' + (s.ok ? '' : ' disabled') + (S.hm === s.hm ? ' class="on"' : '') + '>' + s.hm + '</button>'; }).join('');
    }
    function redraw() { /* у курьера и у сервиса разные часы: пересчитать дни и время */
      var ds = days(S.mode).map(ymd);
      if (S.day && ds.indexOf(S.day) < 0) S.day = S.hm = null;
      if (S.day && S.hm && !slots(new Date(S.day + 'T12:00:00'), S.mode).some(function (s) { return s.ok && s.hm === S.hm; })) S.hm = null;
      chips('day').innerHTML = dayBtns();
      if (S.day) drawHm(); else chips('hm').innerHTML = '<span style="color:#888;font-size:14px">сначала выберите день</span>';
    }
    m.addEventListener('click', function (e) {
      var b = e.target.closest('.kplx-chips button'); if (!b || b.disabled) return;
      var k = b.parentNode.getAttribute('data-k'), v = b.getAttribute('data-v');
      b.parentNode.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); });
      if (k === 'type') S.type = v;
      if (k === 'mode') { S.mode = v; m.querySelector('[data-adr]').hidden = v !== 'courier'; m.querySelector('[data-when-lbl]').textContent = v === 'courier' ? 'Когда забрать (день)' : 'День'; redraw(); }
      if (k === 'day') { S.day = v; S.hm = null; drawHm(); }
      if (k === 'hm') S.hm = v;
    });
    var msg = m.querySelector('[data-msg]');
    function err(t) { msg.className = 'kplx-msg kplx-err'; msg.innerHTML = t; }
    m.querySelector('[data-send]').onclick = function () {
      var btn = this, tel = m.querySelector('#kplx-tel').value, ph = phone(tel);
      var prob = m.querySelector('#kplx-prob').value.trim(), adr = m.querySelector('#kplx-adr').value.trim(), nm = m.querySelector('#kplx-nm').value.trim();
      if (!S.type) return err('Выберите, что ремонтируем.');
      if (S.mode === 'courier' && !adr) return err('Укажите адрес, откуда забрать технику.');
      if (!S.day || !S.hm) return err('Выберите день и время.');
      if (!ph) return err('Укажите белорусский номер телефона, например +375 29 123-45-67. Или напишите нам в <a href="https://t.me/+375293213333" target="_blank" rel="noopener">Telegram</a>.');
      var lines = ['Техника: ' + S.type, prob ? 'Неисправность: ' + prob : '', 'Способ: ' + (S.mode === 'courier' ? 'Курьер' : 'Привезу сам'), S.mode === 'courier' ? 'Адрес: ' + adr : '',
                   'Дата и время: ' + S.day + ' ' + S.hm, nm ? 'Имя: ' + nm : '', 'Телефон: ' + ph, 'Страница: ' + location.href].filter(Boolean);
      var text = '📝 Заявка с сайта («Онлайн-запись»)\n' + lines.join('\n');
      var sid = (Math.random().toString(36) + Math.random().toString(36) + Date.now().toString(36)).replace(/[^a-z0-9]/g, '').slice(0, 24);
      btn.disabled = true; msg.className = 'kplx-msg'; msg.textContent = 'Отправляем…';
      var check = window.Antibot ? window.Antibot.token() : Promise.resolve('');
      check.then(function (ct) {
        var hd = { 'Content-Type': 'application/json' }; if (ct) hd['X-Turnstile-Token'] = ct;
        return fetch(API, { method: 'POST', headers: hd, body: JSON.stringify({ sid: sid, text: text }) }).then(function (r) {
          if (r.status === 400) throw new Error('phone'); if (!r.ok) throw new Error(r.status);
          goal('book_sent');
          var d = new Date(S.day + 'T12:00:00');
          m.innerHTML = '<div class="kplx-hd"><h3>✅ Вы записаны</h3><button class="kplx-x" type="button" aria-label="Закрыть">×</button></div><p>' +
            (S.mode === 'courier' ? 'Курьер заберёт технику ' : 'Ждём вас ') + WD[d.getDay()] + ' ' + pad(d.getDate()) + '.' + pad(d.getMonth() + 1) + ' в ' + S.hm +
            (S.mode === 'courier' ? ' по адресу: ' + esc(adr) + '.' : ' по адресу: г. Гомель, ул. Рогачёвская, 13.') +
            '</p><p>Мы позвоним, чтобы подтвердить. Телефон сервиса: <a href="tel:+375293213333">8 (029) 321-33-33</a>.</p><div class="kplx-row"><button class="kplx-btn" type="button">Хорошо</button></div>';
          m.querySelector('.kplx-x').onclick = close; m.querySelector('.kplx-row .kplx-btn').onclick = close;
        });
      }).catch(function (e) {
        btn.disabled = false;
        if (e && e.message === 'phone') return err('Мы не сможем позвонить на этот номер. Укажите белорусский номер или напишите нам в <a href="https://t.me/+375293213333" target="_blank" rel="noopener">Telegram</a>.');
        if (e && e.message === 'captcha_cancel') return err('Проверка отменена — запись не отправлена.');
        err('Не удалось отправить. Позвоните нам: <a href="tel:+375293213333">8 (029) 321-33-33</a>');
      });
    };
  }
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('[data-kplx-book], a[href="#online-zapis"]'); if (b) { e.preventDefault(); openBook(); } });
  if (location.hash === '#online-zapis') setTimeout(openBook, 300);
  window.kplBook = openBook;
})();
