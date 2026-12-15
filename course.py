"""Autódromo do Pastel, metros, tangente XZ e altitude. Circuito fechado sem cruzamentos."""
from math import *
from pathlib import Path
import json,numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
P=np.array([(0,255),(165,255),(253,244),(307,193),(279,124),(194,114),(121,108),(100,65),(158,24),(262,4),(362,-54),(368,-152),(305,-217),(195,-234),(91,-212),(0,-135),(-68,-120),(-155,-194),(-238,-232),(-354,-195),(-389,-100),(-362,-17),(-268,0),(-182,-16),(-122,41),(-170,105),(-261,110),(-347,152),(-349,218),(-260,253),(-143,255),(0,255)],float)
T=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
C=CubicSpline(T,P,bc_type='periodic')
U=np.linspace(0,T[-1],10000);Q=C(U)
U1=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
L=round(U1[-1]);assert L==3034
A=np.arange(L)
X=C(np.interp(A,U1,U))
diff=np.roll(X,-1,axis=0)-np.roll(X,1,axis=0)
ang=np.unwrap(np.arctan2(diff[:,1],diff[:,0]))
curv=gaussian_filter1d(np.gradient(ang),2.5,mode='wrap')
def smooth(a):
 f=np.clip(a,0,1)
 return f*f*(3-2*f)
def band(a,b,c,d):
 return smooth((A-a)/(b-a))*smooth((d-A)/(d-c))
# Enseada, porto, viaduto, morro e feira
right=7.85+12.1*band(2160,2252,2397,2492)
left=-7.85-1.55*band(2705,2800,2935,3025)-1.05*band(4,70,170,236)
hpos=[0,155,360,520,725,913,1010,1114,1236,1337,1454,1542,1692,1800,1960,2184,2330,2500,2615,2760,2940,L]
heights=[4,4,5.1,3.6,2.5,4.6,9.2,14.4,14,9.5,12,17,24,25.3,15,5.2,4.7,3.5,3.1,4,4,4]
hh=CubicSpline(hpos,heights,bc_type='periodic')
H=hh(A);grade=hh(A,1)
bank=-np.clip(gaussian_filter1d(curv,22,mode='wrap')*6.5,-.126,.126)*(1-band(2110,2220,2430,2520))
# tangent (cos, sin); right vector (-sin,cos)
def pt(s,d=0,y=0):
 i=int(s%L);u=s%L-i;j=(i+1)%L
 x,z=X[i]*(1-u)+X[j]*u
 a=ang[i]+curv[i]*u
 return (x-sin(a)*d,H[i]+grade[i]*u+bank[i]*d+y,z+cos(a)*d)
def road(s):
 s%=L
 for dist,name in [(190,'Reta do Pastel'),(465,'Farol'),(716,'Grampo do Coco'),(938,'Praia'),(1265,'Ponte'),(1615,'Serra'),(1980,'Crista'),(2175,'Descida'),(2470,'Feira'),(2760,'Curva do Pato'),(L,'Reta do Pastel')]:
  if s<dist:return name
def wr(p,data):
 f=Path(p);temp=f.with_suffix(f.suffix+'.part')
 temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')));temp.replace(f)
def read(p):return json.loads(Path(p).read_text())
if __name__=='__main__':
 np.stack([X[:,0],X[:,1],H,grade,bank,ang,curv,left,right],axis=1).astype('<f8').tofile('course.bin')
 print(L, np.max(np.abs(curv)*right),min(1-curv*right),min(1-curv*left))
