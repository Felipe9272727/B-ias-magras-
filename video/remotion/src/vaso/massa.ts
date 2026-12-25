// Oficina de A CEIA: materiais e formas de "massinha" usados nos atores, no cachorro, no Papai Noel e nos objetos de cena.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export type Vec = [number, number, number];
export const v3 = (a: Vec) => new THREE.Vector3(...a);
export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const suave = (k: number) => { const x = clamp(k); return x * x * x * (x * (x * 6 - 15) + 10); };
export const rnd = (s: number) => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// grão fino que se repete: dá a digital da massinha e quebra o brilho de plástico
let _grao: THREE.DataTexture | null = null;
const ruido = (n: number, cel: number, s0: number) => {
  const g = Array.from({length: cel * cel}, (_, i) => rnd(i * 1.7 + s0));
  const at = (x: number, y: number) => g[((y % cel) + cel) % cel * cel + (((x % cel) + cel) % cel)];
  return (x: number, y: number) => {
    const fx = (x / n) * cel, fy = (y / n) * cel; const ix = Math.floor(fx), iy = Math.floor(fy);
    const u = fx - ix, w = fy - iy; const su = u * u * (3 - 2 * u), sw = w * w * (3 - 2 * w);
    return lerp(lerp(at(ix, iy), at(ix + 1, iy), su), lerp(at(ix, iy + 1), at(ix + 1, iy + 1), su), sw);
  };
};
export const grao = () => {
  if (_grao) return _grao;
  const n = 256; const d = new Uint8Array(n * n * 4);
  const a = ruido(n, 9, 3), b = ruido(n, 26, 11), c = ruido(n, 90, 29);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const h = a(x, y) * 0.45 + b(x, y) * 0.33 + c(x, y) * 0.22; const i = (y * n + x) * 4;
    d[i] = d[i + 1] = d[i + 2] = Math.round(h * 255); d[i + 3] = 255;
  }
  _grao = new THREE.DataTexture(d, n, n, THREE.RGBAFormat);
  _grao.wrapS = _grao.wrapT = THREE.RepeatWrapping; _grao.repeat.set(2, 2);
  _grao.magFilter = THREE.LinearFilter; _grao.minFilter = THREE.LinearMipmapLinearFilter; _grao.generateMipmaps = true; _grao.needsUpdate = true;
  return _grao;
};

type OpMat = {rug?: number; metal?: number; relevo?: number; pano?: number; verniz?: number; brilha?: string; brilho?: number; chapado?: boolean; dupla?: boolean; op?: number; mapa?: THREE.Texture};
const cacheMat = new Map<string, THREE.MeshStandardMaterial>();
// ambiente (reflexos) só em quem brilha: no resto a luz do céu resolve por uma fração do custo
let AMB: THREE.Texture | null = null; export const LUSTROSOS: THREE.MeshStandardMaterial[] = []; export const definirAmbiente = (t: THREE.Texture) => { AMB = t; };
export const forcaAmbiente = (k: number) => { for (const m of LUSTROSOS) m.envMapIntensity = k * (m.userData.k as number); };
export const mat = (cor: string, o: OpMat = {}) => {
  const k = o.mapa ? '' : cor + JSON.stringify(o);
  const tem = k && cacheMat.get(k); if (tem) return tem;
  const vz = o.verniz ?? 0, fisico = vz >= 0.6 || o.op !== undefined; const rug = (o.rug ?? 0.62) * (fisico ? 1 : 1 - vz * 0.5);
  const base = {color: cor, roughness: rug, metalness: o.metal ?? 0, bumpMap: o.relevo === 0 ? null : grao(), bumpScale: o.relevo ?? 1.1, flatShading: !!o.chapado, side: o.dupla ? THREE.DoubleSide : THREE.FrontSide, map: o.mapa ?? null};
  const m = fisico ? new THREE.MeshPhysicalMaterial({...base, clearcoat: vz, clearcoatRoughness: 0.18}) : new THREE.MeshStandardMaterial(base);
  if (o.pano) { // contorno aveludado de feltro: um fresnel barato no lugar do sheen
    const p = o.pano.toFixed(2); m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `float felpa = pow(1.0 - saturate(dot(normalize(vViewPosition), normal)), 2.6); outgoingLight += (reflectedLight.directDiffuse + reflectedLight.indirectDiffuse) * felpa * ${p};\n#include <opaque_fragment>`); }; m.customProgramCacheKey = () => 'pano' + p;
  }
  if (o.brilha) { m.emissive = new THREE.Color(o.brilha); m.emissiveIntensity = o.brilho ?? 1; }
  if (o.op !== undefined) { m.transparent = true; m.opacity = o.op; }
  if (AMB && (fisico || rug < 0.42 || (o.metal ?? 0) > 0.2)) { m.envMap = AMB; m.userData.k = 1; LUSTROSOS.push(m); }
  if (k) cacheMat.set(k, m);
  return m;
};

const pronta = (g: THREE.BufferGeometry, m: THREE.Material, p: Vec = [0, 0, 0], r: Vec = [0, 0, 0], s: Vec = [1, 1, 1]) => {
  const x = new THREE.Mesh(g, m); x.position.set(...p); x.rotation.set(...r); x.scale.set(...s); x.castShadow = x.receiveShadow = true; return x;
};
export const malha = pronta;
const segs = (r: number) => (r < 0.008 ? 6 : r < 0.016 ? 8 : r < 0.03 ? 12 : r < 0.06 ? 16 : r < 0.12 ? 24 : 36);
export const esf = (r: number, m: THREE.Material, p: Vec = [0, 0, 0], s: Vec = [1, 1, 1], rot: Vec = [0, 0, 0], seg = segs(r)) => { const n = Math.min(seg, segs(r) + 4); return pronta(new THREE.SphereGeometry(r, n, Math.max(5, Math.round(n * 0.7))), m, p, rot, s); };
export const cil = (r0: number, r1: number, h: number, m: THREE.Material, p: Vec = [0, 0, 0], rot: Vec = [0, 0, 0], seg = segs(Math.max(r0, r1)) + 4) => pronta(new THREE.CylinderGeometry(r0, r1, h, seg), m, p, rot);
export const toro = (R: number, r: number, m: THREE.Material, p: Vec = [0, 0, 0], rot: Vec = [0, 0, 0], arco = Math.PI * 2) => pronta(new THREE.TorusGeometry(R, r, r < 0.01 ? 6 : r < 0.03 ? 9 : 14, Math.round(Math.min(48, 14 + R * 170)), arco), m, p, rot);
export const caps = (r: number, h: number, m: THREE.Material, p: Vec = [0, 0, 0], rot: Vec = [0, 0, 0], s: Vec = [1, 1, 1]) => pronta(new THREE.CapsuleGeometry(r, h, r < 0.012 ? 2 : r < 0.03 ? 4 : 7, segs(r)), m, p, rot, s);
export const torno = (pts: [number, number][], m: THREE.Material, p: Vec = [0, 0, 0], rot: Vec = [0, 0, 0], s: Vec = [1, 1, 1], seg = 44) =>
  pronta(new THREE.LatheGeometry(new THREE.SplineCurve(pts.map(([x, y]) => new THREE.Vector2(x, y))).getPoints(pts.length * 5), seg), m, p, rot, s);
/** caixa com cantos macios (extrusão com chanfro) */
export const caixa = (w: number, h: number, d: number, m: THREE.Material, p: Vec = [0, 0, 0], rot: Vec = [0, 0, 0], raio = 0.02) => {
  const r = Math.min(raio, w / 2.01, h / 2.01, d / 2.01); const a = w / 2 - r, b = h / 2 - r;
  const f = new THREE.Shape(); f.moveTo(-a, -b); f.lineTo(a, -b); f.lineTo(a, b); f.lineTo(-a, b); f.closePath();
  const g = new THREE.ExtrudeGeometry(f, {depth: d - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelSegments: r < 0.012 ? 1 : r < 0.025 ? 2 : 4, steps: 1}); g.translate(0, 0, -(d / 2 - r));
  return pronta(g, m, p, rot);
};
/** almofada: caixa toda arredondada, com sombra lisa */
export const fofo = (w: number, h: number, d: number, m: THREE.Material, p: Vec = [0, 0, 0], rot: Vec = [0, 0, 0], raio = 0.06) => pronta(new RoundedBoxGeometry(w, h, d, 6, Math.min(raio, w / 2.01, h / 2.01, d / 2.01)), m, p, rot);
/** forma chata com chanfro (estrela, orelha, folha...) */
export const recorte = (pts: [number, number][], prof: number, m: THREE.Material, p: Vec = [0, 0, 0], rot: Vec = [0, 0, 0], s: Vec = [1, 1, 1], curva = false) => {
  const f = new THREE.Shape(); if (curva) f.setFromPoints(new THREE.SplineCurve([...pts, pts[0]].map(([x, y]) => new THREE.Vector2(x, y))).getPoints(pts.length * 8)); else { f.setFromPoints(pts.map(([x, y]) => new THREE.Vector2(x, y))); }
  const g = new THREE.ExtrudeGeometry(f, {depth: prof, bevelEnabled: true, bevelThickness: prof * 0.5, bevelSize: prof * 0.5, bevelSegments: 3, curveSegments: 16}); g.translate(0, 0, -prof / 2);
  return pronta(g, m, p, rot, s);
};
export const estrela = (r: number, prof: number, m: THREE.Material, p: Vec = [0, 0, 0], rot: Vec = [0, 0, 0], n = 5) =>
  recorte(Array.from({length: n * 2}, (_, i) => { const a = (i / (n * 2)) * Math.PI * 2 + Math.PI / 2; const q = i % 2 ? r * 0.45 : r; return [Math.cos(a) * q, Math.sin(a) * q] as [number, number]; }), prof, m, p, rot);

/** tubo que engrossa e afina ao longo de uma curva (rabo, chifre da lua, pena, chapéu...) */
export const tuboCurvo = (pts: Vec[], raios: number[], m: THREE.Material, n = 40, lados = 16) => {
  const c = new THREE.CatmullRomCurve3(pts.map(v3)); const fr = c.computeFrenetFrames(n, false);
  const pos: number[] = [], nor: number[] = [], uv: number[] = [], idx: number[] = [];
  const raio = (u: number) => { const x = u * (raios.length - 1); const i = Math.min(raios.length - 2, Math.floor(x)); const f = x - i, A = raios[i], B = raios[i + 1], z = raios[i - 1] ?? A, w = raios[i + 2] ?? B; /* raio em curva: sem quina no meio da mecha */ return Math.max(Math.min(A, B) * 0.9, 0.5 * (2 * A + (B - z) * f + (2 * z - 5 * A + 4 * B - w) * f * f + (3 * A - z - 3 * B + w) * f * f * f)); };
  for (let i = 0; i <= n; i++) {
    const u = i / n; const P = c.getPointAt(u); const r = raio(u);
    for (let j = 0; j <= lados; j++) {
      const a = (j / lados) * Math.PI * 2; const d = fr.normals[i].clone().multiplyScalar(Math.cos(a)).addScaledVector(fr.binormals[i], Math.sin(a));
      pos.push(P.x + d.x * r, P.y + d.y * r, P.z + d.z * r); nor.push(d.x, d.y, d.z); uv.push(j / lados, u * 3);
      if (i < n && j < lados) { const q = i * (lados + 1) + j; idx.push(q, q + 1, q + lados + 1, q + 1, q + lados + 2, q + lados + 1); }
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  const x = pronta(g, m); x.add(esf(raios[0], m, pts[0], [1, 1, 1], [0, 0, 0], 18)); x.add(esf(raios[raios.length - 1], m, pts[pts.length - 1], [1, 1, 1], [0, 0, 0], 18)); return x;
};

/** braço/perna de massinha: curva entre dois pontos refeita a cada quadro */
export class Membro {
  mesh: THREE.Mesh; private N = 14; private M = 12; private pos: THREE.BufferAttribute; private nor: THREE.BufferAttribute;
  constructor(m: THREE.Material) {
    const {N, M} = this; const g = new THREE.BufferGeometry(); const idx: number[] = []; const uv: number[] = [];
    for (let i = 0; i <= N; i++) for (let j = 0; j <= M; j++) { uv.push(j / M, (i / N) * 1.5); if (i < N && j < M) { const q = i * (M + 1) + j; idx.push(q, q + M + 1, q + 1, q + 1, q + M + 1, q + M + 2); } }
    this.pos = new THREE.BufferAttribute(new Float32Array((N + 1) * (M + 1) * 3), 3); this.nor = new THREE.BufferAttribute(new Float32Array((N + 1) * (M + 1) * 3), 3);
    g.setAttribute('position', this.pos); g.setAttribute('normal', this.nor); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
    this.mesh = pronta(g, m); this.mesh.frustumCulled = false;
  }
  /** ombro, cotovelo e mão: dois trechos retos com a dobra arredondada; o eixo da dobra vem de fora, então o braço nunca torce */
  dobra(a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, eixo: THREE.Vector3, r0: number, r1: number, r2: number) {
    const {N, M} = this; const P = new THREE.Vector3(), T = new THREE.Vector3(), Q = new THREE.Vector3(), d = new THREE.Vector3(); const u1 = new THREE.Vector3().subVectors(b, a), u2 = new THREE.Vector3().subVectors(c, b); const l1 = u1.length() || 1e-6, l2 = u2.length() || 1e-6; u1.divideScalar(l1); u2.divideScalar(l2);
    const f = Math.min(l1, l2) * 0.72; const p1 = b.clone().addScaledVector(u1, -f), p2 = b.clone().addScaledVector(u2, f);
    for (let i = 0; i <= N; i++) {
      const u = i / N; if (u < 0.25) { P.lerpVectors(a, p1, u / 0.25); T.copy(u1); } else if (u > 0.75) { P.lerpVectors(p2, c, (u - 0.75) / 0.25); T.copy(u2); } else { const k = (u - 0.25) / 0.5, w = 1 - k; P.set(0, 0, 0).addScaledVector(p1, w * w).addScaledVector(b, 2 * w * k).addScaledVector(p2, k * k); T.set(0, 0, 0).addScaledVector(u1, w).addScaledVector(u2, k).normalize(); }
      Q.crossVectors(eixo, T).normalize(); const r = u < 0.5 ? lerp(r0, r1, u * 2) : lerp(r1, r2, u * 2 - 1);
      for (let j = 0; j <= M; j++) { const g = (j / M) * Math.PI * 2; d.set(0, 0, 0).addScaledVector(eixo, Math.cos(g)).addScaledVector(Q, Math.sin(g)); const k = i * (M + 1) + j; this.pos.setXYZ(k, P.x + d.x * r, P.y + d.y * r, P.z + d.z * r); this.nor.setXYZ(k, d.x, d.y, d.z); }
    }
    this.pos.needsUpdate = this.nor.needsUpdate = true;
  }
  set(a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, r0: number, r1: number) {
    const {N, M} = this; const P = new THREE.Vector3(), T = new THREE.Vector3(), B = new THREE.Vector3(), Q = new THREE.Vector3(), ref = new THREE.Vector3(), d = new THREE.Vector3();
    ref.crossVectors(new THREE.Vector3().subVectors(b, a), new THREE.Vector3().subVectors(c, b)); if (ref.lengthSq() < 1e-8) ref.set(0.01, 0.02, 1); ref.normalize();
    for (let i = 0; i <= N; i++) {
      const u = i / N, w = 1 - u;
      P.set(0, 0, 0).addScaledVector(a, w * w).addScaledVector(b, 2 * w * u).addScaledVector(c, u * u);
      T.set(0, 0, 0).addScaledVector(a, -2 * w).addScaledVector(b, 2 * w - 2 * u).addScaledVector(c, 2 * u).normalize();
      Q.crossVectors(T, ref).normalize(); B.crossVectors(Q, T).normalize(); const r = lerp(r0, r1, u);
      for (let j = 0; j <= M; j++) { const g = (j / M) * Math.PI * 2; d.set(0, 0, 0).addScaledVector(Q, Math.cos(g)).addScaledVector(B, Math.sin(g)); const k = i * (M + 1) + j; this.pos.setXYZ(k, P.x + d.x * r, P.y + d.y * r, P.z + d.z * r); this.nor.setXYZ(k, d.x, d.y, d.z); }
    }
    this.pos.needsUpdate = this.nor.needsUpdate = true;
  }
}

export const grupo = (...f: THREE.Object3D[]) => { const g = new THREE.Group(); if (f.length) g.add(...f); return g; };
export const noLugar = <T extends THREE.Object3D>(g: T, p: Vec, r: Vec = [0, 0, 0], s: number | Vec = 1) => { g.position.set(...p); g.rotation.set(...r); if (typeof s === 'number') g.scale.setScalar(s); else g.scale.set(...s); return g; };

/** funde tudo que é parado num punhado de malhas (uma por material): menos chamadas de desenho */
export const funde = (raiz: THREE.Object3D) => {
  raiz.updateMatrixWorld(true); const inv = raiz.matrixWorld.clone().invert(); const m2 = new Map<string, {m: THREE.Material; g: THREE.BufferGeometry[]; s: boolean}>();
  raiz.traverse((o) => { const x = o as THREE.Mesh; if (!x.isMesh) return; const m = x.material as THREE.Material; if (x.castShadow) { x.geometry.computeBoundingSphere(); if (x.geometry.boundingSphere!.radius * Math.max(x.scale.x, x.scale.y, x.scale.z) < 0.032 || m.transparent) x.castShadow = false; } let g = x.geometry.clone() as THREE.BufferGeometry; if (g.index) g = g.toNonIndexed(); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k); if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); g.applyMatrix4(inv.clone().multiply(x.matrixWorld)); const k = m.uuid + x.castShadow; const e = m2.get(k) ?? {m, g: [], s: x.castShadow}; e.g.push(g); m2.set(k, e); });
  const r = new THREE.Group(); for (const e of m2.values()) { const x = malha(mergeGeometries(e.g)!, e.m); x.castShadow = e.s; if (!e.m.transparent) x.renderOrder = 1; r.add(x); } return r;
};
