"""Run only after explicit coordinator/independent QA visual target GO on same frozen candidate."""
from pathlib import Path
import subprocess,sys,json
D=Path(__file__).resolve().parent
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix']
assert prefix.startswith('Marek-R3-A-') and rec['motionSHA256']=='abe10f6d8a8a8ee21ed42be52141aad23a7f4cb75cd123a03dd3aaa35dae4bfd'
assert len(json.loads((D/'target-index.json').read_text('utf8'))['targets'])>=50
assert rec['jarSHA256']=='e615c1fbc2600c4cf59c328ae635772fd63d618b1d115f918291e393d0baf23e'
# Preserve exact original route and timing. Separate native speed, not post-production retiming.
takes=[
 ('path-main-1x','main','marek-path','1',0,10),
 ('path-right-1x','turn_right','marek-path','1',0,10),
 ('body-main-1x','main','body','1',0,20.15),
 ('path-main-025x','main','marek-path','.25',0,10),
 ('path-right-025x','turn_right','marek-path','.25',0,10),
 ('body-main-025x','main','body','.25',0,20.15),
 ('feet-walk-025x','main','marek-feet-path','.25',1.65,5.45),
 ('feet-brake-turn-main-025x','main','feet','.25',6.7,10),
 ('feet-brake-turn-right-025x','turn_right','feet','.25',6.7,10),
 ('optics-detail-1x','main','marek-optics-alt','1',10,14.8),
 ('optics-detail-025x','main','marek-optics-alt','.25',10,14.8),
 ('vial-detail-1x','main','marek-vial-alt','1',14.8,18.45),
 ('vial-detail-025x','main','marek-vial-alt','.25',14.8,18.45),
]
for label,var,view,rate,a,b in takes:
 subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),prefix+label,var,view,rate,str(a),str(b)],check=True)
print('LAB-004 direct 1x and separate 0.25x full native capture complete; QA pending',flush=True)
