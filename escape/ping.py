import sys,json,time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'.')
from clientes import perguntar_ia
E=[('dona','or:anthropic/claude-sonnet-5.5'),('haiku','or:anthropic/claude-haiku-5.5'),('qwen','or:qwen/qwen4-35b-a3b'),('luna','or:openai/gpt-6-luna'),('mimo','or:xiaomi/mimo-v2.6-flash'),('glm','or:z-ai/glm-5.4'),('deepseek','ds:deepseek-flash')]
def f(x):
    t=time.time(); r=perguntar_ia({'id':x[0],'provider':x[1]},'Responda só JSON.','Responda {"ok":true,"frase":"<uma frase curta em português dizendo seu nome de modelo>"}',max_tokens=200)
    return x[0],round(time.time()-t,1),r.get('ok'),(r.get('dados') or {}).get('frase'),r.get('cost_usd'),(r.get('error') or '')[:100]
with ThreadPoolExecutor(7) as ex:
    for row in ex.map(f,E): print(row)
