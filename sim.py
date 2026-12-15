import ctypes as ct, numpy as np, time
from grid import *
lib=ct.CDLL('./tmp/e.so');V=ct.c_void_p;I=ct.c_int
for name,rest,args in [('create',V,[I,I]),('destroy',None,[V]),('run',None,[V,V,I]),('current',I,[V]),('ne',I,[V]),('ns',I,[V]),('data',V,[V]),('ev',V,[V]),('getstate',None,[V,V])]:
 f=getattr(lib,name);f.restype=rest;f.argtypes=args
lib.load()
ekeys='bump wall jump land spin boost cut drag slip turn leech leap goal pad tax launch cone save lap catchup'.split()
def pack(d):return [pace.index(d['ritmo']),lanes.index(d['linha']),moves.index(d['acao'])]
class Race:
 def __init__(self,sd=seed,record=True):
  self.h=lib.create(sd,record);self.rules=[];self.steps=[];self.sd=sd
 def __del__(self):lib.destroy(self.h)
 @property
 def frame(self):return lib.current(self.h)
 @property
 def t(self):return self.frame/60
 def status(self):
  q=np.zeros((10,9),'d');lib.getstate(self.h,q.ctypes.data);return q
 def order(self):return self.status()[:,3].argsort().tolist()
 def events(self):
  n=lib.ne(self.h)
  if not n:return []
  rows=np.frombuffer(ct.string_at(lib.ev(self.h),n*32),dtype='i4,i4,i4,i4,f8,f8')
  return [(int(f),ekeys[k],int(i),int(j),round(float(a),4),round(float(b),4))for f,k,i,j,a,b in rows]
 def log(self):
  n=lib.ns(self.h);return np.frombuffer(ct.string_at(lib.data(self.h),n*4),'f').reshape(-1,10,24)
 def run(self,decisions,rule=None):
  if rule:assert rule not in self.rules and len(self.steps)%3==0;self.rules.append(rule)
  a=np.array(decisions,np.int32)
  assert a.shape==(10,3) and np.all(a>=0) and np.all(a<[4,5,5])
  self.steps.append(dict(f=self.frame,rules=self.rules[:],choices=a.tolist(),order=self.order()))
  lib.run(self.h,a.ctypes.data,codes.index(rule) if rule else -1)
 def save(self,base):
  base=Path(base);base.mkdir(exist_ok=True)
  np.save(base/'frames',self.log())
  wr(base/'events.json',self.events());wr(base/'steps.json',self.steps);wr(base/'status.json',self.status().tolist())
if __name__=='__main__':
 import sys,collections
 sd=seed+(int(sys.argv[1]) if len(sys.argv)>1 else 0)
 rng=np.random.default_rng(sd)
 r=Race(sd);print(r.order());rules=rng.permutation(codes)[:5].tolist();t=time.time()
 for j in range(18):
  dec=np.stack([rng.choice(3,size=10,p=[.03,.29,.68]),rng.integers(0,5 if j%3==2 else 4,10),rng.integers(0,5,10)],axis=-1)
  rule=rules[j//3-1] if j and j%3==0 else None
  r.run(dec,rule)
  x=r.status();order=r.order()
  print(j,round(r.t,2),rule or '',','.join(str(round(x[i,0]-x[order[0],0]))for i in order),np.rint(x[:,2]).astype(int).tolist())
 print('dur',time.time()-t,'s',np.round(r.status()[:,6],3))
 print(collections.Counter(x[1]for x in r.events()))
 z=r.log();print('avg gap',np.median(np.max(z[:,:,0],1)-np.min(z[:,:,0],1)),'max_h',z[:,:,4].max(),'speed',z[:,:,2].max(),'changes',np.sum(z[1:,:,13]!=z[:-1,:,13])//2,'stops',np.sum(z[140:-500,:,2]<5))
 r.save('tmp/demo')
