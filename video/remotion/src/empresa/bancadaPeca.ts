// O que está na bancada agora: as peças e de onde fotografar cada uma.
import * as THREE from 'three';
import {banca} from './banca';
import {grupo} from './base';
import type {FotoPeca} from './bancada';
import {Estilo, placa} from './placas';
const P: [Estilo, string[], number, number][] = [['quadro', ['NOSSOS VALORES:', 'ÉTICA E TRANSPARÊNCIA'], 0.88, 0.58], ['papelao', ['R$ 31.', 'A CALÇADA É GRÁTIS.'], 0.8, 0.5], ['faixa', ['GRANDE INAUGURAÇÃO!', 'FAVOR TRAZER O CLIENTE.'], 2.2, 0.55], ['papel', ['PRECISA-SE:', 'EXPERIÊNCIA COMPROVADA', 'NA LOJA DO LADO'], 0.6, 0.8], ['acrilico', ['VISITAS SOMENTE', 'COM HORA MARCADA'], 0.8, 0.45], ['etiqueta', ['GARANTIA:', 'ATÉ A ESQUINA. SEM TROCA.'], 0.7, 0.4], ['diploma', ['FUNCIONÁRIA DA DÉCADA', '(SEM DIREITO A VOTO)'], 0.8, 0.56], ['adesivo', ['CARNE', '100% FRESCA'], 0.6, 0.4]];
export const PECAS: (() => THREE.Object3D)[] = [() => banca('astra'), () => grupo(...P.map(([e, tx, l, a], i) => { const o = placa(e, tx, {largura: l, altura: a, q: 'astra'}); o.position.set(((i % 4) - 1.5) * 1.25 + (i === 2 ? 0 : 0), i > 3 ? 0.5 : 1.4, 0.02); if (i === 2) o.scale.setScalar(0.5); return o; }))];
export const FOTOS: FotoPeca[] = [{peca: 0, pos: [2.6, 1.9, 4.2], alvo: [0, 1.25, -0.3], fov: 40}, {peca: 0, pos: [0.9, 1.35, 1.7], alvo: [0, 0.85, 0], fov: 36}, {peca: 0, pos: [-1.6, 1.6, 2.2], alvo: [0, 0.95, 0], fov: 36}, {peca: 0, pos: [2.6, 1.9, 4.2], alvo: [0, 1.25, -0.3], fov: 40, argila: true}, {peca: 1, pos: [0, 1.0, 5.2], alvo: [0, 0.95, 0], fov: 32}, {peca: 1, pos: [-1.9, 1.5, 2.1], alvo: [-1.25, 1.3, 0], fov: 36}, {peca: 1, pos: [1.6, 1.4, 2.1], alvo: [1.2, 1.3, 0], fov: 36}, {peca: 1, pos: [0.4, 0.55, 3.2], alvo: [0, 0.5, 0], fov: 36}];
