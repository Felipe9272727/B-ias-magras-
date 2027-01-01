import subprocess,glob,json
src='''
import bpy,sys,math,json
from mathutils import Vector
p,o=sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p); sc=bpy.context.scene; A=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]; fim=max(a.frame_range[1] for a in bpy.data.actions); fps=sc.render.fps
def cadeia(b):
    L=[b]
    while len(b.children)==1: b=b.children[0]; L.append(b)
    return L
R=[]
for b in A.data.bones:
    if b.parent and len(b.parent.children)>1:
        L=cadeia(b)
        if len(L)>=4: R.append([x.name for x in L])
print('CADEIAS',len(R),[(c[0],len(c)) for c in R],'fps',fps,'fim',fim)
F=[]
for f in range(0,int(fim)+1):
    sc.frame_set(f); W=A.matrix_world; q={}
    for c in R: q[c[0]]=[[round(x,5) for x in W@A.pose.bones[n].head] for n in c]+[[round(x,5) for x in W@A.pose.bones[c[-1]].tail]]
    F.append(q)
json.dump(dict(fps=fps,cadeias=R,quadros=F),open(o,'w'))
'''
open('/content/pol/e.py','w').write(src)
for u,n in (('4691fa1b','kraken'),('9b99d900','rosa'),('f9c0186d','quatro')):
    p=glob.glob(f'/content/pol/{u}*.glb')[0]; print(n,subprocess.run(f'/content/blender/blender -b -P /content/pol/e.py -- {p} /content/pol/{n}.json 2>&1 | grep "CADEIAS\\|Error"; ls -la /content/pol/{n}.json',shell=True,capture_output=True,text=True).stdout)
import urllib.request as U
for u in ('4691fa1b','9b99d900'):
    full=glob.glob(f'/content/pol/{u}*.glb')[0][13:-4]; d=json.loads(U.urlopen(U.Request('https://api.sketchfab.com/v3/models/'+full,headers={'User-Agent':'asset-search'})).read()); print('CREDITO',d['name'],'|',d['user']['displayName'],'|',d['viewerUrl'],'|',d['license']['label'])
