// O elenco da festa: seis adultos caricatos de massinha, cada um na cor da sua IA, todos de branco para a virada.
import * as THREE from 'three';
import {Boca, Boneco, CRANIO, doisOlhos, feijao, IRIS, MONTA, SOB} from './atores';
import {esf, mat} from './massa';
const PELE: Record<string, string> = {gpt: '#4fc394', cla: '#f59a5e', gem: '#b388ee', dee: '#6fa6f2', qwe: '#f5cf55', mim: '#f590ba'};
for (const id of Object.keys(PELE)) { CRANIO[id] = [0, 0.275, 0, 0.29, 0.29, 0.278]; SOB[id] = '#2a1a16'; IRIS[id] = '#6b3f1f'; MONTA[id] = (b: Boneco) => { const P = mat(PELE[id], {rug: 0.55}); b.cab.add(esf(0.288, P, [0, 0.275, 0], [1, 1, 0.96])); b.tronco.add(feijao(mat('#fbf7ee', {rug: 0.85, pano: 0.7}))); doisOlhos(b, 0.104, 0.3, 0.226, 0.076, P, SOB[id]); const bo = new Boca(0.288, [1, 1, 0.96], [0, 0.275, 0], 0.5); b.boca = bo; b.cab.add(bo.mesh); return {braco: PELE[id], perna: '#fbf7ee', mao: PELE[id], pe: PELE[id], pele: P, boch: [0.185, 0.175, 0.17]}; }; }
void THREE;
