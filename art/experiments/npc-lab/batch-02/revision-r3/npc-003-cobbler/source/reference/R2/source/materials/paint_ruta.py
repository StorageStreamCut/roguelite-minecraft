"""Ruta R2: authored per-face pixel materials. Input: frozen geometry shape.json, original BB for portrait only.
This packs a nearest-filtered atlas with 1px full extrusion; it never edits source geometry or rig.
python paint_ruta.py shape.json original-ruta.bbmodel out_dir
"""
from pathlib import Path
import sys,json,hashlib,random,math,base64,io
from PIL import Image,ImageDraw
P={'skin':'AC7660','skinlight':'BC896D','hair':'4B3832','silver':'A29480','scarf':'B48D3D','scarfband':'8E6B31','madder':'703C4D','wine':'502C3B','linen':'C0AF91','flax':'BEA36E','apron':'614534','harness':'473329','brass':'A6824A','smock':'43525B','piping':'88734D','hose':'5E6660','boot':'513C34','boottrim':'79533C','welt':'B68858','sole':'342D2B','oxblood':'793E37','wood':'B0875A','guild':'536D65'}
COL=lambda h:tuple(bytes.fromhex(h.lstrip('#')))
def t(c,n):return tuple(max(0,min(255,round(k+n))) for k in c)
def lerp(c,d,f):return tuple(round(a+(b-a)*f) for a,b in zip(c,d))
def u01(x,n):return x/max(1,n-1)
def paint(b,face,w,h,portrait):
 m=b['m'];name=b['n'].lower();tag=(b.get('sp') or '').lower(); c=COL(P.get(m,'775B42'));seed=int.from_bytes(hashlib.sha256((name+'/'+face).encode()).digest()[:8],'big');rand=random.Random(seed); out=Image.new('RGB',(w,h),c); d=ImageDraw.Draw(out);side=face in ('east','west');top=face=='up';bottom=face=='down';front=face=='north';back=face=='south';long_y=h>=w
 if tag=='face' and front:return portrait.resize((w,h),Image.Resampling.NEAREST)
 cloth=m in ('scarf','scarfband','madder','wine','linen','flax','smock','piping','hose','guild');leather=m in ('apron','harness','boot','boottrim','welt','oxblood','sole');hair=m in ('hair','silver');brass=m=='brass';wood=m=='wood';skin=m in ('skin','skinlight');
 # Sparse connected pixel clusters, broad bands in cloth, grain along the cut of hide/wood.
 phase=seed%19; light_bias=(2 if top else -4 if bottom else -1 if side else 0); c=t(c,light_bias); px=out.load()
 for y in range(h):
  for x in range(w):
   a=u01(x,w);v=u01(y,h); n=0
   if cloth:
    # Broad drape changes at the back & side, with only 1–3 values of diagonal twill, not a speckled checkerboard.
    n=(2 if ((x//3+y//6+phase)%5) in (0,1) else -2 if ((x//4+y//8+phase)%5)==3 else 0)+(2 if (x+y+phase)%6 in (0,1) else 0)
    if m in ('madder','wine','smock') and h>=8 and w>=8: n+=(-7 if .59<a+.12*v<.73 else 5 if .18<a-.09*v<.31 else 0)
    if m in ('scarf','scarfband'): n+=(-4 if (x//4+phase)%7==1 else 0)
   elif leather:
    long=x if not long_y else y; cross=y if not long_y else x
    n=(2 if ((long//3+cross//2+phase)%7)==0 else -2 if ((long//4+cross//3+phase)%6)==0 else 0)
    if m in ('apron','boot','oxblood') and w*h>45:
     n+=5 if (a-.2)**2+(v-.35)**2<.10 else -5 if v>.72 or a>.87 else 0
   elif wood or hair:
    coord=(x if long_y else y)+(y//9 if long_y else x//9); n=(-7 if (coord+phase)%7==0 else 6 if (coord+phase)%5==0 else 0)+(2 if ((x+y)//5+phase)%4==0 else 0)
   elif brass:
    n=(10 if v<.3 else -9 if v>.65 else 0) + (4 if a<.17 else -3 if a>.8 else 0)
   elif skin: n=(-2 if a>.75 else 2 if a<.25 else 0)+(-1 if v>.78 else 0)
   px[x,y]=t(c,n)
 # Per-article dressmaking, not a common gold trim on each cuboid.
 if m in ('madder','wine') and ('yoke' in name or 'shoulder cap' in name) and not top and not bottom and w>=8 and h>=3:
  # handwoven three-beat burgundy pattern: oat diagonal / wine break / russet knockout.
  y=max(0,h-2);d.line((0,y,w-1,y),fill=COL('54343B')); start=(w//2)%6
  for x in range(start,w-1,6):
   d.line((x,y,x+1,max(0,y-1)),fill=COL('A8775B')); d.point((min(w-1,x+2),y),fill=COL('C69C68'))
 elif m=='scarfband' and face not in ('up','down') and h>=3:
  d.line((0,h-2,w-1,h-2),t(c,-14));
  for x in range(1,w-1,5): d.line((x,h-2,min(w-1,x+1),h-3),fill=COL('D0AB61'))
 elif m=='scarf' and top and w>=6 and h>=6:
  for x in range(2,w-3,6):d.line((x,h-3,x+1,h-4),t(c,16))
 if m=='apron':
  # Deep rolled edge is confined to the actual return; face need not fake its extrusion.
  if side and w<=5: d.line((0,0,0,h-1),fill=t(c,15));
  if front and h>=6 and w>=6:
   # Work wear is a low contrast thumb/counter rub, centred away from the border.
   cx,cy=w*.50,h*.63
   for j in range(max(2,w*h//35)):
    xx=int(rand.gauss(cx,max(1,w*.15))); yy=int(rand.gauss(cy,max(1,h*.14)))
    if 1<xx<w-3 and 1<yy<h-2:d.line((xx,yy,xx+rand.choice((1,1,2)),yy),fill=t(c,rand.choice((6,7,10,-7))))
   if 'split apron' in name or 'bib' in name or 'panel' in name:
    # One row, interrupted by wear. Only one outer edge for each half of the apron.
    xx=1 if name.endswith(' r') else w-2
    for y in range(2,h-2,4):
     if (y+phase)%7:d.point((xx,y),fill=COL('9D7957'))
 if (m in ('apron','boot','boottrim','harness') and ('pocket' in name or 'pouch' in name)) and front and w>=5 and h>=4:
  # Local abrasion at a loaded pocket opening; never big scratch clusters on all panels.
  d.arc((max(1,w//4),-max(2,h//4),w-1,max(2,h//3)),12,142,fill=lerp(c,COL('B49364'),.40)); d.line((1,0,min(2,w-1),0),lerp(c,COL('D4AF7B'),.57))
 if m=='harness' and face not in ('up','down'):
  if min(w,h)>=3 and max(w,h)>=9:
   # Worn side-grain, restrained single-line stitch. Busier only toward end of strap.
   if long_y:
    d.line((0,0,0,h-1),t(c,-9));
    for y in range(2,h-1,5):d.point((min(w-1,1),y),t(c,19))
   else:
    d.line((0,h-1,w-1,h-1),t(c,-9));
    for x in range(2,w-1,5):d.point((x,min(h-1,1)),t(c,19))
 if m=='brass':
  # Caught not emissive. On rings/pins leave deep return and one bright corner.
  if min(w,h)>=2:d.point((0,0),fill=COL('D4B77D'));d.line((0,h-1,w-1,h-1),fill=t(c,-17))
 if m=='sole' and (('heel' in name or 'sole' in name) and face not in ('up','down')):
  if h>=3:d.line((0,1,w-1,1),fill=COL('6C5445'))
 if m=='sole' and bottom and w>=4 and h>=7:
  for x,y in [(1,2),(w-2,2),(2,h-3),(w-3,h-3)]:d.point((x,y),fill=COL('75604D'))
 if m in ('oxblood','welt') and ('workpiece' in name or 'quarter' in name or 'forepart' in name):
  if m=='oxblood' and top and w>=3 and h>=4:d.line((1,h//3,min(w-1,3),max(0,h//3-1)), fill=COL('AB6751'))
  if m=='welt' and face not in ('up','down'):
   d.line((0,h//2,w-1,h//2),fill=COL('B18F64'))
   for x in range(1,w,3):d.point((x,h//2),fill=COL('DBC69A'))
 if m=='boottrim' and not top and not bottom and 'turned cuff' in name:
  d.line((0,0,w-1,0),t(c,19)); d.line((0,h-1,w-1,h-1),t(c,-16))
 if m=='wood' and ('handle' in name or 'last' in name) and w>=4 and h>=4:
  for y in range(h//3,h-1,max(3,h//3)):d.line((1,y,min(w-1,3),max(0,y-1)),t(c,-10))
 if m=='linen' and tag=='cuff' and not top and not bottom and h>=3:d.line((0,h-2,w-1,h-2),COL('8B806D'))
 if m=='guild' and not top and not bottom and h>=3:
  d.line((0,h-1,w-1,h-1),COL('304944'))
  for x in range(1,w-1,6):d.line((x,h//2,min(w-1,x+1),max(0,h//2-1)),COL('C3AB76'))
 # New-volume specific surfaces, not new painted volume on the old torso.
 if m=='apron' and front and (tag=='tapered_facing' or name=='apron bib') and w>=5 and h>=6:
  # The two real cut panels converge: an interrupted angled saddle seam and just two wax rubs inside it.
  for y in range(1,h-1):
   x=round((w-2)-(w*.24)*(y/(h-1))) if tag=='tapered_facing' else round(1+(w*.22)*y/(h-1));x=max(1,min(w-2,x))
   if y%4 in (1,2):d.point((x,y),fill=lerp(c,COL('BCA17F'),.60))
  if h>=9 and w>=6:
   x=w//2;y=round(h*.56);d.line((x,y,min(w-2,x+2),y-1),fill=lerp(c,COL('A88868'),.39));d.point((max(1,x-1),y+2),fill=lerp(c,COL('A88868'),.31))
 if tag=='rolled_lip' and not top and not bottom:
  d.line((1,0,max(1,w-3),0),fill=lerp(c,COL('B08C69'),.53))
 if tag=='thread' and not top and not bottom:
  for y in range(1,h,2):d.line((0,y,w-1,y),fill=COL('9E8153'))
 if tag=='harness_tail' and front and h>=6:
  for y in range(2,h-1,3):d.point((w//2,y),fill=COL('362D27'))
 if tag in ('gusset','return','lap_seam') and face in ('north','west','east') and w>=3:
  d.line((w-1,0,w-1,h-1),fill=lerp(c,COL('332B26'),.45));
  if h>=6:d.line((0,2,0,min(h-2,4)),fill=lerp(c,COL('A37D56'),.36))
 if tag=='kneepad' and front:
  d.line((1,h-1,max(1,w-2),h-1),fill=t(c,-16));
  if w>5:d.line((w//2,1,w//2+2,1),fill=t(c,15))
 if tag=='guard' and front and w>4:
  for x in range(1,w-1,3):d.point((x,h-2),fill=t(c,20))
 return out

def main(shape,bbpath,output):
 dest=Path(output);dest.mkdir(exist_ok=True,parents=True);j=json.loads(Path(shape).read_text()); orig=json.loads(Path(bbpath).read_text()); proto=next(e for e in orig['elements'] if e['name']=='portrait'); uv=proto['faces']['north']['uv']; uv=(min(uv[0],uv[2]),min(uv[1],uv[3]),max(uv[0],uv[2]),max(uv[1],uv[3])); portrait=Image.open(io.BytesIO(base64.b64decode(orig['textures'][0]['source'].split(',',1)[1]))).convert('RGB').crop(uv); tiles=[]; unexpected=set();
 for b in j['B']:
  if b['m'] not in P:unexpected.add(b['m'])
  for f,(i,k) in zip(('north','south','east','west','up','down'),[(0,1),(0,1),(2,1),(2,1),(0,2),(0,2)]):
   w,h=max(3,round(b['s'][i]*3.15)),max(3,round(b['s'][k]*3.15));
   if b.get('sp')=='face' and f=='north':w,h=portrait.size
   tiles.append((b,f,paint(b,f,w,h,portrait)))
 # deterministic descending-height shelf packing, bleed-safe one-pixel extruded margin plus gutter.
 tiles.sort(key=lambda i:-i[2].height); x=y=row=0; positions=[]
 for b,f,im in tiles:
  w,h=im.size
  if x+w+3>512:x=0;y+=row;row=0
  positions.append((x+1,y+1));x+=w+3;row=max(row,h+3)
 H=2**math.ceil(math.log2(y+row)); H=max(256,H);atlas=Image.new('RGB',(512,H),'#312A2B');
 for (b,f,im),(x,y) in zip(tiles,positions):
  w,h=im.size;atlas.paste(im,(x,y)); atlas.paste(im.crop((0,0,1,h)),(x-1,y));atlas.paste(im.crop((w-1,0,w,h)),(x+w,y)); atlas.paste(im.crop((0,0,w,1)),(x,y-1));atlas.paste(im.crop((0,h-1,w,h)),(x,y+h));
  for xx,yy,sx,sy in [(x-1,y-1,0,0),(x+w,y-1,w-1,0),(x-1,y+h,0,h-1),(x+w,y+h,w-1,h-1)]:atlas.putpixel((xx,yy),im.getpixel((sx,sy)))
  b.setdefault('uv',{})[f]=[x,y,x+w,y+h]
 atlas.save(dest/'ruta-r2-atlas.png',optimize=True); (dest/'shape-uv.json').write_text(json.dumps(j,ensure_ascii=False,separators=(',',':')));print('Painted',len(j['B']),'elements',len(tiles),'faces',atlas.size,'unknown materials',sorted(unexpected));return atlas,j
if __name__=='__main__':main(*sys.argv[1:])
