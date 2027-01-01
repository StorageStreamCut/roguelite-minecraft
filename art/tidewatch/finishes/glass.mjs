import {mod,grain,tone,tile,ink,black,mix,snow,grit,relief,dist} from './tiles.mjs'
const {abs,min,max,sin,cos,hypot,floor}=Math

// Non-transparent glass panels double as the walls of enclosed rooms.
// Keep the leading dark even at noon. Light comes through the panes themselves.
function ripples(x,y,n){
  return 7*sin(.23*x+.49*y)+5*cos(.7*x-.32*y)+grit(x,y,n)+grain(x>>1,y>>2,n+2)*13
}
function lunar(x,y,shadow){
  const u=x-15.5,a=abs(u),d=dist(x,y)
  // Gothic double arch and a small crescent. The long lower panes are left open.
  const arch=y<17?hypot(a+4,17-y)-17:a-13
  const tracery=y<15?hypot(abs(a-6.5)+3,15-y)-9.8:abs(a-6.5)-6.5
  let c=shadow?0x365482:0x84b9d6
  if(arch<0)c=shadow?0x587ba7:0xbfdfeb
  if(tracery<0)c=shadow?0x709ac1:0xd9edf5
  if(abs(arch)<1.9)c=arch>0?0x1e2b43:0x738fa8
  if(abs(tracery)<1.3)c=tracery>0?0x243450:0x65819a
  if(a<7&&y<11&&y>4&&hypot(u,y-7)<3.8&&hypot(u-2,y-6)>3)c=snow
  if(abs(y-21)<.5)c=0x5a7899
  if(abs(a-6.5)+abs(y-21)<3)c=0x40668d
  if(abs(a-6.5)+abs(y-21)<2)c=shadow?0xb7e6fb:snow
  if(d===0)c=0x212e42
  if(a===14.5)c=0x647b98
  return tone(c,ripples(x,y,27))
}
function lancet(x,y,shade){
  const u=x-15.5,a=abs(u),b=abs(y-15.5),m=a+b*.6
  const side=abs(a-10),lens=hypot(a*.88,b*.6)
  let c=shade?0x574975:0xcebfe1
  if(side<3)c=shade?0x8676a3:0x8e7dac
  if(a>12)c=0x554765
  if(m<10)c=shade?0x9b8fb9:0xe2dbf4
  if(m<6)c=shade?0xbbb2d3:0xf9faff
  if(abs(m-10)<.85||a===12.5||a===7.5&&b>5)c=0x392c4b
  if(a+b<4)c=shade?0x655687:0xada6cb
  if(lens<2)c=snow
  if(a<1&&b>8)c=0x83709b
  if(a>13&&b<5)c=a+b<18?0xb7accd:0x736284
  if(dist(x,y)===0)c=0x251f37
  return tone(c,ripples(x,y,19)*.82)
}
function guard(x,y,dim){
  const a=abs(x-15.5),b=abs(y-15.5)
  const p=abs(mod(x+y,16)-8),q=abs(mod(x-y,16)-8)
  const sunlight=dim?0x7d8c99:0xc9d1d1
  let c=mix(sunlight,0x535f70,.16+.15*cos(y*.36))
  if(a>9)c=dim?0x464955:0x697581
  if(a<1.7)c=a<1?0x292c37:0x575766
  if(min(p,q)<1)c=0x374150
  if(max(p,q)>7&&min(p,q)>6)c=dim?0x4e2c36:0x813948
  if(a===9.5||a>13||b>13)c=0x282e39
  if(a===13.5&&b<12)c=0x777a82
  return tone(c,ripples(x,y,12)+relief(x,y))
}

// Three glaziers share the same diamond lattice. Each uses a different set of
// glass offcuts. Large cream panes carry the light, not the coloured margins.
const scraps=[
  [0xe3d8c5,0xab6256,0x5c8791,0x883f48],
  [0xdad7c0,0x467c79,0xc58a63,0x355f62],
  [0xd9d4db,0x716389,0x5a9392,0x574765]
]
function flower(x,y,k){
  const [base,rim,leaf,button]=scraps[k]
  const u=abs(x-15.5),v=abs(y-15.5),r=hypot(u,v)
  const petal=k===0?hypot(min(u,v),max(u,v)-6):
    k===1?hypot(u-4.8,(v-5)*.81):
    max(u,v)*.41+abs(u-v)*.68
  const arc=min(abs(petal-4.9),abs(u+v-16)*.75)
  let c=base
  if(u+v>16)c=rim
  if(petal<5)c=mix(base,leaf,.8)
  if(arc<.8)c=0x473946
  if(k===1&&(u<1||v<1))c=u+v>14?button:0x574a46
  if(k===2&&max(u,v)<11&&min(u,v)<2)c=leaf
  if(r<3.7)c=r<2.8?button:0x513b44
  if(r<1.3)c=0xf2e5ce
  if(u+v>23)c=u+v>25?leaf:0x403541
  if(u+v>28)c=base
  if(dist(x,y)===0)c=0x3c3141
  return tone(c,ripples(x,y,23+k))
}
function sailglass(x,y){
  const a=abs(x-15.5),b=abs(y-15.5),r=hypot(a,b)
  let c=r<12?0xbfdbd9:0x365364
  if(r>=10&&r<12)c=0x638d95
  if(r>12&&r<14||a<1||b<1)c=0x162638
  if(a+b>21)c=0x507479
  if(a+b>26)c=0x253644
  return tone(c,ripples(x,y,67)+relief(x,y))
}
export function glasswork(){
  tile('moon_pane','Winterglass','Зимнее стекло','light_blue_stained_glass',(x,y)=>lunar(x,y,false),{light:13})
  tile('moon_blue','Azure tracery','Лазурный переплёт','blue_stained_glass',(x,y)=>lunar(x,y,true),{light:10})
  tile('iris_pane','Milky quartz','Молочный кварц','white_stained_glass',(x,y)=>lancet(x,y,false),{light:14})
  tile('iris_violet','Violet leadlight','Сиреневый витраж','purple_stained_glass',(x,y)=>lancet(x,y,true),{light:11})
  tile('steel_pane','Pewter window','Оловянное окно','light_gray_stained_glass',(x,y)=>guard(x,y,false),{light:12})
  tile('steel_smoke','Smoked leadlight','Дымчатый витраж','gray_stained_glass',(x,y)=>guard(x,y,true),{light:9})
  tile('loom_rose','Rose glass','Витраж шиповника','pink_stained_glass',(x,y)=>flower(x,y,0),{light:12})
  tile('loom_bay','Laurel glass','Лавровый витраж','cyan_stained_glass',(x,y)=>flower(x,y,1),{light:12})
  tile('loom_plum','Plum glass','Витраж цветущей сливы','purple_stained_glass',(x,y)=>flower(x,y,2),{light:12})
  tile('sea_pane','Water glass','Корабельный иллюминатор','light_blue_stained_glass',sailglass,{light:12})
}
