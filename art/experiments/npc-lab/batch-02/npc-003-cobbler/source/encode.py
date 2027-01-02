from pathlib import Path
import subprocess as sp
from PIL import Image,ImageDraw,ImageFont
W=Path(__file__).resolve().parent;OUT=(W/'../../repo/art/experiments/npc-lab/batch-02/npc-003-cobbler').resolve()
fontroot=Path('/usr/share/fonts/truetype/dejavu')
def ft(size,serif=False,bold=False):return ImageFont.truetype(str(fontroot/('DejaVu'+('Serif' if serif else 'Sans')+('-Bold' if bold else '')+'.ttf')),size)
gold='#cfb27a';ivory='#f1e5c7';dim='#a3afa7';bg='#1c272a'
views=Image.new('RGB',(1080,554),bg); d=ImageDraw.Draw(views);d.text((24,12),'LAST CITADEL   /   ПРИЛИВ',font=ft(14,False,True),fill=gold);d.text((24,37),'Рута, сапожница',font=ft(30,True),fill=ivory);d.text((820,39),'NPC-LAB-003  /  R2',font=ft(17),fill=dim)
for i,(file,cap) in enumerate([('front','Спереди'),('side','Сбоку'),('rear','Сзади')]):
 im=Image.open(W/(file+'.jpg'));im=im.resize((330,440),Image.Resampling.LANCZOS);x=24+i*349;views.paste(im,(x,83));d.text((x,530),cap,font=ft(14),fill=ivory)
views.save(OUT/'turnaround.webp',quality=92,method=4)
# Additional native closeups: crop the actual camera's image without any paintover.
plate=Image.new('RGB',(960,446),bg);dr=ImageDraw.Draw(plate);dr.text((20,13),'РАБОТА С ОБУВЬЮ  /  BLENDER',font=ft(16,False,True),fill=gold)
for j,(i,lab) in enumerate([(165,'Проверка ранта'),(255,'Полировка пятки')]):
 im=Image.open(W/'frames'/f'cob-{i:04d}.jpg').crop((260,85,730,490));im.thumbnail((450,365));x=20+475*j;plate.paste(im,(x,46));dr.text((x,414),lab,font=ft(16),fill=ivory)
plate.save(OUT/'work-studies.webp',quality=90,method=4)
fil=W/'NPC-003-Cobbler-1x.mp4';slow=W/'NPC-003-Cobbler-025x.mp4'
cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','1','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-an','-vcodec','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p','-threads','1','-movflags','+faststart',str(fil)]
proc=sp.Popen(cmd,stdin=sp.PIPE)
caps=['Стойка','Начало шага','Походка','Остановка','Проверка ранта','Полировка пятки'];bounds=[0,1.25,2.0,4.25,5.03,8.73,12.33,13.09];phaseidx=[0,1,2,3,4,5,0]
for k in range(1,315):
 t=(k-1)/24;j=next((i for i in range(len(phaseidx)) if bounds[i]<=t<bounds[i+1]),6);phase=phaseidx[j];im=Image.new('RGB',(1280,720),bg);im.paste(Image.open(W/'frames'/f'cob-{k:04d}.jpg'),(320,0));d=ImageDraw.Draw(im);d.line((317,0,317,720),'#ba9b69',width=2);d.text((24,29),'LAST CITADEL  /  ART LAB',font=ft(16,False,True),fill=gold);d.line((24,64,290,64),'#53615e');d.text((24,91),'Рута',font=ft(49,True),fill=ivory);d.text((26,160),'Сапожница Прилива',font=ft(22),fill=ivory);d.text((26,201),'NPC-LAB-003     R2',font=ft(15),fill=dim);d.text((24,274),'ДВИЖЕНИЕ',font=ft(15,False,True),fill=gold)
 for z,cap in enumerate(caps):
  cy=322+39*z;c=ivory if z==phase else '#8b9892';d.rectangle((26,cy+6,32,cy+12),fill=gold if z==phase else '#53615e');d.text((43,cy),cap,font=ft(17,bold=(z==phase)),fill=c)
 d.line((24,605,292,605),'#53615e');d.text((24,623),'Просмотр в Blender 4.3',font=ft(15),fill=ivory);d.text((24,649),'Без интеграции в Minecraft',font=ft(14),fill=dim);d.line((24,690,291,690),'#42514f',width=3);d.line((24,690,24+267*k/314,690),gold,width=3);proc.stdin.write(im.tobytes())
proc.stdin.close()
if proc.wait()!=0:raise RuntimeError('encode')
sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-filter_threads','1','-i',str(fil),'-vf',"setpts=4*PTS,fps=24,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='0.25x':fontcolor=0xcdb37c:fontsize=18:x=235:y=202",'-an','-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p','-threads','1','-movflags','+faststart',str(slow)],check=True)
