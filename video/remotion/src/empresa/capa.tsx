// Texto das capas (só aparece nas fotos de capa, nunca no vídeo).
import React from 'react';
import {COR} from './base';
import {borda, POP} from './pecas';
const T: React.FC<{tx: string; x: number; y: number; tam: number; cor?: string; g?: number; c?: boolean}> = ({tx, x, y, tam, cor = '#fff', g = 0, c}) => <div style={{position: 'absolute', left: x, top: y, transform: `${c ? 'translateX(-50%) ' : ''}rotate(${g}deg)`, transformOrigin: c ? '50% 50%' : '0% 50%', font: `900 ${tam}px/${Math.round(tam * 0.98)}px ${POP}`, letterSpacing: -tam * 0.03, whiteSpace: 'nowrap', color: cor, textShadow: `${borda(tam * 0.055)}, ${borda(tam * 0.03)}, 0 ${tam * 0.09}px ${tam * 0.12}px rgba(0,0,0,.85)`}}>{tx}</div>;
export const Capa: React.FC<{n: number}> = ({n}) => <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(0deg, rgba(4,5,12,.72), rgba(4,5,12,0) 46%)'}}>
  {n ? <><T tx="ESQUECI" x={70} y={600} tam={230} g={-3} /><T tx="O PIX" x={76} y={810} tam={230} cor="#ffe27a" g={-3} /><T tx="R$ 300 MILHÕES" x={960} y={20} tam={120} cor={COR.astra} c /></>
    : <><T tx="ESQUECI O PIX" x={960} y={790} tam={250} cor="#ffe27a" c /></>}
</div>;
