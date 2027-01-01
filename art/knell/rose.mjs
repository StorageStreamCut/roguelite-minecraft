// The glassworkers' rose. One 224px drawing, read across the joints in the seven by seven window.
// The two rows of lead around the dark sun stay continuous even where the glass is gone.
import {tone,grain as noise,mod} from '../tidewatch/paint.mjs'
import {mix} from '../tidewatch/finishes/tiles.mjs'
const {abs,PI,hypot,sin,cos,min,round,floor,atan2}=Math
const lead=0x141322, pewter=0x50495a, dim=0x201e34, jade=0x287789, opal=0xadfff2
const jasper=0x861e40, ruby=0xf36467, silver=0xdde8db, brass=0xcb8a5f, dusk=0x3e3761
function lattice(x,y,width){
  const u=mod(x+y*.58,width),v=mod(x-y*.58,width)
  return min(u,v,width-u,width-v)
}
function pane(x,y,ink,bright,dist,grit){
  const seam=lattice(x,y,10)
  if (seam<.62) return pewter
  const p=noise(floor((x+y*.58)/10),floor((x-y*.58)/10))
  return tone(mix(ink,bright,dist+p*.61),grit*.6+3*sin(.3*y)+6*cos(.7*x-.42*y))
}
function light(x,y,r,theta,grit){
  const i=round(theta*6/PI),a=theta-i*PI/6
  const h=r*cos(a),u=r*sin(a),d=abs(u),t=abs(a)
  if(r>107){
    const c=hypot(abs(x)-92,abs(y)-92)
    if(c<10) return c<3?opal:c<6?jade:lead
    if(abs(c-15)<1.9||abs(abs(x)-abs(y))<1.6)return brass
    return lattice(x,y,14)<1.6?lead:dim
  }
  if(r>104)return pewter
  if(r>102)return lead
  if(r>99)return brass
  if(r>97)return lead
  if(r>90){
    const m=cos(theta*60)
    if(m<-.68)return lead
    return m>.24?mix(ruby,jasper,(r-90)/7):brass
  }
  if(r>88)return lead
  if(r>86)return silver
  if(r>84)return lead
  if (r<30) {
    // The light leaks through the lead at the instant of eclipse.
    const delta=hypot(x-4,y+4)
    if(r>27.5)return lead
    if(r>25)return brass
    if(delta<22)return delta>20?jasper:mix(lead,dim,.4+cos(theta*8)*r/52)
    return mix(0xff9390,0xfffcde,(delta-19)*.13)
  }
  if(r<35)return r<32?jade:r<34?opal:lead
  // A lancet built from two compass arcs and a pointed heel.
  const radius=hypot(d+12,h-57)
  const edge=min(27-radius,(h-33)*.64-d)
  if(edge<0) {
    const bead=hypot(u-(u<0?-1:1)*19,h-72)
    if(bead<7)return bead<3?opal:bead<5?jade:lead
    if(t>PI/12-.025)return lead
    if(edge>-2)return lead
    return lattice(x,y,8)<.85?lead:mix(dusk,0x765280,.62*cos(theta*24))
  }
  if(edge<1.7)return brass
  if(edge<3.6)return lead
  const core=hypot(u,h-59)
  if(core<7.7) {
    if(core>6.1)return lead
    const star=4.2+1.6*cos(4*atan2(u,h-59))
    return core<star?silver:brass
  }
  if(d<1.1||abs(h-59)<1.1)return lead
  const v=1-abs(h-59)/21
  return i%2===0?pane(u,h,jade,opal,v*.83,grit):pane(u,h,jasper,ruby,v*.82,grit)
}
export function rose(i,j){
  const x=i-111.5,y=j-111.5
  const grit=noise(i,j)*18+noise(i>>2,j>>2)*13+noise(i>>3,j>>3,6)*12
  const c=light(x,y,hypot(x,y),atan2(x,-y),grit)
  return tone(c,grit*.52)
}
