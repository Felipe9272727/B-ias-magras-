// Junta formas simples numa malha só. Cada vértice leva a cor, um número de peça (o traço preto nasce onde o número muda) e o padrão da superfície.
import * as THREE from 'three';
export type V3 = [number, number, number];
export type Peso = [number, number][];
export const PAD = {liso: 0, tabua: 1, tijolo: 2, listra: 3, telha: 4, pedra: 5, piso: 6, luz: 9};
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const suave = (x: number) => { const k = clamp(x); return k * k * (3 - 2 * k); };
export const rampa = (t: number, a: number, b: number) => suave((t - a) / (b - a));
export const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
let proxima = 1; export const novaPeca = () => proxima++;
export class Obra {
  p: number[] = []; n: number[] = []; c: number[] = []; i: number[] = []; d: number[] = []; si: number[] = []; sw: number[] = []; idx: number[] = [];
  constructor(public osso: boolean = false) {}
  poe(g: THREE.BufferGeometry, cor: string, o: {m?: THREE.Matrix4; id?: number; pad?: number; peso?: (v: THREE.Vector3) => Peso} = {}) {
    const P = g.getAttribute('position'), N = g.getAttribute('normal'), b = this.p.length / 3; const m = o.m ?? new THREE.Matrix4(), nm = new THREE.Matrix3().getNormalMatrix(m), v = new THREE.Vector3(), q = new THREE.Vector3(); const c = new THREE.Color(cor), id = o.id ?? novaPeca();
    for (let k = 0; k < P.count; k++) { v.fromBufferAttribute(P, k).applyMatrix4(m); q.fromBufferAttribute(N, k).applyMatrix3(nm).normalize(); this.p.push(v.x, v.y, v.z); this.n.push(q.x, q.y, q.z); this.c.push(c.r, c.g, c.b); this.i.push(id); this.d.push(o.pad ?? 0);
      if (this.osso) { const w = o.peso!(v); for (let j = 0; j < 4; j++) { this.si.push(w[j]?.[0] ?? 0); this.sw.push(w[j]?.[1] ?? 0); } } }
    const I = g.index; const vira = m.determinant() < 0; const n = I ? I.count : P.count; for (let k = 0; k < n; k += 3) { const a = I ? I.getX(k) : k, e = I ? I.getX(k + 1) : k + 1, f = I ? I.getX(k + 2) : k + 2; if (vira) this.idx.push(b + a, b + f, b + e); else this.idx.push(b + a, b + e, b + f); }
    return this;
  }
  caixa(a: V3, b: V3, cor: string, o: {id?: number; pad?: number; m?: THREE.Matrix4} = {}) {
    const g = new THREE.BoxGeometry(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1]), Math.abs(b[2] - a[2])); const m = new THREE.Matrix4().makeTranslation((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); return this.poe(g, cor, {...o, m: o.m ? o.m.clone().multiply(m) : m});
  }
  cil(p: V3, r0: number, r1: number, h: number, cor: string, o: {id?: number; pad?: number; rot?: V3; seg?: number; m?: THREE.Matrix4} = {}) { const m = matriz(p, o.rot); return this.poe(new THREE.CylinderGeometry(r1, r0, h, o.seg ?? 18), cor, {...o, m: o.m ? o.m.clone().multiply(m) : m}); }
  bola(p: V3, s: V3, cor: string, o: {id?: number; pad?: number; rot?: V3; m?: THREE.Matrix4} = {}) { const m = matriz(p, o.rot, s); return this.poe(new THREE.SphereGeometry(1, 20, 14), cor, {...o, m: o.m ? o.m.clone().multiply(m) : m}); }
  geo() {
    const g = new THREE.BufferGeometry(); const f = (n: string, a: number[], k: number) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); f('position', this.p, 3); f('normal', this.n, 3); f('cor', this.c, 3); f('peca', this.i, 1); f('pad', this.d, 1);
    if (this.osso) { g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(this.si, 4)); f('skinWeight', this.sw, 4); } g.setIndex(this.p.length / 3 > 65535 ? new THREE.Uint32BufferAttribute(this.idx, 1) : new THREE.Uint16BufferAttribute(this.idx, 1)); return g;
  }
}
export const matriz = (p: V3 = [0, 0, 0], r: V3 = [0, 0, 0], s: V3 = [1, 1, 1]) => new THREE.Matrix4().compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), new THREE.Vector3(...s));
/** pele esticada por anéis: cada anel tem centro, dois eixos e dois raios */
export type Anel = {c: THREE.Vector3; u: THREE.Vector3; v: THREE.Vector3; ru: number; rv: number};
export const lofte = (A: Anel[], lados = 18, tampas = true) => {
  const p: number[] = [], ix: number[] = []; for (const a of A) for (let i = 0; i < lados; i++) { const w = (i / lados) * Math.PI * 2, x = Math.cos(w) * a.ru, y = Math.sin(w) * a.rv; p.push(a.c.x + a.u.x * x + a.v.x * y, a.c.y + a.u.y * x + a.v.y * y, a.c.z + a.u.z * x + a.v.z * y); }
  for (let k = 0; k < A.length - 1; k++) for (let i = 0; i < lados; i++) { const a = k * lados + i, b = k * lados + ((i + 1) % lados), c = a + lados, d = b + lados; ix.push(a, b, c, b, d, c); }
  if (tampas) for (const [k, s] of [[0, 1], [A.length - 1, 0]]) { const o = p.length / 3; p.push(A[k].c.x, A[k].c.y, A[k].c.z); for (let i = 0; i < lados; i++) { const a = k * lados + i, b = k * lados + ((i + 1) % lados); if (s) ix.push(o, b, a); else ix.push(o, a, b); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); return g;
};
