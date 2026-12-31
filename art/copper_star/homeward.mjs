// Homeward. A ten-tile frieze above the hearth, viewed from the north.
// Paint across the joints first so that the rigging and the waterline meet.
export function homeward(shadeBy, noise) {
  const width=160, height=64, image=new Uint32Array(width*height)
  const ink=0x1b1929, night=0x242439, claret=0x752536, red=0xc23a2d,
    amber=0xffac41, flame=0xffdd78, ivory=0xfff0b0, brass=0xb65c29,
    blue=0x244056, wave=0x247477, whitecap=0x98c9ad, deep=0x163146
  function dot(x,y,c) {
    if (x>=0 && y>=0 && x<width && y<height) image[x+y*width]=c
  }
  function line(x,y,endX,endY,c) {
    const n=Math.max(Math.abs(endX-x), Math.abs(endY-y))
    if (n===0) return dot(x,y,c)
    for (let i=0;i<=n;i++) dot(Math.round(x+(endX-x)*i/n),Math.round(y+(endY-y)*i/n),c)
  }
  function box(x,y,w,h,c) {
    for(let i=y; i<y+h; i++) line(x,i,x+w-1,i,c)
  }
  function polygon(c,...points) {
    const ys=points.map(p=>p[1])
    for(let y=Math.min(...ys);y<=Math.max(...ys);y++){
      const crossings=[]
      let [ax,ay]=points.at(-1)
      for (const [bx,by] of points) {
        if ((ay<=y && by>y)||(by<=y && ay>y))
          crossings.push(ax+(y-ay)*(bx-ax)/(by-ay))
        ax=bx;ay=by
      }
      crossings.sort((a,b)=>a-b)
      for (let i=0;i<crossings.length;i+=2)
        for(let x=Math.ceil(crossings[i]); x<crossings[i+1];x++) dot(x,y,c)
    }
  }
  function star(x,y,r,c) {
    for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++) {
      const [a,b]=[Math.abs(dx),Math.abs(dy)]
      if(Math.max(a,b)+2.5*Math.min(a,b)<=r) dot(x+dx,y+dy,c)
    }
  }

  // The sky is fired in five bands with a halo rubbed through the blue glaze.
  const sky=[0x142136,0x1f384e,0x26556c,0x427782,0x94947b,0xdb8356,0xffac5c,0xffcb74]
  for(let y=0;y<40;y++)for(let x=0;x<width;x++) {
    const radius=Math.hypot(x-78,y-17)
    const v=y+1.15*Math.sin(x/11)+noise(x>>1,y,8)
    let c=sky[v<9?0:v<15?1:v<20?2:v<25?3:v<29?4:v<32?5:v<36?6:7]
    if(radius<13)c=radius<8?0xcd6433:radius<10?0x9d503c:0x754442
    dot(x,y,c)
  }
  for(const [x,y,w,c] of [
    [6,17,14,0x738a87],[37,25,25,0xfab262],[43,24,7,0xdec080],
    [47,18,16,0x83a59c],[53,17,5,0xa0b297],[89,22,25,0xe3aa71],[92,23,11,0xfab45d],
    [126,19,17,0x95ac99],[141,23,13,0xeda565],[60,30,34,0xffcf78],[64,29,6,0xe5914b]
  ]) box(x,y,w,1,c)
  for(const [x,y,r] of [[11,10,1],[19,12,0],[39,8,1],[46,13,2],[60,9,0],[66,15,0],
    [89,8,0],[98,12,1],[137,11,2],[146,15,0],[148,8,1],[51,21,0]])star(x,y,r,ivory)
  for(const s of [-1,1]) {
    line(78+s*5,17,78+s*21,17,amber)
    line(78+s*2,15,78+s*8,9,flame)
    line(78+s*2,19,78+s*8,25,flame)
  }
  star(78,17,14,brass);star(78,17,12,amber);star(78,17,8,ivory)
  star(78,17,3,flame);dot(78,17,ivory)
  line(78,29,78,36,ivory)
  // Distant headlands.
  polygon(0x865058,[0,35],[35,28],[47,34],[54,31],[63,36],[72,38],
    [93,34],[103,36],[130,30],[139,34],[151,27],[159,29],[159,40],[0,40])
  polygon(blue,[0,22],[12,24],[34,35],[42,34],[55,38],[69,40],[0,42])
  polygon(deep,[125,38],[136,35],[144,36],[154,31],[159,29],[159,43],[127,42])

  // The tower at the entrance to the strait, high keep, and harbour windows.
  for(const [x,y,w,h] of [[7,28,8,11],[16,23,9,14],[26,15,11,22],[38,27,6,12],[48,32,5,7]]){
    box(x,y,w,h,night);box(x+w-3,y,3,h,0x7e4250)
    box(x-1,y,w+2,2,ink);box(x+w-3,y,4,1,brass)
    const peak=x+Math.floor(w/2)
    polygon(ink,[x-1,y],[peak,y-w],[x+w+2,y])
    polygon(0x934135,[peak,y-w+2],[x+w+1,y],[peak+2,y])
    line(peak,y-w,peak,y-w-2,ink)
    dot(peak,y-w-2,flame)
    for(let j=3;j<h-1;j+=5){
      box(x+2,y+j,1,2,j===8?amber:flame)
      if(w>6)box(x+w-3,y+j,1,2,amber)
    }
  }
  box(6,35,38,5,blue)
  for(let x=6;x<44;x+=4) box(x,34,2,3,deep)
  for(const [x,y] of [[10,32],[17,33],[24,31],[32,33],[42,35],[53,36]]) {
    box(x,y,6,5,0x9c5343)
    polygon(ink,[x-1,y],[x+2,y-3],[x+7,y])
    box(x+2,y+1,2,2,flame)
  }
  polygon(ink,[0,34],[13,36],[16,38],[33,37],[59,39],[62,42],[39,42],[20,44],[0,45])

  // Broken reflections and whitecaps below the headlands.
  for(let y=39;y<64;y++)for(let x=0;x<160;x++) {
    if(y<42 && x<54-y%3*3)continue
    if(y<41 && x>128+y%3)continue
    const u=noise(x>>2,y,42)
    let c=u<-.27?deep:u>.29?0x327b7e:0x1b5666
    const dx=Math.abs(x-78-4*Math.sin(y*3.55))
    if(dx<(y-33)*(.27+noise(x>>1,y,3)*.65))c=u<-.17?brass:u>.2?ivory:amber
    if((x===20||x===29||x===42)&&y<50&&y%3!==0)c=0xe78839
    dot(x,y,c)
  }
  for(const [x,y,w] of [[7,45,11],[20,50,12],[33,45,15],[40,56,15],[48,49,13],[60,42,6],
    [84,52,15],[94,48,13],[117,55,18],[130,49,12],[141,44,12],[138,57,9]]) {
    line(x,y,x+2,y-1,wave);line(x+2,y-1,x+w-5,y-1,whitecap)
    line(x+w-4,y,x+w,y,wave);line(x+w-2,y+1,x+w+3,y+1,deep)
  }
  // Hull, ratlines and the two sails. Leave a strip of sky between pennant and yard.
  line(88,36,105,42,ink);line(89,36,100,36,ink)
  line(92,36,112,16,night);line(112,16,133,40,ink)
  box(111,11,2,30,ink);box(112,16,1,24,brass)
  box(126,21,1,20,ink);line(126,22,139,39,night)
  polygon(claret,[112,10],[106,9],[99,12],[104,12],[102,14],[112,12])
  line(99,12,106,9,red);line(107,9,111,10,red)
  polygon(0xb96537,[91,35],[107,21],[100,34])
  polygon(flame,[93,34],[106,22],[99,33])
  polygon(ink,[102,17],[123,16],[118,24],[119,31],[122,36],[111,34],[99,38],[97,32],[98,25])
  polygon(red,[103,18],[121,17],[117,24],[118,32],[120,35],[111,33],[100,36],[98,31],[99,25])
  polygon(amber,[103,18],[108,18],[104,23],[102,31],[103,35],[100,36],[98,31],[100,24])
  polygon(0x94222f,[118,19],[116,25],[116,30],[119,35],[114,33],[113,30],[113,24])
  star(109,26,6,flame);star(109,26,3,ivory)
  line(100,17,124,16,night);line(102,18,119,17,flame)
  polygon(ink,[124,22],[134,22],[131,30],[134,36],[125,34],[121,36],[120,29])
  polygon(0xeea041,[125,23],[133,23],[130,30],[132,35],[125,33],[122,35],[121,29])
  polygon(flame,[125,23],[129,23],[125,28],[125,33],[122,34],[121,29])
  line(123,21,136,21,night)
  polygon(ink,[92,37],[101,39],[119,39],[132,36],[128,43],[123,46],[102,46],[97,44])
  line(93,38,105,40,brass);line(105,40,120,40,brass);line(120,40,131,37,amber)
  box(103,42,19,2,0x773032)
  for(let x=101;x<=126;x+=4)box(x,42,2,1,flame)
  line(99,46,125,46,whitecap);line(111,48,122,48,ink)
  for(const [x,y] of [[54,26],[59,23],[88,28],[141,28]]) {
    line(x-2,y-1,x,y+1,night);line(x,y+1,x+2,y,night)
  }

  // Fired copper frame and tiny chips in the glaze. One fine joint per tile.
  for(let y=0;y<height;y++)for(let x=0;x<width;x++) {
    const u=Math.min(x,width-1-x),v=Math.min(y,height-1-y),d=Math.min(u,v)
    let c=image[x+y*width]
    if(d<5)c=[ink,brass,amber,ink,blue][d]
    if(d>=3 && u+v<16)c=u+v===15?amber:u+v===14?brass:night
    if(Math.abs(u-6)+Math.abs(v-6)<3)c=u===6&&v===6?ivory:amber
    const edge=(x%32===0||y%32===0)?-23:(x%32===31||y%32===31)?9:0
    dot(x,y,shadeBy(c,noise(x,y,87)*12+noise(x>>1,y>>1,6)*8+edge))
  }
  return (x,y)=>image[x+y*width]
}
