from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
d=Path.cwd();font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for speed,rate in [('1x','1×'),('025x','0,25×')]:
 a=Image.new('RGB',(1280,720),'#19272b');dr=ImageDraw.Draw(a);x=754
 def txt(y,s,size,col='#e9e0ca',b=False):dr.text((x,y),s,font=ImageFont.truetype(bold if b else font,size),fill=col)
 dr.rectangle((720,0,724,720),fill='#aa8357');dr.line((x,63,1245,63),fill='#61736f',width=1)
 txt(26,'LAST CITADEL     /     NPC LAB  005',18,'#c7ae83',True);txt(85,'Весна Угольная',48,b=True);txt(148,'Стеклодув',26,'#a4c5b8')
 txt(215,'Движение в Blender 4.3.2   ·   '+rate,20);txt(253,'Старт, три цикла шага, остановка.',18,'#bbc7bc');txt(283,'Затем Весна поворачивает флакон на свет.',16,'#bbc7bc')
 for i,n in enumerate(['front','left','back']):
  im=Image.open(d/(n+'.png')).convert('RGB');im.thumbnail((150,207),Image.Resampling.LANCZOS);a.paste(im,(x+i*165,364))
  dr.text((x+i*165,555),['ФАС','ПРОФИЛЬ','СПИНА'][i],font=ImageFont.truetype(font,14),fill='#a4c5b8')
 dr.line((x,614,1245,614),fill='#61736f',width=1);txt(640,'Экспериментальная сцена, не запись Minecraft.',15,'#afbcba')
 a.save(d/('card-'+speed+'.png'))
