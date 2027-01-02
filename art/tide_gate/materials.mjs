// Node 20+. Original pixel materials, inlaid glyphs and periodic foam noise for the Tidewatch gate.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { deflateSync } from 'node:zlib';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../src/main/resources/assets/lastcitadel');
function save(file, data) {
  fs.mkdirSync(path.dirname(path.join(root,file)), {recursive:true});
  fs.writeFileSync(path.join(root,file), data);
}
function word(n) { const b=Buffer.alloc(4); b.writeUInt32BE(n>>>0); return b; }
function chunk(kind, bytes) {
  const block=Buffer.concat([Buffer.from(kind),bytes]);
  let crc=-1;
  for (const x of block) {
    crc ^= x;
    for(let i=0;i<8;i++) crc=(crc>>>1)^((crc&1)?0xedb88320:0);
  }
  return Buffer.concat([word(bytes.length),block,word(~crc)]);
}
const clip=x=>Math.max(0,Math.min(1,x));
function image(name,w,h,pixel) {
  const b=Buffer.alloc(h*(w*4+1));
  for(let y=0;y<h;y++) for(let x=0;x<w;x++){
    const c=pixel(x,y);
    for(let k=0;k<4;k++) b[(4*w+1)*y+1+4*x+k]=Math.round(255*clip((c[k]??255)/255));
  }
  save('textures/'+name+'.png', Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
    chunk('IHDR',Buffer.concat([word(w),word(h),Buffer.from([8,6,0,0,0])])),
    chunk('IDAT',deflateSync(b,{level:9})),chunk('IEND',Buffer.alloc(0))]));
}
function hash(x,y,k=0) {
  let n=Math.imul(x,1471633)^Math.imul(y,3545629)^Math.imul(k,2719493);
  n=Math.imul(n^(n>>>16),0x45d9f3b);
  n=Math.imul(n^(n>>>16),0x45d9f3b);
  return ((n^(n>>>16))>>>0)/4294967296;
}
const mix=(a,b,f)=>a+(b-a)*f;
const blend=(a,b,t)=>a.map((n,i)=>mix(n,b[i],clip(t)));
const shade=(a,v)=>a.map(n=>n*v);
const smooth=t=>t*t*(3-2*t);
function noise(x,y,w,h,seed=0) {
  x*=w; y*=h;
  const i=Math.floor(x), j=Math.floor(y), u=smooth(x-i),v=smooth(y-j);
  const a=(k,l)=>hash((i+k+w*50)%w,(j+l+h*50)%h,seed);
  return mix(mix(a(0,0),a(1,0),u),mix(a(0,1),a(1,1),u),v);
}
function stone(x,y,kind) {
  const u=x/64,v=y/64;
  let col=[[39,49,61],[81,94,105],[41,84,86],[141,86,54],[206,157,92],[24,28,40],[98,173,170],[255,255,255]][kind];
  if(kind==7)return col;
  const pits=hash(x>>1,y>>1,kind);
  const clouds=noise(u,v,6,5,kind);
  let s=.75+.31*clouds+.17*pits+.12*(hash(x,y)-.5);
  if(kind==3||kind==4||kind==2){
    let ox=clip(4*(noise(u,v,8,7,5)+.22*pits-.90));
    col=blend(col,[32,104,101],ox*.85);
    s+=.11*Math.sin(1.7*y+.07*x)+.07*hash(x>>3,y);
  } else if (pits>.965) s-=.19;
  return shade(col,s);
}
// Each mark is a tiny cut gem or navigational sign, drawn on a 32 x 32 grid.
const marks=[
  [[16,2,6,16],[6,16,16,29],[16,29,25,16],[25,16,16,2],[16,9,16,22],[10,16,21,16]],
  [[4,10,16,21],[16,21,27,10],[16,4,16,28],[7,20,16,28],[25,20,16,28],[13,7,19,7]],
  [[5,23,16,6],[16,6,26,23],[16,6,16,27],[7,18,24,18],[10,24,22,24]],
  [[3,16,16,5],[16,5,28,16],[28,16,16,27],[16,27,3,16],[12,16,19,16],[16,2,16,9],[16,22,16,30]]
];
function stroke(x,y,[a,b,c,d]){
 const u=c-a,v=d-b,t=clip(((x-a)*u+(y-b)*v)/(u*u+v*v));
 return Math.hypot(x-a-t*u,y-b-t*v);
}
image('entity/tide_gate/inlay',256,256,(i,j)=>{
 let x=i%64,y=j%64,t=(j>>6)*4+(i>>6);
 if(t<8)return stone(x,y,t);
 if(t<12){
   const d=Math.min(...marks[t-8].map(l=>stroke(x>>1,y>>1,l)));
   return d<.72?[230,255,254]:d<1.38?[88,196,200]:[0,0,0,0];
 }
 const u=(x-31.5)/32,v=(y-31.5)/32,r=Math.hypot(u,v);
 if(t==12)return [255,255,255,255*clip((Math.exp(-r*r*4.8)-.01)*1.02)];
 if(t==13)return [255,255,255,255*clip(1.8-2.9*Math.pow(Math.pow(Math.abs(u),.55)+Math.pow(Math.abs(v),.55),1.2)+Math.exp(-r*r*34))];
 if(t==14)return [255,255,255,255*clip(1.12-1.6*(Math.abs(u)+Math.abs(v)))];
 return [255,255,255,255*clip(1.35-1.9*r)];
});
image('entity/tide_gate/current',512,128,(i,j)=>{
  let u=i/512,v=j/128;
  let wave=noise(u,v,7,3,1)-.5;
  let q=v+.28*wave+.095*(noise(u+wave*.04,v,19,6,2)-.5);
  let f=0,amplitude=.54;
  for(let l=0;l<5;l++){
    f+=amplitude*noise(u,q,13<<l,4<<l,l+2);
    amplitude*=.54;
  }
  let ridge=clip(1-Math.abs(f-.5)*9);
  let c=blend([.21,.28,.50],[.98,1,1],.60*f+.4*ridge+.19*ridge*ridge);
  return shade(c,255);
});
image('entity/tide_gate/spray',512,64,(i,j)=>{
 const u=i/512,v=j/63,w=noise(u,v,8,3,2)-.5;
 const cut=v+.39*w+.09*(noise(u,v,21,7,4)-.5);
 const d=Math.abs(cut-.5);
 const veins=Math.pow(clip(1-d*2.7),2)*.38+Math.pow(clip(1-d*8),3)*.65;
 const a=.12+.74*noise(u,cut,15,7,2)+.32*noise(u,cut,37,8,1);
 return [255,255,255,255*clip(veins*a*Math.sin(v*Math.PI))];
});
image('block/tide_gate/slate',32,32,(i,j)=>{
 const edge=Math.min(i,j,31-i,31-j);
 const m=Math.abs(i-15.5)+Math.abs(j-15.5);
 const c=stone(i*2,j*2,m<8||Math.abs(m-12)<1?2:0);
 return shade(c,edge==0?.48:edge==1?1.38:m==9?.52:.94);
});
const json=(name,data)=>save(name+'.json',JSON.stringify(data,null,2)+'\n');
for(const id of ['tide_gate','tide_gate_back'])
 json('blockstates/'+id,{variants:{'':{model:'lastcitadel:block/tide_gate/back'}}});
json('models/block/tide_gate/back',{textures:{particle:'lastcitadel:block/tide_gate/slate',base:'lastcitadel:block/tide_gate/slate'},
  elements:[{from:[0,0,0],to:[16,16,1],faces:Object.fromEntries(['north','east','south','west','up','down'].map(f=>[f,{texture:'#base'}]))}]});
