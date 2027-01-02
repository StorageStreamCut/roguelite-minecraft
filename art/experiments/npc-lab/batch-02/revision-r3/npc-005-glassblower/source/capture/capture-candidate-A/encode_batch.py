"""Encode/review only finished continuous native Vesna A takes; preserves raw PNGs and direct speed."""
from pathlib import Path
import json,sys,subprocess,concurrent.futures,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));prefix=rec['takeKeyPrefix'];keys=[]
for p in (R/'evidence').glob(prefix+'*'):
 if not p.is_dir() or not (p/'status.txt').exists() or 'elbow-inspect-l-flicker-' in p.name:continue
 q=json.loads((p/'identity.json').read_text('utf8'))
 if q['until']-q['from']>.1:
  assert (p/'status.txt').read_text().startswith('complete ')
  keys.append(p.name)
assert len(keys)==15,keys
def encode(key):
 meta=D/'media'/(key+'.encode.json');video=D/'media'/(key+'.mp4')
 if meta.exists():
  x=json.loads(meta.read_text('utf8'));assert hashlib.sha256(video.read_bytes()).hexdigest()==x['videoSHA256'] and x['decodedFrames']==x['nativeFrameCount']
 else:subprocess.run([sys.executable,'-B',str(D/'encode_native_take.py'),key],check=True)
 if not (D/'review-frames'/key/'index.json').exists():subprocess.run([sys.executable,'-B',str(D/'index_review_frames.py'),key],check=True)
 return key
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 for key in ex.map(encode,sorted(keys)):print('validated',key,flush=True)
metas=[json.loads((D/'media'/(k+'.encode.json')).read_text('utf8')) for k in sorted(keys)]
assert all(x['nativeFrameCount']==x['decodedFrames'] and x['maxDecodedPTSDeviationMs']<10 for x in metas)
p=D/'media'/'verified-media.json';assert not p.exists();p.write_text(json.dumps({'scope':'one actual native screenshot per decoded frame, direct source/speed timing preserved; exact runtime source','identity':rec,'videos':metas,'decodedFrames':sum(x['decodedFrames'] for x in metas),'bytes':sum(x['videoSizeBytes'] for x in metas)},indent=2),'utf8')
print(p,hashlib.sha256(p.read_bytes()).hexdigest(),'videos',len(metas),'decoded_frames',sum(x['decodedFrames'] for x in metas))
