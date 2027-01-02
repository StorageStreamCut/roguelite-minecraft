"""Encode already captured native game frames, never slow an existing 1x movie."""
from pathlib import Path
import csv,json,hashlib,subprocess,sys,math
from PIL import Image
import imageio_ffmpeg
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3').resolve()
D=Path(__file__).resolve().parent
key=sys.argv[1];assert key.startswith('D-') and key.replace('-','').isalnum()
e=R/'evidence'/key;identity=json.loads((e/'identity.json').read_text('utf8'))
assert identity['take']==key
rec=json.loads((D/'install-receipt.json').read_text('utf8'))
for f in ('sourceBlendSHA256','motionSHA256','poseSHA256','atlasSHA256'):assert identity[f]==rec[f]
s=(e/'status.txt').read_text();assert s.startswith('complete ')
n=int(s.split()[1]);rows=list(csv.DictReader((e/'frames.csv').open()))
assert n==len(rows)>1
t=[float(r['source_sec']) for r in rows];rate=identity['speed']
assert t[0]<identity['from']+.15 and t[-1]>=identity['until']-.001
assert all(a<b for a,b in zip(t,t[1:]))
out=D/'media';out.mkdir(exist_ok=True)
concat=out/(key+'.ffconcat');video=out/(key+'.mp4');meta=out/(key+'.encode.json');assert not video.exists()
h=hashlib.sha256();lines=['ffconcat version 1.0'];sizes=set()
for i,r in enumerate(rows):
    assert int(r['frame'])==i+1
    f=e/(f'{i+1:05d}.png')
    with Image.open(f) as im: sizes.add(im.size);im.verify()
    h.update(hashlib.sha256(f.read_bytes()).digest())
    lines.extend(["file '"+f.as_posix()+"'","option framerate 1000","duration %.8f"%((t[i+1]-t[i])/rate if i+1<n else .001)])
assert sizes=={(1280,720)},sizes
concat.write_text('\n'.join(lines)+'\n','utf8')
ff=imageio_ffmpeg.get_ffmpeg_exe()
cmd=[ff,'-hide_banner','-loglevel','warning','-f','concat','-safe','0','-i',str(concat),'-an','-fps_mode','vfr','-enc_time_base','1:1000','-video_track_timescale','1000','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart',str(video)]
subprocess.run(cmd,check=True)
probe=subprocess.run([ff,'-hide_banner','-loglevel','error','-i',str(video),'-map','0:v:0','-f','null','-','-progress','pipe:1','-nostats'],capture_output=True,text=True,check=True)
progress={}
for line in probe.stdout.splitlines():
    if '=' in line:
        k,v=line.split('=',1);progress[k]=v
assert progress.get('progress')=='end' and int(progress['frame'])==n,(progress,n)
result={'scope':'native PNG sequence encoded VFR one input screenshot per decoded frame; elapsed time derived from native source timestamp / actual take speed; no synthesized or duplicate encoded frames added, no music, no post-speed conversion','take':key,'identity':identity,'nativeFrameCount':n,'nativeStart':t[0],'nativeEnd':t[-1],'nativeMaxSourceGap':max(b-a for a,b in zip(t,t[1:])),'nativePngSequenceHashSha256OfOrderedFileHashes':h.hexdigest(),'videoSHA256':hashlib.sha256(video.read_bytes()).hexdigest(),'decodedFrames':int(progress['frame']),'decodedDurationUs':int(progress['out_time_us']),'videoTiming':'VFR using source timestamps; sparse gaps retained','videoSizeBytes':video.stat().st_size}
meta.write_text(json.dumps(result,indent=2),'utf8');print(json.dumps(result))
