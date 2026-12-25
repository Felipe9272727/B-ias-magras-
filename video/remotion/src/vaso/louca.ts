// A louça da bisavó: o vaso inteiro, a quebra em pedaços de verdade (com a pintura) e o mesmo quebra-cabeça colado torto.
import * as THREE from 'three';
import {cil, esf, funde, grupo, lerp, malha, mat, noLugar, rnd, toro, tuboCurvo, Vec} from './massa';
export const texto2d = (w: number, h: number, f: (x: CanvasRenderingContext2D) => void) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
// contorno do vaso em pé: [raio, altura]
const VASO: [number, number][] = [[0.105, 0], [0.112, 0.022], [0.1, 0.045], [0.135, 0.12], [0.182, 0.21], [0.188, 0.285], [0.15, 0.37], [0.085, 0.44], [0.073, 0.49], [0.098, 0.535], [0.118, 0.55]];
const _v = new THREE.SplineCurve(VASO.map(([r, y]) => new THREE.Vector2(r, y))).getSpacedPoints(90);
const raioV = (y: number) => { let m = _v[0]; for (const q of _v) if (Math.abs(q.y - y) < Math.abs(m.y - y)) m = q; return m.x; };
const azulejo = () => { const t = texto2d(2048, 1024, (x) => {
  const A = '#1f4fae', C = '#6f9fe6'; x.fillStyle = '#f2f6fc'; x.fillRect(0, 0, 2048, 1024); x.lineCap = 'round'; const faixa = (y: number, h: number, c: string) => { x.fillStyle = c; x.fillRect(0, y, 2048, h); };
  faixa(0, 74, A); faixa(92, 14, C); faixa(918, 106, A); faixa(890, 14, C); faixa(250, 10, C); faixa(764, 10, C); x.fillStyle = '#f2f6fc'; for (let i = 0; i < 32; i++) { x.beginPath(); x.arc(i * 64 + 32, 38, 15, 0, 7); x.arc(i * 64 + 32, 970, 17, 0, 7); x.fill(); }
  for (let i = 0; i < 16; i++) { x.strokeStyle = A; x.lineWidth = 16; x.beginPath(); x.arc(i * 128 + 64, 246, 56, Math.PI, 0); x.stroke(); x.beginPath(); x.arc(i * 128 + 64, 778, 56, 0, Math.PI); x.stroke(); x.fillStyle = C; x.beginPath(); x.arc(i * 128 + 64, 220, 15, 0, 7); x.arc(i * 128 + 64, 804, 15, 0, 7); x.fill(); }
  const flor = (cx: number, cy: number, k: number) => { x.save(); x.translate(cx, cy); x.scale(k, k); for (let q = 0; q < 8; q++) { const a = (q / 8) * Math.PI * 2; x.fillStyle = q % 2 ? C : A; x.beginPath(); x.ellipse(Math.cos(a) * 62, Math.sin(a) * 62, 48, 25, a, 0, 7); x.fill(); } x.fillStyle = '#f7d060'; x.beginPath(); x.arc(0, 0, 31, 0, 7); x.fill(); x.restore(); };
  for (const cx of [330, 700, 1348, 1718]) { flor(cx, 512, 0.95); for (const s of [1, -1]) for (const v of [1, -1]) { x.fillStyle = v > 0 ? C : A; x.beginPath(); x.ellipse(cx + s * 88, 512 + v * 148, 44, 18, s * v * 0.7, 0, 7); x.fill(); } } flor(20, 512, 0.95); flor(2068, 512, 0.95);
  // retrato da bisavó num medalhão: de cabeça para baixo, todo mundo entende na hora
  const O = (px: number, py: number, rx: number, ry: number, c: string, g = 0) => { x.beginPath(); x.ellipse(px, py, rx, ry, 0, 0, 7); if (g) { x.strokeStyle = c; x.lineWidth = g; x.stroke(); } else { x.fillStyle = c; x.fill(); } }; const cx = 1024, cy = 506;
  O(cx, cy, 206, 226, A); O(cx, cy, 188, 208, '#f7d060'); O(cx, cy, 176, 196, '#d5e5fb'); x.save(); x.beginPath(); x.ellipse(cx, cy, 176, 196, 0, 0, 7); x.clip();
  O(cx, cy + 210, 150, 110, A); for (let q = -4; q <= 4; q++) O(cx + q * 23, cy + 122 - q * q * 1.6, 12, 12, '#ffffff'); O(cx, cy - 138, 52, 40, '#4f74b8'); for (const s of [1, -1]) { x.fillStyle = '#7a9dd6'; x.beginPath(); x.moveTo(cx + s * 40, cy - 78); x.lineTo(cx + s * 104, cy - 138); x.lineTo(cx + s * 114, cy - 28); x.fill(); x.fillStyle = '#f5b7c4'; x.beginPath(); x.moveTo(cx + s * 66, cy - 76); x.lineTo(cx + s * 97, cy - 112); x.lineTo(cx + s * 102, cy - 48); x.fill(); }
  O(cx, cy + 8, 122, 104, '#8fb0e2'); x.fillStyle = '#4f74b8'; x.beginPath(); x.ellipse(cx, cy - 66, 92, 36, 0, Math.PI, 0); x.fill(); O(cx, cy + 50, 62, 42, '#ffffff'); O(cx, cy + 24, 16, 11, '#e26a86'); for (const s of [1, -1]) { O(cx + s * 52, cy - 10, 15, 20, '#1b2a55'); O(cx + s * 47, cy - 18, 5, 6, '#ffffff'); O(cx + s * 52, cy - 10, 37, 35, A, 9); O(cx + s * 90, cy + 40, 19, 12, '#f5a9b8'); } x.strokeStyle = A; x.lineWidth = 9; x.beginPath(); x.moveTo(cx - 17, cy - 12); x.lineTo(cx + 17, cy - 12); x.stroke(); x.strokeStyle = '#1b2a55'; x.lineWidth = 7; x.beginPath(); x.arc(cx, cy + 40, 27, 0.35, Math.PI - 0.35); x.stroke(); x.restore();
}); t.wrapS = THREE.RepeatWrapping; t.offset.x = 0.5; return t; };
let _louca: THREE.Material | null = null; const LOUCA = () => (_louca ??= mat('#ffffff', {mapa: azulejo(), rug: 0.34, verniz: 0.45, relevo: 0.25, dupla: true}));
const COLA = () => mat('#fffdf4', {rug: 0.22, verniz: 0.7, relevo: 0.4});
/** ponto na louça */
const noVaso = (a: number, y: number, f = 0): Vec => [Math.sin(a) * (raioV(y) + f), y, Math.cos(a) * (raioV(y) + f)];
const AZUL = () => mat('#1f4fae', {rug: 0.2, verniz: 0.8, relevo: 0.2});
export const alca = () => tuboCurvo([[0.0, 0.0, 0], [0.075, 0.03, 0], [0.098, -0.05, 0], [0.06, -0.125, 0], [0.02, -0.15, 0]], [0.019, 0.022, 0.021, 0.02, 0.022], AZUL(), 34, 12);
export const corpoVaso = () => grupo(malha(new THREE.LatheGeometry(_v, 72), LOUCA()), cil(0.1, 0.1, 0.01, mat('#dfe7f4', {rug: 0.4}), [0, 0.012, 0]), toro(0.117, 0.012, AZUL(), [0, 0.55, 0], [Math.PI / 2, 0, 0]));
/** a superfície do vaso como folha: a = volta, w = altura ao longo do perfil (0 no pé, 1 na boca) */
const COMP = _v.slice(1).reduce((s, q, i) => s + q.distanceTo(_v[i]), 0), RM = 0.15; type Folha = {p: THREE.Vector3; n: THREE.Vector3; u: number; v: number};
const folha = (a0: number, w0: number, f = 0): Folha => {
  // a mesma ondulação para todos os pedaços: a borda sai quebrada e ainda assim encaixa na vizinha
  const k = Math.min(1, w0 * 9, (1 - w0) * 9), a = a0 + k * 0.05 * (Math.sin(w0 * 47 + a0 * 3) + 0.7 * Math.sin(w0 * 91 - a0 * 7)), w = w0 + k * 0.011 * (Math.sin(a0 * 19 + w0 * 11) + 0.8 * Math.sin(a0 * 37));
  const x = Math.max(0, Math.min(1, w)) * (_v.length - 1), i = Math.min(_v.length - 2, Math.floor(x)), A = _v[i], B = _v[i + 1], r = lerp(A.x, B.x, x - i), y = lerp(A.y, B.y, x - i); const i0 = Math.max(0, i - 1), i1 = Math.min(_v.length - 1, i + 2), dr = _v[i1].x - _v[i0].x, dy = _v[i1].y - _v[i0].y, h = Math.hypot(dr, dy) || 1;
  const n = new THREE.Vector3(Math.sin(a) * (dy / h), -dr / h, Math.cos(a) * (dy / h)); return {p: new THREE.Vector3(Math.sin(a) * r, y, Math.cos(a) * r).addScaledVector(n, f), n, u: a / (Math.PI * 2), v: w};
};
// centro de cada pedaço; o de índice FALTA é o caco que a caçula escondeu
const SEM: [number, number][] = [[-0.3, 0.63], [0.46, 0.36], [0.3, 0.83], [1.0, 0.6], [-0.22, 0.2], [0.98, 0.24], [-1.12, 0.38], [-1.22, 0.74], [1.3, 0.9], [-0.55, 0.96], [0.25, 0.03], [-1.5, 0.08], [1.8, 0.5], [2.35, 0.75], [2.5, 0.2], [3.3, 0.48], [-2.0, 0.55], [-2.4, 0.2], [3.25, 0.88], [-1.95, 0.93], [1.75, 0.05]];
const FALTA = 3;
type Pt = {x: number; y: number; e: number};
export type Pedaco = {i: number; poli: Pt[]; c: THREE.Vector3; n: THREE.Vector3; g: THREE.Group; raio: number};
let _ped: Pedaco[] | null = null;
export const pedacos = (): Pedaco[] => {
  if (_ped) return _ped; const S = SEM.map(([a, w]) => [a * RM, w * COMP]), volta = Math.PI * 2 * RM; const barro = mat('#e9edf5', {rug: 0.7, relevo: 0.6, dupla: true});
  return (_ped = S.map(([sx, sy], i) => {
    // cada pedaço é a região mais perto do seu centro (recorta a folha por todas as vizinhas)
    let P: Pt[] = [[sx - volta / 2, 0], [sx + volta / 2, 0], [sx + volta / 2, COMP], [sx - volta / 2, COMP]].map(([x, y]) => ({x, y, e: -1}));
    S.forEach(([qx, qy], j) => { for (const d of [-volta, 0, volta]) { if (j === i && d === 0) continue; const X = qx + d, nx = X - sx, ny = qy - sy, m = (X * X + qy * qy - sx * sx - sy * sy) / 2; const l = (p: Pt) => p.x * nx + p.y * ny - m; const N: Pt[] = []; P.forEach((A, k) => { const B = P[(k + 1) % P.length], la = l(A), lb = l(B); if (la <= 0) N.push(A); if (la <= 0 !== lb <= 0) { const u = la / (la - lb); N.push({x: lerp(A.x, B.x, u), y: lerp(A.y, B.y, u), e: la <= 0 ? j : A.e}); } }); P = N; if (!P.length) break; } });
    const borda: [number, number][] = []; P.forEach((A, k) => { const B = P[(k + 1) % P.length], n = Math.max(1, Math.round(Math.hypot(B.x - A.x, B.y - A.y) / 0.008)); for (let q = 0; q < n; q++) borda.push([lerp(A.x, B.x, q / n), lerp(A.y, B.y, q / n)]); });
    const mx = P.reduce((s, p) => s + p.x, 0) / P.length, my = P.reduce((s, p) => s + p.y, 0) / P.length, meio = folha(mx / RM, my / COMP), K = 7, n = borda.length, T = 0.012;
    const monta = (pos: number[], nor: number[], uv: number[], idx: number[], m: THREE.Material) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return malha(g, m); };
    const casca = (f: number, m: THREE.Material, s: number) => { const pos: number[] = [], nor: number[] = [], uv: number[] = [], idx: number[] = []; const poe = (x: number, y: number) => { const q = folha(x / RM, y / COMP, f); pos.push(q.p.x - meio.p.x, q.p.y - meio.p.y, q.p.z - meio.p.z); nor.push(q.n.x * s, q.n.y * s, q.n.z * s); uv.push(q.u, q.v); }; poe(mx, my); for (let k = 1; k <= K; k++) for (const [x, y] of borda) poe(lerp(mx, x, k / K), lerp(my, y, k / K)); const tri = (a: number, b: number, c: number) => (s > 0 ? idx.push(a, b, c) : idx.push(a, c, b)); for (let j = 0; j < n; j++) { const h = (j + 1) % n; tri(0, 1 + j, 1 + h); for (let k = 0; k < K - 1; k++) { const a = 1 + k * n + j, b = 1 + k * n + h; tri(a, a + n, b + n); tri(a, b + n, b); } } return monta(pos, nor, uv, idx, m); };
    const lado = () => { const pos: number[] = [], nor: number[] = [], uv: number[] = [], idx: number[] = []; for (let j = 0; j <= n; j++) { const [x, y] = borda[j % n], a = folha(x / RM, y / COMP), b = folha(x / RM, y / COMP, -T), fora = a.p.clone().sub(meio.p); fora.addScaledVector(a.n, -fora.dot(a.n)).normalize(); for (const q of [a, b]) { pos.push(q.p.x - meio.p.x, q.p.y - meio.p.y, q.p.z - meio.p.z); nor.push(fora.x, fora.y, fora.z); uv.push(j * 0.1, q === a ? 0 : 0.1); } if (j < n) { const k = j * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } } return monta(pos, nor, uv, idx, barro); };
    const g = grupo(casca(0, LOUCA(), 1), casca(-T, barro, -1), lado()); let raio = 0; for (const [x, y] of borda) raio = Math.max(raio, folha(x / RM, y / COMP).p.distanceTo(meio.p));
    return {i, poli: P, c: meio.p, n: meio.n, g, raio};
  }));
};
/** o caco da mochila: exatamente o pedaço que falta no vaso, de frente para quem olha */
export const caco = () => { const p = pedacos()[FALTA], g = p.g.clone(); g.quaternion.setFromUnitVectors(p.n, new THREE.Vector3(0, 0, 1)); return grupo(g); };
/** o mesmo caco sem girar: serve para encaixar de volta */
export const cacoCru = () => grupo(pedacos()[FALTA].g.clone());
/** lugar do caco no vaso colado (nas medidas do vaso), a direção de onde ele chega e a inclinação */
export const encaixe = () => { const p = pedacos()[FALTA], g = new THREE.Euler(0, 0, 0.11 + Math.PI), i = new THREE.Euler(0, 0, 0.11); const c = p.c.clone().applyEuler(new THREE.Euler(0, 0, Math.PI)); c.y += 0.562; c.applyEuler(i); return {c, n: p.n.clone().applyEuler(g), r: 0.11 + Math.PI}; };
export const vasoColado = () => {
  const C = COLA(), dentro = grupo(), P = pedacos();
  for (const p of P) { if (p.i === FALTA) continue; const g = p.g.clone(), e = new THREE.Vector3(rnd(p.i * 3.1) - 0.5, rnd(p.i * 5.7) - 0.5, rnd(p.i * 7.3) - 0.5).normalize(); g.position.copy(p.c).addScaledVector(p.n, 0.001 + rnd(p.i * 2.3) * 0.006); g.quaternion.setFromAxisAngle(e, (rnd(p.i * 9.1) > 0.5 ? 1 : -1) * (0.035 + rnd(p.i * 4.4) * 0.05)); dentro.add(g); }
  // miolo escuro: pelo buraco se vê o lado de dentro
  dentro.add(malha(new THREE.LatheGeometry(_v.map((q) => new THREE.Vector2(Math.max(0.01, q.x - 0.03), q.y)), 48), mat('#2a3350', {rug: 1, relevo: 0, dupla: true})), toro(0.117, 0.012, AZUL(), [0, 0.55, 0], [Math.PI / 2, 0, 0]));
  // cola em cada emenda, mais grossa num ponto que no outro, e alguns pingos escorridos
  let q = 0; for (const p of P) p.poli.forEach((A, k) => {
    const B = p.poli[(k + 1) % p.poli.length], len = Math.hypot(B.x - A.x, B.y - A.y); if (A.e <= p.i || len < 0.02) return; q++; const n = Math.max(3, Math.round(len / 0.011)), pts: Vec[] = [], rs: number[] = [];
    for (let j = 0; j <= n; j++) { const f = folha(lerp(A.x, B.x, j / n) / RM, lerp(A.y, B.y, j / n) / COMP, 0.002).p; pts.push([f.x, f.y, f.z]); rs.push(0.0034 + 0.0034 * rnd(q * 13.7 + j * 3.3)); } dentro.add(tuboCurvo(pts, rs, C, n * 3, 8));
    if (Math.abs(B.x - A.x) > 0.045 && rnd(q * 6.1) > 0.35) { const u = 0.3 + rnd(q * 8.9) * 0.4, x = lerp(A.x, B.x, u) / RM, y = lerp(A.y, B.y, u) / COMP, d = 0.05 + rnd(q * 3.9) * 0.06; if (y + d < 0.97) dentro.add(tuboCurvo([0, 0.4, 0.75, 1].map((s) => { const f = folha(x, y + d * s, 0.003).p; return [f.x, f.y, f.z] as Vec; }), [0.005, 0.0038, 0.0048, 0.0085], C, 18, 9)); }
  });
  // uma alça no lugar; a outra colada baixa demais e torta
  const X = noVaso(1.34, 0.29, -0.004), Z = noVaso(1.86, 0.115, -0.004), M1 = noVaso(1.42, 0.275, 0.085), M2 = noVaso(1.78, 0.15, 0.085); dentro.add(noLugar(alca(), [-0.125, 0.405, 0], [0, Math.PI, 0]), tuboCurvo([X, M1, M2, Z], [0.021, 0.022, 0.021, 0.022], AZUL(), 34, 12)); for (const c of [X, Z]) dentro.add(esf(0.029, C, c, [1, 0.85, 1], [0, 0, 0], 18));
  dentro.rotation.set(0, 0, Math.PI); dentro.position.y = 0.562; const g = grupo(dentro); g.rotation.z = 0.11; return funde(grupo(g)) as THREE.Group;
};
/** a quebra: os pedaços do vaso voam, batem na estante e ficam. Simulada uma vez, depois só consultada (mesmo quadro sempre igual) */
export class Quebra {
  g = new THREE.Group(); private tr: {o: THREE.Object3D; p: Float32Array; q: Float32Array}[] = []; private H = 120; private N = 300;
  constructor(base: Vec, esc: number, prat: number) {
    const {H, N} = this, tira = [...pedacos().map((p) => ({o: p.g.clone() as THREE.Object3D, c: p.c, n: p.n, raio: p.raio, fino: 0.014})), ...[1, -1].map((s) => ({o: grupo(noLugar(alca(), [-0.05, 0.07, 0])) as THREE.Object3D, c: new THREE.Vector3(s * 0.175, 0.335, 0), n: new THREE.Vector3(s, 0, 0.1).normalize(), raio: 0.08, fino: 0.03}))];
    tira.forEach((k, i) => {
      const R = (j: number) => rnd(i * 17.3 + j * 5.9 + 2), pos = k.c.clone().multiplyScalar(esc).add(new THREE.Vector3(...base)), q = new THREE.Quaternion(); if (i === tira.length - 1) q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI);
      const v = new THREE.Vector3(k.n.x * (0.5 + R(1) * 0.8), 0.35 + R(2) * 1.25 + k.c.y * 0.9, k.n.z * 0.75 + 0.15 + R(3) * 0.6), eixo = new THREE.Vector3(R(4) - 0.5, R(5) - 0.5, R(6) - 0.5).normalize(); let om = 4 + R(7) * 8, para = 0; const alvo = new THREE.Quaternion(), dq = new THREE.Quaternion(), P = new Float32Array(N * 3), Q = new Float32Array(N * 4);
      for (let f = 0; f < N; f++) {
        P.set([pos.x, pos.y, pos.z], f * 3); Q.set([q.x, q.y, q.z, q.w], f * 4); const dt = 1 / H; if (para) { para += dt; pos.y += (prat + k.fino - pos.y) * 0.14; q.slerp(alvo, 0.13); pos.x += v.x * dt; pos.z += v.z * dt; v.multiplyScalar(0.93); continue; }
        v.y -= 5.4 * dt; pos.addScaledVector(v, dt); q.premultiply(dq.setFromAxisAngle(eixo, om * dt)); const h = k.raio * esc * 0.42;
        if (pos.y > prat - 0.1 && pos.z < base[2] + 0.17) { if (pos.z < base[2] - 0.2 + h) { pos.z = base[2] - 0.2 + h; v.z = Math.abs(v.z) * 0.5; } if (Math.abs(pos.x) > 0.42 - h) { pos.x = Math.sign(pos.x) * (0.42 - h); v.x *= -0.45; } if (pos.y < prat + h && v.y < 0) { pos.y = prat + h; if (v.y > -0.75) { para = dt; const n = k.n.clone().applyQuaternion(q); alvo.setFromUnitVectors(n, new THREE.Vector3(0, n.y >= 0 ? 1 : -1, 0)).multiply(q); v.y = 0; } else { v.y *= -0.3; v.x *= 0.6; v.z *= 0.6; om *= 0.6; } } }
      }
      k.o.scale.setScalar(esc); this.g.add(k.o); this.tr.push({o: k.o, p: P, q: Q});
    });
  }
  em(s: number) { const x = Math.min(this.N - 1.001, Math.max(0, s * this.H)), i = Math.floor(x), u = x - i, a = new THREE.Quaternion(), b = new THREE.Quaternion(); for (const {o, p, q} of this.tr) { o.position.set(lerp(p[i * 3], p[i * 3 + 3], u), lerp(p[i * 3 + 1], p[i * 3 + 4], u), lerp(p[i * 3 + 2], p[i * 3 + 5], u)); o.quaternion.copy(a.fromArray(q, i * 4)).slerp(b.fromArray(q, i * 4 + 4), u); } }
}
