from effects1 import *
from arte import s
def jumpcompare(stage,b,t,e,clock,first):
 # Two cameras, recorded at matching distances from takeoff on laps 3 and 4.
 # call from within the virtual-size transform. Unlike duplicate overlays these
 # are separately reprojected images.
 import broadcast as br
 k=(e-1.11)/2.95
 t2=203.6166666667+k
 stage.compose(t2,6,'!lado',e/b['d'],b['d'],clock)
 sec=stage.r.render()
 a.c.save()
 a.c.resetMatrix();a.c.translate(0,br.H);a.c.scale(1,-1)
 for n,dta in enumerate([sec,first]):
  pic=br.getpic(dta);w=br.Wd;h=br.H
  # centercrop to keep 9:16 region of each camera.
  a.c.drawImageRect(pic,s.Rect.MakeXYWH(w*.25,0,w*.5,h),s.Rect.MakeXYWH(w*n/2,0,w*.5,h),s.SamplingOptions(s.FilterMode.kLinear))
 a.c.restore();vignette()
 box(636,0,8,720,D);box(640,0,2,720,'ffc41e')
 for j,offset in enumerate([320,960]):
  name='VOLTA 3'if j==0 else 'VOLTA 4'
  bg=W if j==0 else Y
  head='NORMAL'if j==0 else 'GRAVIDADE 40%'
  total=1.23333333 if j==0 else 3.0166666667
  push(offset,67)
  slant(-199,-32,385,62,D,15);slant(-198,-32,164,62,bg,15)
  txt(name,-105,12,35,D)
  txt(head,80,10,21,bg,1,.5,196)
  pop()
  rate=max(0.,min(total,k))
  v=round(rate,2);txt1=('%.2f s'%v).replace('.',',')
  push(offset,619)
  card(-128,-40,256,98,D,16,2,bg)
  txt(txt1,0,7,50,bg)
  txt('NO AR' if k>0 and k<total else ('POUSOU!'if k>0 else 'VAI SALTAR'),0,40,19,T if k>=total else W,1)
  pop()
  if k>=total:flare(e-1.11-total*2.95,.42)
 if e>8.19:smallcap('2,45 VEZES MAIS TEMPO',e-8.46,b['d']-8.46,T,34,640,158)
def talkdisc(q,idx,secs,d,k=1):
 if secs<0:return
 x=978 if idx%2 else 932
 push(x,65,jump(secs,d),-2.5)
 card(-208,-34,400,79,D,14,3,W)
 txt('MENSAGEM 0'+str(idx),-87,-6,16,Y,1,.5,156)
 txt('DEEPSEEK',-89,25,24,W,1)
 for j in range(20):
  h=6+abs(34*cos(j*3.7+secs*8)*sin(j*.124+secs*5.43))
  box(5+j*8.1,3-h*.5,4.35,h,colors[4] if j>secs*5.71 else T,3.)
 pop()
def livelead(t,stage,e,d,ids):
 q=stage.q
 j=int(q[:,13].argmin())
 push(643,83,jump(e,d))
 slant(-147,-33,282,66,D)
 txt('NA FRENTE',-64,-5,14,ash,1)
 txt(namesUP[j],-59,21,22,W,1)
 n=abs(np.sort(q[:,0])[-1]-np.sort(q[:,0])[-2])
 txt(('%.1f m'%n).replace('.',','),70,13,37,colors[j],0,.5,112)
 pop()
def extras(b,stage,e,t,i,clock,data):
 k=b['art'];d=b['d'];q=stage.q
 if k=='voo':beacon(stage,3,e,pulse(e,2.8),'QWEN',colors[3])
 if k=='dvd':
  if e<4.63:
   splitmeters(644,82,('%.1f m'%q[3,4]).replace('.',','),jump(e,4.56),'ALTURA DO QWEN',colors[3])
  if e>4.25:
   w=e-4.24
   x=567+abs(320-(w*299)%640);y=109+abs(145-(w*214)%290)
   push(x,y,jump(w,d-4.24),-7)
   c=[T,P,Y,R,G][int(w*1.3)%5]
   inked('QWEN',0,0,49,c,163,9)
   ell(0,13,76,8,D);ell(0,12,66,4.7,c)
   pop()
 if k=='cair'and e>3.81:post(b,e,'QUEM CAIR PRIMEIRO...',4.11,d,Y,None,47)
 if k=='cientista' and e>4.92:smallcap('TESTE DA PONTE',e-5.17,d-5.17,colors[6],44)
 if k=='juntas':
  pair(6,6,e,d,'VOLTA 3','VOLTA 4')
  post(b,e,'145 km/h    X    142 km/h',1.73,5.1,W,'VELOCIDADE NA RAMPA',43)
 if k=='voos':jumpcompare(stage,b,t,e,clock,data)
 if k=='pouso':
  if e>2.48:smallcap('RODOU NO AR',e-2.47,3.4,colors[3],47);flare(e-2.54,.45)
 if k=='caça':
  if e<3.76:beacon(stage,0,e,pulse(e,3.72),None,colors[0])
  elif e>5.42:post(b,e,'QUAL CAMINHO?',5.64,d,Y,None,49)
 if k=='vota':
  if e<2.42:smallcap('VOCÊ NO VOLANTE',e-.14,2.31,T)
  else:
   push(640,588,jump(e-2.4,d-2.4))
   slant(-413,-32,377,83,D,18);slant(15,-32,375,83,D,18)
   txt('PISTA',-211,28,52,W)
   txt('FEIRA',198,28,52,Y)
   for n in [-1,1]:
    push(306*n,5,1,90*n)
    poly([(-18,10),(0,-8),(18,10)],W if n<0 else Y,7,False);pop()
   square(0,9,37,Y);txt('?',0,26,52,D)
   pop()
  if e>5.04:smallcap('ESCOLHE AGORA!',e-5.03,2.93,Y,39)
 if k=='blindado' and e>1.64:smallcap('ESCUDO ATIVADO',e-1.77,d-1.77,T)
 if k.startswith('fita'):
  n=int(k[-1]);talkdisc(q,n,e-.1,min(d-.1,4.1))
  if n>1 and e>3.71:
   if n==2:post(b,e,'DÉJÀ VU?',4.12,d,Y,None,51)
   elif n==3:post(b,e,'AQUI É A PONTE!',4.16,d,Y,None,44)
 if k=='nove':
  if e>1.26:
   post(b,e,'9 FEIRA   X   1 PISTA',1.28,d,Y,'A ESCOLHA DAS IAs',52)
   beacon(stage,7,e,pulse(e-1.58,d-1.58),'PISTA',colors[7])
 if k=='conta4'and e>.66:feast(e-.65,d-.65,3+int(t>=313.33333),5)
 if k=='maps':
  if e<3.48:badge(1071,63,1,'VOLTA 2',D,W,20)
  elif e<7.03:badge(1071,63,1,'VOLTA 4',D,Y,20)
  for st1 in (2.92,6.14):flare(e-st1,.44)
  if e>1.58:post(b,e,'RUA DA FEIRA, 2303',1.68,7.25,Y,'VOCÊ CHEGOU AO SEU DESTINO',54,(640,625),805)
 if k=='perseguir' and e>2.87:
  if e<6.13:smallcap('MiMo EM PRIMEIRO',e-3.01,3,Y)
  if e>6.51:beacon(stage,6,e,pulse(e-6.52,d-6.52),None,colors[6])
 if k=='vencedor4'and e>7.42:post(b,e,'GEMMA TEM UM PLANO',7.61,d,'ff8693',None,45)
 if k=='pix':
  if e>1.37:
   if e<4.38:thought(1012,163,jump(e-1.4,2.99),e,'ACEITA PIX?',Y,'GPT   •   OFERTA',281)
   else:thought(998,154,jump(e-4.45,d-4.45),e,'SÓ COM TROCO',colors[6],'KIMI   •   RESPOSTA',307)
 if k=='saque':
  for j,(who,when)in enumerate([(1,333.85),(2,335.1833),(9,338.0166)]):
   sec=e-(when-b['a'])/(b['b']-b['a'])*d
   if sec>.05:
    modecard(184,274+j*89,jump(sec-.02,d-e+sec),str(j+1),namesUP[who],'ROUBOU',colors[who])
  if e>2.31:smallcap('MiMo   •   EXTRATO',e-2.34,d-2.48,Y,41)
 if k=='juros':
  if e>1.13:pair(4,8,e-1.17,3.25,'DEEPSEEK','GEMMA','X')
 if k=='ultima':
  if e>6.48:smallcap('KIMI NO FIM DA FILA',e-6.68,d-6.71,'ff91bb')
 if k=='motor'and e>2.28:smallcap('MOTOR EMPRESTADO',e-2.35,3.1,T,38)
 if k=='altura':
  if e<5.69:
   v=q[6,4]
   splitmeters(640,96,('%.2f m'%v).replace('.',','),jump(e,5.67),'ALTURA DA KIMI',colors[6])
   if e>2.25:post(b,e,'PICO DE 6,22 m',2.33,5.7,Y,None,45)
 if k=='troca':
  if e<2.8:
   smallcap('RODOU!',e-.53,2.6,colors[1],44)
  else:livelead(t,stage,e-2.93,d-2.93,None)
 if k=='aposta':
  if e>2.01:
   push(977,137,jump(e-2.01,d-2.01),6)
   card(-173,-69,346,137,'ffd55d',6,5)
   for u in (-1,1):
    circle=70*u;square(circle*1.9,0,26,'edb340')
    txt('$',circle*1.9,12,34,'ffe18f')
   bot(4,0,2,.83,.0,1,e)
   for x in (-1,1):txt('5',x*141,15,42,D)
   txt('REAIS',0,57,12,D,1);pop()
 if k=='quatro':
  for j,txt0 in enumerate(['V4   •   SETOR 3','V5   •   SETOR 1','V5   •   SETOR 2','V5   •   SETOR 3']):
   v=e-.18-.67*j
   if v<0:continue
   push(206,169+93*j,jump(v,d-e+v),-2)
   card(-167,-32,345,75,D,15,3,colors[4])
   txt(txt0,-141,-4,14,T,1,0)
   txt('VOU DE PASTEL VOADOR...',-141,24,19,W,1,0,274)
   pop()
  if e>3.86:post(b,e,'CTRL+C    CTRL+V',4.06,d,Y,'4 DECISÕES SEGUIDAS',55)
 if k=='seta'and e>5.16:smallcap('CADÊ A SETA?',e-5.24,d-5.24,T)
 if k=='rodou'and e>2.5:post(b,e,'VOLTA ISSO!',2.74,d,Y,None,53)
 if k=='danca':
  for j,(idx,when)in enumerate([(8,1.06),(9,1.84),(3,2.54),(1,3.31)]):
   diff=e-when
   if diff>0:
    bg=colors[idx]
    push(203,170+85*j,jump(diff,d-when),-1)
    card(-150,-31,298,65,'f20d1635',12,3,bg)
    bot(idx,-105,-2,.41,0,0,e)
    txt(namesUP[idx],-62,7,20,W,1,0,166);txt(str(j+1),113,14,37,bg)
    pop()
    tt,vy,zz=S(stage.r,*worldpos(q[idx],.6))
    if 350<tt<1140 and 80<vy<517:ringspot(tt,vy,54,diff,bg)
  if e>3.92:post(b,e,'4 GIROS EM 0,12 s',4.16,d,Y,'BALÉ DA FEIRA',58)
 if k=='deolho':
  if e>4.25:
   n=int(q[8,13])+1;badge(641,92,jump(e-4.3,d-4.3),'GEMMA   •   '+str(n)+'º',colors[8],W,23)
 if k=='microfone' and e>4.78:
  if e<7.41:smallcap('LLAMA SEGURA A PONTA',e-4.81,2.57,colors[7],37)
  elif e>7.72:post(b,e,'DE NOVO ELE?',7.78,d,Y,None,54)
 if k=='todas':
  for n,(name,col)in enumerate(zip(['TURBO DO ÚLTIMO','MURO','GRAVIDADE','ROUBO','MOLAS'],[Y,'ff9750',P,T,'ff7394'])):
   v=e-1.-n*.95
   if v>0:
    push(181,160+n*72,jump(v,d-e+v),-.8)
    card(-141,-24,275,54,D,9,3,col);icon(n,-111,2,1.03,col)
    txt(name,-82,10,20,W,1,0,207);pop()
 if k=='quica'and e>3.35:
  bang(924,182,jump(e-3.58,d-3.58),'BOING!',Y,8)
 if k=='estrategia':
  if e>1.62:
   box(0,475,1280,245,lin(0,475,0,720,'00041124','d3041124'))
   badge(640,553,jump(e-1.64,d-1.64),'QUANTOS ESCOLHERAM CEDER?',D,Y,23)
   val=int(min(180,(e-1.64)*53))
   inked(str(val)+' DECISÕES',640,663,73,W,660,12)
 if k=='racha':
  if e>.31:
   push(638,159,jump(e-.32,d-.32),-3.)
   inked('ZERO',0,0,130,Y,603,16);tag(0,54,'0 DE 180',D if False else Y,.9)
   pop()
 if k=='lider9':
  if e>1.17:post(b,e,'A CARTOLA!',1.28,4.66,Y,'INKLING NA LIDERANÇA',54)
 if k=='44m':
  if e>3.69:
   splitmeters(648,104,'44 m',jump(e-3.75,d-3.75),'KIMI   •   ATRÁS',colors[6])
   if e>5.95:post(b,e,'10º LUGAR' if False else 'ÚLTIMO LUGAR',6.11,d,W,None,48)
 if k=='tres':
  pair(9,0,e-.67,4.92,'NITRO','VÁCUO')
 if k=='quem':
  if e<3.2:smallcap('QUEM POUSA NA FRENTE?',e+.12,3.1,Y)
  if e>3.2:livelead(t,stage,e-3.35,d-3.35,None)
 if k=='sol':
  if e<4.22:smallcap('GPT LIDERA',e-.41,3.63,colors[0],51)
  else:livelead(t,stage,e-4.28,d-4.28,None)
 if k=='nitro':
  if e<7.62:
   gap=q[0,0]-np.sort(q[:,0])[-2]
   splitmeters(638,93,str(round(gap))+' m',jump(e,7.57),'VANTAGEM DO GPT',colors[0])
  if e>7.73:post(b,e,'1 NITRO GUARDADO',7.79,d,T,None,49)
 if k=='caldo':
  if e>1.4:thought(994,201,jump(e-1.4,d-1.4),e,'1 CALDO DE CANA','38d876','PEDIDO DO GPT')
 if k=='escolhas' and e>1.06:smallcap('O ÚLTIMO ATALHO',e-1.18,d-1.18,Y,46)
 if k=='vermelha':
  modecard(174,265,jump(e+.12,d),str(1),'GPT','LINHA LIVRE',colors[0])
  if e>1.74:modecard(174,361,jump(e-1.74,d-1.74),str(9),'GEMMA','FEIRA',colors[8])
  if e>3.2:beacon(stage,8,e,pulse(e-3.18,d-3.18),None,colors[8])
 if k=='barraca':
  x,y,l=S(stage.r,*pt(2303,12.85,1.03))
  if e>1.02 and e<3.69 and 90<x<1170 and 93<y<560:
   arrow(x+11,y-11,1.1,e,38);ringspot(x,y,69,e-2.56,Y)
  if e>3.66:flare(e-3.75,.63);smallcap('DE NOVO!',e-3.76,d-3.74,Y,51)
 if k=='rodoufinal':
  if e<3.23:
   flare(e-1.01,.71)
   if e>1.12:bang(899,176,jump(e-1.09,2.13),'NÃO!',R,7)
  if e>3.24:post(b,e,'PEDIDO CANCELADO',3.33,d,Y,'CALDO DE CANA',54)
 if k=='como':post(b,e,'COMO ELA SAIU EM SEGUNDO?',1.73,d,colors[6],None,48,(640,622),692)
 if k=='poronde':
  if e<2.47:smallcap('1   /   ROUBA DO DEEPSEEK',e-.56,2.01,P)
  elif e<4.18:smallcap('2   /   ACERTA A BARRACA',e-2.48,1.73,Y)
  else:smallcap('3   /   SEGUE POR DENTRO',e-4.19,d-4.22,T)
 if k=='murofim':
  gap=q[8,0]-q[6,0]
  if e<6.55:splitmeters(640,85,str(round(gap))+' m',jump(e,6.53),'GEMMA   /   KIMI',colors[6])
  if e>6.39:
   x,y,dd=S(stage.r,*pt(2697,6.84,1.29))
   if 134<x<1120 and 160<y<652 and dd>0:arrow(x,y,1.,e,24)
   smallcap('OLHA O MURO!',e-6.54,d-6.58,Y)
 if k=='roubofim':
  if e<4.98:post(b,e,'TURBO DO LLAMA',.73,4.84,Y,'01   /   BATE E VOLTA',49)
  else:
   flare(e-5.21,.4)
   post(b,e,'KIMI ROUBA DA GEMMA',5.11,d,colors[6],'02   /   ROUBA-TURBO',44)
 if k=='final':
  if e<3.37:pair(6,8,e,3.37,'KIMI','GEMMA')
  elif e<6.06:pair(0,4,e-3.38,2.67,'GPT','DEEPSEEK')
  else:
   gap=max(0,round(6*L-np.max(q[:,0])))
   splitmeters(639,92,str(gap)+' m',jump(e-6.08,d-6.06),'PRA CHEGADA',Y)
 if k=='ganhou6':
  if e>.74:
   flare(e-.76,.57)
   if e>1.14:
    confetti(e-1.03)
    push(638,100,jump(e-1.11,d-1.11),-2)
    inked('KIMI VENCEU!',0,0,85,colors[6],670,14);badge(0,43,1,'POR 0,118 s',D,W,24);pop()
 if k=='foto':
  # tiny official gap, measured at car centre, independent of picture quantization
  if e<2.41:smallcap('E O TERCEIRO?',e-.18,2.1,Y,47)
  if e>2.26:
   fl=jump(e-2.31,d-2.31)
   push(308,135,fl,-1)
   for j in range(2):
    y1=j*56;idx=(4,0)[j]
    slant(-255,y1-28,480,49,D,15)
    slant(-255,y1-28,259,49,colors[idx],15)
    txt(str(j+3)+'º   '+namesUP[idx],-124,y1+7,23,dark(idx),1)
    txt('8:19,'+('332'if not j else '353'),119,y1+7,23,W,2)
   pop()
  if e>3.8:
   post(b,e,'0,021 s',3.93,d,Y,'MENOS DE 1 QUADRO A 30 FPS',68)
 if k=='podio':
  box(0,0,1280,720,lin(0,0,677,0,'ff0e1631','dd0e1631','0006162c'))
  push(33-490*(1-pulse(e,d,.47)),49)
  txt('RESULTADO',16,49,55,Y,0,0)
  medal(379,25,1.07)
  arr=np.argsort(status[:,6])
  for j,m in enumerate(arr):
   if e<.14*j:continue
   y1=78+53*j
   push(-120*(1-smth((e-.14*j)/.31)),y1)
   slant(7,0,411,47,'ef171b37')
   slant(4,0,56,47,colors[m]);txt(str(j+1),37,34,27,dark(m),1)
   txt(namesUP[m],88,33,23,W,1,0,168);txt('8:18,829' if not j else ('+%.3f s'%(status[m,6]-status[arr[0],6])).replace('.',','),399,32,20,Y if j<3 else W,2,1,148)
   pop()
  pop()
  if e<6:confetti(e,51)
  if e>6.18:post(b,e,'A IRONIA...',6.35,d,colors[1],'CRIADOR DO TURBO DO ÚLTIMO',53,(893,624),562)
 if k=='medalha':
  if e<4.82:
   post(b,e,'CLIENTE DO ANO',.34,4.76,Y,'GEMINI   •   2 BATIDAS NA MESMA BARRACA',61)
   if e>1.01:receipt(1066,167,jump(e-1.01,3.62),8.,0,2,'Gemini')
  else:post(b,e,'43 BATIDAS NO MURO',4.82,d,colors[7],'LLAMA   •   RECORDE DA PROVA',64,(643,605),968)
 if k=='pergunta':
  if e<4.53:post(b,e,'QUAL SERIA A SUA LEI?',.03,4.5,Y,'VOCÊ EM ÚLTIMO',66,(640,606),1056)
  else:
   receipt(1038,190,jump(e-4.36,d-4.36),6.,0,6,'Pato Gamer')
   logo(642,607,1.52)
