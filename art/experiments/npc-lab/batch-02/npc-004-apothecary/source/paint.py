from shape import *
def color(c,d):return tuple(max(0,min(255,round(v+d))) for v in c)
def tex(part,side,w,h):
 c=pal[part['m']]; m=part['m'];n=part['n'];rng=random.Random(uid(str((n,side,w,h,m))))
 im=Image.new('RGB',(w,h),c);pix=im.load()
 cloth=m in ('under','tunic','cloth','cloak','lightcloth','linen','scarf','hem','stain');leather=m in ('strap','edge','shoe','sole','belt');metal=m in ('gold','metal','darkmetal','badge')
 for y in range(h):
  for x in range(w):
   light=5*(1-y/max(1,h-1))+(2 if x%max(2,w//4 or 1)==0 else 0)
   if cloth:light+=(-3 if (x+y)%3==0 else 1)+(1 if y%2==0 else -1)+2*sin(x*1.1+y*.28)
   if leather:light+=1.9*sin(y*.72+x*.23)+rng.choice([-3,-1,0,1,1,4])
   if metal:light+=13*cos((x+y*.6)/max(1,w)*pi*2)
   if m in ('hair','silver'):light+=7*sin((x+y//3)*1.3)+rng.randint(-2,3)
   if m in ('leaf','stem','wood','wooddark'):light+=5*sin(y*1.7+x*.2)
   if m in ('jade','ink','amber','glass'):light+=12 if x<w*.3 else -8 if x>w*.7 else 0
   pix[x,y]=color(c,light+rng.choice([-2,-1,0,1,2]))
 d=ImageDraw.Draw(im)
 if cloth and min(w,h)>5 and side in ('north','south','east','west'):
  if n in ('left wrap front','right wrap front','quilted doublet','split indigo coat tail'):
   for x in range(2,w-1,max(4,w//3)):d.line([(x,1),(x-1,h//3),(x+1,2*h//3),(x,h-2)],fill=color(c,-8));d.line([(x+1,2),(x,h//3)],fill=color(c,8))
  elif m in ('scarf','linen','cloak','lightcloth'):
   for y in range(3,h-2,5):d.line([(1,y),(w//2,y+2),(w-2,y)],fill=color(c,-8))
 if m in ('hem','lightcloth') and side in ('north','south','east','west') and w>=7:
  d.line((0,h-2,w,h-2),fill=color(c,-16))
  for x in range(1,w-1,4):d.point((x,max(0,h-3)),fill=pal['badge']);d.point((x+1,max(0,h-4)),fill=color(c,22))
 if leather and min(w,h)>3:
  d.line((1,1,w-2,1),fill=color(c,9))
  if 'flap' in n or 'baldric' in n or 'girdle' in n:
   for x in range(1,w-1,3):d.point((x,h-2),fill=color(c,25))
 if m=='paper' and side in ('east','west','up'):
  for y in range(2,h,3):d.line((0,y,w-1,y),fill=color(c,-19))
 if n=='painted face':
  if side=='north':
   a=Image.new('RGB',(32,32),c);g=ImageDraw.Draw(a);g.rectangle((0,0,31,4),fill=pal['hair'])
   g.polygon([(0,3),(10,3),(4,7),(0,10)],fill=pal['hair']);g.polygon([(24,3),(31,3),(31,10),(28,8)],fill=pal['hair'])
   g.polygon([(1,10),(5,13),(4,21),(9,24),(5,28),(1,26)],fill=color(c,-10));g.polygon([(30,10),(26,16),(28,21),(24,24),(28,27),(31,24)],fill=color(c,-9))
   for x,y in [(4,10),(20,10)]:
    g.rectangle((x,y,x+7,y+1),fill=pal['brow']);g.line((x+1,y-1,x+6,y-2),fill=pal['silver']);g.rectangle((x+1,y+3,x+7,y+5),fill=pal['eye']);g.rectangle((x+4,y+2,x+6,y+5),fill=pal['pupil']);g.point((x+4,y+3),fill=pal['paper']);g.line((x+2,y+7,x+7,y+7),fill=color(c,-14))
   g.line((12,8,15,8),fill=color(c,-12));g.line((14,6,19,6),fill=color(c,-8));g.rectangle((13,19,18,20),fill=color(c,-17))
   g.polygon([(8,23),(15,21),(17,22),(22,22),(25,24),(19,24),(15,23),(11,25),(8,25)],fill=pal['hair']);g.line((12,26,20,26),fill=pal['lip'])
   for j in range(37):
    x,y=rng.randint(2,29),rng.randint(21,31)
    if y>28 or x<6 or x>25:g.point((x,y),fill=color(pal['hair'],12))
   g.line((2,18,5,19),fill=color(c,10));g.line((26,18,29,17),fill=color(c,8));im=a.resize((w,h),Image.Resampling.NEAREST)
  elif side in ('east','west','south'):
   d.rectangle((0,0,w-1,h//5),fill=pal['hair'])
   if side=='south':
    for xx in range(w):
     length=int(h*(.55+.05*sin(xx*.33)+.025*cos(xx*.99)));base=pal['hair']
     for yy in range(length):
      curve=xx+yy*.34;val=4*sin(curve*2.7)+4*cos(yy*.34)+3*sin(yy*.18+xx*.41);im.putpixel((xx,yy),color(base,val))
     if xx%6 in (0,1):d.point((xx,length-2),fill=color(base,14))
    for k in range(8):
     xx=int((k+.3)*w/8);yy=int(h*(.18+.10*sin(k*.95)));d.line((xx,yy,xx+2,yy-3),fill=color(pal['hair'],16))
 return im
faces=('north','south','west','east','up','down');todo=[]
for i,p in enumerate(parts):
 p['uv']={}
 for si,n in enumerate(faces):
  w,h,z=p['s'];u,v=(w,h) if si<2 else (z,h) if si<4 else (w,z);density=4.5 if p['n']=='painted face' else 3;a,b=max(2,round(u*density)),max(2,round(v*density));todo.append((a,b,i,n))
todo.sort(key=lambda t:(-t[1],-t[0],t[2],t[3]));width=512;x=1;y=1;line=0
for a,b,i,n in todo:
 if x+a+1>width:x=1;y+=line+2;line=0
 parts[i]['uv'][n]=[x,y,x+a,y+b];x+=a+2;line=max(line,b)
height=2**math.ceil(math.log2(y+line+1));atlas=Image.new('RGB',(width,height),(48,42,45))
for a,b,i,n in todo:
 xx,yy,_,_=parts[i]['uv'][n];im=tex(parts[i],n,a,b);atlas.paste(im,(xx,yy));atlas.paste(im.crop((0,0,a,1)),(xx,yy-1));atlas.paste(im.crop((0,b-1,a,b)),(xx,yy+b));atlas.paste(im.crop((0,0,1,b)),(xx-1,yy));atlas.paste(im.crop((a-1,0,a,b)),(xx+a,yy))
atlas.save(OUT/'apothecary-atlas.png')
