from pathlib import Path
import ast
D=Path(__file__).resolve().parent
p=D/'capture-candidate-A/audit_native_target.py';s=p.read_text('utf8')
fragment=" t=np.array([float(f['source_sec']) for f in fs]);gaps=np.diff(t);assert np.all(gaps>0)"
assert s.count(fragment)==1
s=s.replace(fragment,""" raw=[]
 for f in fs:
  png=e/(f['frame'].zfill(5)+'.png')
  with Image.open(png) as im:im.verify()
  raw.append({'name':png.name,'sha256':sha(png),'sourceSec':float(f['source_sec'])})
 assert len(pose['landmarks'])==649
 for f in fs:
  assert all(np.isfinite(float(f[k+'_'+axis])) for k in pose['landmarks'] for axis in 'xyz')
"""+fragment)
s=s.replace(" # Only full native timed takes", " d['numberedRawPNGs']=raw;d['all649MarkRowsFinite']=True\n # Only full native timed takes")
ast.parse(s);p.write_text(s,'utf8')

