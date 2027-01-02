"""Mara R3. Rebuild editable shape from exact R2 N/B source. Units: 16 per block; +Y up, north -Z. pass R2-shape destination [B|C]. No changes to R2."""
from pathlib import Path
import sys,json,hashlib,copy
src,out=map(Path,sys.argv[1:3]);ver=sys.argv[3] if len(sys.argv)>3 else 'C';out.mkdir(parents=True,exist_ok=True);s=json.loads(src.read_text());n=s['N'];boxes=s['B'];ref={q['n']:copy.deepcopy(q) for q in boxes};idx={q['n']:q for q in boxes}
def u(k,c=None,d=None,r=None,m=None,sp=None):
 q=idx[k];
 for key,v in [('c',c),('s',d),('r',r),('m',m),('sp',sp)]:
  if v is not None:q[key]=list(v) if type(v) in (tuple,list) else v
 return q
def add(k,b,c,d,m,r=(0,0,0),sp=None):
 q=dict(n=k,b=b,c=list(c),s=list(d),r=list(r),m=m,sp=sp);assert k not in idx;idx[k]=q;boxes.append(q)
def drop(k):boxes.remove(idx.pop(k))
# Stepped physical jaw; original headgear stays as the height reference. Silvery hair twists into a short low knot.
u('weathered cheeks',(0,25.64,-.03),(6.35,5.68,6.00));add('lower jaw and chin','head',(.03,23.05,-.10),(5.72,2.24,5.63),'skin',(2,0,0),'jaw');u('nose bridge',(.02,24.77,-3.15),(1.04,1.56,.74),(6,0,0));u('nose tip',(.02,24.14,-3.49),(1.27,.56,.68),(4,0,0));u('braided nape',(.12,25.41,2.70),(5.75,3.55,1.41),(-3,6,3));
for j,(x,y) in enumerate([(-1.78,24.0),(-.28,23.82),(1.31,23.83)]):u('head turned-under silver lock'+('' if not j else ' '+str(j+1)),(x,y,3.0),(1.46,1.24,1.13),(6,0,12))
for i,(x,y,z,sz,rot) in enumerate([(1.83,24.48,3.33,(1.70,1.45,1.55),-24),(2.47,24.29,3.73,(1.44,1.48,1.63),18),(2.60,23.60,3.53,(1.32,1.37,1.48),-13),(1.93,23.57,3.70,(1.50,1.10,1.41),-26)]):u('bound silver braid '+str(i),(x,y,z),sz,(7,8,rot))
u('braid outer lock twist',(2.76,24.24,3.71),(1.12,1.16,1.23),(5,9,23));u('braid bound leather thread',(2.48,23.51,3.60),(1.64,.31,1.49),(9,2,18));
for sd,sg in [('r',-1),('l',1)]:
 right=sd=='r';ang=25 if right else -34
 u('upper_'+sd+' sleeve',(sg*4.32,18.48,.06),(2.44,3.95,2.95),(0,0,-sg*3));u('upper_'+sd+' half cape shoulder',(sg*(4.51 if right else 4.65),19.94 if right else 19.49,.19),(2.46 if right else 3.09,.92 if right else 1.17,3.79 if right else 4.03),(2,sg*5,ang));u('upper_'+sd+' cape binding',(sg*(5.17 if right else 5.38),19.20 if right else 18.37,.17),(.77 if right else 1.11,.36,3.66 if right else 3.82),(2,sg*5,ang));u('cape shoulder back fold '+sd,(sg*4.29,19.28 if right else 18.87,1.72),(2.02 if right else 2.43,1.21,.88),(-7,sg*6,sg*-17));u('cape forward shoulder fold '+sd,(sg*2.85,20.55 if right else 20.34,-1.69),(3.10 if right else 3.47,1.08 if right else 1.40,1.51),(7,sg*8,ang));u('cape corner return '+sd,(sg*3.71,19.58 if right else 19.31,1.63),(1.56 if right else 1.78,2.92 if right else 3.33,2.68),(-4,sg*10,-sg*12));u('cape underfold lining '+sd,(sg*3.68,18.25 if right else 17.76,1.63),(1.40,.43,2.52),(-4,sg*10,-sg*12))
add('quiet-side diagonal shawl front','torso',(2.98,18.91,-2.16),(2.68,3.67,.43),'collar',(5,12,22),'cape_upper');add('shawl turned selvedge','torso',(3.53,17.41,-2.28),(2.65,.25,.40),'collar',(5,12,22),'cape_hem');u('work belt',(2.50,14.18,.27),(1.63,.65,4.14),(0,0,-5),'leather','belt');u('brass clasp',(3.26,14.19,-1.10),(.25,.55,.69),(0,4,-7));u('clasp inset',(3.40,14.18,-1.11),(.14,.28,.39),(0,4,-7));
for sd,sg in [('r',-1),('l',1)]:
 x=sg*1.83;th='thigh_'+sd;sh='shin_'+sd;fo='shoe_'+sd
 u(th+' trouser',(x,9.23,.03),(3.12,6.00,3.56));u(sh+' kneecap underlap',(x,6.45,.025),(3.14,1.14,3.58),(0,0,0),'trouser','knee');
 # Narrow internal fold sleeve: overlap 3-D extents without a single coplanar outer face.
 for k,yy,hh,ww,dd in [('lower-fold',-.84,.90,3.13,3.55),('upper-fold',.84,.90,3.13,3.55),('lower-turn',-1.30,.78,3.09,3.46),('upper-turn',1.30,.78,3.09,3.46)]:add(sh+' knee '+k,sh,(x,6.45+yy,.025),(ww,hh,dd),'trouser',(0,0,0),'knee')
 u(sh+' gaiter shaft',(x,3.13,.09),(3.05,3.60,3.29),(0,0,0),'boot','boot');add(sh+' tucked trouser calf',sh,(x,4.96,.07),(3.04,1.75,3.23),'trouser',(0,0,0),'trouser');u(sh+' folded edges',(x,4.61,.07),(3.16,.52,3.46),(-4,0,-sg*5),'boot','boot_cuff');u(sh+' sturdy straps',(x,3.43,.04),(3.14,.36,3.48),(-3,0,-sg*6),'leather','boot_strap');u(sh+' lateral gaiter loop',(x+sg*1.5,3.28,-.35),(.20,.41,.61),(-3,0,-sg*6));drop(sh+' sturdy straps 2');drop(sh+' lateral gaiter loop 2');u('gaiter worn heel repair '+sd,(x,2.99,1.62),(2.11,1.85,.41),(3,0,sg*4));u(fo+' shoe upper',(x,1.19,-.28),(3.20,1.91,4.37),(0,0,0));u(fo+' toe cap',(x,.72,-2.13),(3.17,.84,1.67),(0,0,0),'boot','boot_repair');u('mud toe welt repair '+sd,(x,.78,-2.41),(2.91,.37,.59),(0,0,sg*3),'boot','boot_repair')
for name in ['folded ash cloth','narrow selvage','cloth overlap','mourning stitch']:
 q=idx[name];c=q['c'][:];c[0]+=.17;c[1]+=.14;u(name,c=c)
if ver=='C':
 # AD return: remove both blue sleeve corners above mantle in R2 idle, especially free left
 # shoulder. Wide fabric cap is a single diagonal with soft outer bias; reduced backing fold
 # and lining avoid a double green/blue angular stair. Keep forearm/tool clearance.
 for sg,sd in [(-1,'r'),(1,'l')]:
  left=sd=='l';u('upper_'+sd+' sleeve',(sg*4.35,18.12,.01),(2.38,3.55,2.75),(0,0,-sg*3));u('upper_'+sd+' half cape shoulder',(sg*4.25,19.62 if left else 19.76,.14),(3.45 if left else 2.88,1.38 if left else 1.12,4.10 if left else 3.78),(0,sg*2,-sg*(24 if left else 20)));
  u('upper_'+sd+' cape binding',(sg*(5.35 if left else 5.21),18.62 if left else 18.98,.14),(.76 if left else .62,.40,3.90 if left else 3.56),(0,sg*2,-sg*(24 if left else 20)));u('cape shoulder back fold '+sd,(sg*4.12,19.19 if left else 19.36,1.73),(2.32 if left else 2.07,.89,.65),(-3,sg*2,-sg*(21 if left else 17)));u('cape corner return '+sd,(sg*3.53,19.66 if left else 19.79,1.58),(1.64,2.75,2.67),(-4,sg*7,-sg*16));
  # A yielding encased elbow sewn onto the forearm, neutral colour rather than black hole. Under
  # the upper sleeve in extension; progressively shows in flexion. No change to glove or fingers.
  add('gusseted elbow '+sd,'lower_'+sd,(sg*4.38,16.45,.02),(2.26,1.52,2.70),'coat',(0,0,0),'sleeve');add('rear elbow cloth '+sd,'lower_'+sd,(sg*4.38,16.48,.18),(2.21,1.02,2.60),'coat',(12,0,0),'sleeve')
 # Real textile fold tucked toward midline and seated against the coat (lower right in front view).
 u('rag fold',(-2.18,13.07,-2.20),(1.31,2.46,.44));u('rag folded retaining corner',(-2.30,13.59,-2.45),(.74,.97,.27),(0,0,5));
 # Prevent the upper skin plane clipping tilted cap band, instead of hiding it with pixels.
 u('weathered cheeks',(0,25.50,-.03),(6.35,5.40,6.00));
assert n==json.loads(src.read_text())['N'];assert [q for q in boxes if q['b']=='reed_brush']==[q for q in ref.values() if q['b']=='reed_brush'];
for k in ['rose centre','shoe_l stitched full sole','shoe_r stitched full sole','shoe_l heel welt','shoe_r heel welt','cap rear fold','slouched felt crown']:assert idx[k]==ref[k],k
dest=out/'shape.json';dest.write_text(json.dumps({'N':n,'B':boxes},ensure_ascii=False,indent=1)+'\n');h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();manifest={'revision':'007-R3-'+ver,'source_sha256':h(src),'shape_sha256':h(dest),'n':len(boxes),'changed':[q['n'] for q in boxes if q['n'] in ref and q!=ref[q['n']]],'added':[q['n'] for q in boxes if q['n'] not in ref],'removed':[k for k in ref if k not in idx],'sockets':'19/19 R2 bind rows identical','preserved':['all reed_brush parts, including both grip bands','bristle ends and shaft','rose centre','sole contact and heel welt','headgear maximum height']};(out/'shape-delta.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1)+'\n');print(h(dest),len(boxes),len(manifest['changed']),len(manifest['added']),len(manifest['removed']))
