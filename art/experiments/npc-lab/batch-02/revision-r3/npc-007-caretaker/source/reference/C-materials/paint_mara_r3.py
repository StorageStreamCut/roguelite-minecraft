"""Mara/R3: role-painted atlas on exact editable geometry. Python 3 + Pillow.
python paint_mara_r3.py shape.json R2-inputs/ output/   # geometry + R2 approved component textures
No R2 file changes. Every R3 face owns a padded island. Source pixels are kept for untouched props.
"""
from pathlib import Path
from collections import Counter
from PIL import Image,ImageDraw,ImageChops
import json,sys,hashlib,math
F=('north','south','east','west','up','down'); AX=((0,1),(0,1),(2,1),(2,1),(0,2),(0,2)); sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rgb(h):return tuple(bytes.fromhex(h))
def sh(c,n):return tuple(min(255,max(0,int(round(x+n)))) for x in c)
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
P={'shawl':('515F54','526255','617060','3E5148'),'selvedge':('586657','586658','697563','495748'),'lining':('604A52','654D56','765F63','4E4046'),'trouser':('58585F','595960','65636A','4B4C53'),'cap':('5B4D58','594B57','705F68','4B414D'),'smock':('434F57','405059','53606A','38454F'),'gaiter':('655951','655B52','73675B','574D47'),'shoe':('644C40','5F4A3F','876E59','473931'),'sole':('433A35','463A33','66554A','302C29'),'fastening':('63544B','63554B','73665A','53463E'),'cuff':('A89D87','A69A84','B5AA92','918574'),'hair':('6C7367','6B7268','898D7C','4D554F')}
def category(e,known):
 n,m,b=e['n'].lower(),e['m'],e['b'];l=n+' '+(e.get('sp') or '')
 if 'brush' in b or m in ('flower','leaf') or 'yew' in n or 'cheeks' in n or 'cypress' in n:return None
 if m in ('hair','hair_short'):return None if known else 'hair'
 if b=='head' and m in ('cap','plum') and any(w in l for w in ('felt','crown','cap','brim','peak')):return 'cap'
 if any(w in l for w in ('shawl','cape','yoke','mantle')) and m not in ('bronze','iron','flower','hair_short','leaf'):
  if m in ('lining','ribbon','plum') or 'lining' in l or 'underfold' in l:return 'lining'
  if any(w in l for w in ('selvedge','hem','binding','edge','selvage')):return 'selvedge'
  return 'shawl'
 if b.startswith(('shin','thigh','knee')) and (m=='trouser' or any(w in l for w in ('knee','trouser','inseam','gusset','underlap','underbridge','tuck'))):return 'trouser'
 if b.startswith(('shoe','shin','ankle')):
  if any(w in l for w in ('strap','buckle','stud','peg','lace','toggle','tab','eyelet')):return 'fastening'
  if any(w in l for w in ('sole','welt','tread')):return 'sole'
  if any(w in l for w in ('gaiter','cuff','edges','greave')):return 'gaiter'
  return 'shoe'
 if b=='torso' or b.startswith(('upper','lower','thigh','pelvis')):
  if m in ('coat','collar','emb','charcoal') and any(w in l for w in ('sleeve','coat','tail','waist','facing','lapel','shoulder','bodice','smock')):return 'smock'
  if m=='linen' and any(w in l for w in ('cuff','patch','rolled','sleeve')):return 'cuff'
 return None

def paint(k,e,f,w,h):
 base,mid,hi,lo=map(rgb,P[k]);im=Image.new('RGB',(w,h));px=im.load();o=3 if f=='up' else -2 if f=='down' else 0;vert=f not in ('up','down');left=e['c'][0]>0;n=e['n'].lower(); phase=sum(map(ord,e['m']+f))%5
 for y in range(h):
  for x in range(w):
   u=(x+.5)/w;v=(y+.5)/h;q=base;a=0
   if k=='shawl':
    z=(u if f in ('south','west') else 1-u)+.36*(1-v)+(.10 if left else -.04);q=mix(base,lo if .16<z<.32 else hi if .33<=z<.54 else mid if .71<z<.95 else base,.68);a+=2 if (x+y//2+phase)%7==0 and (x//4+y//3)%4<2 else 0
    if f=='down':q=mix(q,lo,.35)
   elif k=='selvedge':
    q=base if not vert else lo if v>.74 else mid
    if vert and w>=7 and h>=3 and (x+2*y)%7 in (1,2) and .30<v<.69:q=mix(base,hi,.72)
   elif k=='lining':q=mix(base,hi,.43) if .29<(u+.12*v)<.45 else mix(base,lo,.43) if .62<u+.12*v<.76 else base
   elif k=='trouser':
    q=(mix(base,hi,.36) if .18<u<.38 else mix(base,lo,.32) if .67<u<.81 else base) if f in ('north','south') else mix(base,mid,.40)
    a+=1 if (x+2*y+phase)%7 in (0,1) else -1 if (x+2*y+phase)%7==4 else 0
    if 'knee' not in n and vert and w>=10 and h>=10 and .28<v<.43 and .58<u+.20*v<.72:q=mix(q,lo,.22)
   elif k=='smock':
    z=u-.11*v if left else u+.11*v;q=mix(base,hi,.49) if .18<z<.34 else mix(base,lo,.53) if .54<z<.70 else mid
    if w>=8 and h>=6 and (x+phase+round(1.5*v))%9 in (0,1):a+=2
   elif k=='cap':
    q=mix(base,hi,.50) if .17<u+.2*v<.46 else mix(base,lo,.54) if .54<u+.18*v<.82 else mid
    if vert and v>.83:q=mix(q,lo,.32)
    if w>=7 and h>=6 and (x+2*y+phase)%11==0:a+=2
   elif k=='cuff':
    q=mix(base,hi,.50) if .19<u<.44 else mix(base,lo,.30) if v>.75 else base
    if h>=4 and vert and y==h-2 and (x+phase)%7<2:q=mix(base,lo,.45)
   elif k=='shoe':
    q=mix(base,hi,.55) if f in ('north','up') and .08<u<.55 and .10<v<.60 else mix(base,lo,.62) if vert and v>.75 else mid
    if f in ('east','west') and w>=8 and h>=3 and .12<u<.72 and .22<v+.17*u<.64:q=mix(base,hi,.43)
    # ONE curved diagonal vamp seam from inside base to outside toe; a few worn saddle stitches, no decorative straps.
    if ('toe cap' in n or 'shoe upper' in n) and (f in ('north','up')) and w>=7:
     t=(u if left else 1-u); edge=round((.20+.50*t+.13*t*t)*(h-1));
     if .10<t<.90 and y==edge:q=mix(base,lo,.9)
     if .13<t<.83 and y==edge-1 and x%4 in (0,1):q=mix(hi,base,.20)
   elif k=='gaiter':
    q=mix(base,hi,.41) if .19<u<.39 else mix(base,lo,.32) if u>.73 else base
    if vert and h>=6 and w>=6 and .5<u<.73 and .42<v+.32*u<.58:q=mix(q,lo,.36)
   elif k=='sole':
    q=mix(base,hi,.27) if vert and v<.32 else mix(base,lo,.64) if vert and v>.49 else mid
    if f=='down':q=mix(lo,base,.24) if (x//3+y//2)%3==0 else lo
    if 'heel welt' in n and f in ('east','west') and .1<u<.5 and v<.36:q=mix(mid,hi,.47)
   elif k=='fastening':q=mix(base,hi,.40) if f=='up' else mix(base,lo,.18)
   elif k=='hair':
    z=u+.29*v*v; q=mix(base,hi,.57) if .22<z% .47<.36 else mix(base,lo,.65) if z%.47<.11 else mid
   px[x,y]=sh(q,a+o)
 return im

def run(shape,ref,out):
 shape,ref,out=map(Path,(shape,ref,out));out.mkdir(parents=True,exist_ok=True);data=json.loads(shape.read_bytes());old=json.loads((ref/'shape-uv.json').read_bytes());d0={p['n']:p for p in old['B']};im0=Image.open(ref/'mara-r2-atlas.png').convert('RGB');seq=[];classes=Counter()
 for e in data['B']:
  oldp=d0.get(e['n']);k=category(e,bool(oldp));classes[k or 'R2_or_new_jaw']+=1;use=oldp
  if not use:
   opt=[p for p in old['B'] if p['m']==e['m']]; use=min(opt,key=lambda p:(0 if p.get('sp')==e.get('sp') else 6)+sum(abs(a-b) for a,b in zip(p['s'],e['s']))) if opt else None
  for f,(i,j) in zip(F,AX):
   if oldp and all(abs(a-b)<.001 for a,b in zip(oldp['s'],e['s'])): a,b,c,d=oldp['uv'][f];w,h=c-a,d-b
   else: density=4.2 if e['m'] in ('hair','hair_short','reed','flower') else 3.2;w,h=max(3,round(e['s'][i]*density)),max(3,round(e['s'][j]*density))
   if oldp and e.get('sp')=='face':a,b,c,d=oldp['uv'][f];w,h=c-a,d-b
   if e['n'] in ('weathered cheeks','lower jaw and chin') and f in F[:4]:
    op=d0['weathered cheeks'];a,b,c,d=op['uv'][f];src=im0.crop((a,b,c,d));sw,sh0=src.size;oldtop=op['c'][1]+op['s'][1]/2
    sy0=max(0,round((oldtop-e['c'][1]-e['s'][1]/2)*sh0/op['s'][1]));sy1=min(sh0,round((oldtop-e['c'][1]+e['s'][1]/2)*sh0/op['s'][1]));side=max(0,round((1-e['s'][0]/op['s'][0])*sw/2));tile=src.crop((side,sy0,sw-side,max(sy0+1,sy1))).resize((w,h),Image.Resampling.NEAREST)
   elif e.get('sp')=='face' and f=='up':
    # The covered scalp is under the slouched felt collar, not a second exposed peach plane.
    # Matches the dark non-decorative lining at grazing angles; side/portrait pixels unaffected.
    tile=Image.new('RGB',(w,h),rgb('50454F'))
   elif e.get('sp')=='jaw':tile=im0.crop(d0['weathered cheeks']['uv']['down']).resize((w,h),Image.Resampling.NEAREST)
   elif k is None:
    if not use:raise ValueError((e['n'],e['m']))
    tile=im0.crop(use['uv'][f]).resize((w,h),Image.Resampling.NEAREST)
   else:tile=paint(k,e,f,w,h)
   seq.append((e,f,tile))
 seq.sort(key=lambda t:(-t[2].height,-t[2].width));places=[];x=y=row=0;W=512
 for _,_,im in seq:
  w,h=im.size
  if x+w+3>W:x=0;y+=row;row=0
  places.append((x+1,y+1));x+=w+3;row=max(row,h+3)
 H=max(256,2**math.ceil(math.log2(y+row)));atlas=Image.new('RGB',(W,H),'#302C2C');d=ImageDraw.Draw(atlas);ident=protected=0; used=set()
 for (e,f,im),(x,y) in zip(seq,places):
  w,h=im.size;atlas.paste(im,(x,y));
  for sx,sy,ex,ey,l,t in ((0,0,1,h,x-1,y),(w-1,0,w,h,x+w,y),(0,0,w,1,x,y-1),(0,h-1,w,h,x,y+h)):atlas.paste(im.crop((sx,sy,ex,ey)),(l,t))
  for u,v,ii,jj in ((x-1,y-1,0,0),(x+w,y-1,w-1,0),(x-1,y+h,0,h-1),(x+w,y+h,w-1,h-1)):d.point((u,v),im.getpixel((ii,jj)))
  e.setdefault('uv',{})[f]=[x,y,x+w,y+h]; rect={(i,j) for i in range(x-1,x+w+1) for j in range(y-1,y+h+1)};assert used.isdisjoint(rect);used.update(rect)
  if e['n'] in d0:
   refim=im0.crop(d0[e['n']]['uv'][f]);same=refim.size==im.size and ImageChops.difference(refim,im).getbbox() is None;ident+=int(same)
   if 'brush' in e['b'] or e['m'] in ('flower','leaf') or 'yew' in e['n']:assert same or refim.size!=im.size;protected+=int(same)
 atlas.save(out/'mara-r3-atlas.png',optimize=True);(out/'shape-uv.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
 res={'geometry_sha256':sha(shape),'r2_atlas_sha256':sha(ref/'mara-r2-atlas.png'),'atlas_sha256':sha(out/'mara-r3-atlas.png'),'uv_sha256':sha(out/'shape-uv.json'),'size':list(atlas.size),'elements':len(data['B']),'independent_face_islands':len(seq),'nonoverlap_includes_gutters':True,'exact_unchanged_R2_faces':ident,'exact_unchanged_tool_flower_yew_faces':protected,'finishes':dict(classes),'status':'SOURCE_READY_NOT_GAME_ACCEPTANCE'};(out/'material-receipt.json').write_text(json.dumps(res,indent=2));print(json.dumps(res))
if __name__=='__main__':run(*sys.argv[1:])
