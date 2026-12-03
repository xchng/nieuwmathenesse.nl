// Mobile menu toggle. Everything else works without JS.
(function () {
  var nav = document.querySelector('.nav');
  var btn = nav && nav.querySelector('.menu-btn');
  if (!btn) return;
  btn.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  nav.querySelectorAll('#menu a').forEach(function (a) {
    a.addEventListener('click', function () {
      nav.classList.remove('open');
      btn.setAttribute('aria-expanded', 'false');
    });
  });
})();

// Video: loads (muted autoplay) when it scrolls into view, or on click. YouTube
// (privacy-enhanced mode) is only contacted at that moment. Pauses when out of view.
(function () {
  var ORIGIN = 'https://www.youtube-nocookie.com';
  document.querySelectorAll('.video-frame[data-yt]').forEach(function (box) {
    var btn = box.querySelector('.video-play'), f = null, userClicked = false;
    if (!btn) return;
    function cmd(func, args) {
      if (!f) return;
      try { f.contentWindow.postMessage(JSON.stringify({ event: 'command', func: func, args: args || [] }), ORIGIN); } catch (e) {}
    }
    function load(muted) {
      if (f) return;
      var id = box.getAttribute('data-yt');
      f = document.createElement('iframe');
      f.src = ORIGIN + '/embed/' + encodeURIComponent(id) +
        '?autoplay=1&mute=' + (muted ? 1 : 0) + '&rel=0&modestbranding=1&playsinline=1&cc_load_policy=0&iv_load_policy=3' +
        '&enablejsapi=1&origin=' + encodeURIComponent(location.origin);
      f.title = box.getAttribute('data-title') || 'Video';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      f.referrerPolicy = 'strict-origin-when-cross-origin';
      box.innerHTML = '';
      box.appendChild(f);
      box.classList.add('is-playing');
      // YouTube ignores cc_load_policy=0 when the viewer prefers captions; switch them off via the player API too
      f.addEventListener('load', function () {
        try { f.contentWindow.postMessage(JSON.stringify({ event: 'listening', id: 1 }), ORIGIN); } catch (e) {}
        var n = 0, t = setInterval(function () {
          cmd('unloadModule', ['captions']); cmd('unloadModule', ['cc']); cmd('setOption', ['captions', 'track', {}]);
          if (++n > 12) clearInterval(t);
        }, 500);
      });
    }
    var modal = document.querySelector('dialog.vmodal');
    if (box.getAttribute('data-auto') !== '1' && modal && modal.showModal) {
      // gallery videos open large in a modal; closing it removes the player (stops playback)
      btn.addEventListener('click', function () {
        var id = box.getAttribute('data-yt'), frame = modal.querySelector('.vmodal-frame');
        var v = document.createElement('iframe');
        v.src = ORIGIN + '/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0&modestbranding=1&playsinline=1&cc_load_policy=0&iv_load_policy=3&enablejsapi=1&origin=' + encodeURIComponent(location.origin);
        v.title = box.getAttribute('data-title') || 'Video';
        v.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
        v.allowFullscreen = true; v.referrerPolicy = 'strict-origin-when-cross-origin';
        frame.innerHTML = ''; frame.appendChild(v);
        modal.querySelector('.vmodal-title').textContent = box.getAttribute('data-title') || '';
        modal._opener = btn;
        modal.showModal();
        v.addEventListener('load', function () {
          var n = 0, tm = setInterval(function () {
            try { ['captions', 'cc'].forEach(function (m) { v.contentWindow.postMessage(JSON.stringify({ event: 'command', func: 'unloadModule', args: [m] }), ORIGIN); }); } catch (e) {}
            if (++n > 12) clearInterval(tm);
          }, 500);
        });
      });
      return;
    }
    btn.addEventListener('click', function () { userClicked = true; load(false); f && f.focus(); });
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (box.getAttribute('data-auto') !== '1') return;  // gallery videos: click to play only
    if (!('IntersectionObserver' in window) || reduce) return;  // then: click to play only
    new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.intersectionRatio >= 0.5) { if (!f) load(true); else cmd('playVideo'); }
        else if (f && !userClicked && e.intersectionRatio < 0.2) cmd('pauseVideo');
      });
    }, { threshold: [0, 0.2, 0.5] }).observe(box);
  });
})();

// News: the list is rendered at build time; this refreshes it from /news.json, which
// the weekly n8n workflow updates, so new items show without a rebuild.
(function () {
  var list = document.querySelector('.news');
  if (!list || !window.fetch) return;
  var lang = document.documentElement.lang === 'en' ? 'en' : 'nl';
  var M = { nl: ['januari','februari','maart','april','mei','juni','juli','augustus','september','oktober','november','december'],
            en: ['January','February','March','April','May','June','July','August','September','October','November','December'] };
  function el(tag, txt, cls) { var e = document.createElement(tag); if (txt != null) e.textContent = txt; if (cls) e.className = cls; return e; }
  fetch('/news.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (data) {
    if (!data || !data.items) return;
    var items = data.items.slice().sort(function (a, b) { return a.date < b.date ? 1 : -1; });
    if (items.length <= list.children.length) return;  // nothing new since the build
    list.innerHTML = '';
    items.forEach(function (it, n) {
      var t = it[lang] || it.nl, p = it.date.split('-');
      var li = el('li'); if (n >= 5) { li.className = 'is-old'; li.hidden = true; }
      var tm = el('time', (+p[2]) + ' ' + M[lang][+p[1] - 1] + ' ' + p[0]); tm.setAttribute('datetime', it.date);
      var src = el('p', null, 'small muted'), a = el('a', it.source || list.getAttribute('data-src')); a.href = it.url; a.target = '_blank'; a.rel = 'noopener noreferrer'; src.appendChild(a);
      li.appendChild(tm); li.appendChild(el('h3', t.title)); li.appendChild(el('p', t.summary)); li.appendChild(src);
      list.appendChild(li);
    });
    var more = document.querySelector('.news-more');
    if (more) more.hidden = items.length <= 5;
  }).catch(function () {});
})();

// News: "show older" toggle
(function () {
  var b = document.querySelector('.news-more');
  if (!b) return;
  b.addEventListener('click', function () {
    var old = document.querySelectorAll('.news .is-old'), open = b.getAttribute('aria-expanded') === 'true';
    old.forEach(function (li) { li.hidden = open; });
    b.setAttribute('aria-expanded', open ? 'false' : 'true');
    b.textContent = open ? b.getAttribute('data-more') : b.getAttribute('data-less');
  });
})();

// Video modal: close button, click on the backdrop, Esc (native); clean up on close
(function () {
  var m = document.querySelector('dialog.vmodal');
  if (!m) return;
  m.querySelector('.vmodal-close').addEventListener('click', function () { m.close(); });
  m.addEventListener('click', function (e) { if (e.target === m) m.close(); });
  m.addEventListener('close', function () {
    m.querySelector('.vmodal-frame').innerHTML = '';
    if (m._opener) m._opener.focus();
  });
})();
