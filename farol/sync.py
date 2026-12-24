import re,json,sys,subprocess,unicodedata,difflib,os,math
from pathlib import Path
import numpy as np
def run(*cmd):
 return subprocess.check_output(cmd)
def wavfile(p,sr=24000):
 return np.frombuffer(run("ffmpeg","-loglevel","error","-i",str(p),"-ac","1","-ar",str(sr),"-f","f32le","-"),dtype=np.float32).copy()
def norm(s):
 return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()))
def spoken(s):
 return re.sub(r'\[.*?\]','',s).strip()
def transcribe():
 out=Path("out");out.mkdir(exist_ok=True)
 from faster_whisper import WhisperModel
 model=WhisperModel("base",device="cpu",compute_type="int8",cpu_threads=4)
 groups=json.load(open("script.json"))["groups"]
 cuts={}
 for index,g in enumerate(groups[:4]):
  file='take%d.mp3'%index
  a=wavfile(file,16000);duration=len(a)/16000
  if index==0:cuts["0"]=[0,0,duration];continue
  ts=list(model.transcribe(a,language='pt',word_timestamps=True,beam_size=3,condition_on_previous_text=False)[0])
  words=[w for seg in ts for w in seg.words if norm(w.word)]
  print("Faixa",index,duration,'palavras',len(words))
  source='';pos=[]
  for j,w in enumerate(words):
   s=norm(w.word);source+=s;pos.extend([j]*len(s))
  orig='';starts=[]
  for l in g['lines']:
   starts.append(len(orig));orig+=norm(spoken(l))
  seq=difflib.SequenceMatcher(None,orig,source,autojunk=False)
  match={x.a+j:x.b+j for x in seq.get_matching_blocks() for j in range(x.size)}
  print("cobertura",len(match)/len(orig))
  level=np.sqrt((a[:len(a)//160*160].reshape(-1,160)**2).mean(1))
  quiet=level<.008
  changes=np.flatnonzero(np.diff(np.r_[False,quiet,False].astype('int8'))).reshape(-1,2)/100.
  bounds=[0]
  for off in starts[1:]:
   l=max((x for x in match if x<off),default=0);r=min((x for x in match if x>=off),default=max(match))
   i1=pos[match.get(l,0)];i2=pos[match[r]]
   w1=words[i1];w2=words[i2]
   t=(w1.end+w2.start)/2
   if r-l>40:t=w1.end+(w2.start-w1.end)*(off-l)/(r-l)
   cand=[(abs(t-(b+e)/2)*.85-min(e-b,.5)*.55,(b+e)/2) for b,e in changes if abs(t-(b+e)/2)<.65 and e-b>.035]
   cut=round(min(cand)[1] if cand else t,3)
   bounds.append(cut)
   print("CUT",g['ids'][len(bounds)-1],cut,round(t,2),w1.word,'>',w2.word,orig[off:off+9],r-l)
  bounds.append(duration)
  for ii,row in enumerate(g["ids"]):cuts[str(row)]=[index,bounds[ii],bounds[ii+1]]
 json.dump(cuts,open('out/cuts.json','w'))
 print('CORTES',json.dumps(cuts,separators=(',',':')))
 for j in range(4):
  Path('take%d.mp3'%j).rename(out/('take%d.mp3'%j))
if __name__=="__main__":transcribe()