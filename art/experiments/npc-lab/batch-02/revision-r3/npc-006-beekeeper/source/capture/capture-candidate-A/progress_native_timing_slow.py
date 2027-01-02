import json,csv,pathlib
R=pathlib.Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3\evidence')
prefix='Ada-R3-A-c2ed94b4-'
for name in ['path-main-025x','path-opposite-025x','body-main-025x','feet-walk-025x','feet-brake-turn-main-025x','feet-brake-turn-opposite-025x','comb-detail-1x','comb-detail-025x','smoker-wide-1x','smoker-wide-025x','pump-detail-1x','pump-detail-025x']:
 p=R/(prefix+name)
 if not (p/'status.txt').exists():continue
 if not (p/'status.txt').read_text().startswith('complete'): print(name,'current');continue
 f=list(csv.DictReader((p/'frames.csv').open()));s=list(csv.DictReader(p.with_name(p.name+'-server.csv').open()))
 times=[float(a['source_sec']) for a in f]
 print(name,len(f),times[0],times[-1],'gap',max((b-a for a,b in zip(times,times[1:])),default=0),'wall sec',(float(f[-1]['wall_ms'])-float(f[0]['wall_ms']))/1000,'server z',float(s[-1]['z'])-float(s[0]['z']),'yaw',float(s[-1]['yaw'])-float(s[0]['yaw']),'columns',len(f[0]))

