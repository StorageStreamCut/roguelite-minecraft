from choreograph import *
from PIL import Image,ImageDraw
from itertools import product
from collections import Counter
import math
here=Path(__file__).parent
j=json.loads(Path(sys.argv[1]).read_text());app=ChimneySweep(j);P=app.P;nodes=app.N;boxes=app.B;D=json.loads(Path(sys.argv[2]).read_text())['clips'];corners=vec(list(product([-1,1],repeat=3)));pal={'skin':'#AB7360','skinlight':'#B78C6B','madder':'#74394A','wine':'#542C38','brass':'#B4934F','linen':'#C9B997','smock':'#3A484F','hair':'#4F362D','silver':'#988478','harness':'#5B4335','apron':'#703F28','scarf':'#BA8D47','scarfband':'#A67B38','sole':'#392E27','boot':'#644736','welt':'#BF935D','flax':'#BCB087'}
def fk(f,tra):
 E={};G={}; W=ry(tra['yaw']);wp=vec(tra['p']);J=I
 for k in nodes:
  parent=nodes[k]['parent'];r=rot(f['r'].get(k,[0,0,0]));p=vec(f['p'].get(k,[0,0,0]))
  if not parent:E[k]=wp+W.apply(P[k]+p);G[k]=W*r
  else:E[k]=E[parent]+G[parent].apply(P[k]-P[parent]+p);G[k]=G[parent]*r
 return E,G
def oriented(E,G,b):
 k=b['b'];c=E[k]+G[k].apply(vec(b['c'])-P[k]);A=(G[k]*rot(b.get('r',[0,0,0]))).as_matrix();h=vec(b['s'])*.5
 return c,A,h
def intersection(A,B):
 c,a,h=A;d,b,j=B;n=d-c;aabb1=np.abs(a)@h;aabb2=np.abs(b)@j
 if np.any(np.abs(n)>aabb1+aabb2):return 0.
 axes=[*a.T,*b.T]+list(np.cross(a.T[:,None,:],b.T[None,:,:]).reshape(9,3));mins=1e5
 for v in axes:
  normv=norm(v)
  if normv<1e-5:continue
  v=v/normv;t=np.abs(v@a)@h+np.abs(v@b)@j-abs(v@n)
  if t<=0:return 0.
  mins=min(mins,t)
 return float(mins)
def paint(im,draw,dat,ox,oy,scale=5,ang=.38):
 # Software FK diagram for troubleshooting only. Genuine render belongs to QA.
 ca,sa=math.cos(ang),math.sin(ang); f=vec([sa,.09,-ca]);camx=vec([ca,0,sa]);camy=unit(np.cross(camx,f));faces=[]
 for b,(c,a,h) in zip(boxes,dat):
  v=c+(a@(corners*h).T).T;col=pal.get(b.get('m',''),'#786650');col=np.array(tuple(bytes.fromhex(col[1:])),dtype=float)
  for ax in range(3):
   for s in [-1,1]:
    if (s*a[:,ax])@f<=0:continue
    ix=np.flatnonzero(corners[:,ax]==s);vv=v[ix];xy=np.stack((vv@camx,-vv@camy),axis=1);aa=np.arctan2(*(xy-xy.mean(0)).T[::-1]);xy=xy[np.argsort(aa)]*scale+[ox,oy];faces.append((vv.mean(0)@f,xy,tuple((col*(.80+.19*max(0,(s*a[:,ax])@vec([-.4,.7,-.6])))).astype(int))))
 for _,xy,col in sorted(faces,key=lambda v:v[0]):draw.polygon([tuple(pt) for pt in xy],fill=col)
intervals={'idle':[0,.4,.7,.95],'start':[0,.28,.59,1],'walk':[0,.22,.52,.79],'stop':[0,.30,.71,1],'turn':[0,.30,.56,.83],'sight_flue':[.04,.26,.56,.82],'test_brush':[.08,.27,.54,.67]};height=233;sheet=Image.new('RGB',(800,len(D)*height),'#343a3b');draw=ImageDraw.Draw(sheet);summary={}
for row,(name,cl) in enumerate(D.items()):
 counts=Counter();deep={};mny=1e5;tool_y=1e5;stands=0;worst=0;floor=0;step_mins={};drifts={};prev={}
 for i,(frame,tr) in enumerate(zip(cl['frames'],cl['trajectory'])):
  E,G=fk(frame,tr);data=[oriented(E,G,b) for b in boxes];t=frame['t']
  # Foot sole plate, toe and heel edges are tracked in world space with the root path applied once.
  for sd in ('r','l'):
   shoe='shoe_'+sd;L=[];vz=app.soles[sd]
   for tag,off in [('toe',vz[1]),('heel',vz[2])]:
    point=E[shoe]+G[shoe].apply(vec([0,vz[0]-P[shoe][1],off]));L.append(float(point[1]));mny=min(mny,point[1]);key=(sd,tag)
    if point[1]<.004 and point[1]>-.03:
     if key in prev:drifts[key]=max(drifts.get(key,0),norm(point-prev[key])/16)
     else:prev[key]=point.copy()
    else:prev.pop(key,None)
   gap=min(L);floor+=gap<.004;step_mins[sd]=max(step_mins.get(sd,0),gap)
  # precomputed world broad-phase: specimen and each hand against head, torso, pack and the other hand
  active=[];target=[]
  for ai,b in enumerate(boxes):
   if b['b'] in ('flue_brush','spring_test','rodcase','grip_l','grip_r'):active.append(ai)
   if b['b'] in ('head','cap','hair','torso','coat','scarf','pelvis','belt','back','thigh_l','thigh_r','shin_l','shin_r','shoe_l','shoe_r','flue_brush','spring_test','rodcase','grip_r','grip_l','lower_r','lower_l','upper_r','upper_l'):target.append(ai)
  for ai in active:
   if boxes[ai]['b'] in ('flue_brush','spring_test'):tool_y=min(tool_y,float(data[ai][0][1]-(np.abs(data[ai][1])@data[ai][2])[1]))
  cc=np.stack([x[0] for x in data]); ext=np.stack([np.abs(x[1])@x[2] for x in data])
  seen=set()
  for ai in active:
   b=boxes[ai]
   hits=np.flatnonzero(np.all(np.abs(cc-cc[ai])<=ext+ext[ai],axis=1))
   for bi in hits:
    if bi not in target or bi==ai:continue
    o=boxes[bi]
    if b['b']==o['b']:continue
    pairnodes={b['b'],o['b']}
    if pairnodes in ({'flue_brush','grip_r'},{'spring_test','flue_brush'},{'grip_r','lower_r'},{'grip_l','lower_l'},{'rodcase','back'},{'rodcase','coat'},{'rodcase','torso'},{'rodcase','belt'}):continue
    if name=='sight_flue' and pairnodes=={'grip_l','cap'}:
     obj=b if b['b']=='cap' else o
     if any(q in obj['n'].lower() for q in ('visor','brim','peak','bill')):continue # actual shade contact measured separately
    if name=='test_brush' and pairnodes in ({'grip_l','spring_test'},{'grip_l','flue_brush'}):
     obj=b if b['b']!='grip_l' else o
     if obj['b']=='spring_test' or any(q in obj['n'].lower() for q in ('ferrule','collar','hub')):continue
    pair=tuple(sorted((ai,bi)))
    if pair in seen:continue
    seen.add(pair)
    d=intersection(data[ai],data[bi])
    if d>.075:
     key=(b['n'],o['n']);counts[key]+=1;deep[key]=max(deep.get(key,0),d)
  for col,u in enumerate(intervals[name]):
   if i==round(u*(len(cl['frames'])-1)):
    # Follow only translation for this diagnostic. Official foot evidence must be fixed in the world.
    cut=[(c-vec(tr['p']),a,h) for c,a,h in data];paint(sheet,draw,cut,96+col*200,row*height+height-8,6.0);draw.text((col*200+3,row*height+1),f'{name} {t:.2f}s',fill='white')
 summary[name]={'floor_min_blocks':float(mny/16),'tool_floor_min_blocks':float(tool_y/16),'max_contact_anchor_drift_blocks':max(drifts.values(),default=0),'lift_peaks':{k:round(v/16,5) for k,v in step_mins.items()},'selected_collisions':[{'parts':k,'frames':n,'max_overlap_model_units':round(deep[k],3)} for k,n in counts.most_common(12)]}
 print(name,summary[name],flush=True)
sheet.save(here/'motion-study.jpg',quality=90);(here/'motion-checks.json').write_text(json.dumps(summary,indent=2))
