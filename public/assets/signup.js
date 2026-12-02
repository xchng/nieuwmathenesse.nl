/* "Stay informed" form -> n8n webhook -> Turnstile check -> Brevo double opt-in.
   Cloudflare Turnstile is only loaded once someone starts using the form. */
(function () {
  var form = document.querySelector('.su-form');
  if (!form || !window.fetch) return;
  var SITEKEY = '0x4AAAAAAGcyRzduo2SjczNm';
  var msg = form.querySelector('.su-msg');
  var btn = form.querySelector('button[type="submit"]');
  var slot = form.querySelector('.ts-slot');
  var started = Date.now();
  var token = '';
  var widgetId = null;
  var loading = false;

  function say(text, kind) {
    msg.textContent = text;
    msg.className = 'su-msg' + (kind ? ' is-' + kind : '');
  }

  window.nmTurnstileReady = function () {
    if (!window.turnstile || widgetId !== null) return;
    widgetId = window.turnstile.render(slot, {
      sitekey: SITEKEY,
      language: form.dataset.lang === 'en' ? 'en' : 'nl',
      theme: 'light',
      size: 'flexible',
      appearance: 'interaction-only',
      callback: function (t) { token = t; },
      'expired-callback': function () { token = ''; },
      'error-callback': function () { token = ''; }
    });
  };
  function loadTurnstile() {
    if (loading) return;
    loading = true;
    var s = document.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=nmTurnstileReady';
    s.async = true; s.defer = true;
    document.head.appendChild(s);
  }
  form.addEventListener('focusin', loadTurnstile);
  form.addEventListener('pointerdown', loadTurnstile);

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    loadTurnstile();
    var email = form.email.value.trim();
    var consent = form.consent.checked;
    var role = (form.querySelector('input[name="role"]:checked') || {}).value || '';
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || !consent) {
      say(form.dataset.invalid, 'error');
      (consent ? form.email : form.consent).focus();
      return;
    }
    if (!token) {
      say(form.dataset.wait, 'error');
      return;
    }
    btn.disabled = true;
    say('…');
    fetch(form.action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email: email,
        role: role,
        area: form.area.value,
        lang: form.lang.value,
        consent: true,
        website: form.website.value, // honeypot: must stay empty
        elapsed: Math.round((Date.now() - started) / 1000),
        cfToken: token,
        page: location.pathname
      })
    }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      form.reset();
      say(form.dataset.ok, 'ok');
    }).catch(function () {
      say(form.dataset.err, 'error');
    }).then(function () {
      btn.disabled = false;
      token = '';
      if (window.turnstile && widgetId !== null) window.turnstile.reset(widgetId);
    });
  });
})();
