import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {Mesa3D, MesaPersistente, camPadrao} from './Mesa3D';
export const TesteMesa: React.FC<{cam: string; falando?: number; votos?: Record<number, number>; kVotos?: number; humano?: number; gestos?: Record<number, string>; t?: number; elenco?: Record<number, string>}> = (p) => {
  const f = useCurrentFrame() + (p.t ?? 30); const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Mesa3D width={width} height={height} t={f} camera={camPadrao(p.cam ?? 'geral', f)} falando={p.falando ?? null} votos={p.votos} kVotos={p.kVotos} humano={p.humano} gestos={p.gestos} elenco={p.elenco} />
      <MesaPersistente />
    </AbsoluteFill>
  );
};
