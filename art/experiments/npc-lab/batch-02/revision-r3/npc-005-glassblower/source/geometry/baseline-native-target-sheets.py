import json,pathlib,hashlib
from PIL import Image,ImageDraw
p=pathlib.Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3\scratch\vesna-R3-recovery-20270102'); rows=json.loads((p/'motion/capture-baseline/target-index.json').read_text(encoding='utf-8-sig'))['targets']; assert len(rows)==79
for k in range(0,len(rows),9):
 out=Image.new('RGB',(1260,3*270),'#151515');d=ImageDraw.Draw(out)
 for i,r in enumerate(rows[k:k+9]):
  q=Image.open(r['frame']).convert('RGB');w,h=q.size;q.thumbnail((415,245));x=(i%3)*420;y=(i//3)*270;out.paste(q,(x+(420-q.width)//2,y+22));d.text((x+4,y+2),r['take'].split('Vesna-R2-5d0da9de-')[1]+' '+str(round(r['actual'],5))+' '+r['sha256'][:8],fill='white');assert hashlib.sha256(pathlib.Path(r['frame']).read_bytes()).hexdigest()==r['sha256']
 dest=p/'geometry'/f'baseline-native-target-{k//9+1:02}.jpg'; assert not dest.exists();out.save(dest,quality=95);print(dest)