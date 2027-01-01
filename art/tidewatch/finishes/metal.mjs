import {mod,grain,tone,tile,ink,mix,grit,relief,dist,tex,names,loc,json,block,substitutes} from './tiles.mjs'
const {abs,max,hypot,sin,floor}=Math

function rivet(u,v,base){
  const r=hypot(u,v)
  return r>2.2?base:r>1.5?0x1a202b:u+v<0?0xc0c0b9:u+v<1?0x807e76:0x535360
}
function forged(x,y,k){
  const d=dist(x,y),u=abs(x-15.5),v=abs(y-15.5)
  let c=[0x41444b,0x44484e,0x3e4148][k]
  const scratches=grain(x>>3,y+(x>>2),k+31)
  c=tone(c,grit(x,y,16+k)+9*sin(y*.26+x*.14+k)+relief(x,y)+
    (scratches<-.46?14:0)+grain(x>>1,y>>2,3)*9)
  if(d===2)c=mix(c,0x272838,.38)
  if(d===3 && grain(x,y,3)>.12)c=tone(c,16)
  if(u+v>20 && k===2)c=rivet(u-11,v-11,c)
  return c
}

function band(x,y){
  const u=x%16-7.5,v=y-15.5,d=abs(v)
  const grainLine=grain(x>>3,y,72)*7+grain(x,y,81)*11
  let c=0x48454a
  if(d>=9)c=[0x202633,0x8a8886,0x494e58,0x454954,0x323340,0x272a36,0x11151e][floor(d)-9]
  else c=tone(0x505664,12*sin(.11*x+.3*y)+grainLine)
  if(d>6 && d<8)c=v<0?0x2d303c:0x838388
  return rivet(u,v,tone(c,grainLine))
}

function shield(x,y){
  const u=x-15.5,v=y-15.5,a=abs(u),b=abs(v),d=dist(x,y)
  const cut=max(a-9,v+max(0,a-1)*.86-11,-v-10)
  let c=d<3?0x363844:0x272c36
  if(d===1)c=0x656771
  if(cut<1)c=ink
  if(cut<0)c=u<0?0xababab:0x787781
  if(cut< -2)c=u<0?0x782d3a:0x56212f
  if(cut< -3 && abs(v-a*.91+3)<1.6)c=u<0?0xd4d3cb:0x99949a
  if(a+b<2)c=0xc0bdad
  return tone(c,grit(x,y,227)+relief(x,y))
}

// Annealed steel skirting. The narrow oxblood felt gasket separates dull and burnished iron.
function skirt(x,y){
  const a=abs(x-15.5),b=abs(y-15.5)
  let c=0x34333e
  if(b>8)c=[0x1a1f2c,0x696b73,0x555762,0x8f8b86,0x252631,0x542a36,0x632e39,0x202330][floor(b)-8]
  else if(abs(y-a*.45-11)<2)c=0x535660
  if(b<5&&a<1)c=0x2a2e3b
  return rivet(a-12,b-11,tone(c,grit(x,y,5)+grain(x>>3,y,75)*10))
}
function panels(x,y,k){
  const a=abs(x-15.5),b=abs(y-15.5),d=dist(x,y)
  let c=0x4b3232
  if(d<=3)c=[0x201e28,0x6b524a,0x49302c,0x2d2125][d]
  else if(d===4)c=0x795044
  else{
    c=k?0x5b3931:0x453031
    if(a<1.6||b<1.6)c=0x2c2127
    if(abs(a-b)<1.2)c=0x65443a
  }
  return tone(c,grain(x,y>>3,40)*15+grit(x,y,10)*.6)
}

// A continuous padded work surface. The folded edge of the cloth covers the
// top rail, with a pair of steel pins and a recessed blackened drawer below.
function counter(){
  const id='guard_desk'
  tex(id,(x,y)=>{
    const u=abs(x-15.5),v=abs(y-21)
    if(y<12){
      let c=y<2?0x8c3a47:y<8?0x682635:y===8?0x3a202e:y===9?0xa29391:0x371e29
      if(y===6&&x%4<3)c=0xa4696b
      return tone(c,grain(x,y,75)*16+6*sin(x*.69))
    }
    let c=0x1d1c26
    if(u<15&&v<9)c=0x595860
    if(u<14&&v<8)c=0x2a2933
    if(u<12&&v<6)c=v>4?0x55403a:0x49332e
    if(u<6&&v<3)c=0x211c23
    if(u<5&&v<2)c=y===20?0xb3ada8:y===21?0x666773:0x342f37
    if(y===30)c=0x574847
    return rivet(u-10,y-15,tone(c,grit(x,y,7)+grain(x>>2,y,13)*10))
  })
  json('models/block/tide/'+id,{parent:'minecraft:block/cube_bottom_top',textures:{
    top:loc('garnet'),side:loc(id),bottom:loc('steel_tile0')
  }})
  block(id,{'':{model:loc(id)}})
  names(id,'Armourer’s bench','Прилавок оружейника')
  substitutes['tide_'+id]='dark_oak_planks'
}

function drawers(x,y,k){
  const i=x%16,j=y%16
  const p=abs(i-7.5),q=abs(j-7.5),m=max(p,q)
  const t=[0x4f3934,0x5b4237,0x695144][k]
  let c=m>6?0x241e26:m>5?(i===2||j===2?0x886553:0x37282a):t
  if(j===4&&p<3)c=[0x655451,0x788080,0xaf907e][k]
  if(j>6&&j<11&&p<4)c=0x241f26
  if((j===8||j===9)&&p<3)c=j===8?0xb5b0a5:0x736d6b
  return tone(c,grit(x,y,14+k)+grain(x>>2,y,6)*9)
}
function deck(x,y,k){
  const i=y%8,j=y>>3,u=mod(x+(j%2?7:23)+k*6,32)
  const wave=grain(x>>3,y,k+11)*15+grain(x,y,35)*9+sin((y+.43*sin(x*.31))*6)*4
  let c=[0x816959,0x806758,0x706059,0x76655a][(j+k)%4]
  if(j===k)c=0x7d6a5a
  const knot=hypot((u-19)*.45,(i-3.5)*1.3)
  if(knot<2.1&&j===k)c=knot<1?0x493739:0x977965
  if(i===7||u===31)c=0x362d31
  else if(i===0||u===0)c=0x998369
  if((i===2||i===5)&&(u===2||u===28))c=0x40393d
  return tone(c,wave+grain(u>>2,j,k)*8)
}

function oak(x,y){
  const n=grain(x,y>>3,33)*15+grain(x,y,5)*8,u=abs(x-15.5),v=abs(y-15.5)
  let c=0x594032
  if(v<10)c=v<8?0x494958:0x24222b
  if(v<7)c=v<6?0x565762:0x8a8882
  if(v<5&&u<4)c=0x2d303d
  return rivet(u-10,y-15.5,tone(c,n))
}
function rope(x,y){
  const a=abs(y-15.5)
  let c=0x2c4348
  if(a<10)c=0x264256
  if(a>10)c=a>13?0x51463f:0x142633
  if(a>7&&a<9)c=0x5b8583
  const p=mod(x+y,8),q=abs(2*sin(x*.393)-y+15.5)
  if(q<4)c=q>3?0x172b32:p<2?0x70665a:p<5?0xc0ad8e:0x998b78
  return tone(c,grit(x,y,63))
}
export function metal(){
  tile('steel_tile','Hammered iron','Кованые плиты','polished_deepslate',forged,{count:3})
  tile('steel_band','Riveted steel','Клёпаная сталь','polished_basalt',band)
  tile('steel_crest','Shield of the guard','Щит дозора','chiseled_deepslate',shield)
  tile('steel_sill','Tempered sill','Закалённый карниз','deepslate_tiles',skirt)
  tile('iron_oak','Ironbound oak','Окованный дуб','stripped_dark_oak_wood',oak)
  tile('oak_panel','Quartered oak','Дубовая филёнка','dark_oak_planks',panels,{count:2})
  tile('drawers','Cabinet of samples','Ящики для образцов','spruce_planks',drawers,{count:3})
  counter()
  tile('sea_board','Weathered larch','Выветренная лиственница','spruce_planks',deck,{count:3})
  tile('sea_rope','Cable moulding','Канатная резьба','dark_prismarine',rope)
}
