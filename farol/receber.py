import os,subprocess,json,base64,urllib.request,pathlib
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import hmac, hashlib
from pathlib import Path
def receber():
 tmp=Path(os.environ['RUNNER_TEMP'])
 key=serialization.load_pem_private_key((tmp/'mix.pem').read_bytes(),password=None)
 b=base64.b64decode((tmp/'mix.bin').read_text())
 secret=key.decrypt(b[:384],padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),algorithm=hashes.SHA256(),label=None))
 assert hmac.compare_digest(hmac.digest(secret[32:],b[384:-32],"sha256"),b[-32:])
 dec=Cipher(algorithms.AES(secret[:32]),modes.CTR(b[384:400])).decryptor()
 src=json.loads(dec.update(b[400:-32])+dec.finalize())
 for i,entry in enumerate(src):
  ok=False
  for link in entry:
   if not link.startswith(('https://elevenlabsusercontent.com/', 'https://storage.googleapis.com/')):continue
   try:
    a=urllib.request.urlopen(link,timeout=30).read()
    if len(a)>6000:
     Path('take%d.mp3'%i).write_bytes(a)
     ok=True;break
   except Exception as e: print('Falha de áudio',i,type(e).__name__,getattr(e,'code',''))
  if not ok:raise Exception('Falha na faixa %s'%i)
  print('Faixa',i,len(a))
if __name__=='__main__':receber()
