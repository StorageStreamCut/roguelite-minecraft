from pathlib import Path
import json,hashlib,copy,io,sys,ast,types,collections
from PIL import Image,ImageChops
# Fresh, derived R3 stage. Original R2 tree and every other candidate stay read-only.
r=Path('.')
r2=Path('D:/LastCitadel-NPC-Lab/art/experiments/npc-lab/batch-02/revision-r2/npc-004-apothecary')
g=Path(sys.argv[1]); expected=sys.argv[2]; stage=Path(sys.argv[3])
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(g)==expected
assert not stage.exists()
u=r2/'inputs/shape-uv.json'; a=r2/'inputs/marek-r2-atlas.png'; painter=r2/'source/materials/paint_marek.py'
assert sha(u)=='9ff90de11611c931973960acfff64636bf5cc91075f0d86b5b19494fd909a1f4' and sha(a)=='ba069e764eff9237bc80488b2b93ed9420ce9356ae421b25d51f4359765fc6aa'
assert sha(painter)=='663e16683529c589a5e82e1a67a33dc5fb4fcc426d55c62b73f0a9fd862b6647'
old=json.loads(u.read_text()); geom=json.loads(g.read_text()); assert geom['N']==old['N']
assert len(old['B'])==169 and len({b['n'] for b in old['B']})==169
src={b['n']:b for b in old['B']}; new={b['n']:b for b in geom['B']}
assert len(new)==len(geom['B']) and set(src)<=set(new)
old_shape={b['n']:{k:v for k,v in b.items() if k!='uv'} for b in old['B']}
changes=[n for n in src if old_shape[n]!=new[n]]; adds=[n for n in new if n not in src]
assert all(new[n]['m']==src[n]['m'] and new[n]['b']==src[n]['b'] and new[n].get('sp')==src[n].get('sp') for n in changes)
print('geometry changes',changes, 'new',adds)
assert set(changes)==set(filter(None,sys.argv[4].split('|'))) and set(adds)==set(filter(None,sys.argv[5].split('|')))
im=Image.open(a).convert('RGB'); atlas=im.copy(); assert atlas.size==(512,256)
allowed=set(); occ=set(); old_rects=0
for b in old['B']:
 for f,(l,t,R,B) in b['uv'].items():
  assert 0<l<R<512 and 0<t<B<256
  for x in range(l-1,R+1):
   for y in range(t-1,B+1):
    assert (x,y) not in occ
    occ.add((x,y))
  old_rects+=1
assert old_rects==1014
assert src['painted face']['uv']['up']==[127,1,157,28] and src['hair cap']['uv']['up']==[293,34,312,52]
old_colors=[]; new_colors=[]
for x in range(127,157):
 grain=im.getpixel((293+min(18,((x-127)*19)//30),51)); col=tuple(round(c*.42) for c in grain)
 old_colors.append(im.getpixel((x,27))); new_colors.append(col); atlas.putpixel((x,27),col)
for x in range(126,158):
 for y in (27,28):
  atlas.putpixel((x,y),atlas.getpixel((max(127,min(156,x)),27))); allowed.add((x,y))
assert len(allowed)==64
# Reuse original material function in-memory without invoking its original repacker/main.
mod=types.ModuleType('marek_r2_painter'); exec(compile(painter.read_text(encoding='utf-8'),str(painter),'exec'),mod.__dict__)
out=copy.deepcopy(geom); x=1;y=201; inserted=[]
for b in out['B']:
 n=b['n']
 if n in src: b['uv']=copy.deepcopy(src[n]['uv']); continue
 assert b['m'] in ('shoe','edge','sole','under','hem','tunic','cloth','cloak')
 b['uv']={}
 for f,(i,j) in zip(('north','south','east','west','up','down'),((0,1),(0,1),(2,1),(2,1),(0,2),(0,2))):
  w,h=max(3,round(b['s'][i]*3)),max(3,round(b['s'][j]*3))
  tile=mod.grain(n.lower(),f,w,h,{},b)
  if x+w>=512: raise AssertionError('free strip overflow')
  assert y+h<256
  for dx in range(-1,w+1):
   for dy in range(-1,h+1):
    pt=(x+dx,y+dy); assert pt not in occ and pt not in allowed
    allowed.add(pt); occ.add(pt); atlas.putpixel(pt,tile.getpixel((max(0,min(w-1,dx)),max(0,min(h-1,dy)))))
  b['uv'][f]=[x,y,x+w,y+h]; inserted.append({'part':n,'face':f,'rect':b['uv'][f],'material':b['m']});x+=w+3
assert {b['n']:{k:v for k,v in b.items() if k!='uv'} for b in out['B']}==new
assert all(src[b['n']]['uv']==b['uv'] for b in out['B'] if b['n'] in src)
diff=Image.new('RGB',im.size,(0,0,0)); observed=set()
for y in range(256):
 for x in range(512):
  if im.getpixel((x,y))!=atlas.getpixel((x,y)):
   observed.add((x,y)); diff.putpixel((x,y),(255,255,255))
assert observed<=allowed and all((x,y) in observed for x in range(126,158) for y in (27,28))
for b in out['B']:
 for l,t,R,B in b['uv'].values():
  for x in range(l-1,R+1):
   for y in range(t-1,B+1):
    assert atlas.getpixel((x,y))==atlas.getpixel((max(l,min(R-1,x)),max(t,min(B-1,y))))
stage.mkdir(parents=True)
(stage/'shape.json').write_bytes(g.read_bytes())
(stage/'shape-uv.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8',newline='\n')
atlas.save(stage/'marek-r3-atlas.png',optimize=True);diff.save(stage/'atlas-diff.png',optimize=True)
med=lambda cols:[sorted(c[i] for c in cols)[len(cols)//2] for i in range(3)]
rec={'scope':'R3 derived local material staging; source audit only, not game PASS','geometrySHA256':expected,'previousUVSHA256':sha(u),'previousAtlasSHA256':sha(a),'painterSHA256':sha(painter),'shapeUVSHA256':sha(stage/'shape-uv.json'),'atlasSHA256':sha(stage/'marek-r3-atlas.png'),'diffMaskSHA256':sha(stage/'atlas-diff.png'),'oldUVFacesUnchanged':1014,'changedOldFaceCount':1,'hairRim':{'part':'painted face','face':'up','rect':[127,1,157,28],'exactChangedRow':27,'x':[127,156],'includingGutterPixels':64,'sourceHairCapFrontRow':51,'gain':.42,'oldMedian':med(old_colors),'newMedian':med(new_colors),'nativeAdjacentHairRGB':[[32,30,26],[36,32,29]]},'allUnrelatedPixelsIdentical':True,'allOldNonHairFacesIdentical':True,'gutterCheck':True,'geometryChangedParts':changes,'newParts':adds,'newFaces':inserted,'totalChangedPixels':len(observed),'allowedPixels':len(allowed),'parts':len(out['B']),'joints':len(out['N'])}
(stage/'material-receipt.json').write_text(json.dumps(rec,indent=2),encoding='utf-8',newline='\n')
for p in stage.iterdir(): print(p.name,sha(p))
print(json.dumps(rec,indent=2))