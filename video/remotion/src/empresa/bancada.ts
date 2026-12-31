// A bancada: uma peça sozinha, na luz do estúdio, vista de vários lados. Serve para modelar olhando; não aparece no filme.
import * as THREE from 'three';
import {Camera, Clima, malha, mat, Palco} from './base';
import {FOTOS, PECAS} from './bancadaPeca';
export type FotoPeca = {peca: number; pos: [number, number, number]; alvo: [number, number, number]; fov: number; /** massa cinza, só para julgar volume e silhueta */ argila?: boolean; /** de onde vem a luz principal */ luz?: 'cima' | 'raso' | 'contra'; /** instante passado para a peça */ t?: number};
export const bancada = (pal: Palco) => {
  const base = new THREE.Group(), lugar = new THREE.Group(), chave = new THREE.SpotLight('#ffe4c4', 26, 9, 0.5, 0.75, 1.6), recorte = new THREE.DirectionalLight('#8fa4ff', 1.1), cheia = new THREE.HemisphereLight('#aab6ff', '#5a4a40', 0.55), argila = new THREE.MeshStandardMaterial({color: '#a39c92', roughness: 0.9}), feitas: THREE.Object3D[] = [];
  const mesa = malha(new THREE.CylinderGeometry(3, 3, 0.02, 64), mat('#33384a', {r: 0.92}), [0, -0.0101, 0]); chave.castShadow = true; chave.shadow.mapSize.set(2048, 2048); chave.shadow.bias = -0.0004; chave.shadow.normalBias = 0.0008; chave.shadow.camera.near = 0.2; base.add(mesa, lugar, chave, chave.target, recorte, cheia); base.name = 'bancada'; pal.cena.add(base);
  return (n: number): [Camera, Clima, number] => {
    const f = FOTOS[Math.min(n, FOTOS.length - 1)], t = f.t ?? 1; base.visible = true; feitas[f.peca] ??= PECAS[f.peca](); const o = feitas[f.peca]; (o.userData.aplica as ((t: number) => void) | undefined)?.(t); lugar.clear(); lugar.add(o); o.traverse((x) => { const m = (x as THREE.Mesh).material; if (m instanceof THREE.MeshPhysicalMaterial) { m.envMap = pal.cena.environment; m.envMapIntensity = (m.userData.env as number | undefined) ?? 1.3; } });
    // a luz acompanha o tamanho da peça
    const c = new THREE.Box3().setFromObject(o), s = Math.max(0.12, c.getSize(new THREE.Vector3()).length()), m = c.getCenter(new THREE.Vector3()), q = f.luz ?? 'cima', d = q === 'raso' ? [-1.5, 0.35, 0.7] : q === 'contra' ? [0.7, 0.9, -1.5] : [-0.9, 1.5, 1.05]; chave.position.set(m.x + d[0] * s * 1.6, Math.max(0.06, m.y + d[1] * s * 1.6), m.z + d[2] * s * 1.6); chave.target.position.copy(m); chave.angle = 0.46; chave.distance = 0; chave.intensity = 9.5 * (s * 1.6) ** 1.6 * (q === 'contra' ? 1.3 : 1); chave.shadow.camera.far = s * 8; chave.shadow.camera.updateProjectionMatrix(); recorte.position.set(m.x + 2, m.y + 1.4, m.z - 2);
    pal.cena.overrideMaterial = f.argila ? argila : null; pal.cam.near = 0.01; return [{pos: f.pos, alvo: f.alvo, fov: f.fov}, {expo: 1.1, brilho: 0.3, dens: 0, neblina: '#2a2f42', env: 0.42}, t];
  };
};
