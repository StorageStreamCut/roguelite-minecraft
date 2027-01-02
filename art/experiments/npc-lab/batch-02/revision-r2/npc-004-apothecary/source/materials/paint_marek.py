"""NPC-LAB-004 · bespoke atlas for Marek. Geometry and pivots unchanged.
python paint_marek.py shape.json original-apothecary.bbmodel output
"""
from pathlib import Path
import math, json,sys,hashlib,base64,io
from PIL import Image,ImageDraw
P=dict(skin='99654e',nose='ac6c51',ear='825543',lip='704739',hair='514b43',silver='868274',brow='3a3434',eye='c3b997',pupil='2c2828',
 under='43454f',tunic='454c5a',hem='646d73',cloth='536659',cloak='58694F',lightcloth='7A886B',linen='B6AE96',stain='897F6A',
 scarf='A4926B',strap='544638',edge='78634D',shoe='55483F',sole='322E2C',belt='6e5948',metal='938353',gold='A89665',darkmetal='595952',jade='6C9381',amber='AB6D37',ink='536980',glass='BEC8B6',cork='A88E62',wood='AA8152',wooddark='6D5540',paper='C3AB83',stem='808364',leaf='899478',flower='C9AD64',badge='B9AA76',
 patina='667466',canvas='777F68',seam='766E60',binding='7D7253',reed='A89B70',label='C1B18F',branch='7C816A')
def col(h):return tuple(bytes.fromhex(h))
def shade(c,v):return tuple(max(0,min(255,round(x+v))) for x in c)
def mix(c,d,k):return tuple(round(x+(y-x)*k) for x,y in zip(c,d))
def coord(x,n):return x/max(1,n-1)
def line(d,xy,fill):
 d.line(tuple(round(v) for v in xy),fill=fill)
def grain(name,f,w,h,portrait,b):
 m=b['m']; tag=b.get('sp') or '';c=col(P[m]);front=f=='north';back=f=='south';side=f in ('east','west');vertical=front or back or side
 if (tag=='face' or name=='painted face') and f in portrait:return portrait[f].resize((w,h),Image.Resampling.NEAREST)
 top=f=='up';bottom=f=='down';s=int.from_bytes(hashlib.sha256((name+f).encode()).digest()[:4],'big')
 im=Image.new('RGB',(w,h),c);pix=im.load();d=ImageDraw.Draw(im)
 cloth=m in ('under','tunic','hem','cloth','cloak','lightcloth','linen','stain','scarf','canvas','binding','seam','reed')
 skin=m in ('skin','nose','ear','lip')
 metal=m in ('metal','gold','darkmetal','badge','patina')
 leather=m in ('strap','edge','shoe','sole','belt')
 wood=m in ('wood','wooddark')
 materialglass=m in ('jade','ink','amber','glass') and ('flask' in name or 'bottle' in name or 'vial' in name)
 c=shade(c,3 if top else -3 if bottom or side else 0)
 for y in range(h):
  v=coord(y,h)
  for x in range(w):
   u=coord(x,w);dlt=0;weft=(x+2*y+s)%7
   if cloth:
    # Broken long twill slubs; tonal width rather than embroidered trim across all faces.
    dlt=(2 if weft<2 else -2 if weft>5 else 0)+(3 if (x//4+y//5+s)%6==0 else -2 if (x//7+y//4+s)%5==2 else 0)
    if vertical and m in ('tunic','cloak','cloth','under') and w>=7 and h>=8:
     pos=u+(.07 if back else -.12)*v
     if .18<pos<.32:dlt+=6
     if .61<pos<.76:dlt-=7
     if 'tail' in name or 'skirt' in name: dlt-=7 if v>.83 else 0
    if m in ('linen','stain') and vertical: dlt+=int(4*(.25-v))-(5 if v>.78 and u<.35 else 0)
    if m=='scarf' and vertical: dlt+=(-6 if .52<u+.32*v<.65 else 4 if .18<u+.32*v<.28 else 0)
   elif leather:
    dlt=(3 if ((x//3+y//5+s)%9)==0 else -2 if ((x//4+y//3+s)%7)==0 else 0)
    if vertical and m in ('shoe','strap','belt') and h>3 and w>4:
     dlt+=5 if .18<u<.38 and v<.4 else -5 if v>.8 or u>.88 else 0
   elif wood:
    # Along the board/beam, not tiled speckling. Knots and endgrain are on actual cut end faces.
    long_y=(h>w or name.find('board')>=0) if vertical else h>w*1.35
    long,cross=(y,x) if long_y else (x,y); wave=cross+int(2*math.sin((long+s%11)*.19))
    dlt=(-8 if (wave+s)%11 in (0,1) else 5 if (wave+s)%7==0 else 0)+(2 if (long//7+cross//3+s)%7==0 else 0)
    if (u-.7)**2+(v-.43)**2<.022:dlt-=5
   elif m=='paper' or m=='label':
    dlt=4 if v<.23 else -5 if v>.82 else 0
    if side or top or bottom:dlt-=6 if ((y if h>2 else x)+s)%3==0 else 0
   elif metal:
    # Patinated recesses are desaturated green-brown; contact edges retain brass.
    dlt=9 if v<.2 else -7 if v>.65 else 0
    if ((x//2+y//3+s)%8)==2:dlt-=6
    if m=='patina' and not top:dlt-=4
   elif materialglass:
    # Convex glass's horizontal reflection and denser base liquid; not emissive.
    dlt=18 if .12<u<.30 else -12 if u>.72 else 3
    dlt+=7 if v<.28 else -11 if v>.87 else 0
   elif m in ('hair','silver'):
    wave=x+int(y*.24 if name.find('left')>=0 else -y*.26)
    dlt=(-7 if (wave+s)%7==0 else 5 if (wave+s)%6==0 else 0)
   elif m in ('leaf','jade','stem','branch','flower'):
    dlt=7 if .35<u<.6 else -5 if v>.8 or u<.1 else 0
   elif skin:dlt=3 if u<.22 else -4 if u>.78 else 0
   else:dlt=(-4 if v>.77 else 3 if u<.30 else 0)
   pix[x,y]=shade(c,dlt)
 # Material-specific wear only at load points.
 if cloth and ('mantle' in name or 'shoulder cape' in name or tag in ('mantle_edge','working_seam')) and vertical and w>=6 and h>=4:
  y=h-2;line(d,(0,h-1,w-1,h-1),shade(c,-13))
  for x in range(2,w-1,4):
   line(d,(x,y,min(w-1,x+1),max(0,y-1)),mix(c,col('BDAC83'),.55))
 if cloth and ('wrap' in name or 'doublet' in name or tag=='wrap_fold') and front and w>=8 and h>=8:
  # Narrow cut seam toward edge; two broken lines, no perimeter/frame.
  x=1 if ('left' in name) else w-2
  for y in range(2,h-2,4):line(d,(x,y,x+(1 if x==1 else -1),y+1),mix(c,col('A59C83'),.35))
 if cloth and ('rolled' in name or 'cuff' in name or 'scarf overlap' in name) and vertical and h>=3:
  line(d,(1,1,max(1,w-2),1),shade(c,11));line(d,(0,h-1,w-1,h-1),shade(c,-13))
 if leather and ('flap' in name or 'baldric' in name or tag in ('lid','loaded_leather','strap_stitch','gusset')) and vertical and w>=4 and h>=3:
  yy=h-2;xx=1
  if h>w*1.8:
   for y in range(2,h-1,4):d.point((1,y),fill=shade(c,30))
  else:
   for x in range(1,w-1,4):d.point((x,yy),fill=shade(c,29))
 if m=='shoe' and ('toe' in name or 'shoe upper' in name or 'vamp' in name) and (front or top) and w>=5:
  line(d,(1,1,min(w-2,w//2+1),1),mix(c,col('A38E74'),.32))
 if (m=='wood' or m=='wooddark') and 'board' in name and w>=8 and h>=9 and (front or back):
  # Vertical board's cleavage and rubbed longitudinal wear, not ruled horizontal bars.
  x=max(2,w//3);line(d,(x,2,x,h-3),shade(c,-15));line(d,(x+1,3,x+1,h-4),shade(c,7))
  for cy,cx in [(int(h*.35),int(w*.22)),(int(h*.74),int(w*.78))]:
   line(d,(max(0,cx-1),cy,min(w-1,cx+1),cy-1),shade(c,-10))
 if m=='paper' and ('folio' in name or 'pages' in name) and (side or top or bottom):
  if h>=3:
   for y in range(1,h-1,3):line(d,(0,y,w-1,y),shade(c,-23))
 if ('sample ticket' in name or 'specimen ticket' in name or 'label' in name or tag=='label') and m in ('paper','label') and vertical and w>=4 and h>=4:
  # Herbarium's specimen ticket is a single dried, pressed botanical, with a small written footnote.
  if name=='pressed specimen ticket' and back and w>=8 and h>=12:
   g=col('606F51');g2=col('8A875E');g3=col('B2A072');cx=w//2;yy=h-5
   # Centre line under the three real raised leaf forms; their direction and register are designed on the press.
   line(d,(cx+1,yy,cx-1,2),g)
   line(d,(cx,round(h*.56),1,round(h*.45)),g);line(d,(cx,round(h*.37),w-2,round(h*.27)),g)
   line(d,(cx,round(h*.25),2,round(h*.14)),g2);d.point((cx-1,1),fill=g3)
   line(d,(1,h-3,w-3,h-3),col('827159'));line(d,(1,h-1,w-5,h-1),col('827159'))
  else:
   # Tiny real catalogue glyphs. At 2 m they read as writing.
   yy=max(1,h//4)
   for y in range(yy,h-1,3):line(d,(1,y,max(1,w-2-(1 if y%2==0 else 0)),y),col('827159'))
   if w>5:d.point((w-2,1),fill=col('83654D'))
 if ('specimen impression' in name or 'sample imprint' in name) and m=='leaf' and h>4 and w>4:
  line(d,(w*.20,h*.76,w*.79,h*.2),shade(c,19))
 if (m=='flower') and w>2 and h>2:
  d.point((w//2,h//2),fill=col('8B7552'))
 if ('vial' in name or 'flask' in name or 'bottle' in name) and materialglass and vertical and w>=4 and h>=5 and ('belly' in name or tag=='glass_body'):
  if front or side:
   line(d,(1,max(1,h//7),1,max(1,h//3)),mix(c,col('DBD6BC'),.65))
 if materialglass and 'reflection' in name:
  # Avoid two bright highlight systems on small bottles.
  for y in range(h):line(d,(0,y,w-1,y),mix(c,col('A3AE9E'),.42))
 if m=='silver':
  # Silver is not a flat white applique: brown-charcoal root, varied clumps and short cool tips.
  # Forelock root at negative (left) X, temples/beard at upper Y. Existing face/eyes are unchanged.
  dk=col('57534B');md=col('817B6D');tip=col('A5A293')
  for y in range(h):
   for x in range(w):
    u,v=coord(x,w),coord(y,h)
    if 'swept forelock' in name:
     p=u if front or top else 1-u if back else .48*v+.26
     root=max(0.0,1-p*2.7-v*.75)
     if p<.18 or (p<.52 and v<.23):root=max(root,.72)
     wave=(x+2*y)%5
    else:
     p=v;root=max(0.0,1-v*2.4)
     if 'beard' in name or 'chin' in name:root=max(root,(v-.68)*1.6)
     wave=(x+int(y*.35))%5
    tint=mix(md,dk,min(.9,root));high=(.52 if wave in (1,2) and root<.33 else .22 if wave==3 and root<.25 else 0)
    if high:tint=mix(tint,tip,high)
    if wave==0:tint=shade(tint,-6)
    if side:tint=shade(tint,-4)
    if bottom:tint=mix(tint,dk,.19)
    im.putpixel((x,y),tint)
 if m=='hair' and 'temple' in name and vertical and w>=4 and h>=6:
  # Narrow grizzled roots bridge the real temple and the nearby step cut.
  for y in range(1,h-2,3):
   x=round(w*.2 if ' -1' in name else w*.75);d.point((x,y),fill=col('746F60'))
 return im
def main(shape,orig,output):
 out=Path(output);out.mkdir(parents=True,exist_ok=True);data=json.loads(Path(shape).read_text()); orig=json.loads(Path(orig).read_text());ob=next(x for x in orig['elements'] if x['name']=='painted face');oi=Image.open(io.BytesIO(base64.b64decode(orig['textures'][0]['source'].split(',')[1]))).convert('RGB');uv={}
 for f,v in ob['faces'].items():
  a,b,c,d=v['uv'];uv[f]=oi.crop((min(a,c),min(b,d),max(a,c),max(b,d)))
 missing=set(x['m'] for x in data['B'])-P.keys();assert not missing,missing
 items=[]
 for b in data['B']:
  for f,(i,j) in zip(('north','south','east','west','up','down'),[(0,1),(0,1),(2,1),(2,1),(0,2),(0,2)]):
   scale=5.5 if b['n']=='pressed specimen ticket' else 5.2 if b['m']=='silver' else 4.0 if b.get('sp')=='label' else 3.0
   w,h=max(3,round(b['s'][i]*scale)),max(3,round(b['s'][j]*scale))
   if ('painted face' in b['n'] or b.get('sp')=='face') and f in uv:w,h=uv[f].size
   items.append((b,f,grain(b['n'].lower(),f,w,h,uv,b)))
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
 atlas.save(out/'marek-r2-atlas.png',optimize=True);(out/'shape-uv.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
 print('Painted',len(data['B']),'elements',len(items),'faces',atlas.size)
if __name__=='__main__':main(*sys.argv[1:])
