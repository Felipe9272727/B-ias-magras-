import json,gzip,os,struct,math,urllib.request as U,subprocess
os.makedirs('/content/pol',exist_ok=True); H={'User-Agent':'asset-search'}
def g(u): return U.urlopen(U.Request(u,headers=H),timeout=60).read()
f='/content/pol/paths.gz'
if not os.path.exists(f): open(f,'wb').write(g('https://huggingface.co/datasets/allenai/objaverse/resolve/main/object-paths.json.gz'))
P=json.loads(gzip.open(f).read()); C={}
for q in ('octopus','octopus swimming','octopus animated','octopus realistic','kraken','kraken tentacle','tentacles animated','polvo','pulpo'):
    u=f"https://api.sketchfab.com/v3/search?type=models&q={q.replace(' ','%20')}&animated=true&count=24"
    for _ in range(4):
        try: d=json.loads(g(u))
        except Exception as e: print(q,e); break
        for m in d['results']: C[m['uid']]=(m['name'][:40],m.get('faceCount'),m.get('animationCount'),(m.get('license') or {}).get('label'))
        u=d.get('next')
        if not u: break
T=[u for u in C if u in P]; print(len(C),'achados',len(T),'no Objaverse')
def olha(p):
    b=open(p,'rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); B=b[28+k:]; R=[]
    for an in j.get('animations',[]):
        big=0; mx=0; tm=0
        for c in an['channels']:
            if c['target']['path']!='rotation': continue
            s=an['samplers'][c['sampler']]; a=j['accessors'][s['output']]; 
            if a['componentType']!=5126: continue
            v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); W=[struct.unpack_from('<4f',B,o+16*n) for n in range(0,a['count'],max(1,a['count']//24))]
            m=max(2*math.degrees(math.acos(min(1,abs(sum(x*y for x,y in zip(W[0],w)))))) for w in W); mx=max(mx,m); big+=m>8; tm=max(tm,j['accessors'][s['input']].get('max',[0])[0])
        R.append((an.get('name','')[:18],round(tm,1),'s',big,'ossos',round(mx)))
    return len(j.get('skins',[{}])[0].get('joints',[])) if j.get('skins') else 0,R
for u in T:
    p=f'/content/pol/{u}.glb'
    try:
        if not os.path.exists(p): open(p,'wb').write(g('https://huggingface.co/datasets/allenai/objaverse/resolve/main/'+P[u]))
        n,R=olha(p); R.sort(key=lambda r:-r[3]); print(u[:8],C[u],'juntas',n,R[:4])
    except Exception as e: print(u[:8],C[u],'ERRO',str(e)[:60])
