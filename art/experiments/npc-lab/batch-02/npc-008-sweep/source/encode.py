"""Produce exact normal / quarter-speed encodes from the same real Blender frame sequence."""
import subprocess,os,json
from pathlib import Path
w=Path(os.environ['NPC008_WORK']).resolve()
frames=w/'review_frames'
assert len(list(frames.glob('*.png')))==406
chapters=[('IDLE',72),('WALK / TWO CYCLES',52),('START / WALK / STOP',120),('SIGHT FLUE',80),('CHECK BRUSH',82)]
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
for mult,name in [(1,'008-sweep-1x.mp4'),(4,'008-sweep-025x.mp4')]:
 filter=['setpts='+str(mult)+'*PTS','fps=24','scale=960:720:flags=lanczos','pad=1280:720:160:0:color=0x202428',f"drawtext=fontfile={font}:text='NPC-LAB-008   IVO  /  SWEEP':fontcolor=0xe6d6ba:fontsize=22:x=27:y=29",f"drawtext=fontfile={font}:text='BLENDER WORKBENCH  /  {1/mult:g}x':fontcolor=0xbbc5c6:fontsize=16:x=27:y=h-45"]
 progress=0
 for chapter,n in chapters:
  a=progress/24*mult;b=(progress+n)/24*mult
  filter.append(f"drawtext=fontfile={font}:text='{chapter}':fontcolor=white:fontsize=18:x=27:y=65:enable='gte(t,{a:.6f})*lt(t,{b:.6f})'")
  progress+=n
 cmd=['ffmpeg','-hide_banner','-v','error','-y','-threads','1','-framerate','24','-i',str(frames/'%04d.png'),'-vf',','.join(filter),'-an','-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p','-threads','1','-movflags','+faststart',str(w/name)]
 subprocess.run(cmd,check=True)
 info=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,avg_frame_rate,nb_frames','-of','json',str(w/name)],text=True)
 print(name,info)
