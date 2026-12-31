// Copper Star, B-R01. Original 32 px tiles. Coordinates are in texels, not model units.
// Run with Node 22.15+ (zlib.crc32). No texture pack or external input is read.
import { deflateSync, crc32 } from 'node:zlib'
import { mkdirSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { compass, pieces } from './compass.mjs'
import { homeward } from './homeward.mjs'

export const assets = fileURLToPath(new URL('../../src/main/resources/assets/lastcitadel/', import.meta.url))
const palette = {
  lapis: 0x253448, sea: 0x15605a, ink: 0x281b23, shade: 0x41232a,
  oak: 0x7d4227, sienna: 0xab6738, pearl: 0xffe6a3, glint: 0xffd878,
  gold: 0xe6a24b, copper: 0xb16331, bronze: 0x784024, black: 0x171423,
  ruby: 0x952f3b, plum: 0x562334, crimson: 0xbd3c39, green: 0x339077
}
const {lapis, sea, ink, shade, oak, sienna, pearl, glint, gold, copper, bronze,
  black, ruby, plum, crimson, green} = palette
const mod = (x, period) => (x % period + period) % period
const sq = x => x * x
const channel = n => Math.max(0, Math.min(255, Math.round(n)))
function shadeBy(c, k) {
  return channel((c >> 16) + k) * 65536 + channel((c >> 8 & 255) + k) * 256 + channel((c & 255) + k)
}
function noise(x, y, seed = 0) {
  let n = Math.imul(x, 7907) + Math.imul(y, 37319) + Math.imul(seed, 7013)
  n = Math.imul(n ^ n >>> 12, 0x45d9f3b)
  n = Math.imul(n ^ n >>> 17, 0x45d9f3b)
  return ((n ^ n >>> 16) >>> 0) / 4294967296 - 0.5
}
const field = (x, y, seed) => noise(x, y, seed) * 10 +
  noise(x >> 1, y >> 1, seed) * 9 + noise(x >> 2, y >> 2, seed) * 8
const tiles = new Map()
const N = 32
let buf
function start(color) {
  buf = new Uint32Array(N * N)
  for (let y=0; y<N; y++) for (let x=0; x<N; x++)
    buf[y*N+x] = typeof color === 'function' ? color(x, y) : color
}
function keep(name) { tiles.set(name, buf.slice()) }
function pixel(x,y,c) {
  if (x>=0 && x<N && y>=0 && y<N) buf[y*N+x] = c
}
function rect(x,y,w,h,c) {
  for (let j=y; j<y+h; j++) for (let i=x; i<x+w; i++) pixel(i,j,c)
}
function rim(x,y,w,h,top,bottom) {
  rect(x,y,w,1,top); rect(x,y+1,1,h-1,top)
  rect(x+w-1,y+1,1,h-1,bottom); rect(x+1,y+h-1,w-1,1,bottom)
}
function lozenge(x,y,r,c) {
  for (let j=-r; j<=r; j++) rect(x-r+Math.abs(j),y+j,2*(r-Math.abs(j))+1,1,c)
}
function nail(x,y) {
  rim(x-1,y-1,4,4,0x38212a,0x73432a)
  rect(x,y,2,2,bronze);pixel(x,y,glint);pixel(x+1,y,gold);pixel(x,y+1,copper)
}
function grain(x, y, seed=3) {
  const swirl = Math.sin((x + 5*seed)*Math.PI/16 + y*.34)
  const n = Math.floor(y + 1.15 * swirl + .62 * Math.sin(x*Math.PI/8))
  return 9*noise(x,y,seed) + 10*noise(x>>2,y,seed) +
    16*noise(x>>3,n,seed+7) + 12*noise(n,seed) + swirl*2
}
function grainKnot(x,y) {
  for(let j=-2;j<=2;j++) for(let i=-6;i<=6;i++) {
    const d = Math.sqrt(sq(i/3)+sq(j))
    const k = d<.8 ? -34 : d<1.3 ? 9 : d<1.8 ? -16 : d<2.1 ? 10 : 0
    if (k) pixel(x+i,y+j,shadeBy(buf[(y+j)*N+x+i],k))
  }
}

// Split oak. A few edges have pitch grooves or a diagonal fracture.
for (let variant=0; variant<3; variant++) {
  const boards = [0x99572f,0x9c5e36,0x91512f,0xa56539,0x8c4f30,0x985732]
  const seams = [[1,24,-1,9],[22,-1,4,19],[-1,11,26,2]][variant]
  start((x,y)=>{
    const row=y>>3, v=y%8, seam=seams[row], u=mod(x-seam,32)
    let k=grain(x,y,variant+2)
    if(v===0) return shadeBy(0x48272a,k*.7)
    if(v===7) k-=23
    if(v===1) k+=25
    if(seam>=0){
      if(u===0) k-=44
      if(u===1) k+=12
      if((u===2 || u===29) && (v===2 || v===6)) k-=38
    }
    return shadeBy(boards[(row+variant*2+(x<seam?1:0))%6],k)
  })
  grainKnot(variant===0?10:17,variant===0?12:variant===1?20:4)
  keep('boards'+variant)
}
start((x,y)=>shadeBy(0x61341f,grain(y,x,6) + (x<2||x>29?-19:x===2?14:x===29?7:0)))
for (let i=4; i<29; i+=9) {
  rect(i,(i*5)%14,1,7,0x4d291f)
  rect(i+1,8+(i*5)%14,1,6,0x512e1e)
}
keep('beam')
start((x,y)=>{
  const d=Math.hypot((x-13)*.92,y-18)
  return shadeBy(0x885230,noise(x,y)*16+(Math.floor(d+.5*noise(x>>1,y>>1))%3===0?-14:5))
})
rim(0,0,32,32,ink,ink);rim(1,1,30,30,0x986039,0x59311f)
rim(2,2,28,28,0x6d3826,0x9a6037);rect(12,18,3,2,bronze)
keep('end')
buf=tiles.get('beam').slice()
for(const y of [2,22]){
  rect(0,y,32,8,ink)
  rect(0,y+1,32,6,0x473842);rect(0,y+1,32,1,0xc17a40)
  rect(0,y+2,32,1,0x68535a);rect(0,y+6,32,1,0x864522)
  for (const x of [3,14,25]) nail(x,y+3)
}
keep('strap')

// Flemish bond in slightly different sizes. The stagger is shared across tile boundaries.
function bond(seed, stone, joint, courses, offset, bevel, speckle) {
  start((x,y)=>{
    let row=courses.length-1
    while(y<courses[row]) row--
    const v=y-courses[row], h=(courses[row+1]??32)-courses[row]
    const u=mod(x-offset[row],32), w=row%2===0 ? 16 : 32
    const ix=u%w, k=Math.floor(u/w)+row*67
    const gap=v===0||ix===0||(ix===1||ix===w-1)&&(v===1||v===h-1)&&noise(ix,k,seed)<.13
    let tone=field(x,y,seed)*speckle+noise(k,seed)*18
    if(gap) return shadeBy(joint, tone*.6)
    if(v===1||ix===1)tone+=bevel
    if(v===h-1||ix===w-1)tone-=bevel*.9
    if((ix===w-2||v===h-2)&&noise(ix,v,k)<-.2)tone-=bevel*.7
    if(noise(ix,v*2+seed,k)<-.474)tone-=18
    if(noise(ix*3,v+seed,k)<-.477)tone+=14
    return shadeBy(stone,tone)
  })
}
for (const i of [0,1,2]) {
  bond(22+i,[0x66687a,0x707181,0x666573][i],0x38333e,[0,10,22],[0,9,0],16,1.15)
  keep('ashlar'+i)
  // Salt bleaches the line above the flood mark. Dark kelp collects in the lower joints.
  bond(22+i,[0x47535d,0x444e5c,0x49565d][i],0x212835,[0,10,22],[0,9,0],14,1.25)
  for(let x=0;x<N;x++)for(let y=0;y<N;y++){
    const height=11+4*Math.sin(x*Math.PI/8+i)+5*noise(x>>1,3,i)
    const d=y-height+field(x,y,i+21)*.51
    const tint=field(x,y,11)+noise(x>>1,y>>2,i)*7
    const seam=(buf[x+32*y]&255)-82
    if(d>0) pixel(x,y,shadeBy(d<2?0x86907e:d<5?0x506651:d<10?0x33483e:0x253642,
        tint+seam*.85-(d>14?5:0)))
  }
  keep('tidemark'+i)
  bond(9+i,[0x787585,0x777481,0x7a7582][i],0x433f4b,[0,16], [0,8],17,1.37)
  keep('flagstone'+i)
  bond(54+i,[0x994735,0x934831,0xa1523b][i],0x523238,[0,8,16,24],[0,7,0,9],17,1)
  keep('clinker'+i)
  start((x,y)=>shadeBy(0xd4ac7d,field(x,y,i*17)+noise(x>>3,y>>3,i)*10))
  keep('limewash'+i)
}
buf=tiles.get('limewash1').slice()
for(let y=0; y<32; y++) for(let x=0; x<32; x++){
  const d=Math.min(Math.abs(y-x),Math.abs(y+x-31))
  if(d<=3)pixel(x,y,shadeBy(d===3 ? 0x49271e : d===2 ? 0x8a4d29 : 0x6a371f,grain(y,x,15)))
  if(d===4)pixel(x,y,0xa37952)
}
nail(15,15);keep('brace')

function shingles(shadow, raised, rim, colors) {
  start((x,y)=>{
    const row=Math.floor(y/8)
    const v=y%8, col=mod(x+(row%2)*4,32), u=col%8
    let c=colors[(row*7+(col>>3)*3)%colors.length]
    if(u===0||v===0||((u===1||u===7)&&v===7)) c=shadow
    else if(v===7||((u===1||u===7)&&v===6))c=rim
    else if(u===1)c=raised
    else c=shadeBy(c, 4*v-17-(u===7?8:0))
    return shadeBy(c,field(x,y,51))
  })
}
shingles(0x171a2a,0x465575,0x647590,[0x38435e,0x3c465e,0x394659,0x4c5267,0x34415a])
keep('slate')
shingles(0x122934,0x428783,0x73afa1,[0x2d686b,0x357879,0x296067,0x427572,0x275460])
keep('patina')

// Copper inlaid in green lacquer. The eight-point wind rose repeats in the hearth and woven floor.
function windrose(cx,cy,r,main,light,dark,edge,core) {
  for (let y=0;y<32;y++) for (let x=0;x<32;x++) {
    const dx=x-cx, dy=y-cy, a=Math.abs(dx), b=Math.abs(dy)
    const length=Math.max(a,b)+2.25*Math.min(a,b)
    const diag=(a+b+2.55*Math.abs(a-b))*.88
    if(Math.min(length,diag)>r+1) continue
    const facet=(dx<0)!==(dy<0)!==(a>b)
    let c=length<=r ? (facet?light:main) : diag<=r ? (dx+dy<0?main:dark) : edge
    if(length<r*.42 || diag<r*.42) c=dark
    if(Math.max(a,b)<r*.13) c=core
    pixel(x,y,c)
  }
}
function rail(y) {
  for(const [j,c] of [ink,0xb96c36,0x743c25,0x4c2720,ink].entries())
    for(let i=0;i<32;i++) pixel(i,y+j,shadeBy(c,grain(i,y+j)))
}
buf=tiles.get('beam').slice()
rim(1,1,30,30,ink,sienna);rim(2,2,28,28,0x3a1c17,0x8e4a25)
rim(3,3,26,26,0x7d4321,0x42221f)
rect(5,5,22,22,0x502520);rim(5,5,22,22,0x26171b,0x915230)
windrose(15.5,15.5,10,0x804121,0xa35e2c,0x6a2e19,0x341e1c,0xc17c39)
nail(15,15);keep('carving')
start((x,y)=>shadeBy(sea,field(x,y,7)-9-(y<9?14:0)))
for (let x=0; x<32; x+=16) {
  rect(x,0,1,32,0x162c30);rect(x+1,0,1,32,0x3e7165)
  rim(x+3,6,11,20,0x0c3534,0x387a67)
  rim(x+4,7,9,18,0x407660,0x0a3936)
  lozenge(x+8,15,4,0x14443e);lozenge(x+8,15,3,copper)
  lozenge(x+8,15,2,gold);lozenge(x+8,15,1,0x814828)
}
rail(0);rail(27);keep('wainscot')

start((x,y)=>{
  const d=Math.hypot(x-15.5,y-15.5)
  if(d>14.45) return shadeBy(0x41323a,field(x,y,21))
  const band=d>14?ink:d>13?glint:d>12?copper:d>11.4?0x180f1a:0x214459
  return shadeBy(band,field(x,y,4)-y*0.55+9)
})
windrose(15.5,15.5,13,gold,pearl,copper,bronze,glint)
rim(0,0,32,32,0x271f2c,0x171421);rim(1,1,30,30,0x815338,0xbc8546)
for(const x of [3,27])for(const y of [3,27])nail(x,y)
keep('star')

start((x,y)=>{
  const a=mod(x+y,10),b=mod(x-y-1,10)
  const k=field(x,y,12)-Math.hypot(x-15.5,(y-16)*.65)*1.95
  if(a===0||b===0)return shadeBy(0x774020,k*.5)
  if(a===1||b===9)return shadeBy(0xeb8b35,k)
  return shadeBy(Math.floor((x+y)/10)%2===0 ? 0xffc954 : 0xffdd77,k+8)
})
for(const x of [0,1,14,15,16,17,30,31])rect(x,0,1,32,[ink,bronze,copper,ink][x%4])
for(const y of [0,1,29,30,31])rect(0,y,32,1,[ink,bronze,oak,sienna,bronze][y%5])
rect(1,2,1,27,sienna);rect(17,2,1,27,oak);rect(30,2,1,27,bronze)
for(const x of [7,24]){lozenge(x,14,4,bronze);lozenge(x,14,3,gold);lozenge(x,14,2,0xffcb50);lozenge(x,14,1,pearl)}
keep('lens')

// Evening lights on the quay. Diagonal leading joins across both seams.
start((x,y)=>{
  const u=mod(x+y,16), v=mod(x-y-1,16), n=field(x,y,50)
  const band=mod(Math.floor((x+y)/16)+Math.floor((x-y-1)/16),2)
  if(u===0 || v===0) return shadeBy(0x161b31,n)
  if(u===1 || v===15) return shadeBy(0x887364,n)
  if(u===15 || v===1) return shadeBy(0x122741,n)
  const streak=u===5 || u===6 || u===9 ? 15 : 0
  return shadeBy(band ? 0x366687 : 0x285367,streak + n + 7*Math.cos(y*Math.PI/16))
})
for(const x of [0,16,32])for(const y of [0,16,32]){
  lozenge(x,y,4,0x38212a); lozenge(x,y,3,0xba6b38)
  lozenge(x,y,2,0xf6bd60); lozenge(x,y,1,0xffedb5)
}
for(const x of [8,24])for(const y of [8,24]){
  lozenge(x,y,3,0x141c2b);lozenge(x,y,2,0x74a7aa);pixel(x,y,0xd3ede1)
}
keep('leaded')

// Four relief tiles. Hand-painted blue-green glaze, clay peeking through the chipped rims.
start((x,y)=>shadeBy(0x452833,field(x,y,6)))
for(const x of [0,16]) for(const y of [0,16]){
  for(let j=1;j<16;j++)for(let i=1;i<16;i++)
    pixel(x+i,y+j,shadeBy((x===y ? 0x1b6363 : 0x235766),field(x+i,y+j,8)+8-j))
  rim(x+1,y+1,15,15,0x599487,0x132d40)
  rim(x+2,y+2,13,13,0x163f49,0x418883)
  const u=x+8,v=y+8
  lozenge(u,v,6,0x123742);lozenge(u,v,5,0x73ac95);lozenge(u,v,4,0x286174)
  for(const a of [-1,1])for(const b of [-1,1]){
    pixel(u+4*a,v+4*b,0xaec194);pixel(u+a,v+2*b,0x679587)
    pixel(u+2*a,v+b,0x679587)
  }
  lozenge(u,v,2,0x0d404c);lozenge(u,v,1,0xe29d4b);pixel(u,v,0xffdd85)
}
for(const [x,y] of [[4,1],[5,1],[17,11],[24,18],[31,26],[14,20]])pixel(x,y,0x935035)
keep('kiln')

// Carved frieze for the malt gallery. Two interlocking hop shoots per repeat.
start((x,y)=>shadeBy(0x183932,grain(x,y,8)-(Math.abs(y-15)>8?12:0)))
rail(0);rail(27)
for(const y of [5,25]) { rect(0,y,32,1,0xc17e34);rect(0,y+1,32,1,0x62311c) }
for (let x=0;x<N;x++) {
  const y=16+Math.round(4.5*Math.sin(Math.PI*x/16))
  pixel(x,y+1,ink);pixel(x,y,copper);pixel(x,y-1,x%11<5 ? glint : gold)
}
for(const [x,y,d] of [[3,21,1],[13,21,1],[19,10,-1],[29,10,-1]]){
  lozenge(x,y,3,0x16362d);lozenge(x,y,2,0x6a9c5e)
  pixel(x,y+d*2,0xe6b94a);pixel(x,y+d,0xc6ca70);pixel(x,y-d*3,0xa36c26)
}
for (const [x,y] of [[8,13],[24,18]]) {
  lozenge(x,y,5,0x4c271f);lozenge(x,y,4,copper)
  for (const [u,v] of [[0,-3],[-2,-1],[2,-1],[0,1],[0,3]]) {
    lozenge(x+u,y+v,1,gold); pixel(x+u,y+v-1,pearl);pixel(x+u,y+v+1,0xa05227)
  }
}
keep('vine')

// Copper screen on the soffits, with a bright pierced rosette at the centre.
start((x,y)=>{
  const a=Math.abs(15.5-x), b=Math.abs(15.5-y), d=Math.hypot(a,b)
  const r=Math.max(a,b)+.44*Math.min(a,b)
  const n=field(x,y,42)
  if(r>14.8) return shadeBy(0x40252a,n)
  if(r>13.5) return shadeBy(0xb46731,n+11-y)
  if(r>12.5 || d<8) return shadeBy(0x502329,n)
  if(Math.abs(a-b)<1 || a<1 || b<1) return shadeBy(0x824228,n+11-y)
  return shadeBy(d<10.5 ? 0xffdd70 : 0xff942f,n)
})
windrose(15.5,15.5,8,0xffd961,0xfff0a8,0xff993a,0xac4c20,0xffface)
rim(0,0,32,32,ink,black);rim(1,1,30,30,0x94502c,0x683524)
for (const x of [3,27])for(const y of [3,27])nail(x,y)
keep('embers')

// Shuttered ale cell diversifies the back bar without a container or inventory.
start((x,y)=>{
  const d=Math.hypot(x-15.5,y-15.5)
  const k=grain(y,x,5)
  if(d<11.4)return shadeBy(x%5===0 ? 0x69391e : x%5===1 ? 0xb0753f : 0x995529,k)
  if(d<12.5)return 0x3c2422
  if(d<13.4)return shadeBy(0xc4935a,20-y)
  if(d<15)return shadeBy(0x514249,field(x,y,20)+15-y)
  if(d<16)return ink
  return shadeBy(0x382020,grain(x,y))
})
for(const [x,y] of [[15,2],[15,28],[2,15],[28,15]])nail(x,y)
windrose(15.5,12,7,0x662e21,0x713421,0x5d2f22,0x894327,0xab7243)
lozenge(15,21,3,bronze);lozenge(15,21,2,ink);lozenge(15,21,1,copper);pixel(15,20,glint)
keep('cask')
start((x,y)=>shadeBy(ink,grain(y,x,27)-4))
function flask(x,y,h,tint,band) {
  rect(x+1,y-h,3,4,shadeBy(tint,-20));rect(x+1,y-h-1,3,1,0xb9804e)
  rect(x+2,y-h+1,1,3,shadeBy(tint,28))
  rect(x,y-h+4,5,h-3,shadeBy(tint,-20));rect(x+1,y-h+3,3,h-3,tint)
  rect(x+1,y-h+4,1,h-4,shadeBy(tint,25));pixel(x+1,y-h+4,shadeBy(tint,61))
  if(band){rect(x,y-3,5,2,band);pixel(x+1,y-3,shadeBy(band,37))}
}
for (const [x,h,c,b] of [[2,9,0x2d7361,gold],[8,10,0x357a64,0xd39844],[18,8,ruby,0xffce97],[24,9,0x94492c,0]])
  flask(x,12,h,c,b)
for (const [x,h,c,b] of [[4,10,0x41536d,copper],[11,8,0x985424,0],[17,9,0x905e30,gold],[25,10,sea,0xb68b53]])
  flask(x,27,h,c,b)
for(const y of [13,28]){rect(0,y,32,3,oak);rect(0,y,32,1,sienna);rect(0,y+3,32,1,0x3c201b)}
rim(0,0,32,32,0x49221c,0x331919);keep('cupboard')

start((x,y)=>{
  const d=Math.abs(x-15.5)+Math.abs(y-15.5)
  const v=mod(x+y,8),u=mod(x-y,8)
  const c=d<13 ? 0x983137 : d===13||d===16||d===19 ? 0xe59a50 :
    d===15||d===17?0x592639:d===14||d===18?0x65253a:d>26?0xc47743:0x842739
  return shadeBy(c,(v===2||u===5?9:0)+field(x,y,5))
})
windrose(15.5,15.5,11,0xc25a35,0xdc8043,0xb34536,plum,gold)
for (const x of [4,27])for (const y of [4,27]){lozenge(x,y,2,plum);lozenge(x,y,1,0xdb8d42)}
keep('hearthrug')
start((x,y)=>shadeBy(plum,field(x,y,6)))
for (let y=0; y<32; y++) for(let x=0; x<32; x++) {
  const d=Math.min(x,31-x), edge=mod(y,8)
  let c=d<2?0xa0323b:d===2?bronze:d===3||d===8?0xeb9d44:d===4?0x67272d:
        d<8?(d===6&&edge%4===0 ? 0xffc464 : 0x7c2d30):d===9?0xaf492d:0x8b2a34
  pixel(x,y,shadeBy(c,field(x,y,23)))
}
for(const y of [7.5,23.5]) windrose(15.5,y,6,gold,glint,crimson,plum,pearl)
keep('selvedge')

// Copper beech. The leaf blades wrap across tile seams. Leave air between the twig clusters.
const clear = 0x1000000
const sprig = ['..1....','.231.1.','152342.','.25232.','..3341.','...21..','....1..']
const sprays = [
  [-2,-1],[5,1],[9,-2],[15,0],[22,-2],[26,1],
  [2,5],[9,6],[14,5],[20,3],[24,7],[30,5],
  [-2,11],[4,10],[11,12],[18,10],[21,13],[27,11],
  [1,17],[7,16],[13,19],[15,15],[23,18],[29,17],
  [-3,22],[3,23],[9,21],[14,24],[19,20],[25,24],
  [1,28],[7,27],[11,27],[18,27],[22,25],[30,27]
]
for(const [name,colors] of [
  ['russet',[ink,0x542329,0x853428,0xad4622,0xdf662c,0xf5a239]],
  ['honey',[ink,0x77391e,0xb05a1d,0xd9901e,0xffb232,0xffdb64]]
]){
  start(clear)
  for(let i=0;i<32;i++){
    pixel(i,mod(4+Math.floor(i*.68),32),0x4c261c)
    pixel(i,mod(28-Math.floor(i*.42),32),0x69331b)
  }
  for(const [i,[ox,oy]] of sprays.entries()){
    const turn=(i+(name==='honey'?1:0))%4
    for(let v=0;v<7;v++)for(let u=0;u<7;u++){
      const tone=sprig[v][u]
      if(tone==='.')continue
      const x=mod(ox+(turn&1?6-u:u),32),y=mod(oy+(turn&2?6-v:v),32)
      const tint=Math.round(20*noise(ox,oy,5)+18*noise(u,v,i))
      pixel(x,y,shadeBy(colors[+tone],tint+(i%6===0?-14:0)))
    }
  }
  keep(name)
}

const harbour=homeward(shadeBy,noise)
for(let i=0;i<10;i++) {
  start((x,y)=>harbour(x+32*(i%5),y+32*Math.floor(i/5)))
  keep('homeward_'+(i+1))
}
for(const [part,[u,v]] of Object.entries(pieces)){
  start((x,y)=>compass(x+32*u,y+32*v,shadeBy,noise))
  keep('compass_'+part)
}

// Forged fireplace screen. Open spaces are real cutouts through which the campfires are visible.
start(clear)
for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const u=Math.min(x,31-x), edge=0x211c28
  let c=clear
  const v=Math.abs(u-7.5), w=Math.abs(y-21)
  if(y>=28)c=y===28?0xba6b36:y===29?0x633522:edge
  if(y===26||y===27)c=y===26?0x71412d:edge
  if(v+w<=5&&v+w>=3)c=v+w>4?edge:0xb65f2a
  if(v+w<1.6)c=gold
  if(v<1&&y>=16&&y<=26&&w>4)c=edge
  if(y>=13&&y<16)c=y===13?0x9b5430:edge
  if(u>=14&&y>=6)c=[edge,0x8c4a28,0x452a24,edge][x-14]
  if(Math.abs(x-15.5)+Math.abs(y-6)<4)c=0x34232a
  if(Math.abs(x-15.5)+Math.abs(y-6)<2)c=amberTint(x)
  if(u>=13&&(y===9||y===12||y===24||y===28))c=u===14?glint:bronze
  if(u<1&&y>=13)c=edge
  if(c!==clear)pixel(x,y,shadeBy(c,noise(x,y,17)*9))
}
function amberTint(x) { return x===15?glint:copper }
keep('fret')

// Tiny lossless RGB(A) writer, also used to inspect the material swatches at integer zoom.
function uint(i) { const a=Buffer.alloc(4); a.writeUInt32BE(i); return a }
function chunk(s,data) {
  const body=Buffer.concat([Buffer.from(s),data])
  return Buffer.concat([uint(data.length),body,uint(crc32(body))])
}
export function png(width,height,at,alpha=false) {
  const data=Buffer.alloc(height*(width*(alpha ? 4 : 3)+1))
  let p=0
  for(let y=0; y<height; y++){
    data[p++]=0
    for(let x=0; x<width; x++){
      const c=at(x,y)
      data[p++]=c>>16; data[p++]=(c>>8)&255; data[p++]=c&255
      if(alpha)data[p++]=c===clear ? 0 : 255
    }
  }
  return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
    chunk('IHDR',Buffer.concat([uint(width),uint(height),Buffer.from([8,alpha?6:2,0,0,0])])),
    chunk('IDAT',deflateSync(data,{level:9})),chunk('IEND',Buffer.alloc(0))])
}
export function publish() {
  const base=assets+'textures/block/inn/'
  mkdirSync(base,{recursive:true})
  for(const [name,tex] of tiles) {
    if(name!=='embers'){
      writeFileSync(base+name+'.png',png(N,N,(x,y)=>tex[x+y*N],tex.includes(clear)))
      continue
    }
    // Let the flame move behind the copper. The light level in the world stays constant.
    const pulse=[0,7,14,2,-16,-7,4,0,-12,-23,-10,0]
    writeFileSync(base+name+'.png',png(N,N*pulse.length,(x,y)=>{
      const original=tex[x+(y%N)*N], brightness=pulse[Math.floor(y/N)]
      if((original>>16)<225)return original
      return shadeBy(original,brightness*(.72+(y%N)/42))
    }))
    const animation={frametime:4,interpolate:true}
    writeFileSync(base+name+'.png.mcmeta',JSON.stringify({animation},null,2)+'\n')
  }
  if(process.argv[2]) {
    const all=[...tiles.values()]
    const s=6*(N+1)
    writeFileSync(process.argv[2],png(s*6,s*Math.ceil(all.length/6),(x,y)=>{
      const t=all[(x/s|0)+6*(y/s|0)], u=x%s/6|0,v=y%s/6|0
      return t&&u<N&&v<N&&t[u+N*v]!==clear ? t[u+N*v] : 0x1a161e
    }))
  }
  console.log(tiles.size+' hand-authored material tiles')
}
