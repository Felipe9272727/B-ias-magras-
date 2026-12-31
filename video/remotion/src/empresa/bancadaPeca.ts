// O que está na bancada agora: as peças e de onde fotografar cada uma.
import * as THREE from 'three';
import type {FotoPeca} from './bancada';
import {pulpito} from './pulpitoPecas';
export const PECAS: (() => THREE.Object3D)[] = [() => { const p = pulpito(); p.marca('neon'); return p.g; }, () => { const p = pulpito(); p.marca('astra'); return p.g; }];
export const FOTOS: FotoPeca[] = [{peca: 0, pos: [1.1, 1.5, 2.6], alvo: [0, 0.75, 0.5], fov: 36}, {peca: 0, pos: [0.35, 1.45, 1.6], alvo: [0, 1.08, 0.5], fov: 34}, {peca: 1, pos: [-1.3, 1.35, 2.0], alvo: [0, 0.75, 0.5], fov: 36}, {peca: 1, pos: [-0.8, 1.75, -0.3], alvo: [0, 1.05, 0.55], fov: 38}, {peca: 0, pos: [1.1, 1.5, 2.6], alvo: [0, 0.75, 0.5], fov: 36, argila: true}, {peca: 1, pos: [0, 1.2, 2.4], alvo: [0, 0.8, 0.5], fov: 34}];
