# baixa os escaneados livres (cada um na sua pasta vazia), corta e encolhe no Blender e guarda o resultado no release
set -e
aqui=$(cd "$(dirname "$0")" && pwd); mkdir -p $PH/crus
pega() { mkdir -p $PH/crus/$1; curl -fsSL --retry 4 -A "Mozilla/5.0" -o $PH/crus/$1/bruto "$2" || echo "NAO VEIO $1"; ls -l $PH/crus/$1; head -c 4 $PH/crus/$1/bruto | xxd | head -1; }
SI=https://3d-api.si.edu/content/document
pega concha "https://www.blenderkit.com/api/v1/downloads/847e8d4d-c2fd-41a9-b35c-d8a9003540af/?scene_uuid=00000000-0000-4000-8000-000000000000"
pega leque "$SI/3d_package:eec586cd-ac2e-49fb-b11a-e566545eeea0/resources/Cardium_costatum-150k-4096_std.glb"
pega torcida "$SI/3d_package:2bc117dd-1a40-41a4-a921-f25dfaad7642/resources/Trisidos_tortuosa-150k-4096_std.glb"
pega craca "$SI/3d_package:dab07af4-2197-45da-878a-d1912636e6bb/resources/Tetraclita_squamosa_milleporosa-150k-4096_std.glb"
# o arquivo do BlenderKit pode vir como endereço em vez de arquivo
python3 -I - $PH/crus/concha <<'P'
import json, sys, urllib.request
p = sys.argv[1] + '/bruto'; b = open(p, 'rb').read()
if b[:1] in b'{[' and len(b) < 100000:
    u = json.loads(b).get('filePath'); print('endereco', u and u.split('?')[0]); r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}); open(p, 'wb').write(urllib.request.urlopen(r, timeout=200).read())
P
head -c 12 $PH/crus/concha/bruto | xxd
$BLENDER -b --python-exit-code 7 -P $aqui/coisas_corta.py -- $PH/crus $SAIDA
ls -l $SAIDA; gh release upload etapa1-insumos $SAIDA/chao_coisas_v1.blend --clobber && rm $SAIDA/chao_coisas_v1.blend
