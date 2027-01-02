"""Run only after explicit coordinator/independent QA visual target GO on same frozen candidate."""
from pathlib import Path
import subprocess,sys,json
D=Path(__file__).resolve().parent
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix']
assert prefix.startswith('Ruta-R3-') and rec['motionSHA256']=='9cbe75a4228285b4251fcefb9e430ce0c665df2e70ef4325391ea26233a540de'
assert len(json.loads((D/'target-index.json').read_text('utf8'))['targets'])>=29
assert rec['jarSHA256']=='ca23f46d784080ed8392dda81ce34b421785ba9c834d66ce03c03d4bc00323b9'
# Preserve exact original route and timing. Separate native speed—not post-production retiming.
takes=[
 ('path-main-1x','main','ruta-path','1',0,9.5),
 ('path-right-1x','turn_right','ruta-path','1',0,9.5),
 ('body-main-1x','main','body','1',0,19.75),
 ('path-main-025x','main','ruta-path','.25',0,9.5),
 ('path-right-025x','turn_right','ruta-path','.25',0,9.5),
 ('body-main-025x','main','body','.25',0,19.75),
 ('feet-walk-025x','main','ruta-feet-path','.25',1.45,4.98),
 ('feet-brake-turn-main-025x','main','feet','.25',6.1,9.5),
 ('feet-brake-turn-right-025x','turn_right','feet','.25',6.1,9.5),
 ('inspect-detail-1x','main','ruta-inspect','1',9.5,14),
 ('inspect-detail-025x','main','ruta-inspect','.25',9.5,14),
 ('buff-detail-1x','main','ruta-buff','1',14,18.25),
 ('buff-detail-025x','main','ruta-buff','.25',14,18.25),
]
for label,var,view,rate,a,b in takes:
 subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),prefix+label,var,view,rate,str(a),str(b)],check=True)
print('LAB-003 direct 1x and separate 0.25x full native capture complete; QA pending',flush=True)
