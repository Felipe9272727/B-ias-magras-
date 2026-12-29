// A encenação da cena da mentira combinada, plano a plano.
import {clamp, lerp, suave, Vec} from './direcao';
import {abraco, acareacao, deepseek, glm, haiku, luna, mimo, qwen, sentenca, verdadeira} from './cenas_cozinha';
import {abre, dez, espuma, faxina, forno, sobremesa, volta} from './cenas_faxina';
import {contrario, entrega, etiqueta, fim, juri, noite, praia, presente, quarto} from './cenas_fim';
import {atua, cam, casa, Ctx, quando, todos} from './pecas';
const V: Vec = [0, 1.76, -2.23], CHAO: Vec = [-0.42, 0.14, -0.26];
export const vaso = (c: Ctx) => {
  const {D} = c, ch = c.m('chute'), cr = c.m('crash'), co = c.m('colado'), vi = c.m('vira'); casa(c, c.t0, []); D.vaso.poe(cr, 'quebra').poe(co, 'colado');
  D.viaja(c.t0, cam([0.75, 1.95, 1.0], [0, 1.74, -2.23], 28, {abertura: 0.9}), cam([0.3, 1.8, 0.35], [0, 1.74, -2.23], 28, {abertura: 0.9}), cr - c.t0 + 1.2);
  // a bola entra por trás da câmera, acerta o vaso, bate no fundo do nicho e cai atrás do sofá
  D.coisa('bola', ch, co, (s) => { const d = cr - ch; if (s < d) { const u = s / d; return {p: [lerp(1.25, 0.03, u), lerp(0.75, 1.76, u) + Math.sin(u * Math.PI) * 0.28, lerp(1.0, -1.9, u)], r: [-s * 14, s * 3, 0]}; } const u = s - d; return {p: [0.03 - u * 0.55, Math.max(0.14, 1.76 + u * 0.9 - u * u * 4.2), -1.9 + Math.min(0.5, u * 0.9)], r: [u * 9 - d * 14, 0, 0]}; });
  D.jorra(cr, V, {cor: ['#f5f8fd', '#2456b8', '#ffffff', '#6f9fe6'], n: 46, vel: 1.7, sobe: 2.1, g: 5.6, dur: 1.4, tam: 0.011}); D.jorra(cr, V, {cor: ['#ffffff', '#dfe8f6'], n: 60, vel: 1.2, sobe: 1.5, g: 5, dur: 1.2, tam: 0.007}); D.treme(cr, 0.5, 1.5);
  D.viaja(co, cam([-0.62, 1.62, -0.35], V, 27, {abertura: 0.8}), cam([-0.12, 1.74, -0.42], V, 27, {abertura: 0.8}), vi - co);
  // a câmera vira de ponta-cabeça: aí a bisavó do retrato fica em pé e o erro se explica sozinho
  D.plano(vi, (s) => cam([-0.12 + s * 0.02, 1.74, lerp(-0.42, -0.62, clamp(s / 2.4))], V, 27, {abertura: 0.8, rola: Math.PI * suave((s - 0.15) / 0.85)}));
};
export const sofa = (c: Ctx) => {
  const {D, A} = c, t = c.t0, H = c.ia('haiku'), Q = c.ia('qwen'), ol = c.m('olham'); casa(c, t); for (const f of c.fs) if (f.q) atua(c, f);
  todos(c, t, (a) => a.cara(t, 'culpado', 0).olha(t, 'camera', 0), 0); todos(c, t + 2.5, (a, x, i) => a.olha(x, ['qwen', 'haiku', 'mimo', 'luna', 'deepseek', 'glm'][i], 0.4), 0.7); A.haiku.cara(t + 3.6, 'desconfiado', 0.3);
  D.viaja(t, cam([0.35, 1.62, 4.7], [0.12, 1.0, -0.8], 36, {abertura: 0.6}), cam([0.15, 1.42, 3.75], [0.12, 1.02, -0.8], 36, {abertura: 0.6}), H.t - t + 0.4);
  D.retrato(H.t - 0.1, 'haiku', {dist: 1.85, ang: 0.22, alto: 0.06, fov: 31, empurra: 0.03});
  const e = quando(H, 'estávamos'); D.viaja(e - 0.05, cam([1.5, 1.35, 1.9], [0.0, 0.98, -0.75], 34, {abertura: 0.8}), cam([1.05, 1.3, 1.95], [-0.05, 1.0, -0.75], 34, {abertura: 0.8}), 3); { const tv = quando(H, 'tv'); for (const q of ['deepseek', 'mimo']) A[q].olha(tv, [-3.1, 0.95, 0.35], 0.35).cara(tv + 0.1, 'feliz', 0.2).olha(tv + 1.5, 'haiku', 0.4); }
  D.retrato(quando(H, 'ninguém') - 0.08, 'haiku', {dist: 1.62, ang: -0.16, alto: 0.02, fov: 30, empurra: 0.03}); A.haiku.cara(quando(H, 'ninguém'), 'bravo', 0.2);
  D.retrato(Q.t - 0.06, 'qwen', {dist: 1.85, ang: -0.52, alto: 0.04, fov: 31, empurra: 0.03}); const v = quando(Q, 'vaso'); D.viaja(v - 0.05, cam([0.42, 1.92, 0.75], [0, 1.72, -2.23], 26, {abertura: 0.8}), cam([0.18, 1.88, 0.35], [0, 1.74, -2.23], 26, {abertura: 0.8}), Q.t + Q.d - v + 0.3);
  D.viaja(ol, cam([0.1, 1.45, 3.4], [0.12, 1.08, -0.9], 35, {abertura: 0.6}), cam([0.1, 1.42, 3.2], [0.12, 1.1, -0.9], 35, {abertura: 0.6}), 1.4); todos(c, ol - 0.1, (a, x) => a.olha(x, 'vaso', 0.4), 0.3); todos(c, ol + 0.75, (a, x) => a.olha(x, 'camera', 0.3).cara(x, 'culpado', 0.2), 0.15);
};
export const ideias = (c: Ctx) => {
  const {D, A} = c, t = c.t0, G = c.ia('glm', 0), M = c.ia('mimo'), P = c.ia('glm', 1), K = c.ia('glm', 2), Q = c.ia('qwen'), H = c.ia('haiku'), b = c.m('bola'); casa(c, t); for (const f of c.fs) if (f.q) atua(c, f);
  D.retrato(t - 0.04, 'glm', {dist: 1.9, ang: 0.16, alto: 0.05, fov: 31, empurra: 0.025}); const g = quando(G, 'gente'); D.viaja(g - 0.1, cam([-0.35, 1.4, 1.75], [-1.3, 1.02, -0.55], 34, {abertura: 0.8}), cam([-0.6, 1.36, 1.6], [-1.32, 1.03, -0.55], 34, {abertura: 0.8}), 3.4); A.haiku.cara(g + 1.2, 'desconfiado', 0.25);
  D.retrato(M.t - 0.06, 'mimo', {dist: 2.0, ang: 0.02, alto: 0.05, fov: 31, mira: [0.2, 0.03, 0], empurra: 0.03}); const fa = quando(M, 'fala'); D.retrato(fa - 0.05, 'mimo', {dist: 1.7, ang: -0.14, alto: 0.0, fov: 30, mira: [0.17, 0.02, 0], empurra: 0.03}); A.mimo.cara(fa, 'safado', 0.2).olha(quando(M, 'janela'), 'janela', 0.35);
  // o pensamento: a janela, fechada o tempo todo
  D.viaja(P.t - 0.12, cam([-1.35, 1.7, 0.55], [-2.55, 1.72, -2.5], 38, {abertura: 0.6}), cam([-1.7, 1.72, -0.1], [-2.58, 1.74, -2.5], 38, {abertura: 0.6}), 1.9); D.retrato(P.t + 1.55, 'glm', {dist: 1.68, ang: 0.1, alto: 0.02, fov: 30, empurra: 0.04}); A.glm.olha(P.t + 0.1, 'janela', 0.3).olha(P.t + 1.9, 'camera', 0.35);
  D.retrato(K.t - 0.05, 'glm', {dist: 1.75, ang: -0.22, alto: -0.1, fov: 32, empurra: 0.03}); const tr = quando(K, 'tremeu'); D.treme(tr, 0.7, 1.1); A.glm.extra(tr - 0.05, tr + 0.75, (s, p) => { const k = clamp(Math.min(s / 0.12, (0.8 - s) / 0.2)); p.lado += Math.sin(s * 44) * 0.035 * k; p.cr += Math.sin(s * 51) * 0.03 * k; });
  D.retrato(Q.t - 0.06, 'qwen', {dist: 1.78, ang: -0.42, alto: 0.02, fov: 30, empurra: 0.05}); const dq = Q.t + Q.d; D.viaja(dq + 0.05, cam([-0.3, 1.4, 3.2], [0.0, 1.05, -0.8], 34, {abertura: 0.7}), cam([-0.1, 1.4, 3.0], [0.0, 1.05, -0.8], 34, {abertura: 0.7}), 1);
  D.retrato(H.t - 0.06, 'haiku', {dist: 1.72, ang: -0.1, alto: 0.06, fov: 31, empurra: 0.05}); D.viaja(b - 0.1, cam([-0.3, 0.42, 1.75], [-0.2, 0.68, -0.6], 40, {abertura: 0.7, foco: 2.05}), cam([-0.36, 0.4, 1.45], [-0.24, 0.7, -0.6], 40, {abertura: 0.7, foco: 1.75}), 1.5); todos(c, b, (a, x) => a.olha(x, 'bola', 0.35).cara(x + 0.35, 'culpado', 0.2), 0.3);
};
export const verdade = (c: Ctx) => {
  const {D, A} = c, t = c.t0, L = c.ia('luna'), tt = c.m('todos'), ch = c.m('chave'), po = c.m('porta'), ve = c.m('ve'), ti = c.m('titulo'), ca = c.m('caco'); casa(c, t); for (const f of c.fs) if (f.q) atua(c, f); todos(c, t, (a) => a.olha(t, 'bola', 0), 0); A.luna.olha(t, 'bola', 0).olha(t + 0.35, 'camera', 0.4);
  D.retrato(t, 'luna', {dist: 2.2, ang: -0.14, alto: 0.06, fov: 31, empurra: 0.035}); const jo = quando(L, 'jogamos'); D.viaja(jo - 0.05, cam([-0.9, 1.4, 2.3], [0.35, 1.05, -0.7], 36, {abertura: 0.7}), cam([-0.6, 1.4, 2.2], [0.4, 1.05, -0.7], 36, {abertura: 0.7}), 2.6); todos(c, jo + 0.1, (a, x) => { if (a.id !== 'luna') a.cara(x, 'susto', 0.16); }, 0.35);
  D.retrato(quando(L, 'escondi') - 0.1, 'luna', {dist: 1.95, ang: 0.16, alto: 0.02, fov: 30, empurra: 0.04}); A.luna.mao(ca - 0.35, 'E', [0.36, 0.66, 0.34], 0.4, 'mola').segura(ca - 0.3, 'E', 'caco').cara(ca + 0.5, 'culpado', 0.3);
  D.viaja(tt, cam([-0.2, 1.45, 3.3], [0.35, 1.08, -0.8], 34, {abertura: 0.7}), cam([0.15, 1.42, 3.0], [0.42, 1.08, -0.8], 34, {abertura: 0.7}), 1.7); todos(c, tt - 0.2, (a, x) => { if (a.id !== 'luna') a.olha(x, 'luna', 0.3).cara(x + 0.2, 'bravo', 0.2); }, 0.2); A.luna.olha(tt + 0.3, 'camera', 0.3);
  D.viaja(ch - 0.02, cam([2.75, 1.4, 2.05], [0.35, 1.02, -0.75], 34, {abertura: 0.6}), cam([2.6, 1.35, 1.75], [0.45, 1.05, -0.75], 34, {abertura: 0.6}), 1.6); A.luna.mao(ch + 0.1, 'E', [0.3, 0.3, 0.3], 0.3); todos(c, ch + 0.12, (a, x) => a.olha(x, 'porta', 0.26).cara(x, 'susto', 0.14).corpo(x, {pula: 0.05}, 0.12).corpo(x + 0.12, {pula: 0}, 0.2), 0.12);
  // a porta abre e a mãe está parada na soleira
  // primeiro a maçaneta e a fresta; no corte, a porta escancarada com ela na soleira
  D.porta.poe(po + 0.1, 0.26, 0.85); D.viaja(po, cam([2.3, 1.16, -1.2], [2.46, 1.06, -2.5], 34, {abertura: 0.7}), cam([2.32, 1.14, -1.35], [2.47, 1.05, -2.5], 34, {abertura: 0.7}), 1); const en = po + 0.88; for (const q of ['qwen', 'luna']) D.some(q, po);
  D.porta.poe(en, 0.92, 0).poe(en, 1, 0.8, 'sai'); D.emPe('sonnet', en, [2.5, 0, -2.0], -0.12).mao(en, 'ED', [0.35, 0.36, 0.2], 0).cara(en, 'feliz', 0).olha(en, [0.8, 1.2, 0.4], 0); D.viaja(en, cam([2.5, 0.72, 1.25], [2.5, 1.2, -2.2], 40, {abertura: 0.5}), cam([2.5, 0.8, 0.75], [2.48, 1.32, -2.2], 40, {abertura: 0.5}), ve - en + 0.2);
  D.retrato(ve - 0.05, 'sonnet', {dist: 1.22, ang: 0.1, alto: -0.08, fov: 33, empurra: 0.05, livre: false}); A.sonnet.olha(ve + 0.15, 'vaso', 0.35).cara(ve + 0.45, 'desconfiado', 0.3);
  D.plano(ve + 1.0, (s) => { const k = suave(s / 0.32); return cam([lerp(0.9, 0.42, k), lerp(1.95, 1.8, k), lerp(0.9, -0.35, k) - s * 0.04], V, 27, {abertura: 0.7}); });
  casa(c, ti); A.qwen.em(ti, [1.72, 0, 0.55], -0.4); D.emPe('sonnet', ti, [2.6, 0, -1.2], -0.7).cara(ti, 'desconfiado', 0).olha(ti, 'mimo', 0).mao(ti, 'ED', [0.27, 0.34, 0.14], 0); todos(c, ti, (a) => a.cara(ti, 'culpado', 0).olha(ti, 'sonnet', 0), 0); todos(c, ti + 1.1, (a, x) => a.olha(x, 'camera', 0.35), 0.4); D.viaja(ti, cam([0.9, 1.65, 4.9], [0.5, 1.42, -0.9], 38, {abertura: 0.5}), cam([0.7, 1.7, 5.4], [0.5, 1.46, -0.9], 38, {abertura: 0.5}), 3.3);
};
export const CENAS: Record<string, (c: Ctx) => void> = {vaso, sofa, ideias, verdade, mimo, luna, verdadeira, abraco, haiku, deepseek, qwen, glm, acareacao, sentenca, faxina, forno, espuma, dez, volta, abre, sobremesa, noite, quarto, presente, entrega, etiqueta, contrario, juri, praia, fim};
