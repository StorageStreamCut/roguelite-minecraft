// Quarter-turn repeats of one woven chart. Seven distinct pieces cover the 25 floor cells.
export const pieces = {a:[0,0], b:[1,0], c:[2,0], d:[3,0], e:[1,1], f:[2,1], g:[2,2]}
const knot=[
  '...............',
  '.......x.......',
  '......xox......',
  '.....xo+ox.....',
  '....xo+++ox....',
  '.....xo+ox.....',
  '..xx..xox..xx..',
  '.xoox..x..xoox.',
  'xo++ox.x.xo++ox',
  '.xoox.oxo.xoox.',
  '..xx.ox+xo.xx..',
  '....xoxxxox....',
  '...xo..x..ox...',
  '..xo...o...ox..',
  '..xx..xox..xx..',
  '.....xo+ox.....',
  '......xox......',
  '.......x.......'
]
const cord=0xc16e33, light=0xf5c267, gold=0xe6a13d, umber=0x5d2731, dark=0x311f32,
  wine=0x8e2332, red=0xb53232, teal=0x14625d, jade=0x318478, navy=0x142d40

export function compass(x,y,shadeBy,noise) {
  // Rotate into the north-west quarter. All four edges can meet the runner.
  let u=x,v=y
  while(u>=80 || v>=80) [u,v]=[159-v,u]
  const dx=79.5-u,dy=79.5-v,r=Math.hypot(dx,dy),a=Math.max(dx,dy),b=Math.min(dx,dy)
  const d=Math.min(u,v), q=Math.max(u,v), angle=Math.atan2(dy,dx)
  let c=wine
  if (d<13) {
    c=[dark,umber,cord,gold,dark,teal,teal,navy,navy,teal,teal,cord,dark][d]
    if(d>=5&&d<11){
      const step=Math.abs((q+4)%12-5.5)+Math.abs(7.5-d)
      if(step<=3)c=step<=1?light:gold
    }
    if(d===q || d+1===q)c=cord
  } else {
    if((u+v)%6===1 || (u-v+96)%6===1)c=0x9a2936
    if(d===15&&q<53)c=cord
    if(u+v<52)c=u+v>48?[dark,cord,dark][u+v-49]:umber
    // A little bud in each corner with a brass tendril either side.
    const tip=knot[v-15]?.[u-17]
    if(tip&&tip!=='.')c=({x:cord,o:gold,'+':light})[tip]
    if(q>29&&q<54&&d<39) {
      const curve=19+Math.round(3*Math.sin((q-29)*.32))
      const inner=24+Math.round(4*Math.sin((q-29)*.32))
      if(d===curve||d===inner)c=cord
      if(d===curve+1)c=gold
      const leaf=Math.abs(q-44)+Math.abs(d-22)
      if(leaf<5)c=leaf===4?dark:leaf===3?gold:jade
    }
  }
  // Dial with 32 marked winds and a loop of golden rope.
  if(r<67) {
    const brassMark=Math.abs(Math.sin(angle*16))
    const braid=Math.round(1.7*Math.sin(32*angle))
    c=r>65?dark:r>64?cord:r>63?gold:r>62?dark:r>56?teal:
      r>54.9?dark:r>53?cord:r>51.8?gold:r>50?umber:r>49?dark:navy
    if(r>56&&r<62&&Math.abs(r-(59+braid))<1.2)c=angle*32%(2*Math.PI)>Math.PI?cord:light
    if(r>40&&r<50&&brassMark<.32)c=r>43?gold:cord
    if(r>45&&r<49&&Math.abs(Math.cos(angle*16))<.32)c=jade
    if(r>35&&r<40)c=r>39?cord:r>36?teal:dark
    if(r>29&&r<35&&Math.sin(angle*32)>.25)c=0x1c4d51
    // Diagonal vanes meet below the taller cardinal vanes.
    const diag=(a+b+2.55*(a-b))*.7071
    if(diag<51)c=diag>49?dark:diag>46?cord:dx>dy?teal:jade
    if(diag<42)c=diag>39?light:dx>dy?gold:cord
    const blade=a+3.45*b
    if(blade<65)c=blade>62?dark:blade>59?light:dx>dy?cord:gold
    if(blade<54)c=dx>dy?gold:light
    if(blade<37)c=dx>dy?red:umber
    if(r<17)c=r>15?dark:r>13?gold:r>11?cord:wine
    if(a+1.5*b<11)c=dx>dy?light:gold
    if(r<3.8)c=r<2?light:teal
  }
  // Soft alternating threads, no four-block seam in the middle.
  const thread=(((u+v)%4===0)?5:-2)+noise(u,v,38)*14+noise(u>>1,v>>1,41)*7
  return shadeBy(c,thread)
}
