import React from 'react';
import {Linha, OlhoT} from './tipos';
import {COR, DEUSA, entre, pr, SEM, sobe, sai3, SOMBRA, sorte} from './tema';

const bez = (s: number, cy: number): [number, number] => { const u = 1 - s; return [u * u * u * -50 + 3 * u * u * s * -27 + 3 * u * s * s * 27 + s * s * s * 50, 3 * u * s * cy]; };
/** O olho da deusa. a = 1 aberto, 0 fechado. As pálpebras são as mesmas curvas o tempo todo: nada troca de desenho, só se move. */
export const Olho: React.FC<{a: number; cor: string; larg: number; t?: number; id: string; olhar?: number}> = ({a, cor, larg, t = 0, id, olhar}) => {
  const U = entre(-21, 39, a), B = entre(21, 27, a), cima = `M-50 0 C-27 ${-U} 27 ${-U} 50 0`, baixo = `C27 ${B} -27 ${B} -50 0`, ox = (olhar ?? 5.5 * Math.sin(t * 0.55) * Math.sin(t * 0.23 + 1)) * a, raios = 22;
  return (
    <svg width={larg} height={larg * 0.72} viewBox="-60 -43 120 86.4" style={{overflow: 'visible', filter: 'drop-shadow(0 1px 2px rgba(0,0,0,.6)) drop-shadow(0 0 12px rgba(0,0,0,.45))'}}>
      <defs><clipPath id={`am${id}`}><path d={`${cima} ${baixo} Z`} /></clipPath></defs>
      <path d={`${cima} ${baixo} Z`} fill="rgba(14,19,21,.72)" />
      <g clipPath={`url(#am${id})`}>
        <path d={`${cima} ${baixo} Z`} fill={COR.osso} opacity={0.16} />
        <g transform={`translate(${ox} ${entre(9, 1, a)})`}>
          <circle r={18.5} fill={cor} /><circle r={18.5} fill="none" stroke={COR.tinta} strokeWidth={2.2} opacity={0.75} />
          {Array.from({length: raios}, (_, i) => { const g = (i / raios) * Math.PI * 2, r = 15.5 - 3 * sorte(i + 3); return <line key={i} x1={Math.cos(g) * 9} y1={Math.sin(g) * 9} x2={Math.cos(g) * r} y2={Math.sin(g) * r} stroke={COR.tinta} strokeWidth={1.5} opacity={0.42} />; })}
          <circle r={8.2} fill={COR.tinta} /><circle cx={5} cy={-5.4} r={2.7} fill={COR.osso} opacity={0.95} />
        </g>
        <path d={`M-50 0 C-27 ${-U + 9} 27 ${-U + 9} 50 0 L50 -50 L-50 -50 Z`} fill={COR.tinta} opacity={0.35 * a} />
      </g>
      <path d={`M-50 0 ${baixo.replace('C27', 'M50 0 C27')}`} fill="none" stroke={COR.osso} strokeWidth={entre(4.6, 2.8, a)} strokeLinecap="round" />
      <path d={cima} fill="none" stroke={COR.osso} strokeWidth={4.8} strokeLinecap="round" />
      <path d={`M-43 ${entre(-3, -9, a)} C-24 ${-U - 12} 24 ${-U - 12} 43 ${entre(-3, -9, a)}`} fill="none" stroke={COR.osso} strokeWidth={2} strokeLinecap="round" opacity={0.55 * a} />
      {[0.14, 0.32, 0.5, 0.68, 0.86].map((s, i) => { const [x, y] = bez(s, 21), k = sobe((1 - a) * 1.6 - 0.6) * (8.5 + 2.5 * Math.sin(s * Math.PI)), g = (s - 0.5) * 1.1; return <line key={i} x1={x} y1={y + 3} x2={x + Math.sin(g) * k} y2={y + 3 + Math.cos(g) * k} stroke={COR.osso} strokeWidth={3.2} strokeLinecap="round" opacity={k > 0.4 ? 1 : 0} />; })}
    </svg>
  );
};

/** abertura do olho no instante t, com piscada de vez em quando enquanto está aberto */
export function abertura(o: OlhoT, t: number) {
  let v = o.antes ? 1 : 0, ult = o.ini - 9, alvo = o.antes;
  for (const e of o.estados) { if (t < e.t) break; if (e.aberto !== alvo) { const d = e.aberto ? 0.75 : 0.95, x = (t - e.t) / d; const k = e.aberto ? sai3(x) : sobe(x) ; v = entre(alvo ? 1 : 0, e.aberto ? 1 : 0, k); ult = e.t; } else v = e.aberto ? 1 : 0; alvo = e.aberto; }
  if (v > 0.98 && t - ult > 1.5) { const c = 4.7 + 2 * sorte(o.ini), x = ((t - o.ini + c * 0.4) % c) / 0.24; if (x < 1) v *= 1 - 0.92 * Math.sin(Math.PI * x); }
  return {v, alvo, desde: t - ult};
}

export const Olhos: React.FC<{L: Linha; t: number}> = ({L, t}) => {
  const V = L.olhos.filter((o) => t >= o.ini && t < o.fim + 0.25); if (!V.length) return null;
  const forca = Math.max(...V.map((o) => sobe((t - o.ini) / 0.5) * (1 - sobe((t - o.fim + 0.05) / 0.3))));
  return <>
    <div style={{position: 'absolute', left: 0, top: 0, width: 900, height: 180 + 84 * V.length, opacity: 0.5 * forca, background: 'radial-gradient(ellipse at 0% 0%, rgba(0,0,0,.85), rgba(0,0,0,0) 68%)'}} />
    {V.map((o) => { const {v, alvo, desde} = abertura(o, t), D = DEUSA[o.deusa], k = sobe((t - o.ini) / 0.5) * (1 - sobe((t - o.fim + 0.05) / 0.3)), fala = sobe((desde - 0.35) / 0.35) * (1 - sobe((desde - 3.1) / 0.5)), larg = 118;
      return <div key={o.deusa + o.ini} style={{position: 'absolute', left: 84 + (1 - sobe((t - o.ini) / 0.6)) * -26, top: 62 + o.vaga * 92, display: 'flex', alignItems: 'center', gap: 22, opacity: k}}>
        <Olho a={v} cor={D.cor} larg={larg} t={t} id={o.deusa + Math.round(o.ini * 1000)} />
        <div style={{fontFamily: SEM, fontWeight: 600, fontSize: 44, letterSpacing: '0.09em', color: COR.osso, textShadow: SOMBRA, lineHeight: 1}}>{o.nome ?? D.nome}</div>
        <div style={{fontFamily: SEM, fontWeight: 500, fontSize: 38, letterSpacing: '0.04em', color: alvo ? D.cor : COR.cinza, textShadow: SOMBRA, lineHeight: 1, opacity: desde > 8 ? 0 : fala, transform: `translateX(${(1 - pr(fala)) * -14}px)`}}>{alvo ? 'ficou' : 'sumiu'}</div>
      </div>; })}
  </>;
};
