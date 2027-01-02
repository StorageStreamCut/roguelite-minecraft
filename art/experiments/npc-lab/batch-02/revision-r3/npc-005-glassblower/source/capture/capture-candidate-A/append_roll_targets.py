"""Append only two missing exact roll witness takes. Original 78 index immutable."""
from pathlib import Path
import json,csv,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
original=D/'target-index-initial-78.json';idx=json.loads(original.read_text('utf8'));rec=idx['identity'];prefix=rec['takeKeyPrefix'];assert len(idx['targets'])==78
assert sha(original)==sha(D/'target-index.json')=='2c72be5f5d7ee23c21e2b02f2b0cdbe78464bccb74812a9d0678cc32d7282afd'
supp=[]
for v in ('vesna-pipe-alt','vesna-pipe-wide'):
 take=prefix+'pipe-roll-'+v;e=R/'evidence'/take;rows=list(csv.DictReader((e/'frames.csv').open()))
 ident=json.loads((e/'identity.json').read_text('utf8'))
 assert ident['asset']==rec['asset'] and all(ident[k]==rec[k] for k in ('sourceBlendSHA256','motionSHA256','poseSHA256','atlasSHA256'))
 f=min(rows,key=lambda a:abs(float(a['source_sec'])-16.35));p=e/(f['frame'].zfill(5)+'.png');assert abs(float(f['source_sec'])-16.35)<.00101
 supp.append(dict(take=take,variant='main',view=v,target=16.35,actual=float(f['source_sec']),frame=str(p),sha256=sha(p),asset=rec['asset']))
separate=D/'target-roll-supplement.json';assert not separate.exists();separate.write_text(json.dumps({'scope':'exact two omitted roll still targets, no rerun of 78 original target takes','identity':rec,'originalTargetIndexSHA256':sha(original),'targets':supp},indent=2),'utf8')
idx['targets']+=supp;idx['supplementalProvenance']={'originalTargetIndexSHA256':sha(original),'supplementSHA256':sha(separate),'originalTargets':78,'supplementalTargets':2}
assert len(idx['targets'])==80 and len({x['take'] for x in idx['targets']})==80
p=D/'target-index.json';p.write_text(json.dumps(idx,indent=2),'utf8');print('exact final80',sha(p),'supplement',sha(separate),'original78',sha(original))
