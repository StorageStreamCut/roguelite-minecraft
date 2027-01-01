import {mod,grain,tone,tile,ink,black,mix,grit,relief,dist} from './tiles.mjs'
const {abs,min,max,hypot,sin,cos,floor}=Math

// Flat dressed stone, a single incised groove, broken flecks of feldspar.
function ash(x,y,k){
  const u=mod(x+(y>>3)*3+k*9,32), d=dist(x,y)
  const vein=grain(u>>1,y>>2,k+9)>.36 && mod(u+floor(y/2),13)<2
  return tone([0x626678,0x646979,0x6a6b75][k],grit(x,y,k+11)+relief(x,y)+(vein?12:0)+(d===3?-9:0))
}

// Thin seams keep a continuous route without a bright medallion at every joint.
function way(x,y){
  const a=abs(x-15.5),b=abs(y-15.5), lo=min(a,b),hi=max(a,b)
  let c=0x464e5c
  if(lo<3)c=[0x697984,0x485767,0x222d3b][floor(lo)]
  if(lo<1 && hi>8)c=0x89a0a5
  if(a+b<7)c=a+b<5?0x718387:ink
  if(a+b<3)c=0x2d5159
  if(lo>12)c=0x353948
  return tone(c,grit(x,y,31)+relief(x,y)*.46)
}

function blockwork(x,y){
  const v=abs(y-15.5),u=mod(x,16)
  let c=0x626370
  if(v>9)c=[0x33394c,0x8c909b,0x676978,0x5c6070,0x333741,0x454451,0x92909b][floor(v)-9]
  else if(y>=9 && y<20 && u>=4 && u<12){
    c=u===4||y===9?0x414655:u===11||y===19?0x99949b:0x70717e
  }else if(y>=20&&y<23)c=y===20?0x3e4655:0x818490
  return tone(c,grit(x,y,26))
}

// North: glacial marble joint, fine silver rail and a split lancet frieze.
function ice(x,y){
  const d=dist(x,y),a=abs(x-15.5),b=abs(y-15.5),m=a+b
  let c=0x4a6179
  if(d<5)c=[0x242d43,0x829aab,0x384459,0x30374c,0x607a8d][d]
  if(m>22)c=0x303d55
  if(m===23)c=0x798fa7
  if(m===25)c=0x283349
  if(m===28)c=0x9caec0
  return tone(c,grit(x,y,82)+grain((x+2*y)>>2,y>>3,67)*9)
}
function spandrel(x,y){
  const v=abs(y-15.5),u=abs(x-15.5)
  let c=0x39475d
  if(v>10)c=[0x152339,0x7d93a7,0x606e86,0x34394d,0x4f5c69,0x222636][floor(v)-10]
  else{
    const arch=abs(1.38*u-y+6)
    if(u<=11&&y>6&&y<22)c=arch<1?0x8ca1b3:arch<3?0x253147:c
    if(u<=5&&y>=10&&y<=23)c=u+abs(y-17)*.72<3?0x708595:0x2e405b
    if(v<2&&u>12)c=v<1?0x7a91a1:ink
  }
  return tone(c,grit(x,y,47))
}

function moon(x,y){
  const a=x-15.5,b=y-15.5,d=hypot(a,b),star=min(abs(a-4),abs(b+2))*3+max(abs(a-4),abs(b+2))
  let c=d<13?0x1e3049:0x313d52
  if(d>11&&d<13)c=d<12?0x768da0:ink
  if(d<9 && hypot(a-3,b+3)>8)c=d<7?0x9eb7c6:0xc3dce6
  if(star<5)c=0xe0f3ff
  if(abs(a+7)+abs(b+5)<1.9)c=0xc6deec
  return tone(c,grit(x,y,129)+relief(x,y))
}

// East: cut amethyst, stepped bindings and radial pages in limestone.
function folio(x,y){
  const u=abs(x-15.5),v=abs(y-15.5),f=abs(y-15.5+u*.36)
  let c=0x40394e
  if(v>10)c=[0x272032,0x998ba3,0x4a3e57,0x36374a,0x191c2b,0x5d5c6e][floor(v)-10]
  else if(u<13){
    if(f<5.5)c=f<1.6?0xa9a4b9:f<2.6?0x312c43:f<4?0x81778f:0x2a233e
    if(u<1)c=0x1d192b
    if(u+abs(y-22)<3)c=0xab94bf
  }else if(v<6)c=v<4?0x695b7d:ink
  return tone(c,grit(x,y,49))
}
function porphyry(x,y,k){
  const d=dist(x,y)
  const vein=abs(mod(x-1.6*y+k*4+sin(.31*y)*2+grain(x>>1,y>>1,10)*3,24)-12)
  const n=vein<1?11:vein<3?-5:0
  let c=[0x53495e,0x50495e,0x524760][k]
  if(d<2)c=d?0x70677b:0x383045
  return tone(c,grit(x,y,k)*.8+n)
}
function crystal(x,y){
  const u=abs(x-15.5),v=abs(y-15.5),m=u+v
  let c=m<14?0x392c4e:0x423e53
  if(m>=13&&m<16)c=m===14?0xa398af:0x252031
  if(m<10)c=m<7?0x312943:0x665371
  if(u*1.6+v<8)c=x<16?(y<16?0xdbcfe8:0xa893c2):(y<16?0x8d79a4:0x745f91)
  if(m>23)c=0x302a40
  if(m===24)c=0x706379
  return tone(c,grit(x,y,35)+relief(x,y))
}
function shell(x,y){
  const a=abs(x-15.5),b=abs(y-15.5),r=hypot(a,b),d=dist(x,y)
  let c=0x45535e
  if(r<12)c=0x26373e
  if(abs(r-11)<.9)c=0x7c999c
  if(abs(r-13)<.8)c=0x252b37
  if(2.6*min(a,b)+max(a,b)<10)c=(x<16)===(y<16)?0x9ab5b5:0x657785
  if(a+b<4)c=0xadbfc1
  if(a+b<2)c=0x354351
  if(d===2&&max(a,b)-min(a,b)<5)c=0x7c8889
  return tone(c,grit(x,y,91)+relief(x,y))
}

// Inlay for the old market thresholds. A terracotta cross between cream and faded celadon.
function encaustic(x,y){
  const u=abs(x-15.5),v=abs(y-15.5),d=dist(x,y)
  const a=min(u,v),b=max(u,v)
  let c=d<3?0x63544f:0x9b8a7a
  if(d===1)c=0xb49883
  if(u+v>21)c=0x465b62
  if(u+v===21)c=0x715b54
  if(u+v===24)c=0x9f8773
  if(a*2+b<13)c=0x534343
  if(a*2+b<11)c=0xb26751
  if(u+v<6)c=0x69484a
  if(u+v<4)c=0xd4bea1
  if(a+b>13&&a+b<17&&a>5)c=0x386766
  return tone(c,grit(x,y,67)+relief(x,y))
}

export function stone(){
  tile('ash','Veined basalt','Каменистый базальт','polished_andesite',ash,{count:3})
  tile('line','Pewter guide','Оловянная направляющая','polished_tuff',way)
  tile('dentil','Saltstone dentils','Сухарики из соляного камня','chiseled_tuff_bricks',blockwork)
  tile('wind','Wind rose stud','Знак ветра','chiseled_stone_bricks',shell)
  tile('moon_joint','Blue marble','Голубой мрамор','polished_andesite',ice)
  tile('moon_rib','Silver lancet','Серебряная стрельчатая арка','chiseled_stone_bricks',spandrel)
  tile('moon_seal','Silver crescent','Серебряный серп','chiseled_deepslate',moon)
  tile('iris_leaf','Folded parchment','Сгиб пергамента','chiseled_tuff',folio)
  tile('iris_stone','Violet porphyry','Фиолетовый порфир','purple_terracotta',porphyry,{count:3})
  tile('iris_cut','Cut amethyst','Огранённый аметист','amethyst_block',crystal)
  tile('loom_tile','Celadon tile','Селадоновый изразец','light_gray_terracotta',encaustic)
}
