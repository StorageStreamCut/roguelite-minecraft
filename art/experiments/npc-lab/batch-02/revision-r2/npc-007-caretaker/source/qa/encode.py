"""Re-encode actual Blender shots only; no retimed synthesized poses, no dubbing. Usage: python scripts/encode.py shotdir outputdir stem"""
from pathlib import Path
import sys,json,subprocess as sp,hashlib,math
from fractions import Fraction
d,o=map(lambda s:Path(s).resolve(),sys.argv[1:3]);stem=sys.argv[3];o.mkdir(parents=True,exist_ok=True);data=json.load(open(d/'timeline.json'));shots=data['shots'];rate=data['source_render_hz'];w,h=data['res'];fps=24
labels=dict(idle='Покой',start='Первый шаг',walk='Ходьба',stop='Остановка',turn='Разворот',inspect_welt='Осмотр ранта',buff_heel='Полировка каблука')
labels.update(data.get('labels',{}))
def ff(args):sp.run(['ffmpeg','-hide_banner','-v','error','-y','-threads','1',*args],check=True)
def ts(tt):
 cs=round(tt*100);return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'
def esc(s):return str(s).replace('\\','\\\\').replace(':','\\:').replace("'","\\'")
def lab(i):
 s=shots[i];l=s['label'];return ('Движение · полный рост' if l=='walk' else 'Работа · полный рост') if s['purpose']=='body' else ('Стопы · ' if s['purpose']=='feet' else 'Руки · ')+labels.get(l,l).lower()
# Restrict only the optional stationary bristle magnification to the three actual loaded strokes.
# Full body and the independent major-gesture chapter retain the complete withdrawal.
if any(x.get('label')=='ground_detail' for x in shots):
 ss=next(x for x in shots if x.get('label')=='ground_detail'); ab=next(x for x in data['author_timeline'] if x['clip']=='sweep_stone')
 target=ab['start']+.768*(ab['end']-ab['start']); frames=round(1+target*rate)-ss['source_frames'][0]
 if ss['frames']>frames:
  origin=d/ss['file'];new=d/'shot-07-visible-loaded-pass.mp4'
  ff(['-i',str(origin),'-frames:v',str(frames),'-an','-c:v','libx264','-preset','veryfast','-threads','1','-crf','16','-pix_fmt','yuv420p',str(new)])
  ss.update(file=new.name,end=target,frames=frames,source_frames=[ss['source_frames'][0],ss['source_frames'][0]+frames-1])
  (d/'timeline.json').write_text(json.dumps(data,indent=2))
entries=[];acc=0.
for i,s in enumerate(shots):
 begin=acc;dur=s['frames']/rate
 if s['purpose']=='body':
  for a in data['author_timeline']:
   if a['start']>=s['start']-1e-6 and a['end']<=s['end']+1e-6:
    entries.append((begin+a['start']-s['start'],begin+a['end']-s['start'],labels.get(a['clip'],a['clip'])))
 else:entries.append((begin,begin+dur,lab(i)))
 acc+=dur
def make_ass(spd,subs,selection,entries2):
 off=round(max(11.,h*.022));fsize=round(h*.032);head=round(h*.027);buf='[Script Info]\nScriptType: v4.00+\nWrapStyle: 2\nScaledBorderAndShadow: yes\nPlayResX: '+str(w)+'\nPlayResY: '+str(h)+'\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
 def style(n,size,c,align):return f'Style: {n},DejaVu Sans,{size},{c},&HFFFFFF,&H00221C1B,&H80221C1B,-1,0,0,0,100,100,0,0,1,1.15,0,{align},{off},{off},{off},1\n'
 buf+=style('Head',head,'&H00C5DDEC',7)+style('Foot',fsize,'&H00F3F4EE',9)+'\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
 dur=sum(shots[i]['frames']/rate for i in selection)/spd;wd='1×' if spd==1 else '0,25×'
 buf+=f'Dialogue: 0,{ts(0)},{ts(dur)},Head,,0,0,0,,{stem.split("-R2")[0].replace("-"," ")}   /   {wd}   ·   Blender Workbench\n'
 for a,b,txt in entries2:buf+=f'Dialogue: 0,{ts(a/spd)},{ts(b/spd)},Foot,,0,0,0,,{txt}\n'
 subs.write_text(buf)
def encode(id,sel,spd,subentries):
 target=o/f'{stem}-{id}.mp4';lst=d/(id+'.concat');lst.write_text(''.join(f"file '{(d/shots[i]['file']).as_posix()}'\n" for i in sel))
 ass=d/(id+'.ass');make_ass(spd,ass,sel,subentries)
 fil=f"setpts=(PTS-STARTPTS)/{spd},fps={fps},subtitles=filename='{esc(ass)}'"
 ff(['-f','concat','-safe','0','-i',str(lst),'-filter_threads','1','-vf',fil,'-an','-c:v','libx264','-preset','veryfast','-threads','1','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(target)])
 probe=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate,nb_frames,duration','-of','json',str(target)]))['streams'][0]
 sp.run(['ffmpeg','-v','error','-threads','1','-i',str(target),'-map','0:v','-f','null','-'],check=True)
 expected=sum(shots[i]['frames']/rate for i in sel)/spd;assert abs(float(probe['duration'])-expected)<.24 and (int(probe['width']),int(probe['height']))==(w,h)
 return dict(file=target.name,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),bytes=target.stat().st_size,fully_decoded=True,expected_seconds=expected,**probe)
alls=list(range(len(shots)));foot=[i for i in alls if shots[i]['purpose']=='feet'];fent=[];tt=0
for i in foot:dd=shots[i]['frames']/rate;fent.append((tt,tt+dd,lab(i)));tt+=dd
out=[encode('1x',alls,1,entries),encode('025x',alls,.25,entries),encode('Feet-025x',foot,.25,fent)]
(o/'MEDIA.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
