from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys
W=Path(__file__).parent.resolve();O=W.parents[1]/'repo/art/experiments/npc-lab/batch-02/npc-004-apothecary'
def font(n,b=False,serif=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+('Serif' if serif else 'Sans')+('-Bold' if b else '')+'.ttf',n)
bg=(27,35,34);pale=(221,219,199);gold=(192,155,96);sage=(156,181,160);muted=(171,182,168)
def text(d,xy,s,n,col=pale,b=False,serif=False):d.text(xy,s,font=font(n,b,serif),fill=col)
# Real, independently framed comparison stills. No change to source pixels other than proportional scale and labels.
im=Image.new('RGB',(1400,680),bg);q=ImageDraw.Draw(im);q.rectangle((0,0,9,680),fill=gold);text(q,(35,21),'LAST CITADEL   /   NPC LAB      004',15,gold,True);text(q,(35,49),'Марек, полевой аптекарь',33,pale,False,True)
for i,(key,title) in enumerate([('front','АНФАС'),('side','ПРОФИЛЬ'),('back','СО СПИНЫ')]):
 x=35+i*452;pic=Image.open(W/(key+'.jpg')).resize((440,440),Image.Resampling.LANCZOS);im.paste(pic,(x,125));text(q,(x,585),title,16,sage,True)
q.line((35,623,1369,623),fill=(83,99,87));text(q,(35,639),'Blender 4.3.2   •   локальная проверка исходника   •   не игровой кадр',17,muted)
im.save(O/'04-аптекарь-три-ракурса.webp',quality=89)
Image.open(W/'action.jpg').save(O/'04-аптекарь-образец.webp',quality=88)
def plate(i,speed):
 im=Image.new('RGB',(1280,720),bg);q=ImageDraw.Draw(im);q.rectangle((0,0,7,720),fill=gold)
 text(q,(23,16),'LAST CITADEL     /     NPC LAB      •      TIDEWATCH',16,gold,True)
 x=820;text(q,(x,66),'04  /  ЖИТЕЛИ ПРИЛИВА',17,sage,True);text(q,(x,113),'Марек',48,pale,False,True);text(q,(x,181),'Полевой аптекарь',23,pale);q.line((x,230,1248,230),fill=(87,108,96),width=1)
 for line,y in [('Образец сухоцвета в левой руке.',257),('За спиной — винтовой гербарный',287),('пресс с бумажными вкладышами.',317)]:text(q,(x,y),line,19,muted)
 for j,(nm,cap) in enumerate([('front','ФАС'),('side','БОК'),('back','СПИНА')]):
  xx=x+j*143;pic=Image.open(W/(nm+'.jpg')).resize((134,134),Image.Resampling.LANCZOS);im.paste(pic,(xx,383));text(q,(xx,527),cap,12,sage,True)
 q.line((x,568,1248,568),fill=(87,108,96));text(q,(x,592),'BLENDER · ИСХОДНАЯ СЦЕНА',14,gold,True);text(q,(x,621),'Не игровой захват Minecraft.',17,muted)
 names=['Наблюдение','Походка с образцом','Осмотр сухоцвета','Подход и остановка'];k=0 if i<34 else 1 if i<98 else 2 if i<183 else 3
 text(q,(24,686),f'{k+1:02d} / 04   {names[k]}',18,pale,True)
 text(q,(x,682),speed+'   /   БЕЗ ЗВУКА',16,sage,True)
 return im
for n,s in [('1x','1×'),('025x','0,25×')]:
 for k,start in enumerate([0,34,98,183]):plate(start,s).save(W/f'plate-{n}-{k}.png')
