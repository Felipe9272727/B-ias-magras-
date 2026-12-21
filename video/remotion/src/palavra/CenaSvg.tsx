// Uma cena inteira em SVG (sem memes): usada no vídeo e na prévia local.
import React from 'react';
import {VISTAS} from './cenas';
import {Balao, Comentario, DicaGrande, Hud, Numero, Selo} from './overlays';
import {H, W} from './papel';
import type {Cena, Over} from './tipos';

export const visivel = (o: Over, t: number) => t >= o.at && t < o.at + o.dur;
export const CenaSvg: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const V = VISTAS[c.visual.tipo];
  const ov = c.over.filter((o) => visivel(o, t));
  const imp = c.over.filter((o) => (o.tipo === 'selo' || o.tipo === 'numero') && t >= o.at && t < o.at + 9).map((o) => 1 - (t - o.at) / 9)[0] ?? 0;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{display: 'block'}}>
      <g transform={imp ? `translate(${Math.sin(t * 2.4) * 9 * imp} ${Math.cos(t * 3.1) * 7 * imp})` : undefined}><V c={c} t={t} i={i} /></g>
      <Hud c={c} t={t} />
      {ov.filter((o) => o.tipo === 'dica').map((o, k) => <DicaGrande key={k} o={o} c={c} t={t} i={i} />)}
      {ov.filter((o) => o.tipo === 'fala' || o.tipo === 'pensa').map((o, k) => <Balao key={k} o={o} c={c} t={t} i={i} />)}
      {ov.filter((o) => o.tipo === 'comentario').map((o, k) => <Comentario key={k} o={o} t={t} />)}
      {ov.filter((o) => o.tipo === 'numero').map((o, k) => <Numero key={k} o={o} t={t} />)}
      {ov.filter((o) => o.tipo === 'selo').map((o, k) => <Selo key={k} o={o} c={c} t={t} />)}
    </svg>
  );
};

