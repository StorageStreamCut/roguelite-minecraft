"""Kaya. One about-face between two right-foot strikes of the approved walk."""
from rigging import *

DURATION=1.8
# Foot placement after each swing, in the floor frame. The right boot bears
# the first beat and the left the second. They never rotate under load.
STEPS=[
    ('l',.00,.45, 4.40,-7.76, 53),
    ('r',.475,.85,-1.85,-.91,112),
    ('l',.875,1.30,-2.37584,-9.73,180),
    ('r',1.325,1.80, 2.37584,-1.13,180)
]
heading_keys=curve((0,0),(.13,2),(.41,28),(.82,84),(1.25,143),(1.57,174),(1.8,180))
load=curve((0,0,-1.32),(.22,-.58,-.90),(.46,.19,-1.39),(.67,.80,-1.04),
           (.88,.05,-1.22),(1.09,-.94,-1.18),(1.31,-.34,-1.41),
           (1.51,-.82,-1.05),(1.70,-.47,-1.57),(1.80,0,-1.32))
# Arrival and departure have the velocity of walk. Heading is positive in
# model space and reflected by the existing client once at the model root.
path=CubicHermiteSpline([0,.33,.62,.94,1.36,1.60,1.80],
                        [0,-4.47,-5.34,-4.76,-5.04,-6.61,-5.43],
                        [-17.2/.9,-5,0,0,-2,0,17.2/.9])
look=curve((0,0),(.20,18),(.52,31),(.95,29),(1.28,14),(1.58,-3),(1.8,0))


def plants(p,t):
    anchors={s:[p.ankle(s)+[0,0,4.3*p.h*sgn],0] for s,sgn in [('r',-1),('l',1)]}
    for side,start,end,x,z,ang in STEPS:
        a,old=anchors[side]
        q=ease(t,start,end)
        dest=np.array([x,a[1],z*p.h])
        arc=sin(pi*q)**2
        # A small outward arc clears the other boot in passing.
        offset=np.array(([1.09,2.52,0] if side=='l' and start==0 else
                          [-.84,1.76,0] if side=='r' and start<1 else
                          [0,1.75,-.53] if side=='l' else [.36,1.93,.48]))
        anchors[side]=(mix(a,dest,q)+arc*offset,mix(old,ang,q).item())
    return anchors


def about(t):
    p=Pose('patrol',t,.7)
    a=heading_keys(t)[0]
    travel=np.array([0,0,path(t)*p.h])
    p.c.update(heading=np.array([0,a,0]),travel=travel)
    sway,drop=load(t)
    targets={s:(yaw(-a)@(pos-travel),angle-a) for s,(pos,angle) in plants(p,t).items()}
    p.feet(yaw(-a)@[sway,drop*p.h,0],targets)
    pulse=sin(pi*t/DURATION)
    glance=look(t)[0]
    p.c.update(torso=[-5+.78*pulse, -6.5+glance*.6,-2.9*sway],
               head=[3-5*pulse,5+glance,-1.4*sway],
               upper_r=[-30+35*pulse+7*sway,0,-9-5*pulse],
               upper_l=[18-27*pulse-5*sway,0,9+4*pulse],
               lower_r=[8+16*pulse,0,1],lower_l=[22+14*pulse,0,-1])
    return p
