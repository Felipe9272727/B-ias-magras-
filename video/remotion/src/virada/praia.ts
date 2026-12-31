// A praia da virada: junta mar, areia e festa, e diz onde cada um senta e onde cada um boia.
import * as THREE from 'three';
import {Areia} from './areia';
import {banquete, boia, isopor, mesa, som} from './coisas';
import {clamp, lerp, mat, suave, Vec} from './massa';
import {Mar} from './mar';
export const RODA = {x: 0, z: 0.35, r: 2.0};
/** linha onde a areia encontra a água; o mar vai daqui para trás (z menor) */
export const MAR = {z: -3.6, fundo: -5.2};
export const naRoda = (i: number, n: number): {p: Vec; giro: number} => { const ab = n <= 1 ? 0 : Math.min(1.2, 0.26 * (n - 1) * (n < 4 ? 1.25 : 1)); const a = n <= 1 ? 0 : lerp(-ab, ab, i / (n - 1)); return {p: [RODA.x + Math.sin(a) * RODA.r * 1.12, 0, RODA.z - Math.cos(a) * RODA.r * 0.75], giro: -a * 0.62}; };
/** lugar de cada expulso, com água na cintura, na ordem em que sai */
export const noMar = (i: number): {p: Vec; giro: number} => ({p: [[-2.55, 1.7, -0.6, 0.6, 2.75][i % 5], -0.45, [-5.3, -5.5, -5.9, -5.1, -4.9][i % 5]], giro: [0.25, -0.25, 0.05, -0.1, -0.3][i % 5]});
/** está dentro do mar? (com água na cintura) */
export const naAguaEm = (x: number, y: number, z: number) => y > -2 && y < -0.1 && z < MAR.z - 0.4 && Math.abs(x) < 9;
/** a onda atrevida: uma língua de água com borda de espuma que sobe a areia até a roda e volta levando alguém */
const N = 40, Lingua = () => {
  const g = new THREE.Group(), geo = new THREE.PlaneGeometry(1, 1, N, 14), p0 = (geo.attributes.position as THREE.BufferAttribute).array.slice() as unknown as Float32Array; const agua = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({color: '#1fa3b5', roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.08, transparent: true, opacity: 0.8, vertexColors: true, depthWrite: false, emissive: '#0b5a70', emissiveIntensity: 0.5})); agua.receiveShadow = true; agua.castShadow = false;
  const NB = 900, cv = new Float32Array(p0.length / 3 * 4); for (let i = 0; i < cv.length / 4; i++) { const u = Math.abs(p0[i * 3] * 2), v = p0[i * 3 + 1] + 0.5; cv.set([1, 1, 1, clamp((1 - u) / 0.22) * (0.55 + 0.45 * v)], i * 4); } geo.setAttribute('color', new THREE.BufferAttribute(cv, 4)); const esp = mat('#f4f7ff', {rug: 0.6}), bolhas = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 9), esp, NB); bolhas.frustumCulled = false; g.add(agua, bolhas); const o = new THREE.Object3D(); g.visible = false;
  const borda = (u: number, x: number, k: number) => lerp(MAR.z - 0.6, 1.5, k) - Math.pow(Math.abs(u), 2.2) * 2.0 * k + (Math.sin(u * 3.7 + x * 2 + 0.6) * 0.2 + Math.sin(u * 8.3 + x) * 0.12 + Math.sin(u * 19) * 0.045) * k;
  return {g, aplica: (t: number, L?: {t: number; x: number; dur: number}) => {
    const s = L ? t - L.t : -9; g.visible = !!L && s > -1.1 && s < (L?.dur ?? 0) * 0.75; if (!L || !g.visible) return; const k = s < 0.25 ? suave(clamp((s + 1.1) / 1.35)) : 1 - suave(clamp((s - 0.25) / (L.dur * 0.75 - 0.25))); const larg = 2.7; const P = geo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < P.count; i++) { const u = p0[i * 3] * 2, v = p0[i * 3 + 1] + 0.5; const z1 = borda(u, L.x, k), z0 = MAR.z - 1.0, z = lerp(z1, z0, v); P.setXYZ(i, L.x + u * larg, 0.035 + 0.055 * Math.sin(v * 3.1416) + 0.02 * Math.sin(u * 7 + v * 9 + t * 3) - (v > 0.96 ? 0.06 : 0) - (Math.abs(u) > 0.97 ? 0.05 : 0), z); } P.needsUpdate = true; geo.computeVertexNormals();
    for (let i = 0; i < NB; i++) { const u = ((i * 0.61803) % 1) * 1.8 - 0.9, r = (i * 0.37) % 1, fio = i % 4 === 3 || i % 4 === 1, z = borda(u, L.x, k) - (fio ? (i % 4 === 1 ? 1.05 : 0.5) + 0.16 * Math.sin(u * 13 + i % 4) + 0.1 * Math.sin(u * 29) : 0) - r * r * (fio ? 0.16 : 0.3); o.position.set(L.x + u * larg, 0.045 + r * 0.02, z); o.scale.setScalar((fio ? 0.55 : 1) * (0.016 + ((i * 0.77) % 1) * 0.03) * (1 - r * 0.5)); o.scale.y *= 0.55; o.updateMatrix(); bolhas.setMatrixAt(i, o.matrix); } bolhas.instanceMatrix.needsUpdate = true;
  }};
};
/** a mesa da ceia fica ao lado da roda, nunca na frente dos rostos */
export const MESA: Vec = [-3.15, 0, -0.75];
export class Cenario {
  g = new THREE.Group(); mar = new Mar(); areia = new Areia(); onda = Lingua();
  constructor() {
    this.g.add(this.mar.g, this.areia.g, this.onda.g); const poe = (o: THREE.Object3D, p: Vec, giro = 0, esc = 1) => { o.position.set(...p); o.rotation.y = giro; o.scale.setScalar(esc); this.g.add(o); }; const alt = (o: THREE.Object3D) => new THREE.Box3().setFromObject(o).max.y;
    const m = mesa(), b = banquete(); const h = alt(m); const bb = new THREE.Box3().setFromObject(b); poe(m, MESA); poe(b, [MESA[0], MESA[1] + (bb.min.y > 0.2 ? 0 : h), MESA[2]]); poe(isopor(), [2.95, 0, -0.5], -0.5); poe(som(), [3.55, 0, -1.5], -0.45, 1.15); const bo = boia(); poe(bo, [4.1, 0, 0.3], 0.4);
  }
  aplica(t: number, e: {hora: number; festa: number; clarao?: number; cor?: string; levas?: {t: number; x: number; dur: number}[]}) { this.mar.aplica(t, {hora: e.hora, clarao: e.clarao ?? 0, cor: e.cor ?? '#ffd27a'}); this.areia.aplica(t, {hora: e.hora}); this.onda.aplica(t, e.levas?.find((l) => t > l.t - 1.1 && t < l.t + l.dur)); }
}
