/* antibot — ОБЩИЙ для abisto.by, desilvo.by, kepler.by (03.12.2026, ЗАМ). Один и тот же блок на всех сайтах.
   Cloudflare Turnstile (аккаунт primerakc), у каждого сайта свой виджет и ключ: abisto-vhod, desilvo-vhod, kepler-zayavki — ключ выбирается по адресу сайта.
   window.Antibot.token() — окно «Проверка, что вы не робот», возвращает токен.
   Вход Supabase (письма и коды входа, регистрация, сброс пароля) защищается автоматически: токен уходит как captchaToken.
   Нужен https://challenges.cloudflare.com в CSP (script-src, frame-src). Чтобы отключить — удалить этот блок. */
(function(){try{
  if(window.Antibot)return;
  var KEYS={"abisto.by":"0x4AAAAAAGd9vNIbAqrGE_V6","desilvo.by":"0x4AAAAAAGeAQ-_j-b5CbPJj","kepler.by":"0x4AAAAAAGeAY8V02OSyeGqv"};
  var SITEKEY=KEYS[location.hostname.replace(/^www\./,"")]||KEYS["abisto.by"], apiP=null;
  function loadApi(){
    if(window.turnstile)return Promise.resolve();
    if(apiP)return apiP;
    apiP=new Promise(function(res,rej){var s=document.createElement("script");s.src="https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";s.async=true;s.onload=function(){res()};s.onerror=function(){apiP=null;rej(new Error("captcha_load"))};document.head.appendChild(s)});
    return apiP;
  }
  function token(){return loadApi().then(function(){return new Promise(function(res,rej){
    var ov=document.createElement("div");
    ov.setAttribute("style","position:fixed;inset:0;z-index:2147483000;background:rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center;padding:16px");
    var box=document.createElement("div");
    box.setAttribute("style","background:#fff;color:#222;border-radius:12px;padding:20px;max-width:360px;width:100%;text-align:center;font:15px/1.4 system-ui,sans-serif;box-shadow:0 10px 30px rgba(0,0,0,.25)");
    box.innerHTML='<div style="margin-bottom:12px;font-weight:600">Проверка, что вы не робот</div><div class="ts-slot" style="display:flex;justify-content:center;min-height:65px"></div><button type="button" style="margin-top:12px;background:none;border:0;color:#0098cc;cursor:pointer;font:inherit">Отмена</button>';
    ov.appendChild(box);document.body.appendChild(ov);
    var done=false,wid=null;
    function close(){try{if(wid!=null)window.turnstile.remove(wid)}catch(e){}ov.remove()}
    box.querySelector("button").onclick=function(){if(done)return;done=true;close();rej(new Error("captcha_cancel"))};
    wid=window.turnstile.render(box.querySelector(".ts-slot"),{sitekey:SITEKEY,language:"ru",
      callback:function(t){if(done)return;done=true;close();res(t)},
      "error-callback":function(){if(done)return;done=true;close();rej(new Error("captcha_error"))}});
  })})}
  function fail(e){var m=(e&&e.message==="captcha_cancel")?"Проверка отменена — ничего не отправлено.":"Не удалось пройти проверку «не робот». Обновите страницу и попробуйте ещё раз.";
    return {data:{user:null,session:null},error:{message:m,name:"CaptchaError",status:400}}}
  function wrapAuth(a){
    if(!a||a.__antibot)return;
    ["signInWithOtp","signUp","signInWithPassword"].forEach(function(n){
      if(typeof a[n]!=="function")return;var f=a[n].bind(a);
      a[n]=function(p){return token().then(function(t){p=Object.assign({},p);p.options=Object.assign({},p.options,{captchaToken:t});return f(p)},fail)};
    });
    if(typeof a.resetPasswordForEmail==="function"){var rp=a.resetPasswordForEmail.bind(a);
      a.resetPasswordForEmail=function(em,o){return token().then(function(t){return rp(em,Object.assign({},o,{captchaToken:t}))},fail)};}
    a.__antibot=1;
  }
  function patchLib(lib){
    if(!lib||lib.__antibot||typeof lib.createClient!=="function")return false;
    var orig=lib.createClient;
    lib.createClient=function(){var c=orig.apply(this,arguments);try{wrapAuth(c.auth)}catch(e){}return c};
    lib.__antibot=1;return true;
  }
  window.Antibot={siteKey:SITEKEY,token:token};
  if(!patchLib(window.supabase)){
    var real=window.supabase;
    try{Object.defineProperty(window,"supabase",{configurable:true,enumerable:true,
      get:function(){if(real&&!real.__antibot)patchLib(real);return real},
      set:function(v){real=v}})}catch(e){}
  }
}catch(e){}})();

/* Формы Elementor на статической копии kepler.by. v3 (06.12.2026): телефон — только белорусские номера.
   Вид и поля — как в WordPress; отправка — в тот же канал, что и онлайн-чат:
   заявка уходит боту, бот пересылает операторам в Telegram. */
(function () {
  var API = '/?rest_route=/kpl/v1/send';
  var YM = 100574248;

  function goal(n) { try { window.ym && ym(YM, 'reachGoal', n); } catch (e) {} }

  function label(f, el) {
    if (el.type === 'tel') return 'Телефон';
    var l = el.id && f.querySelector('label[for="' + el.id + '"]');
    var t = (l && l.textContent) || el.getAttribute('aria-label') || el.getAttribute('placeholder') || el.name || '';
    return t.replace(/\s+/g, ' ').trim().replace(/:$/, '');
  }

  function message(f, ok, text) {
    var old = f.querySelector('.elementor-message'); if (old) old.remove();
    var m = document.createElement('div');
    m.className = 'elementor-message ' + (ok ? 'elementor-message-success' : 'elementor-message-danger');
    m.setAttribute('role', 'alert');
    m.textContent = text;
    f.appendChild(m);
  }

  // Телефон — только белорусские номера (06.12.2026, Nout-5): +375 / 375 / 80, коды 25, 29, 33, 44 и городские (15x, 16x, 17, 21x, 22x, 23x).
  // Номер приводится к виду +375XXXXXXXXX. То же правило — на сервере (kpl-chat, ответ 400 code=phone).
  var TG = 'https://t.me/+375293213333', VB = 'viber://chat?number=%2B375293213333';
  function byPhone(v) {
    var d = String(v || '').replace(/\D/g, ''), r = '';
    if (/^00/.test(d)) d = d.slice(2); // 21.12.2026: любой формат — +375 / 375 / 00375 / 80 / 8 / 0 / 9 цифр, (029), пробелы, дефисы
    if (/^375/.test(d)) r = d.length === 13 && /^3750/.test(d) ? d.slice(4) : d.slice(3);
    else if (d.length === 11 && /^80/.test(d)) r = d.slice(2);
    else if (d.length === 10 && /^[80]/.test(d)) r = d.slice(1);
    else if (d.length === 9) r = d;
    return /^(25|29|33|44|1[5-7]|2[1-3])\d{7}$/.test(r) ? '+375' + r : null;
  }
  window.kplByPhone = byPhone;

  function phoneErr(el, on) {
    var box = (el.closest && el.closest('.elementor-field-group')) || el.parentNode;
    var m = box.querySelector('.kpl-phone-err');
    if (!on) { if (m) m.remove(); el.removeAttribute('aria-invalid'); return; }
    el.setAttribute('aria-invalid', 'true');
    var fm = el.form && el.form.querySelector('.elementor-message'); if (fm) fm.remove();
    if (m) return;
    var a = 'target="_blank" rel="noopener" style="color:inherit;text-decoration:underline"';
    m = document.createElement('div');
    m.className = 'kpl-phone-err';
    m.setAttribute('role', 'alert');
    m.setAttribute('style', 'color:#d32f2f;font-size:14px;line-height:1.35;margin-top:6px;width:100%;flex-basis:100%;text-align:left');
    m.innerHTML = 'Мы не сможем позвонить на этот номер. Напишите нам в <a href="' + TG + '" ' + a + '>Telegram</a> или <a href="' + VB + '" ' + a + '>Viber</a>';
    box.appendChild(m);
  }

  function isFormTel(el) { return el && el.type === 'tel' && el.closest && el.closest('form.elementor-form'); }
  // при выходе из поля: ошибка, если номер введён и он не белорусский (пустое поле — только при отправке)
  document.addEventListener('focusout', function (e) {
    var el = e.target; if (!isFormTel(el)) return;
    var d = el.value.replace(/\D/g, '');
    phoneErr(el, d.length > 3 && !byPhone(el.value));
  }, true);
  // ошибка пропадает, как только номер исправлен
  document.addEventListener('input', function (e) {
    var el = e.target; if (isFormTel(el) && byPhone(el.value)) phoneErr(el, false);
  }, true);

  document.addEventListener('submit', function (e) {
    var f = e.target;
    if (!f || !f.matches || !f.matches('form.elementor-form')) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    if (f.reportValidity && !f.reportValidity()) return;
    var badTel = null;
    f.querySelectorAll('input[type=tel]').forEach(function (t) {
      var ok = !!byPhone(t.value); phoneErr(t, !ok); if (!ok && !badTel) badTel = t;
    });
    if (badTel) { try { badTel.focus(); } catch (er) {} return; }
    var lines = [];
    f.querySelectorAll('input, select, textarea').forEach(function (el) {
      if (el.type === 'hidden' || el.type === 'submit' || el.type === 'button' || !el.name) return;
      if ((el.type === 'checkbox' || el.type === 'radio') && !el.checked) return;
      var v = (el.value || '').trim(); if (!v) return;
      if (el.tagName === 'SELECT' && el.selectedIndex === 0 && v === label(f, el)) return;
      if (el.type === 'tel') v = byPhone(v) || v;
      lines.push(label(f, el) + ': ' + v);
    });
    var btn = f.querySelector('[type=submit]');
    f.classList.add('elementor-form-waiting'); if (btn) btn.disabled = true;
    var sid = (Math.random().toString(36) + Math.random().toString(36) + Date.now().toString(36)).replace(/[^a-z0-9]/g, '').slice(0, 24);
    var fname = f.getAttribute('name') || '';
    if (fname.indexOf('@') >= 0) fname = '';  // в некоторых формах WordPress вместо названия стоит почта
    var text = '📝 Заявка с сайта' + (fname ? ' («' + fname + '»)' : '') + '\n' +
               lines.join('\n') + '\nСтраница: ' + location.href;
    // antibot: перед отправкой — проверка «не робот» (общий блок выше); токен уходит заголовком X-Turnstile-Token
    var check = window.Antibot ? window.Antibot.token() : Promise.resolve('');
    check.then(function (ct) {
      var hd = { 'Content-Type': 'application/json' }; if (ct) hd['X-Turnstile-Token'] = ct;
      return fetch(API, { method: 'POST', headers: hd, body: JSON.stringify({ sid: sid, text: text }) })
        .then(function (r) {
          if (r.status === 400) return r.json().catch(function () { return {}; }).then(function (j) {
            if (j && j.code === 'phone') { var t = f.querySelector('input[type=tel]'); if (t) phoneErr(t, true); throw new Error('phone'); }
            throw new Error(400);
          });
          if (!r.ok) throw new Error(r.status);
          message(f, true, 'Спасибо! Заявка принята — скоро перезвоним.'); f.reset(); goal('form_sent'); })
        .catch(function (er) {
          if (er && er.message === 'phone') return;
          message(f, false, 'Не удалось отправить. Позвоните нам: +375 (29) 321-33-33'); });
    }, function (er) {
      message(f, false, (er && er.message === 'captcha_cancel') ? 'Проверка отменена — заявка не отправлена.' : 'Не удалось пройти проверку «не робот». Позвоните нам: +375 (29) 321-33-33');
    })
      .then(function () { f.classList.remove('elementor-form-waiting'); if (btn) btn.disabled = false; });
  }, true);
})();
