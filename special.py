from tv import *
def smallcap(msg,t,d,fg=Y,sz=38,x=640,y=116,angle=-2):
 if not 0<t<d:return
 push(x,y,jump(t,d),angle+.67*sin(t*3))
 w=min(670,fm(msg,sz,0))+50;slant(-w/2-8,-sz*.78,w,sz*1.29,D,12)
 txt(msg,0,sz*.22,sz,fg,0,.5,w-32)
 pop()
def arrow(x,y,size,t,ang=-29,col=Y):
 # point of hand-drawn arrow lands on x,y
 push(x,y,size*(1+.071*sin(t*7)),ang)
 q=[(0,0),(-41,-19),(-29,-21),(-55,-68,-103,-49),(-48,-89,-19,-29),(-13,-44)]
 poly(q,D,8);poly(q,col);pop()
def beacon(stage,j,t,obs,txt1=None,c=Y):
 if obs<.01:return
 p=worldpos(stage.q[j],1.33)
 x,y,d=S(stage.r,*p)
 if d<2.1 or not 140<x<1120 or not 135<y<604:return
 h=clamp(730/d,28,119)
 x=clamp(x,99,1170)
 gy=max(76,y-1.09*h)
 push(x,gy-(1-obs)*19,obs)
 poly([(-16,-18),(16,-18),(0,0)],D,8);poly([(-16,-18),(16,-18),(0,0)],c)
 if txt1:badge(0,-39,1,txt1,c,D,19,195)
 pop()
def tag(x,y,txt1,col=Y,k=1,w=0):
 push(x,y,k)
 w=max(w,fm(txt1,20)+34)
 slant(-w*.5-3,-20,w,40,col)
 txt(txt1,0,7,20,D,1)
 pop()
def bang(x,y,k,txt1,col=Y,r=0):
 if k<=0:return
 push(x,y,k,r)
 p=[(sin(b*pi/9)*(.84+.15*cos(b*3))*(115+8*(b%3)),cos(b*pi/9)*(.8+.15*cos(b*3))*91)for b in range(18)]
 poly(p,D,13);poly(p,col);poly(p,W,3)
 inked(txt1,0,16,49,W,155,8);pop()
def confetti(e,amount=92):
 if e<0:return
 rng=random.Random(424)
 for j in range(amount):
  x=rng.random()*1430-77+87*sin(e*1.34+j)
  y=(rng.random()*923+e*rng.uniform(111,260))%956-122
  if e<1.2:y-=470*max(0,1-e)
  push(x,y,1,e*112+j*43)
  box(-4,-8,max(1.85,8*abs(sin(5*e+j))),16,[Y,T,W,R,P,'ff7a38'][j%6],1);pop()
def thought(x,y,k,e,main,accent=Y,sup='',w=346):
 push(x,y,k,-2.2+.63*sin(e*2.9))
 h=78 if sup else 66
 card(-w/2,-h*.5,w,h,'fff9df',20,5,D)
 if sup:txt(sup,0,-8,17,D,1,.5,w-36)
 txt(main,0,26 if sup else 14,37,D,0,.5,w-24)
 for px,py,pr in [(72,h*.56,14),(85,h*.98,8)]:
  square(-px,py,pr+4,D);square(-px,py,pr,'fff9df')
 pop()
def flagpoint(x,y,k,name,sub,c=Y):
 push(x,y,k,-3)
 slant(-161,-46,313,74,c,22)
 txt(name,0,11,58,D,0,.5,279)
 slant(-153,28,290,36,D);txt(sub,-1,54,19,W,1,.5,275)
 pop()
def teller(speaker,summary,start,ts,dur,x=640,y=606,sz=42,col=Y):
 if not start<=ts<start+dur:return
 poster(summary,ts-start,dur,col,speaker,x,y,sz)
def post(b,e,msg,st,end,col=Y,label=None,sz=48,xy=(640,634),mx=658):
 poster(msg,e-st,min(b['d'],end)-st,col,label,*xy,sz,mx)
def intro(b,stage,e,t,i,clock):
 art=b['art'];d=b['d']
 if art=='dez':
  streaks(e,.86)
  if e<2.91:
   push(317,216,jump(e+.06,3.02),-8)
   inked('10',-43,3,196,Y,215,16,1);inked('IAs',-20,-6,156,W,242,16,0)
   slant(-171,26,314,54,R,19);txt('UMA CORRIDA',-4,67,45,W)
   pop()
  elif e<4.59:
   inked('?!',940,200,98+15*sin(e*8),Y,175,10)
  else:
   ex=e-4.57
   push(641,94,jump(ex,d-4.61),-2)
   slant(-287,-52,561,92,D,22)
   inked('O ÚLTIMO',-4,20,73,W,278,7,1)
   if ex>1.22:
    push(4,0,popscale(ex-1.22));inked('MANDA!',2,20,77,Y,251,7,0);pop()
   else:
    inked('DECIDE',5,20,74,Y,249,7,0)
   pop()
   if ex>1.46:beacon(stage,3,clock,pulse(ex-1.43,d-6.01),None,P)
 elif art=='endereco':
  if e>.96:
   xx,yy,zz=S(stage.r,*pt(2303,12.85,1.47))
   if 95<xx<1160 and 119<yy<635 and zz>.1:
    arrow(xx+9,yy-24,1.26*jump(e-.97,3.16),e,31)
   post(b,e,'GUARDA ESSA BARRACA',1.,4.2,Y,None,49)
 elif art=='pedido':
  # Re-typeset viewer request from the channel.
  y=e-.13
  push(29,545+161*(1-pulse(y,d-.18,.31)),1,-.71)
  card(1,0,712,131,D,26,4,W)
  square(65,65,43,'018fac');ell(67,71,29,20,Y);square(57,55,20,Y);square(52,53,3.6,D);ell(40,63,14,5,'ff9030')
  txt('@PatoGamer_SCI',127,45,23,Y,1,0)
  txt('Mano faz velozes e furiosos com IA',127,95,30,W,1,0,547)
  pop()
  if e<2.84:smallcap('IDEIA DE INSCRITO',e,2.84,Y,35,309,97)
  elif e>3.67:bang(1071,160,jump(e-3.67,d-3.67),'FOI ELE!',Y,-9)
 elif art=='regras':
  if e<4.84:
   push(243,173,jump(e,4.84),-5)
   inked('6 VOLTAS',0,0,82,Y,362,12)
   slant(-142,19,261,39,D);txt('3 SETORES EM CADA',-5,47,18,W,1)
   pop()
   if e>3.26:flare(e-3.41,.58)
  else:
   flagpoint(976,165,jump(e-4.83,d-4.83),'ÚLTIMO','ESCOLHE A NOVA LEI',colors[1])
 elif art=='empilha':
  if e<3.18:
   post(b,e,'VALE PRA TODO MUNDO',0,3.15,Y,'ATÉ PRO AUTOR',55)
  else:
   for z0 in range(5):
    start=3.26+z0*.49
    if e<start:continue
    x=360+142*z0
    push(x,102,jump(e-start,d-start),(-1)**z0*3)
    card(-58,-46,116,91,D,16,3,W if z0<4 else Y)
    txt('LEI '+str(z0+1),1,-13,18,ash,1)
    txt('?',0,33,47,Y)
    if z0!=4:txt('+',71,12,31,W,1)
    pop()
   post(b,e,'AS LEIS SE ACUMULAM',3.93,d,Y,None,52)
 elif art=='decide':
  if e<4.71:
   push(47-360*(1-pulse(e,4.69)),89)
   card(0,0,333,225,'eb0b1024',17,3,'faf4e7')
   box(11,11,311,45,colors[0],10);txt('O GPT RECEBE',162,43,26,D,1)
   entries=['3º na largada','Turbo na direita','Curva à esquerda','9 adversários']
   for k,info in enumerate(entries):
    if e<.1+k*.53:continue
    square(31,84+k*36,5.5,T);txt(info,48,92+k*36,22,W,1,0,276)
   pop()
   badge(195,355,jump(e,4.69),'EXEMPLO DO INÍCIO',D,Y,15)
  elif e<7.49:
   for j,(label,v)in enumerate([('RITMO','ATAQUE'),('LINHA','DIREITA'),('MANOBRA','NITRO')]):
    if e<4.78+j*.46:continue
    push(357+j*282,525,jump(e-4.78-j*.46,7.49-4.78-j*.46),-3)
    slant(-125,-23,240,116,D,18)
    txt(label,1,10,21,T,1)
    txt(v,1,72,55,Y);pop()
  else:post(b,e,'O JOGO EXECUTA',7.49,d,W,'A IA DECIDE',51)
 elif art=='ceder':
  if e<3.7:
   post(b,e,'VOCÊ PERDERIA DE PROPÓSITO?',0,3.68,Y,None,59,(640,617),1080)
  else:
   push(981,185,jump(e-3.66,d-3.66),4)
   slant(-187,-54,358,100,D,25);txt('CEDER',0,13,65,Y)
   txt('OPÇÃO DISPONÍVEL',0,79,21,D,1,.5,340,5);txt('OPÇÃO DISPONÍVEL',0,79,21,W,1)
   pop()
 elif art=='ameaca':
  if e<3.2:badge(184,69,jump(e,3.22),'MiMo   •   Nº 13',colors[5],D,23)
  if 3.38<e<5.5:smallcap('CADÊ O CARRO?',e-3.38,2.12,Y,44,667,130)
  if e>5.43:
   post(b,e,'ELA LARGA EM PRIMEIRO.',5.42,d,Y,None,61,(640,608),1020)
   arrow(626,339,.92,e,24)
 elif art=='elenco':
  name='GPT-6.2 Sol' if e<3.55 else 'Inkling 2 Small'
  a1=e if e<3.55 else e-3.55
  badge(255,66,jump(a1,3.52),name.upper(),colors[0 if e<3.55 else 9],D,23,401)
  for n,u in enumerate(decks[0]):
   start=n*.091
   if e<start:continue
   x=84+n*43
   push(x,138,jump(e-start,d-start));bot(u,0,0,.35,0,0,e)
   if e>1 and u==i:square(0,0,24,W,2)
   pop()
 elif art=='partida':
  if e<4.31:
   push(640,103,jump(e+.1,4.49))
   card(-204,-40,408,83,D,19,4,W)
   for t1 in range(5):
    on=e>.81+t1*.58;x=(t1-2)*77
    square(x,0,33,'050a1b')
    if on:
     ell(x,0,58,58,rad(x,0,57,'f2ff002d','00ff002d'))
    square(x,0,27,'ff2649'if on else '4d3141')
    square(x-8,-9,8,'ff795e'if on else '66314a')
   pop()
   if e<2.65:poster('GP DO PASTEL',e,2.57,Y,'FELIPEX007 APRESENTA',640,592,84,920,-2.)
  else:
   flare(e-4.31,1.05)
   post(b,e,'VALENDO!',4.32,d,T,None,94,(640,144))
   streaks(e,.82)
def rulecard(b,e):
 n=int(b['mode'][-1]);q=rl[n-1];index=q['who']
 name,detail,short=[
 ('ESTILINGUE','2 s de turbo pro último a cada 2 s','10º  •  TURBO'),
 ('BATE E VOLTA','1ª pancada no muro por setor dá turbo','MURO  •  TURBO'),
 ('GRAVIDADE LUNAR','40% da gravidade. Pousou torto, roda.','40%'),
 ('ROUBA-TURBO','Bater atrás rouba velocidade','TOQUE  •  ROUBO'),
 ('PARA-CHOQUE DE MOLA','A batida empurra os dois pros lados','PULA PRA LÁ')
 ][n-1]
 c=colors[index];ch=Y if index==4 else c;dur=b['d']
 box(0,0,1280,223,lin(0,0,0,223,'92041126','00041126'))
 tag(155-376*(1-pulse(e,dur)),62,'LEI 0'+str(n)+' / 05',Y)
 badge(1090,66,jump(e+.01,dur),namesUP[index]+'   •   10º',c,dark(index),20)
 push(643,123+20*(1-pulse(e,dur)),jump(e+.03,dur),-1.7)
 inked(name,0,0,76,ch,735,13)
 pop()
 if e>1.23:
  push(640,594+148*(1-pulse(e-1.23,dur-1.23,.3)),1,-.7)
  w=max(334,min(fm(detail,24)+86,710))
  card(-w/2,-28,w,64,D,15,3,W)
  icon(n-1,-w/2+37,5,1.18,Y)
  txt(detail,22,13,24,W,1,.5,w-75)
  pop()
 if e>dur-3.31:
  push(642,660,jump(e-dur+3.31,3.31))
  for k in range(5):
   x=(k-2)*45;bg=Y if k<n else F
   card(x-19,-18,38,37,D,9,2,bg)
   if k<n:icon(k,x,0,.88,bg)
   else:txt('?',x,9,22,ash,1)
  pop()
def overlays(b,stage,e,t,i,clock,data):
 mode=b['mode'];art=b['art'];d=b['d']
 if mode in ('intro','grid','tease','luz'):intro(b,stage,e,t,i,clock)
 if mode.startswith('lei'):rulecard(b,e)
 if b['act'] in (1,2,3) and mode!='luz' and not mode.startswith('lei'):
  from effects1 import fx1
  fx1(b,stage,e,t,i,clock)
 if b['act']>=4 and not mode.startswith('lei'):
  from effects2 import extras
  extras(b,stage,e,t,i,clock,data)
 if art not in ('dez','pedido','partida','podio','medalha','pergunta') and mode in ('grid','intro'):logo(1152,664,.89)
 if mode=='replay' or mode.startswith('lei') or mode=='foto':
  flare(e,.55)
  if e<.24:
   z1=-517+1960*e/.23
   slant(z1,-15,62,771,Y,230);slant(z1+88,-15,127,771,D,230)
 if b['id']=='fim'and e>d-.75:box(0,0,1280,720,rgba(D,smth((e-d+.75)/.72)))
