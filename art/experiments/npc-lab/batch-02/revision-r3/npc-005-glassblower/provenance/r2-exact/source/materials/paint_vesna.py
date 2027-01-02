"""NPC-LAB-005 / Vesna.  Authored pixel materials with contact-specific heat wear.
python paint_vesna.py shape.json R1.bbmodel output
"""
from pathlib import Path
import math,json,sys,hashlib,base64,io
from PIL import Image,ImageDraw
P=dict(skin='C28767',face='C98C68',beard='87847C',coal='34363B',linen='B6AA8C',blue='304D57',red='8C5243',hide='765341',apron='5A4339',iron='5C6164',brass='A17D4C',glass='49837F',amber='AB854F',sole='38322F',strap='483A34',smoke='4C4D48',plum='524353',
 soot='393433',copper='AC7955',flame='BDA067',stitch='AE916C',cord='785D45',thread='B5A483',canvas='77736A',cork='9B8161',steel='5C6164',lens='4B5151',wood='775B42')
def rgb(h):return tuple(bytes.fromhex(h))
def shade(c,v):return tuple(max(0,min(255,round(x+v))) for x in c)
def mix(a,b,f):return tuple(round(x+(y-x)*f) for x,y in zip(a,b))
def k(x,n):return x/max(1,n-1)
def line(d,xy,fill):
 d.line(tuple(round(v) for v in xy),fill=fill)
def paint(part,side,w,h,portrait):
 name=part['n'].lower();m=part['m'];sp=part.get('sp') or '';c=rgb(P[m]);front=side=='north';back=side=='south';vertical=side not in ('up','down');top=side=='up';s=int.from_bytes(hashlib.sha256((name+side).encode()).digest()[:4],'big')
 if name=='face' or sp=='face':
  return portrait[side].resize((w,h),Image.Resampling.NEAREST)
 im=Image.new('RGB',(w,h),c);d=ImageDraw.Draw(im);p=im.load()
 cloth=m in ('blue','linen','red','plum','canvas','thread');leather=m in ('hide','apron','strap','sole','soot','cord','stitch');steel=m in ('iron','steel');brass=m in ('brass','amber','copper');glaz=m in ('glass','smoke','lens');hair=m=='beard'
 c=shade(c,3 if top else -3 if not vertical else -2 if side in ('east','west') else 0)
 for y in range(h):
  v=k(y,h)
  for x in range(w):
   u=k(x,w);a=0
   if cloth:
    # Broken, tight weave through broad directional folds.
    wft=(x+2*y+s)%8;a=2 if wft<2 else -2 if wft>6 else 0
    a+=3 if (x//3+y//6+s)%6==0 else -2 if (x//4+y//3+s)%5==0 else 0
    if vertical and m in ('blue','plum','red') and w>=7 and h>=6:
     p0=u+.14*v if front else u-.1*v
     a+=7 if .23<p0<.39 else -8 if .57<p0<.72 else 0
    if m=='linen' and vertical:a-=7 if v>.72 or (u<.22 and v>.46) else 0
   elif leather:
    a=(2 if (x//3+y//5+s)%8==0 else -2 if (x//5+y//3+s)%7==0 else 0)
    if vertical and w>=4 and h>=5:
     q=(u-.22)**2+(v-.28)**2;a+=8 if q<.1 else -9 if v>.85 else 0
     # Heat-darkened outer hem; broken irregular wear, not noisy per-pixel flecks.
     if m=='apron' and v>.62+.12*math.sin(5.2*u+.4):
      a-=10+8*(v-.62)/.38
     if m in ('hide','strap') and ('gauntlet' in name or sp=='gauntlet'):
      a-=9 if v>.7 or u>.84 else 0
   elif glaz:
    # Furnace-safety lens is almost opaque with a short warm diagonal reflection;
    # vial is green, deeper at the base, and its reflections change per surface.
    a=9 if .18<u<.32 else -11 if u>.74 else 0
    a+=6 if v<.2 else -9 if v>.83 else 0
    if m in ('smoke','lens'):a-=7 if v>.42 else 0
   elif brass:
    a=12 if v<.29 else -12 if v>.72 else 0
    if (x//2+y//3+s)%7==3:a-=8
   elif steel:
    a=9 if .23<u<.38 else -7 if u>.75 else 0
    if 'pipe' in name or 'rod' in name:a-=9 if v>.81 or v<.11 else 0
   elif hair:
    # Clumps from part to bun; sparse connected strands rather than the old high-frequency stripe field.
    wave=x+round(y*.34 if 'temple' in name else -y*.24)
    a=-7 if (wave+s)%6==0 else 4 if (wave+s)%5==0 else 0
    if v<.2:a-=7
   elif m=='skin':a=3 if u<.25 else -4 if u>.78 else 0
   elif m=='wood':a=-6 if (x+int(y*.18)+s)%7==0 else 4 if (x+s)%4==0 else 0
   else:a=(2 if u<.25 else -3 if v>.75 else 0)
   im.putpixel((x,y),shade(c,a))
 # Localized workmanship.  Large fabric and apron areas are not decorated with gold frames.
 if m=='apron' and front and ('bib' in name or sp in ('bib','apron_chest','chest_plate','apron_front')) and w>=9 and h>=10:
  # Raised-rib seam only under loaded straps, scorch at lower corner.
  for y in range(2,h-2,4):line(d,(1,y,2,y+1),mix(c,rgb('A5845F'),.50))
  # Single dark stamped furnace glyph, interior of bib, not a bright buckle.
  cx=w//2;cy=round(h*.39);a=max(2,min(w,h)//6);gold=mix(c,rgb('BA9361'),.58);dark=shade(c,-16)
  d.line([(cx-a,cy+1),(cx-a,cy-a),(cx,cy-a-1),(cx+a,cy-a),(cx+a,cy+1)],fill=gold)
  d.line([(cx-a,cy+2),(cx+a,cy+2)],fill=dark);d.point((cx,cy),fill=gold)
  # Abrasion arcs beside the worn central working face, not drawn as illusory thickness.
  if w>11:d.line([(round(w*.62),round(h*.70)),(round(w*.72),round(h*.67)),(round(w*.82),round(h*.72))],fill=shade(c,16))
 if m=='apron' and ('tasset' in name or 'apron' in name or sp in ('apron_flap','overlap','apron_tasset')) and front and w>=5 and h>=5:
  line(d,(1,h-2,max(1,w-2),h-2),shade(c,-15))
  for x in range(2,w-1,4):d.point((x,h-3),fill=mix(c,rgb('AC8C67'),.42))
  if h>=9:line(d,(w*.35,h*.73,w*.64,h*.66),shade(c,13))
 if leather and ('gauntlet' in name or 'wrist' in name or sp in ('gauntlet','glove','gauntlet_cuff','gauntlet_guard')) and vertical and w>=4 and h>=4:
  # Hardened outer forearm's polished ridge and stitched glove seam under wrist.
  yy=h-2
  for x in range(1,w-1,3):d.point((x,yy),fill=mix(c,rgb('B0916E'),.47))
  if w>5 and h>7 and front:line(d,(w*.35,2,w*.35,h*.62),shade(c,13))
 if leather and ('strap' in name or 'lanyard' in name or 'belt' in name or 'pouch_flap' in name) and vertical and w>=4 and h>=3:
  if h>w*1.6:
   for y in range(2,h-1,4):d.point((1,y),fill=shade(c,24))
  else:
   for x in range(1,w-1,4):d.point((x,h-2),fill=shade(c,23))
 if cloth and ('cuff' in name or 'scarf' in name) and vertical and h>=3:
  line(d,(0,h-1,w-1,h-1),shade(c,-16))
  if h>4:line(d,(1,1,max(1,w-2),1),shade(c,10))
  if m=='blue' and 'sleeve' in name and w>6 and h>5:
   for x in range(1,w-1,5):line(d,(x,h-3,x+1,h-2),shade(c,16))
 if leather and ('toe' in name or 'heel reinforcement' in name) and (front or top) and w>=6:
  line(d,(1,min(1,h-1),w//2,min(1,h-1)),shade(c,15))
 if m in ('smoke','lens') and vertical and w>=5 and h>=3:
  # Short, warm reflection along only one diagonal of each muted lens.
  light=mix(c,rgb('C4AD81'),.45);faint=mix(c,rgb('A4977B'),.33)
  line(d,(1,h*.65,w*.43,0),light)
  if w>6 and h>4:line(d,(2,h*.75,w*.47,h*.20),faint)
 if m=='glass':
  if vertical:
   # Circumferential vessel's coherent reflection/denser foot, modest specular on different viewing faces.
   if w>4 and h>=3:
    light=mix(c,rgb('D1DEC5'),.68 if front else .47)
    line(d,(1,max(0,h*.10),1,max(1,h*.58)),light)
    if front and h>5:line(d,(2,h*.13,2,h*.32),mix(c,rgb('D1DEC5'),.51))
    if 'foot' in name or sp=='glass_foot':line(d,(0,h-1,w-1,h-1),shade(c,-16))
  elif top and w>=4 and h>=4:
   # Ground/polished rim brighter, center remains dark.
   for x in range(1,w-1):d.point((x,1),fill=shade(c,23))
 if sp=='hot_glass':
  # Warm optical gather, still a matte pixel texture (no emissive shading).
  # One golden body, comparatively cool amber shoulder and one buttery surface face.
  base=rgb('B98147' if m=='amber' else 'B28E5D')
  for y in range(h):
   for x in range(w):
    u,v=k(x,w),k(y,h);mixv=.5 if (u<.35 and v<.4) else .25 if u<.42 else .0
    dlt=-12 if v>.75 else 5 if top else 0
    im.putpixel((x,y),shade(mix(base,rgb('DDC187'),mixv),dlt))
 if sp=='glass_rim':
  # Annealed lip reflects green/grey, upper surface has darker body of the glass.
  base=rgb('769A87')
  for y in range(h):
   for x in range(w):
    u,v=k(x,w),k(y,h);outer=(u<.21 or u>.79 or v<.21 or v>.79)
    dlt=(17 if outer else -12) if top else 10 if y==0 else -6 if y==h-1 else 0
    im.putpixel((x,y),shade(base,dlt))
 if sp in ('glass_body','glass_shoulder','glass_neck','glass_foot','glass_facet') and vertical:
  # Narrow reflection at one edge, a darker refracted facet alongside, and one interrupted base caustic.
  c0=rgb('49837F');d=ImageDraw.Draw(im)
  if w>=5 and h>=4:
   if front or side=='east':
    line(d,(2,1,2,max(1,h-3)),shade(c0,-19))
    line(d,(1,1,1,max(1,h-4)),mix(c0,rgb('B9D2BA'),.59))
   elif back or side=='west':
    line(d,(w-2,1,w-2,max(1,h-3)),shade(c0,-16))
   if sp in ('glass_body','glass_foot'):
    line(d,(max(1,w//3),h-1,min(w-2,w*2//3),h-1),mix(c0,rgb('B7D0AD'),.57))
  elif sp=='glass_neck' and h>=4:
   line(d,(0,1,0,max(1,h-2)),mix(c0,rgb('B6D1BA'),.61))
  if sp=='glass_facet':im.paste(shade(c0,-8),(0,0,w,h))
 if sp in ('burn_hem','burn_seam'):
  # Actual leather edge darker on the cut, brighter on the handled outer face.
  c0=rgb('5A4034');im.paste(c0,(0,0,w,h));d=ImageDraw.Draw(im)
  if front and h>=2:line(d,(0,0,w-1,0),shade(c0,13))
 if sp in ('hide_return','burn_return') and vertical and w>=3:
  line(d,(w-1,0,w-1,h-1),shade(c,-15))
 if hair and vertical and w>=5 and h>=5:
  # Over dark warm gray roots a few soft cool silver ends; don't draw blank white cap.
  dk=rgb('625E56');md=rgb('9A978A');high=rgb('B9B2A0')
  for y in range(h):
   v=k(y,h)
   for x in range(w):
    wave=(x+round(y*.27))%7;c0=mix(rgb(P[m]),dk,max(0,1-v*3)*.65)
    if wave in (1,2):c0=mix(c0,md,.60 if v>.34 else .16)
    elif wave==3 and v>.55:c0=mix(c0,high,.31)
    elif wave==0:c0=shade(c0,-8)
    im.putpixel((x,y),c0)
 return im
def main(shape,bbpath,output):
 dest=Path(output);dest.mkdir(exist_ok=True,parents=True);j=json.loads(Path(shape).read_text()); orig=json.loads(Path(bbpath).read_text());face=next(e for e in orig['elements'] if e['name']=='face');img=Image.open(io.BytesIO(base64.b64decode(orig['textures'][0]['source'].split(',')[1]))).convert('RGB');portrait={}
 for f,v in face['faces'].items():
  a,b,c,d=v['uv'];portrait[f]=img.crop((round(min(a,c)),round(min(b,d)),round(max(a,c)),round(max(b,d))))
 # Preserve original recognizable face. Move mouth to new approved pipe contact.
 p=portrait['north']; assert p.size==(32,32)
 px=p.load();skin=px[16,28]
 for yy in (24,25):
  for xx in range(10,23):
   if (yy==24 and 11<=xx<=21) or (yy==25 and 13<=xx<=19):px[xx,yy]=skin
 d=ImageDraw.Draw(p);d.line((12,22,19,22),fill=rgb('795346'));d.line((14,21,17,21),fill=rgb('895C4D'));d.line((14,23,17,23),fill=rgb('AD745D'))
 missing=set(x['m'] for x in j['B'])-P.keys();assert not missing,missing
 items=[]
 for b in j['B']:
  for f,(i,l) in zip(('north','south','east','west','up','down'),[(0,1),(0,1),(2,1),(2,1),(0,2),(0,2)]):
   scale=4.4 if b['b']=='vessel' else 4.2 if b['m'] in ('smoke','lens') else 3.2
   w,h=max(3,round(b['s'][i]*scale)),max(3,round(b['s'][l]*scale))
   if b.get('sp')=='face' or b['n']=='face':w,h=portrait[f].size
   items.append((b,f,paint(b,f,w,h,portrait)))
 items.sort(key=lambda i:(-i[2].height,-i[2].width)); x=y=row=0;coords=[];W=512
 for _,_,tile in items:
  w,h=tile.size
  if x+w+3>W:x=0;y+=row;row=0
  coords.append((x+1,y+1));x+=w+3;row=max(row,h+3)
 H=max(256,2**math.ceil(math.log2(y+row)));atlas=Image.new('RGB',(W,H),'#302C2C')
 for (b,f,tile),(x,y) in zip(items,coords):
  w,h=tile.size;atlas.paste(tile,(x,y));atlas.paste(tile.crop((0,0,1,h)),(x-1,y));atlas.paste(tile.crop((w-1,0,w,h)),(x+w,y));atlas.paste(tile.crop((0,0,w,1)),(x,y-1));atlas.paste(tile.crop((0,h-1,w,h)),(x,y+h))
  for xx,yy,sx,sy in [(x-1,y-1,0,0),(x+w,y-1,w-1,0),(x-1,y+h,0,h-1),(x+w,y+h,w-1,h-1)]:atlas.putpixel((xx,yy),tile.getpixel((sx,sy)))
  b.setdefault('uv',{})[f]=[x,y,x+w,y+h]
 atlas.save(dest/'vesna-r2-atlas.png',optimize=True);(dest/'shape-uv.json').write_text(json.dumps(j,ensure_ascii=False,separators=(',',':')))
 print('Painted',len(j['B']),'elements',len(items),'faces',atlas.size)
if __name__=='__main__':main(*sys.argv[1:])
