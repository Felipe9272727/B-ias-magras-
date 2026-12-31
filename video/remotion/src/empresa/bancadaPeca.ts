// O que está na bancada agora: as peças e de onde fotografar cada uma. Uma peça animada guarda a função em userData.aplica(t).
import * as THREE from 'three';
import type {FotoPeca} from './bancada';
import {hamburguer} from './lanche';
export const PECAS: (() => THREE.Object3D)[] = [() => hamburguer().g];
export const FOTOS: FotoPeca[] = [{peca: 0, pos: [0.28, 0.2, 0.42], alvo: [0, 0.055, 0], fov: 22}];
