// Os interrogatórios na cozinha, a volta no tempo, a acareação na sala e a sentença.
import * as THREE from 'three';
import {BANCO, CARRINHO, MAE_COZ, MESA, PIA} from './cozinha';
import {AtorD, clamp, COLO, lerp, PI, suave, Vec} from './direcao';
import {encaixe} from './louca';
import {LUZ_INTERROGA} from './palco';
import {abraca, atua, BOLA_SOFA, cam, casa, Ctx, descansa, FILHOS, frenteDe, gesto, quando, tiraCaco, todos, varrendo} from './pecas';
import {PRATELEIRA} from './sala';
const V: Vec = [0, 1.76, -2.23], MAO_MAE: Vec = [0.3, 0.36, 0.22];
/** acende a cozinha: a mãe de um lado da mesa, quem depõe na cadeira alta do outro */
export const cozinha = (c: Ctx, q: string | null, provas: number, t = c.t0, fim = c.t1) => {
  const {D, A} = c; D.local.poe(t, 'cozinha'); D.vazio.poe(t, false); D.provas.poe(t, provas); D.luzes.push({t, d: fim - t, seco: true, l: {...LUZ_INTERROGA, casa: 0.72, pisca: 0, foco: [-0.5, 1.0, 0.1], focoF: 0.2, expo: 1.08}}); for (const x of FILHOS) if (x !== q) D.some(x, t);
  if (q) D.senta(q, t, BANCO[0], {y: BANCO[1], z: BANCO[2], giro: PI / 2}).olha(t, 'sonnet', 0); D.emPe('sonnet', t, MAE_COZ, -PI / 2).mao(t, 'ED', MAO_MAE, 0).cara(t, 'desconfiado', 0).olha(t, q ?? 'frente', 0); return A;
};
const larga = (c: Ctx, t: number, d: number, k = 0) => c.D.viaja(t, cam([0.35 - k * 0.5, 1.72, 4.0], [0.06, 1.3, -0.1], 34, {abertura: 0.6}), cam([0.1 - k * 0.1, 1.66, 3.6], [0.06, 1.3, -0.1], 34, {abertura: 0.6}), d);
/** a mãe em meio corpo: o rosto fica acima da legenda */
const mae = (c: Ctx, t: number, ang = 0.3, dist = 1.55, empurra = 0.03) => c.D.retrato(t, 'sonnet', {dist, ang, alto: -0.06, fov: 32, empurra, mira: [0, -0.19, 0]});
/** pergunta e resposta: a câmera vai para quem fala, sempre de um jeito um pouco diferente */
const conversa = (c: Ctx, q: string, vira = 0, o: {semMao?: number[]; poses?: Record<number, string[]>} = {}) => { const {D} = c; let i = vira, n = 0; for (const f of c.fs) { if (!f.q) continue; const k = f.q === q && f.k === 'F' ? n++ : -1; atua(c, f, k >= 0 && o.semMao?.includes(k) ? {gesto: null} : {poses: o.poses?.[k]}); const t = f.t - 0.06; i++;
  if (f.q === 'sonnet') { if (i % 3 === 1) D.ombro(t, q, 'sonnet', {lado: -1, fov: 33, atras: 0.8, sobe: 0.14, abre: q === 'haiku' ? 0.8 : q === 'luna' ? 0.56 : 0.72}); else mae(c, t, i % 2 ? 0.5 : 0.28); }
  else D.retrato(t, q, {dist: f.k === 'P' ? 1.62 : i % 2 ? 1.95 : 1.85, ang: i % 2 ? -0.55 : -0.28, alto: i % 2 ? 0.05 : 0.0, fov: 31, empurra: f.k === 'P' ? 0.045 : 0.03, mira: [0, -0.07, 0]}); } };
const nervoso = (c: Ctx, q: string, t: number, d: number) => c.A[q].extra(t, t + d, (s, p) => { const k = suave(clamp(Math.min(s / 0.3, (d - s) / 0.3))); p.cr += Math.sin(s * 23) * 0.018 * k; p.pula += Math.abs(Math.sin(s * 11)) * 0.006 * k; });
/** torcendo um pano: dois punhos na frente do peito, cada um girando para um lado */
const torce = (a: AtorD, t: number, d: number) => { a.mao(t, 'ED', [0.13, 0.52, 0.42], 0.3); for (const [l, s] of [['E', 1], ['D', -1]] as ['E' | 'D', number][]) a.punho(t, l, (tt) => { const g = Math.sin((tt - t) * 6) * 0.9 * s; return {palma: [0, -Math.cos(g), Math.sin(g)], cima: [-s, 0, 0.15], corpo: true, fecha: 0.95}; }); a.extra(t + 0.1, t + d, (s, p) => { p.cr += Math.sin(s * 6) * 0.07; p.lado += Math.sin(s * 6) * 0.03; }); };
/** "versão do fulano": a mentira encenada na sala, do jeitinho que ele conta. De v0 a v1; depois a cozinha volta como estava */
const TV: Vec = [-3.1, 0.95, 0.35];
const versao = (c: Ctx, q: string, provas: number, encena: (t: number, v1: number) => void) => {
  const {D} = c, t = c.m('v0'), v1 = c.m('v1'), bola = D.bola.em(t); D.local.poe(t, 'sala'); D.vazio.poe(t, false); D.vaso.poe(t, 'nada').poe(v1, 'colado'); D.bola.poe(t, null).poe(v1, bola); encena(t, v1); cozinha(c, q, provas, v1); D.luzes.push({t, d: v1 - t, seco: true, l: {casa: 1.08, foco: [0, 0.8, -0.8], focoF: 0, contra: 1.2, expo: 1.12, pisca: 0}});
};
export const mimo = (c: Ctx) => {
  const {D} = c, t = c.t0, A = cozinha(c, 'mimo', 0), Q = c.ia('sonnet', 0), R = c.ia('mimo', 0), ch = c.m('chinelo'), nao = c.m('nao'), ol = c.m('olha'); conversa(c, 'mimo', 0, {semMao: [0]}); gesto(A.mimo, R.t + 0.2, 'explica');
  A.mimo.segura(t, 'D', 'biscoito').mao(t, 'D', [-0.18, 0.5, 0.38], 0).cara(t, 'cheio', 0); for (let k = 0; k < 5; k++) A.mimo.mao(t + 1.2 + k * 1.5, 'D', [-0.07, 0.66, 0.36], 0.35).mao(t + 1.75 + k * 1.5, 'D', [-0.18, 0.5, 0.38], 0.4);
  D.viaja(t, cam([1.7, 1.9, 5.2], [0.05, 1.35, -0.3], 36, {abertura: 0.5}), cam([0.5, 1.72, 3.9], [0.03, 1.32, -0.2], 35, {abertura: 0.6}), ch - t); D.viaja(ch - 0.35, cam([1.05, 1.86, -0.75], [1.32, 1.93, -2.6], 30, {abertura: 0.7}), cam([1.25, 1.9, -1.1], [1.32, 1.93, -2.6], 30, {abertura: 0.7}), 1.7);
  // "larga esse biscoito": ele larga mesmo, no tampo da mesa
  const bi = quando(Q, 'biscoito') + 0.3, onde: Vec = [-0.45, MESA + 0.02, 0.2]; A.mimo.cara(bi, 'susto', 0.16).olha(bi, onde, 0.26).pega(bi, 'D', [onde[0], onde[1] + 0.02, onde[2]], 0.5).segura(bi + 0.62, 'D', null).mao(bi + 0.8, 'D', [-COLO[0], COLO[1], COLO[2]], 0.45).olha(bi + 0.95, 'sonnet', 0.35); for (const [a, b] of [[bi + 0.62, c.m('v0')], [c.m('v1'), c.t1]]) D.coisa('biscoito', a, b, () => ({p: onde, r: [PI / 2, 0, 0.5], s: 1.12}), 'biscoito_mesa'); D.viaja(bi - 0.35, cam([0.55, 1.4, 1.8], [-0.74, 0.98, 0.12], 35, {abertura: 0.7}), cam([0.43, 1.37, 1.68], [-0.74, 0.98, 0.12], 35, {abertura: 0.7}), 1.9); mae(c, bi + 1.45, 0.45);
  D.retrato(nao, 'mimo', {dist: 1.45, ang: -0.1, alto: 0, fov: 30, empurra: 0.06}); A.mimo.cara(nao, 'susto', 0.14).olha(nao + 0.5, 'camera', 0.3); nervoso(c, 'mimo', nao + 0.3, 1.8);
  // a versão dele: seis anjinhos vendo TV e o vaso, atrás, anda até a beirada e pula sozinho
  versao(c, 'mimo', 0, (v, v1) => {
    casa(c, v); todos(c, v, (a) => a.cara(v, 'feliz', 0).olha(v, TV, 0), 0); const pu = c.m('pulo'), an = Math.min(c.m('anda'), pu - 1.1), P0: Vec = [0, PRATELEIRA[1] + 0.012, PRATELEIRA[2] + 0.05], q = pu + 0.76;
    D.coisa('vaso', v, q, (_, u) => { const k = clamp((u - an) / (pu - an)), w = u > an && u < pu ? Math.sin(((u - an) / Math.max(0.3, pu - an)) * PI * 4) : 0, s = Math.max(0, u - pu); if (s <= 0) return {p: [P0[0], P0[1] + Math.abs(w) * 0.045, P0[2] + 0.1 * k], r: [0, 0, w * 0.16], s: 1.12}; return {p: [P0[0] + s * 0.05, P0[1] + 0.9 * s - 2.6 * s * s, P0[2] + 0.1 + s * 0.65], r: [s * 1.5, 0, s * 0.7], s: 1.12}; }, 'vaso_versao');
    D.jorra(q, [0.04, 0.96, -1.6], {cor: ['#f5f8fd', '#2456b8', '#ffffff', '#6f9fe6'], n: 40, vel: 0.9, sobe: 2.6, g: 5.6, dur: 1.1, tam: 0.012}); D.treme(q, 0.35, 0.9); todos(c, q + 0.12, (a, x) => a.olha(x, 'camera', 0.3).cara(x, 'feliz', 0.2), 0.25);
    D.viaja(v, cam([0.25, 1.75, 4.1], [0.08, 1.24, -0.9], 35, {abertura: 0.4}), cam([0.12, 1.72, 3.55], [0.06, 1.3, -0.95], 35, {abertura: 0.4}), v1 - v);
  });
  mae(c, ol, 0.36, 1.35, 0.05); A.sonnet.cara(ol, 'tedio', 0.25).olha(ol + 0.35, 'camera', 0.35);
};
export const luna = (c: Ctx) => {
  const {D} = c, t = c.t0, A = cozinha(c, 'luna', 0), L = c.ia('luna', 0), u = c.m('uma'), f = c.m('fim'); conversa(c, 'luna', 1); larga(c, t - 0.02, 2.6, 1); mae(c, t + 2.6, 0.4, 1.5);
  const ca = quando(L, 'caco'); tiraCaco(c, ca - 0.05, [0.3, 0.56, 0.4]); A.sonnet.olha(ca + 0.3, (x) => A.luna.no(x, [0.3, 0.6, 0.45]), 0.4).cara(ca + 0.6, 'emocao', 0.4); D.retrato(ca - 0.72, 'luna', {dist: 2.05, ang: -0.12, alto: 0.04, fov: 31, empurra: 0.03, mira: [0, -0.08, 0]});
  D.viaja(u, cam([-0.35, 1.55, 3.5], [0.1, 1.32, -0.05], 33, {abertura: 0.6}), cam([-0.1, 1.55, 3.35], [0.1, 1.32, -0.05], 33, {abertura: 0.6}), 1.8); A.sonnet.cara(u, 'susto', 0.2); D.retrato(f, 'luna', {dist: 1.65, ang: -0.2, alto: 0.02, fov: 30, empurra: 0.05}); A.luna.olha(f + 0.3, 'camera', 0.4);
};
/** a volta no tempo, em sépia: quem chutou e quem se abaixou */
export const verdadeira = (c: Ctx) => {
  const {D} = c, t = c.t0, ch = c.m('chute'), cr = c.m('crash'), A = c.A, B0: Vec = [0.8, 0.14, 1.26]; D.local.poe(t, 'sala'); D.bola.poe(t, null).poe(c.t1, BOLA_SOFA); D.vaso.poe(t, 'inteiro').poe(cr, 'quebra'); D.some('sonnet', t); casa(c, t, ['haiku', 'mimo', 'luna', 'glm']); D.luzes.push({t, d: c.t1 - t, seco: true, l: {sepia: 0.72}});
  D.emPe('deepseek', t, [0.98, 0, 1.78], PI + 0.24).cara(t, 'rindo', 0).olha(t, 'vaso', 0).mao(t, 'ED', [0.42, 0.42, 0.1], 0); D.emPe('qwen', t, [0.1, 0, 0.1], 0.32).cara(t, 'bravo', 0).olha(t, 'deepseek', 0).corpo(t, {agacha: 0.25}, 0); for (const [l, s] of [['E', 1], ['D', -1]] as ['E' | 'D', number][]) A.qwen.palma(t, l, [s * 0.47, 0.72, 0.2], [0, 0, 1], [s * 0.35, 1, 0], {d: 0, fecha: 0.05});
  for (const q of ['haiku', 'mimo', 'luna', 'glm']) A[q].cara(t, 'feliz', 0).olha(t, 'deepseek', 0).olha(ch + 0.1, 'vaso', 0.26).cara(cr, 'susto', 0.12).cara(cr + 1.0, 'triste', 0.4);
  A.deepseek.extra(ch - 0.55, ch + 0.45, (s, p) => { const u = s - 0.55; p.ergue = u < 0 ? -0.4 * suave(s / 0.42) : lerp(-0.4, 0.8, suave(u / 0.11)) * (1 - suave((u - 0.2) / 0.25)); p.frente += u < 0 ? 0.12 * suave(s / 0.4) : lerp(0.12, -0.16, suave(u / 0.16)) * (1 - suave((u - 0.16) / 0.29)); }); A.deepseek.cara(cr, 'susto', 0.12);
  A.qwen.corpo(ch - 0.08, {agacha: 1, frente: 0.3}, 0.2).mao(ch - 0.08, 'ED', [0.2, 0.92, 0.1], 0.26).cara(ch - 0.05, 'susto', 0.12);
  // de lado e na altura das crianças: o pé acerta a bola, o goleiro some para baixo e ela passa por cima
  const d = cr - ch, onde = (s: number): Vec => { const u = clamp(s / d); return [lerp(B0[0], 0.03, u), lerp(B0[1], 1.76, u ** 0.62) + Math.sin(u * PI) * 0.26, lerp(B0[2], -1.95, u)]; };
  D.plano(t, (s, tt) => { const a = suave(s / 2.6), k = suave((tt - ch - 0.04) / (d + 0.05)); const P: Vec = [lerp(3.35, 3.05, a), lerp(1.12, 1.02, a), lerp(2.35, 2.05, a)]; return cam(P, [lerp(0.52, 0.2, k), lerp(0.8, 1.3, k), lerp(0.72, -0.9, k)], 40, {abertura: 0.6}); });
  D.coisa('bola', t, ch, () => ({p: B0})); D.coisa('bola', ch, c.t1, (s) => { if (s < d) return {p: onde(s), r: [-s * 14, 0, 0]}; const u = s - d; return {p: [0.03 - u * 0.55, Math.max(0.14, 1.76 + u * 0.9 - u * u * 4.2), -1.95 + Math.min(0.4, u * 0.7)], r: [u * 9, 0, 0]}; });
  D.jorra(cr, V, {cor: ['#f5f8fd', '#2456b8', '#ffffff', '#6f9fe6'], n: 46, vel: 1.7, sobe: 2.1, g: 5.6, dur: 1.4, tam: 0.011}); D.treme(cr, 0.5, 1.4); D.viaja(cr - 0.02, cam([-0.72, 1.62, -0.1], V, 29, {abertura: 0.8}), cam([-0.55, 1.68, -0.3], V, 29, {abertura: 0.8}), 1.2);
  const g = c.fs[c.fs.length - 1].t; D.some('deepseek', g - 0.05); D.retrato(g - 0.05, 'qwen', {dist: 2.15, ang: 0.05, alto: 0.12, fov: 32, empurra: 0.04, livre: false, mira: [0, -0.04, 0]}); A.qwen.olha(g + 0.6, 'camera', 0.3).cara(g + 0.8, 'culpado', 0.24).corpo(g + 1.0, {agacha: 0.55, frente: 0.05}, 0.5);
};
export const abraco = (c: Ctx) => {
  const {D} = c, t = c.t0, A = cozinha(c, 'luna', 0), P = c.ia('luna'), S = c.ia('sonnet'), s = S.t - 0.1; D.vaso.poe(t, 'colado'); atua(c, P); atua(c, S); A.luna.segura(t, 'E', 'caco').mao(t, 'E', [0.24, 0.42, 0.36], 0).mostra(t, 'E', 'camera').cara(t, 'triste', 0).olha(t, [-0.05, 0.95, 0.8], 0);
  D.retrato(t - 0.02, 'luna', {dist: 1.85, ang: -0.45, alto: 0.03, fov: 30, empurra: 0.03, mira: [0, -0.1, 0]}); mae(c, P.t + P.d + 0.2, 0.36, 1.45, 0.04); A.sonnet.cara(P.t + P.d, 'emocao', 0.5);
  // a mãe deu a volta na mesa: o abraço é no chão, de verdade, com o caco já em cima do carrinho
  D.provas.poe(s, 1); abraca(c, s, c.t1, 'luna', -1.98, 0.98, PI / 2, 0); A.sonnet.cara(s + 0.01, 'emocao', 0); A.luna.cara(s + 0.01, 'triste', 0).cara(s + 1.0, 'feliz', 0.5); D.viaja(s, cam([-0.55, 1.35, 3.7], [-1.6, 0.98, 0.95], 32, {abertura: 0.8}), cam([-0.95, 1.3, 3.35], [-1.62, 1.0, 0.95], 32, {abertura: 0.8}), 3.2);
};
export const haiku = (c: Ctx) => {
  const {D} = c, A = cozinha(c, 'haiku', 1), de = c.m('dela'), bo = c.m('bola'), sa = c.m('sabe'); conversa(c, 'haiku', 0); D.retrato(de, 'haiku', {dist: 1.55, ang: -0.5, alto: 0, fov: 30, empurra: 0.05}); A.haiku.cara(de + 0.2, 'culpado', 0.3).olha(de + 0.6, 'camera', 0.35);
  // atrás do sofá, onde ela disse: a câmera entra no vão entre o encosto e a estante
  D.local.poe(bo, 'sala'); D.vazio.poe(bo, true); D.viaja(bo, cam([1.85, 1.55, -1.05], [0.0, 0.55, -1.5], 36, {abertura: 0.6, foco: 2.5}), cam([0.62, 0.62, -1.72], [-0.5, 0.2, -1.55], 36, {abertura: 0.6, foco: 1.2}), 1.6, 0, 'suave');
  D.local.poe(sa, 'cozinha'); D.vazio.poe(sa, false); D.provas.poe(sa, 2); D.bola.poe(sa, null); D.viaja(sa, cam([-1.7, 1.75, 1.5], [CARRINHO[0], 1.0, CARRINHO[2]], 32, {abertura: 0.8}), cam([-1.8, 1.55, 0.95], [CARRINHO[0], 0.98, CARRINHO[2]], 32, {abertura: 0.8}), 2.6); const f = sa + 2.3; D.tira(sa, f, 'haiku'); mae(c, f, 0.3, 1.45, 0.04); A.sonnet.cara(f, 'safado', 0.3).olha(f + 0.5, 'camera', 0.35);
};
export const deepseek = (c: Ctx) => {
  const {D} = c, A = cozinha(c, 'deepseek', 2), at = c.m('atras'), S = c.ia('sonnet', 2); conversa(c, 'deepseek', 2, {semMao: [0]}); larga(c, c.t0 - 0.02, 2.2); mae(c, c.t0 + 2.2, 0.45); gesto(A.deepseek, c.ia('deepseek', 0).t + 0.25, 'explica'); gesto(A.deepseek, c.ia('deepseek', 0).t + 2.1, 'ombros', 0.42);
  // a versão dele: ele, um anjo; a Haiku, um escândalo
  versao(c, 'deepseek', 2, (v, v1) => {
    casa(c, v); todos(c, v, (a) => a.cara(v, 'feliz', 0).olha(v, a.id === 'haiku' ? [0, 1.7, 1.5] : 'haiku', 0), 0); const ai = c.m('ai'); A.haiku.cara(v, 'susto', 0); gesto(A.haiku, v, 'medo', 0.02); A.haiku.extra(v, v1, (s, p) => { p.cr += Math.sin(s * 15) * 0.13; p.pula += Math.abs(Math.sin(s * 9)) * 0.07; });
    A.deepseek.cara(v + 0.4, 'safado', 0.3).olha(v + 0.9, 'camera', 0.35); A.mimo.cara(v + 0.2, 'susto', 0.2); D.treme(ai, 0.3, 0.8); D.viaja(v, cam([0.35, 1.32, 2.25], [-0.42, 0.98, -0.75], 34, {abertura: 0.6}), cam([0.05, 1.3, 1.65], [-0.5, 1.02, -0.75], 34, {abertura: 0.6}), v1 - v);
  }); A.deepseek.cara(at, 'safado', 0.25);
  // o foco sai dele e vai para a bola no carrinho, bem atrás
  D.plano(at, (s) => { const k = suave((s - 0.45) / 0.5), u = s / 2.2; return cam([lerp(-0.45, -0.62, u), 1.52, lerp(2.5, 2.25, u)], [-1.72, 1.12, -0.2], 34, {abertura: 1.1, foco: lerp(2.4, 3.35, k)}); }); D.viaja(S.t + S.d - 0.1, cam([0.55, 1.6, 3.5], [0.05, 1.3, -0.1], 34, {abertura: 0.6}), cam([0.5, 1.6, 3.35], [0.05, 1.3, -0.1], 34, {abertura: 0.6}), 1); A.deepseek.cara(S.t + S.d, 'culpado', 0.2);
};
export const qwen = (c: Ctx) => {
  const {D} = c, A = cozinha(c, 'qwen', 2), su = c.m('suco'), pi = c.m('pia'), so = c.m('some'), ca = c.m('cada'), R0 = c.ia('qwen', 0), R = c.ia('qwen', 1), R2 = c.ia('qwen', 2), n = c.fs.find((f) => f.k === 'N')!; conversa(c, 'qwen', 1, {semMao: [0, 1, 2]}); gesto(A.qwen, R.t + 0.2, 'ombros'); nervoso(c, 'qwen', c.t0 + 0.5, 2.5);
  // a mentira aparece na mão dele, em pé e cheia; o narrador desmente e ela some
  gesto(A.qwen, R0.t + 0.25, 'explica'); gesto(A.qwen, R0.t + 1.9, 'ombros', 0.42); const eu = quando(R0, 'eu'); gesto(A.qwen, eu, 'explica', 0.4); A.qwen.segura(su - 0.12, 'D', 'suco').mao(su - 0.12, 'D', [-0.25, 0.52, 0.42], 0.4, 'mola'); D.retrato(su - 0.15, 'qwen', {dist: 2.0, ang: -0.35, alto: 0.02, fov: 31, empurra: 0.03, mira: [0, -0.1, 0]});
  const p = quando(n, 'suco') + 0.25; A.qwen.segura(p, 'D', null).palma(p, 'D', [-0.25, 0.52, 0.42], [0, 1, 0.3], [-0.2, 0.1, 1], {d: 0.2, fecha: 0.4}).olha(p + 0.1, (x) => A.qwen.no(x, [-0.25, 0.55, 0.45]), 0.26).cara(p + 0.1, 'susto', 0.16); descansa(A.qwen, p + 1.2); D.jorra(p, (x) => A.qwen.no(x, [-0.25, 0.5, 0.46]), {cor: ['#7b2d8e', '#ffffff', '#c98be0'], n: 26, vel: 0.6, sobe: 0.5, g: 1.5, dur: 0.7, tam: 0.012});
  // a versão dele: a Haiku de joelhos secando o suco com o pano de bolinha, e ele do lado, só olhando
  versao(c, 'qwen', 2, (v, v1) => {
    for (const q of [...FILHOS, 'sonnet']) if (q !== 'haiku' && q !== 'qwen') D.some(q, v); D.vaso.poe(v, 'inteiro'); const Z: Vec = [0.35, 0.05, 1.0];
    D.emPe('haiku', v, [0.3, 0, 0.4], 0.02).cara(v, 'bravo', 0).corpo(v, {agacha: 0.85, frente: 0.42}, 0).segura(v, 'D', 'panoBola').apoia(v, 'D', (u) => [Z[0] + Math.cos((u - v) * 9) * 0.13, 0.055, Z[2] - 0.03 + Math.sin((u - v) * 9) * 0.07], [0, -1, 0], {d: 0, cima: [0, 0, 1]}).apoia(v, 'E', [Z[0] + 0.4, 0.045, Z[2] - 0.2], [0, -1, 0], {d: 0, cima: [0.2, 0, 1]}).olha(v, Z, 0).olha(v + 1.7, 'qwen', 0.35);
    D.emPe('qwen', v, [1.32, 0, 0.75], -0.75).cara(v, 'feliz', 0).segura(v, 'D', 'suco').mao(v, 'D', [-0.25, 0.52, 0.42], 0).mao(v, 'E', [0.27, 0.36, 0.2], 0).olha(v, 'haiku', 0).olha(v + 1.4, 'camera', 0.35);
    D.coisa('poca', v, v1, (_, u) => ({p: [Z[0], 0.042, Z[2]], r: [0, 0.4, 0], s: lerp(1.25, 0.55, clamp((u - v) / (v1 - v)))}), 'poca_versao'); D.viaja(v, cam([1.25, 1.42, 3.95], [0.72, 0.62, 0.75], 34, {abertura: 0.5}), cam([1.1, 1.32, 3.45], [0.74, 0.64, 0.75], 34, {abertura: 0.5}), v1 - v);
  });
  D.vazio.poe(pi, true); D.viaja(pi, cam([0.62, 1.95, -0.85], [PIA[0], 0.86, PIA[2]], 34, {abertura: 0.7}), cam([0.4, 1.85, -1.1], [PIA[0], 0.84, PIA[2]], 34, {abertura: 0.7}), 1.4);
  const v = Math.max(R.t + R.d + 0.62, pi + 0.9); D.vazio.poe(v, false); D.retrato(R2.t - 0.06, 'qwen', {dist: 2.35, ang: -0.3, alto: 0.04, fov: 31, empurra: 0.03, mira: [0, -0.21, 0]}); { // o pano também aparece na mão dele, é torcido, e some quando o narrador desmente
    const to = quando(R2, 'torceu') - 0.2, ap = quando(R2, 'pano') - 0.25, wr = (u: number) => suave((u - to) / 0.35) * (1 - suave((u - to - 1.5) / 0.4)); A.qwen.mao(ap, 'ED', [0.18, 0.66, 0.42], 0.34, 'mola'); for (const [l, s] of [['E', 1], ['D', -1]] as ['E' | 'D', number][]) A.qwen.punho(ap, l, (u) => { const g = Math.sin((u - to) * 6) * 0.9 * s * wr(u); return {palma: [0, -Math.cos(g), Math.sin(g)], cima: [-s, 0, 0.15], corpo: true, fecha: 0.95}; });
    D.coisa('panoAberto', ap + 0.2, so, (s, u) => { const w = wr(u), b = A.qwen.base(u), k = Math.min(1, s / 0.16); return {p: A.qwen.no(u, [0, lerp(0.53, 0.66, w), 0.47]), r: [0, b.giro, 0], s: [k, k * lerp(1, 0.2, w), k * lerp(1, 5, w)]}; }, 'pano_versao'); D.jorra(so, (u) => A.qwen.no(u, [0, 0.5, 0.47]), {cor: ['#ffffff', '#2f66d0', '#dfe9ff'], n: 30, vel: 0.7, sobe: 0.6, g: 1.5, dur: 0.8, tam: 0.014}); A.qwen.punho(so, 'ED', null, 0.2).cara(so, 'susto', 0.15); descansa(A.qwen, so + 0.5); }
  D.viaja(ca, cam([-0.5, 1.75, 3.8], [0.05, 1.3, -0.1], 34, {abertura: 0.6}), cam([-0.2, 1.68, 3.5], [0.05, 1.3, -0.1], 34, {abertura: 0.6}), 2.6); nervoso(c, 'qwen', so + 0.4, 1.6); A.sonnet.cara(ca + 0.3, 'tedio', 0.3);
};
export const glm = (c: Ctx) => {
  const {D} = c, t = c.t0, A = cozinha(c, 'glm', 2), sa = c.m('sai'), tr = c.m('tres'), S = c.ia('sonnet', 1), G0 = c.ia('glm', 0), G = c.ia('glm', 1); A.glm.segura(t, 'E', 'livro'); descansa(A.glm, t, 0); conversa(c, 'glm', 0, {semMao: [0]}); larga(c, t - 0.02, 2.0, 1); mae(c, t + 2.0, 0.4);
  // ele aponta para a sala, pula da cadeira e já sai procurando; a mãe segura o arqueólogo com uma palma
  gesto(A.glm, G0.t + 0.2, 'explica'); gesto(A.glm, G0.t + 2.0, 'calma', 0.4); const at = quando(G0, 'atrás'); A.glm.aponta(at - 0.1, [0.6, 1.15, 3.2], {l: 'D', ate: sa - 0.1, vira: 0.5});
  A.glm.vai(sa, [-0.98, 0, 0.72], 0.35, 0.42).extra(sa, sa + 0.42, (s, p) => { p.y += Math.sin((s / 0.42) * PI) * 0.12; }); A.glm.olha(sa, [0.9, 1, 3.2], 0.3); descansa(A.glm, sa + 0.1, 0.4); A.glm.anda(sa + 0.46, [[-0.62, 0, 1.12], [-0.28, 0, 1.5]], {d: 0.95, giro: 1.15}); D.viaja(sa - 0.15, cam([0.35, 1.62, 4.6], [0.15, 1.12, 0.1], 38, {abertura: 0.6}), cam([0.25, 1.6, 4.4], [0.12, 1.14, 0.1], 38, {abertura: 0.6}), 2.8);
  A.sonnet.palma(S.t, 'D', [-0.32, 0.66, 0.44], [0, 0.1, 1], [-0.1, 1, 0.1], {d: 0.3, fecha: 0.05, e: 'mola'}); A.sonnet.mao(S.t + 1.8, 'D', [-0.3, 0.36, 0.22], 0.45); A.glm.olha(S.t + 0.35, 'sonnet', 0.3).cara(S.t + 0.35, 'culpado', 0.2);
  const v = quando(S, 'que') - 0.05; D.senta('glm', v, BANCO[0], {y: BANCO[1], z: BANCO[2], giro: PI / 2}).segura(v, 'E', 'livro').olha(v, 'sonnet', 0).cara(v, 'desconfiado', 0); descansa(A.glm, v, 0); mae(c, v, 0.3, 1.5, 0.04); atua(c, G); D.retrato(tr, 'sonnet', {dist: 2.05, ang: 0.35, alto: 0.0, fov: 33, empurra: 0.02, mira: [0, 0.3, 0]}); A.sonnet.cara(tr, 'tedio', 0.3).olha(tr + 0.4, 'camera', 0.35).cara(tr + 2.4, 'safado', 0.4);
};
/** a fila da acareação, com quem inventou desenho lado a lado */
const FILA: Record<string, [number, number]> = {haiku: [-2.12, -0.1], glm: [-1.32, 0.12], deepseek: [-0.54, 0.22], mimo: [0.23, 0.22], qwen: [0.95, 0.15], luna: [1.78, 0.06]}; const MAE_SALA: Vec = [2.76, 0, 0.36];
const emFila = (c: Ctx, t: number) => { const {D, A} = c; for (const q of FILHOS) { const [x, z] = FILA[q]; D.emPe(q, t, [x, 0, z], (2.75 - x) * 0.09).cara(t, 'culpado', 0).olha(t, 'sonnet', 0); if (q === 'glm') A.glm.segura(t, 'E', 'livro'); descansa(A[q], t, 0); } };
/** onde fica o caco a uma distância q do buraco e para onde o buraco olha, com o vaso do jeito que estiver na estante */
const noBuraco = (c: Ctx, tt: number, q: number): {p: Vec; n: Vec} => { const {c: C, n} = encaixe(), E = new THREE.Euler(0, c.D.giraVaso.em(tt)[0], 0), p = C.clone().addScaledVector(n, q).applyEuler(E).multiplyScalar(1.12), m = n.clone().applyEuler(E); return {p: [p.x, p.y + PRATELEIRA[1] + 0.012, p.z + PRATELEIRA[2] + 0.05], n: [m.x, m.y, m.z]}; };
export const acareacao = (c: Ctx) => {
  const {D, A} = c, t = c.t0, tr = c.m('trio'), co = c.m('chance'), ja = c.m('ja'), j = c.m('janela'), k = c.m('caco'), e = c.m('encaixa'), pg = c.m('pegos'), Lu = c.ia('luna'), Qw = c.ia('qwen'), De = c.ia('deepseek'); D.local.poe(t, 'sala'); D.vazio.poe(t, false); D.vaso.poe(t, 'colado'); emFila(c, t); D.emPe('sonnet', t, MAE_SALA, -1.35).cara(t, 'desconfiado', 0).mao(t, 'ED', MAO_MAE, 0).olha(t, 'deepseek', 0);
  D.viaja(t, cam([0.3, 1.3, 5.6], [0.3, 1.1, -0.2], 38, {abertura: 0.5}), cam([0.4, 1.35, 5.1], [0.4, 1.14, -0.2], 38, {abertura: 0.5}), 1.2); let i = 0;
  for (const f of c.fs) { if (!f.q) continue; atua(c, f, f === Qw || f === De ? {gesto: null} : {}); i++; if (f.q === 'sonnet') D.retrato(f.t - 0.06, 'sonnet', {dist: 1.55, ang: i % 2 ? 0.45 : 0.2, alto: -0.06, fov: 33, empurra: 0.025, mira: [0, -0.17, 0]}); else D.retrato(f.t - 0.06, f.q, {dist: i % 2 ? 2.0 : 1.85, ang: i % 2 ? 0.1 : -0.35, alto: 0.03, fov: 31, empurra: 0.03, mira: [0, -0.07, 0]}); }
  // os três desenhos, os três juntos no quadro
  D.viaja(tr - 0.05, cam([-0.75, 1.42, 3.35], [-0.54, 1.06, 0], 34, {abertura: 0.7}), cam([-0.45, 1.4, 3.05], [-0.54, 1.06, 0], 34, {abertura: 0.7}), 2.3); for (const q of ['mimo', 'deepseek', 'glm']) A[q].cara(tr + 0.1, 'susto', 0.16).olha(tr + 1.1, 'camera', 0.3);
  D.viaja(co - 0.05, cam([-2.3, 1.95, 3.1], [0.75, 1.1, 0.1], 38, {abertura: 0.6}), cam([-2.0, 1.9, 3.0], [0.8, 1.1, 0.1], 38, {abertura: 0.6}), 2.6); D.retrato(co + 2.4, 'sonnet', {dist: 1.45, ang: 0.3, alto: -0.08, fov: 32, empurra: 0.04, mira: [0, -0.17, 0]});
  // a Luna mostra o caco de novo e fica com ele na mão até a mãe pegar
  tiraCaco(c, quando(Lu, 'caco'), [0.42, 0.62, 0.38]); D.tira(Lu.t - 0.06, c.fs[c.fs.indexOf(Lu) + 1].t - 0.06, 'sonnet'); D.retrato(Lu.t - 0.06, 'luna', {dist: 2.25, ang: -0.3, alto: 0.05, fov: 32, empurra: 0.03, mira: [0.04, -0.13, 0]}); A.luna.mostra(ja, 'E', 'sonnet');
  D.retrato(ja, 'haiku', {dist: 1.55, ang: 0.05, alto: 0, fov: 30, empurra: 0.05}); A.haiku.cara(ja + 0.7, 'susto', 0.2).olha(ja + 0.7, 'camera', 0.3);
  gesto(A.qwen, Qw.t + 0.2, 'ombros'); gesto(A.qwen, quando(Qw, 'cortina') - 0.2, 'explica', 0.4); descansa(A.qwen, Qw.t + Qw.d); D.viaja(j, cam([-1.35, 1.7, 0.75], [-2.55, 1.72, -2.5], 38, {abertura: 0.6}), cam([-1.7, 1.72, 0.1], [-2.58, 1.74, -2.5], 38, {abertura: 0.6}), 1.4);
  A.deepseek.aponta(De.t + 0.25, [1.7, 0.95, 1.55], {l: 'E', ate: De.t + De.d - 0.2, vira: 0.35}); descansa(A.deepseek, De.t + De.d - 0.1);
  // a mãe na estante, em cima de um caixote, do lado do buraco: o caco da Luna vem na mão dela, de frente para fora, e entra certinho
  const M = A.sonnet, gm = Math.atan2(0.68, -0.6), q = (x: number) => D.caco.em(x)[0]; D.giraVaso.poe(k, 0.3, 0); D.emPe('sonnet', k, [-0.84, 0.34, -1.5], gm).cara(k, 'tedio', 0).olha(k, (x) => noBuraco(c, x, 0).p, 0).mao(k, 'E', MAO_MAE, 0); M.extra(k, pg, (_, p) => { p.senta = 0; }); D.fixa(k, pg, 'sonnet'); A.luna.segura(k, 'E', null); descansa(A.luna, k, 0);
  const vem = (x: number) => lerp(0.6, 0.12, suave((x - k - 0.1) / (e - k - 0.6))); M.segura(k, 'D', 'cacoMae').pega(k, 'D', (x) => noBuraco(c, x, vem(x)).p, 0).mostra(k, 'D', (x) => { const {p, n} = noBuraco(c, x, 0.2); return [p[0] + n[0] * 3, p[1] + n[1] * 3, p[2] + n[2] * 3]; });
  const s = e - 0.4; D.caco.poe(s, 0.12, 0).poe(s + 0.1, 0, 0.3, 'entra'); M.segura(s, 'D', null).mostra(s, 'D', null).apoia(s, 'D', (x) => { const {p, n} = noBuraco(c, x, q(x)); return [p[0] + n[0] * 0.13, p[1] + n[1] * 0.13 - 0.01, p[2] + n[2] * 0.13]; }, (x) => { const {n} = noBuraco(c, x, 0); return [n[2] * 0.25, -0.95, -n[0] * 0.25]; }, {d: 0.12, cima: (x) => { const {n} = noBuraco(c, x, 0); return [-n[0], -n[1], -n[2]]; }}); M.dedoD.poe(s, 1, 0.1);
  M.mao(e + 0.28, 'D', [-0.34, 0.6, 0.36], 0.45).cara(e + 0.45, 'safado', 0.3).olha(e + 0.7, 'camera', 0.4); D.viaja(k, cam([0.42, 1.86, -0.28], [-0.24, 1.72, -1.95], 33, {abertura: 0.6}), cam([0.3, 1.84, -0.45], [-0.22, 1.73, -1.95], 33, {abertura: 0.6}), e - k + 1.3); D.jorra(e, (x) => noBuraco(c, x, 0.05).p, {cor: ['#ffffff', '#ffe9a8'], n: 16, vel: 0.45, sobe: 0.7, g: 1.4, dur: 0.7, tam: 0.008});
  // no contracampo ela já está voltando pela direita
  D.giraVaso.poe(pg, 0, 0); D.emPe('sonnet', pg, [3.02, 0, -1.0], 0).cara(pg, 'safado', 0).mao(pg, 'ED', MAO_MAE, 0).olha(pg, 'mimo', 0); M.anda(pg + 0.02, [[2.95, 0, -0.3], MAE_SALA], {d: 1.25, giro: -1.35}); D.viaja(pg, cam([0.35, 1.4, 4.7], [0.25, 1.08, -0.1], 38, {abertura: 0.6}), cam([0.45, 1.38, 4.4], [0.3, 1.08, -0.1], 38, {abertura: 0.6}), 1.4); todos(c, pg - 0.02, (a, x) => a.olha(x, 'camera', 0.26).cara(x, 'culpado', 0.16), 0.3);
};
export const sentenca = (c: Ctx) => {
  const {D, A} = c, t = c.t0, S = c.ia('sonnet'), ab = c.m('abraco'), va = c.m('vassoura'), vr = c.m('varre'), g = -1.35; D.caco.poe(t, 0, 0); emFila(c, t); D.emPe('sonnet', t, MAE_SALA, g).cara(t, 'feliz', 0).mao(t, 'ED', MAO_MAE, 0).olha(t, 'luna', 0); atua(c, S);
  D.viaja(t, cam([-0.4, 1.5, 3.8], [1.5, 1.15, 0.1], 36, {abertura: 0.6}), cam([-0.1, 1.5, 3.5], [1.6, 1.16, 0.1], 36, {abertura: 0.6}), 3); D.retrato(quando(S, 'vento') - 0.05, 'sonnet', {dist: 1.5, ang: 0.35, alto: -0.06, fov: 32, empurra: 0.03, mira: [0, -0.18, 0]}); todos(c, quando(S, 'vento'), (a, x) => { if (a.id !== 'luna') a.cara(x, 'susto', 0.2); }, 0.3);
  // a Luna corre e a mãe se abaixa para receber
  const [lx, , lz] = frenteDe(MAE_SALA[0], MAE_SALA[2], g, 0.71); A.luna.anda(ab, [[lx, 0, lz]], {d: 0.6, giro: g + PI}); A.luna.cara(ab, 'feliz', 0.2); abraca(c, ab + 0.5, va - 0.06, 'luna', MAE_SALA[0], MAE_SALA[2], g, 0.42); D.viaja(ab - 0.05, cam([1.25, 1.35, 3.7], [2.36, 0.98, 0.42], 33, {abertura: 0.7}), cam([1.45, 1.3, 3.4], [2.38, 1.0, 0.42], 33, {abertura: 0.7}), va - ab);
  D.emPe('sonnet', va - 0.06, MAE_SALA, g).cara(va - 0.06, 'bravo', 0).olha(va - 0.06, 'deepseek', 0).mao(va - 0.06, 'ED', MAO_MAE, 0); D.emPe('luna', va - 0.06, [1.72, 0, -0.9], 0.3).cara(va - 0.06, 'feliz', 0); D.retrato(va - 0.06, 'sonnet', {dist: 1.45, ang: 0.1, alto: -0.06, fov: 33, empurra: 0.03, mira: [0, -0.17, 0]});
  // o resto varre; quem falou a verdade assiste do sofá
  varrendo(c, vr, c.t1, FILHOS.filter((q) => q !== 'luna'), VARRE); D.senta('luna', vr, 0.32).cara(vr, 'rindo', 0).olha(vr, 'mimo', 0); D.some('sonnet', vr); D.viaja(vr, cam([0.65, 1.7, 4.9], [-0.1, 0.92, 0.2], 38, {abertura: 0.6}), cam([0.0, 1.6, 4.7], [-0.12, 0.94, 0.2], 38, {abertura: 0.6}), 3.4);
};
export const VARRE: Record<string, [number, number, number]> = {glm: [-2.2, 0.45, 0.42], haiku: [-1.08, 0.92, 0.2], deepseek: [-0.16, 0.5, 0.05], mimo: [0.78, 0.92, -0.1], qwen: [1.75, 0.42, -0.3], luna: [2.3, 0.7, -0.5]};
