"""A small island in the south Atlantic. All scenery is modelled in metres."""
from mesh import *
from course import X,pt,H,ang,grade,bank,left,right,curv,L
import random,os,time
rng=random.Random(221)
pkr=rng.choice;rf=rng.uniform
soda='288bdd 48f1df fee142 ff385d ff8538 15db7f bf63ea 466cfc'.split()
painted='f56759 f5c050 fff0a5 ccecdd fda892 dbe8ff fff5d4 5ecad8 f7eac5 7e9dea'.split()
roofs='dc4b3e b65236 f4734e 268696 456395 397889'.split()
leaf='008452 0da657 3ca73c 46cd6e 6bc436 018a66'.split()
blues='475280 283770 113877'.split()
brown='9f5534'; cream='ffe4b1'; cement='c8cfe0';sea='229fa6'
up=(0,1,0)
def here(s,d=0,h=0,upright=False):
 i=int(s%L);return plane(pt(s,d,h),ang[i]+curv[i]*(s%1),0 if upright else grade[i],0 if upright else bank[i])
def at(g,s,d=0,h=0,upright=False):return g.move(tf=here(s,d,h,upright))
def quad(g,s,t,d,e,y,col,m=0,key=None):
 g.add([pt(s,d,y),pt(s,e,y),pt(t,e,y),pt(t,d,y)],col,m,up,key)
def outline(g,a,b,r,l,h,col,m=0,n=None):
 g.add([a,b,r,l],col,m,n)
def ribbon(g,s,t,a,b,c,d,y,z,col,m=0,key=None):
 g.add([pt(s,a,y),pt(s,b,y),pt(t,d,z),pt(t,c,z)],col,m,up,key)
def strip(g,s,t,a,b,y,z,col,m=0,key=None,out=1):
 n=(sin(ang[s])*out,0,-cos(ang[s])*out)
 vs=[pt(s,a,y),pt(t,b,y),pt(t,b,z),pt(s,a,z)]
 if out>0:vs=[vs[i]for i in (1,0,3,2)]
 g.add(vs,col,m,n,key)
def sidebanner(g,s,t,sign,key,y=.14,z=1.09,inset=.0):
 arr=right if sign>0 else left
 a=arr[s%L]+inset*sign;b=arr[t%L]+inset*sign
 strip(g,s,t,a,b,y,z,'ffffff',1,key,sign)
def billboard(g,x,y,z,w,h,key,facing=-1,frame=ink):
 g.cube(x,y,z,w+.24,h+.24,.22,frame)
 g.card(x,y,z+facing*.119,w,h,key,facing)
def roads(g,s0,t0):
 for s in range(s0,t0,2):
  t=s+2;i=t%L;bridge=942<=s<1340
  lo,hi=left[s],right[s];l,r=left[i],right[i]
  tar='4b5265' if not bridge else '515c70'
  gap0=min(hi-.01,8.12);gap1=min(r-.01,8.12)
  ribbon(g,s,t,lo-.16,gap0,l-.16,gap1,0,0,tar,6)
  if max(hi,r)>8.11:
   # The square on the right peels off into a paved fairground.
   ribbon(g,s,t,gap0,hi+.15,gap1,r+.15,.001,.001,'d0815c' if s%4==0 else 'cf7659',6)
   if hi>10:
    strip(g,s,t,8.19,8.19,.002,.033,white)
    for j in range(4):
     k=8.18+2.67*j+.68*(s%4)
     if k+.10<min(hi,r):quad(g,s,t,k,k+.065,.014,'a15d49')
   if hi>13 and s%8==0:
    for n in (0,1,2):
     f=s+n*.6+1.5
     for sg in (-1,1):
      g.add([pt(f,14.,.026),pt(f+.47,14.,.026),pt(f-.23,14.+sg*1.7,.026),pt(f-.7,14.+sg*1.7,.026)],'ffdf94',0,up)
  else:ribbon(g,s,t,gap0-.005,hi+.15,gap1-.005,r+.15,0,0,tar,6)
  if s%10<4:
   for e in (-2.62,2.62):quad(g,s,t,e-.067,e+.067,.019,'b2b8c2',1)
  if abs(curv[s])>.0045:
   d=max(-2.5,min(2.5,curv[s]*155))
   dd=max(-2.5,min(2.5,curv[i]*155))
   for e in (-.9,.96):ribbon(g,s,t,d+e,d+e+.34,dd+e,dd+e+.34,.011,.011,'3e475b',6)
  for side,o,v in [(-1,lo,l),(1,hi,r)]:
   whiteL='fef4cf'
   btn=('ec2747' if s%4 else whiteL)
   for e,f,a,b,h,yy in [(.97,1.111,.014,.014,whiteL,1),(.097,.67,.068,.014,btn,0),(.67,.86,.017,.017,'293452',0)]:
    if side==1 and o>9 and e==.97:continue
    ribbon(g,s,t,o-side*e,o-side*f,v-side*e,v-side*f,a,a,h,yy)
   if side>0 and o>9 and s%6<4:quad(g,s,t,7.17,7.38,.026,'fff3a1')
   base='c6d8e8' if bridge else 'effaff'
   if s<162 or s>=2800:base='20376b'
   elif (s%16)<8:base='12a6b7' if 2000>s>900 else 'f24450'
   strip(g,s,t,o,v,-.09,1.14,base,0,None,side)
   strip(g,s,t,o-.017*side,v-.017*side,.067,.26,'162341',0,None,side)
   ribbon(g,s,t,o,o+.42*side,v,v+.42*side,1.14,1.14,'f1eee3')
   strip(g,s,t,o+.42*side,v+.42*side,-.09,1.14,'7987a3',0,None,-side)
   if s%6==0 and bridge:
    with at(g,s,o+.19*side):
     g.cube(0,1.62,0,.21,1.23,.23,red)
     g.cube(0,2.28,0,.24,.18,.23,white,1)
   if bridge:strip(g,s,t,o+.04*side,v+.04*side,1.83,1.98,red,0,None,side)
   if s%8==0 and s+8<=L:
    choose=['gp','felipe','pe','turbo','volta','caldo','box','pneu','segura','feira','pato']
    if 2120<s<2532:choose=['feira','caldo','cinco','market']
    if 1380<s<1925:choose=['serra','pe','wall','turbo']
    if s<165 or s>2750:choose=['gp','felipe','checker','volta']
    key=pkr(choose)
    for b0 in ([s] if (s>165 and s<2750 and (key not in ["checker"]))else (s,s+4)):
     sidebanner(g,b0,b0+4,side,key,.27,1.09,-.034)
  if s%10==0 and 1140<s<1260:
   quad(g,s,t,-5.95,5.95,.024,'fac11f' if s>1240 else '8a95a6')
 for ss in range(s0,t0):
  for loc,d in [(121,4.62),(765,-4.62),(1585,0),(2805,4.62),(1258,0)]:
   if ss==loc:
    w=5.84 if ss==1258 else 2.13
    with at(g,ss,d):
     g.cube(0,.033,0,w*2+.38,.06,6.45,'0f2740')
     for side in [-1,1]:g.cube(side*(w+.031),.081,0,.11,.027,6.32,'53fbff',1)
     for c in range(-2,3):
      base=c*1.22
      g.add([(-w,.068,base-.605),(w,.068,base-.605),(w,.068,base+.605),(-w,.068,base+.605)],'2470ec' if ss!=1258 else 'fc4274',1,up)
      for side in [-1,1]:
       g.add([(0,.079,base-.057),(0,.079,base+.59),(w*side,.079,base+.048),(w*side,.079,base-.59)],'89fcff' if ss!=1258 else 'ffffde',1,up)
  if ss==0:
   for s in [-1,0]:
    for x in range(30):
     d=(x-15)*.52
     quad(g,s*.52,(s+1)*.52,d,d+.52,.036,'fffaf0' if (x+s)%2==0 else '131321',1)
   for j in range(10):
    x=-3.8-5*(j//2)-.88*(j%2);d=(-1 if j%2==0 else 1)*2.47
    for e in [-1,1]:quad(g,x+1.1,x+2,d+e*1.45-.061,d+e*1.45+.061,.028,'fff3cc')
    quad(g,x+1.95,x+2.10,d-1.5,d+1.5,.028,'fff3cc')
def extent(s,side):
 j=s%L
 if 942<=j<1340:return .57
 if j<165 or j>2760:return 28
 if 475<j<725:return 17
 if 2050<=j<=2500:return 32 if side==-1 else 22
 return 20+min(15,32*exp(-((j-1670)/240)**2))
def ground(g,s0,t0):
 for s in range(s0,t0,2):
  t=s+2;i=t%L;bridge=942<=s<1340
  for side,arr in [(-1,left),(1,right)]:
   u,v=arr[s],arr[i]
   if bridge:
    strip(g,s,t,u+.54*side,v+.54*side,-1.36,.02,'61769a',0,None,-side)
    strip(g,s,t,u+.545*side,v+.545*side,-.54,.015,'e84849',0,None,-side)
    if s%24==0:
     with at(g,s,side*5,0,True):g.cyl(0,-12,0,1.,22.,'acb7c7',0,count=8)
    continue
   grass='46b96a' if s<2050 else '64c655'
   grass2='70cb57' if s%12<6 else '70c155'
   if s<162 or s>2770:grass=grass2='8ca0b3'
   if 668<s<946:grass=grass2='ffcf80'
   if 2160<=s<2492:grass=grass2='d89967'
   w=extent(s,side);x=extent(t,side)
   if x<1:x=w
   if abs(curv[s])>.012:w=min(w,20);x=min(x,20)
   a=u+side*w;b=v+side*x
   ribbon(g,s,t,u-.12*side,u+side*2.93,v-.12*side,v+side*2.93,-.093,-.093,grass2,6)
   ribbon(g,s,t,u+side*2.93,a,v+side*2.93,b,-.088,-.088,grass,6)
   p=pt(s,a,-.088);q=pt(t,b,-.088)
   u1=pt(s,a+side*3);v1=pt(t,b+side*3)
   low=(u1[0],-.31,u1[2]);low1=(v1[0],-.31,v1[2])
   g.add([p,q,low1,low],('f8cb87' if H[s]<6 else ('896078' if (s//6)%2 else 'a57574')),0,(side*(-sin(ang[s])),.51,side*cos(ang[s])))
   # keep the island solid at seams
   if s%8==0:g.add([p,low,(pt(s)[0],-.6,pt(s)[2]),pt(s,0,-.19)],'875d67')
  if bridge:ribbon(g,s,t,-8,8,-8,8,-1.37,-1.37,'405073')
def palm(g,k=1):
 with g.move(ry=rf(0,6.28),k=k):
  sl=rf(-1,1);a=rf(5.68,8.05)
  g.beam((0,-.75,0),(sl,a,0),.32,'a55839',0,7,.189)
  for i in range(4):
   h=(i+1)*a/5
   g.cyl(sl*h/a,h,0,.32-.018*h,.22,'de8046',0,count=6)
  with g.move(sl,a,0):
   for i in range(8):
    with g.move(ry=i*.785,rz=rf(-.23,.31)):
     y=rf(.25,1.4);d=rf(3.42,4.7);c=pkr(leaf)
     for sign in [-1,1]:
      g.add([(0,0,0),(1.97,y-.39,.75*sign),(d,y-1.25,0),(1.88,y,0)],c,0,(.4,1,.5*sign))
   for j in range(3):g.ball(cos(j*2.1)*.36,-.14,sin(j*2.1)*.36,.55,.74,.51,'75412a',0,6,3)
def tree(g,k=1):
 with g.move(k=k):
  g.cyl(0,1.2,0,.41,4.1,'75422d',0,count=6)
  for x,y,z,r in [(0,4.89,0,4.79),(1.7,3.67,0,3.35),(-1.48,3.94,-.53,3.45)]:
   g.ball(x,y,z,r,r*1.1,r,pkr(leaf),0,6,4)
def brolly(g,c):
 g.cyl(0,1.31,0,.078,3.15,'f0d2a8',0,count=5)
 for j in range(12):
  a=j*pi/6;b=(j+1)*pi/6
  g.add([(0,3,0),(2.12*cos(a),2.31,2.12*sin(a)),(2.12*cos(b),2.31,2.12*sin(b))],c if j%2 else white,0,(cos(a),2,sin(a)))
 for v in [-1,1]:
  with g.move(v*.93,.126,.41,ry=.16*v):g.cube(0,0,0,.76,.083,2.7,c)
def fan(g,x,y,z,c,large=False):
 with g.move(x,y,z):
  g.cube(0,.53,0,.62,.88,.47,c)
  skin=pkr(['9a5135','c3744a','f19f6c','ffe3ac','a0573b','fec17c'])
  g.cube(0,1.19,0,.61,.592,.592,skin)
  if large:
   g.cube(0,1.46,0,.661,.195,.665,pkr([ink,brown,'465673',gold]))
   for a in (-1,1):g.cube(a*.126,1.23,-.301,.064,.096,.024,ink)
  if rng.random()<.6:
   for a in (-1,1):
    with g.move(a*.41,.9,0,rz=-a*rf(.18,1.25)):g.cube(0,.12,0,.16,.74,.18,c)
def stand(g,side,n=10):
 for j in range(4):
  y=j*1.14
  g.cube(0,y-.02,j*1.92,n*1.28,1.9,2.03,'5470aa' if j%2 else '8696c1')
  for b in range(n):
   x=(b-(n-1)*.5)*1.28
   if rng.random()<.79:fan(g,x,y+.926,j*1.92+rf(-.53,.52),pkr(soda),not j)
 g.cube(0,7.67,3.05,n*1.28,.43,10.79,'e3eff9')
 g.cube(0,7.62,-2.37,n*1.28,.59,.18,red if side>0 else '05bcd7')
 for j in (-1,1):g.cube(j*5.9,3.71,6,.16,8.,.24,'48588c')
def block(g,high=False):
 co=pkr(painted);roof=pkr(roofs);h=rng.randint(3,9) if high else rng.randint(1,3)
 w=rf(6.1,10.8);a=h*3.54;d=rf(6.,10.)
 g.cube(0,a*.5-2,0,w,a+4,d,co)
 g.cube(0,a-.17,0,w+.26,.44,d+.3,white)
 if not high:
  for j in (-1,1):g.add([(-w*.56,a,j*d*.56),(w*.56,a,j*d*.56),(w*.56,a+1.33,0),(-w*.56,a+1.33,0)],roof,0,(0,1,j*.43))
  for j in (-1,1):g.add([(j*w*.5,a,-d*.53),(j*w*.5,a,d*.53),(j*w*.5,a+1.33,0)],co,0,(j,0,0))
 else:g.cube(-.4,a+.92,1,3.,2,3.,'d5d4d3')
 for j in range(h):
  y=1.67+j*3.54
  for k in [-1,0,1]:
   x=k*w*.312
   col=pkr(['175785','335374','26799e','d7f0f8','3673a1','194665'])
   g.add([(x-.76,y-.97,-d*.501),(x+.76,y-.97,-d*.501),(x+.76,y+.97,-d*.501),(x-.76,y+.97,-d*.501)],col,0,(0,.23,-1))
  if not high or j%2:g.cube(0,y-.92,-d*.5-.18,w-.517,.16,.48,white)
  for k in (-1,1):
   x=w*.502*k;g.add([(x,y-.8,-1.9),(x,y+.8,-1.9),(x,y+.8,1.9),(x,y-.8,1.9)],'437595')
def market(g,key):
 c=pkr([red,'029f82','f55c3a','e34d6f','ebac14'])
 g.cube(0,.6,.2,6.55,1.3,3.2,brown)
 for k in [-1,1]:
  for s in [-1,1]:g.cube(3.1*k,1.83,s*1.26,.175,3.8,.15,'edbf89')
 for k in range(10):
  cl=white if k%2 else c
  with g.move((k-4.5)*.74,3.718,0,rx=-.19):g.cube(0,0,0,.747,.113,5,cl)
  g.cube((k-4.5)*.74,3.,-2.47,.747,.585,.102,cl)
 for k in range(-2,3):
  cl=pkr([red,'f49919','c6ea3d',gold])
  g.ball(k*1.27,1.42,-.76,1.3,1.,1.3,cl,0,7,3)
 billboard(g,0,4.82,-.21,5.9,1.25,key)
def mascot(g,kind):
 if kind=='duck':
  g.ball(0,4.,0,10.1,7.,12.,gold,2,18,10)
  g.ball(0,8.,-2.,8.,7.7,7.6,gold,2,18,10)
  g.ball(0,7.42,-5.56,5.62,1.75,4.17,'ff702d',2,12,7)
  for k in (-1,1):
   g.ball(1.9*k,9.1,-5.06,1.034,1.57,.97,ink,2,10,7)
   g.ball(1.9*k-.12,9.4,-5.43,.396,.393,.398,white,1,7,4)
   g.ball(4.53*k,4.7,.83,2.,3.6,5.54,'ffc72a',2,10,5)
  g.cyl(0,11.15,-1.46,3.05,1.21,red,2,2.,12)
  g.ball(0,10.81,-3.,7.4,.36,6.67,red,2,12,4)
 elif kind=='coco':
  g.ball(0,4.,0,9.2,9.,9.,'57d640',2,14,7,.86)
  g.cyl(0,7.88,0,2.3,.44,white,0,count=12)
  g.beam((1,8,0),(2.1,11,0),.28,red)
  g.beam((2.1,11,0),(3.8,11.24,0),.28,red)
  for k in (-1,1):g.ball(1.72*k,4.79,-4.,3.38,2.22,2.12,ink,3,10,4,.59)
  g.cube(0,4.78,-4.19,1.,.269,1.,ink)
  for k in (-1,1):g.beam((0,2.5,-4.24),(.82*k,3.,-4.28),.2,white,1)
 else:
  g.cyl(0,.8,0,4.2,2.,'05478c',0,count=14)
  for j in range(5):g.cyl(0,4.+4.4*j,0,3.67-j*.4,4.4,white if j%2 else 'ed3445',0,3.27-j*.4,14)
  g.cyl(0,23.82,0,2.83,.76,ink,0,count=14)
  g.cyl(0,25.7,0,1.72,3.2,'fff28a',1,count=12)
  for j in range(6):g.cyl(1.8*cos(j*pi/3),25.7,1.8*sin(j*pi/3),.13,3.2,ink,0,count=5)
  g.cyl(0,28.7,0,2.66,3.,red,0,0,14)
def flag(g,c='flag'):
 g.cyl(0,3.51,0,.116,7.34,'e8eaff',0,count=6)
 if c=='flag':g.card(1.474,6.14,0,2.97,2.03,'flag')
 else:
  g.add([(0,7,0),(2.54,6.,-.36),(0,5.69,0)],c,1)
def gantry(g,sign='gp',pos=0,top=8.,w=10.4):
 for side in (-1,1):
  for z in [-.87,.87]:g.cube(side*w,top*.45,z,.48,top*1.18,.45,'313a63')
  for j in range(4):
   g.beam((side*w,2*j,-.83),(side*w,2*j+1.66,.83),.12,'959fc2')
   g.beam((side*w,2*j+1.66,-.83),(side*w,2*j,.83),.12,'959fc2')
  g.cube(side*w,top*.38,0,.91,top*.737,2.18,red if sign=='gp' else '1087bb')
 g.cube(0,top,0,2*w+1.45,2.67,2.27,'151835')
 for j in [-1,1]:
  g.card(0,top,j*1.153,w*1.57,2.47,sign,j)
  for k in [-1,1]:g.card(k*(w-.91),top,j*1.153,2.85,2.47,'checker',j)
 for side in [-1,1]:g.cube(0,top+side*1.36,0,w*2+1.45,.123,2.32,white if side>0 else gold,1)
 if sign=='gp':
  for i in range(-2,3):
   g.cube(i*1.63,top-2.11,.03,1.36,1.46,.78,ink)
   with g.move(i*1.63,top-2.11,-.42,rx=-pi/2):g.cyl(0,0,0,.51,.112,'420e23',0,count=10)
  for i in [0,1,-1]:
   with g.move(i*8,top+1.39,0,k=.753):flag(g)
def bridge(g,s,e):
 for v in range(s,e,2):
  if not 952<=v<=1330:continue
  for k in (-1,1):
   if v in (1004,1112,1220) and k>0:
    for side in (-1,1):
     g.beam(pt(v+1,side*9.74,-2.4),pt(v+1,side*8.4,25),1.19,'ef4a36',0,6,.98)
     g.beam(pt(v,side*8.4,21),pt(v,side*6.3,18),.48,'ff893e')
    g.beam(pt(v,-8.4,20.93),pt(v,8.4,20.93),1.,'ff7a40',0,6)
    g.beam(pt(v,-8.4,17.85),pt(v,8.4,17.85),.682,'dd4136')
   if v%6==0:
    def ht(t):return 4.01+20.*(((t-950)%108-54)/54)**2
    g.beam(pt(v,k*9,ht(v)),pt(v+6,k*9,ht(v+6)),.31,'ea4235')
    g.beam(pt(v,k*9,ht(v)),pt(v,k*8.45,.03),.096,white,0,4)
def scenic(g,s,e):
 for v in range(s,e):
  ad=curv[v]
  if v%12==4:
   for k in [-1,1]:
    if v<166 or v>=2770:
     if 5<=v<165 or v>=2780:
      with at(g,v,14.66*k,0,True):
       with g.move(ry=k*pi*.5):
        if k==1 or v<166:stand(g,k)
        else:
         g.cube(0,2.64,.24,12,6.4,7.83,cement)
         g.cube(0,6.37,-.19,12,1.03,9.12,painted[int(v/12)%10])
         for i in [-1,1]:
          g.cube(i*3.02,1.9,-3.82,5.3,4.25,.58,ink)
          g.cube(i*3.02,5.07,-3.85,4.43,1.5,.58,'2676a7')
         g.card(0,6.43,-4.79,4.12,.89,'box')
         for b in range(8):fan(g,b*1.42-5.04,6.85,-3.97,pkr(soda))
     if v%24==4:
      with at(g,v,11*k,0,True):flag(g,pkr(['flag',red,gold,teal]))
    elif 937<=v<1346:continue
    elif 2169<=v<2482:
     d=left[v] if k<0 else right[v]
     with at(g,v,d+k*4.79,-.074,True):
      with g.move(ry=k*pi*.5):market(g,pkr(['feira','market','caldo','cinco']))
     with at(g,v,d+k*2.31,-.035):
      with g.move(ry=k*pi*.5):
       for f in range(5):fan(g,-3.1+f*1.51,.26,0,pkr(soda),True)
     if v%24==4:
      with at(g,v,d+k*13.72,-.052,True):
       with g.move(ry=k*pi*.5):block(g)
    elif (1344<=v<2169 and k>0 and v<2040)or (v>2480 and v<2612 and k==-1):
     with at(g,v,k*16.02,-.13,True):
      with g.move(ry=k*pi*.5):block(g,False)
     if 1410<=v<2060:
      with at(g,v+3,k*27,-.44,True):
       with g.move(0,rf(.39,2.79),0,ry=k*pi*.5):block(g,True)
    elif 671<=v<920:
     with at(g,v,k*rf(12,17),-.1):brolly(g,pkr(soda))
     if v%24==4:
      with at(g,v+1,k*21,-.4,True):palm(g,rf(.86,1.35))
    elif abs(v-345)>11 and abs(v-598)>14 and abs(v-2655)>12:
     with at(g,v,k*rf(13.,17.),-.33,True):
      if (1360<=v<=2080)or rng.random()>.70:tree(g,rf(.77,1.56))
      else:palm(g,rf(.8,1.36))
     if v%24==4:
      with at(g,v+4,k*19.,-.46,True):tree(g,rf(.67,1.36))
    if abs(ad)>.008 and ad*k<0 and v%24==4 and not 942<=v<=1340:
     with at(g,v,(left[v] if k<0 else right[v])+k*2.87):
      with g.move(ry=k*.69):
       g.cube(0,1.9,0,.17,3.8,.13,steel)
       billboard(g,0,3.18,0,4.,1.52,'left' if k>0 else 'right')
    elif v%48==16 and not (2200<=v<2480):
     with at(g,v,k*11.89):
      with g.move(ry=k*.52):
       g.cube(0,2.,0,.157,4.05,.157,steel)
       billboard(g,0,4.07,0,5.77,1.41,pkr(['gp','felipe','pe','wall','praia','turbo']))
  if v in (345,598,2655):
   k=-1 if v==598 else 1
   with at(g,v,20.11*k,-.38,True):
    with g.move(ry=k*.69,k=1.33 if v==2655 else 1.14):
     mascot(g,{345:'lighthouse',598:'coco',2655:'duck'}[v])
     if v!=345:billboard(g,0,1.78,-7.5,8.1,1.91,'pato' if v==2655 else 'caldo')
  if v in (220,535,909,1500,1803,2145,2524,2702):
   for side in (-1,1):
    with at(g,v,side*10.5):
     with g.move(ry=side*.42):
      g.cube(0,1.36,0,.12,2.81,.13,steel);billboard(g,0,2.46,0,2.26,1.46,'50' if v%2 else '100')
def mountain(g,x,y,z,w,h,d,c):
 g.ball(x,y,z,w,h,d,c,0,10,6,.79)
 g.ball(x,y+h*.217,z,w*.921,h*.622,d*.924,pkr(['008674','008659','209989','428884']),0,9,5,.82)
def backdrop(g):
 for j in range(28):
  a=2*pi*j/28;x=cos(a)*rf(658,745);z=sin(a)*rf(498,565)
  mountain(g,x,-15,z,rf(102,236),rf(123,266),rf(114,202),pkr(['4e7286','557a8d','395e92']))
 for x,z,w,h in [(21,-25,107,110),(243,174,84,82),(-92,157,97,72),(-251,-84,127,117),(-147,-88,90,99),(-250,185,83,61),(98,-24,86,86),(-42,49,67,135)]:
  w=min(w,(np.min(np.linalg.norm(X-[x,z],axis=1))-24)*1.87)
  if w<9:continue
  mountain(g,x,-6,z,w,min(h,w*1.72),w*.89,'6d7287')
 for i in range(59):
  x=rf(-355,355);z=rf(-225,225);y=rf(55.,100.)
  for k in range(3):
   r=rf(8.,26.);g.ball(x+34*(k-1),y-4*abs(k-1),z+rf(-8,8),r*2.56,r,r*1.81,'fff7eb',1,6,4)
 for i in range(49):
  x=rf(-482,482);z=rf(-356,356)
  if np.min(np.linalg.norm(X-[x,z],axis=1))<46:continue
  with g.move(x,1,z,ry=rf(0,6.28),k=rf(.56,1.56)):
   g.hull([(-5.5,1.22,-2,0,.21),(-4.,1.67,-2.,.14,.21),(1.,1.77,-2.,.21,.42),(5.6,.24,-2.,.3,.14)],white)
   g.cube(0,4.2,0,.151,10.,.151,brown)
   for k in [-1,1]:g.add([(0,1,k*.22),(0,9,k*.22),(0,1,k*4.63)],pkr(soda))
 for i in range(11):
  s=(i*275+79)%L
  with at(g,s,rf(44,80)*(-1 if i%2 else 1),rf(43,58),True):
   c=pkr(soda)
   for j in range(12):
    a=j*pi/6;b=(j+1)*pi/6
    rows=[[(r*cos(q),yy,r*sin(q))for q in (a,b)]for yy,r in [(-7,1.66),(-.45,6.5),(3.2,6.14),(6.7,4.14),(7.75,.05)]]
    for v,u in zip(rows,rows[1:]):g.add(v+u[::-1],white if j%2 else c,0,(cos(a),.35,sin(a)))
   g.cube(0,-9.3,0,3.,2.2,3.,brown)
   for k in (-1,1):g.beam((0,-8.5,k),(0,-6,k),.12,brown)
def party(g,v):
 a=left[v]-1.7;b=right[v]+1.7
 with at(g,v):
  for k in (a,b):g.cyl(k,5,0,.128,10.5,ink,0,count=6)
  prev=(a,10.,0)
  for i in range(23):
   t=(i+1)/23
   q=(a+(b-a)*t,10-1.8*sin(t*pi),0)
   g.beam(prev,q,.046,ink,0,4)
   g.add([prev,q,(q[0]-.58,q[1]-1.11,.13)],pkr(soda),1)
   prev=q
def buildmap():
 rng.seed(221)
 for start in range(0,L,48):
  end=min(start+48,L)
  g=Geo();roads(g,start,end);ground(g,start,end)
  yield ('road',start,end),g.bake()
  g=Geo();bridge(g,start,end);scenic(g,start,end)
  if g.v:yield ('near',start,end),g.bake()
 g=Geo();backdrop(g);yield ('far',0,L),g.bake()
 for s in range(2175,2473,25):
  g=Geo();party(g,s);yield ('gate',s,s),g.bake()
 for s,key in [(0,'gp'),(688,'praia'),(1234,'salto'),(1540,'serra'),(2142,'market'),(2610,'pato'),(2780,'felipe')]:
  g=Geo()
  with at(g,s):gantry(g,key,top=8.68 if s!=1234 else 11.8)
  yield ('gate',s,s),g.bake()
def cache():
 target=Path('tmp/island')
 if not target.exists():target.mkdir()
 ok=target/'ready.json'
 if ok.exists()and ok.stat().st_mtime>max(Path(f+'.py').stat().st_mtime for f in ['mesh','island','course']):return read(ok)
 t=time.time();rows=[];size=0
 for k,(key,ar)in enumerate(buildmap()):
  path=target/f'{k}.npy';np.save(path,ar)
  rows.append([*key,str(path)]);size+=len(ar)
 print('island',size//3,'triangles',size*48//1000000,'MB',round(time.time()-t,2),flush=True)
 wr(ok,rows);return rows
class World:
 def __init__(self):
  from drawgl import Model
  self.parts=[];self.pos=[];self.types=[];self.starts=[]
  for (typ,s,e,p) in cache():
   self.parts.append(Model(np.load(p)))
   self.pos.append(pt((s+e)*.5));self.types.append(typ);self.starts.append(s)
  self.pos=np.array(self.pos)
  g=Geo();g.add([(-1650,-.29,-1650),(-1650,-.29,1650),(1650,-.29,1650),(1650,-.29,-1650)],'32cee8',8,up)
  self.water=Model(g)
 def put(self,r,a,overview=False,which=""):
  # Chunk visibility test in XZ and in clip space.
  eye=r.eye;dd=self.pos-eye;distance=np.linalg.norm(dd,axis=1);da=np.linalg.norm(self.pos-a,axis=1)
  p=self.pos@r.vp[:,:3].T+r.vp[:,3]
  q=np.linalg.norm(r.vp[:3,:3],axis=1)
  r.put(self.water,shade=False)
  vis=(np.abs(p[:,0])<p[:,3]+51*(q[0]+1))&(np.abs(p[:,1])<p[:,3]+51*(q[1]+1))&(p[:,3]>-52)
  for j,model in enumerate(self.parts):
   typ=self.types[j]
   if typ=='far':r.put(model,shade=False);continue
   cast=da[j]<95
   draw=overview or (vis[j] and distance[j]<(320 if typ=='road' else 255))
   if typ=='gate':
    if which in ("final","disputa","linha","foto") and self.starts[j]==0:draw=False
    if which not in ("largada","fila") and eye[1]>self.pos[j,1]+5.77 and distance[j]<64 and np.linalg.norm((eye-a)[[0,2]])+8>=da[j]:draw=False
    if draw and distance[j]<5.33 and eye[1]>self.pos[j,1]+4.7:draw=False
   if typ=="near" and which=="mapa" and distance[j]<54:draw=False
   if cast or draw:r.put(model,shade=cast,draw=draw)
if __name__=='__main__':cache()
