// Fire-enamelled plaques. Each sign is fastened at its centre to a post or lintel.
import {readFileSync} from 'node:fs'
import {png} from '../copper_star/pixels.mjs'
import {colors,grain,tone,json,horizontal,loc,save,names,block,direction,tex} from './paint.mjs'
const {lead,depth,teal,light,ochre,rust,brass,gold,gleam,red,umber}=colors
// Hand-set Cyrillic capitals. The leftmost of five dots is the high bit.
const alphabet={
  А:[14,17,17,31,17,17,17],Б:[31,16,16,30,17,17,30],В:[30,17,17,30,17,17,30],
  Г:[31,17,16,16,16,16,16],Д:[7,9,9,9,17,31,17],Е:[31,16,16,30,16,16,31],
  Ж:[21,21,21,14,21,21,21],З:[14,17,1,6,1,17,14],И:[17,17,19,21,25,17,17],
  Й:[17,17,19,21,25,17,17],К:[17,18,20,24,20,18,17],Л:[7,9,9,9,9,9,17],
  М:[17,27,21,21,17,17,17],Н:[17,17,17,31,17,17,17],О:[14,17,17,17,17,17,14],
  П:[31,17,17,17,17,17,17],Р:[30,17,17,30,16,16,16],С:[14,17,16,16,16,17,14],
  Т:[31,21,4,4,4,4,4],У:[17,17,17,15,1,17,14],Ч:[17,17,17,15,1,1,1],
  Щ:[21,21,21,21,21,31,1],Ы:[17,17,17,29,21,21,29],Ь:[16,16,16,30,17,17,30],
  Ю:[18,21,21,29,21,21,18],Я:[15,17,17,15,5,9,17]
}
const boards=JSON.parse(readFileSync(new URL('enamel.json',import.meta.url),'utf8'))
function enamel(text,arrow,hue){
  const marks=new Uint8Array(192*64)
  const mark=(x,y,w,h)=>{
    for(let i=0;i<w;i++)for(let j=0;j<h;j++)marks[x+i+192*(y+j)]=1
  }
  const stride=text.length>9?13:14
  const x0=96+(arrow==='R'?-14:14)-Math.floor((stride*(text.length-1)+11)/2)
  Array.from(text).forEach((letter,k)=>{
    const x=x0+k*stride
    if(letter==='Й'){
      mark(x+1,15,3,3);mark(x+7,15,3,3);mark(x+3,17,5,2)
    }
    alphabet[letter].forEach((row,i)=>{
      for(let j=0;j<5;j++)if(row&(16>>j))mark(x+2*j,21+i*3,3,3)
    })
  })
  const ax=arrow==='R'?164:27
  return (x,y)=>{
    const u=Math.min(x,191-x),v=Math.min(y,63-y)
    const dx=x-ax,dy=y-31,t=Math.abs(dy)
    const tip=arrow==='U'?dy:arrow==='R'?-dx:dx,side=arrow==='U'?Math.abs(dx):t
    const grainy=grain(x,y,9)*13+grain(x>>2,y>>2,16)*10
    let color=tone(hue,12-v*.7+4*Math.cos(x*.17))
    if(u<11||v<11){
      const edge=Math.min(u,v)
      color=[lead,umber,ochre,gleam,brass,brass,rust,lead,ochre,gold,lead][edge]
    }
    if(Math.abs(u+v-31)<2&&u>8&&v>8)color=brass
    if(Math.abs(u-12)+Math.abs(v-12)<5)color=u<12?gleam:ochre
    if(v===13&&u>46&&u<89&&u%10<7)color=ochre
    const c=Math.abs(x-95.5)+Math.abs(v-9)
    if(c<7)color=c<3?light:c<5?teal:brass
    if(Math.abs(dx)+t<18)color=tone(lead,-8)
    if(Math.abs(Math.abs(dx)+t-17)<1.2)color=brass
    if((tip>=-10&&tip<=9&&side<=2)||(side<=9&&Math.abs(tip+9-side)<3))color=dy<0?gleam:gold
    if(marks[192*(y-2)+x-1])color=0x100e19
    if(marks[192*y+x])color=y<28?0xfff9cd:y<38?gleam:0xffcb70
    return tone(color,grainy)
  }
}
function plaque([id,{ru:title,en,arrow,enamel:color}]){
  const key='way_'+id
  save('textures/block/tide/'+key+'.png',png(192,64,enamel(title,arrow,parseInt(color,16))))
  const textures={plate:loc(key),particle:'#plate',timber:'lastcitadel:block/inn/boards0',
    bronze:loc('seam'),stud:loc('lamp')}
  const elements=[]
  function part(from,to,side,front=side,uv=[0,0,16,16]){
    const faces=Object.fromEntries(['north','east','south','west','up','down'].map(d=>[d,
      {texture:'#'+(d==='north'?front:side),uv:d==='north'?uv:[1,3,15,13]}]))
    if(front==='plate')faces.north.neoforge_data={block_light:12,ambient_occlusion:false}
    elements.push({from,to,faces})
  }
  part([-14,1.8,14],[30,14.2,16],'timber')
  part([-14.7,1.25,13.3],[30.7,14.75,14.01],'bronze','plate')
  for(const s of [-1,1]){
    const x=8+s*22.4
    part([x-.57,2.1,13.05],[x+.57,13.9,16],'bronze')
    for(const y of [3.9,12.1])part([x-.42,y-.42,12.65],[x+.42,y+.42,13.07],'stud','stud',[7,7,9,9])
    const a=8+s*10
    part([a-1,1.35,14.3],[a+1,14.65,16.3],'bronze')
  }
  json('models/block/tide/'+key,{parent:'minecraft:block/block',textures,elements,
    display:{gui:{rotation:[20,212,0],translation:[0,0,0],scale:[.33,.33,.33]},
      firstperson_righthand:{rotation:[0,160,0],translation:[0,0,0],scale:[.29,.29,.29]}}})
  names(key,'Enamel sign · '+en,'Указатель · '+title[0]+title.slice(1).toLowerCase()+(id.endsWith('_turn')?' направо':''))
  horizontal(key)
}
// All four letters read north-up. Only the brass points turn, like the needles on the smaller paving stones.
function inlay(key,quarter,letter){
  tex(key,(x,y)=>{
    const a=x-15.5,b=y-15.5
    const [u,v]=[[a,b],[b,-a],[-a,-b],[-b,a]][quarter]
    const d=Math.abs(u),r=Math.hypot(u,v),m=Math.max(d,Math.abs(v))
    const north=letter==='С'
    let c=north?0x782637:depth
    if(r>11)c=umber
    if(r>12)c=teal
    if(r>13)c=lead
    if(m>13)c=m>14?lead:brass
    if(Math.abs(a)+Math.abs(b)>24)c=ochre
    if(Math.abs(a)+Math.abs(b)===27)c=gold
    if(Math.min(Math.abs(a),Math.abs(b))>13)c=lead
    if(d+Math.abs(v+11)<6&&v<=-10)c=u<0?gleam:gold
    if(d<1&&v>9&&v<13)c=brass
    if(letter){
      const row=Math.floor((y-9)/2),col=Math.floor((x-11)/2)
      if(col>=0&&col<5&&row>=0&&row<7&&(alphabet[letter][row]&(16>>col)))c=north?0xfff1b3:light
    }else{
      // A split tail with a small enamel pin below it.
      if(v<5&&d<8&&v>=1.55*d-11&&v<1.55*d-4)c=u<0?gleam:gold
      if(Math.abs(u)+Math.abs(v-5)<3)c=light
    }
    return tone(c,grain(x,y,7)*11)
  })
  json('models/block/tide/'+key,{parent:'minecraft:block/cube_bottom_top',
    textures:{side:loc('walk0'),bottom:loc('walk0'),top:loc(key)}})
}
export function wayfinding(){
  Object.entries(boards).forEach(plaque)
  const compass={}
  direction.forEach((face,i)=>{
    const key='bearing_'+face
    inlay(key,i,'СВЮЗ'[i])
    compass['facing='+face]={model:loc(key)}
  })
  block('bearing',compass,'bearing_north')
  names('bearing','Compass point','Сторона света')
  inlay('trail',0)
  horizontal('trail')
  names('trail','Brass waymark','Латунная стрелка')
}
