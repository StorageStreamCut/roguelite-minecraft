"""Ada / wax-stair. Authored tile-specific straw, quilt, linen, comb and smoker.
python paint_ada.py shape.json R1.bbmodel output
"""
from pathlib import Path
import math,json,sys,hashlib,base64,io
from PIL import Image,ImageDraw
P=dict(quilt='5E5161',wax='73765B',edge='6C5B41',linen='B6AA89',wool='5A5757',leather='70553C',brass='A28A55',gold='B99D57',wrap='83846F',boot='5C4940',sole='33312F',horn='77674E',glove='B09668',skin='BD8869',face='C58F6D',hair='756961',straw='AA884D',veil='56594E',walnut='795B42',comb='B68A42',honey='D0A84D',iron='565D5A',metal='666E6C',crest='A5864B',apron='827A58',
 smoke='454A47',canvas='A99D80',cord='706147',mesh='56594E',patina='68746A',paper='C4B89A',reed='A18A57',waxgold='C3A267',darkwax='756242',wood='795B42')
def rgb(h):return tuple(bytes.fromhex(h))
def shade(c,v):return tuple(max(0,min(255,round(x+v))) for x in c)
def mix(a,b,f):return tuple(round(x+(y-x)*f) for x,y in zip(a,b))
def k(x,n):return x/max(1,n-1)
def line(d,xy,fill):d.line(tuple(round(v) for v in xy),fill=fill)
def paint(part,f,w,h,portrait):
 name=part['n'].lower();m=part['m'];sp=part.get('sp') or '';front=f=='north';back=f=='south';vertical=f not in ('up','down');top=f=='up';s=int.from_bytes(hashlib.sha256((name+f).encode()).digest()[:4],'big')
 if name=='portrait' or sp=='face':return portrait[f].resize((w,h),Image.Resampling.NEAREST)
 c=rgb(P[m]);
 if sp=='veil_binding' and m=='gold':c=rgb('807554')
 if sp=='veil_knot' and m=='gold':c=rgb('9C875D')
 if sp=='brim_edge':c=mix(c,rgb('80663B'),.26)
 if sp=='copper_ring':c=rgb('937653')
 if sp=='capped_cells':c=rgb('C3A06B')
 im=Image.new('RGB',(w,h),c);p=im.load();d=ImageDraw.Draw(im);c=shade(c,3 if top else -3 if not vertical else -2 if f in ('east','west') else 0)
 for y in range(h):
  v=k(y,h)
  for x in range(w):
   u=k(x,w);a=0
   if m in ('straw','reed'):
    # Actual plaited straw: short overlapping flattened strips, alternating right/left row junctions.
    if vertical:
     off=(x+2*(y//3)+s%5);a=(-13 if y%3==2 else 5 if off%7 in (1,2,3) else -3)
     if y%3==1 and off%7 in (0,1):a+=9
    else:
     # On the brim/crown top, rings of plait orient around the center instead of side-wall repeats.
     xx=x-(w-1)*.5;yy=y-(h-1)*.5;rr=math.sqrt(xx*xx+yy*yy);ang=math.atan2(yy,xx)
     rad=int(rr);arc=round(ang*(rr+1))
     a=-13 if rad%3==2 else 7 if (arc+2*(rad//3))%7 in (0,1,2) else -2
   elif m=='quilt':
    # Broad woven diamond quilting. Stitch lines are narrow, subdued and separated from the raised padding.
    xx=(x+y+s%6)%11;yy=(x-y+s%3)%11
    a=-7 if min(xx,yy)==0 else 3 if min(xx,yy)==1 else 4 if max(xx,yy)>6 and min(xx,yy)>2 else 0
    if vertical and h>=8 and w>=7:a-=4 if u>.78 else 0
   elif m in ('wax','linen','wool','wrap','apron','canvas','paper'):
    a=2 if (x+2*y+s)%8<2 else -2 if (x+2*y+s)%8>6 else 0
    if vertical and w>=5 and h>=5:
     p0=u+.10*v if front else u-.14*v
     a+=5 if .18<p0<.32 else -7 if .59<p0<.72 else 0
     if m in ('wax','apron') and v>.78:a-=4
   elif m in ('veil','mesh'):
    # Soft folded woven cloth, not metal ringmail. Elongated diagonal strands compress close to the gathering.
    warp=round(y*.58 + 1.4*math.sin(8*u+v*.55))
    spacing=6 if w>=10 else 4
    q1=(x+warp+s%spacing)%spacing;q2=(x-warp+s%spacing)%spacing
    thread=(q1==0 or q2==0)
    strength=1.0 if v<.73 else .45+(1-v)*.5
    a=round((4 if thread else -3)*strength)
    if vertical and w>=7 and h>=6:
     # Three continuous large folds. The deepest fold tightens toward the lower tied edge.
     k0=u+.045*math.sin(v*4)+.065*v
     for centre in (.18,.48,.78):
      if abs(k0-centre)<.045:a-=10
      elif .048<k0-centre<.11:a+=7
     if v>.79:
      a-=4; a+=2 if q1==0 and q2!=0 else 0
    elif sp=='veil_fold':
     # Real tiny gathered strips don't need an identical mesh at full amplitude.
     a+=(-9 if u>.64 else 5 if .18<u<.38 else 0)
   elif m in ('leather','edge','horn','glove','boot','sole','cord','darkwax'):
    a=(2 if (x//3+y//4+s)%8==0 else -2 if (x//5+y//3+s)%7==0 else 0)
    if vertical and w>=4 and h>=5:
     a+=6 if u<.4 and v<.4 else -7 if v>.83 or u>.89 else 0
   elif m in ('walnut','wood'):
    axis=x if h>w else y;along=y if h>w else x
    a=-8 if (axis+round(1.2*math.sin(along*.2))+s)%7==0 else 5 if (axis+s)%5==0 else 0
   elif m in ('metal','iron','brass','gold','patina','smoke'):
    # A thin directional light band from the tin cylinder; hand-contact surface remains matte.
    a=10 if .18<u<.35 and vertical else -11 if u>.76 and vertical else 3 if top else 0
    if m in ('metal','iron') and ((x//3+2*y//3+s)%8)==0:a-=4
    if ('spout' in name or 'lid' in name) and v<.35:a-=12
   elif m=='hair':
    wave=x+round(y*.26);a=-7 if (wave+s)%6==0 else 5 if (wave+s)%7==0 else 0
   elif m=='skin' or m=='face':a=3 if u<.25 else -4 if u>.78 else 0
   elif m in ('honey','waxgold','comb','crest'):a=3 if v<.2 else -6 if v>.78 else 0
   else:a=0
   p[x,y]=shade(c,a)
 if m=='comb' and vertical and w>=7 and h>=8:
  # Staggered actual six-sided honey cells. A darker brood patch and a broken pale wax-capped band
  # prevent a checkerboard/tile motif. Different faces carry the same characteristic field.
  pitch=5 if min(w,h)>=17 else 4
  rad=pitch*0.52;step=pitch*.86
  for row in range(-1,int(h/step)+2):
   yy=row*step+1
   for col in range(-1,int(w/pitch)+2):
    xx=col*pitch+(pitch*.5 if row%2 else 0)+1
    # In a broad nonrandom oval, older brood cells are darker; uncapped cells at outer edges.
    u=k(xx,w);v=k(yy,h);brood=(u-.54)**2*1.12+(v-.59)**2<.095
    filled=(v<.23+.07*math.sin(u*11) and u>.1) or (u>.82 and v<.62)
    if front:
     for uu,vv,rx in ((.21,.26,.18),(.60,.20,.12),(.81,.47,.13),(.32,.59,.08),(.59,.75,.16)):
      if ((u-uu)/rx)**2+((v-vv)/.11)**2<1:filled=True
    inside=rgb('86623A') if brood else rgb('A17A45')
    if filled:inside=rgb('C6A368')
    z=rgb('DCB66F') if not brood else rgb('B68D56')
    pts=[(round(xx+rad*math.cos(math.radians(30+60*i))),round(yy+rad*math.sin(math.radians(30+60*i)))) for i in range(6)]
    d.polygon(pts,fill=inside,outline=z)
    d.point((round(xx),round(yy)),fill=shade(inside,5 if filled else -5))
 if sp=='capped_cells':
  # Raised wax pieces align with the lighter clusters underneath, use a soft seam between caps.
  base=rgb('C3A06B')
  for y in range(h):
   for x in range(w):
    a=9 if y==0 else -8 if y==h-1 else 0
    if w>=5 and x==w//2:a-=7
    im.putpixel((x,y),shade(base,a))
 if sp=='cut_edge':
  for y in range(h):
   for x in range(w):im.putpixel((x,y),shade(rgb('AC8753'),8 if y==0 or x%4==0 else -3))
 if m=='honey' and front and w>=4:
  line(d,(1,0,w-2,0),shade(c,23))
 if m=='wax' and ('cap' in name or 'yoke' in name or 'collar' in name or sp in ('waxed_mantle','protective_edge')) and vertical and w>=5 and h>=5:
  line(d,(0,h-2,w-1,h-2),shade(c,-14))
  for x in range(1,w-1,5):d.point((x,h-3),fill=mix(c,rgb('A79A67'),.48))
 if m in ('wax','apron') and ('pocket' in name or 'skirt' in name) and front and w>=5 and h>=5:
  # Local rubbed spot on work pocket, short stitch near mouth.
  if 'pocket' in name:
   line(d,(1,1,w-2,1),shade(c,17))
   if h>6:line(d,(w*.20,h*.66,w*.53,h*.61),shade(c,11))
  if 'skirt' in name:line(d,(1,h-2,w-2,h-2),shade(c,-10))
 if m=='wrap' and vertical and h>=3:
  # Gaiter winding: overlap line worn into lower edge, no same gold stitch on every leather cube.
  line(d,(0,h-1,w-1,h-1),shade(c,-19));line(d,(0,0,w-1,0),shade(c,9))
 if m in ('glove','leather') and ('gauntlet' in name or 'bellows' in name or sp in ('bellows_fold','bellows_leather')) and vertical and w>=3 and h>=4:
  if 'bellows' in name:
   for y in range(1,h-1,3):line(d,(0,y,w-1,y),shade(c,-16))
  else:
   for x in range(1,w-1,4):d.point((x,h-2),fill=shade(c,18))
 if m in ('edge','leather') and ('harness' in name or 'band' in name or 'thong' in name or 'strap' in name) and vertical and h>=4:
  if h>w*2:
   for y in range(2,h-1,4):d.point((0,y),fill=shade(c,25))
 if m=='linen' and 'rolled_hive_cloth' in name and vertical and w>=5 and h>=4:
  # Cloth's rolled end face is lighter and holds broad spiral folds rather than a block of beige.
  if f in ('east','west'):
   line(d,(1,h*.65,w*.73,h*.65),shade(c,-19));line(d,(w*.73,h*.65,w*.73,h*.29),shade(c,-14))
  else:
   line(d,(1,h*.28,w-2,h*.28),shade(c,10));line(d,(1,h*.63,w-2,h*.63),shade(c,-9))
 if m in ('metal','iron') and ('cylinder' in name or 'staved' in name or sp in ('smoker_can','metal_stave')):
  if vertical and w>=4 and h>=5:
   line(d,(1,1,1,h-2),shade(c,16))
   if h>6:line(d,(w-2,h*.25,w-2,h*.73),shade(c,-13))
 if m in ('metal','iron') and ('spout' in name or sp=='smoker_mouth'):
  if top and w>=4 and h>=4:
   for y in range(1,h-1):line(d,(1,y,w-2,y),rgb('484B46'))
 if m=='crest' and vertical and w>=5 and h>=5:
  # One small wax-stair hallmark, not an ornate gold outline all around the pocket.
  col=rgb('D0B276');line(d,(1,h-2,w*.35,h-2),col);line(d,(w*.35,h-2,w*.35,h*.45),col)
  line(d,(w*.35,h*.45,w*.66,h*.45),col);line(d,(w*.66,h*.45,w*.66,1),col);line(d,(w*.66,1,w-2,1),col)
 return im
def main(shape,bbpath,output):
 out=Path(output);out.mkdir(parents=True,exist_ok=True);data=json.loads(Path(shape).read_text()); orig=json.loads(Path(bbpath).read_text());face=next(e for e in orig['elements'] if e['name']=='portrait');img=Image.open(io.BytesIO(base64.b64decode(orig['textures'][0]['source'].split(',')[1]))).convert('RGB');portrait={}
 for f,v in face['faces'].items():
  a,b,c,d=v['uv'];portrait[f]=img.crop((round(min(a,c)),round(min(b,d)),round(max(a,c)),round(max(b,d))))
 missing=set(x['m'] for x in data['B'])-P.keys();assert not missing,missing
 items=[]
 for b in data['B']:
  for f,(i,l) in zip(('north','south','east','west','up','down'),[(0,1),(0,1),(2,1),(2,1),(0,2),(0,2)]):
   scale=6.2 if b['m']=='comb' else 5.0 if b['m'] in ('straw','veil','mesh') or b.get('sp')=='capped_cells' else 3.2
   w,h=max(3,round(b['s'][i]*scale)),max(3,round(b['s'][l]*scale))
   if b.get('sp')=='face' or b['n']=='portrait':w,h=portrait[f].size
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
 atlas.save(out/'ada-r2-atlas.png',optimize=True);(out/'shape-uv.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
 print('Painted',len(data['B']),'elements',len(items),'faces',atlas.size)
if __name__=='__main__':main(*sys.argv[1:])
