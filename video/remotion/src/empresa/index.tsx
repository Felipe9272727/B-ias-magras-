import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, cancelRender, Composition, continueRender, delayRender, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {fontsReady} from '../fonts';
import {carregaFotos, Palco} from './base';
import {monta} from './cenas';
import {carregaGente} from './corpo';
import {ELENCO} from './elenco';
import {Capa} from './capa';
import {Telas} from './TelasBolao';
import {cenaEm, DUR} from './tempo';
const Filme: React.FC<{guia?: boolean; tempos?: number[]; interno?: number}> = ({guia, tempos, interno = 960}) => {
  const f = useCurrentFrame(), {fps, width, height} = useVideoConfig(), t = tempos ? tempos[Math.min(f, tempos.length - 1)] : f / fps, ref = useRef<HTMLCanvasElement>(null), dir = useRef<((t: number) => void) | null>(null), [pronto, setPronto] = useState(false), [h] = useState(() => delayRender('palco', {timeoutInMilliseconds: 240000}));
  useLayoutEffect(() => { let vivo = true; Promise.all([fontsReady, carregaGente(staticFile('empresa/gente'), ELENCO), carregaFotos(staticFile('empresa/tex'))]).then(() => { if (!vivo || !ref.current) return; dir.current = monta(new Palco(ref.current, interno, Math.round((interno * height) / width))); dir.current(t); setPronto(true); requestAnimationFrame(() => continueRender(h)); }).catch((e) => cancelRender(e)); return () => { vivo = false; }; }, []);
  useLayoutEffect(() => { if (pronto) dir.current?.(t); }, [t, pronto]);
  return <AbsoluteFill style={{background: '#000'}}><canvas ref={ref} style={{position: 'absolute', left: 0, top: 0, width, height, display: 'block'}} />{t < 10000 ? <Telas t={t} /> : t >= 20000 ? <Capa n={Math.round(t - 20000)} /> : null}{guia && t < 20000 ? <div style={{position: 'absolute', left: 0, bottom: 0, padding: '2px 12px', background: 'rgba(0,0,0,.75)', color: '#fff', font: '700 36px JetBrains Mono, monospace'}}>{t.toFixed(1)} {cenaEm(t).nome}</div> : null}</AbsoluteFill>;
};
registerRoot(() => (
  <>
    <Composition id="Filme" component={Filme} durationInFrames={Math.round(DUR * 60)} fps={60} width={1920} height={1080} defaultProps={{guia: false}} />
    <Composition id="Previa" component={Filme} durationInFrames={Math.round(DUR * 30)} fps={30} width={1920} height={1080} defaultProps={{guia: false}} />
    <Composition id="Lista" component={Filme} durationInFrames={1} fps={60} width={1920} height={1080} defaultProps={{guia: true, tempos: [1]}} calculateMetadata={({props}) => ({durationInFrames: Math.max(1, (props as {tempos?: number[]}).tempos?.length ?? 1)})} />
  </>
));
