// Fundo de "estudio de reality show" (Paredao das IAs): gradiente por tela, holofotes que varrem,
// particulas de luz (bokeh), brilho de piso e vinheta. ZERO emojis.
import React from 'react';
import {AbsoluteFill} from 'remotion';

type Tema = {base: string; centro: string; luz: string; luz2: string; piso: string};

export const TEMAS_TV: Record<string, Tema> = {
  casa: {base: '#160720', centro: '#4a1d5c', luz: '#ff9a4d', luz2: '#ffcf70', piso: '#ff8a3d'},
  arena: {base: '#10051f', centro: '#4b1670', luz: '#ffd166', luz2: '#ff5fa2', piso: '#ffc93c'},
  palco: {base: '#1a030b', centro: '#6e0f2c', luz: '#ffd166', luz2: '#ff4d6d', piso: '#ffc93c'},
  juri: {base: '#070b1f', centro: '#26307a', luz: '#7dd3fc', luz2: '#c084fc', piso: '#3dd6ff'},
  confessionario: {base: '#1a040c', centro: '#5c1230', luz: '#ff6b6b', luz2: '#ffb3c1', piso: '#ff2d55'},
  premios: {base: '#140a02', centro: '#5c3a08', luz: '#ffe08a', luz2: '#ffb020', piso: '#ffc93c'},
  elenco: {base: '#0f061c', centro: '#45207a', luz: '#ffd166', luz2: '#c084fc', piso: '#ffc93c'},
  comentarios: {base: '#0f061c', centro: '#3b1a6e', luz: '#ffd166', luz2: '#f472b6', piso: '#f472b6'},
};

const BOKEH = Array.from({length: 26}).map((_, i) => {
  const r = (n: number) => {
    const x = Math.sin(i * 127.1 + n * 311.7) * 43758.5453;
    return x - Math.floor(x);
  };
  return {x: r(1) * 1920, y: r(2) * 1080, s: 6 + r(3) * 26, v: 0.15 + r(4) * 0.5, fase: r(5) * 6.28, cor: r(6) > 0.5};
});

export const FundoTV: React.FC<{tema?: string; f: number; intensidade?: number}> = ({tema = 'casa', f, intensidade = 1}) => {
  const t = TEMAS_TV[tema] ?? TEMAS_TV.casa;
  const feixes = [
    {x: 300, ang: 18, cor: t.luz, fase: 0},
    {x: 960, ang: 0, cor: t.luz2, fase: 2.1},
    {x: 1620, ang: -18, cor: t.luz, fase: 4.2},
  ];
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse 85% 75% at 50% 38%, ${t.centro} 0%, ${t.base} 72%)`, overflow: 'hidden'}}>
      {/* Faixa de luz no horizonte */}
      <AbsoluteFill style={{background: `linear-gradient(180deg, transparent 0%, ${t.luz}10 46%, transparent 62%)`}} />
      {/* Holofotes varrendo */}
      {feixes.map((b, i) => {
        const giro = b.ang + Math.sin(f / 70 + b.fase) * 9;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: b.x - 260,
              top: -120,
              width: 520,
              height: 1400,
              transformOrigin: '50% 0%',
              transform: `rotate(${giro}deg)`,
              background: `linear-gradient(180deg, ${b.cor}55 0%, ${b.cor}18 45%, transparent 80%)`,
              clipPath: 'polygon(44% 0, 56% 0, 100% 100%, 0 100%)',
              mixBlendMode: 'screen',
              opacity: (0.32 + 0.12 * Math.sin(f / 23 + b.fase)) * intensidade,
              filter: 'blur(6px)',
            }}
          />
        );
      })}
      {/* Bokeh */}
      {BOKEH.map((p, i) => {
        const y = p.y - ((f * p.v) % 1200) + 60;
        const yy = y < -60 ? y + 1200 : y;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: p.x + Math.sin(f / 40 + p.fase) * 14,
              top: yy,
              width: p.s,
              height: p.s,
              borderRadius: 99,
              background: p.cor ? t.luz : t.luz2,
              opacity: (0.1 + 0.12 * Math.sin(f / 18 + p.fase)) * intensidade,
              filter: `blur(${p.s / 5}px)`,
            }}
          />
        );
      })}
      {/* Brilho de piso */}
      <div
        style={{
          position: 'absolute',
          left: 160,
          right: 160,
          bottom: -260,
          height: 520,
          borderRadius: '50%',
          background: `radial-gradient(ellipse at 50% 30%, ${t.piso}44 0%, ${t.piso}12 45%, transparent 70%)`,
        }}
      />
      {/* Vinheta */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 75% 70% at 50% 45%, transparent 55%, rgba(0,0,0,0.62) 100%)'}} />
    </AbsoluteFill>
  );
};
