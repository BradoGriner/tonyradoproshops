"""Run: python3 build.py   Edit content.json, never the files in public/."""
import hashlib, json, re, shutil
from datetime import date
from html import escape as e
from pathlib import Path
from urllib.parse import quote, quote_plus

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'public'
c = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(ROOT / 'static', OUT)
(OUT / 'style.css').write_text((OUT / 'fonts.css').read_text() + (OUT / 'style.css').read_text())
(OUT / 'fonts.css').unlink()

NAME, PHONE, EMAIL, URL, MAPS = c['name'], c['phone'], c['email'], c['url'], e(c['maps'])
TEL = 'tel:+1' + re.sub(r'\D', '', PHONE)
DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
WHERE = f"{c['street']}, {c['city']}, {c['state']} {c['zip']}"
HONOR = bool(c['honorRoll'])
SHOW = c['showPrices']
SHOW_SVC = c['showServicePrices']

def js(o): return json.dumps(o, ensure_ascii=False).replace('<', '\\u003c')
def clock(s):
    h, m = map(int, s.split(':'))
    return f"{h % 12 or 12}:{m:02d} {'am' if h < 12 else 'pm'}"
def ask(item='', label='Ask if we have it'):
    q = '?item=' + quote(item) if item else ''
    return f'<a class="btn alt" href="contact.html{q}">{label}</a>'
def hours(season, caption):
    groups = []
    for d in [1, 2, 3, 4, 5, 6, 0]:
        v = c['hours'][season][d]
        if groups and groups[-1][0] == v: groups[-1][1].append(d)
        else: groups.append((v, [d]))
    rows = ''
    for v, ds in groups:
        label = DAYS[ds[0]] + (' to ' + DAYS[ds[-1]] if len(ds) > 1 else '')
        if season == 'winter' and ds == [0]: label += ' (through New Year’s Day)'
        when = f'{clock(v[0])} to {clock(v[1])}' if v else 'Closed'
        rows += f'<tr data-d="{" ".join(map(str, ds))}"><th scope="row">{label}</th><td>{when}</td></tr>'
    return f'<table data-s="{season}"><caption>{caption}</caption>{rows}</table>'
def prices(items, show=True):
    return '<ul class="list">' + ''.join(f'<li><span>{e(n)}</span>' + (f'<b>{e(p)}</b>' if show else '') + '</li>' for n, p in items) + '</ul>'
def brands(items):
    return '<ul class="brands">' + ''.join(
        f'<li><a href="{e(b["link"])}" target="_blank" rel="noopener"><img src="img/brands/{e(b["logo"])}" alt="" loading="lazy"><span>{e(b["name"])}</span></a></li>' for b in items) + '</ul>'
def gear(items):
    return '<ul class="gear">' + ''.join(
        f'<li><img src="img/gear/{e(g["photo"])}" alt="" loading="lazy"><span>{e(g["name"])}</span>' + (f'<b>{e(g["price"])}</b>' if SHOW else '') + '</li>' for g in items) + '</ul>'
def when(r):
    if 'released' not in r: return ''
    d = date.fromisoformat(r['released'])
    return f'<p class="soft rel" data-d="{d}">{d:%B} {d.year}{", " + e(r["note"]) if r.get("note") else ""}</p>'
def rack(items, featured=False):
    return '<div class="rack">' + ''.join(
        f'<article data-b="{e(r["brand"])}"{" data-home" if r.get("home") else ""}{" hidden" if featured and not r.get("home") else ""}><img src="img/balls/{e(r["photo"])}" width="440" height="440" alt="{e(r["brand"])} {e(r["name"])} bowling ball" loading="lazy">'
        f'<p class="soft">{e(r["brand"])}</p><h3>{e(r["name"])}</h3>{when(r)}{ask(r["brand"] + " " + r["name"], "Ask about this ball")}</article>' for r in items) + '</div>'

CALL = f'<a class="btn" href="{TEL}">Call {PHONE}</a>'
SERVICES = '<ul class="list svc">' + ''.join(
    f'<li><h3>{e(s["name"])}</h3><p class="soft">{e(s["text"])}</p>' + (f'<b>{e(s["price"])}</b>' if SHOW_SVC else '') + '</li>' for s in c['services']) + '</ul>'
PRICE_LIST = '<div class="plist">' + ''.join(f'<div><h2>{e(g["title"])}{" <small>" + e(g["note"]) + "</small>" if g.get("note") else ""}</h2>{prices(g["items"], SHOW_SVC)}</div>' for g in c['priceList']) + '</div>'
POLICY = '<div class="policy"><h2>Before you buy or drop off</h2>' + ''.join(f'<p>{e(p)}</p>' for p in c['policies']) + '</div>'
RACK = rack(c['rack']) if c['rack'] else ''
HOME_RACK = rack(c['rack'], True)
LOGOS = '<div class="logos" role="group" aria-label="Show balls by brand"><button aria-pressed="true" data-b="">New on the wall</button>' + ''.join(
    f'<button aria-pressed="false" data-b="{e(b["name"])}" data-link="{e(b["link"])}"><img src="img/brands/{e(b["logo"])}" alt="{e(b["name"])}" loading="lazy"></button>' for b in c['ballBrands']) + '</div>'
FILTER = '<div class="filter" hidden><button aria-pressed="true" data-b="">All</button>' + ''.join(f'<button aria-pressed="false" data-b="{e(b)}">{e(b)}</button>' for b in sorted({r['brand'] for r in c['rack']})) + '</div>'
MAP = f'<div class="map" data-src="https://www.google.com/maps?q={quote_plus(NAME + ", " + WHERE)}&amp;z=15&amp;output=embed"><a href="{MAPS}">Open in Google Maps</a></div>'
SIGN = '<section class="band sign"><p>Every ball price includes fitting and drilling.</p></section>'
VISIT = f'''<section class="band navy"><div class="in two"><div class="stack"><h2>Come see us inside Laurel Lanes</h2><p class="soft">{WHERE}<br>Serving South Jersey and surrounding areas</p><div class="row">{CALL}<a class="btn alt" href="{MAPS}">Get directions</a></div></div><div class="stack" id="shop-hours">{hours('winter', 'Fall and winter hours')}{hours('summer', 'Summer hours, starting May 1')}</div></div></section>'''
NAV = [('shop', 'Balls'), ('gear', 'Bags & shoes'), ('services', 'Services'), ('about', 'About')] + ([('honor-roll', 'Honor Roll')] if HONOR else []) + [('contact', 'Contact')]
STORE = {'@context': 'https://schema.org', '@type': 'SportingGoodsStore', 'name': NAME, 'url': URL, 'telephone': PHONE, 'email': EMAIL,
         'image': URL + '/img/wall-small.jpg', 'hasMap': c['maps'], 'sameAs': [c['instagram']],
         'address': {'@type': 'PostalAddress', 'streetAddress': c['street'], 'addressLocality': c['city'], 'addressRegion': c['state'], 'postalCode': c['zip'], 'addressCountry': 'US'}}

# Every local file gets a fingerprint so browsers can keep it for a year and still see changes right away.
def stamp(html):
    def mark(m):
        f = OUT / m[0]
        return f'{m[0]}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}' if f.is_file() else m[0]
    return re.sub(r'(?<=[" ])(?:img/[\w./-]+\.\w+|style\.css|site\.js)(?=[" ])', mark, html)

def page(file, title, desc, body):
    canon = URL + '/' + ('' if file == 'index' else file)
    robots = '<meta name="robots" content="noindex">' if c['draft'] or file in ('404', 'thanks') else f'<link rel="canonical" href="{canon}">'
    base = '<base href="/">' if file == '404' else ''
    data = f'<script type="application/ld+json">{js(STORE)}</script>' if file == 'index' else ''
    draft = '<div class="draft">Draft for Tony to review. Hours still need his OK.</div>' if c['draft'] else ''
    menu = ''.join(f'<a href="{f}.html"{" aria-current=page" if f == file else ""}>{e(n)}</a>' for f, n in NAV)
    (OUT / f'{file}.html').write_text(stamp(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{URL}/img/wall-small.jpg"><meta property="og:type" content="website"><meta property="og:url" content="{canon}"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#101b42">
{base}<link rel="icon" href="img/icon.png"><link rel="preload" href="fonts/BarlowCondensed700.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="fonts/Barlow400.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="style.css">{data}</head><body>
{draft}
<div class="top"><div class="in"><span id="today">Inside Laurel Lanes</span><nav aria-label="Quick links"><a href="{TEL}">{PHONE}</a><a href="{MAPS}">Directions</a></nav></div></div>
<header><div class="in"><a class="home" href="index.html" title="Go to the home page"><img src="img/logo.png" width="320" height="220" alt="{e(NAME)}, home"></a><nav aria-label="Main">{menu}</nav></div></header>
<main>{body}</main>
<footer><div class="in"><div><b>{e(NAME)}</b><br>Inside Laurel Lanes<br>{WHERE}</div><div><a href="{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="{c['instagram']}">Instagram</a></div><div><a href="privacy.html">Privacy</a><br><a href="https://brandon-griner.com">Website by Brandon Griner</a></div>{MAP}</div></footer>
<script type="application/json" id="hours">{js(c['hours'])}</script><script src="site.js"></script></body></html>
'''), encoding='utf-8')

new_rack = f'<section class="band"><div class="in stack"><h2>Brands we carry</h2><p class="soft">Pick a brand to see the balls Tony has.</p>{LOGOS}<h3 id="showing" role="status">New on the wall</h3>{HOME_RACK}<p id="none" hidden>None on the list right now. Call and ask what Tony can order.</p><div class="row"><a class="btn" href="shop.html">See all the balls</a><a class="btn alt" id="maker" target="_blank" rel="noopener" hidden></a></div></div></section>' if RACK else ''
page('index', f'{NAME} | Bowling balls and drilling in Maple Shade, NJ', 'Bowling balls, custom drilling, bags, shoes and repairs inside Laurel Lanes in Maple Shade, NJ. IBPSIA Advanced Certified.', f'''
<section class="hero"><div class="stack"><h1>Tony Rado’s Pro Shop</h1><p><b>Every season starts at Tony Rado’s.</b> Bowling balls fitted and drilled to your hand, inside Laurel Lanes in Maple Shade.</p><div class="row">{CALL}{ask()}</div></div><img src="img/wall-1600.webp" srcset="img/wall-900.webp 900w, img/wall-1600.webp 1600w" sizes="(max-width:800px) 100vw, 58vw" width="2000" height="1500" fetchpriority="high" alt="Four shelves of bowling balls on the wall at the pro shop"></section>
{SIGN}
<section class="band navy"><div class="in two mid"><img class="tony" src="img/tony.webp" width="293" height="370" loading="lazy" alt="Tony Rado at the pro shop counter"><div class="stack"><div class="fact">40+ years</div><h2>Serving New Jersey and Pennsylvania bowlers</h2><p class="soft">Tony is IBPSIA Advanced Certified and the house pro at Laurel Lanes.</p><a class="btn alt" href="about.html">More about Tony</a></div></div></section>
{new_rack}
<section class="band pale"><div class="in two mid"><div class="stack"><h2>Double rollers from BSI and KR Strikeforce</h2><p>Roll two balls and your shoes in instead of carrying them. Tony has shoes and accessories too.</p><a class="btn" href="gear.html">See bags and shoes</a></div><img class="wide" src="img/shop-rollers-1100.webp" srcset="img/shop-rollers-700.webp 700w, img/shop-rollers-1100.webp 1100w" sizes="(max-width:800px) 92vw, 560px" width="1100" height="825" loading="lazy" alt="BSI and KR Strikeforce double rollers lined up below the ball wall"></div></section>
<section class="band"><div class="in stack"><h2>What Tony can do for your game</h2>{SERVICES}<a class="btn alt" href="services.html">See all services</a></div></section>
{VISIT}''')

page('shop', f'Bowling balls from Storm, Hammer, Motiv and more | {NAME}', 'Bowling balls on the wall at the pro shop inside Laurel Lanes, Maple Shade, NJ, fitted and drilled to your hand. Call or ask if we have it.', f'''
<section class="band"><div class="in two mid"><div class="stack"><h1>Bowling balls</h1><p>The wall changes, so the quickest way to find out what’s here is to call or ask. We don’t sell online. Come in, get fitted, and have your ball drilled to your hand.</p><div class="row">{CALL}{ask()}</div></div><img class="wide" src="img/shop-balls-1100.webp" srcset="img/shop-balls-700.webp 700w, img/shop-balls-1100.webp 1100w" sizes="(max-width:800px) 92vw, 560px" width="1100" height="825" alt="Four shelves of bowling balls on the wall at the pro shop"></div></section>
{SIGN}
<section class="band"><div class="in stack"><h2>On the wall</h2><p class="soft">What Tony has, newest first. Looking for another one? Call and ask what he can order.</p>{FILTER}{RACK}<h2 class="gap">Brands we carry</h2>{brands(c['ballBrands'])}<p>Need something to carry it in? <a href="gear.html">See bags, shoes and accessories</a>.</p></div></section>
{VISIT}''')

def bag_group(i, g):
    pics = ''.join(f'<li><img src="img/gear/{e(b["photo"])}" alt="" loading="lazy"><h3>{e(b["name"])}</h3></li>' for b in g['items'])
    return f'<section class="band{"" if i % 2 else " pale"}" id="{e(g["id"])}"><div class="in stack"><h2>{e(g["title"])}</h2><p>{e(g["text"])}</p><ul class="shots {e(g["shape"])}">{pics}</ul>{ask(g["ask"], "Ask about these")}</div></section>'
BAGS = ''.join(bag_group(i, g) for i, g in enumerate(c['bagGroups']))
page('gear', f'Bowling bags, shoes and accessories | {NAME}', 'BSI and KR Strikeforce double roller bags, bowling shoes and accessories at the pro shop inside Laurel Lanes, Maple Shade, NJ.', f'''
<section class="band"><div class="in two mid"><div class="stack"><h1>Bags, shoes and accessories</h1><p>These are the bags in the shop, photographed here on the wall and the floor. Stock changes, so call first if you’re coming in for a certain one.</p><div class="row">{CALL}{ask()}</div><p><a href="#double-rollers">Double rollers</a> &nbsp; <a href="#triple-rollers">Triple rollers</a> &nbsp; <a href="#single-bags">Single bags</a> &nbsp; <a href="#shoes">Shoes</a> &nbsp; <a href="#accessories">Accessories</a></p></div><img class="wide" src="img/shop-bags-1100.webp" srcset="img/shop-bags-700.webp 700w, img/shop-bags-1100.webp 1100w" sizes="(max-width:800px) 92vw, 560px" width="1100" height="825" alt="The bag wall at Tony Rado’s Pro Shop, with single bags, totes and triple rollers"></div></section>
{BAGS}
<section class="band" id="shoes"><div class="in stack"><h2>Shoes</h2>{brands(c['shoeBrands'])}<p class="soft">Call with your size to order a pair.</p>{ask('Bowling shoes', 'Ask about shoes')}</div></section>
<section class="band pale" id="accessories"><div class="in stack"><h2>Accessories</h2>{gear(c['accessories'])}<p class="soft">There’s a lot more in the shop.</p></div></section>
{VISIT}''')

page('services', f'Ball drilling, resurfacing, grips and lessons | {NAME}', 'Ball drilling, plugging, resurfacing, grips and lessons from an IBPSIA Advanced Certified pro in Maple Shade, NJ.', f'''
<section class="band"><div class="in stack"><h1>Services</h1><p>Getting a new ball drilled, or fixing up one you have? Here’s what the shop does and what it costs.</p>{POLICY}{PRICE_LIST}<div class="row">{CALL}{ask('', 'Send a question')}</div></div></section>{SIGN}{VISIT}''')

page('about', f'About Tony Rado, house pro at Laurel Lanes | {NAME}', 'Tony Rado is the IBPSIA Advanced Certified house pro at Laurel Lanes. His shop has served New Jersey and Pennsylvania bowlers for over 40 years.', f'''
<section class="band navy"><div class="in two mid"><div class="stack"><h1>About Tony</h1><p>Tony Rado’s Pro Shop has served bowlers in New Jersey and Pennsylvania for over 40 years. Tony is the house pro at Laurel Lanes in Maple Shade.</p><p>He is IBPSIA Advanced Certified. IBPSIA is the trade association for bowling pro shops.</p>{CALL}</div><img class="tony" src="img/tony.webp" width="293" height="370" alt="Tony Rado at the pro shop counter"></div></section>
<img class="shopsign" src="img/sign.webp" width="1600" height="512" loading="lazy" alt="The lit Rado’s Pro Shop sign, with a hammer that says Hammer Sold Here">
<section class="band"><div class="in stack"><h2>What the shop does</h2>{SERVICES}</div></section>{VISIT}''')

if HONOR:
    page('honor-roll', f'Honor Roll | {NAME}', 'Honor scores from bowlers at Tony Rado’s Pro Shop.', f'<section class="band"><div class="in stack"><h1>Honor Roll</h1>{prices(c["honorRoll"])}</div></section>{VISIT}')

# Netlify Forms: detected at deploy time, messages appear in the Netlify dashboard.
action = f'name="ask" method="post" action="/thanks" data-netlify="true" netlify-honeypot="website" data-mail="{EMAIL}"'
page('contact', f'Contact and hours | {NAME}', f'Call {PHONE} or ask if we have it. Hours and directions for the pro shop inside Laurel Lanes, Maple Shade, NJ.', f'''
<section class="band"><div class="in two"><div class="stack"><h1>Ask if we have it</h1><p>Send the name of the ball, bag or shoe you want, or any question. Need an answer today? Calling is faster.</p>{CALL}<p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<form id="ask" {action}>
<input type="hidden" name="form-name" value="ask"><p hidden><label>Leave this empty <input name="website" tabindex="-1" autocomplete="off"></label></p>
<label for="product">What are you looking for?<input id="product" name="product" required maxlength="120"></label>
<label for="message">Anything else we should know?<textarea id="message" name="message" rows="4" maxlength="1500"></textarea></label>
<label for="name">Your name<input id="name" name="name" autocomplete="name" required maxlength="80"></label>
<label for="phone">Phone number<input id="phone" name="phone" type="tel" autocomplete="tel" required maxlength="30"></label>
<label for="email">Email (optional)<input id="email" name="email" type="email" autocomplete="email" maxlength="120"></label>
<button class="btn">Send</button><p id="sent" role="status"></p><p class="soft">We only use your contact details to answer you. <a href="privacy.html">Privacy</a></p></form></div></section>{VISIT}''')

page('privacy', f'Privacy | {NAME}', 'How the shop uses what you send through this website.', f'''<section class="band"><div class="in stack"><h1>Privacy</h1><p>If you send us a message, we use your name and contact details to answer it. We don’t sell them or add you to a marketing list.</p><p>This website has no ads, and we don’t track visitors. The map at the bottom of each page comes from Google, which may collect information when the map loads. To have a message deleted, call {PHONE}.</p></div></section>''')
page('thanks', f'Message sent | {NAME}', 'Your message was sent.', f'''<section class="band"><div class="in stack"><h1>Message sent</h1><p>Thanks. The shop will get back to you. Need an answer today? Calling is faster.</p><div class="row">{CALL}<a class="btn alt" href="shop.html">See the balls</a></div></div></section>''')
page('404', f'Page not found | {NAME}', 'That page has moved.', f'''<section class="band"><div class="in stack"><h1>That page isn’t here</h1><p>The website was rebuilt, so some old links have moved. Looking for a ball? Call and ask.</p><div class="row">{CALL}<a class="btn alt" href="shop.html">See the balls</a></div></div></section>''')

old = {'/home': '/', '/aboutustrps': '/about', '/servicetrps': '/services', '/contacttrps': '/contact', '/reserve-with-trps-today': '/contact',
       '/equipment-bowling-balls': '/shop', '/equipment-bowling-bags': '/gear', '/equipment-bowling-shoes': '/gear', '/equipment-bowling-accessories': '/gear', '/product-details/*': '/shop'}
if not HONOR: old['/honor-roll'] = '/about'
(OUT / '_redirects').write_text(''.join(f'{a} {b} {302 if a == "/honor-roll" else 301}\n' for a, b in old.items()))
YEAR = '  Cache-Control: public, max-age=31536000, immutable\n'
(OUT / '_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n' + ''.join(f'{f}\n{YEAR}' for f in ['/img/*', '/fonts/*', '/style.css', '/site.js']))
(OUT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n' if c['draft'] else f'User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n')
(OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{URL}/{f}</loc></url>' for f in [''] + [n[0] for n in NAV]) + '</urlset>')
print('Built', ', '.join(sorted(p.name for p in OUT.glob('*.html'))))
