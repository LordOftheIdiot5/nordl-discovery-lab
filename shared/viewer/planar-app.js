/* Nordl planar viewer logic (loaded by index.html) */
(function () {
  const canvas = document.getElementById('c');
  const ctx = canvas.getContext('2d');
  const layerBox = document.getElementById('layers');
  const status = document.getElementById('status');
  const datasetSelect = document.getElementById('datasetSelect');
  const detailBody = document.getElementById('detailBody');
  const timeBar = document.getElementById('timeBar');
  const timeSlider = document.getElementById('timeSlider');
  const timeLabel = document.getElementById('timeLabel');

  let doc = null;
  let enabled = {};
  let view = { scale: 4, ox: 80, oy: 400 };
  let hitList = [];
  let timeValues = [];
  let timeIndex = 0;
  let mode = 'local';
  let map = null;
  let mapLayerGroup = null;

  function resize() {
    const r = canvas.parentElement.getBoundingClientRect();
    canvas.width = Math.max(640, r.width * devicePixelRatio);
    canvas.height = Math.max(480, r.height * devicePixelRatio);
    ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
    if (map) map.invalidateSize();
    draw();
  }
  window.addEventListener('resize', resize);

  function worldToScreen(x, y) {
    return [view.ox + x * view.scale, view.oy - y * view.scale];
  }
  function screenToWorld(sx, sy) {
    return [(sx - view.ox) / view.scale, (view.oy - sy) / view.scale];
  }
  function placementOf() {
    return doc && (doc.placement || (doc.domain && doc.domain.placement));
  }
  function localToLonLat(placement, x, y) {
    const EARTH = 6371000;
    const h = ((placement.heading_deg || 0) * Math.PI) / 180;
    const east = x * Math.cos(h) + y * Math.sin(h);
    const north = -x * Math.sin(h) + y * Math.cos(h);
    const lat0 = (placement.lat_deg * Math.PI) / 180;
    const dlat = north / EARTH;
    const dlon = east / (EARTH * Math.max(1e-12, Math.cos(lat0)));
    return {
      lon: placement.lon_deg + (dlon * 180) / Math.PI,
      lat: placement.lat_deg + (dlat * 180) / Math.PI,
    };
  }

  function collectBounds(d) {
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    const add = (x, y) => {
      if (!Number.isFinite(x) || !Number.isFinite(y)) return;
      minX = Math.min(minX, x); maxX = Math.max(maxX, x);
      minY = Math.min(minY, y); maxY = Math.max(maxY, y);
    };
    for (const layer of d.layers || []) {
      if (enabled[layer.id] === false) continue;
      for (const f of layer.features || []) {
        const g = f.geometry || {};
        if (g.type === 'point') add(g.coordinates[0], g.coordinates[1]);
        if (g.type === 'line' || g.type === 'polygon') for (const p of g.coordinates || []) add(p[0], p[1]);
        if (g.type === 'network') for (const n of g.nodes || []) add(n.coordinates[0], n.coordinates[1]);
        if (g.type === 'particles') for (const it of g.items || []) add(it.coordinates[0], it.coordinates[1]);
      }
    }
    if (!Number.isFinite(minX)) return null;
    return { minX, minY, maxX, maxY };
  }

  function fit() {
    if (!doc) return;
    if (mode === 'geo') { rebuildMap(); return; }
    const b = collectBounds(doc);
    if (!b) return;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const bw = Math.max(1e-6, b.maxX - b.minX);
    const bh = Math.max(1e-6, b.maxY - b.minY);
    const pad = 48;
    view.scale = Math.min((w - 2 * pad) / bw, (h - 2 * pad) / bh);
    view.ox = pad - b.minX * view.scale;
    view.oy = h - pad + b.minY * view.scale;
    draw();
  }

  function clusterPoints(points, cellPx) {
    const cells = new Map();
    for (const p of points) {
      const [sx, sy] = worldToScreen(p.x, p.y);
      const key = Math.floor(sx / cellPx) + ':' + Math.floor(sy / cellPx);
      if (!cells.has(key)) cells.set(key, []);
      cells.get(key).push(p);
    }
    const out = [];
    for (const group of cells.values()) {
      if (group.length === 1) out.push({ type: 'single', p: group[0] });
      else {
        let x = 0, y = 0;
        for (const g of group) { x += g.x; y += g.y; }
        out.push({ type: 'cluster', x: x / group.length, y: y / group.length, count: group.length, items: group });
      }
    }
    return out;
  }

  function rebuildTime() {
    const ts = new Set();
    if (!doc) { timeValues = []; timeBar.classList.remove('on'); return; }
    for (const layer of doc.layers || []) {
      for (const f of layer.features || []) {
        const g = f.geometry || {};
        if (g.type === 'particles') for (const it of g.items || []) if (it.t != null) ts.add(it.t);
      }
    }
    timeValues = [...ts].sort((a, b) => a - b);
    if (timeValues.length > 1) {
      timeBar.classList.add('on');
      timeSlider.max = String(timeValues.length - 1);
      timeSlider.value = '0';
      timeIndex = 0;
      timeLabel.textContent = String(timeValues[0]);
    } else timeBar.classList.remove('on');
  }

  function drawGrid() {
    ctx.save();
    ctx.strokeStyle = '#1a2736';
    ctx.lineWidth = 1;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    for (let x = -500; x <= 500; x += 20) {
      const [sx] = worldToScreen(x, 0);
      ctx.beginPath(); ctx.moveTo(sx, 0); ctx.lineTo(sx, h); ctx.stroke();
    }
    for (let y = -500; y <= 500; y += 20) {
      const [, sy] = worldToScreen(0, y);
      ctx.beginPath(); ctx.moveTo(0, sy); ctx.lineTo(w, sy); ctx.stroke();
    }
    ctx.restore();
  }

  function drawArrow(x0, y0, x1, y1, color) {
    const [sx0, sy0] = worldToScreen(x0, y0);
    const [sx1, sy1] = worldToScreen(x1, y1);
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(sx0, sy0); ctx.lineTo(sx1, sy1); ctx.stroke();
    const ang = Math.atan2(sy1 - sy0, sx1 - sx0);
    const ah = 8;
    ctx.beginPath();
    ctx.moveTo(sx1, sy1);
    ctx.lineTo(sx1 - ah * Math.cos(ang - 0.4), sy1 - ah * Math.sin(ang - 0.4));
    ctx.lineTo(sx1 - ah * Math.cos(ang + 0.4), sy1 - ah * Math.sin(ang + 0.4));
    ctx.closePath(); ctx.fill();
  }

  function showDetail(payload) {
    if (!payload) {
      detailBody.innerHTML = '<span class="muted">Click a point, line, or node.</span>';
      return;
    }
    const props = payload.properties || {};
    let rows = `<div class="kv"><span>id</span><span>${payload.id || '—'}</span>
      <span>layer</span><span>${payload.layerId || '—'}</span>
      <span>type</span><span>${payload.geomType || '—'}</span></div>`;
    for (const [k, v] of Object.entries(props)) {
      rows += `<div class="kv"><span>${k}</span><span>${typeof v === 'object' ? JSON.stringify(v) : v}</span></div>`;
    }
    if (payload.source) rows += `<div class="kv"><span>source</span><span>${payload.source}</span></div>`;
    if (payload.license) rows += `<div class="kv"><span>license</span><span>${payload.license}</span></div>`;
    detailBody.innerHTML = rows + `<h2>Raw</h2><pre>${JSON.stringify(payload, null, 2)}</pre>`;
  }

  function draw() {
    if (mode === 'geo') return;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    ctx.clearRect(0, 0, w, h);
    drawGrid();
    hitList = [];
    if (!doc) return;
    const doCluster = document.getElementById('clusterPts').checked;
    const labels = document.getElementById('showLabels').checked;
    const tNow = timeValues.length ? timeValues[timeIndex] : null;

    for (const layer of doc.layers || []) {
      if (enabled[layer.id] === false) continue;
      const color = (layer.style_hint && layer.style_hint.color) || '#2dd4bf';
      const width = (layer.style_hint && layer.style_hint.width) || 2;
      const pointBuf = [];

      for (const f of layer.features || []) {
        const g = f.geometry || {};
        if (g.type === 'polygon') {
          const coords = g.coordinates || [];
          if (coords.length < 3) continue;
          ctx.beginPath();
          coords.forEach((p, i) => {
            const [sx, sy] = worldToScreen(p[0], p[1]);
            if (i === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
          });
          ctx.closePath();
          ctx.fillStyle = color; ctx.globalAlpha = 0.22; ctx.fill(); ctx.globalAlpha = 1;
          ctx.strokeStyle = color; ctx.lineWidth = width; ctx.stroke();
          hitList.push({ kind: 'poly', feature: f, layerId: layer.id, coords });
        }
        if (g.type === 'line') {
          const coords = g.coordinates || [];
          if (coords.length < 2) continue;
          ctx.strokeStyle = color; ctx.lineWidth = width;
          ctx.beginPath();
          coords.forEach((p, i) => {
            const [sx, sy] = worldToScreen(p[0], p[1]);
            if (i === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
          });
          ctx.stroke();
          const flow = f.properties && f.properties.flow_demo;
          if (typeof flow === 'number') {
            const a = coords[0], b = coords[coords.length - 1];
            const [sx, sy] = worldToScreen((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
            ctx.fillStyle = '#dce3ea'; ctx.font = '12px system-ui';
            ctx.fillText(String(flow), sx + 6, sy - 6);
          }
          hitList.push({ kind: 'line', feature: f, layerId: layer.id, coords });
        }
        if (g.type === 'point') {
          pointBuf.push({ x: g.coordinates[0], y: g.coordinates[1], feature: f, layerId: layer.id, color });
        }
        if (g.type === 'network') {
          const nodes = Object.fromEntries((g.nodes || []).map(n => [n.id, n]));
          for (const e of g.edges || []) {
            const a = nodes[e.from], b = nodes[e.to];
            if (!a || !b) continue;
            drawArrow(a.coordinates[0], a.coordinates[1], b.coordinates[0], b.coordinates[1], color);
          }
          for (const n of g.nodes || []) {
            const [sx, sy] = worldToScreen(n.coordinates[0], n.coordinates[1]);
            const c = n.kind === 'source' ? '#2ecc71' : n.kind === 'load' ? '#e74c3c' : '#3498db';
            ctx.fillStyle = c;
            ctx.beginPath(); ctx.arc(sx, sy, 7, 0, Math.PI * 2); ctx.fill();
            if (labels) {
              ctx.fillStyle = '#fff'; ctx.font = '11px system-ui';
              ctx.fillText(n.id, sx + 9, sy + 4);
            }
            hitList.push({
              kind: 'point', x: n.coordinates[0], y: n.coordinates[1], r: 10,
              payload: { id: n.id, layerId: layer.id, geomType: 'network-node', properties: n, source: f.source, license: f.license },
            });
          }
        }
        if (g.type === 'particles') {
          const byId = {};
          for (const it of g.items || []) {
            if (tNow != null && it.t != null && it.t > tNow) continue;
            (byId[it.id] || (byId[it.id] = [])).push(it);
          }
          ctx.strokeStyle = color; ctx.lineWidth = 2;
          for (const id of Object.keys(byId)) {
            const items = byId[id].slice().sort((a, b) => (a.t || 0) - (b.t || 0));
            ctx.beginPath();
            items.forEach((it, i) => {
              const [sx, sy] = worldToScreen(it.coordinates[0], it.coordinates[1]);
              if (i === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
            });
            ctx.stroke();
            const last = items[items.length - 1];
            if (last) {
              const [sx, sy] = worldToScreen(last.coordinates[0], last.coordinates[1]);
              ctx.fillStyle = color;
              ctx.beginPath(); ctx.arc(sx, sy, 4, 0, Math.PI * 2); ctx.fill();
            }
          }
        }
      }

      const drawn = doCluster && pointBuf.length >= 12 ? clusterPoints(pointBuf, 48) : pointBuf.map(p => ({ type: 'single', p }));
      for (const item of drawn) {
        if (item.type === 'cluster') {
          const [sx, sy] = worldToScreen(item.x, item.y);
          ctx.fillStyle = color;
          ctx.beginPath(); ctx.arc(sx, sy, 12, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#051018'; ctx.font = 'bold 11px system-ui';
          ctx.textAlign = 'center'; ctx.fillText(String(item.count), sx, sy + 4);
          ctx.textAlign = 'left';
          hitList.push({ kind: 'cluster', x: item.x, y: item.y, r: 14, items: item.items });
        } else {
          const p = item.p;
          const [sx, sy] = worldToScreen(p.x, p.y);
          ctx.fillStyle = p.color;
          ctx.beginPath(); ctx.arc(sx, sy, 6, 0, Math.PI * 2); ctx.fill();
          if (labels) {
            const lab = (p.feature.properties && (p.feature.properties.label || p.feature.properties.kind)) || p.feature.id;
            ctx.fillStyle = '#dce3ea'; ctx.font = '12px system-ui';
            ctx.fillText(lab, sx + 8, sy - 8);
          }
          hitList.push({
            kind: 'point', x: p.x, y: p.y, r: 9,
            payload: {
              id: p.feature.id, layerId: p.layerId, geomType: 'point',
              properties: p.feature.properties, source: p.feature.source, license: p.feature.license,
            },
          });
        }
      }
    }
  }

  function distToSeg(px, py, ax, ay, bx, by) {
    const dx = bx - ax, dy = by - ay;
    const l2 = dx * dx + dy * dy || 1;
    let t = ((px - ax) * dx + (py - ay) * dy) / l2;
    t = Math.max(0, Math.min(1, t));
    const qx = ax + t * dx, qy = ay + t * dy;
    return Math.hypot(px - qx, py - qy);
  }

  function pick(sx, sy) {
    const [wx, wy] = screenToWorld(sx, sy);
    let best = null, bestD = Infinity;
    for (const h of hitList) {
      if (h.kind === 'point' || h.kind === 'cluster') {
        const [hx, hy] = worldToScreen(h.x, h.y);
        const d = Math.hypot(sx - hx, sy - hy);
        if (d <= (h.r || 8) && d < bestD) { bestD = d; best = h; }
      }
      if (h.kind === 'line' && h.coords) {
        for (let i = 0; i < h.coords.length - 1; i++) {
          const a = h.coords[i], b = h.coords[i + 1];
          const d = distToSeg(wx, wy, a[0], a[1], b[0], b[1]);
          const thresh = 8 / view.scale;
          if (d < thresh && d < bestD) { bestD = d; best = h; }
        }
      }
    }
    return best;
  }

  function ensureMap() {
    if (map) return;
    map = L.map('map', { zoomControl: true });
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
      attribution: '&copy; OpenStreetMap &copy; CARTO',
      maxZoom: 19,
    }).addTo(map);
    mapLayerGroup = L.layerGroup().addTo(map);
  }

  function rebuildMap() {
    const place = placementOf();
    if (!place) {
      status.textContent = 'Geo basemap needs document placement';
      setMode('local');
      return;
    }
    ensureMap();
    mapLayerGroup.clearLayers();
    const bounds = [];
    for (const layer of doc.layers || []) {
      if (enabled[layer.id] === false) continue;
      const color = (layer.style_hint && layer.style_hint.color) || '#2dd4bf';
      for (const f of layer.features || []) {
        const g = f.geometry || {};
        if (g.type === 'point') {
          const ll = localToLonLat(place, g.coordinates[0], g.coordinates[1]);
          const m = L.circleMarker([ll.lat, ll.lon], { radius: 6, color, fillColor: color, fillOpacity: 0.85 });
          m.on('click', () => showDetail({
            id: f.id, layerId: layer.id, geomType: 'point',
            properties: f.properties, source: f.source, license: f.license,
          }));
          mapLayerGroup.addLayer(m);
          bounds.push([ll.lat, ll.lon]);
        }
        if (g.type === 'line' || g.type === 'polygon') {
          const latlngs = (g.coordinates || []).map(c => {
            const ll = localToLonLat(place, c[0], c[1]);
            return [ll.lat, ll.lon];
          });
          const layerObj = g.type === 'polygon'
            ? L.polygon(latlngs, { color, weight: 2, fillOpacity: 0.2 })
            : L.polyline(latlngs, { color, weight: 3 });
          layerObj.on('click', () => showDetail({
            id: f.id, layerId: layer.id, geomType: g.type,
            properties: f.properties, source: f.source, license: f.license,
          }));
          mapLayerGroup.addLayer(layerObj);
          bounds.push(...latlngs);
        }
        if (g.type === 'network') {
          const nodes = Object.fromEntries((g.nodes || []).map(n => [n.id, n]));
          for (const e of g.edges || []) {
            const a = nodes[e.from], b = nodes[e.to];
            if (!a || !b) continue;
            const la = localToLonLat(place, a.coordinates[0], a.coordinates[1]);
            const lb = localToLonLat(place, b.coordinates[0], b.coordinates[1]);
            mapLayerGroup.addLayer(L.polyline([[la.lat, la.lon], [lb.lat, lb.lon]], { color, weight: 3 }));
            bounds.push([la.lat, la.lon], [lb.lat, lb.lon]);
          }
          for (const n of g.nodes || []) {
            const ll = localToLonLat(place, n.coordinates[0], n.coordinates[1]);
            const c = n.kind === 'source' ? '#2ecc71' : n.kind === 'load' ? '#e74c3c' : '#3498db';
            const m = L.circleMarker([ll.lat, ll.lon], { radius: 7, color: c, fillColor: c, fillOpacity: 0.9 });
            m.on('click', () => showDetail({ id: n.id, layerId: layer.id, geomType: 'network-node', properties: n }));
            mapLayerGroup.addLayer(m);
            bounds.push([ll.lat, ll.lon]);
          }
        }
      }
    }
    if (bounds.length) map.fitBounds(bounds, { padding: [30, 30] });
    else map.setView([place.lat_deg, place.lon_deg], 12);
  }

  function setMode(m) {
    mode = m;
    const mapEl = document.getElementById('map');
    if (m === 'geo') {
      mapEl.classList.add('active');
      canvas.classList.add('hidden');
      rebuildMap();
    } else {
      mapEl.classList.remove('active');
      canvas.classList.remove('hidden');
      draw();
    }
  }

  function renderLayerToggles() {
    layerBox.innerHTML = '';
    if (!doc) return;
    for (const layer of doc.layers || []) {
      if (enabled[layer.id] === undefined) enabled[layer.id] = true;
      const lab = document.createElement('label');
      const cb = document.createElement('input');
      cb.type = 'checkbox';
      cb.checked = enabled[layer.id];
      cb.addEventListener('change', () => {
        enabled[layer.id] = cb.checked;
        if (mode === 'geo') rebuildMap(); else draw();
      });
      lab.appendChild(cb);
      lab.appendChild(document.createTextNode(`${layer.title || layer.id} (${layer.type})`));
      layerBox.appendChild(lab);
    }
  }

  function loadDoc(obj) {
    doc = obj;
    enabled = {};
    const place = placementOf();
    status.textContent = `${doc.title || doc.id || 'layer'}` +
      (place ? ` · ${place.lat_deg}, ${place.lon_deg}` : '') +
      ` · ${(doc.modules || []).join(', ') || doc.source || ''}`;
    renderLayerToggles();
    rebuildTime();
    showDetail(null);
    if (mode === 'geo') rebuildMap();
    else fit();
  }

  async function loadCatalog() {
    const base = document.getElementById('apiBase').value.replace(/\/$/, '');
    status.textContent = 'Fetching catalog…';
    const res = await fetch(base + '/api/layers');
    if (!res.ok) throw new Error('catalog HTTP ' + res.status);
    const data = await res.json();
    datasetSelect.innerHTML = '';
    for (const ds of data.datasets || []) {
      const opt = document.createElement('option');
      opt.value = ds.id;
      opt.textContent = ds.title || ds.id;
      datasetSelect.appendChild(opt);
    }
    status.textContent = `${(data.datasets || []).length} dataset(s)`;
  }

  async function loadSelectedDataset() {
    const id = datasetSelect.value;
    if (!id) return;
    const base = document.getElementById('apiBase').value.replace(/\/$/, '');
    const res = await fetch(base + '/api/layers/' + encodeURIComponent(id));
    if (!res.ok) throw new Error('layer HTTP ' + res.status);
    loadDoc(await res.json());
  }

  document.getElementById('file').addEventListener('change', async (ev) => {
    const f = ev.target.files && ev.target.files[0];
    if (!f) return;
    try { loadDoc(JSON.parse(await f.text())); }
    catch (e) { status.textContent = 'Failed to parse JSON'; }
  });
  document.getElementById('fit').addEventListener('click', fit);
  document.getElementById('loadCatalog').addEventListener('click', () => loadCatalog().catch(e => { status.textContent = String(e); }));
  document.getElementById('loadDataset').addEventListener('click', () => loadSelectedDataset().catch(e => { status.textContent = String(e); }));
  datasetSelect.addEventListener('dblclick', () => loadSelectedDataset().catch(e => { status.textContent = String(e); }));
  document.getElementById('modeLocal').addEventListener('click', () => setMode('local'));
  document.getElementById('modeGeo').addEventListener('click', () => setMode('geo'));
  document.getElementById('clusterPts').addEventListener('change', draw);
  document.getElementById('showLabels').addEventListener('change', draw);
  timeSlider.addEventListener('input', () => {
    timeIndex = Number(timeSlider.value) || 0;
    timeLabel.textContent = String(timeValues[timeIndex] ?? '—');
    draw();
  });

  let dragging = false, lastX = 0, lastY = 0;
  canvas.addEventListener('pointerdown', (e) => {
    const rect = canvas.getBoundingClientRect();
    const sx = e.clientX - rect.left, sy = e.clientY - rect.top;
    const hit = pick(sx, sy);
    if (hit) {
      if (hit.kind === 'cluster') {
        showDetail({ id: 'cluster', geomType: 'cluster', properties: { count: hit.items.length }, items: hit.items.map(i => i.feature.id) });
      } else if (hit.payload) showDetail(hit.payload);
      else if (hit.feature) showDetail({
        id: hit.feature.id, layerId: hit.layerId, geomType: hit.kind,
        properties: hit.feature.properties, source: hit.feature.source, license: hit.feature.license,
      });
    }
    dragging = true; lastX = e.clientX; lastY = e.clientY;
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointerup', () => { dragging = false; });
  canvas.addEventListener('pointermove', (e) => {
    if (!dragging || mode === 'geo') return;
    view.ox += e.clientX - lastX;
    view.oy += e.clientY - lastY;
    lastX = e.clientX; lastY = e.clientY;
    draw();
  });
  canvas.addEventListener('wheel', (e) => {
    if (mode === 'geo') return;
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.1 : 0.9;
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    const wx = (mx - view.ox) / view.scale;
    const wy = (view.oy - my) / view.scale;
    view.scale *= factor;
    view.ox = mx - wx * view.scale;
    view.oy = my + wy * view.scale;
    draw();
  }, { passive: false });

  resize();
  (async function bootFromQuery() {
    const q = new URLSearchParams(location.search);
    if (q.get('api')) document.getElementById('apiBase').value = q.get('api');
    try {
      await loadCatalog();
      if (q.get('dataset')) {
        datasetSelect.value = q.get('dataset');
        await loadSelectedDataset();
      }
    } catch (e) {
      if (q.get('api') || q.get('dataset')) status.textContent = String(e);
    }
  })();
})();
