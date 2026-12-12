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
from pdf_structure import SheetTags
from localize import translated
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
    ('Soozi Jones Walker, CCIM, SIOR', 'NV B.0001635.CORP', 'soozi@cevegas.com'),
    ('Bobbi Miracle, CCIM, SIOR', 'NV BS.0145625.PC', 'bobbi@cevegas.com'),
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


def text(page, font, pos, value, size, color=INK, right=False, url=None, role="P"):
    x, y = pos
    width = font.text_length(value, fontsize=size)
    x = x - width if right else x
    name = 'Ethic' if font.name.startswith('Ethic') else 'Neue'
    with page.tags.group('Link' if url else role):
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


# Positions are relative to each displayed drawing, independent of its compass.
# Order matches PLANS[suite]['names'] and is shared by visible and spoken labels.
ROOM_POSITIONS = {
    '140': ('upper left', 'lower left', 'lower right', 'middle left'),
    '220': ('upper left', 'lower left', 'lower right', 'upper right', 'lower center'),
    '230': ('upper left', 'lower left', 'upper right', 'upper center', 'lower right', 'lower center'),
    '240': ('upper left', 'upper center', 'lower left', 'upper right', 'lower right', 'lower center'),
    '250': ('upper center', 'lower right'),
    '255': ('upper center', 'lower right'),
    '260': ('upper center', 'lower left'),
    '265': ('upper center', 'lower right'),
    '270': ('upper center', 'lower center'),
    '275': ('upper right', 'center', 'lower center'),
    '280': ('upper left', 'upper right', 'lower right', 'lower left'),
}
ES_POSITIONS = {
    'upper left': 'arriba, izq.', 'upper center': 'arriba, centro', 'upper right': 'arriba, der.',
    'middle left': 'centro, izq.', 'center': 'centro',
    'lower left': 'abajo, izq.', 'lower center': 'abajo, centro', 'lower right': 'abajo, der.',
}


def room_positions(suite, spanish):
    for (_, _, x, y), position in zip(PLANS[suite]['names'], ROOM_POSITIONS[suite], strict=True):
        label = ES_POSITIONS[position] if spanish else position
        yield label.capitalize(), x, y-23, 14, '#535c52'


def insert_plan(page, suite, font, frame, spanish=False):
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
    for label, center, baseline, pts, color in [*labels(suite), *room_positions(suite, spanish)]:
        if spanish:
            label = translated(label).replace(" ft", " pies")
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
    label_size = 9
    label_width = sans.text_length(suite, fontsize=label_size)
    half_width = label_width / 2 + 3
    tag = fitz.Rect(center.x-half_width, center.y-6.2, center.x+half_width, center.y+6.2)
    page.draw_rect(tag, color=None, fill=(.31,.18,.12))
    text(page, sans, (center.x-label_width/2, center.y+3.1), suite, label_size, color=(1,1,1))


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
    page.tags = SheetTags(page)
    page.insert_font(fontname='Ethic', fontbuffer=serif.buffer)
    page.insert_font(fontname='Neue', fontbuffer=sans.buffer)
    page.draw_rect(page.rect, color=None, fill=PAPER)
    with page.tags.group('Figure', 'Summit at Anthem'):
        page.show_pdf_page(fitz.Rect(35, 24, 179, 56.36), logo, 0)
    text(page, sans, (577, 35), '2560 Anthem Village Drive', 9.7, right=True)
    text(page, sans, (577, 50), 'Henderson, Nevada 89052', 9.7, right=True)
    page.draw_line((35, 72), (577, 72), color=RULE, width=.6)
    return page


def leasing_footer(page, serif, sans, spanish=False):
    page.draw_rect(fitz.Rect(0, 602, 612, 708), color=None, fill=INK)
    text(page, serif, (35, 641), 'Agendar una visita' if spanish else 'Schedule a tour', 27, color=PAPER, role='H2')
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
    if spanish:
        lines = [
            'Las superficies y medidas son aproximadas. La superficie rentable puede incluir parte de las áreas comunes.',
            'Verifique medidas, espacios libres y condiciones antes de firmar, encargar muebles o planificar obras.',
            'La disponibilidad, las rentas y las condiciones pueden cambiar sin aviso previo. Esta ficha es orientativa.',
            'Prevalecen el contrato firmado y sus anexos.',
        ]
    for i, line in enumerate(lines):
        text(page, sans, (35, 729+13*i), line, 8.6, color=MUTED)


def render(suite, north, floor, serif, sans, logo, output, spanish=False):
    doc = fitz.open()
    n = suite['suite']
    level = 'Ground floor' if floor['floor'] == 1 else 'Second floor'
    page = new_sheet(doc, serif, sans, logo)
    text(page, serif, (35, 117), (f'Oficina {n}' if spanish else f'Suite {n}'), 41, role='H1')
    rent = suite.get('monthlyRent')
    if rent is None or suite.get('monthlyRentRange'):
        raise ValueError(f'Suite {n} needs a single verified monthly rent to print.')
    amount = Decimal(str(rent)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    text(page, sans, (577, 100), f'${amount:,.0f} ' + ('al mes' if spanish else '/ month'), 15, right=True)
    text(page, sans, (577, 117), (f'{suite["rsf"]:,} pies cuadrados estimados · ' + translated(suite["leaseType"]) if spanish
         else f'{suite["rsf"]:,} estimated sq ft  ·  {suite["leaseType"]}'), 9.8, right=True)
    page.draw_line((35, 134), (577, 134), color=RULE, width=.6)

    if suite.get('conferenceRoom') and suite.get('kitchenArea') == 'Break area':
        text(page, sans, (35, 152), 'Sala de reuniones privada y área de descanso' if spanish else 'Private conference room and break area', 9.8, color=MUTED)

    if n == '220':
        note = ('El plano de referencia muestra el fregadero en la parte superior central. No identifica la sala de reuniones.'
                if spanish else 'The reference plan shows the sink at upper center. It does not identify the conference room.')
        text(page, sans, (35, 165), note, 8.5, color=MUTED)

    width, height = PLANS[n]['box'][2:]
    if width / height > 1.35:
        plan = fitz.Rect(35, 170, 577, 431)
        floor_heading, floor_box = (35, 449), fitz.Rect(35, 460, 319, 579)
        city_heading, city_box = (344, 449), fitz.Rect(344, 456, 577, 580)
    else:
        plan = fitz.Rect(35, 174, 347, 567)
        floor_heading, floor_box = (366, 159), fitz.Rect(364, 170, 577, 298)
        city_heading, city_box = (366, 348), fitz.Rect(364, 360, 577, 542)
    entries = [translated(label).replace(' ft', ' pies') if spanish else label
               for label, *_ in labels(n)]
    summary = ('Plano de la oficina ' if spanish else 'Floor plan of suite ') + n
    summary += ('. Medidas interiores aproximadas. ' if spanish else '. Estimated interior dimensions. ')
    room_count = len(PLANS[n]['names'])
    rooms = []
    for i, (position, *_) in enumerate(room_positions(n, spanish)):
        spoken = position.replace('izq.', 'izquierda').replace('der.', 'derecha')
        rooms.append(f'{spoken}: {entries[2*i]}, {entries[2*i+1]}')
    notes = entries[room_count*2:]
    with page.tags.group('Figure', summary + '. '.join(rooms + notes) + '.'):
        insert_plan(page, n, sans, plan, spanish)
        # Reserve the upper-right corner of the suite panel for its own bearing.
        compass(page, north, sans, (plan.x1 - 15, 153))
    text(page, serif, floor_heading, translated(f'{level} location') if spanish else f'{level} location', 14, role='H2')
    unit = next(item for item in floor['suites'] if item['suite'] == n)
    x, y = unit['label']
    def third(value, extent):
        return min(2, int(3 * value / extent))
    row = (['superior', 'central', 'inferior'] if spanish else ['top', 'middle', 'bottom'])[third(y, floor['height'])]
    col = (['izquierda', 'centro', 'derecha'] if spanish else ['left', 'center', 'right'])[third(x, floor['width'])]
    locator = (f'Oficina {n} resaltada en el plano, fila {row}, columna {col}.'
               if spanish else f'Suite {n} highlighted on the floor plan, {row} row, {col} column.')
    with page.tags.group('Figure', locator):
        insert_locator(page, n, floor, sans, floor_box)
    text(page, serif, city_heading, 'Ubicación en Henderson' if spanish else 'Henderson location', 14, role='H2')
    region = ('Summit at Anthem en Henderson, al suroeste del centro de Henderson.'
              if spanish else 'Summit at Anthem in Henderson, southwest of downtown Henderson.')
    with page.tags.group('Figure', region), fitz.open('pdf', regional_pdf()) as regional:
        page.show_pdf_page(city_box, regional)
    text(page, sans, (577, 590), 'Medidas interiores en pies' if spanish else 'Interior dimensions in feet', 7.8, color=MUTED, right=True)
    leasing_footer(page, serif, sans, spanish)
    doc.set_metadata({'title':f'Summit at Anthem | Plano de la oficina {n}' if spanish else f'Summit at Anthem | Suite {n} leasing plan',
                      'author':'Summit at Anthem', 'subject':'Commercial office leasing information'})
    page.tags.finish('es-US' if spanish else 'en-US')
    doc.subset_fonts()
    brochure = output / (f'leasing-{n}.es.pdf' if spanish else f'leasing-{n}.pdf')
    doc.save(brochure, deflate=True, garbage=4)
    doc.close()
    # Older shared download links use the suite-*.pdf filename.
    if not spanish:
        shutil.copyfile(brochure, output / suite['pdf'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font-dir', type=Path)
    parser.add_argument('--spanish', action='store_true')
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
                if not args.spanish:
                    render_web(suite['suite'])
                render(suite, orientation['suites'][suite['suite']]['north'], floors[suite['floor']],
                       serif, sans, logo, ASSETS/'plans', args.spanish)


if __name__ == '__main__':
    main()
