from pathlib import Path
import ast
D=Path(__file__).resolve().parent
src=D.parents[1]/'marek-R3-recovery-20270102'/'motion'/'build_marek_camera.py'
b=src.read_text('utf8')
b=b.replace('capture-stage-marek-camera','capture-stage-vesna-camera',1).replace("scratch/ruta-R3-recovery-20270102/motion/capture-stage-ruta-camera","scratch/marek-R3-recovery-20270102/motion/capture-stage-marek-camera").replace('ca23f46d784080ed8392dda81ce34b421785ba9c834d66ce03c03d4bc00323b9','e615c1fbc2600c4cf59c328ae635772fd63d618b1d115f918291e393d0baf23e').replace('LAB-004','LAB-005').replace("tofile='marek/GalleryCapture.java'","tofile='vesna/GalleryCapture.java'")
a=b.index("replace='''");z=b.index("'''",a+11)+3
b=b[:a]+"""replace='''// LAB-005 camera-only choices, previous modes unchanged.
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
 double rad=Math.toRadians(ang);var eye=target.add(Math.sin(rad)*r,lift,Math.cos(rad)*r);'''"""+b[z:]
ast.parse(b);(D/'build_vesna_camera.py').write_text(b,'utf8')
