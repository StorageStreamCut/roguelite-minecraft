// Tidewatch • stone marquetry and enamel, 32 texels per block. All art is local to this map.
import {mkdirSync, writeFileSync, readFileSync} from 'node:fs'
import {dirname} from 'node:path'
import {assets, png} from '../copper_star/pixels.mjs'

const range = n => Array.from({length:n},(_,i)=>i)
export const colors = {
  lead:0x171825, depth:0x0c2432, tide:0x105066, teal:0x1d7776, mint:0x53bba2,
  light:0xb6ebe0, ochre:0x9d5429, rust:0x743933, brass:0xd98639, gold:0xffbc53,
  gleam:0xffe59a, red:0x9e2f38, umber:0x4e2730, jewel:0xd74337
}
const {lead,depth,tide,teal,mint,light,ochre,rust,brass,gold,gleam,red,umber,jewel}=colors
export const mod = (x,n) => (x%n+n)%n
export function grain(x,y,s=0){
  let h=(x|0)*10037+(y|0)*46199+Math.imul(s,761301)
  h=Math.imul(h^h>>>14,0x346ad25);h=Math.imul(h^h>>>11,0x13052f95)
  return ((h^h>>>15)>>>0)/4294967296-.5
}
export function tone(v,n){
  const c=u=>Math.max(0,Math.min(255,Math.round(u+n)))
  return c(v>>16)<<16 | c(v>>8&255)<<8 | c(v&255)
}
function texture(x,y,s){return 11*grain(x,y,s)+9*grain(x>>1,y>>1,s+1)+7*grain(x>>2,y>>2,s+2)}
export function save(file,content) {
  const dst=assets+file
  mkdirSync(dirname(dst),{recursive:true})
  writeFileSync(dst,content)
}
export const json=(file,value)=>save(file+'.json',JSON.stringify(value,null,2)+'\n')
export const loc=key=>'lastcitadel:block/tide/'+key
export const tex=(key,fn,size=32,alpha=false)=>save('textures/block/tide/'+key+'.png',png(size,size,fn,alpha))
export const direction=['north','east','south','west']
const lang=['en_us','ru_ru'].map(l=>JSON.parse(readFileSync(assets+'lang/'+l+'.json','utf8')))
export function names(key,en,ru){
  for(const [i,t] of [en,ru].entries())lang[i]['block.lastcitadel.tide_'+key]=t
}
export const finish=()=>lang.forEach((v,i)=>json('lang/'+['en_us','ru_ru'][i],v))
export function block(key,variants,parent=key){
  json('blockstates/tide_'+key,{variants})
  json('models/item/tide_'+key,{parent:loc(parent)})
}
export function horizontal(key,model=key){
  block(key,Object.fromEntries(direction.map((dir,i)=>['facing='+dir,{model:loc(model),y:i*90}])),model)
}
function cube(key,en,ru,artist,versions=1,light=0) {
  const options=range(versions).map(s=>{
    const name=versions===1?key:key+s
    tex(name,(x,y)=>artist(x,y,s))
    const material={parent:'minecraft:block/cube_all',textures:{all:loc(name)}}
    if(light) {
      material.parent='minecraft:block/block'
      material.textures.particle='#all'
      material.elements=[{from:[0,0,0],to:[16,16,16],shade:false,faces:Object.fromEntries(
        [...direction,'up','down'].map(d=>[d,{texture:'#all',cullface:d,neoforge_data:{block_light:light,ambient_occlusion:false}}]))}]
    }
    json('models/block/tide/'+name,material)
    return {model:loc(name)}
  })
  names(key,en,ru)
  block(key,{'':options},versions===1?key:key+'0')
}

// A running bond with a few chipped corners. The alternate cuts join across block boundaries.
function masonry(key,en,ru,stone,rows,bond){
  cube(key,en,ru,(x,y,s)=>{
    const h=32/rows, row=y/h|0
    const widths=bond[(row+s)%bond.length]
    let u=mod(x+(row%2?7:0),32),j=0
    while(u>=widths[j]) u-=widths[j++]
    const v=y%h, w=widths[j], rough=grain(x,y,s*7)
    const p=Math.min(w-1-u,u), q=Math.min(h-1-v,v)
    let c=stone, a=texture(x,y,21+s)+grain(row,j,s+14)*23
    if(p===0&&q===0 || v===h-1 || u===w-1) a-=34
    else if((!u || !v) && rough>-.37) a+=20
    else if(u===w-2 || v===h-2) a-=12
    if(p+q<3 && grain(j,row,s)<-.25)a-=19
    if(Math.abs(Math.cos((x-y)*.57+s*3))>.92 && grain(x>>2,y>>2,s)<-.39)a+=9
    return tone(c,a)
  },4)
}

function frieze(x,y){
  const u=Math.abs(x-15.5),v=Math.abs(y-15.5)
  let c=depth
  if(v>10)c=[lead,ochre,gleam,brass,umber,lead][Math.floor(v-10)]
  else {
    const z=Math.min(u,16-u)
    let d=Math.abs(z+v-8)
    if(d<3)c=d<1?(y<16?gold:brass):ochre
    if(z+v<6)c=z+v<3?mint:teal
    if(u<3&&v<3)c=u+v<3?gleam:rust
    if(u>13&&v<2)c=tide
    if(v===9.5&&u%4===.5)c=gold
  }
  return tone(c,texture(x,y,1)*.52)
}
function lamps(x,y){
  const u=Math.abs(x-15.5),v=Math.abs(y-15.5),r=Math.hypot(u,v)
  let c=tone(tide,42-r*1.6)
  if(Math.abs(u-v)<1)c=depth
  if(r<12)c=teal
  if(r<10)c=mint
  if(Math.max(u,v)+Math.min(u,v)*3<14)c=light
  if(u+v<5)c=gleam
  if(Math.abs(u+v-13)<1)c=gold
  if(Math.max(u,v)>13)c=[rust,brass,lead][Math.floor(Math.max(u,v))-13]
  if(Math.max(u,v)>10&&Math.min(u,v)>10)c=u+v<24?ochre:lead
  return tone(c,texture(x,y,8))
}
function seam(x,y){
  const a=Math.abs(x-15.5),b=Math.abs(y-15.5)
  const d=Math.min(a,b)
  let c=[gleam,brass,ochre,umber,depth,teal,depth][Math.floor(d)]??0x444451
  if(a+b<10)c=[gleam,gold,brass,rust,tide,mint,depth,brass,ochre,lead][a+b]
  return tone(c,texture(x,y,22)*.74)
}
function arc(x,y){
  let c=0x9d9692
  const u=Math.min(x,31-x),d=Math.hypot(u, y-18)
  if(y<5 || y>26)c=[0x554b54,0x827374,0xc0ad93,0x95837c,0x534959][Math.min(31-y,y)]
  else if(y>=17&&u>9||y<17&&d>11)c=0x776b6d
  else if(Math.abs(d-9)<1.6||y>=18&&u===8)c=0xb9a894
  else if(Math.abs(d-9)<3||y>=18&&u===7)c=0x59515b
  else if(u<6&&Math.abs(y-17)*.8+u<5)c=0x78605c
  return tone(c,texture(x,y,57))
}

// An eleven-block pavement. Cut one quadrant into rotatable stones and set it four times.
function instrument(X,Y) {
  // Retain the approved 11×11 compass and its orientations. Silver on weathered
  // slate, with a small brass hub. Do not recolour brass used by the signs.
  const lead=0x242a34,depth=0x283340,tide=0x354956,teal=0x406367,mint=0x71928e,
    light=0xb8ceca,ochre=0x434853,rust=0x342f3b,brass=0x717c82,gold=0xa7acaa,
    gleam=0xd9d8cd,red=0x7d383b,jewel=0xbb5954
  const a=X-175.5,b=Y-175.5, x=Math.abs(a),y=Math.abs(b)
  const r=Math.hypot(x,y), theta=Math.atan2(b,a)
  const noise=texture(X,Y,6)
  const w=Math.PI/4
  const nearest=step=>mod(theta+step/2,step)-step/2
  const chamfer=Math.max(x,y,(x+y)/Math.SQRT2)
  const facet=(z,up,down)=>z<0?up:down
  const dot=(radius,dx,angle)=>Math.hypot(r*Math.cos(angle)-radius,r*Math.sin(angle))<dx
  const area=(step,span,wide,off=0)=>{
    const angle=mod(theta-off+step/2,step)-step/2
    const u=r*Math.cos(angle),v=Math.abs(r*Math.sin(angle))
    return v+u*wide/span-wide
  }
  let c=0x494656
  if(r>168) {
    const v=x+y
    if(v>252&&Math.abs(x-y)<19)c=depth
    if(v>275)c=teal
    if(v>303)c=depth
    if(v>321)c=ochre
    if(Math.abs(v-287)<3 || Math.abs(v-309)<2)c=gold
    if(Math.abs(v-293)<3)c=lead
    if(Math.abs(v-325)+Math.abs(x-y)<16)c=gold
    if(Math.abs(x-y)<2)c=brass
  }else if(r>158)c=[lead,ochre,gold,gleam,brass,rust,lead,teal,depth,lead][Math.floor(168-r)]
  else if(r>138) {
    c=depth
    const tick=Math.abs(nearest(w/10))*r
    if(tick<1.4 && r>147)c=brass
    if(Math.abs(nearest(w/2))*r<2&&r>143)c=gleam
    if(r>155||r<140)c=gold
    if(Math.abs(nearest(w))*r<12)c=rust
    if(dot(148,10,nearest(w)))c=gold
    if(dot(148,7,nearest(w)))c=red
    if(dot(147,4,nearest(w)))c=jewel
    if(dot(145,2,nearest(w)))c=gleam
  }else {
    c=mod(nearest(w)*4,1)<.47?tide:depth
    const a=nearest(w)
    const scroll=r+Math.sin(theta*16)*5
    if(r>=109){
      c=teal
      if(scroll<119)c=tide
      if(Math.abs(scroll-122)<2)c=mint
      if(Math.abs(scroll-128)<1.7)c=brass
      if(r>133)c=depth
    }
    if(Math.abs(r-99)<4||Math.abs(r-92)<2)c=brass
    if(Math.abs(r-99)<2 ||Math.abs(r-63)<2)c=gleam
    if(Math.abs(Math.abs(a)-w/2)*r+Math.abs(r-82)*.43<6)c=mint
    if(Math.abs(Math.abs(a)-w/2)*r+Math.abs(r-82)*.63<3)c=light
    for(const [step,span,wide,offset,bright,shade] of [[w,118,22,w/2,mint,teal],[2*w,128,26,w,gold,ochre],[2*w,159,35,0,gleam,brass]]) {
      const d=area(step,span,wide,offset)
      const phase=mod(theta-offset+step/2,step)-step/2
      if(d<3)c=lead
      if(d<0)c=rust
      if(d< -1.6)c=facet(phase,bright,shade)
      if(d< -7)c=facet(phase,brass,ochre)
      if(d< -10)c=facet(phase,bright,shade)
      if(d< -2 && Math.abs(phase)*r<1.6)c=depth
    }
    if(r<37)c=lead
    if(r<32)c=0xbd945e
    if(r<29)c=rust
    if(r<26)c=depth
    if(r<23)c=teal
    if(chamfer<19)c=0x9c693e
    if(chamfer<16)c=nearest(w)<0?jewel:red
    if(x+y<16)c=0xe7bc78
    if(x*y<13&&x+y<19)c=gleam
  }
  const seam=(X%32===0||Y%32===0)?-9:(X%32===31||Y%32===31)?4:0
  return tone(c,noise*.88+seam)
}
function dial(){
  // The world list uses the same compass drawn on the square, sampled at icon resolution.
  const icon = png(64,64,(x,y)=>{
    const rgb = [0,0,0]
    for(let i=0;i<5;i++)for(let j=0;j<5;j++){
      const sample=instrument(Math.floor(5.5*x+i+.5),Math.floor(5.5*y+j+.5))
      for(let k=0;k<3;k++)rgb[k]+=sample>>(k*8)&255
    }
    return rgb.reduce((v,t,k)=>v|(Math.round(t/25)<<(k*8)),0)
  })
  writeFileSync(new URL('./world/LastCitadel-BR01/icon.png',import.meta.url),icon)
  // NW corner through the upper edge, proceeding clockwise. The origin faces north.
  const cells=new Map()
  let counter=0
  for(let y=-5;y<0;y++)for(let x=-5;x<=0;x++){
    cells.set(++counter,[x,y])
  }
  cells.set(++counter,[0,0])
  const placement=[]
  for(const [num,[x,y]] of cells) {
    const key='dial_'+num
    tex(key,(u,v)=>instrument((x+5)*32+u,(y+5)*32+v))
    names(key,'Tidal dial '+num,'Звёздный круг · '+num)
    json('models/block/tide/'+key,{parent:'minecraft:block/cube_bottom_top',textures:{side:loc('walk0'),bottom:loc('walk0'),top:loc(key)}})
    horizontal(key)
    let px=x,pz=y
    direction.forEach((f,i)=>{
      if(x||y||!i)placement.push('t:'+key+'['+f[0]+'] '+px+' 0 '+pz)
      ;[px,pz]=[-pz,px]
    })
  }
  writeFileSync(new URL('drawings/stamps/dial.draw',import.meta.url),placement.join('\n')+'\n')
}
export function stonework(){
  masonry('road','Harbour setts','Брусчатка причала',0x757381,4,[[11,12,9],[8,14,10],[14,9,9],[10,9,13]])
  masonry('salt','White saltstone','Соляной камень',0xafa697,2,[[17,15],[22,10],[12,20]])
  masonry('walk','Blue schist','Синий сланец',0x4b5163,2,[[16,16],[13,19],[15,17]])
  cube('guilloche','Braided cornice','Плетёный карниз',frieze)
  cube('lamp','Lode star','Путеводный огонь',lamps,1,13)
  cube('seam','Brass crossing','Латунная насечка',seam)
  cube('arc','Carved saltstone','Резной соляной камень',arc)
  dial()
  if(process.argv[2])writeFileSync(process.argv[2],png(352,352,instrument))
}
