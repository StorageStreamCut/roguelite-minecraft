"""Independent full raw PNG/actual H264 decode, source timing and ordered hashes."""
from pathlib import Path
import json,csv,hashlib,io,re,sys,subprocess,math
from PIL import Image
import imageio_ffmpeg
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
D=R/'scratch/marek-R3-recovery-20270102/motion/capture-candidate-A'
A='Marek-R3-A-e709ceae-';H=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
I=json.loads((D/'install-receipt.json').read_text())
keymap={'asset':'asset','source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','pose_sha256':'poseSHA256','atlas_sha256':'atlasSHA256'}
raw=R/'delivery/NPC-004-Marek-R3-A-e709ceae-native-raw-SHA256SUMS.txt'
out=R/'scratch/marek-R3-recovery-20270102/qa/native-independent-media.json'
assert not raw.exists() and not out.exists()
target=json.loads((D/'target-index.json').read_text());targets={r['take']:r for r in target['targets']}
takes=sorted(x for x in (R/'evidence').glob(A+'*') if x.is_dir())
assert len(takes)==83,len(takes)
lines=[];res={};full={}
for d in takes:
 F=list(csv.DictReader((d/'frames.csv').open()));S=list(csv.DictReader((R/'evidence'/(d.name+'-server.csv')).open()));J=json.loads((d/'identity.json').read_text());M=json.loads((d/'capture-metrics.json').read_text())
 assert len(F)>0 and all(len(r)==695 and all(r[k]==I[v] for k,v in keymap.items()) and r['variant']==J['variant'] and all(math.isfinite(float(z)) for z in list(r.values())[26:]) for r in F)
 assert all(all(r[k]==I[v] for k,v in keymap.items()) and r['variant']==J['variant'] for r in S)
 assert set(r['entity_id'] for r in F)==set(r['id'] for r in S) and set(r['epoch'] for r in F)==set(r['epoch'] for r in S)
 files=sorted(f for f in d.iterdir() if re.fullmatch(r'\d{5}\.png',f.name));assert len(files)==len(F)
 seq=hashlib.sha256();first=last=None;ts=[float(r['source_sec']) for r in F]
 for i,(r,f) in enumerate(zip(F,files),1):
  assert int(f.stem)==i==int(r['frame']);b=f.read_bytes();sha=hashlib.sha256(b).hexdigest();seq.update(bytes.fromhex(sha));lines.append(sha+'  '+f.relative_to(R).as_posix()+'\n')
  with Image.open(io.BytesIO(b)) as im:assert im.size==(1280,720);im.verify()
  if i==1:
   first=sha
   with Image.open(io.BytesIO(b)) as im:assert hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()==(d/'first-native-rgba-sha256.txt').read_text().strip()
  last=sha
 assert all(a<b for a,b in zip(ts,ts[1:])) and M['writerErrors']==0
 if d.name in targets:assert last==targets[d.name]['sha256'] and abs(ts[-1]-targets[d.name]['target'])<.001
 res[d.name]={'frames':len(F),'firstPNG':first,'lastPNG':last,'orderedRawSHA256':seq.hexdigest(),'framesCSVSHA256':H(d/'frames.csv'),'serverCSVSHA256':H(R/'evidence'/(d.name+'-server.csv')),'firstSource':ts[0],'lastSource':ts[-1],'speed':J['speed'],'maxGap':max((b-a for a,b in zip(ts,ts[1:])),default=0),'wallSeconds':float(F[-1]['wall_ms'])/1000}
 if '1x' in d.name or '025x' in d.name:full[d.name]=(J,ts)
 print(d.name,len(F),flush=True)
assert len(full)==13,len(full)
# Persist raw hash manifest after every native PNG and exact telemetry row verified. No replace.
raw.write_text(''.join(lines),encoding='utf8')
print('RAW SHA256',H(raw),'PNG',len(lines),flush=True)
import time
for _ in range(120):
 if (D/'media/verified-media.json').is_file():break
 time.sleep(5)
assert (D/'media/verified-media.json').is_file(),'motion encoder not yet finished; raw manifest preserved'
ff=imageio_ffmpeg.get_ffmpeg_exe();videos={}
for k,(J,ts) in full.items():
 media=D/'media'/(k+'.mp4');meta=json.loads((D/'media'/(k+'.encode.json')).read_text());q=subprocess.run([ff,'-hide_banner','-loglevel','info','-i',str(media),'-map','0:v:0','-vf','showinfo','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,check=True)
 pts=[float(x) for x in re.findall(r'pts_time:([0-9.e+\-]+)',q.stderr)];assert len(pts)==len(ts) and all(a<b for a,b in zip(pts,pts[1:]))
 assert re.search(r'frame='+str(len(ts))+r'\s',q.stdout) and 'progress=end' in q.stdout
 assert not re.search(r'Stream #\d+:\d+[^\n]*Audio:',q.stderr)
 err=max(abs((a-pts[0])-(b-ts[0])/J['speed']) for a,b in zip(pts,ts))*1000
 assert err<10 and H(media)==meta['videoSHA256'] and media.stat().st_size==meta['videoSizeBytes']
 assert meta['nativeFrameCount']==meta['decodedFrames']==len(pts) and meta['nativePngSequenceHashSha256OfOrderedFileHashes']==res[k]['orderedRawSHA256']
 videos[k]={'sha256':H(media),'size':media.stat().st_size,'actualDecodedFrames':len(pts),'actualMaxPTSDeviationMs':err,'ptsSpan':pts[-1]-pts[0],'nativeOrderedRawSHA256':res[k]['orderedRawSHA256']}
 print('DECODED',k,len(pts),err,flush=True)
result={'scope':'independent native same-identity all PNG CRC/size, raw=decoded first, direct MP4 actual decode/time, no owner approval','sourceBlendSHA256':I['sourceBlendSHA256'],'poseSHA256':I['poseSHA256'],'atlasSHA256':I['atlasSHA256'],'motionSHA256':I['motionSHA256'],'rawManifestSHA256':H(raw),'nativeTakes':len(res),'rawPngCount':len(lines),'takes':res,'videos':videos,'decodedFrames':sum(v['actualDecodedFrames'] for v in videos.values()),'videoBytes':sum(v['size'] for v in videos.values()),'maxPTSDeviationMs':max(v['actualMaxPTSDeviationMs'] for v in videos.values())}
out.write_text(json.dumps(result,indent=2),encoding='utf8');print('MEDIA QA SHA256',H(out),'videos',len(videos),'frames',result['decodedFrames'],'bytes',result['videoBytes'],'max PTS ms',result['maxPTSDeviationMs'],flush=True)
