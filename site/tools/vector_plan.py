"""Draft clean vector strokes from the surveyed, leveled suite drawing.

Use the source ink's centerline to preserve the topology of thin walls,
door swings and openings. Each pair of survey junctions stays connected.
"""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import runpy

import fitz
import numpy as np
from PIL import Image
from scipy import ndimage

VIEWERS = runpy.run_path(str(Path(__file__).with_name('render-viewers.py')))
NEIGHBORS = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def thin(mask):
    """Zhang–Suen topology-preserving thinning on a padded monochrome mask."""
    ink = np.pad(mask, 1)
    center = ink[1:-1, 1:-1]
    while True:
        changed = False
        for phase in (0, 1):
            p = [ink[1+dy:1+dy+mask.shape[0], 1+dx:1+dx+mask.shape[1]]
                 for dy, dx in NEIGHBORS]
            count = np.sum(p, axis=0)
            transitions = sum((~p[i] & p[(i+1)%8]).astype('uint8') for i in range(8))
            forbidden = (p[0] & p[2] & p[4]) | (p[2] & p[4] & p[6]) if phase == 0 else (
                (p[0] & p[2] & p[6]) | (p[0] & p[4] & p[6]))
            remove = center & (count >= 2) & (count <= 6) & (transitions == 1) & ~forbidden
            if remove.any():
                center[remove] = False
                changed = True
        if not changed:
            return center


def chains(mask):
    # Suppress redundant diagonal edges around an orthogonal corner.
    pixels = set(zip(*np.where(thin(mask))))
    @lru_cache(None)
    def adjacent(pt):
        y, x = pt
        return [(y+dy, x+dx) for dy, dx in NEIGHBORS if (y+dy, x+dx) in pixels and
                not (dy and dx and ((y+dy, x) in pixels or (y, x+dx) in pixels))]

    nodes = {p for p in pixels if len(adjacent(p)) != 2}
    # A multiway junction can occupy several adjoining centerline pixels.
    centers = {}
    pending = set(nodes)
    while pending:
        seed = pending.pop()
        group = [seed]
        for point in group:
            for neighbor in adjacent(point):
                if neighbor in pending:
                    group.append(neighbor)
                    pending.remove(neighbor)
        center = tuple(np.mean(group, axis=0))
        centers.update((point, center) for point in group)

    visited = set()
    for start in sorted(nodes) + sorted(pixels - nodes):
        neighbors = adjacent(start)
        if start not in nodes and any((start, n) in visited for n in neighbors):
            continue
        for neighbor in neighbors:
            if (start, neighbor) in visited:
                continue
            path = [start, neighbor]
            while True:
                prev, point = path[-2:]
                visited.add((prev, point))
                visited.add((point, prev))
                if point in nodes or point == start:
                    break
                path.append(next(n for n in adjacent(point) if n != prev))
            if len(path) <= 2 and start in centers and centers.get(path[-1]) == centers[start]:
                continue
            points = np.array([centers.get(q, q)[::-1] for q in path], dtype=float)
            yield points


def simplify(points):
    """Collapse straight runs; use a tighter tolerance along actual door arcs."""
    if len(points) < 3:
        return points
    first, last = points[0], points[-1]
    vector = last - first
    length = np.linalg.norm(vector)
    if length:
        along = np.clip((points-first) @ (vector/length), 0, length)
        distances = np.linalg.norm(points-first-along[:, None]*vector/length, axis=1)
    else:
        distances = np.linalg.norm(points-first, axis=1)
    split = distances.argmax()
    axis_aligned = length > 12 and min(abs(vector))/length < .10
    # Long, nearly linear diagonals are often the angled building envelope.
    # The short chords around a door swing retain a tighter tolerance.
    tolerance = 3.1 if axis_aligned or length >= 48 else .90
    if distances[split] <= tolerance:
        return np.array([first, last])
    return np.vstack([simplify(points[:split+1])[:-1], simplify(points[split:])])


def draft_paths(mask):
    """Resolve axes across the entire graph so junctions stay connected.

    On the leveled 1,296 × 912 survey canvas, a run close to a principal
    axis is assigned one x or y coordinate shared by every endpoint on it.
    Separate windows, columns and wall faces keep their distinct vertices.
    """
    distance = ndimage.distance_transform_edt(mask)
    paths = []
    coordinates = []
    lookup = {}
    constraints = [[], []]
    for chain in chains(mask):
        if np.linalg.norm(np.diff(chain, axis=0), axis=1).sum() < 3.2:
            continue
        ids = []
        for point in simplify(chain):
            key = tuple(point)
            if key not in lookup:
                lookup[key] = len(coordinates)
                coordinates.append(point)
            ids.append(lookup[key])
        for a, b in zip(ids, ids[1:]):
            delta = np.abs(coordinates[b] - coordinates[a])
            axis = delta.argmin()
            run, drift = delta[1-axis], delta[axis]
            # Within a few pixels of the surveyed axis. Do not square
            # visibly diagonal walls, door swings or angled window returns.
            if run >= 6 and drift <= min(8, run * .102):
                constraints[axis].append((a, b, run))
        xy = np.rint(chain).astype(int)
        radii = distance[xy[:,1],xy[:,0]]
        weight = np.clip(np.median(radii)*2-.45, 1.4, 4.1)
        paths.append((ids, weight))

    points = np.array(coordinates)
    for axis, segments in enumerate(constraints):
        # Connected components define a single drafted line. Share the
        # coordinate at every junction, including with unconstrained arcs.
        parents = list(range(len(points)))
        def root(i):
            while parents[i] != i:
                parents[i] = parents[parents[i]]
                i = parents[i]
            return i
        weights = np.zeros(len(points))
        for a, b, length in segments:
            parents[root(b)] = root(a)
            weights[[a, b]] += length
        groups = {}
        for i in np.flatnonzero(weights):
            groups.setdefault(root(i), []).append(i)
        for ids in groups.values():
            points[ids, axis] = np.average(points[ids, axis], weights=weights[ids])
    for ids, weight in paths:
        yield points[ids], weight


def insert_survey_plan(page, frame, suite, original_pdf, font):
    with fitz.open(original_pdf) as survey:
        source = survey.extract_image(survey[0].get_images()[0][0])['image']
    with Image.open(BytesIO(source)) as source_image:
        alpha = VIEWERS['plan_geometry'](source_image, suite).getchannel('A')
    left, top, right, bottom = alpha.getbbox()
    width, height = right-left+48, bottom-top+48
    scale = min(frame.width/width, frame.height/height)
    origin = np.array([frame.x0+(frame.width-width*scale)/2-(left-24)*scale,
                       frame.y0+(frame.height-height*scale)/2-(top-24)*scale])
    ink = tuple(c/255 for c in VIEWERS['INK'])
    muted = tuple(c/255 for c in VIEWERS['DIMENSION_INK'])
    mask = np.asarray(alpha) >= 88
    drawing = page.new_shape()
    for simplified, stroke_width in draft_paths(mask):
        drawing.draw_polyline([fitz.Point(*p) for p in origin+scale*simplified])
        drawing.finish(width=float(stroke_width*scale), color=ink, lineCap=1, lineJoin=1, closePath=False)
    drawing.commit()
    dimensions = {r['name']: r['dimensions'] for r in VIEWERS['MEASURED'][suite]['rooms']}
    def label(value, x, baseline, maximum, preferred, color, center=True):
        size = min(preferred, maximum/font.text_length(value, fontsize=1))
        width = font.text_length(value, fontsize=size)
        pos = origin+scale*np.array([x-width/2 if center else x,baseline])
        page.insert_text(fitz.Point(*pos), value, fontname='Neue', fontsize=size*scale, color=color)
    for room, name, x, y, maximum in VIEWERS['ROOM_ANCHORS'][suite]:
        label(name, x, y-5, maximum, 25, ink)
        label(dimensions[room], x, y+21, maximum, 23, muted)
    if suite == '230':
        label('Pipe case', 157, 391, 70, 18, ink, center=False)
