import React from 'react';
import {Deusa, Linha, Plano, Sobre} from './tipos';
import {COR, DEUSA, entre, janela, mola, pr, sai3, SEM, SERIFA, sobe, SOMBRA} from './tema';
import {estadoMapa, noMapa, vistaMapa} from './Palco';
import {Olho} from './Olho';
import SEC from '../dados/seculos.json';

const cap: React.CSSProperties = {fontFamily: SEM, fontWeight: 600, letterSpacing: '0.1em', lineHeight: 1, textShadow: SOMBRA};
const ORDEM: Deusa[] = ['gpt', 'gemini', 'claude'];

/** BALANÇA: cada ponto de união é um peso inteiro; cada ponto de inteligência, meio peso (a conta do programa). Os pesos caem um a um e a haste responde como haste. */
export const Balanca: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const f = p.fonte, lados = [f.esq ?? {quem: 'gemini', uniao: 5, inteligencia: 2}, f.dir ?? {quem: 'claude', uniao: 1, inteligencia: 6}], t0 = f.pesos_ini ?? 0.7, U = 25, CX = 960, Y0 = 318, BR = 470;
  type W = {l: number; tipo: 'u' | 'i'; n: number; q: number; v: number}; const pesos: W[] = [[], []].flatMap((_, l) => { const s = lados[l], r: W[] = []; for (let n = 0; n < (s.uniao ?? 0); n++) r.push({l, tipo: 'u', n, q: 0, v: 1}); for (let n = 0; n < (s.inteligencia ?? 0); n++) r.push({l, tipo: 'i', n, q: 0, v: 0.5}); return r; });
  // caem primeiro as uniões dos dois lados, depois as inteligências
  const fila = [...pesos].sort((a, b) => (a.tipo === b.tipo ? a.n - b.n || a.l - b.l : a.tipo === 'u' ? -1 : 1)), nu = fila.filter((x) => x.tipo === 'u').length, pausa = f.pausa ?? 0.9; fila.forEach((x, i) => { x.q = t0 + i * (f.passo ?? 0.085) + (i >= nu ? pausa : 0); });
  const QUEDA = 0.34; let ang = 0; for (const x of fila) ang += (x.l ? 1 : -1) * x.v * mola(t - x.q - QUEDA, 0.62, 0.30); const g = Math.max(-15, Math.min(15, ang * (f.forca ?? 1.7))), rad = (g * Math.PI) / 180;
  const soma = (l: number) => fila.filter((x) => x.l === l && t > x.q + QUEDA).reduce((s, x) => s + x.v, 0), num = (v: number) => v.toLocaleString('pt-BR', {maximumFractionDigits: 1}), entrou = sobe(t / 0.6);
  return <div style={{position: 'absolute', inset: 0, opacity: entrou}}>
    {f.titulo ? <div style={{...cap, position: 'absolute', top: 92, left: 0, width: 1920, textAlign: 'center', fontSize: 52, letterSpacing: '0.12em', color: COR.osso}}>{f.titulo}</div> : null}
    <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', filter: 'drop-shadow(0 10px 18px rgba(0,0,0,.5))'}}>
      <defs><linearGradient id="lat" x1="0" x2="1"><stop offset="0" stopColor="#7C5A1F" /><stop offset=".38" stopColor="#F2D084" /><stop offset=".62" stopColor="#C9973D" /><stop offset="1" stopColor="#6E4E1A" /></linearGradient><linearGradient id="lat2" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#F4D790" /><stop offset=".5" stopColor="#C4923A" /><stop offset="1" stopColor="#7A571D" /></linearGradient></defs>
      <path d={`M${CX - 9} ${Y0} L${CX - 15} 888 H${CX + 15} L${CX + 9} ${Y0} Z`} fill="url(#lat)" /><path d={`M${CX - 190} 930 Q${CX - 170} 892 ${CX - 40} 886 H${CX + 40} Q${CX + 170} 892 ${CX + 190} 930 Z`} fill="url(#lat2)" />
      <g transform={`rotate(${g} ${CX} ${Y0})`}><path d={`M${CX - BR - 16} ${Y0 - 5} Q${CX} ${Y0 - 46} ${CX + BR + 16} ${Y0 - 5} L${CX + BR + 16} ${Y0 + 6} Q${CX} ${Y0 + 12} ${CX - BR - 16} ${Y0 + 6} Z`} fill="url(#lat2)" /><path d={`M${CX - 7} ${Y0 + 8} L${CX} ${Y0 + 150} L${CX + 7} ${Y0 + 8} Z`} fill={COR.osso} /></g>
      <circle cx={CX} cy={Y0 - 4} r={25} fill="url(#lat)" stroke="#5B4115" strokeWidth={3} /><path d={`M${CX - 62} ${Y0 + 160} A165 165 0 0 0 ${CX + 62} ${Y0 + 160}`} fill="none" stroke={COR.osso} strokeWidth={3} opacity={0.5} strokeDasharray="2 12" strokeLinecap="round" />
      {[0, 1].map((l) => { const s = l ? 1 : -1, px = CX + s * BR * Math.cos(rad), py = Y0 + s * BR * Math.sin(rad), by = py + 388, D = DEUSA[lados[l].quem as Deusa] ?? DEUSA.gpt, bal = 5 * Math.sin(t * 2.1 + l) * Math.exp(-Math.max(0, t - 3) * 0.5);
        return <g key={l} transform={`rotate(${bal * 0.25} ${px} ${py})`}>
          <path d={`M${px} ${py} L${px - 168} ${by} M${px} ${py} L${px + 168} ${by}`} stroke={COR.osso} strokeWidth={2.6} opacity={0.8} /><circle cx={px} cy={py} r={9} fill="#F2D084" />
          {fila.filter((x) => x.l === l).map((x) => { const c = pr((t - x.q) / QUEDA); if (t < x.q) return null; const qy = (1 - c * c) * -430, hh = x.tipo === 'u' ? U : U / 2, xx = x.tipo === 'u' ? px - 124 : px + 12, yy = by - 5 - (x.n + 1) * hh + qy; return <rect key={x.tipo + x.n} x={xx} y={yy + 1.5} width={112} height={hh - 3} rx={3} fill={x.tipo === 'u' ? D.cor : 'rgba(18,23,26,.85)'} stroke={x.tipo === 'u' ? '#12171A' : D.cor} strokeWidth={2.2} opacity={sobe((t - x.q) / 0.12)} />; })}
          <path d={`M${px - 190} ${by - 4} H${px + 190} Q${px + 150} ${by + 42} ${px} ${by + 44} Q${px - 150} ${by + 42} ${px - 190} ${by - 4} Z`} fill="url(#lat2)" />
          {([['uniao', 'UNIÃO', px - 74], ['inteligencia', 'INTELIGÊNCIA', px + 76]] as [string, string, number][]).map(([c, n, x]) => <g key={c}><text x={x} y={by + 96} textAnchor="middle" fontFamily={SEM} fontWeight={700} fontSize={52} fill={COR.osso}>{lados[l][c] ?? 0}</text><text x={x} y={by + 128} textAnchor="middle" fontFamily={SEM} fontWeight={600} fontSize={27} letterSpacing=".07em" fill={COR.osso}>{n}</text></g>)}
        </g>; })}
    </svg>
    {[0, 1].map((l) => { const D = DEUSA[lados[l].quem as Deusa] ?? DEUSA.gpt; return <div key={l} style={{position: 'absolute', top: 776, [l ? 'right' : 'left']: 84, textAlign: l ? 'right' : 'left'}}><div style={{...cap, fontSize: 44, color: D.cor}}>{lados[l].nome ?? D.plural}</div><div style={{fontFamily: SEM, fontWeight: 700, fontSize: 128, lineHeight: '122px', color: COR.osso, textShadow: SOMBRA, fontVariantNumeric: 'tabular-nums'}}>{num(soma(l))}</div></div>; })}
  </div>;
};

/** PAINEL: as quatro barras de cada povo no século, com a mudança desde o século anterior */
const ATR: [string, string][] = [['forca', 'FORÇA'], ['mente', 'INTELIGÊNCIA'], ['uniao', 'UNIÃO'], ['cria', 'FERTILIDADE']];
export const Painel: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const f = p.fonte, Q: Deusa[] = f.quem ? [].concat(f.quem) : ORDEM, s = SEC[f.seculo ?? 0] as any, a = f.de != null ? (SEC[f.de] as any) : null, W = Q.length === 1 ? 900 : Q.length === 2 ? 760 : 530, gap = Q.length === 3 ? 62 : 110, x0 = 960 - (Q.length * W + (Q.length - 1) * gap) / 2;
  return <div style={{position: 'absolute', inset: 0}}>{Q.map((q, n) => { const D = DEUSA[q], k = sai3((t - 0.15 - n * 0.16) / 0.7); return <div key={q} style={{position: 'absolute', left: x0 + n * (W + gap), top: 210 + (1 - k) * 50, width: W, opacity: k}}>
    <div style={{fontFamily: SERIFA, fontWeight: 600, fontSize: 84, lineHeight: 1, color: D.cor, textShadow: SOMBRA}}>{D.povo}</div><div style={{...cap, fontSize: 34, color: COR.osso, opacity: 0.85, marginTop: 12}}>{D.plural}</div>
    <div style={{height: 3, background: D.cor, marginTop: 24, width: `${100 * sobe((t - 0.4 - n * 0.16) / 0.9)}%`}} />
    {ATR.map(([c, rot], i) => { const v1 = s.atr[q][c], v0 = a ? a.atr[q][c] : 0, kk = a ? sobe((t - 1.3 - i * 0.18) / 0.8) : sai3((t - 0.6 - n * 0.16 - i * 0.12) / 0.9), v = entre(v0, v1, kk), muda = a && v1 !== v0, des = f.destaque && f.destaque !== c; return <div key={c} style={{marginTop: 34, opacity: des ? 0.34 : 1}}>
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}><span style={{...cap, fontSize: 38, letterSpacing: '0.06em', color: COR.osso}}>{rot}</span><span style={{fontFamily: SEM, fontWeight: 700, fontSize: 62, lineHeight: '50px', color: muda ? (v1 > v0 ? COR.ouro : COR.torto) : COR.osso, textShadow: SOMBRA}}>{Math.round(v)}</span></div>
      <svg width={W} height={26} style={{marginTop: 10}}>{Array.from({length: 10}, (_, j) => { const w = W / 10, c = pr(v - j); return <g key={j}><rect x={j * w} y={2} width={w - 7} height={20} rx={3} fill="rgba(245,238,224,.16)" /><rect x={j * w} y={2} width={Math.max(0, (w - 7) * c)} height={20} rx={3} fill={D.cor} /></g>; })}</svg></div>; })}
  </div>; })}</div>;
};

/** contagem por povo, com as casas mudando de dono; serve de placar por cima da cena ou de tela */
export const Placar: React.FC<{o: Sobre | Record<string, any>; t: number; dur?: number}> = ({o, t, dur}) => {
  const val = (x: any): Record<string, number> => (typeof x === 'number' ? SEC[x].regioes : x), fim = val(o.valores ?? o.seculo ?? 0), ini = o.de != null ? val(o.de) : null, kk = sobe((t - (o.muda ?? 1.3)) / 1.2), k = dur ? janela(t, dur, 0.4, 0.45) : 1;
  const ord = (v: Record<string, number>) => [...ORDEM].sort((a, b) => (v[b] ?? 0) - (v[a] ?? 0)), o1 = ord(fim), o0 = ini ? ord(ini) : o1, y0 = 560 - 200;
  return <div style={{position: 'absolute', inset: 0, opacity: k}}>{o.titulo ? <div style={{...cap, position: 'absolute', left: 0, width: 1920, textAlign: 'center', top: 190, fontSize: 46, color: COR.osso, letterSpacing: '0.16em'}}>{o.titulo}</div> : null}
    {ORDEM.map((q) => { const D = DEUSA[q], e = sai3((t - 0.15 - 0.12 * o0.indexOf(q)) / 0.6), y = y0 + 158 * entre(o0.indexOf(q), o1.indexOf(q), kk), v = entre(ini ? ini[q] ?? 0 : 0, fim[q] ?? 0, ini ? kk : sai3((t - 0.3) / 1.1)), lider = o1[0] === q; return <div key={q} style={{position: 'absolute', left: 250, top: y, width: 1420, height: 130, opacity: e, transform: `translateX(${(1 - e) * -40}px)`}}>
      <div style={{position: 'absolute', left: 0, top: 12, width: 330, textAlign: 'right'}}><div style={{...cap, fontSize: 50, letterSpacing: '0.05em', color: D.cor}}>{D.plural}</div><div style={{fontFamily: SERIFA, fontStyle: 'italic', fontWeight: 500, fontSize: 36, color: COR.osso, opacity: 0.85, textShadow: SOMBRA}}>{D.povo}</div></div>
      <svg width={860} height={110} style={{position: 'absolute', left: 370, top: 6, overflow: 'visible'}}>{Array.from({length: 35}, (_, i) => { const c = pr(v - i); return <rect key={i} x={i * 24.2} y={18} width={18} height={62} rx={3} fill={c > 0 ? D.cor : 'rgba(245,238,224,.13)'} opacity={c > 0 ? 0.35 + 0.65 * c : 1} />; })}</svg>
      <div style={{position: 'absolute', left: 1240, top: -8, fontFamily: SEM, fontWeight: 700, fontSize: 128, lineHeight: '124px', color: COR.osso, opacity: lider ? 1 : 0.9, textShadow: SOMBRA, fontVariantNumeric: 'tabular-nums'}}>{Math.round(v)}</div></div>; })}
    {fim.livres || ini?.livres ? <div style={{...cap, position: 'absolute', left: 620, top: y0 + 158 * 3 + 20, fontSize: 40, letterSpacing: '0.06em', color: COR.osso, opacity: sobe((t - 0.8) / 0.5) * 0.9}}>{`${Math.round(entre(ini?.livres ?? fim.livres ?? 0, fim.livres ?? 0, ini ? kk : 1))} REGIÕES AINDA LIVRES`}</div> : null}</div>;
};

/** o que fica por cima do mapa: contagem viva e alfinetes */
export const SobreMapa: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const f = p.fonte, s = estadoMapa(p, t), v = vistaMapa(p, t), n = [0, 0, 0, 0], tl = t - p.ini; for (let i = 0; i < 35; i++) n[s.prog[i] > 0.45 ? s.para[i] : s.de[i]]++;
  return <div style={{position: 'absolute', inset: 0}}>
    {(f.marcas ?? []).map((m: any, i: number) => { const [l, c] = Array.isArray(m.reg) ? m.reg : [Math.floor(m.reg / 7), m.reg % 7], [x, y] = noMapa(v, c + 0.5, l + 0.5, 0.2), k = sai3((tl - (m.ini ?? 1) ) / 0.6); return k <= 0 ? null : <div key={i} style={{position: 'absolute', left: x, top: y, opacity: k}}><svg width={10} height={120} style={{position: 'absolute', left: -5, top: -118, overflow: 'visible'}}><line x1={5} x2={5} y1={118} y2={118 - 92 * k} stroke={COR.osso} strokeWidth={3} /><circle cx={5} cy={118} r={8} fill={COR.ouro} stroke={COR.tinta} strokeWidth={2.5} /></svg><div style={{...cap, position: 'absolute', whiteSpace: 'nowrap', left: 0, top: -150, transform: `translate(-50%, ${(1 - k) * 20}px)`, fontSize: 40, color: COR.osso, letterSpacing: '0.07em'}}>{m.texto}</div></div>; })}
    {f.contagem === false ? null : <><div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 300, background: 'linear-gradient(0deg, rgba(5,9,11,.80), rgba(5,9,11,0))'}} />
      <div style={{position: 'absolute', left: 96, bottom: 62, display: 'flex', gap: 72, alignItems: 'flex-end'}}>{ORDEM.map((q, i) => { const D = DEUSA[q], k = sai3((tl - 0.5 - i * 0.14) / 0.6); return <div key={q} style={{opacity: k, transform: `translateY(${(1 - k) * 24}px)`, display: 'flex', alignItems: 'center', gap: 18}}><div style={{fontFamily: SEM, fontWeight: 700, fontSize: 112, lineHeight: '92px', color: COR.osso, textShadow: SOMBRA, fontVariantNumeric: 'tabular-nums', minWidth: 54, textAlign: 'right'}}>{n[i + 1]}</div><div><div style={{width: 58, height: 9, borderRadius: 2, background: D.cor, marginBottom: 12}} /><div style={{...cap, fontSize: 35, letterSpacing: '0.06em', color: COR.osso}}>{D.plural}</div></div></div>; })}
        {n[0] ? <div style={{opacity: sai3((tl - 0.95) / 0.6) * 0.82, ...cap, fontSize: 35, letterSpacing: '0.06em', color: COR.osso, paddingBottom: 9}}>{n[0]} LIVRES</div> : null}</div></>}
  </div>;
};

/** DEUSAS: os olhos grandes, um por deusa. olhos: [{deusa, abre, fecha, rotulo, nome_ini}] em segundos do plano */
export const Deusas: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const O: any[] = p.fonte.olhos ?? ORDEM.map((d, i) => ({deusa: d, abre: 0.6 + i * 0.8})), n = O.length, larg = n === 1 ? 720 : n === 2 ? 560 : 440, gap = n === 1 ? 0 : 130, x0 = 960 - (n * larg + (n - 1) * gap) / 2;
  return <div style={{position: 'absolute', inset: 0}}>{O.map((o, i) => { const D = DEUSA[o.deusa as Deusa], ab = o.abre == null ? 1 : sai3((t - o.abre) / 0.95), fe = o.fecha == null ? 0 : sobe((t - o.fecha) / 0.85), x = ((t + i * 1.7) % 5.3) / 0.24, pisca = x < 1 && ab > 0.98 && fe < 0.02 ? 1 - 0.92 * Math.sin(Math.PI * x) : 1, a = ab * (1 - fe) * pisca, na = sobe((t - (o.nome_ini ?? (o.abre ?? 0) + 0.15)) / 0.5), rot = o.rotulo ? sobe((t - (o.rotulo_ini ?? (o.fecha ?? o.abre ?? 0) + 0.3)) / 0.4) : 0, ap = sobe(t / 0.5), fim = 1 - 0.55 * fe, sobeY = 26 * (1 - sai3((t - (o.abre ?? 0) + 0.3) / 1.2));
    return <div key={i} style={{position: 'absolute', left: x0 + i * (larg + gap), top: n === 1 ? 250 : 330, width: larg, textAlign: 'center', opacity: ap, transform: `translateY(${sobeY}px) scale(${1 + 0.018 * sobe(t / Math.max(1, p.fim - p.ini))})`}}>
      <div style={{opacity: 0.55 + 0.45 * Math.max(ab, 0) * fim, filter: `drop-shadow(0 0 ${46 * a}px rgba(${D.rgb.map((v) => Math.round(v * 255)).join()},${0.42 * a}))`}}><Olho a={a} cor={D.cor} larg={larg} t={t + i * 3} id={`g${p.id}${i}`} olhar={(o.olhar ?? 0) + 5 * Math.sin(t * 0.7 + i)} /></div>
      <div style={{fontFamily: SEM, fontWeight: 600, fontSize: n === 1 ? 104 : 74, letterSpacing: '0.12em', lineHeight: 1, marginTop: n === 1 ? 8 : 4, color: COR.osso, textShadow: SOMBRA, opacity: na * fim}}>{D.nome}</div>
      {o.rotulo ? <div style={{fontFamily: SERIFA, fontStyle: 'italic', fontWeight: 500, fontSize: 54, lineHeight: 1, marginTop: 22, color: o.fecha != null ? COR.cinza : D.cor, textShadow: SOMBRA, opacity: rot}}>{o.rotulo}</div> : null}
    </div>; })}</div>;
};
