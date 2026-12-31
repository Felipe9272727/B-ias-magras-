// Peças da encenação que se repetem: quem senta onde, quem fala com quem, câmera de fala, votação, voo até a piscina.
import {IDS, NOMES} from './atores';
import {angulo, AtorD, clamp, COLO, Direcao, GENTE, giroCab, lerp, onda, PI, rnd, SOSSEGO, suave, Vec} from './direcao';
import {MAR, naAguaEm, noMar, RODA} from './praia';
import {Camera} from './palco';
import {estadoEm, Fala, TelaT, TL} from './tempo';

export type Ctx = {D: Direcao; A: Record<string, AtorD>; nome: string; t0: number; t1: number; m: (n: string) => number; fs: Fala[]; ia: (q: string, i?: number) => Fala; nar: (i: number) => Fala; parte: number; tela: (tipo: string) => TelaT | undefined};
export const ctx = (D: Direcao, nome: string): Ctx => {
  const c = TL.cenas.find((x) => x.nome === nome)!; const fs = TL.falas.filter((f) => f.cena === nome);
  return {D, A: D.A, nome, t0: c.t0, t1: c.t1, fs, m: (n) => { const v = TL.marcas[`${nome}.${n}`]; if (v === undefined) throw new Error(`marca ${nome}.${n}`); return v; }, ia: (q, i = 0) => { const f = fs.filter((x) => x.q === q)[i]; if (!f) throw new Error(`fala ${nome} ${q} ${i}`); return f; }, nar: (i) => fs.filter((x) => x.k === 'N')[i], parte: estadoEm(c.t0 + 0.05).parte, tela: (tp) => TL.telas.find((x) => x.cena === nome && x.tipo === tp)};
};
export const cam = (pos: Vec, alvo: Vec, fov: number, o: Partial<Camera> = {}): Camera => ({pos, alvo, fov, ...o});
const X = RODA.x;
export const GERAL: Record<string, [Camera, Camera]> = {
  frente: [cam([X + 0.6, 1.7, 5.4], [X, 0.95, -1], 36, {abertura: 0.6}), cam([X - 0.2, 1.55, 4.6], [X, 0.98, -1], 36, {abertura: 0.6})], tudo: [cam([1.9, 2.6, 8.2], [0.3, 1.0, -1.6], 38, {abertura: 0.4}), cam([0.8, 2.3, 7.2], [0.1, 1.05, -1.6], 38, {abertura: 0.4})],
  esquerda: [cam([-3.6, 1.65, 3.7], [0.5, 0.92, -1.0], 38, {abertura: 0.7}), cam([-3.0, 1.5, 3.9], [0.3, 0.95, -1.0], 38, {abertura: 0.7})], direita: [cam([3.6, 1.7, 3.8], [-0.4, 0.92, -1.0], 38, {abertura: 0.7}), cam([2.9, 1.52, 4.1], [-0.3, 0.95, -1.0], 38, {abertura: 0.7})],
  alto: [cam([2.4, 4.3, 7.0], [0.1, 0.4, -1.4], 42, {abertura: 0.3}), cam([1.0, 3.8, 6.6], [0, 0.5, -1.4], 42, {abertura: 0.3})], mar: [cam([0.6, 1.2, -1.6], [-0.4, 0.42, -5.5], 46, {abertura: 0.6}), cam([0.0, 1.1, -1.8], [-0.42, 0.42, -5.5], 45, {abertura: 0.6})],
  mesa: [cam([-1.9, 1.5, 2.4], [-3.1, 0.62, -0.75], 34, {abertura: 0.8}), cam([-2.5, 1.35, 2.0], [-3.05, 0.66, -0.75], 34, {abertura: 0.8})], ceu: [cam([0.4, 1.0, 7.6], [0, 3.6, -8], 42, {abertura: 0.2}), cam([-0.2, 1.1, 7.0], [0, 4.1, -8], 42, {abertura: 0.2})],
};
/** com pouca gente na roda o plano aberto chega mais perto, para não sobrar areia vazia */
export const geral = (c: Ctx, t: number, k: string, d = 5) => { const z = vivos(c, t).length <= 3 && ['frente', 'tudo', 'esquerda', 'direita'].includes(k) ? 0.24 : 0, perto = (x: Camera): Camera => ({...x, pos: x.pos.map((p, i) => lerp(p, x.alvo[i], z)) as Vec}); c.D.viaja(t, perto(GERAL[k][0]), perto(GERAL[k][1]), d); };
export const vivos = (c: Ctx, t: number) => { const e = estadoEm(t + 0.01); return GENTE.filter((q) => !e.fora.includes(q)); };
/** arruma a praia: quem está no bolão senta na roda, quem saiu fica no mar */
export const roda = (c: Ctx, t: number, o: {so?: string[]} = {}) => { const e = estadoEm(t + 0.01), V = vivos(c, t); for (const q of GENTE) { const i = V.indexOf(q), k = e.fora.indexOf(q); if (o.so && !o.so.includes(q)) c.D.some(q, t); else if (i >= 0) c.D.senta(q, t, i, V.length); else if (k >= 0) c.D.boia(q, t, k).cara(t, k % 2 ? 'bravo' : 'tedio', 0); else c.D.some(q, t); } return V; };
export const emPe = (c: Ctx, q: string, t: number, p: Vec, giro = 0) => { const a = c.A[q]; a.zera(t).em(t, p, giro); a.olha(t, 'camera', 0); c.D.cad[q].poe(t, [0, -9, 0, 0, 0], 0); return a; };
/** a mão levanta um objeto para a câmera ver */
export const mostra = (c: Ctx, q: string, t: number, ate: number, obj = 'celular', alto = 0.66) => { const a = c.A[q]; a.segura(t, 'D', obj); a.extra(t, ate, (s, p) => { const k = suave(clamp(Math.min(s / 0.35, (ate - t - s) / 0.35))); p.md = [lerp(p.md[0], -0.3, k), lerp(p.md[1], alto + Math.sin(s * 4) * 0.015, k), lerp(p.md[2], 0.34, k)]; }); a.segura(ate, 'D', null); };
/** segura um copo ou taça na mão direita, em pé, sem tapar o rosto */
export const brinda = (c: Ctx, q: string, t: number, ate: number, obj = 'taca') => { const a = c.A[q]; a.segura(t, 'D', obj); a.extra(t, ate, (s, p) => { p.md = [-0.27, 0.5 + Math.sin(s * 1.9 + a.id.length) * 0.012, 0.3]; }); a.segura(ate, 'D', null); };
export const treme = (a: AtorD, t0: number, t1: number, f = 1) => a.extra(t0, t1, (s, p) => { p.lado += Math.sin(s * 47) * 0.012 * f; p.cr += Math.sin(s * 53) * 0.014 * f; });
export const danca = (c: Ctx, q: string, t0: number, t1: number, f = 1) => { const i = GENTE.indexOf(q); c.A[q].extra(t0, t1, (s, p) => { const k = clamp(Math.min(s / 0.4, (t1 - t0 - s) / 0.4)) * f, w = s * PI * 2 * 1.05 + (i % 2) * PI; p.pula += Math.abs(Math.sin(w)) * 0.07 * k; p.lado += Math.sin(w) * 0.13 * k; p.cr += Math.sin(w) * 0.14 * k; p.giro += Math.sin(w * 0.5) * 0.22 * k; p.me = [lerp(p.me[0], 0.4 + Math.sin(w) * 0.1, k), lerp(p.me[1], 0.86 + Math.sin(w + 0.6) * 0.12, k), lerp(p.me[2], 0.18, k)]; p.md = [lerp(p.md[0], -0.4 + Math.sin(w) * 0.1, k), lerp(p.md[1], 0.86 - Math.sin(w + 0.6) * 0.12, k), lerp(p.md[2], 0.18, k)]; }); };

// ---------------------------------------------------------------- atuação automática de uma fala
export const gesto = (c: Ctx, f: Fala) => {
  const a = c.A[f.q!], s = f.t + Math.min(0.35, f.d * 0.12), e = f.t + f.d - 0.1; const l0 = a.lugar.em(f.t); const agua = naAguaEm(l0[0], l0[1], l0[2]); const volta = (t: number) => a.mao(t, 'ED', l0[1] > 0.1 ? COLO : agua ? [0.42, 0.62, 0.24] : [0.34, 0.27, 0.1], 0.5);
  const env = (u: number, r = 0.3) => clamp(Math.min(u / r, (e - s - u) / r)); const g = f.gesto;
  if (g === 'aponta' && f.alvo) { a.aponta(s, f.alvo, {l: c.A[f.alvo].lugar.em(f.t)[0] >= l0[0] ? 'E' : 'D', d: 0.28, ate: e}); volta(e); }
  else if (g === 'leque') a.extra(s, e, (u, p) => { const k = env(u); p.md = [lerp(p.md[0], -0.24 + Math.sin(u * 17) * 0.07, k), lerp(p.md[1], 0.82, k), lerp(p.md[2], 0.38, k)]; p.me = [lerp(p.me[0], 0.24 - Math.sin(u * 17) * 0.07, k), lerp(p.me[1], 0.82, k), lerp(p.me[2], 0.38, k)]; p.cr += Math.sin(u * 9) * 0.08 * k; });
  else if (g === 'abre') { a.mao(s, 'ED', [0.46, 0.64, 0.42], 0.34, 'mola'); volta(e); }
  else if (g === 'peito') { a.mao(s, 'E', [0.03, 0.47, 0.29], 0.35); volta(e); }
  else if (g === 'mao') mostra(c, f.q!, s, e, 'celular');
  else if (g === 'dedao') a.extra(s, e, (u, p) => { const k = env(u); p.md = [lerp(p.md[0], -0.16 + Math.sin(u * 8) * 0.02, k), lerp(p.md[1], 0.62 + Math.abs(Math.sin(u * 4)) * 0.05, k), lerp(p.md[2], 0.42, k)]; p.me = [lerp(p.me[0], 0.1, k), lerp(p.me[1], 0.56, k), lerp(p.me[2], 0.4, k)]; p.cp += 0.1 * k; });
  else if (g === 'celular') { a.segura(f.t - 0.05, 'D', 'celular'); a.extra(f.t - 0.05, e + 0.25, (u, p) => { const k = suave(clamp(Math.min(u / 0.3, (e + 0.3 - f.t - u) / 0.3))); p.md = [lerp(p.md[0], -0.12, k), lerp(p.md[1], 0.6 + Math.sin(u * 3) * 0.01, k), lerp(p.md[2], 0.42, k)]; p.cp += 0.08 * k; }); a.segura(e + 0.25, 'D', null); }
  else if (f.k === 'F') a.extra(s, e, (u, p) => { const k = clamp(Math.min(u / 0.4, (e - s - u) / 0.4)); p.me = [p.me[0] + 0.05 * k, p.me[1] + (0.14 + onda(u, 4.1, a.id.length) * 0.08) * k, p.me[2] + 0.02 * k]; });
};
const vis = (c: Ctx, q: string, t: number) => c.A[q].lugar.em(t)[1] > -5;
export const naAgua = (c: Ctx, q: string, t: number) => { const l = c.A[q].lugar.em(t); return naAguaEm(l[0], l[1], l[2]); };
export const atua = (c: Ctx, f: Fala, plateia: string[] = GENTE) => {
  const a = c.A[f.q!], fim = f.t + f.d; const al = f.alvo && vis(c, f.alvo, f.t) ? f.alvo : 'camera'; a.olha(f.t - 0.14, al, 0.4); a.cara(f.t - 0.1, f.cara ?? 'normal', 0.22); a.cara(fim + 0.3, SOSSEGO[a.id], 0.5); gesto(c, f); if (f.curto) treme(a, f.t, f.t + 0.5, 2.4);
  plateia.forEach((q, i) => { if (q === f.q || !vis(c, q, f.t)) return; const b = c.A[q]; if (f.k === 'P') return; if (q === f.alvo) { b.olha(f.t + 0.12, f.q!, 0.3); b.cara(f.t + Math.min(1, f.d * 0.28), 'susto', 0.16); b.cara(f.t + Math.min(2.1, f.d * 0.55), 'desconfiado', 0.4); } else { b.olha(f.t + 0.1 + rnd(i + f.t) * 0.4, f.q!, 0.45); if (f.alvo && vis(c, f.alvo, f.t) && rnd(i * 3 + f.t) > 0.45) b.olha(f.t + f.d * (0.45 + rnd(i + f.t * 2) * 0.3), f.alvo, 0.45); } });
};
export const viradaPara = (c: Ctx, q: string, al: string, t: number) => { const s = c.A[q].lugar.em(t), l = c.A[al].lugar.em(t); return giroCab(angulo(Math.atan2(l[0] - s[0], l[2] - s[2]) - s[3])); };
export const angRosto = (v: number, f = 0.34) => (Math.abs(v) < 0.12 ? (v < 0 ? -0.24 : 0.24) : v - Math.sign(v) * f);
export const dupla = (c: Ctx, t: number, q: string, al: string, d = 4) => { const s = c.A[q].lugar.em(t + 0.1), l = c.A[al].lugar.em(t + 0.1); const x = (s[0] + l[0]) / 2, z = Math.max(s[2], l[2]), y = (s[1] + l[1]) / 2 + 0.84; const w = Math.abs(s[0] - l[0]) + 1.15, k = Math.max(1.95, w / 2 / (Math.tan((33 * PI) / 360) * 1.778)); const la = Math.sign(s[0] - l[0]) || 1; c.D.viaja(t, cam([x + la * 0.24, y + 0.22, z + k + 0.14], [x + la * 0.05, y, z], 33, {abertura: 0.8}), cam([x + la * 0.1, y + 0.15, z + k * 0.93], [x + la * 0.09, y + 0.01, z], 33, {abertura: 0.8}), d); };
/** onde uma fala longa respira: o começo da frase mais perto de `k` da duração */
export const respiro = (f: Fala, k = 0.55) => { const W = f.tx.split(/\s+/).filter(Boolean); let m = f.d * k, d = 9; W.forEach((w, i) => { if (!i || !f.pal) return; const p = f.pal[i], ant = W[i - 1], c = Math.abs(p / f.d - k) + (/[.!?…]$/.test(ant) ? 0 : /[,:;]$/.test(ant) ? 0.09 : 0.3); if (p > 1.6 && f.d - p > 1.5 && c < d) { d = c; m = p; } }); return f.t + m; };
/** câmera de uma fala: varia o plano, corta para a reação no meio das falas longas */
export const camFala = (c: Ctx, f: Fala, i: number, reacao = true) => {
  const {D} = c, q = f.q!, t = f.t - 0.06, s = c.A[q].lugar.em(f.t), agua = naAgua(c, q, f.t); const al = f.alvo && vis(c, f.alvo, f.t) ? f.alvo : null, la = al ? c.A[al].lugar.em(f.t) : null; const vq = al ? viradaPara(c, q, al, f.t) : rnd(f.t) > 0.5 ? 0.1 : -0.1; const an = angRosto(vq), lado = Math.sign(an) || 1, v = i % 4;
  if (f.k === 'P') { D.retrato(t, q, {dist: 1.5, ang: lado * 0.18, alto: 0.02, fov: 28, empurra: 0.035}); if (f.d > 5.2) D.retrato(t + f.d * 0.54, q, {dist: 1.75, ang: -lado * 0.34, alto: 0.12, fov: 30, empurra: 0.04}); return; }
  // fala longa sem alvo na laje: um segundo plano, mais perto, no começo da frase do meio
  const longa = !al && f.d > 5.4;
  if (agua) { D.retrato(t, q, {dist: v % 2 ? 1.7 : 2.0, ang: an * 0.7, alto: 0.2, fov: 33, mira: [0, -0.1, 0]}); if (longa) D.retrato(respiro(f) - 0.05, q, {dist: 1.45, ang: -an * 0.6, alto: 0.12, fov: 31, mira: [0, -0.06, 0]}); return; }
  if (v === 0) D.retrato(t, q, {dist: 1.75, ang: an, alto: 0.05, fov: 31}); else if (v === 1 && la && Math.abs(la[0] - s[0]) < 1.25 && !naAgua(c, al!, f.t)) dupla(c, t, q, al!, f.d + 0.4); else if (v === 2) D.retrato(t, q, {dist: 2.0, ang: an, alto: -0.22, fov: 32, mira: [0, 0, 0], rola: lado * 0.025}); else D.retrato(t, q, {dist: 1.5, ang: an, alto: 0.08, fov: 30});
  if (longa) D.retrato(respiro(f) - 0.05, q, {dist: v === 3 ? 1.95 : 1.42, ang: -an, alto: 0.03, fov: 30, empurra: 0.03});
  if (reacao && al && f.d > 4.1) { const r = f.t + f.d * 0.55; D.retrato(r, al, {dist: 1.5, ang: angRosto(viradaPara(c, al, q, f.t)), alto: 0.04, fov: 30, quando: 0.1}); D.retrato(r + 1.3, q, {dist: 1.35, ang: angRosto(vq, 0.2), alto: 0, fov: 30}); }
};
/** a cena inteira no automático: falas com atuação e câmera, narração com planos abertos que nunca se repetem em sequência. As gags entram por cima */
export const automatica = (c: Ctx, abertos: string[] = ['frente', 'esquerda', 'tudo', 'direita'], plateia: string[] = GENTE) => { let i = 0, k = 0; for (const f of c.fs) if (f.k === 'N') {
    geral(c, f.t - 0.05, abertos[k++ % abertos.length], f.d + 1.2); if (f.d < 2.6) continue;
    // o narrador citou alguém? a câmera vai para ele na hora do nome; se não citou, no meio da fala ela procura uma reação
    const W = f.tx.split(' '), limpo = (x: string) => x.replace(/[^\p{L}]/gu, ''), E = GENTE.filter((q) => vis(c, q, f.t)); let achou = false; W.forEach((w, j) => { const q = E.find((x) => limpo(w) === NOMES[x]); const t = f.t + (f.pal?.[j] ?? (f.d * j) / W.length); if (!q || achou || t < f.t + 0.9 || t > f.t + f.d - 0.7) return; achou = true; c.D.retrato(t - 0.1, q, {dist: 1.85, ang: k % 2 ? 0.24 : -0.24, alto: 0.05, fov: 31, empurra: 0.03}); c.D.opcional(f.t); });
    if (!achou && f.d > 4.2 && E.length) { /* a reação nunca é de quem acabou de falar nem de quem vai falar */ const n = c.fs.indexOf(f), viz = [c.fs[n - 1]?.q, c.fs[n + 1]?.q], L = E.filter((x) => !viz.includes(x)); let q = E[Math.floor(rnd(f.t) * E.length)]; if (viz.includes(q) && L.length) q = L[Math.floor(rnd(f.t + 1) * L.length)]; c.D.retrato(f.t + f.d * 0.52, q, {dist: 1.95, ang: k % 2 ? 0.22 : -0.22, alto: 0.04, fov: 32, empurra: 0.03}); c.D.opcional(f.t); }
  } else { atua(c, f, plateia); camFala(c, f, i++); } };

// ---------------------------------------------------------------- votação e ida para o mar
/** cada um aponta o seu voto (tirado do log), um depois do outro */
export const votar = (c: Ctx, t: number, ate: number, votos: Record<string, string>, sai: string, passo = 0.5) => { let i = 0; for (const [q, al] of Object.entries(votos)) { const a = c.A[q], s = t + 0.3 + i++ * passo; a.olha(s - 0.15, al, 0.25); a.cara(s, 'bravo', 0.2); a.aponta(s, al, {l: c.A[al].lugar.em(t)[0] >= a.lugar.em(t)[0] ? 'E' : 'D', d: 0.24, ate, vira: 0.4}); a.mao(ate, 'ED', COLO, 0.45); if (q !== sai) a.cara(ate + 0.2, SOSSEGO[q], 0.4); } const k = t + 0.3 + i * passo; c.A[sai].cara(k, 'susto', 0.2); treme(c.A[sai], k, ate + 0.4, 1.4); };
export const splash = (c: Ctx, t: number, p: Vec, f = 1) => { const {D} = c; D.treme(t, 0.5, 2 * f); D.jorra(t, [p[0], 0.05, p[2]], {cor: ['#e8f8ff', '#a8d2ff', '#5c96e2'], n: 420, vel: 2.7 * f, sobe: 5.6 * f, g: 9, dur: 1.25, tam: 0.0165, gota: 1}); D.jorra(t + 0.06, [p[0], 0.05, p[2]], {cor: ['#e8f8ff', '#bdd8ff'], n: 260, vel: 1.1, sobe: 7.2 * f, g: 9.5, dur: 1.45, tam: 0.0145, gota: 1}); D.jorra(t + 0.02, [p[0], 0.1, p[2]], {cor: ['#dfeeff'], n: 26, vel: 1.5, sobe: 1.6, g: 2, dur: 0.8, tam: 0.34, fumo: 1}); };
/** onda batendo em quem está no mar: a pessoa some e volta cuspindo água */
export const ondada = (c: Ctx, q: string, t: number) => { const a = c.A[q], l = a.lugar.em(t); splash(c, t, [l[0], 0, l[2] - 0.2], 0.5); a.cara(t - 0.1, 'susto', 0.1); a.corpo(t, {pula: -0.32, frente: 0.3}, 0.18).corpo(t + 0.35, {pula: 0.06, frente: 0}, 0.4, 'mola').corpo(t + 0.9, {pula: 0}, 0.4); a.cara(t + 0.6, 'tedio', 0.3); };
/** foguete embaixo da cadeira: sobe soltando faísca e cai no mar em t + voo */
export const foguete = (c: Ctx, q: string, t: number, n: number, o: {voo?: number; alto?: number; semCam?: boolean; pav?: number} = {}) => {
  const {voo = 1.5, alto = 3.1} = o; const {D} = c, a = c.A[q]; const de = a.lugar.em(t), B = noMar(n), T = t + voo; const cd = D.cad[q].em(t), pav = o.pav ?? 1.0;
  a.olha(t - pav, 'frente', 0.2); a.cara(t - pav, 'desconfiado', 0.2); a.cara(t - 0.25, 'susto', 0.12); treme(a, t - pav, t, 2.6);
  for (let i = 0; i < Math.round(pav * 14); i++) D.jorra(t - pav + i * 0.07, [de[0] + 0.12, 0.07, de[2] + 0.1], {cor: ['#ffe9a0', '#ff9a2e'], n: 9, vel: 0.7, sobe: 0.7, g: 2.5, dur: 0.34, tam: 0.011, luz: 4});
  const P = (tt: number): Vec => { const u = clamp((tt - t) / voo); return [lerp(de[0], B.p[0], u), lerp(de[1], B.p[1], u) + 4 * alto * u * (1 - u), lerp(de[2], B.p[2], u)]; };
  for (let i = 0; i < 34; i++) { const u = i / 34; if (u > 0.86) break; const p = P(t + u * voo); D.jorra(t + u * voo, [p[0], p[1] - 0.12, p[2]], {cor: ['#fff0b0', '#ffb03a', '#ff6a2a'], n: 16, vel: 0.9, sobe: -0.9, g: 1.2, dur: 0.5, tam: 0.016, luz: 4}); if (i % 2 === 0) D.jorra(t + u * voo, [p[0], p[1] - 0.2, p[2]], {cor: ['#cfc6d8', '#9a93ac'], n: 3, vel: 0.3, sobe: -0.2, g: 0, paira: 0.05, dur: 1.5, tam: 0.34, fumo: 1}); }
  a.lugar.poe(t, (tt) => { const u = clamp((tt - t) / voo), p = P(tt); if (u < 1) return [...p, de[3] + angulo(B.giro - de[3]) * u]; const s = tt - T; return [B.p[0], B.p[1] - 0.62 * Math.exp(-s * 2.6) * Math.cos(s * 4.6) * clamp(s / 0.1), B.p[2], B.giro]; }, 0);
  a.vira.poe(t, (tt) => { const u = clamp((tt - t) / voo); return [u >= 1 ? 0 : -PI * 2 * u]; }, 0); a.extra(t - 0.06, T + 0.3, (s, p) => { const w = Math.sin(s * 22) * 0.12; p.me = [0.5, 0.95 + w, 0.1]; p.md = [-0.5, 0.95 - w, 0.1]; p.kE = 0; p.kD = 0; }, 0.14, 0.28);
  D.cad[q].poe(t, (tt) => { const u = clamp((tt - t) / voo), p = P(tt); return u < 0.55 ? [p[0], p[1] - 0.2, p[2], cd[3], -PI * 2 * u] : [p[0] - 0.8 * (u - 0.55), lerp(P(t + 0.55 * voo)[1], -1.6, suave((u - 0.55) / 0.45)), p[2] + 1.0 * (u - 0.55), cd[3] + u * 2, -PI * 2 * u]; }, 0);
  a.mao(T, 'ED', [0.42, 0.66, 0.22], 0.3); splash(c, T, [B.p[0], 0, B.p[2]]); a.cara(T + 0.2, 'susto', 0.1); a.cara(T + 1.15, 'tedio', 0.4);
  if (!o.semCam) { D.viaja(t - pav - 0.05, cam([de[0] * 0.8 + 0.5, 0.5, de[2] + 2.6], [de[0], 0.55, de[2]], 34, {abertura: 0.7}), cam([de[0] * 0.8 + 0.3, 0.42, de[2] + 2.2], [de[0], 0.6, de[2]], 34, {abertura: 0.7}), pav + 0.1); /* a câmera acompanha a cadeira no ar, um tico atrasada */ D.plano(t + 0.05, (s, tt) => { const u = clamp(s / (voo * 0.62)), p = P(tt - 0.07), k = suave(clamp(s / 0.22)); return {pos: [lerp(de[0] * 0.5 + 0.7, de[0] * 0.3 + 0.4, u), lerp(0.75, 1.5, u), lerp(3.0, 0.9, u)], alvo: [lerp(de[0], p[0], k), lerp(0.9, p[1] + 0.35, k), lerp(de[2], p[2], k)], fov: 38, abertura: 0.4}; }); D.viaja(t + voo * 0.7, cam([B.p[0] * 0.6, 1.25, -1.4], [B.p[0], 1.0, B.p[2]], 40, {abertura: 0.6}), cam([B.p[0] * 0.75, 1.05, -2.2], [B.p[0], 0.45, B.p[2]], 36, {abertura: 0.7}), 2.6, 0, 'suave'); }
  plateia(c, q, t, T);
};
const plateia = (c: Ctx, q: string, t: number, T: number) => { GENTE.forEach((x, i) => { if (x === q || !vis(c, x, t)) return; c.A[x].olha(t + 0.05, q, 0.25); if (!naAgua(c, x, t)) c.A[x].cara(T + 0.1 + rnd(i) * 0.3, ['rindo', 'susto', 'feliz'][i % 3], 0.2); }); };
/** a onda sobe até a roda e leva a cadeira com a pessoa sentada; ela vai embora devagar, com cara de paisagem */
export const mare = (c: Ctx, q: string, t: number, n: number, o: {dur?: number; semCam?: boolean} = {}) => {
  const {dur = 3.4} = o; const {D} = c, a = c.A[q], de = a.lugar.em(t), B = noMar(n), cd = D.cad[q].em(t), T = t + dur; D.levas.push({t, x: de[0], dur});
  for (let i = 0; i < 16; i++) D.jorra(t - 0.5 + i * 0.09, [de[0] + (rnd(i) - 0.5) * 1.6, 0.05, de[2] - 1.0 + i * 0.07], {cor: ['#ffffff', '#cfe6ff'], n: 12, vel: 0.8, sobe: 1.3, g: 5, dur: 0.6, tam: 0.02, gota: 1});
  const K = (tt: number) => { const u = clamp((tt - t) / dur); return u * u * (3 - 2 * u); }; const P = (tt: number): Vec => { const k = K(tt); return [lerp(de[0], B.p[0], k), lerp(de[1], 0.12, Math.min(1, k * 3)) + Math.sin((tt - t) * 3.1) * 0.05 * clamp((tt - t) * 2), lerp(de[2], B.p[2], k)]; };
  a.lugar.poe(t, (tt) => { const s = tt - T; if (s < 0) return [...P(tt), de[3] + Math.sin((tt - t) * 1.7) * 0.22]; const k = suave(clamp(s / 0.35)); return [B.p[0], lerp(P(T)[1], B.p[1], k) - 0.4 * Math.exp(-s * 2.4) * Math.sin(Math.min(PI, s * 5)), B.p[2], lerp(de[3], B.giro, k)]; }, 0);
  D.cad[q].poe(t, (tt) => { const p = P(tt), s = tt - T; return s < 0 ? [p[0], p[1] - 0.2, p[2], cd[3] + Math.sin((tt - t) * 1.7) * 0.22, Math.sin((tt - t) * 2.3) * 0.08] : [p[0] + s * 0.25, -0.1 - s * 0.5, p[2] - s * 0.3, cd[3], -0.7 * clamp(s)]; }, 0);
  a.cara(t - 0.2, 'desconfiado', 0.2); a.cara(t + 0.4, 'susto', 0.2); a.cara(t + 1.6, 'tedio', 0.4); a.olha(t + 0.3, 'camera', 0.4); splash(c, T + 0.1, [B.p[0], 0, B.p[2]], 0.7); a.mao(T, 'ED', [0.42, 0.66, 0.22], 0.3);
  if (!o.semCam) D.viaja(t - 0.55, cam([de[0] * 0.6 + 0.5, 1.15, 3.6], [de[0] * 0.8, 0.7, -0.8], 38, {abertura: 0.6}), cam([de[0] * 0.4, 1.2, 1.4], [B.p[0] * 0.9, 0.55, B.p[2]], 36, {abertura: 0.6}), dur + 1.6, 0, 'suave'); plateia(c, q, t, t + 1);
};
/** levanta da cadeira de cabeça erguida e vai andando para o mar; a onda dá um tapa na chegada. Devolve a hora do tapa */
export const passeio = (c: Ctx, q: string, t: number, tapa: number, n: number) => {
  const {D} = c, a = c.A[q], de = a.lugar.em(t), B = noMar(n), lado = de[0] >= 0 ? 1 : -1; a.segura(t, 'D', 'taca'); a.cara(t, 'tedio', 0.3); a.lugar.poe(t, (tt) => { const u = suave(clamp((tt - t) / 0.45)); return [de[0], lerp(de[1], 0, u), lerp(de[2], de[2] + 0.42, u), de[3]]; }, 0);
  const fora: Vec[] = [[de[0] + lado * 0.62, 0, de[2] + 0.1], [de[0] + lado * 0.6, 0, de[2] - 1.1], [lerp(de[0], B.p[0], 0.7), 0, -3.1], B.p]; a.anda(t + 0.5, fora, {d: tapa - t - 0.5, e: 'linear', giro: B.giro}); a.extra(t + 0.4, tapa, (_s, p) => { p.md = [-0.36, 0.72, 0.24]; }, 0.4, 0.15); a.segura(tapa, 'D', null);
  a.olha(t + 0.6, 'frente', 0.3); splash(c, tapa, [B.p[0], 0, B.p[2] - 0.25], 0.9); a.cara(tapa - 0.12, 'susto', 0.1); a.corpo(tapa, {pula: -0.4, frente: 0.4}, 0.16).corpo(tapa + 0.5, {pula: 0.05, frente: 0}, 0.4, 'mola').corpo(tapa + 1.1, {pula: 0}, 0.4); a.mao(tapa, 'ED', [0.42, 0.66, 0.22], 0.3); a.cara(tapa + 0.8, 'tedio', 0.3); a.olha(tapa + 0.8, 'camera', 0.3);
  D.viaja(t - 0.05, cam([de[0] * 0.5 - lado * 0.4, 1.35, 3.5], [de[0], 0.95, -1.2], 38, {abertura: 0.6}), cam([de[0] * 0.5, 1.3, 1.6], [de[0] + lado * 0.3, 0.8, -3.2], 38, {abertura: 0.6}), tapa - t - 0.7, 0, 'suave'); D.viaja(tapa - 0.75, cam([B.p[0] - lado * 1.7, 1.15, -2.5], [B.p[0], 0.55, B.p[2]], 38, {abertura: 0.6}), cam([B.p[0] - lado * 1.2, 1.0, -2.9], [B.p[0], 0.42, B.p[2]], 36, {abertura: 0.6}), 3); plateia(c, q, tapa, tapa);
};
/** um estouro no céu, longe, atrás do mar */
export const estoura = (c: Ctx, t: number, x: number, y: number, cor: string, f = 1) => estouraD(c.D, t, x, y, cor, f);
export const estouraD = (D: Direcao, t: number, x: number, y: number, cor: string, f = 1) => { const z = -27; D.fogos.push({t, cor, f: 0.75 * f}); const claro = ['#fff4d0', cor, cor]; for (let i = 0; i < 6; i++) D.jorra(t - 0.7 + i * 0.1, [x, lerp(0.5, y, i / 6), z], {cor: ['#ffd9a0'], n: 5, vel: 0.2, sobe: 2, g: 1, dur: 0.45, tam: 0.07, luz: 2.5}); D.jorra(t, [x, y, z], {cor: claro, n: Math.round(120 * f), vel: 8.6 * f, sobe: 0, g: 1.3, dur: 2.1, tam: 0.085, abre: 1, luz: 3.4, esfera: 1}); };
export const salva = (c: Ctx, t0: number, t1: number, passo = 0.45, f = 1) => { const C = ['#ffcf5a', '#ff5a7a', '#6fe0ff', '#9dff8a', '#c79bff', '#ffffff']; let i = Math.round(t0 * 3); for (let t = t0; t < t1; t += passo * (0.7 + rnd(i) * 0.6), i++) estoura(c, t, (rnd(i + 0.2) - 0.5) * 26, 6.5 + rnd(i + 0.4) * 6.5, C[i % 6], f * (0.75 + rnd(i + 0.7) * 0.5)); };
void MAR; void noMar;
