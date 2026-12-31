// A praia da virada: junta mar, areia e festa, e diz onde cada um senta e onde cada um boia.
import * as THREE from 'three';
import {Areia} from './areia';
import {lerp, Vec} from './massa';
import {Mar} from './mar';
export const RODA = {x: 0, z: 0.35, r: 2.0};
/** linha onde a areia encontra a água; o mar vai daqui para trás (z menor) */
export const MAR = {z: -3.6, fundo: -5.2};
export const naRoda = (i: number, n: number): {p: Vec; giro: number} => { const ab = n <= 1 ? 0 : Math.min(1.2, 0.26 * (n - 1) * (n < 4 ? 1.25 : 1)); const a = n <= 1 ? 0 : lerp(-ab, ab, i / (n - 1)); return {p: [RODA.x + Math.sin(a) * RODA.r * 1.12, 0, RODA.z - Math.cos(a) * RODA.r * 0.75], giro: -a * 0.62}; };
/** lugar de cada expulso, com água na cintura, na ordem em que sai */
export const noMar = (i: number): {p: Vec; giro: number} => ({p: [[-1.9, 1.7, -0.4, 0.75][i % 4], -0.36, [-5.3, -5.5, -5.9, -5.0][i % 4]], giro: [0.25, -0.25, 0.05, -0.1][i % 4]});
/** está dentro do mar? (com água na cintura) */
export const naAguaEm = (x: number, y: number, z: number) => y > -2 && y < -0.1 && z < MAR.z - 0.4 && Math.abs(x) < 9;
export class Cenario {
  g = new THREE.Group(); mar = new Mar(); areia = new Areia();
  constructor() { this.g.add(this.mar.g, this.areia.g); }
  aplica(t: number, e: {hora: number; festa: number; clarao?: number; cor?: string; levas?: {t: number; x: number; dur: number}[]}) { this.mar.aplica(t, {hora: e.hora, clarao: e.clarao ?? 0, cor: e.cor ?? '#ffd27a'}); this.areia.aplica(t, {hora: e.hora}); }
}
