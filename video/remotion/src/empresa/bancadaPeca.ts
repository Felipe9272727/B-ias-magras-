// O que está na bancada agora: as peças e de onde fotografar cada uma. Uma peça animada guarda a função em userData.aplica(t).
import * as THREE from 'three';
import type {FotoPeca} from './bancada';
import {Barata, hamburguerClose, pratoLanche} from './lancheHeroi';
/** massa cinza dos dois lados e sem a sombra pintada: só volume */
const barro = (o: THREE.Object3D) => { const m = new THREE.MeshStandardMaterial({color: '#a39c92', roughness: 0.9, side: THREE.DoubleSide}); o.traverse((x) => { if (x instanceof THREE.Mesh) { if (x.name === 'sombra') x.visible = false; else x.material = m; } }); return o; };
const bicho = (anda = 0) => { const b = new Barata(); b.g.userData.aplica = (t: number) => b.aplica(t, anda); return b.g; };
const cena = (p: [number, number, number], giro: number, anda = 0) => { const g = new THREE.Group(), b = new Barata(); b.g.position.set(...p); b.g.rotation.y = giro; g.add(pratoLanche(), b.g); g.userData.aplica = (t: number) => b.aplica(t, anda); return g; };
export const PECAS: (() => THREE.Object3D)[] = [() => barro(hamburguerClose()), () => barro(bicho()), () => hamburguerClose(), () => bicho(), () => cena([0.075, 0.0155, 0.085], 1.95)];
/** câmera em volta da peça: azimute e altura em graus, distância e altura do alvo */
const de = (az: number, el: number, d: number, y: number, x = 0, z = 0): Pick<FotoPeca, 'pos' | 'alvo'> => { const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180; return {pos: [x + d * Math.sin(a) * Math.cos(e), y + d * Math.sin(e), z + d * Math.cos(a) * Math.cos(e)], alvo: [x, y, z]}; };
export const FOTOS: FotoPeca[] = [
  {peca: 0, ...de(0, 1, 0.62, 0.062), fov: 17}, {peca: 0, ...de(28, 16, 0.62, 0.06), fov: 17}, {peca: 0, ...de(28, 62, 0.62, 0.05), fov: 18}, {peca: 0, ...de(20, 6, 0.4, 0.05), fov: 17, luz: 'raso'},
  {peca: 1, ...de(0, 76, 0.2, 0.003, 0, 0.014), fov: 26}, {peca: 1, ...de(90, 3, 0.2, 0.008, 0, 0.014), fov: 20}, {peca: 1, ...de(38, 34, 0.17, 0.005, 0, 0.01), fov: 24}, {peca: 2, ...de(28, 16, 0.62, 0.06), fov: 17},
  {peca: 2, ...de(20, 8, 0.4, 0.05), fov: 17, luz: 'raso'}, {peca: 3, ...de(0, 76, 0.2, 0.003, 0, 0.014), fov: 26}, {peca: 3, ...de(38, 34, 0.17, 0.005, 0, 0.01), fov: 24}, {peca: 4, ...de(28, 16, 0.5, 0.045, 0.03, 0.03), fov: 21}
];
