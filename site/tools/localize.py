"""Render parallel, self-contained Spanish pages. Language uses the URL, not cookies."""
from hashlib import sha256
from html import escape, unescape
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
WORDS = dict(line.split('\t', 1) for line in (ROOT/'content/spanish.tsv').read_text().splitlines() if line)
TOKEN = re.compile(r'''<(?:"[^"]*"|'[^']*'|[^'">])*>|[^<]+''')
ATTRIBUTE = re.compile(r'(?P<space>\s)(?P<key>[-:\w]+)="(?P<value>[^"]*)"')

def translated(value):
    if re.fullmatch(r'[0-9 ×.]+ ft',value):return value[:-3]+' pies'
    if value in WORDS:
        return WORDS[value]
    if ' | Summit at Anthem' in value:
        return translated(value.split(' | ')[0]) + ' | Summit at Anthem'
    if value.endswith('.') and value[:-1] in WORDS:
        return WORDS[value[:-1]] + '.'
    if value.startswith('Compass. North is '):
        return 'Brújula. El norte está a ' + re.search(r'\d+',value)[0] + '° en sentido horario desde la parte superior del plano.'
    patterns = [
        (r'^(\d+(?:–\d+)?) people$', r'\1 personas'),
        (r'^(\d+) businesses$', r'\1 empresas'),
        (r'^(\d+) suites$', r'\1 oficinas'),
        (r'^1 available$', '1 disponible'), (r'^(\d+) available$', r'\1 disponibles'),
        (r'^View Suite (\d+)$',r'Ver oficina \1'),
        (r'^Suite (\d+) floor plan$',r'Plano de la oficina \1'),
        (r'^Suite (\d+) measured floor plan$',r'Plano acotado de la oficina \1'),
        (r'^Suite (\d+)(\.?)$',r'Oficina \1\2'),
        (r'^Suite (\d+) · (.+) estimated sq ft · (.+) / month$',r'Oficina \1 · \2 pies² estimados · \3 al mes'),
    ]
    for pattern, replacement in patterns:
        if re.fullmatch(pattern,value):
            return re.sub(pattern,replacement,value)
    for en,es in [('ground floor','planta baja'),('second floor','segunda planta')]:
        for suffix,form in [(' plan','Plano de la '),(' interactive floor plan','Plano interactivo de la '),(' suite map','Oficinas en la '),(' landmarks','Puntos de referencia de la ')]:
            if value.lower()==en+suffix:return form+es
        if value.lower()=='enlarge '+en+' plan':return 'Ampliar el plano de la '+es
        if value.endswith(' highlighted on the '+en):return 'Oficina '+value.split()[1]+' señalada en la '+es
    if 'floor plan. Estimated interior dimensions:' in value:
        intro, rooms=value.split('floor plan. Estimated interior dimensions: ')
        for en,es in ROOM_WORDS:
            rooms=re.sub(re.escape(en),es,rooms,flags=re.I)
        return 'Plano de la oficina '+intro.split()[1]+'. Medidas interiores estimadas: '+rooms
    return value

ROOM_WORDS = [('upper-left','superior izquierdo'),('upper-right','superior derecho'),('lower-left','inferior izquierdo'),('lower-right','inferior derecho'),('upper-middle','superior central'),('private office','despacho privado'),('right private office','despacho derecho'),('open work area','zona abierta de trabajo'),('entry passage','pasillo de entrada'),('main section','sección principal'),('main bay','zona principal'),('widest spans','medidas máximas'),('open office','oficina abierta'),('upper bay','zona superior'),('center bay','zona central'),('entry bay','zona de entrada'),('break area','zona de área de descanso'),('conference room','sala de reuniones'),('reception','recepción'),('storage','almacén'),(' ft',' pies')]

def localize(source, page):
    def attr(match):
        key, raw = match['key'], match['value']
        if key in ('href','src','srcset','data-phone','data-desktop') and re.match(r'^(?:\.\./)*assets/',raw):
            raw='../'+raw
            # Use the Spanish labels in suite drawings while sharing the geometry.
            m=re.search(r'(suite-\d+|leasing-\d+)\.(svg|pdf)\?v=[a-f0-9]+',raw)
            if m:
                name=f'{m[1]}.es.{m[2]}'
                digest=sha256((OUT/'assets/plans'/name).read_bytes()).hexdigest()[:12]
                raw=raw[:m.start()]+name+'?v='+digest
        elif key in ('alt','aria-label','placeholder','content'):
            raw=escape(translated(unescape(raw)),quote=True)
        return match['space']+key+'="'+raw+'"'
    def token(m):
        text=m[0]
        if text.startswith('<'):
            return ATTRIBUTE.sub(attr,text)
        value=unescape(text.strip())
        if not value:return text
        return text.replace(text.strip(),escape(translated(value),quote=False))
    return TOKEN.sub(token,source).replace('<html lang="en">','<html lang="es">')

def render_languages():
    for svg in (OUT/'assets/plans').glob('suite-*.svg'):
        if '.es.' in svg.name:continue
        text=TOKEN.sub(lambda m:m[0] if m[0].startswith('<') else escape(translated(unescape(m[0])),quote=False),svg.read_text())
        svg.with_suffix('.es.svg').write_text(text)
    for en in [*OUT.glob('*.html'),*(OUT/'suites').glob('*.html')]:
        relative=en.relative_to(OUT)
        es=OUT/'es'/relative
        source=en.read_text()
        other=os.path.relpath(es,en.parent)
        english=source.replace('<!--language-->',f'<a class="lang-switch" href="{other}" hreflang="es" lang="es" aria-label="Español"><span class="lang-full">Español</span><span class="lang-short">ES</span></a>')
        if en.name=='legal.html':
            source=source.replace((ROOT/'content/legal.html').read_text(),(ROOT/'content/legal.es.html').read_text())
        spanish=localize(source,en)
        back=os.path.relpath(en,es.parent)
        spanish=spanish.replace('<!--language-->',f'<a class="lang-switch" href="{back}" hreflang="en" lang="en" aria-label="English"><span class="lang-full">English</span><span class="lang-short">EN</span></a>')
        en.write_text(english)
        es.parent.mkdir(parents=True,exist_ok=True)
        es.write_text(spanish)
