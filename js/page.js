/* Beeching and Leave: map of 2010 constituencies (Leave 2016 or closure share), closed stations and towns. */
(function () {
  const STYLE = 'https://tiles.openfreemap.org/styles/positron';
  const LEAVE = [38, '#1f4e79', 44, '#7ea6c9', 50, '#eeeae2', 56, '#e3a26b', 62, '#9c4a12'];
  const CLOSE = [0, '#f6efe4', 25, '#e9c39a', 50, '#d48a57', 75, '#a5462b', 100, '#5e1f12'];
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const f1 = v => v == null ? 'n/a' : (Math.round(v * 10) / 10).toFixed(1);
  let mode = 'leave';

  // theme toggle
  const tb = document.getElementById('theme');
  try { const t = localStorage.getItem('bl-theme'); if (t) document.documentElement.dataset.theme = t; } catch (e) {}
  tb.addEventListener('click', () => {
    const cur = document.documentElement.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    const nx = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = nx;
    try { localStorage.setItem('bl-theme', nx); } catch (e) {}
  });
  // fold the title card
  const card = document.getElementById('card');
  document.getElementById('ctfold').onclick = () => card.classList.add('folded');
  document.getElementById('cttoggle').onclick = () => card.classList.toggle('folded');
  if (window.innerWidth < 600) card.classList.add('folded');

  const map = new maplibregl.Map({ container: 'map', style: STYLE, bounds: [[-7.6, 49.9], [1.9, 58.8]], fitBoundsOptions: { padding: 20 }, attributionControl: { compact: true }, maxZoom: 15, minZoom: 4 });
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'bottom-right');
  window.__map = map;

  function legend() {
    const L = document.getElementById('legend');
    if (mode === 'none') { L.innerHTML = '<b>Stations</b><div class="note">Red: closed 1955 to 1975. Blue: closed then and reopened since. Rings: towns that lost every station.</div>'; return; }
    const st = mode === 'leave' ? LEAVE : CLOSE;
    const stops = []; for (let i = 0; i < st.length; i += 2) stops.push(`${st[i + 1]} ${(st[i] - st[0]) / (st[st.length - 2] - st[0]) * 100}%`);
    const ticks = mode === 'leave' ? ['38%', '50%', '62%'] : ['0%', '50%', '100%'];
    L.innerHTML = `<b>${mode === 'leave' ? 'Mean Leave share by region' : 'Share of 1955 stations closed by 1975'}</b>
      <div class="bar" style="background:linear-gradient(90deg,${stops.join(',')})"></div><div class="ticks"><span>${ticks.join('</span><span>')}</span></div>
      <div class="note">${mode === 'x' ? 'Grey: no station in 1955. London and five other areas are undercounted.' : 'Each 2010 seat counts equally within its region.'}</div>`;
  }
  function setMode(m) {
    mode = m;
    document.querySelectorAll('.chip[data-mode]').forEach(c => c.classList.toggle('on', c.dataset.mode === m));
    document.querySelectorAll('input[name=fill]').forEach(i => { i.checked = i.value === m; });
    if (map.getLayer('seat-fill')) {
      if (m === 'none') map.setLayoutProperty('seat-fill', 'visibility', 'none');
      else {
        map.setLayoutProperty('seat-fill', 'visibility', 'visible');
        const prop = m === 'leave' ? 'region_mean' : 'x', st = m === 'leave' ? LEAVE : CLOSE;
        map.setPaintProperty('seat-fill', 'fill-color', ['case', ['==', ['get', prop], null], '#d9d6d0', ['interpolate', ['linear'], ['get', prop], ...st]]);
      }
    }
    legend();
  }
  document.querySelectorAll('.chip[data-mode]').forEach(c => c.addEventListener('click', () => setMode(c.dataset.mode)));
  document.querySelectorAll('input[name=fill]').forEach(i => i.addEventListener('change', () => setMode(i.value)));
  const lp = document.getElementById('lp'), lpb = document.getElementById('lpbtn');
  lpb.addEventListener('click', () => { lp.classList.toggle('open'); lpb.classList.toggle('on', lp.classList.contains('open')); lpb.setAttribute('aria-expanded', lp.classList.contains('open')); });

  let labelLayers = [];
  const R = (z3, z12) => ['interpolate', ['linear'], ['zoom'], 4, z3, 12, z12];
  async function stationPoints() {
    const parts = await Promise.all(["history","wikidata_coordinates","osm_coordinates","os_open_names_coordinates","rail_coordinates","wikidata_additions","national_rail"].map(async key => {
      const response = await fetch('data/web/' + key + '.json');
      if (!response.ok) throw new Error('Station input unavailable: ' + key);
      return response.json();
    }));
    const properties = [], coords = [];
    for (const part of parts) for (const row of part) {
      if (!Array.isArray(row[1])) properties[row[0]] = row[1];
      const point = row[row.length - 1];
      if (Array.isArray(point)) coords[row[0]] = point;
    }
    const features = Array.from({length:9052}, (_, i) => {
      if (!properties[i] || !coords[i]) throw new Error('Incomplete station ' + i);
      return {type:'Feature',properties:properties[i],geometry:{type:'Point',coordinates:coords[i]}};
    });
    return {type:'FeatureCollection',features};
  }
  map.on('load', async () => {
    const stations = await stationPoints();
    document.querySelectorAll('.maplibregl-ctrl-attrib').forEach(a => a.classList.remove('maplibregl-compact-show'));
    const st = map.getStyle();
    labelLayers = st.layers.filter(l => l.type === 'symbol' || (l.id && /road|highway|street/.test(l.id))).map(l => l.id);
    const first = st.layers.find(l => l.type === 'symbol');
    map.addSource('seats', { type: 'geojson', data: 'data/web/seats.geojson?v=regional1', attribution: 'Boundaries: ONS/OS (OGL); Regional means from parlitools (Odell), Hanretty and reported results' });
    map.addSource('st', { type: 'geojson', data: stations, attribution: 'Stations: Wikipedia (CC BY-SA), Wikidata, OpenStreetMap (ODbL)' });
    map.addSource('tw', { type: 'geojson', data: 'data/web/towns.geojson', attribution: 'Towns: ONS built-up areas (OGL)' });
    map.addLayer({ id: 'seat-fill', type: 'fill', source: 'seats', paint: { 'fill-opacity': 0.72, 'fill-color': '#ccc' } }, first && first.id);
    map.addLayer({ id: 'seat-line', type: 'line', source: 'seats', paint: { 'line-color': '#ffffff', 'line-width': ['interpolate', ['linear'], ['zoom'], 5, 0.3, 10, 1.4], 'line-opacity': 0.9 } }, first && first.id);
    map.addLayer({ id: 'seat-hi', type: 'line', source: 'seats', filter: ['==', ['get', 'c'], ''], paint: { 'line-color': '#22201C', 'line-width': 2.2 } });
    const dot = (id, filt, color, r3, r12, vis) => map.addLayer({ id, type: 'circle', source: 'st', filter: filt, layout: { visibility: vis ? 'visible' : 'none' },
      paint: { 'circle-radius': R(r3, r12), 'circle-color': color, 'circle-stroke-color': '#fff', 'circle-stroke-width': R(0.4, 1.2), 'circle-opacity': 0.92 } });
    dot('st-o', ['==', ['get', 'k'], 'o'], '#22201C', 1.6, 5, false);
    dot('st-e', ['==', ['get', 'k'], 'e'], '#9A9286', 1.5, 4.5, false);
    dot('st-b', ['all', ['==', ['get', 'k'], 'b'], ['!', ['has', 'r']]], '#A5462B', 1.9, 6, true);
    dot('st-r', ['all', ['==', ['get', 'k'], 'b'], ['has', 'r']], '#2F6690', 2.6, 7, true);
    const ring = (id, g, color, vis) => map.addLayer({ id, type: 'circle', source: 'tw', filter: ['==', ['get', 'g'], g], layout: { visibility: vis ? 'visible' : 'none' },
      paint: { 'circle-radius': ['interpolate', ['linear'], ['zoom'], 4, ['interpolate', ['linear'], ['coalesce', ['get', 'p'], 3000], 2000, 1.8, 50000, 4.5], 8, ['interpolate', ['linear'], ['coalesce', ['get', 'p'], 3000], 2000, 4, 50000, 11], 12, ['interpolate', ['linear'], ['coalesce', ['get', 'p'], 3000], 2000, 9, 50000, 22]],
        'circle-color': 'rgba(255,255,255,0.15)', 'circle-stroke-color': color, 'circle-stroke-width': ['interpolate', ['linear'], ['zoom'], 4, 0.9, 8, 1.6, 12, 2.5] } });
    ring('tw-k', 'kept', '#22201C', false);
    ring('tw-l', 'lost', '#A5462B', true);
    setMode('leave');

    const vis = { b: ['st-b'], r: ['st-r'], e: ['st-e'], o: ['st-o'], tl: ['tw-l'], tk: ['tw-k'], outline: ['seat-line'], labels: labelLayers };
    document.querySelectorAll('input[data-l]').forEach(i => i.addEventListener('change', () => (vis[i.dataset.l] || []).forEach(id => map.getLayer(id) && map.setLayoutProperty(id, 'visibility', i.checked ? 'visible' : 'none'))));

    // popups
    const pop = new maplibregl.Popup({ maxWidth: '320px' });
    const seatHTML = p => {
      const lt = p.lt ? `<div class="nt">Towns that lost every station: ${esc(p.lt.split('; ').join(', '))}</div>` : '';
      return `<b class="t">${esc(p.n)}</b><table>
        <tr><td>Regional mean · 2016</td><td>${f1(p.region_mean)}%</td></tr>
        <tr><td>Stations 1955</td><td>${p.s55}</td></tr>
        <tr><td>Closed 1955 to 1975</td><td>${p.cl}${p.x != null ? ` (${Math.round(p.x)}%)` : ''}${p.ro > 0 ? `, ${p.ro} since reopened` : ''}</td></tr>
        <tr><td>Closed before 1950</td><td>${p.p50}</td></tr>
        <tr><td>National Rail today</td><td>${p.nr}</td></tr>
        <tr><td>UKIP 2015</td><td>${f1(p.uk)}%</td></tr>
        <tr><td>Brexit Party 2019</td><td>${p.bx == null ? 'did not stand' : f1(p.bx) + '%'}</td></tr>
        <tr><td>Reform UK 2024</td><td>${f1(p.rf)}% (approx.)</td></tr></table>${lt}
        ${p.up === true || p.up === 'true' ? '<div class="nt">Closures here are undercounted: this area has its own Wikipedia list, not parsed.</div>' : ''}
        <div class="nt">${esc(p.rg)} · council ${esc(p.la)}. Regional mean using reported results and Hanretty estimates. Stations: Wikipedia lists.</div>`;
    };
    const stHTML = p => p.k === 'o'
      ? `<b class="t">${esc(p.n)}</b>National Rail station today${p.s === 'r' ? ', reopened after 1975' : p.s === 'n' ? ', new since 1975' : ''}.<div class="nt">Source: uk-railway-stations (ODbL).</div>`
      : `<b class="t">${esc(p.n)}</b>Closed ${p.y}${p.r ? ', reopened on National Rail since' : ''}.${p.w ? `<div class="nt"><a href="https://en.wikipedia.org/wiki/${encodeURIComponent(p.w)}" target="_blank" rel="noopener">Wikipedia article</a></div>` : ''}<div class="nt">Source: Wikipedia closed station lists.</div>`;
    const twHTML = p => `<b class="t">${esc(p.n)}</b>${p.g === 'lost' ? 'Lost every station between 1955 and 1975; none today.' : 'Kept a station.'}<table>${p.p ? `<tr><td>People (2021)</td><td>${Number(p.p).toLocaleString('en-GB')}</td></tr>` : ''}<tr><td>Closures 1955 to 1975</td><td>${p.c}</td></tr></table>${p.cl ? `<div class="nt">${esc(p.cl)}</div>` : ''}<div class="nt">Built-up area (ONS 2022), railway group from the beeching-cuts study.</div>`;
    map.on('click', e => {
      const f = map.queryRenderedFeatures(e.point, { layers: ['st-r', 'st-b', 'st-e', 'st-o', 'tw-l', 'tw-k', 'seat-fill'].filter(l => map.getLayer(l) && map.getLayoutProperty(l, 'visibility') !== 'none') });
      let html;
      const s = f.find(x => x.layer.id.startsWith('st-')), t = f.find(x => x.layer.id.startsWith('tw-')), z = f.find(x => x.layer.id === 'seat-fill');
      if (s) html = stHTML(s.properties); else if (t) html = twHTML(t.properties);
      else if (z) { html = seatHTML(z.properties); map.setFilter('seat-hi', ['==', ['get', 'c'], z.properties.c]); }
      else {
        const zz = map.queryRenderedFeatures(e.point, { layers: ['seat-line'] });
        return;
      }
      pop.setLngLat(e.lngLat).setHTML(html).addTo(map);
    });
    ['st-r', 'st-b', 'st-e', 'st-o', 'tw-l', 'tw-k', 'seat-fill'].forEach(l => { map.on('mouseenter', l, () => map.getCanvas().style.cursor = 'pointer'); map.on('mouseleave', l, () => map.getCanvas().style.cursor = ''); });

    // search
    const stj = stations;
    const [sj, tj] = await Promise.all(['seats', 'towns'].map(n => fetch(`data/web/${n}.geojson?v=regional1`).then(r => r.json())));
    const bbox = g => { let a = [180, 90, -180, -90]; const walk = c => typeof c[0] === 'number' ? (a = [Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[2], c[0]), Math.max(a[3], c[1])]) : c.forEach(walk); walk(g.coordinates); return a; };
    const items = [];
    sj.features.forEach(f => items.push({ n: f.properties.n, t: 'constituency', b: bbox(f.geometry), p: f.properties }));
    tj.features.forEach(f => items.push({ n: f.properties.n, t: f.properties.g === 'lost' ? 'town, lost its railway' : 'town', c: f.geometry.coordinates, z: 11, p: f.properties, k: 'tw' }));
    stj.features.forEach(f => { if (f.properties.k !== 'l') items.push({ n: f.properties.n, t: f.properties.k === 'o' ? 'station today' : `station closed ${f.properties.y}`, c: f.geometry.coordinates, z: 13, p: f.properties, k: 'st' }); });
    const q = document.getElementById('q'), sug = document.getElementById('sug');
    let cur = [], sel = -1;
    const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
    function go(it) {
      sug.style.display = 'none'; q.setAttribute('aria-expanded', 'false'); q.value = it.n;
      if (it.b) { map.fitBounds([[it.b[0], it.b[1]], [it.b[2], it.b[3]]], { padding: 60, maxZoom: 12 }); map.setFilter('seat-hi', ['==', ['get', 'c'], it.p.c]); pop.setLngLat([(it.b[0] + it.b[2]) / 2, (it.b[1] + it.b[3]) / 2]).setHTML(seatHTML(it.p)).addTo(map); }
      else { map.flyTo({ center: it.c, zoom: it.z }); pop.setLngLat(it.c).setHTML(it.k === 'tw' ? twHTML(it.p) : stHTML(it.p)).addTo(map); }
    }
    function render() {
      sug.innerHTML = cur.map((it, i) => `<li role="option" aria-selected="${i === sel}" data-i="${i}">${esc(it.n)} <span>${esc(it.t)}</span></li>`).join('');
      sug.style.display = cur.length ? 'block' : 'none'; q.setAttribute('aria-expanded', cur.length ? 'true' : 'false');
    }
    q.addEventListener('input', () => {
      const v = norm(q.value.trim()); sel = -1;
      if (v.length < 2) { cur = []; render(); return; }
      const a = items.filter(it => norm(it.n).startsWith(v)), b = items.filter(it => !norm(it.n).startsWith(v) && norm(it.n).includes(v));
      cur = a.concat(b).slice(0, 12); render();
    });
    q.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, cur.length - 1); render(); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); render(); e.preventDefault(); }
      else if (e.key === 'Enter' && cur.length) { go(cur[Math.max(sel, 0)]); }
      else if (e.key === 'Escape') { sug.style.display = 'none'; }
    });
    sug.addEventListener('click', e => { const li = e.target.closest('li'); if (li) go(cur[+li.dataset.i]); });
  });
})();
