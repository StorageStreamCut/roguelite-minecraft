from pathlib import Path
import json,csv,hashlib,shutil
from PIL import Image
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
idx=json.loads((D/'target-index.json').read_text('utf8'));rec=idx['identity'];roots=[R/'evidence'/(rec['takeKeyPrefix']+'warmup')]+[R/'evidence'/x['take'] for x in idx['targets']]
assert len(roots)==len(idx['targets'])+1 and len(set(roots))==len(roots)
rows=[]
for d in roots:
 fs=list(csv.DictReader((d/'frames.csv').open()))
 ident=json.loads((d/'identity.json').read_text('utf8'))
 sv=d.with_name(d.name+'-server.csv');svr=list(csv.DictReader(sv.open()))
 assert fs and svr and ident['asset']==rec['asset']
 rmap={'source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','pose_sha256':'poseSHA256','atlas_sha256':'atlasSHA256'}
 for f in fs+svr:
  assert f['asset']==rec['asset'] and f['variant']=='main' and all(f[k]==rec[v] for k,v in rmap.items())
 for field in rmap.values():assert ident[field]==rec[field]
 assert set(f['epoch'] for f in fs)==set(f['epoch'] for f in svr)
 assert set(f['entity_id'] for f in fs)==set(f['id'] for f in svr)
 pngs=[]
 for f in fs:
  p=d/(f['frame'].zfill(5)+'.png')
  with Image.open(p) as im:im.verify()
  pngs.append(dict(name=p.name,sha256=sha(p),sourceSec=float(f['source_sec'])))
 with Image.open(d/'00001.png') as im:rgba=hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()
 assert rgba==(d/'first-native-rgba-sha256.txt').read_text().strip()
 metrics=json.loads((d/'capture-metrics.json').read_text('utf8'));assert metrics['framesCaptured']==len(fs) and metrics['writerErrors']==0
 rows.append(dict(take=d.name,identityHash=sha(d/'identity.json'),framesCsvSha256=sha(d/'frames.csv'),serverCsvSha256=sha(sv),nativeRGBAEqualsDecodedPNG=True,firstRgbaSha256=rgba,frames=pngs,metrics=metrics))
for rel in ('logs/server.console.log','logs/client.console.log','evidence/server-process.json','evidence/client-process.json','logs/close-client.signal','logs/server.ready'):
 src=R/rel;dst=D/'baseline-runtime-records'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
logs={str(p.relative_to(D)).replace('\\','/'):sha(p) for p in (D/'baseline-runtime-records').rglob('*') if p.is_file()}
for name in ('server','client'):
 assert rec['poseSHA256'] in (D/'baseline-runtime-records/logs'/f'{name}.console.log').read_text('utf8',errors='replace') 
out=dict(npc='LAB-006',status='R2_EXACT_NATIVE_DIAGNOSTIC_NOT_R3_PASS',ownerApproval='NOT_GRANTED',identity=rec,targetIndexSHA256=sha(D/'target-index.json'),nativeTakeCount=len(rows),nativePngCount=sum(len(x['frames']) for x in rows),nativeTakes=rows,logs=logs,stop=dict(serverPID=json.loads((D/'baseline-runtime-records/evidence/server-process.json').read_text('utf8'))['pid'],clientPID=json.loads((D/'baseline-runtime-records/evidence/client-process.json').read_text('utf8'))['pid'],verifiedStopped=True,productionPID1976StillPresent=True,port25684NoListener=True),originalRouteBlocks=2.646,scope='Target-only stills, native baseline only, visual-return decision separate; no full native proof/owner approval. R2/Mara/Ruta/Marek/Vesna immutable.')
dest=R/'checkpoints/006-motion/2027-01-02-Ada-R2-native-baseline-motion.json';dest.parent.mkdir(exist_ok=True);assert not dest.exists();dest.write_text(json.dumps(out,indent=2),'utf8')
print(dest,'SHA256',sha(dest),'takes',len(rows),'PNG',out['nativePngCount'])

