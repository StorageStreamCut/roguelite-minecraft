// Static C-R04 models, in the same display poses as the inn's tabletop.
// Emit a two-block collectible sculpture, using the original 512 px material. No new poses or motion.
import {readFileSync} from 'node:fs'
import {assets} from '../copper_star/pixels.mjs'
import {save,json,names,loc,direction} from './paint.mjs'
const sides=['north','south','east','west','up','down']
const planes=[[-3,1,-2],[3,-1,-2],[1,3,-2],[-1,-3,-2],[2,1,-3],[-2,1,3]]

function transform(parent, [dx,dy,dz], rotation=[0,0,0]) {
  const rad=rotation.map(v=>v*Math.PI/180)
  const [a,b,c]=rad.map(Math.cos), [d,e,f]=rad.map(Math.sin)
  return ([u,v,w])=>{
    const t=b*u+e*(d*v+a*w), h=a*v-d*w
    return parent([dx+c*t-f*h,dy+f*t+c*h,dz-e*u+b*(d*v+a*w)])
  }
}
function bake(key,stance){
  const tree=JSON.parse(readFileSync(assets+'figures/classes/'+key+'.json','utf8'))
  const pose=tree.poses[stance]??tree.poses.neutral, mounts=tree.mounts?.[stance]??{}
  const frames=new Map([[null,v=>v]])
  const quads=[]
  for(const [id,node] of Object.entries(tree.nodes)){
    const link=mounts[id]??node
    const basis=transform(frames.get(link.parent),link.offset,link.rotation??pose[id])
    frames.set(id,basis)
    for(const box of node.boxes){
      const world=transform(basis,box.center,box.rotation)
      planes.forEach(([n,u,v],i)=>{
        const [l,t,r,b]=box.uv[sides[i]]
        const quad=[[-1,-1],[-1,1],[1,1],[1,-1]].map(([a,h])=>{
          const p=[0,0,0]
          for(const k of [n,u*a,v*h])p[Math.abs(k)-1]=Math.sign(k)*box.size[Math.abs(k)-1]/2
          return [world(p),[(a>0?r:l)/tree.atlas[0],(h>0?b:t)/tree.atlas[1]]]
        })
        quads.push(quad)
      })
    }
  }
  const pts=quads.flat().map(q=>q[0])
  const low=[0,1,2].map(i=>Math.min(...pts.map(p=>p[i])))
  const high=[0,1,2].map(i=>Math.max(...pts.map(p=>p[i])))
  const scale=1.985/(high[1]-low[1])
  const vertices=new Map(),uvs=new Map()
  function index(map,values){
    const value=values.map(n=>+n.toFixed(7)).join(' ')
    if(!map.has(value))map.set(value,map.size+1)
    return map.get(value)
  }
  const faces=quads.map(quad=>'f '+quad.map(([[x,y,z],uv])=>{
    const v=index(vertices,[.5-x*scale,.003+(y-low[1])*scale,.5+z*scale])
    return v+'/'+index(uvs,uv)
  }).join(' '))
  const path='models/block/tide/'+key
  save(path+'.obj',['mtllib wardens.mtl',...Array.from(vertices.keys(),v=>'v '+v),
    ...Array.from(uvs.keys(),uv=>'vt '+uv),'o '+key,'usemtl enamel',...faces,''].join('\n'))
  const texture='lastcitadel:entity/classes/'+key
  json(path,{parent:'minecraft:block/block',loader:'neoforge:obj',model:'lastcitadel:'+path+'.obj',
    automatic_culling:false,emissive_ambient:false,flip_v:false,render_type:'minecraft:cutout',
    textures:{particle:texture,enamel:texture}})
  console.log(key,quads.length+' quads',low.map((v,i)=>+(v*scale).toFixed(2)),high.map(v=>+(v*scale).toFixed(2)))
}
export function paired(key,en,ru,lower=key,upper='empty'){
  const variants={}
  for(const half of ['lower','upper'])direction.forEach((f,i)=>{
    variants['facing='+f+',half='+half]={model:loc(half==='lower'?lower:upper),y:90*i}
  })
  names(key,en,ru)
  json('blockstates/tide_'+key,{variants})
  json('models/item/tide_'+key,{parent:loc(lower),display:{gui:{
    rotation:[21,210,0],translation:[0,-3.6,0],scale:[.47,.47,.47]}}})
}
export function wardens(){
  save('models/block/tide/wardens.mtl','newmtl enamel\nKd 1 1 1\nmap_Kd #enamel\n')
  json('models/block/tide/empty',{textures:{particle:loc('walk1')},elements:[]})
  for(const [key,name,ru,pose] of [['warrior','Warrior','Воин','stowed'],['mage','Mage','Маг','presentation'],
      ['ranger','Ranger','Следопыт','presentation'],['priest','Priest','Жрец','presentation']]){
    bake(key,pose)
    paired(key,'Founder • '+name,'Основатель · '+ru)
  }
}
