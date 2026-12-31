// O que está na bancada agora: as peças e de onde fotografar cada uma. Uma peça animada guarda a função em userData.aplica(t).
import * as THREE from 'three';
import type {FotoPeca} from './bancada';
import {Barata, hamburguerClose, pratoLanche} from './lancheHeroi';
/** massa cinza dos dois lados e sem a sombra pintada: só volume */
const barro = (o: THREE.Object3D) => { const m = new THREE.MeshStandardMaterial({color: '#a39c92', roughness: 0.9, side: THREE.DoubleSide}); o.traverse((x) => { if (x instanceof THREE.Mesh) { if (x.name === 'sombra') x.visible = false; else x.material = m; } }); return o; };
const bicho = (anda = 0) => { const b = new Barata(); b.g.userData.aplica = (t: number) => b.aplica(t, anda); return b.g; };
const cena = (p: [number, number, number], giro: number, anda = 0) => { const g = new THREE.Group(), b = new Barata(); b.g.position.set(...p); b.g.rotation.y = giro; g.add(pratoLanche(), b.g); g.userData.aplica = (t: number) => b.aplica(t, anda); return g; };
export const PECAS: (() => THREE.Object3D)[] = [() => barro(hamburguerClose()), () => barro(bicho()), () => hamburguerClose(), () => bicho(), () => cena([0.075, 0.0155, 0.085], 1.95), () => cena([0.035, 0.0155, 0.104], 0.4, 1), () => cena([0.09, 0.0155, 0.03], 2.6)];
/** câmera em volta da peça: azimute e altura em graus, distância e altura do alvo */
const de = (az: number, el: number, d: number, y: number, x = 0, z = 0): Pick<FotoPeca, 'pos' | 'alvo'> => { const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180; return {pos: [x + d * Math.sin(a) * Math.cos(e), y + d * Math.sin(e), z + d * Math.cos(a) * Math.cos(e)], alvo: [x, y, z]}; };
export const FOTOS: FotoPeca[] = [
  {peca: 4, ...de(28, 16, 0.5, 0.045, 0.03, 0.03), fov: 21}, {peca: 4, ...de(28, 16, 0.36, 0.05, 0.02, 0.02), fov: 17}, {peca: 6, ...de(28, 16, 0.42, 0.035, 0.035, 0.05), fov: 21}, {peca: 2, ...de(28, 14, 0.36, 0.055), fov: 17, luz: 'raso'},
  {peca: 5, ...de(28, 16, 0.3, 0.022, 0.03, 0.06), fov: 20}, {peca: 2, ...de(-20, 10, 0.4, 0.055), fov: 18}, {peca: 4, ...de(28, 14, 0.5, 0.045, 0.03, 0.03), fov: 21, luz: 'contra'}, {peca: 3, ...de(35, 32, 0.13, 0.005, 0, 0), fov: 24}
];
