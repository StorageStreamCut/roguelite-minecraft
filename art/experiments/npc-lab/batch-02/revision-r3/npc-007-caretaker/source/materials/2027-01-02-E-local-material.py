"""Mara R3 E: preserve C geometry/atlas+approved D toe correction. Two inner cores and right sleeve down-face only.
Usage: python this.py E-shape.json fresh-output-dir
"""
import copy,hashlib,io,json,sys,zipfile,statistics
from pathlib import Path
from PIL import Image,ImageChops
ROOT=Path(__file__).parent.parent
MAT=ROOT/'007-materials'/'materials-be8d3a78207f.zip'
GEO=ROOT/'007-geometry'/'geometry-b4ea5ef71090.zip'
D_MAT=ROOT/'007-materials'/'D-recovery-20270102'
sha=lambda b:hashlib.sha256(b).hexdigest()
F=('north','south','east','west','up','down')
AX=((0,1),(0,1),(2,1),(2,1),(0,2),(0,2))
shape_path=Path(sys.argv[1]);out=Path(sys.argv[2])
assert not out.exists(),str(out)
with zipfile.ZipFile(MAT) as m,zipfile.ZipFile(GEO) as g:
    cshape_raw=g.read('C/shape.json')
    cuv_raw=m.read('C/shape-uv.json')
    catlas_raw=m.read('C/mara-r3-atlas.png')
    painter_raw=m.read('paint_mara_r3.py')
    old_receipt=json.loads(m.read('C/material-receipt.json'))
assert sha(cshape_raw)==old_receipt['geometry_sha256']
assert sha(cuv_raw)==old_receipt['uv_sha256']
assert sha(catlas_raw)==old_receipt['atlas_sha256']
D_raw=(D_MAT/'mara-r3-atlas.png').read_bytes()
assert sha(D_raw)=='18392d93b945427971dc38ab3788424d5cef5fea632f88ee5f607a701567d151'
D_U=json.loads((D_MAT/'shape-uv.json').read_bytes())
E_raw=shape_path.read_bytes()
C=json.loads(cshape_raw);U=json.loads(cuv_raw);E=json.loads(E_raw)
assert C['N']==U['N']==E['N'] and len(C['B'])==len(U['B'])==172
strip=lambda b:{k:v for k,v in b.items() if k!='uv'}
c={e['n']:strip(e) for e in C['B']}
u={e['n']:e for e in U['B']}
e={g['n']:strip(g) for g in E['B']}
d={g['n']:g for g in D_U['B']}
assert len(e)==len(E['B'])==174 and all(e[n]==c[n]==strip(u[n]) for n in c)
assert [strip(g) for g in E['B'][:172]]==[strip(g) for g in C['B']]
added=[n for n in e if n not in c]
assert set(added)=={'elbow inset core r','elbow inset core l'},added
assert all(e[n]['b'].startswith('lower_') and e[n]['m']=='coat' and e[n]['sp']=='sleeve' for n in added)
# Load only reviewed original local painter, from frozen C archive.
ns={'__name__':'mara_local_painter'}
exec(compile(painter_raw,'paint_mara_r3.py','exec'),ns)
paint=ns['paint']
orig=Image.open(io.BytesIO(catlas_raw)).convert('RGB');D_img=Image.open(io.BytesIO(D_raw)).convert('RGB');atlas=orig.copy();W,H=orig.size
assert D_img.size==(W,H)==(512,256)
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
# Preserve every C UV, including shoulder and both sleeve geometries.
for g in E['B']:
    n=g['n']
    if n in u:g['uv']=copy.deepcopy(u[n]['uv'])
    else:
        g['uv']={}
        for f,(i,j) in zip(F,AX):
            w,h=max(3,round(g['s'][i]*3.2)),max(3,round(g['s'][j]*3.2))
            v=free(w,h);g['uv'][f]=v;paste(v,paint('smock',g,f,w,h))
toe_set={(n,f) for n in ('shoe_r toe cap','shoe_l toe cap') for f in ('north','up')}
for n,f in sorted(toe_set):
    v=u[n]['uv'][f];assert v==d[n]['uv'][f]
    tile=D_img.crop(tuple(v));assert ImageChops.difference(orig.crop(tuple(v)),tile).getbbox() is not None
    paste(v,tile)
    assert all(atlas.getpixel(z)==D_img.getpixel(z) for z in rect(*v))
# Ray-tested right sleeve bottom only. Same hue/grain, bounded gain and no new hue.
# C real game frame 221 underside RGB median 26/32/36, adjacent gusset 44/56/62; frame 230 24/31/34, adjacent gusset 44/56/62.
# C source UV median 62/78/87; 1.55 gain conservatively approaches lower cloth without matching the bright top-facing cloth.
tone=('upper_r sleeve','down');v=u[tone[0]]['uv'][tone[1]]
assert v==[205,124,213,133],v
before=orig.crop(tuple(v))
after=before.point([min(255,round(x*1.55)) for x in range(256)]*3)
paste(v,after)
median=lambda img:[round(statistics.median(ch)) for ch in zip(*list(img.getdata()))]
tone_info={'name':tone[0],'face':tone[1],'uv':v,'gain':1.55,'C_RGB_median':median(before),'E_RGB_median':median(after),'C_rendered_f221_down_RGB_median':[26,32,36],'C_rendered_f230_down_RGB_median':[24,31,34],'adjacent_gusset_RGB':[44,56,62],'source_frames_are_native':True,'E_rendered_result':'UNVERIFIED'}
# Native evidence is the final tone test. This is intentionally a one-face source correction.
modified=toe_set|{tone};checked=0;prior_same=0;protected=0
for g in E['B']:
    n=g['n'];assert strip(g)==e[n] and set(g['uv'])==set(F)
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
            if 'brush' in g['b'] or g['m'] in ('flower','leaf') or 'yew' in n:
                assert same;protected+=1
assert checked==1032 and prior_same==1027 and protected==168
diff=Image.new('L',(W,H),0);nchanged=0
for y in range(H):
    for x in range(W):
        if orig.getpixel((x,y))!=atlas.getpixel((x,y)):
            assert (x,y) in allowed
            diff.putpixel((x,y),255);nchanged+=1
assert nchanged>0
out.mkdir(parents=True,exist_ok=False)
atlas.save(out/'mara-r3-atlas.png',optimize=True)
diff.save(out/'atlas-diff.png')
raw_uv=json.dumps(E,ensure_ascii=False,separators=(',',':')).encode('utf-8')
(out/'shape-uv.json').write_bytes(raw_uv)
(out/'shape.json').write_bytes(E_raw)
r={'status':'SOURCE_READY_NOT_GAME_ACCEPTANCE','revision':'E-local-material','C_geometry_sha256':sha(cshape_raw),'C_uv_sha256':sha(cuv_raw),'C_atlas_sha256':sha(catlas_raw),'D_toe_source_atlas_sha256':sha(D_raw),'E_geometry_sha256':sha(E_raw),'E_uv_sha256':sha(raw_uv),'E_atlas_sha256':sha((out/'mara-r3-atlas.png').read_bytes()),'diff_map_sha256':sha((out/'atlas-diff.png').read_bytes()),'painter_sha256':sha(painter_raw),'adapter_sha256':sha(Path(__file__).read_bytes()),'elements':len(E['B']),'independent_face_islands':len(E['B'])*6,'all_C_geometry_unchanged':True,'added_geometry':added,'preserved_original_uv':checked,'original_face_pixels_identical':prior_same,'protected_r2_face_pixels_identical':protected,'D_toe_exact':sorted([list(x) for x in toe_set]),'right_sleeve_underside_tone':tone_info,'changed_atlas_pixels':nchanged,'allowed_pixel_area':len(allowed),'outside_allowed_pixels_unchanged':True,'nonoverlap_includes_gutters':True,'nearest_edge_gutters':True,'sole_shoe_upper_side_faces_unchanged':True}
(out/'material-receipt.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
print(json.dumps(r))
