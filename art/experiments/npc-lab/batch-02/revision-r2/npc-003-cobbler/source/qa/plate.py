from PIL import Image,ImageDraw,ImageFont
import json,pathlib,sys
DARK=(21,32,35);PAPER=(232,228,213);GOLD=(203,170,102);MUTE=(163,187,180)
def font(size,bold=False): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def blit(im,src,pos,size):
 im.paste(Image.open(src).convert('RGB').resize(size,Image.Resampling.LANCZOS),pos)
def lineup(folders,out,label):
 f=[pathlib.Path(q) for q in folders];w,h=282,403;top=129;bottom=78;dst=Image.new('RGB',(6*w+46,top+h+bottom),DARK);d=ImageDraw.Draw(dst);d.text((24,16),'LASTCITADEL   /   NPC LAB      •      ПРОВЕРКА СИЛУЭТОВ',font=font(17,True),fill=GOLD);d.text((24,42),label,font=font(33,True),fill=PAPER)
 names=['Рута','Марек','Весна','Ада','Мара','Иво']
 for i,p in enumerate(f):
  x=24+i*w;pr=json.loads((p/'projection.json').read_text());h0=pr['bbox'][1][2]-pr['bbox'][0][2]
  blit(dst,p/'front.jpg',(x,top),(w-2,h));d.text((x+8,top-29),f'00{i+3} · {names[i]}',font=font(19,True),fill=PAPER);d.text((x+8,top+h+6),f'{h0:.3f} блока',font=font(17),fill=MUTE)
 d.text((24,top+h+40),'Фиксированная камера и масштаб, общий пол. Высота включает головной убор и реквизит. Blender Workbench, не Minecraft.',font=font(15),fill=MUTE);dst.save(out,quality=90,method=6)
def comparisons(before,after,out,label):
 orig=pathlib.Path(before);new=pathlib.Path(after);w,h=280,400;width=w*4+172;head=122;dst=Image.new('RGB',(width,head+2*h+76),DARK);d=ImageDraw.Draw(dst)
 d.text((24,15),'LASTCITADEL   /   NPC LAB   ·   СРАВНЕНИЕ ИСХОДНИКОВ',font=font(17,True),fill=GOLD);d.text((24,42),label,font=font(32,True),fill=PAPER)
 for i,(tag,title) in enumerate([('front','Анфас'),('profile','Профиль'),('back','Спина'),('three-quarter','Три четверти')]):
  x=146+i*w;d.text((x+8,89),title,font=font(20,True),fill=MUTE)
  for j,fold in enumerate((orig,new)):blit(dst,fold/(tag+'.jpg'),(x,head+j*h),(w-2,h))
 for j,(pref,fold) in enumerate([('ДО',orig),('ПОСЛЕ',new)]):
  b=json.loads((fold/'projection.json').read_text())['bbox'];z=b[1][2]-b[0][2];d.text((15,head+j*h+35),pref,font=font(22,True),fill=GOLD);d.text((15,head+j*h+66),f'{z:.3f} блока',font=font(15),fill=PAPER)
 d.text((24,head+2*h+23),'Одни камеры, освещение, мировая высота и масштаб. Исходные кадры Blender, не игровой клиент.',font=font(16),fill=MUTE);dst.save(out,quality=92,method=6)
if __name__=='__main__':lineup(sorted(pathlib.Path('baseline').glob('npc-*')),'baseline/R1-same-scale.webp','Пачка 02 до доработки')
