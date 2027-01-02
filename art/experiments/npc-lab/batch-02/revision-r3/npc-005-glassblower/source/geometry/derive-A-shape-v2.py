import json,hashlib,copy,pathlib
root=pathlib.Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3\scratch'); src=root/'vesna-R2-native-baseline-20270102/git-exact/art/experiments/npc-lab/batch-02/revision-r2/npc-005-glassblower'; out=root/'vesna-R3-recovery-20270102/geometry'; p=src/'source/geometry/shape.json'; raw=p.read_bytes();sha=lambda raw:hashlib.sha256(raw).hexdigest(); assert sha(raw)=='57a5337f8f227cd33063f85659bd1b3023132f86d7c6d0ef587e4e1ef96cf598' and sha(raw.replace(b'\r\n',b'\n'))=='7b421a178ebb8475a8cefa15255be69c79e980cd258efb0047534a22681a70f6'; original=json.loads(raw); uv=json.loads((src/'inputs/shape-uv.json').read_bytes()); assert original['N']==uv['N'] and original['B']==[{k:v for k,v in x.items() if k!='uv'} for x in uv['B']]; a=copy.deepcopy(original); changes=[]
for b in a['B']:
 before=copy.deepcopy(b);nm=b['n']
 if 'rolled_work_sleeve' in nm:
  b['c'][1]=round(b['c'][1]+.4,8); b['s'][1]=round(b['s'][1]-.8,8)
 if 'rolled_linen_cuff' in nm:
  b['c'][1]=round(b['c'][1]+.20,8);b['s']=[round(b['s'][0]*.76,8),round(b['s'][1]*.8,8),round(b['s'][2]*.76,8)]
 if 'seam_on_cuff' in nm:
  b['c'][1]=round(b['c'][1]+.328,8);b['c'][2]=round(b['c'][2]+.24*4.04/2,8);b['s'][0]=round(b['s'][0]*.76,8)
 if b!=before:changes.append({'name':nm,'before':before,'after':copy.deepcopy(b)})
assert len(changes)==6; additions=[]
for side in ('r','l'):
 b={'n':'elbow inner bridge '+side,'b':'upper_'+side,'c':copy.deepcopy(a['N']['lower_'+side]['p']),'s':[1.7,1.0,1.9],'m':'linen','r':[0,0,0],'sp':'inner_cuff'};a['B'].append(b);additions.append(b)
assert len(a['B'])==157 and a['N']==original['N'] and sum(x==y for x,y in zip(original['B'],a['B']))==149
payload=json.dumps(a,ensure_ascii=False,indent=2).encode()+b'\n'; dst=out/'vesna-R3-A-shape.json'; delta=out/'vesna-R3-A-shape-delta.json';assert not dst.exists() and not delta.exists();dst.write_bytes(payload);delta.write_text(json.dumps({'scope':'exact R2 geometry only; no native PASS','source_shape_sha256':sha(raw),'candidate_shape_sha256':sha(payload),'preserved_original_parts':149,'changed':changes,'added':additions,'joint_count':len(a['N']),'proof_axis_trial':'9ab002ed50e021a5914a2e6aa1a6a0738b15929458861746d4a52d6ef649a933','proof_projection':'673f7bf4a4188a9cb05771905ec6bcad2844fd7516d6527b5c2507563be79168'},indent=2)+'\n',encoding='utf-8');print('shape',sha(payload),'delta',sha(delta.read_bytes())); print('changed',[(x['name'],x['after']['c'],x['after']['s']) for x in changes]); print('added',additions)