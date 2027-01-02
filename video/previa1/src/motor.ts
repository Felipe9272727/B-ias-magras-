// Motor de imagem em WebGL2: uma tela só para o filme inteiro. Foto com câmera contínua (sub-pixel), profundidade, foco, ar e passagem de tempo; mapa em relevo.
const VERT = `#version 300 es
void main(){ vec2 p = vec2(float((gl_VertexID<<1)&2), float(gl_VertexID&2)); gl_Position = vec4(p*2.-1., 0., 1.); }`;

const COMUM = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform vec2 uTela; uniform float uT, uSem, uGrao, uVin, uEnt, uEscuro, uPensa, uDesf, uLuzT; uniform int uTipoEnt; out vec4 saida;
float hash(vec2 p){ vec3 a = fract(vec3(p.xyx)*.1031); a += dot(a, a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float ruido(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ return (.5*ruido(p)+.25*ruido(p*2.03+7.1)+.125*ruido(p*4.1+3.7)+.0625*ruido(p*8.2+1.3))/.9375; }
float lum(vec3 c){ return dot(c, vec3(.299,.587,.114)); }
vec3 acaba(vec3 c, vec2 q){
  c = mix(c, vec3(lum(c))*vec3(.84,.95,1.06), .62*uPensa);
  c *= 1. - .78*uEscuro;
  vec2 v = (q-.5)*vec2(1.12,1.); c *= 1. - uVin*smoothstep(.30,.86,length(v));
  float g = hash(gl_FragCoord.xy+uSem*vec2(17.13,9.77))+hash(gl_FragCoord.yx*1.37+uSem*vec2(5.1,23.3))-1.; float l = lum(c);
  return c + uGrao*g*.022*(.25+2.4*l*(1.-l));
}`;

const FOTO = COMUM + `
uniform sampler2D uImg, uProf; uniform vec2 uTam, uC, uJan, uPar, uArrasto; uniform float uZ, uDolly, uFoco, uTemProf, uCiclo, uFase, uNuvem, uFogo, uArF; uniform int uAr;
vec3 cubica(vec2 uv){
  vec2 p = uv*uTam, c = floor(p-.5)+.5, f = p-c;
  vec2 w0 = f*(-.5+f*(1.-.5*f)), w1 = 1.+f*f*(-2.5+1.5*f), w2 = f*(.5+f*(2.-1.5*f)), w3 = f*f*(-.5+.5*f), w12 = w1+w2;
  vec2 t0 = (c-1.)/uTam, t3 = (c+2.)/uTam, t12 = (c+w2/w12)/uTam;
  float a = w12.x*w0.y, b = w0.x*w12.y, m = w12.x*w12.y, d = w3.x*w12.y, e = w12.x*w3.y;
  vec3 s = textureLod(uImg, vec2(t12.x,t0.y), 0.).rgb*a + textureLod(uImg, vec2(t0.x,t12.y), 0.).rgb*b + textureLod(uImg, t12, 0.).rgb*m + textureLod(uImg, vec2(t3.x,t12.y), 0.).rgb*d + textureLod(uImg, vec2(t12.x,t3.y), 0.).rgb*e;
  return clamp(s/(a+b+m+d+e), 0., 1.);
}
vec3 particulas(vec3 col, vec2 q, float perto){
  // 1 neve, 2 cinza, 3 poeira na luz, 4 faisca, 5 maresia, 6 neve do mar (fundo)
  vec2 vel = uAr==1 ? vec2(.16,.62) : uAr==2 ? vec2(.07,.20) : uAr==3 ? vec2(.025,-.012) : uAr==4 ? vec2(.05,-.42) : uAr==5 ? vec2(.30,-.05) : vec2(.02,.035);
  vec3 cor = uAr==1 ? vec3(.97,.98,1.) : uAr==2 ? vec3(.33,.32,.32) : uAr==3 ? vec3(1.,.93,.78) : uAr==4 ? vec3(1.,.55,.16) : uAr==5 ? vec3(.95,.97,1.) : vec3(.80,.92,.95);
  float dens = uAr==1 ? .62 : uAr==2 ? .55 : uAr==4 ? .22 : .38, tam = uAr==1 ? 1. : uAr==2 ? .95 : uAr==4 ? .55 : .48, forte = uAr==1 ? .85 : uAr==2 ? .80 : uAr==4 ? .95 : .34;
  for (int k = 0; k < 5; k++) {
    float z = float(k)/4., esc = mix(5., 30., z*z*.6+z*.4), desf = k==0 ? 1. : k==1 ? .45 : .12;
    if (k > 1 && perto > mix(.92,.18,z)) continue;                       // o bicho tapa o que cai atrás dele
    vec2 p = q*vec2(uTela.x/uTela.y, 1.)*esc; float v = mix(1.25, .8, z);
    p -= vel*uT*v*esc*mix(1.15,.55,z); p.x += .35*sin(uT*.7+float(k)*2.1+p.y*.35);
    vec2 c = floor(p), f = fract(p)-.5; float h1 = hash(c+float(k)*17.3), h2 = hash(c+float(k)*31.7+5.3), h3 = hash(c*1.7+float(k)*3.1+9.);
    if (h3 > dens*uArF) continue;
    vec2 o = (vec2(h1,h2)-.5)*.66; float r = (.055+.075*h1)*tam*(1.+desf*.9), d = length(f-o);
    float a = smoothstep(r, r*mix(.55,.05,desf), d)*forte*mix(1.,.30,desf); if (uAr==3||uAr==5||uAr==6) a *= .45+.55*sin(uT*1.3+h2*40.); if (uAr==4) a *= .6+.4*sin(uT*9.+h2*60.);
    col = mix(col, cor, clamp(a,0.,1.));
  }
  return col;
}
void main(){
  vec2 q = gl_FragCoord.xy/uTela; q.y = 1.-q.y;
  vec2 base = uC + (q-.5)*uJan/uZ, uv = base; vec3 pf = vec3(uFoco, 0., uFoco);
  if (uTemProf > .5) { for (int i = 0; i < 4; i++) { float d = textureLod(uProf, uv, 0.).r - uFoco; uv = base + d*(uPar - (base-uC)*uDolly); } pf = textureLod(uProf, uv, 0.).rgb; }
  float px = uJan.x*uTam.x/uZ/uTela.x; vec3 col;                          // pontos da imagem por ponto da tela
  if (dot(uArrasto,uArrasto) > 1e-9) { col = vec3(0); for (int i = 0; i < 18; i++) col += textureLod(uImg, uv+uArrasto*((float(i)+hash(gl_FragCoord.xy+float(i)))/18.-.5), 1.).rgb; col /= 18.; }
  else if (uDesf > .004) {
    float R = uDesf*.019/uZ, lod = max(0., log2(R*uTam.x*.34)), w = 0.; col = vec3(0);
    for (int i = 0; i < 24; i++) { float r = sqrt((float(i)+.5)/24.), th = float(i)*2.39996; vec3 c = textureLod(uImg, uv+r*R*vec2(cos(th), sin(th)*uTam.x/uTam.y), lod).rgb; float k = 1.+2.5*smoothstep(.70,1.,lum(c)); col += c*k; w += k; }
    col /= w;
  } else if (px > 1.12) { vec2 e = .25*uJan/uZ/uTela; float l = max(0., log2(px)-.9); col = .25*(textureLod(uImg, uv+e*vec2(1.,.4), l).rgb+textureLod(uImg, uv+e*vec2(-.4,1.), l).rgb+textureLod(uImg, uv+e*vec2(-1.,-.4), l).rgb+textureLod(uImg, uv+e*vec2(.4,-1.), l).rgb); }
  else col = cubica(uv);
  vec2 chao = vec2((q.x-.5)/(.22+pf.b), 1.3/(.22+pf.b)); float solo = smoothstep(.03,.16,pf.b);
  if (uNuvem > .001) { float n = fbm(chao*.9+vec2(uT*.085, uT*.02)); col *= 1.-uNuvem*.46*smoothstep(.40,.62,n)*solo; }
  if (uFogo > .001) { float n = ruido(vec2(uT*6.,1.))*.6+ruido(vec2(uT*13.,7.))*.4-.5; col *= 1.+uFogo*n*vec3(.42,.30,.18); }
  if (uCiclo > .001) {
    float fa = uFase-(q.x-.5)*.16, dia = .5+.5*cos(6.28318*fa); vec3 noite = col*vec3(.12,.18,.33)+vec3(.003,.007,.018);
    float baixo = smoothstep(.10,.42,dia)*(1.-smoothstep(.42,.90,dia)); vec3 c2 = mix(noite, col*mix(vec3(1.), vec3(1.30,.84,.56), baixo), smoothstep(.06,.62,dia));
    float n = fbm(vec2(chao.x*1.1-uFase*3.4, chao.y*.8+uFase*.5)); c2 *= 1.-.42*smoothstep(.40,.60,n)*solo; col = mix(col, c2, uCiclo);
  }
  if (uAr > 0) col = particulas(col, q, pf.b);
  float a = 1.;
  if (uTipoEnt == 1) a = smoothstep(0., 1., uEnt*1.5-.5*(1.-lum(col)));
  else if (uTipoEnt == 2) a = smoothstep(0., 1., uEnt*2.1-clamp(.25+fbm(q*vec2(3.4,2.)+4.)*.6+.35*(pf.b-.5), 0., 1.1));
  col = acaba(col, q); saida = vec4(col*a, a);
}`;

const MAPA = COMUM + `
uniform sampler2D uRelA, uRelB, uAltA, uAltB, uReg; uniform float uMist, uZ, uPitch, uNuvem; uniform vec2 uC, uRegTam; uniform float uDe[35], uPara[35], uProg[35], uDest[35], uOx[35], uOy[35], uAlc; uniform vec3 uCor[4]; uniform float uForca, uCasa[3], uCasaF;
float altura(vec2 uv){ float a = textureLod(uAltA, uv, 0.).r; return (uMist > .001 ? mix(a, textureLod(uAltB, uv, 0.).r, uMist) : a)*.45*1.15; }
float alisada(vec2 uv){ float a = textureLod(uAltA, uv, 4.6).r; return (uMist > .001 ? mix(a, textureLod(uAltB, uv, 4.6).r, uMist) : a)*.45*1.15; }
int reg(vec2 uv){ uv = clamp(uv, .0005, .9995); return clamp(int(floor(texelFetch(uReg, ivec2(uv*uRegTam), 0).r*255./7.+.5)), 0, 34); }
vec4 dono(int r, vec2 p, out float frente){
  int a = int(uDe[r]+.5), b = int(uPara[r]+.5); float g = uProg[r]; frente = 0.; int o = a;
  if (a != b) { if (g >= 1.) o = b; else if (g > 0.) { float s = length(p-vec2(uOx[r], uOy[r]))+.34*(fbm(p*3.1)-.5), R = g*uAlc; if (s < R) o = b; frente = smoothstep(.13, 0., abs(s-R))*(1.-g*.5); } }
  return o == 0 ? vec4(0) : vec4(uCor[o], 1.);
}
void main(){
  vec2 q = gl_FragCoord.xy/uTela; q.y = 1.-q.y; float asp = uTela.x/uTela.y, th = .42;
  vec2 s = (q-.5)*vec2(asp,1.)*2.*th; float sp = sin(uPitch), cp = cos(uPitch), D = 5.35/uZ;
  vec3 alvo = vec3(uC.x*7., uC.y*5., .08), cam = alvo+D*vec3(0., sp, cp), dir = vec3(s.x, -sp+s.y*cp, -cp-s.y*sp);
  float hm = .53, t0 = (cam.z-hm)/(-dir.z), t1 = cam.z/(-dir.z), ta = t0, tb = t1; bool fora = dir.z > -.02;
  if (!fora) { float dt = (t1-t0)/38.; float t = t0; for (int i = 0; i < 38; i++) { t += dt; vec3 p = cam+dir*t; if (p.z < altura(p.xy/vec2(7.,5.))) { tb = t; ta = t-dt; break; } ta = t-dt; tb = t; } for (int i = 0; i < 6; i++) { float m = .5*(ta+tb); vec3 p = cam+dir*m; if (p.z < altura(p.xy/vec2(7.,5.))) tb = m; else ta = m; } }
  float tm = tb; if (!fora) { float dt = (t1-t0)/16., t = t0, x0 = t0, x1 = t1; for (int i = 0; i < 16; i++) { t += dt; vec3 p = cam+dir*t; if (p.z < alisada(p.xy/vec2(7.,5.))) { x1 = t; x0 = t-dt; break; } x0 = t-dt; x1 = t; } for (int i = 0; i < 7; i++) { float m = .5*(x0+x1); vec3 p = cam+dir*m; if (p.z < alisada(p.xy/vec2(7.,5.))) x1 = m; else x0 = m; } tm = x1; }
  vec2 M = (cam+dir*tm).xy;
  vec3 P = cam+dir*tb; vec2 uv = P.xy/vec2(7.,5.); float pe = tb*2.*th/uTela.y, lod = max(0., log2(pe*uRegTam.x/7.)-.25);
  vec3 col = textureLod(uRelA, uv, lod).rgb; if (uMist > .001) col = mix(col, textureLod(uRelB, uv, lod).rgb, uMist);
  float agua = mix(textureLod(uAltA, uv, 1.).g, textureLod(uAltB, uv, 1.).g, uMist);
  if (agua > .3) { float o = ruido(P.xy*26.+uT*vec2(.5,.9))*.6+ruido(P.xy*61.-uT*vec2(1.1,.4))*.4; col += agua*vec3(.05,.075,.08)*pow(o,3.)*1.6; }
  col = mix(vec3(lum(col)), col, .86);
  int r0 = reg(M/vec2(7.,5.)); float fr, fx, dif = 0., divisa = 0.; vec4 d0 = dono(r0, M, fr), soma = d0; float ra = max(pe*1.9, .011);
  for (int i = 0; i < 12; i++) { float a = float(i)*.5236; vec2 o = (i%2==0 ? 1. : .55)*ra*vec2(cos(a), sin(a)); int ri = reg((M+o)/vec2(7.,5.)); vec4 di = dono(ri, M+o, fx); soma += di; if (ri != r0) divisa += 1.; if (distance(di, d0) > .02) dif += 1.; }
  soma /= 13.; vec3 tinta = soma.a > .01 ? soma.rgb/soma.a : vec3(1.); float l = lum(col), perto = 0.;
  for (int i = 0; i < 14; i++) { float a = float(i)*2.39996, r = .045+.125*sqrt((float(i)+.5)/14.); vec2 o = r*vec2(cos(a), sin(a)); vec4 di = dono(reg((M+o)/vec2(7.,5.)), M+o, fx); if (distance(di, d0) > .02) perto += 1.; }
  perto = smoothstep(0., .62, perto/14.); vec3 seca = mix(col, tinta*(.20+1.18*l), mix(.44, .80, perto)); float fh = (P.x+P.y)*7.5, wh = max(pe*7.5*1.6, .02), hz = smoothstep(.30+wh, .30-wh, abs(fract(fh)-.5)*1.15);
  vec3 mar = mix(col, tinta*(.30+1.1*l), mix(.16, .55, perto)); mar = mix(mar, tinta*.92, .34*hz*(1.-.6*perto)); col = mix(col, mix(seca, mar, agua), soma.a*uForca);
  col = mix(col, vec3(.96,.93,.86), .20*smoothstep(0., 5., divisa)*(1.-soma.a*.55));
  float li = smoothstep(.5, 4.5, dif); col = mix(col, mix(vec3(.97,.94,.87), tinta*1.25, .62), li*.92*step(.02, soma.a+d0.a));
  col = mix(col, tinta*1.12+.06, .72*fr); float de = uDest[r0]; if (de > .001) { float pu = .5+.5*sin(uT*4.2); col = mix(col, vec3(1.,.95,.84), de*(.10+.16*pu)); col = mix(col, vec3(1.,.90,.66), de*smoothstep(.5,4.,divisa)); }
  float casa = 0.; if (uCasaF > .001) for (int k = 0; k < 3; k++) if (abs(uCasa[k]-float(r0)) < .5) { vec2 bo = abs(P.xy-vec2(3.5,2.5))/vec2(3.5,2.5); casa = fora ? 0. : uCasaF*smoothstep(1.02, .90, max(bo.x, bo.y)+.13*(fbm(P.xy*2.6+7.)-.5)); vec3 cc = uCor[k+1]; col = mix(col, cc*(.80+.50*l), .80*casa); col = mix(col, cc*1.15+.10, casa*smoothstep(.5,4.,divisa)); }
  float h2 = 1.05, tc = (cam.z-h2)/(-dir.z); vec2 pc = (cam+dir*tc).xy, sb = P.xy+vec2(-.42,.34);
  vec2 cm = abs(P.xy-vec2(3.5,2.5))/vec2(3.5,2.5); float beira = max(cm.x, cm.y), fb = smoothstep(.84, .985, beira+.16*(fbm(P.xy*1.7+3.)-.5)); if (fora) fb = 1.; else fb = mix(fb, smoothstep(.93, 1.03, beira+.16*(fbm(P.xy*1.7+3.)-.5)), min(1., casa*1.3));
  float ns = fbm(sb*.62+vec2(uT*.045,0.)+uLuzT); col *= 1.-.30*uNuvem*smoothstep(.56,.76,ns);
  vec3 bruma = mix(vec3(.050,.074,.092), vec3(.13,.17,.20), smoothstep(.9,.0,q.y)); col = mix(col, bruma, fb);
  vec2 cn = abs(pc-vec2(3.5,2.5))/vec2(3.5,2.5); float n = fbm(pc*.62+vec2(uT*.045,0.)+uLuzT), nu = smoothstep(.60,.90,n+.30*smoothstep(.75,1.25,max(cn.x,cn.y))+.62*max(0.,uNuvem-1.))*min(uNuvem,1.); if (cam.z < h2+.3) nu = 0.;
  col = mix(col, vec3(.90,.93,.95)*(.62+.45*n), nu*(.62+.33*clamp(uNuvem-1.,0.,1.)));
  if (uDesf > .01) col = mix(col, vec3(lum(col))*vec3(.9,1.,1.05), .25*uDesf);
  float a = 1.; if (uTipoEnt == 1 || uTipoEnt == 2) a = smoothstep(0., 1., uEnt*1.4-.4*(1.-lum(col)));
  col = acaba(col, q); saida = vec4(col*a, a);
}`;

// EVOLUÇÃO: o corpo antigo vira o novo no lugar. Os marcos do corpo (olho, pinça, ponta da asa) viajam de uma foto para a outra; a pele troca por pedaços: placas que racham (caranguejo), penas que viram (pinguim), manchas que crescem (polvo).
const CORPO = COMUM + `
uniform sampler2D uA, uB, uMA, uMB; uniform vec2 uTamA, uTamB, uCen, uCenB, uJanA, uJanB; uniform vec3 uJA, uJB, uCorP; uniform vec4 uPt[28]; uniform int uN, uTipo; uniform float uM, uF, uFB, uZg, uVarre;
vec3 cub(sampler2D s, vec2 uv, vec2 tam){
  vec2 p = uv*tam, c = floor(p-.5)+.5, f = p-c, w0 = f*(-.5+f*(1.-.5*f)), w1 = 1.+f*f*(-2.5+1.5*f), w2 = f*(.5+f*(2.-1.5*f)), w3 = f*f*(-.5+.5*f), w12 = w1+w2, t0 = (c-1.)/tam, t3 = (c+2.)/tam, t12 = (c+w2/w12)/tam;
  float a = w12.x*w0.y, b = w0.x*w12.y, m = w12.x*w12.y, d = w3.x*w12.y, e = w12.x*w3.y;
  return clamp((textureLod(s, vec2(t12.x,t0.y), 0.).rgb*a+textureLod(s, vec2(t0.x,t12.y), 0.).rgb*b+textureLod(s, t12, 0.).rgb*m+textureLod(s, vec2(t3.x,t12.y), 0.).rgb*d+textureLod(s, vec2(t12.x,t3.y), 0.).rgb*e)/(a+b+m+d+e), 0., 1.);
}
void main(){
  vec2 q = gl_FragCoord.xy/uTela; q.y = 1.-q.y; float asp = uTela.x/uTela.y; vec2 as = vec2(asp,1.), eixo = vec2(.42,.5), v = (q-eixo)/uZg+eixo;
  vec2 sa = vec2(0), sb = vec2(0); float W = 90.;                         // longe do corpo nada se mexe
  for (int i = 0; i < uN; i++) { vec4 p = uPt[i]; vec2 c = mix(p.xy,p.zw,uM), d = (v-c)*as; float r2 = dot(d,d), w = 1./(pow(r2,1.7)+3e-5); sa += w*(p.xy-c); sb += w*(p.zw-c); W += w; }
  vec2 va = v+sa/W, vb = v+sb/W, ua = uJA.xy+(va-.5)*uJanA/uJA.z, ub = uJB.xy+(vb-.5)*uJanB/uJB.z;
  float ma = smoothstep(.25,.75,textureLod(uMA, ua, 0.).g), mb = smoothstep(.25,.75,textureLod(uMB, ub, 0.).g), m = max(ma, mb);
  vec2 s = va*as, cen = uCen*as, id = vec2(0); float k = 0., linha = 0., rev, brilho = 0.;
  if (uTipo == 1) {                                                       // casca: placas
    vec2 p = s*15., n = floor(p), f = fract(p), pc = vec2(0); float a = 9., b = 9.;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(i,j), o = .12+.76*vec2(hash(n+g), hash(n+g+31.7)), r = g+o-f; float d = dot(r,r); if (d < a) { b = a; a = d; id = n+g; pc = n+g+o; } else if (d < b) b = d; }
    float borda = sqrt(b)-sqrt(a); k = uF-length(pc/15.-cen)-.20*hash(id+7.); rev = smoothstep(0., .07, k-.05*sqrt(a)); linha = smoothstep(.13,.02,borda)*smoothstep(-.30,-.06,k)*(1.-smoothstep(.02,.16,k)); brilho = smoothstep(0.,.05,k)*(1.-smoothstep(.05,.34,k))*(.35+.65*smoothstep(.3,.02,borda));
  } else if (uTipo == 2) {                                                // pena: fileiras que viram da cabeça para a cauda
    vec2 p = s*vec2(15.,21.); float fila = floor(p.y), fx = 0., fim = 0.; for (int j = 0; j < 2; j++) { float rr = floor(p.y)-1.+float(j), x = p.x+.5*mod(rr,2.); fx = fract(x)-.5; fim = rr+1.+.62*(1.-4.*fx*fx); if (p.y < fim || j == 1) { fila = rr; id = vec2(floor(x), rr); break; } }
    vec2 pc = vec2(id.x+.5-.5*mod(fila,2.), fila+.7)/vec2(15.,21.); k = uF-length((pc-cen)*vec2(1.,.8))-.16*hash(id+3.); rev = smoothstep(0., .09, k-.05*(p.y-fila)/1.6); linha = smoothstep(.16,.0,abs(fim-p.y))*smoothstep(-.20,-.02,k)*(1.-smoothstep(.06,.22,k)); brilho = exp(-pow((k-.05)/.05,2.))*(.5+.5*smoothstep(.5,0.,abs(fx)));
  } else {                                                                // pele de polvo: manchas de cor que abrem
    vec2 p = s*21., n = floor(p), f = fract(p), pc = vec2(0); float a = 9.;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(i,j), o = .15+.70*vec2(hash(n+g+3.), hash(n+g+17.7)), r = g+o-f; float d = dot(r,r); if (d < a) { a = d; id = n+g; pc = n+g+o; } }
    float d = sqrt(a); k = uF-length(pc/21.-cen)-.24*hash(id+5.); float R = smoothstep(0.,.34,k)*1.25; rev = smoothstep(d-.06, d+.10, R); linha = smoothstep(.20,.0,abs(d-R))*step(.001,k)*(1.-smoothstep(.20,.40,k)); brilho = smoothstep(0.,.10,k)*(1.-smoothstep(.10,.40,k))*.55;
  }
  float n2 = fbm(q*vec2(5.,3.2)+9.), rb = smoothstep(0., 1., uFB*1.9-.9*(.35+n2*.75)); rev = mix(rb, rev, m);
  vec3 A = rev < .999 ? cub(uA, ua, uTamA) : vec3(0), B = rev > .001 ? cub(uB, ub, uTamB) : vec3(0), col = mix(A, B, rev);
  float forte = m*step(.001, uF); col *= 1.-.72*linha*forte; col += (uCorP*.55+vec3(.45,.40,.30))*brilho*forte*(.25+.9*lum(col))*.85;
  float vr = (q.x+.22*(q.y-.5)-uVarre)/.055; col += vec3(1.,.95,.84)*exp(-vr*vr)*mb*rev*.16;      // luz que passa pelo corpo novo
  vec2 dc = (v-mix(uCen,uCenB,uM))*as; float so = m*(1.-smoothstep(.62,.92,length(dc*vec2(.82,1.)))); col *= mix(.50, 1.03, so); col *= 1.-.80*smoothstep(.50,.82,q.x)*(1.-.55*so); col *= 1.-.35*smoothstep(.80,1.,q.y)*(1.-so);
  float a = 1.; if (uTipoEnt == 1 || uTipoEnt == 2) a = smoothstep(0., 1., uEnt*1.5-.5*(1.-lum(col)));
  col = acaba(col, q); saida = vec4(col*a, a);
}`;

// fundo fora de foco: pintado pequeno e aumentado com curva suave (quatro vezes mais rápido, sem diferença visível)
const COPIA = COMUM + `
uniform sampler2D uFb; uniform vec2 uFbTam;
void main(){
  vec2 s = gl_FragCoord.xy/uTela, q = vec2(s.x, 1.-s.y), p = s*uFbTam-.5, c = floor(p), f = p-c, h = 1.-f;
  vec2 w0 = h*h*h/6., w1 = (4.-6.*f*f+3.*f*f*f)/6., w3 = f*f*f/6., g0 = w0+w1, g1 = 1.-g0, a = (c-.5+w1/g0)/uFbTam, b = (c+1.5+w3/g1)/uFbTam;
  vec3 col = g0.y*(g0.x*textureLod(uFb, a, 0.).rgb+g1.x*textureLod(uFb, vec2(b.x,a.y), 0.).rgb)+g1.y*(g0.x*textureLod(uFb, vec2(a.x,b.y), 0.).rgb+g1.x*textureLod(uFb, b, 0.).rgb);
  float k = 1.; if (uTipoEnt == 1) k = smoothstep(0., 1., uEnt*1.5-.5*(1.-lum(col))); else if (uTipoEnt == 2) k = smoothstep(0., 1., uEnt*2.1-clamp(.25+fbm(q*vec2(3.4,2.)+4.)*.6, 0., 1.1));
  col = acaba(col, q); saida = vec4(col*k, k);
}`;

type Nome = 'foto' | 'mapa' | 'copia' | 'corpo';
type Tex = {t: WebGLTexture; w: number; h: number; uso: number};
export type Valor = number | number[] | Float32Array | {v4: Float32Array};
export class Motor {
  gl: WebGL2RenderingContext; tex = new Map<string, Tex>(); pend = new Map<string, Promise<void>>(); prog: Record<string, {p: WebGLProgram; u: Map<string, WebGLUniformLocation | null>}> = {}; n = 0; vazia: WebGLTexture;
  constructor(public tela: HTMLCanvasElement) {
    const gl = tela.getContext('webgl2', {alpha: false, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: true, premultipliedAlpha: true}); if (!gl) throw new Error('sem WebGL2'); this.gl = gl;
    gl.bindVertexArray(gl.createVertexArray()); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    this.vazia = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, this.vazia); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([128, 0, 128, 255]));
  }
  programa(nome: Nome) {
    if (this.prog[nome]) return this.prog[nome]; const gl = this.gl, p = gl.createProgram()!;
    for (const [tipo, fonte] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, {foto: FOTO, mapa: MAPA, copia: COPIA, corpo: CORPO}[nome]]] as [number, string][]) { const s = gl.createShader(tipo)!; gl.shaderSource(s, fonte); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(`${nome}: ${gl.getShaderInfoLog(s)}`); gl.attachShader(p, s); }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(`${nome}: ${gl.getProgramInfoLog(p)}`);
    return (this.prog[nome] = {p, u: new Map()});
  }
  sobe(chave: string, img: TexImageSource & {width?: number; height?: number}, w: number, h: number, modo: 'foto' | 'dado' | 'id' | 'video') {
    const gl = this.gl; let x = this.tex.get(chave); if (!x) { x = {t: gl.createTexture()!, w, h, uso: this.n}; this.tex.set(chave, x); } x.w = w; x.h = h; x.uso = this.n;
    gl.bindTexture(gl.TEXTURE_2D, x.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    const borda = modo === 'foto' || modo === 'video' ? gl.MIRRORED_REPEAT : gl.CLAMP_TO_EDGE; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, borda); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, borda);
    if (modo === 'id') { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); }
    else { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); }
  }
  // devolve null quando tudo já está na placa; senão a promessa de carregar
  garante(L: {url: string; modo: 'foto' | 'dado' | 'id'}[]): Promise<void> | null {
    this.n++; const falta = L.filter((x) => !this.tex.has(x.url)); for (const x of L) { const t = this.tex.get(x.url); if (t) t.uso = this.n; }
    if (!falta.length) return null;
    return Promise.all(falta.map((x) => { let p = this.pend.get(x.url); if (!p) { p = (async () => { const r = await fetch(x.url); if (!r.ok) throw new Error(`não achei ${x.url}`); const b = await createImageBitmap(await r.blob(), {premultiplyAlpha: 'none', colorSpaceConversion: 'none'}); this.sobe(x.url, b, b.width, b.height, x.modo); b.close(); this.pend.delete(x.url); })(); this.pend.set(x.url, p); } return p; })).then(() => { this.limpa(); });
  }
  limpa() { if (this.tex.size < 14) return; for (const [k, x] of [...this.tex].sort((a, b) => a[1].uso - b[1].uso)) { if (this.tex.size < 11 || x.uso >= this.n - 40) break; this.gl.deleteTexture(x.t); this.tex.delete(k); } }
  fb: {f: WebGLFramebuffer; w: number; h: number} | null = null;
  suave(tex: Record<string, string | null>, u: Record<string, Valor>, inteiros: Record<string, number>, k = 2.4) {
    const gl = this.gl, W = this.tela.width, H = this.tela.height, w = Math.round(W / k), h = Math.round(H / k);
    if (!this.fb || this.fb.w !== w || this.fb.h !== h) {
      const t = gl.createTexture()!, f = gl.createFramebuffer()!; gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); for (const x of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, x, gl.LINEAR); for (const x of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, x, gl.CLAMP_TO_EDGE);
      gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); this.fb = {f, w, h}; this.tex.set('#suave', {t, w, h, uso: Infinity});
    }
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.vazia); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb.f); gl.viewport(0, 0, w, h); gl.disable(gl.BLEND); this.desenha('foto', tex, {...u, uTela: [w, h], uGrao: 0, uVin: 0, uEnt: 1, uEscuro: 0, uPensa: 0}, {...inteiros, uTipoEnt: 0});
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.enable(gl.BLEND); this.desenha('copia', {uFb: '#suave'}, {...u, uFbTam: [w, h]}, {uTipoEnt: inteiros.uTipoEnt ?? 0});
  }
  apaga() { const gl = this.gl; gl.viewport(0, 0, this.tela.width, this.tela.height); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); }
  desenha(nome: Nome, tex: Record<string, string | null>, u: Record<string, Valor>, inteiros: Record<string, number> = {}) {
    const gl = this.gl, P = this.programa(nome); gl.useProgram(P.p); const loc = (k: string) => { if (!P.u.has(k)) P.u.set(k, gl.getUniformLocation(P.p, k)); return P.u.get(k)!; };
    Object.entries(tex).forEach(([k, url], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, (url && this.tex.get(url)?.t) || this.vazia); gl.uniform1i(loc(k), i); });
    for (const [k, v] of Object.entries(inteiros)) gl.uniform1i(loc(k), v);
    for (const [k, v] of Object.entries({uTela: [this.tela.width, this.tela.height], ...u})) { if (typeof v === 'number') gl.uniform1f(loc(k), v); else if ('v4' in (v as any)) gl.uniform4fv(loc(k), (v as any).v4); else if (v instanceof Float32Array) gl.uniform1fv(loc(k), v); else if (v.length === 2) gl.uniform2f(loc(k), v[0], v[1]); else if (v.length === 3) gl.uniform3f(loc(k), v[0], v[1], v[2]); else gl.uniform3fv(loc(k), v); }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}
