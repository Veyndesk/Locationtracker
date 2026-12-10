#!/usr/bin/env python3
"""Builds the static tool pages under docs/<slug>/index.html.

Each page shares the header, footer, SEO tags and "more tools" grid. Run:
    python3 scripts/build_tools.py
"""
import json
import pathlib
import html

ROOT = pathlib.Path(__file__).resolve().parent.parent / "docs"
BASE = "https://veyndesk.github.io/Locationtracker/"
TODAY = "2026-12-10"

TOOLS = [
    # slug, icon, name, short description
    ("", "📍", "Where am I?", "See your current address, city and GPS coordinates on a map."),
    ("zip-code/", "📮", "My ZIP / postal code", "Find the postal code where you are, or for any place."),
    ("my-ip/", "🌐", "What is my IP?", "Your public IPv4 and IPv6 address, internet provider and VPN check."),
    ("compass/", "🧭", "Compass & Qibla", "Online compass for your phone, with the Qibla direction."),
    ("share-location/", "📤", "Share my location", "Send your exact location by WhatsApp, link or QR code."),
    ("land-area/", "📐", "Land area calculator", "Measure land on a satellite map in perches, acres and hectares."),
    ("#lookup", "🔎", "IP address lookup", "See the city and ISP that any IP address belongs to."),
]

LOGO = ('<svg class="logo" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#2f6bff"/>'
        '<circle cx="16" cy="16" r="10" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="2"/>'
        '<circle cx="16" cy="16" r="4.5" fill="#fff"/></svg>')
MOON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>')
GRID = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>')


def tool_href(slug, depth):
    up = "../" * depth
    if slug.startswith("#"):
        return up + slug
    return up + slug if slug else (up or "./")


def tools_grid(current, depth):
    out = []
    for slug, icon, name, desc in TOOLS:
        cur = ' aria-current="page"' if slug == current else ""
        out.append(f'<a class="tool" href="{tool_href(slug, depth)}"{cur}><span class="ic" aria-hidden="true">{icon}</span>'
                   f'<div><b>{html.escape(name)}</b><span>{html.escape(desc)}</span></div></a>')
    return '<div class="tools">' + "".join(out) + "</div>"


def page(p):
    slug, depth = p["slug"], p.get("depth", 1)
    up = "../" * depth
    url = BASE + slug
    faq = p.get("faq", [])
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebApplication", "name": p["app_name"], "url": url, "description": p["description"],
             "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any (web browser)",
             "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
             "image": BASE + "og-image.png", "publisher": {"@type": "Organization", "name": "Veyndesk", "url": "https://veyndesk.github.io/"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Location tools", "item": BASE + "tools/"},
                {"@type": "ListItem", "position": 2, "name": p["app_name"], "item": url}]},
        ],
    }
    if faq:
        ld["@graph"].append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})

    steps = "".join(f'<div class="card"><h3><b>{i}</b>{html.escape(t)}</h3><p>{d}</p></div>'
                    for i, (t, d) in enumerate(p.get("steps", []), 1))
    faq_html = "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in faq)
    info = ""
    if steps:
        info += f'<div><h2>{html.escape(p.get("steps_title", "How it works"))}</h2></div><div class="steps">{steps}</div>'
    if faq_html:
        info += f'<div class="card faq"><h2 style="font-size:18px;margin:0 0 14px">Frequently asked questions</h2>{faq_html}</div>'

    head_extra = p.get("head", "")
    if p.get("leaflet"):
        head_extra += f'<link rel="stylesheet" href="{up}vendor/leaflet/leaflet.css">'
    scripts = ""
    if p.get("leaflet"):
        scripts += f'<script src="{up}vendor/leaflet/leaflet.js"></script>'
    for s in p.get("scripts", []):
        scripts += f'<script src="{up}{s}"></script>'
    crumbs = "" if slug == "tools/" else (
        f'<p class="crumbs"><a href="{up}tools/">Location tools</a> › {html.escape(p["app_name"])}</p>')

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(p["title"])}</title>
<meta name="description" content="{html.escape(p["description"])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#f5f6f8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b0d12" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Veyndesk">
<meta property="og:title" content="{html.escape(p["title"])}">
<meta property="og:description" content="{html.escape(p["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<link rel="manifest" href="{up}site.webmanifest">
<link rel="stylesheet" href="{up}assets/tools.css">
{head_extra}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{p.get("css", "")}</style>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{up}">{LOGO}<span>Location Tools<small>by Veyndesk</small></span></a>
    <div class="spacer"></div>
    <a class="btn small-btn" href="{up}tools/" aria-label="All tools">{GRID}<span>All tools</span></a>
    <button class="icon-btn" id="themeBtn" aria-label="Toggle dark mode">{MOON}</button>
  </div>
</header>
<main class="wrap">
  {crumbs}
  <div class="hero"><h1>{html.escape(p["h1"])}</h1><p>{p["intro"]}</p></div>
  {p["body"]}
  <section class="info">
    {info}
    {"" if p.get("no_more") else '<div><h2>More free location tools</h2></div>' + tools_grid(slug, depth)}
  </section>
</main>
<footer>
  <div class="wrap">
    <span>© <span id="year"></span> <a href="https://veyndesk.github.io/">Veyndesk</a></span>
    <a href="{up}">Where am I?</a>
    <a href="{up}tools/">All tools</a>
    <a href="https://github.com/veyndesk/Locationtracker" rel="noopener">Source on GitHub</a>
    <span>Nothing you do here is stored.</span>
  </div>
</footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="{up}assets/tools.js"></script>
{scripts}
<script>
{p.get("js", "")}
</script>
</body>
</html>
"""


PAGES = []

# --------------------------------------------------------------------------- ZIP code
PAGES.append(dict(
    slug="zip-code/", app_name="ZIP / postal code finder",
    title="What Is My ZIP Code? Find My Postal Code Now",
    description="Find your ZIP or postal code instantly from where you are, or search the postal code of any address, city or place. Free, no sign-up.",
    h1="What is my ZIP code?",
    intro="Find the postal code where you are right now, or search for any address or town.",
    body="""
<div class="stack">
  <div class="result" aria-live="polite">
    <div class="k" id="zipK">Your ZIP / postal code</div>
    <div class="v" id="zip"><span class="skeleton"></span></div>
    <p class="sub" id="zipSub">Checking your area…</p>
    <div class="row">
      <button class="primary big-btn" id="gpsBtn">📍 Use my exact location</button>
      <button class="big-btn hidden" id="copyZip">Copy</button>
    </div>
  </div>
  <div class="card hidden" id="addrCard">
    <div class="card-h"><h2>Your address</h2></div>
    <p id="addr" style="margin:0;font-size:16px"></p>
  </div>
  <div class="card">
    <div class="card-h"><h2>Find the postal code of any place</h2></div>
    <form id="searchForm" class="row" autocomplete="off">
      <input type="search" id="q" class="grow" placeholder="Street, town or city, e.g. Kandy" aria-label="Place to search" enterkeyhint="search">
      <button class="primary" type="submit" id="searchBtn">Search</button>
    </form>
    <div id="results" class="stack" style="margin-top:12px"></div>
  </div>
</div>""",
    css=""".hit{display:flex;gap:12px;align-items:center;justify-content:space-between;padding:12px 14px;border:1px solid var(--border);border-radius:12px;background:var(--surface-2)}
.hit b{font-family:var(--mono);font-size:20px;white-space:nowrap}.hit span{font-size:14px;color:var(--muted);min-width:0}""",
    js=r"""
const { $, esc, copy, locate, geoError, reverse, search, ipInfo } = VT;
let current = null;
function show(code, sub, kind) {
  $('zipK').textContent = kind === 'gps' ? 'Your postal code' : kind === 'ip' ? 'Your approximate postal code' : 'Your ZIP / postal code';
  $('zip').textContent = code || '—';
  $('zipSub').textContent = sub;
  current = code;
  $('copyZip').classList.toggle('hidden', !code);
}
ipInfo().then((d) => {
  if (current) return;
  const place = [d.city, d.country].filter(Boolean).join(', ');
  if (d.postcode) show(d.postcode, 'Approximate, for ' + place + ', from your internet connection. Use your exact location to be sure.', 'ip');
  else show('', 'Near ' + place + '. Use your exact location to get your postal code.', 'ip');
}).catch(() => { if (!current) show('', 'Tap the button to find your postal code.', ''); });

$('gpsBtn').addEventListener('click', async () => {
  const b = $('gpsBtn'); b.disabled = true; b.textContent = 'Finding you…';
  try {
    const fix = await locate({ target: 50, maxMs: 12000 });
    const a = await reverse(fix.lat, fix.lng);
    if (!a) throw { message: 'The address service did not answer. Try again in a moment.' };
    $('addrCard').classList.remove('hidden'); $('addr').textContent = a.full;
    if (a.postcode) show(a.postcode, [a.area, a.city, a.country].filter((x, i, r) => x && r.indexOf(x) === i).join(', '), 'gps');
    else show('', 'No postal code is listed for this exact spot. Try searching your town below.', 'gps');
  } catch (e) {
    show(current, geoError(e), '');
  } finally { b.disabled = false; b.textContent = '📍 Use my exact location'; }
});
$('copyZip').addEventListener('click', () => current && copy(current, 'Postal code'));

$('searchForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const q = $('q').value.trim(); if (!q) return;
  const out = $('results'); out.innerHTML = '<p class="msg">Searching…</p>';
  try {
    const hits = await search(q, 5);
    if (!hits.length) { out.innerHTML = '<p class="msg">No places found. Try adding the town or country.</p>'; return; }
    for (const h of hits) if (!h.postcode) { const a = await reverse(h.lat, h.lng); h.postcode = a && a.postcode; }
    out.innerHTML = hits.map((h) => '<div class="hit"><span>' + esc(h.name) + '</span>' +
      (h.postcode ? '<b>' + esc(h.postcode) + '</b>' : '<span>no code listed</span>') + '</div>').join('');
  } catch { out.innerHTML = '<p class="msg bad">The search service did not answer. Try again.</p>'; }
});
""",
    steps=[("Open the page", "Your approximate postal code appears from your internet connection."),
           ("Tap “Use my exact location”", "Allow location access to get the postal code for the exact spot you are standing."),
           ("Or search any place", "Type a street, town or city to see its postal code.")],
    faq=[("What is my ZIP code?", "Tap “Use my exact location” and allow location access. The tool reads your position and shows the postal code of the address you are at."),
         ("Is a postal code the same as a ZIP code?", "Yes. “ZIP code” is the name used in the United States. Most other countries, including Sri Lanka, the UK and India, call it a postal code, postcode or PIN code."),
         ("Why is the first code only approximate?", "Before you allow location access, the code comes from your internet connection, which usually only knows your city. Your exact location gives the correct code."),
         ("Is my location saved?", "No. Everything happens in your browser and nothing is stored.")],
))

# --------------------------------------------------------------------------- My IP
PAGES.append(dict(
    slug="my-ip/", app_name="What is my IP address",
    title="What Is My IP Address? See My Public IPv4 & IPv6",
    description="See your public IP address (IPv4 and IPv6), internet provider, location and whether you are on a VPN or proxy. Free and instant.",
    h1="What is my IP address?",
    intro="Your public IP address is how websites see your connection. Here it is, with your provider and location.",
    body="""
<div class="stack">
  <div class="result" aria-live="polite">
    <div class="k">Your public IP address</div>
    <div class="v mono" id="ip"><span class="skeleton"></span></div>
    <p class="sub" id="ipSub">Checking your connection…</p>
    <div class="row"><button class="primary big-btn" id="copyIp" disabled>Copy IP</button></div>
  </div>
  <div class="card">
    <div class="card-h"><h2>Connection details</h2></div>
    <dl class="kv">
      <dt>IPv4</dt><dd id="v4">…</dd>
      <dt>IPv6</dt><dd id="v6">…</dd>
      <dt>Provider</dt><dd id="isp">…</dd>
      <dt>Location</dt><dd id="loc">…</dd>
      <dt>Timezone</dt><dd id="tz">…</dd>
      <dt>VPN / proxy</dt><dd id="vpn">…</dd>
    </dl>
    <p class="msg">The location is where your provider registered this address, usually your city, not your exact spot. For that, use <a href="../">Where am I?</a></p>
  </div>
  <a class="btn" href="../#lookup">🔎 Look up a different IP address</a>
</div>""",
    js=r"""
const { $, esc, copy, fetchJson, ipInfo, flagImg } = VT;
let main = null;
const set = (id, v) => { $(id).innerHTML = v; };
(async () => {
  let v4 = null, v6 = null;
  try { v4 = (await fetchJson('https://api.ipify.org?format=json')).ip; } catch {}
  try { const x = (await fetchJson('https://api64.ipify.org?format=json')).ip; if (x && x.includes(':')) v6 = x; } catch {}
  let info = null;
  try { info = await ipInfo(v4 || v6 || ''); } catch {}
  if (!v4 && info && info.ip && !info.ip.includes(':')) v4 = info.ip;
  if (!v6 && info && info.ip && info.ip.includes(':')) v6 = info.ip;
  main = v4 || v6;
  set('ip', main ? esc(main) : '—');
  $('ip').style.fontSize = main && main.length > 20 ? 'clamp(18px,5.2vw,30px)' : '';
  $('copyIp').disabled = !main;
  set('v4', v4 ? esc(v4) : '<span class="muted">not available</span>');
  set('v6', v6 ? esc(v6) : '<span class="muted">not available on this connection</span>');
  if (info) {
    set('ipSub', esc([info.isp, [info.city, info.country].filter(Boolean).join(', ')].filter(Boolean).join(' · ')));
    set('isp', esc(info.isp || '—') + (info.asn ? ' · AS' + esc(info.asn) : ''));
    set('loc', flagImg(info.countryCode, 20) + ' ' + esc([info.city, info.region, info.country].filter(Boolean).join(', ') || '—'));
    set('tz', esc(info.timezone || '—'));
  } else {
    set('ipSub', 'Could not load provider details. An ad blocker may be blocking them.');
    ['isp', 'loc', 'tz'].forEach((id) => set(id, '—'));
  }
  try {
    const s = await fetchJson('https://api.ipapi.is/?q=' + encodeURIComponent(main));
    const flags = [s.is_vpn && 'VPN', s.is_proxy && 'proxy', s.is_tor && 'Tor', s.is_datacenter && 'data centre / hosting'].filter(Boolean);
    set('vpn', flags.length ? '<span class="chip warn"><i></i>Likely ' + esc(flags.join(', ')) + '</span>' : '<span class="chip good"><i></i>No VPN or proxy detected</span>');
  } catch { set('vpn', '<span class="muted">check unavailable</span>'); }
})();
$('copyIp').addEventListener('click', () => main && copy(main, 'IP address'));
""",
    steps=[("Open this page", "Your public IP address appears straight away."),
           ("Check the details", "See your provider, your IPv6 address if you have one, and whether a VPN is detected."),
           ("Copy it", "Tap “Copy IP” to paste it into a support chat, router setup or firewall rule.")],
    faq=[("What is my IP address?", "It is the public address your internet provider gives your connection. Every website you visit sees it. This page shows it at the top."),
         ("What is the difference between IPv4 and IPv6?", "IPv4 addresses look like 112.134.10.20. IPv6 addresses are longer, like 2402:4000:1234::1. Many connections have both; some only have IPv4."),
         ("Can someone find my home from my IP?", "Not exactly. An IP address usually points to your city or your provider's office, not your house."),
         ("Why does it say VPN detected?", "Your address belongs to a VPN, proxy or hosting company, so websites see that company instead of your home connection.")],
))

# --------------------------------------------------------------------------- Compass
PAGES.append(dict(
    slug="compass/", app_name="Online compass & Qibla finder",
    title="Online Compass & Qibla Direction – Free Compass for Your Phone",
    description="Use your phone as a compass online. See which way you are facing in degrees and find the Qibla direction to Mecca from where you are. No app needed.",
    h1="Online compass & Qibla direction",
    intro="Hold your phone flat and see which way you are facing. Turn until the green marker is at the top to face the Qibla.",
    body="""
<div class="grid2">
  <div class="card center">
    <div class="dialwrap">
      <div class="pointer" aria-hidden="true"></div>
      <svg id="dial" class="dial" viewBox="0 0 300 300" aria-hidden="true"></svg>
      <div class="readout"><b id="deg">—</b><span id="card">Tap start</span></div>
    </div>
    <p class="sub" id="facing" style="min-height:1.5em;margin:12px 0 10px"></p>
    <div class="row" style="justify-content:center">
      <button class="primary big-btn" id="startBtn">🧭 Start compass</button>
    </div>
    <p class="msg" id="compassMsg">Works on phones and tablets with a compass sensor.</p>
  </div>
  <div class="stack">
    <div class="result">
      <div class="k">Qibla direction</div>
      <div class="v" id="qibla">—</div>
      <p class="sub" id="qiblaSub">Finding your location…</p>
      <div class="row"><button class="big-btn" id="qiblaGps">📍 Use my exact location</button></div>
    </div>
    <div class="note"><b>Tips for an accurate reading</b><ul>
      <li>Hold the phone flat, screen facing up.</li>
      <li>Keep away from metal, magnets, cars and speakers.</li>
      <li>If the reading jumps, move the phone in a figure-8 a few times to calibrate.</li></ul></div>
  </div>
</div>""",
    css=""".dialwrap{position:relative;width:min(300px,82vw);aspect-ratio:1;margin:8px auto 0}
.dial{width:100%;height:100%;transition:transform .12s linear}
.pointer{position:absolute;left:50%;top:-6px;transform:translateX(-50%);width:0;height:0;border-left:11px solid transparent;border-right:11px solid transparent;border-top:18px solid var(--bad);z-index:2}
.readout{position:absolute;inset:0;display:grid;place-content:center;text-align:center;pointer-events:none}
.readout b{font-size:clamp(34px,10vw,46px);font-weight:750;letter-spacing:-.03em;font-family:var(--mono)}
.readout span{color:var(--muted);font-weight:600}
.dial .ring{fill:var(--surface-2);stroke:var(--border);stroke-width:2}
.dial .tick{stroke:var(--muted);stroke-width:1.5}.dial .tick.major{stroke:var(--text);stroke-width:2.5}
.dial text{fill:var(--text);font:700 20px system-ui;text-anchor:middle;dominant-baseline:middle}
.dial text.n{fill:var(--bad)}.dial text.small{font-size:12px;fill:var(--muted);font-weight:600}
.dial .qmark{fill:var(--good)}
.onqibla .dialwrap{filter:drop-shadow(0 0 18px color-mix(in srgb,var(--good) 60%,transparent))}""",
    js=r"""
const { $, locate, geoError, ipInfo } = VT;
const KAABA = [21.422487, 39.826206];
const toRad = (d) => d * Math.PI / 180, toDeg = (r) => r * 180 / Math.PI;
function bearing(lat1, lon1, lat2, lon2) {
  const y = Math.sin(toRad(lon2 - lon1)) * Math.cos(toRad(lat2));
  const x = Math.cos(toRad(lat1)) * Math.sin(toRad(lat2)) - Math.sin(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.cos(toRad(lon2 - lon1));
  return (toDeg(Math.atan2(y, x)) + 360) % 360;
}
function distKm(lat1, lon1, lat2, lon2) {
  const a = Math.sin(toRad(lat2 - lat1) / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(toRad(lon2 - lon1) / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.sqrt(a));
}
const NAMES = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW'];
const cardinal = (d) => NAMES[Math.round(d / 22.5) % 16];

// draw dial
(function drawDial() {
  let s = '<circle class="ring" cx="150" cy="150" r="146"/>';
  for (let d = 0; d < 360; d += 5) {
    const major = d % 30 === 0, r1 = major ? 124 : 132, a = toRad(d);
    s += '<line class="tick' + (major ? ' major' : '') + '" x1="' + (150 + r1 * Math.sin(a)) + '" y1="' + (150 - r1 * Math.cos(a)) +
      '" x2="' + (150 + 142 * Math.sin(a)) + '" y2="' + (150 - 142 * Math.cos(a)) + '"/>';
  }
  [['N', 0], ['E', 90], ['S', 180], ['W', 270]].forEach(([t, d]) => {
    const a = toRad(d); s += '<text class="' + (t === 'N' ? 'n' : '') + '" x="' + (150 + 104 * Math.sin(a)) + '" y="' + (150 - 104 * Math.cos(a)) + '">' + t + '</text>';
  });
  [30, 60, 120, 150, 210, 240, 300, 330].forEach((d) => { const a = toRad(d); s += '<text class="small" x="' + (150 + 106 * Math.sin(a)) + '" y="' + (150 - 106 * Math.cos(a)) + '">' + d + '</text>'; });
  s += '<g id="qg" style="display:none"><circle class="qmark" r="13" cx="150" cy="22"/><text x="150" y="23" style="font-size:14px;fill:#fff">🕋</text></g>';
  $('dial').innerHTML = s;
})();

let qibla = null, heading = null, smooth = null, gotEvent = false;
function setQibla(lat, lng, label) {
  qibla = bearing(lat, lng, KAABA[0], KAABA[1]);
  $('qibla').textContent = Math.round(qibla) + '° ' + cardinal(qibla);
  $('qiblaSub').textContent = label + ' · ' + Math.round(distKm(lat, lng, KAABA[0], KAABA[1])).toLocaleString() + ' km to Mecca';
  const g = document.getElementById('qg'); g.style.display = ''; g.setAttribute('transform', 'rotate(' + qibla + ' 150 150)');
  update();
}
ipInfo().then((d) => { if (qibla === null && d.lat) setQibla(d.lat, d.lng, 'From ' + [d.city, d.country].filter(Boolean).join(', ') + ' (approximate)'); })
  .catch(() => { $('qiblaSub').textContent = 'Tap the button to find your Qibla direction.'; });
$('qiblaGps').addEventListener('click', async () => {
  const b = $('qiblaGps'); b.disabled = true; b.textContent = 'Finding you…';
  try { const f = await locate({ target: 100, maxMs: 10000 }); setQibla(f.lat, f.lng, 'From your exact location'); }
  catch (e) { $('qiblaSub').textContent = geoError(e); }
  finally { b.disabled = false; b.textContent = '📍 Use my exact location'; }
});

function update() {
  if (heading === null) return;
  $('dial').style.transform = 'rotate(' + (-heading) + 'deg)';
  $('deg').textContent = Math.round(heading) + '°';
  $('card').textContent = cardinal(heading);
  if (qibla !== null) {
    const diff = ((qibla - heading + 540) % 360) - 180;
    const on = Math.abs(diff) <= 5;
    document.body.classList.toggle('onqibla', on);
    $('facing').innerHTML = on ? '<b class="good">✓ You are facing the Qibla</b>' :
      'Turn ' + (diff > 0 ? 'right' : 'left') + ' ' + Math.round(Math.abs(diff)) + '° to face the Qibla';
    if (on && !update.buzzed && navigator.vibrate) { navigator.vibrate(60); update.buzzed = true; }
    if (!on) update.buzzed = false;
  }
}
function onOrient(e) {
  let h = null;
  if (typeof e.webkitCompassHeading === 'number') h = e.webkitCompassHeading;            // iOS
  else if (e.absolute && typeof e.alpha === 'number') h = 360 - e.alpha;                   // Android
  if (h === null) return;
  const ang = (screen.orientation && screen.orientation.angle) || window.orientation || 0;
  h = (h + ang + 360) % 360;
  gotEvent = true;
  // smooth on the circle
  if (smooth === null) smooth = h; else { const d = ((h - smooth + 540) % 360) - 180; smooth = (smooth + d * 0.25 + 360) % 360; }
  heading = smooth; update();
}
$('startBtn').addEventListener('click', async () => {
  const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  if (typeof DeviceOrientationEvent !== 'undefined' && typeof DeviceOrientationEvent.requestPermission === 'function') {
    let r = 'granted';
    try { r = await DeviceOrientationEvent.requestPermission(); } catch {}
    // Only iOS truly gates the sensor behind this prompt; elsewhere keep listening regardless.
    if (r !== 'granted' && isIOS) { $('compassMsg').textContent = 'Motion access was not allowed. Close and reopen Safari, then tap Start and choose Allow.'; return; }
  }
  if ('ondeviceorientationabsolute' in window) window.addEventListener('deviceorientationabsolute', onOrient);
  else window.addEventListener('deviceorientation', onOrient);
  $('startBtn').classList.add('hidden');
  $('compassMsg').textContent = 'Hold the phone flat. Move it in a figure-8 if the reading jumps.';
  setTimeout(() => { if (!gotEvent) { $('compassMsg').innerHTML = '<span class="warn">No compass sensor found on this device.</span> Open this page on your phone. The Qibla bearing on the right still works on any device.'; $('card').textContent = 'No sensor'; } }, 2500);
});
""",
    steps=[("Tap “Start compass”", "On iPhone, allow motion access when asked."),
           ("Hold your phone flat", "The red arrow at the top shows the direction you are facing."),
           ("Find the Qibla", "Turn until the green 🕋 marker reaches the red arrow. The page tells you when you are facing it.")],
    faq=[("Does this compass work without an app?", "Yes. It uses your phone's built-in compass sensor through the browser. Nothing to install."),
         ("How do I find the Qibla direction?", "Allow location, then turn until the green Kaaba marker is under the red arrow at the top. The Qibla bearing in degrees is also shown."),
         ("Why does the compass not work on my laptop?", "Most laptops and desktop computers do not have a compass sensor. Open the page on a phone or tablet."),
         ("How accurate is it?", "Usually within a few degrees. Metal objects, magnets and phone cases with magnets can throw it off; calibrate with a figure-8 motion.")],
))

# --------------------------------------------------------------------------- Share location
PAGES.append(dict(
    slug="share-location/", app_name="Share my location", leaflet=True, scripts=["vendor/qrcode/qrcode.js"],
    title="Share My Location – Send Your Exact Location by WhatsApp or Link",
    description="Share your exact current location in seconds. Send a map link by WhatsApp, SMS or email, or show a QR code. No app or account needed.",
    h1="Share my location",
    intro="Send your exact spot to anyone by WhatsApp, link or QR code. They open it in any browser or in Google Maps.",
    body="""
<div id="viewer" class="stack hidden">
  <div class="result">
    <div class="k" id="vK">Shared location</div>
    <div class="v" style="font-size:clamp(24px,6.5vw,34px)" id="vName">…</div>
    <p class="sub" id="vAddr"></p>
    <div class="row">
      <a class="btn primary big-btn" id="vDir" target="_blank" rel="noopener">🧭 Get directions</a>
      <a class="btn big-btn" id="vGmaps" target="_blank" rel="noopener">Open in Google Maps</a>
    </div>
  </div>
  <div class="map" id="vMap"></div>
  <a class="btn" href="./">📤 Share your own location</a>
</div>

<div id="sender" class="stack">
  <div class="result" id="sStart">
    <div class="k">Your location</div>
    <div class="v" style="font-size:clamp(22px,6vw,30px)" id="sAddr">Not found yet</div>
    <p class="sub" id="sSub">Tap the button and allow location access.</p>
    <div class="row"><button class="primary big-btn" id="getBtn">📍 Get my location</button></div>
  </div>
  <div class="grid2 hidden" id="sharePanel">
    <div class="stack">
      <div class="map" id="sMap"></div>
      <p class="msg" style="margin:0">Not quite right? Drag the pin to the exact spot.</p>
    </div>
    <div class="card stack">
      <label class="field">Add a note (optional)<input type="text" id="note" maxlength="60" placeholder="e.g. Blue gate, 2nd floor"></label>
      <a class="btn wa big-btn block" id="waBtn" target="_blank" rel="noopener">WhatsApp</a>
      <div class="row">
        <button class="grow" id="nativeBtn">Share…</button>
        <button class="grow" id="copyBtn">Copy link</button>
        <button class="grow" id="qrBtn">QR code</button>
      </div>
      <div id="qrBox" class="center hidden"><div id="qr" style="display:inline-block;background:#fff;padding:10px;border-radius:12px"></div><p class="msg">Let someone scan this with their phone camera.</p></div>
      <p class="msg" style="margin:0">The link contains only these coordinates. Nothing is stored and the location does not update after you send it.</p>
    </div>
  </div>
</div>""",
    css="#sMap,#vMap{height:min(52vh,420px)}",
    js=r"""
const { $, esc, copy, toast, locate, geoError, reverse, makeMap, accent } = VT;
const PAGE = location.origin + location.pathname;
const params = new URLSearchParams(location.search);
const ll = (params.get('ll') || '').split(',').map(Number);
const pinIcon = () => L.divIcon({ className: '', iconSize: [30, 42], iconAnchor: [15, 40],
  html: '<svg width="30" height="42" viewBox="0 0 30 42"><path d="M15 41s13-13.4 13-25A13 13 0 0 0 2 16c0 11.6 13 25 13 25z" fill="' + accent() + '" stroke="#fff" stroke-width="2.5"/><circle cx="15" cy="16" r="5" fill="#fff"/></svg>' });
const gmaps = (lat, lng) => 'https://www.google.com/maps/search/?api=1&query=' + lat + ',' + lng;

if (ll.length === 2 && ll.every(Number.isFinite) && Math.abs(ll[0]) <= 90 && Math.abs(ll[1]) <= 180) {
  // ---------- viewer ----------
  const [lat, lng] = ll, note = (params.get('n') || '').slice(0, 60);
  $('sender').classList.add('hidden'); $('viewer').classList.remove('hidden');
  document.title = 'Shared location' + (note ? ': ' + note : '');
  $('vName').textContent = note || 'Someone shared this location with you';
  $('vAddr').textContent = lat.toFixed(5) + ', ' + lng.toFixed(5);
  $('vDir').href = 'https://www.google.com/maps/dir/?api=1&destination=' + lat + ',' + lng;
  $('vGmaps').href = gmaps(lat, lng);
  const m = makeMap($('vMap'));
  if (m) { m.setView([lat, lng], 17); L.marker([lat, lng], { icon: pinIcon() }).addTo(m); }
  reverse(lat, lng).then((a) => { if (a) $('vAddr').textContent = a.full; });
} else {
  // ---------- sender ----------
  let pos = null, addr = null, map = null, marker = null;
  const link = () => PAGE + '?ll=' + pos.lat.toFixed(5) + ',' + pos.lng.toFixed(5) + ($('note').value.trim() ? '&n=' + encodeURIComponent($('note').value.trim()) : '');
  const message = () => '📍 My location' + ($('note').value.trim() ? ' (' + $('note').value.trim() + ')' : '') + ':\n' + (addr ? addr + '\n' : '') + link();
  function refresh() {
    $('waBtn').href = 'https://wa.me/?text=' + encodeURIComponent(message());
    if (!$('qrBox').classList.contains('hidden')) drawQr();
  }
  async function setPos(lat, lng, acc) {
    pos = { lat, lng };
    $('sSub').textContent = lat.toFixed(5) + ', ' + lng.toFixed(5) + (acc ? ' · ± ' + Math.round(acc) + ' m' : '');
    refresh();
    const a = await reverse(lat, lng);
    if (pos.lat !== lat || pos.lng !== lng) return;
    addr = a ? a.full : null;
    $('sAddr').textContent = a ? a.line1 : 'Location found';
    if (a && a.line2) $('sSub').textContent = a.line2 + (acc ? ' · ± ' + Math.round(acc) + ' m' : '');
    refresh();
  }
  function drawQr() {
    const qr = qrcode(0, 'M'); qr.addData(link()); qr.make();
    $('qr').innerHTML = qr.createSvgTag({ cellSize: 5, margin: 0 });
  }
  $('getBtn').addEventListener('click', async () => {
    const b = $('getBtn'); b.disabled = true; b.textContent = 'Finding you…';
    try {
      const f = await locate({ target: 20, maxMs: 15000, onUpdate: (x) => { $('sSub').textContent = 'Improving accuracy… ± ' + Math.round(x.acc) + ' m'; } });
      $('sharePanel').classList.remove('hidden');
      if (!map) {
        map = makeMap($('sMap'));
        if (map) {
          marker = L.marker([f.lat, f.lng], { icon: pinIcon(), draggable: true }).addTo(map);
          marker.on('dragend', () => { const p = marker.getLatLng(); setPos(p.lat, p.lng, 0); });
        }
      }
      if (map) { map.invalidateSize(); map.setView([f.lat, f.lng], 18); marker.setLatLng([f.lat, f.lng]); }
      await setPos(f.lat, f.lng, f.acc);
      b.textContent = '🔄 Update my location';
    } catch (e) { $('sSub').textContent = geoError(e); b.textContent = '📍 Get my location'; }
    finally { b.disabled = false; }
  });
  $('note').addEventListener('input', refresh);
  $('copyBtn').addEventListener('click', () => pos && copy(message(), 'Location link'));
  $('nativeBtn').addEventListener('click', async () => {
    if (!pos) return;
    if (navigator.share) { try { await navigator.share({ title: 'My location', text: message() }); } catch {} }
    else copy(message(), 'Location link');
  });
  $('qrBtn').addEventListener('click', () => { if (!pos) return; $('qrBox').classList.toggle('hidden'); if (!$('qrBox').classList.contains('hidden')) drawQr(); });
}
""",
    steps=[("Tap “Get my location”", "Allow location access. Your address and a map pin appear."),
           ("Check the pin", "Drag it if you want to share a slightly different spot, like a gate or entrance."),
           ("Send it", "Tap WhatsApp, share it any other way, copy the link, or show the QR code.")],
    faq=[("How do I share my location on WhatsApp without the app's live location?", "Tap “Get my location”, then the green WhatsApp button. Your address and a map link are filled in, ready to send."),
         ("Does the person need an app?", "No. The link opens a map in any browser, with buttons for directions and Google Maps."),
         ("Is this live location?", "No. It shares one fixed spot. It does not track you or update after you send it."),
         ("Is my location stored anywhere?", "No. The link itself contains the coordinates. Nothing is saved on any server.")],
))

# --------------------------------------------------------------------------- Land area
PAGES.append(dict(
    slug="land-area/", app_name="Land area calculator", leaflet=True,
    title="Land Area Calculator on Map – Perches, Acres & Hectares",
    description="Measure land area on a satellite map. Tap the corners of a plot to get the area in perches, acres, roods, hectares and square feet, plus the perimeter. Free.",
    h1="Land area calculator",
    intro="Tap the corners of a plot on the satellite map, or walk the boundary with GPS, to measure its area in perches, acres and more.",
    body="""
<div class="stack">
  <div class="card" style="padding:12px">
    <form id="findForm" class="row" autocomplete="off" style="margin-bottom:10px">
      <input type="search" id="find" class="grow" placeholder="Search a place, e.g. Kurunegala" aria-label="Search a place" enterkeyhint="search">
      <button type="submit" class="small-btn">Go</button>
      <button type="button" class="small-btn" id="meBtn" title="Go to my location">📍 Me</button>
    </form>
    <div class="map" id="map"></div>
    <div class="row" style="margin-top:10px">
      <button class="small-btn" id="undoBtn" disabled>↶ Undo</button>
      <button class="small-btn" id="clearBtn" disabled>Clear</button>
      <button class="small-btn" id="gpsPtBtn">➕ Add point here (GPS)</button>
      <div class="spacer"></div>
      <div class="seg" role="group" aria-label="Map type">
        <button class="small-btn" id="satBtn" aria-pressed="true">Satellite</button>
        <button class="small-btn" id="mapBtn" aria-pressed="false">Map</button>
      </div>
    </div>
    <p class="msg" id="hint">Tap the map at each corner of the land. Drag a corner to adjust it.</p>
  </div>

  <div class="result">
    <div class="k">Area</div>
    <div class="v" id="areaMain">0 perches</div>
    <p class="sub" id="areaSub">Mark at least 3 corners.</p>
    <div class="row"><button class="big-btn" id="copyArea" disabled>Copy result</button></div>
  </div>
  <div class="card">
    <div class="card-h"><h2>All units</h2></div>
    <dl class="kv" id="units"></dl>
  </div>

  <div class="card">
    <div class="card-h"><h2>Land unit converter</h2></div>
    <div class="row">
      <input type="number" id="cvVal" class="grow" value="20" min="0" step="any" inputmode="decimal" aria-label="Value">
      <select id="cvUnit" class="grow" aria-label="Unit" style="flex:1 1 140px"></select>
    </div>
    <dl class="kv" id="cvOut" style="margin-top:12px"></dl>
  </div>
</div>""",
    css="""#map{height:min(62vh,520px);cursor:crosshair}
.seg{display:inline-flex;padding:3px;gap:3px;border-radius:12px;background:var(--surface-2);border:1px solid var(--border)}
.seg button{border:0;background:transparent;min-height:34px;color:var(--muted)}
.seg button[aria-pressed="true"]{background:var(--surface);color:var(--text);box-shadow:0 1px 3px rgba(0,0,0,.12)}
.vtx{width:18px;height:18px;border-radius:50%;background:#fff;border:3px solid #ff3b30;box-shadow:0 1px 4px rgba(0,0,0,.4)}""",
    js=r"""
const { $, esc, copy, locate, geoError, search, makeMap } = VT;
// 1 perch = 1 square rod = 25.29285264 m²; 160 perches = 1 acre; 40 perches = 1 rood.
const UNITS = [
  ['perch', 'Perches', 25.29285264], ['acre', 'Acres', 4046.8564224], ['rood', 'Roods', 1011.7141056],
  ['ha', 'Hectares', 10000], ['m2', 'Square metres', 1], ['ft2', 'Square feet', 0.09290304],
  ['yd2', 'Square yards', 0.83612736], ['km2', 'Square kilometres', 1e6], ['cent', 'Cents', 40.468564224],
];
const fmt = (n, d = 2) => n.toLocaleString(undefined, { maximumFractionDigits: d, minimumFractionDigits: n && n < 10 ? Math.min(d, 2) : 0 });
function arp(m2) { // acres-roods-perches, the way land is written in Sri Lankan deeds
  let p = m2 / 25.29285264; const a = Math.floor(p / 160); p -= a * 160; const r = Math.floor(p / 40); p -= r * 40;
  return a + 'A ' + r + 'R ' + p.toFixed(2) + 'P';
}
// geodesic polygon area (same formula as Leaflet.draw / Google geometry library)
function area(pts) {
  if (pts.length < 3) return 0;
  const R = 6378137, rad = Math.PI / 180; let s = 0;
  for (let i = 0; i < pts.length; i++) {
    const p1 = pts[i], p2 = pts[(i + 1) % pts.length];
    s += (p2.lng - p1.lng) * rad * (2 + Math.sin(p1.lat * rad) + Math.sin(p2.lat * rad));
  }
  return Math.abs(s * R * R / 2);
}
function perimeter(pts) {
  if (pts.length < 2) return 0; let d = 0;
  for (let i = 0; i < pts.length; i++) { if (i === pts.length - 1 && pts.length < 3) break; d += L.latLng(pts[i]).distanceTo(pts[(i + 1) % pts.length]); }
  return d;
}

const map = makeMap($('map'), { satellite: true });
let pts = [], markers = [], poly = null, line = null;
const icon = () => L.divIcon({ className: '', html: '<div class="vtx"></div>', iconSize: [18, 18], iconAnchor: [9, 9] });
function redraw() {
  if (!map) return;
  const ll = pts.map((p) => [p.lat, p.lng]);
  if (poly) { poly.remove(); poly = null; } if (line) { line.remove(); line = null; }
  if (pts.length >= 3) poly = L.polygon(ll, { color: '#ff3b30', weight: 2.5, fillColor: '#ff3b30', fillOpacity: .22 }).addTo(map);
  else if (pts.length === 2) line = L.polyline(ll, { color: '#ff3b30', weight: 2.5 }).addTo(map);
  const a = area(pts), per = perimeter(pts);
  $('areaMain').textContent = fmt(a / 25.29285264) + ' perches';
  $('areaSub').textContent = pts.length < 3 ? 'Mark at least 3 corners (' + pts.length + ' so far).' :
    fmt(a / 4046.8564224, 3) + ' acres · ' + arp(a) + ' · perimeter ' + fmt(per, 1) + ' m';
  $('units').innerHTML = UNITS.map(([, n, f]) => '<dt>' + n + '</dt><dd>' + fmt(a / f, f > 1000 ? 4 : 2) + '</dd>').join('') +
    '<dt>Acres-roods-perches</dt><dd>' + arp(a) + '</dd><dt>Perimeter</dt><dd>' + fmt(per, 1) + ' m · ' + fmt(per * 3.28084, 1) + ' ft</dd><dt>Corners</dt><dd>' + pts.length + '</dd>';
  $('undoBtn').disabled = $('clearBtn').disabled = !pts.length;
  $('copyArea').disabled = pts.length < 3;
}
function addPoint(lat, lng) {
  const p = { lat, lng }; pts.push(p);
  if (map) {
    const m = L.marker([lat, lng], { icon: icon(), draggable: true, autoPan: true }).addTo(map);
    m.on('drag', () => { const q = m.getLatLng(); p.lat = q.lat; p.lng = q.lng; redraw(); });
    markers.push(m);
  }
  redraw();
}
if (map) {
  map.setView([7.8731, 80.7718], 8);
  map.on('click', (e) => addPoint(e.latlng.lat, e.latlng.lng));
  VT.ipInfo().then((d) => { if (!pts.length && d.lat) map.setView([d.lat, d.lng], 13); }).catch(() => {});
}
$('undoBtn').addEventListener('click', () => { pts.pop(); const m = markers.pop(); m && m.remove(); redraw(); });
$('clearBtn').addEventListener('click', () => { pts = []; markers.forEach((m) => m.remove()); markers = []; redraw(); });
$('satBtn').addEventListener('click', () => { map && map.setBase('sat'); $('satBtn').setAttribute('aria-pressed', 'true'); $('mapBtn').setAttribute('aria-pressed', 'false'); });
$('mapBtn').addEventListener('click', () => { map && map.setBase('street'); $('mapBtn').setAttribute('aria-pressed', 'true'); $('satBtn').setAttribute('aria-pressed', 'false'); });
$('meBtn').addEventListener('click', async () => {
  try { const f = await locate({ target: 30, maxMs: 10000 }); map && map.setView([f.lat, f.lng], 19); }
  catch (e) { $('hint').textContent = geoError(e); }
});
$('gpsPtBtn').addEventListener('click', async () => {
  const b = $('gpsPtBtn'); b.disabled = true; b.textContent = 'Getting GPS…';
  try {
    const f = await locate({ target: 8, maxMs: 15000 });
    addPoint(f.lat, f.lng); map && map.setView([f.lat, f.lng], Math.max(map.getZoom(), 18));
    $('hint').textContent = 'Corner ' + pts.length + ' added (± ' + Math.round(f.acc) + ' m). Walk to the next corner and tap again.';
  } catch (e) { $('hint').textContent = geoError(e); }
  finally { b.disabled = false; b.textContent = '➕ Add point here (GPS)'; }
});
$('findForm').addEventListener('submit', async (e) => {
  e.preventDefault(); const q = $('find').value.trim(); if (!q || !map) return;
  try {
    const [h] = await search(q, 1);
    if (!h) { $('hint').textContent = 'Place not found.'; return; }
    if (h.bbox) map.fitBounds([[h.bbox[0], h.bbox[2]], [h.bbox[1], h.bbox[3]]], { maxZoom: 18 }); else map.setView([h.lat, h.lng], 17);
  } catch { $('hint').textContent = 'Search is unavailable right now.'; }
});
$('copyArea').addEventListener('click', () => {
  const a = area(pts);
  copy('Land area: ' + fmt(a / 25.29285264) + ' perches (' + arp(a) + '), ' + fmt(a / 4046.8564224, 3) + ' acres, ' + fmt(a / 10000, 4) + ' ha, ' +
    fmt(a, 1) + ' m², ' + fmt(a / 0.09290304, 0) + ' sq ft. Perimeter ' + fmt(perimeter(pts), 1) + ' m.', 'Result');
});

// converter
$('cvUnit').innerHTML = UNITS.map(([k, n]) => '<option value="' + k + '">' + n + '</option>').join('');
function convert() {
  const v = parseFloat($('cvVal').value) || 0, u = UNITS.find(([k]) => k === $('cvUnit').value), m2 = v * u[2];
  $('cvOut').innerHTML = UNITS.filter(([k]) => k !== u[0]).map(([, n, f]) => '<dt>' + n + '</dt><dd>' + fmt(m2 / f, 4) + '</dd>').join('') +
    '<dt>A-R-P</dt><dd>' + arp(m2) + '</dd>';
}
$('cvVal').addEventListener('input', convert); $('cvUnit').addEventListener('change', convert); convert();
redraw();
""",
    steps=[("Find the land", "Search the place or tap “📍 Me”, then zoom in on the satellite map."),
           ("Tap each corner", "Tap the map at every corner of the plot. Drag a corner to fine-tune it."),
           ("Read the area", "See it in perches, acres-roods-perches, hectares, square feet and more. Copy it with one tap.")],
    faq=[("How many perches are in an acre?", "There are 160 perches in an acre, and 40 perches in a rood. One perch is about 25.29 square metres, or 272.25 square feet."),
         ("Can I measure land by walking around it?", "Yes. Stand at each corner and tap “Add point here (GPS)”. Phone GPS is usually accurate to about 3–10 metres, so this is best for larger plots."),
         ("Is this accurate enough for a land deed?", "It is a good estimate for planning and checking. Legal boundaries and deeds need a survey by a licensed surveyor."),
         ("What does 1A 2R 10P mean?", "It is land written as acres, roods and perches: 1 acre, 2 roods and 10 perches, which is 250 perches in total.")],
))

# --------------------------------------------------------------------------- Hub
PAGES.append(dict(
    slug="tools/", app_name="Free location tools",
    title="Free Location Tools – Where Am I, ZIP Code, IP, Compass, Land Area",
    description="Free online location tools in one place: where am I, my ZIP code, my IP address, compass and Qibla, share my location and land area calculator. No sign-up.",
    h1="Free location tools",
    intro="Everything location-related in one place. Free, no app, no sign-up, and nothing you do is stored.",
    body=tools_grid("tools/", 1), no_more=True,
    faq=[("Are these tools free?", "Yes. Every tool is free to use, with no sign-up and no limits."),
         ("Do the tools store my location?", "No. They run in your browser. Nothing is saved on a server."),
         ("Do I need to install an app?", "No. Everything works in the browser on phones, tablets and computers.")],
))


def main():
    for p in PAGES:
        out = ROOT / p["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(p), encoding="utf-8")
        print("wrote", out.relative_to(ROOT.parent))


if __name__ == "__main__":
    main()
