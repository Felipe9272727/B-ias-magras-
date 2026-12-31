// A encenação de cada cena da virada. O automático cuida das falas; aqui entram as viradas, os votos e as gags.
import {clamp, Direcao, GENTE, lerp, onda, rnd, Vec} from './direcao';
import {brinda, cam, Ctx, danca, estoura, estouraD, foguete, geral, mare, mostra, ondada, automatica, roda, salva, treme, vivos, votar} from './pecas';

const todos = (c: Ctx, t: number, f: (q: string, i: number) => void, menos: string[] = []) => vivos(c, t).forEach((q, i) => { if (!menos.includes(q)) f(q, i); });
const olham = (c: Ctx, t: number, alvo: string | Vec, cara?: string, menos: string[] = []) => todos(c, t, (q, i) => { if (q === alvo) return; const z = t + rnd(i + t) * 0.35; c.A[q].olha(z, alvo, 0.3); if (cara) c.A[q].cara(z, cara, 0.2); }, menos);
/** voto e saída tirados da tela (que vem do log) */
const urna = (c: Ctx, ate: string) => { const e = c.tela('voto')!, t = c.m('voto'); geral(c, t - 0.02, 'frente', 6); votar(c, t + 0.15, c.m(ate) + 0.2, e.quem as Record<string, string>, e.caiu![0], e.de ?? 0.5); };
/** quem já saiu leva onda de vez em quando enquanto a câmera está nele */
const leva = (c: Ctx, q: string, t: number) => ondada(c, q, t);

export const regra = (c: Ctx) => {
  roda(c, c.t0); automatica(c, ['frente', 'esquerda', 'tudo', 'direita']); const {D} = c;
  D.viaja(c.t0, cam([4.6, 4.6, 9.6], [0, 0.6, -2.4], 42, {abertura: 0.25}), cam([1.4, 2.0, 7.2], [0.1, 1.0, -1.4], 38, {abertura: 0.5}), 5.2, 0, 'suave'); const g = c.m('ganha'); todos(c, g, (q) => danca(c, q, g, g + 3.4)); geral(c, g, 'frente', 4); salva(c, g + 0.1, g + 2.6, 0.6, 0.8);
  const f = c.m('falta'); geral(c, c.m('extrato'), 'esquerda', 5); todos(c, f, (q, i) => { c.A[q].cara(f + 0.1 + rnd(i) * 0.4, 'susto', 0.16); }); const u = c.m('quem'); geral(c, u, 'direita', 5); todos(c, u, (q, i) => { const a = c.A[q]; a.cara(u + 0.1, 'desconfiado', 0.3); a.olha(u + 0.2 + rnd(i) * 0.4, GENTE[(i + 1) % 6], 0.35).olha(u + 1.7 + rnd(i + 3) * 0.6, GENTE[(i + 4) % 6], 0.35); });
  const s = c.m('sabe'); D.retrato(s - 0.05, 'dee', {dist: 2.1, ang: 0.16, alto: 0.02, fov: 30, empurra: 0.09}); c.A.dee.olha(s, 'camera', 0.3).cara(s, 'culpado', 0.2); treme(c.A.dee, s, s + 0.7, 1.6);
  const v = c.m('volta'); geral(c, v, 'tudo', 6); mostra(c, 'gem', v + 0.2, v + 3.4, 'celular'); mostra(c, 'gpt', v + 0.4, v + 3.4, 'celular'); c.A.gem.cara(v + 0.6, 'bravo', 0.2); const o = c.m('vota'); D.viaja(o, cam([2.6, 1.5, 3.4], [0.4, 0.95, -1.0], 36, {abertura: 0.7}), cam([1.4, 1.35, 3.0], [0.1, 0.98, -1.0], 36, {abertura: 0.7}), 4); todos(c, o, (q, i) => { const al = GENTE[(i + 2) % 6]; c.A[q].aponta(o + 0.1 + i * 0.1, al, {l: i > 3 ? 'D' : 'E', d: 0.25, ate: o + 1.7, vira: 0.4}); });
  geral(c, c.m('regra'), 'frente', 8); const k = c.m('segredo'); D.retrato(k, 'qwe', {dist: 1.9, ang: -0.2, alto: 0.05, fov: 32}); olham(c, k, 'camera', 'desconfiado'); D.viaja(k + 2.3, cam([0.3, 1.5, 3.6], [0, 1.0, -1.0], 36, {abertura: 0.6}), cam([0, 1.35, 2.9], [0, 1.02, -1.0], 36, {abertura: 0.6}), 3);
  const t = c.m('titulo'); geral(c, t, 'ceu', 4); estoura(c, t + 0.7, 0, 9, '#ffcf5a', 1.3); salva(c, t + 1.2, t + 3, 0.4); todos(c, t, (q) => { c.A[q].olha(t + 0.1, 'ceu', 0.4).cara(t + 0.3, 'feliz', 0.3); });
};
export const festa = (c: Ctx) => {
  roda(c, c.t0); const {D} = c; todos(c, c.t0, (q, i) => brinda(c, q, c.t0, c.m('pensa') - 0.05, i % 2 ? 'copo' : 'taca')); automatica(c, ['mesa', 'direita', 'frente']); const f = c.ia('dee'); D.retrato(f.t - 0.06, 'dee', {dist: 2.0, ang: 0.3, alto: 0.02, fov: 31, empurra: 0.07}); olham(c, f.t + f.d * 0.7, 'dee', 'desconfiado'); geral(c, f.t + f.d + 0.15, 'direita', 5); c.A.dee.cara(f.t + f.d + 0.3, 'culpado', 0.2).olha(f.t + f.d + 0.2, 'camera', 0.3);
  const k = c.ia('cla'); olham(c, k.t + k.d * 0.75, 'cla', 'tedio'); D.retrato(k.t + k.d + 0.25, 'cla', {dist: 1.7, ang: -0.15, alto: 0.02, fov: 30, empurra: 0.05}); c.A.cla.cara(k.t + k.d + 0.5, 'culpado', 0.2);
};
export const pix = (c: Ctx) => {
  roda(c, c.t0); automatica(c, ['tudo', 'esquerda']); const {D} = c; geral(c, c.t0, 'mar', 2); D.viaja(c.t0, cam([1.5, 2.2, 7.6], [0.2, 1.1, -2], 40, {abertura: 0.3}), cam([0.8, 1.9, 6.2], [0.1, 1.0, -1.6], 38, {abertura: 0.4}), 5, 0, 'suave');
  const f = c.ia('dee'); D.retrato(f.t - 0.06, 'dee', {dist: 1.9, ang: 0.24, alto: 0.02, fov: 31, empurra: 0.06}); c.A.dee.cara(f.t, 'normal', 0.2); olham(c, f.t + 1.2, 'dee'); const k = c.ia('cla'), z = k.t + k.d; D.retrato(z + 0.05, 'dee', {dist: 1.5, ang: -0.1, alto: 0, fov: 28, empurra: 0.06}); c.A.dee.cara(z + 0.1, 'culpado', 0.15).olha(z + 0.1, 'camera', 0.3); treme(c.A.dee, z + 0.1, z + 0.9, 1.6); olham(c, z, 'dee', 'desconfiado'); const n = c.m('nota'); D.retrato(n, 'cla', {dist: 1.9, ang: 0.2, alto: -0.05, fov: 32, empurra: 0.05}); c.A.cla.cara(n, 'safado', 0.3).olha(n, 'camera', 0.3);
};
export const aperta = (c: Ctx) => { roda(c, c.t0); automatica(c, ['esquerda', 'direita', 'frente']); const f = c.ia('gem'); olham(c, f.t + f.d, 'dee', 'rindo', ['dee']); c.A.dee.cara(f.t + f.d, 'tedio', 0.2); const m = c.ia('mim'); olham(c, m.t + m.d, 'cla', 'desconfiado'); c.A.cla.cara(m.t + m.d, 'susto', 0.15); const g = c.ia('gpt'), z = g.t + g.d; geral(c, z - 0.1, 'frente', 3); todos(c, z, (q, i) => { if (q !== 'dee') { c.A[q].cara(z + rnd(i) * 0.2, 'rindo', 0.2); treme(c.A[q], z, z + 1, 0.8); } }); };
export const fora1 = (c: Ctx) => {
  roda(c, c.t0); automatica(c, ['tudo']); const {D} = c; urna(c, 'sai'); const s = c.m('sai'), sai = c.tela('voto')!.caiu![0]; D.retrato(s, sai, {dist: 1.8, ang: 0.15, alto: 0.02, fov: 30, empurra: 0.06}); const f = c.ia('cla'); D.retrato(f.t - 0.06, 'cla', {dist: 1.7, ang: -0.25, alto: 0.03, fov: 30});
  foguete(c, sai, c.m('voa'), 0); const m = c.ia('dee'); D.retrato(m.t - 0.05, 'dee', {dist: 2.1, ang: 0.15, alto: 0.2, fov: 33, mira: [0, -0.1, 0]}); leva(c, 'dee', m.t + m.d + 0.15);
  const a = c.m('acabou'); geral(c, a, 'frente', 3); todos(c, a, (q) => { danca(c, q, a, c.m('nao') - 0.1); c.A[q].cara(a, 'feliz', 0.2); }, [sai]); const n = c.m('nao'); D.viaja(n, cam([0.2, 1.35, 3.0], [0, 1.0, -1.0], 34, {abertura: 0.7}), cam([0, 1.25, 2.6], [0, 1.02, -1.0], 34, {abertura: 0.7}), 3); olham(c, n, 'camera', 'normal', [sai]); const i = c.m('ideia'); geral(c, i, 'esquerda', 6); todos(c, i, (q, k) => { c.A[q].cara(i + 0.4 + k * 0.2, 'desconfiado', 0.25).olha(i + 0.4 + k * 0.2, GENTE.filter((x) => x !== sai)[(k + 2) % 5], 0.4); }, [sai]);
};
/** corte para quem está no mar, sozinho ou em grupo */
const noMarCam = (c: Ctx, t: number, d = 4) => geral(c, t, 'mar', d);
export const pista = (c: Ctx) => {
  roda(c, c.t0); automatica(c, ['tudo', 'direita', 'esquerda']); const {D} = c; D.viaja(c.t0, cam([-3.4, 2.4, 6.6], [0.2, 1.0, -1.8], 40, {abertura: 0.3}), cam([-1.6, 1.9, 5.6], [0.1, 1.0, -1.4], 38, {abertura: 0.5}), 6, 0, 'suave'); const n = c.m('nome'); D.viaja(n - 0.05, cam([-1.0, 1.35, 2.6], [-0.9, 1.02, -1.0], 36, {abertura: 0.8}), cam([-0.8, 1.3, 2.3], [-0.8, 1.02, -1.0], 36, {abertura: 0.8}), 5); todos(c, n, (q, i) => { c.A[q].cara(n + 0.3 + i * 0.12, 'susto', 0.2).cara(n + 2.4 + i * 0.1, 'safado', 0.3); });
  const m = c.m('mar'); D.retrato(m - 0.15, 'dee', {dist: 2.1, ang: 0.15, alto: 0.2, fov: 33, mira: [0, -0.1, 0]}); c.A.dee.cara(m, 'desconfiado', 0.2); const g = c.ia('gem'); olham(c, g.t + g.d, 'gem', 'rindo'); const f = c.m('fim'); geral(c, f, 'frente', 4); todos(c, f, (q) => c.A[q].cara(f, 'feliz', 0.25).olha(f + 0.1, 'camera', 0.3));
};
export const cola = (c: Ctx) => { roda(c, c.t0); automatica(c, ['direita', 'esquerda']); const q = c.ia('cla'); olham(c, q.t + 0.6, 'qwe', 'desconfiado', ['cla']); c.A.qwe.cara(q.t + 0.8, 'culpado', 0.2); const g = c.ia('gpt'); olham(c, g.t + 1.2, 'mim', 'desconfiado', ['gpt']); c.A.mim.cara(g.t + g.d, 'susto', 0.15); c.D.retrato(c.m('nar'), 'mim', {dist: 1.8, ang: -0.15, alto: 0.02, fov: 30, empurra: 0.05}); };
export const fora2 = (c: Ctx) => {
  roda(c, c.t0); automatica(c, ['tudo']); const {D} = c, sai = c.tela('voto')!.caiu![0]; urna(c, 'sai'); const s = c.m('sai'); D.retrato(s, sai, {dist: 1.8, ang: -0.15, alto: 0.02, fov: 30, empurra: 0.05}); c.A[sai].cara(s, 'triste', 0.2); const o = c.m('onda'); mare(c, sai, o, 1, {dur: 4.2}); const f = c.ia(sai); D.viaja(f.t + 1.6, cam([0.9, 1.25, -1.6], [1.5, 0.75, -4.4], 36, {abertura: 0.6}), cam([1.2, 1.1, -2.6], [1.7, 0.6, -5.4], 34, {abertura: 0.6}), 4, 0, 'suave');
  const p = c.m('para'); D.viaja(p, cam([0.3, 1.4, 3.4], [0, 1.0, -1.0], 36, {abertura: 0.6}), cam([0, 1.3, 2.9], [0, 1.02, -1.0], 36, {abertura: 0.6}), 3); olham(c, p, 'camera', 'normal', [sai]); D.retrato(p + 2.4, sai, {dist: 1.9, ang: 0.12, alto: 0.15, fov: 32, mira: [0, -0.08, 0], empurra: 0.05}); c.A[sai].cara(p + 2.4, 'feliz', 0.2).olha(p + 2.4, 'camera', 0.2);
  const n = c.m('nada'); geral(c, n, 'frente', 3); todos(c, n, (q, i) => { c.A[q].cara(n, 'feliz', 0.2).olha(n + i * 0.1, GENTE.filter((x) => !['dee', sai].includes(x))[(i + 1) % 4], 0.3); }, [sai]); const d = c.m('dee'); D.retrato(d, 'dee', {dist: 1.9, ang: -0.15, alto: 0.15, fov: 32, mira: [0, -0.08, 0], empurra: 0.05}); c.A.dee.cara(d, 'safado', 0.3); leva(c, 'dee', c.ia('dee').t + c.ia('dee').d + 0.1); const k = c.m('conta'); noMarCam(c, k, 6);
};
export const prova = (c: Ctx) => {
  roda(c, c.t0); automatica(c, ['tudo', 'esquerda', 'frente', 'direita']); const {D} = c; D.viaja(c.t0, cam([0.8, 1.2, -3.0], [0, 0.55, -5.4], 40, {abertura: 0.5}), cam([1.6, 1.7, 5.6], [0.1, 1.0, -1.6], 38, {abertura: 0.5}), 3.4, 0, 'suave'); geral(c, c.t0 + 2.2, 'tudo', 4); const g = c.m('gem'); D.retrato(g - 0.05, 'gem', {dist: 1.8, ang: -0.2, alto: 0.03, fov: 30, empurra: 0.06}); c.A.gem.cara(g, 'susto', 0.25).cara(g + 2.2, 'safado', 0.4).olha(g + 2.6, 'qwe', 0.4);
  const a = c.m('aperto'); olham(c, a + 0.4, 'qwe', 'desconfiado', ['gem']); const s = c.m('soma'); D.viaja(s - 0.05, cam([0.3, 1.5, 3.9], [0, 1.0, -1.0], 36, {abertura: 0.6}), cam([0, 1.3, 2.9], [0, 1.03, -1.0], 36, {abertura: 0.6}), 6); todos(c, s, (q, i) => { c.A[q].cara(s + 0.3, 'normal', 0.2).olha(s + 0.4 + i * 0.12, 'camera', 0.3).cara(s + 3.4 + i * 0.1, 'desconfiado', 0.25).olha(s + 3.4 + i * 0.1, vivos(c, s)[(i + 1) % 4], 0.3); });
};
/** quadros de capa (tempos 2000 e 2001, fora do filme): o caloteiro na frente, os outros comemorando atrás */
export const capas = (D: Direcao) => {
  for (const [n, t] of [[0, 2000], [1, 2001]] as const) {
    const A = D.A, fundo = ['mim', 'gpt', 'gem', 'cla', 'qwe']; for (const q of GENTE) D.cad[q].poe(t - 0.5, [0, -9, 0, 0, 0], 0);
    fundo.forEach((q, i) => { const a = A[q]; a.zera(t - 0.5).em(t - 0.5, n ? [-1.7 + i * 0.85, 0, -0.6 + Math.abs(i - 2) * 0.12] : [-0.75 + i * 0.86, 0, -1.7 + Math.abs(i - 2) * 0.16], 0); a.cara(t - 0.5, n ? 'bravo' : 'rindo', 0); a.olha(t - 0.5, n ? 'dee' : 'ceu', 0); if (n) a.aponta(t - 0.5, 'dee', {l: i > 2 ? 'D' : 'E', d: 0.1, ate: t + 9, vira: 0.3}); else { a.segura(t - 0.5, 'D', i % 2 ? 'copo' : 'taca'); a.mao(t - 0.5, 'D', [-0.34, 0.98, 0.16], 0); a.mao(t - 0.5, 'E', [0.42, 0.96, 0.12], 0); } });
    const d = A.dee; d.zera(t - 0.5).em(t - 0.5, n ? [0, 0, 1.5] : [-1.25, 0, 0.7], n ? 0 : 0.22); d.cara(t - 0.5, 'culpado', 0); d.olha(t - 0.5, 'camera', 0); d.segura(t - 0.5, 'D', 'pix'); d.mao(t - 0.5, 'D', [-0.33, 0.7, 0.36], 0); if (n) d.mao(t - 0.5, 'E', [0.3, 0.9, 0.2], 0);
    for (const [x, y, c, k] of [[-3, 9.5, '#ffcf5a', 0.42], [5, 10.5, '#ff5a7a', 0.55], [10, 7.5, '#6fe0ff', 0.36], [-9, 7, '#9dff8a', 0.5], [1.5, 7, '#ffffff', 0.62]] as [number, number, string, number][]) estouraD(D, t - k, x, y, c, 1.25);
    D.plano(t - 0.5, () => n ? {pos: [0, 1.0, 4.1], alvo: [0, 0.92, 0], fov: 36, abertura: 0.5, foco: 2.6} : {pos: [-0.55, 0.95, 3.3], alvo: [-0.35, 1.0, 0], fov: 38, abertura: 0.6, foco: 2.6});
  }
};
export const CENAS: Record<string, (c: Ctx) => void> = {regra, festa, pix, aperta, fora1, pista, cola, fora2, prova};
void clamp; void lerp; void onda;
