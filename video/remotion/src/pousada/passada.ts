// Passada plantada: cada pé pisa num lugar marcado (degrau ou chão), fica parado enquanto apoia, e o quadril e o joelho acompanham.
import * as THREE from 'three';
import {curva, vai} from './coreografia';
import {COMPRIDA, durDe, Gente, Pose, Cara} from './corpo';
import {clamp, lerp, rampa, suave, V3} from './obra';
/** escada do saguão: sobe de x1 (térreo) para x0 (andar de cima), encostada na parede do fundo */
export const ESC = {x0: -1.74, piso: 0.3, alto: 0.2, n: 16, topo: 3.2, z0: -4, z1: -2.6, zc: -3.3, corrimao: 0.92}; export const X1 = ESC.x0 + ESC.piso * (ESC.n - 1);
/** a pisada fica 5 cm para fora do espelho, senão o calcanhar entra no degrau de cima */
export const degrau = (k: number, z = ESC.zc): V3 => [ESC.x0 + (k - 0.5) * ESC.piso + 0.05, ESC.topo - ESC.alto * k, z];
/** altura do piso logo abaixo de um ponto da escada */
export const alturaEsc = (x: number) => (x < ESC.x0 ? ESC.topo : x > X1 ? 0 : ESC.topo - ESC.alto * (Math.floor((x - ESC.x0) / ESC.piso) + 1)); export const corrimaoEm = (x: number) => ESC.topo - (ESC.alto * (clamp(x, ESC.x0, X1) - ESC.x0)) / ESC.piso + ESC.corrimao;
/** H = altura do quadril em fração da perna esticada; tipo diz como o pé chega */
export type Pisada = {t: number; c: V3; H: number; tipo: 'anda' | 'corre' | 'desce' | 'sobe' | 'salto'};
export class Plano {
  P: Pisada[] = []; t: number; constructor(t0: number) { this.t = t0; }
  private poe(c: V3, dt: number, H: number, tipo: Pisada['tipo']) { if (this.P.length) this.t += dt; this.P.push({t: this.t, c, H, tipo}); return this; }
  chao(pts: [number, number][], y: number, passo: number, dt: number, tipo: 'anda' | 'corre' = 'corre') { const c = new THREE.CatmullRomCurve3(pts.map(([x, z]) => new THREE.Vector3(x, y, z)), false, 'centripetal'), n = Math.max(1, Math.round(c.getLength() / passo)); for (let i = this.P.length ? 1 : 0; i <= n; i++) { const p = c.getPointAt(i / n); this.poe([p.x, p.y, p.z], dt, tipo === 'anda' ? 0.965 : 0.915, tipo); } return this; }
  escada(de: number, ate: number, pula: number, dt: number, H: number, z = ESC.zc) { const s = Math.sign(ate - de); for (let k = de; s > 0 ? k <= ate : k >= ate; k += s * pula) this.poe(degrau(k, z), dt, H, s > 0 ? 'desce' : 'sobe'); return this; }
  salto(c: V3, dt: number) { return this.poe(c, dt, 0.7, 'salto'); }
}
const BOLA = 0.16, TORN = 0.09;
export class Andar {
  P: Pisada[]; ini: number; fim: number; private g: number[]; private K: [number, number][][]; private pes: [number[], number[]] = [[], []]; private solta: number[] = [];
  constructor(pl: Plano, public alt: number, public duty: number, public corre: boolean) {
    const P = (this.P = pl.P), n = P.length; this.ini = P[0].t; this.fim = P[n - 1].t; this.g = P.map((_, i) => { for (let e = 1; e < n; e++) { const a = P[Math.max(0, i - e)].c, b = P[Math.min(n - 1, i + e)].c; if (Math.hypot(b[0] - a[0], b[2] - a[2]) > 0.02) return Math.atan2(b[0] - a[0], b[2] - a[2]); } return 0; }); P.forEach((_, i) => this.pes[i % 2].push(i));
    const d = corre ? 0.055 : 0.13; this.K = [0, 1, 2].map((e) => P.map((p) => [p.t + d + (p.tipo === 'salto' ? 0.05 : 0), p.c[e] + (e === 1 ? p.H * 1.085 * alt : 0)] as [number, number]));
    // o pé larga o chão no máximo quando a perna já está toda esticada para trás
    P.forEach((p, i) => { const T = (P[i + 2]?.t ?? p.t + 0.4) - p.t; let du = duty; for (; du > 0.14; du -= 0.01) { let pior = 0; for (let k = 4; k <= 8; k++) { const u = k / 8, q = this.quadril(p.t + T * du * u), f = this.pousa(i, i % 2, 0.75 * suave((u - 0.55) / 0.45)); pior = Math.max(pior, Math.hypot(q[0] - f[0], q[1] - f[1], q[2] - f[2])); } if (pior < COMPRIDA * alt * 0.995) break; } this.solta[i] = p.t + T * du; });
  }
  quadril(t: number): V3 { const q = this.K.map((k) => curva(k, t)) as V3; if (this.corre) { const i = this.indice(t), a = this.P[i], b = this.P[i + 1]; if (b) { const u = clamp((t - a.t) / (b.t - a.t)); q[1] += Math.sin(u * Math.PI) * (b.tipo === 'salto' ? 0.2 : 0.035) * this.alt; } } return q; }
  rumo(t: number) { const a = this.quadril(Math.max(this.ini + 0.02, t - 0.12)), b = this.quadril(Math.min(this.fim, t + 0.12)); const v = Math.hypot(b[0] - a[0], b[2] - a[2]); return v < 0.01 ? this.g[this.indice(t)] : Math.atan2(b[0] - a[0], b[2] - a[2]); }
  indice(t: number) { let i = 0; while (i < this.P.length - 1 && t >= this.P[i + 1].t) i++; return i; }
  /** tornozelo de um pé pousado, com o calcanhar (ang > 0) ou a ponta (ang < 0) no ar */
  private pousa(i: number, pe: number, ang: number): V3 { const p = this.P[i], g = this.g[i], k = this.alt, s = pe ? -1 : 1, f = [Math.sin(g), Math.cos(g)], l = [Math.cos(g), -Math.sin(g)]; const a = Math.max(0, ang), tr = (BOLA * Math.cos(a) - TORN * Math.sin(a) - 0.08) * k, al = (TORN * Math.cos(a) + BOLA * Math.sin(a) + 0.09 * Math.sin(Math.max(0, -ang))) * k; return [p.c[0] - f[0] * tr + l[0] * s * 0.095 * k, p.c[1] + al, p.c[2] - f[1] * tr + l[1] * s * 0.095 * k]; }
  /** para onde os pés apontam no fim (ou no começo) do caminho */
  giro(fim: boolean) { return this.g[fim ? this.P.length - 1 : 0]; }
  /** pe 0 = esquerdo, 1 = direito */
  pe(pe: 0 | 1, t: number): {p: V3; ang: number; g: number; apoia: boolean} {
    const L = this.pes[pe], P = this.P; let j = 0; while (j < L.length - 1 && t >= P[L[j + 1]].t) j++; const a = L[j], b = L[j + 1]; const cheg = (i: number) => ({anda: -0.3, corre: -0.05, desce: 0.38, sobe: 0.1, salto: 0.45})[P[i].tipo]; if (b === undefined || t < P[a].t) return {p: this.pousa(a, pe, 0), ang: 0, g: this.g[a], apoia: true};
    const fimA = this.solta[a], sai = 0.75; if (t < fimA) { const u = (t - P[a].t) / (fimA - P[a].t), ang = cheg(a) * (1 - suave(u / 0.25)) + sai * suave((u - 0.55) / 0.45); return {p: this.pousa(a, pe, ang), ang, g: this.g[a], apoia: true}; }
    const u = clamp((t - fimA) / (P[b].t - fimA)), sobe = P[b].tipo === 'sobe', e = sobe ? Math.pow(suave(u), 1.25) : lerp(u, suave(u), 0.75), meio = sobe ? -0.1 : this.corre ? 0.5 : 0.15, A = this.pousa(a, pe, sai), B = this.pousa(b, pe, cheg(b)); const tp = P[b].tipo, arco = {anda: 0.05, corre: 0.24, desce: this.corre ? 0.2 : 0.13, sobe: this.corre ? 0.24 : 0.17, salto: 0.3}[tp] * this.alt; const y = lerp(A[1], B[1], tp === 'sobe' ? suave(u * 1.6) : tp === 'desce' || tp === 'salto' ? suave((u - 0.12) / 0.88) : e) + arco * Math.sin(Math.PI * Math.pow(u, tp === 'sobe' ? 0.8 : 0.9)); const ang = sobe && u < 0.3 ? lerp(sai, meio, suave(u / 0.3)) : u < 0.5 ? (sobe ? meio : lerp(sai, meio, suave(u * 2))) : lerp(meio, cheg(b), suave(u * 2 - 1));
    return {p: [lerp(A[0], B[0], e), y, lerp(A[2], B[2], e)], ang, g: vai(this.g[a], this.g[b], e), apoia: false};
  }
}
/** em que ponto do ciclo o pé esquerdo está mais à frente, para os braços irem trocados com as pernas */
const fases = new Map<string, number>(); const faseDe = (G: Gente, c: string) => { let f = fases.get(c); if (f === undefined) { let m = -9; f = 0; for (let i = 0; i < 40; i++) { G.aplica(new Pose().de(c, (i / 40) * durDe(c)), [0, 0, 0], 0, {}, 0.9); const z = (G.no('foot.L').z - G.no('foot.R').z); if (z > m) { m = z; f = i / 40; } } fases.set(c, f); } return f; };
export type Mao = {lado: 'L' | 'R'; alvo: THREE.Vector3; k: number};
/** veste a passada no boneco; devolve quanto faltou de perna (metros), para a conferência */
export const anda = (G: Gente, A: Andar, t: number, clipe: string, cara: Cara = {}, o: {mao?: Mao; mexe?: (P: Pose) => void} = {}) => {
  const f0 = faseDe(G, clipe), i = A.indice(t), a = A.P[i], b = A.P[i + 1]; const u = b ? clamp((t - a.t) / (b.t - a.t)) : 0; const P = new Pose().de(clipe, (f0 + (i % 2 ? 0.5 : 0) + 0.5 * u) * durDe(clipe)); o.mexe?.(P); const q = A.quadril(t), g = A.rumo(t); G.aplica(P, [q[0], 0, q[2]], g, cara, t);
  const m = G.no('thigh.L').add(G.no('thigh.R')).multiplyScalar(0.5); G.raiz.position.x += q[0] - m.x; G.raiz.position.y += q[1] + G.tac * G.raiz.scale.y - m.y; G.raiz.position.z += q[2] - m.z; G.raiz.updateMatrixWorld(true); let falta = 0; for (const pe of [0, 1] as const) { const s = A.pe(pe, t); falta = Math.max(falta, G.perna(pe ? 'R' : 'L', new THREE.Vector3(...s.p), s.g, s.ang, s.apoia)); } if (o.mao && o.mao.k > 0) G.braco(o.mao.lado, o.mao.alvo, g, o.mao.k); return falta;
};
export const inclinaEm = (A: Andar, t: number) => { const a = A.quadril(t - 0.1), b = A.quadril(t + 0.1), v = Math.hypot(b[0] - a[0], b[2] - a[2]) / 0.2, dy = (b[1] - a[1]) / 0.2; return clamp(v * 0.03 + dy * 0.045, -0.1, 0.24) * rampa(v, 0.2, 1); };
