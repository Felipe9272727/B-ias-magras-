import React, {useMemo} from 'react';
import {Deusa, Plano} from './tipos';
import {COR, DEUSA, entre, pr, sai3, SEM, SERIFA, sobe, SOMBRA} from './tema';
import SIL from './silhuetas.json';

// Os três povos pela silhueta (contorno tirado das nossas imagens) com a marca dourada no lugar certo: espiral na pinça, faixa no peito, anel no olho.
export type Esp = 'caranguejo' | 'pinguim' | 'polvo';
export const DE: Record<string, Deusa> = {caranguejo: 'gpt', pinguim: 'gemini', polvo: 'claude', gpt: 'gpt', gemini: 'gemini', claude: 'claude'};
export const BICHO: Record<Deusa, Esp> = {gpt: 'caranguejo', gemini: 'pinguim', claude: 'polvo'};
const cap: React.CSSProperties = {fontFamily: SEM, fontWeight: 600, letterSpacing: '0.1em', lineHeight: 1, textShadow: SOMBRA};

/** silhueta na caixa larg x alt (encosta embaixo e no centro). k: aparece de baixo para cima; marca: a pintura dourada se desenhando */
export const Bicho: React.FC<{bicho: Esp; larg: number; alt: number; k?: number; marca?: number; cor?: string; op?: number; vira?: boolean; id: string}> = ({bicho, larg, alt, k = 1, marca = 0, cor = COR.osso, op = 1, vira, id}) => {
  const S = (SIL as any)[bicho], e = Math.min(larg / S.w, alt / S.h), w = S.w * e, h = S.h * e;
  const esp = useMemo(() => Array.from({length: 90}, (_, i) => { const a = (i / 89) * Math.PI * 2 * 2.3, r = 0.5 + 4.1 * (i / 89); return `${(67.2 + r * Math.cos(a - 1)).toFixed(2)},${(22.6 + r * Math.sin(a - 1) * 0.94).toFixed(2)}`; }).join(' '), []);
  const tr = {fill: 'none', stroke: COR.ouro, strokeLinecap: 'round' as const, pathLength: 1, strokeDasharray: '1 1.2', strokeDashoffset: 1 - marca};
  return <svg width={w} height={h} viewBox={`0 0 ${S.w} ${S.h}`} style={{overflow: 'visible', opacity: op, transform: vira ? 'scaleX(-1)' : undefined, filter: 'drop-shadow(0 3px 8px rgba(0,0,0,.55))'}}>
    <defs><clipPath id={`cb${id}`}><path d={S.d} clipRule="evenodd" /></clipPath><linearGradient id={`gb${id}`} x1="0" x2="0" y1="1" y2="0"><stop offset={Math.max(0, k * 1.25 - 0.25)} stopColor="#fff" /><stop offset={Math.min(1, k * 1.25)} stopColor="#fff" stopOpacity={k >= 1 ? 1 : 0} /></linearGradient><mask id={`mb${id}`} maskUnits="userSpaceOnUse" x={-5} y={-5} width={S.w + 10} height={S.h + 10}><rect x={-5} y={-5} width={S.w + 10} height={S.h + 10} fill={`url(#gb${id})`} /></mask></defs>
    <g mask={k < 1 ? `url(#mb${id})` : undefined}><path d={S.d} fillRule="evenodd" fill={cor} /></g>
    {marca <= 0 ? null : bicho === 'caranguejo' ? <><circle cx={67.2} cy={22.6} r={6} fill={cor} /><polyline points={esp} strokeWidth={1.35} {...tr} /></> : bicho === 'pinguim' ? <g clipPath={`url(#cb${id})`}><path d="M10 27.6 C21 26, 32 31, 37.4 42.5 C39.4 47, 40.6 51, 41.4 56" strokeWidth={5.4} {...tr} strokeLinecap="butt" /></g> : <circle cx={49.4} cy={8.4} r={4.3} strokeWidth={1.5} transform="rotate(-90 49.4 8.4)" {...tr} />}
  </svg>;
};

const Casas: React.FC<{v: number; n?: number; w: number; h: number; cor: string}> = ({v, n = 10, w, h, cor}) => <svg width={w} height={h} style={{display: 'block', overflow: 'visible', filter: 'drop-shadow(0 2px 4px rgba(0,0,0,.45))'}}>{Array.from({length: n}, (_, i) => { const p = w / n, g = p * 0.13, c = pr(v - i); return <g key={i}><rect x={i * p} y={0} width={p - g} height={h} rx={4} fill="rgba(245,238,224,.15)" stroke="rgba(245,238,224,.28)" strokeWidth={1.5} />{c > 0 ? <rect x={i * p} y={0} width={(p - g) * c} height={h} rx={4} fill={cor} /> : null}</g>; })}</svg>;
const num: React.CSSProperties = {fontFamily: SEM, fontWeight: 700, color: COR.osso, textShadow: SOMBRA, fontVariantNumeric: 'tabular-nums'};

/** PAINEL DE BARRAS: uma barra de zero a dez por povo, que acende quando o narrador diz. barras: [{bicho, rotulo, valor, de, ini}] */
export const Barras: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const B: any[] = p.fonte.barras, n = B.length;
  if (n === 1) { const b = B[0], D = DEUSA[DE[b.bicho]], t0 = b.ini ?? 0.5, v = Math.min(b.valor, Math.max(b.de ?? 0, (b.de ?? 0) + (t - t0) / 0.13)), k = sai3(t / 0.8), cheio = b.valor >= 10 ? sobe((t - t0 - (b.valor - (b.de ?? 0)) * 0.13 - 0.1) / 0.5) : 0;
    return <div style={{position: 'absolute', inset: 0}}>
      <div style={{position: 'absolute', left: 190, bottom: 210, width: 420, height: 640, display: 'flex', alignItems: 'flex-end', justifyContent: 'center', transform: `translateY(${(1 - k) * 40}px)`}}><Bicho bicho={b.bicho} larg={420} alt={620} k={sobe(t / 1.1)} marca={sobe((t - 0.7) / 1.0)} id={p.id + 'b'} /></div>
      <div style={{position: 'absolute', left: 700, top: 300, width: 1040, opacity: k}}>
        <div style={{...cap, fontSize: 58, letterSpacing: '0.14em', color: D.cor}}>{b.rotulo}</div>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 26, marginTop: 6}}><div style={{...num, fontSize: 330, lineHeight: '300px', color: cheio > 0 ? COR.ouro : COR.osso}}>{Math.floor(v + 1e-6)}</div><div style={{...cap, fontSize: 84, letterSpacing: '0.05em', color: COR.osso, opacity: 0.85}}>DE 10</div></div>
        <div style={{marginTop: 46, transform: `scale(${1 + 0.02 * Math.sin(Math.PI * cheio)})`, transformOrigin: '0 50%'}}><Casas v={v} w={1000} h={64} cor={D.cor} /></div>
      </div></div>; }
  const W = 480, gap = 80, x0 = 960 - (n * W + (n - 1) * gap) / 2;
  return <div style={{position: 'absolute', inset: 0}}>{B.map((b, i) => { const D = DEUSA[DE[b.bicho]], t0 = b.ini ?? 0.5 + i * 0.5, a = sobe((t - t0) / 0.45), v = entre(0, b.valor, sai3((t - t0 - 0.1) / 0.9)), e = sai3((t - 0.08 * i) / 0.7); return <div key={b.bicho} style={{position: 'absolute', left: x0 + i * (W + gap), top: 190 + (1 - e) * 30, width: W, opacity: e}}>
    <div style={{height: 330, display: 'flex', alignItems: 'flex-end', justifyContent: 'center', opacity: entre(0.26, 1, a)}}><Bicho bicho={b.bicho} larg={b.bicho === 'pinguim' ? 230 : 430} alt={320} marca={a >= 1 ? sobe((t - t0 - 0.45) / 0.9) : 0} id={p.id + i} /></div>
    <div style={{height: 3, background: D.cor, marginTop: 34, width: '100%', transform: `scaleX(${entre(0.12, 1, a)})`, transformOrigin: '0 0', opacity: entre(0.3, 1, a)}} />
    <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginTop: 24, height: 130}}><div style={{opacity: entre(0.25, 1, a)}}><div style={{...cap, fontSize: 34, color: COR.osso, opacity: 0.85}}>{D.plural}</div><div style={{...cap, fontSize: 56, letterSpacing: '0.05em', color: D.cor, marginTop: 14}}>{b.rotulo}</div></div><div style={{...num, fontSize: 168, lineHeight: '138px', opacity: a}}>{Math.round(v)}</div></div>
    <div style={{marginTop: 24, opacity: entre(0.5, 1, a)}}><Casas v={v} w={W} h={44} cor={D.cor} /></div>
  </div>; })}</div>;
};

/** os nomes que as deusas deram: nomes: [{bicho, nome, ini}] */
export const Nomes: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const B: any[] = p.fonte.nomes, W = 560, x0 = 960 - (B.length * W) / 2;
  return <div style={{position: 'absolute', inset: 0}}>{B.map((b, i) => { const D = DEUSA[DE[b.bicho]], t0 = b.ini ?? 0.5 + i * 0.7, a = sobe((t - t0) / 0.5), s = sai3((t - t0) / 0.8), e = sai3((t - 0.08 * i) / 0.7); return <div key={b.bicho} style={{position: 'absolute', left: x0 + i * W, top: 230 + (1 - e) * 30, width: W, textAlign: 'center', opacity: e}}>
    <div style={{height: 320, display: 'flex', alignItems: 'flex-end', justifyContent: 'center', opacity: entre(0.28, 1, a)}}><Bicho bicho={b.bicho} larg={b.bicho === 'pinguim' ? 220 : 400} alt={310} marca={sobe((t - t0 - 0.3) / 1)} id={p.id + 'n' + i} /></div>
    <div style={{overflow: 'hidden', height: 166, marginTop: 34}}><div style={{fontFamily: SERIFA, fontWeight: 600, fontSize: 136, lineHeight: '160px', color: D.cor, textShadow: SOMBRA, transform: `translateY(${(1 - s) * 165}px)`}}>{b.nome}</div></div>
    <div style={{...cap, fontSize: 36, color: COR.osso, opacity: 0.9 * sobe((t - t0 - 0.5) / 0.5), marginTop: 16}}>{D.plural} {b.bicho === 'pinguim' ? 'DO' : 'DO'} {D.nome}</div>
  </div>; })}</div>;
};

/** CURVA: um valor do povo, século por século. valores, anos, marca: {ano, texto, ini}, quem, ini, seg */
export const Curva: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const f = p.fonte, V: number[] = f.valores, A: number[] = f.anos, D = DEUSA[DE[f.quem ?? 'pinguim']], X0 = 330, X1 = 1560, Y0 = 850, Y1 = 330, t0 = f.ini ?? 0.5, S = f.seg ?? 4.5, k = pr((t - t0) / S) * (V.length - 1), x = (i: number) => entre(X0, X1, i / (V.length - 1)), y = (v: number) => entre(Y0, Y1, v / 10);
  const i0 = Math.min(V.length - 1, Math.floor(k)), fr = k - i0, px = x(k), py = i0 >= V.length - 1 ? y(V[V.length - 1]) : entre(y(V[i0]), y(V[i0 + 1]), fr), pts = V.slice(0, i0 + 1).map((v, i) => `${x(i)},${y(v)}`).concat(`${px},${py}`), e = sobe(t / 0.6), m = f.marca, mi = m ? A.indexOf(m.ano) : -1, mk = m ? sai3((t - (m.ini ?? t0 + (S * mi) / (V.length - 1) + 0.2)) / 0.6) : 0;
  return <div style={{position: 'absolute', inset: 0, opacity: e}}>
    <div style={{...cap, position: 'absolute', left: 300, top: 176, fontSize: 64, letterSpacing: '0.10em', color: D.cor}}>{f.titulo}</div>
    <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      {[0, 5, 10].map((v) => <g key={v}><line x1={X0 - 30} x2={X1 + 40} y1={y(v)} y2={y(v)} stroke={COR.osso} strokeWidth={v ? 1.6 : 3} opacity={v ? 0.28 : 0.6} strokeDasharray={v ? '3 12' : undefined} /><text x={X0 - 56} y={y(v) + 15} textAnchor="end" fontFamily={SEM} fontWeight={600} fontSize={42} fill={COR.osso} opacity={0.8}>{v}</text></g>)}
      {A.map((a, i) => <text key={a} x={x(i)} y={Y0 + 62} textAnchor="middle" fontFamily={SEM} fontWeight={600} fontSize={38} fill={COR.osso} opacity={k >= i - 0.02 ? 0.95 : 0.35}>{a}</text>)}
      <text x={X0 - 56} y={Y0 + 62} textAnchor="end" fontFamily={SEM} fontWeight={600} fontSize={34} letterSpacing=".08em" fill={COR.osso} opacity={0.7}>ANO</text>
      <polygon points={`${X0},${Y0} ${pts.join(' ')} ${px},${Y0}`} fill={D.cor} opacity={0.16} /><polyline points={pts.join(' ')} fill="none" stroke={D.cor} strokeWidth={9} strokeLinejoin="round" strokeLinecap="round" style={{filter: 'drop-shadow(0 4px 8px rgba(0,0,0,.5))'}} />
      {V.map((v, i) => { const a = sai3((t - t0 - (S * i) / (V.length - 1)) / 0.35), des = i === mi && mk > 0; return a <= 0 ? null : <g key={i} opacity={a}><circle cx={x(i)} cy={y(v)} r={des ? 16 : 11} fill={des ? COR.torto : D.cor} stroke={COR.tinta} strokeWidth={3} /><text x={x(i)} y={y(v) - 34} textAnchor="middle" fontFamily={SEM} fontWeight={700} fontSize={62} fill={des ? COR.torto : COR.osso} style={{textShadow: SOMBRA}}>{v}</text></g>; })}
      {m && mk > 0 ? <g opacity={mk}><line x1={x(mi)} x2={x(mi)} y1={y(V[mi]) + 30} y2={y(V[mi]) + 30 + 92 * mk} stroke={COR.torto} strokeWidth={4} /><text x={x(mi)} y={y(V[mi]) + 176} textAnchor="middle" fontFamily={SERIFA} fontStyle="italic" fontWeight={500} fontSize={56} fill={COR.torto} style={{textShadow: SOMBRA}}>{m.texto}</text></g> : null}
    </svg>
    <div style={{position: 'absolute', left: px + 34, top: py - 190, opacity: sobe((t - t0) / 0.5)}}><Bicho bicho={BICHO[DE[f.quem ?? 'pinguim']]} larg={160} alt={170} marca={1} id={p.id + 'c'} vira /></div>
  </div>;
};

/** PLACAR FINAL: linhas: [{bicho, valor, ini}] na ordem da fala; o primeiro fica maior */
export const Final: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const B: any[] = p.fonte.linhas; let y = 170;
  return <div style={{position: 'absolute', inset: 0}}>{B.map((b, i) => { const D = DEUSA[DE[b.bicho]], g = i === 0, h = g ? 330 : 212, top = y, t0 = b.ini ?? 0.4 + i * 0.9, a = sai3((t - t0) / 0.7), v = entre(0, b.valor, sai3((t - t0 - 0.1) / 1.0)); y += h + 24;
    return <div key={b.bicho} style={{position: 'absolute', left: 170, top, width: 1580, height: h, opacity: a, transform: `translateX(${(1 - a) * -46}px)`}}>
      <div style={{position: 'absolute', left: 0, bottom: 24, width: 340, height: h - 30, display: 'flex', alignItems: 'flex-end', justifyContent: 'center'}}><Bicho bicho={b.bicho} larg={g ? 330 : 270} alt={h - 30} marca={sobe((t - t0 - 0.5) / 1)} id={p.id + 'f' + i} /></div>
      <div style={{position: 'absolute', left: 400, bottom: 24, width: 900}}><div style={{fontFamily: SEM, fontWeight: 700, fontSize: g ? 118 : 76, letterSpacing: '0.06em', lineHeight: 1, color: D.cor, textShadow: SOMBRA}}>{D.nome}</div>
        <svg width={880} height={g ? 74 : 52} style={{marginTop: 20, overflow: 'visible'}}>{Array.from({length: 35}, (_, j) => { const c = pr(v - j); return <rect key={j} x={j * 24.6} y={0} width={18.5} height={g ? 70 : 48} rx={3} fill={c > 0 ? D.cor : 'rgba(245,238,224,.13)'} opacity={c > 0 ? 0.35 + 0.65 * c : 1} />; })}</svg></div>
      <div style={{...num, position: 'absolute', right: 0, bottom: g ? 6 : 10, fontSize: g ? 300 : 172, lineHeight: g ? '250px' : '150px', color: g ? COR.ouro : COR.osso}}>{Math.round(v)}</div>
    </div>; })}</div>;
};
