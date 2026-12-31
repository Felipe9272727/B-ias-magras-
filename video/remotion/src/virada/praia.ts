// A praia da virada (provisória): areia, mar e céu. A versão de verdade troca este arquivo inteiro e mantém os nomes exportados.
import * as THREE from 'three';
import {grupo, lerp, malha, mat, Vec} from './massa';
export const RODA = {x: 0, z: 0.35, r: 2.0};
/** linha onde a areia encontra a água; o mar vai daqui para trás (z menor) */
export const MAR = {z: -3.6, fundo: -5.2};
export const naRoda = (i: number, n: number): {p: Vec; giro: number} => { const ab = n <= 1 ? 0 : Math.min(1.2, 0.26 * (n - 1) * (n < 4 ? 1.25 : 1)); const a = n <= 1 ? 0 : lerp(-ab, ab, i / (n - 1)); return {p: [RODA.x + Math.sin(a) * RODA.r * 1.12, 0, RODA.z - Math.cos(a) * RODA.r * 0.75], giro: -a * 0.62}; };
/** lugar de cada expulsa, com água na cintura, na ordem em que sai */
export const noMar = (i: number): {p: Vec; giro: number} => ({p: [[-1.9, 1.7, -0.4, 0.75][i % 4], -0.36, [-5.3, -5.5, -5.9, -5.0][i % 4]], giro: [0.25, -0.25, 0.05, -0.1][i % 4]});
/** altura da água naquele ponto e naquela hora */
export const alturaMar = (x: number, z: number, t: number) => -0.02 + Math.sin(z * 1.6 + t * 1.5 + x * 0.2) * 0.05;
export class Cenario {
  g = new THREE.Group();
  constructor() { this.g.add(malha(new THREE.PlaneGeometry(40, 14), mat('#d9c08f', {rug: 0.95}), [0, 0, 3], [-Math.PI / 2, 0, 0]), malha(new THREE.PlaneGeometry(90, 60), mat('#173a63', {rug: 0.3}), [0, -0.02, -34], [-Math.PI / 2, 0, 0]), grupo()); }
  aplica(t: number, e: {hora: number; festa: number}) { void t; void e; }
}
