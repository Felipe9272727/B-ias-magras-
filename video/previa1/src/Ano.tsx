import React from 'react';
import {Linha} from './tipos';
import {COR, entre, pr, SEM, sobe, SOMBRA} from './tema';

/** O ano e a régua dos mil anos: dez riscos, e o ponteiro diz em que altura da história estamos. */
export const Anos: React.FC<{L: Linha; t: number}> = ({L, t}) => <>{L.anos.filter((a) => t >= a.ini && t < a.fim + 0.25).map((a) => {
  let v = a.passos[0].v, gira = 0; for (const p of a.passos.slice(1)) { const x = (t - p.t) / p.seg; if (x > 0) { const k = sobe(x); gira = Math.max(gira, x < 1 ? Math.sin(Math.PI * pr(x)) : 0); v = entre(v, p.v, k); } }
  const k = sobe((t - a.ini) / 0.5) * (1 - sobe((t - a.fim + 0.05) / 0.3)), n = Math.round(v), W = 330;
  const tras = a.passos.length > 1 && a.passos[a.passos.length - 1].v < a.passos[0].v;
  return <div key={a.ini} style={{opacity: k}}>
    <div style={{position: 'absolute', right: 0, top: 0, width: 860, height: 300, opacity: 0.5, background: 'radial-gradient(ellipse at 100% 0%, rgba(0,0,0,.85), rgba(0,0,0,0) 68%)'}} />
    <div style={{position: 'absolute', right: 88, top: 46, width: W + 120, textAlign: 'right', whiteSpace: 'nowrap', fontFamily: SEM, color: COR.osso, textShadow: SOMBRA, lineHeight: 1}}>
      {tras && gira > 0 ? <svg width={74} height={52} viewBox="0 0 74 52" style={{marginRight: 20, overflow: 'visible', opacity: Math.min(1, gira * 2)}}>{[0, 1].map((i) => <path key={i} d={`M${34 + i * 30} 6 L${10 + i * 30} 26 L${34 + i * 30} 46`} fill="none" stroke={COR.ouro} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={0.45 + 0.55 * Math.sin(t * 9 + i * 1.6) ** 2} />)}</svg> : null}
      <span style={{fontWeight: 500, fontSize: 40, letterSpacing: '0.1em', marginRight: 16, color: COR.osso}}>ANO</span>
      <span style={{fontWeight: 700, fontSize: 92, fontVariantNumeric: 'tabular-nums', letterSpacing: '0.005em'}}>{n}</span>
    </div>
    <svg width={W + 20} height={40} style={{position: 'absolute', right: 78, top: 142, overflow: 'visible', filter: 'drop-shadow(0 1px 2px rgba(0,0,0,.7))'}}>
      <line x1={10} x2={W + 10} y1={20} y2={20} stroke={COR.osso} strokeWidth={2} opacity={0.5} />
      <line x1={10} x2={10 + (W * v) / 1000} y1={20} y2={20} stroke={COR.ouro} strokeWidth={5} strokeLinecap="round" />
      {Array.from({length: 11}, (_, i) => <line key={i} x1={10 + (W * i) / 10} x2={10 + (W * i) / 10} y1={20 - (i % 5 ? 6 : 10)} y2={20 + (i % 5 ? 6 : 10)} stroke={i * 100 <= v + 1 ? COR.ouro : COR.osso} strokeWidth={i % 5 ? 2 : 3} opacity={i * 100 <= v + 1 ? 1 : 0.6} />)}
      <circle cx={10 + (W * v) / 1000} cy={20} r={8 + 3 * gira} fill={COR.osso} stroke={COR.tinta} strokeWidth={2.5} />
    </svg>
  </div>; })}</>;

export const Rascunho: React.FC<{L: Linha; t: number}> = ({L, t}) => L.rascunhos.some(([a, b]) => t >= a - 1e-6 && t < b - 1e-6) ? (
  <div style={{position: 'absolute', right: 88, bottom: 56, padding: '5px 13px 6px', border: `2px solid rgba(245,238,224,.62)`, borderRadius: 3, background: 'rgba(12,16,18,.42)', fontFamily: SEM, fontWeight: 600, fontSize: 25, letterSpacing: '0.17em', color: 'rgba(245,238,224,.88)', lineHeight: 1}}>RASCUNHO</div>) : null;
