import {mod,grain,tone,tile,ink,black,mix,snow,grit,relief,dist,tex,names,loc,json,block,
        animate,facets,faces} from './tiles.mjs'
const {abs,min,max,sin,cos,hypot,floor,atan2,PI}=Math

function base(x,y,rim){
  const u=abs(x-15.5),v=abs(y-15.5),d=dist(x,y)
  let c=d<3?[ink,rim,black][d]:0x323445
  if(u+v>21)c=0x32333f
  if(u>10&&v>10&&hypot(u-12,v-12)<1.9)c=u+v>24?0x68707a:0x9c9fa2
  return tone(c,grit(x,y,28))
}
function lightwell(x,y) {
  const u=abs(x-15.5),v=abs(y-15.5),r=hypot(u,v)
  let c=base(x,y,0x646e79)
  if(r<13)c=0x1e2736
  if(r<11)c=r>9?0x819395:r>7?0x394b59:0xa9d0ce
  if(r<6)c=r<4?snow:0xd9efec
  if(u<1&&r>8||v<1&&r>8)c=0x273b4d
  return tone(c,grit(x,y,55)*.76)
}
function north(x,y){
  const a=abs(x-15.5),b=abs(y-15.5),r=hypot(a,b)
  const p=max(a,b)+2.5*min(a,b)
  let c=base(x,y,0x728aa6)
  if(r<13)c=r<11.5?0x264771:0x829eb5
  if(p<15||min(a,b)<1)c=0x73c1e6
  if(a+b<10||p<11)c=0xb6e5f6
  if(p<9||r<4)c=snow
  if(abs(a-b)<1&&r<12)c=0x87c9e5
  if(a+b<4)c=snow
  return tone(c,grit(x,y,14)*.72)
}
function iris(x,y){
  const u=abs(x-15.5),v=abs(y-15.5),d=max(u,v,.68*(u+v))
  let c=base(x,y,0x9186a3)
  if(d<13)c=0x2a233e
  if(d<11)c=d>9?0x807798:0x51436e
  if(d<8)c=d>6?0xb7afcf:0xe6e1f4
  if(u+v<7)c=0xf6fbff
  if(min(u,v)<1&&d<13)c=d>7?0x9185b4:snow
  if(abs(u-v)<1&&d<6)c=0xfcfcff
  return tone(c,grit(x,y,65)*.64)
}
function grate(x,y){
  const u=abs(x-15.5),v=abs(y-15.5)
  let c=base(x,y,0x64666a)
  if(u<10&&v<11)c=ink
  if(u<8&&v<9)c=u>6||v>7?0x858f97:0xdce1df
  if(u<10&&(v===3.5||v===2.5))c=v===3.5?0x222630:0x616268
  if(u>10&&u<13&&v<6)c=0x803b43
  return tone(c,grit(x,y,95))
}
function pearl(x,y){
  const u=abs(x-15.5),v=abs(y-15.5)
  let c=base(x,y,0x735446)
  if(u+v<15)c=u+v<12?0x4c7f7b:0x283641
  if(u+v<9)c=u+v<7?0xf9eed4:0xc9bca1
  if((u<2||v<2)&&u+v>8)c=0xbaa48a
  return tone(c,grit(x,y,46))
}

// A white deck light with a ribbed opal cylinder and a separate, unlit metal cage.
// The hanging and standing versions fit the standard LanternBlock shapes.
function cabinGlass(x,y){
  const u=abs(x-15.5),v=abs(y-15.5)
  let c=u>13?0x8db6bc:u>10?0xb3d6dc:0xe7f6f7
  if(u<4)c=snow
  if(y%8===0)c=mix(c,0x558599,.34)
  if(y%8===1)c=mix(c,snow,.52)
  return tone(c,grit(x,y,83)*.6-v*.5)
}
function cabinMetal(x,y){
  let c=0x334a54
  const p=y%8
  if(p===0)c=0x1c2a34
  if(p===1)c=0x74908e
  if(x%16<2)c=tone(c,-14)
  if(x%16===3)c=tone(c,12)
  return tone(c,grit(x,y,71))
}
function cage(){
  const key='sea_lantern'
  tex('opal',cabinGlass)
  tex('bronzed_iron',cabinMetal)
  animate('opal',cabinGlass,(c,x,y,t)=>tone(c,9*sin(t+x*.23)-4))
  const variants={}
  for(const high of [false,true]){
    const id=high?key+'_hung':key
    const elements=[]
    function box(x0,y0,z0,x1,y1,z1,luminous=false){
      const offset=Number(high)
      const sides=facets(luminous?'glass':'iron',luminous?15:0,false)
      for(const d of faces)sides[d].uv=[0,0,16,16]
      elements.push({from:[x0,y0+offset,z0],to:[x1,y1+offset,z1],shade:!luminous,faces:sides})
    }
    box(5,0,5,11,1,11)
    box(5.35,1,5.35,10.65,6.45,10.65,true)
    for(const x of [5.1,10.3])for(const z of [5.1,10.3])box(x,.8,z,x+.6,6.7,z+.6)
    box(4.95,6.4,4.95,11.05,7.3,11.05)
    box(6,7.3,6,10,8.35,10)
    // The bale stands upright on the pier, with a second loop meeting the overhead chain.
    for(const x of [6.8,8.7])box(x,8.3,7.75,x+.5,10.4,8.25)
    box(6.8,10.35,7.75,9.2,10.85,8.25)
    if(high){
      for(const z of [6.9,8.65])box(7.7,10.15,z,8.3,15,z+.5)
      box(7.7,10.15,6.9,8.3,10.65,9.15)
    }
    json('models/block/tide/'+id,{parent:'minecraft:block/block',
      textures:{particle:'#iron',iron:loc('bronzed_iron'),glass:loc('opal')},elements})
    variants['hanging='+high]={model:loc(id)}
  }
  block(key,variants)
  names(key,'Opal harbour lantern','Белый портовый фонарь')
}
export function lamps(){
  const sweep=(c,x,y,t)=>{
    if((c&255)<120)return c
    const a=atan2(y-15.5,x-15.5)
    return tone(c,20*Math.pow(max(0,cos(a-t)),5)-6+4*cos(t))
  }
  const gleam=(c,x,y,t)=>(c&255)<143?c:tone(c,10*cos(t+(x+y)*.19)-4)
  tile('square_light','Round well light','Круглый фонарь площади','sea_lantern',lightwell,{light:13,glint:gleam})
  tile('moon_light','Northern star','Полярная звезда','sea_lantern',north,{light:14,glint:sweep})
  tile('iris_light','Opal of the archive','Опал архива','sea_lantern',iris,{light:14,glint:gleam})
  tile('steel_light','Guard grille','Караульная решётка','sea_lantern',grate,{light:13})
  tile('loom_light','Pearl of the guild','Перламутр гильдии','sea_lantern',pearl,{light:13,glint:gleam})
  cage()
}
