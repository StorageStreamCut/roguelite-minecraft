from pathlib import Path
import ast
D=Path(__file__).resolve().parent
p=D/'capture-candidate-A/full_capture.py';s=p.read_text('utf-8-sig')
assert s.count("assert len(json.loads((D/'target-index.json').read_text('utf8'))['targets'])>=50")==1
s=s.replace("assert len(json.loads((D/'target-index.json').read_text('utf8'))['targets'])>=50","""idx=json.loads((D/'target-index.json').read_text('utf8'));audit=json.loads((D/'native-target-audit.json').read_text('utf8'))
assert len(idx['targets'])==105 and audit['takeCount']==106 and idx['identity']==audit['exactIdentity']==rec
assert all(x['firstRGBAEqualsPNG'] and x['captureMetrics']['writerErrors']==0 and x['all649MarkRowsFinite'] for x in audit['takes'].values())""")
ast.parse(s);p.write_text(s,'utf8')

