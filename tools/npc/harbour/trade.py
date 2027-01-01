"""The stall and pavilion. A single physical object throughout each hand-off.
Pair coordinates use 16 units/block and do not inherit either actor's scale."""
from rigging import *

# (origin in the shared floor frame, yaw before reflection into Minecraft)
STALL={'monger':(-11.,-14.),'buyer':(11.,16.)}
TEA={'tea_host':(-10.8,-11.),'patrol':(10.8,18.)}


def local(p,layout,v):
    x,a=layout[p.role]
    return yaw(-a)@(np.array(v)-[x,0,0])/p.scale


def paired(p,layout,side,target,ori=None):
    p.arm(side,local(p,layout,target),ori)


def gesture(p,key,t,start,duration):
    w=window(t,start,start+.24,start+duration-.28,start+duration)
    if w:
        p.layer(key,(t-start)*3/duration,w)


# Coin lies between the two hands during the pause. The buyer's palm withdraws first.
copper=curve((0,5.55,14.4,-7.3),(.55,5.1,15.2,-7.9),(1.2,5.65,14.6,-7.5),
             (1.80,5.32,16.8,-7.95),(2.2,5.25,16.38,-8.05),
             (2.92,0,18.1,-8.0),(3.36,0,18.1,-8.0),
             (4.11,-4.95,19.1,-8.1),(4.78,-5.62,16.0,-7.1),(5.2,-5.87,15.3,-7.4))
balance=curve((0,16.7,-2),(.29,16.23,-4),(.89,22.45,7),(1.13,22.09,-5.8),
              (1.49,22.27,3.8),(1.77,22.18,-1.7),(2.04,22.08,.7),
              (2.31,21.98,0),(2.91,18.01,-2.1),(3.42,17.74,.84),
              (4.4,17.53,0),(5.2,16.76,-.8))


def weigh(t):
    p=Pose('monger',t,1.58)
    gesture(p,'talk',t,1.47,3.1)
    lift,angle=balance(t)
    at_scale=window(t,.30,.96,1.88,2.52)
    accept=window(t,2.19,2.92,3.36,4.11)
    p.c['head']+=np.array([-6+3*at_scale-7*accept,23*at_scale-11,-3*at_scale])
    p.c['torso']=mix(p.c['torso'],[-6,9,0],.78)
    p.arm('r',[-7.68-.80*at_scale,lift,-7.23-.45*at_scale],
          rot([0,5,angle]))
    approach=mix([-5.61,15.95,-5.62],copper(t)+[-2.15,.85,1.59],ease(t,2.15,2.92))
    paired(p,STALL,'l',approach)
    return p


def tender(t):
    p=Pose('buyer',t,.08)
    gesture(p,'listen',t,1.28,3.22)
    # The slate stays in the left hand; the right hand counts into the offer.
    nod=window(t,.75,1.04,1.23,1.68)
    p.c['head']+=np.array([-5-9*nod,11-19*nod,2*nod])
    p.c['torso']=mix(p.c['torso'],[-6,-10,0],.76)
    p.arm('l',[7.36,15.43+2.61*nod,-5.94-1.10*nod],rot([-12-14*nod,-14,6]))
    hand=mix(copper(t)+[2.15,.85,1.59],[5.39,15.75,-5.65],ease(t,3.36,4.26))
    paired(p,STALL,'r',hand)
    # The free prop is expressed in the buyer's frame even after the exchange.
    p.props['@copper']=local(p,STALL,copper(t)+[0,1.96,-.46])
    return p


# A teapot tilted by its top handle. The cup is close to the nose during the pour.
pot=curve((0,-7.26,16.8,-6.3,0),(.38,-7.65,16.42,-6.2,0),
          (1.02,-6.38,25.9,-8.55,3),(1.35,-4.02,26.75,-8.16,29),
          (1.76,-3.85,26.93,-8.16,35),(2.29,-3.78,26.70,-8.16,37),
          (2.58,-4.18,26.85,-8.16,28),(2.97,-6.74,25.54,-8.16,3),
          (3.62,-8.25,17.24,-5.92,0),(4.69,-8.39,16.40,-5.69,-2),
          (5.6,-7.62,16.95,-6.28,0))

# Centre of the stein and yaw in the common frame. The handle is kept on the host's side.
def cup(t):
    x,a=TEA['tea_host']
    scale=models['tea_host'][1]
    near=np.array([x,0,0])+scale*yaw(a)@np.array([-.93,15.72,-8.74])
    raised=np.array([x,0,0])+scale*yaw(a)@np.array([5.53,15.96,-7.41])
    serve=window(t,.57,1.34,2.52,3.10)
    pose=mix(raised,near,serve)
    twist=ease(t,3.20,4.06)
    pose=mix(pose,[0,20.85,-6.09],ease(t,3.46,4.17))
    pose=mix(pose,[4.55,20.6,-8.66],ease(t,4.51,5.48))
    return pose,134+a+14*serve-(134+a-55)*twist


def pour(t):
    p=Pose('tea_host',t,2.27)
    gesture(p,'talk',t,3.1,2.5)
    aim=window(t,.18,.81,2.8,3.55)
    p.c['head']+=np.array([-4-7*aim,-12+18*aim,3*aim])
    p.c['torso']=mix(p.c['torso'],[-8,-5,-2.4],aim)
    x,y,z,angle=pot(t)
    # Keep the working elbow outside the cheek. Tilt after the spout clears the rim.
    handle=np.array([x,y,z])+np.array([-.96,-1.23,-.76])*window(t,.40,1.08,2.77,3.54)
    vessel=rot([0,0,-angle])@yaw(180)
    p.arm('r',handle,vessel,pole=mix([-1.1,-.55,.65],[-.43,1,.65],window(t,.16,.99,2.76,3.60)))
    center,turn=cup(t)
    orientation=yaw(turn-TEA['tea_host'][1])
    c=local(p,TEA,center)
    anchor=c-orientation@[3.89,0,-.45]
    withdrawal=ease(t,4.51,5.42)
    # Leave the cup only after its base has come to rest on Kaya's palm.
    offered=local(p,TEA,cup(4.35)[0])-yaw(55-TEA['tea_host'][1])@[4.18,0,-.45]
    hand=anchor-orientation@[.29,0,0] if t<=4.51 else mix(offered,[6.6,13.2,-3.82],withdrawal)
    p.arm('l',hand,orientation,pole=mix([.36,-1,.54],[.54,-1,-.46],aim))
    nose=handle+vessel@[-5.65,-2.99,0]
    # The leading edge reaches the cup at 1.46, the last drop at 2.77.
    # A thin layer spreads from the point of impact, then rises under the lip.
    fill=ease(t,1.46,2.77)
    p.props.update({'@cup':anchor,'@cup_yaw':[0,turn-TEA['tea_host'][1],0],
                    '@spout':nose,'@tea':c+[0,2.624+.18*fill,0],
                    '@flow':[ease(t,1.26,1.46),ease(t,2.59,2.77),fill]})
    return p


def receive(t):
    p=Pose('patrol',t,.72)
    gesture(p,'listen',t,2.18,3.22)
    ready=ease(t,3.60,4.17)
    p.c['head']+=np.array([-6-7*ready,13,1])
    center,_=cup(t)
    p.c['torso']=mix(p.c['torso'],[-7.55,-14,1],.85)
    under=center+[.58,-4.27,1.90]
    hand=mix([5.35,15.32,-5.4],under,ready)
    paired(p,TEA,'r',hand)
    return p
