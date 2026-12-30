// Contas, materiais e o palco (renderizador + brilho de neon + lente) do vídeo das empresas. Tudo é função do tempo.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
import {OutputPass} from 'three/examples/jsm/postprocessing/OutputPass.js';
import {RenderPass} from 'three/examples/jsm/postprocessing/RenderPass.js';
import {ShaderPass} from 'three/examples/jsm/postprocessing/ShaderPass.js';
import {UnrealBloomPass} from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
export type Vec = [number, number, number];
export type Marca = 'opus' | 'astra' | 'neon';
export const MARCAS: Marca[] = ['opus', 'astra', 'neon'];
export const COR: Record<Marca, string> = {opus: '#ff8a2b', astra: '#19e0c0', neon: '#ff2f8f'};
export const NOME: Record<Marca, string> = {opus: 'OPUS', astra: 'ASTRA', neon: 'NEON'}, CASA: Record<Marca, string> = {opus: 'Claude', astra: 'ChatGPT', neon: 'Gemini'};
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const suave = (x: number) => { const k = clamp(x); return k * k * k * (k * (k * 6 - 15) + 10); };
/** 0 antes de a, 1 depois de b, macio no meio */
export const vai = (t: number, a: number, b: number) => suave((t - a) / Math.max(1e-6, b - a));
export const mix = (a: Vec, b: Vec, k: number): Vec => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
export const rnd = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
/** balanço orgânico lento, entre -1 e 1 */
export const onda = (t: number, s: number) => Math.sin(t * 0.83 + s * 2.1) * 0.5 + Math.sin(t * 1.37 + s * 5.3) * 0.32 + Math.sin(t * 2.21 + s * 1.7) * 0.18;
const cache = new Map<string, THREE.MeshStandardMaterial>();
type Op = {r?: number; m?: number; brilha?: string; forca?: number; op?: number; dupla?: boolean; mapa?: THREE.Texture; env?: number};
export const mat = (cor: string, o: Op = {}) => { const k = cor + JSON.stringify({...o, mapa: o.mapa?.uuid}); let m = cache.get(k); if (!m) { m = new THREE.MeshStandardMaterial({color: cor, roughness: o.r ?? 0.75, metalness: o.m ?? 0, side: o.dupla ? THREE.DoubleSide : THREE.FrontSide, map: o.mapa ?? null, envMapIntensity: o.env ?? 1}); if (o.brilha) { m.emissive.set(o.brilha); m.emissiveIntensity = o.forca ?? 1; } if (o.op !== undefined) { m.transparent = true; m.opacity = o.op; } cache.set(k, m); } return m; };
/** materiais fotografados (Poly Haven, CC0): cor, relevo e aspereza; o desenho assenta em metros em cada face, sem esticar */
const METROS: Record<string, number> = {asfalto: 3, cimento: 3, calcada: 1.8, mofo: 3, carpete: 0.6, xadrez: 3, taco: 1.7, azulejo: 1.27, portaaco: 2, reboco: 2, tijolo: 1, jacaranda: 2.43}, FOTOS = new Map<string, THREE.Texture>();
export const carregaFotos = async (pasta: string) => { const L = new THREE.TextureLoader(); await Promise.all(Object.keys(METROS).flatMap((n) => ['cor', 'rel', 'asp'].map(async (k) => { const t = await L.loadAsync(`${pasta}/${n}_${k}.jpg`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; if (k === 'cor') t.colorSpace = THREE.SRGBColorSpace; FOTOS.set(n + k, t); }))); };
export const foto = (nome: string, o: {cor?: string; r?: number; m?: number; env?: number; esc?: number; rel?: number; gira?: boolean; novo?: boolean} = {}) => {
  const k = 'foto' + nome + JSON.stringify(o); let m = o.novo ? undefined : cache.get(k); if (m) return m; const e = (1 / METROS[nome]) * (o.esc ?? 1), t = (x: string) => FOTOS.get(nome + x)!; m = new THREE.MeshStandardMaterial({color: o.cor ?? '#ffffff', map: t('cor'), normalMap: t('rel'), roughnessMap: t('asp'), roughness: o.r ?? 1, metalness: o.m ?? 0, envMapIntensity: o.env ?? 1}); m.normalScale.setScalar(o.rel ?? 1);
  m.customProgramCacheKey = () => `foto${e}${!!o.gira}`; m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <uv_vertex>', `vec3 fN = abs(normal); vec2 fU = (fN.y > fN.x && fN.y > fN.z ? position.xz : fN.x > fN.z ? position.zy : position.xy) * ${e.toFixed(5)}; ${o.gira ? 'fU = fU.yx;' : ''} vMapUv = fU; vNormalMapUv = fU; vRoughnessMapUv = fU;`); }; cache.set(k, m); return m;
};
export const malha = (g: THREE.BufferGeometry, m: THREE.Material, p: Vec = [0, 0, 0], r: Vec = [0, 0, 0]) => { const x = new THREE.Mesh(g, m); x.position.set(...p); x.rotation.set(...r); x.castShadow = true; x.receiveShadow = true; return x; };
export const grupo = (...f: THREE.Object3D[]) => { const g = new THREE.Group(); if (f.length) g.add(...f); return g; };
export const caixa = (x: number, y: number, z: number) => new THREE.BoxGeometry(x, y, z);
export const cil = (a: number, b: number, h: number, n = 28) => new THREE.CylinderGeometry(a, b, h, n);
/** textura desenhada em canvas */
export const pinta = (l: number, a: number, f: (c: CanvasRenderingContext2D) => void, repete = false) => { const cv = document.createElement('canvas'); cv.width = l; cv.height = a; f(cv.getContext('2d')!); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (repete) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
export type Camera = {pos: Vec; alvo: Vec; fov: number; rola?: number};
export type Clima = {expo?: number; brilho?: number; neblina?: string; dens?: number; treme?: number; glitch?: number; env?: number; /* 0 a 1: cor lavada, para lembrança e quadro parado */ cinza?: number};
const LENTE = {uniforms: {tDiffuse: {value: null}, t: {value: 0}, glitch: {value: 0}, cinza: {value: 0}}, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float t, glitch, cinza; varying vec2 u; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main(){ vec2 p = u; float l = floor(u.y * 46.0); float d = (h(vec2(l, floor(t * 24.0))) - 0.5) * 0.13 * glitch * step(0.45, h(vec2(l * 1.7, floor(t * 18.0)))); p.x += d; vec2 c = p - 0.5; float a = 0.0011 + 0.011 * glitch;
  vec3 k = vec3(texture2D(tDiffuse, p + c * a * 2.0).r, texture2D(tDiffuse, p).g, texture2D(tDiffuse, p - c * a * 2.0).b); float v = dot(c, c); k = mix(k, vec3(dot(k, vec3(0.3, 0.59, 0.11))) * vec3(1.06, 1.0, 0.9), cinza); k *= 1.0 - (0.62 + 0.3 * cinza) * smoothstep(0.12, 0.62, v); k += (h(u * 913.0 + fract(t) * 7.0) - 0.5) * 0.018; k *= 1.0 - glitch * 0.16 * step(0.5, fract(u.y * 180.0)); gl_FragColor = vec4(k, 1.0); }`};
/** corta o reflexo que passa muito do branco: sem isso um único ponto do vidro vira um bloco de luz */
const TETO = {uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main() { vec4 c = texture2D(tDiffuse, vUv); gl_FragColor = vec4(clamp(c.rgb, vec3(0.0), vec3(8.0)), c.a); }'};
export class Palco {
  cena = new THREE.Scene(); cam = new THREE.PerspectiveCamera(35, 16 / 9, 0.05, 900); r: THREE.WebGLRenderer; comp: EffectComposer; bloom: UnrealBloomPass; lente: ShaderPass; nevoa = new THREE.FogExp2('#060816', 0.02);
  constructor(cv: HTMLCanvasElement, L: number, A: number) {
    this.r = new THREE.WebGLRenderer({canvas: cv, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); this.r.setPixelRatio(1); this.r.setSize(L, A, false); this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFSoftShadowMap; this.r.toneMapping = THREE.ACESFilmicToneMapping;
    const pm = new THREE.PMREMGenerator(this.r); this.cena.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; this.cena.environmentIntensity = 0.12; this.cena.fog = this.nevoa; this.cena.background = new THREE.Color('#05060f');
    this.comp = new EffectComposer(this.r, new THREE.WebGLRenderTarget(L, A, {type: THREE.HalfFloatType, samples: 4})); this.comp.addPass(new RenderPass(this.cena, this.cam)); this.comp.addPass(new ShaderPass(TETO)); this.bloom = new UnrealBloomPass(new THREE.Vector2(L / 2, A / 2), 0.55, 0.55, 0.9); this.comp.addPass(this.bloom); this.comp.addPass(new OutputPass()); this.lente = new ShaderPass(LENTE); this.comp.addPass(this.lente);
  }
  desenha(c: Camera, k: Clima, t: number) {
    const s = (k.treme ?? 0) * 0.02, m = 0.004; this.cam.position.set(c.pos[0] + onda(t * 1.1, 1) * m + onda(t * 9, 4) * s, c.pos[1] + onda(t * 1.1, 2) * m + onda(t * 9, 5) * s, c.pos[2]); this.cam.up.set(0, 1, 0); this.cam.lookAt(c.alvo[0] + onda(t, 3) * m, c.alvo[1] + onda(t, 6) * m, c.alvo[2]); this.cam.rotateZ(c.rola ?? 0); this.cam.fov = c.fov; this.cam.updateProjectionMatrix();
    this.r.toneMappingExposure = k.expo ?? 1; this.bloom.strength = k.brilho ?? 0.55; this.nevoa.color.set(k.neblina ?? '#060816'); (this.cena.background as THREE.Color).set(k.neblina ?? '#060816'); this.nevoa.density = k.dens ?? 0.02; this.cena.environmentIntensity = k.env ?? 0.12; this.lente.uniforms.t.value = t % 60; this.lente.uniforms.glitch.value = k.glitch ?? 0; this.lente.uniforms.cinza.value = k.cinza ?? 0; this.comp.render(0);
  }
}
