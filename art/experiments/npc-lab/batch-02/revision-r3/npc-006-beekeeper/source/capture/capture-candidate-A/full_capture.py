"""LAB-006 direct native full proof only after exact independent QA and root visual target GO."""
from pathlib import Path
import subprocess,sys,json
D=Path(__file__).resolve().parent
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix']
assert prefix.startswith('Ada-R3-A-') and rec['motionSHA256']=='675aba1bdd640c2e6525e2c31ff6e3f8b05d3915ec808e96d7f83ed28e34d35b'
idx=json.loads((D/'target-index.json').read_text('utf8'));audit=json.loads((D/'native-target-audit.json').read_text('utf8'))
assert len(idx['targets'])==105 and audit['takeCount']==106 and idx['identity']==audit['exactIdentity']==rec
assert all(x['firstRGBAEqualsPNG'] and x['captureMetrics']['writerErrors']==0 and x['all649MarkRowsFinite'] for x in audit['takes'].values())
assert rec['jarSHA256']=='13eaea6083df51f86df60a52b7ed5961b0a0487c4f430aca9033b5f950681375'
takes=[
 ('path-main-1x','main','ada-path','1',0,10.95),
 ('path-opposite-1x','turn_right','ada-path','1',0,10.95),
 ('body-main-1x','main','body','1',0,22.45),
 ('path-main-025x','main','ada-path','.25',0,10.95),
 ('path-opposite-025x','turn_right','ada-path','.25',0,10.95),
 ('body-main-025x','main','body','.25',0,22.45),
 ('feet-walk-025x','main','ada-feet-path','.25',1.65,5.8),
 ('feet-brake-turn-main-025x','main','feet','.25',7.15,10.95),
 ('feet-brake-turn-opposite-025x','turn_right','feet','.25',7.15,10.95),
 ('comb-detail-1x','main','ada-comb','1',10.95,15.95),
 ('comb-detail-025x','main','ada-comb-alt','.25',10.95,15.95),
 ('smoker-wide-1x','main','ada-smoker','1',15.95,20.75),
 ('smoker-wide-025x','main','ada-smoker','.25',15.95,20.75),
 ('pump-detail-1x','main','ada-pump','1',16.65,20.0),
 ('pump-detail-025x','main','ada-pump','.25',16.65,20.0),
]
assert len(takes)==15 and len(set(t[0] for t in takes))==15
for label,var,view,rate,a,b in takes:
 subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),prefix+label,var,view,rate,str(a),str(b)],check=True)
print('LAB-006 direct 1x and separate 0.25x full native capture complete; QA pending',flush=True)

