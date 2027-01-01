// The landscape is the authored B-R01 destination. Its setting matches the new lunar facade.
import {rose,rim} from './finishes/sky.mjs'
import {writeFileSync} from 'node:fs'
import {png} from '../copper_star/pixels.mjs'
import {colors,grain,tone,mod,json,tex,names,loc,direction} from './paint.mjs'
const {light,gold,gleam,jewel}=colors
const {abs,min,max,hypot,sin,cos,atan2,PI,floor}=Math
const TAU=2*PI
const sky=[0x101232,0x151d43,0x1d2b63,0x283a80,0x304d9c,0x4467bd,0x5788db,0x6bb2eb,0x91e2f6,0xc0fbff]
const dawn=[0x17224a,0x2d2965,0x4d386e,0x884171,0xa95268,0xe27567,0xfd995d,0xffcb71,0xffec96]
const dark=0x090d20, ice=0xebffff
const pick=(arr,i)=>arr[max(0,min(arr.length-1,floor(i)))]
const glints=[[-46,-24,3],[-25,-53,4],[12,-70,3],[38,-37,6],[59,-7,4],[-62,7,3],[-50,-47,2],[6,-46,2],[71,12,2],[-29,-16,3]]
const stars=new Map()
function sparkle(x,y){
  let cell=(x+112)+224*(y+112)
  return stars.get(cell)
}
for(const [x,y,r] of glints)for(let i=-r;i<=r;i++){
  const p=x+112+224*(y+112),color=abs(i)<r/2?ice:sky[7]
  stars.set(p+224*i,color)
  if(abs(i)<r*.86)stars.set(p+i,color)
  if(abs(i)<r*.38){stars.set(p+225*i,ice);stars.set(p-223*i,ice)}
}

function kingdom(x,y){
  const u=x+112,v=y+112,d=hypot(x,y),t=atan2(y,x)
  const n=grain(u,v,396),g=grain(u>>1,v>>1,186)
  let c=pick(dawn,(y+8)*.16+4+n*.4)
  const moon=hypot(x+8,y-5)
  if(y<-20)c=pick(sky,5+y*.062+g*.8)
  if(moon<30)c=moon>28?gleam:0xffe7ac
  const w=y+56+11*sin(.048*x)+4*sin(.146*x)
  const shine=9*sin(x*.15)+4*cos(x*.5)+17*grain(u>>1,1,716)
  if(w+shine/2<12 && w>-20 && y<-26)c=pick(sky,7-abs(w+5)*.24+g*.82+shine*.13)
  if(n<-.485 && y<-22)c=light
  for(const [cx,cy,w] of [[-43,-7,23],[46,12,27],[-7,-31,17],[54,-28,12],[-59,15,12]]){
    const p=abs(x-cx),h=abs(y-cy+Math.floor(p/8))
    if(p+h*6<w+g*6)c=h<1?0xf9a888:0x9c5d87
  }
  c=sparkle(x,y)??c
  const m=abs(x)
  if(y>32-.3*m+6*sin(x*.23)+3*cos(x*.43)+g*3)c=0x654875
  if(y>37-.35*m+8*sin(x*.16)+3*sin(x*.63)+n*2)c=0x353566
  // Five needle spires, lower rotunda and the short broken curtain wall.
  for(const [cx,base,h,w] of [[-24,24,20,3],[20,27,24,4],[0,26,43,6],[-10,27,28,4],[11,28,21,3]]){
    const k=x-cx, a=base-h, dist=abs(k)
    if(y>=a && dist<=w && y<=base){
      c=k<=-w+1?0xa35f61:k<0?0x4d3a62:0x242548
      if(y===a+2||y===a+9)c=0x191c3b
      if(y>a+3 && mod(k+1,4)===1 && mod(y,8)<3)c=gold
    }
    if(y<a && dist<= (y-a+2*w+2)*.49 && dist<=w+1)c=k<0?0x59385c:0x131833
    if(!k && y<=a-2*w && y>=a-2*w-6)c=dark
    if(y===a-2*w-6 && k>=0 && k<=5)c=jewel
  }
  if(m<34 && y>19+m*.17+(mod(x,5)<3?0:3))c=0x141933
  if(y>29-m*.1+3*sin(.37*x)+n*3)c=0x11142e
  if(y>36-m*.25 && y<55 && n<-.412)c=0xee943d
  if(m<4 && y>25 && y<40 && (y-27)>m*.8)c=gold
  if(y>42+cos(x*.19)*4){
    c=pick(sky,1+n+g*3+sin(y)*1.3)
    const lane=abs(x-10*sin(y*.16))+grain(v,0)*12
    if(lane<6+(y-41)*.37 && n<.1)c=pick(dawn,6+n*4+g*4)
    if(m>60-(y-40)*.6+n*5)c=dark
  }
  // The river is seen through a turbulent, faceted blue rim.
  const orbit=d+2.7*sin(t*7+d*.04)+2*sin(t*3)+1.2*g
  if(orbit>70){
    let h=orbit*.19+t*3
    c=pick(sky,3+(orbit-70)*.19+sin(h)*1.7+n*2.7)
    if(mod(h,PI)<.17 && d>76)c=light
    if(orbit>83&&n<-.424)c=ice
  }
  if(d>93)c=pick(sky,9-(d-93)*1.9+n)
  return c
}

function window(key,en,ru,artist){
  const variants={}, pattern=[]
  const pixel=(x,y)=>rim(artist,x,y)
  for(let i=0;i<49;i++){
    const u=i%7, v=floor(i/7), tile=key+'_'+i
    tex(tile,(x,y)=>pixel(u*32+x,v*32+y))
    const faces=Object.fromEntries([...direction,'up','down'].map(d=>[d,{texture:d==='north'?'#glass':'#rim',cullface:d}]))
    faces.north.neoforge_data={block_light:14,ambient_occlusion:false}
    json('models/block/tide/'+tile,{textures:{particle:'#glass',glass:loc(tile),rim:loc('walk1')},
      elements:[{from:[0,0,0],to:[16,16,16],shade:false,faces}]})
    direction.forEach((f,j)=>variants['facing='+f+',tile='+i]={model:loc(tile),y:90*j})
    pattern.push('t:'+key+'[n,tile='+i+'] '+(3-u)+' '+(6-v)+' 0')
  }
  names(key,en,ru)
  json('blockstates/tide_'+key,{variants})
  json('models/item/tide_'+key,{parent:loc(key+'_24')})
  writeFileSync(new URL('drawings/stamps/'+key+'.draw',import.meta.url),pattern.join('\n')+'\n')
  if(process.argv[3])writeFileSync(process.argv[3]+'/'+key+'.png',png(224,224,pixel))
}
export function glass(){
  window('eclipse','Moonrise • rose window','Лунная роза',rose)
  window('kingdom','Beyond the ford • portal','За переправой · портал',kingdom)
}
