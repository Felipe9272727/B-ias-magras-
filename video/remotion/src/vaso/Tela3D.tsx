// Liga o palco 3D ao relógio do Remotion: um canvas por aba, o mundo é montado uma vez e cada quadro é desenhado na hora.
import React, {useLayoutEffect, useRef, useState} from 'react';
import {continueRender, delayRender, useCurrentFrame, useVideoConfig} from 'remotion';
import {fontsReady} from '../fonts';
import {Palco} from './palco';

export type Diretor = (t: number, quadro: number) => void;
export const Tela3D: React.FC<{monta: (p: Palco) => Diretor; fator?: number; interno?: number; amostras?: number}> = ({monta, fator = 1, interno = 960, amostras = 0}) => {
  const ref = useRef<HTMLCanvasElement>(null); const f = useCurrentFrame(); const {fps, width, height} = useVideoConfig(); const dir = useRef<Diretor | null>(null); const [pronto, setPronto] = useState(false); const [h] = useState(() => delayRender('palco 3D', {timeoutInMilliseconds: 240000}));
  useLayoutEffect(() => { let vivo = true; fontsReady.then(() => { if (!vivo || !ref.current) return; const e = (window.devicePixelRatio || 1) * fator, LF = Math.round(width * e), AF = Math.round(height * e), L = Math.min(LF, interno); const p = new Palco(ref.current, L, Math.round((L * AF) / LF), LF, AF, 2048, amostras); /* o 3D nasce em 540p; acima disso é ampliado, e as letras continuam nativas */ dir.current = monta(p); dir.current(f / fps, f); setPronto(true); requestAnimationFrame(() => continueRender(h)); }); return () => { vivo = false; }; }, []);
  useLayoutEffect(() => { if (pronto && dir.current) dir.current(f / fps, f); }, [f, pronto]);
  return <canvas ref={ref} style={{position: 'absolute', left: 0, top: 0, width, height, display: 'block'}} />;
};
