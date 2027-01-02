"""Diagnostic only; writes only this capture-stage. Does not install or launch."""
from pathlib import Path
import hashlib, subprocess, json, zipfile
R=Path(r'D:\LastCitadel-NPC-Lab-GameTest\Revision-R3').resolve()
D=Path(__file__).resolve().parent
assert D.is_relative_to(R/'scratch') and D.name=='capture-stage-fast'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=R/'delivery/lab-r3-stand.jar'
src=sorted((D/'source').glob('*.java')); assert len(src)==4
compile_args=(R/'scratch/compile.args').read_text('utf-8-sig').splitlines()[:7]
assert compile_args[-2]=='"-classpath"'
def arg(p): return '"'+str(p).replace('\\','/')+'"'
out=D/'classes';out.mkdir(exist_ok=True)
argf=D/'javac.args'
argf.write_text('\n'.join(compile_args+['"-d"',arg(out)]+list(map(arg,src))),encoding='utf8')
jdk=Path(json.loads((R/'BASELINE.json').read_text('utf8'))['jdk21'])
c=subprocess.run([str(jdk/'bin/javac.exe'),'@'+str(argf)],cwd=D,capture_output=True)
(D/'javac.log').write_bytes(c.stdout+c.stderr)
print((c.stdout+c.stderr).decode('utf8','replace'));assert c.returncode==0
overlay={f.relative_to(out).as_posix():f for f in out.rglob('*.class')}
for n in ('GalleryResident','GalleryRenderer','GalleryCapture','R3Bank'):
    assert any(k.endswith('/'+n+'.class') for k in overlay),n
jar=D/'lab-r3-diagnostic-capture.jar';assert not jar.exists()
with zipfile.ZipFile(base) as old, zipfile.ZipFile(jar,'w',zipfile.ZIP_DEFLATED) as z:
    for info in old.infolist():
        if info.filename not in overlay: z.writestr(info,old.read(info.filename))
    for k,f in overlay.items(): z.write(f,k)
with zipfile.ZipFile(jar) as z:
    assert z.testzip() is None
receipt={'scope':'isolated R3 capture diagnostic compiled; NOT installed, NOT run','baseJarSha256':sha(base),'diagnosticCaptureJarSha256':sha(jar),'sourceSha256':{f.name:sha(f) for f in src},'classes':sorted(overlay)}
(D/'capture-build-receipt.json').write_text(json.dumps(receipt,indent=2),'utf8')
print(json.dumps(receipt))
