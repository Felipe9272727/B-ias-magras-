import broadcast as br
from frames import *
import sys,time,hashlib,json,os
from pathlib import Path
def probe(path):
 return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_entries','stream=codec_name,nb_frames,avg_frame_rate,width,height,duration,start_time:format=size,duration',str(path)]))
def scene(j,end,out_dir='video',width=1920,sd=1536,msaa=4,rate=7400,preset='veryfast',crf=18):
 total=len(blocks);path=Path('tmp')/out_dir;path.mkdir(parents=True,exist_ok=True)
 if not hasattr(br,'stage'):br.setup(width,sd,msaa)
 t0=time.monotonic();last=t0
 for number in range(j,min(end,total)):
  b=blocks[number]
  nm=path/f'{number:03}.mp4';target=nm.with_suffix('.part.mp4')
  if nm.exists() and int(probe(nm)['streams'][0]['nb_frames'])==b['n']:continue
  start=time.monotonic()
  # Independent GOP at editorial boundaries allows frame-perfect replacement.
  cmd=f'ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt bgra -s {width}x{br.H} -r 30 -i - -filter_threads 1 -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -preset {preset} -crf {crf} -maxrate {rate}k -bufsize {int(1.56*rate)}k -g 90 -x264-params aq-mode=2:aq-strength=0.78:rc-lookahead=14:ref=2:bframes=3:b-adapt=1 -movflags +faststart -video_track_timescale 90000 {target}'
  enc=sp.Popen(cmd.split(),stdin=sp.PIPE)
  try:
   for k in range(b['n']):
    canvas=br.main(b,k,True)
    enc.stdin.write(memoryview(canvas).cast('B'))
    if time.monotonic()-last>10.:
     wr(path/'last.json',dict(block=number,k=k,n=b['n'],elapsed=round(time.monotonic()-start,2),name=b['id'],end=end));last=time.monotonic()
  finally:
   enc.stdin.close();ret=enc.wait()
  assert ret==0
  info=probe(target);v=info['streams'][0]
  assert int(v['nb_frames'])==b['n'] and v['width']==width and v['avg_frame_rate']=='30/1',(v,b['n'])
  target.replace(nm)
  dt=time.monotonic()-start
  print('%s %03d %s %.1fs %d frames %.2ffps %.1fMB elapsed %.1fs'%(time.strftime('%H:%M:%S'),number,b['id'],b['d'],b['n'],b['n']/dt,nm.stat().st_size/1e6,time.monotonic()-t0),flush=True)
if __name__=='__main__':
 if 'test' in sys.argv:
  br.setup(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
  for index in [10,12,17,25]:
   b=blocks[index];t=time.time()
   for k in range(7):br.main(b,(k*23)%b['n'])
   print(index,7/(time.time()-t),flush=True)
 else:
  scene(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else 'video',*map(int,sys.argv[4:]))
