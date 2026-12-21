// Composição de "A PALAVRA SECRETA". Lê public/timeline_palavra.json. Render --muted (o áudio é montado fora).
import React, {useEffect, useState} from 'react';
import {Gif} from '@remotion/gif';
import {AbsoluteFill, continueRender, delayRender, Sequence, staticFile, useCurrentFrame, type CalculateMetadataFunction} from 'remotion';
import {fontsReady} from '../fonts';
import {CenaSvg, visivel} from './CenaSvg';
import {clamp, CREME, pop, prog, suave} from './papel';
import type {Cena, Over, Timeline} from './tipos';

export const F = 2; // a timeline é em 30 fps; o vídeo sai em 30*F = 60 fps (t das cenas pode ser x,5)
export type Props = {tl: Timeline | null};
export const calcPalavra: CalculateMetadataFunction<Props> = async ({props}) => {
  const tl = props.tl ?? ((await (await fetch(staticFile('timeline_palavra.json'))).json()) as Timeline);
  return {durationInFrames: Math.max(30, tl.cenas.reduce((a, c) => a + c.dur, 0)) * F, fps: (tl.fps || 30) * F, props: {tl}};
};

const Meme: React.FC<{o: Over; t: number; meio?: boolean}> = ({o, t, meio}) => {
  const inf = o.info ?? {file: '', width: 320, height: 240};
  const k = Math.min(430 / inf.width, 330 / inf.height);
  const w = inf.width * k; const h = inf.height * k;
  const e = pop(prog(t, o.at, 10)); const s = clamp((o.at + o.dur - t) / 7);
  const esq = o.lado === 'esq';
  return (
    <div style={{position: 'absolute', top: meio ? 300 : 1040 - h - 70, ...(meio ? {left: 960 - w / 2 - 18} : {[esq ? 'left' : 'right']: 60}), padding: '18px 18px 46px', background: '#fffdf6', boxShadow: '10px 14px 0 rgba(18,10,28,.32)', transform: `rotate(${esq ? -5 : 5}deg) scale(${e})`, opacity: s}}>
      <Sequence from={Math.round(o.at * F)} layout="none"><Gif src={staticFile(`gifs/${inf.file}`)} width={w} height={h} fit="cover" /></Sequence>
      <div style={{position: 'absolute', top: -16, left: '38%', width: 110, height: 32, background: '#ffe9a8', opacity: 0.85, transform: 'rotate(-4deg)'}} />
    </div>
  );
};

const TR = 13; // a cena nova entra como uma folha de papel por cima da antiga
const Folha: React.FC<{c: Cena; i: number; dur: number}> = ({c, i, dur}) => {
  const t = Math.min(useCurrentFrame() / F, dur + TR);
  const k = i === 0 ? 1 : suave(prog(t, 0, TR));
  const modo = c.visual.abre ? 3 : i % 3;
  const tf = k >= 1 ? undefined : modo === 0 ? `translateX(${(1 - k) * 104}%) rotate(${(1 - k) * 5}deg)` : modo === 1 ? `translateX(${-(1 - k) * 104}%) rotate(${-(1 - k) * 5}deg)` : `translateY(${(modo === 3 ? -1 : 1) * (1 - k) * 106}%) rotate(${(1 - k) * 3}deg)`;
  return (
    <AbsoluteFill style={{transform: tf, outline: k < 1 ? `14px solid ${CREME}` : undefined, boxShadow: k < 1 ? '0 0 0 14px rgba(18,10,28,.25)' : undefined, background: '#2b2233', overflow: 'hidden'}}>
      <CenaSvg c={c} t={Math.min(t, dur - 1 / F + TR)} i={i} />
      {c.over.filter((o) => o.tipo === 'meme' && visivel(o, t)).map((o, j) => <Meme key={`${o.id}${j}`} o={o} t={t} meio={c.visual.tipo === 'duelo'} />)}
    </AbsoluteFill>
  );
};

export const PalavraVideo: React.FC<Props> = ({tl}) => {
  const [h] = useState(() => delayRender('fontes'));
  useEffect(() => { Promise.resolve(fontsReady).then(() => continueRender(h)).catch(() => continueRender(h)); }, [h]);
  const cenas = tl?.cenas ?? [];
  let ini = 0;
  return (
    <AbsoluteFill style={{background: '#2b2233'}}>
      {cenas.map((c, i) => {
        const de = ini;
        ini += c.dur;
        // a cena antiga fica embaixo durante a troca (TR quadros a mais)
        return <Sequence key={c.id} from={de * F} durationInFrames={(c.dur + (i < cenas.length - 1 ? TR : 0)) * F} layout="none"><Folha c={c} i={i} dur={c.dur} /></Sequence>;
      })}
    </AbsoluteFill>
  );
};
