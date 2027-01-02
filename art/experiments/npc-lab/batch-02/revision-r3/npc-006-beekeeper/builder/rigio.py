"""LastCitadel NPC Lab. Shared coordinate/schema checks; no Blender or GUI dependencies."""
import argparse, base64, json, math, sys, struct, hashlib, uuid, bisect
from pathlib import Path
V=(0.,0.,0.)
SIDES=('north','south','east','west','up','down')
def parse(argv=None):
    ap=argparse.ArgumentParser()
    for key in ['shape','atlas','motion','out']: ap.add_argument('--'+key,type=Path,required=True)
    ap.add_argument('--id',default='003')
    return ap.parse_args(argv)
def load(args):
    raw=json.loads(args.shape.read_text()); n,b=raw['N'],raw['B']
    motion=json.loads(args.motion.read_text()); N={}
    def add(k,seen=()):
        if k in N:return
        assert k not in seen and k in n
        if n[k]['parent']:add(n[k]['parent'],(*seen,k))
        assert n[k]['p'] and all(math.isfinite(x) for x in n[k]['p']); N[k]=n[k]
    for k in n:add(k)
    W,H=struct.unpack('>II',args.atlas.read_bytes()[16:24])
    assert [k for k in N if not N[k]['parent']]==['root']
    assert len({x['n'] for x in b})==len(b)
    for x in b:
        assert x['b'] in N and min(x['s'])>0 and set(x['uv'])==set(SIDES),x
        for u,v,r,d in x['uv'].values():assert 0<=u<r<=W and 0<=v<d<=H
    for name,c in motion['clips'].items():
        frames=c['frames']; tr=c['trajectory']; assert frames[0]['t']==0 and abs(frames[-1]['t']-c['duration'])<1e-5
        assert all(i['t']<j['t'] for i,j in zip(frames,frames[1:]))
        assert len(frames)==len(tr) and all(abs(f['t']-p['t'])<1e-5 for f,p in zip(frames,tr))
        for f in frames:assert set(f['r'])<=set(N) and set(f['p'])<=set(N)
    args.out.mkdir(parents=True,exist_ok=True)
    return N,b,motion,W,H
def write(p,x):
    p.write_text(json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n')
def sub(a,b):return [round(x-y,7) for x,y in zip(a,b)]
def yaw(a,p):
    a=math.radians(a);s,c=math.sin(a),math.cos(a);return (c*p[0]+s*p[2],p[1],-s*p[0]+c*p[2])
def add(a,b):return [x+y for x,y in zip(a,b)]
def sections(m):
    t0=0.; base=[0,0,0]; heading=0.
    for sec in m['playlist']:
        name=sec['clip']; c=m['clips'][name]; dur=sec.get('duration',c['duration'])
        for _ in range(sec.get('repeat',1)):
            assert 0<dur<=c['duration']+1e-6
            yield t0,dur,name,c,base,heading
            tr=c['trajectory']; p=next(x for x in tr if x['t']>=dur-1e-7)
            base=add(base,yaw(heading,p['p']));heading+=p['yaw'];t0+=dur
def main():
    a=parse();N,B,m,W,H=load(a);U=lambda v:str(uuid.uuid5(uuid.NAMESPACE_URL,'lastcitadel/npc-lab/R2/'+a.id+'/'+v))
    g={k:dict(name=k,uuid=U('node:'+k),origin=j['p'],rotation=[0,0,0],export=True,isOpen=False,visibility=True,children=[]) for k,j in N.items()}
    for k,j in N.items():
        if j['parent']:g[j['parent']]['children'].append(g[k])
    nodes={k:dict(parent=j['parent'],offset=sub(j['p'],N[j['parent']]['p'] if j['parent'] else V),boxes=[]) for k,j in N.items()}
    es=[]
    for b in B:
        c,p,s,uv=b['c'],N[b['b']]['p'],b['s'],b['uv'];u=U('cube:'+b['n'])
        g[b['b']]['children'].append(u)
        es.append(dict(name=b['n'],uuid=u,type='cube',box_uv=False,origin=c,rotation=b['r'],visibility=True,
                       **{'from':sub(c,[i/2 for i in s]),'to':sub(c,[-i/2 for i in s])},
                       faces={f:dict(uv=[r,v,l,d],texture=0) for f,(l,v,r,d) in uv.items()}))
        nodes[b['b']]['boxes'].append(dict(name=b['n'],center=sub(c,p),size=s,rotation=b['r'],uv=uv))
    animations=[]
    for name,cl in m['clips'].items():
        aa={};frames=cl['frames']
        for k in N:
            keyframes=[]
            for typ,ch,signs in [('rotation','r',(-1,-1,1)),('position','p',(-1,1,1))]:
                # Blockbench file-format 4.x playback negates rotation XY and position X internally.
                arr=[list(f[ch].get(k,V)) for f in frames]
                if not any(abs(v)>1e-8 for row in arr for v in row):continue
                if ch=='r':
                    for i in range(1,len(arr)):
                        for j in range(3):arr[i][j]=arr[i-1][j]+(arr[i][j]-arr[i-1][j]+180)%360-180
                if all(all(abs(x-y)<1e-6 for x,y in zip(row,arr[0])) for row in arr):arr=arr[:1]
                for i,(f,vs) in enumerate(zip(frames,arr)):
                    keyframes.append(dict(channel=typ,data_points=[{axis:str(round(v*sg,5)) for axis,v,sg in zip('xyz',vs,signs)}],uuid=U(f'{name}:{k}:{typ}:{i}'),time=f['t'],color=-1,interpolation='linear'))
            if keyframes:aa[U('node:'+k)]=dict(name=k,type='bone',keyframes=keyframes)
        animations.append(dict(name=name,uuid=U('clip:'+name),loop='loop' if cl['loop'] else 'once',override=False,length=cl['duration'],snapping=int(round(1/(cl['frames'][1]['t']-cl['frames'][0]['t']))),animators=aa))
    tex=dict(name=a.atlas.name,id='0',uuid=U('atlas'),mode='bitmap',source='data:image/png;base64,'+base64.b64encode(a.atlas.read_bytes()).decode())
    write(a.out/f'npc-{a.id}-r3.bbmodel',dict(meta=dict(format_version='4.10',model_format='free',box_uv=False),name=f'NPC-LAB-{a.id}-R3',resolution=dict(width=W,height=H),elements=es,outliner=[g['root']],textures=[tex],animations=animations))
    write(a.out/f'npc-{a.id}-r3.geo.json',dict(id=f'lastcitadel:npc_lab/npc_{a.id}_r3',rig='lastcitadel:npc/humanoid_v1',units=16,atlas=[W,H],texture='lastcitadel:textures/entity/npc_lab/'+a.atlas.name,textureFile=a.atlas.name,nodes=nodes))
    print(len(N),'joints;',len(B),'rigid cuboids;',len(animations),'local clips.')
if __name__=='__main__':main()
