// Illustrated guild calls. Each engraving is a tiny ink print on its own sheet.
import {colors,grain,tone,json,tex,names,loc,horizontal,block,mod} from './paint.mjs'
const {lead,depth,tide,teal,mint,ochre,rust,brass,gold,gleam,red,umber,jewel}=colors
const {abs,min,max,sin,cos,hypot,floor}=Math
const dyes=[0x96383d,0x166c66,0x4c427b,0xbb5c34,0x375979,0x742f53]
function print(k,x,y){
  const u=x-32,v=y-24,a=abs(u),b=abs(v)
  if(k===0){ // cup
    if(b<5&&a<12&&a>6&&abs(v+1)+abs(a-10)<4)return 2
    if(v>=-9&&v<4&&a<8-max(0,v+2))return v===-7?3:1
    if(v>1&&v<8&&a<2||v>=8&&v<=9&&a<=5)return 1
  }else if(k===1){ // serpent
    if(abs(hypot(u,v)-7)<2&&!(v<0&&a<4))return 1
    if(abs(sin(v*.38)*4-u)<2&&b<=10)return 1
    if(abs(u-1)+abs(v+9)<5)return 1
    if(u<0&&v===-8&&u>=-7)return 2
  }else if(k===2){ // bow
    if(abs(a*a/16-v-5)<1.2&&a<13)return 1
    if(a<12&&v===5||a<=1&&b<12)return 2
    if(a<4&&v< -6&&v>=a-11 || a<4&&b>5&&v===10-a)return 1
  }else if(k===3){ // citadel
    if(v>4&&v<9&&a<12)return 1
    if(a<4&&v<a-6&&v>a-13||a<3&&b<8)return 1
    if(abs(a-8)<3&&v> -5&&v<7||v===-5&&a>=5&&a<=10&&a%2===0)return 1
  }else if(k===4){ // blades
    if(a<10&&v===9-a&&v>3||a===b&&a<12)return 2
    if(abs(a-b)<2&&a<9)return 1
    if(abs(a-7)+abs(v-6)<3)return 1
    if(abs(a-10)+abs(v+10)<3)return 1
  }else{ // crown
    if(v<5&&v>-8+min(a,abs(a-10))*2&&a<10-v*.24)return 1
    if(v>5&&v<9&&a<9)return 2
    if(v===-10&&(a===10||!a))return 2
  }
  return 0
}
function call(k,x,y){
  const u=abs(x-31.5),v=abs(y-31.5),m=max(u,v),j=grain(x,y,340)
  const base=[0xf2cd8b,0xdfb67b,0xf6d598,0xf3c694,0xd8bc90,0xe6b579][k]
  let c=base
  if(m>29)c=ochre
  else if(m>28||m>25&&m<27)c=dyes[k]
  if(v>22&&u>22&&u+v<52)c=umber
  const mark=print(k,x,y),r=hypot(x-32,y-24)
  if(r<15)c=tone(base,-14)
  if(abs(r-15)<.6||abs(r-17)<.6&&x%3!==0)c=dyes[k]
  if(mark)c=mark===1?dyes[k]:mark===2?umber:gold
  if(y>=44&&y<57&&y%3===2&&x>11&&x<(y===56?34:52)&&grain(x,y,k)<.34)c=umber
  if(y===45&&u<17)c=dyes[k]
  if((x===10||x===53)&&y>12&&y<38&&y%4<2)c=rust
  if(u>18&&v>20&&abs(u-v)<1)c=brass
  return tone(c,j*22+grain(x>>1,y>>2,k)*18+grain(x>>3,y>>3,21)*18)
}
function notice(k){
  const key='call_'+k,material=loc(key)
  tex(key,(x,y)=>call(k,x,y),64)
  const textures={particle:'#paper',paper:material,walnut:'lastcitadel:block/inn/boards0',metal:loc('seam'),
    wax:'lastcitadel:block/inn/hearthrug'}
  const elements=[]
  function part(x1,y1,z1,x2,y2,z2,surface,uv=[0,0,16,16]){
    const faces=Object.fromEntries(['north','east','south','west','up','down'].map(d=>[d,
      {texture:'#'+(surface==='paper'&&d!=='north'?'walnut':surface),uv}]))
    elements.push({from:[x1,y1,z1],to:[x2,y2,z2],faces})
  }
  const a=k%2?1.1:2.6,b=k%3===1?.4:1.75,h=k%3===0?12:13.33
  part(1.7,.76,15.46,14.4,14.9,15.94,'paper')
  part(a,b,14.97,a+12.33,b+h,15.44,'paper')
  part(a-.4,b+h-.5,14.42,a+12.65,b+h+.4,15.6,'paper',[2,1.3,14,2.1])
  part(a+5.73,b+h-.36,13.92,a+6.6,b+h+.62,15.91,'metal',[6,6,10,10])
  const s=a+(k%2?9.8:2.3)
  part(s-.51,b-.42,14.18,s+.46,b+3.76,14.94,'wax',[4,4,8,11])
  part(s-1.42,b+.95,13.85,s+1.42,b+2.9,14.93,'wax',[4,4,11,11])
  part(s-.98,b+.54,13.82,s+.98,b+3.32,14.91,'wax',[4,4,11,11])
  part(s-.6,b+1.37,13.4,s+.6,b+2.5,13.87,'metal',[6,6,10,10])
  names(key,'Guild writ '+(k+1),'Подписной лист · '+(k+1))
  json('models/block/tide/'+key,{parent:'minecraft:block/block',textures,elements})
  horizontal(key)
}
function cloth(k){
  const name='cloth_'+k
  tex(name,(x,y)=>{
    const u=mod(x,16),v=mod(y,16),a=abs(u-7.5),b=abs(v-7.5)
    let c=dyes[k]
    if(a+b>6&&a+b<8)c=k===1?mint:brass
    if(a+b<2)c=gleam
    if(x===0||x===31)c=ochre
    if(y<3||y>28)c=y%2?gold:brass
    if(y===4||y===27)c=gold
    if((a<2||b<2)&&a+b>7)c=gold
    return tone(c,grain(x,y,14)*19+cos(x*.61)*16+sin(x*.22)*11+(x%2===y%2?4:-5))
  })
  names(name,'Brocade '+(k+1),'Парча · '+(k+1))
  json('models/block/tide/'+name,{parent:'minecraft:block/cube_all',textures:{all:loc(name)}})
  block(name,{'':{model:loc(name)}})
}
export function brocade(){for(let k=0;k<6;k++){notice(k);cloth(k)}}
