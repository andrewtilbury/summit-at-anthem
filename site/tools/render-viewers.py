"""Make level, transparent viewer drawings from the two native images on each LaserTech suite PDF."""
import argparse
import json
import math
from io import BytesIO
from pathlib import Path

import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

# Reviewed source annotation boxes (normalized PDF-embedded image coordinates).
# They only replace printed annotation ink. The survey geometry is preserved.
# Entries at the same source position can optionally use an adjusted center for legibility.
LABELS = {
 '140': [('Office',.313,.177,.428,.228),('140',.418,.411,.552,.481),('Office',.158,.603,.365,.654),('Office',.585,.708,.793,.759)],
 '220': [('220',.684,.12,.783,.186),('Reception',.552,.252,.696,.3),('Office',.166,.457,.319,.505),('Office',.682,.47,.766,.518),('Office area',.39,.618,.538,.724),('Office',.234,.77,.318,.818)],
 '230': [('Office',.663,.214,.809,.261),('Office area',.264,.4,.463,.446),('Office',.126,.469,.206,.516),('230',.788,.513,.875,.57),('Pipe case',.174,.552,.24,.623),('Reception',.637,.594,.775,.641),('Kitchen',.498,.684,.561,.73),('Office',.233,.77,.38,.817)],
 '240': [('Conference',.601,.216,.77,.262),('Office',.334,.376,.467,.423),('Reception',.702,.393,.827,.44),('Office',.117,.507,.25,.554),('240',.71,.521,.796,.585),('Kitchen',.523,.621,.581,.667),('Office',.203,.776,.276,.822)],
 '250': [('Office area',.336,.286,.839,.355),('250',.562,.487,.804,.58),('Storage',.535,.728,.664,.778)],
 '255': [('Office area',.271,.22,.718,.394),('255',.214,.454,.513,.56),('Storage',.48,.743,.642,.801)],
 '260': [('Office area',.38,.336,.82,.489),('260',.421,.627,.714,.72),('Storage',.113,.828,.272,.879)],
 '265': [('Office area',.213,.333,.651,.487),('265',.168,.644,.462,.739),('Storage',.713,.874,.872,.925)],
 '270': [('Office area',.28,.345,.728,.427),('270',.313,.6,.519,.712)],
 '275': [('Office area',.26,.395,.72,.477),('275',.282,.637,.498,.735)],
 '280': [('Office',.394,.237,.519,.292),('Office',.566,.375,.792,.431),('Reception',.15,.517,.364,.573),('280',.141,.668,.286,.731),('Office',.446,.687,.571,.743)],
}
# Positive is counterclockwise in the display. The four center suites already
# have an orthogonal architectural grid; skewed perimeter edges remain as drawn.
ROTATIONS = dict(zip(LABELS,[19.9,-22.225,-22.205,-22.205,0,0,0,0,20.06,20.04,19.75]))
CANVAS=(1296,912)
PAD=48
INK=(44,51,46)
DIMENSION_INK=(82,85,77)
PLAN_FONT=Path(__file__).resolve().parents[1] / 'dist/assets/neue-swiss-medium.woff2'
LANCZOS=Image.Resampling.LANCZOS
BICUBIC=Image.Resampling.BICUBIC

# Centers and maximum label widths in the leveled 1296 × 912 drawing.
# Each room key must match the calibrated estimate in suite-dimensions.json.
MEASURED = json.loads((Path(__file__).resolve().parents[1] / 'content/suite-dimensions.json').read_text())['suites']
ROOM_ANCHORS = {'140': [('Upper-left private office', 'Office', 342, 195, 208),
         ('Lower-left private office', 'Office', 381, 690, 245),
         ('Right private office · widest spans', 'Office', 816, 655, 325),
         ('Entry passage · main section', 'Entry passage', 388, 426, 230)],
 '220': [('Upper-left private office', 'Office', 245, 278, 270),
         ('Lower-left private office', 'Office', 157, 650, 160),
         ('Lower-right private office', 'Office', 890, 632, 225),
         ('Reception · main bay', 'Reception', 922, 312, 250),
         ('Open work area · main bay', 'Work area', 491, 606, 320)],
 '230': [('Upper-left private office', 'Office', 178, 248, 170),
         ('Lower-left private office', 'Office', 242, 607, 300),
         ('Upper-right private office', 'Office', 978, 270, 300),
         ('Open work area · main bay', 'Work area', 525, 296, 280),
         ('Reception · main bay', 'Reception', 920, 604, 250),
         ('Kitchenette zone', 'Kitchenette', 573, 630, 205)],
 '240': [('Upper-left private office', 'Office', 223, 314, 230),
         ('Upper-middle private office', 'Office', 550, 311, 240),
         ('Lower-left private office', 'Office', 161, 624, 155),
         ('Conference room', 'Conference', 972, 316, 330),
         ('Reception · main bay', 'Reception', 930, 602, 265),
         ('Kitchenette zone', 'Kitchenette', 584, 642, 165)],
 '250': [('Open office · widest spans', 'Open office', 722, 315, 300),
         ('Storage · widest spans', 'Storage', 720, 697, 103)],
 '255': [('Open office', 'Open office', 645, 332, 335), ('Storage · widest spans', 'Storage', 734, 726, 210)],
 '260': [('Open office · main bay', 'Open office', 649, 356, 270), ('Storage', 'Storage', 530, 774, 146)],
 '265': [('Open office · main bay', 'Open office', 649, 356, 270), ('Storage', 'Storage', 765, 774, 146)],
 '270': [('Open office · upper bay', 'Upper bay', 651, 211, 325),
         ('Open office · entry bay', 'Entry bay', 576, 585, 286)],
 '275': [('Open office · upper bay', 'Upper bay', 715, 211, 300),
         ('Open office · center bay', 'Center bay', 638, 466, 325),
         ('Open office · entry bay', 'Entry bay', 584, 714, 257)],
 '280': [('Upper-left private office', 'Office', 535, 224, 145),
         ('Upper-right private office', 'Office', 798, 276, 220),
         ('Lower-right private office', 'Office', 791, 692, 210),
         ('Reception', 'Reception', 489, 648, 227)]}

def colored(alpha,color):
    layer=Image.new('RGBA',(alpha.shape[1],alpha.shape[0]),color+(0,))
    layer.putalpha(Image.fromarray(alpha.astype('uint8')))
    return layer

def placement(image,angle):
    rotated=image.rotate(angle,BICUBIC,expand=True)
    bbox=rotated.getchannel('A').point(lambda x: 255 if x>8 else 0).getbbox()
    cropped=rotated.crop(bbox)
    factor=min((CANVAS[0]-2*PAD)/cropped.width,(CANVAS[1]-2*PAD)/cropped.height)
    size=(round(cropped.width*factor),round(cropped.height*factor))
    off=((CANVAS[0]-size[0])//2,(CANVAS[1]-size[1])//2)
    out=Image.new('RGBA',CANVAS)
    out.alpha_composite(cropped.resize(size,LANCZOS),off)
    rad=math.radians(angle)
    def point(x,y):
        dx,dy=x-image.width/2,y-image.height/2
        xx=math.cos(rad)*dx+math.sin(rad)*dy+rotated.width/2
        yy=-math.sin(rad)*dx+math.cos(rad)*dy+rotated.height/2
        return ((xx-bbox[0])*factor+off[0],(yy-bbox[1])*factor+off[1])
    return out,point

def plan_geometry(image,suite):
    rgb=np.asarray(image.convert('RGB'))
    green=rgb[:,:,1].astype('int16')
    h,w=green.shape
    alpha=np.rint(np.clip((240-green)/151,0,1)*255).astype('uint8')
    lab,_=nd.label(alpha>4,structure=np.ones((3,3)))
    objects=nd.find_objects(lab)
    remove=set()
    for _,x0,y0,x1,y1 in LABELS[suite]:
        left,top,right,bottom=x0*w-5,y0*h-5,x1*w+5,y1*h+5
        for i,slices in enumerate(objects,1):
            if not slices:continue
            y,x=slices
            if left<=x.start and top<=y.start and x.stop<=right and y.stop<=bottom:
                remove.add(i)
    alpha[np.isin(lab,list(remove))]=0
    # On Suite 230 a printed annotation meets a door swing. Separate the
    # intersecting letter from the arc using the exact arc on the adjacent rows.
    if suite=='230':
        x0,x1=round(.217*w),round(.242*w)
        y0,y1=round(.594*h),round(.625*h)
        yy=np.r_[np.arange(y0-15,y0),np.arange(y1,y1+15)]
        xs=[]; rows=[]
        for y in yy:
            ix=np.flatnonzero(alpha[y,x0:x1]>170)
            if 2<=len(ix)<=8:
                rows.append(y); xs.append(ix.mean()+x0)
        if len(rows)<7:raise RuntimeError('Door-swing source has changed')
        coeff=np.polyfit(rows,xs,2)
        for y in range(y0,y1):
            xx=np.arange(x0,x1)
            alpha[y,x0:x1]=np.rint(np.clip((2.45-abs(xx-np.polyval(coeff,y))),0,1)*255)
    out,_=placement(colored(alpha,INK),ROTATIONS[suite])
    return out

def reletter_plan(image,suite):
    out = plan_geometry(image,suite)
    dimensions = {room['name']: room['dimensions'] for room in MEASURED[suite]['rooms']}
    entries = ROOM_ANCHORS[suite]
    if set(dimensions) != {room for room, *_ in entries}:
        raise ValueError(f'Room names have changed for suite {suite}. Review label placement.')
    draw = ImageDraw.Draw(out)
    for room, label, x, y, max_width in entries:
        size = dimensions[room]
        name_font = fit_font(label, max_width, 25)
        size_font = fit_font(size, max_width, 23)
        draw.text((x, y-4), label, anchor='mb', font=name_font, fill=INK+(255,))
        draw.text((x, y+4), size, anchor='mt', font=size_font, fill=DIMENSION_INK+(255,))
    if suite == '230':
        draw.text((157,385), 'Pipe case', anchor='lm', font=fit_font('Pipe case',70,18), fill=INK+(255,))
    # Tight margins let a compact or portrait drawing use the full viewer on a phone.
    left,top,right,bottom = out.getchannel('A').getbbox()
    return out.crop((max(0,left-24),max(0,top-24),min(out.width,right+24),min(out.height,bottom+24)))

def fit_font(text, max_width, preferred_size):
    for size in range(preferred_size, 11, -1):
        font = ImageFont.truetype(str(PLAN_FONT), size)
        if font.getlength(text) <= max_width:
            return font
    raise ValueError(f'Insufficient clearance for {text!r}')

def render_locator(image,suite):
    a=np.asarray(image.convert('RGB')).astype(np.int16)
    g=a[:,:,1]
    # Exclude sheet furniture, including partial titles, scales and stamps,
    # by selecting the connected building footprint containing this suite.
    colored_suite=a[:,:,0]-a[:,:,2]>70
    lab,_=nd.label(g<254,structure=np.ones((3,3)))
    footprint=lab==np.bincount(lab[colored_suite]).argmax()
    structure=np.ones((3,3),dtype=bool)
    border=footprint&~nd.binary_erosion(footprint,structure=structure,iterations=5)
    # Recover line contrast from the faded locator without its sheet or room tint.
    local=nd.grey_closing(g,size=(19,19))-g
    gradient=nd.maximum_filter(g,5)-nd.minimum_filter(g,5)
    alpha=np.clip(np.maximum.reduce([8*local,4*gradient,(219-g)*2]),0,210)
    alpha[~footprint]=0
    alpha[colored_suite]=0
    alpha[border]=np.maximum(140,alpha[border])
    ink=colored(alpha, (65,73,66))
    focus_edge=colored_suite&~nd.binary_erosion(colored_suite,iterations=5)
    tint=np.where(colored_suite,164,0)
    tint[focus_edge]=252
    if not colored_suite.any():raise ValueError('Missing source locator highlight for '+suite)
    ink.alpha_composite(colored(tint,(158,96,57)))
    # The surveyed building has two oblique wings; its main core and room
    # annotation baselines are exactly page-aligned in the supplied locator.
    # Keeping that baseline fixed on both floors makes the floor map stable
    # when switching between suites on opposite wings.
    out,point=placement(ink,0)
    return out

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('pdfs',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args(); args.output.mkdir(exist_ok=True,parents=True)
    for s in LABELS:
        with fitz.open(args.pdfs/f'suite-{s}.pdf') as d:
            refs=d[0].get_images()
            if len(refs)!=2:raise ValueError('Unexpected source image set for '+s)
            for prefix,renderer,ref in [('suite',reletter_plan,refs[0]),('locator',render_locator,refs[1])]:
                orig=Image.open(BytesIO(d.extract_image(ref[0])['image']))
                result=renderer(orig,s)
                result.save(args.output/f'{prefix}-{s}.webp',lossless=True,method=4)
if __name__=='__main__': main()
