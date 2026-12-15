from render import *
a,b=read('parts.json')[int(sys.argv[1])-1]
scene(a,b)
for i in range(a,b):
 f=Path(f'tmp/video/{i:03}.mp4')
 h=probe(f)['streams'][0]
 assert int(h['nb_frames'])==blocks[i]['n'] and h['avg_frame_rate']=='30/1' and h['width']==1920
 print(f,hashlib.sha256(f.read_bytes()).hexdigest())
