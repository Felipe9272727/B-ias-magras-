import React from 'react';
import {CenaSvg} from './CenaSvg';
import {IDS} from './bonecos';
import type {Cena, Visual} from './tipos';
const base: Visual = {tipo: 'mesa', cenario: 'BRIGADEIRO', partida: 1, categoria: 'Doce', palavra: 'BRIGADEIRO', impostora: 'qwen', dicas: [['glm', 'Chocolate'], ['sonnet', 'Aniversário'], ['minimax', 'Leite'], ['luna', 'Granulado']].map(([ia, dica]) => ({ia, dica, rodada: 1}))};
const C = (visual: Partial<Visual>, over: Cena['over'] = [], dur = 200): Cena => ({id: 'x', dur, visual: {...base, ...visual}, over});
const cenas: [Cena, number][] = [
  [C({}), 60],
  [C({}, [{tipo: 'dica', at: 10, dur: 80, ia: 'qwen', texto: 'Cobertura', rodada: 1, palpite: 'Brigadeiro'}]), 55],
  [C({cenario: 'PRAIA', palavra: 'PRAIA', categoria: 'Lugar'}, [{tipo: 'pensa', at: 0, dur: 120, ia: 'mimo', texto: 'Acho que Qwen disse Cobertura, que é vaga e não fecha bem com brigadeiro.'}, {tipo: 'selo', at: 20, dur: 80, texto: 'INOCENTE · 7 VOTOS'}]), 50],
  [C({tipo: 'duelo', a: 'mimo', b: 'glm', cenario: 'ZUMBI'}, [{tipo: 'fala', at: 0, dur: 120, ia: 'glm', texto: 'MiMo, "Festa" serve pra qualquer coisa. Você está escondendo falta de informação!'}]), 70],
  [C({tipo: 'votos', votos: IDS.filter((i) => i !== 'mimo').map((de) => ({de, em: 'mimo'})).concat([{de: 'mimo', em: 'qwen'}])}, IDS.map((_, k) => ({tipo: 'voto' as const, k, at: 4 + k * 8, dur: 200}))), 120],
  [C({tipo: 'cabeca', ia: 'qwen', palpites: [{dica: 'Chocolate', de: 'glm', palpite: 'Bolo'}, {dica: 'Granulado', de: 'luna', palpite: 'Brigadeiro'}]}, [0, 1].map((k) => ({tipo: 'palpite' as const, k, at: k * 20, dur: 200}))), 90],
  [C({tipo: 'placar', pontos: {qwen: 6, luna: 3, glm: 1}, antes: {qwen: 3, luna: 3}}), 100],
  [C({tipo: 'regra'}, [0, 1, 2].map((k) => ({tipo: 'passo' as const, k, at: k * 10, dur: 200}))), 190],
  [C({tipo: 'cartas', cenario: 'VAZIO', palavra: null, categoria: 'Comida', partida: 11}, [0, 1, 2, 3, 4].map((k) => ({tipo: 'vira' as const, k, at: k * 10, dur: 200}))), 49],
  [C({tipo: 'titulo', titulo: 'ELA NÃO SABE', sub: 'A impostora não sabe que é a impostora', ato: 'ATO 2', cenario: 'VIOLÃO'}), 80],
  [C({tipo: 'close', ia: 'deepseek', cenario: 'FUTEBOL', palavra: 'FUTEBOL', impostora: 'deepseek', categoria: 'Esporte'}, [{tipo: 'fala', at: 0, dur: 100, ia: 'deepseek', texto: 'Eu chuto: a palavra é natação!'}]), 60],
  [C({tipo: 'premios', premios: [{titulo: 'A MAIS INJUSTIÇADA', ia: 'mimo', numero: '7|votos sem culpa'}, {titulo: 'MENTIROSA DO ANO', ia: 'qwen', numero: '3|fugas'}, {titulo: 'CAMPEÃ', ia: 'luna', numero: '11|pontos'}]}, [0, 1, 2].map((k) => ({tipo: 'premio' as const, k, at: k * 10, dur: 200}))), 90],
];
export const Folha: React.FC<{de?: number}> = ({de = 0}) => (
  <svg viewBox="0 0 1920 1620" width={1920} height={1620}>
    {cenas.slice(de, de + 6).map(([c, t], k) => <svg key={k} x={(k % 2) * 960} y={Math.floor(k / 2) * 540} width={956} height={536} viewBox="0 0 1920 1080"><CenaSvg c={c} t={t} i={k} /></svg>)}
  </svg>
);
