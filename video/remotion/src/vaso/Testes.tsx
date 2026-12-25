// Pranchas de teste: a família em fila, de perto, de costas, as caras de cada um e o vaso.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {Boneco, CARAS, FACES, IDS, POSE0, Pose} from './atores';
import {caixa, cil, malha, mat, noLugar, toro} from './massa';
import {OBJ} from './objetos';
import {Camera, LUZ_CASA} from './palco';
import {Tela3D} from './Tela3D';
const X: Record<string, number> = {sonnet: -2.55, haiku: -1.55, glm: -0.72, deepseek: 0.06, qwen: 0.86, mimo: 1.7, luna: 2.5};
const JEITO: Record<string, Partial<Pose>> = {
  haiku: {rosto: CARAS.desconfiado, me: [0.27, 0.3, 0.12], md: [-0.27, 0.3, 0.12], cr: 0.06}, glm: {rosto: CARAS.safado, me: [0.12, 0.42, 0.34], md: [-0.24, 0.62, 0.3], cp: -0.05}, deepseek: {rosto: CARAS.rindo, me: [0.09, 0.44, 0.33], md: [-0.09, 0.42, 0.33], cr: -0.05},
  qwen: {rosto: CARAS.culpado, me: [0.42, 0.66, 0.2], md: [-0.42, 0.66, 0.2]}, mimo: {rosto: CARAS.cheio, me: [0.34, 0.3, 0.14], md: [-0.16, 0.56, 0.4]}, luna: {rosto: CARAS.feliz, me: [0.16, 0.33, 0.33], md: [-0.16, 0.33, 0.33]}, sonnet: {rosto: CARAS.bravo, me: [0.29, 0.3, 0.12], md: [-0.42, 0.86, 0.16]},
};
const CAMS: Record<string, Camera> = {elenco: {pos: [0, 1.25, 8.2], alvo: [0, 0.82, 0], fov: 25, abertura: 0.4}, costas: {pos: [0, 1.25, 8.2], alvo: [0, 0.82, 0], fov: 25, abertura: 0.4}, vaso: {pos: [0.25, 1.05, 2.2], alvo: [0, 0.78, 0], fov: 26, abertura: 0.6}};
export const Prancha: React.FC<{tipo: string; cara?: string; cam?: Partial<Camera>}> = ({tipo, cara, cam}) => (
  <AbsoluteFill style={{background: '#e9b98f'}}>
    <Tela3D interno={1280} monta={(p) => {
      const c = p.cena; c.background = new THREE.Color('#e9c4a4'); c.fog = new THREE.Fog('#e9c4a4', 11, 24); c.add(malha(new THREE.PlaneGeometry(40, 40), mat('#d99a6c', {rug: 0.95}), [0, 0, 0], [-Math.PI / 2, 0, 0]), malha(new THREE.PlaneGeometry(40, 14), mat('#f2d9bf', {rug: 0.95}), [0, 7, -3.2])); c.add(caixa(40, 0.3, 0.08, mat('#fff1dc', {rug: 0.7}), [0, 0.15, -3.15]));
      const tp = cil(3.6, 3.62, 0.03, mat('#5f8f9c', {rug: 1, pano: 0.8, relevo: 2.4}), [0, 0.005, 0], [0, 0, 0], 90); tp.scale.z = 0.42; c.add(tp); const tb = toro(3.4, 0.035, mat('#f6dfb4', {rug: 1, relevo: 2}), [0, 0.02, 0], [Math.PI / 2, 0, 0]); tb.scale.y = 0.42; c.add(tb);
      const solo = tipo.startsWith('so_') ? tipo.slice(3).split('_')[0] : ''; const at = IDS.filter((id) => (solo ? id === solo : tipo !== 'vaso')).map((id) => { const b = new Boneco(id).compacta(); c.add(b.raiz); return b; });
      const por = (id: string, n: string, pos: [number, number, number], r: [number, number, number], e = 1) => { const b = at.find((q) => q.id === id); if (b) { b.maoD.add(noLugar(OBJ[n](), pos, r, e)); b.cheia.D = true; } }; if (tipo !== 'costas') { por('mimo', 'pastel', [0, -0.11, 0.06], [0, Math.PI, 0.5]); por('sonnet', 'chinelo', [0, -0.13, 0.03], [0, Math.PI, 0.1]); }
      const livro = OBJ.livro(), bola = OBJ.bola(); if (tipo === 'elenco' || solo === 'glm') c.add(livro); if (tipo === 'elenco') c.add(noLugar(bola, [0.5, 0.14, 0.85]));
      if (tipo === 'vaso') { c.add(cil(0.62, 0.66, 0.5, mat('#9a5a34', {rug: 0.5, verniz: 0.4, relevo: 2}), [0, 0.25, 0], [0, 0, 0], 60), noLugar(OBJ.vaso(), [-0.34, 0.5, 0]), noLugar(OBJ.vasoColado(), [0.16, 0.505, 0]), noLugar(OBJ.caco(), [0.46, 0.515, 0.22], [-1.45, 0, 0.3]), noLugar(OBJ.bola(), [-0.75, 0.14, 0.35])); }
      return (t) => {
        p.ilumina({...LUZ_CASA, pisca: 0}, t);
        at.forEach((b) => { const costas = tipo === 'costas' || tipo.endsWith('_costas'); const po: Pose = {...POSE0, ...JEITO[b.id], x: solo ? 0 : X[b.id], giro: costas ? Math.PI * 0.82 : -(solo ? 0 : X[b.id]) * 0.07}; if (cara) po.rosto = CARAS[cara]; if (cara && !FACES.includes(cara)) po.rosto = CARAS.normal; b.aplica(po, t); if (b.id === 'glm') noLugar(livro, [po.x + 0.02, 0.47, 0.42], [-0.15, 0.1, 0], 1); });
        const E = at[0]?.escala ?? 1; const S: Camera = {pos: [0.35 * E, 0.98 * E, 3.6 * E], alvo: [0, 0.68 * E, 0], fov: 27, abertura: 0.5}; p.desenha({...(solo ? S : CAMS[tipo] ?? CAMS.elenco), ...cam}, t);
      };
    }} />
  </AbsoluteFill>
);
