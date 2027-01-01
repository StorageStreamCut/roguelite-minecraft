// Tidewatch yard equipment. Native block elements and a portable editable Blockbench file.
import {writeFileSync} from 'node:fs'
import {png} from '../copper_star/pixels.mjs'
import {colors,grain,tone,save,loc,block,names,direction} from './paint.mjs'
import {paired} from './wardens.mjs'
const {lead,depth,tide,teal,mint,light,ochre,rust,brass,gold,gleam,red,umber,jewel}=colors
const {floor,round,abs,hypot,min,max,sin,cos}=Math
const paint={oak:0x673121,leather:0x47202a,rope:0xe2a850,iron:0x495471,brass:0xd68135,
  gold:0xffc556,crest:0xa62c34,steel:0x9ca5c3,ink:0x171421,burlap:0xa77846,straw:0xe0b456,
  target:0xc89854,emerald:0x188582,silk:0x165278,ivory:0xffe6be,gem:0x4bdddc}
const slots=Object.keys(paint)
function pixel(u,v){
  const i=(u>>5)+(v>>5)*4, x=u%32,y=v%32,id=slots[i]
  let c=paint[id],a=10*grain(u,v)+10*grain(u>>1,v>>1,3)
  if(id==='target'){
    const d=hypot(x-15.5,y-15.5)
    c=d<3?gold:d<5?red:d<8?0xffdda0:d<11?red:d<14?0xffdda0:d<15?0x342137:0x592032
    a+=grain(x>>1,17,9)*26+grain(x,y,133)*20
    if([5,12,19,26].includes(x))a-=20
    if((x===14&&y===12)||(x===8&&y===18)||(x===19&&y===19))c=lead
  }else if(id==='rope'){
    a+=((x+y*2)%6-3)*13
  }else if(['oak','leather','straw'].includes(id)){
    let k=x+floor(Math.sin(y*.34+x*.18)*1.22)
    a+=grain(k,11,i)*43+grain(x,y>>3,i)*28
    if(id==='straw')a+=sin(x*1.6)*35
    if(id==='leather'&&(y%12===1||y%12===11)&&x%4<2)c=brass
  }else if(['iron','brass','gold','steel'].includes(id)){
    let h=(x+y*2)%21
    a+=h<4?35:h<5?17:h>16?-23:0
    if(grain(x>>2,y,718)<-.46)a+=25
  }else if(id==='gem'){
    if(x+y<16)c=light
    if(x+y>36)c=teal
    if(x+y>46)c=tide
    if(abs(x-y+3)<2)c=0xffffff
  }else{
    a+=(x%2===y%2?7:-7)+sin(x*.48+y*.12)*14
    if(id==='crest'&&abs(x-16)+abs(y-16)<8)c=gold
  }
  return tone(c,a)
}
const atlas=png(128,128,pixel)
const sides=[...direction,'up','down']
const id=n=>'6b021706-2f03-4720-b301-'+String(n).padStart(12,'0')
const clean=p=>p.map(i=>+i.toFixed(5))
let shapes=[]
export function box(mat,x,y,z,w,h,d,axis='y',angle=0,front=null){
  const origin=[x,y,z],r=[w,h,d].map(n=>n/2),from=clean(origin.map((n,i)=>n-r[i])), to=clean(origin.map((n,i)=>n+r[i]))
  if(min(...from)<-16||max(...to)>32)throw Error(mat+' dimensions')
  const faces={}
  for(const [i,face] of sides.entries()){
    const override=front && face==='north'
    const tile=slots.indexOf(override?front:mat)
    if(tile<0)throw Error(mat)
    let [tw,th]=i>3?[w,d]:i%2?[d,h]:[w,h]
    tw=override?32:min(32,max(2,round(tw*2))); th=override?32:min(32,max(2,round(th*2)))
    const u=(tile%4)*32+floor((32-tw)/2),v=(tile>>2)*32+floor((32-th)/2)
    faces[face]={uv:[u,v,u+tw,v+th].map(n=>n/8),texture:'#surface'}
  }
  shapes.push({from,to,...(angle?{rotation:{origin,axis,angle}}:{}),faces})
}
export function exportModel(key,en,ru,pairedBlock=true){
  const textures={surface:loc('workshop'),particle:loc('walk1')}
  const model={parent:'minecraft:block/block',textures,elements:shapes}
  const out=url=>new URL('models/'+url,import.meta.url)
  const editable=shapes.map(({from,to,faces,rotation},i)=>{
    const rot=[0,0,0]
    if(rotation)rot['xyz'.indexOf(rotation.axis)]=rotation.angle
    const name=slots[floor(faces.south.uv[0]/4)+4*floor(faces.south.uv[1]/4)]
    return {name:name+' '+(i+1),type:'cube',uuid:id(i+1),from,to,autouv:0,box_uv:false,
      origin:rotation?.origin??clean(from.map((v,k)=>(v+to[k])/2)),rotation:rot,
      faces:Object.fromEntries(sides.map(f=>[f,{uv:faces[f].uv.map(v=>v*8),texture:0}]))}
  })
  const bb={meta:{format_version:'4.10',model_format:'java_block',box_uv:false},name:key,
    resolution:{width:128,height:128},elements:editable,outliner:editable.map(q=>q.uuid),
    textures:[{uuid:id(9000),name:'workshop.png',id:'0',width:128,height:128,uv_width:128,uv_height:128,
      mode:'bitmap',source:'data:image/png;base64,'+atlas.toString('base64')}]}
  writeFileSync(out(key+'.bbmodel'),JSON.stringify(bb)+'\n')
  save('models/block/tide/'+key+'.json',JSON.stringify(model)+'\n')
  if(pairedBlock)paired(key,en,ru)
  else{
    names(key,en,ru)
    block(key,Object.fromEntries(direction.map((f,i)=>['facing='+f,{model:loc(key),y:90*i}])))
  }
  console.log(key,shapes.length+' editable parts')
  shapes=[]
}
function foot(){
  box('oak',8,1,8,14,2,3.8)
  box('oak',8,1.08,8,3.8,2.1,14)
  for(const s of [-1,1]){
    box('iron',8+s*5.9,1,8,1.4,2.08,4.1)
    box('iron',8,1,8+s*5.9,4.1,2.11,1.4)
    box('brass',8+s*5.9,2.16,8,.75,.3,.75,'y',45)
    box('brass',8,2.22,8+s*5.9,.75,.3,.75,'y',45)
    box('oak',8+s*2.7,4.1,8,1.1,5.7,1.6,'z',s*45)
    box('oak',8,4.1,8+s*2.7,1.6,5.7,1.1,'x',-s*45)
  }
  box('oak',8,10,8,2.9,16,2.9)
  for(const y of [2.4,6.1,9.3])box('iron',8,y,8,3.2,1.1,3.2)
}
function quintain(){
  foot()
  box('burlap',8,15.8,8,8,11.3,6.5)
  box('straw',8,11,8,8.35,1.4,6.8)
  box('straw',8,22,8,8.35,1.6,6.8)
  for(const y of [12,12.85,20.8,21.5])box('rope',8,y,8,8.5,.52,6.98)
  box('leather',8,14.4,8,9,1.75,7.18)
  box('brass',8,14.4,4.33,2.15,1.96,.5)
  box('ink',8,14.4,4,1.54,1.45,.32)
  box('iron',8,14.4,3.8,1.25,.4,.3)
  box('oak',8,19.5,8,22,2.1,2.5)
  for(const s of [-1,1]){
    box('straw',8+s*6.8,19.5,8,5.2,3.95,4.15)
    for(const k of [4.75,5.5,7.7,8.4,9.1])
      box('rope',8+s*k,19.5,8,.47,4.2,4.32)
    box('iron',8+s*10,19.5,8,.86,2.48,2.88)
    box('brass',8+s*10.48,19.5,8,.35,1.54,1.68)
    box('crest',8+s*4.9,21.4,8,3.3,1.3,5.92,'z',-22.5*s)
    box('brass',8+s*4.9,22.09,8,3.54,.46,6.05,'z',-22.5*s)
    box('gold',8+s*5.1,21.4,4.95,.72,.72,.24,'z',45)
    for(const p of [1.4,2.7,3.6]){
      box('straw',8+s*p,10,6.8,1.03,1.9,4.9,'z',22.5*s)
    }
  }
  box('oak',8,18,4,6.5,6.5,1.4,'z',45)
  box('brass',8,18,3.22,6,6,.42,'z',45)
  box('burlap',8,18,2.85,5.1,5.1,.52,'y',0,'target')
  box('straw',8,25.85,8,6.44,6.92,6.48)
  box('crest',8,23.5,8,6.8,1.6,6.88)
  box('crest',11.9,22.65,7,1.58,4.6,2.56,'z',22.5)
  box('iron',8,28.35,8,7.28,3.85,7.48)
  box('iron',8,30.4,8,5.88,1.24,6.68)
  box('steel',8,31.22,8,2.1,.93,6.85)
  box('ink',8,26.24,4.46,6.1,1.34,.4)
  box('iron',8,25,4.12,6.18,1.35,.8)
  box('brass',8,27.18,7.98,7.62,.65,7.9)
  box('brass',8,26.13,3.72,1.03,2.67,.6)
  box('gold',8,28.43,4,.93,.93,.43,'z',45)
  for(const s of [-1,1]){
    box('iron',8+s*3.1,25.86,7,1.26,3.9,6.46)
    box('brass',8+s*3.1,25.86,3.59,.48,2.45,.41)
  }
  exportModel('quintain','Quintain','Ристалищное чучело')
}
function buckler(){
  foot()
  box('oak',8,21.8,8,2.92,13,3.1)
  box('oak',8,20.7,8,14,3,2.96)
  box('leather',8,21,5.6,12,12,2.3,'z',45)
  box('brass',8,21,5.2,11.47,11.47,2.3,'z',45)
  box('burlap',8,21,4.1,13.3,13.3,2.8,'y',0,'target')
  for(const s of [-1,1]){
    box('iron',8+s*6.44,21,4.1,.65,13.8,3)
    box('iron',8,21+s*6.44,4.1,12.56,.65,3)
    for(const j of [-1,1])box('gold',8+s*6.4,21+j*6.42,2.4,.78,.78,.52,'z',45)
  }
  box('gold',8,21,2.45,1.8,1.8,.7,'z',45)
  exportModel('buckler','Bowyer’s mark','Щит лучника')
}
export function carvings(){
  save('textures/block/tide/workshop.png',atlas)
  quintain()
  buckler()
}
