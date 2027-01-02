"""LAB-003 blue endpoint edge markers for measured original 1.9858125-block walk. Only isolated stand."""
from pathlib import Path
import json,sys,time,hashlib
D=Path(__file__).resolve().parent
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
rec=json.loads((D/'install-receipt.json').read_text('utf8'));assert rec['asset']=='Ruta-R3-B-74af1c52'
assert (R/'active.txt').read_text('utf8').strip()==rec['asset'] and (R/'logs/server.ready').exists()
q=R/'server-actions';p=q/(str(time.time_ns())+'-ruta-marked-route.txt');tmp=p.with_suffix('.tmp')
cmd=['setblock -2 90 2 minecraft:blue_terracotta','setblock 2 90 2 minecraft:blue_terracotta']
tmp.write_text('\n'.join(cmd)+'\n','utf8');tmp.rename(p)
out=D/'route-markers.json';assert not out.exists();out.write_text(json.dumps({'scope':'exact existing isolated R3 fixture only, no floor under actor or source changes','asset':rec['asset'],'anchor':[.5,91,.5],'startMarker':'yellow terracotta edge, z=0','endpointMarker':'blue terracotta edge, z=2','measuredAuthoredTravelBlocks':1.9858125,'nominalMarkerDistanceBlocks':2,'shortfallBlocks':.0141875,'commands':cmd,'serverActionFilename':p.name},indent=2),'utf8')
print(out,hashlib.sha256(out.read_bytes()).hexdigest())
