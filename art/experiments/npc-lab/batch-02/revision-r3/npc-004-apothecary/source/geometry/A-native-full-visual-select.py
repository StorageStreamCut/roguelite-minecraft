import json,csv,pathlib,hashlib
from PIL import Image,ImageDraw
q=pathlib.Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3'); out=q/'scratch/marek-R3-recovery-20270102/geometry'; prefix='Marek-R3-A-e709ceae-'; selected=[]
def sheet(name,items,crop,cols=3,wh=(410,250)):
 w,h=wh;rows=(len(items)+cols-1)//cols;im=Image.new('RGB',(cols*w,rows*h),'#141414');d=ImageDraw.Draw(im)
 for i,(take,t) in enumerate(items):
  p=q/'evidence'/(prefix+take); r=list(csv.DictReader((p/'frames.csv').open())); a=next(x for x in r if int(x['frame'])==int(t[1:])) if isinstance(t,str) else min(r,key=lambda x:abs(float(x['source_sec'])-t));f=p/f"{int(a['frame']):05}.png"; sha=hashlib.sha256(f.read_bytes()).hexdigest(); selected.append([name,take,a['frame'],a['source_sec'],sha]);v=Image.open(f).convert('RGB');W,H=v.size;v=v.crop(tuple(int(x*z) for x,z in zip(crop,(W,H,W,H))));v.thumbnail((w-3,h-22));xy=(i%cols*w,i//cols*h);im.paste(v,(xy[0]+(w-v.width)//2,xy[1]+22));d.text((xy[0]+2,xy[1]+1),f'{take} f{a["frame"]} {float(a["source_sec"]):.3f} {sha[:8]}',fill='white')
 dest=out/(name+'.jpg');assert not dest.exists();im.save(dest,quality=95);print(dest)
for v in ('1x','025x'):
 sheet('A-full-body-'+v,[('body-main-'+v,t) for t in (0.7,1.9,3.0625,3.75,7.2375,8.52917,9.0583,11.375,12.02,14.31,15.526,17.425)],(.18,.02,.82,.98),3,(400,257))
for v in ('main','right'):
 sheet('A-full-path-'+v,[('path-'+v+'-'+s,t) for s in ('1x','025x') for t in (1.7,3.75,7.2375,8.52917,8.7667,9.2875)],(0,0,1,1),3,(400,247))
for take in ('feet-walk-025x','feet-brake-turn-main-025x','feet-brake-turn-right-025x'):
 ts=(2.7,3.0625,3.4,3.75,4.2,4.6) if 'walk' in take else (7.2375,8.52917,8.7667,9.05833,9.2875,9.6)
 sheet('A-full-'+take,[(take,t) for t in ts],(.21,.08,.79,.94),3,(400,300))
sheet('A-native-worst-joints',[('feet-brake-turn-main-025x','f230'),('path-right-025x','f795'),('vial-detail-1x','f24'),('optics-detail-025x','f589'),('vial-detail-025x','f429'),('path-main-1x','f335')],(.16,.02,.84,.98),3,(400,300))
for v in ('1x','025x'):
 sheet('A-full-work-'+v,[(take+'-detail-'+v,t) for take,ts in [('optics',(11.375,12.0208,12.1,13,14.3125,14.7)),('vial',(15.526,16.05,16.55,16.95,17.425,17.5083))] for t in ts],(.20,.04,.80,.96),3,(400,300))
sheet('A-native-elbow-flicker-detail',[('elbow-check-r-flicker-vial','f'+str(x)) for x in range(1,109,9)],(.54,.42,.71,.67),3,(360,250))
(out/'A-full-visual-witness.json').write_text(json.dumps(selected,indent=2));print('witness',len(selected))