// Grey Noon. Cylindrical equidistant sky, from the zenith to 10 degrees below the sea.
// World space: longitude 0 = north, positive towards east. No photographic inputs.
import {mkdirSync,writeFileSync} from 'node:fs'
import {dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
import {png} from '../../copper_star/pixels.mjs'
import {grain} from '../../tidewatch/paint.mjs'
const {abs, sin, cos, sqrt, min, max, pow, PI, floor, exp, atan2}=Math
const clip=t=>min(1,max(0,t))
const lerp=(a,b,t)=>a+(b-a)*t
const ease=t=>t*t*(3-2*t)
const step=(a,b,v)=>ease(clip((v-a)/(b-a)))
const rad=a=>a*PI/180
function fog(x,y,s){
  const u=floor(x),v=floor(y), a=ease(x-u),b=ease(y-v)
  return lerp(lerp(grain(u,v,s),grain(u+1,v,s),a),
    lerp(grain(u,v+1,s),grain(u+1,v+1,s),a),b)
}
function fractal(x,y,s,levels=7){
  let sum=0,w=1
  for(let i=0;i<levels;i++){
    sum+=w*fog(x,y,s+i)
    const v=-1.24*x+1.603*y
    x=1.603*x+1.24*y+81
    y=v-37
    w*=.567
  }
  return sum
}
const light=rad(-34), high=rad(35)
const sx=sin(light)*cos(high),sz=cos(light)*cos(high),sy=sin(high)
const hue=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],clip(t)))
const dim=(a,f)=>a.map(v=>v*f)
const rgb=c=>c.reduce((code,v)=>code*256+Math.round(255*clip(v/255)),0)

function weather(az,el){
  const x=sin(az)*cos(el),z=cos(az)*cos(el),y=sin(el)
  const d=sqrt((x-sx)**2+(z-sz)**2+(y-sy)**2)
  const angle=atan2((y-sy),x-sx)
  // Two sheared fronts. Refract the upper shelf with curl from the lower one.
  const scale=1/(max(y,0)*.82+.18)
  const u=(x-.32*z)*scale, v=(.48*x+z)*scale
  const p=fractal(u*1.3+6,v*1.28-2,33,5),q=fractal(u*1.35-7,v*1.37,42,5)
  const a=u*.91+p*.75-q*.24+13,b=v*1.45+q*.69+p*.09-4
  const fold=fractal(a,b,21,8)
  const highWind=fractal(a*.64,b*1.6,64)
  const scud=fractal(u*1.6+fold*.38,v*2.85+p*.36,95)
  const vapour=fractal(u*4+p*.95,v*7+fold*1.6,121,5)
  const holes=step(-.36,.42,highWind*.63+fold*.87+.065*vapour)
  const near=step(-.13,.37,scud*.63+fold*.36+.07*vapour)
  const ice=step(.51,.89,holes)
  let col=hue([93,120,139],[38,54,76],y*.91+.23*highWind)
  col=hue(col,[205,214,209],holes*(.59+.33*exp(-d*d*1.6)))
  const glow=(.53+.47*holes)*exp(-d*d*3.1)
  col=hue(col,[248,237,204],glow*.84)
  const sunEdge=.0805+.0009*sin(angle*11)
  const ring=abs(d-sunEdge)
  col=hue(col,[255,249,217],.7*exp(-ring*18)+.9*exp(-ring*155))
  const disc=step(sunEdge-.004,sunEdge-.010,d)
  const fringe=fractal(x*39,y*45,136,4)
  col=hue(col,hue([43,57,72],[119,128,124],.22+fringe*.10+.4*step(.048,.089,d)),disc*.95)
  // Through a break in the overcast, light touches the lower lip of a moving bank.
  const veil=clip(near*.94+.12*ice+.08*scud+.045*vapour)
  const rim=step(.12,.72,near)*(1-step(.60,.94,near))
  const lead=hue([30,42,58],[112,129,137],.64-scud*.92+vapour*.16-.25*y)
  const gleam=clip(.94*rim*(glow+.23)+.1*ice+.1*glow)
  col=hue(col,hue(lead,[221,224,209],gleam),veil*(.45+.55*step(.10,.24,d)))
  col=dim(col,1+.065*vapour+.055*fold)
  const flat=1-step(.0,.32,y+highWind*.09)
  col=hue(col,[146,158,162],flat*.87)
  return rgb(hue(col,[138,151,157],1-step(-.02,.08,y)))
}
const file=process.argv[2]||fileURLToPath(new URL('./pack/assets/lastcitadel/textures/environment/knell_overcast.png',import.meta.url))
const w=2592,h=720
mkdirSync(dirname(file),{recursive:true})
writeFileSync(file,png(w,h,(x,y)=>weather(rad(360*((x+.5)/w-.5)),rad(90-100*(y+.5)/h))))
