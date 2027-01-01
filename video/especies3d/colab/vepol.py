import subprocess,glob
src='''
import bpy,sys,math
from mathutils import Vector
p,o=sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p); sc=bpy.context.scene; M=[x for x in bpy.data.objects if x.type=='MESH']; fim=max(a.frame_range[1] for a in bpy.data.actions); 
def cx(f):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); L=[]
    for m in M:
        e=m.evaluated_get(dg); me=e.to_mesh(); s=max(1,len(me.vertices)//400); L+=[m.matrix_world@v.co for v in list(me.vertices)[::s]]; e.to_mesh_clear()
    return L
L=cx(0)+cx(int(fim/2)); a=Vector([min(v[i] for v in L) for i in range(3)]); b=Vector([max(v[i] for v in L) for i in range(3)]); c=(a+b)/2; r=(b-a).length/2
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_end=r*50; cam.data.clip_start=r*.01; cam.location=c+Vector((.7,-1,.45)).normalized()*r*2.9; cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1); l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=3; l.rotation_euler=(.7,.3,0); sc.collection.objects.link(l)
r_=sc.render; r_.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=False; r_.resolution_x,r_.resolution_y=320,240; r_.image_settings.file_format='JPEG'
pf=bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type='OPTIX'; pf.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in pf.devices]; sc.cycles.device='GPU'
for k in range(8): sc.frame_set(int(fim*k/8)); r_.filepath=f'{o}_{k}.jpg'; bpy.ops.render.render(write_still=True)
print('JUNTAS',[x.name for a in bpy.data.objects if a.type=='ARMATURE' for x in a.data.bones][:12],fim)
'''
open('/content/pol/v.py','w').write(src); L=['a05b06d9','4691fa1b','3f2e84df','9b99d900','5d924836']; R=[]
for u in L:
    p=glob.glob(f'/content/pol/{u}*.glb')[0]; R.append(subprocess.Popen(f'timeout 80 /content/blender/blender -b -P /content/pol/v.py -- {p} /content/pol/{u} 2>&1 | grep "JUNTAS\\|Error"',shell=True,stdout=subprocess.PIPE,text=True))
for u,x in zip(L,R): print(u,x.communicate()[0][:300])
from PIL import Image
im=Image.new('RGB',(8*240,5*180))
for i,u in enumerate(L):
    for k in range(8):
        try: im.paste(Image.open(f'/content/pol/{u}_{k}.jpg').resize((240,180)),(k*240,i*180))
        except Exception as e: pass
im.save('/content/polv.jpg',quality=88); print(open('/content/fotos.log').read()[-700:])
