"""Leasing diagrams hand-traced against the leveled Lasertech suite surveys.

Coordinates use each suite's 2× plan field (original sheet crop, 40,195 pt).
Walls are drafted as continuous runs, with separate window and fixture detail.
Door leaves and their sweeps terminate at the openings visible in the survey.
Dimensions remain linked to the field-estimate records in content/.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import json
import math

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'dist/assets/plans'
DIMENSIONS = json.loads((ROOT/'content/suite-dimensions.json').read_text())['suites']
INK, SECONDARY = '#303931', '#535c52'

# Each drawing has an individually cropped artboard. The keyed room anchors are
# text baselines and do not encode architectural measurements or scale.
# Doors are (hinge x/y, closed-tip x/y, open angle[, opposite open angle]).
# Positive angles turn clockwise in SVG coordinates. Two angles preserve
# opposed sweeps shown by the source survey at a single hinge.
PLANS = {
    '140': {
        'box': (143, 3, 778, 728),
        'wall': 'M161 402V22H383V82H500V293H797V399H896V683H844L834 704H161Z M383 82V284H238 M161 284H173 M161 403H217 M284 403H505V364 M500 293V298H505 M454 403V705',
        'detail': 'M226 704V711H438V704 M474 704V711H682V704 M896 421H903V574H896 M241 279H286V287H241 M169 400H215V407H169',
        'doors': [
            (173, 284, 238, 284, -90),
            (284, 403, 217, 403, -90),
            (505, 298, 505, 364, -90),
        ],
        'names': [('Upper-left private office','Office',271,141),('Lower-left private office','Office',305,563),('Right private office · widest spans','Office',675,533),('Entry passage · main section','Entry passage',311,338)],
    },
    '220': {
        'box': (3, 69, 1057, 598),
        'wall': 'M984 138V89H24V646H925V459 M984 205V247 M984 207L993 216H1042V391H984V312 M984 391H925V395 M24 368H270 M334 368H350V89 M201 646V444 M201 380V368 M596 89V285 M596 646V395H861',
        'detail': 'M535 89V135H355 M442 98H490V125H442Z M536 135V161H590V104H536 M574 89V103 M24 546H20V646H27 M27 364H198V373H27',
        'doors': [
            (334, 368, 270, 368, 90),
            (201, 380, 201, 444, 90),
            (984, 138, 984, 205, 90),
            (984, 247, 984, 312, 90),
            (925, 395, 861, 395, 90, -90),
        ],
        'note': ('Kitchenette', 445, 157),
        'names': [('Upper-left private office','Office',187,211),('Lower-left private office','Office',112,530),('Lower-right private office','Office',739,514),('Reception · main bay','Reception',766,240),('Open work area · main bay','Work area',398,492)],
    },
    '230': {
        'box': (4, 65, 1055, 605),
        'wall': 'M984 535V521H1041V84H26V645H984V601 M235 84V296 M26 371H276 M346 371H353V645 M597 84V350H919 M983 350H1041 M987 350V449H983 M983 515V521H984 M596 645V459',
        'detail': 'M572 84V101H621V84 M28 252H44Q70 293 28 339 M36 280L107 308 M357 585V640H410V585 M415 645V598H593 M462 607H509V632H462Z M27 410H23V637H27 M602 645V652H980V645',
        'doors': [
            (235, 367, 235, 296, -90, 90),
            (983, 350, 919, 350, 90, -90),
            (983, 515, 983, 449, -90),
            (984, 601, 984, 535, -90),
        ],
        'note': ('Pipe case',142,312),
        'names': [('Upper-left private office','Office',130,186),('Lower-left private office','Office',185,493),('Upper-right private office','Office',814,205),('Open work area · main bay','Work area',427,227),('Reception · main bay','Reception',765,490),('Kitchenette zone','Kitchenette',468,513)],
    },
    '240': {
        'box': (2, 105, 1058, 525),
        'wall': 'M1037 445V129H38V158H23V612H933V584L948 578H971 M1037 445H1031 M1031 505V518 M311 129V372H302 M311 371H315 M23 372H242 M211 372V383 M211 612V444 M590 129V371H371 M590 371H594 M650 371H974 M938 371V445H971 M485 463H615V612',
        'detail': 'M178 129V124H301V129 M321 129V124H441V129 M615 129V124H736V129 M757 129V124H879V129 M1037 149H1042V231H1037 M570 466V564H608V611 M579 528H605V549H579Z M559 612V565H570',
        'doors': [
            (302, 372, 242, 372, 90),
            (315, 371, 371, 371, -90, 90),
            (594, 371, 650, 371, -90, 90),
            (211, 383, 211, 444, 90),
            (1031, 445, 971, 445, -90),
            (1031, 578, 971, 578, 90),
        ],
        'names': [('Upper-left private office','Office',168,242),('Upper-middle private office','Office',448,240),('Lower-left private office','Office',115,507),('Conference room','Conference',809,244),('Reception · main bay','Reception',773,489),('Kitchenette zone','Kitchenette',477,523)],
    },
    '250': {
        'box': (282, 4, 498, 727),
        'wall': 'M759 570V31H302L579 713L759 657V647 M489 492L649 441V458 M649 536V690',
        'detail': 'M473 31V23H599V30 M621 31V23H745V30 M458 415L468 442L472 440L462 414Z',
        'doors': [
            (649, 458, 649, 536, -90),
            (759, 647, 759, 570, -90),
        ],
        'names': [('Open office · widest spans','Open office',595,244),('Storage · widest spans','Storage',594,569)],
    },
    '255': {
        'box': (308, 4, 449, 728),
        'wall': 'M328 526V30H737V657L486 713V526H426 M328 526H337 M578 530H737 M486 530H492',
        'detail': 'M329 30V23H471V30 M497 30V23H641V30',
        'doors': [
            (337, 526, 426, 526, -90),
            (492, 530, 578, 530, -90),
        ],
        'names': [('Open office','Open office',529,258),('Storage · widest spans','Storage',605,594)],
    },
    '260': {
        'box': (333, 3, 396, 729),
        'wall': 'M356 713V44H709V567H633V626 M633 697V703H403L365 713H356 M356 569H365 M442 569H512V703',
        'detail': 'M494 44L505 23H550V44 M566 44V23H616V44 M632 44V23H677L687 44',
        'doors': [
            (365, 569, 442, 569, -90),
            (633, 697, 633, 626, -90),
        ],
        'names': [('Open office · main bay','Open office',533,279),('Storage','Storage',432,635)],
    },
    '265': {
        'box': (332, 3, 401, 729),
        'wall': 'M351 571V44H707V168L712 173V660L707 666V711H428V706 M428 631V571H351 M549 711V566H624 M702 566H712',
        'detail': 'M381 44L392 23H438V44 M455 44V23H505V44 M521 44V23H566L579 44',
        'doors': [
            (702, 566, 624, 566, 90),
            (428, 706, 428, 631, 90),
        ],
        'names': [('Open office · main bay','Open office',533,279),('Storage','Storage',632,635)],
    },
    '270': {
        'box': (269, 4, 524, 727),
        'wall': 'M287 711V59H378L388 37H615V32H774V291H650V711H636 M287 711H539 M302 59V627H366V711',
        'detail': 'M615 32V24H752V32 M752 24H774V32',
        'doors': [
            (636, 711, 539, 711, 90),
        ],
        'names': [('Open office · upper bay','Upper bay',535,155),('Open office · entry bay','Entry bay',471,474)],
    },
    '275': {
        'box': (278, 4, 507, 727),
        'wall': 'M298 711V303H421V32H764V484H650V711H405 M298 711H324',
        'detail': 'M422 32V24H566V32 M570 32V23H608V32 M610 32V24H746V32 M746 24H763V32',
        'doors': [
            (324, 711, 405, 711, -32),
        ],
        'names': [('Open office · upper bay','Upper bay',590,155),('Open office · center bay','Center bay',524,372),('Open office · entry bay','Entry bay',478,584)],
    },
    '280': {
        'box': (253, 4, 555, 727),
        'wall': 'M304 712H276V342H351V28H454L522 33H606L612 29H789V691H523V712H369 M351 339H448 M526 33V350 M514 339H526 M526 417V439 M526 429H789 M526 507V692',
        'detail': 'M352 28V23H452V28 M611 29V23H700V29 M700 23H727V29 M728 26H788V29 M390 335H445V341H390Z',
        'doors': [
            (514, 339, 448, 339, 90),
            (526, 417, 526, 350, 90),
            (526, 439, 526, 507, -90),
            (304, 712, 369, 712, -90),
        ],
        'names': [('Upper-left private office','Office',436,166),('Upper-right private office','Office',660,210),('Lower-right private office','Office',654,565),('Reception','Reception',397,527)],
    },
}


def labels(suite):
    plan = PLANS[suite]
    sizes = {r['name']:r['dimensions'] for r in DIMENSIONS[suite]['rooms']}
    if set(sizes) != {key for key, *_ in plan['names']}:
        raise ValueError(f'Update room labels for suite {suite}')
    for key, name, x, y in plan['names']:
        yield name, x, y, 20, INK
        yield sizes[key], x, y+22, 17, SECONDARY
    if 'note' in plan:
        name, x, y = plan['note']
        yield name, x, y, 14, SECONDARY


def door_paths(doors):
    """Draw every leaf and circular sweep from the same surveyed hinge."""
    leaves, sweeps = [], []
    for hinge_x, hinge_y, closed_x, closed_y, *angles in doors:
        dx, dy = closed_x - hinge_x, closed_y - hinge_y
        radius = math.hypot(dx, dy)
        for angle in angles:
            radians = math.radians(angle)
            open_x = hinge_x + dx * math.cos(radians) - dy * math.sin(radians)
            open_y = hinge_y + dx * math.sin(radians) + dy * math.cos(radians)
            end = f'{open_x:.2f} {open_y:.2f}'
            leaves.append(f'M{hinge_x} {hinge_y}L{end}')
            sweeps.append(f'M{closed_x} {closed_y}A{radius:g} {radius:g} 0 0 {int(angle > 0)} {end}')
    return ' '.join(leaves), ' '.join(sweeps)


def svg_drawing(suite, with_labels=True):
    plan = PLANS[suite]
    x, y, width, height = plan['box']
    leaves, sweeps = door_paths(plan['doors'])
    fragments = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="{x} {y} {width} {height}" role="img" aria-labelledby="title">',
        f'<title id="title">Suite {suite} measured floor plan</title>',
        '<g fill="none" stroke-linecap="butt" stroke-linejoin="miter">',
        f'<path stroke="{INK}" stroke-width="4.2" d="{plan["wall"]}"/>',
        f'<path stroke="#59645b" stroke-width="2" d="{plan["detail"]}"/>',
        f'<path class="door-sweeps" stroke="#617065" stroke-width="2.4" d="{sweeps}"/>',
        f'<path class="door-leaves" stroke="{INK}" stroke-width="3.1" d="{leaves}"/>',
        '</g>',
    ]
    if with_labels:
        fragments.append('<g font-family="Arial,Helvetica,sans-serif" text-anchor="middle">')
        for value, x, y, size, color in labels(suite):
            fragments.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(value)}</text>')
        fragments.append('</g>')
    fragments.append('</svg>')
    return '\n'.join(fragments) + '\n'


def render_web(suite):
    (ASSETS/f'suite-{suite}.svg').write_text(svg_drawing(suite))


if __name__ == '__main__':
    for suite in PLANS:
        render_web(suite)
