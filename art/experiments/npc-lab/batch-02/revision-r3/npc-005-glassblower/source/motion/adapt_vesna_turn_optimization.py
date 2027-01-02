from pathlib import Path
import ast,shutil
D=Path(__file__).resolve().parent
P=D.parents[1]/'marek-R3-recovery-20270102'/'motion'
B=D.parent.parent/'vesna-R2-native-baseline-20270102/git-exact/art/experiments/npc-lab/batch-02/revision-r2/npc-005-glassblower'
shutil.copy2(B/'inputs/motion.json',D/'motion-r2-original.json');shutil.copy2(B/'source/motion/choreograph.py',D/'choreograph-r2-exact.py')
s=(P/'turn_clearance_optimize.py').read_text('utf8')
s=s.replace('LAB-004','LAB-005').replace('Marek','Vesna').replace('marek-R2-native-baseline-20270102','vesna-R2-native-baseline-20270102').replace('npc-004-apothecary','npc-005-glassblower').replace('eca6af48e9c2544846d7304fa23abfe46821e50818e8a7de31e97b2f671fc18e','8e8e9eb6eb3cd87ef3f7cf78c7e132232e48b002975a793955a1663fee975974').replace('m.Apothecary','m.Glassblower').replace('2.15','2.20').replace('s1=m.ease(u,.12,.37);s2=m.ease(u,.68,.91);sr=m.ease(u,.39,.66)','s1=m.ease(u,.10,.34);s2=m.ease(u,.68,.93);sr=m.ease(u,.39,.66)').replace("yaw=37*s1+36*s2 if sd=='l' else 73*sr","yaw=-40*s1-42*s2 if sd=='r' else -82*sr").replace("if sd=='l':\n  basis","if sd=='r':\n  basis")
# The mirrored right-first basis has the same exact left/right relative displacement q expression.
s=s.replace("[(0,3.0), (0,1.8),(0,1.8),(0,1.8), (0,.25),(0,.25),(0,.25)]","[(0,4.0), (0,2.0),(0,2.0),(0,2.0), (0,0),(0,0),(0,0)]").replace("'lIntermediateRadius','lFirstTransientRadial','lLastTransientRadial','rMiddleTransientRadial','lFirstExtraLift','lLastExtraLift','rMiddleExtraLift'","'rIntermediateRadius','rFirstTransientRadial','rLastTransientRadial','lMiddleTransientRadial','rFirstExtraLift','rLastExtraLift','lMiddleExtraLift'")
# Source-only deterministic pure-radius grid evaluated at 240Hz first. Preserve original step durations and lift.
i=s.index('z,r,k,l=precompute(120)')
pure=s[:i]+"""z,r,k,l=precompute(240);old=(np.abs(z)-r).max(axis=1);j=int(old.argmin())
samples=[]
for radiusD in np.arange(0.,4.025,.025):
 p=np.array([radiusD,0,0,0,0,0,0]);g=(np.abs(z+np.einsum('ijk,k->ij',k,p))-r).max(axis=1);ix=int(g.argmin());samples.append((float(radiusD),float(g[ix]),int((g<0).sum()),l[ix]))
ok=[v for v in samples if v[1]>=.10 and v[2]==0]
assert ok,('Pure Vesna radius unavailable within4 D', max(samples,key=lambda v:v[1]))
pick=min(ok,key=lambda v:v[0])
p=np.array([pick[0],0,0,0,0,0,0])
# Recheck value at rounded deterministic radius.
p[0]=round(p[0],3);g=(np.abs(z+np.einsum('ijk,k->ij',k,p))-r).max(axis=1);ix=int(g.argmin())
assert g[ix]>=.08 and (g<0).sum()==0
result={'scope':'Vesna pure radius scan all actual shoe meshes @240Hz, direct authored targets, no runtime claim','shapeSHA256':sha(S),'originalMotionSHA256':sha(A),'paramsD':p.tolist(),'pairs':len(g),'minimumNewSignedGapD':float(g[ix]),'minimumNewSignedGapBlocks':float(g[ix])/16,'limitingNew':l[ix],'newIntersectingPairs':int((g<0).sum()),'oldWorstGapBlocks':float(old[j])/16,'oldIntersectingPairs':int((old<0).sum()),'oldWorst':l[j],'scan':samples}
out=D/'turn-clearance-pure-eval.json';assert not out.exists();out.write_text(json.dumps(result,indent=2),'utf8');print(json.dumps({k:v for k,v in result.items() if k!='scan'}),sha(out))
"""
ast.parse(pure);(D/'pure_radius_eval.py').write_text(pure,'utf8')
ast.parse(s);(D/'turn_clearance_optimize.py').write_text(s,'utf8')
# Source generator mirrors right-first foot placements and preserves six originals.
g=(P/'generate_marek_turn.py').read_text('utf8').replace('LAB-004','LAB-005').replace('Marek','Vesna').replace('marek-R2-native-baseline-20270102','vesna-R2-native-baseline-20270102').replace('npc-004-apothecary','npc-005-glassblower').replace('eca6af48e9c2544846d7304fa23abfe46821e50818e8a7de31e97b2f671fc18e','8e8e9eb6eb3cd87ef3f7cf78c7e132232e48b002975a793955a1663fee975974').replace('9ff90de11611c931973960acfff64636bf5cc91075f0d86b5b19494fd909a1f4','be323107087b9d172680a98046603990f441d0830163702ee8fb16f11bfcb5ff').replace('m.Apothecary','m.Glassblower').replace("  hips=vec([1.2+w*3.1*math.cos(a-.10)+.14*idle,w*4.9*math.cos(a)+2.4*ia-2.4*va+lead*.17,w*1.7*math.sin(a-.44)+1.85*swayturn-.75*ia+.85*vb])","  hips=vec([1.0+w*3.7*math.cos(a-.10)+.20*idle,w*5.2*math.cos(a)-3.4*ia+3.1*ba+.18*lead,w*2.35*math.sin(a-.6)+2.4*swayturn+1.6*ia-.9*ba])").replace("sd!='l'","sd!='r'").replace('s1=m.ease(u,.12,.37);s2=m.ease(u,.68,.91);yaw=37*s1+36*s2','s1=m.ease(u,.10,.34);s2=m.ease(u,.68,.93);yaw=-40*s1-42*s2').replace('m.vec([1,0,0])','m.vec([-1,0,0])').replace("optimizerReceiptSHA256=sha(D/'turn-clearance-optimization.json'),","").replace("Original left-first three deliberate steps, +73В° unchanged trajectory, left radial outward offset eases with first swing .12-.37, fixed planted .37-.68, retracts with last swing .68-.91; no extra lift. Opposite mirrors same two IK chains, body turn lead/sway only, left specimen and right cork gestures stay assigned. Exact initial/final pose.","Original right-first three deliberate steps, -82 degrees unchanged trajectory, right radial outward offset eases with first swing .10-.34, fixed planted .34-.68, retracts with last swing .68-.93; no extra lift. Opposite mirrors same two IK chains, body turn lead/sway only, left vessel and right pipe stay assigned. Exact initial/final pose.")
ast.parse(g);(D/'generate_vesna_turn.py').write_text(g,'utf8')
print('Prepared Vesna source-only optimizer and generator, not executed before authorized baseline stop.')
