// A fuga no apagão, num plano só. Tudo é função do tempo: caminho no chão, passada presa à distância andada, câmera por chaves.
import * as THREE from 'three';
import {durDe, passoDe} from './corpo';
import {clamp, lerp, rampa, suave, V3} from './obra';
import {ESC} from './casa';
export const DUR = 31;
export const RAIOS: [number, number][] = [[3.7, 1], [7.75, 1], [17.1, 0.8], [22.0, 0.9], [28.0, 1.1]];
export const raioEm = (t: number) => { let v = 0; for (const [a, f] of RAIOS) { const d = t - a; if (d >= 0 && d < 1.3) v = Math.max(v, f * (d < 0.1 ? 1 : d < 0.16 ? 0.45 : Math.exp(-(d - 0.16) * 3.6))); } return v; };
export const choqueEm = (t: number) => (t >= 7.75 && t < 7.85) || (t >= 28 && t < 28.13) || (t >= 11.32 && t < 11.4) ? 1 : 0;
/** o apagão varre a casa da direita para a esquerda */
export const frenteEm = (t: number) => (t < 3.85 ? 99 : [10, 4, 1, -3, -6.5, -99][Math.min(5, Math.floor((t - 3.85) / 0.17))]);
type Chave = [number, number];
/** curva que passa pelas chaves sem passar do ponto (Hermite monótona) */
export const curva = (K: Chave[], t: number) => { const n = K.length; if (t <= K[0][0]) return K[0][1]; if (t >= K[n - 1][0]) return K[n - 1][1]; let i = 0; while (t > K[i + 1][0]) i++; const d = (j: number) => (K[j + 1][1] - K[j][1]) / (K[j + 1][0] - K[j][0]); const m = (j: number) => { if (j === 0 || j === n - 1) return 0; const a = d(j - 1), b = d(j); return a * b <= 0 ? 0 : (2 * a * b) / (a + b); }; const h = K[i + 1][0] - K[i][0], u = (t - K[i][0]) / h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * K[i][1] + (u3 - 2 * u2 + u) * h * m(i) + (-2 * u3 + 3 * u2) * K[i + 1][1] + (u3 - u2) * h * m(i + 1); };
export class Trilho {
  L: number[] = [0]; constructor(public P: V3[]) { for (let i = 1; i < P.length; i++) this.L.push(this.L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][2] - P[i - 1][2])); }
  private cru(s: number): [number, number, number] { const L = this.L; s = clamp(s, 0, L[L.length - 1]); let i = 0; while (i < L.length - 2 && s > L[i + 1]) i++; const k = (s - L[i]) / (L[i + 1] - L[i] || 1), a = this.P[i], b = this.P[i + 1]; return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; }
  /** cantos arredondados: média do caminho em volta do ponto */
  em(s: number, r = 0.55): V3 { const o = [0, 0, 0]; let w = 0; const T = this.L[this.L.length - 1]; const q = Math.min(r, Math.max(0.001, s), Math.max(0.001, T - s)); for (let i = -4; i <= 4; i++) { const p = this.cru(s + (i / 4) * q), k = 5 - Math.abs(i); w += k; for (let e = 0; e < 3; e++) o[e] += p[e] * k; } const x = o[0] / w, z = o[2] / w; let y = o[1] / w; if (z < ESC.z1 + 0.25 && x > ESC.x0 - 0.1 && x < ESC.x1 + 0.1 && y < 3.09) y = clamp(ESC.alto * (1 - (x - ESC.x0) / (ESC.x1 - ESC.x0)), 0, ESC.alto); return [x, y, z]; }
  rumo(s: number) { const T = this.L[this.L.length - 1], a = this.em(clamp(s - 0.12, 0, T)), b = this.em(clamp(s + 0.12, 0, T)); return Math.atan2(b[0] - a[0], b[2] - a[2]); }
}
const FUGA: V3[] = [[-1.9, 3.1, 0.25], [-1.95, 3.1, -1.65], [ESC.x0, 3.1, -1.65], [ESC.x1, 0, -1.65], [3.4, 0, -1.55], [3.35, 0, 0.35], [-2, 0, 0.3], [-5.2, 0, 1.15], [-7.6, 0, 0.9], [-7.9, 0, -1.05], [-5, 0, -1.3], [-2.6, 0, 0.1], [4, 0, 0.25], [10, 0, 0.25], [14.4, 0, 0.25], [16.3, 0, -0.35]];
export const T1 = new Trilho([[-6.4, 3.1, 0.25], [1.4, 3.1, 0.25]]), T2 = new Trilho([[1.4, 3.1, 0.25], ...FUGA]), T3 = new Trilho([[2.95, 3.1, 0.25], ...FUGA.slice(0, 13), [10, 0, 0.25], [12.6, 0, 0.9], [15.5, 0, 3.0], [20.5, 0, 2.7]]);
const fim2 = T2.L[T2.L.length - 1], fim3 = T3.L[T3.L.length - 1]; const ate = (T: Trilho, i: number) => T.L[i];
export const S1: Chave[] = [[4.9, 0], [5.6, 0.8], [8.8, 7.2], [9.5, 7.8]];
export const S2: Chave[] = [[12.05, 0], [12.5, 1.3], [13.6, ate(T2, 3)], [14.6, ate(T2, 4)], [16.4, ate(T2, 7)], [17.6, ate(T2, 9) + 0.6], [18.5, ate(T2, 12) - 0.6], [21.2, ate(T2, 14)], [22.3, ate(T2, 15)], [22.95, fim2]];
export const S3: Chave[] = [[12.75, 0], [13.3, 1.2], [14.6, ate(T3, 3)], [15.6, ate(T3, 4)], [17.5, ate(T3, 7)], [18.7, ate(T3, 9) + 0.6], [19.7, ate(T3, 12) - 0.6], [22.2, ate(T3, 14)], [23.1, ate(T3, 15)], [24.2, ate(T3, 15) + 0.6], [25.4, ate(T3, 16) - 0.5], [27.9, fim3 - 1.6], [28.6, fim3 - 1.6]];
export type Ato = {t: number; clipe: string; anda?: number; solto?: boolean; de?: number; vel?: number};
/** passada ligada à distância: anda = metros por ciclo */
const ciclo = (c: string, k = 1) => passoDe(c) * durDe(c) * k;
export const ATOS_H: Ato[] = [{t: 0, clipe: 'Idle_Loop'}, {t: 4.95, clipe: 'Walk_Loop', anda: ciclo('Walk_Loop', 1.25)}, {t: 9.3, clipe: 'Idle_Loop'}, {t: 11.3, clipe: 'Hit_Chest', solto: true, vel: 0.75}, {t: 11.68, clipe: 'Idle_Loop'}, {t: 12.1, clipe: 'Sprint_Loop', anda: ciclo('Sprint_Loop', 0.62)}, {t: 22.45, clipe: 'Walk_Loop', anda: ciclo('Walk_Loop', 1.2)}, {t: 22.85, clipe: 'Crouch_Idle_Loop'}];
export const ATOS_P: Ato[] = [{t: 0, clipe: 'Idle_Loop'}, {t: 12.7, clipe: 'Jog_Fwd_Loop', anda: ciclo('Jog_Fwd_Loop', 0.72)}, {t: 23, clipe: 'Walk_Formal_Loop', anda: ciclo('Walk_Formal_Loop', 1.15)}, {t: 28, clipe: 'Idle_Loop'}];
export const pertoDe = (t: number, a: number, b: number, m = 0.25) => rampa(t, a, a + m) * (1 - rampa(t, b - m, b));
/** onde o fugitivo está, para onde o corpo e a lanterna apontam */
export const heroi = (t: number) => {
  const D = Math.PI / 2; if (t < 12.05) { const s = curva(S1, t), p = T1.em(s, 0.01); const g = D - Math.PI * 0.86 * rampa(t, 9.75, 10.2) + Math.PI * 0.86 * rampa(t, 10.95, 11.28) - Math.PI * rampa(t, 11.8, 12.1); const mira = 0.35 * Math.sin(t * 1.7) * (t < 9.4 ? 1 : 0.2) + (t > 10.2 && t < 10.95 ? Math.sin((t - 10.2) * 6) * 0.28 : 0); return {p, g, s, mira, inc: 0}; }
  const s = curva(S2, t), p = T2.em(s); let g = T2.rumo(clamp(s, 0.13, fim2 - 0.2)); if (t < 12.6) g = -D; const fim = rampa(t, 22.75, 23.15); if (fim > 0) { const a = g, b = -D; let d = b - a; d = Math.atan2(Math.sin(d), Math.cos(d)); g = a + d * fim; } return {p, g, s, mira: 0.12 * Math.sin(t * 9) * (1 - fim), inc: 0.1 * pertoDe(t, 12.1, 22.3)};
};
export const vulto = (t: number): {p: V3; g: number; s: number; ver: boolean} => { if (t < 8.6) return {p: [-7.4, 3.1, 0.25], g: Math.PI / 2, s: 0, ver: t > 7.6}; if (t < 12.75) return {p: [2.95, 3.1, 0.25], g: -Math.PI / 2, s: 0, ver: t > 10.1}; const s = curva(S3, t); return {p: T3.em(s), g: T3.rumo(clamp(s, 0.13, fim3 - 0.2)), s, ver: true}; };
export const lanternaEm = (t: number) => { if (t < 4.75) return 0; if (t < 5) return Math.sin((t - 4.75) * 90) > 0 ? 0.9 : 0.1; if (t > 23.45) return 0; const f = t > 10.98 && t < 11.24 ? (Math.sin(t * 70) > 0 ? 0.75 : 0.12) : 1; return f * (0.94 + 0.06 * Math.sin(t * 31)); };
/** câmera: chaves de ângulo (0 = de frente para a casa, positivo = da direita), altura, distância, abertura e quanto olha adiante */
const CAM: [number, number, number, number, number, number, number, number][] = [ // t, ângulo, altura(graus), distância, abertura, peso no herói, adiante x, subir
  [0, 24, 5, 33, 34, 0, 0, 0], [3.2, 9, 4, 24, 34, 0.06, 0, 0], [5.4, 20, 5, 7.2, 36, 1, 0.5, 1.15], [7.3, 58, 5, 4.7, 40, 1, -0.6, 1.25], [8.7, 52, 5, 4.5, 40, 1, -0.5, 1.25], [10.2, 34, 4, 4.4, 38, 1, -0.4, 1.25], [11.1, -52, 4, 4.3, 40, 1, 0.7, 1.3], [11.75, -24, 2, 3.7, 36, 1, 0.6, 1.35], [12.7, 6, 6, 6.6, 42, 1, 0.4, 1.0], [14.4, -14, 12, 7.6, 44, 1, -0.6, 1.1], [16, -30, 9, 7.2, 46, 1, 0.8, 0.9], [17.4, 12, 13, 7.4, 46, 1, 1.0, 0.8], [19, 34, 7, 7.2, 46, 1, -1.4, 0.95], [20.6, 22, 6, 7.6, 46, 1, -1.3, 0.95], [22, 14, 7, 9.4, 42, 1, -1.0, 1.1], [23.6, 4, 5, 6.2, 38, 1, 0.1, 0.95], [27.4, -3, 3, 4.5, 36, 1, 0.45, 0.95], [31, -4, 3, 4.3, 36, 1, 0.55, 0.98]];
const col = (i: number): Chave[] => CAM.map((c) => [c[0], c[i]]); const COLS = [1, 2, 3, 4, 5, 6, 7].map(col);
export const camera = (t: number, c: THREE.PerspectiveCamera) => {
  const v = COLS.map((k) => curva(k, t)); const f = [0, 0, 0]; let w = 0; for (let i = -6; i <= 6; i++) { const k = 7 - Math.abs(i), p = heroi(clamp(t + i * 0.06, 0, DUR)).p; w += k; for (let e = 0; e < 3; e++) f[e] += p[e] * k; } const F = [0.5, 3.6, 0]; const q = v[4]; const foco = new THREE.Vector3(lerp(F[0], f[0] / w + v[5], q), lerp(F[1], f[1] / w + v[6], q), lerp(F[2], (f[2] / w) * 0.7, q));
  const a = (v[0] * Math.PI) / 180, e = (v[1] * Math.PI) / 180; const corre = pertoDe(t, 12.3, 22, 0.6), sus = pertoDe(t, 11.3, 11.9, 0.08); foco.y += Math.sin(t * 1.1) * 0.03 + corre * Math.sin(t * 13) * 0.018; foco.x += Math.sin(t * 0.8 + 1) * 0.04 + sus * Math.sin(t * 60) * 0.02;
  c.position.set(foco.x + Math.sin(a) * Math.cos(e) * v[2], Math.max(0.35, foco.y + Math.sin(e) * v[2]), foco.z + Math.cos(a) * Math.cos(e) * v[2]); c.lookAt(foco); c.rotateZ(corre * Math.sin(t * 1.9) * 0.022); c.fov = v[3]; c.updateProjectionMatrix();
};
/** adereços: cadeira derrubada pelo fugitivo, panelas que caem, porta do depósito */
export const CADEIRA = 16.75, PANELAS = 20.15, PORTA = 22.95;
/** instantes dos pés no chão, para o som */
export const passos = () => { const R: {t: number; quem: string; x: number; forca: number}[] = []; const varre = (quem: string, A: Ato[], S: (t: number) => number, x: (t: number) => number) => { for (let i = 0; i < A.length; i++) { const a = A[i]; if (!a.anda) continue; const f = A[i + 1]?.t ?? DUR; let u = Math.floor((S(a.t) / a.anda) * 2); for (let t = a.t; t < f; t += 1 / 240) { const n = Math.floor((S(t) / a.anda) * 2); if (n > u) { u = n; R.push({t, quem, x: x(t), forca: /Walk/.test(a.clipe) ? 0.5 : 1}); } } } }; varre('h', ATOS_H, (t) => heroi(t).s, (t) => heroi(t).p[0]); varre('p', ATOS_P, (t) => vulto(t).s, (t) => vulto(t).p[0]); return R.sort((a, b) => a.t - b.t); };
void suave;
