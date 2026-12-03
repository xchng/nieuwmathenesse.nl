// Light/dark toggle. Loaded in <head> (not deferred) so the saved theme is set before paint.
(function () {
  var d = document.documentElement, key = 'nm-theme', meta;
  function get() { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function set(t) {
    if (t === 'dark') d.setAttribute('data-theme', 'dark'); else d.removeAttribute('data-theme');
    meta = meta || document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', t === 'dark' ? '#0b1923' : '#f4f0e7');
    var b = document.querySelector('.theme-btn');
    if (b) b.setAttribute('aria-pressed', t === 'dark' ? 'true' : 'false');
  }
  set(get());
  document.addEventListener('DOMContentLoaded', function () {
    var b = document.querySelector('.theme-btn');
    if (!b) return;
    b.hidden = false;
    set(get());
    b.addEventListener('click', function () {
      var t = d.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, t); } catch (e) {}
      set(t);
    });
  });
})();
