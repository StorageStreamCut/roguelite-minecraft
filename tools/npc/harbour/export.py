"""Write only D-R04 motion data, review shot sheet and local contact ledger."""
from rigging import *
from load import LIFT,CARRY,LOWER,freight,mooring
from patrol import about,DURATION,STEPS
from trade import STALL,TEA,weigh,tender,pour,receive
import csv


def round3(v):
    return [round(float(x),5)+0. for x in v]


def tracks(poses):
    rows=[p.output() for p in poses]
    result={}
    for k in sorted(rows[0]):
        v=np.array([r[k] for r in rows])
        if k not in ('move','travel','heading') and not k.startswith(('shift_','@')):
            v=np.unwrap(v,period=360,axis=0)
        data=[round3(vec) for vec in v]
        result[k]=data[:1] if all(a==data[0] for a in data) else data
    return result


def build():
    clips={}
    ledger=[]
    def add(key,duration,fn,events,*,loop=False,show=(),requires=()):
        count=round(duration*HZ)
        assert abs(count-duration*HZ)<1e-6
        poses=[fn(i/HZ) for i in range(count+1)]
        role=poses[0].role
        t=tracks(poses)
        if loop:
            for k,v in t.items():
                assert np.allclose(v[0],v[-1]),(k,v[0],v[-1])
        clips[PREFIX+key]=dict(duration=duration,loop=loop,figureId=bindings[role],
            role='lastcitadel:npc/harbour/'+role,show=show,requires=requires,
            contacts=[dict(time=time,point=label) for time,label in events],tracks=t)
        for time,label in events:
            p=fn(time)
            pts={n:p.joint(n)[0] for n in catalog['sockets']}
            for side in 'rl':
                foot='shoe_'+side
                pos,r=p.joint(foot)
                sole=p.nodes[foot]['boxes'][0]
                pts['sole_'+side]=pos+r@(np.array(sole['center'])-[0,sole['size'][1]/2,0])
            pts.update({k:v for k,v in p.props.items() if k not in ('@flow','@cup_yaw','@tension')})
            for k,v in pts.items():
                ledger.append([key,time,label,role,k,*round3(v)])
        return clips[PREFIX+key]

    clear=('grip_r/free','grip_l/free')
    add('cargo_lift',LIFT,freight,[(.93,'hands_on'),(1.17,'lift_off'),(2.2,'braced')],
        requires=(*clear,'cargo/rest'))
    add('cargo_carry',CARRY,lambda t:freight(LIFT+t),
        [(.56,'sole_r'),(1.12,'sole_l'),(1.68,'sole_r'),(2.24,'sole_l'),(2.80,'sole_r')],
        requires=('cargo/held',))
    def lower(t):
        p=freight(LIFT+CARRY+t)
        p.c['travel']=ZERO
        return p
    add('cargo_lower',LOWER,lower,[(1.24,'deck_on'),(1.4,'release'),(2.10,'hands_free')],
        requires=('cargo/held','deck/clear'))
    add('moor_tend',6.,mooring,[(.53,'take_slack'),(1.62,'pull'),(2.76,'feed'),(3.84,'check')],
        loop=True,requires=(*clear,'line/belayed'))
    add('patrol_about',DURATION,about,[(end,'sole_'+s) for s,_,end,*_ in STEPS],
        requires=('walk/right_strike','deck/clear'))
    add('weigh_salt',5.2,weigh,[(.89,'balance_up'),(2.31,'balance_even'),(2.92,'coin_on'),(3.36,'coin_take')],
        show=('scales',),requires=('grip_r/scales','grip_l/free'))
    add('tender_coin',5.2,tender,[(1.2,'count'),(2.92,'coin_offer'),(3.36,'coin_release')],
        show=('slate',),requires=('grip_r/coin','grip_l/slate'))
    add('pour_tea',5.6,pour,[(1.26,'stream_on'),(2.59,'stream_off'),(2.77,'last_drop'),
        (4.17,'cup_offer'),(4.51,'cup_release')],show=('teapot',),requires=('grip_r/teapot','grip_l/stein'))
    add('take_tea',5.6,receive,[(4.17,'palm_on'),(4.51,'cup_take'),(5.48,'steady')],
        requires=('grip_r/free','partner/offer'))

    payload=dict(schema=1,rig=catalog['rig'],rate=HZ,unitsPerBlock=16,sockets=catalog['sockets'],
                 referenceHip=house['referenceHip'],clips=clips)
    target=NPC/'motion/harbour.json'
    target.write_text(json.dumps(payload,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
    with (ART/'contacts.csv').open('w',encoding='utf-8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['clip','local_s','cue','role','point','local_x','local_y','local_z'])
        out.writerows(ledger)
    print(len(clips),'clips,',len(ledger),'points,',target.stat().st_size,'bytes')


if __name__=='__main__':
    build()
