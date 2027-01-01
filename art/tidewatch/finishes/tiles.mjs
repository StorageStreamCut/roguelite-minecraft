// Finishes for B-R01. One game block per material. The mod provides a complete still
// frame and the separate local pack adds slow highlights without changing world light.
import {mkdirSync,writeFileSync} from 'node:fs'
import {png} from '../../copper_star/pixels.mjs'
import {mod,grain,tone,json,tex,names,loc,direction,block} from '../paint.mjs'

export {mod,grain,tone,tex,names,loc,json,block,direction}
export const faces=[...direction,'up','down']
export const ink=0x171b28,black=0x101521,snow=0xeffbff
export const mix=(a,b,t)=>{
  const k=Math.max(0,Math.min(1,t))
  const ch=i=>Math.round((a>>i&255)*(1-k)+(b>>i&255)*k)
  return ch(16)<<16|ch(8)<<8|ch(0)
}
export const grit=(x,y,n=0)=>13*grain(x,y,n)+11*grain(x>>1,y>>1,n+1)+7*grain(x>>2,y>>2,n+2)
export const dist=(x,y)=>Math.min(x,y,31-x,31-y)
export const relief=(x,y,gap=0)=>{
  const d=dist(x,y)-gap
  return d===0?-33:d===1?(x===1+gap||y===1+gap?16:-12):0
}
export function facets(texname,level=0,cull=true) {
  return Object.fromEntries(faces.map(d=>[d,{texture:'#'+texname,...(cull?{cullface:d}:{}),
    ...(level?{neoforge_data:{block_light:level,ambient_occlusion:false}}:{})}]))
}
export const substitutes={}
export function tile(id,en,ru,plain,paint,{light=0,count=1,glint}={}){
  const models=[]
  for(let k=0;k<count;k++){
    const name=count===1?id:id+k
    const draw=(x,y)=>paint(x,y,k)
    tex(name,draw)
    if(glint)animate(name,draw,glint)
    const shape=light?{parent:'minecraft:block/block',textures:{particle:'#glass',glass:loc(name)},
      elements:[{from:[0,0,0],to:[16,16,16],shade:false,faces:facets('glass',light)}]}:
      {parent:'minecraft:block/cube_all',textures:{all:loc(name)}}
    json('models/block/tide/'+name,shape)
    models.push({model:loc(name)})
  }
  block(id,{'':models.length===1?models[0]:models},count===1?id:id+'0')
  names(id,en,ru)
  substitutes['tide_'+id]=plain
}
const folder=new URL('../pack/assets/lastcitadel/textures/block/tide/',import.meta.url)
export function animate(name,paint,highlight){
  mkdirSync(folder,{recursive:true})
  const frames=12
  const pixels=png(32,32*frames,(x,v)=>{
    const y=v%32,phase=(v>>5)*2*Math.PI/frames
    return highlight(paint(x,y),x,y,phase)
  })
  writeFileSync(new URL(name+'.png',folder),pixels)
  writeFileSync(new URL(name+'.png.mcmeta',folder),JSON.stringify({animation:{frametime:9,interpolate:true}},null,2)+'\n')
}
export function legend(){
  writeFileSync(new URL('../substitutions.json',import.meta.url),JSON.stringify(substitutes,null,2)+'\n')
}
