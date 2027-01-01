// The last toll. Screen coordinates across seven by seven stone inlays.
// The split crosses the bronze hoop, the minute track and both enamel plates.
import {tone,grain as noise,mod} from '../tidewatch/paint.mjs'
import {mix} from '../tidewatch/finishes/tiles.mjs'
const {abs,PI,hypot,sin,cos,min,round,floor,atan2}=Math
const black=0x100f19,dark=0x18202c,blue=0x1e3640,plate=0x396163,bronze=0x916d51
const ivory=0xf2e5b7,tarnish=0x648f85,edge=0xd2a46d,light=0xbfefe1
const runes=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']
function numeral(str,x,y){
  if(abs(y)>9)return false
  let left=-[...str].reduce((w,c)=>w+(c==='I'?6:12),0)/2
  for(const ch of str){
    const w=ch==='I'?6:12,u=abs(x-left-w/2)
    if(u<=w/2){
      if(abs(y)>7&&u<=w/2-.2)return true
      if(ch==='I'&&u<1.6)return true
      if(ch==='V'&&abs(u-(9-y)*.254)<1.36)return true
      if(ch==='X'&&abs(u-abs(y)*.51)<1.32)return true
    }
    left+=w
  }
  return false
}
function hand(a,x,y,end){
  const u=abs(x*cos(a)+y*sin(a)),v=x*sin(a)-y*cos(a)
  if(v<-21||v>end)return
  const w=v<0?6-abs(v+14)*.39:v>end-19?6-abs(v-end+11)*.53:2.9
  if(u<w+1.9)return u>w?black:(u<1||v>end-16)?ivory:edge
}
function face(x,y,a,r){
  const h=round(a*6/PI)
  const t=a-h*PI/6
  const sector=r*sin(t),radius=r*cos(t)
  const bolt=hypot(sector,radius-102)
  if(r>109){
    if(abs(x)+abs(y)>201)return black
    if(abs(abs(x)-abs(y))<2.1)return bronze
    const l=hypot(abs(x)-96,abs(y)-96)
    return l<4?edge:l<9?plate:l<12?bronze:dark
  }
  if(bolt<3.7)return bolt<1.7?ivory:bronze
  if(r>106)return black
  if(r>103)return bronze
  if(r>99)return plate
  if(r>97.3)return edge
  if(r>95)return black
  if(r>88.5){
    if(abs(sin(a*30))<.32||abs(sector)<2)return abs(sector)<2?ivory:tarnish
    return dark
  }
  if(r>87)return edge
  if(r>66){
    if(numeral(runes[mod(h,12)],sector,radius-76.5))return ivory
    return abs(abs(t)-PI/12)<.014?bronze:dark
  }
  if(r>64)return edge
  if(r>62)return black
  if(r>58&&cos(a*48)>.05)return bronze
  if(r>56)return dark
  if(r>54)return edge
  const rose=cos(a*8),inner=cos(a*16)
  if(abs(r-34-rose*14)<1.4)return light
  if(abs(r-37-rose*14)<1.8)return black
  if(abs(r-30+rose*12)<1.2)return bronze
  if(r<27+inner*8)return mix(plate,edge,.24+inner*.5)
  if(r<34+rose*14)return blue
  return mix(blue,tarnish,.23+.23*cos(a*24))
}
const split=[[0,69],[25,77],[41,76],[58,92],[76,84],[97,103],[111,101],[146,133],[162,127],[190,143],[197,157],[224,164]]
function crack(y){
  for(let i=1;i<split.length;i++){
    const [p,q]=split[i-1],[u,v]=split[i]
    if(y<u)return q+(v-q)*(y-p)/(u-p)+noise(y>>1,1)*2
  }
}
export function clock(i,j){
  const dx=i-crack(j)
  const x=i-111.5,y=j-111.5+(dx<0?2:0)
  const a=atan2(x,-y),r=hypot(x,y)
  const grain=19*noise(i,j)+11*noise(i>>2,j>>2)+7*noise(i>>3,j>>3)
  let c=face(x,y,a,r)
  const d=abs(dx+noise(i,j,5)*2)
  if(d<5)c=d<1.4?0xd9cfff:d<2.8?0x8661bc:black
  c=hand(-PI*.31,x,y,59)??hand(PI*.40,x,y,84)??c
  if(r<10)c=r>8?black:r>5?edge:r>3?plate:light
  return tone(c,grain+.074*(-x-y))
}
