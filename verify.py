from sim import *
import hashlib,collections
base=Path('official');z=np.load(base/'frames.npy')
ev=read(base/'events.json');st=read(base/'steps.json');status=np.array(read(base/'status.json'));ds=read('decisions.json');rl=read('rules.json')

if __name__=='__main__':
 r=Race()
 for j,u in enumerate(st):
  assert u['order']==r.order()
  r.run(u['choices'],rl[j//3-1]['regra'] if j and j%3==0 else None)
 assert np.allclose(r.status(),status) and np.allclose(z,r.log(),atol=.0001)
 print('Race OK',len(z),len(ev))
