// Static tabletop display. Bake the C-R04 bind trees once, outside the game.
// The OBJ is loaded by NeoForge itself, with no ticking block, entity or renderer.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname } from 'node:path'
import { assets } from './pixels.mjs'
import { tidechart } from './tidechart.mjs'

const name='inn_oaths', sprite='lastcitadel:block/inn/oaths'
const pieces=[
  // ID, centre in sixteenths (viewer's right, away), yaw in degrees, enamel, stance.
  ['warrior',3.65,11.45,-16,3,'stowed'],
  ['mage',12.15,11.25,14,5,'presentation'],
  ['ranger',3.95,4.85,-23,4,'presentation'],
  ['priest',12.00,4.50,20,6,'presentation']
]
const vertices=new Map(), uvs=new Map(), faces=[]
const sides=['north','south','east','west','up','down']
// Signed 1-based axes of the face normal and the U, V edges from C's render.py.
const planes=[[-3,1,-2],[3,-1,-2],[1,3,-2],[-1,-3,-2],[2,1,-3],[-2,1,3]]
function index(map,values) {
  const key=values.map(n=>+n.toFixed(7)).join(' ')
  if(!map.has(key)) map.set(key,map.size+1)
  return map.get(key)
}
function turn(parent,[dx,dy,dz],[x,y,z]) {
  const [a,b,c]=[x,y,z].map(v=>v*Math.PI/180)
  const [cx,cy,cz]=[a,b,c].map(Math.cos), [sx,sy,sz]=[a,b,c].map(Math.sin)
  return ([u,v,w])=>{
    const t=cy*u+sy*(sx*v+cx*w), h=cx*v-sx*w
    return parent([dx+cz*t-sz*h,dy+sz*t+cz*h,dz-sy*u+cy*(sx*v+cx*w)])
  }
}
const still=[0,0,0], identity=p=>p
function box(parent,center,size,uv,rotation=still,atlas=[128,128]) {
  const at=turn(parent,center,rotation)
  planes.forEach(([n,u,v],i)=>{
    const [l,t,r,b]=uv[sides[i]]??uv.all
    // Local +X is the actor's left. Mirror X for a camera north of the table,
    // then reverse winding so every outward surface survives backface culling.
    const quad=[[-1,-1],[-1,1],[1,1],[1,-1]].map(([a,h])=>{
      const p=[0,0,0]
      for(const k of [n,u*a,v*h]) p[Math.abs(k)-1]=Math.sign(k)*size[Math.abs(k)-1]/2
      const [x,y,z]=at(p)
      if(Math.min(x,y,z)<-.001 || Math.max(x,y,z)>16) throw Error('Outside the block: '+[x,y,z])
      const pos=index(vertices,[1-x/16,y/16,z/16])
      const st=index(uvs,[(a>0?r:l)/atlas[0],(h>0?b:t)/atlas[1]])
      return pos+'/'+st
    })
    faces.push('f '+quad.join(' '))
  })
}
function figure(key,x,z,yaw,stance,top) {
  const data=JSON.parse(readFileSync(assets+'figures/classes/'+key+'.json','utf8'))
  const pose=data.poses[stance]??data.poses.neutral, mounts=data.mounts?.[stance]??{}
  const scale=.155, global=turn(identity,[x,top,z],[0,yaw,0])
  const transforms=new Map([[null,point=>global(point.map(v=>v*scale))]])
  faces.push('usemtl '+key)
  for(const [id,node] of Object.entries(data.nodes)) {
    const link=mounts[id]??node
    const at=turn(transforms.get(link.parent),link.offset,link.rotation??pose[id])
    transforms.set(id,at)
    for(const b of node.boxes) box(at,b.center,b.size,b.uv,b.rotation,data.atlas)
  }
}
function finish(i) {return [12*i+.5,112.5,12*i+11.5,123.5]}
function plate(x,z,y,w,h,d,metal,angle=0) {
  box(identity,[x,y+h/2,z],[w,h,d],{all:finish(metal)},[0,angle,0])
}
function die(x,z,yaw,up,north,east) {
  const face=n=>[100.5,(n-1)*16+.5,115.5,n*16-.5]
  box(identity,[x,1.31,z],[.94,.94,.94],{up:face(up),down:face(7-up),
    north:face(north),south:face(7-north),east:face(east),west:face(7-east)},[0,yaw,0])
}
function board() {
  faces.push('usemtl board')
  plate(8,8,0,13.85,.17,13.85,0)
  box(identity,[8,.505,8],[14.5,.67,14.5],{
    up:[.5,.5,95.5,95.5],down:finish(0),all:[.5,98.5,95.5,107.5]})
  for(const i of [1,15]) {
    plate(i,8,.84,.29,.12,13.85,2); plate(8,i,.84,13.85,.12,.29,2)
    for(const j of [1,15]) {
      plate(i,j,.22,1.12,.8,1.12,1)
      plate(i,j,1.02,.86,.12,.86,2,45)
      plate(i,j,1.14,.42,.12,.42,3,45)
    }
  }
  die(7.5,2.38,15,5,1,3); die(8.87,2.7,-23,1,2,3)
  for(const [x,z,count] of [[7.4,13.5,3],[8.55,13.33,2],[9.3,14.1,1]]) {
    for(let i=0;i<count;i++) plate(x,z,.84+.13*i,.76,.13,.76,2,15+25*i)
  }
  for(const [key,x,z,yaw,glaze,stance] of pieces) {
    const h=z>8?1.54:1.28
    faces.push('usemtl board')
    plate(x,z,.84,3.54,.18,3.44,0,yaw)
    plate(x,z,1.02,3.32,h-1.10,3.22,2,yaw)
    plate(x,z,h-.08,3.03,.08,2.93,glaze,yaw)
    figure(key,x,z,yaw,stance,h)
  }
}
export function publishOaths() {
  board()
  const path=assets+'models/block/inn/oaths'
  mkdirSync(dirname(path),{recursive:true})
  const lines=map=>Array.from(map.keys())
  writeFileSync(path+'.obj',['mtllib oaths.mtl',...lines(vertices).map(p=>'v '+p),
    ...lines(uvs).map(p=>'vt '+p),'o oaths',...faces,''].join('\n'))
  const keys=['board',...pieces.map(([id])=>id)]
  writeFileSync(path+'.mtl',keys.map(k=>'newmtl '+k+'\nKd 1 1 1\nmap_Kd #'+k+'\n').join('\n'))
  writeFileSync(assets+'textures/block/inn/oaths.png',tidechart())
  const write=(file,value)=>writeFileSync(assets+file+'.json',JSON.stringify(value,null,2)+'\n')
  const textures={particle:sprite,board:sprite}
  for(const [id] of pieces) textures[id]='lastcitadel:entity/classes/'+id
  for(const low of [false,true]) write('models/block/inn/oaths'+(low?'_low':''),{
    parent:'minecraft:block/block', loader:'neoforge:obj', model:'lastcitadel:models/block/inn/oaths.obj',
    automatic_culling:false,emissive_ambient:false,flip_v:false,render_type:'minecraft:cutout',
    ...(low?{transform:{translation:[0,-.125,0]}}:{}),textures
  })
  const variants={}
  for(const low of [false,true]) ['north','east','south','west'].forEach((face,i)=>{
    variants['facing='+face+',on_table='+low]={model:sprite+(low?'_low':''),y:i*90}
  })
  write('blockstates/'+name,{variants})
  write('models/item/'+name,{parent:sprite,display:{gui:{
    rotation:[30,200,0],translation:[0,2.7,0],scale:[.85,.85,.85]}}})
}
