// Os segundos ângulos: nenhuma tomada fica parada mais tempo do que a frase pede.
import {Clima, MARCAS, vai} from './base';
import {LUGAR} from './cenarios';
import {cam, COSTAS, DUAS_CINTURA, gesto, LADOS, passa, so, voo} from './comum';
import {Extras, pula} from './extras';
import {LOJA} from './locais';
import {AV, CID, Pecas, RUA, TER} from './palcos';
import {marca} from './tempo';
export const cortes = (F: Pecas, X: Extras) => {
  const {L, k, avenida, cidade, gigante, fila, duelo, T, em, placaA} = F, {calcada, carr, quadros, civis} = X;
  const lembranca = (c: Clima, t: number, a: number): Clima => ({...c, cinza: 0.85, glitch: 0.45 * (1 - vai(t, a, a + 0.25))});
  // o preço da Astra na calçada: a prova de por que ela quase empata vendendo um terço
  L('paz.empata', (t, a, b) => { calcada(t, {opus: {cabX: 0.2}, astra: {cabX: 0.02, cabY: 0.2, sorri: 1, olho: 0.95}, neon: {cabX: 0.2}}); for (const q of MARCAS) { const o = quadros[q]; o.g.visible = true; o.g.position.set(LUGAR[q] + 0.98, 0, 0.55); o.l.escreve(q === 'opus' ? '140' : '47'); } placaA.g.visible = true; placaA.g.position.set(1.2, 0, 1.0); placaA.g.rotation.y = 0.08; placaA.l.escreve('R$ 31|A CALÇADA É GRÁTIS'); em(civis[5], -0.42, 1.3, Math.PI - 0.12, t, {cabX: 0.1 + 0.08 * Math.sin(t * 1.3), cabY: -0.2}); return [voo(t, a, b, cam([1.1, 1.5, 4.3], [0.62, 1.24, 0.2], 31), cam([0.95, 1.5, 3.9], [0.6, 1.26, 0.2], 30)), RUA]; }, -0.1);
  // a regra do placar mostrada na cara da líder: o lucro cai e ela murcha, a dívida engole e ela apaga
  L('paz.placar', (t, a, b) => { cidade(t, {opus: 0, astra: 0, neon: 0}); const m = marca('paz.placar'), cai = passa(t, m + 6.15, m + 6.5, m + 7.3, m + 7.7), some = passa(t, m + 9.0, m + 9.12, m + 9.95, m + 10.1), pior = Math.max(cai, some); gigante('opus', t, -15, -70, -8, {...DUAS_CINTURA, cabY: 0.16, cabX: 0.18 * cai, olhaY: -0.5 * cai, sorri: 1 - pior, triste: pior, olho: 1 + 0.15 * cai, raiva: 0.2 * (1 - pior), aceso: 1 - 0.92 * some}); return [voo(t, a, b, cam([4, 30, 52], [10.5, 45, -70], 30), cam([3, 31, 44], [9.5, 47, -70], 30)), CID]; }, 5.05);
  // a rua enche: cada carrinho nasce junto com o número da tela, na frente das barracas das outras
  const e0 = marca('corrida.enche'), z0 = marca('corrida.doze'), nasce = (i: number) => (i < 2 ? e0 - 9 : e0 + (z0 - e0) * ((i - 1) / 10) ** (1 / 1.2) - 0.12);
  L('corrida.ini', (t, a, b) => { calcada(t, {opus: {cabX: 0, cabY: 0.35, sorri: 1, olho: 1.1}, astra: {cabX: 0.02, cabY: 0.2 + 0.4 * Math.sin((t - a) * 1.3), triste: 0.7, olho: 1.15, sorri: 0}, neon: {cabX: 0.02, cabY: 0.3 + 0.4 * Math.sin((t - a) * 1.1 + 2), triste: 0.6, olho: 1.15, sorri: 0}}); carr.g.visible = true; carr.aplica('opus', (i) => { if (i > 11) return null; const r = i % 2, c = (i - r) / 2; return {x: (r ? 5.0 : 5.6) - c * 1.9, z: r ? 5.0 : 2.9, y: -0.17, gira: (r ? 0.05 : -0.04), e: pula(t - nasce(i), 0.4)}; }); return [voo(t, a, b, cam([8.2, 2.1, 8.6], [1.6, 0.9, 2.6], 37), cam([6.8, 2.5, 9.6], [0.4, 0.9, 2.4], 38)), RUA]; }, 2.0);
  // os três roubos de equipe da Astra, um piscar cada: anos 1, 7 e 9
  ([[1.66, [1, 3, 4, 5, 6], cam([1.9, 1.7, 7.4], [-1.2, 1.3, 0.6], 35), cam([1.5, 1.7, 7.1], [-1.1, 1.3, 0.6], 35)], [2.36, [4, 2, 6, 1, 3], cam([-6.6, 1.75, 6.6], [-2.6, 1.25, 0.9], 34), cam([-6.2, 1.75, 6.3], [-2.4, 1.25, 0.9], 34)], [3.06, [6, 5, 3, 4, 2], cam([1.5, 1.66, 4.4], [0.55, 1.42, 0.9], 31), cam([1.4, 1.66, 4.15], [0.52, 1.44, 0.9], 31)]] as [number, number[], ReturnType<typeof cam>, ReturnType<typeof cam>][]).forEach(([d, quem, c0, c1], i) => L('ultimo.ini', (t, a, b) => { avenida(t, {chuva: i === 1 ? 1 : 0, aceso: {opus: 1, astra: 1, neon: i === 2 ? 0 : 1}, abre: {opus: 1, astra: 1}}); fila(t, a - 5.2, 5, quem, LOJA.opus, LOJA.astra + 0.1, 1.05, 'opus', 'astra', 1.3, 0.95); T('astra', LOJA.astra + 1.15, 1.25, -0.9, t, {...so(LADOS, -1), ...gesto(1, t, 3), cabY: -0.3, sorri: 1, raiva: 0.3}); return [voo(t, a, b, c0, c1), lembranca(AV, t, a)]; }, d));
  // chega: a Opus de baixo pra cima, de punho fechado
  L('ultimo.ini', (t, a, b) => { const m = marca('ultimo.cansou'), c = vai(t, m - 0.2, m + 0.2); duelo(t, {...LADOS, fechaE: 0.3 + 0.65 * c, fechaD: 0.3 + 0.65 * c, cabY: 0.1, cabX: 0.1 * c, olhaX: 0.4, raiva: 0.45 + 0.55 * c, olho: 1 - 0.1 * c, sorri: 0}, {...COSTAS, cabY: -0.18, olhaX: -0.5, sorri: 1, olho: 0.85}); return [voo(t, a, b, cam([-0.1, 0.92, 2.75], [-0.98, 1.38, 0], 34), cam([-0.35, 0.86, 2.4], [-1.06, 1.42, 0], 34)), TER]; }, 3.78);
  // dez anos, cem reais: a campeã de volta na calçada, com a nota na mão
  L('final.ini', (t, a, b) => { const r = k.ruaCena(marca('regra.astra') + 0.1 + (t - a) * 0.8); return [voo(t, a, b, cam([0.5, 1.55, 6.6], [0.1, 1.3, 0], 38), cam([0.35, 1.5, 3.1], [0.02, 1.38, 0], 33)), lembranca(r[1], t, a)]; });
};
