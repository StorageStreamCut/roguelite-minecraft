// The enamel insert and fittings of the Four Oaths board. All coordinates in texels.
import { png } from './pixels.mjs'

export function tidechart() {
  const N = 128, image = new Uint32Array(N*N)
  const ink=0x24182a, walnut=0x603028, copper=0xb75e33, brass=0xe6a24b, pale=0xffe6a3
  const tide=0x0d5259, foam=0x65b89b, deep=0x162f46, jade=0x236e64, wine=0x852d3b
  const pixel=(x,y,c)=>{image[y*N+x]=c}
  function rect(x,y,w,h,c) {
    for(let j=y;j<y+h;j++) image.fill(c,j*N+x,j*N+x+w)
  }
  function diamond(x,y,r,c) {
    for(let d=-r;d<=r;d++) rect(x-r+Math.abs(d),y+d,1+2*(r-Math.abs(d)),1,c)
  }
  function frame(x,y,w,h,c,d) {
    rect(x,y,w,1,c); rect(x,y,1,h,c)
    rect(x,y+h-1,w,1,d); rect(x+w-1,y,1,h,d)
  }
  function stud(x,y) {
    diamond(x,y,2,ink); diamond(x,y,1,brass); pixel(x,y-1,pale); pixel(x,y+1,copper)
  }
  // The upper-left 96x96 is the playable face. A lapis channel leads to the star.
  image.fill(ink)
  rect(0,0,96,96,walnut)
  for(let y=5;y<91;y++) for(let x=5;x<91;x++) {
    const shoal=Math.cos(.42*x+.19*y)+Math.sin(.28*y-.11*x)+.7*Math.cos(.15*x+.25*y)
    const current=Math.abs(x-48-15*Math.sin(.11*y))
    const c=current<6+2*shoal?deep:shoal>1.3?jade:tide
    pixel(x,y,(x%12===0 || y%12===0) ? c+0x071010 : c)
  }
  for(const [x,y] of [[13,11],[32,16],[47,10],[69,32],[77,19],[15,45],[8,60],[31,55],
                      [59,62],[76,54],[18,82],[35,76],[67,80],[80,72],[54,84],[83,39]]) {
    rect(x,y,4,1,foam); rect(x+3,y+1,4,1,jade)
  }
  // The four headlands are the sockets for the figures.
  for(const [x,y,r] of [[16,23,11],[78,24,12],[20,70,12],[75,74,13]]) {
    for(let j=-r;j<=r;j++) for(let i=-r;i<=r;i++) {
      const d=Math.hypot(i,j)+1.2*Math.sin(i*.68+j*.8)+Math.sin(j*.59-i*.41)
      if(d<r) pixel(x+i,y+j,d>r-1.6?foam:d>r-3?deep:d>r-4.2?brass:0x3e5544)
    }
  }
  for(const [x,y] of [[15,35],[20,39],[25,42],[31,44],[37,47],[58,49],[64,48],[70,44],
    [75,39],[79,34],[28,64],[32,59],[36,54],[61,54],[65,59],[69,64],[48,65],[48,71],[48,77],
    [48,30],[48,24],[48,18]]) {
    diamond(x,y,2,ink); diamond(x,y,1,brass); pixel(x,y,pale)
  }
  // Eight-pointed copper windrose, echoing the weave below the gallery.
  for(let j=-17;j<=17;j++) for(let i=-17;i<=17;i++) {
    const u=Math.abs(i), v=Math.abs(j), d=Math.hypot(i,j)
    const ray=Math.min(Math.max(u,v)+3.6*Math.min(u,v),1.09*(u+v)+4*Math.abs(u-v))
    if(d<15) pixel(48+i,48+j,d>14?ink:d>13?brass:d>11.8?walnut:deep)
    if(ray<18) pixel(48+i,48+j,ray>15.9?ink:(i*j<0?copper:brass))
    if(ray<=15 && (u===0 || v===0 || u===v)) pixel(48+i,48+j,pale)
  }
  diamond(48,48,5,ink); diamond(48,48,4,brass); diamond(48,48,3,wine); diamond(48,47,1,pale)
  // The north port and the south gate.
  for(const x of [40,46,52]) {
    const y=x===46?6:9
    rect(x,y,5,16-y,ink); rect(x+1,y+1,3,14-y,brass); rect(x+2,y+2,1,2,walnut)
    pixel(x+2,y,ink); rect(x+1,y+1,2,1,pale)
  }
  rect(40,14,17,2,walnut); rect(41,14,15,1,brass)
  rect(41,81,15,3,walnut); rect(41,81,15,1,pale)
  for(const x of [41,53]) {rect(x,82,3,7,brass);rect(x+1,83,1,5,copper)}
  ;[ink,brass,copper,ink,brass,walnut].forEach((c,i)=>frame(i,i,96-i*2,96-i*2,c,c))
  for(let i=8;i<91;i+=8) {
    for(const [x,y] of [[i,3],[i,92],[3,i],[92,i]]) stud(x,y)
  }
  // Edge band, hammered metals, four glazes and the bone dice.
  rect(0,98,96,10,walnut)
  for(let x=0;x<96;x+=12) {
    rect(x,100,11,6,ink); rect(x+1,101,9,4,wine); stud(x+5,103)
  }
  for(const y of [98,106]) {rect(0,y,96,1,brass);rect(0,y+1,96,1,copper)}
  const finishes=[
    [0x40202a,walnut,copper],[0x7d3929,copper,brass],[copper,brass,pale],
    [0x591e36,wine,0xed5850],[0x123734,jade,foam],[0x452a60,0x765198,0xc794e7],
    [0xb4784f,0xecc88a,0xffefbb],[0x161225,ink,walnut]
  ]
  finishes.forEach(([a,b,c],i)=>{
    const x=i*12
    rect(x,112,12,12,b); frame(x,112,12,12,c,a); frame(x+1,113,10,10,c,a)
    rect(x+3,115,3,1,c); rect(x+6,120,3,1,a)
  })
  for(let i=1;i<=6;i++) {
    const x=100, y=(i-1)*16
    rect(x,y,16,16,0xffdf9a);frame(x,y,16,16,pale,0xb87743)
    const pip=(u,v)=>{rect(x+u,y+v,3,3,i===1?wine:ink)}
    if(i%2) pip(7,7)
    if(i>=2) {pip(3,3);pip(11,11)}
    if(i>=4) {pip(11,3);pip(3,11)}
    if(i===6) {pip(3,7);pip(11,7)}
  }
  return png(N,N,(x,y)=>image[y*N+x])
}
