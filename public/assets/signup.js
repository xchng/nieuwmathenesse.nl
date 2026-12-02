/* "Stay informed" form -> n8n webhook -> Brevo double opt-in. */
(function () {
  var form = document.querySelector('.su-form');
  if (!form || !window.fetch) return;
  var msg = form.querySelector('.su-msg');
  var btn = form.querySelector('button[type="submit"]');
  var started = Date.now();

  function say(text, kind) {
    msg.textContent = text;
    msg.className = 'su-msg' + (kind ? ' is-' + kind : '');
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var email = form.email.value.trim();
    var consent = form.consent.checked;
    var role = (form.querySelector('input[name="role"]:checked') || {}).value || '';
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || !consent) {
      say(form.dataset.invalid, 'error');
      (consent ? form.email : form.consent).focus();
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
        page: location.pathname
      })
    }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      form.reset();
      say(form.dataset.ok, 'ok');
    }).catch(function () {
      say(form.dataset.err, 'error');
    }).then(function () { btn.disabled = false; });
  });
})();
