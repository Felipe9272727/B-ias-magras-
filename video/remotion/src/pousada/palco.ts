// Traço de gibi: luz em degraus com retícula, contorno a nanquim tirado de peça + normal + distância, chuva, facho da lanterna e raio.
import * as THREE from 'three';
export const U = {uRaio: {value: 0}, uFrente: {value: 99}, uT: {value: 0}, uCel: {value: 9}, uFill: {value: new THREE.Vector3()}, uFillF: {value: 0}, uRim: {value: 0}, uCheia: {value: 0}};
const PADROES = `
float ac(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float fio(float x, float w){ float d = abs(fract(x)-0.5); return smoothstep(0.5-w, 0.5-w*0.4, d); }
// roupa: o desenho acompanha o corpo parado (de braços abertos), então não escorrega quando a pessoa se mexe
vec3 roupa(vec3 c, vec3 p, float k){ if (k > 24.5) return c; bool m = abs(p.x) > 0.21 && p.y > 1.35; float al = m ? p.x : p.y, tr = m ? p.y : p.x;
  if (k < 20.5) return c; if (k < 21.5) return c*(fract(tr/0.052) > 0.5 ? 1.0 : 0.66); if (k < 22.5) return c*(1.0-0.24*step(0.74, fract(al/0.078))-0.24*step(0.74, fract(tr/0.078)));
  if (k < 23.5) return mix(c, vec3(0.86,0.78,0.6), step(0.6, fract(al/0.14))); vec2 q = fract(vec2(al,tr)/0.062)-0.5; return mix(c, vec3(0.95), step(length(q), 0.17)); }
vec3 padrao(vec3 c, vec3 p, vec3 n, float k){
  vec3 a = abs(n); vec2 q = a.y > 0.6 ? p.xz : (a.x > a.z ? p.zy : p.xy);
  if (k < 0.5) return c;
  if (k < 1.5) { float f = floor(q.x/0.24); return c*(0.9+0.16*ac(vec2(f,3.0)))*(1.0-0.45*fio(q.x/0.24, 0.035)); }
  if (k < 2.5) { float l = floor(q.y/0.16); vec2 b = vec2(q.x/0.36+mod(l,2.0)*0.5, q.y/0.16); return c*(0.82+0.3*ac(floor(b)))*(1.0-0.5*max(fio(b.x,0.04), fio(b.y,0.08))); }
  if (k < 3.5) { return c*(step(0.5, fract(q.x/0.42)) > 0.5 ? 1.0 : 0.86); }
  if (k < 4.5) { float l = floor(p.x/0.42); vec2 b = vec2(p.z/0.34+mod(l,2.0)*0.5, p.x/0.42); return c*(0.84+0.28*ac(floor(b)))*(1.0-0.5*max(fio(b.x,0.05), fio(b.y,0.06))); }
  if (k < 5.5) { vec2 b = q/0.7; return c*(0.9+0.18*ac(floor(b))); }
  if (k < 6.5) { vec2 b = floor(q/0.45); return c*(mod(b.x+b.y,2.0) > 0.5 ? 1.0 : 0.72); }
  if (k > 11.5) { vec2 b = p.xz*vec2(0.9,1.3); float n = ac(floor(b*2.0))*0.5+ac(floor(b*2.0+vec2(sin(p.z*3.0)*0.4,0.5)))*0.5; vec2 e = fract(p.xz*vec2(2.3,3.1))-0.5; float t = step(0.62, ac(floor(p.xz*vec2(2.3,3.1))))*step(abs(e.x+e.y*0.5), 0.05)*step(abs(e.y), 0.22); return c*(0.9+0.16*step(0.5,n))*(1.0-0.35*t); }
  return c;
}`;
/** o material de tudo: cor por vértice, padrão por peça e duas saídas (cor, dados do traço) */
export const tinta = () => {
  const m = new THREE.MeshLambertMaterial({color: '#ffffff'}); m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U); const V = 'varying vec3 vCor; varying float vPeca; varying float vPad; varying vec3 vMundo; varying vec3 vNM; varying vec3 vLoc;\n';
    s.vertexShader = 'attribute vec3 cor; attribute float peca; attribute float pad;\n' + V + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vCor = cor; vPeca = peca; vPad = pad; vMundo = (modelMatrix*vec4(transformed, 1.0)).xyz; vNM = mat3(modelMatrix)*objectNormal; vLoc = position;');
    s.fragmentShader = 'layout(location = 1) out highp vec4 gInfo;\nuniform float uRaio, uFrente, uT, uCel, uFillF, uRim, uCheia; uniform vec3 uFill;\n' + V + s.fragmentShader.replace('void main() {', PADROES + '\nvoid main() {').replace('#include <color_fragment>', 'bool gente = vPad > 19.5; vec3 Nm = normalize(vNM); diffuseColor.rgb = gente ? roupa(vCor, vLoc, vPad) : padrao(vCor, vMundo, Nm, vPad);')
      .replace('vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;', `
      vec3 irr = (reflectedLight.directDiffuse + reflectedLight.indirectDiffuse)/max(diffuseColor.rgb, vec3(0.002)); vec3 fv = uFill-vMundo; float fd = length(fv), fw = 0.5+0.5*dot(Nm, fv/max(fd, 1e-3)); irr += vec3(1.0,0.76,0.42)*uFillF*(gente ? 1.5*fw : (Nm.y < -0.5 ? 0.0 : 0.5*fw*fw))/(1.0+fd*fd*(gente ? 0.8 : 1.5)); if (gente && uCheia > 0.0) { vec3 kv = normalize(normalize(cameraPosition-vMundo)+vec3(-0.25,0.05,0.0)); float L0 = max(irr.r, max(irr.g, irr.b)); irr += vec3(1.0,0.9,0.76)*uCheia*smoothstep(-0.55,0.45,dot(Nm, kv))*(1.0-smoothstep(0.45,1.25,L0)); } float L = max(irr.r, max(irr.g, irr.b));
      vec2 g = mat2(0.866,-0.5,0.5,0.866)*gl_FragCoord.xy/uCel; float ponto = 1.0-length(fract(g)-0.5)*1.75; float M = L*(1.0+ponto*0.3);
      float q = 0.06 + 0.13*smoothstep(0.1,0.125,M) + 0.3*smoothstep(0.34,0.39,M) + 0.45*smoothstep(0.78,0.86,M) + 0.28*smoothstep(1.7,1.9,L);
      vec3 tom = mix(vec3(1.0), irr/max(L, 1e-4), 0.8); vec3 outgoingLight = diffuseColor.rgb*tom*q;
      if (gente && vPad < 24.5) { vec3 Vd = normalize(vViewPosition), gN = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))); float b = min(1.0-abs(dot(normalize(vNormal), Vd)), 1.12-abs(dot(gN, Vd))); outgoingLight += vec3(0.3,0.46,1.0)*uRim*smoothstep(0.66,0.72,b*(0.82+0.12*Nm.y))*0.42; }
      if (vPad > 8.5 && vPad < 9.5) outgoingLight = diffuseColor.rgb*(0.55+0.45*q);
      else if (vPad > 7.5 && vPad < 8.5) { float on = step(vMundo.x, uFrente); outgoingLight = mix(mix(vec3(0.02,0.035,0.09), vec3(1.0,0.62,0.22), on), vec3(1.5,1.65,1.9), clamp(uRaio,0.0,1.0)); }
      else if (vPad > 6.5 && vPad < 7.5) { float on = step(vMundo.x, uFrente); outgoingLight = mix(diffuseColor.rgb*0.12, vec3(2.2,1.5,0.75), on); }`)
      .replace('#include <dithering_fragment>', 'gInfo = vec4(normalize(vNormal).xy*(gl_FrontFacing ? 1.0 : -1.0), (gente ? -1.0 : 1.0)*(1.0+mod(floor(vPeca*7.0+0.5), 2039.0)), vViewPosition.z);');
  }; return m;
};
const VS = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const CEU = `
float ac(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float ru(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(ac(i),ac(i+vec2(1,0)),f.x), mix(ac(i+vec2(0,1)),ac(i+vec2(1,1)),f.x), f.y); }
vec3 ceu(vec3 d, float t, float raio){ float h = clamp(d.y*1.6+0.12, 0.0, 1.0); vec3 c = mix(vec3(0.045,0.075,0.17), vec3(0.008,0.012,0.045), floor(h*6.0+0.5)/6.0);
  vec2 q = vec2(atan(d.x,-d.z)*3.2+t*0.02, d.y*7.0); float n = ru(q)*0.55+ru(q*2.1+3.0)*0.3+ru(q*4.3)*0.15; float nu = step(0.52, n)*0.5+step(0.62, n)*0.5; nu *= smoothstep(-0.05,0.1,d.y);
  c = mix(c, vec3(0.07,0.095,0.2), nu*0.8); return mix(c, mix(vec3(0.5,0.6,0.95), vec3(0.95,0.97,1.1), nu), clamp(raio,0.0,1.0)*0.85); }`;
const TINTA = `varying vec2 u; uniform sampler2D cor, info; uniform vec2 px; uniform float raio, t, choque; uniform mat4 pinv, cmun; ${CEU}
void main(){
  vec4 a = texture2D(info, u); vec3 c = texture2D(cor, u).rgb; float z = a.w > 0.0 ? a.w : 400.0; vec4 v = pinv*vec4(u*2.0-1.0, 0.5, 1.0); vec3 d = normalize((cmun*vec4(normalize(v.xyz/v.w), 0.0)).xyz); if (a.w <= 0.0) c = ceu(d, t, raio);
  float forte = 0.0, fino = 0.0; bool gente = a.z < 0.0; float r = clamp((gente ? 21.0 : 16.0)/z, 0.75, gente ? 2.7 : 2.1)*px.y*1080.0; 
  for (int k = 0; k < 12; k++) { float w = float(k)*0.5236, e = k%2 == 0 ? 1.0 : 0.55; vec4 b = texture2D(info, u+vec2(cos(w),sin(w))*px*r*e); float zb = b.w > 0.0 ? b.w : 400.0; float dz = abs(zb-z)/min(z,zb); float pc = step(0.5, abs(b.z-a.z)); forte += step(0.045, dz)*pc; fino += max(pc, step(gente ? 0.8 : 0.55, length(b.xy-a.xy))); }
  float longe = 1.0-smoothstep(16.0, 46.0, z); float tr = max(smoothstep(1.5, 6.0, forte), smoothstep(3.0, 8.0, fino)*0.86)*mix(0.35, 1.0, longe);
  float nev = smoothstep(24.0, 70.0, z)*step(z, 399.0); c = mix(c, ceu(vec3(d.x, 0.03, d.z), t, raio), nev*0.75);
  c = mix(c, vec3(0.012,0.008,0.022), tr);
  // impacto: por poucos quadros a imagem vira duas tintas, como página de gibi
  float l = dot(texture2D(cor, u).rgb, vec3(0.3,0.5,0.2)); vec3 im = a.w <= 0.0 ? vec3(0.8,0.9,1.05) : mix(vec3(0.3,0.42,0.82), vec3(0.95,1.0,1.1), smoothstep(0.16,0.2,l)); im = mix(im, vec3(0.02,0.012,0.05), tr); if (gente) im = mix(vec3(0.02,0.012,0.05), vec3(0.75,0.86,1.05), tr*smoothstep(3.0,8.0,fino)*0.9); if (gente && l > 0.5 && abs(a.z) > 0.0) im = max(im, vec3(0.0)); c = mix(c, im, choque); gl_FragColor = vec4(c, 1.0);
}`;
const CLARO = 'varying vec2 u; uniform sampler2D img; void main(){ vec3 c = texture2D(img, u).rgb; float l = max(c.r, max(c.g, c.b)); gl_FragColor = vec4(c*smoothstep(0.85, 1.5, l), 1.0); }';
const GAUSS = 'varying vec2 u; uniform sampler2D img; uniform vec2 dir; void main(){ vec3 s = vec3(0.0); float w = 0.0; for (int i = -7; i <= 7; i++) { float k = exp(-float(i*i)/18.0); s += texture2D(img, u+dir*float(i)).rgb*k; w += k; } gl_FragColor = vec4(s/w, 1.0); }';
const SAIDA = `varying vec2 u; uniform sampler2D img, halo; uniform vec2 px; uniform float escuro;
vec3 g(vec3 c){ c = clamp(c, 0.0, 1.0); return mix(c*12.92, 1.055*pow(max(c, vec3(0.0031308)), vec3(1.0/2.4))-0.055, step(vec3(0.0031308), c)); }
vec3 p(vec2 q){ vec3 c = texture2D(img, q).rgb; c = c/(1.0+max(c-0.8, 0.0)*0.6); return g(c); } float l(vec3 c){ return dot(c, vec3(0.299,0.587,0.114)); }
void main(){ // suaviza só as bordas do traço
  vec3 m = p(u); float a = l(p(u+px*vec2(-1,-1))), b = l(p(u+px*vec2(1,-1))), c = l(p(u+px*vec2(-1,1))), d = l(p(u+px*vec2(1,1))), e = l(m); float mn = min(e, min(min(a,b),min(c,d))), mx = max(e, max(max(a,b),max(c,d))); vec2 r = vec2(-((a+b)-(c+d)), (a+c)-(b+d)); float k = 1.0/(min(abs(r.x),abs(r.y))+max((a+b+c+d)*0.03125, 0.0078)); r = clamp(r*k, -8.0, 8.0)*px;
  vec3 A = 0.5*(p(u+r*(1.0/3.0-0.5))+p(u+r*(2.0/3.0-0.5))), B = A*0.5+0.25*(p(u-r*0.5)+p(u+r*0.5)); float lb = l(B); vec3 f = (lb < mn || lb > mx) ? A : B; f += texture2D(halo, u).rgb*0.55; vec2 q = u-0.5; f *= 1.0-dot(q,q)*0.75; gl_FragColor = vec4(f*(1.0-escuro), 1.0); }`;
/** dados para quem desenha */
export type Luz = {luar?: number; /** luz de rosto, do lado da câmera */ cheia?: number; raio: number; frente: number; choque: number; escuro: number; lanterna: number; de: THREE.Vector3; para: THREE.Vector3};
/** cômodos iluminados antes do apagão: x, y, z, força */
const LAMP: [number, number, number, number][] = [[-6.2, 2.3, 0.2, 15], [0.8, 2.3, 0.4, 11], [7, 2.3, 0.2, 15], [-7, 5.3, 0.2, 12], [0.6, 5.3, 0.4, 10], [7, 5.3, 0.2, 12]];
export class Palco {
  r: THREE.WebGLRenderer; cena = new THREE.Scene(); cam: THREE.PerspectiveCamera; raio: THREE.DirectionalLight; lua: THREE.DirectionalLight; ceu: THREE.HemisphereLight; lant: THREE.SpotLight; fogo: THREE.PointLight; lamp: THREE.PointLight[]; private A: THREE.WebGLRenderTarget; private B: THREE.WebGLRenderTarget; private c1: THREE.WebGLRenderTarget; private c2: THREE.WebGLRenderTarget; private m: Record<string, THREE.ShaderMaterial> = {}; private tela = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); private ct = new THREE.Scene(); private co = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); private ar = new THREE.Scene(); private facho: THREE.Mesh; private chuva: THREE.Mesh;
  private luzes: [number, number, number, number][];
  constructor(canvas: HTMLCanvasElement, L: number, H: number, cfg: {lamp?: [number, number, number, number][]; fogo?: [number, number, number]; dentro?: string} = {}) {
    this.luzes = cfg.lamp ?? LAMP;
    const r = (this.r = new THREE.WebGLRenderer({canvas, antialias: false, preserveDrawingBuffer: true})); r.setPixelRatio(1); r.setSize(L, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; U.uCel.value = (L / 1920) * 9;
    this.cam = new THREE.PerspectiveCamera(36, L / H, 0.15, 300); const s = this.cena; this.ceu = new THREE.HemisphereLight('#5d7fe0', '#1b1838', 0.42); this.lua = new THREE.DirectionalLight('#6f93ff', 0.5); this.lua.position.set(-14, 16, 16); this.raio = new THREE.DirectionalLight('#dfe9ff', 0); this.raio.position.set(-14, 9.4, 21); this.raio.target.position.set(3, 2, 0);
    const q = this.raio.shadow; this.raio.castShadow = true; q.mapSize.set(2048, 2048); q.bias = -0.0008; q.normalBias = 0.03; Object.assign(q.camera, {left: -19, right: 21, top: 15, bottom: -12, near: 1, far: 60});
    this.lant = new THREE.SpotLight('#ffe7a8', 0, 26, 0.4, 0.22, 1.1); this.lant.castShadow = true; this.lant.shadow.mapSize.set(1024, 1024); this.lant.shadow.bias = -0.002; this.lant.shadow.normalBias = 0.02; this.lant.shadow.camera.near = 0.25; this.fogo = new THREE.PointLight('#ff8a3c', 9, 7.5, 1.3); this.fogo.position.set(...(cfg.fogo ?? [-6, 0.75, -1.25]));
    this.lamp = this.luzes.map(([x, y, z]) => { const l = new THREE.PointLight('#ffb765', 0, 9, 1.2); l.position.set(x, y, z); return l; }); s.add(this.ceu, this.lua, this.raio, this.raio.target, this.lant, this.lant.target, this.fogo, ...this.lamp);
    this.A = new THREE.WebGLRenderTarget(L, H, {count: 2, type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter}); const o = {type: THREE.HalfFloatType, depthBuffer: false}; this.B = new THREE.WebGLRenderTarget(L, H, o); this.c1 = new THREE.WebGLRenderTarget(L >> 2, H >> 2, o); this.c2 = new THREE.WebGLRenderTarget(L >> 2, H >> 2, o);
    const px = new THREE.Vector2(1 / L, 1 / H); const f = (n: string, fs: string, un: Record<string, unknown>) => { const uniforms: Record<string, THREE.IUniform> = {}; for (const k of Object.keys(un)) uniforms[k] = {value: un[k]}; this.m[n] = new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false}); };
    f('tinta', TINTA, {cor: this.A.textures[0], info: this.A.textures[1], px, raio: 0, t: 0, choque: 0, pinv: new THREE.Matrix4(), cmun: new THREE.Matrix4()}); f('claro', CLARO, {img: this.B.texture}); f('gauss', GAUSS, {img: null, dir: new THREE.Vector2()}); f('saida', SAIDA, {img: this.B.texture, halo: this.c1.texture, px, escuro: 0}); this.tela.frustumCulled = false; this.ct.add(this.tela);
    // facho da lanterna em três faixas de luz, cortado pelo que está na frente
    const ad = {transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending}; const g = new THREE.ConeGeometry(1, 1, 40, 1, true); g.translate(0, -0.5, 0); g.rotateX(-Math.PI / 2);
    this.facho = new THREE.Mesh(g, new THREE.ShaderMaterial({...ad, side: THREE.DoubleSide, uniforms: {info: {value: this.A.textures[1]}, px: {value: px}, f: {value: 0}}, vertexShader: 'varying float k; varying float z; varying vec3 n; varying vec3 w; void main(){ k = abs(position.z); vec4 v = modelViewMatrix*vec4(position,1.0); z = -v.z; n = normalMatrix*normal; w = -v.xyz; gl_Position = projectionMatrix*v; }', fragmentShader: 'varying float k; varying float z; varying vec3 n; varying vec3 w; uniform sampler2D info; uniform vec2 px; uniform float f; void main(){ float d = texture2D(info, gl_FragCoord.xy*px).w; if (d > 0.0 && d < z) discard; float e = abs(dot(normalize(n), normalize(w))); float q = (1.0-k)*smoothstep(0.05,0.6,e); q = floor(q*5.0+0.5)/5.0; gl_FragColor = vec4(vec3(1.0,0.8,0.42)*q*0.034*f, 1.0); }'})); this.facho.frustumCulled = false; this.ar.add(this.facho);
    // chuva: riscos em volta da câmera, nunca dentro da casa cortada nem do depósito
    const N = 2600, P = new Float32Array(N * 12), I = new Float32Array(N * 4), ix: number[] = []; for (let i = 0; i < N; i++) { for (let j = 0; j < 4; j++) { P.set([j % 2 ? 1 : -1, j > 1 ? 1 : 0, 0], (i * 4 + j) * 3); I[i * 4 + j] = i; } const b = i * 4; ix.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); } const cg = new THREE.BufferGeometry(); cg.setAttribute('position', new THREE.BufferAttribute(P, 3)); cg.setAttribute('id', new THREE.BufferAttribute(I, 1)); cg.setIndex(ix);
    this.chuva = new THREE.Mesh(cg, new THREE.ShaderMaterial({...ad, side: THREE.DoubleSide, uniforms: {info: {value: this.A.textures[1]}, px: {value: px}, t: U.uT, raio: U.uRaio, c: {value: new THREE.Vector3()}}, vertexShader: `attribute float id; uniform float t; uniform vec3 c; varying float z; varying float k; float h(float n){ return fract(sin(n*91.7)*47453.5); }
      void main(){ vec3 b = vec3(34.0,17.0,34.0); vec3 p = vec3(h(id),h(id+0.37),h(id+0.71))*b; p.y -= t*(17.0+6.0*h(id+0.13)); p.x += t*2.5; p = mod(p-c+b*0.5, b)-b*0.5+c; bool dentro = ${cfg.dentro ?? '(p.x > -11.2 && p.x < 11.2 && p.z > -2.8 && p.z < 9.0 && p.y < 10.0) || (p.x > 13.8 && p.x < 19.2 && p.z > -2.6 && p.z < 8.0 && p.y < 4.0)'} || p.y < 0.0; vec4 v = viewMatrix*vec4(p,1.0); vec4 w = viewMatrix*vec4(p+vec3(-0.09,0.62,0.0),1.0); vec2 d = normalize(w.xy-v.xy+1e-4); vec4 o = position.y > 0.5 ? w : v; o.xy += vec2(-d.y,d.x)*position.x*0.0085*(1.0+0.05*max(-o.z,0.0)); z = -o.z; k = position.y; gl_Position = (dentro || z < 1.2) ? vec4(2.0,2.0,2.0,1.0) : projectionMatrix*o; }`, fragmentShader: 'varying float z; varying float k; uniform sampler2D info; uniform vec2 px; uniform float raio; void main(){ float d = texture2D(info, gl_FragCoord.xy*px).w; if (d > 0.0 && d < z) discard; gl_FragColor = vec4(vec3(0.3,0.42,0.75)*(0.32+raio*0.8)*(0.4+0.6*k), 1.0); }'})); this.chuva.frustumCulled = false; this.ar.add(this.chuva);
  }
  private passe(n: string, d: THREE.WebGLRenderTarget | null, un: Record<string, unknown> = {}) { const m = this.m[n]; for (const k of Object.keys(un)) m.uniforms[k].value = un[k]; this.tela.material = m; this.r.setRenderTarget(d); this.r.render(this.ct, this.co); }
  desenha(l: Luz, t: number) {
    U.uRaio.value = l.raio; U.uFrente.value = l.frente; U.uCheia.value = l.cheia ?? 0; U.uT.value = t; this.raio.intensity = l.raio * 5.2; this.lua.intensity = 0.98; const ap = this.luzes.filter((x) => x[0] < l.frente).length / this.luzes.length; this.ceu.intensity = 2.0 - ap * 0.7 + (l.luar ?? 0); U.uRim.value = 1 - ap * 0.65; this.fogo.intensity = 9 * (0.86 + 0.09 * Math.sin(t * 9.1) + 0.06 * Math.sin(t * 23.7)); this.luzes.forEach((x, i) => (this.lamp[i].intensity = x[0] < l.frente ? x[3] : 0));
    this.lant.intensity = l.lanterna * 34; this.lant.position.copy(l.de); this.lant.target.position.copy(l.para); U.uFillF.value = l.lanterna * 1.25; U.uFill.value.copy(l.de).addScaledVector(l.para.clone().sub(l.de).normalize(), 0.5); U.uFill.value.y += 0.45;
    this.facho.visible = l.lanterna > 0.02; const comp = 6.5; this.facho.position.copy(l.de); this.facho.scale.set(comp * 0.4, comp * 0.4, comp); this.facho.up.set(0, 1, 0); this.facho.lookAt(l.para); const ao = l.para.clone().sub(l.de).normalize().dot(this.cam.position.clone().sub(l.de).normalize()); (this.facho.material as THREE.ShaderMaterial).uniforms.f.value = l.lanterna * 0.85 * (1 - 0.75 * Math.max(0, ao)); (this.chuva.material as THREE.ShaderMaterial).uniforms.c.value.copy(this.cam.position);
    const r = this.r; this.cam.updateMatrixWorld(true); r.autoClear = true; r.setClearColor(0x000000, 0); r.setRenderTarget(this.A); r.clear(); r.render(this.cena, this.cam); this.passe('tinta', this.B, {raio: l.raio, t, choque: l.choque, pinv: this.cam.projectionMatrixInverse, cmun: this.cam.matrixWorld}); r.autoClear = false; r.setRenderTarget(this.B); r.render(this.ar, this.cam); r.autoClear = true;
    this.passe('claro', this.c1); const w = this.c1.width, h = this.c1.height; for (const e of [1, 2.4]) { this.passe('gauss', this.c2, {img: this.c1.texture, dir: new THREE.Vector2(e / w, 0)}); this.passe('gauss', this.c1, {img: this.c2.texture, dir: new THREE.Vector2(0, e / h)}); } this.passe('saida', null, {escuro: l.escuro});
  }
}
