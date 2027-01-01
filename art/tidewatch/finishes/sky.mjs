import {mod,grain,tone,tex,names,loc,json,block,direction,mix,ink,snow} from './tiles.mjs'
import {writeFileSync} from 'node:fs'
import {png} from '../../copper_star/pixels.mjs'
const {abs,min,max,sin,cos,hypot,floor,atan2,PI}=Math
const TAU=2*PI
const wedge=(theta,n)=>mod(theta+PI/n,TAU/n)-PI/n
const steel=[0x151c30,0x354763,0x65819a,0xc0d7e3,0x7d9bac,0x455b73,0x192139]
const bevel=(v,w=1)=>steel[min(6,max(0,floor(v/w)))]
const spark=(x,y,long,short=long)=>abs(x)*long+abs(y)*short<long*short*.53 &&
  min(abs(x),abs(y))*4+max(abs(x),abs(y))<long
const blues=[0x122044,0x1d3560,0x2a4a7b,0x3c6694,0x5787ac,0x79a9c8,0x99cadf,0xc1e8f2]

// A new 7×7 west-lit crescent in lead. Paired lancets turn around a twelve-leaf rosette.
export function rose(x,y) {
  const d=hypot(x,y),t=atan2(y,x),a=abs(wedge(t,12)),u=d*cos(a),v=d*sin(a)
  const n=grain((x+120)>>2,(y+120)>>2,44)
  let c=0x1f314c
  const blade=abs(u-65)*.54+v
  const radial=abs(v-(83-u)*.58)
  const i=mod(floor(t*6/PI+.5),2)
  if(d>41){
    c=blues[1+i]
    if(blade<18)c=blues[4-i]
    if(blade<14)c=blues[2+i]
    if(v<3&&abs(u-66)<15)c=blues[6]
    if(abs(blade-15)<1.5||abs(blade-19)<1)c=ink
    if(radial<1.6&&u>61)c=0x87acc5
    if(blade<5)c=blues[6]
    if(blade<2)c=snow
    if(abs(a-PI/12)*d<1.5)c=0x101c35
    if(u<55&&v*1.52+abs(u-46)<7)c=0x86bdd9
    if(u>80){
      const shape=abs(u-88)+v*.83
      if(shape<10)c=0x171f36
      if(shape<7)c=blues[5]
      if(shape<5)c=blues[1]
      if(shape<3)c=snow
    }
    const studs=abs(wedge(t+PI/12,12))*d+abs(d-79)
    if(studs<8)c=studs<2?snow:studs<4?0x6096b6:studs<6?0xadc4d2:ink
    if(d>93)c=bevel(d-93,.72)
  }
  if(d<48)c=bevel(48-d,1.12)
  if(d<41){
    c=mix(0x0d1832,0x325489,(y+41)/82)
    if(grain(x,y,342)>.488)c=0x6da4c9
    for(const [a,b,r] of [[11,-9,12],[23,8,5],[2,11,4],[22,-19,3],[16,21,3]]){
      const p=abs(x-a),q=abs(y-b)
      if(max(p,q)+2.8*min(p,q)<r)c=snow
      else if(abs(p-q)<1&&p<r*.42)c=0x9bc7df
    }
    const moon=hypot(x+3,y-1),shadow=hypot(x-9,y+8)
    if(moon<33&&shadow>32){
      c=moon>31?0xc1dbee:shadow<35?0x8dbad1:0xe4f6fb
      if(moon<30&&shadow>36&&abs(wedge(t+.3,13))*d<.7)c=0xb3d6e8
      if(moon<27&&shadow>37&&abs(moon-25)<1)c=snow
    }
  }
  return tone(c,n*13)
}

// The inner landscape keeps its sunset. Only its beaten-metal frame changes.
export function rim(picture,u,v){
  const x=u-112,y=v-112,a=atan2(y,x),d=hypot(x,y)
  const edge=min(u,v,223-u,223-v)
  const tick=abs(wedge(a,48))*d
  let c=picture(x,y)
  if(d>=98)c=bevel(d-98,1.13)
  if(d>105)c=abs(x)+abs(y)>177?0x334969:0x17233c
  if(d>100&&d<105&&tick<1)c=ink
  if(d>106&&d<110&&abs(wedge(a,12))*d<2)c=0xaac9dd
  const px=abs(x)-92,py=abs(y)-92,h=abs(px)+abs(py)
  if(h<18)c=bevel(18-h,1.26)
  if(h<10)c=h<4?snow:h<6?0x769fc2:0x222e56
  if(edge<4)c=bevel(edge,.61)
  return tone(c,grain(u,v,719)*12+grain(u>>1,v>>1,405)*7)
}

// Inlaid chart below the armillary. One quarter is cut into thirty stones.
// Four linked orbits share an astrolabe rim. There are no cardinal arrows here.
const asterism=[[-17,-119,3],[-40,-96,4],[-33,-78,2],[-61,-68,4],[-88,-79,2],[-102,-65,3]]
function segment(x,y,[a,b],[c,d]){
  const t=max(0,min(1,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)))
  return hypot(x-a-t*(c-a),y-b-t*(d-b))
}
const vellum=0xc6bed5,pearl=0xefe9f3,amethyst=0x8e78ad,night=0x242334
export function chartStone(X,Y){
  const px=X-175.5,py=Y-175.5,r=hypot(px,py)
  const a=atan2(py,px),theta=wedge(a,4)
  // Rotate to the north-west quadrant for the engraved constellation.
  const phi=mod(a,PI/2)+PI,x=cos(phi)*r,y=sin(phi)*r
  const p=abs(x),q=abs(y),d=min(p,q),w=max(p,q)
  let c=0x4c485c
  if(r<170){
    c=0x333044
    if(r>160)c=r<163?0x1e1f31:r<165?0x7d738a:r<167?0xaba5b4:0x282639
    else if(r>140){
      c=night
      const step=abs(wedge(a,72))*r
      if(step<1.6&&r>151)c=0x877d97
      if(abs(wedge(a,12))*r<1.8&&r>145)c=vellum
      if(r<143||r>157)c=amethyst
      const m=hypot(d,w-149)
      if(m<13)c=m<11?0x453951:0xbdb2c9
      if(m<8)c=m<6?pearl:amethyst
      if(m<7&&hypot(d-3,w-146)<7)c=night
    }else{
      c=mix(0x282539,0x453958,.47+.32*sin(r*.044+cos(a*8)))
      if(abs(r-134)<1.5||abs(r-68)<1)c=0x766589
      for(const k of [0,PI/4]) {
        const angle=wedge(a+k,4),radius=hypot(r*cos(angle)-69,r*sin(angle))
        if(abs(radius-66)<4)c=night
        if(abs(radius-66)<1.7)c=k?0x856f9f:0xb2a5c4
      }
      if(d<1&&r<136)c=0x776b8a
      if(abs(wedge(a+PI/4,4))*r<1.1)c=0x837096
      for(let i=0;i<asterism.length;i++){
        const point=asterism[i]
        if(i>0&&segment(x,y,asterism[i-1],point)<1)c=0xb3a7cb
      }
      for(const [a,b,size] of asterism){
        const u=abs(x-a),v=abs(y-b)
        if(hypot(u,v)<size+2)c=0x493758
        if(min(u,v)*3+max(u,v)<size*2.7||hypot(u,v)<size)c=pearl
      }
      const bud=hypot(w-114,d)
      if(bud<11)c=bud<7?0x65547b:bud<9?vellum:night
      if(abs(w-114)+d<6)c=0xded7e9
      if(r<56)c=r>53?night:r>51?vellum:r>45?0x605478:night
      if(r<46){
        const v=abs(wedge(a,8))
        if(r*(cos(v)+2.4*sin(v))<44)c=0xae9ec3
        if(r*(cos(v)+2.4*sin(v))<32)c=0x807297
        if(r<19)c=r<13?pearl:night
      }
    }
  }else if(p+q>260){
    const t=abs(p-q)+.62*abs(p+q-305)
    if(t<31)c=night
    if(t<26)c=0x857894
    if(t<22)c=0x3e354f
    if(t<9)c=amethyst
  }
  const seam=(X%32===0||Y%32===0)?-9:(X%32===31||Y%32===31)?5:0
  return tone(c,grain(X,Y,7)*14+grain(X>>1,Y>>1,74)*11+seam)
}
export function chart(){
  const variants={}
  for(let i=0;i<31;i++){
    const name='chart_'+i,u=i===30?5:i%6,v=floor(i/6)
    tex(name,(x,y)=>chartStone(u*32+x,v*32+y))
    json('models/block/tide/'+name,{parent:'minecraft:block/cube_bottom_top',
      textures:{side:loc('iris_stone0'),bottom:loc('iris_stone0'),top:loc(name)}})
    direction.forEach((f,j)=>variants['facing='+f+',piece='+i]={model:loc(name),y:90*j})
  }
  names('chart','Astronomical chart','Карта созвездий')
  block('chart',variants,'chart_30')
  if(process.argv[3])writeFileSync(process.argv[3]+'/chart.png',png(352,352,chartStone))
}
