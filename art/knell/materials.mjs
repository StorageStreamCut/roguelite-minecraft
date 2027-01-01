// The ruined streets. 32 px at block scale. Paint directly from these recipes.
// Use the project's PNG writer and stable grain only. No external textures.
import {mkdirSync, writeFileSync, readFileSync} from 'node:fs'
import {dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
import {assets, png} from '../copper_star/pixels.mjs'
import {grain as g, tone, mod} from '../tidewatch/paint.mjs'
import {mix} from '../tidewatch/finishes/tiles.mjs'
import {clock} from './clock.mjs'
import {rose} from './rose.mjs'

const {sin,cos,abs,min,max,round,floor,hypot,PI}=Math
const n=(x,y,k=0)=>g(x,y,k)*16+g(x>>1,y>>1,k+3)*11+g(x>>2,y>>2,k+9)*9
const border=(x,y)=>min(x,31-x,y,31-y)
const black=0x17171e, iron=0x383740, edge=0x94867b, verdigris=0x48716d
const loc=k=>'lastcitadel:block/knell/'+k
const pack=fileURLToPath(new URL('pack/assets/lastcitadel/',import.meta.url))
const langs=['en_us','ru_ru'].map(s=>JSON.parse(readFileSync(assets+'lang/'+s+'.json','utf8')))
const plain={}
function save(p,b){mkdirSync(dirname(p),{recursive:true});writeFileSync(p,b)}
function json(p,data){save(assets+p+'.json',JSON.stringify(data,null,2)+'\n')}
const faces=['north','east','south','west','up','down']
function name(id,en,ru,vanilla) {
  plain['knell_'+id]=vanilla
  for(const [i,t] of [en,ru].entries())langs[i]['block.lastcitadel.knell_'+id]=t
}
function model(key,draw,light,animation,frontOnly=false){
  const path='textures/block/knell/'+key+'.png'
  const first=(x,y)=>draw(x,y,0)
  save(assets+path,png(32,32,first))
  if(animation){
    save(pack+path,png(32,32*16,(x,v)=>draw(x,v%32,(v>>5)*PI/8)))
    save(pack+path+'.mcmeta',JSON.stringify({animation:{frametime:animation,interpolate:true}})+'\n')
  }
  const shape=light||frontOnly?{parent:'minecraft:block/block',
    textures:{face:loc(key),wall:loc('soot0'),particle:'#face'},
    elements:[{from:[0,0,0],to:[16,16,16],faces:Object.fromEntries(faces.map(d=>{
      const seen=!frontOnly||d==='north'
      return [d,{texture:seen?'#face':'#wall',cullface:d,
        ...(seen&&light?{neoforge_data:{block_light:light,ambient_occlusion:false}}:{})}]
    }))}]}:{parent:'minecraft:block/cube_all',textures:{all:loc(key)}}
  json('models/block/knell/'+key,shape)
}
function tile(key,en,ru,vanilla,paint,count=1,light=0,animation=0){
  name(key,en,ru,vanilla)
  const variants=[]
  for(let i=0;i<count;i++){
    const id=key+(count===1?'':i)
    model(id,(x,y,phase)=>paint(x,y,i,phase),light,animation)
    variants.push({model:loc(id)})
  }
  json('blockstates/knell_'+key,{variants:{'':count===1?variants[0]:variants}})
  json('models/item/knell_'+key,{parent:variants[0].model})
}

// A surface splits at the mortar joints. Spalled corners interrupt the light upper edge.
function courses(base,rows,sizes,depth=1){
  return (x,y,k)=>{
    const h=32/rows,r=floor(y/h),s=k*119+r*17
    const u=mod(x+(r%2?7:0)+floor(3*g(0,r,k)),32)
    let w=0,j=0,along=u
    for(const width of sizes[(k+r)%sizes.length]){
      w=width
      if(along<w)break
      along-=w;j++
    }
    const v=y%h,du=min(along,w-1-along),dv=min(v,h-1-v),d=min(du,dv)
    const p=g(x,y,s),grit=n(x,y,s)
    const patch=23*g(j,r,k+30)+7*g(x>>3,y>>3,k)+4*sin((x+y)*.4)
    if(along===0||v===0||du+dv<2&&p>.02||d===1&&p>.478)
      return tone(mix(base,0x1d1924,.68),grit*.6+p*7)
    const lit=v===1||along===1
    const relief=lit?17+11*p:d===0?-14:d===1?-3:0
    const pit=p<-.472?-27:p>.473?19:0
    return tone(base,depth*(grit+relief+patch+pit))
  }
}
const wallWidths=[[12,20],[19,13],[15,17],[24,8]]
const cobbles=courses(0x756e70,4,[[9,13,10],[13,10,9],[7,10,15],[11,8,13]],.88)
tile('sett','Rain-worn setts','Дождевая брусчатка','stone_bricks',cobbles,5)
tile('stone','Split ashlar','Битый известняк','tuff_bricks',courses(0x777677,2,wallWidths),4)
tile('pale','Bleached freestone','Белёсый песчаник','polished_diorite',courses(0xa89b8c,2,wallWidths,.8),3)
tile('soot','Sooted brick','Копчёный кирпич','deepslate_bricks',courses(0x454451,4,wallWidths,.8),3)
tile('moss','Waterline stone','Заиленный камень','mossy_stone_bricks',(x,y,k)=>{
  const c=courses(0x666766,2,wallWidths)(x,y,k)
  return mix(c,tone(0x45513f,n(x,y,k)),.13+y/48+g(x>>2,y>>2,k)*.7+g(x,y,k))
},3)
tile('mud','Silt and sherds','Ил с черепками','coarse_dirt',(x,y,k)=>{
  const v=g(x>>2,y>>2,k)+g(x>>3,y>>3,k)*.55
  const p=g(x,y,k)
  return tone(v<-.32?0x4a4244:v>.34?0x796152:0x5b4d48,n(x,y,k)+(p<-.46?-22:p>.47?26:0))
},3)
tile('drain','Culvert grille','Чугунный сток','polished_blackstone',(x,y)=>{
  const d=border(x,y),u=x%5
  if(d<3)return tone([black,0x938372,0x4a4140][d],n(x,y))
  if(y===15||y===16)return y===15?edge:iron
  if(u>=2)return tone(0x15222a,g(x,y)*8)
  return tone(u===1?0x746e6c:0x494347,n(x,y))
})
tile('coping','Rebated coping','Карниз с полкой','chiseled_tuff_bricks',(x,y)=>{
  let c=0x777376
  if(y<3||y>28)c=y===0||y===29?0xb7a692:0x8a8180
  if([3,5,26,28].includes(y))c=0x332e37
  if([6,9,23,27].includes(y))c=0xada39a
  if(y>9&&y<23){
    const t=abs((x%16)-8)+abs(y-16)
    c=t===6?0x373440:t===5?0xafa596:t<3?0x595159:0x6a6770
  }
  return tone(c,n(x,y)*.75)
})
function daub(base){
  return (x,y,k)=>{
    const raw=g(x>>3,y>>3,k)+g(x>>2,y>>2,k+1)*.52+g(x,y,k)*.22
    const rim=raw<-.46?-.3:raw<-.32?-.1:0
    if(raw<-.49)return courses(0x62453d,4,wallWidths)(x,y,k)
    return tone(mix(base,0x393136,-rim),n(x,y,k)+raw*12)
  }
}
tile('plaster','Worn lime plaster','Старая побелка','light_gray_terracotta',daub(0xb4a38c),4)
tile('vermilion','Ochre render','Красная штукатурка','terracotta',daub(0x995c4d),3)
const beam=(x,y,k=0)=>{
  const u=x+round(1.25*sin(y/7+x*.4-k))
  const v=15*g(u,y>>3,k)+23*g(u>>1,1,k+30)+6*g(x,y)+7*sin(u*.7)
  return tone(0x49332e,v)
}
tile('oak','Charred oak','Обожжённый дуб','dark_oak_wood',(x,y,k)=>{
  if(x===0||x===31)return 0x221f23
  if(x===1)return tone(0x725244,g(x,y)*12)
  return beam(x,y,k)
},3)
tile('stud','Canted timber','Фахверк с подкосами','stripped_spruce_wood',(x,y)=>{
  const d=min(abs(x-y),abs(31-x-y))
  if(d>5)return daub(0x978370)(x,y,4)
  if(d===5)return 0x251e23
  if(hypot(x-15,y-15)<2)return 0x877363
  return tone(beam(d,x),d===4?15:0)
})
tile('herringbone','Mason’s infill','Ёлочная кладка','bricks',(x,y)=>{
  const u=x%16
  if(u===0||u===15)return beam(x,y)
  const t=(y+(u<=7?u:15-u))%6
  return tone(t===0?0x3c3438:t===1?0xae7a61:0x764d43,n(x,y,4))
})
tile('shutter','Bolted shutters','Ставни на засове','dark_oak_planks',(x,y)=>{
  if(x%8===0||x===31)return black
  if(y===5||y===26)return edge
  if(y>5&&y<10||y>26&&y<31)return (x+3)%8===0&&y%7===0?0x8b7b68:tone(iron,n(x,y,8))
  if(abs(x+y-33)<3)return beam(x+y,x)
  return mix(beam(x,y),tone(0x34433d,n(x,y)),.36)
})
tile('shingles','Rain slate','Старая дранка','deepslate_tiles',(x,y,k)=>{
  const v=y%8,t=floor(y/8),u=mod(x+(t%2)*4,8)
  const offset=u===0||u===7?1:0
  const c=v===0||u===0||v===7&&offset?0x232332:v===1?0x39384a:v===7?0x777887:0x4e5062
  return tone(c,n(x,y,k)*.65+g(floor((x+(t%2)*4)/8),t,k)*17)
},3)
function cloth(base){
  return (x,y,k)=>{
    const pleat=cos(x*PI/8)*9+sin(x*PI/4)*4
    const t=(x+y)%2
    const weft=(x%4===0?3:0)+(y%3===0?-4:0)+t*5+g(x,y,k)*8
    return tone(base,pleat+weft+g(x>>2,y>>2,k)*8)
  }
}
tile('madder','Madder wool','Мареновое сукно','red_wool',cloth(0x87333f),2)
tile('indigo','Woad canvas','Полотно с вайдой','cyan_wool',cloth(0x306064),2)
tile('canvas','Flax awning','Льняной полог','white_terracotta',cloth(0xc0ad8e),2)

function glass(glow){
  return (x,y,k,phase)=>{
    const u=abs(2*x-31), d=border(x,y), top=y<10
    const lead=mod(x+y*2/3,10)<1.2||mod(x-y*2/3,10)<1.2
    const rib=abs(u-11)
    if(d===0||rib<1.6||y===19||y===20)return black
    if(d===1||rib<3||y===21)return tone(0x73605b,n(x,y))
    if(top&&abs(hypot(u/2,y-13)-10)<.84)return 0x726260
    if(lead)return tone(0x353544,n(x,y)*.42)
    const v=sin(phase+k*2)*.5+cos(phase*2+y/9)*.3+sin(phase*3+x/10)*.2
    if(glow==='cold'){
      const b=((x+y)>>3)%2?0x47737c:0x688589
      return tone(mix(b,0xc0ebe4,1-abs(y-15)/12),g(x,y,k)*9+v*12)
    }
    if(glow==='hot'){
      return tone(mix(0x66383a,0xffb46f,(y-2)/23+v*.11),g(x,y,k)*10)
    }
    return tone(y>6&&u<10?0x171d24:0x39464d,n(x,y,3))
  }
}
tile('blind','Smoked diamond glass','Погасшее окно','gray_stained_glass',glass(null))
tile('window','Milk glass','Лунное стекло','light_blue_stained_glass',glass('cold'),1,8,14)
tile('hearth','Last hearth','Последний очаг','shroomlight',glass('hot'),1,8,5)
function inset(x,y,phase,lit){
  const u=x-15.5,v=y-15.5,r=hypot(u,v),d=border(x,y)
  const angle=Math.atan2(u,v)
  const petal=cos(8*angle+PI)
  let c=iron
  if(r>14)c=d<1?black:0x655f60
  else if(r>13)c=edge
  else if(r>12)c=black
  else if(r>10)c=verdigris
  else if(r>8+.7*petal)c=black
  else if(r<3||r<7+petal*1.6&&petal>.01)c=lit?mix(0x65b7af,0xeaffec,.5+cos(phase)*.36):0xb5a290
  else c=lit?0x213c46:0x484350
  return tone(c,n(x,y)*.43)
}
tile('rosette','Worn foundry seal','Печать литейного двора','chiseled_stone_bricks',(x,y)=>inset(x,y,0,false))
tile('waylight','Opal grate','Световая решётка','sea_lantern',(x,y,k,p)=>inset(x,y,p,true),1,11,12)

const distance=(x,y,[a,b],[c,d])=>{
  const dx=c-a,dy=d-b
  const t=min(1,max(0,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy)))
  return hypot(x-a-t*dx,y-b-t*dy)
}
const veins=[
 [[15,-1],[17,6],[12,10],[18,14],[16,18],[21,24],[15,32]],
 [[-1,15],[8,18],[12,16],[19,17],[24,12],[32,15]],
 [[19,17],[22,20],[28,19],[26,22]],
 [[12,10],[9,9],[7,4]],
 [[15,17],[13,22],[6,25],[3,29]]
]
function fracture(strong){
  const c=courses(0x3f3c4b,2,wallWidths)
  return (x,y,k,p)=>{
    const i=k%2?31-x:x,j=k>1?31-y:y
    const dist=min(...veins.slice(0,strong?5:3).map((v,n)=>min(...v.slice(1).map((pt,h)=>distance(i,j,v[h],pt)))+(n>1?.37:0)))
    const glow=.5+.5*cos(p+i*.22+j*.14)
    const chip=g(x,y,66)
    if(dist<(strong?.96:.61)+chip*.34)
      return strong?mix(0x8e78da,0xe0fff8,glow):mix(0x664a89,0xb492d4,glow)
    if(dist<1.6+chip)return strong?0x513f95:0x3f345c
    if(dist<2.1+chip*.96)return 0x160f26
    if(dist<3.6+chip)return tone(0x694e75,n(x,y,4))
    return tone(c(x,y,k),dist<5?5:-9)
  }
}
tile('crack','Whispering crack','Шепчущая трещина','cracked_deepslate_bricks',fracture(false),4,7,10)
tile('rift','Violet fault','Жила проклятия','crying_obsidian',fracture(true),4,13,9)

// The high street. Cobalt and flashed red from the glass furnace, with traces of silver stain.
function lancet(dark,light) {
  return (x,y,k,p)=>{
    const u=x-15.5,v=y-15.5
    const a=abs(u),b=abs(v)
    const r=abs(hypot(a+5,b*.7)-13)
    const c=abs(a+b*.68-9)
    const t=.5+.3*cos(x*.3+y*.23)+g(x>>2,y>>2,k)*.53+.12*sin(p+y*.26)
    if (border(x,y)===0||r<.88||c<.82) return tone(black,n(x,y)*.3)
    if (border(x,y)===1||r<1.6) return tone(0x736158,n(x,y)*.5)
    if (hypot(a,b)<3.2)return a<1||b<1?0xfff0cc:0xb1744f
    if (c<1.7)return 0xada593
    const base=a+b*.68<9?mix(dark,light,.77):dark
    return tone(mix(base,light,t*.69),n(x,y,k)*.46)
  }
}
tile('ruby','Flashed ruby','Стекло медного рубина','red_stained_glass',lancet(0x551e38,0xe55a66),1,9,16)
tile('azure','Blue pot metal','Кобальтовый витраж','blue_stained_glass',lancet(0x1e284d,0x6799e9),1,9,17)
tile('ice','Crown glass','Диск лунного стекла','cyan_stained_glass',lancet(0x20515a,0x9debd9),1,10,19)
tile('kiln','Firebrick','Огнеупорный кирпич','bricks',courses(0x824e46,4,wallWidths,.86),3)
tile('verdigris','Battered copper','Чешуя старой меди','waxed_weathered_cut_copper',(x,y,k)=>{
  const v=(y+1)%8, u=mod(x+(floor((y+1)/8)%2)*8,16)
  const r=hypot(u-7.5,v)
  const ox=.49+g(x>>2,y>>2,k)*.8+g(x>>3,y>>3,k+3)*.52+.17*cos(x*.61+y*.28)
  const color=mix(0x4c4946,0x4d817b,ox)
  if (r>8.6) return tone(0x263336,n(x,y)*.71)
  if (r<2&&v===1) return 0x988369
  return tone(color,n(x,y,k)*.8+(r>7?-17:r>6?11:0)+(u<2?8:0))
},3)
function woven(c,thread){
  const dyed=cloth(c)
  return (x,y,k)=>{
    const a=abs(15.5-x),b=abs(15.5-y),d=min(a,b)
    const k1=abs(a+b-13),k2=abs(hypot(a,b)-7)
    if (k1<.8||k2<.6||a+b<2||d>12) return tone(thread,n(x,y)*.5-12*cos(x*.46))
    return tone(dyed(x,y,k),cos(x*.39+y*.12)*7)
  }
}
tile('damask','Damask of the vanished court','Камка исчезнувшего двора','purple_wool',woven(0x632f52,0xbd7375),2)
tile('brocade','Peacock brocade','Павлинья парча','cyan_wool',woven(0x274551,0x629a92),2)

function panel(kind,paint,level){
  const variants={},rows=['# Centre square at the origin. Face points north, so screen-right is west.']
  for(let j=0;j<7;j++)for(let i=0;i<7;i++){
    const id=i+7*j,key=kind+'_'+id
    model(key,(x,y)=>paint(32*i+x,32*j+y),level,0,true)
    rows.push('k:'+kind+'[n,tile='+id+'] '+(3-i)+' '+(3-j)+' 0')
    faces.slice(0,4).forEach((side,f)=>variants['facing='+side+',tile='+id]={model:loc(key),y:90*f})
  }
  json('blockstates/knell_'+kind,{variants})
  json('models/item/knell_'+kind,{parent:loc(kind+'_24')})
  save(fileURLToPath(new URL('./paper/cuts/'+kind+'.draw',import.meta.url)),rows.join('\n')+'\n')
}
name('dial','Clock of the last toll','Часы Глухого звона','chiseled_tuff_bricks')
panel('dial',clock,10)
name('iris','Eclipse rose','Роза затмения','cyan_stained_glass')
panel('iris',rose,12)
save(fileURLToPath(new URL('./layout.json',import.meta.url)),JSON.stringify(plain,null,2)+'\n')
save(fileURLToPath(new URL('./pack/pack.png',import.meta.url)),png(112,112,(x,y)=>clock(x*2+1,y*2+1)))
langs.forEach((v,i)=>json('lang/'+['en_us','ru_ru'][i],v))
