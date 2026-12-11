"""Build the branded suite PDFs as single-page sheets with suite, floor and Henderson maps.

Requires PyMuPDF, fontTools, Brotli and the Inkscape CLI. The optional --font-dir accepts
uncompressed project fonts named ethic-serif.sfnt and neue-swiss-medium.sfnt.
The reference sheets in content/reference-plans are retained outside the public site.
"""
import argparse
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
from io import BytesIO
import json
import math
import shutil
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET

import fitz
from fontTools.ttLib import TTFont
from suite_artwork import PLANS, labels, render_web, svg_drawing

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'dist/assets'
PAPER = (0.972, 0.965, 0.944)
INK = (0.094, 0.102, 0.094)
MUTED = (0.29, 0.31, 0.28)
RULE = (0.77, 0.77, 0.71)
COPPER = (0.60, 0.36, 0.24)
# Brokerage and state credentials match the website's approved leasing credit.
# Public contacts: cevegas.com/contact-us/, cevegas.com/about/bobbi-miracleccim-resume/
# and sior.com/viewprofile?PersonID=41610.
BROKERS = [
    ('Soozi Jones-Walker', 'NV B.0001635.CORP', 'soozi@cevegas.com'),
    ('Bobbi Miracle', 'NV BS.0145625.PC', 'bobbi@cevegas.com'),
]


def load_font(filename, font_dir):
    if font_dir:
        data = (font_dir / (Path(filename).stem + '.sfnt')).read_bytes()
    else:
        with TTFont(ASSETS / filename) as source:
            source.flavor = None
            buf = BytesIO()
            source.save(buf)
            data = buf.getvalue()
    return fitz.Font(fontbuffer=data)


def text(page, font, pos, value, size, color=INK, right=False, url=None):
    x, y = pos
    width = font.text_length(value, fontsize=size)
    x = x - width if right else x
    name = 'Ethic' if font.name.startswith('Ethic') else 'Neue'
    page.insert_text((x, y), value, fontsize=size, fontname=name, color=color)
    if url:
        page.insert_link({'kind': fitz.LINK_URI, 'from': fitz.Rect(x, y-size, x+width, y+3), 'uri': url})


def compass(page, north, font, center):
    center = fitz.Point(center)
    radians = math.radians(north)
    along = fitz.Point(math.sin(radians), -math.cos(radians))
    across = fitz.Point(-along.y, along.x)
    page.draw_circle(center, 8.8, color=RULE, width=.5)
    for direction, color in [(1, COPPER), (-1, RULE)]:
        tip = center + along * (9.5 * direction)
        page.draw_polyline([tip, center + across*2.4, center - across*2.4, tip],
                           color=color, fill=color, width=.25)
    label = center + along*15
    text(page, font, (label.x-2.3, label.y+2.4), 'N', 7.5, color=MUTED)


def insert_plan(page, suite, font, frame):
    # Keep the compass, divider and art in distinct bands. Both outputs use
    # identical drafted paths and room coordinates; PDF text stays selectable.
    x, y, width, height = PLANS[suite]['box']
    scale = min(frame.width/width, frame.height/height)
    left = frame.x0 + (frame.width-width*scale)/2
    top = frame.y0 + (frame.height-height*scale)/2
    box = fitz.Rect(left, top, left+width*scale, top+height*scale)
    with fitz.open('svg', svg_drawing(suite, with_labels=False).encode()) as vector:
        with fitz.open('pdf', vector.convert_to_pdf()) as plan_pdf:
            page.show_pdf_page(box, plan_pdf, 0)
    for label, center, baseline, pts, color in labels(suite):
        point_size = pts*scale
        position = (left + (center-x)*scale - font.text_length(label,fontsize=point_size)/2,
                    top + (baseline-y)*scale)
        rgb = tuple(int(color[i:i+2],16)/255 for i in (1,3,5))
        text(page, font, position, label, point_size, color=rgb)


@lru_cache(maxsize=None)
def floor_pdf(filename):
    # The floor SVGs use CSS classes and clip paths. Inkscape preserves these
    # when exporting to PDF, so the common spaces and walls match the website.
    return subprocess.run(
        ['inkscape', str(ASSETS/'plans'/filename), '--export-type=pdf',
         '--export-text-to-path', '--export-filename=-'],
        capture_output=True, check=True,
    ).stdout


def insert_locator(page, suite, floor, sans, frame):
    unit = next(item for item in floor['suites'] if item['suite'] == suite)
    width, height = floor['width'], floor['height']
    scale = min(frame.width/width, frame.height/height)
    left = frame.x0 + (frame.width-width*scale)/2
    top = frame.y0 + (frame.height-height*scale)/2
    rect = fitz.Rect(left, top, left+width*scale, top+height*scale)
    with fitz.open('pdf', floor_pdf(floor['plan'])) as base:
        page.show_pdf_page(rect, base, 0)

    def to_page(point):
        return fitz.Point(left + point[0]*scale, top + point[1]*scale)

    polygon = [to_page(point) for point in unit['points']]
    page.draw_polyline(polygon, closePath=True, color=(.47,.26,.17),
                       fill=(.69,.45,.30), fill_opacity=.68, width=.75)
    center = to_page(unit['label'])
    tag = fitz.Rect(center.x-7.4, center.y-4.8, center.x+7.4, center.y+4.8)
    page.draw_rect(tag, color=None, fill=(.31,.18,.12))
    text(page, sans, (center.x-sans.text_length(suite,fontsize=6.8)/2,center.y+2.2),
         suite, 6.8, color=(1,1,1))


@lru_cache(maxsize=1)
def regional_pdf():
    # Reuse the website's north-up regional locator: municipal boundary, Summit,
    # downtown Henderson and Harry Reid International Airport.
    ns = 'http://www.w3.org/2000/svg'
    root = ET.parse(ASSETS/'location.svg').getroot()
    region = root.find(".//*[@id='henderson-area']")
    graphic = ET.Element(f'{{{ns}}}svg', {'width':'203', 'height':'157', 'viewBox':'15 28 203 157'})
    for item in region:
        # The print layout provides its own title and has no box.
        if item.tag == f'{{{ns}}}rect' or item.text == 'Henderson area':
            continue
        graphic.append(item)
    return subprocess.run(['inkscape', '--pipe', '--export-type=pdf',
                           '--export-text-to-path', '--export-filename=-'],
                          input=ET.tostring(graphic), capture_output=True, check=True).stdout


def new_sheet(doc, serif, sans, logo):
    page = doc.new_page(width=612, height=792)
    page.insert_font(fontname='Ethic', fontbuffer=serif.buffer)
    page.insert_font(fontname='Neue', fontbuffer=sans.buffer)
    page.draw_rect(page.rect, color=None, fill=PAPER)
    page.show_pdf_page(fitz.Rect(35, 24, 179, 56.36), logo, 0)
    text(page, sans, (577, 35), '2560 Anthem Village Drive', 9.7, right=True)
    text(page, sans, (577, 50), 'Henderson, Nevada 89052', 9.7, right=True)
    page.draw_line((35, 72), (577, 72), color=RULE, width=.6)
    return page


def leasing_footer(page, serif, sans):
    page.draw_rect(fitz.Rect(0, 602, 612, 708), color=None, fill=INK)
    text(page, serif, (35, 641), 'Schedule a tour', 27, color=PAPER)
    text(page, sans, (36, 663), '702-316-4500', 13, color=PAPER, url='tel:+17023164500')
    x = 282
    text(page, sans, (x, 622), 'Commercial Executives Real Estate Services', 11.3, color=PAPER)
    for i, (name, licence, email) in enumerate(BROKERS):
        y = 646 + 32*i
        text(page, sans, (x, y), name + '  ·  ' + licence, 9, color=PAPER)
        text(page, sans, (x, y+12), email, 8.7, color=PAPER, url='mailto:'+email)
    # These terms accompany the sheet even when printed or forwarded.
    lines = [
        'Square footage and interior dimensions are approximate. Rentable area may include a share of common areas.',
        'Tenants should verify measurements, clearances and conditions on site before signing a lease or planning work.',
        'Availability, pricing, terms and other property information are subject to change without notice. This sheet is for',
        'planning purposes only. An executed lease and its exhibits govern.',
    ]
    for i, line in enumerate(lines):
        text(page, sans, (35, 729+13*i), line, 8.6, color=MUTED)


def render(suite, north, floor, serif, sans, logo, output):
    doc = fitz.open()
    n = suite['suite']
    level = 'Ground floor' if floor['floor'] == 1 else 'Second floor'
    page = new_sheet(doc, serif, sans, logo)
    text(page, serif, (35, 117), f'Suite {n}', 41)
    rent = suite.get('monthlyRent')
    if rent is None or suite.get('monthlyRentRange'):
        raise ValueError(f'Suite {n} needs a single verified monthly rent to print.')
    amount = Decimal(str(rent)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    text(page, sans, (577, 100), f'${amount:,.0f} / month', 15, right=True)
    text(page, sans, (577, 117), f'{suite["rsf"]:,} estimated sq ft  ·  {suite["leaseType"]}', 9.8, right=True)
    page.draw_line((35, 134), (577, 134), color=RULE, width=.6)

    width, height = PLANS[n]['box'][2:]
    if width / height > 1.35:
        plan = fitz.Rect(35, 170, 577, 431)
        floor_heading, floor_box = (35, 449), fitz.Rect(35, 460, 319, 579)
        city_heading, city_box = (344, 449), fitz.Rect(344, 456, 577, 580)
    else:
        plan = fitz.Rect(35, 174, 347, 567)
        floor_heading, floor_box = (366, 159), fitz.Rect(364, 170, 577, 298)
        city_heading, city_box = (366, 348), fitz.Rect(364, 360, 577, 542)
    insert_plan(page, n, sans, plan)
    # Reserve the upper-right corner of the suite panel for its own bearing.
    compass(page, north, sans, (plan.x1 - 15, 153))
    text(page, serif, floor_heading, f'{level} location', 14)
    insert_locator(page, n, floor, sans, floor_box)
    text(page, serif, city_heading, 'Henderson location', 14)
    with fitz.open('pdf', regional_pdf()) as regional:
        page.show_pdf_page(city_box, regional)
    text(page, sans, (577, 590), 'Interior dimensions in feet', 7.8, color=MUTED, right=True)
    leasing_footer(page, serif, sans)
    doc.set_metadata({'title':f'Summit at Anthem | Suite {n} leasing plan',
                      'author':'Summit at Anthem', 'subject':'Commercial office leasing information'})
    doc.subset_fonts()
    brochure = output / f'leasing-{n}.pdf'
    doc.save(brochure, deflate=True, garbage=4)
    doc.close()
    # Older shared download links use the suite-*.pdf filename.
    shutil.copyfile(brochure, output / suite['pdf'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font-dir', type=Path)
    args = parser.parse_args()
    serif = load_font('ethic-serif.woff', args.font_dir)
    sans = load_font('neue-swiss-medium.woff2', args.font_dir)
    suites = json.loads((ROOT/'content/suites.json').read_text())['suites']
    orientation = json.loads((ROOT/'content/plan-orientation.json').read_text())
    floors = {floor['floor']: floor for floor in json.loads((ROOT/'content/floor-locations.json').read_text())}
    with fitz.open(ASSETS/'summit.svg') as svg:
        logo_pdf = svg.convert_to_pdf()
    with fitz.open('pdf', logo_pdf) as logo:
        for suite in suites:
            if suite['showForReview']:
                render_web(suite['suite'])
                render(suite, orientation['suites'][suite['suite']]['north'], floors[suite['floor']],
                       serif, sans, logo, ASSETS/'plans')


if __name__ == '__main__':
    main()
