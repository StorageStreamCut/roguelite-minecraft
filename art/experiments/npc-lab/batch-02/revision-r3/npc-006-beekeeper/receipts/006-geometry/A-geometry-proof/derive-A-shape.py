import json,sys,hashlib,copy
from pathlib import Path
src=Path(sys.argv[1]);out=Path(sys.argv[2]);delta=Path(sys.argv[3])
raw=src.read_bytes();s=json.loads(raw);base=copy.deepcopy(s)
assert hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()=='ca749c20e31b0f9cbe5789cbedf5fa6e329d52fa6efd527d0b49e1db7e1d8189'
names={'waxed_sleeve_r','waxed_sleeve_l'};changes=[]
for m in s['B']:
 if m['n'] not in names:continue
 old=copy.deepcopy(m);assert m['c'][1:]==[15.45,.02] and m['s']==[2.62,3.68,2.73] and m['r']==[0,0,0]
 m['c'][1:]=[15.375,.11];m['s'][1:]=[3.53,2.55]
 assert abs((old['c'][1]-old['s'][1]/2)-(m['c'][1]-m['s'][1]/2))<1e-10
 assert abs((old['c'][2]+old['s'][2]/2)-(m['c'][2]+m['s'][2]/2))<1e-10
 changes.append({'name':m['n'],'before':old,'after':m})
assert len(changes)==2 and len(s['B'])==len(base['B'])==192 and s['N']==base['N'] and len(s['N'])==23
assert all(a==b for a,b in zip(s['B'],base['B']) if a['n'] not in names)
assert not out.exists() and not delta.exists()
out.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
sha=hashlib.sha256(out.read_bytes()).hexdigest()
report={'scope':'separate Ada R3 geometry candidate A, source only / native retake required','originalRawSHA256':hashlib.sha256(raw).hexdigest(),'originalNormalizedSHA256':hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest(),'candidateSHA256':sha,'unchangedParts':190,'unchangedJoints':23,'counts':{'B':192,'N':23},'changes':changes,'reason':'Native olive protruding wedge at right pump t17.458333 and left inspect/work. Exact pixel rays waxed_sleeve NORTH. Scope proximal -.15u and north face inset .18u, distalY/backZ/allX locked, no added volume; no material/rig/prop edit. All 7 source axis gaps zero; outer ray residual remains, native retake required.'}
delta.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
print('shape',sha,'delta',hashlib.sha256(delta.read_bytes()).hexdigest())
