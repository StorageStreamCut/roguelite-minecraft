from pathlib import Path
import subprocess,hashlib,re,json,io
import imageio_ffmpeg
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')/'checkpoints/007-art/references'
out=D/'reference-review';assert not out.exists();out.mkdir()
ff=imageio_ffmpeg.get_ffmpeg_exe()
files=[R/'a6ad1a79/docs/handoff/npc/harbour/harbour-1x.mp4',R/'a6ad1a79/docs/handoff/npc/harbour/harbour-025x.mp4',R/'a6ad1a79/docs/handoff/npc/motion/last-round-1x.mp4',R/'a6ad1a79/docs/handoff/npc/motion/last-round-025x.mp4']
result=[]
sheet=Image.new('RGB',(960,4*202),'#222');draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):
 info=subprocess.run([ff,'-hide_banner','-i',str(p)],capture_output=True,text=True).stderr
 h,m,s=map(float,re.search(r'Duration: (\d+):(\d+):([\d.]+)',info).groups());dur=h*3600+m*60+s
 row=[]
 for j,u in enumerate((.16,.41,.76)):
  t=dur*u
  raw=subprocess.check_output([ff,'-hide_banner','-loglevel','error','-ss',str(t),'-i',str(p),'-map','0:v:0','-frames:v','1','-vf','scale=320:-1','-f','image2pipe','-vcodec','png','-'])
  im=Image.open(io.BytesIO(raw));q=out/(p.stem+'-'+str(j)+'.png');q.write_bytes(raw);sheet.paste(im,(j*320,i*202+20));draw.text((j*320+3,i*202+2),f'{p.stem} requested {t:.2f}s',fill='white')
  row.append(dict(requestedSeconds=t,file=q.name,sha256=hashlib.sha256(raw).hexdigest()))
 result.append(dict(video=str(p.relative_to(R)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),duration=dur,selected=row))
sheet.save(out/'approved-reference-samples.jpg',quality=92)
(out/'reference-samples.json').write_text(json.dumps({'scope':'Approved D reference videos read-only actual decoded seek samples, not Ada evidence; preserve per-character cadence and visible grounded handling, do not copy motion. Walk-v2 README read for accepted character-specific cycles.', 'videos':result,'walkV2README_SHA256':hashlib.sha256((R/'91bcc5b5/art/experiments/npc-lab/walk-v2/README.md').read_bytes()).hexdigest()},indent=2),'utf8')
print(hashlib.sha256((out/'reference-samples.json').read_bytes()).hexdigest())
