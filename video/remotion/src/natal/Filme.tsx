// O filme: o mundo 3D embaixo, as telas (legenda, selos, câmera do Papai Noel) por cima.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {dirige} from './filme';
import {montaFilme} from './mundo';
import {Tela3D} from './Tela3D';
import {Telas} from './Telas';
import {cenaEm} from './tempo';

export const Filme: React.FC<{guia?: boolean}> = ({guia}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  return <AbsoluteFill style={{background: '#000'}}><Tela3D monta={(p) => montaFilme(p, dirige())} /><Telas t={t} />{guia ? <div style={{position: 'absolute', left: 0, top: 0, padding: '4px 14px', background: 'rgba(0,0,0,.75)', color: '#fff', font: '700 44px JetBrains Mono, monospace'}}>{t.toFixed(1)} {cenaEm(t).nome}</div> : null}</AbsoluteFill>;
};
