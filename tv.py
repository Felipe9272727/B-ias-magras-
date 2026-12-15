"""GP do Pastel • Felipex007. Broadcast language at a virtual 1280 x 720."""
from frames import *
from course import X
import arte as a
from arte import s,rad,lin,box,ell,line,poly,push,pop,txt
from scipy.io import wavfile
from functools import lru_cache
import random,re
Y='ffdb32';R='ff3c61';T='50ffe1';C='49dcff';W='fff9e8';B='121832';D='0b1128';G='a6ff4d';F='384367';P='e885ff';F1='171d36'
navy='ec101429';ash='acb8dc';sunny='ffc029'
namesUP=list(map(str.upper,names))
def dark(i):return 'ffffff' if i==4 else D
def inked(text,x,y,size,col=W,mx=1200,outline=10,anchor=.5,f=0,shade=D):
 txt(text,x+1.5,y+4,size,shade,f,anchor,mx,outline+1.5);txt(text,x,y,size,shade,f,anchor,mx,outline);return txt(text,x,y,size,col,f,anchor,mx)
def fm(t,size,f=1):return a.font(size,f).measureText(t)
def rgba(c,z):
 return (round(255*clamp(z))<<24)+int(c[-6:],16)
def card(x,y,w,h,c,rounds=12,border=0,outline=D):
 if border:box(x-border,y-border,w+2*border,h+2*border,outline,rounds+border)
 box(x,y,w,h,c,rounds)
def slant(x,y,w,h,col,j=10):
 poly([(x+j,y),(x+w+j,y),(x+w,y+h),(x,y+h)],col)
def speedbar(x,y,w,h,col,n=3):
 for j in range(n):slant(x+j*w,y,w*.64,h,col,h*.53)
def square(x,y,r,c,w=0):ell(x,y,r,r,c,w)
def check(x,y,z,n=4,m=2,c=W):
 for j in range(n):
  for k in range(m):
   if (j+k)%2==0:box(x+z*j,y+z*k,z+.5,z+.5,c)
def logo(x,y,k=1):
 push(x,y,k,-3)
 slant(-83,-22,154,41,D,14);speedbar(-106,-20,10,36,Y,2)
 txt('FELIPEX',-14,10,30,W);txt('007',40,10,30,Y)
 pop()
def words(t,x,y,z,w,c=W,row=1.12,anc=0,f=1):
 lines=wrap(t,z,w,f)
 for j,l in enumerate(lines):txt(l,x,y+z*row*j,z,c,f,anc,w)
 return len(lines)
@lru_cache(550)
def wrap(t,z,w,f=1):
 ret=[];l=''
 for word in t.split():
  r=(l+' '+word).strip()
  if l and fm(r,z,f)>w:ret.append(l);l=word
  else:l=r
 return ret+[l]
def popscale(x,k=1):
 return max(.008,k*(1-exp(-14*max(0,x))*cos(max(0,x)*17.25)))
def pulse(x,d,dt=.22):return smth(min(x/dt,(d-x)/dt))
def jump(x,d):
 return max(.01,(1-exp(-12.*max(0,x))*cos(17*max(0,x)))*smth((d-x)/.19))
def badge(x,y,k,text,bg=Y,col=D,size=18,mx=420):
 w=min(mx,fm(text,size,1))+30
 push(x,y,k)
 card(-w/2,-size*.94,w,size*1.79,bg,7,3)
 txt(text,0,size*.29,size,col,1,.5,w-16);pop()
def poster(text,t,d,col=Y,label=None,x=640,y=632,size=57,mx=790,rot=-2.2):
 if t<0 or t>d:return
 push(x,y+32*(1-pulse(t,d)),jump(t,d),rot+.61*sin(t*4))
 if label:badge(0,-size*.78,1,label,D,W,17,mx)
 inked(text,0,size*.39,size,col,mx,10 if size<70 else 13);pop()
def circ(x,y,z,rot=0,c=Y,r=19):
 push(x,y,z,rot)
 for q in range(0,360,45):
  push(0,0,1,q);line(0,-r,0,-r*1.46,c,2.6);pop()
 pop()
def star(x,y,r,col):
 poly([(x+r*(1 if i%2==0 else .49)*sin(i*pi/5),y-r*(1 if i%2==0 else .49)*cos(i*pi/5)) for i in range(10)],col)
def bolt(x,y,r,col=Y):
 push(x,y,r)
 poly([(1,-14),(10,-14),(3,-3),(10,-3),(-8,15),(-4,2),(-10,2)],col)
 pop()
def icon(j,x,y,sz=1,c=Y):
 push(x,y,sz)
 if j==0:bolt(0,0,.99,c)
 if j==1:
  for k in range(3):
   line(-11,-8+8*k,11,-8+8*k,c,5)
   box((-6 if k==1 else 3)-1.7,-11+8*k,3.4,6,D)
 if j==2:
  square(0,0,12,c,3)
  poly([(-16,5),(-24,18,23,-3,15,-6)],c,2,False)
  square(-3,-4,2.5,c);square(4,2,2,c)
 if j==3:
  for k in (-1,1):
   push(0,0,1,0 if k==1 else 180)
   line(-12,-5,12,-5,c,3.7);poly([(5,-12),(14,-5),(5,1)],c);pop()
 if j==4:
  poly([(-10,12),(-10,7),(10,1),(-10,-3),(10,-9),(10,-12)],c,3.6,False)
 pop()
def medal(x,y,r):
 push(x,y,r)
 for j in (-1,1):
  ell(18*j,-6,10,9,Y,5);line(22*j,1,12*j,8,Y,4)
 poly([(-17,-18),(17,-18),(16,15,0,13),(-17,11,-17,-18)],Y)
 box(-4,11,8,10,sunny);box(-13,19,26,6,Y,2);star(0,-5,8,D)
 pop()
def receipt(x,y,k,rot,z,no,driver):
 push(x,y,k,rot)
 poly([(-116,-75),(119,-75),(119,74)]+[(119-13*j,74+(6 if j%2 else 0))for j in range(1,19)],D)
 poly([(-121,-78),(113,-78),(113,72)]+[(113-13*j,72+(6 if j%2 else 0))for j in range(1,19)],'fff5d3')
 txt('PASTEL DO SEU ZÉ',-3,-44,27,D);line(-99,-32,96,-32,D,1.3)
 txt('BATIDAS',-98,-6,16,D,2,0);txt('x'+str(no),90,-5,18,D,1,1)
 txt('NOME',-98,19,16,D,2,0);txt(driver.upper(),92,19,17,D,1,1,109)
 line(-99,29,97,29,D,1)
 box(-69,35,138,31,'fff5d3',2,2);txt('NO FIADO',1,59,24,'b23229')
 pop()
# Unique silhouettes match the helmet, even at cell-phone size.
def bot(i,x,y,k=1,mouth=0,emotion=0,t=0):
 color=colors[i];shade=stripes[i]
 push(x,y,k,3.6*sin(t*5.8+i))
 for h in [-1,1]:
  card(48*h-10,-12,20,33,shade,8,5)
 card(-52,-43,104,87,color,31,6)
 if i==0:
  crown=[(-29,-43),(-33,-72),(-15,-59),(0,-78),(14,-59),(32,-74),(27,-43)]
  poly(crown,D,9);poly(crown,Y);line(-24,-47,24,-47,'ed9531',6);square(0,-58,4,R)
 elif i in (1,3):
  for h in (-1,1):
   ear=[(h*6,-37),(34*h,-66),(44*h,-29)]
   poly(ear,D,8);poly(ear,color);poly([(18*h,-38),(32*h,-54),(37*h,-35)],'f7afaf' if i==3 else W)
 elif i==2:
  line(2,-38,11,-62,D,9);square(12,-65,13,D);square(12,-65,8,T)
 elif i==4:
  fin=[(-26,-36),(-18,-68),(12,-64,26,-36)]
  poly(fin,D,8);poly(fin,color);line(-16,-60,-20,-43,W,4)
 elif i==5:
  ell(0,-43,39,19,D);ell(0,-42,35,15,R)
  box(-43,-48,95,14,D,7);box(-37,-45,84,8,'ff5248',5);square(0,-60,5,Y)
 elif i in (6,7):
  for h in (-1,1):
   ht=42 if i==6 else 35
   push(22*h,-35,1,14*h);card(-9,-ht,18,ht+4,color,9,5);box(-4,-ht+5,8,ht-11,W,4);pop()
  if i==6:
   poly([(-14,-34),(-21,-48),(1,-42),(20,-49),(15,-29),(0,-39)],R);square(0,-38,6,W)
  else:
   for h in (-1,0,1):square(14*h,-40,10,W)
 elif i==8:
  for h in (-1,1):
   line(0,-65,16*h,-43,D,5);square(14*h,-44,13,D);square(14*h,-44,10,'fd2e4a');square(14*h-3,-48,3,W)
  push(8,-64,1,-28);ell(0,0,15,6,'39c872');pop()
 else:
  card(-27,-75,54,34,B,5,4);box(-27,-53,54,10,R);card(-39,-45,78,10,D,5,3)
 card(-45,-30,90,65,D,24,2)
 line(-29,-23,-10,-23,'394069',3)
 if (t+i*.45)%3.31>.107:
  for h in [-1,1]:
   if emotion==2:
    line(20*h-7,2,20*h,-5,T,5);line(20*h,-5,20*h+7,2,T,5)
   else:
    push(h*19,-2,1,-24*h if emotion==1 else 0)
    ell(0,0,5.54,10.2,T);square(-1,-5,2,W)
    pop()
 else:
  for h in (-1,1):line(h*19-6,0,h*19+6,0,T,5)
 if mouth>.11:ell(0,15,8,3.8+mouth*6,T)
 elif emotion==1:line(-7,15,7,15,T,4)
 else:poly([(-10,12),(0,23,10,12)],T,4,False)
 pop()
@lru_cache(220)
def envelope(src):
 return np.array(read('levels.json')[src])
def voiceat(b,e):
 for q in b['talk']:
  if q['at']-.135<=e<q['at']+q['dur']+.119:return q
def radio(q,e,b):
 i=names.index(q['speaker']);src=q['src'];cl=colors[i]
 delta=e-q['at'];d=q['dur']
 env=envelope(src);m=env[int(clamp(delta*60,0,len(env)-1))]
 popin=jump(delta+.142,d+.26)
 push(32+round(-325*(1-pulse(delta+.14,d+.27,.23))),610,1,-.55)
 # driver's speech bubble, a sound cue and only the name
 card(38,-38,258,92,D,22,3,W)
 poly([(54,43),(67,73),(100,46)],W);poly([(59,43),(68,66),(96,44)],D)
 card(49,-29,237,42,cl,13)
 txt(namesUP[i],108,2,24,dark(i),1,0,169)
 txt('RÁDIO',114,38,15,W,1,0)
 for j in range(15):
  amp=(env[int(clamp(delta*60+j-7,0,len(env)-1))]if 0<delta<d else .02)
  h=3+amp*18
  box(183+j*6.5,31-h*.5,3.8,h,cl,1.92)
 square(45,1,58,D);square(45,1,54,W);square(45,1,49,cl)
 bot(i,45,-1+2.88*sin(7*e),.783,m,int(i in (1,3,4)),e)
 pop()
def tower(b,e,t,i,mode):
 old=clamp(t-.32,0,500.45)
 tick=floor(t/.65)*.65
 if t>=498.81 or b['id']=='passou':tick=t
 # standings sample and a short focus row with exact rank tied to the camera
 n=int(clamp(round(tick*20),0,10009))
 order=bypos[n];lapno=int(clamp(bisect_right(turns,t),1,6))
 col=[Y,T,'ff9c42',P,'ff91c5',R][lapno-1]
 y0=23
 push(25,y0)
 slant(-6,3,190,42,D)
 slant(-5,0,191,40,col)
 check(11,8,8,4,3,D)
 txt('VOLTA' if lapno<6 else 'ÚLTIMA',49,28,20,D,1,0,76)
 txt(str(lapno),141,30,32,D,0,.5)
 txt('/6',163,28,22,D)
 for j in range(3):
  who=int(order[j]);cl=colors[who]
  yy=46+j*33
  box(0,yy,179,30,'dd0b1128',5)
  box(0,yy,33,30,cl,5)
  txt(str(j+1),16,yy+23,21,dark(who),1)
  txt(namesUP[who],44,yy+22,19,W,1,0,126)
  if i==who:poly([(171,yy+7),(171,yy+23),(162,yy+15)],Y)
 if int(bisect_right(turns,t))<6 and t>1.2:
  k=int(order[9])
  box(0,149,179,32,'e40a1029',6);box(0,149,34,32,'fd3f57',6)
  txt('10',17,172,19,W,1);txt(namesUP[k],44,172,18,colors[k] if k!=4 else '82a5ff',1,0,121)
  if t<5.8:txt('ESCOLHE A LEI',87,201,15,D,1,.5,172,3);txt('ESCOLHE A LEI',87,201,15,Y,1,.5,172)
 pop()
def trackcoord(s):
 v=X[int(s%L)];return (v[0]*.195,v[1]*.192)
points2=[trackcoord(s)for s in range(0,L,10)]
def mapview(x,y,k,me,t,scale=1):
 # transparent live minimap with high-contrast curve and focus marker.
 push(x,y,scale)
 poly(points2,'d2091027',11);poly(points2,'fff6dc',5)
 for j,u in enumerate([0,990,2010]):
  a1,a2=trackcoord(u)
  if j:square(a1,a2,3.6,Y)
  else:box(a1-3,a2-7,6,14,D);check(a1-3,a2-7,3,2,4,W)
 for j in range(9,-1,-1):
  ii=int(np.argmin(abs(me[:,13]-j)))
  if ii==k:continue
  a1,a2=trackcoord(me[ii,0]);square(a1,a2,5,D);square(a1,a2,3.3,colors[ii])
 a1,a2=trackcoord(me[k,0]);square(a1,a2,9,D);square(a1,a2,6.3,colors[k]);square(a1,a2,9,W,1.8)
 pop()
def ruleicons(b,t):
 n=int(clamp(bisect_right(turns,t)-1,0,5))
 if n==0:return
 w=n*29+15
 push(1163,160)
 box(-w/2,-17,w,34,'dd10162f',11)
 for j in range(n):icon(j,(j-(n-1)*.5)*29,0,.76,[Y,'ff9465',P,T,'ff688c'][j])
 pop()
def gauge(b,sn,t,i,e,side=1):
 cur=sn.q;v=round(cur[i,2]*3.6)
 r=cur[i];p=int(r[13])+1;n=namesUP[i];cl=colors[i]
 push(1248,678)
 slant(-222,-71,207,72,'ed09122a',17)
 slant(-227,-110,216,37,cl,11)
 txt(str(p),-199,-82,28,dark(i),1);square(-182,-98,3.1,dark(i),2)
 txt(n,-161,-83,21,dark(i),1,0,141)
 txt(str(v),-79,-19,55,W,0,1)
 txt('KM/H',-65,-19,17,ash,1,0)
 for j in range(18):
  x=-203+10*j
  slant(x,-12,8,5,('ff4d69' if j>14 else Y if j>11 else T)if v>j*11.5 else '485270',2)
 ao=None
 if abs(r[9])>.16:ao='RODOU!',R
 elif r[4]>.28:ao=('NO AR   %.1f m'%r[4]).replace('.',','),P
 elif r[18]>1:ao='ROUBO',P
 elif r[21]>.5:ao='TURBO DO 10º',Y
 elif r[12]>.8:ao='TURBO',C
 elif r[15]:ao='ESCUDO',T
 elif r[14]:ao='VÁCUO',T
 if ao:
  msg,col=ao
  w=max(72,fm(msg,16)+26)
  slant(-w-5,-144,w,29,D,8);txt(msg,-w*.5,-123,16,col,1)
 pop()
def labels(stage,b,t,e,i):
 which=stage.what.lstrip('!')
 if which in ['linha','foto','disputa','final','largada','ilha','rosto','olho','box','cara','grid','lateral','lado','roda','passa']:return
 q=stage.q
 def xy(j):
  sx,sy,h=S(stage.r,*worldpos(q[j],2.49))
  return sx,sy,h
 leader=int(q[:,13].argmin())
 candidates=[i,leader]+list(np.argsort(abs(q[:,0]-q[i,0])))
 used=[];done=set()
 for j in candidates:
  if j in done:continue
  done.add(j)
  if i==j and which in ('atrás','seguir','turbo','chase','pov','chao','capo','frente','pato','rastro'):continue
  x,y,h=xy(j)
  if not 8.0<h<59. or not 105<y<491 or not 236<x<1030:continue
  n=namesUP[j];size=18 if i==j else 16
  w=fm(n,size)+24
  if any(abs(bx-x)<(bw+w)*.5+14 and abs(by-y)<51 for bx,by,bw in used):continue
  col=colors[j]
  if which in ('cima','helicoptero','aerea','alto','grupo','disputa','feira','meio'):y-=26 if h<22 else 34
  else:y-=9
  used.append((x,y,w))
  push(x,y)
  tri=D if j!=i else col
  if i==j:
   card(-w/2,-31,w,29,col,7,3,D)
   box(-w/2,-6,w,5,col,2)
   poly([(-7,-3),(0,6),(7,-3)],col)
   txt(n,0,-10,size,dark(j),1)
  else:
   card(-w/2,-30,w,27,'e20e1632',7)
   box(-w/2+3,-7,w-6,4,col,2)
   poly([(-5,-6),(0,1),(5,-6)],col)
   txt(n,0,-11,size,W,1)
  pop()
  if len(used)>=(2 if which not in ['cima','alto','grupo','aerea'] else 3):break
def camera(b,stage,t,i,e):
 # Sound-first cuts. The driver tag only appears when the angle changes car.
 active=next(h for h in b['shots'] if h['first']<=round(e*30)<h['last'])
 if stage.what.lstrip('!')=='pov':
  push(640,701)
  box(-101,-37,202,41,D,12)
  square(-71,-18,6,R if e%.8>.22 else 'ad3d67')
  txt('A BORDO',-52,-11,18,W,1,0);txt('#'+str(numbers[i]),56,-11,18,colors[i],1)
  pop()
 if e<1.7 and b['art'] in ('sessenta','coroa','feira','pato','asa','cientista','ponte','perseguir','deolho','caça','apareceu','sol','murofim','azul','nitro','dupla'):
  if not voiceat(b,e)or voiceat(b,e)['speaker']=='Gabriel':
   msg=road(stage.q[i,0]);badge(150,660,jump(e,1.7),msg.upper(),D,W,17,204)
def flare(t,amount=1,col='fffbd7'):
 if t<0 or t>.19:return
 box(0,0,1280,720,rgba(col,(1-t/.19)**3*.675*amount))
def streaks(t,amp=1):
 if amp<.04:return
 for j in range(21):
  a1=(j*.863+1.24)%6.283
  d=(t*1.85+j*.192)%1
  xs=cos(a1)*755;ys=sin(a1)*411
  w=1.27+sin(2.7*j)
  u=.74+d*.52
  poly([(640+xs*u,359+ys*u),(640+xs*(u+.282),356+ys*(u+.282)),(640+xs*(u+.251),360+w+ys*(u+.251))],rgba(W,amp*.58))
def snapnote(t,label,fg=Y):
 push(640,62,jump(t,2.15),-2)
 w=fm(label,24)+49;slant(-w/2-9,-23,w,47,D,13);txt(label,-1,10,24,fg,1)
 pop()
def vignette():
 box(0,0,1280,720,rad(640,329,762,'00050b21','00050b21','31030a1d'))
 box(0,557,1280,163,lin(0,557,0,720,'00061625','1c061625','52061126'))
def drawbase(stage,b,e,t,i,clock):
 mode=b['mode'];key=b['art'];dur=b['d'];q=stage.q
 vignette()
 if mode in ('grid','intro','tease','limpo','podio','prize','split','foto','luz') or mode.startswith('lei'):return
 if mode in ('replay','arquivo','dialogo'):
  if mode!='dialogo':
   slant(33,24,162,41,D)
   slant(31,22,151,39,Y)
   poly([(51,30),(51,53),(68,41)],D);txt('REPLAY',115,52,29,D)
  if key not in ('nota','maps','quatro','danca','teto2','rebatida','arquivo'):gauge(b,stage,t,i,e)
  if key in ('teto2','saída','combo','como','poronde','44m'):labels(stage,b,t,e,i)
  return
 if key in ['foto','ganhou6']:return
 if key not in ['final','caldo','todas','estrategia','racha','aposta','vota','danca']:tower(b,e,t,i,mode)
 else:badge(115,55,1,'ÚLTIMA VOLTA' if b['act']==6 else 'VOLTA '+str(b['act']),D,Y,18)
 if key not in ('roubofim','final','todas','estrategia','racha','aposta','passoufeira','fita1','fita2','fita3','fita4','maps','vota','teto2','previsao2','danca','conta2','conta4','barraca','azul','ganhou','murofim','nitro'):
  mapview(1161,78,i,q,t)
  ruleicons(b,t)
 if key not in ['danca','final','todas','estrategia','racha','vota']:gauge(b,stage,t,i,e)
 if key not in ['dupla','danca','troca','barraca','todas','vota','quem','onibus','caça','caiu','duelo','semuso','vaga','ganhou','tres','dupla','duelo','lider9','roubofim','murofim','nitro','vermelha','corre']:labels(stage,b,t,e,i)
 camera(b,stage,t,i,e)
 if stage.what.lstrip('!') in ('seguir','atrás','turbo','rastro','pov','meio','frente'):
  streaks(clock,smth((q[i,2]*3.6-148.)/30.)*.65)
