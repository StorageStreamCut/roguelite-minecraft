from pathlib import Path
import json,csv,hashlib,io,subprocess,re,sys,imageio_ffmpeg
from PIL import Image
r=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3');s=r/'scratch/ada-R3-recovery-20270102';stage=s/'motion/capture-candidate-A'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rec=json.loads((stage/'install-receipt.json').read_bytes());prefix=rec['takeKeyPrefix']
index=json.loads((stage/'target-index.json').read_bytes());assert len(index['targets'])==105
target= {x['take'] for x in index['targets']}|{prefix+'warmup'}
assert len(target)==106
media=stage/'media';vm=json.loads((media/'verified-media.json').read_bytes());assert len(vm['videos'])==15
vid={x['take']:x for x in vm['videos']};assert not (set(vid)&target)
takes=set(vid)|target
assert {d.name for d in (r/'evidence').glob(prefix+'*') if d.is_dir()}==takes
ids={k:rec[k] for k in ('sourceBlendSHA256','motionSHA256','poseSHA256','atlasSHA256')}
rawmanifest=[];results={};videos={}
ff=imageio_ffmpeg.get_ffmpeg_exe()
for key in sorted(takes):
 d=r/'evidence'/key;I=json.loads((d/'identity.json').read_bytes());assert I['asset']==rec['asset'] and all(I[k]==v for k,v in ids.items())
 rows=[]
 with (d/'frames.csv').open(encoding='utf-8-sig',newline='') as f:
  rd=csv.reader(f);fields=next(rd);assert len(fields)==1973
  for x in rd:
   assert len(x)==1973;rows.append(dict(zip(fields[:26],x[:26])))
 S=list(csv.DictReader((r/'evidence'/(key+'-server.csv')).open()))
 assert len(set((x['entity_id'],x['epoch']) for x in rows))==1 and len(set((x['id'],x['epoch']) for x in S))==1
 assert (rows[0]['entity_id'],rows[0]['epoch'])==(S[0]['id'],S[0]['epoch'])
 kmap={'source_blend_sha256':'sourceBlendSHA256','motion_sha256':'motionSHA256','pose_sha256':'poseSHA256','atlas_sha256':'atlasSHA256'}
 assert all(x['asset']==I['asset'] and x['variant']==I['variant'] and all(x[k]==ids[v] for k,v in kmap.items()) for x in rows+S)
 png=sorted(d.glob('[0-9][0-9][0-9][0-9][0-9].png'));n=len(png);assert len(rows)==n==int((d/'status.txt').read_text().split()[1])
 metrics=json.loads((d/'capture-metrics.json').read_bytes());assert metrics['framesCaptured']==n and metrics['writerErrors']==0
 h=hashlib.sha256();first=last=None;rawrgba=None
 for i,(p,x) in enumerate(zip(png,rows),1):
  assert int(x['frame'])==i and p.name==f'{i:05d}.png'
  b=p.read_bytes();hh=hashlib.sha256(b);h.update(hh.digest());last=hh.hexdigest()
  with Image.open(io.BytesIO(b)) as im:assert im.size==(1280,720);im.verify()
  if i==1:
   first=last
   with Image.open(io.BytesIO(b)) as im:rawrgba=hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()
   assert rawrgba==(d/'first-native-rgba-sha256.txt').read_text().strip()
  rawmanifest.append(last+'  '+p.relative_to(r).as_posix())
 t=[float(x['source_sec']) for x in rows];assert all(a<b for a,b in zip(t,t[1:]))
 results[key]={'frames':n,'firstPNG':first,'lastPNG':last,'firstRawRGBA':rawrgba,'orderedNativeHash':h.hexdigest(),'variant':I['variant'],'speed':I['speed'],'firstSource':t[0],'lastSource':t[-1],'maxSourceGap':max((b-a for a,b in zip(t,t[1:])),default=0),'framesCSVSHA256':sha(d/'frames.csv'),'serverCSVSHA256':sha(r/'evidence'/(key+'-server.csv'))}
 if key in vid:
  v=vid[key];p=media/(key+'.mp4');assert h.hexdigest()==v['nativePngSequenceHashSha256OfOrderedFileHashes'] and sha(p)==v['videoSHA256'] and p.stat().st_size==v['videoSizeBytes'] and n==v['nativeFrameCount']
  z=subprocess.run([ff,'-hide_banner','-loglevel','info','-i',str(p),'-map','0:v:0','-vf','showinfo','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,check=True)
  assert b'Audio:' not in z.stderr
  progress=dict(line.split(b'=',1) for line in z.stdout.splitlines() if b'=' in line)
  assert progress[b'progress']==b'end' and int(progress[b'frame'])==n
  pts=[float(q) for q in re.findall(rb'pts_time:([0-9.e+\-]+)',z.stderr)]
  assert len(pts)==n and all(a<b for a,b in zip(pts,pts[1:]))
  errors=[abs((a-pts[0])-(b-t[0])/I['speed']) for a,b in zip(pts,t)]
  assert max(errors)<.010
  videos[key]={'name':p.name,'sha256':sha(p),'bytes':p.stat().st_size,'decodedFrames':n,'maxPTSDeviationMs':max(errors)*1000,'PTSPlaybackSpan':pts[-1]-pts[0],'nativePNGOrderedSHA256':h.hexdigest()}
 print(key,n,'video frames verified' if key in videos else 'target CRC verified',flush=True)
assert len(results)==121 and len(videos)==15 and sum(v['decodedFrames'] for v in videos.values())==vm['decodedFrames'] and sum(v['bytes'] for v in videos.values())==vm['bytes']
raw=r/'delivery/NPC-006-Ada-R3-A-c2ed94b4-native-raw-SHA256SUMS.txt'
data=('\n'.join(rawmanifest)+'\n').encode()
if raw.exists():assert raw.read_bytes()==data
else:raw.write_bytes(data)
out=s/'qa/native-independent-media.json'
result=dict(scope='Independent all raw CRC/identity/ordered hash and actual MP4 decoder+PTS verification, no owner approval',identity=ids,nativeTakes=len(results),rawPngCount=len(rawmanifest),rawManifestSHA256=sha(raw),takes=results,videos=videos,videoFrames=vm['decodedFrames'],videoBytes=vm['bytes'],maxPTSDeviationMs=max(v['maxPTSDeviationMs'] for v in videos.values()))
if out.exists():assert json.loads(out.read_bytes())==result
else:out.write_text(json.dumps(result,indent=2),encoding='utf-8')
print('ALL',len(results),'PNG',len(rawmanifest),'MP4',len(videos),'frames',vm['decodedFrames'],'bytes',vm['bytes'],'maxPTS ms',result['maxPTSDeviationMs'],'raw',sha(raw),'receipt',sha(out),flush=True)
