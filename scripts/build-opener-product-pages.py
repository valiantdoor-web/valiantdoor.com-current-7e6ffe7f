#!/usr/bin/env python3
"""Build six static model pages from the maintained, verified opener catalog.

Run manually when catalog details change; generated HTML is versioned with the
site. Shared business identity comes from the maintained business profile.
"""
from pathlib import Path
from html import escape
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
BASE = 'https://www.valiantdoor.com'
BOOK = 'https://book.housecallpro.com/book/Valiant-Garage-Door/ae8e4a137c8c49b4b264073541533a7a?v2=true'
PHONE = 'tel:+19254094974'
CATALOG = json.loads((ROOT / 'data/opener-products.json').read_text())
PRODUCTS = CATALOG['products']
BUSINESS = json.loads((ROOT / 'lib/blog-business-profile.json').read_text())
SHARED_ASSETS = json.loads((ROOT / 'data/site-asset-versions.json').read_text())
ASSETS = '/assets/product-pages/'

def e(value):
    return escape(str(value), quote=True)

def versioned(path):
    content = (PUBLIC / path.lstrip('/')).read_bytes()
    return path + '?v=' + hashlib.sha256(content).hexdigest()[:12]

def icon(kind):
    paths = {
        'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 2v6M17 2v6M3 10h18M8 14h3m3 0h3m-9 4h3"/>',
        'phone': '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6 19.8 19.8 0 0 1-3.1-8.7A2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 2 .7 2.9a2 2 0 0 1-.5 2.1L8 10a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c1 .4 2 .6 2.9.7a2 2 0 0 1 1.7 2z"/>',
    }
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">' + paths[kind] + '</svg>'

def actions():
    return f'<div class="buttons"><a class="primary-btn" data-product-cta="book" href="{BOOK}">{icon("calendar")} BOOK INSTALLATION <span aria-hidden="true">→</span></a><a class="phone-btn" data-product-cta="call" href="{PHONE}">{icon("phone")} (925) 409-4974</a></div>'

def header():
    nav = '<a href="/garage-door-repair">Repair</a><a href="/garage-door-spring-replacement">Springs</a><a href="/garage-door-openers" class="active">Openers</a><a href="/new-garage-door-installation">New Doors</a><a href="/portfolio">Our Work</a>'
    return f'''<a class="skip-link" href="#main-content">Skip to content</a>
<header class="site-header"><div class="nav-wrap">
<a class="brand" href="/" aria-label="Valiant Garage Door home"><img class="approved-gold-wordmark" src="{ASSETS}valiant-gold-wordmark-display.webp" alt="Valiant Garage Door" width="600" height="182" fetchpriority="high"></a>
<nav class="main-nav" aria-label="Main navigation">{nav}</nav>
<a class="top-book" href="{BOOK}" data-product-cta="book">{icon('calendar')} BOOK NOW</a>
<button class="menu-button" id="menu-btn" type="button" aria-expanded="false" aria-controls="mobile-nav">☰ Services</button>
<nav class="mobile-nav" id="mobile-nav" aria-label="Services">{nav}<a href="/services/commercial">Commercial Service</a><a href="/services/garage-door-maintenance">Maintenance</a><a href="/reviews-and-proof">Reviews &amp; Proof</a><a href="/quote">Request an Estimate</a></nav>
</div></header>'''

def trust():
    entries = [
        ('Google', 'google-g.png', 'google-brand', 'Customer reviews', 'Read local customer feedback', 'https://www.google.com/maps/search/?api=1&query=Valiant%20Garage%20Door%20Pleasanton%20CA&query_place_id=ChIJreu0MBcWcgMRQnyWHvhS94w', 'View Google profile'),
        ('Yelp', 'yelp-burst.svg', 'yelp-brand', 'Customer experiences', 'Feedback from local homeowners', 'https://www.yelp.com/biz/valiant-garage-door-pleasanton', 'View Yelp profile'),
        ('Nextdoor', 'nextdoor-wordmark.png', 'nextdoor-brand-image', 'Local recommendations', 'From your neighborhood', 'https://nextdoor.com/page/valiant-garage-door-pleasanton/', 'View Nextdoor page'),
        ('BBB', 'bbb-accredited-seal.webp', 'bbb-brand', 'Accredited business', 'Verify our business profile', 'https://www.bbb.org/us/ca/pleasanton/profile/garage-door-repair/valiant-garage-door-1116-980936', 'View BBB profile'),
        ('Diamond Certified®', 'diamond-certified-seal.png', 'diamond-brand-image', 'Certificate #2953', 'Independent customer research', 'https://www.diamondcertified.org/report/valiant-garage-door/', 'Verify certification'),
    ]
    cards = ''
    for name, image, cls, title, text, url, label in entries:
        brand = '' if name == 'Nextdoor' else f'<span class="brand-name">{e(name)}</span>'
        cards += f'<article class="trust-card"><div class="trust-brand"><img class="trust-brand-img {cls}" src="{ASSETS}{image}" alt="{e(name)}" loading="lazy" width="60" height="60">{brand}</div><div class="trust-rating"><strong>{e(title)}</strong></div><p class="trust-small">{e(text)}</p><a class="trust-link" href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(label)} →</a></article>'
    return f'''<section class="trust-wrap" aria-label="Business reviews and credentials"><div class="trust-grid trust-grid-official">{cards}</div>
<p class="trust-disclaimer">Business reviews and credentials describe Valiant Garage Door. Follow each link for current information.</p>
<section class="hcp-recognition" aria-label="Housecall Pro professional recognition"><div class="hcp-recognition-head"><span>EXPERTISE RECOGNIZED BY THE INDUSTRY</span><a href="/proof-before-proposal#recognition">See the proof →</a></div><div class="hcp-recognition-grid">
<article class="hcp-recognition-card"><div class="hcp-recognition-art"><img class="hcp-ambassador-logo" src="{ASSETS}housecall-pro-ambassador.webp" alt="Housecall Pro Ambassador" width="558" height="461" loading="lazy"></div><div class="hcp-recognition-copy"><span class="hcp-mini-label">HOUSECALL PRO</span><h3>Ambassador</h3><p>Founder Valentino Ramirez participates in the Housecall Pro professional community.</p><a href="/proof-before-proposal#recognition">View recognition →</a></div></article>
<article class="hcp-recognition-card"><div class="hcp-recognition-art"><img class="hcp-superpro-logo" src="{ASSETS}housecall-pro-superpro-2026.webp" alt="Valiant Garage Door 2026 Superpro recognition" width="285" height="300" loading="lazy"></div><div class="hcp-recognition-copy"><span class="hcp-mini-label">HOUSECALL PRO · 2026</span><h3>Elite Super Pro</h3><p>Recognition for trade excellence and community leadership.</p><a href="/reviews-and-proof#housecall-pro-superpro">View Valiant’s recognition →</a></div></article>
</div></section></section>'''

def model_copy(p):
    model = p['manufacturerModel']
    items = {
        '2420L': [('Daily operation', 'A DC chain drive with soft start and stop handles everyday use on a properly balanced, compatible door.'), ('See your garage', 'The built-in camera gives you a live view through myQ. We help you check the network and setup requirements.'), ('Ready for an outage', 'Battery backup helps maintain garage access when household power is interrupted.')],
        '6580L': [('Quieter arrivals', 'A belt drive is a useful choice when the garage is attached to your home and operating noise matters.'), ('A clearer view', 'An integrated swivel camera lets you adjust the view. The dual LEDs provide 1,500 lumens of garage lighting.'), ('Everyday convenience', 'Battery backup, myQ control and motion-activated lighting bring practical convenience to daily use.')],
        '6690L': [('Quiet belt-drive power', 'A premium DC belt drive pairs smooth operation with a manufacturer lifetime motor and belt warranty.'), ('Light around the opener', 'The 2,000-lumen LED ring lights the garage while an adjustable camera provides a view through myQ.'), ('A defined rail package', 'This Valiant package includes a 7-foot rail. We verify your door height and any required rail changes before installation.')],
        '4690L': [('Chain-drive strength', 'Heavy-duty DC chain-drive operation suits customers who prefer a chain system for frequent garage use.'), ('Light and visibility', 'A 2,000-lumen LED ring and adjustable camera add lighting and monitoring to the opener’s core function.'), ('Connected control', 'myQ connectivity and battery backup add smartphone control and continued access during a power interruption.')],
        '98022': [('Free the overhead area', 'Mounting the motor beside the door removes the conventional ceiling-mounted opener and rail from the layout.'), ('Light where it belongs', 'A separate 1,000-lumen LED light gives you flexibility in where the garage lighting is positioned.'), ('Fit comes first', 'We check the torsion shaft, spring system, drums, side-room and door balance before recommending a wall-mount installation.')],
        '98032': [('Designed for heavier doors', 'LiftMaster publishes a 400–1,100 lb door-weight range for compatible configurations. This is a specialist choice, not a default for every residential door.'), ('A clear overhead layout', 'The wall-mount jackshaft design moves the drive beside the opening and uses a separate 1,000-lumen LED light.'), ('Engineer the fit', 'Door profile, track arrangement, drums, shaft and clearances determine compatibility. High-lift and vertical-lift limits can be lower.')],
    }
    return items[model]

def faq(p):
    wall = p['mount'] == 'Wall mount'
    common = [
        (f'Does the ${p["price"]:,} price include installation?', f'No. ${p["price"]:,} is the published opener hardware price. {"Wall-mount" if wall else "Standard overhead"} installation labor starts at ${p["installationBase"]:,}. Applicable tax, required accessories, rail changes, electrical corrections and door repairs are separate when needed. Your written estimate confirms the complete scope before work starts.'),
        (f'Will the {p["manufacturerModel"]} fit my existing garage door?', p['compatibility']),
        ('Does myQ or the camera need a subscription?', 'myQ setup requires a compatible phone, an account and a suitable internet connection. Some camera recording, storage or other connected features may require a paid subscription. Check current myQ terms for the features you want.'),
        ('What happens before a new opener is installed?', 'Valiant checks the door’s balance, springs, tracks, safety sensors, mounting conditions and power access. We explain any repair or compatibility work before you approve installation.'),
        ('Can I book service in the Tri-Valley?', 'Valiant serves Pleasanton, Dublin, Livermore, San Ramon, Danville, Fremont, Sunol and nearby East Bay communities. Phone requests are answered 24/7. Appointment timing depends on technician, route, product and parts availability.'),
    ]
    return common

def schema(p, title, description):
    url = BASE + p['route']
    product = {'@type': 'Product', '@id': url+'#product', 'name': p['name'], 'model': p['manufacturerModel'], 'brand': {'@type': 'Brand', 'name': 'LiftMaster'}, 'description': p['summary'], 'image': [BASE+p['imagePath']], 'url': url, 'mainEntityOfPage': {'@id': url+'#webpage'}, 'additionalProperty': [{'@type':'PropertyValue','name':k,'value':v} for k,v in p['specs'].items()], 'offers': {'@type':'Offer','url':url,'price':str(p['price']),'priceCurrency':'USD','description':'Opener hardware only. Installation labor and applicable tax are additional; final scope is confirmed in a written estimate.','seller':{'@id':BUSINESS['@id']}}}
    graph = [BUSINESS, {'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':'Valiant Garage Door','publisher':{'@id':BUSINESS['@id']}}, {'@type':'WebPage','@id':url+'#webpage','url':url,'name':title,'description':description,'inLanguage':'en-US','isPartOf':{'@id':BASE+'/#website'},'mainEntity':{'@id':url+'#product'},'breadcrumb':{'@id':url+'#breadcrumb'}}, product, {'@type':'BreadcrumbList','@id':url+'#breadcrumb','itemListElement':[{'@type':'ListItem','position':1,'name':'Home','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'Garage Door Openers','item':BASE+'/garage-door-openers'},{'@type':'ListItem','position':3,'name':p['name'],'item':url}]}]
    return json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')

def render(p):
    title = f'{p["name"]} Opener & Installation | Valiant'
    description = f'{p["name"]} from Valiant Garage Door in Pleasanton. ${p["price"]} hardware; installation labor from ${p["installationBase"]}. Compare features and request an estimate.'
    url = BASE+p['route']
    wall = p['mount'] == 'Wall mount'
    label = p['name'].replace('LiftMaster ','')
    feature_list = ''.join('<li>'+e(v)+'</li>' for v in p['features'][:4])
    feature_cards = ''.join(f'<article class="service-card"><span class="section-eyebrow">0{i+1}</span><h3>{e(h)}</h3><p>{e(t)}</p></article>' for i,(h,t) in enumerate(model_copy(p)))
    specs = ''.join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k,v in p['specs'].items())
    questions = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in faq(p))
    preferred = {'2420L':['6580L','4690L'],'6580L':['2420L','6690L'],'6690L':['6580L','4690L'],'4690L':['2420L','6690L'],'98022':['98032','6690L'],'98032':['98022','4690L']}[p['manufacturerModel']]
    related = ''.join(f'<a class="related-card" href="{e(q["route"])}"><img src="{e(q["imagePath"])}" alt="{e(q["name"])}" width="540" height="540" loading="lazy"><div><span class="section-eyebrow">{e(q["mount"])}</span><h3>{e(q["name"])}</h3><p>{e(q["headline"])}</p><strong>${q["price"]:,} <small>hardware</small></strong><span class="related-link">Explore this model →</span></div></a>' for q in PRODUCTS if q['manufacturerModel'] in preferred)
    scope = ['Door balance and compatibility check', 'Mounting, supplied controls and safety sensors', 'Travel, force and safety-reversal testing', 'Customer walkthrough and setup guidance']
    scope_html=''.join('<li>'+e(v)+'</li>' for v in scope)
    note = '<p class="spec-note">HPs is a manufacturer comparison rating. DC motor lifting capacity is not measured as conventional horsepower.</p>' if any('HPs' in v for v in p['specs'].values()) else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#02060a"><meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{e(url)}"><link rel="icon" href="/assets/home-optimized/hero-door-shield-black-red-192.webp">
<meta property="og:type" content="product"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(url)}"><meta property="og:image" content="{e(BASE+p['imagePath'])}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(description)}"><meta name="twitter:image" content="{e(BASE+p['imagePath'])}">
<link rel="preload" as="image" href="{e(p['imagePath'])}"><link rel="stylesheet" href="{versioned('/css/valiant-product-pages.css')}">
<script type="application/ld+json" data-valiant-product-graph>{schema(p,title,description)}</script>
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script><script defer src="/_vercel/insights/script.js"></script>
<script defer src="{versioned('/js/valiant-product-pages.js')}"></script>
<script defer src="{e(SHARED_ASSETS['/js/global-chrome.min.js'])}"></script>
</head><body data-chrome="off" data-product-model="{e(p['manufacturerModel'])}">{header()}
<main id="main-content"><nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><a href="/garage-door-openers">Garage Door Openers</a><span aria-hidden="true">/</span><span aria-current="page">{e(p['name'])}</span></nav>
<section class="product-hero" aria-labelledby="product-heading"><div class="hero-bg" aria-hidden="true"></div><div class="hero-inner">
{actions()}<div class="hero-layout"><div class="hero-copy"><p class="eyebrow">PLEASANTON · TRI-VALLEY · EAST BAY</p><h1 id="product-heading">LIFTMASTER<span>{e(label)}</span></h1><p class="subtitle">{e(p['headline'])}</p><ul class="benefits">{feature_list}</ul><a class="hero-detail-link" href="#pricing">View hardware &amp; installation pricing ↓</a></div>
<figure class="product-visual"><span class="model-chip">{e(p['mount'])} · {e(p['manufacturerModel'])}</span><img class="product-image" src="{e(p['imagePath'])}" alt="{e(p['name'])} garage door opener" width="1080" height="1080" fetchpriority="high"><figcaption>{e(p['name'])} · Supplied and professionally installed by Valiant</figcaption></figure></div>
<div class="feature-row"><div><strong>VERIFIED<br>COMPATIBILITY</strong></div><div><strong>ITEMIZED<br>PRICING</strong></div><div><strong>LOCAL<br>INSTALLATION</strong></div><div><strong>TESTED<br>BEFORE HANDOFF</strong></div></div></section>
<section class="price-section" id="pricing" aria-labelledby="pricing-heading"><div class="content-inner"><span class="section-eyebrow">CLEAR PRICING. DEFINED SCOPE.</span><h2 id="pricing-heading">Your opener. Your installation.</h2><div class="price-grid">
<article class="price-card"><span class="price-eyebrow">{e(p['name'])} · HARDWARE</span><p class="price-value">${p['price']:,}<span>USD</span></p><p class="price-note">Opener hardware price. Installation labor and applicable tax are additional.</p><a class="primary-btn" data-product-cta="estimate" href="/quote">REQUEST YOUR ESTIMATE →</a></article>
<article class="scope-card"><span class="price-eyebrow">{'WALL-MOUNT' if wall else 'STANDARD OVERHEAD'} INSTALLATION</span><p class="price-value"><small>From</small> ${p['installationBase']:,}<span>labor</span></p><ul class="scope-list">{scope_html}</ul><p class="price-disclaimer">Final labor depends on the site and approved scope. Accessories, rail changes, electrical corrections, door repairs and other required work are quoted separately.</p></article>
</div><p class="price-disclaimer">Your written estimate confirms the selected product, compatibility, labor, applicable tax and total before work is approved. Product and appointment availability are confirmed when booking.</p></div></section>
<section class="content" aria-labelledby="overview-heading"><div class="content-inner"><span class="section-eyebrow">THE RIGHT OPENER FOR YOUR GARAGE</span><h2 id="overview-heading">{e(p['headline'])}</h2><p class="summary">{e(p['summary'])}</p><div class="service-grid">{feature_cards}</div></div></section>
<section class="content content-alt" id="specifications" aria-labelledby="specs-heading"><div class="content-inner"><span class="section-eyebrow">KNOW WHAT YOU’RE CHOOSING</span><h2 id="specs-heading">{e(p['manufacturerModel'])} specifications &amp; fit.</h2><div class="spec-layout"><div><table class="spec-table"><caption>LiftMaster {e(p['manufacturerModel'])} product details</caption><tbody>{specs}</tbody></table>{note}<p class="source-link"><a href="{e(p['manufacturerUrl'])}" target="_blank" rel="noopener noreferrer">View LiftMaster’s product specifications ↗</a></p></div><aside class="service-card compatibility-card"><span class="section-eyebrow">BEFORE WE INSTALL</span><h3>Compatibility comes first.</h3><p>{e(p['compatibility'])}</p><p>An opener is not a substitute for a balanced, mechanically sound door. We inspect the door and explain required corrections before installation.</p><a href="/garage-door-opener-repair">Compare repair with replacement →</a></aside></div></div></section>
<section class="content" aria-labelledby="process-heading"><div class="content-inner"><span class="section-eyebrow">THE VALIANT STANDARD OF EXCELLENCE™</span><h2 id="process-heading">Proof before the recommendation.</h2><p class="summary">We verify the garage, explain the options and document the work—so you know why this model fits and how the finished system performs.</p><div class="service-grid"><article class="service-card"><span class="section-eyebrow">01 · VERIFY</span><h3>Inspect your door.</h3><p>Door balance, springs, sensors, rail or shaft geometry, mounting points and power are checked before the opener is selected.</p></article><article class="service-card"><span class="section-eyebrow">02 · EXPLAIN</span><h3>Approve a clear scope.</h3><p>Your proposal separates hardware, labor and any required corrections. We walk through the choices before approved work begins.</p></article><article class="service-card"><span class="section-eyebrow">03 · PROVE</span><h3>Test the complete system.</h3><p>We set travel and force, test the safety system and review operation with you before the final handoff.</p></article></div></div></section>
{trust()}
<section class="content content-alt" aria-labelledby="warranty-heading"><div class="content-inner"><span class="section-eyebrow">SUPPORT AFTER INSTALLATION</span><h2 id="warranty-heading">Understand your warranty.</h2><div class="price-grid"><article class="service-card"><h3>LiftMaster coverage</h3><p>{e(p['manufacturerWarranty'])}</p><a href="{e(p['manufacturerUrl'])}" target="_blank" rel="noopener noreferrer">Manufacturer details ↗</a></article><article class="service-card"><h3>Valiant installation support</h3><p>Qualifying installed garage door openers carry Valiant’s 5-year coverage when documented on your estimate or invoice. The written terms define eligibility and coverage.</p><a href="/warranty">Read Valiant’s warranty summary →</a></article></div></div></section>
<section class="content" aria-labelledby="questions-heading"><div class="content-inner"><span class="section-eyebrow">BEFORE YOU BOOK</span><h2 id="questions-heading">Your {e(p['manufacturerModel'])} questions, answered.</h2><div class="faq-grid">{questions}</div></div></section>
<section class="content content-alt" aria-labelledby="compare-heading"><div class="content-inner"><span class="section-eyebrow">COMPARE YOUR OPTIONS</span><h2 id="compare-heading">Find the right fit.</h2><div class="related-grid">{related}</div><p class="source-link"><a href="/garage-door-openers">Compare all six LiftMaster openers →</a></p><div class="contact-band" id="contact"><div><h3>Let’s check your garage.</h3><p>Tell us about your door, current opener and what you want to improve.</p></div><a data-product-cta="book" href="{BOOK}">BOOK YOUR INSTALLATION →</a></div><p class="availability-note">Phone requests are answered 24/7. Technician dispatch depends on route, product and parts availability. Appointments at 7:00 PM or later have a $100 service charge before approved work.</p></div></section>
</main><footer class="footer"><div><a href="/">VALIANT GARAGE DOOR</a><p>7059 Commerce Circle Suite L, Pleasanton, CA 94588<br>CA Contractor License #1160068 · <a href="/credentials">View credentials</a></p></div><nav aria-label="Footer"><a href="/garage-door-openers">Compare Openers</a><a href="/service-areas">Service Areas</a><a href="/site-map">Site Map</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a><a href="{PHONE}">(925) 409-4974</a></nav><p>© 2026 Valiant Garage Door LLC. All rights reserved.</p></footer></body></html>
'''

def integrate_discovery():
    # Preserve the existing comparison page and its fragment links.
    hub = PUBLIC / 'garage-door-openers/index.html'
    text = hub.read_text()
    for p in PRODUCTS:
        pattern = r'(<article\b[^>]*\bid="' + re.escape(p['slug']) + r'"[^>]*>)([\s\S]*?)(</article>)'
        def add_link(m):
            body = re.sub(r'\s*<p data-opener-product-link>[\s\S]*?</p>', '', m[2])
            # Keep the comparison copy aligned with each verified model page.
            body = re.sub(r'<p><strong>(?:Price|Hardware):</strong>.*?</p><p>.*?</p>', f'<p><strong>Hardware:</strong> ${p["price"]:,} · Installation labor from ${p["installationBase"]:,}</p><p>{e(p["summary"])}</p>', body, count=1)
            body = re.sub(r'href="https://www\.liftmaster\.com/[^"]+"', 'href="'+e(p['manufacturerUrl'])+'"', body, count=1)
            return m[1]+body+f'<p data-opener-product-link><a href="{p["route"]}">View {e(p["name"])} features, pricing &amp; installation →</a></p>'+m[3]
        text, n = re.subn(pattern, add_link, text, count=1)
        if n != 1:
            raise RuntimeError('Missing comparison card for '+p['slug'])
    hub.write_text(text)
    site_map = PUBLIC / 'site-map/index.html'
    text = site_map.read_text()
    text = re.sub(r'\s*<section\b[^>]*data-opener-product-sitemap[\s\S]*?</section>', '', text)
    links = ''.join(f'<li><a href="{e(p["route"])}">{e(p["name"])} — product &amp; installation</a></li>' for p in PRODUCTS)
    block = f'\n<section class="geo-section" data-opener-product-sitemap><h2>LiftMaster Product Pages</h2><ul>{links}</ul></section>\n'
    site_map.write_text(text.replace('</main>',block+'</main>',1))
    xml_file = PUBLIC / 'sitemap-pages.xml'
    xml = xml_file.read_text()
    additions = ''
    for p in PRODUCTS:
        url = BASE+p['route']
        if '<loc>'+url+'</loc>' not in xml:
            additions += f'  <url><loc>{url}</loc></url>\n'
    if additions:
        xml_file.write_text(xml.replace('</urlset>', additions+'</urlset>'))
    intents_file = ROOT / 'data/page_intents.json'
    intents = json.loads(intents_file.read_text())
    new_routes = {p['route'] for p in PRODUCTS}
    intents['pages'] = [p for p in intents['pages'] if p.get('route') not in new_routes]
    for p in PRODUCTS:
        intents['pages'].append({'route':p['route'],'file':'public'+p['route']+'/index.html','intent':'product_opener','title':f'{p["name"]} Opener & Installation | Valiant','description':f'{p["name"]} opener hardware and professional installation in Pleasanton and the Tri-Valley.','canonical':BASE+p['route'],'h1_html':'LIFTMASTER<span>'+e(p['name'].replace('LiftMaster ',''))+'</span>','sitemap_category':'LiftMaster Product Pages','sitemap_label':p['name'],'include_in_sitemap':True,'include_in_llms':True})
    intents_file.write_text(json.dumps(intents,ensure_ascii=True,indent=2)+'\n')

if __name__ == '__main__':
    for product in PRODUCTS:
        out = PUBLIC / product['route'].lstrip('/') / 'index.html'
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(render(product))
        print('Built '+product['route'])
    integrate_discovery()
    print('Updated opener comparison links, XML sitemap, HTML site map and page intents.')
