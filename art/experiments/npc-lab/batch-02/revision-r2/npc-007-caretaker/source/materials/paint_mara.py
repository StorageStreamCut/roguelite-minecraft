"""LastCitadel NPC-LAB-007. Graveyard caretaker's original pixel art materials.
python paint_mara.py shape.json old-Mara.bbmodel output
"""
from pathlib import Path
import math,json,sys,hashlib,base64,io
from PIL import Image,ImageDraw
P=dict(skin='BA7960',face='BA7960',hair='656A62',hair_short='70756B',cap='4B4C55',plum='654953',coat='414A50',lining='75595D',collar='4D5C57',linen='B6AA93',trouser='54535A',boot='5D4D43',mud='817664',leather='694C40',wood='75563E',straw='A18A65',bronze='967F5B',iron='68716D',flower='AE7277',leaf='657456',ash='807E71',slate='555B60',emb='64746C',charcoal='3E4447',cape='4B5554',ribbon='70555E',cord='706054',reed='A18A65',stitch='81746B')
def rgb(h):return tuple(bytes.fromhex(h))
def shade(c,v):return tuple(max(0,min(255,round(x+v))) for x in c)
def mix(a,b,f):return tuple(round(x+(y-x)*f) for x,y in zip(a,b))
def k(x,n):return x/max(1,n-1)
def line(d,xy,fill):d.line(tuple(round(v) for v in xy),fill=fill)
def tile(part,f,w,h,portrait):
 name=part['n'].lower();m=part['m'];sp=part.get('sp') or '';front=f=='north';back=f=='south';vertical=f not in ('up','down');top=f=='up';s=int.from_bytes(hashlib.sha256((name+f).encode()).digest()[:4],'big')
 if name=='weathered cheeks' or sp=='face':return portrait[f].resize((w,h),Image.Resampling.NEAREST)
 c=rgb(P[m]);
 # Intentional local cloth role, not uniform recoloring.
 if ('cape' in name or sp.startswith('cape')) and m in ('collar','coat','cape'):c=rgb('49544D')
 if sp=='cape_upper':c=rgb('4D5851')
 if sp=='cape_lower':c=rgb('414C47')
 if sp in ('cape_hem','cape_upper_hem'):c=rgb('596157')
 if sp=='hem' and m=='emb':c=rgb('575E58')
 if sp=='brace' or sp=='ferrule':c=rgb('86745C')
 if sp=='bristle_end':c=rgb('83775E')
 if sp=='bristle_root':c=rgb('8D7955')
 if ('cap' in name or 'felt' in name) and m=='cap':c=rgb('4B4C53')
 if m=='wood' and ('brush' in name or 'handle' in name or sp=='brush_shaft'):c=rgb('5B4939')
 if m=='lining' and sp in ('cape_lining','lining','hem'):c=rgb('59464D')
 if ('mourning' in name or 'ash cloth' in name or sp in ('ribbon','ribbon_fold')) and m in ('plum','lining','ribbon'):c=rgb('69545A')
 if ('cypress' in name or 'yew' in name or sp in ('yew','yew_pick')) and m=='bronze':c=rgb('66715E')
 im=Image.new('RGB',(w,h),c);p=im.load();d=ImageDraw.Draw(im);c=shade(c,3 if top else -3 if not vertical else -2 if f in ('east','west') else 0)
 cloth=m in ('cape','coat','collar','plum','cap','linen','trouser','emb','charcoal','lining','ribbon','stitch','ash')
 leather=m in ('boot','leather','mud','cord')
 hair=m in ('hair','hair_short')
 for y in range(h):
  v=k(y,h)
  for x in range(w):
   u=k(x,w);a=0
   if cloth:
    # Heavy wool/felt: restrained twill and connected shaded areas, not a speckled fill.
    a=2 if (x+y*2+s)%9<2 else -2 if (x+y*2+s)%9>6 else 0
    a+=2 if (x//4+y//5+s)%6==0 else -1 if (x//3+y//6+s)%6==2 else 0
    if vertical and w>=6 and h>=6:
     p0=u+.10*v if front else u-.14*v
     if .18<p0<.32:a+=4
     if .59<p0<.72:a-=6
     if 'cape' in name or 'tail' in name or sp in ('cape_fold','cape_panel','drape','cape_back'):
      if .48<p0<.57:a-=6
      if .57<p0<.65:a+=3
      if v>.83:a-=4
    if m=='cap' and vertical:a-=6 if v>.75 else 0
   elif leather:
    a=2 if (x//4+y//6+s)%8==0 else -2 if (x//5+y//3+s)%7==0 else 0
    if vertical and w>=4 and h>=5:a+=7 if .16<u<.35 and v<.4 else -7 if v>.8 or u>.89 else 0
   elif m=='wood':
    axis=x if h>w else y;along=y if h>w else x
    a=-7 if (axis+round(1.2*math.sin(along*.2))+s)%7==0 else 5 if (axis+s)%5==0 else 0
   elif m in ('straw','reed'):
    # Grain follows length of the actual bristle bundles, dirt lower where the brush touches slate.
    axis=x if h>w else y;along=y if h>w else x
    a=-10 if (axis+s)%5 in (0,1) else 6 if (axis+s)%7==0 else 0
    if vertical and v>.70:a-=12
   elif hair:
    wave=x+round(y*.28 if 'left' in name else -y*.26)
    a=-9 if (wave+s)%7==0 else 7 if (wave+s)%6==0 else 0
    if v<.25:a-=8
   elif m in ('iron','bronze','slate'):
    a=2 if sp=='yew' else 10 if .19<u<.34 and vertical else -10 if u>.74 and vertical else 4 if top else 0
    if (x//3+y//4+s)%10==0:a-=4
    if sp=='yew':a=3 if u<.35 else -2 if v>.74 else 0
   elif m in ('leaf','flower'):
    a=6 if .20<u<.38 else -7 if v>.74 or u>.86 else 0
   elif m in ('skin','face'):a=3 if u<.25 else -4 if u>.78 else 0
   p[x,y]=shade(c,a)
 # Few actual hems receive functional stitch. No perimeter gold rectangles or cape graphic pattern.
 if m in ('coat','collar','cape','emb','lining') and ('binding' in name or sp in ('cape_hem','cape_upper_hem','seam','inner_hem','coat_facing','cape_binding')) and vertical and w>=4 and h>=3:
  line(d,(0,h-1,w-1,h-1),shade(c,-12))
  if w>5:
   for x in range(1,w-1,4):d.point((x,max(0,h-2)),fill=mix(c,rgb('A79A7D'),.26))
 if cloth and ('lapel' in name or 'facing' in name) and vertical and w>=3 and h>=4:
  for y in range(1,h-1,4):d.point((max(0,w-2),y),fill=shade(c,14))
 if cloth and ('cape' in name or sp.startswith('cape')) and vertical and w>=9 and h>=8:
  # Narrow inward fold near the trailing hem. Highlights align with actual local surface orientation.
  x=max(2,w//3 if back else w*2//3)
  line(d,(x,2,min(w-2,x+1),h-2),shade(c,-8));line(d,(min(w-1,x+1),3,min(w-1,x+2),h-3),shade(c,6))
 if cloth and ('mourning' in name or 'cloth overlap' in name or 'folded ash cloth' in name or sp in ('ribbon','ribbon_fold')) and vertical and w>=4 and h>=6:
  line(d,(1,1,1,h-2),shade(c,-13))
  if w>=6:line(d,(2,2,2,h-3),shade(c,9))
 if m=='linen' and ('cuff' in name or 'rag' in name) and vertical and w>=3 and h>=3:
  line(d,(0,h-1,w-1,h-1),shade(c,-15))
  if h>=6:line(d,(1,1,w-2,1),shade(c,9))
 if m=='leather' and ('pouch' in name or 'belt' in name or 'strap' in name or sp in ('pouch','pouch_flap','belt')) and vertical and w>=3 and h>=3:
  if h>w*2:
   for y in range(2,h-1,4):d.point((1,y),fill=shade(c,20))
  else:
   for x in range(1,w-1,4):d.point((x,h-2),fill=shade(c,20))
 if m in ('boot','mud') and ('toe' in name or 'gaiter' in name or 'shoe' in name or sp in ('boot','boot_toe')) and (front or top) and w>=4 and h>=3:
  line(d,(1,1,max(1,w//2),1),shade(c,11))
  if h>=5 and w>=6:line(d,(w*.35,h*.73,w*.64,h*.68),shade(c,7))
 if m in ('straw','reed') and vertical and w>=3 and h>=5:
  # Split bristle tips stay dirty/matte, with an isolated light edge along the cleaning angle.
  x=min(w-1,w//3);line(d,(x,1,x,h-3),shade(c,12))
  d.point((x,h-1),fill=shade(c,-22))
 if 'brush crimp' in name and m=='bronze' and vertical and h>=3:
  line(d,(0,h-1,w-1,h-1),shade(c,-15))
 if m in ('hair','hair_short') and vertical and w>=4:
  dk=rgb('4F544F');mid=rgb('777E70');hi=rgb('979A88')
  # Back face bends down and into left-side bound braid instead of uniform vertical tracks.
  for y in range(h):
   v=k(y,h)
   for x in range(w):
    u=k(x,w);m0=mix(rgb(P[m]),dk,max(0,1-v*2.7)*.81)
    if 'nape' in name and w>9:
     warp=u+.22*v*v-.038*math.sin(4*v)
     for valley in (.20,.48,.78,1.08):
      if abs(warp-valley)<.045:m0=mix(m0,dk,.78)
      elif .048<warp-valley<.14:m0=mix(m0,mid,.71)
      if .088<warp-valley<.115 and .24<v<.81:m0=mix(m0,hi,.22)
     wave=round((x+1.9*v*v)*.8)%6
    else:
     warp=u+.15*v
     wave=(x+round(y*.38))%6
     if warp<.20 or v<.23:m0=mix(m0,dk,.69)
     elif .26<warp<.55 and v>.32:m0=mix(m0,hi,.26)
    if wave in (1,2):m0=mix(m0,mid,.23)
    elif wave==0:m0=shade(m0,-5)
    if f in ('east','west'):m0=shade(m0,-4)
    im.putpixel((x,y),m0)
 if m=='flower' and vertical and w>=3 and h>=3:
  d.point((w//2,h//2),fill=shade(c,13));d.point((w-1,h-1),fill=shade(c,-11))
 if m=='leaf' and vertical and w>=3 and h>=3:line(d,(1,h-1,1,1),shade(c,11))
 return im
def main(shape,bbpath,output):
 out=Path(output);out.mkdir(parents=True,exist_ok=True);data=json.loads(Path(shape).read_text()); orig=json.loads(Path(bbpath).read_text());face=next(e for e in orig['elements'] if e['name']=='weathered cheeks');img=Image.open(io.BytesIO(base64.b64decode(orig['textures'][0]['source'].split(',')[1]))).convert('RGB');portrait={}
 for f,v in face['faces'].items():
  a,b,c,d=v['uv'];portrait[f]=img.crop((round(min(a,c)),round(min(b,d)),round(max(a,c)),round(max(b,d))))
 missing=set(x['m'] for x in data['B'])-P.keys();assert not missing,missing
 items=[]
 for b in data['B']:
  for f,(i,l) in zip(('north','south','east','west','up','down'),[(0,1),(0,1),(2,1),(2,1),(0,2),(0,2)]):
   scale=4.2 if b['m'] in ('hair','hair_short','straw','reed','flower') else 3.2
   w,h=max(3,round(b['s'][i]*scale)),max(3,round(b['s'][l]*scale))
   if b.get('sp')=='face' or b['n']=='weathered cheeks':w,h=portrait[f].size
   items.append((b,f,tile(b,f,w,h,portrait)))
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
 atlas.save(out/'mara-r2-atlas.png',optimize=True);(out/'shape-uv.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
 print('Painted',len(data['B']),'elements',len(items),'faces',atlas.size)
if __name__=='__main__':main(*sys.argv[1:])
