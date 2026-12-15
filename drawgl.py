from mesh import *
import moderngl as gl
import time, os
ctx=gl.create_standalone_context(backend='egl')
skyV="""#version 330
out vec2 uv;
void main(){
 vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
 uv=p*2.-1.;gl_Position=vec4(uv,.9999999,1.);
}"""
skyF="""#version 330
uniform mat3 orientation;uniform float aspect;
in vec2 uv;out vec4 outp;
void main(){
 vec3 ray=normalize(orientation*vec3(uv.x*aspect,uv.y,1.));
 float h=clamp(ray.y,0.,1.);
 vec3 col=mix(vec3(.995,.9,.727),vec3(.305,.788,.985),smoothstep(-.065,.245,h));
 col=mix(col,vec3(.095,.423,.87),smoothstep(.155,.89,h));
 float sun=max(0.,dot(ray,normalize(vec3(-.423,.42,-.8))));
 col+=vec3(.39,.245,.15)*pow(sun,19.)+vec3(.39,.28,.12)*pow(sun,120.)+vec3(.7,.65,.6)*smoothstep(.998,.999,sun);
 if(ray.y<-.035){col=mix(vec3(.44,.784,.818),vec3(.055,.592,.748),smoothstep(.035,.34,-ray.y));}
 outp=vec4(col,1.);
}"""
vert="""#version 330
in vec3 pos; in vec3 nor;in vec3 rgb;in float mat;in vec2 tex;
uniform mat4 vp,model,light;
uniform vec3 eye;uniform float mapscale;
out vec3 co;out vec2 uv;out vec3 shadow;out vec3 world;out float fog;flat out int mode;
void main(){
 vec3 p=(model*vec4(pos,1.)).xyz;
 gl_Position=vp*vec4(p,1.);
 vec3 N=normalize(mat3(model)*nor);
 vec3 view=eye-p;
 vec3 L=normalize(vec3(-.53,.93,-.41));
 float diff=dot(N,L);
 float hemi=N.y*.5+.5;
 vec3 base=vec3(.648,.678,.823)+hemi*vec3(.15,.15,.115);
 vec3 lightcol=base+vec3(.32,.282,.215)*max(0.,diff);
 mode=int(mat+.1);
 co=rgb*lightcol;
 if(mode==1)co=rgb;
 if(mode==2||mode==3){
  vec3 V=normalize(view);
  float gloss=pow(max(0.,dot(normalize(L+V),N)),26.);
  float rim=pow(clamp(1.-abs(dot(N,V)),0.,1.),3.);
  co=rgb*(lightcol+.048)+vec3(.32,.26,.149)*gloss+rim*vec3(.138,.179,.196);
  if(mode==3)co+=vec3(.045,.063,.102)*smoothstep(.18,.69,N.y);
 }
 if(mode==5||mode==8||mode==9)co=rgb;
 vec4 q=light*vec4(p,1.);
 shadow=q.xyz*.5+.5;
 world=p;uv=tex;
 float range=length(view);fog=1.-exp(-.000013*pow(max(0.,range*mapscale-26.),2.));
}"""
frag="""#version 330
in vec3 co;in vec2 uv;in vec3 shadow;in vec3 world;in float fog;flat in int mode;
uniform sampler2D atlas;uniform sampler2DShadow shadowmap;uniform sampler2D grain;
uniform float clock;out vec4 outp;
void main(){
 vec3 col=co;
 if(uv.x>=0.){
   vec4 c=texture(atlas,uv);
   if(c.a<.46)discard;
   col*=c.rgb;
 }
 if(mode==6){
   float t=texture(grain,world.xz*.085).r;
   col*=.957+t*.082;
 }
 if(mode==8){
   vec2 q=world.xz;
   float t=texture(grain,q*vec2(.0041,.022)+.0008*clock).r;
   float v=texture(grain,q*vec2(.0012,.015)-.0013*clock).r;
   col=mix(vec3(.135,.683,.735),vec3(.216,.83,.836),v);
   col+=vec3(.35,.28,.235)*smoothstep(.86,.989,t)*v;
 }
 if(mode!=5&&mode!=8&&mode!=9&&mode!=4){
  if(shadow.x>.001 && shadow.y>.001 && shadow.x<.999 && shadow.y<.999 && shadow.z<.999){
   float bias=max(.00011,.45*(abs(dFdx(shadow.z))+abs(dFdy(shadow.z))));
   float sh=texture(shadowmap,shadow-vec3(0.,0.,bias+.00024));
   col*=mix(vec3(.697,.748,.855),vec3(1.),sh);
  }
 }
 if(mode==4){outp=vec4(.048,.029,.138,.48);return;}
 if(mode==9){outp=vec4(col,.69);return;}
 outp=vec4(mix(col,vec3(.772,.881,.922),fog*.81),1.);
}"""
shadowV="""#version 330
in vec3 pos;uniform mat4 model,light;
void main(){gl_Position=light*model*vec4(pos,1.);}
"""
shadowF="""#version 330
void main(){}
"""
sp=ctx.program(vertex_shader=shadowV,fragment_shader=shadowF)
sky=ctx.program(vertex_shader=skyV,fragment_shader=skyF);quad=ctx.vertex_array(sky,[])
p=ctx.program(vertex_shader=vert,fragment_shader=frag)
tex=ctx.texture((atlas.s,atlas.s),4,atlas.pixels,alignment=1);tex.swizzle='BGRA'
tex.build_mipmaps();tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
tex.anisotropy=2
p['atlas']=0;p['shadowmap']=1;p['grain']=2
rnd=np.random.default_rng(798)
grain=ctx.texture((256,256),1,rnd.integers(0,256,(256,256),np.uint8));grain.build_mipmaps();grain.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
class Model:
 def __init__(self,raw):
  if type(raw)==Geo:raw=raw.bake()
  self.size=len(raw);assert self.size
  self.buf=ctx.buffer(raw.astype('f4',copy=False))
  self.arr=ctx.vertex_array(p,[(self.buf,'3f 3f 3f 1f 2f','pos','nor','rgb','mat','tex')])
  self.dep=ctx.vertex_array(sp,[(self.buf,'3f 36x','pos')])
  self.units=self.size//3
 def close(self):
  self.buf.release();self.dep.release();self.arr.release()
id4=np.eye(4,dtype='f')
def proj(eye,aim,fov,roll=0,aspect=16/9):
 eye=np.asarray(eye);b=unit(eye-aim)
 rt=unit(np.cross((0.,1.,0.),b));up=np.cross(b,rt);r=cos(roll)*rt+sin(roll)*up;u=-sin(roll)*rt+cos(roll)*up
 v=np.eye(4);v[:3,:3]=[r,u,b];v[:3,3]=-v[:3,:3]@eye
 h=1/tan(fov*pi/360.)
 n=.082;f=1800
 proj=np.array([[h/aspect,0,0,0],[0,h,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]])
 return proj@v,np.array([r/h,u/h,-b],dtype='f')
def light(aim,w=43):
 b=unit(np.array([-.53,.93,-.41]))
 rt=unit(np.cross([0,1,0],b));u=np.cross(b,rt)
 l=np.eye(4);l[:3,:3]=[rt/w,u/w,-b/max(72,w*3)];l[:3,3]=-l[:3,:3]@aim
 return l
class Renderer:
 def __init__(self,w=1280,h=720,sd=1536,samples=0):
  self.w=w;self.h=h;self.sd=sd
  self.depth=ctx.depth_texture((sd,sd));self.depth.repeat_x=False;self.depth.repeat_y=False
  self.sun=ctx.framebuffer(depth_attachment=self.depth)
  self.fb=ctx.simple_framebuffer((w,h),samples=samples)
  self.clean=ctx.simple_framebuffer((w,h)) if samples else self.fb
  self.samples=samples
  ctx.enable(gl.DEPTH_TEST)
  ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
  self.jobs=[];self.last=[];self.fx=[];self.eye=None
 def put(self,model,tf=id4,shade=True,draw=True,alpha=False):
  if not shade and not draw:return
  row=(model,tf.astype('f',copy=False).T.tobytes(),shade,draw)
  if alpha:self.fx.append(row)
  else:self.jobs.append(row)
 def begin(self,eye,aim,fov=47,roll=0,w=44,clock=0,anchor=None,overview=False):
  self.eye=np.asarray(eye);self.aim=np.asarray(aim);self.jobs.clear();self.fx.clear()
  self.vp,self.orientation=proj(self.eye,self.aim,fov,roll,self.w/self.h);self.l=light(self.aim if anchor is None else np.array(anchor),w)
  sky['orientation'].write(self.orientation.tobytes());sky['aspect'].value=self.w/self.h
  p['eye'].value=tuple(eye);p['vp'].write(self.vp.T.astype('f4').tobytes())
  if 'clock' in p:p['clock'].value=clock
  l=self.l.T.astype('f4').tobytes()
  p['light'].write(l);sp['light'].write(l);p['mapscale'].value=.14 if overview else 1.
 def render(self):
  self.sun.use();self.sun.clear()
  mat0=sp['model'];prev=None
  for model,tf,shade,draw in self.jobs:
   if shade:
    if prev!=tf:mat0.write(tf);prev=tf
    model.dep.render()
  self.fb.use();self.fb.clear(.49,.78,.96,1)
  tex.use(0);self.depth.use(1);grain.use(2)
  ctx.disable(gl.DEPTH_TEST);quad.render(vertices=3);ctx.enable(gl.DEPTH_TEST)
  mat0=p['model'];prev=None
  for model,tf,shade,draw in self.jobs:
   if draw:
    if tf!=prev:mat0.write(tf);prev=tf
    model.arr.render()
  if self.fx:
   ctx.enable(gl.BLEND)
   for m,tf,shade,draw in self.fx:
    mat0.write(tf);m.arr.render()
   ctx.disable(gl.BLEND)
  if self.samples:ctx.copy_framebuffer(self.clean,self.fb)
  return self.clean.read(components=4,alignment=1)
 def save(self,fn):
  from PIL import Image
  Image.frombytes('RGBA',(self.w,self.h),self.render(),'raw','RGBA',0,-1).convert('RGB').save(fn,quality=95)
def gridcars():
 from cars import wh,chassis,helmet,wheel,face
 rr=Renderer(1280,720,1536)
 rr.begin((7.1,4.,7.6),(0,1.,0.),35.,0,12.)
 g=Geo();g.cube(0,-.11,0,33,.2,32,'515975',6);g.cube(0,.002,0,28,.003,.23,white)
 rr.put(Model(g))
 for k,i in enumerate([0,9,6]):
  tf=mat((k-1)*3,.0,-(k-1)*.19,.02)
  rr.put(Model(chassis(i)),tf);rr.put(Model(helmet(i)),tf@mat(0,1.627,0))
  rr.put(Model(face(i)),tf@mat(0,1.627,0))
  o=Model(wheel(i))
  for xx,yy,zz in wh:rr.put(o,tf@mat(xx,yy,zz))
 rr.save('tmp/line.jpg')
if __name__=='__main__':gridcars()
