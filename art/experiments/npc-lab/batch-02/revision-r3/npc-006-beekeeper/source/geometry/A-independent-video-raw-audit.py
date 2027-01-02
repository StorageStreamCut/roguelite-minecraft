import json,csv,hashlib,subprocess,re,sys
from pathlib import Path
import imageio_ffmpeg
q=Path('D:/LastCitadel-NPC-Lab-GameTest/Revision-R3');g=q/'scratch/ada-R3-recovery-20270102/geometry';m=g.parent/'motion/capture-candidate-A/media';p=m/'verified-media.json';sha=lambda b:hashlib.sha256(b).hexdigest();d=json.loads(p.read_bytes());assert sha(p.read_bytes())=='ccf418436ac073717f3f3ec80bfba21e5e43a9508ee189f9e0cda65ec1d2ef3b';assert len(d['videos'])==15
ff=imageio_ffmpeg.get_ffmpeg_exe();results=[]
for v in d['videos']:
 k=v['take'];e=q/'evidence'/k; f=m/(k+'.mp4');assert sha(f.read_bytes())==v['videoSHA256'] and f.stat().st_size==v['videoSizeBytes']
 identity=json.loads((e/'identity.json').read_bytes());assert all(identity[a]==d['identity'][a] for a in ('sourceBlendSHA256','motionSHA256','poseSHA256','atlasSHA256'))
 rows=csv.reader((e/'frames.csv').open());cols=next(rows);fi=cols.index('frame');ti=cols.index('source_sec');n=0;t=[];h=hashlib.sha256()
 for r in rows:
  n+=1;assert int(r[fi])==n;t.append(float(r[ti]));h.update(hashlib.sha256((e/f'{n:05d}.png').read_bytes()).digest())
 assert n==v['nativeFrameCount']==v['decodedFrames']==int((e/'status.txt').read_text().split()[1]) and h.hexdigest()==v['nativePngSequenceHashSha256OfOrderedFileHashes']
 result=subprocess.run([ff,'-hide_banner','-loglevel','info','-threads','2','-i',str(f),'-map','0:v:0','-vf','showinfo','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,check=True)
 pts=[float(x) for x in re.findall(r'pts_time:([0-9.e+\-]+)',result.stderr)]; assert len(pts)==n and all(b>a for a,b in zip(pts,pts[1:]));err=max(abs((a-pts[0])-(b-t[0])/identity['speed']) for a,b in zip(pts,t));assert err<.010
 results.append({'take':k,'rawFrames':n,'decodedFrames':len(pts),'videoSHA':v['videoSHA256'],'orderedRawSHA':h.hexdigest(),'maxPTSerrorMs':err*1000});print(k,n,err*1000,flush=True)
out=g/'A-independent-video-raw-audit.json';assert not out.exists();out.write_text(json.dumps({'manifestSHA':sha(p.read_bytes()),'takes':len(results),'totalFrames':sum(r['rawFrames'] for r in results),'results':results},indent=2));print('audit',sha(out.read_bytes()),'frames',sum(r['rawFrames'] for r in results))
