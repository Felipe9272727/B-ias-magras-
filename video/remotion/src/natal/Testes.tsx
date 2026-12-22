// Pranchas de teste do visual: elenco, sala acesa, visão noturna, velas, interrogatório. Cada prancha é escolhida pela prop.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Boneco, CARAS, IDS, mistura, POSE0, Pose} from './atores';
import {BANQUINHOS, Cenario, LUGARES} from './cenario';
import {malha, mat, Vec} from './massa';
import {Camera, Luz, LUZ_CASA, LUZ_INTERROGA, LUZ_NOITE, LUZ_VELA} from './palco';
import {CAO0, Caramelo} from './caramelo';
import {FAMILIA, OBJ, vestir} from './figurino';
import {Tela3D} from './Tela3D';
import * as THREE from 'three';

const sentado = (i: number, extra: Partial<Pose> = {}): Pose => ({...POSE0, x: LUGARES[i].p[0], y: LUGARES[i].p[1], z: LUGARES[i].p[2], giro: LUGARES[i].giro, me: [0.23, 0.46, 0.36], md: [-0.23, 0.46, 0.36], ...extra});
export const Prancha: React.FC<{tipo: string; cam?: Partial<Camera>}> = ({tipo, cam}) => (
  <AbsoluteFill style={{background: '#0a0d1c'}}>
    <Tela3D monta={(p) => {
      const at = IDS.map((id) => vestir(new Boneco(id))); at.forEach((b) => { p.cena.add(b.raiz); const m = FAMILIA[b.id].mao; if (m) b.maoD.add(OBJ[m]()); }); const cao = new Caramelo(), noel = new Boneco('noel').compacta(); const nomes = Object.keys(CARAS);
      if (tipo === 'elenco' || tipo === 'costas' || tipo === 'caras') {
        const ch = malha(new THREE.PlaneGeometry(40, 40), mat('#d9b48a', {rug: 0.95}), [0, 0, 0], [-Math.PI / 2, 0, 0]); p.cena.add(ch); p.cena.background = new THREE.Color('#d9b48a'); p.cena.fog = new THREE.Fog('#c79f74', 9, 20);
        if (tipo === 'elenco') { p.cena.add(cao.raiz, noel.raiz); }
        return (t, q) => { p.ilumina(LUZ_CASA, t); if (tipo === 'elenco') { cao.aplica({...CAO0, x: 2.95, z: 0.9, giro: -0.4, lingua: 1}, t); noel.aplica({...POSE0, x: -3.2, z: 0.4, giro: 0.35, rosto: CARAS.feliz, me: [0.42, 0.9, 0.2], md: [-0.42, 0.34, 0.16]}, t); } at.forEach((b, i) => { const l = i < 4 ? 0 : 1; const x = ((i % 4) - 1.5) * 1.12 + (l ? 0.2 : -0.2); b.aplica({...POSE0, x, z: l ? 0.75 : -0.75, giro: tipo === 'costas' ? Math.PI * 0.8 : -x * 0.1, rosto: CARAS[tipo === 'caras' ? nomes[(i + Math.floor(q / 8)) % nomes.length] : ['feliz', 'normal', 'safado', 'rindo', 'desconfiado', 'susto', 'culpado', 'bravo'][i]], me: i % 3 === 0 ? [0.42, 0.95, 0.12] : [0.34, 0.3, 0.1]}, t); }); p.desenha({pos: [0, 1.75, 7.2], alvo: [0, 0.62, 0], fov: 32, abertura: 0.55, foco: 6.7, ...cam}, t); };
      }
      const c = new Cenario(); p.cena.add(c.g); const luz: Record<string, Luz> = {sala: LUZ_CASA, noite: LUZ_NOITE, vela: LUZ_VELA, interroga: LUZ_INTERROGA, close: LUZ_CASA, plano: LUZ_CASA};
      return (t) => {
        const L = luz[tipo] ?? LUZ_CASA; p.ilumina(L, t); c.aplica(t, {hora: tipo === 'noite' ? 21.5 : 20, casa: L.casa, pisca: L.pisca, vela: L.vela, pratos: {peru: tipo === 'vela' ? 2 : 1, rabanada: tipo === 'vela' ? 2 : 1}});
        at.forEach((b, i) => { let po = sentado(i, {rosto: mistura(CARAS[['feliz', 'desconfiado', 'rindo', 'normal', 'safado', 'susto', 'culpado', 'tedio'][i]], CARAS.normal, 0.1)}); if (tipo === 'noite' && i > 1 && i < 6) po = {...po, frente: 0.5, y: 0.34, z: po.z + 0.25, me: [0.25, 0.42, 0.72], md: [-0.2, 0.45, 0.7], rosto: CARAS.safado}; if (tipo === 'sala' && i === 6) { const q = BANQUINHOS[1]; po = {...POSE0, x: q.p[0], y: q.p[1], z: q.p[2], giro: q.giro, rosto: CARAS.triste, me: [0.15, 0.36, 0.33], md: [-0.15, 0.36, 0.33]}; } b.aplica(po, t); });
        const C: Record<string, Camera> = {sala: {pos: [0, 2.05, 7.4], alvo: [0, 1.0, -0.9], fov: 36, abertura: 0.5}, plano: {pos: [2.6, 1.7, 3.6], alvo: [-0.4, 0.85, -1.2], fov: 38, abertura: 0.8}, noite: {pos: [0.9, 2.0, 4.6], alvo: [0, 0.8, -1.0], fov: 40}, vela: {pos: [-1.5, 1.35, 3.0], alvo: [0.2, 0.9, -1.2], fov: 36, abertura: 0.9}, interroga: {pos: [0.6, 1.3, 3.2], alvo: [0, 0.85, -1.2], fov: 32}, close: {pos: [0.55, 1.22, 1.1], alvo: [0.38, 1.05, -1.5], fov: 28, abertura: 1.1}}; p.desenha({...(C[tipo] ?? C.sala), ...cam}, t);
      };
    }} />
  </AbsoluteFill>
);
export const pos = (v: Vec) => v;
