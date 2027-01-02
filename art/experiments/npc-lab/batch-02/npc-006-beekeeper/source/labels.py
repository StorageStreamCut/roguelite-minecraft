from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,sys,subprocess,os
w=Path(os.environ["NPC_REVIEW_OUTPUT"]).resolve()
def font(sz,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
ff=[font(16,True),font(39,True),font(21),font(17),font(14),font(26,True)]
def run():
 files=sorted((w/'frames').glob('*.jpg'));assert len(files)==458
 for speed in [1,.25]:
  p=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(24*speed),'-i','-','-filter_threads','1','-vf','fps=24,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','22','-threads','1','-movflags','+faststart',str(w/('NPC-006-Wax-Stair-'+('1x' if speed==1 else '025x')+'.mp4'))],stdin=subprocess.PIPE)
  for i,src in enumerate(files):
   f=i+1;im=Image.new('RGB',(1280,720),'#192323');im.paste(Image.open(src),(0,0));d=ImageDraw.Draw(im);x=986;d.rectangle((960,0,963,720),fill='#b99251')
   d.text((x,52),'LAST CITADEL  /  ART LAB',font=ff[0],fill='#dfbe82');d.text((x,100),'АДА',font=ff[1],fill='#eee6cf');d.text((x,156),'Пасечница',font=ff[2],fill='#e8dfc7');d.text((x,187),'Восковой лестницы',font=ff[2],fill='#e8dfc7');d.line((x,247,1255,247),fill='#75694e')
   rows=[(1,72,'Покой','idle'),(73,102,'Первый шаг','start_walk'),(103,192,'Походка','walk'),(193,222,'Остановка','stop_walk'),(223,324,'Осмотр сот','inspect_comb'),(325,410,'Работа мехов','work_bellows'),(411,458,'Покой · спина','idle')];st,en,title,key=next(r for r in rows if r[0]<=f<=r[1]);d.text((x,281),'ТЕКУЩЕЕ ДВИЖЕНИЕ',font=ff[0],fill='#b7b29d');d.text((x,324),title,font=ff[5],fill='#f0dfb8');d.text((x,368),key,font=ff[3],fill='#9fae9e');d.rounded_rectangle((x,433,1250,437),2,fill='#36423e');d.rounded_rectangle((x,433,x+max(2,round(264*(f-st+1)/(en-st+1))),437),2,fill='#c09955');d.text((x,482),'1×  •  реальное время' if speed==1 else '0,25×  •  замедление',font=ff[3],fill='#e9cf95');d.text((x,617),'BLENDER 4.3.2   /   NPC-006',font=ff[4],fill='#aeb5ab');d.text((x,644),'Не запись из Minecraft',font=ff[4],fill='#aeb5ab')
   p.stdin.write(im.tobytes())
  p.stdin.close();assert p.wait()==0
if __name__=='__main__':run()
