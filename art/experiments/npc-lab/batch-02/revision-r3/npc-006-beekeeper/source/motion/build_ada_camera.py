"""Scoped camera-only overlay on previously audited fast native PNG capture; never installs."""
from pathlib import Path
import hashlib,shutil,json,subprocess,zipfile,difflib
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3')
D=Path(__file__).resolve().parent/'capture-stage-ada-camera'
assert not D.exists();(D/'source').mkdir(parents=True)
F=R/'scratch/vesna-R3-recovery-20270102/motion/capture-stage-vesna-camera'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=F/'lab-r3-diagnostic-capture.jar';assert sha(base)=='d47e0ebd50210b1800d9d1fb497b3e2baa5a1f3dc64b6afbb05c038dbe51ce88'
for p in (F/'source').glob('*.java'):shutil.copy2(p,D/'source'/p.name)
g=D/'source/GalleryCapture.java';old=g.read_text('utf8')
fragment='double rad=Math.toRadians(ang);var eye=target.add(Math.sin(rad)*r,lift,Math.cos(rad)*r);'
replace='''// LAB-006 capture cameras only, no pose or timing edits.
 if(v.equals("ada-path")){target=a.anchor().add(0,.99,1.323);ang=90;r=4.8;lift=.22;}
 else if(v.equals("ada-feet-path")){target=a.anchor().add(0,.38,1.323);ang=90;r=3.45;lift=.18;}
 else if(v.equals("ada-feet-detail")){target=root.add(0,.38,0);ang=-a.facing(t)+38;r=1.60;lift=.35;}
 else if(v.equals("ada-comb")||v.equals("ada-comb-alt")||v.equals("ada-smoker")||v.equals("ada-smoker-alt")||v.equals("ada-pump")||v.equals("ada-pump-alt")){
  var bank=R3Bank.get();var pp=bank.at(a.seconds(t));
  var mm=bank.raw.landmarks();var cw=R3Bank.mark(pp,mm.get("comb_work_face"));
  var fw=R3Bank.mark(pp,mm.get("face_witness"));var cg=R3Bank.mark(pp,mm.get("comb_grip"));
  var sh=R3Bank.mark(pp,mm.get("smoker_grip"));var pd=R3Bank.mark(pp,mm.get("lever_pad"));
  var ob=R3Bank.mark(pp,mm.get("outer_board"));var ib=R3Bank.mark(pp,mm.get("inner_board"));
  var th=R3Bank.mark(pp,mm.get("thumb_contact"));
  double heading=-a.facing(t);
  if(v.startsWith("ada-comb")){
   target=fw.scale(.34).add(cw.scale(.46)).add(cg.scale(.20)).add(a.anchor());
   ang=heading+(v.endsWith("-alt")?-38:23);r=1.75;lift=.13;
  }else if(v.startsWith("ada-smoker")){
   target=fw.scale(.14).add(cw.scale(.16)).add(sh.scale(.30)).add(ob.scale(.4)).add(a.anchor());
   ang=heading+(v.endsWith("-alt")?-35:27);r=2.35;lift=.13;
  }else{
   target=pd.scale(.38).add(ob.scale(.33)).add(ib.scale(.17)).add(th.scale(.12)).add(a.anchor());
   var sp=mm.get("smoker_grip");float[] p0=sp.point();boolean alt=v.endsWith("-alt");
   var off=new R3Bank.Mark(sp.bone(),new float[]{p0[0]+(alt?.55f:.75f),p0[1]-.16f,p0[2]-(alt?.76f:.50f)});
   var dir=R3Bank.mark(pp,off).subtract(sh).normalize();ang=Math.toDegrees(Math.atan2(dir.x,dir.z));r=.77;lift=dir.y*r;
  }
 }
 double rad=Math.toRadians(ang);var eye=target.add(Math.sin(rad)*r,lift,Math.cos(rad)*r);'''
assert old.count(fragment)==1;new=old.replace(fragment,replace);g.write_text(new,'utf8')
(D/'camera-only.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='fast/GalleryCapture.java',tofile='ada/GalleryCapture.java')),'utf8')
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
 rec={'scope':'LAB-006 capture-only camera overlay, compile only, no install/launch','baseJarSHA256':sha(base),'overlaySHA256':sha(jar),'sourceSha256':{f.name:sha(f) for f in src},'diffSHA256':sha(D/'camera-only.diff'),'changedEntries':changes,'entryCount':len(z.namelist()),'changedClassSHA256':hashlib.sha256(z.read(key)).hexdigest(),'previousClassSHA256':hashlib.sha256(old.read(key)).hexdigest(),'unchangedRuntimePhysicsTiming':True,'compiledClassSha256':{k:sha(p) for k,p in compiled.items()}}
(D/'capture-build-receipt.json').write_text(json.dumps(rec,indent=2),'utf8');print(json.dumps(rec))
