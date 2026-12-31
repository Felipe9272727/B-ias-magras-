// O terreno da fábrica: pátio de asfalto com vagas, rua, postes acesos e os galpões vizinhos (para ela não ficar solta no escuro).
import * as THREE from 'three';
import {caixa, cil, foto, malha, mat, pinta, rnd} from './base';
export const patioFabrica = () => {
  const g = new THREE.Group(), asf = foto('asfalto', {cor: '#7d8496', r: 0.92, esc: 0.35}), cal = foto('calcada', {cor: '#9aa0b0', r: 0.95, esc: 0.4}), faixa = mat('#c9c6b4', {r: 0.8}), ferro = mat('#2b303c', {r: 0.6, m: 0.4});
  const piso = (l: number, p: number, m: THREE.Material, x: number, y: number, z: number) => { const c = malha(caixa(l, 0.3, p), m, [x, y - 0.15, z]); c.castShadow = false; g.add(c); };
  piso(74, 34, asf, 0, 0.05, 3); piso(200, 4, cal, 0, 0.32, 22); piso(200, 13, asf, 0, 0.12, 30.5); piso(200, 4, cal, 0, 0.32, 39);
  for (let i = 0; i < 27; i++) piso(3.4, 0.28, faixa, -91 + i * 7, 0.2, 30.5); for (let i = 0; i < 9; i++) for (const s of [-1, 1]) piso(0.2, 5.4, faixa, s * (19 + i * 1.95), 0.13, 12);
  // muro baixo com portão no meio
  for (const s of [-1, 1]) g.add(malha(caixa(27, 1.5, 0.4), foto('cimento', {cor: '#8a90a2', r: 0.95}), [s * 23, 0.8, 19.6]), malha(caixa(0.9, 2.6, 0.9), foto('cimento', {cor: '#9aa0b0', r: 0.95}), [s * 9.4, 1.35, 19.6]));
  // galpões dos lados e atrás, com janelas acesas
  const jan = (n: number) => pinta(512, 256, (c) => { c.fillStyle = '#10131f'; c.fillRect(0, 0, 512, 256); for (let y = 0; y < 3; y++) for (let x = 0; x < 9; x++) { c.fillStyle = rnd(n * 50 + y * 9 + x) < 0.42 ? '#ffcf8a' : '#1c2338'; c.fillRect(18 + x * 55, 40 + y * 70, 38, 36); } }), corpo = foto('tijolo', {cor: '#6d6a78', r: 0.95, esc: 0.5});
  ([[-46, -4, 24, 9, 26], [46, -6, 24, 11, 24], [-24, -26, 30, 8, 16], [22, -27, 34, 12, 16], [-82, 2, 34, 10, 26], [84, 0, 34, 8, 26]] as const).forEach(([x, z, l, h, p], i) => { const t = jan(i); g.add(malha(caixa(l, h, p), corpo, [x, h / 2, z]), malha(caixa(l + 0.8, 0.5, p + 0.8), ferro, [x, h + 0.25, z]), malha(new THREE.PlaneGeometry(l * 0.86, h * 0.62), new THREE.MeshStandardMaterial({map: t, emissiveMap: t, emissive: '#ffffff', emissiveIntensity: 0.55, roughness: 0.6}), [x, h * 0.52, z + p / 2 + 0.12])); });
  // postes: a poça de luz é pintada no chão, sem lâmpada nova
  const poca = new THREE.MeshBasicMaterial({map: pinta(256, 256, (c) => { const h = c.createRadialGradient(128, 128, 4, 128, 128, 128); h.addColorStop(0, 'rgba(255,205,140,.5)'); h.addColorStop(0.5, 'rgba(255,180,110,.16)'); h.addColorStop(1, 'rgba(255,170,100,0)'); c.fillStyle = h; c.fillRect(0, 0, 256, 256); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}), acesa = new THREE.MeshBasicMaterial({color: new THREE.Color('#ffd9a0').multiplyScalar(1.7)});
  for (const [x, z] of [[-36, 22.6], [-18, 22.6], [18, 22.6], [36, 22.6], [-27, 38.4], [0, 38.4], [27, 38.4], [-33, 8], [33, 8]]) { const s = z > 30 ? -1 : 1, d = new THREE.Mesh(new THREE.PlaneGeometry(15, 15), poca); d.rotation.x = -Math.PI / 2; d.position.set(x, 0.46, z + s * 1.6); g.add(malha(cil(0.1, 0.15, 7.4, 10), ferro, [x, 3.9, z]), malha(caixa(0.16, 0.16, 2.2), ferro, [x, 7.55, z + s * 1]), malha(caixa(0.5, 0.12, 1), acesa, [x, 7.42, z + s * 1.7]), d); }
  return g;
};
