import skia as s,numpy as np, math,random
from math import sin,cos,pi,exp
from functools import lru_cache
def col(h):
 if type(h)==int:return h
 return int(h,16)+(0xff000000 if len(h)==6 else 0)
def setup(w=1280,h=720):
 global c,sf,buf
 buf=np.zeros((h,w,4),np.uint8)
 sf=s.Surface.MakeRasterDirect(s.ImageInfo.MakeN32Premul(w,h),buf)
 c=sf.getCanvas()
def paint(f,l=0):
 p=s.Paint(AntiAlias=True)
 if isinstance(f,(str,int)): p.setColor(col(f))
 else:p.setShader(f)
 if l:p.setStyle(s.Paint.kStroke_Style);p.setStrokeWidth(l);p.setStrokeCap(s.Paint.kRound_Cap);p.setStrokeJoin(s.Paint.kRound_Join)
 return p
def lin(x,y,b,d,*cs):
 return s.GradientShader.MakeLinear([(x,y),(b,d)],list(map(col,cs)))
def rad(x,y,r,*cs):
 return s.GradientShader.MakeRadial((x,y),r,list(map(col,cs)))
def box(x,y,w,h,f,r=0,l=0):c.drawRoundRect(s.Rect.MakeXYWH(x,y,w,h),r,r,paint(f,l))
def ell(x,y,w,h,f,l=0):c.drawOval(s.Rect.MakeXYWH(x-w,y-h,2*w,2*h),paint(f,l))
def line(x,y,a,b,f,l=2):c.drawLine(x,y,a,b,paint(f,l))
def poly(points,f,l=0,close=True):
 p=s.Path()
 for i,q in enumerate(points):
  if not i:p.moveTo(*q)
  elif len(q)==2:p.lineTo(*q)
  elif len(q)==4:p.quadTo(*q)
  else:p.cubicTo(*q)
 if close:p.close()
 c.drawPath(p,paint(f,l))
def push(x=0,y=0,k=1,a=0):
 c.save();c.translate(x,y);c.rotate(a);c.scale(k,k)
def pop():c.restore()
faces=[s.Typeface.MakeFromFile(x) for x in ['bangers.ttf','assets/Poppins-ExtraBold.ttf','mono.ttf']]
@lru_cache(256)
def font(z,f):return s.Font(faces[f],z)
def txt(t,x,y,z,F='ffffff',f=0,anchor=.5,mx=1200,stroke=0):
 fo=font(z,f);w=fo.measureText(t)
 if w>mx: fo=font(round(z*mx/w,1),f);w=fo.measureText(t)
 c.drawString(t,x-w*anchor,y,fo,paint(F,stroke))
 return w
def snap():return sf.makeImageSnapshot()
def save(name):snap().save(name,s.kPNG)
setup()
import sys,time,os
Y='ffdf45';R='ff535d';G='50f5ac';B='41dbff';W='fffdf2';D='101128';P='c69dff';N='28204c'
