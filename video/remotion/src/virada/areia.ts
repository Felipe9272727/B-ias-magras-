import * as THREE from 'three';
import {malha, mat} from './massa';
export class Areia { g = new THREE.Group(); constructor() { this.g.add(malha(new THREE.PlaneGeometry(40, 14), mat('#d9c08f', {rug: 0.95}), [0, 0, 3.6], [-Math.PI / 2, 0, 0])); } aplica(t: number, e: {hora: number}) { void t; void e; } }
