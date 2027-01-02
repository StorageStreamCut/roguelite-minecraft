"""LAB-006 isolated edge-only route markers. Exact fixture restore from control.py."""
from pathlib import Path
import json,time,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));assert rec['asset'].startswith('Ada-R3-A-')
assert (R/'active.txt').read_text('utf8').strip()==rec['asset'] and (R/'logs/server.ready').exists()
q=R/'server-actions';p=q/(str(time.time_ns())+'-ada-marked-route.txt');tmp=p.with_suffix('.tmp')
cmd=[f'setblock {x} 90 {z} minecraft:{color}_terracotta' for z,color in ((2,'white'),(4,'yellow'),(3,'blue')) for x in (-2,2)]
tmp.write_text('\n'.join(cmd)+'\n','utf8');tmp.rename(p)
out=D/'route-markers.json';assert not out.exists();out.write_text(json.dumps({'scope':'exact existing isolated R3 fixture only, restore old route colors, no floor under actor or source changes','asset':rec['asset'],'anchor':[.5,91,.5],'startMarker':'yellow terracotta edge, z=0','endpointMarker':'blue terracotta edge, z=3 (actual endpoint within z3 block)','measuredAuthoredTravelBlocks':2.646,'nominalMarkerDistanceBlocks':3,'travelBeyondMarkerCenterBlocks':-.354,'originalFixtureControlSha256':hashlib.sha256((R/'tools/control.py').read_bytes()).hexdigest(),'commands':cmd,'serverActionFilename':p.name},indent=2),'utf8')
print(out,hashlib.sha256(out.read_bytes()).hexdigest())
