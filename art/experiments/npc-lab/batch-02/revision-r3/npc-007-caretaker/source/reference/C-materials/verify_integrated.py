"""Mara material acceptance. Do not mark Minecraft passed without native visual evidence.
python verify_integrated.py shape.json material_out exported.bbmodel [native-pose.json]
"""
from pathlib import Path
import sys,json,hashlib,base64,io
from PIL import Image
shape,out,bb=map(Path,sys.argv[1:4]);a=json.loads(shape.read_bytes());b=json.loads((out/'shape-uv.json').read_bytes());e=json.loads(bb.read_bytes());raw=(out/'mara-r3-atlas.png').read_bytes();pix=Image.open(io.BytesIO(raw));t=e['textures'];assert len(t)==1 and raw==base64.b64decode(t[0]['source'].split(',')[1]);assert a['N']==b['N'] and len(a['B'])==len(b['B'])==len(e['elements']); assert [e['resolution']['width'],e['resolution']['height']]==list(pix.size);n=0;occ=set();
for src,box,el in zip(a['B'],b['B'],e['elements']):
 assert {k:v for k,v in src.items() if k!='uv'}=={k:v for k,v in box.items() if k!='uv'}; assert box['n']==el['name']
 for f,(x,y,X,Y) in box['uv'].items():
  x0,y0,x1,y1=el['faces'][f]['uv'];assert [min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1)]==[x,y,X,Y];assert x>0 and y>0 and X<pix.width and Y<pix.height
  for i in range(x-1,X+1):
   for j in range(y-1,Y+1):
    z=(i,j);assert z not in occ;occ.add(z)
    if i<x or j<y or i>=X or j>=Y:assert pix.getpixel(z)==pix.getpixel((min(X-1,max(x,i)),min(Y-1,max(y,j))))
  n+=1
assert n==len(a['B'])*6
res={'R3_source_geometry_equals_painted_geometry':True,'exported_bbmodel_shape_and_face_uvs_match':True,'n_face_islands':n,'no_overlap_including_edge_extrusion':True,'all_padded_pixels_equal_nearest_edge':True,'embedded_atlas_sha256':hashlib.sha256(raw).hexdigest(),'bbmodel_sha256':hashlib.sha256(bb.read_bytes()).hexdigest(),'game_visual_acceptance':False};print(json.dumps(res));(out/'bb-material-validation.json').write_text(json.dumps(res,indent=2))
