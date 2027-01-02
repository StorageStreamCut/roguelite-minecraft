import json,pathlib,hashlib
D=pathlib.Path(__file__).resolve().parent
p=D/'native-motion-audit.json';a=json.loads(p.read_text());n=[v for v in a['takes'].values() if 'support' in v];print('SHA',hashlib.sha256(p.read_bytes()).hexdigest(),'takes',len(a['takes']),'timed',len(n),'frames',sum(v['frameCount'] for v in n),'tested/undersampled',sum(len(v['support']['testedWindows']) for v in n),sum(len(v['support']['undersampledWindows']) for v in n),'floor',max(v['support']['maxFloorAbs'] for v in n),'drift',max(v['support']['maxDrift'] for v in n),'failed',sum(len(v['support']['failedWindows']) for v in n))
print('grips max',max(v['actualHeldCombGripSAT']['maxSignedSeparation'] for v in n),max(v['actualRightGloveSmokerHandleSAT']['maxSignedSeparation'] for v in n),'clearance mins',min(v['actualCombHeadClearance']['minSignedSeparation'] for v in n),min(v['actualSmokerHeadClearance']['minSignedSeparation'] for v in n),min(v['actualSmokerCombClearance']['minSignedSeparation'] for v in n),'floor',min(v['actualCombMinimumVertexYBlocks'] for v in n),min(v['actualSmokerMinimumVertexYBlocks'] for v in n))
for v in n:
 if 'bellowsIntervals' in v:
  w=v['bellowsIntervals']
  print(v['take'],[(k,x['samples'],x['measurements']['closure']['max'],x['measurements']['thumbPaddleSAT']['min'],x['measurements']['thumbPaddleSAT']['max']) for k,x in w.items()], 'hinge',v['actualMechanism']['measurements']['hingeDrift']['max'])
  x=w.get('actualClosingOver1Deg')
  if x:
   m=x['measurements']; print('active comb',m['nozzleDotComb']['min'],m['nozzleDotComb']['max'],'face',m['nozzleDotFace']['min'],m['nozzleDotFace']['max'],'hole',m['actualRimHoleError']['max'],'axis',m['hollowAxisDot']['min'])

