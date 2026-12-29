// Peças da encenação: contexto de cena, onde cada um fica, atuação de uma fala, gestos e ações que se repetem (abraço, vassoura, louça, porta).
import * as THREE from 'three';
import {MESA, PIA} from './cozinha';
import {AtorD, clamp, COLO, Direcao, GENTE, lerp, PI, rnd, SOSSEGO, suave, Vec} from './direcao';
import {Camera} from './palco';
import {macaneta} from './sala';
import {Fala, TL} from './tempo';
export type Ctx = {D: Direcao; A: Record<string, AtorD>; t0: number; t1: number; m: (n: string) => number; fs: Fala[]; ia: (q: string, i?: number) => Fala};
export const ctx = (D: Direcao, nome: string): Ctx => { const c = TL.cenas.find((x) => x.nome === nome)!, fs = TL.falas.filter((f) => f.cena === nome); return {D, A: D.A, t0: c.t0, t1: c.t1, fs, m: (n) => { const v = TL.marcas[`${nome}.${n}`]; if (v === undefined) throw new Error(`marca ${nome}.${n}`); return v; }, ia: (q, i = 0) => { const f = fs.filter((x) => x.q === q)[i]; if (!f) throw new Error(`fala ${nome} ${q} ${i}`); return f; }}; };
export const cam = (pos: Vec, alvo: Vec, fov: number, o: Partial<Camera> = {}): Camera => ({pos, alvo, fov, ...o});
export const FILHOS = GENTE.filter((q) => q !== 'sonnet');
/** hora em que uma palavra da fala é dita */
export const quando = (f: Fala, w: string) => { const i = f.tx.split(/\s+/).findIndex((x) => x.replace(/[^\p{L}\d]/gu, '').toLowerCase() === w); if (i < 0) throw new Error(`palavra ${w}`); return f.t + (f.pal?.[i] ?? f.d * 0.5); };
/** ponto à frente de um lugar: f para a frente, e para a esquerda de quem olha para o giro g */
export const frenteDe = (x: number, z: number, g: number, f: number, e = 0, y = 0): Vec => [x + Math.sin(g) * f + Math.cos(g) * e, y, z + Math.cos(g) * f - Math.sin(g) * e];

// ---------------------------------------------------------------- mãos
type L = 'E' | 'D'; const S = (l: L) => (l === 'E' ? 1 : -1);
/** a enciclopédia no braço esquerdo, a mão por baixo e a capa para a frente */
export const livro = (a: AtorD, t: number, d = 0) => a.palma(t, 'E', [0.1, 0.29, 0.395], [0, 0.25, -1], [-1, 0.3, 0], {d, fecha: 0.3}).segura(t, 'E', 'livro');
/** mãos de descanso, do jeito de cada um e do que cada um está segurando */
export const descansa = (a: AtorD, t: number, d = 0.5) => {
  const sentado = a.lugar.em(t)[1] > 0.15 && !a.noAlto(t), e = a.segE.em(t), q = a.segD.em(t);
  if (a.id === 'sonnet') return a.mao(t, 'ED', [0.3, 0.36, 0.22], d);
  if (e === 'livro') return livro(a, t, d).palma(t, 'D', sentado ? [-0.17, 0.33, 0.3] : [-0.27, 0.3, 0.13], [0.6, -0.5, -0.4], [0.2, -0.6, 0.7], {d, fecha: 0.4});
  const p: Vec = sentado ? COLO : a.id === 'qwen' ? [0.27, 0.36, 0.2] : [0.27, 0.3, 0.14]; a.mao(t, 'E', p, d); return a.mao(t, 'D', q === 'biscoito' ? [-0.2, 0.42, 0.36] : [-p[0], p[1], p[2]], d);
};
const G: Record<string, (a: AtorD, t: number, l: L, d: number) => unknown> = {
  /** uma mão aberta para cima, contando a história */
  explica: (a, t, l, d) => a.palma(t, l, [S(l) * 0.36, 0.55, 0.4], [0, 1, 0.3], [S(l) * 0.25, 0.1, 1], {d, fecha: 0.16, e: 'mola'}),
  /** mão no peito: "eu?" */
  peito: (a, t, l, d) => a.palma(t, l, [S(l) * 0.06, 0.45, a.segE.em(t) === 'livro' ? 0.42 : 0.3], [0, 0, -1], [-S(l), 0.4, 0], {d, fecha: 0.12}),
  cintura: (a, t, l, d) => a.palma(t, l, [S(l) * 0.29, 0.34, 0.1], [-S(l), -0.1, 0], [-S(l) * 0.2, -0.4, 0.9], {d, fecha: 0.9}),
  /** mão espalmada: "calma aí" */
  calma: (a, t, l, d) => a.palma(t, l, [S(l) * 0.33, 0.62, 0.4], [0, 0.1, 1], [S(l) * 0.15, 1, 0.1], {d, fecha: 0.08, e: 'mola'}),
};
const DUAS: Record<string, (a: AtorD, t: number, d: number) => unknown> = {
  /** "sei lá": palmas para cima e ombros subindo */
  ombros: (a, t, d) => { for (const l of ['E', 'D'] as L[]) a.palma(t, l, [S(l) * 0.43, 0.5, 0.29], [0, 1, 0.35], [S(l) * 0.7, 0.25, 0.6], {d, fecha: 0.06, e: 'mola'}); a.corpo(t, {pula: 0.02}, 0.2).corpo(t + 0.5, {pula: 0}, 0.4); },
  /** contando nos dedos da outra mão */
  conta: (a, t, d) => { a.palma(t, 'E', [0.17, 0.48, 0.36], [0, 1, 0.3], [-0.7, 0.1, 0.7], {d, fecha: 0.1}).mao(t, 'D', [-0.1, 0.6, 0.4], d); a.dedoD.poe(t + 0.05, 1, 0.16); },
  /** mãos para o alto, palmas para a frente */
  medo: (a, t, d) => { for (const l of ['E', 'D'] as L[]) a.palma(t, l, [S(l) * 0.41, 0.7, 0.24], [0, 0, 1], [S(l) * 0.2, 1, 0], {d, fecha: 0.05, e: 'mola'}); },
  garganta: (a, t, d) => { for (const l of ['E', 'D'] as L[]) a.palma(t, l, [S(l) * 0.13, 0.52, 0.29], [-S(l) * 0.3, 0.1, -1], [-S(l), 0.35, 0], {d, fecha: 0.35}); },
};
/** um gesto pelo nome; quem está com uma mão ocupada usa a outra */
export const gesto = (a: AtorD, t: number, nome: string, d = 0.34) => {
  const e = !a.segE.em(t), q = !a.segD.em(t); if (DUAS[nome] && e && q) { DUAS[nome](a, t, d); return a; } const l: L = q ? 'D' : 'E'; if (!e && !q) return a;
  (G[nome] ?? G.explica)(a, t, l, d); if (e && q && nome !== 'cintura' && nome !== 'calma') G.cintura(a, t, 'E', d); return a;
};
const FALA: Record<string, string[]> = {haiku: ['explica', 'peito', 'ombros'], glm: ['explica', 'calma', 'peito'], deepseek: ['explica', 'conta', 'ombros'], qwen: ['ombros', 'explica', 'medo'], mimo: ['explica', 'ombros', 'peito'], luna: ['ombros', 'peito'], sonnet: ['explica', 'ombros']};

// ---------------------------------------------------------------- lugares
/** os seis no lugar: três no sofá, a caçula no braço do sofá, um em pé de cada lado */
export const casa = (c: Ctx, t: number, so: string[] = FILHOS) => {
  const {D} = c; for (const q of GENTE) if (!so.includes(q)) D.some(q, t); const p = (q: string, f: () => void) => { if (so.includes(q)) f(); };
  p('haiku', () => D.senta('haiku', t, -0.82)); p('deepseek', () => D.senta('deepseek', t, -0.06)); p('mimo', () => { D.senta('mimo', t, 0.65).segura(t, 'D', 'biscoito'); descansa(D.A.mimo, t, 0); }); p('luna', () => D.senta('luna', t, 1.33, {y: 0.68, z: -0.6, giro: -0.12}));
  p('glm', () => { D.emPe('glm', t, [-1.92, 0, -0.32], 0.5).segura(t, 'E', 'livro'); descansa(D.A.glm, t, 0); }); p('qwen', () => { D.emPe('qwen', t, [2.06, 0, -0.2], -0.55); descansa(D.A.qwen, t, 0); });
};
/** quem fala atua (rosto, olhar, gesto); quem ouve vira para olhar, cada um no seu tempo. gesto null = a cena cuida das mãos */
export const atua = (c: Ctx, f: Fala, o: {gesto?: string | null; poses?: string[]} = {}) => {
  const a = c.A[f.q!], fim = f.t + f.d, s = f.t + Math.min(0.3, f.d * 0.1), e = fim - 0.05, ge = o.gesto === undefined ? f.gesto : o.gesto; a.olha(Math.max(c.t0 + 0.002, f.t - 0.055), f.alvo ?? 'camera', 0).cara(Math.max(c.t0 + 0.002, f.t - 0.1), f.cara ?? 'normal', 0.22).cara(fim + 0.3, SOSSEGO[a.id], 0.5); const env = (u: number, r = 0.3) => suave(clamp(Math.min(u / r, (e - s - u) / r)));
  if (ge === 'dedo') { const l: L = a.segD.em(s) ? 'E' : 'D'; a.dedoAlto(s, l, 0.34); a.extra(s, e, (u, p) => { const k = env(u), m = l === 'D' ? p.md : p.me, v: Vec = [m[0] + Math.sin(u * 7) * 0.025 * k, m[1] + Math.abs(Math.sin(u * 5)) * 0.025 * k, m[2] + 0.03 * k]; if (l === 'D') p.md = v; else p.me = v; }); descansa(a, e); }
  else if (ge === 'abre') {
    // o gesto muda de jeito a cada ideia: ninguém fica de braço aberto a fala inteira
    const P = o.poses ?? FALA[a.id], n = Math.max(1, Math.round((e - s) / 1.75)), i0 = Math.floor(f.t * 7) % P.length; for (let i = 0; i < n; i++) gesto(a, s + (i * (e - s)) / n, P[(i0 + i) % P.length], i ? 0.42 : 0.34);
    a.extra(s, e, (u, p) => { const k = env(u); p.pula += Math.abs(Math.sin(u * 5)) * 0.008 * k; p.cr += Math.sin(u * 3.4) * 0.05 * k; const v = Math.sin(u * 5.3) * 0.022 * k; p.md = [p.md[0], p.md[1] + v, p.md[2]]; if (!p.segE) p.me = [p.me[0], p.me[1] + Math.sin(u * 5.3 + 0.6) * 0.022 * k, p.me[2]]; }); descansa(a, e);
  }
  else if (ge === 'corta') { a.extra(s, e, (u, p) => { const k = env(u, 0.22), w = 0.5 - 0.5 * Math.cos(u * 6.6); p.me = [lerp(p.me[0], lerp(0.06, 0.44, w), k), lerp(p.me[1], 0.55, k), lerp(p.me[2], 0.42, k)]; p.md = [lerp(p.md[0], lerp(-0.06, -0.44, w), k), lerp(p.md[1], 0.5, k), lerp(p.md[2], 0.4, k)]; p.frente += 0.08 * k; }); }
  else if (ge === 'pastel') { a.mao(s, 'D', [-0.38, 0.5, 0.34], 0.36, 'mola'); if (!a.segE.em(s)) G.cintura(a, s, 'E', 0.4); a.extra(s, e, (u, p) => { const k = env(u); p.md = [p.md[0], p.md[1] + Math.sin(u * 6) * 0.03 * k, p.md[2] + Math.cos(u * 4) * 0.02 * k]; }); descansa(a, e); }
  else if (ge === 'mesa') { naMesa(c, a, s); a.corpo(s, {frente: 0.16}, 0.45).corpo(e, {frente: 0}, 0.6); descansa(a, e); }
  if (f.k === 'P') return; if (f.q !== 'sonnet' && c.A.sonnet.lugar.em(f.t)[1] > -5) c.A.sonnet.olha(f.t + 0.12, f.q!, 0.4); FILHOS.forEach((q, i) => { if (q !== f.q && c.A[q].lugar.em(f.t)[1] > -5) c.A[q].olha(f.t + 0.1 + rnd(i + f.t) * 0.45, f.q!, 0.45); });
};
/** a mãe apoia as duas palmas no tampo da mesa da cozinha */
export const naMesa = (c: Ctx, a: AtorD, t: number, d = 0.4) => { for (const l of ['E', 'D'] as L[]) a.apoia(t, l, [0.47, MESA + 0.006, 0.03 + S(l) * 0.22], [0, -1, 0], {d, cima: [-1, 0, -S(l) * 0.25], fecha: 0.05}); return a; };
/** todos fazem a mesma coisa, cada um no seu tempo */
export const todos = (c: Ctx, t: number, f: (a: AtorD, t: number, i: number) => void, passo = 0.3) => FILHOS.forEach((q, i) => f(c.A[q], t + rnd(i * 5.3 + t) * passo, i));

// ---------------------------------------------------------------- ações com contato
/** segura uma coisa pelos dois lados, uma palma de frente para a outra: meio = centro dela na sala, larg = metade da largura onde as mãos encostam */
export const doisLados = (a: AtorD, t: number, meio: (t: number) => Vec, larg: number, {d = 0.35, sobe = 0} = {}) => {
  for (const l of ['E', 'D'] as L[]) { const s = S(l); a.apoia(t, l, (tt) => { const m = meio(tt), e = a.dir(tt, [1, 0, 0]); return [m[0] + s * larg * e[0], m[1] + sobe, m[2] + s * larg * e[2]]; }, (tt) => a.dir(tt, [-s, 0, 0]), {d, cima: (tt) => a.dir(tt, [0, 0.4, 1]), fecha: 0.12}); } return a;
};
/** onde a bola foi parar: atrás do sofá */
export const BOLA_SOFA: Vec = [-0.5, 0.14, -1.55];
/** a caçula tira o caco da mochila: a mão vai às costas, pega e volta com ele de frente para quem olha */
export const tiraCaco = (c: Ctx, t: number, p: Vec = [0.34, 0.52, 0.38]) => c.A.luna.mao(t - 0.62, 'E', [0.27, 0.42, -0.2], 0.34).segura(t - 0.24, 'E', 'caco').mao(t - 0.2, 'E', p, 0.46, 'mola').mostra(t - 0.24, 'E', 'camera');
/** a mãe chega da rua: empurra a porta pela maçaneta, do lado de fora, e entra andando até o lugar dela. Uma ação só, em quantos planos a cena quiser */
export const chegaMae = (c: Ctx, t: number, ate: Vec, giro: number, o: {pausa?: number} = {}) => {
  const {D} = c, M = D.A.sonnet, p = o.pausa ?? 0, k = (x: number) => D.porta.em(x)[0]; D.porta.poe(t, 0, 0).poe(t + 0.08, 0.4, 0.95).poe(t + 1.0, 1, 0.8, 'sai');
  D.emPe('sonnet', t, [2.58, 0, -3.24], 0).cara(t, 'feliz', 0).apoia(t, 'D', (x) => macaneta(k(x)), (x) => { const a = 1.55 * k(x); return [Math.sin(a), 0, Math.cos(a)]; }, {d: 0, cima: [0.3, 1, 0], raio: 0.04, fecha: 0.5}); M.mao(t, 'E', [0.3, 0.36, 0.22], 0);
  M.vai(t + 0.1, [2.62, 0, -2.84], 0, 0.95).mao(t + 1.12, 'D', [-0.3, 0.36, 0.22], 0.4); const fim = M.anda(t + 1.1 + p, [[2.7, 0, -2.4], ate], {vel: 1.25, giro}); D.fixa(t, fim + 0.05, 'sonnet'); return fim;
};
/** abraço no chão: a mãe se inclina, as mãos dela vão às costas da filha e a filha encosta o rosto na barriga dela */
export const abraca = (c: Ctx, t: number, fim: number, q: string, x: number, z: number, g: number, d = 0.45) => {
  const {D, A} = c, M = A.sonnet, F = A[q], dist = 0.71; D.aperta(t, fim, ['sonnet', q], -0.16); D.fixa(t, fim, 'sonnet', q); const [fx, , fz] = frenteDe(x, z, g, dist);
  if (d <= 0) { D.emPe('sonnet', t, [x, 0, z], g); D.emPe(q, t, [fx, 0, fz], g + PI); } M.corpo(t, {frente: 0.24}, d).olha(t, (u) => { const p = F.cabeca(u); return [p[0], p[1] - 0.05, p[2]]; }, d); F.olha(t, (u) => { const p = M.cabeca(u); return [p[0], p[1], p[2]]; }, d);
  for (const l of ['E', 'D'] as L[]) { const s = S(l); M.apoia(t, l, (u) => F.no(u, [-s * 0.2, q === 'luna' ? 0.68 : 0.46, q === 'luna' ? -0.13 : -0.22]), (u) => F.dir(u, [s * 0.35, 0, 1]), {d, cima: (u) => F.dir(u, [s, 0.25, 0]), fecha: 0.2}); F.apoia(t, l, (u) => M.no(u, [-s * 0.27, 0.34, 0.24]), (u) => M.dir(u, [s * 0.5, 0, -1]), {d, cima: (u) => M.dir(u, [-s * 0.5, 0.5, 0]), fecha: 0.15}); }
};
/** cabo inclinado: posição do pé, direção do cabo e o giro da vassoura para o objeto */
const emPeNoCabo = (pe: Vec, topo: Vec, lado: Vec) => { const u = new THREE.Vector3(topo[0] - pe[0], topo[1] - pe[1], topo[2] - pe[2]), h = u.length(); u.normalize(); const x = new THREE.Vector3(...lado).addScaledVector(u, -new THREE.Vector3(...lado).dot(u)).normalize(), q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, u, new THREE.Vector3().crossVectors(x, u))); return {h, u: u.toArray() as Vec, q: q.toArray() as [number, number, number, number]}; };
/** cada um com a sua vassoura: o pé dela varre de um lado para o outro, o cabo passa por fora da cabeça e as duas mãos seguram nele */
export const varrendo = (c: Ctx, t: number, fim: number, quem: string[], lugar: Record<string, [number, number, number]>, {poe = true, quieto = false, m = 1, mexe}: {poe?: boolean; quieto?: boolean; /** lado do cabo: 1 = direita */ m?: number; /** muda o caminho da vassoura no meio da ação */ mexe?: (t: number, pe: Vec, topo: Vec) => [Vec, Vec]} = {}) => {
  const {D, A} = c; quem.forEach((q, i) => {
    const [x, z, g] = lugar[q], a = A[q], w = 3.9 + i * 0.3, e = a.escala, onde = (u: number) => (quieto ? Math.sin(u * 0.9 + i) * 0.01 : Math.sin(u * w + i) * 0.15); if (poe) { D.emPe(q, t, [x, 0, z], g); a.cara(t, ['tedio', 'triste', 'bravo', 'culpado', 'desconfiado', 'feliz'][i % 6], 0); }
    const cabo = (tt: number) => { const u = tt - t, s = onde(u), p = a.base(tt), pe = frenteDe(p.x, p.z, g, 0.54 * e, m * (0.1 + s), 0.012), topo = frenteDe(p.x, p.z, g, 0.27 * e, m * (-0.46 * e + s * 0.35), 0.76 * e); const [b0, b1] = mexe ? mexe(tt, pe, topo) : [pe, topo]; return {pe: b0, ...emPeNoCabo(b0, b1, [Math.cos(g), 0, -Math.sin(g)])}; }, no = (tt: number, k: number) => { const b = cabo(tt); return {p: [0, 1, 2].map((j) => b.pe[j] + b.u[j] * b.h * k) as Vec, eixo: b.u}; };
    D.coisa('vassoura', t, fim, (_, tt) => { const b = cabo(tt); return {p: b.pe, q: b.q, s: b.h / 1.05}; }, `vassoura_${q}`); const alto: L = m > 0 ? 'D' : 'E', baixo: L = m > 0 ? 'E' : 'D'; a.agarra(t, alto, (tt) => no(tt, 0.72), {d: 0, raio: 0.016}).agarra(t, baixo, (tt) => no(tt, 0.46), {d: 0, raio: 0.016}); if (quieto) return; a.olha(t, (tt) => cabo(tt).pe, 0);
    a.extra(t, fim, (u, p) => { p.lado += Math.sin(u * w + i) * 0.05; p.giro += Math.sin(u * w + i) * 0.07 * m; p.frente += 0.1; }); for (let u = t + 0.3 + i * 0.13; u < fim - 0.3; u += 0.8) D.jorra(u, (tt) => { const p = cabo(tt).pe; return [p[0], 0.04, p[2]]; }, {cor: ['#e9d8b8', '#d8c096'], n: 7, vel: 0.35, sobe: 0.5, g: 0.8, dur: 0.7, tam: 0.008});
  });
};
/** lavando de verdade: em cima do caixote, de frente para a cuba, o prato numa mão e a esponja esfregando nele com a outra */
export const lavaPrato = (c: Ctx, q: string, t: number, fim: number, o: {x?: number; g?: number; cara?: string} = {}) => {
  const {D, A} = c, {x = -0.3, g = 2.42} = o, z = -1.66, a = A[q]; D.emPe(q, t, [x, 0.3, z], g); a.caixas.push({t0: t, t1: fim}); if (o.cara) a.cara(t, o.cara, 0); D.coisa('caixote', t, fim, () => ({p: [x, 0.15, z], r: [0, 0.12, 0], s: 1}), `caixote_${q}`);
  const N = new THREE.Vector3(0.12, 0.5, 0.86).normalize(), U = new THREE.Vector3(1, 0, 0).addScaledVector(N, -N.x).normalize(), W = new THREE.Vector3().crossVectors(N, U); const P = (tt: number): Vec => [PIA[0] - 0.04 + Math.sin((tt - t) * 1.1) * 0.015, 1.07 + Math.sin((tt - t) * 1.7) * 0.012, PIA[2] + 0.17];
  a.segura(t, 'E', 'prato').pega(t, 'E', P, 0).mostra(t, 'E', (tt) => { const p = P(tt); return [p[0] + N.x * 3, p[1] + N.y * 3, p[2] + N.z * 3]; });
  a.segura(t, 'D', 'esponja').apoia(t, 'D', (tt) => { const p = P(tt), k = (tt - t) * 8.2, u = Math.cos(k) * 0.042, w = Math.sin(k) * 0.036; return [0, 1, 2].map((i) => p[i] + N.getComponent(i) * 0.02 + U.getComponent(i) * u + W.getComponent(i) * w) as Vec; }, [-N.x, -N.y, -N.z], {d: 0, cima: [-0.75, 0.2, -0.6]});
  a.olha(t, P, 0); for (let u = t + 0.25; u < fim - 0.3; u += 0.55) D.jorra(u, (tt) => { const p = P(tt); return [p[0], p[1], p[2] + 0.03]; }, {cor: ['#ffffff', '#dff2ff'], n: 5, vel: 0.22, sobe: 0.5, g: 1.6, dur: 0.6, tam: 0.009});
};
