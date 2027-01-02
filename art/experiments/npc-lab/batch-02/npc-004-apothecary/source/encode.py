from pathlib import Path
from PIL import Image
import subprocess as sp
W=Path(__file__).parent.resolve()
files=sorted((W/'anim').glob('*.jpg'));assert len(files)==281,len(files)
for mode,fps in [('1x','25'),('025x','25/4')]:
 p=sp.Popen(['ffmpeg','-loglevel','error','-y','-threads','1','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-framerate',fps,'-i','-','-an','-c:v','libx264','-threads','1','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-r','25','-movflags','+faststart',str(W/f'NPC-004-Apothecary-{mode}.mp4')],stdin=sp.PIPE)
 plates=[Image.open(W/f'plate-{mode}-{k}.png').convert('RGB') for k in range(4)]
 for i,f in enumerate(files):
  k=0 if i<34 else 1 if i<98 else 2 if i<183 else 3;im=plates[k];im.paste(Image.open(f).convert('RGB'),(23,43));p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0;print(mode,'OK')
