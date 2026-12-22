// Pranchas de teste: a laje em cada hora do dia, o elenco disfarçado de perto, a piscina cheia.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Boneco, CARAS, IDS, POSE0, Pose} from './atores';
import {DISFARCE, OBJ, vestir} from './disfarce';
import {Cenario, naPiscina, naRoda, PISCINA} from './laje';
import {noLugar} from './massa';
import {Camera, LUZ_CASA} from './palco';
import {Tela3D} from './Tela3D';

const CAMS: Record<string, Camera> = {
  geral: {pos: [0.4, 2.5, 7.6], alvo: [0.1, 1.05, -1.2], fov: 38, abertura: 0.4}, roda: {pos: [-0.75, 1.75, 5.2], alvo: [-0.75, 0.95, -1.0], fov: 36, abertura: 0.6}, piscina: {pos: [2.2, 1.7, 3.2], alvo: [3.3, 0.7, -0.6], fov: 38, abertura: 0.7},
  grelha: {pos: [-2.4, 1.7, 1.6], alvo: [-4.2, 1.15, -1.4], fov: 36, abertura: 0.8}, a: {pos: [0, 1.35, 4.3], alvo: [0, 0.72, 0], fov: 30, abertura: 0.4}, b: {pos: [0, 1.35, 4.3], alvo: [0, 0.72, 0], fov: 30, abertura: 0.4},
  det: {pos: [-0.2, 1.7, 1.6], alvo: [-0.75, 1.8, -2.6], fov: 34, abertura: 0.7}, alto: {pos: [5, 5.2, 8.5], alvo: [0, 0.6, -0.6], fov: 40, abertura: 0.3},
};
const CARA = ['feliz', 'desconfiado', 'normal', 'safado', 'rindo', 'tedio', 'culpado', 'bravo'];
export const Prancha: React.FC<{tipo: string; hora?: number; cam?: Partial<Camera>}> = ({tipo, hora = 0, cam}) => (
  <AbsoluteFill style={{background: '#0a0d1c'}}>
    <Tela3D monta={(p) => {
      const at = IDS.map((id) => { const b = vestir(new Boneco(id)); p.cena.add(b.raiz); b.maoD.add(OBJ[DISFARCE[id].mao]()); b.cheia.D = true; return b; }); const c = new Cenario(); p.cena.add(c.g);
      return (t) => {
        p.ilumina({...LUZ_CASA, hora}, t); c.aplica(t, {hora, ondas: tipo === 'piscina' ? [{t: t - 0.5, p: [PISCINA.x, 0.4, PISCINA.z], f: 1}] : [], alarme: tipo === 'det' ? 1 : 0, det: '1'});
        at.forEach((b, i) => {
          let po: Pose = {...POSE0, rosto: CARAS[CARA[i]]};
          if (tipo === 'a' || tipo === 'b') { const k = tipo === 'a' ? i : i - 4; po = {...po, x: (k - 1.5) * 0.98, y: k < 0 || k > 3 ? -9 : 0, z: 1.3, md: [-0.3, 0.42, 0.26]}; }
          else if (tipo === 'piscina' && i < 6) { const l = naPiscina(i); po = {...po, x: l.p[0], y: l.p[1], z: l.p[2], giro: l.giro, me: [0.42, 0.55, 0.2], md: [-0.42, 0.55, 0.2]}; }
          else { const l = naRoda(i, 8); po = {...po, x: l.p[0], y: l.p[1], z: l.p[2], giro: l.giro, me: [0.23, 0.42, 0.3], md: [-0.23, 0.42, 0.3]}; }
          b.aplica(po, t); const cd = c.cadeiras[b.id]; cd.visible = tipo !== 'a' && tipo !== 'b' && !(tipo === 'piscina' && i < 6); noLugar(cd, [po.x - Math.sin(po.giro) * 0.03, 0, po.z - Math.cos(po.giro) * 0.03], [0, po.giro, 0]);
        }); p.desenha({...(CAMS[tipo] ?? CAMS.geral), ...cam}, t);
      };
    }} />
  </AbsoluteFill>
);
