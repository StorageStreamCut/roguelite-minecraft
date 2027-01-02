import json,csv,pathlib,hashlib
from PIL import Image,ImageDraw
q=pathlib.Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3'); out=q/'scratch/ada-R3-recovery-20270102/geometry'; prefix='Ada-R3-A-c2ed94b4-'
def sheet(name,items,crop,cols=3,wh=(400,255)):
 dest=out/(name+'.jpg');wit=out/(name+'-witness.json')
 if dest.exists() and wit.exists():return
 for take,t in items:
  p=q/'evidence'/(prefix+take); st=p/'status.txt'
  if not st.exists() or not st.read_text().startswith('complete'):return
 w,h=wh;rows=(len(items)+cols-1)//cols;im=Image.new('RGB',(cols*w,rows*h),'#141414');d=ImageDraw.Draw(im);selected=[]; cache={}
 for i,(take,t) in enumerate(items):
  p=q/'evidence'/(prefix+take)
  if take not in cache:
   with open(p/'frames.csv') as f:
    rr=csv.reader(f); cs=next(rr);ix=[cs.index(z) for z in ('frame','source_sec','clip','pose_sha256')];cache[take]=[{k:v for k,v in zip(('frame','source_sec','clip','pose_sha256'),[x[j] for j in ix])} for x in rr]
  r=cache[take];a=min(r,key=lambda x:abs(float(x['source_sec'])-t));assert a['pose_sha256']=='78ab8bed4b304ab843643965d31fedc5dae64c265d1790aa4c9d99bd2ddeb419';f=p/f"{int(a['frame']):05}.png"; sha=hashlib.sha256(f.read_bytes()).hexdigest(); selected.append([name,take,a['frame'],a['source_sec'],sha]);v=Image.open(f).convert('RGB');W,H=v.size;v=v.crop(tuple(int(x*z) for x,z in zip(crop,(W,H,W,H))));v.thumbnail((w-3,h-22));xy=(i%cols*w,i//cols*h);im.paste(v,(xy[0]+(w-v.width)//2,xy[1]+22));d.text((xy[0]+2,xy[1]+1),f'{take} f{a["frame"]} {float(a["source_sec"]):.3f} {sha[:8]}',fill='white')
 assert not dest.exists() and not wit.exists();im.save(dest,quality=95);wit.write_text(json.dumps(selected,indent=2));print(dest.name,len(selected))
for v in ('1x','025x'):
 sheet('A-full-body-'+v,[('body-main-'+v,t) for t in (.7,1.9,3.3458,4.0667,7.75,9.3875,9.8667,10.5542,12.2542,12.5167,17.4583,18.86,19.4292,20.72,22.1)],(.1,.02,.9,.98))
for v in ('main','opposite'):
 for s in ('1x','025x'):
  sheet('A-full-path-'+v+'-'+s,[('path-'+v+'-'+s,t) for t in (1.7,2.4,3.3458,4.0667,7.75,9.25,9.3875,9.7,10.5542,10.92)],(0,0,1,1))
for take in ('feet-walk-025x','feet-brake-turn-main-025x','feet-brake-turn-opposite-025x'):
 ts=(1.8,2.25,2.9,3.275,3.3458,3.9833,4.0667,5.25,5.72) if 'walk' in take else (7.2,7.75,8.35,8.55,9.25,9.3875,9.7,9.8667,10.5542,10.92)
 sheet('A-full-'+take,[(take,t) for t in ts],(.04,.04,.96,.96))
for v in ('1x','025x'):
 sheet('A-full-comb-'+v,[('comb-detail-'+v,t) for t in (11.03,12.2542,12.5167,12.75,13.33,13.5958,14.7,15.2,15.9)],(.1,.03,.90,.97))
 sheet('A-full-smoker-'+v,[('smoker-wide-'+v,t) for t in (16.15,17,17.2417,17.4583,17.77,18.075,18.36,18.86,19.4292,19.55,20.6)],(.1,.03,.90,.97))
 sheet('A-full-pump-'+v,[('pump-detail-'+v,t) for t in (16.8,17.0,17.24,17.4583,17.65,17.77,18.075,18.36,18.65,18.86,19.4292,19.55,19.85)],(.30,.04,.70,.84),3,(400,400))
sheet('A-full-pump-temporal-first',[('pump-detail-025x',17.5+i*.05) for i in range(13)],(.36,.10,.59,.37),4,(300,225))
sheet('A-full-pump-temporal-second',[('pump-detail-025x',18.65+i*.05) for i in range(13)],(.36,.10,.59,.37),4,(300,225))
