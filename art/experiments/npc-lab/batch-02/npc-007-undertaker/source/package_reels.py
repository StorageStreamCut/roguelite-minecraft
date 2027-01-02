"""Private, decorated review encodes of the silent native Blender capture. Requires FFmpeg."""
from pathlib import Path
import json,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
w=Path(sys.argv[1]).resolve();s=w/'preview';out=w/'release';out.mkdir(exist_ok=True)
ui='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; serif='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
segments=json.loads((s/'timing-movie.json').read_text())
names={'idle':'В покое','start_walk':'Первый шаг','walk':'Ходьба','stop_walk':'Остановка','inspect_reeds':'Осмотр щётки','silent_salute':'Тихий поклон'}
fps=24
for slug,fac in [('1x',1),('025x',4)]:
 frame=Image.new('RGB',(960,640),'#1c2829');dr=ImageDraw.Draw(frame)
 def put(x,y,text,size,fill='#e8dfc7',bold=False):dr.text((x,y),text,font=ImageFont.truetype(serif if bold else ui,size),fill=fill)
 put(29,13,'LAST CITADEL    /    LAB 007',15,'#baa887');put(28,36,'Мара, смотрительница Тисовых ступеней',29,bold=True);put(832,31,('1×' if fac==1 else '0,25×'),28,'#d9b677',True)
 dr.line((29,86,930,86),fill='#68766a');put(29,606,'BLENDER 4.3.2   /   ПРОСМОТР РИГА',13,'#acb19c');frame.save(s/('frame-'+slug+'.png'))
 # Source rectangle 843 × 504, bounded centered on title grid; aspect-preserving. Text is outside the character.
 vf=f"[0:v]setpts={fac}*PTS,fps={fps},scale=-2:498[cap];[1:v][cap]overlay=x=(W-w)/2:y=96:shortest=1"
 for (name,a,b) in segments:
  vf+=f",drawtext=fontfile='{ui}':text='{names[name]}':fontsize=19:fontcolor=0xE8DFC7:x=w-tw-31:y=603:enable='gte(t,{fac*a})*lt(t,{fac*b})'"
 target=out/f'NPC-007-Mara-{slug}.mp4'
 cmd=['ffmpeg','-hide_banner','-v','error','-y','-threads','1','-i',str(s/'movie.mp4'),'-loop','1','-framerate',str(fps),'-i',str(s/('frame-'+slug+'.png')),'-filter_complex_threads','1','-filter_complex',vf,'-t',str(segments[-1][2]*fac),'-an','-c:v','libx264','-threads','1','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
 subprocess.run(cmd,check=True)
