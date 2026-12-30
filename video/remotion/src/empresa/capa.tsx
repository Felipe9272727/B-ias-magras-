// Texto das capas (só aparece nas fotos de capa, nunca no vídeo).
import React from 'react';
import {COR, Marca} from './base';
import {borda, POP} from './pecas';
const T: React.FC<{tx: string; x: number; y: number; tam: number; cor?: string; g?: number; c?: boolean}> = ({tx, x, y, tam, cor = '#fff', g = 0, c}) => <div style={{position: 'absolute', left: x, top: y, transform: `${c ? 'translateX(-50%) ' : ''}rotate(${g}deg)`, transformOrigin: c ? '50% 50%' : '0% 50%', font: `900 ${tam}px/${Math.round(tam * 0.98)}px ${POP}`, letterSpacing: -tam * 0.03, whiteSpace: 'nowrap', color: cor, textShadow: `${borda(tam * 0.055)}, ${borda(tam * 0.03)}, 0 ${tam * 0.09}px ${tam * 0.12}px rgba(0,0,0,.85)`}}>{tx}</div>;
export const Capa: React.FC<{n: number}> = ({n}) => <div style={{position: 'absolute', inset: 0, background: n ? 'linear-gradient(180deg, rgba(4,5,12,.55), rgba(4,5,12,0) 34%)' : 'linear-gradient(270deg, rgba(4,5,12,.6), rgba(4,5,12,0) 52%)'}}>
  {n === 1 ? <><T tx="R$ 100 CADA UMA" x={960} y={26} tam={178} cor="#ffe27a" c />{([['opus', 'CLAUDE', 400], ['astra', 'CHATGPT', 960], ['neon', 'GEMINI', 1520]] as [Marca, string, number][]).map(([q, s, x]) => <T key={q} tx={s} x={x} y={828} tam={112} cor={COR[q]} c />)}</>
    : <><T tx="A PF" x={1150} y={96} tam={268} g={-4} /><T tx="CHEGOU" x={1146} y={350} tam={166} cor="#ffe27a" g={-4} /></>}
</div>;
