// Objetos da festa. Cada função exportada devolve um objeto pronto; os de mão têm o cabo na origem e crescem para baixo (-Y).
import * as THREE from 'three';
import {esf, grupo, mat} from './massa';
export const bola = (): THREE.Group => grupo(esf(0.1, mat('#ffd23c'), [0, 0.1, 0]));
