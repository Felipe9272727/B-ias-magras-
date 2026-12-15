from tv import *
from PIL import Image
def setup(width=1280,sd=1536,msaa=4):
 global r,stage,H,Wd,sf
 Wd=width;H=round(Wd*9/16)
 r=Renderer(Wd,H,sd,msaa)
 stage=Stage(r)
 a.setup(Wd,H)
def sample3d(b,k):
 t,i,which,u,d,clock,sig=frame(b,k)
 stage.compose(t,i,which,u,d,clock,sig)
 return r.render(),t,i,clock
def getpic(data):
 return s.Image.frombytes(data,(Wd,H),s.ColorType.kRGBA_8888_ColorType,s.AlphaType.kOpaque_AlphaType,copy=False)
def paste(data):
 # OpenGL writes RGBA rows bottom first.
 pic=getpic(data)
 a.c.save();a.c.translate(0,H);a.c.scale(1,-1);a.c.drawImage(pic,0,0);a.c.restore()
def main(b,k,check=True):
 data,t,i,clock=sample3d(b,k)
 paste(data)
 a.c.save();a.c.scale(Wd/1280.,Wd/1280.)
 e=k/30
 drawbase(stage,b,e,t,i,clock)
 if check:
  from special import overlays
  overlays(b,stage,e,t,i,clock,data)
 v=voiceat(b,e)
 if v and v['speaker']!='Gabriel' and not (b['mode']=='split'):radio(v,e,b)
 a.c.restore()
 return a.buf
def saveframe(b,k,name,check=True,resize=0):
 view=main(b,min(max(k,0),b['n']-1),check)
 im=Image.frombuffer('RGBA',(Wd,H),view,'raw','BGRA',0,1).convert('RGB')
 if resize:im=im.resize((resize,round(resize*.5625)))
 im.save(name,quality=94)
if __name__=='__main__':
 setup(1280,1536,4)
 for key,at in [('vacuo',1.39),('previsao',1.1),('teto',6.21),('pouso6',5.56),('corre',3.18),('duas',2.),('trocou',6.3),('grudou',1.92),('terceiro',1.9)]:
  b=next(h for h in blocks if h['id']==key)
  saveframe(b,round(at*30),'tmp/qa/'+key+'.jpg',False)
