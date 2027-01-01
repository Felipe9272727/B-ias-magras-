import subprocess
src='''
import re
s=open('/content/r/video/scripts/esp_filme.py').read(); s=s.replace("filma(quadro, CLIMA['expo'])","exec(open('/content/dbg2.py').read())").replace("arma_camera()\\n","",1)
import sys; __file__='/content/r/video/scripts/esp_filme.py'; exec(compile(s,__file__,'exec'))
'''
d2='''
import numpy as np
sc.frame_set(60); quadro(60); dg=bpy.context.evaluated_depsgraph_get(); z=Octo.todos[0]; T=[]
bo=z.arm.data.bones; cad={n:(k,i) for k,c in enumerate(z.cad) for i,n in enumerate(c)}
for m in z.b.mal:
    e=m.evaluated_get(dg); me=e.to_mesh(); n=len(me.vertices); P=np.empty(n*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); R=np.empty(n*3,np.float32); m.data.vertices.foreach_get('co',R); R=R.reshape(-1,3); E=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
    lr=np.linalg.norm(R[E[:,0]]-R[E[:,1]],axis=1); lp=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1); k=np.median(lp/(lr+1e-9)); rz=lp/(lr+1e-9)/k; ruim=np.nonzero(rz>3)[0]
    print('MALHA',m.name,'arestas',len(E),'esticadas',len(ruim),'max',round(float(rz.max()),1))
    gs=[g.name for g in m.vertex_groups]
    import collections; C=collections.Counter()
    for i in ruim[np.argsort(-rz[ruim])][:3000]:
        par=[]
        for v in E[i]:
            w=sorted(((g.weight,gs[g.group]) for g in m.data.vertices[v].groups),reverse=True)[:2]; par.append('+'.join(f"{'a%d.%d'%cad[x] if x in cad else x}:{a:.1f}" for a,x in w))
        C[' | '.join(sorted(par))]+=1
    for a,b in C.most_common(7): print('   ',b,a)
    e.to_mesh_clear()
'''
open('/content/dbg.py','w').write(src); open('/content/dbg2.py','w').write(d2)
print(subprocess.run("ls /content/r/video/scripts | wc -l; tail -8 /content/rende.log; /content/blender/blender -b -P /content/dbg.py -- /content/ph /content 60 4 04b:900 2>&1 | grep -A8 'MALHA\\|Error\\|Traceback' | head -70", shell=True, capture_output=True, text=True).stdout)
