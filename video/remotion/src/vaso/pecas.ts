// Peças da encenação: contexto de cena, onde cada um fica, atuação de uma fala e câmeras prontas.
import {AtorD, clamp, Direcao, GENTE, lerp, rnd, SOSSEGO, suave, Vec} from './direcao';
import {Camera} from './palco';
import {Fala, TL} from './tempo';
export type Ctx = {D: Direcao; A: Record<string, AtorD>; t0: number; t1: number; m: (n: string) => number; fs: Fala[]; ia: (q: string, i?: number) => Fala};
export const ctx = (D: Direcao, nome: string): Ctx => { const c = TL.cenas.find((x) => x.nome === nome)!, fs = TL.falas.filter((f) => f.cena === nome); return {D, A: D.A, t0: c.t0, t1: c.t1, fs, m: (n) => { const v = TL.marcas[`${nome}.${n}`]; if (v === undefined) throw new Error(`marca ${nome}.${n}`); return v; }, ia: (q, i = 0) => { const f = fs.filter((x) => x.q === q)[i]; if (!f) throw new Error(`fala ${nome} ${q} ${i}`); return f; }}; };
export const cam = (pos: Vec, alvo: Vec, fov: number, o: Partial<Camera> = {}): Camera => ({pos, alvo, fov, ...o});
export const FILHOS = GENTE.filter((q) => q !== 'sonnet');
/** hora em que uma palavra da fala é dita */
export const quando = (f: Fala, w: string) => { const i = f.tx.split(/\s+/).findIndex((x) => x.replace(/[^\p{L}\d]/gu, '').toLowerCase() === w); if (i < 0) throw new Error(`palavra ${w}`); return f.t + (f.pal?.[i] ?? f.d * 0.5); };
/** os seis no lugar: três no sofá, a caçula no braço do sofá, um em pé de cada lado */
export const casa = (c: Ctx, t: number, so: string[] = FILHOS) => { const {D} = c; for (const q of GENTE) if (!so.includes(q)) D.some(q, t); const p = (q: string, f: () => void) => { if (so.includes(q)) f(); };
  p('haiku', () => D.senta('haiku', t, -0.82)); p('deepseek', () => D.senta('deepseek', t, -0.06)); p('mimo', () => { D.senta('mimo', t, 0.65).mao(t, 'D', [-0.2, 0.42, 0.36], 0).segura(t, 'D', 'pastel'); }); p('luna', () => D.senta('luna', t, 1.33, {y: 0.68, z: -0.6, giro: -0.12}));
  p('glm', () => D.emPe('glm', t, [-1.92, 0, -0.32], 0.5).mao(t, 'E', [0.13, 0.42, 0.36], 0).mao(t, 'D', [-0.13, 0.4, 0.36], 0).segura(t, 'E', 'livro')); p('qwen', () => D.emPe('qwen', t, [2.06, 0, -0.2], -0.55).mao(t, 'ED', [0.2, 0.44, 0.3], 0)); };
const volta = (a: AtorD, t: number) => { if (a.id === 'mimo') a.mao(t, 'E', [0.17, 0.36, 0.3], 0.5).mao(t, 'D', [-0.2, 0.42, 0.36], 0.5); else if (a.id === 'glm') a.mao(t, 'E', [0.13, 0.42, 0.36], 0.5).mao(t, 'D', [-0.13, 0.4, 0.36], 0.5); else if (a.id === 'sonnet') a.mao(t, 'ED', [0.3, 0.36, 0.22], 0.5); else if (a.id === 'qwen') a.mao(t, 'ED', [0.2, 0.44, 0.3], 0.5); else a.mao(t, 'ED', [0.17, 0.36, 0.3], 0.5); };
/** quem fala atua (rosto, olhar, gesto); quem ouve vira para olhar, cada um no seu tempo */
export const atua = (c: Ctx, f: Fala) => {
  const a = c.A[f.q!], fim = f.t + f.d, s = f.t + Math.min(0.3, f.d * 0.1), e = fim - 0.05; a.olha(Math.max(c.t0 + 0.002, f.t - 0.14), f.alvo ?? 'camera', 0.4).cara(Math.max(c.t0 + 0.002, f.t - 0.1), f.cara ?? 'normal', 0.22).cara(fim + 0.3, SOSSEGO[a.id], 0.5); const env = (u: number, r = 0.3) => suave(clamp(Math.min(u / r, (e - s - u) / r)));
  if (f.gesto === 'dedo') { a.mao(s, 'D', [-0.37, 0.84, 0.2], 0.34, 'mola'); a.dedoD.poe(s + 0.05, 1, 0.16); a.extra(s, e, (u, p) => { const k = env(u); p.md = [p.md[0] + Math.sin(u * 7) * 0.03 * k, p.md[1] + Math.abs(Math.sin(u * 5)) * 0.03 * k, p.md[2] + 0.04 * k]; }); volta(a, e); }
  else if (f.gesto === 'abre') { if (a.id === 'glm') a.mao(s, 'D', [-0.44, 0.62, 0.34], 0.34, 'mola'); else a.mao(s, 'ED', [0.43, 0.6, 0.34], 0.34, 'mola'); a.extra(s, e, (u, p) => { p.pula += Math.abs(Math.sin(u * 5)) * 0.008 * env(u); p.cr += Math.sin(u * 3.4) * 0.05 * env(u); }); volta(a, e); }
  else if (f.gesto === 'corta') { a.extra(s, e, (u, p) => { const k = env(u, 0.22), w = 0.5 - 0.5 * Math.cos(u * 6.6); p.me = [lerp(p.me[0], lerp(0.02, 0.44, w), k), lerp(p.me[1], 0.56, k), lerp(p.me[2], 0.42, k)]; p.md = [lerp(p.md[0], lerp(-0.02, -0.44, w), k), lerp(p.md[1], 0.52, k), lerp(p.md[2], 0.4, k)]; p.frente += 0.08 * k; }); }
  else if (f.gesto === 'pastel') { a.mao(s, 'D', [-0.4, 0.47, 0.3], 0.36, 'mola'); a.extra(s, e, (u, p) => { const k = env(u); p.md = [p.md[0], p.md[1] + Math.sin(u * 6) * 0.03 * k, p.md[2] + Math.cos(u * 4) * 0.02 * k]; }); volta(a, e); }
  else if (f.gesto === 'mesa') { a.mao(s, 'ED', [0.2, 0.53, 0.46], 0.4).corpo(s, {frente: 0.14}, 0.45).corpo(e, {frente: 0}, 0.6); volta(a, e); }
  if (f.k === 'P') return; if (f.q !== 'sonnet' && c.A.sonnet.lugar.em(f.t)[1] > -5) c.A.sonnet.olha(f.t + 0.12, f.q!, 0.4); FILHOS.forEach((q, i) => { if (q !== f.q && c.A[q].lugar.em(f.t)[1] > -5) c.A[q].olha(f.t + 0.1 + rnd(i + f.t) * 0.45, f.q!, 0.45); });
};
/** todos fazem a mesma coisa, cada um no seu tempo */
export const todos = (c: Ctx, t: number, f: (a: AtorD, t: number, i: number) => void, passo = 0.3) => FILHOS.forEach((q, i) => f(c.A[q], t + rnd(i * 5.3 + t) * passo, i));
