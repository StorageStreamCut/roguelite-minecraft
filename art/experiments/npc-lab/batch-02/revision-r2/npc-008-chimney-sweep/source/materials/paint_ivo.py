"""NPC-LAB-008 · Ivo, layered soot-worn working clothes and flue tools.
python paint_ivo.py shape.json old-sweep.bbmodel output
"""
from pathlib import Path
import math,json,sys,hashlib,base64,io
from PIL import Image,ImageDraw
P=dict(ash='A09788',azure='465E70',beard='635348',brass='9D815C',clay='B16A4B',curl='685547',dusk='3F5263',hide='655044',ink='364451',iron='535A5C',moss='5E6557',oak='8A6847',oil='4F5554',pewter='777F7D',russet='805F49',rust='A75A40',sable='504642',skin_i='BD8464',steel='6E7675',tar='343332',
 soot='45413D',canvas='958C7B',strap='695445',stitch='AE9C80',wood='806144',grip='6D5140',slate='555B60',leather='705744',linen='B6AA93',cloth='53616B')
def rgb(h):return tuple(bytes.fromhex(h))
def shade(c,v):return tuple(max(0,min(255,round(x+v))) for x in c)
def mix(a,b,f):return tuple(round(x+(y-x)*f) for x,y in zip(a,b))
def k(x,n):return x/max(1,n-1)
def line(d,xy,fill):d.line(tuple(round(v) for v in xy),fill=fill)
def paint(part,f,w,h,portrait):
 name=part['n'].lower();m=part['m'];sp=part.get('sp') or '';front=f=='north';back=f=='south';vertical=f not in ('up','down');top=f=='up';s=int.from_bytes(hashlib.sha256((name+f).encode()).digest()[:4],'big')
 if name=='painted face' or sp=='face':return portrait[f].resize((w,h),Image.Resampling.NEAREST)
 c=rgb(P[m]);
 if m=='oak' and ('strap' in name or sp=='strap'):c=rgb('6F5845')
 if 'knee' in name and m=='sable':c=rgb('514742')
 if 'toe cap' in name or sp in ('boot_guard','toe_repair'):c=rgb('564840')
 if ('waistcoat fly' in name or sp=='inner_fly') and m=='ash':c=rgb('655C53')
 if 'fingerless' in name or sp in ('gauntlet','glove'):c=rgb('514843')
 if sp in ('boot_welt','heel_welt'):c=rgb('988366')
 if sp=='spring_tip':c=rgb('93998E' if m=='steel' else '757E73')
 if ('spring tine' in name or sp in ('spring','wire','tine','brush_tine','spring_tine','spring_tip')) and m in ('oil','steel'):c=rgb('606763' if m=='oil' else '78807B')
 if sp in ('soot','rag') and m=='ash':c=rgb('8B8575')
 if sp=='hose' and m=='ash':c=rgb('66695E')
 if sp=='repair' and m=='ash':c=rgb('817A6B')
 if sp=='threaded_ferrule' and m=='brass':c=rgb('8D785B')
 im=Image.new('RGB',(w,h),c);p=im.load();d=ImageDraw.Draw(im);c=shade(c,3 if top else -3 if not vertical else -2 if f in ('east','west') else 0)
 cloth=m in ('ash','azure','clay','dusk','ink','moss','rust','canvas','linen','cloth')
 leather=m in ('hide','russet','sable','tar','strap','grip','leather')
 metal=m in ('iron','brass','pewter','oil','steel')
 hair=m in ('beard','curl')
 for y in range(h):
  v=k(y,h)
  for x in range(w):
   u=k(x,w);a=0
   if cloth:
    # Heavy industrial herring/twill implied by two broken tones; no repeating bright pixel zig-zag.
    direction=(x+y*(1 if (x//4)%2==0 else -1)+s)%7
    a=3 if direction in (0,1) else -2 if direction>5 else 0
    a+=3 if (x//4+y//5+s)%7==0 else -1 if (x//4+y//3+s)%5==0 else 0
    if vertical and w>=7 and h>=6:
     p0=u+.10*v if front else u-.13*v
     a+=7 if .19<p0<.32 else -8 if .59<p0<.73 else 0
     if 'tail' in name:a-=5 if v>.79 else 0
    if 'rag' in name or sp in ('rag','soot'):
     if (u-.66)**2+(v-.75)**2<.22:a-=12
    if m in ('rust','clay') and vertical:
     a+=6 if .18<u+.20*v<.29 else -7 if .57<u+.22*v<.69 else 0
   elif leather:
    a=2 if (x//3+y//5+s)%8==0 else -2 if (x//5+y//3+s)%7==0 else 0
    if vertical and w>=5 and h>=5:
     a+=5 if .18<u<.35 and v<.4 else -8 if v>.8 or u>.89 else 0
     if 'knee' in name or 'glove' in name or 'gauntlet' in name:
      a-=8 if (u-.64)**2+(v-.33)**2<.12 else 0
     if 'quiver' in name and v>.70:a-=7
   elif m=='oak' or m=='wood':
    # Grain along shaft, aged dark at rod joints and handled zones.
    axis=x if h>w else y;along=y if h>w else x
    a=-7 if (axis+round(1.2*math.sin(along*.2))+s)%7==0 else 5 if (axis+s)%5==0 else 0
    if 'strap' in name:a=int(a*.4)
    if 'handle' in name or 'rod' in name or sp=='shaft':a-=8 if v>.84 or v<.13 else 0
   elif metal:
    if 'spring tine' in name or sp in ('spring','wire','tine','brush_tine','brush_wire','spring_tine','spring_tip'):
     # Soot keeps the actual spring wires graphite, occasional small worn outer contact edge.
     a=4 if top else -4 if not vertical else 1
     if (v<.23 or top) and m=='steel':a+=15
     if v<.18 and m=='oil':a+=5
     if sp=='spring_tip' and top:a+=4
    else:
     a=9 if .18<u<.34 and vertical else -10 if u>.74 and vertical else 3 if top else 0
     if 'ferrule' in name or 'brush' in name:a-=8 if v>.77 else 0
     if (x//3+y//4+s)%10==0:a-=4
   elif hair:
    wave=x+round(y*.27);a=-7 if (wave+s)%6==0 else 5 if (wave+s)%7==0 else 0
    if v<.2:a-=8
   elif m=='skin_i':
    a=3 if u<.25 else -4 if u>.78 else 0
    if sp in ('soot','knuckle'):
     # Climbing hand/grip smeared at pressure points, not sprayed random soot.
     if (u-.45)**2+(v-.60)**2<.20:a-=17
   p[x,y]=shade(c,a)
 # Functional accents: set stitches where geometry actually joins or bears load.
 if cloth and ('lapel' in name or sp in ('seam','lining','lapel','front_panel','storm_seam')) and vertical and w>=4 and h>=5:
  x=1 if 'right' in name or name.endswith(' r') else w-2
  for y in range(1,h-1,4):line(d,(x,y,x+(1 if x==1 else -1),min(h-1,y+1)),shade(c,17))
 if cloth and ('scarf' in name or m in ('clay','rust')) and vertical and w>=5 and h>=3:
  line(d,(0,h-1,w-1,h-1),shade(c,-16))
  if h>=5:line(d,(1,1,max(1,w-2),1),shade(c,10))
  if h>=7 and w>=7:
   for x in range(2,w-1,5):d.point((x,h-2),fill=mix(c,rgb('B8A184'),.30))
 if cloth and ('seamed elbow' in name or 'cuff' in name or 'coat tail' in name or sp in ('elbow','cuff','cuff_gusset','working_patch')) and vertical and w>=4 and h>=3:
  line(d,(0,h-1,w-1,h-1),shade(c,-14))
  if w>5:
   for x in range(1,w-1,4):d.point((x,h-2),fill=shade(c,15))
 if leather and ('strap' in name or 'belt' in name or 'pouch' in name or 'satchel' in name or 'quiver' in name or sp in ('stitch','patch','pouch_flap','harness')) and vertical and w>=4 and h>=4:
  if h>w*2:
   for y in range(2,h-1,4):d.point((1,y),fill=shade(c,21))
  else:
   for x in range(1,w-1,4):d.point((x,h-2),fill=shade(c,20))
 if m=='oak' and 'strap' in name and vertical and h>=5:
  for y in range(1,h-1,4):d.point((0,y),fill=shade(c,26))
 if leather and ('toe' in name or 'shoe' in name or 'boot' in name or sp in ('boot_guard','boot_toe')) and (front or top) and w>=5 and h>=3:
  line(d,(1,1,max(1,w//2),1),shade(c,13))
  if h>=5:line(d,(w*.35,h*.73,w*.64,h*.68),shade(c,6))
 if sp=='boot_welt' and vertical:
  # Narrow worn welt set against dark leather sole, not a decorative brass line.
  line(d,(0,0,w-1,0),shade(c,13))
  if h>=3 and w>=6:
   for x in range(1,w-1,4):d.point((x,1),fill=shade(c,8))
 if sp in ('scarf_knot','scarf_fold') and vertical and w>=3:
  # The actual fabric tabs carry a warm rust underside, avoiding a cold printed scarf on the coat.
  if h>=3:line(d,(0,0,w-1,0),shade(c,9))
 if m=='tar' and ('sole' in name or sp in ('sole','heel','sole_block')):
  if vertical:
   # Dark layered sole's upper seam and deeper toe/heel wear. No stitched golden perimeter.
   if h>=3:line(d,(0,0,w-1,0),shade(c,12))
   if w>=5 and h>=3:
    for x in range(2,w-1,4):d.point((x,h-2),fill=shade(c,13))
  elif f=='down' and w>=6 and h>=6:
   # Worn tread impression on actual underside, not a feature on the upper shoe.
   for y in range(2,h-1,4):line(d,(1,y,w-2,y),shade(c,-11))
 if 'ferrule' in name and m in ('steel','iron','brass','pewter') and vertical and w>=3:
  if h>=3:line(d,(0,h-1,w-1,h-1),shade(c,-13))
  if h>5:
   for yy in range(1,h-1,3):line(d,(1,yy,w-2,yy),shade(c,10 if yy%2==1 else -5))
 if 'registered flue tag' in name and back and w>=4 and h>=5:
  # Weathered shop notation scratched into an actual metal tag, small and matte.
  line(d,(1,1,w-2,1),shade(c,-10));line(d,(1,h//2,w-2,h//2),shade(c,-18));d.point((1,h-2),fill=shade(c,12))
 if m in ('curl','beard') and vertical and w>=4:
  # Soot brown clumps, root darker; no repeated pale hair stripes.
  dk=rgb('4B4138');mid=rgb('7B6651')
  for y in range(h):
   v=k(y,h)
   for x in range(w):
    wave=(x+round(y*.32))%6;m0=mix(rgb(P[m]),dk,max(0,1-v*2.7)*.53)
    if wave in (1,2):m0=mix(m0,mid,.39)
    elif wave==0:m0=shade(m0,-7)
    im.putpixel((x,y),m0)
 return im
def main(shape,bbpath,output):
 out=Path(output);out.mkdir(parents=True,exist_ok=True);data=json.loads(Path(shape).read_text()); orig=json.loads(Path(bbpath).read_text());face=next(e for e in orig['elements'] if e['name']=='painted face');img=Image.open(io.BytesIO(base64.b64decode(orig['textures'][0]['source'].split(',')[1]))).convert('RGB');portrait={}
 for f,v in face['faces'].items():
  a,b,c,d=v['uv'];portrait[f]=img.crop((round(min(a,c)),round(min(b,d)),round(max(a,c)),round(max(b,d))))
 missing=set(x['m'] for x in data['B'])-P.keys();assert not missing,missing
 items=[]
 for b in data['B']:
  for f,(i,l) in zip(('north','south','east','west','up','down'),[(0,1),(0,1),(2,1),(2,1),(0,2),(0,2)]):
   scale=6.0 if b.get('sp')=='threaded_ferrule' else 4.2 if b['m'] in ('beard','curl','tar') else 3.2
   w,h=max(3,round(b['s'][i]*scale)),max(3,round(b['s'][l]*scale))
   if b.get('sp')=='face' or b['n']=='painted face':w,h=portrait[f].size
   items.append((b,f,paint(b,f,w,h,portrait)))
 items.sort(key=lambda i:(-i[2].height,-i[2].width)); x=y=row=0;coords=[];W=512
 for _,_,tileimg in items:
  w,h=tileimg.size
  if x+w+3>W:x=0;y+=row;row=0
  coords.append((x+1,y+1));x+=w+3;row=max(row,h+3)
 H=max(256,2**math.ceil(math.log2(y+row)));atlas=Image.new('RGB',(W,H),'#302C2C')
 for (b,f,tileimg),(x,y) in zip(items,coords):
  w,h=tileimg.size;atlas.paste(tileimg,(x,y));atlas.paste(tileimg.crop((0,0,1,h)),(x-1,y));atlas.paste(tileimg.crop((w-1,0,w,h)),(x+w,y));atlas.paste(tileimg.crop((0,0,w,1)),(x,y-1));atlas.paste(tileimg.crop((0,h-1,w,h)),(x,y+h))
  for xx,yy,sx,sy in [(x-1,y-1,0,0),(x+w,y-1,w-1,0),(x-1,y+h,0,h-1),(x+w,y+h,w-1,h-1)]:atlas.putpixel((xx,yy),tileimg.getpixel((sx,sy)))
  b.setdefault('uv',{})[f]=[x,y,x+w,y+h]
 atlas.save(out/'ivo-r2-atlas.png',optimize=True);(out/'shape-uv.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
 print('Painted',len(data['B']),'elements',len(items),'faces',atlas.size)
if __name__=='__main__':main(*sys.argv[1:])
