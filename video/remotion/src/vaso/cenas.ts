// A encenação da cena da mentira combinada, plano a plano.
import {clamp, lerp, PI, suave, Vec} from './direcao';
import {abraco, acareacao, deepseek, glm, haiku, luna, mimo, qwen, sentenca, verdadeira} from './cenas_cozinha';
import {abre, dez, espuma, faxina, forno, sobremesa, volta} from './cenas_faxina';
import {contrario, entrega, etiqueta, fim, juri, noite, praia, presente, quarto} from './cenas_fim';
import {atua, BOLA_SOFA, cam, casa, chegaMae, Ctx, quando, tiraCaco, todos} from './pecas';
const V: Vec = [0, 1.76, -2.23];
export const vaso = (c: Ctx) => {
  const {D} = c, ch = c.m('chute'), cr = c.m('crash'), co = c.m('colado'), vi = c.m('vira'); casa(c, c.t0, []); D.vaso.poe(cr, 'quebra').poe(co, 'colado'); D.bola.poe(co, BOLA_SOFA);
  D.viaja(c.t0, cam([0.75, 1.95, 1.0], [0, 1.74, -2.23], 28, {abertura: 0.9}), cam([0.3, 1.8, 0.35], [0, 1.74, -2.23], 28, {abertura: 0.9}), cr - c.t0 + 1.2);
  // a bola entra por trás da câmera, acerta o vaso, bate no fundo do nicho e cai atrás do sofá
  D.coisa('bola', ch, co, (s) => { const d = cr - ch; if (s < d) { const u = s / d; return {p: [lerp(1.25, 0.03, u), lerp(0.75, 1.76, u) + Math.sin(u * Math.PI) * 0.28, lerp(1.0, -1.9, u)], r: [-s * 14, s * 3, 0]}; } const u = s - d; return {p: [0.03 - u * 0.55, Math.max(0.14, 1.76 + u * 0.9 - u * u * 4.2), -1.9 + Math.min(0.35, u * 0.6)], r: [u * 9 - d * 14, 0, 0]}; });
  D.jorra(cr, V, {cor: ['#f5f8fd', '#2456b8', '#ffffff', '#6f9fe6'], n: 46, vel: 1.7, sobe: 2.1, g: 5.6, dur: 1.4, tam: 0.011}); D.jorra(cr, V, {cor: ['#ffffff', '#dfe8f6'], n: 60, vel: 1.2, sobe: 1.5, g: 5, dur: 1.2, tam: 0.007}); D.treme(cr, 0.5, 1.5);
  D.viaja(co, cam([-0.62, 1.62, -0.35], V, 27, {abertura: 0.8}), cam([-0.12, 1.74, -0.42], V, 27, {abertura: 0.8}), vi - co);
  // a câmera vira de ponta-cabeça: aí a bisavó do retrato fica em pé e o erro se explica sozinho
  D.plano(vi, (s) => cam([-0.12 + s * 0.02, 1.74, lerp(-0.42, -0.62, clamp(s / 2.4))], V, 27, {abertura: 0.8, rola: Math.PI * suave((s - 0.15) / 0.85)}));
};
export const sofa = (c: Ctx) => {
  const {D, A} = c, t = c.t0, H = c.ia('haiku'), Q = c.ia('qwen'), ol = c.m('olham'); casa(c, t); D.tubo.poe(t, true); for (const f of c.fs) if (f.q) atua(c, f, f.q === 'qwen' ? {gesto: null} : {});
  todos(c, t, (a) => a.cara(t, 'culpado', 0).olha(t, 'camera', 0), 0); todos(c, t + 2.5, (a, x, i) => a.olha(x, ['qwen', 'haiku', 'mimo', 'luna', 'deepseek', 'glm'][i], 0.4), 0.7); A.haiku.cara(t + 3.6, 'desconfiado', 0.3);
  D.viaja(t, cam([0.35, 1.62, 4.7], [0.12, 1.0, -0.8], 36, {abertura: 0.6}), cam([0.15, 1.42, 3.75], [0.12, 1.02, -0.8], 36, {abertura: 0.6}), H.t - t + 0.4);
  D.retrato(H.t - 0.1, 'haiku', {dist: 1.95, ang: 0.22, alto: 0.06, fov: 31, empurra: 0.03, mira: [-0.05, -0.08, 0]});
  const e = quando(H, 'estávamos'); D.viaja(e - 0.05, cam([1.5, 1.35, 1.9], [0.0, 0.98, -0.75], 34, {abertura: 0.8}), cam([1.05, 1.3, 1.95], [-0.05, 1.0, -0.75], 34, {abertura: 0.8}), 3); { const tv = quando(H, 'tv'); for (const q of ['deepseek', 'mimo']) A[q].olha(tv, [-3.1, 0.95, 0.35], 0.35).cara(tv + 0.1, 'feliz', 0.2).olha(tv + 1.5, 'haiku', 0.4); }
  D.retrato(quando(H, 'ninguém') - 0.08, 'haiku', {dist: 1.62, ang: -0.16, alto: 0.02, fov: 30, empurra: 0.03}); A.haiku.cara(quando(H, 'ninguém'), 'bravo', 0.2);
  // o goleiro aponta para o vaso colado, atrás dele, e a câmera vai conferir
  const v = quando(Q, 'vaso'); A.qwen.vai(Q.t - 0.06, [2.35, 0, -0.35], -0.6, 0).vai(v - 0.05, [2.06, 0, -0.2], -0.55, 0).olha(Q.t - 0.05, 'camera', 0).aponta(Q.t + 0.12, 'vaso', {l: 'D', d: 0.36, ate: v - 0.05, vira: 0.5}).mao(v - 0.05, 'D', [-0.27, 0.36, 0.2], 0); D.viaja(Q.t - 0.06, cam([2.15, 1.1, 1.62], [2.18, 0.83, -0.4], 30, {abertura: 0.8}), cam([2.1, 1.08, 1.46], [2.18, 0.84, -0.4], 30, {abertura: 0.8}), v - Q.t);
  D.viaja(v - 0.05, cam([0.42, 1.92, 0.75], [0, 1.72, -2.23], 26, {abertura: 0.8}), cam([0.18, 1.88, 0.35], [0, 1.74, -2.23], 26, {abertura: 0.8}), Q.t + Q.d - v + 0.3);
  D.viaja(ol, cam([0.1, 1.45, 3.4], [0.12, 1.08, -0.9], 35, {abertura: 0.6}), cam([0.1, 1.42, 3.2], [0.12, 1.1, -0.9], 35, {abertura: 0.6}), 1.4); todos(c, ol - 0.1, (a, x) => a.olha(x, 'vaso', 0.4), 0.3); todos(c, ol + 0.75, (a, x) => a.olha(x, 'camera', 0.3).cara(x, 'culpado', 0.2), 0.15);
};
export const ideias = (c: Ctx) => {
  const {D, A} = c, t = c.t0, G = c.ia('glm', 0), M = c.ia('mimo'), P = c.ia('glm', 1), K = c.ia('glm', 2), Q = c.ia('qwen'), H = c.ia('haiku'), b = c.m('bola') - 0.1; casa(c, t); for (const f of c.fs) if (f.q) atua(c, f, f === K ? {poses: ['explica', 'calma']} : f === Q ? {poses: ['ombros']} : {});
  D.retrato(t - 0.04, 'glm', {dist: 2.0, ang: 0.16, alto: 0.05, fov: 31, empurra: 0.025, mira: [-0.06, -0.08, 0]}); const g = quando(G, 'gente'); D.viaja(g - 0.1, cam([-0.35, 1.4, 1.75], [-1.3, 1.02, -0.55], 34, {abertura: 0.8}), cam([-0.6, 1.36, 1.6], [-1.32, 1.03, -0.55], 34, {abertura: 0.8}), 3.4); A.haiku.cara(g + 1.2, 'desconfiado', 0.25);
  D.retrato(M.t - 0.06, 'mimo', {dist: 2.0, ang: 0.02, alto: 0.05, fov: 31, mira: [0.2, 0.0, 0], empurra: 0.03}); const fa = quando(M, 'fala'); D.retrato(fa - 0.05, 'mimo', {dist: 1.75, ang: -0.14, alto: 0.0, fov: 30, mira: [0.17, 0.0, 0], empurra: 0.03}); A.mimo.cara(fa, 'safado', 0.2).olha(quando(M, 'janela'), 'janela', 0.35);
  // o pensamento: a janela, fechada o tempo todo
  D.viaja(P.t - 0.12, cam([-1.35, 1.7, 0.55], [-2.55, 1.72, -2.5], 38, {abertura: 0.6}), cam([-1.7, 1.72, -0.1], [-2.58, 1.74, -2.5], 38, {abertura: 0.6}), 1.9); D.retrato(P.t + 1.55, 'glm', {dist: 1.68, ang: 0.1, alto: 0.02, fov: 30, empurra: 0.04}); A.glm.olha(P.t + 0.1, 'janela', 0.3).olha(P.t + 1.9, 'camera', 0.35);
  D.retrato(K.t - 0.05, 'glm', {dist: 1.9, ang: -0.22, alto: -0.06, fov: 32, empurra: 0.03, mira: [0, -0.1, 0]}); const tr = quando(K, 'tremeu'); D.treme(tr, 0.7, 1.1); A.glm.extra(tr - 0.05, tr + 0.75, (s, p) => { const k = clamp(Math.min(s / 0.12, (0.8 - s) / 0.2)); p.lado += Math.sin(s * 44) * 0.035 * k; p.cr += Math.sin(s * 51) * 0.03 * k; });
  D.retrato(Q.t - 0.06, 'qwen', {dist: 1.95, ang: -0.42, alto: 0.02, fov: 31, empurra: 0.05, mira: [0, -0.08, 0]}); const dq = Q.t + Q.d; D.viaja(dq + 0.05, cam([-0.3, 1.4, 3.2], [0.0, 1.05, -0.8], 34, {abertura: 0.7}), cam([-0.1, 1.4, 3.0], [0.0, 1.05, -0.8], 34, {abertura: 0.7}), 1);
  D.retrato(H.t - 0.06, 'haiku', {dist: 1.85, ang: -0.1, alto: 0.06, fov: 31, empurra: 0.05, mira: [0, -0.08, 0]});
  // a bola está atrás do sofá: todo mundo se ajoelha no assento e espia por cima do encosto
  for (const [q, x, y] of [['haiku', -0.86, 0.42], ['deepseek', -0.08, 0.5], ['mimo', 0.66, 0.53]] as [string, number, number][]) { const a = A[q]; D.emPe(q, b, [x, y, -0.68], PI + (x + 0.4) * -0.25).cara(b, 'culpado', 0).olha(b, 'bola', 0).corpo(b, {frente: 0.3}, 0); a.extra(b, c.t1, (_, p) => { p.senta = 0; }); for (const [l, s] of [['E', -1], ['D', 1]] as ['E' | 'D', number][]) a.apoia(b, l, [x + s * 0.21, 0.985, -1.13], [0, -1, 0], {d: 0, cima: [0, -0.1, -1], fecha: 0.35}); }
  D.some('luna', b); D.some('qwen', b); D.emPe('glm', b, [-1.78, 0, -1.42], 1.42).segura(b, 'E', 'livro').cara(b, 'culpado', 0).olha(b, 'bola', 0).corpo(b, {frente: 0.2}, 0); A.glm.palma(b, 'E', [0.1, 0.29, 0.395], [0, 0.25, -1], [-1, 0.3, 0], {d: 0, fecha: 0.3});
  D.viaja(b, cam([1.62, 0.46, -1.74], [-0.45, 0.76, -1.3], 43, {abertura: 0.5, foco: 2.3}), cam([1.42, 0.42, -1.72], [-0.5, 0.74, -1.32], 43, {abertura: 0.5, foco: 2.1}), 1.5); for (const q of ['haiku', 'deepseek', 'mimo', 'glm']) A[q].olha(b + 0.75 + (q.length % 3) * 0.08, 'camera', 0.3); A.haiku.cara(b + 0.42, 'culpado', 0.2);
};
export const verdade = (c: Ctx) => {
  const {D, A} = c, t = c.t0, L = c.ia('luna'), tt = c.m('todos'), ch = c.m('chave'), po = c.m('porta'), ve = c.m('ve'), ti = c.m('titulo'), ca = c.m('caco'); casa(c, t); for (const f of c.fs) if (f.q) atua(c, f); todos(c, t, (a) => a.olha(t, 'luna', 0).cara(t, 'culpado', 0), 0); A.luna.cara(t, 'triste', 0).olha(t, [0.6, 0.4, 0.6], 0).olha(t + 0.35, 'camera', 0.4);
  D.retrato(t, 'luna', {dist: 2.2, ang: -0.14, alto: 0.06, fov: 31, empurra: 0.035}); const jo = quando(L, 'jogamos'); D.viaja(jo - 0.05, cam([-0.9, 1.4, 2.3], [0.35, 1.05, -0.7], 36, {abertura: 0.7}), cam([-0.6, 1.4, 2.2], [0.4, 1.05, -0.7], 36, {abertura: 0.7}), 2.6); todos(c, jo + 0.1, (a, x) => { if (a.id !== 'luna') a.cara(x, 'susto', 0.16); }, 0.35);
  D.retrato(quando(L, 'escondi') - 0.1, 'luna', {dist: 2.15, ang: 0.2, alto: 0.02, fov: 31, empurra: 0.04, mira: [0.05, -0.06, 0]}); tiraCaco(c, ca); A.luna.cara(ca + 0.5, 'culpado', 0.3);
  D.viaja(tt, cam([-0.2, 1.45, 3.3], [0.35, 1.08, -0.8], 34, {abertura: 0.7}), cam([0.15, 1.42, 3.0], [0.42, 1.08, -0.8], 34, {abertura: 0.7}), 1.7); todos(c, tt - 0.2, (a, x) => { if (a.id !== 'luna') a.olha(x, 'luna', 0.3).cara(x + 0.2, 'bravo', 0.2); }, 0.2); A.luna.olha(tt + 0.3, 'camera', 0.3);
  // a chave: o caco volta correndo para a mochila, por fora do rosto
  D.viaja(ch - 0.02, cam([2.75, 1.4, 2.05], [0.35, 1.02, -0.75], 34, {abertura: 0.6}), cam([2.6, 1.35, 1.75], [0.45, 1.05, -0.75], 34, {abertura: 0.6}), 1.6); A.luna.mao(ch + 0.12, 'E', [0.42, 0.32, 0.12], 0.26).mao(ch + 0.38, 'E', [0.27, 0.42, -0.2], 0.3).segura(ch + 0.72, 'E', null).mostra(ch + 0.12, 'E', null).mao(ch + 0.85, 'E', [0.17, 0.36, 0.3], 0.35); todos(c, ch + 0.12, (a, x) => a.olha(x, 'porta', 0.26).cara(x, 'susto', 0.14).corpo(x, {pula: 0.05}, 0.12).corpo(x + 0.12, {pula: 0}, 0.2), 0.12);
  // a porta: primeiro a fresta com a mão dela na maçaneta; no corte, a mesma ação de frente, com ela entrando
  const en = po + 0.92; chegaMae(c, po, [2.72, 0, -1.3], -0.3); A.sonnet.olha(po, [0.8, 1.2, 0.4], 0); D.viaja(po, cam([1.42, 1.34, -1.02], [2.5, 1.08, -2.5], 38, {abertura: 0.6}), cam([1.5, 1.3, -1.12], [2.5, 1.08, -2.5], 38, {abertura: 0.6}), 1);
  D.viaja(en, cam([2.45, 0.82, 1.75], [2.68, 1.12, -2.3], 40, {abertura: 0.5}), cam([2.5, 0.92, 1.45], [2.7, 1.22, -2.0], 40, {abertura: 0.5}), ve - en + 0.2);
  D.retrato(ve - 0.05, 'sonnet', {dist: 1.4, ang: 0.1, alto: -0.06, fov: 33, empurra: 0.05, livre: false, mira: [0, -0.12, 0]}); A.sonnet.olha(ve + 0.15, 'vaso', 0.35).cara(ve + 0.45, 'desconfiado', 0.3);
  D.plano(ve + 1.0, (s) => { const k = suave(s / 0.32); return cam([lerp(0.9, 0.42, k), lerp(1.95, 1.8, k), lerp(0.9, -0.35, k) - s * 0.04], V, 27, {abertura: 0.7}); });
  casa(c, ti); D.porta.poe(ti, 0, 0); A.qwen.em(ti, [2.05, 0, -0.9], -0.4); D.emPe('sonnet', ti, [2.95, 0, 0.2], -0.75).cara(ti, 'desconfiado', 0).olha(ti, 'mimo', 0).mao(ti, 'ED', [0.27, 0.34, 0.14], 0); todos(c, ti, (a) => a.cara(ti, 'culpado', 0).olha(ti, 'sonnet', 0), 0); todos(c, ti + 1.1, (a, x) => a.olha(x, 'camera', 0.35), 0.4); D.viaja(ti, cam([0.9, 1.65, 4.9], [0.6, 1.42, -0.9], 38, {abertura: 0.5}), cam([0.7, 1.7, 5.4], [0.6, 1.46, -0.9], 38, {abertura: 0.5}), 3.3); D.tubo.poe(c.t1, false);
};
export const CENAS: Record<string, (c: Ctx) => void> = {vaso, sofa, ideias, verdade, mimo, luna, verdadeira, abraco, haiku, deepseek, qwen, glm, acareacao, sentenca, faxina, forno, espuma, dez, volta, abre, sobremesa, noite, quarto, presente, entrega, etiqueta, contrario, juri, praia, fim};
