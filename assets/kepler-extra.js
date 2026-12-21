/* kepler.by — статус ремонта по номеру договора и онлайн-запись (21.12.2026, v1).
   Полоса под шапкой на каждой странице: «Статус ремонта: номер договора, например 26-3100» + кнопка «Онлайн-запись».
   Статус — из CRM: https://crm.kepler.by/api/public/web-status?n=26-3100 (без сумм и личных данных).
   Онлайн-запись — окно: техника, неисправность, привезу сам / курьер (+ адрес), день и время, имя, телефон.
   Отправка — тем же путём, что формы сайта (kepler-forms.js): «📝 Заявка с сайта («Онлайн-запись»)…» → бот → заявка в CRM
   + событие в Google Календаре (сам — задача, курьер — «Доставка IN»). Часы — как у бота (booking.py). */
(function () {
  if (window.__kplExtra) return; window.__kplExtra = 1;
  var CRM = 'https://crm.kepler.by/api/public/web-status?n=';
  var API = '/?rest_route=/kpl/v1/send';
  var GREEN = '#0a9e2a', DARK = '#1f2230';
  var HOURS = { 0: ['10:00', '16:00'], 1: ['10:00', '18:30'], 2: ['10:00', '18:30'], 3: ['10:00', '18:30'], 4: ['10:00', '18:30'], 5: ['10:00', '18:30'], 6: ['10:00', '16:00'] }; // 0 — воскресенье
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
    '.kplx-go{display:none}' +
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
    '.kplx-bar{display:none}.kplx-bar.open{display:block;box-shadow:0 6px 14px rgba(0,0,0,.08)}' +
    '.kplx-burger{display:inline-flex!important;align-items:center;justify-content:center;width:40px!important;height:40px!important;padding:0!important;margin:0 0 0 10px!important;border:1px solid ' + DARK + '!important;border-radius:8px!important;background:#fff!important;color:' + DARK + '!important;cursor:pointer;vertical-align:middle}' +
    '.kplx-burger.on{background:' + DARK + '!important;color:#fff!important}' +
    '.kplx-burger-fix{position:fixed;top:10px;right:10px;z-index:9998}' +
    '.kplx-burger-abs{position:absolute!important;right:16px;top:50%;transform:translateY(-50%);z-index:5;margin:0!important;width:auto!important;height:30px!important;padding:0 10px!important;gap:6px;background:transparent!important;color:#fff!important;border:1px solid rgba(255,255,255,.45)!important;font:600 13px Montserrat,system-ui,sans-serif!important}' +
    '.kplx-burger-abs.on{background:#fff!important;color:' + DARK + '!important}' +
    '@media(max-width:1024px){.kplx-burger-abs{display:none!important}}' +
    '.kplx-go{display:none!important}' +
    '.kplx-pop{border:0;background:transparent;margin:0}.kplx-pop .kplx-in{flex-direction:column;align-items:stretch;padding:48px 16px 6px;gap:8px}' +
    '.kplx-pop .kplx-lbl{display:block!important;text-align:left}.kplx-pop .kplx-f{flex:1 1 auto}.kplx-pop .kplx-f input{flex:1;width:auto!important;max-width:none!important;min-width:0}.kplx-pop .kplx-btn.o{width:100%}.kplx-pop .kplx-res{text-align:left}' +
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
    '.kplx-f input{height:38px!important;width:100%!important;min-width:0;font-size:13px!important;padding:0 9px!important}.kplx-res{font-size:13px}.kplx-f .kplx-btn{width:46px!important;padding:0!important;display:flex!important;align-items:center;justify-content:center}.kplx-gt{display:none}.kplx-go{display:block!important}'+
    '.kplx-ov{padding:10px 8px}.kplx-m{padding:14px 14px 16px;font-size:14px}.kplx-m h3{font-size:17px!important}.kplx-m label{margin:8px 0 3px;font-size:13px}.kplx-m .kplx-chips button{padding:5px 8px!important;font-size:13px!important}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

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
  /* 21.12.2026 (владелец): полоса спрятана под меню «три полоски» (☰): на компьютере — своя кнопка ☰ рядом с «Заказать услугу»,
     на телефоне — кнопка ☰ темы (меню сайта) открывает и полосу. Ссылка #status открывает полосу. */
  var BURGER = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
  var burger = null;
  function toggle(on) {
    var v = on == null ? !bar.classList.contains('open') : !!on; bar.classList.toggle('open', v);
    if (burger) { burger.classList.toggle('on', v); burger.setAttribute('aria-expanded', v ? 'true' : 'false'); }
    if (v) { var i = bar.querySelector('.kplx-f input'); if (i && window.innerWidth > 600) setTimeout(function () { try { i.focus(); } catch (e) {} }, 50); }
  }
  window.kplStatus = function () { toggle(true); try { bar.scrollIntoView({ block: 'nearest' }); } catch (e) {} };
  function place() {
    var h = document.querySelector('header[data-elementor-type="header"]') || document.querySelector('header');
    if (h && h.parentNode) h.parentNode.insertBefore(bar, h.nextSibling); else document.body.insertBefore(bar, document.body.firstChild);
    burger = el('button', { 'class': 'kplx-burger', type: 'button', 'aria-label': 'Меню: статус ремонта и онлайн-запись', 'aria-expanded': 'false', title: 'Статус ремонта и онлайн-запись' }, BURGER);
    burger.addEventListener('click', function () { toggle(); });
    /* кнопка ☰ — справа в строке шапки с меню (в поле справа от «Заказать услугу»), не сдвигая кнопки темы */
    /* в тёмной верхней строке шапки (адрес, почта…), справа — там свободно */
    var w = h && (h.querySelector('.elementor-widget-icon-list') || h.querySelector('.elementor-widget'));
    var row = null; for (var x = w; x && x !== h; x = x.parentElement) { var rc = x.getBoundingClientRect(); if (rc.width > window.innerWidth * 0.8 && rc.height < 70) { row = x; break; } }
    burger.innerHTML = BURGER + '<span class="kplx-bl">Статус ремонта · запись</span>';
    if (row) { if (getComputedStyle(row).position === 'static') row.style.position = 'relative'; burger.classList.add('kplx-burger-abs'); row.appendChild(burger); }
    else { burger.classList.add('kplx-burger-fix'); document.body.appendChild(burger); }
    /* телефон: ☰ темы открывает и полосу */
    if (h) [].forEach.call(h.querySelectorAll('.elementor-menu-toggle'), function (t) { t.addEventListener('click', function () { setTimeout(function () { toggle(t.classList.contains('elementor-active') || t.getAttribute('aria-expanded') === 'true'); }, 30); }); });
    if (location.hash === '#status') window.kplStatus();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', place); else place();

  try { if (window.matchMedia('(max-width:600px)').matches) bar.querySelector('.kplx-f input').placeholder = 'Статус ремонта: № договора или телефон'; } catch (e) {}
  function wire(root) {
  var res = root.querySelector('.kplx-res');
  function show(html) { res.hidden = false; res.innerHTML = html; }
  root.querySelector('form').addEventListener('submit', function (e) {
    e.preventDefault();
    var raw = this.querySelector('input').value.trim(), dg = raw.replace(/\D/g, '');
    if (dg.length < 4) { show('<span class="kplx-err">Введите номер договора (например 26-3100) или телефон</span>'); return; }
    var isPh = dg.length >= 9 || /^\+/.test(raw), ph = isPh ? (window.kplByPhone ? window.kplByPhone(raw) : null) || dg : '';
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
  }
  wire(bar);
  /* телефон: меню сайта (☰ — всплывающее окно темы) — сверху статус ремонта и онлайн-запись */
  function popupAdd() {
    [].forEach.call(document.querySelectorAll('.elementor-popup-modal'), function (pm) {
      if (pm.querySelector('.kplx-pop') || pm.offsetParent === null && getComputedStyle(pm).display === 'none') return;
      var box = pm.querySelector('.dialog-message, .dialog-widget-content') || pm; var d = el('div', { 'class': 'kplx-bar open kplx-pop' }, bar.innerHTML);
      d.querySelector('.kplx-res').hidden = true; d.querySelector('.kplx-res').innerHTML = ''; d.querySelector('.kplx-f input').value = '';
      box.insertBefore(d, box.firstChild); wire(d);
    });
  }
  document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('header .elementor-element-66ad842, header .elementor-widget-icon a[href*="elementor-action"]')) { setTimeout(popupAdd, 250); setTimeout(popupAdd, 700); } }, true);
  try { if (window.jQuery) jQuery(document).on('elementor/popup/show', function () { setTimeout(popupAdd, 50); }); } catch (e) {}

  /* ---------- онлайн-запись ---------- */
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function ymd(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function slots(day) {
    var h = HOURS[day.getDay()], out = [], t = new Date(day), e = new Date(day), early = Date.now() + 60 * 60e3;
    t.setHours(+h[0].slice(0, 2), +h[0].slice(3), 0, 0); e.setHours(+h[1].slice(0, 2), +h[1].slice(3), 0, 0); e = new Date(e - 30 * 60e3);
    for (; t <= e; t = new Date(+t + 30 * 60e3)) out.push({ hm: pad(t.getHours()) + ':' + pad(t.getMinutes()), ok: +t >= early });
    return out;
  }
  function days() { var out = [], d = new Date(); d.setHours(12, 0, 0, 0); for (var i = 0; out.length < 7 && i < 10; i++) { var x = new Date(+d + i * 864e5); if (slots(x).some(function (s) { return s.ok; })) out.push(x); } return out; }

  function openBook() {
    goal('book_open');
    var S = { mode: 'self', day: null, hm: null, type: '' };
    var ov = el('div', { 'class': 'kplx-ov' });
    var m = el('div', { 'class': 'kplx-m', role: 'dialog', 'aria-label': 'Онлайн-запись' });
    ov.appendChild(m); document.body.appendChild(ov);
    function close() { ov.remove(); }
    ov.addEventListener('click', function (e) { if (e.target === ov) close(); });
    var ds = days();
    m.innerHTML = '<div class="kplx-hd"><h3>📅 Онлайн-запись</h3><button class="kplx-x" type="button" aria-label="Закрыть">×</button></div>' +
      '<label>Что ремонтируем</label><div class="kplx-chips" data-k="type">' + TYPES.map(function (t) { return '<button type="button" data-v="' + esc(t) + '">' + esc(t) + '</button>'; }).join('') + '</div>' +
      '<label for="kplx-prob">Что случилось</label><textarea id="kplx-prob" rows="2" placeholder="например: не включается, разбит экран"></textarea>' +
      '<label>Как передадите технику</label><div class="kplx-chips" data-k="mode"><button type="button" data-v="self" class="on">Привезу сам</button><button type="button" data-v="courier">Нужен курьер</button></div>' +
      '<div data-adr hidden><label for="kplx-adr">Адрес, откуда забрать</label><input id="kplx-adr" placeholder="улица, дом, квартира"></div>' +
      '<label data-when-lbl>День</label><div class="kplx-chips" data-k="day">' + ds.map(function (d, i) { return '<button type="button" data-v="' + ymd(d) + '">' + (i === 0 && ymd(d) === ymd(new Date()) ? 'Сегодня' : WD[d.getDay()]) + ' ' + pad(d.getDate()) + '.' + pad(d.getMonth() + 1) + '</button>'; }).join('') + '</div>' +
      '<label>Время</label><div class="kplx-chips" data-k="hm"><span style="color:#888;font-size:14px">сначала выберите день</span></div>' +
      '<label for="kplx-nm">Имя</label><input id="kplx-nm" autocomplete="name">' +
      '<label for="kplx-tel">Телефон</label><input id="kplx-tel" type="tel" autocomplete="tel" placeholder="+375 (29) 123-45-67">' +
      '<div class="kplx-msg" data-msg></div>' +
      '<div class="kplx-row"><button class="kplx-btn" type="button" data-send>Записаться</button></div>';
    m.querySelector('.kplx-x').onclick = close;
    function chips(k) { return m.querySelector('[data-k="' + k + '"]'); }
    function drawHm() {
      var box = chips('hm'); if (!S.day) return;
      var d = new Date(S.day + 'T12:00:00');
      box.innerHTML = slots(d).map(function (s) { return '<button type="button" data-v="' + s.hm + '"' + (s.ok ? '' : ' disabled') + (S.hm === s.hm ? ' class="on"' : '') + '>' + s.hm + '</button>'; }).join('');
    }
    m.addEventListener('click', function (e) {
      var b = e.target.closest('.kplx-chips button'); if (!b || b.disabled) return;
      var k = b.parentNode.getAttribute('data-k'), v = b.getAttribute('data-v');
      b.parentNode.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); });
      if (k === 'type') S.type = v;
      if (k === 'mode') { S.mode = v; m.querySelector('[data-adr]').hidden = v !== 'courier'; m.querySelector('[data-when-lbl]').textContent = v === 'courier' ? 'Когда забрать (день)' : 'День'; }
      if (k === 'day') { S.day = v; S.hm = null; drawHm(); }
      if (k === 'hm') S.hm = v;
    });
    var msg = m.querySelector('[data-msg]');
    function err(t) { msg.className = 'kplx-msg kplx-err'; msg.innerHTML = t; }
    m.querySelector('[data-send]').onclick = function () {
      var btn = this, tel = m.querySelector('#kplx-tel').value, ph = window.kplByPhone ? window.kplByPhone(tel) : (tel.replace(/\D/g, '').length >= 9 ? tel : null);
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
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('[data-kplx-book], a[href="#online-zapis"]'); if (b) { e.preventDefault(); openBook(); } var s2 = e.target.closest && e.target.closest('a[href="#status"]'); if (s2) { e.preventDefault(); window.kplStatus(); } });
  if (location.hash === '#online-zapis') setTimeout(openBook, 300);
  window.kplBook = openBook;
})();
