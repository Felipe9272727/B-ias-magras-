// Pranchas de teste: a família em fila, de perto, de costas, as caras de cada um e o vaso.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {Boneco, CARAS, FACES, IDS, POSE0, Pose} from './atores';
import {Capa} from './Capa';
import {caixa, cil, malha, mat, noLugar, toro} from './massa';
import {Direcao} from './direcao';
import {montaFilme} from './mundo';
import {OBJ} from './objetos';
import {Camera, LUZ_CASA} from './palco';
import {Tela3D} from './Tela3D';
import {ASSENTO, Sala} from './sala';
const X: Record<string, number> = {sonnet: -2.55, haiku: -1.55, glm: -0.72, deepseek: 0.06, qwen: 0.86, mimo: 1.7, luna: 2.5};
const JEITO: Record<string, Partial<Pose>> = {
  haiku: {rosto: CARAS.desconfiado, me: [0.27, 0.3, 0.12], md: [-0.27, 0.3, 0.12], cr: 0.06}, glm: {rosto: CARAS.safado, me: [0.12, 0.42, 0.34], md: [-0.24, 0.62, 0.3], cp: -0.05}, deepseek: {rosto: CARAS.rindo, me: [0.09, 0.44, 0.33], md: [-0.09, 0.42, 0.33], cr: -0.05},
  qwen: {rosto: CARAS.culpado, me: [0.42, 0.66, 0.2], md: [-0.42, 0.66, 0.2]}, mimo: {rosto: CARAS.cheio, me: [0.34, 0.3, 0.14], md: [-0.16, 0.56, 0.4]}, luna: {rosto: CARAS.feliz, me: [0.16, 0.33, 0.33], md: [-0.16, 0.33, 0.33]}, sonnet: {rosto: CARAS.bravo, me: [0.29, 0.3, 0.12], md: [-0.42, 0.86, 0.16]},
};
const CAMS: Record<string, Camera> = {elenco: {pos: [0, 1.25, 8.2], alvo: [0, 0.82, 0], fov: 25, abertura: 0.4}, costas: {pos: [0, 1.25, 8.2], alvo: [0, 0.82, 0], fov: 25, abertura: 0.4}, vaso: {pos: [0.25, 1.05, 2.2], alvo: [0, 0.78, 0], fov: 26, abertura: 0.6}};
const SALA: Record<string, Camera> = {sala: {pos: [0.5, 1.75, 6.3], alvo: [0.05, 1.12, -1.2], fov: 37, abertura: 0.45}, sala_sofa: {pos: [-0.55, 1.35, 3.1], alvo: [0.05, 0.95, -0.9], fov: 34, abertura: 0.8}, sala_vaso: {pos: [0.35, 1.72, 0.35], alvo: [0, 1.66, -2.3], fov: 30, abertura: 0.8}, sala_porta: {pos: [-0.9, 1.45, 2.5], alvo: [2.6, 1.1, -1.7], fov: 38, abertura: 0.6}, sala_janela: {pos: [1.0, 1.4, 2.4], alvo: [-2.9, 1.25, -1.7], fov: 38, abertura: 0.6}};
const sentado = (x: number, e: number): Partial<Pose> => ({x, y: ASSENTO.y - 0.165 * e, z: ASSENTO.z, senta: 1, me: [0.17, 0.36, 0.3], md: [-0.17, 0.36, 0.3]});
const NA_SALA: Record<string, Partial<Pose>> = {haiku: {...sentado(-0.78, 1.12), rosto: CARAS.normal, cy: 0.2, ox: 0.4}, deepseek: {...sentado(0.0, 0.99), rosto: CARAS.culpado}, mimo: {...sentado(0.76, 0.9), rosto: CARAS.cheio, cy: -0.1}, glm: {x: -1.62, z: -0.5, giro: 0.25, rosto: CARAS.desconfiado}, qwen: {x: 1.62, z: -0.35, giro: -0.3, rosto: CARAS.culpado, me: [0.2, 0.5, 0.3], md: [-0.2, 0.5, 0.3]}, luna: {x: 0.95, z: 0.62, giro: -0.35, rosto: CARAS.triste, me: [0.14, 0.4, 0.32], md: [-0.14, 0.4, 0.32]}, sonnet: {x: 2.5, z: -1.35, giro: -0.75, rosto: CARAS.desconfiado}};
/** a coisa na mão de quatro tamanhos de gente (mão comum, luva, criança e adulta), pela mesma direção do filme: "maos_biscoito" */
const maosDe = (nome: string) => { const D = new Direcao(), L: [string, number, number][] = [['haiku', -0.98, 0.12], ['qwen', -0.14, 0.04], ['luna', 0.6, -0.05], ['sonnet', 1.5, -0.14]]; D.local.poe(0, 'sala'); D.vaso.poe(0, 'nada');
  for (const [q, x, g] of L) { const a = D.emPe(q, 0, [x, 0, q === 'sonnet' ? 0.7 : 1.15], g).cara(0, 'feliz', 0).olha(0, 'camera', 0), k = q === 'sonnet' ? 0.7 : 1; if (nome === 'vassoura') continue; a.segura(0, 'D', nome).mao(0, 'D', nome === 'suco' || nome === 'esfregao' ? [-0.33, 0.46, 0.36] : [-0.24 * k, 0.56, 0.44], 0).mao(0, 'E', [0.27, 0.3, 0.14], 0); if (!['suco', 'esfregao'].includes(nome)) a.mostra(0, 'D', 'camera'); }
  D.viaja(0, {pos: [0.35, 1.25, 4.6], alvo: [0.32, 0.86, 0.9], fov: 34, abertura: 0.3}, {pos: [0.3, 1.25, 4.5], alvo: [0.32, 0.86, 0.9], fov: 34, abertura: 0.3}, 10); return D; };
export const Prancha: React.FC<{tipo: string; cara?: string; cam?: Partial<Camera>}> = ({tipo, cara, cam}) => tipo.startsWith('capa_') ? <Capa v={tipo.slice(5)} /> : (
  <AbsoluteFill style={{background: '#e9b98f'}}>
    <Tela3D interno={1280} monta={(p) => {
      if (tipo.startsWith('maos_')) return montaFilme(p, maosDe(tipo.slice(5)));
      if (tipo.startsWith('sala')) { const s = new Sala(); p.cena.add(s.g); const at = IDS.filter((id) => id !== 'sonnet' || tipo === 'sala_porta').map((id) => { const b = new Boneco(id).compacta(); p.cena.add(b.raiz); return b; }); return (t) => { p.ilumina({...LUZ_CASA, pisca: 0}, t); s.aplica(t, {porta: tipo === 'sala_porta' ? 1 : 0, colado: 1, tv: 1}); for (const b of at) b.aplica({...POSE0, ...NA_SALA[b.id]}, t); p.desenha({...SALA[tipo], ...cam}, t); }; }
      const c = p.cena; c.background = new THREE.Color('#e9c4a4'); c.fog = new THREE.Fog('#e9c4a4', 11, 24); c.add(malha(new THREE.PlaneGeometry(40, 40), mat('#d99a6c', {rug: 0.95}), [0, 0, 0], [-Math.PI / 2, 0, 0]), malha(new THREE.PlaneGeometry(40, 14), mat('#f2d9bf', {rug: 0.95}), [0, 7, -3.2])); c.add(caixa(40, 0.3, 0.08, mat('#fff1dc', {rug: 0.7}), [0, 0.15, -3.15]));
      const tp = cil(3.6, 3.62, 0.03, mat('#5f8f9c', {rug: 1, pano: 0.8, relevo: 2.4}), [0, 0.005, 0], [0, 0, 0], 90); tp.scale.z = 0.42; c.add(tp); const tb = toro(3.4, 0.035, mat('#f6dfb4', {rug: 1, relevo: 2}), [0, 0.02, 0], [Math.PI / 2, 0, 0]); tb.scale.y = 0.42; c.add(tb);
      const solo = tipo.startsWith('so_') ? tipo.slice(3).split('_')[0] : ''; const at = IDS.filter((id) => (solo ? id === solo : tipo !== 'vaso')).map((id) => { const b = new Boneco(id).compacta(); c.add(b.raiz); return b; });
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
