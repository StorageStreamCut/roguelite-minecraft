"""Install only isolated halted LAB-003 R3 B diagnostic runtime after exact QA freeze."""
from pathlib import Path
import hashlib,shutil,json,socket,sys
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3').resolve()
D=Path(__file__).resolve().parent
S=Path(sys.argv[1]).resolve();BS,PS,AS,MS=sys.argv[2:6]
assert D.is_relative_to(R/'scratch') and S.is_relative_to(R/'scratch')
assert len([x for x in (BS,PS,AS,MS) if len(x)==64 and all(y in '0123456789abcdef' for y in x)])==4
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
JS='ca23f46d784080ed8392dda81ce34b421785ba9c834d66ce03c03d4bc00323b9'
jar=D/'lab-r3-diagnostic-capture.jar'
assert sha(jar)==JS and sha(S/'runtime/pose.json')==PS and sha(S/'runtime/atlas.png')==AS
assert sha(S/'out/npc-003-r3.blend')==BS and sha(S/'inputs/motion.json')==MS
P=json.loads((S/'runtime/pose.json').read_text('utf8')); assert P['sourceBlendSHA256']==BS and P['motionSHA256']==MS
assert set(P['clips'])=={'idle','start','walk','stop','turn','inspect_welt','buff_heel','turn_right'}
assert MS=='9cbe75a4228285b4251fcefb9e430ce0c665df2e70ef4325391ea26233a540de'
assert len(P['landmarks'])>=75
with socket.socket() as test:test.bind(('127.0.0.1',25684))
assert not list((R/'server-actions').glob('*.txt')), 'Pending IPC commands need manual review'
asset='Ruta-R3-B-'+BS[:8];prefix='Ruta-R3-B-'+BS[:8]+'-'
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
rec=dict(scope='isolated LAB-003 R3 candidate B only (R2 and previous source immutable); old files backed up; no client or server started',asset=asset,takeKeyPrefix=prefix,sourceBlendSHA256=BS,motionSHA256=MS,poseSHA256=PS,atlasSHA256=AS,jarSHA256=JS,previousFiles=before,plainShaderProfile=True)
(D/'install-receipt.json').write_text(json.dumps(rec,indent=2),'utf8');print(json.dumps(rec))
