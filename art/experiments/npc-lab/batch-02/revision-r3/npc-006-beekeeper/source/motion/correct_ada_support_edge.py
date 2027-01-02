from pathlib import Path
import json,shutil
D=Path(__file__).resolve().parent
p=D/'support-predeclared.json';q=D/'support-predeclared-interior-witness.json';assert not q.exists();shutil.copy2(p,q)
c=json.loads(p.read_text('utf8'))
for f in ('r','l'):
 c['marks'][f]['heel'][-1]='heel_back_'+f
 c['marks'][f]['toe'][-1]='toe_tip_'+f
c['correction']='Sole bottom edge corners unchanged, exact original heel_back/toe_tip are edge midpoints. Augmented heel_center/toe_center are interior sole witnesses physically raised in roll (0.063b away from edge); they are explicitly not a floor-contact point during heel/toe roll. Preserve interior audit separately. No timing or threshold changes.'
p.write_text(json.dumps(c,indent=2),'utf8')

