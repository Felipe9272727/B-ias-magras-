// A fuga no apagão, num plano só. Tudo é função do tempo: caminho no chão, passada presa à distância andada, câmera por chaves.
import * as THREE from 'three';
import {ESC} from './casa';
import {durDe, passoDe} from './corpo';
import {clamp, lerp, rampa, V3} from './obra';
export const DUR = 33, FIM = 30.05, PI = Math.PI;
export const RAIOS: [number, number][] = [[3.7, 1], [7.75, 1], [17.95, 0.75], [22.5, 0.9], [28.3, 1.1], [29.74, 1]];
export const raioEm = (t: number) => { let v = 0; for (const [a, f] of RAIOS) { const d = t - a; if (d >= 0 && d < 1.6) v = Math.max(v, f * (d < 0.12 ? 1 : d < 0.18 ? 0.5 : Math.exp(-(d - 0.18) * (a > 28 ? 1.5 : 3.1)))); } return v; };
export const SUSTO = 11.32, REVELA = 28.3, ALIVIO = 27.5; export const choqueEm = (t: number) => ([[7.75, 0.13], [SUSTO, 0.1], [REVELA, 0.15]].some(([a, d]) => t >= a && t < a + d) ? 1 : 0);
/** o apagão varre a casa da direita para a esquerda */
export const frenteEm = (t: number) => (t < 3.85 ? 99 : [10, 4, 1, -3, -6.5, -99][Math.min(5, Math.floor((t - 3.85) / 0.17))]);
type Chave = [number, number];
/** curva que passa pelas chaves sem passar do ponto (Hermite monótona) */
export const curva = (K: Chave[], t: number) => { const n = K.length; if (t <= K[0][0]) return K[0][1]; if (t >= K[n - 1][0]) return K[n - 1][1]; let i = 0; while (t > K[i + 1][0]) i++; const d = (j: number) => (K[j + 1][1] - K[j][1]) / (K[j + 1][0] - K[j][0]); const m = (j: number) => { if (j === 0 || j === n - 1) return 0; const a = d(j - 1), b = d(j); return a * b <= 0 ? 0 : (2 * a * b) / (a + b); }; const h = K[i + 1][0] - K[i][0], u = (t - K[i][0]) / h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * K[i][1] + (u3 - 2 * u2 + u) * h * m(i) + (-2 * u3 + 3 * u2) * K[i + 1][1] + (u3 - u2) * h * m(i + 1); };
export const vai = (a: number, b: number, k: number) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;
export const pertoDe = (t: number, a: number, b: number, m = 0.25) => rampa(t, a, a + m) * (1 - rampa(t, b - m, b));
export class Trilho {
  L: number[] = [0]; fim: number; constructor(public P: V3[]) { for (let i = 1; i < P.length; i++) this.L.push(this.L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][2] - P[i - 1][2])); this.fim = this.L[P.length - 1]; }
  private cru(s: number): V3 { const L = this.L; s = clamp(s, 0, this.fim); let i = 0; while (i < L.length - 2 && s > L[i + 1]) i++; const k = (s - L[i]) / (L[i + 1] - L[i] || 1), a = this.P[i], b = this.P[i + 1]; return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; }
  /** cantos arredondados: média do caminho em volta do ponto; na escada a altura vem do degrau */
  em(s: number, r = 0.55): V3 { const o = [0, 0, 0]; let w = 0; const q = Math.min(r, Math.max(0.001, s), Math.max(0.001, this.fim - s)); for (let i = -5; i <= 5; i++) { const p = this.cru(s + (i / 5) * q), k = 6 - Math.abs(i); w += k; for (let e = 0; e < 3; e++) o[e] += p[e] * k; } const x = o[0] / w, z = o[2] / w; let y = o[1] / w; if (z < ESC.z1 + 0.9 && x > ESC.x0 - 1 && x < ESC.x1 + 1 && y < 3.099 && y > 0.001) { const E = 0.022, k = (x - ESC.x0) / (ESC.x1 - ESC.x0), sp = (u: number) => (u > 0.6 ? u : E * Math.log(1 + Math.exp(u / E))); y = ESC.alto * (1 - sp(k) + sp(k - 1)); } return [x, y, z]; }
  rumo(s: number) { const a = this.em(clamp(s - 0.14, 0, this.fim)), b = this.em(clamp(s + 0.14, 0, this.fim)); return Math.atan2(b[0] - a[0], b[2] - a[2]); }
}
const {x0, x1} = ESC;
const H1 = new Trilho([[-6.4, 3.1, 0.25], [1.4, 3.1, 0.25]]);
const H2 = new Trilho([[1.4, 3.1, 0.25], [-1.9, 3.1, 0.2], [-1.95, 3.1, -1], [x0, 3.1, -1], [x1, 0, -1], [3.35, 0, -0.6], [3.05, 0, 0.35], [-2, 0, 0.3], [-5, 0, 1.2], [-7.3, 0, 1], [-7.85, 0, -0.3], [-7.6, 0, -1.25], [-6.2, 0, -1.2], [-4.7, 0, -1], [-2.6, 0, 0.1], [4, 0, 0.25], [10, 0, 0.25], [14.4, 0, 0.25], [16.3, 0, -0.35]]);
const V0 = new Trilho([[5.6, 3.1, 0.25], [2.95, 3.1, 0.25]]);
const V1 = new Trilho([[2.95, 3.1, 0.25], [-1.9, 3.1, 0.2], [-1.95, 3.1, -1.65], [x0, 3.1, -1.65], [x1, 0, -1.65], [3.45, 0, -1.5], [3.25, 0, 0.3], [-2, 0, 0.3], [-5, 0, 1.3], [-6.2, 0, 1.35], [-4, 0, 0.9], [-2.2, 0, 0.25], [4, 0, 0.25], [10, 0, 0.25], [12.7, 0, 0.9], [13.3, 0, 1.55], [15, 0, 2.45], [21, 0, 2.4]]);
const h = (i: number) => H2.L[i], v = (i: number) => V1.L[i];
const SH1: Chave[] = [[4.9, 0], [5.6, 0.8], [8.8, 7.2], [9.5, 7.8]];
const SH2: Chave[] = [[12.38, 0], [12.8, 1.7], [13.1, h(1)], [13.5, h(3)], [14.45, h(4)], [14.85, h(6)], [15.75, h(7)], [16.3, h(8)], [16.72, h(9)], [17.15, h(11)], [17.5, h(12)], [19.18, h(12)], [19.55, h(13)], [19.95, h(14)], [21.15, h(15)], [22.15, h(16)], [23.15, h(17)], [23.75, H2.fim]];
const SV0: Chave[] = [[9.35, 0], [10.9, V0.fim]];
const SV1: Chave[] = [[12.85, 0], [13.4, 1.4], [14.2, v(1)], [14.7, v(3)], [15.5, v(4)], [15.95, v(6)], [16.95, v(7)], [17.5, v(8)], [17.75, v(9)], [19.35, v(9)], [19.85, v(10)], [20.25, v(11)], [21.5, v(12)], [22.75, v(13)], [23.6, v(14)], [24, v(15)], [24.7, v(15)], [25.75, v(16)], [27.35, v(16) + 3.7], [28.6, V1.fim]];
/** a dança em volta da mesa: um finge que vai, o outro acompanha */
const FINTA: Chave[] = [[17.55, 0], [17.85, 0.5], [18.08, 0.5], [18.4, -0.5], [18.64, -0.5], [18.92, 0.34], [19.02, 0.34], [19.26, 0]]; const FINTA_V: Chave[] = [[17.65, 0], [17.96, 0.48], [18.18, 0.48], [18.51, -0.5], [18.74, -0.5], [19.03, 0.36], [19.14, 0.36], [19.45, 0]];
export type Ato = {t: number; clipe: string; anda?: number; solto?: boolean; de?: number; vel?: number; mis?: number};
/** metros percorridos por ciclo da passada */
const ciclo = (c: string, k = 1) => passoDe(c) * durDe(c) * k; const CORRE = ciclo('Sprint_Loop', 0.62), TROTE = ciclo('Jog_Fwd_Loop', 0.72);
export const ATOS_H: Ato[] = [{t: 0, clipe: 'Idle_Loop'}, {t: 3.72, clipe: 'Hit_Head', solto: true, vel: 0.8, mis: 0.08}, {t: 4.2, clipe: 'Idle_Loop'}, {t: 4.95, clipe: 'Walk_Loop', anda: ciclo('Walk_Loop', 1.25)}, {t: 9.3, clipe: 'Idle_Loop'}, {t: 11.36, clipe: 'Jump_Loop', mis: 0.07}, {t: 11.86, clipe: 'Sprint_Loop', anda: CORRE, mis: 0.1}, {t: 13.42, clipe: 'Sitting_Idle_Loop'}, {t: 14.5, clipe: 'Sprint_Loop', anda: CORRE}, {t: 17.45, clipe: 'Crouch_Fwd_Loop', anda: 0.9, mis: 0.2}, {t: 19.2, clipe: 'Sprint_Loop', anda: CORRE}, {t: 22.3, clipe: 'Roll', solto: true, vel: 1.75, mis: 0.1}, {t: 23.1, clipe: 'Sprint_Loop', anda: CORRE}, {t: 23.7, clipe: 'Crouch_Idle_Loop', mis: 0.3}];
export const ATOS_V: Ato[] = [{t: 0, clipe: 'Idle_Loop'}, {t: 9.35, clipe: 'Walk_Formal_Loop', anda: ciclo('Walk_Formal_Loop', 1.1), mis: 0.01}, {t: 10.85, clipe: 'Idle_Loop', mis: 0.3}, {t: 12.8, clipe: 'Jog_Fwd_Loop', anda: TROTE}, {t: 17.6, clipe: 'Crouch_Fwd_Loop', anda: 0.9, mis: 0.2}, {t: 19.3, clipe: 'Jog_Fwd_Loop', anda: TROTE}, {t: 23.85, clipe: 'Idle_Loop', mis: 0.3}, {t: 24.72, clipe: 'Walk_Formal_Loop', anda: ciclo('Walk_Formal_Loop', 1.1), mis: 0.3}];
export type Onde = {p: V3; g: number; s: number; inc: number; tomba: number};
/** o fugitivo; `s` é a distância que manda na passada (as pernas giram no lugar antes de sair) */
export const heroi = (t: number): Onde => {
  const D = PI / 2; if (t < 12.38) { const s = curva(SH1, t), p = H1.em(s, 0.01); let g = D - PI * 0.93 * rampa(t, 9.65, 10.1) + PI * 0.93 * rampa(t, 10.92, 11.26); g -= PI * rampa(t, 11.98, 12.24); const pulo = clamp((t - 11.38) / 0.44); p[1] += Math.sin(pulo * PI) * 0.36; return {p, g, s: s + 3.4 * CORRE * clamp((t - 11.9) / 0.5), inc: 0.24 * rampa(t, 11.95, 12.2) - 0.16 * pertoDe(t, 11.36, 11.9, 0.08), tomba: 0}; }
  const s = curva(SH2, t), p = H2.em(s); let g = t < 12.7 ? -D : H2.rumo(clamp(s, 0.16, H2.fim - 0.25)); const corr = pertoDe(t, 13.42, 14.55, 0.12); p[1] += corr * 0.27 + 0.16 * Math.sin(clamp((t - 14.42) / 0.26) * PI); const vel = (curva(SH2, t + 0.04) - curva(SH2, t - 0.04)) / 0.08; let tomba = 0; if (t > 12.8 && t < 23.4) { const d = Math.atan2(Math.sin(H2.rumo(s + 0.35) - H2.rumo(s - 0.35)), Math.cos(H2.rumo(s + 0.35) - H2.rumo(s - 0.35))) / 0.7; tomba = clamp(d * vel * 0.035, -0.3, 0.3) * (1 - corr); }
  const mesa = pertoDe(t, 17.25, 19.45, 0.32), f = curva(FINTA, t); p[0] += f; const df = clamp((curva(FINTA, t + 0.03) - curva(FINTA, t - 0.03)) / 0.06 / 4, -1, 1); g = vai(g, df * 0.75, mesa); const dep = rampa(t, 23.5, 23.95); g = vai(g, -D, dep); g += 2.35 * rampa(t, 28.92, 29.42); p[0] += Math.sin(t * 57) * 0.006 * pertoDe(t, 24.2, 27.4, 0.4); return {p, g, s: s + 3.4 * CORRE + f * 1.1, inc: clamp(vel * 0.024, 0, 0.16) * (1 - corr) * (1 - pertoDe(t, 22.25, 23.1, 0.1)) + corr * 0.12, tomba: tomba * (1 - mesa)};
};
/** o vulto: primeiro na porta do quarto da esquerda; segundos depois, saindo do quarto da direita */
export const vulto = (t: number): Onde & {ver: boolean} => {
  if (t < 9.35) return {p: [-5.6, 3.1, lerp(0, -1.8, rampa(t, 8.3, 8.8))], g: PI / 2, s: 0, inc: 0, tomba: 0, ver: t >= 7.75 && t < 8.95}; if (t < 12.85) { const s = curva(SV0, t); return {p: V0.em(s, 0.01), g: -PI / 2, s, inc: 0.05, tomba: 0, ver: true}; }
  const s = curva(SV1, t), p = V1.em(s); const mesa = pertoDe(t, 17.5, 19.6, 0.3), f = curva(FINTA_V, t); p[0] += f; const df = clamp((curva(FINTA_V, t + 0.03) - curva(FINTA_V, t - 0.03)) / 0.06 / 4, -1, 1); let g = t < 13 ? -PI / 2 : V1.rumo(clamp(s, 0.16, V1.fim - 0.2)); g = vai(g, PI - df * 0.75, mesa); if (t > 23.7 && t < 25) g = vai(g, 0.9 + Math.sin((t - 23.9) * 3.4) * 0.5, pertoDe(t, 23.8, 24.95, 0.3)); const vel = (curva(SV1, t + 0.04) - curva(SV1, t - 0.04)) / 0.08; return {p, g, s: s + f * 1.1, inc: clamp(vel * 0.03, 0, 0.17), tomba: 0, ver: t < 28.2};
};
export const lanternaEm = (t: number) => { if (t < 4.75) return 0; if (t < 5) return Math.sin((t - 4.75) * 90) > 0 ? 0.9 : 0.1; if (t > 24.15) return 0; if (t > 23.98) return Math.sin(t * 80) > 0 ? 0.7 : 0.05; const f = t > 10.98 && t < 11.24 ? (Math.sin(t * 70) > 0 ? 0.75 : 0.12) : 1; return f * (0.95 + 0.05 * Math.sin(t * 31)); };
/** câmera: tempo, ângulo (0 = de frente para a casa, positivo = da direita), altura, distância, abertura, peso no herói, quanto olha adiante, quanto sobe */
const CAM: number[][] = [[0, 24, 5, 33, 34, 0, 0, 0], [3.2, 9, 4, 24, 34, 0.06, 0, 0], [5.5, 22, 3, 6.2, 36, 1, 0.5, 1.12], [7.3, 56, 3, 4.6, 40, 1, -0.6, 1.25], [8.6, 50, 3, 4.6, 40, 1, -0.4, 1.25], [10.1, 33, 2, 4.8, 40, 1, 0.5, 1.2], [11.2, 30, 1, 4.4, 38, 1, 0.65, 1.2], [11.5, 25, -3, 3.05, 38, 1, 0.5, 1.42], [12.2, 12, -1, 3.8, 40, 1, 0.1, 1.05], [12.95, 0, 1, 5.9, 42, 1, 0.7, 0.95], [13.9, -10, 1, 6.3, 42, 1, 0.1, 1], [14.9, -20, 2, 5.6, 44, 1, 0.5, 0.95], [16.2, -4, 5, 5.5, 46, 1, 0.8, 0.85], [17.3, 40, 5, 5.4, 44, 1, 0, 0.95], [18.2, 60, 4, 4.5, 44, 1, 0, 1], [19.1, 57, 4, 4.45, 44, 1, 0, 1], [20, 26, 3, 5.4, 46, 1, -1.05, 0.95], [21.2, 18, 3, 5.3, 46, 1, -0.95, 0.95], [22.4, 10, 3, 6.3, 42, 1, -0.6, 1], [23.7, 3, 3, 5.7, 38, 1, -0.25, 1], [25.2, 0, 3, 6.2, 38, 1, -0.1, 1], [26.6, -2, 2, 5.7, 38, 1, 0.05, 1], [27.6, -4, 2, 4.2, 36, 1, 0.3, 0.98], [28.3, -5, 1, 4.1, 36, 1, 0.55, 1.05], [29.4, -6, 0, 3.95, 35, 1, 0.5, 1.22], [30, -7, 0, 3.7, 35, 1, 0.5, 1.26]];
const COLS = [1, 2, 3, 4, 5, 6, 7].map((i) => CAM.map((c) => [c[0], c[i]] as Chave));
export const camera = (t: number, c: THREE.PerspectiveCamera) => {
  const k = COLS.map((x) => curva(x, t)); const f = [0, 0, 0]; let w = 0; for (let i = -7; i <= 7; i++) { const e = 8 - Math.abs(i), p = heroi(clamp(t + i * 0.05, 0, DUR)).p; w += e; for (let j = 0; j < 3; j++) f[j] += p[j] * e; } const q = k[4]; const foco = new THREE.Vector3(lerp(0.5, f[0] / w + k[5], q), lerp(3.6, f[1] / w + k[6], q), lerp(0, (f[2] / w) * 0.7, q)); foco.lerp(new THREE.Vector3(-6.15, 1, 0.05), pertoDe(t, 16.9, 19.9, 0.75));
  const a = (k[0] * PI) / 180, e = (k[1] * PI) / 180; const corre = pertoDe(t, 12.5, 23.4, 0.6) * (1 - pertoDe(t, 17.3, 19.3, 0.2)), sus = pertoDe(t, SUSTO, 11.95, 0.08) + pertoDe(t, REVELA, 28.9, 0.05) * 0.5; foco.y += Math.sin(t * 1.1) * 0.03 + corre * Math.sin(t * 13) * 0.014; foco.x += Math.sin(t * 0.8 + 1) * 0.04 + sus * Math.sin(t * 60) * 0.018;
  c.position.set(foco.x + Math.sin(a) * Math.cos(e) * k[2], Math.max(0.3, foco.y + Math.sin(e) * k[2]), foco.z + Math.cos(a) * Math.cos(e) * k[2]); c.lookAt(foco); c.rotateZ(corre * Math.sin(t * 1.9) * 0.02 + sus * 0.05); c.fov = k[3]; c.updateProjectionMatrix();
};
/** adereços: cadeira derrubada pelo fugitivo, panelas que caem, porta do depósito */
export const CADEIRA = 16.3, PANELAS = 21.3, PORTA = 23.62, ROLA = 22.3, CORRIMAO = 13.5;
/** instantes dos pés no chão, para o som e para a água do jardim */
export type Passo = {t: number; quem: 'h' | 'v'; p: V3; corre: boolean};
export const passos = () => { const R: Passo[] = []; const varre = (quem: 'h' | 'v', A: Ato[], onde: (t: number) => Onde) => { A.forEach((a, i) => { if (!a.anda) return; const f = A[i + 1]?.t ?? DUR; let u = Math.floor((onde(a.t + 0.001).s / a.anda) * 2); for (let t = a.t + 0.001; t < f; t += 1 / 240) { const o = onde(t), n = Math.floor((o.s / a.anda) * 2); if (n > u) { u = n; R.push({t: Math.round(t * 1000) / 1000, quem, p: o.p, corre: !/Walk|Crouch/.test(a.clipe)}); } } }); }; varre('h', ATOS_H, heroi); varre('v', ATOS_V, vulto); return R.sort((a, b) => a.t - b.t); };
