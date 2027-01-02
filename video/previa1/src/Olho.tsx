import React from 'react';
import {Deusa, Linha, OlhoT, Sobre} from './tipos';
import {COR, DEUSA, entre, janela, pr, SEM, sobe, sai3, SOMBRA, sorte} from './tema';

/** ponto e inclinação da pálpebra (curva de -50 a 50 com puxada cy) */
const bez = (s: number, cy: number): [number, number] => { const u = 1 - s; return [u * u * u * -50 + 3 * u * u * s * -27 + 3 * u * s * s * 27 + s * s * s * 50, 3 * u * s * cy]; };
/** traço de pincel: grosso no meio e fino nas pontas */
const traco = (cy: number, fora: number, dentro: number) => `M-50.6 0 C-27 ${cy - fora} 27 ${cy - fora} 50.6 0 C27 ${cy + dentro} -27 ${cy + dentro} -50.6 0 Z`;
/** O olho da deusa. a = 1 aberto, 0 fechado. As pálpebras são as mesmas curvas o tempo todo: nada troca de desenho, só se move. */
export const Olho: React.FC<{a: number; cor: string; larg: number; t?: number; id: string; olhar?: number}> = ({a, cor, larg, t = 0, id, olhar}) => {
  const U = entre(20, -40, a), B = entre(20, 27, a), dentro = `M-50 0 C-27 ${U} 27 ${U} 50 0 C27 ${B} -27 ${B} -50 0 Z`, ox = (olhar ?? 5.5 * Math.sin(t * 0.55) * Math.sin(t * 0.23 + 1)) * a, n = larg > 260 ? 72 : 34, fecha = sobe((1 - a) * 1.7 - 0.7), g = larg > 260 ? 1 : 1.25;
  return (
    <svg width={larg} height={larg * 0.72} viewBox="-60 -43 120 86.4" style={{overflow: 'visible', filter: 'drop-shadow(0 1px 2px rgba(0,0,0,.6)) drop-shadow(0 0 12px rgba(0,0,0,.45))'}}>
      <defs>
        <clipPath id={`am${id}`}><path d={dentro} /></clipPath>
        <radialGradient id={`ir${id}`} cx="50%" cy="50%" r="50%"><stop offset="0.36" stopColor={cor} stopOpacity={1} /><stop offset="0.55" stopColor={cor} /><stop offset="0.80" stopColor={cor} /><stop offset="1" stopColor="#0B0F11" /></radialGradient>
        <radialGradient id={`es${id}`} cx="50%" cy="50%" r="62%"><stop offset="0" stopColor={cor} stopOpacity={0.34} /><stop offset="0.5" stopColor="#F5EEE0" stopOpacity={0.15} /><stop offset="1" stopColor="#F5EEE0" stopOpacity={0.03} /></radialGradient>
      </defs>
      <path d={dentro} fill="rgba(9,13,15,.86)" />
      <g clipPath={`url(#am${id})`}>
        <rect x={-50} y={-42} width={100} height={84} fill={`url(#es${id})`} />
        <g transform={`translate(${ox} ${entre(9, -0.5, a)})`}>
          <circle r={19.4} fill={`url(#ir${id})`} />
          {Array.from({length: n}, (_, i) => { const ang = ((i + 0.7 * sorte(i + 9)) / n) * Math.PI * 2, r0 = 8 + 1.6 * sorte(i), r1 = 11.5 + 6.5 * sorte(i * 3 + 1), claro = i % 3 === 0; return <line key={i} x1={Math.cos(ang) * r0} y1={Math.sin(ang) * r0} x2={Math.cos(ang) * r1} y2={Math.sin(ang) * r1} stroke={claro ? '#FFF7E6' : '#0B0F11'} strokeWidth={claro ? 0.55 * g : 0.8 * g} opacity={claro ? 0.5 : 0.42} strokeLinecap="round" />; })}
          <circle r={19.4} fill="none" stroke="#0B0F11" strokeWidth={1.6} opacity={0.8} /><circle r={8.1} fill="#07090A" /><circle r={10.6} fill="none" stroke="#FFF7E6" strokeWidth={0.5} opacity={0.35} strokeDasharray="1.5 1.1" />
          <ellipse cx={5.2} cy={-6} rx={2.9} ry={2.2} fill={COR.osso} opacity={0.95} transform="rotate(-28 5.2 -6)" /><ellipse cx={-5} cy={6.2} rx={3.4} ry={1.1} fill={COR.osso} opacity={0.16} transform="rotate(-30 -5 6.2)" />
        </g>
        <path d={`M-50 0 C-27 ${U + 12} 27 ${U + 12} 50 0 L52 -46 L-52 -46 Z`} fill="#07090A" opacity={0.5 * a} />
      </g>
      <path d={traco(B, 1.0, 2.4)} fill={COR.osso} opacity={0.92} />
      <path d={traco(U, 4.4 * g, 2.9 * g)} fill={COR.osso} />
      <path d={`M-45 ${entre(-1, -7, a)} C-26 ${U - 14.5} 26 ${U - 14.5} 45 ${entre(-1, -7, a)} C26 ${U - 12.6} -26 ${U - 12.6} -45 ${entre(-1, -7, a)} Z`} fill={COR.osso} opacity={0.5 * a * a} />
      {[0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.88].map((s, i) => { const [x, y] = bez(s, 21), c = fecha * (5.6 + 3.4 * Math.sin(s * Math.PI)), ang = (s - 0.5) * 1.25, w = 1.35 * g, px = Math.cos(ang) * w, py = -Math.sin(ang) * w; return c < 0.4 ? null : <path key={i} d={`M${x - px} ${y + 1.5 - py} Q${x + Math.sin(ang) * c * 0.5} ${y + c * 0.62} ${x + Math.sin(ang) * c * 1.15} ${y + 2 + Math.cos(ang) * c} Q${x + px + Math.sin(ang) * c * 0.4} ${y + c * 0.5} ${x + px} ${y + 1.5 + py} Z`} fill={COR.osso} />; })}
    </svg>
  );
};

/** abertura do olho no instante t, com piscada de vez em quando enquanto está aberto */
export function abertura(o: OlhoT, t: number) {
  let v = o.antes ? 1 : 0, ult = o.ini - 9, alvo = o.antes;
  for (const e of o.estados) { if (t < e.t) break; if (e.aberto !== alvo) { const d = e.aberto ? 0.75 : 0.95, x = (t - e.t) / d; v = entre(alvo ? 1 : 0, e.aberto ? 1 : 0, e.aberto ? sai3(x) : sobe(x)); ult = e.t; } else v = e.aberto ? 1 : 0; alvo = e.aberto; }
  if (v > 0.98 && t - ult > 1.5) { const c = 4.7 + 2 * sorte(o.ini), x = ((t - o.ini + c * 0.4) % c) / 0.24; if (x < 1) v *= 1 - 0.92 * Math.sin(Math.PI * x); }
  return {v, alvo, desde: t - ult};
}

const corDe = (d: string) => DEUSA[d as Deusa]?.cor ?? COR.osso;
export const Olhos: React.FC<{L: Linha; t: number}> = ({L, t}) => {
  const V = L.olhos.filter((o) => t >= o.ini && t < o.fim + 0.25); if (!V.length) return null; const desce = (L.cantos ?? []).some((c) => V.some((o) => o.ini < c.fim && o.fim > c.ini)) ? 132 : 0;
  const forca = Math.max(...V.map((o) => sobe((t - o.ini) / 0.5) * (1 - sobe((t - o.fim + 0.05) / 0.3))));
  return <>
    <div style={{position: 'absolute', left: 0, top: 0, width: 1240, height: 230 + desce + 124 * V.length, opacity: 0.3 * forca, background: 'radial-gradient(ellipse at 0% 0%, rgba(0,0,0,.85), rgba(0,0,0,0) 68%)'}} />
    {V.map((o) => { const {v, alvo, desde} = abertura(o, t), cor = corDe(o.deusa), k = sobe((t - o.ini) / 0.5) * (1 - sobe((t - o.fim + 0.05) / 0.3)), fala = sobe((desde - 0.35) / 0.35) * (1 - sobe((desde - 3.1) / 0.5));
      return <div key={o.deusa + o.ini} style={{position: 'absolute', left: 84 + (1 - sobe((t - o.ini) / 0.6)) * -26, top: 44 + desce + o.vaga * 124, display: 'flex', alignItems: 'center', gap: 22, opacity: k}}>
        <div style={{position: 'absolute', left: -190, top: -132, width: 610 + (o.nome ?? DEUSA[o.deusa]?.nome ?? '').length * 44 + (alvo ? 0 : 190 * fala), height: 380, background: 'radial-gradient(ellipse closest-side, rgba(4,7,9,.50) 0%, rgba(4,7,9,.40) 38%, rgba(4,7,9,.16) 70%, rgba(4,7,9,0) 100%)'}} />
        <div style={{position: 'relative', display: 'flex'}}><Olho a={v} cor={cor} larg={160} t={t} id={o.deusa + Math.round(o.ini * 1000)} /></div>
        <div style={{position: 'relative', fontFamily: SEM, fontWeight: 600, fontSize: 82, letterSpacing: '0.07em', color: COR.osso, textShadow: SOMBRA, lineHeight: 1}}>{o.nome ?? DEUSA[o.deusa]?.nome ?? ''}</div>
        <div style={{position: 'relative', fontFamily: SEM, fontWeight: 600, fontSize: 72, letterSpacing: '0.03em', color: alvo ? cor : COR.cinza, textShadow: SOMBRA, lineHeight: 1, opacity: desde > 8 ? 0 : fala, transform: `translateX(${(1 - pr(fala)) * -14}px)`}}>{alvo ? 'ficou' : 'sumiu'}</div>
      </div>; })}
  </>;
};

/** OLHO GRANDE: ocupa a tela por cima da cena. Com deusa "neutra" é o olho de quem assiste. estados: [{t, aberto}] em segundos do próprio olho */
export const OlhoGrande: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const k = janela(t, o.dur, 0.55, 0.6), {v, alvo, desde} = abertura({...o, ini: 0, antes: o.antes} as any, t), D = DEUSA[o.deusa as Deusa], cor = D?.cor ?? COR.ouro, L = 940, rot = o.rotulos === false || !D ? 0 : sobe((desde - 0.45) / 0.45);
  return <div style={{position: 'absolute', inset: 0, opacity: k}}>
    <div style={{position: 'absolute', left: 960 - L / 2, top: D ? 96 : 200, transform: `scale(${1 + 0.035 * (t / Math.max(1, o.dur))})`, transformOrigin: '50% 50%'}}><Olho a={v} cor={cor} larg={L} t={t} id={'og' + o.plano + Math.round(o.t * 100)} olhar={4.5 * Math.sin(t * 0.8)} /></div>
    {D ? <div style={{position: 'absolute', left: 0, width: 1920, top: 818, textAlign: 'center', fontFamily: SEM, fontWeight: 600, fontSize: 104, letterSpacing: '0.13em', lineHeight: 1, color: COR.osso, textShadow: SOMBRA, opacity: sobe((t - 0.35) / 0.5)}}>{D.nome}</div> : null}
    {D ? <div style={{position: 'absolute', left: 0, width: 1920, top: 936, textAlign: 'center', fontFamily: "'Spectral', Georgia, serif", fontStyle: 'italic', fontWeight: 600, fontSize: 72, lineHeight: 1, color: alvo ? cor : COR.cinza, textShadow: SOMBRA, opacity: rot}}>{alvo ? 'ficou' : 'sumiu'}</div> : null}
  </div>;
};
