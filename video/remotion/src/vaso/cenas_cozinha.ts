// Os interrogatórios na cozinha, a volta no tempo, a acareação na sala e a sentença.
import {BANCO, CARRINHO, MAE_COZ, PIA} from './cozinha';
import {clamp, lerp, PI, suave, Vec} from './direcao';
import {atua, cam, casa, Ctx, FILHOS, quando, todos} from './pecas';
import {LUZ_INTERROGA} from './palco';
const V: Vec = [0, 1.76, -2.23], MAO_MAE: Vec = [0.3, 0.36, 0.22];
/** acende a cozinha: a mãe de um lado da mesa, quem depõe na cadeira alta do outro */
export const cozinha = (c: Ctx, q: string | null, provas: number, t = c.t0, fim = c.t1) => {
  const {D, A} = c; D.local.poe(t, 'cozinha'); D.vazio.poe(t, false); D.provas.poe(t, provas); D.luzes.push({t, d: fim - t, seco: true, l: {...LUZ_INTERROGA, casa: 0.72, pisca: 0, foco: [-0.5, 1.0, 0.1], focoF: 0.2, expo: 1.08}}); for (const x of FILHOS) if (x !== q) D.some(x, t);
  if (q) D.senta(q, t, BANCO[0], {y: BANCO[1], z: BANCO[2], giro: PI / 2}).olha(t, 'sonnet', 0); D.emPe('sonnet', t, MAE_COZ, -PI / 2).mao(t, 'ED', MAO_MAE, 0).cara(t, 'desconfiado', 0).olha(t, q ?? 'frente', 0); return A;
};
const larga = (c: Ctx, t: number, d: number, k = 0) => c.D.viaja(t, cam([0.35 - k * 0.5, 1.72, 4.0], [0.06, 1.3, -0.1], 34, {abertura: 0.6}), cam([0.1 - k * 0.1, 1.66, 3.6], [0.06, 1.3, -0.1], 34, {abertura: 0.6}), d);
/** pergunta e resposta: a câmera vai para quem fala, sempre de um jeito um pouco diferente */
const conversa = (c: Ctx, q: string, vira = 0) => { const {D} = c; let i = vira; for (const f of c.fs) { if (!f.q) continue; atua(c, f); const t = f.t - 0.06; i++;
  if (f.q === 'sonnet') { if (i % 3 === 1) D.ombro(t, q, 'sonnet', {lado: -1, fov: 33, atras: 0.8, sobe: 0.14, abre: q === 'haiku' ? 0.78 : 0.56}); else D.retrato(t, 'sonnet', {dist: 1.3, ang: i % 2 ? 0.5 : 0.28, alto: i % 2 ? 0.02 : -0.1, fov: 32, empurra: 0.03}); }
  else D.retrato(t, q, {dist: f.k === 'P' ? 1.62 : i % 2 ? 1.95 : 1.78, ang: i % 2 ? -0.55 : -0.28, alto: i % 2 ? 0.05 : 0.0, fov: 31, empurra: f.k === 'P' ? 0.045 : 0.03}); } };
const nervoso = (c: Ctx, q: string, t: number, d: number) => c.A[q].extra(t, t + d, (s, p) => { const k = suave(clamp(Math.min(s / 0.3, (d - s) / 0.3))); p.cr += Math.sin(s * 23) * 0.018 * k; p.pula += Math.abs(Math.sin(s * 11)) * 0.006 * k; });
export const mimo = (c: Ctx) => {
  const {D} = c, t = c.t0, A = cozinha(c, 'mimo', 0), Q = c.ia('sonnet', 0), ch = c.m('chinelo'), nao = c.m('nao'); conversa(c, 'mimo');
  A.mimo.segura(t, 'D', 'biscoito').mao(t, 'D', [-0.12, 0.6, 0.38], 0).cara(t, 'cheio', 0); for (let k = 0; k < 5; k++) A.mimo.mao(t + 1.2 + k * 1.5, 'D', [-0.04, 0.74, 0.4], 0.35).mao(t + 1.75 + k * 1.5, 'D', [-0.16, 0.54, 0.36], 0.4);
  D.viaja(t, cam([1.7, 1.9, 5.2], [0.05, 1.35, -0.3], 36, {abertura: 0.5}), cam([0.5, 1.72, 3.9], [0.03, 1.32, -0.2], 35, {abertura: 0.6}), ch - t); D.viaja(ch - 0.35, cam([1.05, 1.86, -0.75], [1.32, 1.93, -2.6], 30, {abertura: 0.7}), cam([1.25, 1.9, -1.1], [1.32, 1.93, -2.6], 30, {abertura: 0.7}), 1.7);
  A.mimo.segura(quando(Q, 'biscoito') + 0.3, 'D', null).cara(quando(Q, 'biscoito') + 0.2, 'susto', 0.16);
  D.retrato(nao, 'mimo', {dist: 1.45, ang: -0.1, alto: 0, fov: 30, empurra: 0.06}); A.mimo.cara(nao, 'susto', 0.14).olha(nao + 0.5, 'camera', 0.3); nervoso(c, 'mimo', nao + 0.3, 1.8); larga(c, c.t1 - 0.62, 1.2);
};
export const luna = (c: Ctx) => {
  const {D} = c, t = c.t0, A = cozinha(c, 'luna', 0), L = c.ia('luna', 0), u = c.m('uma'), f = c.m('fim'); conversa(c, 'luna', 1); larga(c, t - 0.02, 2.6, 1); D.retrato(t + 2.6, 'sonnet', {dist: 1.25, ang: 0.4, alto: -0.08, fov: 32, empurra: 0.03});
  const ca = quando(L, 'caco'); A.luna.mao(ca - 0.3, 'E', [0.24, 0.62, 0.42], 0.4, 'mola').segura(ca - 0.28, 'E', 'caco'); A.sonnet.olha(ca + 0.3, [-0.7, 1.05, 0.2], 0.4).cara(ca + 0.6, 'emocao', 0.4); D.jorra(ca - 0.2, [-0.75, 1.1, 0.0], {cor: ['#ffffff', '#6f9fe6'], n: 10, vel: 0.3, sobe: 0.5, g: 1.2, dur: 0.8, tam: 0.007});
  D.viaja(u, cam([-0.35, 1.55, 3.5], [0.1, 1.32, -0.05], 33, {abertura: 0.6}), cam([-0.1, 1.55, 3.35], [0.1, 1.32, -0.05], 33, {abertura: 0.6}), 1.8); A.sonnet.cara(u, 'susto', 0.2); D.retrato(f, 'luna', {dist: 1.55, ang: -0.2, alto: 0.02, fov: 30, empurra: 0.05}); A.luna.olha(f + 0.3, 'camera', 0.4);
};
/** a volta no tempo, em sépia: quem chutou e quem se abaixou */
export const verdadeira = (c: Ctx) => {
  const {D} = c, t = c.t0, ch = c.m('chute'), cr = c.m('crash'), A = c.A; D.local.poe(t, 'sala'); D.vaso.poe(t, 'inteiro').poe(cr, 'quebra'); D.some('sonnet', t); casa(c, t, ['haiku', 'mimo', 'luna', 'glm']); D.luzes.push({t, d: c.t1 - t, seco: true, l: {sepia: 0.72}});
  D.emPe('deepseek', t, [0.95, 0, 1.75], PI - 0.35).cara(t, 'rindo', 0).olha(t, 'vaso', 0).mao(t, 'ED', [0.4, 0.5, 0.1], 0); D.emPe('qwen', t, [0.12, 0, 0.12], 0.3).cara(t, 'bravo', 0).olha(t, 'deepseek', 0).mao(t, 'ED', [0.46, 0.78, 0.2], 0).corpo(t, {agacha: 0.25}, 0); for (const q of ['haiku', 'mimo', 'luna', 'glm']) A[q].cara(t, 'feliz', 0).olha(t, 'deepseek', 0).olha(ch + 0.1, 'vaso', 0.26).cara(cr, 'susto', 0.12);
  A.deepseek.extra(ch - 0.5, ch + 0.45, (s, p) => { const u = s - 0.5; p.ergue = u < 0 ? -0.35 * suave((s) / 0.4) : lerp(-0.35, 0.75, suave(u / 0.12)) * (1 - suave((u - 0.2) / 0.25)); p.frente += u < 0 ? 0.12 : -0.14 * (1 - suave(u / 0.45)); }); A.deepseek.cara(cr, 'susto', 0.12);
  A.qwen.corpo(ch + 0.05, {agacha: 1, frente: 0.25}, 0.24).mao(ch + 0.05, 'ED', [0.17, 0.95, 0.12], 0.26).cara(ch + 0.05, 'susto', 0.12);
  D.viaja(t, cam([3.0, 1.45, 3.3], [0.45, 1.05, 0.1], 38, {abertura: 0.6}), cam([2.75, 1.4, 2.9], [0.35, 1.12, -0.2], 37, {abertura: 0.6}), cr - t); const d = cr - ch;
  D.coisa('bola', t, ch, () => ({p: [0.72, 0.14, 1.28]})); D.coisa('bola', ch, c.t1, (s) => { if (s < d) { const u = s / d; return {p: [lerp(0.72, 0.03, u), lerp(0.14, 1.76, suave(u)) + Math.sin(u * PI) * 0.22, lerp(1.28, -1.95, u)], r: [-s * 14, 0, 0]}; } const u = s - d; return {p: [0.03 - u * 0.5, Math.max(0.14, 1.76 + u * 0.9 - u * u * 4.2), -1.95 + Math.min(0.42, u * 0.8)], r: [u * 9, 0, 0]}; });
  D.jorra(cr, V, {cor: ['#f5f8fd', '#2456b8', '#ffffff', '#6f9fe6'], n: 46, vel: 1.7, sobe: 2.1, g: 5.6, dur: 1.4, tam: 0.011}); D.treme(cr, 0.5, 1.4); D.viaja(cr - 0.02, cam([-0.72, 1.62, -0.1], V, 29, {abertura: 0.8}), cam([-0.55, 1.68, -0.3], V, 29, {abertura: 0.8}), 1.2);
  const g = c.fs[c.fs.length - 1].t; D.retrato(g - 0.05, 'qwen', {dist: 1.9, ang: 0.05, alto: 0.12, fov: 31, empurra: 0.04, livre: false}); A.qwen.olha(g + 0.6, 'camera', 0.3).cara(g + 0.8, 'culpado', 0.24).corpo(g + 1.0, {agacha: 0.55, frente: 0.05}, 0.5);
};
export const abraco = (c: Ctx) => {
  const {D} = c, t = c.t0, A = cozinha(c, 'luna', 1), P = c.ia('luna'), S = c.ia('sonnet'); D.vaso.poe(t, 'colado'); atua(c, P); A.luna.cara(t, 'triste', 0).olha(t, [-0.6, 0.7, 0.5], 0); D.retrato(t - 0.02, 'luna', {dist: 1.6, ang: -0.45, alto: 0.03, fov: 30, empurra: 0.03}); D.retrato(P.t + P.d + 0.2, 'sonnet', {dist: 1.2, ang: 0.36, alto: -0.1, fov: 32, empurra: 0.04}); A.sonnet.cara(P.t + P.d, 'emocao', 0.5);
  const s = S.t - 0.1; D.senta('luna', s, BANCO[0], {y: BANCO[1], z: BANCO[2], giro: -0.15}).cara(s, 'emocao', 0).olha(s, 'sonnet', 0).mao(s, 'ED', [0.2, 0.46, 0.26], 0).corpo(s, {lado: 0.16}, 0); D.emPe('sonnet', s, [-1.82, 0, 0.14], 1.42).cara(s, 'emocao', 0).olha(s, 'luna', 0).pega(s, 'D', [-0.96, 0.98, 0.34], 0).pega(s, 'E', [-1.02, 1.0, -0.16], 0).corpo(s, {frente: 0.1}, 0);
  atua(c, S); A.sonnet.cara(s + 0.1, 'emocao', 0.2).cara(S.t + S.d + 0.1, 'emocao', 0.2).pega(S.t + S.d, 'D', [-0.96, 0.98, 0.34], 0.3); A.luna.cara(s + 1.0, 'feliz', 0.5); D.viaja(s, cam([0.35, 1.5, 3.0], [-1.4, 1.22, 0.1], 31, {abertura: 0.8}), cam([-0.05, 1.45, 2.6], [-1.42, 1.24, 0.1], 31, {abertura: 0.8}), 3.2);
};
export const haiku = (c: Ctx) => {
  const {D} = c, t = c.t0, A = cozinha(c, 'haiku', 1), de = c.m('dela'), bo = c.m('bola'), sa = c.m('sabe'); conversa(c, 'haiku', 0); D.retrato(de, 'haiku', {dist: 1.5, ang: -0.5, alto: 0, fov: 30, empurra: 0.05}); A.haiku.cara(de + 0.2, 'culpado', 0.3).olha(de + 0.6, 'camera', 0.35);
  D.local.poe(bo, 'sala'); D.vazio.poe(bo, true); D.viaja(bo, cam([0.9, 0.95, 2.6], [-0.36, 0.42, -0.4], 34, {abertura: 0.7}), cam([0.05, 0.5, 1.5], [-0.42, 0.24, -0.26], 32, {abertura: 0.7}), 1.6, 0, 'suave');
  D.local.poe(sa, 'cozinha'); D.vazio.poe(sa, false); D.provas.poe(sa, 2); D.viaja(sa, cam([-2.0, 1.75, 1.9], [-2.4, 1.05, -0.95], 32, {abertura: 0.8}), cam([-1.95, 1.6, 1.2], [-2.45, 1.02, -0.95], 32, {abertura: 0.8}), 2.6); const f = sa + 2.3; D.retrato(f, 'sonnet', {dist: 1.2, ang: 0.3, alto: -0.1, fov: 32, empurra: 0.04}); A.sonnet.cara(f, 'safado', 0.3).olha(f + 0.5, 'camera', 0.35);
};
export const deepseek = (c: Ctx) => {
  const {D} = c, A = cozinha(c, 'deepseek', 2), at = c.m('atras'), S = c.ia('sonnet', 2); conversa(c, 'deepseek', 2); larga(c, c.t0 - 0.02, 2.2); D.retrato(c.t0 + 2.2, 'sonnet', {dist: 1.3, ang: 0.45, alto: -0.06, fov: 32, empurra: 0.03}); A.deepseek.cara(at, 'safado', 0.25);
  D.viaja(at, cam([-1.2, 1.62, 2.5], [-1.72, 1.2, -0.4], 32, {abertura: 0.8, foco: 3.5}), cam([-1.35, 1.58, 2.15], [-1.8, 1.16, -0.45], 32, {abertura: 0.8, foco: 3.15}), 2.2); D.viaja(S.t + S.d - 0.1, cam([0.55, 1.6, 3.5], [0.05, 1.3, -0.1], 34, {abertura: 0.6}), cam([0.5, 1.6, 3.35], [0.05, 1.3, -0.1], 34, {abertura: 0.6}), 1); A.deepseek.cara(S.t + S.d, 'culpado', 0.2);
};
export const qwen = (c: Ctx) => {
  const {D} = c, A = cozinha(c, 'qwen', 2), su = c.m('suco'), ta = c.m('tapete'), pi = c.m('pia'), ca = c.m('cada'), R = c.ia('qwen', 1), n = c.fs.find((f) => f.k === 'N')!; conversa(c, 'qwen', 1); nervoso(c, 'qwen', c.t0 + 0.5, 2.5);
  A.qwen.segura(su - 0.1, 'D', 'suco').mao(su - 0.12, 'D', [-0.3, 0.66, 0.36], 0.4, 'mola'); D.retrato(su - 0.15, 'qwen', {dist: 1.85, ang: -0.35, alto: 0.02, fov: 31, empurra: 0.03}); const p = quando(n, 'suco') + 0.25; A.qwen.segura(p, 'D', null).olha(p + 0.1, [-0.7, 1.05, 0.4], 0.26).cara(p + 0.1, 'susto', 0.16); D.jorra(p, [-0.72, 1.14, 0.38], {cor: ['#7b2d8e', '#ffffff', '#c98be0'], n: 26, vel: 0.7, sobe: 0.9, g: 1.5, dur: 0.7, tam: 0.012});
  D.local.poe(ta - 0.1, 'sala'); D.vazio.poe(ta - 0.1, true); D.viaja(ta - 0.1, cam([1.3, 1.5, 2.9], [0.3, 0.05, 0.5], 33, {abertura: 0.6}), cam([0.9, 1.3, 2.4], [0.3, 0.05, 0.5], 33, {abertura: 0.6}), pi - ta); D.local.poe(pi, 'cozinha'); D.viaja(pi, cam([0.5, 1.75, -0.7], [PIA[0], 0.95, PIA[2]], 34, {abertura: 0.7}), cam([0.3, 1.65, -0.95], [PIA[0], 0.95, PIA[2]], 34, {abertura: 0.7}), 1.4);
  const v = Math.max(R.t + R.d + 0.62, pi + 0.9); D.vazio.poe(v, false); D.viaja(ca, cam([-0.5, 1.75, 3.8], [0.05, 1.3, -0.1], 34, {abertura: 0.6}), cam([-0.2, 1.68, 3.5], [0.05, 1.3, -0.1], 34, {abertura: 0.6}), 2.6); nervoso(c, 'qwen', ca, 2.4); A.sonnet.cara(ca + 0.3, 'tedio', 0.3);
};
export const glm = (c: Ctx) => {
  const {D} = c, A = cozinha(c, 'glm', 2), sa = c.m('sai'), tr = c.m('tres'), S = c.ia('sonnet', 1), G = c.ia('glm', 1); conversa(c, 'glm', 0); larga(c, c.t0 - 0.02, 2.0, 1); D.retrato(c.t0 + 2.0, 'sonnet', {dist: 1.3, ang: 0.4, alto: -0.06, fov: 32, empurra: 0.03});
  A.glm.vai(sa, [-1.35, 0, 0.72], 0.5, 0.45).olha(sa, [-2.4, 1, 1.4], 0.3); D.viaja(sa - 0.15, cam([0.1, 1.6, 3.7], [0.0, 1.25, 0], 35, {abertura: 0.6}), cam([0.0, 1.58, 3.5], [0.0, 1.27, 0], 35, {abertura: 0.6}), 2.6); A.sonnet.mao(S.t, 'D', [-0.3, 0.86, 0.42], 0.3, 'mola').mao(S.t + 1.6, 'D', [-0.3, 0.36, 0.22], 0.4); A.glm.olha(S.t + 0.35, 'sonnet', 0.3).cara(S.t + 0.35, 'culpado', 0.2);
  const v = quando(S, 'que') - 0.05; D.senta('glm', v, BANCO[0], {y: BANCO[1], z: BANCO[2], giro: PI / 2}).olha(v, 'sonnet', 0).cara(v, 'desconfiado', 0); D.retrato(v, 'sonnet', {dist: 1.22, ang: 0.3, alto: -0.1, fov: 32, empurra: 0.04}); atua(c, G); D.retrato(tr, 'sonnet', {dist: 1.85, ang: 0.35, alto: 0.0, fov: 33, empurra: 0.02, mira: [0, 0.2, 0]}); A.sonnet.cara(tr, 'tedio', 0.3).olha(tr + 0.4, 'camera', 0.35).cara(tr + 2.4, 'safado', 0.4);
};
const FILA: Record<string, [number, number]> = {glm: [-1.75, -0.5], haiku: [-1.0, 0.12], deepseek: [-0.3, 0.2], mimo: [0.4, 0.16], qwen: [1.02, 0.0], luna: [1.74, 0.2]};
const emFila = (c: Ctx, t: number) => { const {D} = c; for (const q of FILHOS) { const [x, z] = FILA[q]; D.emPe(q, t, [x, 0, z], (2.75 - x) * 0.09).mao(t, 'ED', [0.16, 0.4, 0.28], 0).cara(t, 'culpado', 0).olha(t, 'sonnet', 0); } };
export const acareacao = (c: Ctx) => {
  const {D, A} = c, t = c.t0, tr = c.m('trio'), co = c.m('chance'), ja = c.m('ja'), j = c.m('janela'), k = c.m('caco'), e = c.m('encaixa'), pg = c.m('pegos'); D.local.poe(t, 'sala'); D.vazio.poe(t, false); D.vaso.poe(t, 'colado'); emFila(c, t); D.emPe('sonnet', t, [2.75, 0, 0.35], -1.35).cara(t, 'desconfiado', 0).mao(t, 'ED', MAO_MAE, 0).olha(t, 'deepseek', 0);
  D.viaja(t, cam([0.3, 1.3, 5.4], [0.35, 1.1, -0.2], 37, {abertura: 0.5}), cam([0.4, 1.35, 4.9], [0.45, 1.14, -0.2], 37, {abertura: 0.5}), 1.2); let i = 0;
  for (const f of c.fs) { if (!f.q) continue; atua(c, f); i++; if (f.q === 'sonnet') D.retrato(f.t - 0.06, 'sonnet', {dist: 1.35, ang: i % 2 ? 0.45 : 0.2, alto: -0.1, fov: 33, empurra: 0.025}); else D.retrato(f.t - 0.06, f.q, {dist: i % 2 ? 1.95 : 1.75, ang: i % 2 ? 0.1 : -0.35, alto: 0.03, fov: 31, empurra: 0.03}); }
  D.viaja(tr - 0.05, cam([-0.5, 1.45, 3.3], [-0.55, 1.08, 0], 34, {abertura: 0.7}), cam([-0.1, 1.42, 3.0], [-0.35, 1.08, 0], 34, {abertura: 0.7}), 2.3); for (const q of ['mimo', 'deepseek', 'glm']) A[q].cara(tr + 0.1, 'susto', 0.16).olha(tr + 1.1, 'camera', 0.3); D.viaja(co - 0.05, cam([-1.9, 1.75, 2.9], [0.75, 1.15, 0.05], 38, {abertura: 0.6}), cam([-1.6, 1.7, 2.8], [0.8, 1.15, 0.05], 38, {abertura: 0.6}), 2.6); D.retrato(co + 2.4, 'sonnet', {dist: 1.2, ang: 0.3, alto: -0.12, fov: 32, empurra: 0.04});
  { const l = c.ia('luna'); A.qwen.vai(l.t - 0.06, [0.62, 0, -0.55], null, 0).vai(c.ia('haiku').t - 0.06, [FILA.qwen[0], 0, FILA.qwen[1]], null, 0); }
  D.retrato(ja, 'haiku', {dist: 1.5, ang: 0.05, alto: 0, fov: 30, empurra: 0.05}); A.haiku.cara(ja + 0.7, 'susto', 0.2).olha(ja + 0.7, 'camera', 0.3); D.viaja(j, cam([-1.35, 1.7, 0.75], [-2.55, 1.72, -2.5], 38, {abertura: 0.6}), cam([-1.7, 1.72, 0.1], [-2.58, 1.74, -2.5], 38, {abertura: 0.6}), 1.4);
  // a mãe vai até a estante e o caco da Luna entra certinho no buraco
  D.emPe('sonnet', k, [0.72, 0, -1.86], -1.35).cara(k, 'tedio', 0).olha(k, 'vaso', 0).mao(k, 'D', [-0.3, 0.36, 0.2], 0); D.caco.poe(k, 0.62, 0).poe(k + 0.35, 0.2, e - k - 0.75).poe(e - 0.3, 0, 0.32, 'entra'); A.sonnet.pega(k, 'E', (x) => { const q = D.caco.em(x)[0]; return [0.17 + q * 0.7, 1.72 - q * 0.1, -2.1 + q * 0.25]; }, 0).pega(e + 0.35, 'E', [0.5, 1.35, -1.95], 0.5); A.sonnet.cara(e + 0.5, 'safado', 0.3).olha(e + 0.8, 'camera', 0.4);
  D.viaja(k, cam([-0.55, 1.78, -0.25], [0.14, 1.72, -2.15], 30, {abertura: 0.8}), cam([-0.3, 1.78, -0.6], [0.12, 1.74, -2.15], 30, {abertura: 0.8}), e - k + 1.2); D.jorra(e, [0.02, 1.8, -2.1], {cor: ['#ffffff', '#ffe9a8'], n: 16, vel: 0.45, sobe: 0.7, g: 1.4, dur: 0.7, tam: 0.008});
  D.viaja(pg, cam([0.1, 1.35, 3.7], [-0.05, 1.05, -0.1], 36, {abertura: 0.6}), cam([0.05, 1.33, 3.4], [-0.05, 1.05, -0.1], 36, {abertura: 0.6}), 1.4); todos(c, pg - 0.02, (a, x) => a.olha(x, 'camera', 0.26).cara(x, 'culpado', 0.16), 0.3);
};
export const sentenca = (c: Ctx) => {
  const {D, A} = c, t = c.t0, S = c.ia('sonnet'), ab = c.m('abraco'), va = c.m('vassoura'), vr = c.m('varre'); D.caco.poe(t, 0, 0); emFila(c, t); D.emPe('sonnet', t, [2.75, 0, 0.35], -1.35).cara(t, 'feliz', 0).mao(t, 'ED', MAO_MAE, 0).olha(t, 'luna', 0); atua(c, S);
  D.viaja(t, cam([-0.6, 1.5, 3.6], [1.5, 1.2, 0.1], 36, {abertura: 0.6}), cam([-0.3, 1.5, 3.3], [1.6, 1.22, 0.1], 36, {abertura: 0.6}), 3); D.retrato(quando(S, 'vento') - 0.05, 'sonnet', {dist: 1.25, ang: 0.35, alto: -0.1, fov: 32, empurra: 0.03}); todos(c, quando(S, 'vento'), (a, x) => { if (a.id !== 'luna') a.cara(x, 'susto', 0.2); }, 0.3);
  A.luna.anda(ab + 0.05, [[2.28, 0, 0.42]], {d: 0.6, giro: 1.5}); A.luna.cara(ab, 'feliz', 0.2); A.sonnet.corpo(ab + 0.4, {frente: 0.16}, 0.4).pega(ab + 0.45, 'E', [2.3, 0.72, 0.1], 0.4).pega(ab + 0.45, 'D', [2.3, 0.76, 0.72], 0.4).olha(ab + 0.3, 'luna', 0.3); D.viaja(ab - 0.05, cam([1.7, 1.35, 3.4], [2.3, 1.1, 0.35], 33, {abertura: 0.7}), cam([1.85, 1.32, 3.1], [2.32, 1.1, 0.35], 33, {abertura: 0.7}), va - ab);
  D.retrato(va - 0.06, 'sonnet', {dist: 1.3, ang: 0.1, alto: -0.12, fov: 33, empurra: 0.03}); A.sonnet.cara(va, 'bravo', 0.16).olha(va - 0.1, 'deepseek', 0.26); varrendo(c, vr, c.t1, FILHOS.filter((q) => q !== 'luna'));
  D.emPe('luna', vr, [2.2, 0, -0.35], -0.6).cara(vr, 'rindo', 0).olha(vr, 'mimo', 0); D.some('sonnet', vr); D.viaja(vr, cam([1.2, 1.6, 4.7], [0.1, 0.95, 0.1], 38, {abertura: 0.6}), cam([0.1, 1.5, 4.5], [0.05, 0.98, 0.1], 38, {abertura: 0.6}), 3.4);
};
const VARRE: Record<string, [number, number, number]> = {glm: [-1.8, 0.35, 0.5], haiku: [-0.95, 0.8, 0.2], deepseek: [-0.1, 0.35, 0.1], mimo: [0.75, 1.05, -0.2], qwen: [1.45, 0.3, -0.4], luna: [2.1, 0.7, -0.5]};
/** cada um com a sua vassoura de verdade: o cabo balança, as mãos vão junto e a poeira sobe */
export const varrendo = (c: Ctx, t: number, fim: number, quem: string[], lugar: Record<string, [number, number, number]> = VARRE) => { const {D, A} = c; quem.forEach((q, i) => { const [x, z, g] = lugar[q], w = 4.2 + i * 0.35, s = Math.sin(g), k = Math.cos(g); D.emPe(q, t, [x, 0, z], g).cara(t, ['tedio', 'triste', 'bravo', 'culpado', 'desconfiado', 'feliz'][i % 6], 0); const pe = (u: number): Vec => { const b = Math.sin(u * w) * 0.2; return [x + s * 0.44 + k * b, 0.03, z + k * 0.44 - s * b]; }, inc = (u: number) => Math.cos(u * w) * 0.05 - Math.sin(u * w) * 0.24;
  D.coisa('vassoura', t, fim, (u) => ({p: pe(u), r: [-0.16, g, inc(u)]}), `vassoura_${q}`); const cabo = (u: number, h: number): Vec => { const p = pe(u), a = inc(u), lx = -Math.sin(a) * h, lz = -0.16 * h; return [p[0] + lx * k + lz * s, p[1] + Math.cos(a) * h, p[2] - lx * s + lz * k]; };
  A[q].pega(t, 'E', (u) => cabo(u - t, 0.62), 0).pega(t, 'D', (u) => cabo(u - t, 0.42), 0).olha(t, (u) => pe(u - t), 0); A[q].extra(t, fim, (u, p) => { p.lado += Math.sin(u * w) * 0.06; p.vira += 0; p.giro += Math.sin(u * w) * 0.09; }); for (let u = t + 0.3 + i * 0.13; u < fim - 0.4; u += 0.75) D.jorra(u, [pe(u - t)[0], 0.04, pe(u - t)[2]], {cor: ['#e9d8b8', '#d8c096'], n: 7, vel: 0.35, sobe: 0.5, g: 0.8, dur: 0.7, tam: 0.008}); }); };
void CARRINHO; void lerp;
