import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {dirige} from './filme';
import {montaFilme} from './mundo';
import {Tela3D} from './Tela3D';
import {Telas} from './Telas';
import {cenaEm} from './tempo';
export const Filme: React.FC<{guia?: boolean; tempos?: number[]; interno?: number; amostras?: number}> = ({guia, tempos, interno, amostras}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = tempos ? tempos[Math.min(f, tempos.length - 1)] : f / fps;
  return <AbsoluteFill style={{background: '#000'}}><Tela3D interno={interno} amostras={amostras} monta={(p) => { const q = montaFilme(p, dirige()); return (x, n) => q(tempos ? tempos[Math.min(n, tempos.length - 1)] : x); }} /><Telas t={t} />{guia ? <div style={{position: 'absolute', left: 0, top: 0, padding: '4px 14px', background: 'rgba(0,0,0,.75)', color: '#fff', font: '700 44px JetBrains Mono, monospace'}}>{t.toFixed(1)} {cenaEm(t).nome}</div> : null}</AbsoluteFill>;
};
