from special import *
def modecard(x,y,k,v,title,sub,color):
 if k<0:return
 push(x,y,k,-1.45)
 slant(-116,-23,217,71,D,18)
 slant(-123,-24,46,71,color,17)
 txt(v,-88,26,36,D,0,.5,38)
 txt(title,-57,3,21,W,1,0,150)
 txt(sub,-57,29,16,color,1,0,150)
 pop()
def splitmeters(x,y,vs,k,desc,cl=Y,tagline=''):
 push(x,y,k)
 w=222
 card(-w/2,-44,w,95,'ea0b1227',13)
 txt(desc,0,-14,16,W,1,.5,205)
 txt(vs,0,34,44,cl,0,.5,w-18)
 box(-90,47,180,4,cl,1)
 pop()
def rival(x,y,j,k,c=Y):
 push(x,y,k)
 square(0,0,38,D);square(0,0,35,c);square(0,0,30,D);bot(j,0,1,.5,t=1.98)
 pop()
def pair(left,right,t,d,c1,c2,mid='X'):
 push(640,91,jump(t,d),-2)
 slant(-219,-35,192,58,colors[left],17)
 slant(16,-35,190,58,colors[right],17)
 square(0,-8,34,D)
 txt(c1,-109,5,25,dark(left),1,.5,133)
 txt(c2,117,5,25,dark(right),1,.5,133)
 txt(mid,0,6,36,Y,0,.5,43)
 pop()
def barx(x,y,msg,col,k=1):
 push(x,y,k)
 card(-135,-28,270,57,navy,12,2,col);txt(msg,.5,10,24,W,1)
 pop()
def orange(q,e,d):
 gap=int(round(max(q[:,0])-q[1,0]))
 x=638;y=77
 push(x,y,jump(e+.15,d+.12),-1.2)
 slant(-155,-38,290,83,D,17)
 txt('CLAUDE ATÉ A PONTA',-2,-9,16,colors[1],1)
 if gap>0:txt(str(gap)+' m',0,32,41,W)
 else:txt('LÍDER',0,33,40,Y)
 pop()
def ringspot(x,y,r,t,cl=Y):
 if 0<=t<=1.3:
  k=1-t/1.3
  square(x,y,r*(1.2-.5*k),rgba(D,k),7);square(x,y,r*(1.2-.5*k),rgba(cl,k),4)
def feast(e,d,n,j):
 push(637,100,jump(e+.02,d),-3.2)
 slant(-187,-34,355,66,D,17)
 txt('BARRACAS ATINGIDAS',-149,9,20,W,1,0,229)
 txt('x'+str(n),121,15,48,Y)
 pop()
def fx1(b,stage,e,t,i,clock):
 key=b['art'];d=b['d'];q=stage.q
 if key=='oito':
  if e<3.67:smallcap('TURBO À DIREITA',e-.5,3,C,36,636,88)
  else:
   post(b,e,'8 DE 10',3.81,d,Y,'PEDIRAM A DIREITA',59)
   if e>4.04:
    xx,yy,zz=S(stage.r,*pt(121,4.6,.06))
    if zz>2 and 157<xx<1043 and 151<yy<475:arrow(xx,yy,.83,clock,12,C)
 elif key=='coroa' and e>4.56:
  if e<6.73:smallcap('GEMINI NA FRENTE',e-4.56,2.17,C)
  elif e>7.05:post(b,e,'COROA POR MINHA CONTA',7.05,d,colors[0],None,38)
 elif key=='vacuo' and 3.75<e<8.95:
  if e<6.75:
   smallcap('VÁCUO',e-3.75,3.,T)
   if e>4.5:
    x,y,z=S(stage.r,*worldpos(q[0],1.65))
    if 115<x<1000 and 105<y<548 and z>0:arrow(x-10,y-7,.89,clock,9,C)
  else:post(b,e,'QUEM VEM ATRÁS ACELERA',6.77,9.13,T,None,39)
 elif key=='teto' and e>5.71:
  smallcap('BARULHO NO TETO?',e-5.71,d-5.71,Y,39)
 elif key=='cartola' and e>.31:smallcap('INKLING   /   PULAR',e-.31,2.62,W,36)
 elif key=='saída':
  if e>4.1:post(b,e,'SAÍDA DE EMERGÊNCIA',4.25,6.59,Y,'VOO 002   •   INKLING',48)
  if e>6.48:bang(872,246,jump(e-6.48,d-6.48),'POU!',R,11)
  flare(e-6.37,.69)
 elif key=='ponte':
  if e>4.7 and b['act']==1:
   smallcap('PONTE DO SALTO',e-4.71,2.87,'ff8cbf')
   if e>7:post(b,e,'1,17 s NO AR',7.1,d,colors[6],'KIMI   /   VOLTA 1',45)
 elif key=='sessenta' and e<3.8:
  splitmeters(640,96,str(round(q[:,0].max()-q[9,0]))+' m',jump(e,3.7),'ATRÁS DO LÍDER',W)
 elif key=='duelo':
  if e<3.64:pair(0,2,e,3.55,'GPT','GEMINI')
  if e>4.3:post(b,e,'RETOMOU A PONTA',4.48,d,C,None,42)
 elif key=='eco' and e<2.5:smallcap('ELE LEMBROU',e,2.53,Y)
 elif key=='bateu':
  if e<1.66:beacon(stage,0,e,jump(e,1.65),'GPT',colors[0])
  else:
   flare(e-1.65,.66)
   if e<3.2:bang(872,154,jump(e-1.64,1.59),'TUM!',Y,11)
   if e>3.31:post(b,e,'ERA O OUTRO TETO',3.35,d,Y,None,45)
 elif key=='teto2':
  if e>1.05:
   flagpoint(1020,142,jump(e-1.05,d-1.05),'1 VOLTA','NO PRÓPRIO EIXO',colors[0])
 elif key=='feira':
  if .5<e<3.31:smallcap('5 PEDIRAM O ATALHO',e-.53,2.84,T)
  if e>3.49:
   post(b,e,'2 BARRACAS NO CAMINHO',3.58,d,Y,'FEIRA DO SEU ZÉ',43)
   for gate,dist in [(2303,12.85),(2382,17.55)]:
    x1,y1,z1=S(stage.r,*pt(gate,dist,1.79))
    if 242<x1<1030 and 145<y1<474 and z1>0:arrow(x1,y1,.74,e,16,Y)
 elif key=='safas' and e>4.56:smallcap('KIMI NA FRENTE',e-4.59,2.6,colors[6])
 elif key=='giro' and e<3.22:
  pair(3,1,e,3.19,'QWEN','CLAUDE','+')
  flare(e-.16,.46)
 elif key=='coelho':
  flare(e-.33,.55)
  if .25<e<2.3:smallcap('SEGUNDO GIRO DO INKLING',e-.22,2,W,37)
  if e>3.1:
   # A hand-drawn bunny pops out of a top hat.
   push(913,197,jump(e-3.15,d-3.12),10+5*sin(e*6))
   for x in [-1,1]:
    push(x*21,-54,1,17*x);card(-11,-56,21,65,W,14,4);box(-6,-49,12,44,'ff95c7',6);pop()
   square(0,-35,45,D);square(0,-35,40,W)
   for x in [-1,1]:ell(15*x,-43,4.5,7,D)
   ell(0,-28,5,4,R);line(0,-23,0,-16,D,2)
   box(-54,-4,108,78,D,10);box(-54,-5,108,22,R)
   box(-82,-14,164,23,D,9);txt('?',0,62,48,Y)
   pop()
 elif key=='vencedor1':
  if 1.08<e<4.8:smallcap('KIMI   +   1 VOLTA',e-1.12,3.5,colors[6])
  if e>5.24:post(b,e,'115 m ATRÁS',5.25,d,colors[1],'CLAUDE   •   10º',56)
 elif key=='estica':
  orange(q,e,d)
  if b['id']=='turbo2'and e>2.88:post(b,e,'+ 2 SEGUNDOS',2.98,d,Y,'AINDA EM ÚLTIMO',45)
 elif key=='previsao' and e>3.91:
  smallcap('O MURO É SEU!',e-3.91,d-3.91,colors[9],39,631,103)
  flare(e-(94.75-b['a'])/(b['b']-b['a'])*d,.42)
 elif key=='previsao2':
  if e>.8:post(b,e,'O PROFETA DE CARTOLA',1.1,d,Y,'INKLING ACERTOU',55)
 elif key=='azul':
  if e<3.76:
   xx,yy,zz=S(stage.r,*pt(765,-4.6,.09))
   if zz>2 and 180<xx<1005 and 100<yy<547:arrow(xx,yy-.02,1.,clock,57,C)
  if e>1.53:beacon(stage,1,t,pulse(e-1.53,d-1.53),None,colors[1])
 elif key=='ganhou':
  if e<3.55:beacon(stage,1,t,pulse(e,3.56),None,colors[1])
  if e<5.01:
   badge(640,88,jump(e+.12,5.04),'CLAUDE   •   '+str(int(q[1,13])+1)+'º',colors[1],D,29)
  else:post(b,e,'DE ÚLTIMO PRA PRIMEIRO!',5.01,d,Y,'MENOS DE 30 s',52)
  if 112.69<=t and e>=3.48:confetti(e-3.5,31)
 elif key=='combo':
  for j,(label,st)in enumerate([('ESTILINGUE',.54),('VÁCUO',1.59),('FAIXA',2.12)]):
   if e>st:
    barx(180,164+j*70,label,[Y,T,C][j],jump(e-st,d-st))
  if e>3.14:post(b,e,'194 km/h',3.15,7.93,Y,'PICO DO CLAUDE',58)
  if e>7.43:smallcap('NITRO INTACTO',e-7.47,d-7.47,T)
 elif key=='bonus' and e>5.4:post(b,e,'PERDEU O BÔNUS!',5.5,d,colors[1],'O PREÇO DA LIDERANÇA',46)
 elif key=='dupla' and e>2.49:smallcap('RED BULL DE PASTEL' if False else 'GEMMA NA CAÇA',e-2.53,3.2,'ff768b')
 elif key=='onibus':
  gap=round(np.ptp(q[:,0]))
  splitmeters(640,77,str(gap)+' m',jump(e,d),'DO 1º AO 10º',T)
  if e>2.4:
   push(629,624,jump(e-2.42,d-2.42),-2)
   card(-101,-34,207,70,'ffc72a',12,6)
   for j in range(6):box(-90+j*32,-24,27,32,'264a62',3)
   for side in (-1,1):
    square(side*65,34,18,D);square(side*65,34,8,W)
   box(99,15,9,10,W);txt('PASTEL EXPRESS',-1,25,16,D,1,.5,111);pop()
 elif key=='metade':
  if e>2.46:smallcap('MEIO PASTEL',e-2.56,d-2.56,Y,38)
 elif key=='conta2':
  if e>.14:feast(e-.14,d-.14,1+int(t>148.05),9)
  flare(e-.04,.5)
 elif key=='nota':
  if e>1.02:receipt(1005,173,jump(e-1.06,d-1.06)*1.13,6.,0,2,'Inkling + Gemini')
  if e>3.6:post(b,e,'PENDURA NA CONTA',3.61,d,Y,None,48)
 elif key=='pato':
  if e>5.52 and e<7.6:smallcap('LÁ VEM A CARONA',e-5.53,2.,Y,36)
 elif key=='vencedor2':
  if e<4.6:pair(1,4,e-.22,4.17,'CLAUDE','DEEPSEEK')
  if e>6.16:post(b,e,'CLAUDE EM PRIMEIRO',6.35,d,colors[1],'TAVA EM ÚLTIMO',53)
 elif key=='receio' and e>2.83:post(b,e,'MEDO DE QUÊ MESMO?',2.96,d,Y,'RÁDIO DO LHAMA',51)
 elif key=='talento' and e>2.05:smallcap('MEU TALENTO',e-2.33,d-2.33,colors[0])
 elif key=='semuso':
  beacon(stage,7,e,pulse(e,d),'LLAMA',colors[7])
  if e>1.53:smallcap('SEM USAR O MURO',e-1.65,d-1.65,T,42)
 elif key=='vaga':
  if e<4.9:pair(6,0,e,4.85,'KIMI','GPT')
  if e>2 and e<3.88:bang(924,182,jump(e-2,1.88)*.83,'OPA!',R,8)
  if e>4.12:post(b,e,'ESSA VAGA É MINHA!',4.14,d,Y,None,44)
 elif key=='ultrapassa':
  if e<3.11:smallcap('+ TURBO DE MURO',e-.46,2.5,Y)
  if e>4.16:post(b,e,'LLAMA NA PONTA',4.22,d,colors[7],None,43)
 elif key=='arquivo':
  smallcap('2 SETORES? NÃO.' if False else '12 SEGUNDOS ANTES',e,d,Y)
  if e>1.19:post(b,e,'FLAGRANTE',1.22,d,R,'O CORAJOSO',64)
 elif key=='reset':
  if e<3.19:smallcap('SETOR 2   /   3',e-.21,2.98,T)
  else:post(b,e,'MURO LIBERADO',3.23,d,Y,None,44)
 elif key=='muro3':
  for j,(v,tm)in enumerate([(5,209.28),(8,210.62),(3,211.07)]):
   sec=e-(tm-b['a'])/(b['b']-b['a'])*d
   if sec>0:
    modecard(178,272+j*91,jump(sec,d-e+sec),str(j+1),namesUP[v],'+ TURBO',colors[v])
  if e>6.09:post(b,e,'VAGAS ESGOTADAS',6.15,d,Y,None,48)
 elif key=='apareceu':
  if e>4.49:smallcap('ELA VOLTOU!',e-4.59,d-4.59,colors[6])
 elif key=='sete':
  if e>1.46:smallcap('7 PEDIDOS   /   ? ATALHOS',e-1.49,d-1.49,T,39)
 elif key=='unica':
  if .66<e<3.58:post(b,e,'SÓ A KIMI',.69,3.58,colors[6],'CORTOU A FEIRA',51)
  if 3.87<e<6.16:beacon(stage,5,e,1,None,colors[5])
 elif key=='rebatida':
  for j,(message,sr)in enumerate([('BATEU',.41),('TURBO',1.74),('RODOU',3.13)]):
   if e>sr:
    modecard(190,184+j*99,jump(e-sr,d-sr),str(j+1),message,'MiMo',[Y,T,R][j])
  if e>3.43:post(b,e,'TUDO EM 0,03 s',3.46,d,Y,None,56)
 elif key=='frita' and e>4.4:smallcap('PASTEL NÃO VOA?',e-4.65,d-4.65,W)
 elif key=='terceiro':
  if e<2.13:smallcap('QWEN EM 3º',e,2.1,colors[3])
 elif key=='caiu':
  if e<4.59:splitmeters(638,95,str(int(q[3,13])+1)+'º',jump(e,4.58),'QWEN',colors[3])
  if e>4.88:post(b,e,'DE 3º PRA ÚLTIMO',4.89,d,colors[3],None,53)
