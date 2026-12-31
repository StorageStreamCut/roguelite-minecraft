/* Обложка мира для экрана группы. Авторская пиксельная иллюстрация, 512 × 184. */
const {createCanvas}=require('@napi-rs/canvas')
const sharp=require('sharp')
const path=require('node:path')
const W=512,H=184
const c=createCanvas(W,H), pen=c.getContext('2d')
let seed=17
const random=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
const n=v=>Math.floor(random()*v)
const block=(x,y,w,h,tone)=>{pen.fillStyle=tone;pen.fillRect(Math.floor(x),Math.floor(y),Math.floor(w),Math.floor(h))}
const line=(x,y,a,b,color)=>{
  let count=Math.max(Math.abs(x-a),Math.abs(y-b))
  for(let i=0;i<=count;i++)block(x+(a-x)*i/count,y+(b-y)*i/count,1,1,color)
}
function gradient(x,y,a,b,colors){
  const g=pen.createLinearGradient(x,y,a,b)
  for(const [offset,value] of colors)g.addColorStop(offset,value)
  return g
}
block(0,0,W,H,gradient(0,0,0,161,[[0,'#2c3d5a'],[.25,'#77607c'],[.52,'#db8768'],[.72,'#f8b872'],[1,'#75547a']]))
const sun=pen.createRadialGradient(319,79,18,319,79,167)
sun.addColorStop(0,'#ffb367');sun.addColorStop(1,'#ff805600')
block(0,0,W,H,sun)
for(let i=-31;i<=31;i++){
  const w=Math.round(Math.sqrt(961-i*i))
  block(316-w,80+i,2*w,1,'#ffe7a4')
}
for(let i=0;i<55;i++){
  let x=n(W+36)-18,y=n(111),len=9+n(51)
  for(let j=0;j<20;j++){
    const len2=n(len+20)
    block(x+n(len)-len/2,y+n(6),len2,1+n(3),y<40?'#2a2a5028':'#99456035')
  }
  block(x+4,y+6,len,1,y<40?'#da826874':'#ffc275a1')
}
for(let i=0;i<90;i++)block(n(W),n(37),1,1,'#fff2b070')
function peaks(color,y0,amplitude,step){
  let y=y0,target=y0
  for(let x=0;x<W;x++){
    if(x%step===0)target=y0-n(amplitude)
    y+=Math.sign(target-y)*random()*2.2
    let j=n(3)
    block(x,y+j,1,220,color)
    if(!n(3))block(x,y-1,2,1,color)
  }
}
peaks('#a26570',115,49,26)
peaks('#815665',130,48,37)
peaks('#54465d',144,41,21)
peaks('#3d384f',151,32,14)
function tree(x,y,h,color){
  block(x,y-h,1,h,color)
  for(let a=1;a<h;a++){
    const w=2*Math.floor(a/7+random()*a/24)
    block(x-w/2,y-h+a,w,1,color)
    if(a%3===0)block(x-w/2-2,y-h+a,4+w,1,color)
  }
}
for(let i=0;i<144;i++)tree(n(540),140+n(23),17+n(39),'#514357')
function hill(x1,x2,color,fn){
  let k=0
  for(let x=x1;x<x2;x++){
    if(x%7===0)k=n(3)
    block(x,fn(x)+k,1,200,color)
  }
}
hill(0,W,'#272837',x=>134+Math.sin(x*.056)*4-37*Math.exp(-Math.pow((x-379)/99,2)))
const stone='#37303d',shade='#1e2030',lit='#9f6256'
function wall(x,y,w,h,near=false){
  const a=near?'#262533':stone,b=near?'#141c27':shade
  block(x,y,w,h,a)
  for(let j=0;j<w*h/9;j++){
    let u=n(w-2),v=n(h)
    block(x+u,y+v,1+n(3),1,random()>.6?'#6d5351aa':'#191a289e')
  }
  block(x+w*.61,y,Math.ceil(w*.39),h,b)
  block(x,y,1,h,lit)
  block(x,y+3,w,2,'#171c28')
  block(x,y+2,w,1,lit)
  for(let i=0;i<w-1;i+=Math.max(4,Math.floor(w/6))){
    block(x+i,y-3,3,5,a);block(x+i,y-3,1,4,lit)
  }
  for(let k=0;k<Math.floor(h/13);k++){
    for(let i=4;i<w-2;i+=6){
      const on=random()<.61
      const top=y+7+k*12
      block(x+i-1,top-1,3,6,'#1b1924')
      block(x+i,top-2,1,6,'#141829')
      if(on){
        block(x+i,top,1,3,'#ffb954');block(x+i,top+3,1,1,'#f47d48')
      }
    }
  }
}
function tower(cx,base,w,h,roof,flag=0){
  let y=base-h,x=cx-Math.floor(w/2)
  wall(x,y,w,h)
  block(x-1,y,1,5,lit);block(x+w,y,1,5,shade)
  if(roof){
    for(let i=0;i<roof;i++){
      const extent=Math.max(1,Math.floor((i/roof)**1.35*(w/2+4)))
      block(cx-extent,y-roof+i,extent*2+1,1,'#191826')
      block(cx-extent,y-roof+i,Math.ceil(extent*.89),1,'#503248')
      block(cx-extent,y-roof+i,1,1,'#ab6153')
      if(i%5===1)block(cx-extent+1,y-roof+i,extent,1,'#392b3e')
    }
    block(x-2,y-2,w+4,2,'#161c29')
  }
  block(cx,y-roof-8,1,10,'#191a2b')
  if(flag){
    for(let i=1;i<flag;i++){
      let row=y-roof-8+Math.round(1.7*Math.sin(i/4))
      block(cx-i,row,1,Math.max(1,Math.floor(6*(1-i/flag)+1)),'#a72f31')
      block(cx-i,row,1,1,'#eb6844')
    }
  }
}
tower(326,123,12,35,19,10)
tower(423,127,13,44,25)
wall(324,85,90,42)
tower(344,110,15,53,24,17)
tower(397,118,16,65,21)
tower(369,115,22,82,20,19)
tower(354,98,11,45,22)
tower(385,103,10,57,20)
wall(348,72,48,53)
for(let i=0;i<3;i++){
  const x=358+i*10
  block(x,77,5,20,'#131825')
  block(x+1,75,3,18,'#251824')
  block(x+2,79,1,13,'#fbaa53')
}
tower(337,119,15,36,14)
tower(405,119,18,38,19,14)
wall(302,103,135,31,true)
tower(307,142,13,39,12,8)
tower(438,139,14,42,18)
tower(352,134,14,37,8)
tower(389,134,14,37,8)
wall(358,98,25,36,true)
block(363,112,15,22,'#17161d')
for(let i=0;i<7;i++){
  block(364+i,114-i,13-i*2,16+i,'#763435')
  block(366+i,116-i,9-i*2,14+i,'#e97533')
}
for(let i=0;i<8;i++){
  let x=365-i*2
  block(x,130+i*3,11+i*4,3,'#4e3639')
  block(x,130+i*3,11+i*4,1,'#cf8352')
}
for(let i=0;i<7;i++){
  const x=191+i*17
  block(x,119,18,6,'#292632')
  block(x,124,5,39,'#292632')
  block(x+4,124,4,5,'#292632')
  block(x+15,124,3,5,'#292632')
  block(x,118,17,1,'#965449')
}
tower(226,142,11,29,17)
tower(277,138,9,36,16,10)
for(let i=0;i<85;i++){
  let x=n(530)
  if(Math.abs(x-369)<64)continue
  tree(x,142+n(24),12+n(36),'#222532')
}
hill(0,W,'#121b27',x=>166+8*Math.sin(x*.047)-26*Math.cos(x*.023))
for(let i=0;i<65;i++){
  let x=random()>.5?n(133):445+n(71)
  tree(x,156+n(60),38+n(68),'#111b24')
}
for(let i=0;i<8;i++){
  let x=215+n(62),y=27+n(30)
  line(x,y,x+3,y+1,'#2d2936');line(x+3,y+1,x+6,y-1,'#2d2936')
}
sharp(c.toBuffer('image/png')).resize(W*3,H*3,{kernel:'nearest'}).webp({lossless:true})
  .toFile(path.join(__dirname,'../art/kingdom.webp'))
