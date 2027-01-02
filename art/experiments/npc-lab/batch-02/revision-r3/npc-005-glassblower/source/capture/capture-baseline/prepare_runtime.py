"""Install only isolated halted R3 D diagnostic runtime after exact QA freeze."""
from pathlib import Path
import hashlib,shutil,json,socket,sys
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3').resolve()
D=Path(__file__).resolve().parent
S=Path(sys.argv[1]).resolve();BS,PS,AS,MS=sys.argv[2:6]
assert D.is_relative_to(R/'scratch') and S.is_relative_to(R/'scratch')
assert len([x for x in (BS,PS,AS,MS) if len(x)==64 and all(y in '0123456789abcdef' for y in x)])==4
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
JS='d47e0ebd50210b1800d9d1fb497b3e2baa5a1f3dc64b6afbb05c038dbe51ce88'
jar=D/'lab-r3-diagnostic-capture.jar'
assert sha(jar)==JS and sha(S/'runtime/pose.json')==PS and sha(S/'runtime/atlas.png')==AS
assert sha(S/'git-exact/art/experiments/npc-lab/batch-02/revision-r2/npc-005-glassblower/npc-005-r2.blend')==BS and sha(S/'git-exact/art/experiments/npc-lab/batch-02/revision-r2/npc-005-glassblower/inputs/motion.json')==MS
P=json.loads((S/'runtime/pose.json').read_text('utf8')); assert P['sourceBlendSHA256']==BS and P['motionSHA256']==MS
assert set(P['clips'])=={'idle','start','walk','stop','turn','inspect_glass','blow_test'}
with socket.socket() as test:test.bind(('127.0.0.1',25684))
assert not list((R/'server-actions').glob('*.txt')), 'Pending IPC commands need manual review'
asset='Vesna-R2-native-baseline-'+BS[:8];prefix='Vesna-R2-'+BS[:8]+'-'
T=R/'assets'/asset; assert not T.exists()
B=D/'previous-r3-runtime';assert not B.exists();B.mkdir()
before={}
paths=['active.txt','take.json','client/mods/lastcitadel-0.1.0.jar','server/mods/lastcitadel-0.1.0.jar','client/config/iris.properties']
for rel in paths:
    f=R/rel;assert f.is_file(); dst=B/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dst);before[rel]=sha(dst)
for rel in ['logs/close-client.signal','logs/server.ready','logs/client.console.log','logs/server.console.log','evidence/client-process.json','evidence/server-process.json','evidence/client-error.txt']:
    f=R/rel
    if f.exists():
        dst=B/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.move(f,dst);before[rel]=sha(dst)
T.mkdir()
for name in ['pose.json','atlas.png','export-audit.json']:shutil.copy2(S/'runtime'/name,T/name)
for rel in paths[2:4]:
    dest=R/rel;shutil.copy2(jar,dest);assert sha(dest)==JS
iris=R/'client/config/iris.properties'
t=iris.read_text('utf8');assert 'enableShaders=' in t
if 'enableShaders=true' in t:iris.write_text(t.replace('enableShaders=true','enableShaders=false'),'utf8')
(R/'active.txt').write_text(asset,'utf8')
(R/'take.json').write_text(json.dumps({'key':prefix+'warmup','asset':asset,'view':'front','speed':1.,'from':0.,'until':0.1,'still':True,'variant':'main'}),'utf8')
rec=dict(scope='isolated Vesna exact R2 source native baseline only (R2 repository immutable); old files backed up; no client or server started',asset=asset,takeKeyPrefix=prefix,sourceBlendSHA256=BS,motionSHA256=MS,poseSHA256=PS,atlasSHA256=AS,jarSHA256=JS,previousFiles=before,plainShaderProfile=True)
(D/'install-receipt.json').write_text(json.dumps(rec,indent=2),'utf8');print(json.dumps(rec))
