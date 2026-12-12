"""Render the portable HTML review from the editable property records."""
import json
import math
from functools import lru_cache
from hashlib import sha256
from html import escape as esc
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlencode
from tools.localize import render_languages

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
read_json = lambda name: json.loads((ROOT/'content'/name).read_text())
inventory = read_json('suites.json')
suites = [s for s in inventory['suites'] if s['showForReview']]
media = read_json('media.json')
dimensions = read_json('suite-dimensions.json')
orientation = read_json('plan-orientation.json')
floor_maps = read_json('floor-locations.json')
address = '2560 Anthem Village Drive, Henderson, NV 89052'
directions = 'https://www.google.com/maps/dir/?' + urlencode({'api':1,'destination':address})
prefix = ''
action_arrow = '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 12h17m-7-7 7 7-7 7"/></svg>'

@lru_cache(maxsize=None)
def versioned_asset(path):
    revision = sha256((OUT/'assets'/path).read_bytes()).hexdigest()[:12]
    return f'assets/{path}?v={revision}'

def pic(slot, *, eager=False):
    m = media[slot]
    return (f'<img src="{prefix}assets/photos/{esc(m["file"])}" alt="{esc(m["alt"])}" '
            f'width="1600" height="1200" style="object-position:{esc(m["position"])}" '
            + ('fetchpriority="high" loading="eager"' if eager else 'loading="lazy"') + ' decoding="async">')

def header(tour_url, active, *, homepage=False):
    home = prefix + 'index.html'
    items = (
        ('The building', 'Building', home + '#building'),
        ('Availability', 'Availability', home + '#availability'),
        ('Location', 'Location', home + '#location'),
        ('Gallery', 'Gallery', '#gallery' if homepage else home + '#gallery'),
        ('Building directory', 'Directory', prefix + 'directory.html'),
    )
    def nav_link(item):
        label, short, href = item
        current = ' aria-current="page"' if active == href else ''
        if label == short:
            content = label
        else:
            content = f'<span class="nav-long">{label}</span><span class="nav-short">{short}</span>'
        return f'<a href="{esc(href)}"{current}>{content}</a>'

    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-head" id="site-header"><div class="head-row">
<a class="brand-home" href="{home}" aria-label="Summit at Anthem home"><img class="brand-full" src="{prefix}assets/summit-motion.svg" width="1780" height="400" alt=""><img class="brand-mark" src="{prefix}assets/mark-motion.svg" width="400" height="400" alt=""></a>
<nav class="head-nav" aria-label="Primary">{''.join(nav_link(item) for item in items)}</nav>
<!--language--><a class="tour-link action-hover" href="{esc(tour_url)}">Schedule a tour {action_arrow}</a>
<button class="head-toggle" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-nav" type="button"><span></span><span></span></button>
</div><nav class="head-menu" id="mobile-nav" aria-label="Mobile navigation" hidden>{''.join(nav_link(item) for item in items)}</nav></header><div class="head-spacer" aria-hidden="true"></div>'''

def brokerage():
    return '''<div class="leasing-credit"><strong>Commercial Executives Real Estate Services</strong>
<span>Soozi Jones Walker, CCIM, SIOR · NV B.0001635.CORP</span>
<span>Bobbi Miracle, CCIM, SIOR · NV BS.0145625.PC</span><a href="tel:+17023164500">702-316-4500</a></div>'''

footer_lockup = (OUT/'assets/summit-footer.svg').read_text().strip().replace('<svg ', '<svg aria-hidden="true" focusable="false" ', 1)

def footer():
    return f'''<footer class="property-footer" id="footer"><div class="footer-frame">
<div class="footer-signature"><a href="{prefix}index.html" aria-label="Summit at Anthem home">{footer_lockup}</a>
<img class="footer-facade" src="{prefix}{versioned_asset('anthem-facade.svg')}" alt="" width="800" height="286" loading="lazy" decoding="async">
</div>
<div class="footer-columns">
<nav aria-label="Building resources"><h2>Building resources</h2><a href="{prefix}index.html#availability">Availability</a><a href="{prefix}directory.html">Building directory</a></nav>
<section><h2>Leasing</h2>{brokerage()}</section>
<section class="management-contact"><h2>Property management</h2><p>Regent Partners, LLC</p><a href="tel:+17029145715">702-914-5715</a><a href="{prefix}tenants.html">Tenant services</a></section></div>
<div class="footer-base"><span>© 2027 Anthem Properties LLC</span><address><a href="{esc(directions)}" aria-label="Directions to 2560 Anthem Village Drive, Henderson, NV 89052">2560 Anthem Village Drive, Henderson, NV 89052</a></address><a href="{prefix}legal.html">Legal &amp; disclosures</a></div>
</div></footer>'''

def page(title, desc, content, *, prefetch=False, suite_id=None, active=None):
    home = prefix + 'index.html'
    tour_url = f'{home}?suite={suite_id}#tour' if suite_id else home + '#tour'
    preload = ''
    map_styles = ''
    if prefetch:
        map_styles = f'<link rel="stylesheet" href="{versioned_asset("location.css")}"><link rel="stylesheet" href="{versioned_asset("gallery.css")}">'
        map_styles += f'<link rel="stylesheet" href="{versioned_asset("suite-drawer.css")}">'
        film = media['hero']['film']
        preload = ''.join(
            f'<link rel="preload" as="image" media="{query}" href="assets/film/{esc(film[key])}">'
            for key, query in [('phonePoster', '(max-width: 650px)'), ('poster', '(min-width: 651px)')]
        )
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="form-action 'none'; object-src 'none'; base-uri 'none'; connect-src 'none'; script-src 'self'; frame-src 'none'; img-src 'self' data:; media-src 'self'; font-src 'self'"><meta name="robots" content="noindex,nofollow,noarchive"><meta name="theme-color" content="#e8e2d7"><title>{esc(title)} | Summit at Anthem</title><meta name="description" content="{esc(desc)}"><link rel="icon" href="{prefix}assets/mark.svg" type="image/svg+xml"><link rel="preload" as="font" href="{prefix}assets/ethic-serif.woff" type="font/woff" crossorigin>{preload}<link rel="stylesheet" href="{prefix}{versioned_asset("site.css")}">{map_styles}<script src="{prefix}{versioned_asset("site.js")}" defer></script></head><body>{header(tour_url,active,homepage=prefetch)}<main id="main">{content}</main>{footer()}</body></html>'''

def linkbtn(href,label,style='dark'):
    return f'<a class="button {style} action-hover" href="{esc(href)}">{esc(label)} {action_arrow}</a>'

def suiteurl(s): return f'suites/{s["suite"]}.html'

def compass(north):
    """Bearing of north in clockwise degrees from the top of this specific drawing."""
    angle = float(north) % 360
    letters = []
    for i, letter in enumerate('NESW'):
        radians = math.radians(angle + i * 90)
        x, y = 50 + 39 * math.sin(radians), 50 - 39 * math.cos(radians)
        css = ' class="true-north"' if letter == 'N' else ''
        letters.append(f'<text x="{x:.2f}" y="{y:.2f}"{css}>{letter}</text>')
    return f'''<svg class="cardinal" viewBox="0 0 100 100" role="img" aria-label="Compass. North is {angle:.0f} degrees clockwise from the top of this plan."><circle cx="50" cy="50" r="24"/><g transform="rotate({angle:.2f} 50 50)"><path class="north-point" d="M50 23 57 50 50 47 43 50Z"/><path class="south-point" d="M50 77 43 50 50 53 57 50Z"/><line x1="29" y1="50" x2="38" y2="50"/><line x1="62" y1="50" x2="71" y2="50"/></g>{''.join(letters)}</svg>'''

def field_note():
    return '<p class="measurements-disclosure">Dimensions and areas are approximate and provided for planning only. Prospective tenants should verify measurements, clearances and conditions on site before signing a lease, ordering furniture or planning improvements. The executed lease and its exhibits govern.</p>'

def suite_plan(suite):
    n = suite['suite']
    rooms = dimensions['suites'].get(n, {}).get('rooms', [])
    measures = ', '.join(f'{room["name"]} {room["dimensions"]}' for room in rooms)
    label = f'Suite {n} floor plan. Estimated interior dimensions: {measures}'
    north = orientation['suites'].get(n, {}).get('north')
    bearing = compass(north) if north is not None else ''
    source = prefix + versioned_asset('plans/' + suite['plan'])
    note = '<p class="micro">The reference plan shows the break area sink at upper center. The private conference room location is unverified.</p>' if n == '220' else ''
    return f'''<figure class="suite-drawing"><figcaption>Suite plan{bearing}</figcaption>
<div class="suite-art"><img src="{source}" alt="{esc(label)}" decoding="async" fetchpriority="high"></div>{note}</figure>'''

def suite_locator(s):
    floor = next(level for level in floor_maps if level['floor'] == s['floor'])
    unit = next(unit for unit in floor['suites'] if unit['suite'] == s['suite'])
    points = ' '.join(f'{x},{y}' for x,y in unit['points'])
    w,h = floor['width'],floor['height']
    level_name = floor_name(s['floor'])
    source = prefix + versioned_asset('plans/' + floor['plan'])
    return f'''<figure class="suite-locator"><figcaption>{level_name} location{compass(orientation['floorNorth'])}</figcaption>
<svg viewBox="0 0 {w} {h}" role="img" aria-label="Suite {s['suite']} highlighted on the {level_name.lower()}">
<image href="{source}" width="{w}" height="{h}"/><polygon points="{points}"/></svg></figure>'''

def monthly_rent(suite):
    amount = Decimal(str(suite['monthlyRent'])).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    return f'${amount:,.0f}'


def floor_name(number):
    return 'Ground floor' if number == 1 else 'Second floor'

def suite_detail(s, *, drawer=False):
    n = s['suite']
    level = floor_name(s['floor'])
    tour = f'{prefix}index.html?suite={n}#tour'
    brochure = prefix + versioned_asset(f'plans/leasing-{n}.pdf')
    back = f'{prefix}index.html?floor={s["floor"]}#suite-{n}'
    exposure = orientation['suites'].get(n, {}).get('exposure')
    facts = [('Lease structure', s.get('leaseType') or 'Confirm with leasing')]
    amenities = []
    if s.get('conferenceRoom'):
        amenities.append('Private conference room')
    if s.get('kitchenArea') in ('Kitchen', 'Break area'):
        amenities.append(s['kitchenArea'].lower())
    if amenities:
        facts.append(('In-suite amenities', ' and '.join(amenities)))
    if exposure:
        facts.append(('Exposure', exposure))
    facts.append(('Estimated team size', f'{s["teamMin"]}–{s["teamMax"]} people'))
    terms = ''.join(f'<div><dt>{esc(label)}</dt><dd>{esc(value)}</dd></div>' for label, value in facts)
    heading = f'<h2 id="suite-drawer-heading">Suite {n}.</h2>' if drawer else f'<h1>Suite {n}.</h1>'
    return_link = '' if drawer else f'<a class="line-link return-to-floor" href="{back}">Back to {level.lower()} availability</a>'
    if drawer:
        tour = f'?suite={n}#tour'
    return f'''<article class="leasing-sheet pad" data-floor="{s["floor"]}" data-suite="{n}">
{return_link}
<header class="leasing-title">{heading}
<dl class="suite-metrics"><div><dt>Estimated square feet</dt><dd>{s["rsf"]:,}</dd></div><div><dt>Monthly rent</dt><dd>{esc(monthly_rent(s))}</dd></div></dl></header>
<div class="leasing-layout">{suite_plan(s)}
<div class="leasing-terms"><dl class="leasing-facts">{terms}</dl>
<div class="leasing-actions">{linkbtn(tour,'Schedule a tour')}<a href="{brochure}" download>Download suite and floor plans (PDF)</a></div>
{suite_locator(s)}</div></div>{field_note()}</article>'''

def select(name,label,choices):
    return f'<label>{esc(label)}<select name="{name}">'+''.join(f'<option value="{esc(v)}">{esc(l)}</option>' for v,l in choices)+'</select></label>'

def inp(name,label,kind='text',required=False,ac=None):
    return f'<label>{label}<input name="{name}" type="{kind}"'+(' required' if required else '')+(f' autocomplete="{ac}"' if ac else '')+'></label>'

def leasing_form():
    return f'''<form class="inquiry" data-kind="leasing"><p class="tour-suite-context" hidden></p><div class="form-grid">{inp("name","Name","text",True,"name")}{inp("email","Email","email",True,"email")}{inp("company","Company (optional)","text",False,"organization")}{inp("phone","Phone (optional)","tel",False,"tel")}<label class="wide">Message (optional)<textarea name="message" rows="2"></textarea></label><label class="wide opt-in"><input type="checkbox" name="updates"> Email me occasional availability updates (optional; preview does not enroll you).</label></div><p class="form-note">Use sample details. This test stays on your device. For a tour, call Commercial Executives at <a href="tel:+17023164500">702-316-4500</a>. <a href="legal.html#privacy">How this form uses your information</a>.</p><button class="button dark action-hover" type="submit" disabled>Schedule a tour {action_arrow}</button><p class="form-status" role="status" tabindex="-1"></p><noscript>Enable JavaScript to test this form.</noscript></form>'''

def gallery():
    sequence = media['gallery']['sequence']
    slides = []
    for slot in sequence:
        item = media[slot]
        width, height = item['preview_dimensions']
        shape = 'portrait' if height > width else 'landscape'
        src = versioned_asset('photos/' + item['file'])
        slides.append(f'''<figure id="photo-{esc(slot)}" class="album-slide {shape}">
<div class="album-frame"><img src="{src}" alt="{esc(item["alt"])}" width="{width}" height="{height}"
loading="lazy" decoding="async" style="object-position:{esc(item["position"])}"></div>
<figcaption>{esc(item["caption"])}</figcaption>
<button type="button" class="album-panel" aria-label="{esc(item["caption"])}"></button></figure>''')
    return f'''<section class="property-album pad" id="gallery" aria-labelledby="album-heading">
<div class="album-heading"><h2 id="album-heading">Around the building.</h2>
<div class="album-controls" hidden><button type="button" data-step="-1" aria-controls="album-track" aria-label="Previous photograph">Previous</button>
<span class="album-count" aria-hidden="true">1 / {len(slides)}</span>
<button type="button" data-step="1" aria-controls="album-track" aria-label="Next photograph">Next</button></div></div>
<div class="album-track" id="album-track" tabindex="0" role="region" aria-label="Property photographs, horizontal gallery">
{''.join(slides)}</div><span class="album-announcement" role="status"></span></section>
<script defer src="{versioned_asset('gallery.js')}"></script>'''

def gallery_page():
    return f'''<section class="utility-page pad" data-gallery-archive><div><h1>Gallery.</h1>
<a href="index.html#gallery">View the property gallery</a></div></section>
<script defer src="{versioned_asset('gallery.js')}"></script>'''

places=[('Anthem Country Club','1 Club Side Drive, Henderson, NV','2.1 mi','8–10 min'),('Seven Hills','1550 Seven Hills Dr, Henderson, NV','2.2 mi','~7 min'),('DragonRidge Country Club','552 S Stephanie St, Henderson, NV','5.9 mi','12–15 min'),('MacDonald Highlands','MacDonald Ranch Dr & W Horizon Ridge Pkwy, Henderson, NV','4.4 mi','~9 min'),('Ascaya','1 Ascaya Blvd, Henderson, NV','5.0 mi','~11 min'),('I-215','I-215 & S Eastern Ave, Henderson, NV','3.6 mi','7–12 min'),('Henderson Executive Airport','3500 Executive Terminal Dr, Henderson, NV','4.8 mi','11–12 min'),('Harry Reid International Airport','Harry Reid International Airport Terminal 1, Las Vegas, NV','9.9 mi','18–25 min')]
places[4:4] = [('Green Valley Ranch','2300 Paseo Verde Pkwy, Henderson, NV','3.5 mi','~8 min'),('St. Rose Dominican Hospital, Siena Campus','3001 St Rose Pkwy, Henderson, NV','2.8 mi','~6 min')]
def location():
    from xml.dom import minidom

    map_url = versioned_asset('location.svg')
    document = minidom.parse(str(OUT/'assets/location.svg'))
    artwork = document.documentElement
    artwork.setAttribute('class', 'destination-map')
    # Keep the responsive label positions from the map. Only the large
    # geographic layer is external, so it can be cached independently.
    style = artwork.getElementsByTagName('style')[0]
    artwork.removeChild(style)
    definitions = artwork.getElementsByTagName('defs')[0]
    inset = next(g for g in definitions.childNodes if g.nodeType == g.ELEMENT_NODE and g.getAttribute('id') == 'henderson-area')
    for use in list(artwork.getElementsByTagName('use')):
        fragment = use.getAttribute('href')
        if fragment == '#basemap':
            use.setAttribute('href', map_url + fragment)
        elif fragment == '#henderson-area':
            copy = inset.cloneNode(deep=True)
            copy.removeAttribute('id')
            use.parentNode.replaceChild(copy, use)
    artwork.removeChild(definitions)
    # These four cartographic names are more specific than their list labels.
    point_names = {
        'Green Valley Ranch': 'Green Valley Ranch Resort',
        'St. Rose Dominican Hospital, Siena Campus': 'St. Rose Dominican Siena Campus',
        'I-215': 'I-215 at Eastern Avenue',
        'Henderson Executive Airport': 'Henderson Executive Airport terminal',
    }
    lines = []
    for title,dest,miles,mins in places:
        url = 'https://www.google.com/maps/dir/?' + urlencode({'api':1,'origin':address,'destination':dest,'travelmode':'driving'})
        point = esc(point_names.get(title, title), quote=True)
        lines.append(f'<li><a href="{esc(url)}" data-map-place="{point}">{esc(title)}</a><span>{miles}</span><span>{mins}</span></li>')
    return f'''<section class="location pad" id="location"><div class="section-intro location-title"><h2>Getting here.</h2><a class="line-link" href="{esc(directions)}">Get directions</a></div><div class="location-grid"><div class="geo"><a class="location-frame" href="{map_url}" aria-label="Open full-size destination map">{artwork.toxml()}</a></div><div class="distances"><div class="miles-head"><span>Destination</span><span>Distance</span><span>Est. drive</span></div><ul>{''.join(lines)}</ul></div></div></section><script src="{versioned_asset("location.js")}" defer></script>'''


def floor_map(level, inventory_by_id):
    floor = level['floor']
    w, h = level['width'], level['height']
    name = floor_name(floor)
    links = []
    for unit in level['suites']:
        n = unit['suite']
        if n not in inventory_by_id:
            continue
        points = ' '.join(f'{x},{y}' for x,y in unit['points'])
        label = ''
        if 'label' in unit:
            x, y = unit['label']
            label = f'<text x="{x}" y="{y}" font-size="{w*.014:.2f}" class="suite-map-number" aria-hidden="true">{n}</text>'
        s = inventory_by_id[n]
        url = suiteurl(s) if "rsf" in s else f"?suite={n}#tour"
        tip = f'Suite {n} · {s["rsf"]:,} estimated sq ft · {monthly_rent(s)} / month' if 'rsf' in s else f'Suite {n}'
        links.append(f'<a href="{url}" data-select="{n}" aria-label="View Suite {n}"><title>{esc(tip)}</title><polygon points="{points}"/>{label}</a>')
    landmarks = level.get('landmarks', [])
    markers = ''.join(f'<g class="waypoint" aria-hidden="true" transform="translate({pt["x"]} {pt["y"]})"><circle r="9"/><text y=".35em">{i}</text></g>' for i, pt in enumerate(landmarks,1))
    key = ''
    if landmarks:
        entries = ''.join(f'<li><span aria-hidden="true">{i}</span>{esc(pt["name"])}</li>' for i, pt in enumerate(landmarks,1))
        key = f'<ol class="plan-key" aria-label="{name} landmarks">{entries}</ol>'
    return f'''<section class="floor-view" data-floor="{floor}" id="floor-{floor}" aria-label="{name} plan"><h3 class="no-js-floor">{name}</h3>
<div class="floor-toolbar"><div class="map-legend"><span><i aria-hidden="true"></i>Available suite</span><span><i class="common-swatch" aria-hidden="true"></i>Shared space</span></div>
<button type="button" class="map-zoom text-button js-only" aria-controls="map-scroll-{floor}" aria-label="Enlarge {name.lower()} plan" aria-pressed="false">Enlarge plan</button>{compass(orientation['floorNorth'])}</div>
<div class="map-scroll" id="map-scroll-{floor}" role="region" aria-label="{name} interactive floor plan" tabindex="0"><div class="floor-image"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="group" aria-label="{name} suite map"><image href="assets/plans/{esc(level["plan"])}" width="{w}" height="{h}"/>{''.join(links)}{markers}</svg></div></div>
{key}</section>'''

def availability():
    inventory_by_id = {s['suite']: s for s in suites}
    inquiries = inventory.get('inquiryOnly', [])
    tabs, views, rows = [], [], []
    for level in floor_maps:
        floor = level['floor']
        count = sum(s['floor'] == floor for s in suites + inquiries)
        name = floor_name(floor)
        tabs.append(f'<a href="?floor={floor}#floor-{floor}" data-floor-choice="{floor}">{name} <small>{count} available</small></a>')
        views.append(floor_map(level, {**inventory_by_id, **{s['suite']: s for s in inquiries}}))
    for s in suites:
        n = s['suite']
        offices = s['privateOffices']
        conference = s['conferenceRoom']
        kitchen = s['kitchenArea']
        lease = {'Modified Gross': 'Modified gross', 'Full Service Gross': 'Full-service gross'}[s['leaseType']]
        features = [f'{offices} private office' + ('' if offices == 1 else 's') if offices else 'Open office']
        if conference:
            features.append('Conference room')
        elif conference is None:
            features.append('Conference room: confirm with leasing')
        if kitchen is None:
            features.append('Break area: confirm with leasing')
        elif kitchen != 'None':
            features.append(kitchen)
        absent = '<span aria-hidden="true">—</span><span class="inventory-sr">None</span>'
        conference_text = 'Confirm with leasing' if conference is None else 'Yes' if conference else absent
        kitchen_text = 'Confirm with leasing' if kitchen is None else absent if kitchen == 'None' else esc(kitchen)
        rows.append(f'''<tr id="suite-{n}" data-suite="{n}" data-floor="{s["floor"]}" data-min="{s["teamMin"]}" data-max="{s["teamMax"]}">
<th scope="row"><a href="{suiteurl(s)}" data-select="{n}">Suite {n}</a><small class="suite-status">{esc(s["status"])}</small>
<small class="compact-features">{esc(" · ".join(features))}</small></th>
<td>{s["rsf"]:,}</td><td class="inventory-extra">{offices}</td><td class="inventory-extra">{conference_text}</td>
<td class="inventory-extra">{kitchen_text}</td><td class="inventory-extra">{esc(lease)}</td>
<td>{esc(monthly_rent(s))}<small class="compact-lease">{esc(lease)}</small></td></tr>''')
    for inquiry in inquiries:
        number = esc(inquiry['suite'])
        rows.append(f'''<tr id="suite-{number}" data-suite="{number}" data-floor="{inquiry['floor']}" data-min="{inquiry['teamMin']}" data-max="{inquiry['teamMax']}">
<th scope="row"><a href="?suite={number}#tour">Suite {number}</a><small class="suite-status">Available</small></th>
<td colspan="6">Contact leasing for pricing and suite details.</td></tr>''')
    choices = [('all','Any size')] + [(str(n),f'{n} people') for n in (2,4,6,8,10,12)]
    details = ''.join(f'<template id="detail-{s["suite"]}">{suite_detail(s, drawer=True)}</template>' for s in suites)
    return f'''<section class="availability pad" id="availability"><div class="section-intro"><h2>Available suites.</h2></div>
<div class="floor-atlas" id="floor-plans"><nav class="floor-choices" aria-label="Choose a floor">{''.join(tabs)}</nav>{''.join(views)}</div>
<div class="inventory-table" id="suite-list"><div class="inventory-heading"><h3>Suite availability</h3><div class="filters js-only">{select('fit','Team size',choices)}</div></div>
<p class="inventory-count" role="status">{len(suites) + len(inquiries)} suites</p>
<label class="inventory-view-choice"><input type="checkbox" aria-controls="suite-comparison"> Show all columns</label>
<div class="inventory-scroll"><table id="suite-comparison"><thead><tr><th scope="col">Suite</th><th scope="col">Estimated square feet</th><th scope="col" class="inventory-extra">Private offices</th><th scope="col" class="inventory-extra">In-suite conference room</th><th scope="col" class="inventory-extra">In-suite break area</th><th scope="col" class="inventory-extra">Lease structure</th><th scope="col">Monthly rent</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<div class="empty" hidden><p>No suites match this team size on this floor.</p><button class="text-button" type="button" id="reset">Show all team sizes</button></div>
<p class="micro">Monthly asking rents are subject to change.</p></div></section>
{details}<dialog id="suite-drawer" class="suite-drawer" aria-labelledby="suite-drawer-heading">
<div class="drawer-bar"><button type="button" class="drawer-close" autofocus>Close <span aria-hidden="true">×</span></button></div>
<div class="drawer-content"></div></dialog>'''

film = media['hero']['film']
hero = f'''<section class="film-hero" aria-labelledby="hero-title">
<div class="film-canvas" aria-hidden="true">
<picture><source media="(max-width: 650px)" srcset="assets/film/{esc(film['phonePoster'])}"><img src="assets/film/{esc(film['poster'])}" width="1600" height="900" alt="" fetchpriority="high"></picture>
<video class="hero-video" muted playsinline loop preload="none" tabindex="-1" data-desktop="assets/film/{esc(film['desktop'])}" data-phone="assets/film/{esc(film['phone'])}"></video></div>
<div class="film-copy"><h1 id="hero-title">Executive and Professional Offices</h1><p>Fully renovated mini-suites and larger offices in Henderson, ranging from 350 to 2,000 square feet. Available for immediate occupancy.</p><a class="button film-cta action-hover" href="#tour"><span>Schedule a tour</span>{action_arrow}</a></div>
<button type="button" class="film-control" hidden aria-label="Pause video"><span aria-hidden="true"></span></button></section>'''
spaces=f'''<section class="spaces pad" id="building"><figure>{pic("walk")}</figure><div class="space-story"><h2>Inside the building.</h2><p>Summit sits in Anthem Village, an established Henderson office park. The second floor has views of the Las Vegas Strip.</p><ul class="building-features"><li>Fully renovated in 2026</li><li>Top-of-the-line finishes throughout</li><li>Two shared breakrooms</li><li>Fully remodeled multi-stall restrooms on each floor</li><li>Exterior building directory signage for all tenants</li><li>Shared conference room</li><li>Under 10 minutes by car to Anthem, Seven Hills and MacDonald Highlands. About 10–15 minutes to DragonRidge and Ascaya.</li><li>Dedicated internet in each suite and Wi-Fi in shared spaces</li><li>Daily janitorial service and dedicated property management</li></ul></div></section>'''
tour=f'''<section class="tour pad" id="tour"><div class="tour-copy"><h2>Schedule a tour.</h2><div class="broker">{brokerage()}</div></div>{leasing_form()}</section>'''
(OUT/'index.html').write_text(page('Executive and Professional Offices','Explore mini-suites and larger professional offices at Summit at Anthem in Henderson, Nevada. See the shared amenities, compare floor plans and schedule a tour.',hero+spaces+location()+gallery()+availability()+tour,prefetch=True))
(OUT/'gallery.html').write_text(page('Gallery','Photographs of the offices, shared spaces and grounds at Summit at Anthem in Henderson.',gallery_page(),active='gallery.html'))
tenant=f'''<section class="utility-page pad"><div><h1>Maintenance<br>requests.</h1><p>For building or suite repairs, contact Regent Partners.</p><p class="micro">For an urgent building issue, use the after-hours contact in your tenant materials.</p></div><form class="inquiry" data-kind="maintenance"><div class="form-grid">{inp("suite","Suite number","text",True)}{inp("name","Name","text",True,"name")}{inp("email","Email","email",True,"email")}{inp("phone","Phone (optional)","tel",False,"tel")}{select("issue","Issue category",[("General","General maintenance"),("Climate","Heating or cooling"),("Plumbing","Plumbing"),("Lighting","Lighting or electrical"),("Access","Building access"),("Cleaning","Cleaning")])}<label class="wide">Issue description<textarea rows="4" name="message" required></textarea></label></div><p class="form-note">Use sample details. This test stays on your device. For repairs, call Regent Partners at <a href="tel:+17029145715">702-914-5715</a>. <a href="legal.html#privacy">How this form uses your information</a>.</p><button class="button dark action-hover" type="submit" disabled>Test maintenance request {action_arrow}</button><p class="form-status" role="status" tabindex="-1"></p><noscript>Enable JavaScript to test this form.</noscript></form></section>'''
(OUT/'tenants.html').write_text(page('Tenant services','Maintenance request preview for current Summit at Anthem tenants.',tenant))
legal = (ROOT/'content'/'legal.html').read_text()
(OUT/'legal.html').write_text(page('Legal and disclosures', 'Commercial leasing terms, Nevada brokerage disclosures, accessibility, privacy and website terms for Summit at Anthem.', legal))

def directory_page():
    data = read_json('directory.json')
    rows = []
    for tenant in sorted(data['tenants'], key=lambda item: (item['floor'], item['suite'])):
        name = esc(tenant['name'])
        if tenant['website']:
            name = f'<a href="{esc(tenant["website"])}">{name}</a>'
        floor = 'Ground' if tenant['floor'] == 1 else 'Second'
        rows.append(f'<tr data-floor="{tenant["floor"]}"><th scope="row">{name}</th><td>{floor}</td><td>{esc(tenant["suite"])}</td></tr>')
    return f'''<section class="directory pad"><h1>Building directory.</h1>
<p class="directory-address">2560 Anthem Village Drive · Henderson, Nevada</p>
<div class="directory-tools js-only"><label>Find a tenant or suite<input type="search" id="directory-query" autocomplete="off" placeholder="Name or suite number"></label>{select('directory-floor','Floor',[('all','All floors'),('1','Ground floor'),('2','Second floor')])}</div>
<p class="directory-count" role="status">{len(rows)} businesses</p><table><thead><tr><th scope="col">Tenant</th><th scope="col">Floor</th><th scope="col">Suite</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<div class="directory-empty" hidden><p>No matching tenants.</p><button id="clear-directory" class="text-button" type="button">Clear filters</button></div>
<p class="directory-meta"><a href="{esc(directions)}">Get directions</a><span>Updated December 10, 2026</span></p></section>'''

(OUT/'directory.html').write_text(page('Building directory','Find Summit at Anthem tenants by name, floor or suite number.',directory_page(),active='directory.html'))

prefix='../'
for s in suites:
    n=s['suite']
    content=suite_detail(s)
    (OUT/'suites'/f'{n}.html').write_text(page(f'Suite {n} floor plan',s['layout'],content,suite_id=n))
(OUT/'robots.txt').write_text('User-agent: *\nDisallow: /\n')

render_languages()
