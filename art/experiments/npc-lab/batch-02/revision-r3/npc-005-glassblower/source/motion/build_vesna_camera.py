"""Scoped camera-only overlay on previously audited fast native PNG capture; never installs."""
from pathlib import Path
import hashlib,shutil,json,subprocess,zipfile,difflib
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
D=Path(__file__).resolve().parent/'capture-stage-vesna-camera'
assert not D.exists();(D/'source').mkdir(parents=True)
F=R/'scratch/marek-R3-recovery-20270102/motion/capture-stage-marek-camera'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=F/'lab-r3-diagnostic-capture.jar';assert sha(base)=='e615c1fbc2600c4cf59c328ae635772fd63d618b1d115f918291e393d0baf23e'
for p in (F/'source').glob('*.java'):shutil.copy2(p,D/'source'/p.name)
g=D/'source/GalleryCapture.java';old=g.read_text('utf8')
fragment='double rad=Math.toRadians(ang);var eye=target.add(Math.sin(rad)*r,lift,Math.cos(rad)*r);'
replace='''// LAB-005 camera-only choices, previous modes unchanged.
 if(v.equals("vesna-path")){target=a.anchor().add(0,.99,1.176);ang=90;r=4.4;lift=.22;}
 else if(v.equals("vesna-feet-path")){target=a.anchor().add(0,.35,1.176);ang=90;r=3.30;lift=.14;}
 else if(v.equals("vesna-feet-detail")){target=root.add(0,.34,0);ang=-a.facing(t)+38;r=1.52;lift=.34;}
 // Based on exact original R2 actor-local head/held-vessel/pipe opening and hot-gather positions.
 else if(v.equals("vesna-glass")||v.equals("vesna-glass-alt")||v.equals("vesna-pipe")||v.equals("vesna-pipe-alt")||v.equals("vesna-pipe-wide")){
  double heading=-a.facing(t),horiz=Math.toRadians(heading),co=Math.cos(horiz),si=Math.sin(horiz);
  boolean glass=v.startsWith("vesna-glass"),wide=v.equals("vesna-pipe-wide");
  double localX=glass?-.21:.24,localZ=glass?.17:.47;
  target=root.add(co*localX+si*localZ,glass?1.54:wide?1.10:1.28,-si*localX+co*localZ);
  ang=heading+(v.equals("vesna-glass")?-40:v.equals("vesna-glass-alt")?32:v.equals("vesna-pipe-alt")?-36:42);
  r=glass?1.75:wide?2.45:1.87;lift=glass?.10:wide?.04:.15;
 }
 double rad=Math.toRadians(ang);var eye=target.add(Math.sin(rad)*r,lift,Math.cos(rad)*r);'''
assert old.count(fragment)==1;new=old.replace(fragment,replace);g.write_text(new,'utf8')
(D/'camera-only.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='fast/GalleryCapture.java',tofile='vesna/GalleryCapture.java')),'utf8')
src=sorted((D/'source').glob('*.java'));assert len(src)==4
compile_args=(R/'scratch/compile.args').read_text('utf-8-sig').splitlines()[:7];assert compile_args[-2]=='"-classpath"'
def arg(p):return '"'+str(p).replace('\\','/')+'"'
out=D/'classes';out.mkdir()
argf=D/'javac.args';argf.write_text('\n'.join(compile_args+['"-d"',arg(out)]+list(map(arg,src))),'utf8')
jdk=Path(json.loads((R/'BASELINE.json').read_text('utf8'))['jdk21'])
c=subprocess.run([str(jdk/'bin/javac.exe'),'@'+str(argf)],cwd=D,capture_output=True)
(D/'javac.log').write_bytes(c.stdout+c.stderr);print((c.stdout+c.stderr).decode('utf8','replace'));assert c.returncode==0
compiled={f.relative_to(out).as_posix():f for f in out.rglob('*.class')}
key='dev/lastcitadel/client/combat/tavern/GalleryCapture.class'
with zipfile.ZipFile(base) as old:
 assert all(old.read(k)==f.read_bytes() for k,f in compiled.items() if k!=key)
jar=D/'lab-r3-diagnostic-capture.jar'
with zipfile.ZipFile(base) as old,zipfile.ZipFile(jar,'w',zipfile.ZIP_DEFLATED) as z:
 for info in old.infolist():
  z.writestr(info,compiled[key].read_bytes() if info.filename==key else old.read(info.filename))
with zipfile.ZipFile(base) as old,zipfile.ZipFile(jar) as z:
 assert z.testzip() is None and old.namelist()==z.namelist()
 changes=[k for k in z.namelist() if old.read(k)!=z.read(k)];assert changes==[key]
 rec={'scope':'LAB-005 capture-only camera overlay, compile only, no install/launch','baseJarSHA256':sha(base),'overlaySHA256':sha(jar),'sourceSha256':{f.name:sha(f) for f in src},'diffSHA256':sha(D/'camera-only.diff'),'changedEntries':changes,'entryCount':len(z.namelist()),'changedClassSHA256':hashlib.sha256(z.read(key)).hexdigest(),'previousClassSHA256':hashlib.sha256(old.read(key)).hexdigest(),'unchangedRuntimePhysicsTiming':True,'compiledClassSha256':{k:sha(p) for k,p in compiled.items()}}
(D/'capture-build-receipt.json').write_text(json.dumps(rec,indent=2),'utf8');print(json.dumps(rec))
