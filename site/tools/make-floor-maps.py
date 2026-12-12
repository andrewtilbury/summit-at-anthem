"""Render the current two survey lease sheets as brand-neutral, vector architecture and hit regions."""
import argparse
import collections
import json
from pathlib import Path
from xml.sax.saxutils import escape

import contourpy
import fitz
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from matplotlib.path import Path as MplPath

# Rough exterior envelope in the source’s displayed coordinates. Excludes the data schedules,
# sheet copyright line, personal client block, logo, original title, north symbol and key.
# The original PDFs and their attribution are stored outside this derivative view.
# Guard envelopes follow the outside of the plan with clearance for exterior swing arcs.
# Coordinates are in the PDF after rotating it into its standard landscape reading position.
OUTLINES = {
 1: [(x+119,y+82) for x,y in [(2,88),(245,-4),(260,16),(299,14),(345,102),(349,125),(369,142),(370,102),(456,101),(481,101),(503,100),(549,108),(603,122),(603,152),(727,151),(1025,253),(1027,306),(1043,336),(1043,485),(955,485),(914,570),(895,570),(608,470),(443,472),(423,466),(182,563),(100,379),(87,335),(1,131)]],
 2: [(x+114,y+58) for x,y in [(-2,98),(243,-3),(261,20),(303,13),(343,124),(351,145),(440,152),(441,126),(600,126),(601,154),(719,154),(1028,261),(1029,307),(1040,329),(1040,486),(962,484),(920,574),(898,574),(613,475),(444,479),(432,481),(185,568),(112,482),(0,150)]],
}
# Bounds for the SVG come from the architecture, leaving an 8-point breathing margin.
CROP={1:(119,82,1154,650),2:(114,58,1154,628)}
MARKET={1:{'140'},2:set('220 230 240 250 255 260 265 270 275 280 290'.split())}
LABEL_POS={
 1:{'160':(374,442),'170':(508,335),'110':(695,333),'120':(862,301),'130':(1033,358),'150':(799,524),'140':(1000,588)},
 2:{'200':(871,469),'210':(433,550),'220':(323,406),'230':(257,276),'240':(294,120),'250':(473,268),'255':(529,261),'260':(600,260),'265':(661,258),'270':(842,272),'275':(890,294),'280':(951,381),'290':(1078,358)},
}
# See actual room labels in the survey or the separately approved management assignment of
# the ground-floor suite 100 conference room. Only decision-useful shared labels are shown.
WAYFIND={
 1:[(636,497,['Lobby']), (536,214,['Patio']), (682,255,['Conference','room']), (606,268,['Break room']), (603,344,['Kitchen']), (703,414,['Restrooms']), (596,432,['Elev.'])],
 2:[(749,256,['Shared kitchen','& break room']), (696,409,['Restrooms']), (600,418,['Elev.'])],
}

def num(x):
 return ('%.2f'%x).rstrip('0').rstrip('.') or '0'
def point(p):return f'{num(p.x)} {num(p.y)}'

def emit_draw(x,m):
 out=[];last=None
 def move(p):
  nonlocal last
  if last!=p:out.append('M'+point(p))
  last=p
 def line(p):
  nonlocal last
  out.append('L'+point(p));last=p
 for it in x['items']:
  op=it[0]
  if op=='l':move(it[1]*m);line(it[2]*m)
  elif op=='c':
   a,b,c,d=[p*m for p in it[1:]]
   move(a);out.append('C'+point(b)+' '+point(c)+' '+point(d));last=d
  elif op=='re':
   r=it[1];p=[a*m for a in (r.tl,r.tr,r.br,r.bl)];out.append('M'+' L'.join(map(point,p))+'Z');last=None
  elif op=='qu':
   q=it[1];p=[a*m for a in (q.ul,q.ur,q.lr,q.ll)];out.append('M'+' L'.join(map(point,p))+'Z');last=None
 if x.get('closePath'):out.append('Z')
 return ''.join(out)

def simplify(points,epsilon):
 if len(points)<3:return points
 start=points[0];end=points[-1];delta=end-start
 d2=delta.dot(delta)
 closest=start+np.clip((points-start)@delta/d2,0,1)[:,None]*delta if d2 else start
 dist=np.linalg.norm(points-closest,axis=1);idx=dist.argmax()
 if dist[idx]<=epsilon:return np.array([start,end])
 return np.vstack((simplify(points[:idx+1],epsilon)[:-1],simplify(points[idx:],epsilon)))

def polygon(area,scale):
 # Drawings in the lease sheet use triangles. Unify their faces before rendering so
 # the source fill-colour bands and interior triangulation seams never become visible.
 lab,n=ndimage.label(area);counts=np.bincount(lab.ravel());counts[0]=0
 if not n:return []
 solid=ndimage.binary_fill_holes(lab==counts.argmax())
 lines=contourpy.contour_generator(z=solid.astype(np.float32)).lines(.5)
 pts=max(lines,key=len)/scale
 pts=simplify(pts,.49)
 return [[round(a,2),round(b,2)] for a,b in pts[:-1]]

def safe_label(text):return escape(text)
def draw_label(x,y,lines,kind):
 lines=[lines] if isinstance(lines,str) else lines
 dy=10
 return (f'<text x="{x}" y="{y-(len(lines)-1)*dy/2}" class="{kind}">'+
         ''.join(f'<tspan x="{x}" dy="{0 if k==0 else dy}">{safe_label(s)}</tspan>' for k,s in enumerate(lines))+'</text>')

def generate(pdf,outdir,floor):
 p=fitz.open(pdf)[0];m=p.rotation_matrix
 clip=MplPath(OUTLINES[floor])
 crop=CROP[floor];ox,oy,ex,ey=crop
 width,height=ex-ox,ey-oy
 spans=[]
 for b in p.get_text('dict')['blocks']:
  for l in b.get('lines',[]):
   for s in l['spans']:
    r=fitz.Rect(s['bbox'])*m
    if clip.contains_point(((r.x0+r.x1)/2,(r.y0+r.y1)/2)):spans.append((s['text'].strip(),r))
 pm=p.get_pixmap(matrix=fitz.Matrix(1,1))
 samples=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3)
 # Map each suite label to the locally dominant fill employed by the native CAD layer.
 colors={}
 for name,r in spans:
  if (name not in LABEL_POS[floor]) and name!='100':continue
  x,y=int((r.x0+r.x1)/2),int((r.y0+r.y1)/2)
  c=collections.Counter(tuple(int(ch) for ch in pix) for pix in samples[y-7:y+7,x-9:x+9].reshape(-1,3))
  colors[name]=c.most_common(1)[0][0]
 drawings=p.get_drawings();fills=collections.defaultdict(list);stroke_items=[]
 for d in drawings:
  rect=d['rect']*m;middle=((rect.x0+rect.x1)/2,(rect.y0+rect.y1)/2)
  if not clip.contains_point(middle):continue
  c=d['fill'] if d['fill'] is not None else d['color']
  rgb=tuple(round(255*s) for s in c) if c else None
  if d['fill'] is not None and rgb and max(rgb)-min(rgb)>10:
   fills[rgb].append(d)
  elif rgb==(0,0,0) and (d['type']=='s' or d['type']=='fs'):
   # AutoCAD also drew a border around suite-number and special-area tags, and
   # underlines under room labels. Eliminate those annotation-only strokes.
   if any((abs(rect.y0-rect.y1)<.3 and abs(rect.width-r.width)<3.0
           and abs((rect.x0+rect.x1-r.x0-r.x1)/2)<2 and r.y0-2<rect.y0<r.y1+3)
          or ((text.isdigit() or text in ('A','B','C','D','E','F','OS-1')) and
              abs(rect.width-r.width)<9 and abs(rect.height-r.height)<6 and
              abs((rect.x0+rect.x1-r.x0-r.x1)/2)<3.5 and abs((rect.y0+rect.y1-r.y0-r.y1)/2)<3.5) for text,r in spans):
    continue
   stroke_items.append(d)
 scale=2
 projected=[(int(x*scale),int(y*scale)) for x,y in OUTLINES[floor]]
 clipim=Image.new('1',(int(p.rect.width*scale),int(p.rect.height*scale)));ImageDraw.Draw(clipim).polygon(projected,fill=1)
 clippixels=np.asarray(clipim)
 suite_by={min(fills,key=lambda e:sum((e[i]-col[i])**2 for i in range(3))):n for n,col in colors.items()}
 shape_paths=[];active=[]
 for color,group in fills.items():
  mask=Image.new('1',clipim.size);dr=ImageDraw.Draw(mask)
  for d in group:
   chain=[]
   def flush():
    if len(chain)>2:dr.polygon([(round(x*scale),round(y*scale)) for x,y in chain],fill=1)
   for el in d['items']:
    if el[0]=='l':
     start,end=el[1]*m,el[2]*m
     if chain and chain[-1]!=start:flush();chain=[]
     if not chain:chain.append(start)
     chain.append(end)
     if end==chain[0]:flush();chain=[]
    elif el[0]=='re':
     flush();chain=[];r=el[1];dr.polygon([(round(a.x*scale),round(a.y*scale)) for a in [pt*m for pt in [r.tl,r.tr,r.br,r.bl]]],fill=1)
   flush()
  ar=np.asarray(mask)&clippixels
  n=suite_by.get(color)
  if n:
   points=polygon(ar,scale)
   if not points:continue
   cls='space' if n in MARKET[floor] else 'leased'
   shape_paths.append(f'<path class="{cls}" d="M'+ ' L'.join(f'{num(x)} {num(y)}' for x,y in points)+'Z"/>')
   if n in MARKET[floor]:
    x,y=LABEL_POS[floor][n];assert ar[round(y*scale),round(x*scale)],(floor,n,x,y)
    active.append({'suite':n,'points':[[round(px-ox,2),round(py-oy,2)] for px,py in points],'label':[x-ox,y-oy],'center':[round(100*(x-ox)/width,2),round(100*(y-oy)/height,2)]})
  else:
   # Take disconnected common blocks separately (stairs can occur in two locations).
   lab,count=ndimage.label(ar);sizes=np.bincount(lab.ravel())
   for ncomp in range(1,count+1):
    if sizes[ncomp]<200:continue
    pts=polygon(lab==ncomp,scale)
    if not pts:continue
    shape_paths.append('<path class="shared" d="M'+ ' L'.join(f'{num(x)} {num(y)}' for x,y in pts)+'Z"/>')
 # All measured architecture is retained as PDF vector primitives; strokes are
 # recoloured and tools' fine dimension/metadata layers are excluded.
 outline_paths=''.join('<path d="'+emit_draw(d,m)+'"'+(' class="solid"' if d['type']=='fs' else '')+'/>' for d in stroke_items)
 labels=[draw_label(x,y,n,'suite') for n,(x,y) in LABEL_POS[floor].items() if n not in MARKET[floor]]
 if floor==2: labels += [draw_label(x,y,t,'way') for x,y,t in WAYFIND[floor]]
 poly=' '.join(f'{x},{y}' for x,y in OUTLINES[floor])
 svg=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img"><title>{"Ground" if floor==1 else "Second"} floor architecture at Summit at Anthem</title>'
       '<desc>Building outline, walls, door swings, stairs and shared areas derived from the measured survey. Marketed suite numbers and interaction are supplied by the availability viewer.</desc>'
       '<style>.leased{fill:#e9e6dd}.space{fill:#f3f1e9}.shared{fill:#d8cbb6}.walls{stroke:#656c60;fill:none;stroke-width:.68;stroke-linecap:round;stroke-linejoin:round}.solid{fill:#52594e}.way,.suite{font-family:Arial,Helvetica,sans-serif;text-anchor:middle;dominant-baseline:central;paint-order:stroke;stroke-width:3;stroke-linejoin:round}.way{fill:#353e34;stroke:#e3e7dc;font-size:10px;font-weight:500}.suite{fill:#555b52;stroke:#e9e6dd;font-size:14px;font-weight:500}</style>'
       f'<g transform="translate({-ox} {-oy})"><defs><clipPath id="building"><polygon points="{poly}"/></clipPath></defs><g clip-path="url(#building)">'+''.join(shape_paths)+f'<g class="walls">{outline_paths}</g>'+''.join(labels)+'</g></g></svg>')
 name=f'floor-{floor}.svg'
 (outdir/name).write_text(svg)
 assert {u['suite'] for u in active}==MARKET[floor],(floor,colors,suite_by)
 record={'floor':floor,'width':width,'height':height,'plan':name,'suites':sorted(active,key=lambda a:a['suite'])}
 if floor==1:
  record['landmarks']=[dict(name=name,x=x-ox,y=y-oy) for x,y,name in [(636, 497, 'Entry lobby'), (596, 432, 'Elevator'), (682, 255, 'Shared conference room'), (703, 414, 'Restrooms'), (603, 344, 'Kitchen'), (606, 268, 'Break room'), (536, 214, 'Patio')]]
 return record


if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('ground',type=Path);parser.add_argument('upper',type=Path);parser.add_argument('output',type=Path)
 args=parser.parse_args();args.output.mkdir(exist_ok=True,parents=True)
 floors=[generate(src,args.output,i+1) for i,src in enumerate((args.ground,args.upper))]
 (args.output/'floor-locations.json').write_text(json.dumps(floors,indent=2)+'\n')
