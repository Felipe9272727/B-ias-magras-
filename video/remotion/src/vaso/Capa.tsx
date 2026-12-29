// Capas do vídeo: a cena é montada com a mesma direção do filme e a letra vai por cima. v = qual capa.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Direcao} from './direcao';
import {montaFilme} from './mundo';

import {Camera} from './palco';
import {Tela3D} from './Tela3D';
import {BANG} from './tela_base';
const parada = (D: Direcao, c: Camera) => D.viaja(0, c, c, 600);
/** a mãe com o caco na mão, os seis com cara de quem não viu nada e o vaso colado de cabeça para baixo na frente */
const familia = () => {
  const D = new Direcao(); D.local.poe(0, 'sala'); D.vaso.poe(0, 'nada'); D.bag.poe(0, [0, 0, 0, 0, 0], 0);
  D.emPe('sonnet', 0, [1.36, 0, 0.92], -0.42).cara(0, 'bravo', 0).olha(0, 'camera', 0).segura(0, 'D', 'cacoMae').mao(0, 'D', [-0.33, 0.8, 0.42], 0).mostra(0, 'D', 'camera').mao(0, 'E', [0.3, 0.36, 0.2], 0);
  const F: [string, number, number, number, string, string][] = [['luna', -0.36, 1.5, 0.2, 'triste', 'sonnet'], ['mimo', -1.0, 1.36, 0.25, 'cheio', 'camera'], ['qwen', -1.62, 1.12, 0.35, 'susto', 'sonnet'], ['deepseek', -0.06, 0.66, 0.15, 'culpado', 'camera'], ['haiku', -0.7, 0.62, 0.2, 'culpado', 'sonnet'], ['glm', -1.22, -0.62, 0.25, 'susto', 'sonnet']];
  for (const [q, x, z, g, cara, alvo] of F) D.emPe(q, 0, [x, 0, z], g).cara(0, cara, 0).olha(0, alvo, 0).mao(0, 'E', [0.13, 0.42, 0.32], 0).mao(0, 'D', [-0.13, 0.42, 0.32], 0); { const g = D.A.glm; g.vai(0, [null, 0.34, null], null, 0); g.caixas.push({t0: 0, t1: 999}); }
  D.coisa('caixote', 0, 999, () => ({p: [0.52, 0.15, 1.72], r: [0, 0.15, 0]}), 'caixote_capa'); D.coisa('vasoColado', 0, 999, () => ({p: [0.52, 0.3, 1.72], r: [0, -0.1, 0], s: 1.2}), 'vaso_capa');
  parada(D, {pos: [0.05, 1.12, 5.4], alvo: [0.05, 0.94, 0.9], fov: 26, abertura: 0.35}); return D;
};
/** cara a cara: a caçula contra a mãe, e os cinco lá atrás em pânico */
const caraACara = () => {
  const D = new Direcao(); D.local.poe(0, 'cozinha'); D.pote.poe(0, 'some'); D.provas.poe(0, 0); D.bag.poe(0, [0, 0, 0, 0, 0], 0);
  D.emPe('sonnet', 0, [0.98, 0, 1.75], -1.0).cara(0, 'desconfiado', 0).corpo(0, {frente: 0.2}, 0).olha(0, 'luna', 0).mao(0, 'ED', [0.3, 0.36, 0.2], 0);
  D.coisa('caixote', 0, 999, () => ({p: [-0.72, 0.15, 1.95], r: [0, 0.15, 0]}), 'caixote_capa'); const L = D.emPe('luna', 0, [-0.72, 0.3, 1.95], 0.55); L.caixas.push({t0: 0, t1: 999}); L.cara(0, 'triste', 0).olha(0, 'camera', 0).segura(0, 'E', 'caco').mao(0, 'E', [0.26, 0.46, 0.4], 0).mostra(0, 'E', 'camera').mao(0, 'D', [-0.12, 0.42, 0.3], 0);
  const F: [string, number, number, string][] = [['qwen', -1.5, -0.95, 'susto'], ['mimo', -0.78, -1.05, 'susto'], ['haiku', -0.02, -1.0, 'bravo'], ['deepseek', 0.72, -1.05, 'susto'], ['glm', 1.42, -0.95, 'culpado']]; for (const [q, x, z, cara] of F) D.emPe(q, 0, [x, 0, z], -x * 0.15).cara(0, cara, 0).olha(0, 'luna', 0).mao(0, 'ED', [0.22, 0.62, 0.28], 0);
  parada(D, {pos: [0.1, 1.15, 5.0], alvo: [0.1, 1.06, 1.6], fov: 27, abertura: 0.7, foco: 3.2}); return D;
};
const CENA: Record<string, () => Direcao> = {a: familia, b: caraACara, c: familia};
const LETRA: Record<string, {tx: string; cor: string; tam: number; x: number; y: number; r: number}[]> = {
  a: [{tx: 'QUEM', cor: '#fff3d6', tam: 250, x: 70, y: 30, r: -4}, {tx: 'FOI?', cor: '#ffc93a', tam: 250, x: 640, y: 6, r: -4}],
  b: [{tx: 'ELA CONTOU!', cor: '#ffc93a', tam: 236, x: 60, y: 24, r: -3}],
  c: [{tx: 'UMA', cor: '#ffc93a', tam: 236, x: 60, y: 24, r: -4}, {tx: 'CONTOU', cor: '#fff3d6', tam: 236, x: 470, y: 2, r: -4}],
};
export const Capa: React.FC<{v: string}> = ({v}) => <AbsoluteFill style={{background: '#000'}}><Tela3D interno={1920} monta={(p) => montaFilme(p, (CENA[v] ?? familia)())} />{(LETRA[v] ?? []).map((l) => <div key={l.tx} style={{position: 'absolute', left: l.x, top: l.y, font: `400 ${l.tam}px/1.05 ${BANG}`, letterSpacing: 6, color: l.cor, WebkitTextStroke: '34px #6b2414', paintOrder: 'stroke fill', transform: `rotate(${l.r}deg)`, transformOrigin: '0 50%', filter: 'drop-shadow(0 14px 14px rgba(40,10,4,.5))', whiteSpace: 'nowrap'}}>{l.tx}</div>)}</AbsoluteFill>;

