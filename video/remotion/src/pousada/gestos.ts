// Gestos: cada personagem tem os seus para falar e para escutar. Mãos em medidas do corpo de altura 1: para fora, altura a partir do chão, para a frente.
import {lerp, rampa, rnd, V3} from './obra';
export type Gesto = {R?: V3; L?: V3; /** corpo para a frente */ lean?: number; /** corpo para o lado */ lado?: number; /** joelho dobrado */ baixa?: number; /** cabeça: lado, cima, tombada */ cab?: V3};
const s = Math.sin, dois = (a: number, b: number, c: number): Gesto => ({R: [a, b, c], L: [a, b, c]});
export const G: Record<string, (u: number) => Gesto> = {
  solto: () => ({}),
  dedo: (u) => ({R: [0.46, 1.86 + 0.07 * s(u * 9), 0.34], L: [0.27, 1.08, 0.04], lean: 0.07, cab: [0, 0.1, 0.08]}),
  testa: () => ({R: [0.44, 2.16, 0.04], L: [0.58, 1.42, 0.12], lean: -0.13, cab: [0.25, 0.3, 0.2]}),
  peito: (u) => ({R: [-0.03, 1.42, 0.25], L: [0.0, 1.35, 0.26], lean: 0.05 + 0.03 * s(u * 5), cab: [0, 0.15, -0.16]}),
  abre: (u) => ({R: [0.6, 1.8 + 0.07 * s(u * 7), 0.2], L: [0.6, 1.8 - 0.07 * s(u * 7), 0.2], lean: -0.07, cab: [0, 0.16, 0]}),
  oculos: (u) => ({R: [0.42, 1.92 + 0.012 * s(u * 12), 0.1], L: [-0.04, 1.2, 0.27], cab: [0, -0.1, 0.05]}),
  costas: (u) => ({R: [0.06, 1.05, -0.26], L: [0.05, 1.1, -0.27], lean: -0.05, baixa: 0.02 + 0.02 * s(u * 4), cab: [0, 0.14, 0]}),
  barriga: (u) => ({R: [0.08, 1.16 + 0.05 * s(u * 8), 0.3], L: [0.08, 1.16 - 0.05 * s(u * 8), 0.3], lean: -0.06}),
  calma: (u) => ({R: [0.24, 1.5 + 0.08 * s(u * 8), 0.5], L: [0.24, 1.5 - 0.08 * s(u * 8), 0.5], lean: -0.05, cab: [0.12 * s(u * 6), 0, 0]}),
  suor: (u) => ({R: [0.42, 2.12 + 0.05 * s(u * 5), 0.08], L: [0.26, 1.1, 0.04], lean: -0.05, cab: [0, 0.1, 0.1]}),
  cintura: () => ({R: [0.27, 1.08, 0.05], L: [0.27, 1.08, 0.05], lado: 0.05, cab: [0, 0.05, -0.14]}),
  continencia: () => ({R: [0.43, 2.08, 0.08], L: [0.2, 0.98, 0.0], lean: -0.05, cab: [0, 0.1, 0]}),
  pistola: (u) => ({R: [0.18, 1.52 + 0.05 * s(u * 9), 0.55], L: [0.18, 1.52 + 0.05 * s(u * 9 + 1), 0.55], lean: 0.1, lado: -0.05}),
  anota: (u) => ({R: [-0.02 + 0.04 * s(u * 17), 1.4, 0.34], L: [-0.03, 1.32, 0.36], lean: 0.05, cab: [0, -0.3, 0]}),
  boceja: (u) => ({R: [0.16, 1.56, 0.4], L: [0.5, 2.25 + 0.04 * s(u * 3), 0.0], lean: -0.12, cab: [0, 0.3, 0.16]}),
  ombros: () => ({R: [0.5, 1.5, 0.24], L: [0.5, 1.5, 0.24], lado: 0.06, baixa: 0.03, cab: [0, 0.05, 0.28]}),
  coca: (u) => ({R: [0.46 + 0.03 * s(u * 18), 2.16, 0.02], L: [0.2, 0.98, 0.04], lado: -0.04, cab: [-0.1, 0.05, -0.24]}),
  chapeu: (u) => ({R: [0.46, 2.26, 0.05], L: [0.27, 1.08, 0.02], lean: 0.12 + 0.03 * s(u * 3), cab: [0, -0.12, 0.14]}),
  floreio: (u) => ({R: [0.54 + 0.12 * s(u * 3.2), 1.56 + 0.2 * Math.cos(u * 3.2), 0.42], L: [0.06, 1.08, -0.25], lean: 0.1, lado: 0.06, cab: [0, 0.08, 0.14]}),
  bigode: (u) => ({R: [0.26 + 0.03 * s(u * 13), 1.6, 0.34], L: [-0.08, 1.3, 0.24], cab: [0.1, 0.08, -0.1]}),
  xale: () => ({R: [0.0, 1.46, 0.25], L: [0.0, 1.42, 0.27], lean: 0.05, cab: [0, 0.1, 0.16]}),
  tsc: (u) => ({R: [0.5 + 0.06 * s(u * 9), 1.88, 0.36], L: [0.28, 1.08, 0.04], lean: 0.1, cab: [0.14 * s(u * 9), 0, 0]}),
  bochechas: (u) => ({R: [0.3, 1.6, 0.26], L: [0.3, 1.6, 0.26], lado: 0.07 * s(u * 3.4), cab: [0, 0.1, 0.14 * s(u * 3.4)]}),
  nuca: (u) => ({R: [0.36, 1.84, -0.2], L: [0.18, 1.0, 0.05], lado: -0.05, cab: [0.24 + 0.05 * s(u * 4), -0.12, -0.12]}),
  cachecol: (u) => ({R: [0.09, 1.58 - 0.02 * s(u * 10), 0.24], L: [0.09, 1.58 + 0.02 * s(u * 10), 0.24], lean: -0.04, baixa: 0.03, cab: [0, -0.08, 0]}),
  polegar: () => ({R: [0.5, 1.66, 0.08], L: [0.27, 1.08, 0.04], lado: -0.07, cab: [0, 0.06, 0.12]}),
  cruza: () => ({R: [-0.16, 1.35, 0.25], L: [-0.15, 1.44, 0.29], lean: -0.05, cab: [0, 0.02, 0.1]}),
  queixo: () => ({R: [0.13, 1.52, 0.33], L: [-0.12, 1.36, 0.25], cab: [0.05, -0.02, 0.14]}),
  tempora: (u) => ({R: [0.44, 2.04 + 0.02 * s(u * 14), 0.12], L: [-0.1, 1.34, 0.26], cab: [0, 0.16, -0.12]}),
  esconde: (u) => ({R: [0.04, 1.34, 0.4], L: [0.02, 1.12, 0.42], lean: 0.09, baixa: 0.04, lado: 0.03 * s(u * 5)}),
  olhos: (u) => ({R: [0.22, 1.56 + 0.02 * s(u * 15), 0.36], L: [0.22, 1.56 - 0.02 * s(u * 15), 0.36], lean: 0.1, baixa: 0.04 + 0.015 * s(u * 15), cab: [0, -0.16, 0]}),
  susto: (u) => ({R: [0.52, 2.02 + 0.02 * s(u * 34), 0.1], L: [0.52, 2.02 + 0.02 * s(u * 34 + 2), 0.1], lean: -0.2, baixa: 0.05, cab: [0, 0.06, 0]}),
  punhos: (u) => ({R: [0.32, 1.28 + 0.05 * s(u * 22), 0.28], L: [0.32, 1.28 - 0.05 * s(u * 22), 0.28], lean: 0.19, cab: [0.05 * s(u * 11), 0, 0]}),
  briga: (u) => ({R: [0.2, 1.6 + 0.22 * s(u * 10), 0.46], L: [0.24, 1.6 - 0.22 * s(u * 10), 0.4], lean: 0.24 + 0.06 * s(u * 6), cab: [0.09 * s(u * 12), 0, 0]}),
  palmas: (u) => ({R: [0.03 + 0.12 * Math.abs(s(u * 9)), 1.6, 0.4], L: [0.03 + 0.12 * Math.abs(s(u * 9)), 1.6, 0.4], baixa: 0.03 * Math.abs(s(u * 9)), cab: [0, 0.1, 0]}),
  triste: () => ({...dois(0.17, 0.98, 0.1), lean: 0.12, baixa: 0.03, cab: [0, -0.35, 0.06]}),
  preso: (u) => ({R: [0.52, 2.15 + 0.1 * s(u * 17), 0.12], L: [0.52, 2.15 - 0.1 * s(u * 17), 0.12], lado: 0.08 * s(u * 8), cab: [0.25 * s(u * 9), 0.1, 0]}),
  segurando: () => ({L: [0.28, 1.08, 0.03], lean: -0.09, cab: [0, 0.05, 0.08]}),
  alavanca: (u) => ({R: [0.44, lerp(2.0, 1.5, rampa(u, 0.35, 0.55)), 0.52], L: [0.06, 1.2, 0.4], lean: 0.1, baixa: 0.05 * rampa(u, 0.35, 0.55)}),
  embala: (u) => ({R: [-0.05, 1.32, 0.33], L: [-0.05, 1.4, 0.33], lado: 0.1 * s(u * 3), cab: [0, -0.24, 0.2 * s(u * 3)]}),
  sorrateiro: (u) => ({R: [0.17, 1.52 + 0.05 * s(u * 5.6), 0.36], L: [0.17, 1.52 - 0.05 * s(u * 5.6), 0.36]}),
  apavorado: (u) => ({R: [0.5, 2.2 + 0.08 * s(u * 15), 0.05], L: [0.5, 2.2 - 0.08 * s(u * 15), 0.05]}),
  tateia: (u) => ({R: [0.2 + 0.1 * s(u * 6), 1.6, 0.56], L: [0.2 + 0.1 * s(u * 6 + 2), 1.55, 0.56]}),
  assobia: (u) => ({R: [0.22, 1.54, 0.4], L: [0.24, 1.5, 0.4], lean: -0.08, lado: 0.06 * s(u * 6), cab: [0, 0.22, 0.12 * s(u * 6)]}),
};
const FALA: Record<string, string[]> = {sonnet: ['abre', 'testa', 'peito'], glm: ['dedo', 'oculos', 'costas'], mimo: ['calma', 'barriga', 'suor'], haiku: ['pistola', 'anota', 'continencia'], luna: ['ombros', 'coca', 'boceja'], deepseek: ['floreio', 'bigode', 'chapeu'], gemma: ['tsc', 'xale', 'bochechas'], qwen: ['nuca', 'polegar', 'cachecol'], dono: ['barriga', 'bigode', 'dedo'], vulto: ['solto']};
const OUVE: Record<string, string[]> = {sonnet: ['cintura', 'cruza', 'peito', 'solto'], glm: ['queixo', 'costas', 'oculos', 'cruza'], mimo: ['xale', 'barriga', 'solto', 'cruza'], haiku: ['anota', 'cintura', 'queixo', 'cruza'], luna: ['solto', 'coca', 'boceja', 'cruza'], deepseek: ['bigode', 'cruza', 'costas', 'queixo'], gemma: ['xale', 'cintura', 'queixo', 'solto'], qwen: ['cachecol', 'nuca', 'solto', 'cruza'], dono: ['barriga', 'costas', 'cintura'], vulto: ['solto']};
const HUMOR: Record<string, string> = {surpresa: 'susto', medo: 'susto', brava: 'punhos', chora: 'olhos', triste: 'triste', culpa: 'nuca', feliz: 'palmas'}; const PENSA = ['queixo', 'tempora', 'cruza'];
export type Estado = {q: string; /** relógio do filme, para o mesmo boneco não repetir a pose em toda cena */ T: number; t: number; fala?: {t: number; d: number; pensa?: boolean; n: number}; humor?: {t: number; c: string}; ordem?: {t: number; n: string}; bojo?: boolean; quieto?: boolean};
/** gesto da hora e quando ele começou */
export const qual = (e: Estado): {n: string; t: number} => {
  if (e.ordem) return e.ordem; const h = e.q.charCodeAt(0) + e.q.length * 3;
  if (e.fala) { const P = e.fala.pensa ? 2.3 : 1.7, k = Math.floor((e.t - e.fala.t) / P), L = e.fala.pensa ? PENSA : FALA[e.q] ?? FALA.vulto; return {n: L[(h + e.fala.n + k) % L.length], t: e.fala.t + k * P}; }
  if (e.humor && HUMOR[e.humor.c] && e.t - e.humor.t < 1.7) return {n: HUMOR[e.humor.c], t: e.humor.t};
  const P = 2.3 + 0.9 * rnd(h), f = 3 * rnd(h + 5), k = Math.floor((e.T + f) / P), t = k * P - f - (e.T - e.t); if (e.quieto) return {n: 'solto', t}; if (e.bojo && k % 2) return {n: 'esconde', t}; const L = OUVE[e.q] ?? OUVE.vulto; return {n: L[(h + k + Math.floor(3 * rnd(k + h))) % L.length], t};
};
export type Postura = {R: V3; kR: number; L: V3; kL: number; lean: number; lado: number; baixa: number; cab: V3};
/** mistura os gestos do último terço de segundo, então nenhuma troca dá tranco */
export const postura = (de: (t: number) => Estado, t: number): Postura => {
  const r: Postura = {R: [0, 0, 0], kR: 0, L: [0, 0, 0], kL: 0, lean: 0, lado: 0, baixa: 0, cab: [0, 0, 0]}; let tot = 0; const N = 10; for (let i = 0; i < N; i++) { const a = qual(de(t - i * 0.034)), w = 0.35 + Math.sin(((i + 0.5) / N) * Math.PI), f = G[a.n]; if (!f) throw new Error(`gesto que não existe: ${a.n}`); const x = f(t - a.t); tot += w; r.lean += w * (x.lean ?? 0); r.lado += w * (x.lado ?? 0); r.baixa += w * (x.baixa ?? 0); for (let e = 0; e < 3; e++) r.cab[e] += w * (x.cab?.[e] ?? 0); if (x.R) { r.kR += w; for (let e = 0; e < 3; e++) r.R[e] += w * x.R[e]; } if (x.L) { r.kL += w; for (let e = 0; e < 3; e++) r.L[e] += w * x.L[e]; } }
  for (let e = 0; e < 3; e++) { r.cab[e] /= tot; r.R[e] /= r.kR || 1; r.L[e] /= r.kL || 1; }
  // mão na frente do corpo para no queixo; para subir mais, só pelo lado da cabeça e atrás da linha do rosto (os dedos passam 25 cm do pulso)
  for (const p of [r.R, r.L]) { if (p[2] > -0.1) p[1] = Math.min(p[1], lerp(1.36, 3, Math.pow(rampa(p[0], 0.26, 0.44), 2))); p[2] = Math.min(p[2], lerp(0.6, -0.12, rampa(p[1], 1.38, 1.66))); if (p[0] > 0.2) p[0] += 0.1 * rampa(p[1], 1.4, 1.75); } r.kR /= tot; r.kL /= tot; r.lean /= tot; r.lado /= tot; r.baixa /= tot; return r;
};
