"""Scoped camera-only overlay on previously audited fast native PNG capture; never installs."""
from pathlib import Path
import hashlib,shutil,json,subprocess,zipfile,difflib
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
D=Path(__file__).resolve().parent/'capture-stage-ruta-camera'
assert not D.exists();(D/'source').mkdir(parents=True)
F=R/'scratch/mara-C-recovery-20270102/motion/capture-stage-fast'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=F/'lab-r3-diagnostic-capture.jar';assert sha(base)=='12a72fea0156c3df64e3545c2bfe182748c8522edb7f3077a1b35eee162f11f7'
for p in (F/'source').glob('*.java'):shutil.copy2(p,D/'source'/p.name)
g=D/'source/GalleryCapture.java';old=g.read_text('utf8')
fragment='double rad=Math.toRadians(ang);var eye=target.add(Math.sin(rad)*r,feet?.06:.22,Math.cos(rad)*r);'
replace='''double lift=feet?.06:.22;
 // LAB-003 camera-only choices: legacy views above unchanged, measured route midpoint 1 block.
 if(v.equals("ruta-path")){target=a.anchor().add(0,.99,1.0);ang=90;r=4.7;lift=.22;}
 else if(v.equals("ruta-feet-path")){target=a.anchor().add(0,.29,1.0);ang=90;r=2.85;lift=.15;}
 else if(v.equals("ruta-feet-detail")){target=root.add(0,.27,0);ang=-a.facing(t)+38;r=1.46;lift=.38;}
 // R2 approved detail camera offsets in D are +53 inspect / -34 buff; native (-X,+Y,-Z) basis flips relative angle.
 else if(v.equals("ruta-inspect")||v.equals("ruta-buff")||v.equals("ruta-work-other")){
  double heading=-a.facing(t),horiz=Math.toRadians(heading);
  target=root.add(.16*Math.sin(horiz),1.02,.16*Math.cos(horiz));
  ang=heading+(v.equals("ruta-inspect")?-53:v.equals("ruta-buff")?34:-34);r=1.85;lift=.74;
 }
 double rad=Math.toRadians(ang);var eye=target.add(Math.sin(rad)*r,lift,Math.cos(rad)*r);'''
assert old.count(fragment)==1;new=old.replace(fragment,replace);g.write_text(new,'utf8')
(D/'camera-only.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='fast/GalleryCapture.java',tofile='ruta/GalleryCapture.java')),'utf8')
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
 rec={'scope':'LAB-003 capture-only camera overlay, compile only, no install/launch','baseJarSHA256':sha(base),'overlaySHA256':sha(jar),'sourceSha256':{f.name:sha(f) for f in src},'diffSHA256':sha(D/'camera-only.diff'),'changedEntries':changes,'entryCount':len(z.namelist()),'changedClassSHA256':hashlib.sha256(z.read(key)).hexdigest(),'previousClassSHA256':hashlib.sha256(old.read(key)).hexdigest(),'unchangedRuntimePhysicsTiming':True,'compiledClassSha256':{k:sha(p) for k,p in compiled.items()}}
(D/'capture-build-receipt.json').write_text(json.dumps(rec,indent=2),'utf8');print(json.dumps(rec))
