import json,csv,pathlib
R=pathlib.Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3\evidence')
prefix='Ada-R3-A-c2ed94b4-'
for name in ['path-main-1x','path-opposite-1x','body-main-1x']:
 p=R/(prefix+name);f=list(csv.DictReader((p/'frames.csv').open()));s=list(csv.DictReader(p.with_name(p.name+'-server.csv').open()))
 times=[float(a['source_sec']) for a in f]
 print(name,len(f),times[0],times[-1],'gap',max(b-a for a,b in zip(times,times[1:])),'wall sec',(float(f[-1]['wall_ms'])-float(f[0]['wall_ms']))/1000,'server z',float(s[-1]['z'])-float(s[0]['z']),'yaw',float(s[-1]['yaw'])-float(s[0]['yaw']),'columns',len(f[0]))

