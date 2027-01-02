import json,csv,pathlib,hashlib
from PIL import Image,ImageDraw
q=pathlib.Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3'); out=q/'scratch/vesna-R3-recovery-20270102/geometry'; prefix='Vesna-R3-A-7ee65658-'; selected=[]
def sheet(name,items,crop,cols=3,wh=(400,255)):
 w,h=wh;rows=(len(items)+cols-1)//cols;im=Image.new('RGB',(cols*w,rows*h),'#141414');d=ImageDraw.Draw(im)
 for i,(take,t) in enumerate(items):
  p=q/'evidence'/(prefix+take); r=list(csv.DictReader((p/'frames.csv').open())); a=next(x for x in r if int(x['frame'])==int(t[1:])) if isinstance(t,str) else min(r,key=lambda x:abs(float(x['source_sec'])-t));f=p/f"{int(a['frame']):05}.png"; sha=hashlib.sha256(f.read_bytes()).hexdigest(); selected.append([name,take,a['frame'],a['source_sec'],sha]);v=Image.open(f).convert('RGB');W,H=v.size;v=v.crop(tuple(int(x*z) for x,z in zip(crop,(W,H,W,H))));v.thumbnail((w-3,h-22));xy=(i%cols*w,i//cols*h);im.paste(v,(xy[0]+(w-v.width)//2,xy[1]+22));d.text((xy[0]+2,xy[1]+1),f'{take} f{a["frame"]} {float(a["source_sec"]):.3f} {sha[:8]}',fill='white')
 dest=out/(name+'.jpg');assert not dest.exists();im.save(dest,quality=95);print(dest)
for v in ('1x','025x'):
 sheet('A-full-body-'+v,[('body-main-'+v,t) for t in (.7,1.9,3.2542,6.4375,7.5917,7.8625,8.2958,8.8417,11.0667,13.1583,15.7917,17.4875)],(.1,.02,.9,.98))
for v in ('main','opposite'):
 sheet('A-full-path-'+v,[('path-'+v+'-'+s,t) for s in ('1x','025x') for t in (1.7,3.2542,6.4375,7.8625,8.2958,9.24)],(0,0,1,1))
for take in ('feet-walk-025x','feet-brake-turn-main-025x','feet-brake-turn-opposite-025x'):
 ts=(2.65,3.025,3.2542,3.5667,4.2,4.6) if 'walk' in take else (6.4375,7.5917,7.8625,8.2958,8.5083,8.8417)
 sheet('A-full-'+take,[(take,t) for t in ts],(.04,.04,.96,.96))
for v in ('1x','025x'):
 sheet('A-full-work-'+v,[(take+'-'+v,t) for take,ts in [('glass-detail',(11.0667,11.45,12.35,13.1583)),('pipe-wide',(14.55,15.7917,16.35,17.4875)),('pipe-detail',(15.7917,16,16.4792,17.4875))] for t in ts],(.1,.03,.90,.97))
sheet('A-native-elbow-flicker-detail',[('elbow-inspect-l-flicker-glass','f'+str(x)) for x in range(1,80,7)],(.25,.36,.45,.75),3,(400,290))
sheet('A-native-elbow-flicker-alt',[('elbow-inspect-l-flicker-glass-alt','f'+str(x)) for x in range(1,78,8)],(.27,.20,.63,.70),3,(400,260))
(out/'A-full-visual-witness.json').write_text(json.dumps(selected,indent=2));print('witness',len(selected))