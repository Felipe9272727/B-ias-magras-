// O filme: o mundo 3D embaixo, as telas (legenda, selos, câmera do Papai Noel) por cima. Nos créditos, a imagem encolhe e o making of toca ao lado.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {dirige} from './filme';
import {montaFilme} from './mundo';
import {Tela3D} from './Tela3D';
import {Creditos, janela, Legenda, Telas} from './Telas';
import {cenaEm} from './tempo';

export const Filme: React.FC<{guia?: boolean; tempos?: number[]}> = ({guia, tempos}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = tempos ? tempos[Math.min(f, tempos.length - 1)] : f / fps; const k = janela(t); const e = 1 - 0.36 * k;
  return <AbsoluteFill style={{background: '#000'}}><Creditos t={t} /><AbsoluteFill style={{transformOrigin: '0 0', transform: `translate(${46 * k}px, ${194 * k}px) scale(${e})`, borderRadius: 34 * k, overflow: 'hidden', boxShadow: k > 0 ? `0 0 0 ${16 * k}px #f2c230, 0 40px 90px rgba(0,0,0,.6)` : undefined}}><Tela3D monta={(p) => { const q = montaFilme(p, dirige()); return (x, n) => q(tempos ? tempos[Math.min(n, tempos.length - 1)] : x); }} /><Telas t={t} /></AbsoluteFill>{k > 0.02 ? <AbsoluteFill style={{width: 1290}}><Legenda t={t} /></AbsoluteFill> : null}{guia ? <div style={{position: 'absolute', left: 0, top: 0, padding: '4px 14px', background: 'rgba(0,0,0,.75)', color: '#fff', font: '700 44px JetBrains Mono, monospace'}}>{t.toFixed(1)} {cenaEm(t).nome}</div> : null}</AbsoluteFill>;
};
