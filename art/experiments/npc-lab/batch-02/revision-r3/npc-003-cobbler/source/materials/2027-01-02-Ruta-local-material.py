"""Ruta R3 local material adapter. Original 798 UVs retained; two knee DOWN tones plus approved inner ankle inserts only.
Run: python this.py candidate-shape.json fresh-output-dir
"""
import copy,hashlib,io,json,sys,statistics
from pathlib import Path
from PIL import Image,ImageChops
R2=Path(r'D:\LastCitadel-NPC-Lab\art\experiments\npc-lab\batch-02\revision-r2\npc-003-cobbler')
sha=lambda b:hashlib.sha256(b).hexdigest()
F=('north','south','east','west','up','down')
AX=((0,1),(0,1),(2,1),(2,1),(0,2),(0,2))
shape_path=Path(sys.argv[1]);out=Path(sys.argv[2])
assert not out.exists(),str(out)
uv_raw=(R2/'inputs/shape-uv.json').read_bytes()
atlas_raw=(R2/'inputs/ruta-r2-atlas.png').read_bytes()
painter_raw=(R2/'source/materials/paint_ruta.py').read_bytes()
assert sha(uv_raw)=='9f512864872ee8e7f192717380725dd599b764b47ceb7eea3726314a151146f4'
assert sha(atlas_raw)=='04f864e73bd3a53d2c8acf4af6174c62a57dbe5bf2e4e1b94e46d453ea7cff8f'
assert sha(painter_raw.replace(b'\r\n',b'\n'))=='6cd693d6b95f44b83e1271806e584bbfed8069150630e819ca898ebeea9ec6fc'
candidate_raw=shape_path.read_bytes()
U=json.loads(uv_raw);C=json.loads(candidate_raw)
assert U['N']==C['N'] and len(U['N'])==25 and len(U['B'])==133
strip=lambda g:{k:v for k,v in g.items() if k!='uv'}
u={g['n']:g for g in U['B']}
c={g['n']:strip(g) for g in C['B']}
assert len(c)==len(C['B']) and set(u)<=set(c)
changed=[n for n in u if strip(u[n])!=c[n]]
added=[n for n in c if n not in u]
assert sha(candidate_raw)=='fa0ca5fa95bb45702ca96003d0f779e3396d7fec893c21238f41fe1f725ec07a'
assert len(C['B'])==135 and not changed and set(added)=={'ankle inset r','ankle inset l'},(changed,added)
assert [strip(g) for g in C['B'][:133]]==[strip(g) for g in U['B']]
for side,x in (('r',-2.12),('l',2.12)):
    n='ankle inset '+side
    assert c[n]=={'n':n,'b':'shoe_'+side,'c':[x,1.8,0],'s':[2.4,1.8,2.5],'m':'boot','r':[0,0,0],'sp':None}
ns={'__name__':'ruta_frozen_material'}
exec(compile(painter_raw,'paint_ruta.py','exec'),ns)
paint=ns['paint']
orig=Image.open(io.BytesIO(atlas_raw)).convert('RGB');atlas=orig.copy();W,H=orig.size
assert (W,H)==(512,256)
portraits=[g for g in U['B'] if g.get('sp')=='face']
assert len(portraits)==1
portrait=orig.crop(tuple(portraits[0]['uv']['north']))
occ=[0]*H;allowed=set()
def rect(x,y,X,Y):
    assert 0<x<X<W and 0<y<Y<H
    return {(i,j) for i in range(x-1,X+1) for j in range(y-1,Y+1)}
def place(r):
    for x,y in r:
        assert not occ[y] & (1<<x),'overlap'
        occ[y]|=1<<x
for g in U['B']:
    assert set(g['uv'])==set(F)
    for v in g['uv'].values():place(rect(*v))
def free(w,h):
    mask0=(1<<(w+2))-1
    for y in range(1,H-h):
        for x in range(1,W-w):
            mask=mask0<<(x-1)
            if all(not(occ[j]&mask) for j in range(y-1,y+h+1)):
                v=[x,y,x+w,y+h];place(rect(*v));return v
    raise RuntimeError(('no free atlas island',w,h))
def paste(v,tile):
    x,y,X,Y=v
    assert (X-x,Y-y)==tile.size
    r=rect(*v);allowed.update(r)
    for i,j in r:atlas.putpixel((i,j),tile.getpixel((min(X-1,max(x,i))-x,min(Y-1,max(y,j))-y)))
for g in C['B']:
    n=g['n']
    if n in u:g['uv']=copy.deepcopy(u[n]['uv'])
    else:
        assert g['m'] in ('boot','hose','boottrim') and g['b'].startswith(('shin_','shoe_'))
        g['uv']={}
        for f,(i,j) in zip(F,AX):
            w,h=max(3,round(g['s'][i]*3.15)),max(3,round(g['s'][j]*3.15))
            v=free(w,h);g['uv'][f]=v;paste(v,paint(g,f,w,h,portrait))
# Exact two knee smock underside islands only; same hue and textured grain.
tones={'knee r':[246,64,257,75],'knee l':[1,79,12,90]}
med=lambda img:[round(statistics.median(ch)) for ch in zip(*list(img.getdata()))]
tone_info=[]
for n,v in tones.items():
    assert u[n]['uv']['down']==v and u[n]['m']=='smock'
    before=orig.crop(tuple(v));after=before.point([min(255,round(x*1.65)) for x in range(256)]*3);paste(v,after)
    tone_info.append({'name':n,'face':'down','uv':v,'gain':1.65,'R2_RGB_median':med(before),'R3_RGB_median':med(after),'R2_native_under_med_range':[[23,28],[29,34],[32,37]],'R2_native_front_med_range':[[63,67],[78,82],[87,91]],'R3_native_observation':'UNVERIFIED'})
modified={(n,'down') for n in tones};checked=0;prior_same=0;protected=0
for g in C['B']:
    n=g['n'];assert strip(g)==c[n] and set(g['uv'])==set(F)
    for f,v in g['uv'].items():
        x,y,X,Y=v
        for i,j in rect(*v):
            assert atlas.getpixel((i,j))==atlas.getpixel((min(X-1,max(x,i)),min(Y-1,max(y,j))))
        if n in u:
            assert v==u[n]['uv'][f]
            same=ImageChops.difference(orig.crop(tuple(v)),atlas.crop(tuple(v))).getbbox() is None
            if (n,f) not in modified:assert same,(n,f)
            else:assert not same
            prior_same+=int(same);checked+=1
            if g['b'] in ('shoe_last','wax_dauber','awl_sheath','shoe_r','shoe_l','headwear','head','face','hair','belt_pocket'):
                assert same;protected+=1
assert checked==798 and prior_same==796
diff=Image.new('L',(W,H),0);nchanged=0
for y in range(H):
    for x in range(W):
        if orig.getpixel((x,y))!=atlas.getpixel((x,y)):
            assert (x,y) in allowed
            diff.putpixel((x,y),255);nchanged+=1
assert nchanged>0
out.mkdir(parents=True,exist_ok=False)
atlas.save(out/'ruta-r3-atlas.png',optimize=True)
diff.save(out/'atlas-diff.png')
raw_uv=json.dumps(C,ensure_ascii=False,separators=(',',':')).encode('utf-8')
(out/'shape-uv.json').write_bytes(raw_uv)
(out/'shape.json').write_bytes(candidate_raw)
r={'status':'SOURCE_READY_NOT_GAME_ACCEPTANCE','revision':'Ruta-R3-local-material','R2_uv_sha256':sha(uv_raw),'R2_atlas_sha256':sha(atlas_raw),'R3_geometry_sha256':sha(candidate_raw),'R3_uv_sha256':sha(raw_uv),'R3_atlas_sha256':sha((out/'ruta-r3-atlas.png').read_bytes()),'diff_map_sha256':sha((out/'atlas-diff.png').read_bytes()),'painter_sha256':sha(painter_raw),'adapter_sha256':sha(Path(__file__).read_bytes()),'elements':len(C['B']),'independent_face_islands':len(C['B'])*6,'changed_geometry':changed,'added_geometry':added,'preserved_original_uv':checked,'original_face_pixels_identical':prior_same,'protected_original_face_pixels_identical':protected,'knee_down_only_tone':tone_info,'changed_atlas_pixels':nchanged,'allowed_pixel_area':len(allowed),'outside_allowed_pixels_unchanged':True,'nonoverlap_includes_gutters':True,'nearest_edge_gutters':True,'portraits_and_props_unchanged':True}
(out/'material-receipt.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
print(json.dumps(r))
