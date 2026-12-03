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

// Video: click-to-play. YouTube (privacy-enhanced mode) is only contacted after a click.
(function () {
  document.querySelectorAll('.video-frame[data-yt]').forEach(function (box) {
    var btn = box.querySelector('.video-play');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var id = box.getAttribute('data-yt');
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) +
        '?autoplay=1&rel=0&modestbranding=1&playsinline=1&cc_load_policy=0&iv_load_policy=3' +
        '&enablejsapi=1&origin=' + encodeURIComponent(location.origin);
      f.title = box.getAttribute('data-title') || 'Video';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      f.referrerPolicy = 'strict-origin-when-cross-origin';
      box.innerHTML = '';
      box.appendChild(f);
      box.classList.add('is-playing');
      f.focus();
      // YouTube ignores cc_load_policy=0 when the viewer's account or browser
      // prefers captions, so switch them off through the player API as well.
      // Sent a few times because the player only listens once it is ready.
      function cmd(func, args) {
        try { f.contentWindow.postMessage(JSON.stringify({ event: 'command', func: func, args: args || [] }), 'https://www.youtube-nocookie.com'); } catch (e) {}
      }
      f.addEventListener('load', function () {
        try { f.contentWindow.postMessage(JSON.stringify({ event: 'listening', id: 1 }), 'https://www.youtube-nocookie.com'); } catch (e) {}
        var n = 0, t = setInterval(function () {
          cmd('unloadModule', ['captions']);
          cmd('unloadModule', ['cc']);
          cmd('setOption', ['captions', 'track', {}]);
          if (++n > 12) clearInterval(t);
        }, 500);
      });
    });
  });
})();
