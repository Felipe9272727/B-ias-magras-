// Prancha: cada quadro é uma foto de uma peça ({peca, cam, t, hora...}); serve para conferir modelos sem montar o filme.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Boneco, CARAS, IDS, POSE0, Pose} from './atores';
import * as COISAS from './coisas';
import './elenco';
import {grupo, noLugar, Vec} from './massa';
import {Camera, LUZ_CASA} from './palco';
import {Cenario, naRoda, noMar} from './praia';
import {Tela3D} from './Tela3D';
export type Item = {peca: string; t?: number; cam?: Partial<Camera>; giro?: number; cara?: string; mao?: Vec; ids?: string[]; coisa?: string; hora?: number; sem?: boolean; mar?: string[]; legenda?: string};
const PADRAO: Record<string, Camera> = {
  geral: {pos: [0.5, 2.2, 7.4], alvo: [0, 0.9, -1.2], fov: 38, abertura: 0.4}, um: {pos: [0, 1.05, 3.0], alvo: [0, 0.68, 0], fov: 30, abertura: 0.3}, rosto: {pos: [0, 1.0, 1.75], alvo: [0, 0.92, 0], fov: 28, abertura: 0.3}, coisa: {pos: [0.35, 0.65, 1.1], alvo: [0, 0.15, 0], fov: 30, abertura: 0.3},
};
/** pecas: geral (praia com a roda e quem já está no mar), um (corpo inteiro), rosto, fila (todos lado a lado), coisa (objeto do coisas.ts) */
export const Prancha: React.FC<{itens: Item[]}> = ({itens}) => {
  const f = useCurrentFrame(); const it = itens[Math.min(f, itens.length - 1)];
  return (
    <AbsoluteFill style={{background: '#0a0d1c'}}>
      <Tela3D monta={(p) => {
        const B: Record<string, Boneco> = {}; for (const id of IDS) { B[id] = new Boneco(id).compacta(); p.cena.add(B[id].raiz); } const c = new Cenario(); p.cena.add(c.g); const cx = grupo(); p.cena.add(cx);
        return (_t, q) => {
          const i = itens[Math.min(q, itens.length - 1)], t = i.t ?? 3 + q * 0.7, ids = i.ids ?? [...IDS], mar = i.mar ?? []; p.ilumina({...LUZ_CASA, hora: i.hora ?? 3}, t); c.g.visible = !i.sem; c.aplica(t, {hora: i.hora ?? 3, festa: 0.5}); cx.clear(); for (const id of IDS) B[id].raiz.visible = false;
          const poe = (id: string, po: Partial<Pose>) => { B[id].raiz.visible = true; B[id].aplica({...POSE0, rosto: CARAS[i.cara ?? 'feliz'], giro: i.giro ?? 0, ...(i.mao ? {md: i.mao} : {}), ...po}, t); };
          if (i.peca === 'coisa') { const F = (COISAS as unknown as {OBJ?: Record<string, () => import('three').Object3D>}).OBJ?.[i.coisa ?? ''] ?? (COISAS as unknown as Record<string, (id?: string) => import('three').Object3D>)[i.coisa ?? '']; if (F) cx.add(noLugar(F(), [0, 0, 0], [0, i.giro ?? 0, 0])); }
          else if (i.peca === 'fila') ids.forEach((id, k) => poe(id, {x: (k - (ids.length - 1) / 2) * 0.86}));
          else if (i.peca === 'geral') { const r = ids.filter((id) => !mar.includes(id)); r.forEach((id, k) => { const l = naRoda(k, r.length); poe(id, {x: l.p[0], y: l.p[1], z: l.p[2], giro: l.giro}); }); mar.forEach((id, k) => { const l = noMar(k); poe(id, {x: l.p[0], y: l.p[1], z: l.p[2], giro: l.giro, me: [0.4, 0.5, 0.15], md: [-0.4, 0.5, 0.15]}); }); }
          else ids.slice(0, 1).forEach((id) => poe(id, {}));
          p.desenha({...(PADRAO[i.peca === 'fila' ? 'um' : i.peca] ?? PADRAO.geral), ...(i.peca === 'fila' ? {pos: [0, 1.15, 5.6], alvo: [0, 0.66, 0]} : {}), ...i.cam} as Camera, t);
        };
      }} />
      <div style={{position: 'absolute', left: 14, top: 10, font: '700 34px sans-serif', color: '#ffe27a', textShadow: '0 2px 4px #000'}}>{it.legenda ?? `${it.peca} ${it.coisa ?? it.ids?.join(' ') ?? ''}`}</div>
    </AbsoluteFill>
  );
};
