// Palco de A CEIA: renderizador, luzes e a "lente" (oclusão, foco de miniatura, brilho das luzinhas, visão noturna).
// Tudo é função do tempo: o mesmo quadro sai igual em qualquer máquina.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {clamp, definirAmbiente, forcaAmbiente, lerp, rnd, Vec} from './massa';

export type Camera = {pos: Vec; alvo: Vec; fov: number; foco?: number; abertura?: number; rola?: number};
export type Luz = {casa: number; noite: number; vela: number; lua: number; pisca: number; expo: number; foco: Vec; focoF: number; contra: number; sepia: number; hora: number};
export const LUZ_CASA: Luz = {casa: 1, noite: 0, vela: 0, lua: 1, pisca: 1, expo: 1, foco: [0, 0.8, -0.8], focoF: 0, contra: 1, sepia: 0, hora: 0};
export const LUZ_NOITE: Luz = {casa: 0, noite: 1, vela: 0, lua: 1, pisca: 0, expo: 1, foco: [0, 0.8, 0], focoF: 0, contra: 0.3, sepia: 0, hora: 0};
export const LUZ_VELA: Luz = {casa: 0.08, noite: 0, vela: 0.85, lua: 1.6, pisca: 0.2, expo: 1.1, foco: [0, 0.8, -0.6], focoF: 0, contra: 0.8, sepia: 0, hora: 0};
export const LUZ_INTERROGA: Luz = {casa: 0.15, noite: 0, vela: 0, lua: 1, pisca: 0.4, expo: 1.22, foco: [0, 0.6, 0], focoF: 0.3, contra: 0.7, sepia: 0, hora: 0};
export const misturaLuz = (a: Luz, b: Luz, k: number): Luz => {
  const n = (x: keyof Luz) => lerp(a[x] as number, b[x] as number, k);
  return {casa: n('casa'), noite: k < 0.5 ? a.noite : b.noite, vela: n('vela'), lua: n('lua'), pisca: n('pisca'), expo: n('expo'), focoF: n('focoF'), contra: n('contra'), sepia: n('sepia'), hora: n('hora'), foco: [0, 1, 2].map((i) => lerp(a.foco[i], b.foco[i], k)) as Vec};
};

const VS = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const COMUM = `
precision highp float; varying vec2 u; uniform vec2 px; uniform float perto, longe, tang, asp;
float linear(float d){ float z = d*2.0-1.0; return (2.0*perto*longe)/(longe+perto-z*(longe-perto)); }
float acaso(vec2 p){ vec3 q = fract(vec3(p.xyx)*0.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
`;
const AO = COMUM + `
uniform sampler2D prof; uniform float forca;
vec3 ponto(vec2 q){ float z = linear(texture2D(prof, q).x); return vec3((q*2.0-1.0)*vec2(asp,1.0)*tang*z, -z); }
void main(){
  vec3 P = ponto(u); if (-P.z > 16.0) { gl_FragColor = vec4(1.0); return; }
  vec3 a = ponto(u+vec2(px.x,0.0))-P, b = P-ponto(u-vec2(px.x,0.0)), c = ponto(u+vec2(0.0,px.y))-P, d = P-ponto(u-vec2(0.0,px.y));
  vec3 dx = abs(a.z) < abs(b.z) ? a : b, dy = abs(c.z) < abs(d.z) ? c : d; vec3 N = normalize(cross(dx, dy));
  float g = acaso(gl_FragCoord.xy)*6.2831; float s = 0.0;
  for (int i = 0; i < 12; i++) {
    float k = (float(i)+0.5)/12.0; float an = g + float(i)*2.39996; float R = i < 6 ? 0.16 : 0.42;
    vec2 q = u + vec2(cos(an)/asp, sin(an))*sqrt(k)*R/(tang*-P.z)*0.5; vec3 v = ponto(q)-P; float l = length(v)+1e-4;
    s += max(0.0, dot(N, v/l)-0.09)*smoothstep(R*1.7, R*0.2, l);
  }
  gl_FragColor = vec4(vec3(pow(clamp(1.0 - s/12.0*2.5*forca, 0.0, 1.0), 1.25)), 1.0);
}`;
const BORRA_AO = COMUM + `
uniform sampler2D img, prof; uniform vec2 dir;
void main(){ float z = linear(texture2D(prof, u).x); float s = 0.0, w = 0.0;
  for (int i = -3; i <= 3; i++) { vec2 q = u + dir*px*float(i)*1.35; float zz = linear(texture2D(prof, q).x); float p = exp(-float(i*i)*0.13)*smoothstep(0.16, 0.0, abs(zz-z)); s += texture2D(img, q).x*p; w += p; }
  gl_FragColor = vec4(vec3(s/max(w, 1e-4)), 1.0); }`;
// foco de miniatura: disco de 20 amostras em ângulo de ouro; o que está nítido não vaza para o fundo borrado
const FOCO = COMUM + `
uniform sampler2D cor, prof, ao; uniform float foco, abertura, aoF;
float circulo(float z){ return clamp(abs(z-foco)/z*abertura, 0.0, 1.0); }
void main(){
  float z = linear(texture2D(prof, u).x); float c = circulo(z); vec3 s = min(texture2D(cor, u).rgb, vec3(6.0))*mix(1.0, texture2D(ao, u).x, aoF); float w = 1.0; float R = 0.0105; float fr = 0.0;
  float g = acaso(gl_FragCoord.xy)*6.2831*0.35;
  for (int i = 1; i <= 20; i++) { float k = sqrt(float(i)/20.0); float an = float(i)*2.39996+g; vec2 q = u + vec2(cos(an)/asp, sin(an))*k*R; float zz = linear(texture2D(prof, q).x); float cc = circulo(zz); float m = zz > z ? min(cc, c*1.4) : cc; float p = smoothstep(k-0.16, k+0.16, m); s += min(texture2D(cor, q).rgb, vec3(6.0))*mix(1.0, texture2D(ao, q).x, aoF)*p; w += p; if (zz < z-0.05) fr += p*step(0.12, cc); }
  gl_FragColor = vec4(s/w, max(smoothstep(0.07, 0.3, c), clamp(fr/20.0*2.6, 0.0, 1.0)));
}`;
const CLARO = COMUM + `uniform sampler2D img; uniform float corte;
void main(){ vec3 s = vec3(0.0); for (int i = 0; i < 4; i++) { vec2 o = vec2(i < 2 ? -1.0 : 1.0, mod(float(i), 2.0) < 0.5 ? -1.0 : 1.0); s += texture2D(img, u+o*px).rgb; } s *= 0.25; float l = max(s.r, max(s.g, s.b)); gl_FragColor = vec4(min(s*smoothstep(corte, corte*1.9, l), vec3(5.0)), 1.0); }`;
const GAUSS = COMUM + `uniform sampler2D img; uniform vec2 dir;
void main(){ vec3 s = texture2D(img, u).rgb*0.196; s += (texture2D(img, u+dir*px*1.41).rgb+texture2D(img, u-dir*px*1.41).rgb)*0.297; s += (texture2D(img, u+dir*px*3.3).rgb+texture2D(img, u-dir*px*3.3).rgb)*0.0945; s += (texture2D(img, u+dir*px*5.2).rgb+texture2D(img, u-dir*px*5.2).rgb)*0.0104; gl_FragColor = vec4(s, 1.0); }`;
const FINAL = COMUM + `
uniform sampler2D cor, foc, ao, b1, b2; uniform float t, noite, expo, halo, vinheta, sepia, aoF;
vec3 filme(vec3 x){ x *= 0.82; return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14), 0.0, 1.0); }
void main(){
  vec2 q = u; float r = length((u-0.5)*vec2(asp, 1.0));
  if (noite > 0.5) { float o = fract(t*0.21); q.x += (acaso(vec2(floor(u.y*160.0), floor(t*24.0)))-0.5)*0.0016 + smoothstep(0.03, 0.0, abs(u.y-1.2+o*1.6))*0.004; }
  vec4 f = texture2D(foc, q); vec3 c = mix(texture2D(cor, q).rgb*mix(1.0, texture2D(ao, q).x, aoF), f.rgb, f.a);
  c += (texture2D(b1, q).rgb*0.55 + texture2D(b2, q).rgb*0.75)*halo; c *= expo;
  if (noite > 0.5) {
    float l = dot(c, vec3(0.34, 0.5, 0.16)); l = pow(clamp(l*1.32, 0.0, 1.6), 0.86); l = l/(1.0+l*0.32)*1.18;
    c = mix(vec3(0.006, 0.032, 0.018), vec3(0.42, 1.0, 0.56), clamp(l, 0.0, 1.0)); c += vec3(0.42, 0.3, 0.4)*smoothstep(0.78, 1.15, l); c *= 1.0-smoothstep(0.55, 1.08, r)*0.92;
  } else {
    c = filme(c); float l = dot(c, vec3(0.3, 0.59, 0.11)); c = mix(vec3(l), c, 1.13); c = mix(c, vec3(l)*vec3(1.08, 0.94, 0.76), sepia); c = mix(c*vec3(0.95, 0.98, 1.09), c*vec3(1.04, 1.0, 0.95), smoothstep(0.08, 0.6, l));
    c *= 1.0-smoothstep(0.45, 1.12, r)*0.55*vinheta; c = pow(c, vec3(1.0/2.2));
  }
  gl_FragColor = vec4(c, 1.0);
}`;
// serrilhado (FXAA) por último, e só depois o grão do filme / o chuvisco da câmera noturna
const SAIDA = COMUM + `
uniform sampler2D img; uniform float t, noite, raio, grao;
float lu(vec2 p){ return dot(texture2D(img, p).rgb, vec3(0.299, 0.587, 0.114)); }
vec3 fxaa(vec2 v){
  vec3 cm = texture2D(img, v).rgb; float M = dot(cm, vec3(0.299, 0.587, 0.114)); float D = lu(v-vec2(0.0, px.y)), U = lu(v+vec2(0.0, px.y)), E = lu(v-vec2(px.x, 0.0)), W = lu(v+vec2(px.x, 0.0));
  float mx = max(M, max(max(D, U), max(E, W))), mn = min(M, min(min(D, U), min(E, W))), rg = mx-mn; if (rg < max(0.03, mx*0.1)) return cm;
  float DE = lu(v-px), UW = lu(v+px), UE = lu(v+vec2(-px.x, px.y)), DW = lu(v+vec2(px.x, -px.y)); float DU = D+U, EW = E+W, ec = DE+UE, dc = DE+DW, wc = DW+UW, uc = UW+UE;
  float eh = abs(-2.0*E+ec)+abs(-2.0*M+DU)*2.0+abs(-2.0*W+wc), ev = abs(-2.0*U+uc)+abs(-2.0*M+EW)*2.0+abs(-2.0*D+dc); bool h = eh >= ev;
  float l1 = h ? D : E, l2 = h ? U : W, g1 = l1-M, g2 = l2-M; bool st = abs(g1) >= abs(g2); float gs = 0.25*max(abs(g1), abs(g2)); float ps = h ? px.y : px.x, me; if (st) { ps = -ps; me = 0.5*(l1+M); } else me = 0.5*(l2+M);
  vec2 c = v; if (h) c.y += ps*0.5; else c.x += ps*0.5; vec2 of = h ? vec2(px.x, 0.0) : vec2(0.0, px.y); vec2 a = c-of, b = c+of; float ea = lu(a)-me, eb = lu(b)-me; bool ra = abs(ea) >= gs, rb = abs(eb) >= gs; if (!ra) a -= of; if (!rb) b += of;
  for (int i = 2; i < 10; i++) { if (ra && rb) break; float k = i < 5 ? 1.0 : i < 7 ? 1.5 : i < 9 ? 2.0 : 5.0; if (!ra) { ea = lu(a)-me; ra = abs(ea) >= gs; } if (!rb) { eb = lu(b)-me; rb = abs(eb) >= gs; } if (!ra) a -= of*k; if (!rb) b += of*k; }
  float da = h ? v.x-a.x : v.y-a.y, db = h ? b.x-v.x : b.y-v.y; float po = 0.5-min(da, db)/(da+db); bool ok = ((da < db ? ea : eb) < 0.0) != (M < me); float fo = ok ? po : 0.0;
  float md = (2.0*(DU+EW)+ec+wc)/12.0, s1 = clamp(abs(md-M)/rg, 0.0, 1.0), s2 = (3.0-2.0*s1)*s1*s1; fo = max(fo, s2*s2*0.7); vec2 f = v; if (h) f.y += fo*ps; else f.x += fo*ps; return texture2D(img, f).rgb;
}
void main(){
  vec3 c = fxaa(u); float g = acaso(floor(u/px*(px.y*1080.0))+floor(t*24.0)*(noite > 0.5 ? 17.0 : 13.0))-0.5;
  if (noite > 0.5) { c += g*0.11*vec3(0.42, 1.0, 0.56); c *= 0.94+0.06*sin(u.y*1700.0); } else c += g*0.022*grao;
  gl_FragColor = vec4(c*raio, 1.0);
}`;

/** ampliação lanczos 3 em duas passadas (a mesma do ffmpeg), com trava de halo e um fio de nitidez; o grão entra já no tamanho final */
const AMPLIA = COMUM + `uniform sampler2D img; uniform vec2 dir, tam; uniform float fim, t, noite;
float s1(float x){ x = abs(x); if (x < 1e-4) return 1.0; if (x >= 3.0) return 0.0; float p = 3.14159265*x; return 3.0*sin(p)*sin(p/3.0)/(p*p); }
void main(){
  vec2 q = u*tam; float e = dot(q, dir); float c = floor(e-0.5)+0.5; float f = e-c; vec3 s = vec3(0.0), mn = vec3(9.0), mx = vec3(-9.0); float w = 0.0;
  for (int i = -2; i <= 3; i++) { float k = s1(float(i)-f); vec2 v = u + dir*((c+float(i))-e)/tam; vec3 a = texture2D(img, v).rgb; s += a*k; w += k; if (i == 0 || i == 1) { mn = min(mn, a); mx = max(mx, a); } }
  s /= w; vec3 fo = (mx-mn)*0.12; s = clamp(s, mn-fo, mx+fo); if (fim > 0.5) s += (acaso(floor(gl_FragCoord.xy)+floor(t*24.0)*13.0)-0.5)*0.024*(1.0-noite); gl_FragColor = vec4(s, 1.0);
}`;
export class Palco {
  r: THREE.WebGLRenderer; cena = new THREE.Scene(); cam: THREE.PerspectiveCamera; L: number; A: number;
  chave: THREE.SpotLight; ceu: THREE.HemisphereLight; lua: THREE.DirectionalLight; arvore: THREE.PointLight; arvore2: THREE.PointLight; vela: THREE.PointLight; foco: THREE.SpotLight; frente: THREE.DirectionalLight;
  private rt: Record<string, THREE.WebGLRenderTarget> = {}; private mats: Record<string, THREE.ShaderMaterial> = {}; private tela = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); private camT = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); private cenaT = new THREE.Scene();
  constructor(canvas: HTMLCanvasElement, L: number, A: number, public LF = L, public AF = A, sombra = 2048, amostras = 0) {
    this.L = L; this.A = A; const r = (this.r = new THREE.WebGLRenderer({canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}));
    r.setPixelRatio(1); r.setSize(LF, AF, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.NoToneMapping; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.info.autoReset = false;
    this.cam = new THREE.PerspectiveCamera(30, L / A, 0.12, 62); const c = this.cena; c.background = new THREE.Color('#0a0d1c');
    const pm = new THREE.PMREMGenerator(r); definirAmbiente(pm.fromScene(new RoomEnvironment(), 0.035).texture); pm.dispose();
    this.ceu = new THREE.HemisphereLight('#ffe9c9', '#8a4a3a', 0.6); this.chave = new THREE.SpotLight('#ffd9a0', 120, 0, 0.62, 0.5, 2); this.chave.position.set(-4, 10.5, 7); this.chave.target.position.set(0, 0.3, -0.4);
    const sh = (l: THREE.SpotLight | THREE.DirectionalLight, n: number, raio: number, vies = -0.0006) => { l.castShadow = true; l.shadow.mapSize.set(n, n); l.shadow.radius = raio; l.shadow.bias = vies; l.shadow.normalBias = 0.018; };
    sh(this.chave, sombra, 5.5); this.chave.shadow.camera.near = 3; this.chave.shadow.camera.far = 24;
    this.lua = new THREE.DirectionalLight('#7fa8ff', 0.9); this.lua.position.set(4.2, 4.4, -4.5); this.lua.target.position.set(0, 0.4, 0);
    this.arvore = new THREE.PointLight('#ff6a4d', 3, 5.5, 2); this.arvore.position.set(3.2, 2.45, -0.7); this.arvore2 = new THREE.PointLight('#4dd07a', 3, 5.5, 2); this.arvore2.position.set(3.95, 1.05, -0.3);
    this.vela = new THREE.PointLight('#ffb878', 0, 8, 1.7); this.vela.position.set(-0.75, 2.7, 0.7);
    this.foco = new THREE.SpotLight('#ffe9b8', 0, 0, 0.42, 0.5, 2); this.foco.position.set(0, 3.2, 1.2);
    this.frente = new THREE.DirectionalLight('#ffffff', 0); this.frente.position.set(0, 2.2, 6);
    c.add(this.ceu, this.chave, this.chave.target, this.lua, this.lua.target, this.arvore, this.arvore2, this.vela, this.foco, this.foco.target, this.frente, this.frente.target);
    const alvo = (n: string, d: number, o: THREE.RenderTargetOptions = {}) => (this.rt[n] = new THREE.WebGLRenderTarget(Math.round(L / d), Math.round(A / d), {type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o}));
    const dp = new THREE.DepthTexture(L, A); dp.type = THREE.UnsignedIntType; alvo('cena', 1, {depthBuffer: true, samples: amostras, depthTexture: dp}); alvo('ao', 2, {type: THREE.UnsignedByteType}); alvo('ao2', 2, {type: THREE.UnsignedByteType}); alvo('foco', 2); alvo('ldr', 1, {type: THREE.UnsignedByteType}); for (const n of ['b1', 'b1x']) alvo(n, 4); for (const n of ['b2', 'b2x']) alvo(n, 10);
    const m = (n: string, fs: string, un: Record<string, unknown>, d = 1) => { const uniforms: Record<string, THREE.IUniform> = {px: {value: new THREE.Vector2(d / L, d / A)}, perto: {value: 0.1}, longe: {value: 40}, tang: {value: 0.3}, asp: {value: L / A}}; for (const k of Object.keys(un)) uniforms[k] = {value: un[k]}; this.mats[n] = new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false}); };
    const R = this.rt; m('ao', AO, {prof: dp, forca: 1}, 2); m('borra', BORRA_AO, {img: null, prof: dp, dir: new THREE.Vector2()}, 2); m('foco', FOCO, {cor: R.cena.texture, prof: dp, ao: R.ao.texture, foco: 6, abertura: 1, aoF: 1}, 2); m('claro', CLARO, {img: R.foco.texture, corte: 1.05}); m('gauss', GAUSS, {img: null, dir: new THREE.Vector2()}); m('final', FINAL, {cor: R.cena.texture, foc: R.foco.texture, ao: R.ao.texture, aoF: 1, b1: R.b1.texture, b2: R.b2.texture, t: 0, noite: 0, expo: 1, halo: 1, vinheta: 1, sepia: 0}); m('saida', SAIDA, {img: R.ldr.texture, t: 0, noite: 0, raio: 1, grao: LF > L ? 0 : 1}); if (LF > L) { alvo('nit', 1, {type: THREE.UnsignedByteType}); this.rt.lado = new THREE.WebGLRenderTarget(LF, A, {type: THREE.UnsignedByteType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter}); m('amplia', AMPLIA, {img: null, dir: new THREE.Vector2(1, 0), tam: new THREE.Vector2(L, A), fim: 0, t: 0, noite: 0}); }
    this.tela.frustumCulled = false; this.cenaT.add(this.tela);
  }
  private passe(n: string, destino: string | null, un: Record<string, unknown> = {}) { const m = this.mats[n]; for (const k of Object.keys(un)) m.uniforms[k].value = un[k]; this.tela.material = m; this.r.setRenderTarget(destino ? this.rt[destino] : null); this.r.render(this.cenaT, this.camT); }
  /** acende a casa: cada estado de luz é uma mistura destas lâmpadas */
  ilumina(l: Luz, t: number) {
    const v = 1 + Math.sin(t * 11.3) * 0.035 + Math.sin(t * 17.9 + 1) * 0.03 + Math.sin(t * 5.1) * 0.04; const n = l.noite;
    // o sol anda: 0 meio-dia, 1 fim de tarde, 2 pôr do sol, 3 noite de lua
    const H = clamp(l.hora, 0, 3), i = Math.min(2, Math.floor(H)), k = H - i; const V = (a: number[]) => lerp(a[i], a[i + 1], k); const C = (x: THREE.Color, a: string[]) => x.set(a[i]).lerp(new THREE.Color(a[i + 1]), k);
    C(this.chave.color, ['#fff0d2', '#ffcf98', '#ffb08a', '#9db4ff']); this.chave.intensity = V([640, 540, 270, 130]) * l.casa * (1 - n); this.chave.position.set(V([-3.5, -6.5, -8.5, 3]), V([11, 8.6, 6.4, 10]), V([7, 7.5, 7, 6]));
    C(this.ceu.color, ['#d8ecff', '#ffe2c4', '#c3b2ee', '#7486d0']); C(this.ceu.groundColor, ['#bb9478', '#a17a66', '#6c4f68', '#3a3350']); this.ceu.intensity = V([1.55, 1.3, 1.05, 0.95]) * lerp(0.35, 1, l.casa); C(this.lua.color, ['#cfe6ff', '#ffc684', '#ffa666', '#8fb2ff']); this.lua.intensity = V([0.9, 1.7, 2.5, 1.5]) * l.contra;
    this.vela.intensity = (10.5 * l.vela + 11 * clamp((l.hora - 1.4) / 0.6)) * (l.vela > 0 ? v : 1); this.foco.intensity = 70 * l.focoF; this.foco.position.set(l.foco[0] + 0.25, l.foco[1] + 2.5, l.foco[2] + 0.9); this.foco.target.position.set(...l.foco); this.frente.intensity = n * 1.5; forcaAmbiente(lerp(0.5, 0.2, clamp(l.hora / 3)));
    const c = (i: number) => 0.6 + 0.4 * Math.sin(t * 1.9 + i * 2.1); this.arvore.intensity = 0 * l.pisca * c(0) * (1 - n); this.arvore2.intensity = 0 * l.pisca * c(1.5) * (1 - n); this.arvore.color.setHSL(((t * 0.06) % 1), 0.85, 0.6); this.arvore2.color.setHSL(((t * 0.06 + 0.42) % 1), 0.85, 0.58); for (const x of [this.chave, this.lua, this.arvore, this.arvore2, this.vela, this.foco, this.frente]) x.visible = x.intensity > 0.01;
    this.foco.castShadow = l.focoF > 0.02; if (this.foco.castShadow && !this.foco.shadow.map) { this.foco.shadow.mapSize.set(1024, 1024); this.foco.shadow.radius = 4; this.foco.shadow.bias = -0.0008; } this.chave.castShadow = this.chave.intensity > 1; this.luzAtual = l;
  }
  luzAtual: Luz = LUZ_CASA;
  /** desenha o quadro: cena -> oclusão -> foco -> brilho -> acabamento */
  desenha(c: Camera, t: number, raio = 1) {
    const {cam, r} = this; const l = this.luzAtual; cam.position.set(...c.pos); cam.up.set(Math.sin(c.rola ?? 0), Math.cos(c.rola ?? 0), 0); cam.lookAt(new THREE.Vector3(...c.alvo)); cam.fov = c.fov; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const tang = Math.tan((c.fov * Math.PI) / 360); for (const m of Object.values(this.mats)) { m.uniforms.perto.value = cam.near; m.uniforms.longe.value = cam.far; m.uniforms.tang.value = tang; }
    if (l.noite) { const [ax, , az] = c.alvo; const dx = ax - c.pos[0], dz = az - c.pos[2], H = Math.hypot(dx, dz) || 1; this.frente.position.set(c.pos[0] - (dz / H) * 1.1, c.pos[1] + 1.5, c.pos[2] + (dx / H) * 1.1); this.frente.target.position.set(...c.alvo); this.frente.target.updateMatrixWorld(); }
    const V = (x: number, y: number) => new THREE.Vector2(x, y); const {L, A} = this; r.info.reset();
    r.setRenderTarget(this.rt.cena); r.clear(); r.render(this.cena, cam);
    this.passe('ao', 'ao', {forca: 1}); this.passe('borra', 'ao2', {img: this.rt.ao.texture, dir: V(1, 0)}); this.passe('borra', 'ao', {img: this.rt.ao2.texture, dir: V(0, 1)});
    const d = c.foco ?? new THREE.Vector3(...c.pos).distanceTo(new THREE.Vector3(...c.alvo)); this.passe('foco', 'foco', {foco: d, abertura: (c.abertura ?? 1) * (l.noite ? 0.25 : 1), aoF: l.noite ? 0.75 : 0.92});
    this.passe('claro', 'b1', {px: V(2 / L, 2 / A), corte: l.noite ? 1.4 : 1.05}); this.passe('gauss', 'b1x', {img: this.rt.b1.texture, dir: V(1, 0), px: V(4 / L, 4 / A)}); this.passe('gauss', 'b1', {img: this.rt.b1x.texture, dir: V(0, 1), px: V(4 / L, 4 / A)});
    this.passe('gauss', 'b2', {img: this.rt.b1.texture, dir: V(1, 0), px: V(8 / L, 8 / A)}); for (let i = 0; i < 2; i++) { this.passe('gauss', 'b2x', {img: this.rt.b2.texture, dir: V(0, 1), px: V(10 / L, 10 / A)}); this.passe('gauss', 'b2', {img: this.rt.b2x.texture, dir: V(1, 0), px: V(10 / L, 10 / A)}); }
    this.passe('final', 'ldr', {t, noite: l.noite, expo: l.expo, sepia: l.sepia, halo: l.noite ? 0.5 : 0.8, aoF: l.noite ? 0.75 : 0.92}); if (this.LF > L) { this.passe('saida', 'nit', {t, noite: l.noite, raio}); this.passe('amplia', 'lado', {img: this.rt.nit.texture, dir: V(1, 0), tam: V(L, A), fim: 0}); this.passe('amplia', null, {img: this.rt.lado.texture, dir: V(0, 1), tam: V(this.LF, A), fim: 1, t, noite: l.noite}); } else this.passe('saida', null, {t, noite: l.noite, raio});
  }
}
export const tremor = (t: number, f = 1): Vec => [Math.sin(t * 31 + 1) * 0.02 * f, Math.sin(t * 37 + 2) * 0.02 * f, 0];
export {clamp, rnd};
