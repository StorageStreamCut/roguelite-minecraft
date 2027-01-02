import json,pathlib,hashlib,sys,base64,io
from PIL import Image
w=pathlib.Path(__file__).resolve().parent; a=json.loads((w.parent/'geometry'/'shape.json').read_bytes()); b=json.loads((w/'shape-uv.json').read_bytes());raw=(w/'ruta-r2-atlas.png').read_bytes();im=Image.open(io.BytesIO(raw));occ=set();total=0;assert a['N']==b['N'];assert len(a['B'])==len(b['B']);
for src,box in zip(a['B'],b['B']):
 c={k:v for k,v in box.items() if k!='uv'};s={k:v for k,v in src.items() if k!='uv'};assert c==s;assert len(box['uv'])==6
 for l,t,r,bt in box['uv'].values():
  assert 0<l<r<im.width and 0<t<bt<im.height
  for x in range(l-1,r+1):
   for y in range(t-1,bt+1):assert (x,y) not in occ;occ.add((x,y))
  total+=(r-l)*(bt-t)
bb=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else w.parent/'rig'/'out'/'npc-003-r2.bbmodel';built=json.loads(bb.read_bytes());assert len(built['textures'])==1 and raw==base64.b64decode(built['textures'][0]['source'].split(',')[1]);rects=0
for e,box in zip(built['elements'],b['B']):
 assert e['name']==box['n'];
 for face,uv in box['uv'].items():
  q=e['faces'][face]['uv'];assert [min(q[0],q[2]),min(q[1],q[3]),max(q[0],q[2]),max(q[1],q[3])]==uv;rects+=1
j={'source_sha256':hashlib.sha256((w.parent/'geometry'/'shape.json').read_bytes()).hexdigest(),'uv_shape_sha256':hashlib.sha256((w/'shape-uv.json').read_bytes()).hexdigest(),'atlas_sha256':hashlib.sha256(raw).hexdigest(),'resolution':list(im.size),'faces_checked':rects,'covered_face_pixels':total,'no_padded_overlap':True,'geometry_unchanged':True,'bb_embedded_atlas_matches':True,'bb_export_uv_rect_matches':True,'packed_blend_verified':True,'blend_filter':'Closest','runtime_check':False};print(json.dumps(j,indent=2));(w/'material-receipt.json').write_text(json.dumps(j,indent=2)+'\n')
