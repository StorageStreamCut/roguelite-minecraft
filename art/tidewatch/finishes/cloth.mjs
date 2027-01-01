import {mod,grain,tone,tile,ink,mix,grit,dist,tex,names,loc,json,block} from './tiles.mjs'
const {abs,min,max,sin,cos,hypot,floor}=Math

function thread(x,y,folds=1) {
  return 12*grain(x,y,13)+6*grain(x>>1,y>>2,32)+(x%2===y%2?5:-5)
    +folds*(8*cos(x*Math.PI/8)+6*sin(x*Math.PI/4)+5*cos(x*Math.PI/16))
}
const swatches=[
  ['Madder damask','Крапповая камка',0x893e46,0xbb6e6c,0xe3aa8b],
  ['Sage linen','Шалфейный лён',0x33726c,0x709a83,0xc0c7a0],
  ['Flax twill','Льняная саржа',0xc0ae94,0x9c796c,0x5c4a52],
  ['Clay check','Глиняная клетка',0xa55441,0xc68460,0xe5b587],
  ['Woad ikat','Индиговый икат',0x335579,0x527697,0xb4bdaf],
  ['Plum silk','Сливовый шёлк',0x6a405f,0x975873,0xd39898]
]
function sample(k,x,y) {
  const [,,ground,dye,floss]=swatches[k]
  const u=x%16-7.5,v=y%16-7.5,a=abs(u),b=abs(v)
  const weave=mod(y-(x<16?x:31-x),5)
  let c=ground
  switch(k){
    case 0: { // a repeating calyx, one warp thread wide
      const leaf=abs(a-3)+abs(v+1)
      if(leaf<3.1||a+abs(v+4)<2.9)c=dye
      if(a<1&&v>=0&&v<5||abs(a-3)+abs(v-3)<1.9)c=floss
      if(a+b>13)c=dye
      break
    }
    case 1:
      if(x%8<3)c=mix(c,dye,.46)
      if(mod(y,12)<3)c=mix(c,dye,.44)
      if(min(x,31-x)===3||y===5||y===26)c=floss
      break
    case 2:
      if(weave<2)c=tone(ground,-11)
      if(x===4||x===27)c=dye
      if(y===2||y===29)c=floss
      if(a+b<2)c=dye
      break
    case 3:
      if(a<3)c=dye
      if(b<3)c=mix(c,floss,.46)
      if(a===5.5||b===5.5)c=tone(c,-26)
      if(a<1&&b<1)c=floss
      break
    case 4: {
      const row=abs(mod(y-abs(x-15.5)*.8+(x%2)*1.3,16)-8)
      if(row<4)c=dye
      if(row<1.4)c=floss
      if(a<1)c=tone(c,-13)
      break
    }
    case 5: {
      const stem=abs(mod(x+sin(y*Math.PI/8)*3,16)-8)
      if(stem<1||abs(stem-3)+abs(b-4)<2)c=dye
      if(stem<1&&a<2)c=floss
      if(stem>6)c=tone(c,-10)
    }
  }
  if(y===0||y===31)c=tone(ground,-24)
  return tone(c,thread(x,y,k===5?1.32:1))
}

// The runner is quieter than the vaulted windows. Four-pointed stars only on
// alternate knots of the warp, with broken filaments down the outer selvage.
function silk(x,y){
  const u=abs(x-15.5),v=abs(y-15.5)
  let c=0x284466
  const p=abs(mod(x+y,32)-16),q=abs(mod(x-y,32)-16)
  if(min(p,q)<1.6)c=0x345579
  if(min(p,q)<.9)c=0x406281
  if(max(u,v)+3*min(u,v)<8)c=0x52799a
  if(max(u,v)+4*min(u,v)<5)c=0x89b2c7
  if(u+v>26)c=0x365471
  return tone(c,thread(x,y,.37))
}
function tape(x,y){
  const a=abs(x-15.5),b=abs(y-15.5)
  let c=0x25354e
  if(a<11)c=0x335379
  if(a>8&&a<10||a>12&&a<14)c=0x708eaa
  if(a+abs(b-7)<5)c=0x1f375a
  if(a+abs(b-7)<3)c=0x8eafc4
  if(a+b>19&&a+b<21&&a<10)c=0x6891b0
  if(a<1&&b<4)c=0x7291a5
  return tone(c,thread(x,y,.45))
}
function garnet(x,y){
  const u=abs(x-15.5),v=abs(y-15.5),t=mod(y+floor(u*.75),16)
  let c=0x672235
  if(t>7)c=0x71273a
  if(t===3||t===9)c=0x802d3d
  if(u+v<4)c=0x8b3545
  if(u+v<2)c=0xab6262
  return tone(c,thread(x,y,.73))
}
function braid(x,y){
  const a=abs(x-15.5),k=mod(y-floor(a*.8),16)
  let c=0x63253a
  if(a>10)c=a<12?0xafa79c:a<14?0x3e3442:0x282837
  else if(k<6)c=k<2?0xa66969:0x842f43
  if(a<1.5&&k<4)c=0xc4b1a3
  return tone(c,thread(x,y,.72))
}
function sail(x,y){
  const u=mod(x,16)
  let c=0x294459
  if(u===1||u===14)c=0x497384
  if(y===0||y===30)c=0x82a1a1
  if(y===3||y===27)c=x%4<2?0xb7c7bc:0x496878
  return tone(c,thread(x,y,1.3))
}
export function cloth(){
  for(const [k,[en,ru]] of swatches.entries()){
    const id='cloth_'+k
    tex(id,(x,y)=>sample(k,x,y))
    names(id,en,ru)
    json('models/block/tide/'+id,{parent:'minecraft:block/cube_all',textures:{all:loc(id)}})
    block(id,{'':{model:loc(id)}})
  }
  tile('moon_velvet','Blue velvet','Синий бархат','blue_wool',silk)
  tile('moon_hem','Silver selvage','Серебряная кромка','light_blue_wool',tape)
  tile('garnet','Oxblood serge','Бордовый драп','red_wool',garnet)
  tile('garnet_hem','Guard braid','Гвардейский галун','brown_wool',braid)
  tile('sea_canvas','Storm canvas','Штормовая парусина','blue_wool',sail)
}
