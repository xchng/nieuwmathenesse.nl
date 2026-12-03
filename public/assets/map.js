/* Interactive map: Leaflet + PDOK (Kadaster) tiles. No cookies, no third-party tracking.
   Progressive enhancement: without JS the static SVG map stays visible. */
(function () {
  var root = document.getElementById('nm-map');
  var D = window.NM_MAP;
  if (!root || !D || !window.L) return;
  var lang = document.documentElement.lang === 'en' ? 'en' : 'nl';
  var T = {
    nl: { map: 'Kaart', photo: 'Luchtfoto', layers: 'Toon op de kaart', status: 'Status', next: 'Volgende stap', close: 'Sluiten', pick: 'Tik op een gebied of punt voor details.', more: 'Meer info', approx: 'locatie bij benadering', reset: 'Hele gebied', addr: 'Adres', web: 'Website', tel: 'Telefoon', hours: 'Openingstijden', route: 'Route', osm: 'Gegevens: OpenStreetMap-bijdragers. Check de website voor actuele tijden.', add: 'Staat jouw bedrijf of plek er niet bij?', addLink: 'Meld het aan', addSubj: 'Aanmelden voor de kaart', days: { Mo: 'ma', Tu: 'di', We: 'wo', Th: 'do', Fr: 'vr', Sa: 'za', Su: 'zo', off: 'gesloten' } },
    en: { map: 'Map', photo: 'Aerial', layers: 'Show on map', status: 'Status', next: 'Next step', close: 'Close', pick: 'Tap an area or point for details.', more: 'More info', approx: 'approximate location', reset: 'Whole area', addr: 'Address', web: 'Website', tel: 'Phone', hours: 'Opening hours', route: 'Directions', osm: 'Data: OpenStreetMap contributors. Check the website for current hours.', add: 'Is your business or place missing?', addLink: 'Add it', addSubj: 'Add to the map', days: { Mo: 'Mon', Tu: 'Tue', We: 'Wed', Th: 'Thu', Fr: 'Fri', Sa: 'Sat', Su: 'Sun', off: 'closed' } }
  }[lang];

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  // ---- DOM scaffold
  root.innerHTML = '';
  root.classList.add('is-live');
  var canvas = document.createElement('div'); canvas.className = 'nm-canvas';
  canvas.setAttribute('role', 'application'); canvas.setAttribute('aria-label', lang === 'nl' ? 'Interactieve kaart van Nieuw-Mathenesse' : 'Interactive map of Nieuw-Mathenesse');
  var bar = document.createElement('div'); bar.className = 'nm-bar';
  var panel = document.createElement('div'); panel.className = 'nm-panel'; panel.setAttribute('aria-live', 'polite');
  root.appendChild(bar); root.appendChild(canvas); root.appendChild(panel);

  // ---- map
  var map = L.map(canvas, { zoomControl: true, scrollWheelZoom: false, tap: true, attributionControl: true, minZoom: 12, maxZoom: 19, zoomSnap: 0.25 }).setView(D.center, D.zoom);
  map.attributionControl.setPrefix(false);
  var brt = L.tileLayer('https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/grijs/EPSG:3857/{z}/{x}/{y}.png', { maxZoom: 19, attribution: 'Kaart © <a href="https://www.kadaster.nl">Kadaster</a> / PDOK' });
  var foto = L.tileLayer('https://service.pdok.nl/hwh/luchtfotorgb/wmts/v1_0/Actueel_orthoHR/EPSG:3857/{z}/{x}/{y}.jpeg', { maxZoom: 19, attribution: 'Luchtfoto © <a href="https://www.beeldmateriaal.nl">Beeldmateriaal.nl</a> / PDOK' });
  brt.addTo(map);
  // enable scroll zoom only after the user interacts with the map
  map.once('focus click', function () { map.scrollWheelZoom.enable(); });

  // ---- base layer toggle + category filters
  var baseWrap = document.createElement('div'); baseWrap.className = 'nm-base'; baseWrap.setAttribute('role', 'group');
  [['map', brt], ['photo', foto]].forEach(function (b, i) {
    var btn = document.createElement('button'); btn.type = 'button'; btn.textContent = T[b[0]];
    btn.setAttribute('aria-pressed', i === 0 ? 'true' : 'false');
    btn.addEventListener('click', function () {
      [brt, foto].forEach(function (l) { if (map.hasLayer(l)) map.removeLayer(l); });
      b[1].addTo(map); b[1].bringToBack();
      baseWrap.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === btn ? 'true' : 'false'); });
      root.classList.toggle('is-photo', b[0] === 'photo');
    });
    baseWrap.appendChild(btn);
  });

  var filt = document.createElement('div'); filt.className = 'nm-filters'; filt.setAttribute('role', 'group'); filt.setAttribute('aria-label', T.layers);
  var groups = {};
  D.categories.forEach(function (c) {
    groups[c.id] = L.layerGroup().addTo(map);
    var btn = document.createElement('button'); btn.type = 'button'; btn.setAttribute('aria-pressed', 'true');
    btn.innerHTML = '<i style="background:' + c.color + '"></i>' + esc(c[lang]);
    btn.addEventListener('click', function () {
      var on = btn.getAttribute('aria-pressed') !== 'true';
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (on) groups[c.id].addTo(map); else map.removeLayer(groups[c.id]);
    });
    filt.appendChild(btn);
  });
  bar.appendChild(filt); bar.appendChild(baseWrap);

  // ---- panel
  var active = null;
  var EMAIL = root.getAttribute('data-email') || 'info@nieuwmathenesse.nl';
  function addCta() {
    return '<p class="nm-add">' + esc(T.add) + ' <a href="mailto:' + EMAIL + '?subject=' + encodeURIComponent(T.addSubj) + '">' + esc(T.addLink) + ' &rarr;</a></p>';
  }
  function fmtHours(h) {
    return h.split(';').map(function (part) {
      part = part.trim();
      return part.replace(/\b(Mo|Tu|We|Th|Fr|Sa|Su)\b/g, function (d) { return T.days[d]; }).replace(/\boff\b/, T.days.off).replace(/-/g, '\u2013');
    });
  }
  function showIntro() {
    panel.innerHTML = '<p class="nm-hint">' + esc(T.pick) + '</p>' + addCta();
    if (active) { styleArea(active, false); active = null; }
  }
  function showArea(a, layer) {
    var t = a[lang];
    if (active && active !== layer) styleArea(active, false);
    active = layer; styleArea(layer, true);
    var links = (t.links || []).map(function (l) { return '<a href="' + esc(l[1]) + '" target="_blank" rel="noopener noreferrer">' + esc(l[0]) + '</a>'; }).join(' · ');
    panel.innerHTML =
      '<button type="button" class="nm-close" aria-label="' + esc(T.close) + '">×</button>' +
      '<p class="nm-city"><i style="background:' + a.color + '"></i>' + esc(t.city) + (t.note ? ' · ' + esc(t.note) : '') + '</p>' +
      '<h3>' + esc(t.name) + '</h3>' +
      '<p class="nm-status"><strong>' + esc(T.status) + ':</strong> ' + esc(t.status) + '</p>' +
      '<ul>' + t.facts.map(function (f) { return '<li>' + esc(f) + '</li>'; }).join('') + '</ul>' +
      '<p><strong>' + esc(T.next) + ':</strong> ' + esc(t.next) + '</p>' +
      (links ? '<p class="nm-links">' + links + '</p>' : '') + addCta();
    panel.querySelector('.nm-close').addEventListener('click', showIntro);
  }
  function showPoint(p, cat) {
    if (active) { styleArea(active, false); active = null; }
    var t = p[lang];
    var rows = [];
    if (p.addr) rows.push('<dt>' + esc(T.addr) + '</dt><dd>' + esc(p.addr) + ' <a href="https://www.openstreetmap.org/directions?to=' + p.ll[0] + '%2C' + p.ll[1] + '#map=17/' + p.ll[0] + '/' + p.ll[1] + '" target="_blank" rel="noopener noreferrer">' + esc(T.route) + '</a></dd>');
    if (p.web) rows.push('<dt>' + esc(T.web) + '</dt><dd><a href="' + esc(p.web) + '" target="_blank" rel="noopener noreferrer">' + esc(p.web.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '')) + '</a></dd>');
    if (p.tel) rows.push('<dt>' + esc(T.tel) + '</dt><dd><a href="tel:' + esc(p.tel.replace(/[^+\d]/g, '')) + '">' + esc(p.tel) + '</a></dd>');
    if (p.hours) rows.push('<dt>' + esc(T.hours) + '</dt><dd>' + fmtHours(p.hours).map(esc).join('<br>') + '</dd>');
    var img = p.img ? '<figure class="nm-img"><img src="' + esc(p.img) + '" alt="' + esc(t[0]) + '" loading="lazy" decoding="async">' + (p.credit ? '<figcaption>' + esc(p.credit) + '</figcaption>' : '') + '</figure>' : '';
    panel.innerHTML =
      '<button type="button" class="nm-close" aria-label="' + esc(T.close) + '">×</button>' + img +
      '<p class="nm-city"><i style="background:' + cat.color + '"></i>' + esc(cat[lang]) + (p.approx ? ' · ' + esc(T.approx) : '') + '</p>' +
      '<h3>' + esc(t[0]) + '</h3><p>' + esc(t[1]) + '</p>' +
      (rows.length ? '<dl class="nm-info">' + rows.join('') + '</dl>' + (p.hours ? '<p class="nm-src">' + esc(T.osm) + '</p>' : '') : '') +
      (p.url ? '<p class="nm-links"><a href="' + esc(p.url) + '" target="_blank" rel="noopener noreferrer">' + esc(T.more) + '</a></p>' : '') + addCta();
    panel.querySelector('.nm-close').addEventListener('click', showIntro);
  }

  // ---- areas
  function styleArea(layer, on) {
    var a = layer._nm;
    layer.setStyle({ weight: on ? 4 : 2, fillOpacity: on ? 0.38 : (a.dashed ? 0.08 : 0.22) });
    // no bringToFront here: the stacking order stays smallest-on-top (see below),
    // otherwise a selected large area would cover the smaller ones inside it
  }
  var areaLayers = [];
  D.areas.forEach(function (a) {
    var layer = L.polygon(a.coords, { color: a.color, weight: 2, fillColor: a.color, fillOpacity: a.dashed ? 0.08 : 0.22, dashArray: a.dashed ? '6 6' : null });
    layer._nm = a;
    layer.bindTooltip(a[lang].name, { sticky: true, direction: 'top', className: 'nm-tip' });
    layer.on('click', function (e) { L.DomEvent.stopPropagation(e); showArea(a, layer); });
    layer.addTo(map);
    areaLayers.push(layer);
  });
  // stack areas by size, smallest on top, so every area (e.g. Merwehaven inside
  // Rotterdam-Nieuw-Mathenesse) always stays clickable
  function approxArea(l) { var b = l.getBounds(); return (b.getNorth() - b.getSouth()) * (b.getEast() - b.getWest()); }
  areaLayers.slice().sort(function (x, y) { return approxArea(y) - approxArea(x); })
    .forEach(function (l) { l.bringToFront(); });

  // ---- points
  // points live in their own pane above the area polygons, so a highlighted
  // (brought-to-front) area can never cover them
  map.createPane('nm-points').style.zIndex = 450;
  var catById = {}; D.categories.forEach(function (c) { catById[c.id] = c; });
  D.points.forEach(function (p) {
    var c = catById[p.cat];
    var m = L.circleMarker(p.ll, { pane: 'nm-points', radius: 8, color: '#fff', weight: 2, fillColor: c.color, fillOpacity: 1, dashArray: p.approx ? '3 3' : null });
    m.bindTooltip(p[lang][0], { direction: 'top', offset: [0, -6], className: 'nm-tip' });
    m.on('click', function (e) { L.DomEvent.stopPropagation(e); showPoint(p, c); });
    m.on('keypress', function (e) { if (e.originalEvent.key === 'Enter') showPoint(p, c); });
    m.addTo(groups[p.cat]);
  });

  // reset view control
  var Reset = L.Control.extend({
    options: { position: 'topleft' },
    onAdd: function () {
      var b = L.DomUtil.create('button', 'nm-reset'); b.type = 'button'; b.title = T.reset; b.setAttribute('aria-label', T.reset); b.textContent = '⌂';
      L.DomEvent.on(b, 'click', function (e) { L.DomEvent.stop(e); fitAll(); showIntro(); });
      return b;
    }
  });
  map.addControl(new Reset());
  var allBounds = L.featureGroup(areaLayers).getBounds();
  function fitAll() { map.fitBounds(allBounds, { padding: [20, 20] }); }
  fitAll();

  map.on('click', showIntro);
  showArea(D.areas[0], areaLayers[0]);
})();
