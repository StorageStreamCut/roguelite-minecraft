"""One projection for the entire accepted lab batch. No normalizing each individual model."""
import json,sys,pathlib
from PIL import Image,ImageDraw
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import plate
ROOT=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]).resolve();out.mkdir(exist_ok=True,parents=True)
ids=['003','004','005','006','007','008'];names=['Рута','Марек','Весна','Ада','Мара','Иво']
now=[ROOT/i/'qa/captures/neutral' for i in ids];before=[next((ROOT/'006/qa/baseline').glob('npc-006-*')) if i=='006' else next((ROOT/'003/qa/baseline').glob('npc-'+i+'-*')) for i in ids]
def read(arr):
 ret=[json.load(open(d/'projection.json')) for d in arr]
 assert all(x['world_target'][2]==1.09 and x['pixels_per_block']==240 and x['height_field_blocks']==2.5 for x in ret),ret
 for e in arr:
  ims=[Image.open(e/(n+'.jpg')).convert('RGB') for n in ('front','profile','back','three-quarter')];assert all(x.size==(420,600) for x in ims);assert len({x.tobytes() for x in ims})==4
 return ret
m=read(now);b=read(before);faces=[('front','Анфас'),('profile','Профиль'),('back','Спина'),('three-quarter','Три четверти')]
for n,title in faces:
 im=Image.new('RGB',(1748,610),plate.DARK);dr=ImageDraw.Draw(im);dr.text((22,12),'LASTCITADEL    /    LAB 02 · R2',font=plate.font(17,True),fill=plate.GOLD);dr.text((22,38),'Одна городская улица. Шесть разных силуэтов.   /   '+title,font=plate.font(30,True),fill=plate.PAPER)
 for i,d in enumerate(now):
  x=26+285*i;dr.text((x+5,91),ids[i]+' · '+names[i],font=plate.font(19,True),fill=plate.MUTE);src=Image.open(d/(n+'.jpg'));im.paste(src.resize((280,400),Image.Resampling.LANCZOS),(x,126));h=m[i]['bbox'][1][2]-m[i]['bbox'][0][2];dr.text((x+6,532),(f'{h:.3f} блока · со штангами' if ids[i]=='008' else f'{h:.3f} блока · габарит'),font=plate.font(16),fill=plate.PAPER)
 dr.text((22,575),'Единый пол, свет, масштаб и камера. Реальные сцены Blender; без подгонки по росту.',font=plate.font(16),fill=plate.MUTE);im.save(out/('batch-R2-'+n+'.webp'),quality=92)
im=Image.new('RGB',(1756,943),plate.DARK);d=ImageDraw.Draw(im);d.text((24,12),'LASTCITADEL    /    ЭКСПЕРИМЕНТАЛЬНАЯ ЛАБОРАТОРИЯ',font=plate.font(18,True),fill=plate.GOLD);d.text((24,37),'Все шесть · R1 и R2 при одном масштабе',font=plate.font(31,True),fill=plate.PAPER)
for j,(lab,row) in enumerate([('R1 · до доработки',before),('R2 · после доработки',now)]):
 y=83+414*j;d.text((24,y),lab,font=plate.font(20,True),fill=plate.GOLD)
 for k,f in enumerate(row):
  x=26+k*286;src=Image.open(f/'three-quarter.jpg');im.paste(src.resize((249,356),Image.Resampling.LANCZOS),(x,y+34));d.text((x,y+390),ids[k]+' · '+names[k],font=plate.font(15,True),fill=plate.PAPER)
d.text((24,915),'Мировая высота поля 2,50 блока. Неподвижная нейтральная поза, одинаковый свет и один угол 35°. Blender, не Minecraft.',font=plate.font(16),fill=plate.MUTE);im.save(out/'batch-R1-R2-six.webp',quality=92)
