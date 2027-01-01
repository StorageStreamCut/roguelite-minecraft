// Two private workshop pieces. Gold on blue, deliberately cooler than the western garrison.
import {box,exportModel} from './carvings.mjs'
function dress(){
  box('oak',8,1,8,11,2,2.4)
  box('oak',8,1.1,8,2.4,2.1,11)
  for(const s of [-1,1]){
    box('brass',8+s*4.8,1,8,.95,2.11,2.7)
    box('brass',8,1,8+s*4.8,2.7,2.21,.95)
  }
  box('leather',8,9,8,2.1,16,2.1)
  box('brass',8,2.46,8,3.54,.9,3.54)
  // Layered bell skirt. The double hem is cut on the bias.
  for(const [w,h,y,d,mat] of [[11.7,1,5,9.5,'gold'],[11.85,.56,5.75,9.65,'silk'],
      [11.55,2.6,7.2,9.3,'emerald'],[10.34,2,9.48,8.85,'silk'],[9.6,2.6,11.54,8.35,'silk'],
      [8.52,2.75,14.18,7.32,'silk'],[7.24,2.4,16.54,6.45,'silk']]){
    box(mat,8,y,8,w,h,d)
    box(mat,8,y+.014,8,w*.756,h*.99,d*.91,'y',45)
  }
  for(const s of [-1,1]){
    box('emerald',8+3.46*s,10.48,3.79,1.6,10.94,1.12,'z',s*22.5)
    box('gold',8+2.49*s,10.7,3.14,.36,10.9,.38,'z',s*22.5)
    box('gold',8+s*4.22,7,2.92,.98,.98,.28,'z',45)
    box('gold',8+s*1.25,8,3.1,.86,.86,.23,'z',45)
    box('brass',8+s*4.97,15.92,8,.55,2.74,2.8,'z',22.5*s)
  }
  // Velvet bodice, crossed lapels and pearls on the front seam.
  box('emerald',8,20.23,8,7.73,6.88,6.24)
  box('silk',8,22.64,8,9.98,3.43,6.75)
  box('ivory',8,23.28,7.8,4.35,3.34,6.67)
  box('leather',8,16.9,8,8.25,1.9,6.94)
  box('brass',8,16.9,4.18,2.45,2.45,.78,'z',45)
  box('gem',8,16.9,3.69,1.42,1.42,.51,'z',45)
  for(const y of [18.5,19.5,20.5,21.5,22.5])box('gold',8,y,4.18,.54,.54,.64,'z',45)
  for(const s of [-1,1]){
    box('emerald',8+s*2.35,22.5,4.4,2.13,7.4,1.4,'z',-s*22.5)
    box('gold',8+s*1.39,22.7,3.57,.44,6.96,.29,'z',-s*22.5)
    box('silk',8+5.73*s,21.35,8,3.54,6.58,5.54,'z',22.5*s)
    box('emerald',8+5.62*s,23.39,8,4.39,3.45,6.26,'z',22.5*s)
    box('gold',8+6.11*s,22.12,8,4.51,.59,6.35,'z',22.5*s)
    box('gold',8+6.98*s,18.48,8,3.7,.74,5.75,'z',22.5*s)
    box('ivory',8+7.28*s,17.74,8,3.45,1.2,5.45,'z',22.5*s)
  }
  box('ivory',8,25.15,8,4.24,2.18,4.37)
  box('gold',8,25.94,8,4.65,.55,4.75)
  box('oak',8,27.28,8,2.44,2.65,2.55)
  box('brass',8,28.44,8,3.32,.68,3.32)
  box('gold',8,29.18,8,1.6,1.6,1.6,'y',45)
  exportModel('dress','Tide-blue gown','Наряд прилива')
}
function sphere(){
  const ring=(r,axis,mat,w)=>{
    for(let i=0;i<16;i++){
      const a=i*Math.PI/8,h=8+Math.cos(a)*r,y=19.5+Math.sin(a)*r
      const angle=[0,22.5,45,-22.5,0,22.5,45,-22.5][i%8]
      const l=2*r*Math.tan(Math.PI/16)+.09
      const swap=[3,4,5].includes(i%8)
      const u=swap?l:w,v=swap?w:l,k=i%2===0?'gold':mat
      if(axis==='z')box(k,h,y,8,u,v,w,'z',angle)
      if(axis==='x')box(k,8,y,h,w,v,u,'x',-angle)
      if(axis==='y')box(k,h,19.5,y-11.5,u,w,v,'y',-angle)
    }
  }
  for(const [w,h,y,mat] of [[15.2,1.58,.79,'iron'],[13.56,.7,1.91,'brass'],[10.12,.54,2.53,'gold'],
        [9.56,1.84,3.74,'ink'],[6.1,2.1,5.62,'brass'],[7.5,.75,6.98,'gold'],[4.2,2.78,8.69,'iron']]){
    box(mat,8,y,8,w,h,w)
    box(mat,8,y+.004,8,w*.79,h*.972,w*.79,'y',45)
  }
  for(const s of [-1,1]){
    box('brass',8+7.24*s,9.5,8,1.32,14.63,1.36,'z',s*-22.5)
    box('gold',8+9.85*s,16.78,8,2,2,2,'z',45)
    box('gold',8+10.14*s,18.41,8,.76,3.13,.77)
    box('gold',8+10.11*s,19.5,8,1.32,1.34,1.45)
    box('brass',8+5.33*s,3.47,8,2.53,2.35,2.53,'y',45)
    box('gold',8+9.15*s,19.5,8,2.53,.61,.61)
  }
  ring(9.14,'z','brass',.8)
  ring(7.7,'x','steel',.68)
  ring(6.26,'y','emerald',.73)
  box('gold',8,19.5,8,.47,21.57,.47)
  box('gold',8,19.5,8,16.34,.46,.46,'z',22.5)
  box('emerald',8,19.5,8,5.21,5.21,5.21,'z',45)
  box('gem',8,19.5,8,4.62,4.62,5.65,'z',45)
  box('ivory',8,19.5,8,1.4,1.4,6.07,'z',45)
  box('gem',8,30.43,8,2.11,2.11,1.4,'z',45)
  box('crest',1.22,16.63,8,2.04,2.04,2.04,'y',45)
  box('gold',1.22,16.63,8,2.54,.48,2.54,'z',22.5)
  box('ivory',11.84,19.5,3.19,1.52,1.52,1.52,'y',45)
  exportModel('orrery','Keeper’s armillary','Сфера Хранителя')
}
export function arts(){dress();sphere()}
