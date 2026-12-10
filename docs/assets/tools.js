/* Shared helpers for Veyndesk location tools. Exposes window.VT. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const root = document.documentElement;

  /* theme */
  try { const t = localStorage.getItem('theme'); if (t) root.dataset.theme = t; } catch {}
  document.addEventListener('click', (e) => {
    if (!e.target.closest('#themeBtn')) return;
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
  });
  const y = $('year'); if (y) y.textContent = new Date().getFullYear();

  /* toast + copy */
  let toastTimer;
  function toast(text) {
    const t = $('toast'); if (!t) return;
    t.textContent = text; t.classList.add('show');
    clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove('show'), 1700);
  }
  async function copy(text, label = 'Text') {
    try { await navigator.clipboard.writeText(text); toast(label + ' copied'); }
    catch {
      // Older browsers / non-secure contexts
      const ta = document.createElement('textarea'); ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); toast(label + ' copied'); } catch { toast('Copy failed'); }
      ta.remove();
    }
  }

  async function fetchJson(url, opts = {}) {
    const ctrl = new AbortController();
    const t = setTimeout(() => ctrl.abort(), opts.timeout || 8000);
    try {
      const r = await fetch(url, { signal: ctrl.signal, headers: { Accept: 'application/json' }, referrerPolicy: opts.referrer ? undefined : 'no-referrer' });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return await r.json();
    } finally { clearTimeout(t); }
  }

  /* GPS: watch for a few seconds and keep the most accurate fix */
  function locate({ target = 25, maxMs = 15000, onUpdate } = {}) {
    return new Promise((resolve, reject) => {
      if (!('geolocation' in navigator)) return reject({ code: 0, message: 'This browser cannot read your location.' });
      if (!window.isSecureContext) return reject({ code: 0, message: 'Location needs a secure (https) page.' });
      let best = null, done = false, id = null, lastErr = null;
      const finish = () => {
        if (done) return; done = true;
        if (id !== null) navigator.geolocation.clearWatch(id);
        clearTimeout(timer);
        best ? resolve(best) : reject(lastErr || { code: 3, message: 'No location fix in time.' });
      };
      const timer = setTimeout(finish, maxMs);
      id = navigator.geolocation.watchPosition((p) => {
        const fix = { lat: p.coords.latitude, lng: p.coords.longitude, acc: p.coords.accuracy, alt: p.coords.altitude, speed: p.coords.speed, heading: p.coords.heading, t: p.timestamp };
        if (!best || fix.acc < best.acc) { best = fix; onUpdate && onUpdate(best); }
        if (best.acc <= target) finish();
      }, (err) => {
        lastErr = err;
        if (err.code === 1) { done = true; if (id !== null) navigator.geolocation.clearWatch(id); clearTimeout(timer); reject(err); }
      }, { enableHighAccuracy: true, maximumAge: 0, timeout: maxMs });
    });
  }
  function geoError(err) {
    return ({
      0: err.message,
      1: 'Location access is blocked. Allow location for this site in your browser settings, then try again.',
      2: 'Your device could not find its position. Check that location services are turned on.',
      3: 'It took too long to get a fix. Try near a window or outdoors.',
    })[err && err.code] || (err && err.message) || 'Could not get your location.';
  }

  /* reverse geocoding: OpenStreetMap first, BigDataCloud as fallback */
  const geoCache = new Map();
  async function reverse(lat, lng) {
    const key = lat.toFixed(5) + ',' + lng.toFixed(5);
    if (geoCache.has(key)) return geoCache.get(key);
    const lang = encodeURIComponent((navigator.languages || [navigator.language || 'en']).slice(0, 2).concat('en').join(','));
    let out = null;
    try {
      const d = await fetchJson('https://nominatim.openstreetmap.org/reverse?format=jsonv2&addressdetails=1&zoom=18&lat=' + lat + '&lon=' + lng + '&accept-language=' + lang, { referrer: true });
      const a = d.address || {};
      const street = [a.house_number, a.road || a.pedestrian || a.footway || a.path].filter(Boolean).join(' ');
      const area = a.suburb || a.neighbourhood || a.quarter || a.hamlet || a.village;
      const city = a.city || a.town || a.municipality || a.village || a.county;
      const line1 = street || d.name || area || city;
      const line2 = [street ? area : null, city !== line1 ? city : null, a.state, a.postcode, a.country].filter((x, i, arr) => x && arr.indexOf(x) === i).join(', ');
      out = { line1, line2, full: d.display_name || [line1, line2].filter(Boolean).join(', '), postcode: a.postcode || null, city, area, state: a.state, country: a.country, countryCode: (a.country_code || '').toUpperCase() || null, provider: 'OpenStreetMap' };
    } catch {}
    if (!out || !out.line1) {
      try {
        const d = await fetchJson('https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=' + lat + '&longitude=' + lng + '&localityLanguage=en');
        const line1 = d.locality || d.city;
        const line2 = [d.city !== line1 ? d.city : null, d.principalSubdivision, d.postcode, d.countryName].filter(Boolean).join(', ');
        out = { line1, line2, full: [line1, line2].filter(Boolean).join(', '), postcode: d.postcode || null, city: d.city, area: d.locality, state: d.principalSubdivision, country: d.countryName, countryCode: d.countryCode || null, provider: 'BigDataCloud' };
      } catch {}
    }
    if (out) geoCache.set(key, out);
    return out;
  }

  /* forward geocoding (search) */
  async function search(q, limit = 5) {
    const lang = encodeURIComponent((navigator.languages || [navigator.language || 'en']).slice(0, 2).concat('en').join(','));
    const d = await fetchJson('https://nominatim.openstreetmap.org/search?format=jsonv2&addressdetails=1&limit=' + limit + '&q=' + encodeURIComponent(q) + '&accept-language=' + lang, { referrer: true });
    return d.map((r) => ({ lat: +r.lat, lng: +r.lon, name: r.display_name, postcode: r.address && r.address.postcode, bbox: r.boundingbox && r.boundingbox.map(Number) }));
  }

  /* IP geolocation (keyless, CORS) */
  const IP_PROVIDERS = [
    { name: 'ipwho.is', url: (ip) => 'https://ipwho.is/' + (ip ? encodeURIComponent(ip) : ''),
      parse: (d) => { if (d.success === false) throw new Error(d.message || 'failed');
        return { ip: d.ip, type: d.type, city: d.city, region: d.region, country: d.country, countryCode: d.country_code, lat: d.latitude, lng: d.longitude, postcode: d.postal, timezone: d.timezone && d.timezone.id, asn: d.connection && d.connection.asn ? String(d.connection.asn) : null, isp: d.connection && (d.connection.isp || d.connection.org) }; } },
    { name: 'ipapi.co', url: (ip) => 'https://ipapi.co/' + (ip ? encodeURIComponent(ip) + '/' : '') + 'json/',
      parse: (d) => { if (d.error) throw new Error(d.reason || 'failed');
        return { ip: d.ip, type: d.version, city: d.city, region: d.region, country: d.country_name, countryCode: d.country_code, lat: d.latitude, lng: d.longitude, postcode: d.postal, timezone: d.timezone, asn: d.asn ? String(d.asn).replace(/^AS/i, '') : null, isp: d.org }; } },
    { name: 'GeoJS', url: (ip) => 'https://get.geojs.io/v1/ip/geo' + (ip ? '/' + encodeURIComponent(ip) : '') + '.json',
      parse: (d) => ({ ip: d.ip, type: null, city: d.city, region: d.region, country: d.country, countryCode: d.country_code, lat: +d.latitude, lng: +d.longitude, postcode: null, timezone: d.timezone, asn: d.asn ? String(d.asn) : null, isp: d.organization_name || d.organization }) },
  ];
  async function ipInfo(ip = '') {
    for (const p of IP_PROVIDERS) {
      try { const r = p.parse(await fetchJson(p.url(ip))); if (r.ip) return { ...r, provider: p.name }; } catch {}
    }
    throw new Error('Could not reach the IP lookup services. An ad blocker may be blocking them.');
  }

  function flagImg(code, size = 28) {
    return code && /^[A-Za-z]{2}$/.test(code)
      ? '<img class="flag" alt="" width="' + size + '" height="' + Math.round(size * .75) + '" style="border-radius:4px;vertical-align:-4px;box-shadow:0 0 0 1px var(--border)" src="https://flagcdn.com/w40/' + code.toLowerCase() + '.png" onerror="this.remove()">'
      : '';
  }

  /* Leaflet map with street / satellite layers */
  function makeMap(el, { satellite = false } = {}) {
    if (typeof L === 'undefined') { el.innerHTML = '<p class="msg center" style="padding:24px">The map could not load.</p>'; return null; }
    const m = L.map(el, { zoomControl: true, worldCopyJump: true, tap: true }).setView([20, 0], 2);
    const street = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, subdomains: 'abc', attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' });
    const sat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { maxZoom: 19, attribution: 'Imagery &copy; Esri, Maxar, Earthstar Geographics' });
    (satellite ? sat : street).addTo(m);
    if (satellite) el.classList.add('sat');
    m.setBase = (kind) => {
      if (kind === 'sat') { m.removeLayer(street); sat.addTo(m); el.classList.add('sat'); }
      else { m.removeLayer(sat); street.addTo(m); el.classList.remove('sat'); }
    };
    return m;
  }
  const accent = () => getComputedStyle(root).getPropertyValue('--accent').trim() || '#2f6bff';

  window.VT = { $, esc, toast, copy, fetchJson, locate, geoError, reverse, search, ipInfo, flagImg, makeMap, accent };
})();
