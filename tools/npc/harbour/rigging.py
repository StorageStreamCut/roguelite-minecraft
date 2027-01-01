"""D-R04 motion authoring. Angles XYZ, right-handed model space, front -Z.
Distances inside an actor are in its own unscaled sixteenths of a block."""
from pathlib import Path
from math import acos, atan2, cos, sin, sqrt, degrees, radians, pi, hypot
import json
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[3]
NPC = ROOT/'src/main/resources/assets/lastcitadel/figures/npc'
ART = ROOT/'art/npc/harbour'
HZ = 40
PREFIX = 'lastcitadel:npc/motion/'
ZERO = np.zeros(3)
I = np.eye(3)


def read(name):
    return json.loads((NPC/(name+'.json')).read_text(encoding='utf-8'))


catalog = read('catalog')
library = read('quay')
house = read('motion/household')
assert catalog['rig'] == house['rig'] == 'lastcitadel:npc/humanoid_v1'
looks = {v['figureId']:v for rec in catalog['figures'] for v in rec.get('variants',())}
bindings = {b['npcId'].split('/')[-1]:b['figureId'] for b in catalog['proposedBindings']
            if b['npcId'].startswith('lastcitadel:npc/harbour/')}
assert set(bindings) == {'stevedore','skipper','patrol','monger','buyer','tea_host'}


def model(role):
    key = bindings[role]
    if key in looks:
        v = looks[key]
        nodes = library['nodes'].copy()
        for part in v['parts'].values():
            nodes.update(library['modules'][part])
        return nodes, v['scale']
    rec = next(f for f in catalog['figures'] if f['id']==key)
    g = read(rec['geometry'].split('/npc/')[1][:-5])
    return g['nodes'], g.get('scale',1.)


models = {r:model(r) for r in bindings}


def rot(v):
    return Rotation.from_euler('xyz',v,degrees=True).as_matrix()


def yaw(a):
    s,c=sin(radians(a)),cos(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])


def angles(r):
    return Rotation.from_matrix(r).as_euler('xyz',degrees=True)


def norm(v):
    return np.linalg.norm(v)


def unit(v):
    return v/norm(v)


def mix(a,b,u):
    return np.array(a)*(1-u)+np.array(b)*u


def ease(t,a=0,b=1):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)


def window(t,a,b,c,d):
    return ease(t,a,b)*(1-ease(t,c,d))


def curve(*keys):
    f=PchipInterpolator([k[0] for k in keys],[k[1:] for k in keys])
    return lambda t:f(max(keys[0][0],min(keys[-1][0],t)))


def sample(name,t):
    c=house['clips'][PREFIX+name]
    x=min(c['duration'],max(0,t))*house['rate']
    i=int(x)
    return {k:np.array(v[0]) if len(v)==1 else mix(v[i],v[min(i+1,len(v)-1)],x-i)
            for k,v in c['tracks'].items()}


class Pose:
    """A fresh pose per actor and sample. No global scene clock inside a clip."""
    def __init__(self,role,t,phase):
        self.role=role
        self.nodes,self.scale=models[role]
        self.h=self.off('torso')[1]/house['referenceHip']
        self.c={}
        self.layer('idle',(t+phase)%4)
        self.c.update(travel=ZERO,heading=ZERO)
        self.props={}

    def layer(self,key,t,weight=1):
        for k,v in sample(key,t).items():
            if k in ('move','travel') or k.startswith('shift_'):
                v=v*self.h
            self.c[k]=mix(self.c.get(k,ZERO),v,weight)

    def off(self,key):
        return np.array(self.nodes[key]['offset'],float)

    def joint(self,k):
        n=self.nodes[k]
        pos,orient=self.joint(n['parent']) if n['parent'] else (ZERO,I)
        delta=self.c.get('move' if k=='root' else 'shift_'+k,ZERO)
        return pos+orient@(self.off(k)+delta),orient@rot(self.c.get(k,ZERO))

    def arm(self,side,target,orient=None,pole=None,weight=1):
        """Two-link IK with the approved wrist offset, elbow directed away from ribs."""
        u,l,g='upper_'+side,'lower_'+side,'grip_'+side
        body,mat=self.joint('torso')
        shoulder=body+mat@self.off(u)
        delta=np.array(target)-shoulder
        d=norm(delta)
        a,b=norm(self.off(l)),norm(self.off(g))
        if not abs(a-b)+1e-4 < d < a+b-1e-4:
            raise ValueError(f'{self.role} {side} reach {d:.3f}/{a+b:.3f} {target}')
        axis=delta/d
        outward=np.array(pole if pole is not None else
                         [(-1 if side=='r' else 1)*.66,-1,.38])
        normal=unit(outward-axis*axis.dot(outward))
        along=(d*d+a*a-b*b)/(2*d)
        elbow=along*axis+sqrt(a*a-along*along)*normal
        x=unit(np.cross(elbow,delta))
        y=-unit(elbow)
        up=np.column_stack([x,y,np.cross(x,y)])
        hand=self.off(g)
        bend=degrees(acos(np.clip((d*d-a*a-b*b)/(2*a*b),-1,1))-atan2(-hand[2],-hand[1]))
        local=mat.T@up
        # Interpolate arm rotations on the sphere when a prop is acquired/released.
        def apply(k,r):
            if weight<1:
                base=rot(self.c.get(k,ZERO))
                rv=Rotation.from_matrix(base.T@r).as_rotvec()
                r=base@Rotation.from_rotvec(weight*rv).as_matrix()
            self.c[k]=angles(r)
        apply(u,local)
        fore=rot((bend,0,0))
        apply(l,fore)
        if orient is not None:
            apply(g,(up@fore).T@orient)
        if weight==1:
            assert norm(self.joint(g)[0]-target)<1e-5

    def leg(self,side,ankle,sole_yaw=0):
        """Plant an ankle by solving from the actual hip. Neither hip socket is detached."""
        thigh,shin,foot='thigh_'+side,'shin_'+side,'shoe_'+side
        self.c.pop('shift_'+thigh,None)
        dx,dy,dz=np.array(ankle)-self.off(thigh)-self.c['move']
        bias=self.off(shin)[0]
        a,b=-self.off(shin)[1],-self.off(foot)[1]
        down=sqrt(dx*dx+dy*dy-bias*bias)
        d=hypot(down,dz)
        if d>a+b+1e-6:
            raise ValueError(f'{self.role} {side} foot reach {d:.3f}/{a+b:.3f}')
        roll=atan2(dx,-dy)-atan2(bias,down)
        pitch=atan2(-dz,down)+acos(min(1,(a*a+d*d-b*b)/(2*a*d)))
        knee=-acos(np.clip((d*d-a*a-b*b)/(2*a*b),-1,1))
        self.c[thigh]=np.degrees([pitch,0,roll])
        self.c[shin]=np.degrees([knee,0,0])
        self.c[foot]=angles((rot(self.c[thigh])@rot(self.c[shin])).T@yaw(sole_yaw))
        assert norm(self.joint(foot)[0]-ankle)<1e-5

    def feet(self,move,targets):
        """Lower the pelvis only as much as required by the most extended leg."""
        m=np.array(move,dtype=float)
        for side,(ankle,_) in targets.items():
            hip=self.off('thigh_'+side)
            dx,_,dz=np.array(ankle)-hip-m
            bias,a,_=self.off('shin_'+side)
            b=self.off('shoe_'+side)[1]
            height=ankle[1]-hip[1]+sqrt((a+b)**2+bias*bias-dx*dx-dz*dz)
            # Round off the approach to full extension. Do not bend a resting leg twice.
            cap=height-(.16 if abs(dz)>1.9 else .006)
            k=.22 if abs(dz)>1.9 else .06
            m[1]=min(m[1],cap)-max(0,k-abs(m[1]-cap))**2/(4*k)
        self.c['move']=m
        for side,(ankle,ang) in targets.items():
            self.leg(side,ankle,ang)

    def ankle(self,side):
        return self.off('thigh_'+side)+self.off('shin_'+side)+self.off('shoe_'+side)

    def stand(self,move):
        self.feet(move,{s:(self.ankle(s),0) for s in 'rl'})

    def output(self):
        return {k:np.array(v)/self.h if k=='move' or k.startswith('shift_') else np.array(v)
                for k,v in self.c.items()} | self.props
