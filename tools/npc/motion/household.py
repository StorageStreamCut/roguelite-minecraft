"""D-R03. Editable keys in seconds, degrees and sixteenths of a block. Run from any cwd."""
import json
from math import acos, atan2, cos, degrees, hypot, pi, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[3]
NPC = ROOT / 'src/main/resources/assets/lastcitadel/figures/npc'
OUT = NPC / 'motion'
RATE = 40
ID = 'lastcitadel:npc/motion/'
ZERO = (0, 0, 0)
CLIPS = {}


def rotation(v):
    return Rotation.from_euler("xyz", v, degrees=True).as_matrix()


def smooth(t):
    t = max(0, min(1, t))
    return t*t*(3-2*t)


def curve(*keys):
    """Shape-preserving cubic, without velocity overshoot at holds."""
    times, values = zip(*keys)
    f = PchipInterpolator(times, values)
    return lambda t: f(np.clip(t, times[0], times[-1]))


def quantize(v):
    return [round(float(a), 4) + 0.0 for a in v]


def bake(length, sampler):
    samples = [sampler(i/RATE) for i in range(round(length*RATE)+1)]
    tracks = {}
    for key in samples[0]:
        rows = [quantize(frame[key]) for frame in samples]
        if key not in ('move', 'travel'):
            rows = [quantize(v) for v in np.unwrap(rows, period=360, axis=0)]
        tracks[key] = rows[:1] if all(v == rows[0] for v in rows) else rows
    return tracks


def clip(name, duration, sampler, *, loop=False, events=(), **options):
    entry = dict(duration=duration, loop=loop, tracks=bake(duration, sampler),
                 contacts=[dict(time=t, point=k) for t, k in events], **options)
    CLIPS[ID+name] = entry
    return entry


def leg(aft, lift, drop, tilt=0):
    """Sagittal two-link IK. Heel/toe roll never lowers the leading corner through the floor."""
    a, b = 6.2985, 4.4015
    down = a+b+drop-lift
    d = min(a+b, hypot(down, aft))
    thigh = degrees(atan2(-aft, down) + acos(np.clip((a*a+d*d-b*b)/(2*a*d), -1, 1)))
    knee = -degrees(acos(np.clip((d*d-a*a-b*b)/(2*a*b), -1, 1)))
    return (thigh,0,0), (knee,0,0), (tilt-thigh-knee,0,0)


def legs(drop, sway, right, left, aft=0):
    result = dict(move=(sway, drop, aft))
    for side, data in (('r', right), ('l', left)):
        for bone, value in zip(('thigh_', 'shin_', 'shoe_'), leg(data[0],data[1],drop,data[2])):
            result[bone+side] = value
        # Keep planted soles still while the pelvis moves sideways.
        result['shift_thigh_'+side]=(-sway,0,0)
    return result


REST_DROP = -.12
STRIDE = 17.2
CYCLE = .9
STEP = STRIDE/4


def idle(t):
    u = t*2*pi/4
    a, b = sin(u), cos(u)
    return dict(**legs(REST_DROP, 0, ZERO, ZERO),
                torso=(-1.5+1.35*a, 2*b, .9*b),
                head=(-1.1*a, -3*sin(u+.45), -.85*b),
                upper_r=(-5-1.6*a, 0, -8-.85*b), lower_r=(17+2*b,0,1),
                upper_l=(-3+1.5*a, 0, 8+.85*b), lower_l=(16-1.5*b,0,-1))


def swing(u):
    if u < .5:
        return (-STEP+4*STEP*u, 0, 0)
    w = 2*u-1
    # Match the support foot's velocity on the two sides of the contact.
    arc = sin(pi*w)**2
    return (STEP*(1+2*w-4*smooth(w)), 1.96*arc, -15*sin(2*pi*w)*arc)


def walk(t):
    u = t/CYCLE
    a, b = sin(2*pi*u), cos(2*pi*u)
    drop = -1.32+.94*a*a
    return dict(**legs(drop, -.39*a, swing(u), swing((u+.5)%1)),
                travel=(0,0,-STRIDE*u), torso=(-5+1.7*a*a, -6.5*b, 2.3*a),
                head=(3-1.35*a*a, 5*b, -1.8*a),
                upper_r=(-6-24*b,0,-9), lower_r=(15-7*b,0,1),
                upper_l=(-6+24*b,0,9), lower_l=(15+7*b,0,-1))


def stop(t):
    w=min(1,t/.45)
    blend=smooth(t/.65)
    advance=STEP*(1-(1-w)**2)
    start, end=walk(0),idle(0)
    result={k:np.array(start[k])*(1-blend)+np.array(end[k])*blend for k in end}
    drop=-1.32+(1.32+REST_DROP)*smooth(t/.53)
    result.update(legs(drop,-.44*sin(pi*w)**2,(-STEP+advance,0,0),
                       (STEP+advance-2*STEP*smooth(w),1.48*sin(pi*w)**2,-6*sin(pi*w)**2)))
    result.update(travel=(0,0,-advance),torso=(-5+3.5*blend-3.8*sin(pi*w)**2,-6.5+8.5*blend,1.9*sin(pi*w)))
    return result


def turn(t):
    """One clockwise step turn, with the head leading. Heading is consumed by the path owner."""
    a=smooth((t-.12)/.65)
    reach=smooth(t/.38)-smooth((t-.37)/.53)
    left=smooth((t-.09)/.32)
    right=smooth((t-.45)/.37)
    result=legs(REST_DROP-.32*sin(pi*t)**2, -.49*sin(2*pi*t),
                (0,1.06*sin(pi*right)**2,0), (0,1.14*sin(pi*left)**2,0))
    for side,phase,sign in [('r',right,-1),('l',left,1)]:
        rel=52*(a-phase)
        # Place the complete leg under the pivoting hip. Cancel yaw at a planted foot.
        offset=rotation((0,rel,0)) @ [sign*2.34,0,0]-[sign*2.34,0,0]
        result['shift_thigh_'+side]+=offset
        ankle=result['shoe_'+side][0]
        result['shoe_'+side]=Rotation.from_matrix(rotation((ankle,0,0))@rotation((0,rel,0))).as_euler('xyz',degrees=True)
    return dict(**result,heading=(0,52*a,0),torso=(-2,-12*reach,3*sin(2*pi*t)),
                head=(2*reach,-22*reach,-3*reach),upper_r=(-6-12*reach,0,-9-5*reach),
                upper_l=(-3+12*reach,0,9+4*reach))


# Seated contact at 11.58. Belt tools tuck up when knees rise.
seat_keys=curve(
    (0, [0,REST_DROP,0,0,0,0,0]),
    (.16, [0,-.045,0,0,0,-7,4]),
    (.37, [.08,-.32,.68,0,.14,-20,11]),
    (.62, [.39,.07,1.64,.71,1.46,-24,14]),
    (.84, [.76,1.62,3.36,4.51,4.88,-16,11]),
    (1.03, [1,1.82,4.1,7.99,7.92,-9,4]),
    (1.14, [1,1.43,4.1,7.69,7.74,-6,3]),
    (1.29, [1,1.53,4.1,7.80,7.82,1,-1]),
    (1.5, [1,1.50,4.1,7.78,7.79,-2,1]))


def seated(t):
    w,dy,aft,lift_r,lift_l,pitch,nod=seat_keys(t)
    # A high stool leaves the feet hanging. Transfer support from boots to the seat.
    result=legs(dy,0,(-aft-1.57*w,lift_r,-8*w),(-aft-2.67*w,lift_l,-11*w),aft)
    return dict(**result,torso=(pitch,0,-2*sin(pi*t/1.5)),head=(nod,0,0),
                upper_r=(5+21*w-14*sin(pi*t/1.5),0,-9-14*sin(pi*t/1.5)),
                lower_r=(21+21*w,0,5),wedges=(21*w,0,0),seat_weight=(w,0,0))


def at_bar(t):
    # A quiet breath and settling feet. Both thighs stay on the seat.
    result=seated(1.5)
    sway=sin(2*pi*t/3.25)
    settle=sin(2*pi*t/3.25)**2
    result.update(torso=(-2+1.6*sway,.8*sway,-.9*sway),head=(1-sway,.7*sway,0))
    for k,pitch in [('shin_r',4*sway),('shoe_r',-6*settle),('shin_l',-2.2*sway)]:
        result[k]=np.array(result[k])+[pitch,0,0]
    return result


def rise(t):
    u=1.5-t
    out=seated(u)
    effort=sin(pi*t/1.5)**2
    out['torso']=np.array(out['torso'])+[-8*effort,0,0]
    out['upper_r']=np.array(out['upper_r'])+[19*effort,0,-7*effort]
    out['head']=np.array(out['head'])+[3*effort,0,0]
    return out


def gesture(name, length, keys, twist=lambda t: 0, **kw):
    sampler=curve(*keys)
    def channels(t):
        hx,hy,hz,tx,ty,tz,arm,spread,elbow,across=sampler(t)
        return dict(head=(hx,hy,hz),torso=(tx,ty,tz),
                    upper_r=(arm,twist(t),spread),lower_r=(elbow,0,across))
    clip(name,length,channels,**kw)


def gestures():
    # Head, chest, shoulder pitch/spread, elbow pitch and lateral arc.
    gesture("greet",1.65,[
        (0, [0,0,0,-1,0,0,-5,-8,17,1]),
        (.18, [-7,6,2,-6,4,0,2,-19,37,-3]),
        (.43, [1,3,-4,-1,7,2,42,-40,83,-2]),
        (.61, [3,0,-3,1,7,2,45,-52,111,1]),
        (.81, [-2,-3,1,0,5,1,44,-45,72,-2]),
        (1.01, [2,0,-2,-2,4,0,45,-48,113,1]),
        (1.18, [0,3,-2,-2,2,0,44,-37,90,0]),
        (1.47, [-4,1,2,-4,1,0,9,-21,48,1]),
        (1.65, [0,0,0,-1,0,0,-5,-8,17,1])],
        twist=curve((0,0),(.18,5),(.43,54),(.61,58),(1.18,54),(1.47,8),(1.65,0)),
        events=[(.43,'grip_r/free'),(1.18,'wave_end')],requires=['grip_r/free'])
    gesture("talk",3,[
        (0, [0,0,0,-2,0,0,-5,-8,17,1]),
        (.32, [-5,8,2,-6,5,-2,4,-16,46,3]),
        (.59, [3,3,-2,-3,9,-4,31,-16,52,10]),
        (.86, [-3,-4,-3,-5,4,-2,16,-24,61,7]),
        (1.24, [2,-8,2,-2,-4,1,22,-36,43,4]),
        (1.57, [-1,-6,3,-3,-6,2,6,-21,36,5]),
        (1.91, [-7,6,-1,-7,0,1,26,-18,62,7]),
        (2.17, [2,7,-4,-2,7,-1,31,-27,46,4]),
        (2.51, [0,2,-2,0,3,1,14,-20,48,0]),
        (3, [0,0,0,-2,0,0,-5,-8,17,1])])
    listen=curve((0,[0,0,0]),(.46,[2,-3,5]),(.83,[-7,1,3]),(1.06,[2,2,1]),
                 (1.32,[-4,3,0]),(1.64,[2,1,-2]),(2.36,[1,-3,-5]),(2.67,[-3,0,-3]),(3,[0,0,0]))
    clip('listen',3,lambda t:dict(head=listen(t),torso=(-2-3*sin(pi*t/3)**2,0,1.5*sin(2*pi*t/3))))


def unit(v):
    return v / np.linalg.norm(v)


def cup_solver(model, mug):
    """Solve the left arm in torso space. Keep the handle on grip_l, not at the cup centre."""
    nodes=model['nodes']
    def local(k):
        return np.array(nodes[k]['offset'])
    shoulder=local('upper_l')
    arm, hand=local('lower_l'),local('grip_l')
    upper, lower=np.linalg.norm(arm),np.linalg.norm(hand)
    # Pick the point on the *near* lip after turning the handle outwards.
    centre=np.array([0,2.351,-4.522]) if mug=='tankard' else np.array([3.89,2.59,-.45])
    radius=1.966 if mug=='tankard' else 2.255
    yaw=73 if mug=='tankard' else 167
    flat=rotation([0,yaw,0])
    rim=centre + flat.T @ np.array([0,0,radius])
    hold=shoulder+np.array([.56,-upper-.04,-lower-.62])
    ready=shoulder+np.array([.39,-1.22,-6.69])
    # Attachment axes differ by roughly a quarter turn on the two approved meshes.
    rest=31 if mug=='tankard' else 118
    def solve(t,action):
        drink=action=='sip'
        lift,contact,tip,look=motion[action](t)
        head=np.array([look,-6*contact,1.5*contact])
        cup=rotation([tip,0,0])@rotation([0,rest+(yaw-rest)*contact,0])
        face=nodes['face']['boxes'][0]
        mouth=np.array(face['center'])-np.array([0,face['size'][1]*.30,face['size'][2]*.5+.09])
        target=local('head')+rotation(head)@mouth
        grip=hold+(ready-hold)*lift
        grip=(1-contact)*grip+contact*(target-cup@rim)
        delta=grip-shoulder
        d=np.linalg.norm(delta)
        assert abs(upper-lower)<d<upper+lower,(mug,t,d,upper+lower)
        axis=unit(delta)
        outward=np.array([.5,-1,.21])
        normal=unit(outward-axis*axis.dot(outward))
        along=(d*d+upper*upper-lower*lower)/(2*d)
        elbow=along*axis+sqrt(upper*upper-along*along)*normal
        # The elbow bends around local +X. Match its hinge to the arm plane.
        y=-unit(elbow)
        x=unit(np.cross(elbow,delta))
        up=np.column_stack([x,y,np.cross(x,y)])
        bend=degrees(acos(np.clip(elbow.dot(delta-elbow)/upper/lower,-1,1)))-degrees(atan2(-hand[2],-hand[1]))
        fore=rotation([bend,0,0])
        wrist=(up@fore).T@cup
        def angles(matrix):
            return Rotation.from_matrix(matrix).as_euler('xyz',degrees=True)
        result=dict(upper_l=angles(up),lower_l=(bend,0,0),grip_l=angles(wrist))
        if drink:
            result['head']=head
        assert np.linalg.norm(shoulder+up@(arm+fore@hand)-grip)<1e-5
        if drink and contact>.99999:
            assert np.linalg.norm(grip+cup@rim-target)<1e-4
        return result
    return solve,quantize(rim)


motion={
    'hold':curve((0,[0,0,0,0]), (1,[0,0,0,0])),
    'toast':curve((0,[0,0,0,0]), (.23,[-.11,0,0,0]),(.76,[1.36,.06,2,0]),
                  (1.13,[1.31,.06,2,0]),(1.48,[.86,0,0,0]),(1.95,[0,0,0,0])),
    'sip':curve((0,[0,0,0,0]),(.27,[.16,0,0,-2]),(.69,[1,.27,0,-5]),
                (1.07,[1,1,2,-3]),(1.51,[1,1,20,7]),(1.74,[1,1,24,9]),
                (1.99,[1,1,3,-2]),(2.31,[1,.32,0,-4]),(2.69,[.14,0,0,-1]),(2.95,[0,0,0,0])),
}


def cups(catalog,library):
    inn=json.loads((NPC/'innkeeper.json').read_text(encoding="utf-8"))
    guest=next(v for r in catalog['figures'] for v in r.get('variants',[]) if v['key']=='carpenter')
    skeleton=library['nodes'].copy()
    for part in guest['parts'].values():
        skeleton.update(library['modules'][part])
    rigs={'tankard':inn,'stein':dict(nodes=skeleton)}
    solutions={k:cup_solver(v,k) for k,v in rigs.items()}
    for key,length,events in [('hold',1,[]),('toast',1.95,[(.76,'toast_peak')]),
                              ('sip',2.95,[(1.07,'lip_on'),(1.99,'lip_off')])]:
        name='mug_'+key
        entry=clip(name,length,lambda t:{},loop=key=='hold',events=events,requires=['grip_l/mug'])
        entry['byMount']={k:bake(length,lambda t:solve(t,key)) for k,(solve,_) in solutions.items()}
    return {k:dict(parent='grip_l',rim=point) for k,(_,point) in solutions.items()}


def build():
    catalog=json.loads((NPC/'catalog.json').read_text(encoding="utf-8"))
    library=json.loads((NPC/'quay.json').read_text(encoding="utf-8"))
    clip('idle',4,idle,loop=True)
    clip('walk',CYCLE,walk,loop=True,events=[(0,'sole_r'),(.45,'sole_l')],stride=STRIDE)
    clip('stop',.65,stop,events=[(0,'sole_r'),(.45,'sole_l'),(.65,'settled')])
    clip('turn',1,turn,events=[(.09,'lift_l'),(.41,'sole_l'),(.45,'lift_r'),(.82,'sole_r')])
    gestures()
    clip('sit_down',1.5,seated,events=[(.37,'unweight'),(1.14,'seat_on')],requires=['seat/free','back/clear'])
    clip('seated',3.25,at_bar,loop=True,requires=['seat/occupied','back/clear'])
    clip('stand_up',1.5,rise,events=[(.36,'seat_off'),(1.13,'soles_down')],requires=['seat/occupied','back/clear'])
    mounts=cups(catalog,library)
    output=dict(schema=1,rig=catalog['rig'],rate=RATE,unitsPerBlock=16,referenceHip=12.35,
                sockets=catalog['sockets'],mounts=mounts,seatHeight=11.58,
                seatFit=dict(scale=.973,backset=4.1,stow=['back'],fold=['belt/wedges']),
                clips=CLIPS)
    OUT.mkdir(exist_ok=True)
    (OUT/'household.json').write_text(json.dumps(output,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
    print(len(CLIPS),'clips,',len(mounts),'mug fits,',RATE,'Hz')


if __name__=='__main__':
    build()
