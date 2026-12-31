// Texto das capas (só aparece nas fotos de capa, nunca no vídeo).
import React from 'react';
import {COR} from './base';
import {borda, POP} from './pecas';
const T: React.FC<{tx: string; x: number; y: number; tam: number; cor?: string; g?: number; c?: boolean}> = ({tx, x, y, tam, cor = '#fff', g = 0, c}) => <div style={{position: 'absolute', left: x, top: y, transform: `${c ? 'translateX(-50%) ' : ''}rotate(${g}deg)`, transformOrigin: c ? '50% 50%' : '0% 50%', font: `900 ${tam}px/${Math.round(tam * 0.98)}px ${POP}`, letterSpacing: -tam * 0.03, whiteSpace: 'nowrap', color: cor, textShadow: `${borda(tam * 0.055)}, ${borda(tam * 0.03)}, 0 ${tam * 0.09}px ${tam * 0.12}px rgba(0,0,0,.85)`}}>{tx}</div>;
const Selo: React.FC<{x: number; y: number}> = ({x, y}) => <div style={{position: 'absolute', left: x, top: y, transform: 'rotate(-5deg)', background: '#0a0b16', border: '9px solid #ff4b4b', borderRadius: 30, padding: '14px 34px 20px', textAlign: 'center', boxShadow: '0 14px 40px rgba(0,0,0,.7)'}}><div style={{font: `800 46px/52px ${POP}`, color: '#fff', letterSpacing: 1}}>SORTEIO 20h00</div><div style={{font: `900 104px/104px ${POP}`, color: '#ff4b4b', letterSpacing: -3, whiteSpace: 'nowrap'}}>PIX 20h07</div></div>;
export const Capa: React.FC<{n: number}> = ({n}) => <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(0deg, rgba(4,5,12,.8), rgba(4,5,12,0) 42%)'}}>
  {n ? <><T tx="R$ 300 MILHÕES" x={960} y={24} tam={170} cor="#ffe27a" c /><Selo x={690} y={760} /></>
    : <T tx="ESQUECI O PIX" x={960} y={800} tam={250} cor="#ffe27a" c />}
</div>;
