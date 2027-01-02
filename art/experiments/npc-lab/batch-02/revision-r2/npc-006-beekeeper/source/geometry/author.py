"""Ada R2 protective A-line layers, wide rolled mesh hood, hand-driven bellows.
D axes 16 u/block +Y up, north -Z. Rest mesh N/B isolated from canonical branch."""
from pathlib import Path
import math,json
from scipy.spatial.transform import Rotation as RR
from numpy import array
D=Path(__file__).parent.resolve()
orig=json.loads((D/'base-shape.json').read_text()); N=orig['N']; B=orig['B']; old={k:tuple(v['p']) for k,v in N.items()}
def v(v):return [round(float(x),5) for x in v]
def put(k,p):N[k]['p']=list(p)
def add(b,n,c,s,m,r=(0,0,0),sp=None):B.append(dict(n=n,b=b,c=v(c),s=v(s),m=m,r=v(r),sp=sp))
def remake(n,c,s,r=None,m=None,sp=None):
 b=next(q for q in B if q['n']==n);b['c']=v(c);b['s']=v(s)
 if r is not None:b['r']=v(r)
 if m is not None:b['m']=m
 if sp is not None:b['sp']=sp
def edge(panel,n,w_extra,h,depth,side=1,raise_by=.10,m='edge',sp='binding'):
 p=next(x for x in B if x['n']==panel);w,H,d=p['s'];normal=side*(d/2-depth*.25)
 c=array(p['c'])+RR.from_euler('xyz',p['r'],degrees=True).apply([0,-H/2+raise_by,normal]);add(p['b'],n,c,(w+w_extra,h,depth),m,p['r'],sp)
def omit(*ns):B[:]=[b for b in B if b['n'] not in ns]
# Add real hip and independent right thumb. Existing children preserved otherwise.
N['pelvis']={'parent':'root','p':[0,12.55,0]};N['torso']['parent']='pelvis';put('torso',(0,12.78,0));put('head',(0,22.85,0));put('headwear',(0,28.25,0));put('belt',(0,13.85,0));put('back',(0,18.75,2.4))
for sign,sid in ((-1,'r'),(1,'l')):
 N['thigh_'+sid]['parent']='pelvis'
 for k,x,y,z in [('thigh',2.32,12.55,0),('shin',2.32,6.70,0),('shoe',2.32,1.35,0),('upper',5.10,21.3,0),('lower',5.10,16.65,0),('grip',5.10,11.8,-.22)]:put(k+'_'+sid,(sign*x,y,z))
put('smoker',N['grip_r']['p']);put('comb_frame',N['grip_l']['p']);put('bellows',(-5.35,8.40,.32));N['pump_thumb']={'parent':'grip_r','p':[-4.90,12.15,1.05]}
# Topological order for common rig loader.
N={'root':N['root'],'pelvis':N['pelvis'],**{k:x for k,x in N.items() if k not in ('root','pelvis')}}
sc={'torso':(1.055,1.10,1.17),'head':(1.054,1.035,1.035),'headwear':(1.1,1,1.10),'belt':(1.17,1,1.18),'back':(1.20,1.10,1.10),'comb_frame':(1,1,1),'smoker':(1,1,1),'bellows':(1,1,1)}
for side in ('r','l'):
 sc.update({'thigh_'+side:(1.2,5.85/5.7,1.19),'shin_'+side:(1.0,5.35/5.3,1.03),'shoe_'+side:(1,1,1),'upper_'+side:(1.03,4.65/4.35,1.06),'lower_'+side:(1.07,4.85/4.15,1.06)})
for b in B:
 k=b['b']; f=sc.get(k,(1,1,1));b['c']=v([N[k]['p'][i]+(b['c'][i]-old[k][i])*f[i] for i in range(3)]);b['s']=v([a*c for a,c in zip(b['s'],f)])
# Pear-shaped A-line quilted jacket: upper narrow padded chest, broad low hip. Side pieces
# diverge downwards and front is one fitted cloth, not chestplate. Thick wax overlay/collar.
remake('quilted_aubergine_jack',(0,18.06,.08),(7.81,8.75,4.77),sp='quilt_jack')
add('torso','quilt flared lower jacket',(0,14.89,.12),(9.05,3.54,5.27),'quilt',(0,0,0),'quilt_hem')
remake('waxed_shoulder_yoke',(0,20.86,.11),(8.11,2.84,4.98),sp='wax_yoke')
for sign,side in ((-1,'r'),(1,'l')):
 add('torso','wax yoke folded shoulder '+side,(sign*2.59,21.42,.09),(3.80,1.93,5.19),'wax',(0,0,-sign*6),'wax_yoke')
 add('torso','flared wax side '+side,(sign*4.05,15.92,.08),(1.39,4.79,4.97),'wax',(0,0,sign*12),'wax_gore')
 add('torso','gore folded hem '+side,(sign*4.38,13.92,.13),(1.27,.66,5.22),'edge',(0,0,sign*12),'binding')
remake('linen_collar_under_veil',(0,22.13,.0),(5.92,1.66,4.65),sp='collar')
remake('storm_collar_left',(1.73,21.47,-2.14),(3.13,1.34,1.27),(7,0,-11),sp='collar')
remake('storm_collar_right',(-1.78,21.58,-2.09),(3.21,1.22,1.31),(7,0,12),sp='collar')
add('torso','storm collar turned nape',(0,21.76,2.17),(6.30,.88,1.13),'wax',(-8,0,0),'collar')
remake('placket_waxed_tape',(-.50,17.92,-2.55),(.78,6.38,.36),(0,0,-3),sp='seam')
remake('wax_stair_badge',(2.15,19.24,-2.60),(1.48,1.42,.29),sp='badge')
remake('badge_tab',(2.18,18.35,-2.61),(.89,.43,.27))
for sign,side in ((-1,'right'),(1,'left')):
 remake('coat_facing_'+side,(sign*3.47,17.23,-2.36),(.48,4.81,.49),(0,0,sign*7),sp='binding')
for i in range(3):
 y=15.81+i*1.72;remake('horn_toggle_'+str(i),(-.32,y,-2.72),(1.22,.42,.33),(0,0,-6),sp='toggle');remake('loop_'+str(i),(.30,y-.02,-2.79),(.47,.27,.39),sp='toggle')
# Padded hip waist and belt, scraper pouch genuine depth and foldover pocket.
remake('split_belt',(0,14.00,.08),(8.89,1.11,5.43),sp='belt')
remake('buckle_aged_brass',(.76,14.01,-2.78),(1.19,.90,.30),sp='buckle')
remake('buckle_eye',(.76,14.04,-2.96),(.63,.42,.13))
remake('linen_hive_tool_pocket',(3.24,13.34,-1.34),(2.02,2.55,1.75),(0,-7,-6),'wool','pocket')
remake('hive_scraper_handle',(3.29,14.89,-1.75),(.39,1.58,.48),(0,0,-9),sp='tool')
add('belt','pocket waxed gusset',(4.06,13.38,-1.38),(.42,2.17,1.62),'wax',(0,-7,-6),'pocket')
add('belt','hive pocket turned lip',(3.33,14.49,-1.40),(2.17,.49,1.92),'edge',(0,-7,-6),'binding')
remake('wax_rag',(-3.17,12.77,-2.46),(1.67,2.75,.65),(-4,-9,11),sp='rag')
add('belt','wax rag folded overhang',(-3.43,13.61,-2.97),(1.02,1.18,.39),'linen',(0,-5,9),'rag')
# Eliminate the real gap between broad torso jacket hem and independently moving skirt.
# This inset gusset is only a seam continuity volume, not an additional exterior panel.
add('pelvis','hip jacket inner gusset',(0,12.86,.18),(8.58,2.38,4.62),'quilt',(0,0,0),'quilt_gusset')
# The skirts are independently articulated hip folds, with rear side gores and real broad hips.
for sign,side in ((-1,'r'),(1,'l')):
 x=sign*2.32;th='thigh_'+side;sh='shin_'+side;arm='upper_'+side;low='lower_'+side;g='grip_'+side
 remake('breeches_'+side,(x,9.49,.03),(4.00,6.12,3.98),sp='wool')
 remake('coat_skirt_'+side,(x+sign*.12,11.2,.35),(4.53,3.28,5.08),(0,0,0),sp='quilt_skirt')
 remake('side_gore_'+side,(sign*4.64,11.19,.33),(.81,3.16,4.78),(0,0,sign*3),sp='wax_gore')
 remake('front_skirt_panel_'+side,(x+sign*.17,11.10,-2.39),(4.2,3.05,.60),(-2,sign*2,sign*3),sp='wax_skirt')
 # Lower seam aligned with rotated panel exactly; avoid prior R2 cloth flicker.
 p=next(b for b in B if b['n']=='front_skirt_panel_'+side);w,h,d=p['s'];c=array(p['c'])+RR.from_euler('xyz',p['r'],degrees=True).apply([0,-h/2+.11,-(d/2-.08)])
 remake('skirt_binding_'+side,c,(w+.02,.37,.38),p['r'],sp='binding')
 add(th,'rear turned skirt '+side,(x+sign*.18,10.96,2.48),(4.04,3.57,.62),'wax',(-4,sign*2,-sign*2),'wax_skirt')
 edge('rear turned skirt '+side,'rear hem binding '+side,.02,.37,.37,1,.10,'edge','binding')
 # Knit gusset into knee overlap, protect wraps without adding bulk calf armor.
 remake('legging_'+side,(x,4.66,0),(3.31,5.61,3.11),sp='wool')
 for j in range(3):remake('wrapped_gaiter_'+str(j)+'_'+side,(x,2.95+j*.92,-.03),(3.39,1.13,3.27),(0,0,sign*(-1 if j%2 else 1)*7),sp='wrap')
 add(sh,'gaiter tied top '+side,(x+sign*.72,5.13,.44),(.59,.62,1.25),'wrap',(0,sign*3,sign*7),'wrap_knot')
 # Existing tread sole and heel points remain; additional little flap on boot collar.
 add('shoe_'+side,'boot toe repair '+side,(x-.09,1.02,-2.06),(2.89,.53,.73),'boot',(0,0,sign*3),'boot')
 add('shoe_'+side,'boot tongue '+side,(x,2.01,-.72),(2.51,.51,.95),'leather',(0,0,sign*2),'boot')
 # Shoulder load and elbows under linen cuffs, padded forearm sleeve meets glove anatomically.
 remake('sleeve_'+side,(sign*5.10,19.11,.04),(2.92,4.66,3.28),sp='quilt_sleeve')
 remake('wax_shoulder_cap_'+side,(sign*5.10,21.02,.08),(3.21,1.89,3.91),(0,0,sign*5),sp='wax_yoke')
 remake('shoulder_cap_binding_'+side,(sign*5.13,20.27,.11),(3.24,.39,3.92),(0,0,sign*5),sp='binding')
 remake('waxed_sleeve_'+side,(sign*5.10,15.45,.02),(2.62,3.68,2.73),sp='wax_sleeve')
 remake('sleeve_binding_'+side,(sign*5.10,15.97,.02),(2.73,.46,2.84),sp='binding')
 remake('buff_gauntlet_'+side,(sign*5.10,13.30,-.11),(2.59,2.94,2.79),sp='glove')
 add(low,'gauntlet cuff roll '+side,(sign*5.10,14.66,-.02),(2.87,.55,2.93),'linen',(0,0,sign*3),'cuff')
 add(low,'gauntlet cuff seam '+side,(sign*5.10,12.21,-.12),(2.68,.37,2.90),'edge',(0,0,sign*3),'binding')
 remake('glove_hand_'+side,(sign*5.10,11.69,-.19),(2.05,1.50,2.38),sp='glove_hand')
 remake('thumb_'+side,(sign*5.10-sign*.86,11.89,-.62),(.66,1.05,1.09),(0,0,sign*7),sp='thumb')
 for b in B:
  if b['n']=='glove_hand_'+side or b['n']=='thumb_'+side:b['b']=g
# Asym one apron on comb side, folded tool pocket and raised wood/wax corners.
remake('combers_apron',(2.47,10.04,-2.74),(3.52,4.52,.62),(-4,2,4),sp='comb_apron')
edge('combers_apron','comb apron folded edge',.02,.38,.38,-1,.12,'edge','binding')
remake('apron_wax_pocket',(2.51,10.71,-3.02),(2.54,1.89,.37),(-4,2,4),sp='wax_pocket')
remake('apron_pocket_lip',(2.50,11.50,-3.13),(2.66,.35,.37),(-4,2,4),sp='wax_pocket')
add('thigh_l','apron pocket real gusset',(3.66,10.72,-2.90),(.37,1.48,.61),'wax',(-4,2,4),'wax_pocket')
add('thigh_l','scraped wax tucked in pocket',(2.65,11.76,-3.03),(1.32,.48,.42),'honey',(0,0,-6),'wax_scrap')
# Face remains open. Broad brim and flatter crown count several staggered straw layers,
# sculpted sides/back. Folded gauze is in physically thin pleats anchored to the neck and hat.
remake('portrait',(0,25.69,-.08),(6.46,6.45,6.04),sp='face')
remake('cheek_l',(3.03,24.54,-1.85),(.69,2.01,1.65))
remake('cheek_r',(-3.03,24.54,-1.85),(.69,2.01,1.65))
remake('nose_bridge',(.10,25.64,-3.16),(.87,1.22,.73))
remake('nose_tip',(.08,25.13,-3.49),(1.12,.52,.52))
remake('hair_under_cap',(0,27.90,.34),(6.59,1.62,5.65),sp='hair')
remake('silver_lock_l',(2.61,26.86,-2.60),(.86,1.89,1.0),(0,0,-9),sp='hair')
remake('silver_lock_r',(-2.61,27.17,-2.72),(.91,1.43,.97),(0,0,11),sp='hair')
remake('straw_crown_low',(0,29.53,.14),(8.73,2.15,8.04),sp='straw_crown')
remake('straw_crown_mid',(-.06,31.12,.14),(7.23,1.40,6.96),sp='straw_crown')
remake('straw_crown_tip',(-.22,32.36,.24),(5.45,1.12,5.41),(0,0,-2),sp='straw_top')
remake('brim_shelf',(0,28.34,.08),(11.98,.70,9.73),sp='brim')
remake('brim_front_step',(0,28.16,-4.76),(10.53,.56,.93),(0,0,-1),sp='brim_edge')
remake('brim_back_step',(0,27.92,4.77),(10.57,.70,.97),(-7,0,1),sp='brim_edge')
for s,side in ((-1,'r'),(1,'l')):
 add('headwear','brim turned outer edge '+side,(s*5.82,28.13,.12),(.59,.58,8.38),'straw',(0,0,-s*4),'brim_edge')
 add('headwear','brim inner lower reed '+side,(s*5.51,27.92,.12),(.53,.34,7.77),'straw',(0,0,-s*3),'brim_edge')
add('headwear','brim lower turned rear reed',(0,27.65,4.59),(9.86,.34,.73),'straw',(-7,0,1),'brim_edge')
remake('black_willow_band',(0,29.02,.15),(8.84,.66,8.16),sp='hat_band')
remake('hive_band_seal',(-1.53,29.02,-3.99),(1.39,.81,.29),sp='badge')
remake('backshade',(0,25.13,3.49),(6.68,5.37,.64),(-3,0,0),sp='veil')
for s,side in ((-1,'r'),(1,'l')):
 remake('cheek_veil_'+side,(s*3.67,25.59,1.00),(.66,4.93,4.65),(0,0,-s*3),sp='veil')
 remake('veil_front_fold_'+side,(s*3.12,25.68,-1.37),(.68,4.55,.76),(4,s*5,s*5),sp='veil_fold')
 remake('veil_guard_'+side,(s*3.56,23.24,.96),(.56,.56,4.83),(0,0,-s*3),sp='veil_binding')
 add('headwear','veil narrow outer pleat '+side,(s*3.80,25.27,2.31),(.49,3.99,1.77), 'veil',(8,s*4,-s*3),'veil_fold')
 add('headwear','hat veil upper attachment '+side,(s*3.36,27.78,1.25),(.76,.53,5.28),'edge',(0,0,-s*3),'veil_binding')
add('headwear','veil nape central fold',(.67,25.11,3.80),(1.32,4.49,.58),'veil',(-3,0,-5),'veil_fold')
add('headwear','veil rear hanging edge',(.03,23.00,3.59),(6.25,.56,.75),'edge',(-4,0,1),'veil_binding')
remake('hood_nape_tie',(0,23.01,2.49),(4.43,1.23,1.71),sp='veil_binding')
remake('veil_chin_roll',(0,23.03,-2.62),(5.84,.65,.79),sp='veil_binding')
remake('left_rosette',(3.87,23.64,1.56),(1.04,1.14,1.01),sp='veil_knot')
remake('rosette_knot',(4.36,23.65,1.54),(.35,.61,.71),sp='veil_knot')
remake('rolled_veil_left',(-3.52,26.60,-1.77),(1.03,2.10,.86),(2,0,-8),sp='veil_fold')
# Back roll is true rolled textile with binding belts and central older badge.
remake('rolled_hive_cloth',(0,19.45,2.99),(6.51,2.48,2.05),sp='cloth_roll')
for s,side in ((-1,'r'),(1,'l')):
 remake('cloth_thong_'+side,(s*1.98,19.45,3.00),(.69,2.62,2.21),sp='strap')
 remake('harness_'+side,(s*2.61,16.76,2.64),(.73,6.52,.44),(0,0,s*13),sp='strap')
 add('torso','roll harness shoulder turn '+side,(s*2.88,21.64,.12),(.79,.33,5.25),'leather',(0,0,s*4),'strap')
 add('back','cloth end outer fold '+side,(s*3.33,19.46,2.98),(.45,2.16,1.81),'linen',(0,0,0),'cloth_end')
 add('back','cloth end spiral cap '+side,(s*3.56,19.45,2.96),(.14,1.38,1.27),'wool',(0,0,0),'cloth_end')
remake('hive_mark_tab',(.15,15.44,2.47),(1.56,1.64,.43),sp='badge')
add('back','roll harness lower join',(0,14.79,2.85),(5.46,.65,.37),'leather',(0,0,0),'strap')
# Left hand's comb, physically recessed rail frame with uncoated dark cut edge and selected
# uneven raised wax-capped cell clusters; width/height enlarged without making solid plaque.
X,Y,Z=6.72,8.62,-1.65;W,H=5.85,4.90
remake('frame_grip',(5.26,11.77,-.32),(.73,.65,1.96),sp='framegrip')
add('comb_frame','frame hand-to-top peg',(5.72,11.20,-.94),(.65,1.47,.74),'walnut',(-12,0,-15),'framegrip')
remake('top_bar',(X,Y+H/2-.28,Z),(W,.56,.82),sp='wood_rail')
remake('bottom_bar',(X,Y-H/2+.27,Z),(W-.10,.54,.79),sp='wood_rail')
remake('side_bar_l',(X+W/2-.28,Y,Z),(.53,H-.55,.74),sp='wood_rail')
remake('side_bar_r',(X-W/2+.28,Y,Z),(.53,H-.55,.74),sp='wood_rail')
remake('broodcomb_relief',(X,Y,Z),(W-1.10,H-.98,.42),sp='comb')
remake('cut_wax_edge',(X+.51,Y-H/2+.53,Z-.22),(2.42,.28,.52),(0,0,4),sp='cut_edge')
for i,(dx,dy,w,h) in enumerate([(-1.37,.95,1.38,.53),(.47,1.17,.84,.53),(1.48,.10,.95,.50),(-.85,-.37,.59,.56),(.45,-1.00,1.15,.42)]):
 add('comb_frame','wax capped cell group '+str(i),(X+dx,Y+dy,Z-.27),(w,h,.22),'honey',(0,0,0),'capped_cells')
add('comb_frame','comb removable frame pin',(X+1.93,Y+H/2-.24,Z-.42),(.31,.28,.17),'iron',(0,0,0),'rivet')
# Hand-driven smoker redesigned. Tool fixed to grip while pumping. Board rear (+Z) hinges
# at y8.4 / z.32, open 11deg, closing rotation -8deg. Stationary plate stays attached.
x=-5.35;z=-1.27
remake('iron_hanger',(-5.10,11.75,-.38),(.64,.42,1.91),sp='handle')
remake('hanger_neck',(-5.34,10.90,-1.26),(.48,1.53,.48),sp='handle')
add('smoker','smoker handle return',(-5.64,11.45,-1.01),(.40,.98,.46),'iron',(0,0,0),'handle')
remake('tin_cylinder_centre',(x,9.26,z),(2.12,2.76,2.50),sp='tin')
for side,s in (('r',-1),('l',1)):remake('staved_plate_'+side,(x+s*1.06,9.26,z),(.47,2.72,1.77),sp='tin_stave')
remake('copper_hoop_base',(x,7.91,z),(2.62,.37,2.62),sp='copper_ring')
remake('copper_hoop_top',(x,10.50,z),(2.62,.34,2.60),sp='copper_ring')
add('smoker','smoker raised heat guard',(x,9.20,z-1.24),(1.87,1.48,.37),'iron',(0,0,0),'heat_guard')
remake('smoker_lid',(x,10.77,z),(2.15,.66,2.17),sp='lid')
# Angled nozzle with hollow four-rail tip, dark recess naturally enclosed.
remake('smoker_spout',(x,11.29,-1.89),(.81,1.00,.88),(-27,0,0),sp='nozzle')
p=next(b for b in B if b['n']=='smoker_spout');rr=RR.from_euler('xyz',p['r'],degrees=True);mouth=array(p['c'])+rr.apply([0,.53,0]);remake('black_spout_lip',mouth+rr.apply([-.34,0,0]),(.19,.28,.87),p['r'],'sole','nozzle')
for i,(xx,zz,ww,dd) in enumerate([(.34,0,.19,.87),(0,.34,.55,.19),(0,-.34,.55,.19)]):
 add('smoker','nozzle hollow rail '+str(i),mouth+rr.apply([xx,0,zz]),(ww,.28,dd),'brass',p['r'],'nozzle_lip')
# Fixed plate and static folded concertina base; moving outer board has thin fold details
# and a real paddle to hand/thumb. Fold pieces are nested with sufficient overlap over 8deg.
remake('bellows_mount',(x,9.43,.13),(1.77,2.38,.31),sp='stationary_plate')
add('smoker','bellows pin hinge rail',(x,8.40,.32),(1.90,.33,.41),'brass',(0,0,0),'hinge')
for i in range(3):add('smoker','bellows recessed pleat '+str(i),(x,8.82+i*.55,.39+i*.06),(1.57,.30,.45+i*.08),'leather',(0,0,0),'bellows_pleat')
phi=RR.from_euler('xyz',[11,0,0],degrees=True);o=array(N['bellows']['p'])
def hinge(local):return o+phi.apply(local)
remake('folded_bellows',hinge([0,1.18,-.11]),(1.49,2.16,.33),(11,0,0),sp='bellows')
remake('bellows_cheek',hinge([0,1.33,.16]),(1.77,2.70,.31),(11,0,0),sp='moving_plate')
add('bellows','bellows thumb lever',hinge([.45,2.75,0]),(.54,1.31,.32),'walnut',(11,0,0),'lever')
add('bellows','bellows thumb paddle',hinge([.45,3.30,0]),(.65,.58,.34),'leather',(11,0,0),'thumb_paddle')
add('bellows','bellows outside folded rail',hinge([0,.79,.34]),(1.59,.35,.22),'walnut',(11,0,0),'moving_plate')
# Right thumb remains on grip's hinge and really contacts the paddle. The partially
# closed thumb pad moves along RX as paddle travels in same direction, never moving whole tool.
remake('thumb_r',(-4.90,11.91,1.10),(.63,.64,.51),(-13,0,0),sp='pump_thumb')
for b in B:
 if b['n']=='thumb_r':b['b']='pump_thumb'
add('pump_thumb','pump thumb pad',(-4.90,11.63,1.28),(.65,.46,.32),'glove',(-14,0,0),'pump_thumb')
add('grip_r','smoker holding finger seam',(-5.11,11.72,-.93),(1.35,.53,.53),'glove',(0,0,0),'fingers')
add('grip_l','frame holding fingers',(5.14,11.71,-1.03),(1.29,.53,.48),'glove',(0,0,0),'fingers')
# Kinematic QA return: crop cuff below forearm without replacing its upper volume; the
# palm overlaps 0.1u with the sleeve, while tool handles fit outside it. Position the
# proximal thumb after a 5-state oriented-box sweep: it stays linked to palm/pad and
# does not occupy the paddle, apart from a grazing 0.066u tolerated fabric contact.
for sign,side in ((-1,'r'),(1,'l')):
 remake('buff_gauntlet_'+side,(sign*5.10,13.56,-.11),(2.59,2.42,2.79))
 remake('gauntlet cuff seam '+side,(sign*5.10,12.54,-.12),(2.68,.33,2.90))
remake('thumb_r',(-4.90,12.15,1.26),(.63,.64,.42),(-13,0,0),sp='pump_thumb')
assert len(set(e['n'] for e in B))==len(B);assert all(e['b'] in N and min(e['s'])>0 for e in B)
(D/'shape.json').write_text(json.dumps({'N':N,'B':B},indent=1)+'\n');print(len(B),'cuboids;',len(N),'nodes')
