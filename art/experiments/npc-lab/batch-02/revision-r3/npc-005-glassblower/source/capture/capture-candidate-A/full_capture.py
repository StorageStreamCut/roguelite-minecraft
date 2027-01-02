"""LAB-005 direct native full proof only after independent QA and root visual target GO."""
from pathlib import Path
import subprocess,sys,json
D=Path(__file__).resolve().parent
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix']
assert prefix.startswith('Vesna-R3-A-') and rec['motionSHA256']=='193df42f90552e4343cc180c4080015dc7b3192f2c30a92ee0466df6fc65e178'
assert len(json.loads((D/'target-index.json').read_text('utf8'))['targets'])>=50
assert rec['jarSHA256']=='d47e0ebd50210b1800d9d1fb497b3e2baa5a1f3dc64b6afbb05c038dbe51ce88'
# Candidate work angles: wide for complete pipe trajectory, close side profile to actual painted lip.
takes=[
 ('path-main-1x','main','vesna-path','1',0,9.25),
 ('path-opposite-1x','turn_right','vesna-path','1',0,9.25),
 ('body-main-1x','main','body','1',0,19.5),
 ('path-main-025x','main','vesna-path','.25',0,9.25),
 ('path-opposite-025x','turn_right','vesna-path','.25',0,9.25),
 ('body-main-025x','main','body','.25',0,19.5),
 ('feet-walk-025x','main','vesna-feet-path','.25',1.40,4.8),
 ('feet-brake-turn-main-025x','main','feet','.25',5.9,9.25),
 ('feet-brake-turn-opposite-025x','turn_right','feet','.25',5.9,9.25),
 ('glass-detail-1x','main','vesna-glass-alt','1',9.25,14),
 ('glass-detail-025x','main','vesna-glass-alt','.25',9.25,14),
 ('pipe-wide-1x','main','vesna-pipe-wide','1',14,18.05),
 ('pipe-wide-025x','main','vesna-pipe-wide','.25',14,18.05),
 ('pipe-detail-1x','main','vesna-pipe-alt','1',14.62,17.90),
 ('pipe-detail-025x','main','vesna-pipe-alt','.25',14.62,17.90),
]
for label,var,view,rate,a,b in takes:
 subprocess.run([sys.executable,'-B',str(D/'capture_take.py'),prefix+label,var,view,rate,str(a),str(b)],check=True)
print('LAB-005 direct 1x and separate 0.25x full native capture complete; QA pending',flush=True)
