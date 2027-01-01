"""Klim. A chest-height inhale, two-handed purchase, four loaded steps, a closing step and a quiet release."""
from rigging import *

# seconds, hip descent, back displacement, back pitch, gaze, grip height, grip Z
lift=curve((0,-.12,0,-2,-10,7.65,-13),
           (.3,-.24,.15,-6,-12,7.65,-13),
           (.81,-3.6,.18,-37,10,7.65,-13),
           (1.01,-4.14,.28,-39,14,7.65,-13),
           (1.17,-4.4,.15,-38,17,7.65,-13),
           (1.37,-3.87,.12,-34,19,8.05,-12.95),
           (1.72,-1.2,0,-12,5,12.88,-11.97),
           (1.98,-.32,-.22,2,-7,15.57,-9.89),
           (2.20,-.77,0,1,-5,15.05,-10.16))
lower=curve((0,-.77,0,1,-5,15.05,-10.16),
            (.23,-.52,0,-1,-10,15.38,-10.26),
            (.71,-2.88,.16,-27,6,10.21,-12.45),
            (1.08,-4.10,.23,-39,12,7.77,-13),
            (1.24,-4.16,.22,-39,12,7.65,-13),
            (1.40,-4.22,.19,-38,13,7.65,-13),
            (1.78,-2.24,.43,-26,7,7.65,-13),
            (2.18,-.21,.04,-4,-7,7.65,-13),
            (2.4,-.12,0,-1,-5,7.65,-13))
LIFT,CARRY,LOWER=2.2,2.8,2.4
SPAN=7.6
PERIOD=CARRY/5


def freight(t):
    p=Pose('stevedore',t,1.08)
    u=np.clip((t-LIFT)/PERIOD,0,5)

    strength=window(t,.24,.93,LIFT+CARRY+1.40,LIFT+CARRY+2.10)
    sway=.48*sin(pi*u)
    travel=SPAN*(u-.5 if 1<u<4 else .5*u*u if u<=1 else 4-.5*(5-u)**2)
    if t<=LIFT:
        drop,back,pitch,nod,y,z=lift(t)
    elif t>=LIFT+CARRY:
        drop,back,pitch,nod,y,z=lower(t-LIFT-CARRY)
    else:
        pulse=sin(pi*u)**2
        drop=-.77-.41*sin(pi*u/5)**2-.18*pulse
        back=0
        pitch=1+1.3*pulse
        nod=-5+2.0*sin(pi*u)
        y=15.05-.19*pulse+.18*sin(2*pi*u)
        z=-10.16-.16*pulse
    p.c['travel']=np.array([0,0,-travel])
    feet={}
    for s,k in [('r',0),('l',1)]:
        pos=0
        height=0
        for j in range(k,5,2):
            q=ease(u,j,j+1)
            pos=pos*(1-q)+min(4,j+1)*SPAN*q
            height+=1.38*sin(pi*q)**2
        feet[s]=(p.ankle(s)+[0,height,travel-pos],0)
    p.feet([sway,drop,back],feet)
    p.c['torso']=np.array([pitch-3.5*window(t,1.35,1.90,5.25,5.83),2.6*sway,1.65*sway])
    p.c['head']=np.array([nod,-4.5*sway+7*window(t,1.52,2.32,3.21,4.1),-.7*sway])
    center=np.array([.37*sway,y,z])
    p.props['@cask']=center
    for side,sign in [('r',-1),('l',1)]:
        # Keep a hand clear until it can close on the rim, then keep the contact rigid.
        anchor=center+[sign*7.66,1.42,2.18]
        if strength>0:
            at=p.joint('grip_'+side)[0]
            near=mix(at,anchor,strength)+[sign*1.95*sin(pi*strength),0,0]
            if strength < 1:
                shoulder=p.joint("upper_"+side)[0]
                near=shoulder+unit(near-shoulder)*min(9.54,norm(near-shoulder))
            p.arm(side,near,pole=[sign*1.1,-.8,.15],weight=ease(strength,0,.4))
    return p


def line_length(a,b,sag):
    # Same six segments as the stand. Pay out the free tail, never stretch the rope.
    points=[mix(a,b,u)-[0,4*u*(1-u)*sag,0] for u in np.linspace(0,1,7)]
    return sum(norm(b-a) for a,b in zip(points,points[1:]))


def mooring(t):
    p=Pose('skipper',t,.44)
    # Checking a belayed working end: one hand guides while the other takes up slack.
    tug=window(t,.58,1.62,1.91,2.68)+.82*window(t,2.92,3.84,4.30,5.25)
    reach=window(t,.05,.53,.74,1.25)+window(t,2.12,2.76,3.07,3.56)
    turn=sin(4*pi*t/6)
    p.stand([.35*turn,-.59-.71*reach,.45*tug-.42*reach])
    p.c['torso']=[-13-10*reach+11*tug,-6+7*tug+2*turn,2.4*turn]
    p.c['head']=[-7+2*turn+8*window(t,4.3,5.1,5.42,5.9),8-25*window(t,4.3,5.1,5.42,5.9),2]
    r=np.array([-5.42-1.47*tug,14.8+1.72*tug-.60*reach,-7.85+2.73*tug-1.9*reach])
    l=np.array([5.20-1.75*tug,15.60+1.37*tug-.36*reach,-9.25+3.68*tug-2.15*reach])
    p.arm('l',l)
    p.arm('r',r)
    post=yaw(-60)@[-24.9,21,10.38]
    deck=np.array([8.7,.54,-9.6])
    used=(line_length(r,post,.26+1.6*(1-tug))+line_length(r,l,.58+1.25*(1-tug))
          +line_length(l,deck,1.2))
    tail=deck+unit([12.3,0,-3.4])*(58.5-used)
    p.props.update({'@line_r':r,'@line_l':l,'@tension':[tug,0,0],
                    '@post':post,'@deck':deck,'@tail':tail})
    return p
