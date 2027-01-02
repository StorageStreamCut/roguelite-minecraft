from pathlib import Path
import json,hashlib,copy,types
from PIL import Image,ImageChops
r=Path('.')
r2=Path('D:/LastCitadel-NPC-Lab/art/experiments/npc-lab/batch-02/revision-r2/npc-005-glassblower')
g=r/'scratch/vesna-R3-recovery-20270102/geometry/vesna-R3-A-shape.json'
stage=r/'checkpoints/005-materials/Vesna-R3-A-material-recovery-20270102'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
expected='e2e0d8721ab6ce53ac3915cf8f4b18f31cd4a55c68ae932a7ea3d25bb73128d8'
assert sha(g)==expected and not stage.exists()
u=r2/'inputs/shape-uv.json'; a=r2/'inputs/vesna-r2-atlas.png'; painter=r2/'source/materials/paint_vesna.py'
assert sha(u)=='be323107087b9d172680a98046603990f441d0830163702ee8fb16f11bfcb5ff' and sha(a)=='06d46f404a66f84a57bdbe9e617b95a5a9537e65b6dd6aca29d3d51d3d7841bd'
assert sha(painter)=='0c1c2f4b62158fd31fc9a3509d2a006f603c2ecf1a53f42f317aa14963e20e00'
old=json.loads(u.read_text()); geom=json.loads(g.read_text());assert geom['N']==old['N'] and len(geom['N'])==20
src={b['n']:b for b in old['B']}; new={b['n']:b for b in geom['B']}
assert len(src)==len(old['B'])==155 and len(new)==len(geom['B'])==157 and set(src)<=set(new)
oldshape={b['n']:{k:v for k,v in b.items() if k!='uv'} for b in old['B']}
changes=[n for n in src if oldshape[n]!=new[n]]; adds=[n for n in new if n not in src]
assert set(changes)=={'upper_r rolled_work_sleeve','upper_r rolled_linen_cuff','upper_r seam_on_cuff','rolled_work_sleeve','rolled_linen_cuff','seam_on_cuff'}
assert set(adds)=={'elbow inner bridge r','elbow inner bridge l'}
assert all({k:v for k,v in oldshape[n].items() if k not in ('c','s')}=={k:v for k,v in new[n].items() if k not in ('c','s')} for n in changes)
for n in adds: assert new[n]['m']=='linen' and new[n]['sp']=='inner_cuff'
im=Image.open(a).convert('RGB');atlas=im.copy();assert im.size==(512,256)
allowed=set();occ=set()
for b in old['B']:
 for l,t,R,B in b['uv'].values():
  assert 0<l<R<512 and 0<t<B<256
  for x in range(l-1,R+1):
   for y in range(t-1,B+1):
    assert (x,y) not in occ
    occ.add((x,y))
assert max(y for x,y in occ)==237
mod=types.ModuleType('vesna_r2_painter');exec(compile(painter.read_text(encoding='utf-8'),str(painter),'exec'),mod.__dict__)
out=copy.deepcopy(geom);x=1;y=240;inserted=[]
for b in out['B']:
 n=b['n']
 if n in src: b['uv']=copy.deepcopy(src[n]['uv']);continue
 b['uv']={}
 for f,(i,j) in zip(('north','south','east','west','up','down'),((0,1),(0,1),(2,1),(2,1),(0,2),(0,2))):
  w,h=max(3,round(b['s'][i]*3.2)),max(3,round(b['s'][j]*3.2))
  tile=mod.paint(b,f,w,h,{})
  assert x+w<512 and y+h<256
  for dx in range(-1,w+1):
   for dy in range(-1,h+1):
    pt=(x+dx,y+dy);assert pt not in occ;allowed.add(pt);occ.add(pt)
    atlas.putpixel(pt,tile.getpixel((max(0,min(w-1,dx)),max(0,min(h-1,dy)))))
  b['uv'][f]=[x,y,x+w,y+h];inserted.append({'part':n,'face':f,'rect':b['uv'][f],'material':b['m']});x+=w+3
assert {b['n']:{k:v for k,v in b.items() if k!='uv'} for b in out['B']}==new
assert all(src[b['n']]['uv']==b['uv'] for b in out['B'] if b['n'] in src)
assert sum(len(b['uv']) for b in out['B'])==942 and len(inserted)==12
diff=Image.new('RGB',im.size,(0,0,0)); observed=set()
for y in range(256):
 for x in range(512):
  if im.getpixel((x,y))!=atlas.getpixel((x,y)):
   observed.add((x,y));diff.putpixel((x,y),(255,255,255))
assert observed==allowed and all(y>=239 for x,y in observed)
for b in out['B']:
 for l,t,R,B in b['uv'].values():
  for x in range(l-1,R+1):
   for y in range(t-1,B+1):
    assert atlas.getpixel((x,y))==atlas.getpixel((max(l,min(R-1,x)),max(t,min(B-1,y))))
stage.mkdir(parents=True)
(stage/'shape.json').write_bytes(g.read_bytes())
(stage/'shape-uv.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8',newline='\n')
atlas.save(stage/'vesna-r3-atlas.png',optimize=True);diff.save(stage/'atlas-diff.png',optimize=True)
rec={'scope':'R3 derived local material staging; source audit only, not game PASS','geometrySHA256':expected,'previousUVSHA256':sha(u),'previousAtlasSHA256':sha(a),'painterSHA256':sha(painter),'shapeUVSHA256':sha(stage/'shape-uv.json'),'atlasSHA256':sha(stage/'vesna-r3-atlas.png'),'diffMaskSHA256':sha(stage/'atlas-diff.png'),'oldUVFacesUnchanged':930,'changedOldFaceCount':0,'allOldPixelsAndGuttersIdentical':True,'allUnrelatedPixelsIdentical':True,'gutterCheck':True,'geometryChangedParts':changes,'newParts':adds,'newFaces':inserted,'totalChangedPixels':len(observed),'allowedPixels':len(allowed),'parts':len(out['B']),'joints':len(out['N'])}
(stage/'material-receipt.json').write_text(json.dumps(rec,indent=2),encoding='utf-8',newline='\n')
for p in stage.iterdir():print(p.name,sha(p))
print(json.dumps(rec,indent=2))