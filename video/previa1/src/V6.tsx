import React, {useMemo} from 'react';
import {Img, staticFile} from 'remotion';
import {Deusa, Linha, Plano, Sobre} from './tipos';
import {COR, DEUSA, entre, janela, mola, pr, sai3, SEM, SERIFA, sobe, SOMBRA, sorte} from './tema';
import {largura, quebra} from './fontes';
import {Olho, abertura} from './Olho';
import {Bicho, BICHO, DE} from './Povos';

const cap: React.CSSProperties = {fontFamily: SEM, fontWeight: 600, letterSpacing: '0.1em', lineHeight: 1, textShadow: SOMBRA};
export const ORDEM: Deusa[] = ['gpt', 'gemini', 'claude'];
/** lugar fixo da etiqueta do canto: três olhinhos e o ano */
const CX = 80, CY = 96, CL = 112, CP = 126, CT = CX + 3 * CP + 12, CF = 82;
const noEscuro = (w: number, h: number, op: number, canto = '0% 0%'): React.CSSProperties => ({position: 'absolute', width: w, height: h, opacity: op, background: `radial-gradient(ellipse at ${canto}, rgba(0,0,0,.86), rgba(0,0,0,0) 69%)`});

/** ETIQUETA DO CANTO: ano (ou século) e três olhinhos, um por deusa. Aberto = ela ficou com o povo neste século. */
export const Canto: React.FC<{L: Linha; t: number}> = ({L, t}) => {
  const C: any[] = (L as any).cantos ?? [], i = C.findIndex((c) => t >= c.ini && t < c.fim); if (i < 0) return null; const c = C[i], ant = i && Math.abs(C[i - 1].fim - c.ini) < 1e-6 ? C[i - 1] : null;
  const k = (ant ? 1 : sobe((t - c.ini) / (c.chega ?? 0.4))) * (C[i + 1] && Math.abs(C[i + 1].ini - c.fim) < 1e-6 ? 1 : 1 - sobe((t - c.fim + 0.35) / 0.35)), troca = ant && ant.texto !== c.texto ? sobe((t - c.ini) / 0.55) : 1, txt: React.CSSProperties = {position: 'absolute', left: CT, top: CY - CF / 2 - 2, whiteSpace: 'nowrap', fontFamily: SEM, fontWeight: 600, fontSize: CF, letterSpacing: '0.07em', lineHeight: 1, color: COR.osso, textShadow: SOMBRA};
  const s = (L.planos.find((p) => t >= p.ini && t < p.fim) as any)?.canto?.sombra ?? 1;   // céu liso pede sombra fraca; areia e pinça clara, a inteira
  return <div style={{opacity: k}}>
    <div style={{...noEscuro(900, 260, 0.28 * s), left: 0, top: 0}} />
    <div style={{position: 'absolute', left: CX - 190, top: CY - 190, width: CT - CX + 380 + c.texto.length * CF * 0.46, height: 380, opacity: s, background: 'radial-gradient(ellipse closest-side, rgba(4,7,9,.50) 0%, rgba(4,7,9,.40) 38%, rgba(4,7,9,.16) 70%, rgba(4,7,9,0) 100%)'}} />
    {ORDEM.map((d, n) => <div key={d} style={{position: 'absolute', left: CX + n * CP, top: CY - CL * 0.36, width: CL}}><Olho a={c.olhos[d] ? abertura({deusa: d, nome: null, vaga: n, ini: c.ini - 3 - n * 1.7, fim: c.fim, antes: true, estados: []}, t).v : 0} cor={DEUSA[d].cor} larg={CL} t={t} id={'ct' + d} olhar={c.olhos[d] ? 4 * Math.sin(t * 0.6 + n * 2) : 0} /></div>)}
    {ant && troca < 1 ? <div style={{...txt, opacity: 1 - sobe(troca * 1.8), transform: `translateY(${-18 * troca}px)`}}>{ant.texto}</div> : null}
    <div style={{...txt, opacity: ant && troca < 1 ? sobe(troca * 1.8 - 0.8) : 1, transform: `translateY(${(1 - troca) * 18}px)`}}>{c.texto}</div>
  </div>;
};

/** CARTÃO DE SÉCULO: abre o capítulo por cima da primeira cena, escurecida. No fim os três olhos voam para a etiqueta do canto: o público aprende o que ela quer dizer. */
export const Seculo: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const ev = String(o.evento), tam = ev.length > 16 ? 132 : ev.length > 12 ? 168 : 212, fonte = `600 ${tam}px Spectral`, P = ev.split(' '), Q = useMemo(() => quebra(P, fonte, 1640), [ev]), voo = sobe((t - o.dur + 0.8) / 0.75), fora = 1 - sobe((t - o.dur + 0.95) / 0.4), L = 330, X = [480, 960, 1440], Y = 690, rot = `SÉCULO ${o.n}`, w = useMemo(() => largura(rot, `600 74px 'Barlow Condensed'`), [rot]) + rot.length * 74 * 0.16;
  return <div style={{position: 'absolute', inset: 0, opacity: sobe(t / 0.3)}}>
    <div style={{position: 'absolute', left: entre(960 - w / 2, CT, voo), top: entre(150, CY - CF / 2 - 2, voo), transformOrigin: '0 0', transform: `scale(${entre(1, CF / 74, voo)})`, whiteSpace: 'nowrap', fontFamily: SEM, fontWeight: 600, fontSize: 74, lineHeight: 1, letterSpacing: `${entre(0.16, 0.07, voo)}em`, color: voo > 0.5 ? COR.osso : COR.ouro, textShadow: SOMBRA, opacity: sobe((t - 0.1) / 0.4)}}>{rot}</div>
    <svg width={1920} height={20} style={{position: 'absolute', left: 0, top: 178, opacity: fora}}>{[-1, 1].map((s) => <line key={s} x1={960 + s * (w / 2 + 44)} x2={960 + s * (w / 2 + 44 + 230 * sobe((t - 0.25) / 0.9))} y1={9} y2={9} stroke={COR.ouro} strokeWidth={3} strokeLinecap="round" />)}</svg>
    <div style={{opacity: fora}}>{P.map((p, i) => { const e = sai3((t - 0.3 - i * 0.1) / 0.75), l = Q[i], alt = tam * 1.08; return <div key={i} style={{position: 'absolute', left: 960 - Q.larg[l.linha] / 2 + l.x - 14, top: 262 + l.linha * alt, height: alt * 1.12, padding: '0 14px', overflow: 'hidden'}}><div style={{fontFamily: SERIFA, fontWeight: 600, fontSize: tam, lineHeight: `${alt}px`, whiteSpace: 'pre', color: COR.osso, textShadow: '0 3px 6px rgba(0,0,0,.5), 0 0 60px rgba(0,0,0,.5)', transform: `translateY(${(1 - e) * alt}px)`}}>{p}</div></div>; })}</div>
    {ORDEM.map((d, i) => { const ab = !!o.olhos[d], t0 = 1.05 + i * 0.2, a = ab ? sai3((t - t0) / 0.8) : 1 - sobe((t - t0) / 0.9), ch = sai3((t - 0.35 - i * 0.1) / 0.6), D = DEUSA[d], lg = entre(L, CL, voo), x = entre(X[i], CX + i * CP + CL / 2, voo), y = entre(Y, CY, voo); return <React.Fragment key={d}>
      <div style={{position: 'absolute', left: x - lg / 2, top: y - lg * 0.36, width: lg, opacity: ch, transform: `translateY(${(1 - ch) * 30}px)`, filter: ab ? `drop-shadow(0 0 ${34 * a * (1 - voo)}px rgba(${D.rgb.map((v) => Math.round(v * 255)).join()},.45))` : undefined}}><Olho a={a} cor={D.cor} larg={lg} t={t} id={'sc' + d} olhar={4 * Math.sin(t * 0.9 + i)} /></div>
      <div style={{position: 'absolute', left: X[i] - 300, width: 600, top: Y + 142, textAlign: 'center', opacity: ch * fora}}><div style={{fontFamily: SEM, fontWeight: 600, fontSize: 72, letterSpacing: '0.1em', lineHeight: 1, color: COR.osso, textShadow: SOMBRA}}>{D.nome}</div><div style={{fontFamily: SERIFA, fontStyle: 'italic', fontWeight: 500, fontSize: 58, lineHeight: 1, marginTop: 16, color: ab ? D.cor : COR.cinza, textShadow: SOMBRA, opacity: sobe((t - t0 - 0.35) / 0.4)}}>{ab ? 'ficou' : 'sumiu'}</div></div>
    </React.Fragment>; })}
  </div>;
};

/** texto em poucas linhas, no maior corpo que couber */
const cabe = (tx: string, max: number, tam: number, linhas: number) => { const P = tx.split(' '); for (let s = tam; s > 60; s -= 4) { const Q = quebra(P, `700 ${s}px 'Barlow Condensed'`, max); if (Q.linhas <= linhas && Math.max(...Q.larg) <= max) return {s, Q, P}; } return {s: 60, Q: quebra(P, `700 60px 'Barlow Condensed'`, max), P}; };
/** EVOLUÇÃO: o nome da mudança por cima do corpo que se transforma (o corpo é pintado no Palco) */
export const CorpoTexto: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const f = p.fonte, D = DEUSA[DE[f.bicho]], t0 = f.vira ?? 0.75, {s, Q, P} = useMemo(() => cabe(f.texto, 590, 176, 3), [f.texto]), alt = s * 0.98, n = f.n ?? 1, acende = sobe((t - t0 - 0.5) / 0.4), pulso = Math.max(0, Math.sin(Math.PI * pr((t - t0 - 0.5) / 0.9)));
  return <div style={{position: 'absolute', left: 1236, bottom: 150, width: 600}}>
    <div style={{display: 'flex', alignItems: 'center', gap: 22, opacity: sobe((t - 0.15) / 0.4)}}>
      <svg width={196} height={48} style={{overflow: 'visible'}}><line x1={20} x2={176} y1={24} y2={24} stroke={COR.osso} strokeWidth={3} opacity={0.35} /><line x1={20} x2={20 + 52 * (n - 2 + acende)} y1={24} y2={24} stroke={D.cor} strokeWidth={4} opacity={n > 1 ? 1 : 0} />{[0, 1, 2, 3].map((i) => { const a = i < n - 1 ? 1 : i === n - 1 ? acende : 0; return <g key={i}><circle cx={20 + i * 52} cy={24} r={15} fill="#12171A" stroke={a > 0 ? D.cor : COR.osso} strokeWidth={3} strokeOpacity={a > 0 ? 1 : 0.5} /><circle cx={20 + i * 52} cy={24} r={10 * a} fill={D.cor} />{i === n - 1 ? <circle cx={20 + i * 52} cy={24} r={16 + 26 * pr((t - t0 - 0.5) / 0.9)} fill="none" stroke={D.cor} strokeWidth={3} opacity={0.9 * pulso} /> : null}</g>; })}</svg>
      <div style={{...cap, fontSize: 38, letterSpacing: '0.08em', color: COR.osso, whiteSpace: 'nowrap'}}>{`MUDANÇA ${n} DE 4`}</div></div>
    <div style={{position: 'relative', height: Q.linhas * alt, marginTop: 22}}>{P.map((w, i) => { const e = sai3((t - 0.22 - i * 0.09) / 0.55), l = Q[i]; return <div key={i} style={{position: 'absolute', left: l.x - 8, top: l.linha * alt, height: alt * 1.04, padding: '0 8px', overflow: 'hidden'}}><div style={{fontFamily: SEM, fontWeight: 700, fontSize: s, lineHeight: `${alt}px`, whiteSpace: 'pre', color: COR.osso, textShadow: SOMBRA, transform: `translateY(${(1 - e) * alt * 1.05}px)`}}>{w}</div></div>; })}</div>
    {f.sub ? <div style={{fontFamily: SERIFA, fontStyle: 'italic', fontWeight: 500, fontSize: 64, lineHeight: 1.08, marginTop: 16, color: D.cor, textShadow: SOMBRA, opacity: sobe((t - t0 - 0.35) / 0.45), transform: `translateY(${(1 - sai3((t - t0 - 0.35) / 0.5)) * 18}px)`}}>{f.sub}</div> : null}
  </div>;
};

/** um risco de garra na pedra */
const Risco: React.FC<{x: number; k: number; cor: string; s: number}> = ({x, k, cor, s}) => { const h = 96 * k, d = -12 - 8 * sorte(s), a = 5.5 + 2.5 * sorte(s + 1), m = 6 * (sorte(s + 2) - 0.5); return k <= 0 ? null : <g><path d={`M${x} 2 C${x + a} ${h * 0.25} ${x + a + d * 0.4 + m} ${h * 0.6} ${x + d * k} ${h} C${x - a + d * 0.5 + m} ${h * 0.62} ${x - a * 0.6} ${h * 0.28} ${x} 2 Z`} fill={cor} /><path d={`M${x + 11} ${10 + 8 * sorte(s + 3)} L${x + 11 + d * 0.62} ${h * 0.72}`} stroke={cor} strokeWidth={2} opacity={0.5 * k} /></g>; };
/** TENTATIVA: o contador que corre o filme. Sempre o mesmo desenho: NINGUÉM LIGOU, o número e dez riscos de garra na cor de quem tentou. */
export const Tentativa: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const n: number = o.n, bate = 0.42, k = janela(t, o.dur, 0.22, 0.45), e = o.discreto ? 0.60 : 1, hist: string[] = o.quem ?? [], ris = pr((t - bate) / 0.16), tr = Math.exp(-Math.max(0, t - bate) * 11) * (t > bate ? 1 : 0), dx = o.discreto ? 0 : 9 * tr * Math.sin(t * 95), dy = o.discreto ? 0 : 6 * tr * Math.cos(t * 83), x = (i: number) => 18 + i * 62 + (i > 4 ? 34 : 0);
  return <div style={{position: 'absolute', left: 0, bottom: 0, width: 1250, height: 470, opacity: k, transform: `scale(${e})`, transformOrigin: '0% 100%'}}>
    <div style={{...noEscuro(1250, 470, 1, '0% 100%'), left: 0, top: 0}} />
    <div style={{position: 'absolute', left: 96 / e, bottom: 84 / e, transform: `translate(${dx}px, ${dy}px)`}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 30}}><div style={{fontFamily: SEM, fontWeight: 700, fontSize: 112, lineHeight: '104px', letterSpacing: '0.02em', color: COR.osso, textShadow: SOMBRA, whiteSpace: 'nowrap', transform: `translateX(${(1 - sai3(t / 0.45)) * -60}px)`}}>NINGUÉM LIGOU</div><div style={{fontFamily: SEM, fontWeight: 700, fontSize: 112, lineHeight: '104px', color: COR.ouro, textShadow: SOMBRA, opacity: t > bate - 0.02 ? 1 : 0, transform: `scale(${entre(1.9, 1, mola(t - bate, 2.8, 0.6))})`, transformOrigin: '40% 60%'}}>{`· ${n}`}</div></div>
      <svg width={700} height={108} style={{marginTop: 18, overflow: 'visible', filter: 'drop-shadow(0 2px 3px rgba(0,0,0,.6))'}}>{Array.from({length: 10}, (_, i) => i < n ? <Risco key={i} x={x(i)} k={i === n - 1 ? ris : 1} cor={DEUSA[DE[hist[i]] ?? 'gpt'].cor} s={i * 7.3 + 2} /> : <circle key={i} cx={x(i) - 4} cy={52} r={4.5} fill={COR.osso} opacity={0.38} />)}</svg>
    </div>
  </div>;
};

const virg = (v: number) => String(v).replace('.', ',');
/** CHANCE: a plaquinha da conta de converter. Sempre no canto de cima, à direita; fica até o resultado. Se deu certo, toma a cor de quem levou. */
export const Chance: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const A = DE[o.de], B = DE[o.para], res = o.ok ? o.dur - 2.4 : 1e9, lev = sobe((t - res) / 0.55), k = sobe(t / 0.25) * (1 - sobe((t - o.dur + 0.4) / 0.4)), b = mola(t, 1.5, 0.62), t1 = 1.15, v = Math.round(o.chance * sai3((t - t1) / 0.7)), pu = Math.max(0, Math.sin(Math.PI * pr((t - t1 - 0.55) / 0.45))), tinta = COR.tinta, no = (x: number): React.CSSProperties => ({opacity: sobe((t - x) / 0.3)});
  const num: React.CSSProperties = {fontFamily: SEM, fontWeight: 700, fontSize: 112, lineHeight: '92px', color: tinta, fontVariantNumeric: 'tabular-nums'}, lado = (d: Deusa, id: string) => <div style={{width: 126, height: 96, display: 'flex', alignItems: 'flex-end', justifyContent: 'center'}}><Bicho bicho={BICHO[d]} larg={d === 'gemini' ? 56 : 126} alt={96} cor={tinta} marca={1} id={id + Math.round(o.t * 10)} /></div>;
  return <div style={{position: 'absolute', right: 70, top: 54, width: 690, opacity: k, transform: `translateY(${(1 - b) * -70}px) rotate(${(1 - b) * 2.2}deg)`, transformOrigin: '100% 0', filter: 'drop-shadow(0 14px 26px rgba(0,0,0,.5))'}}>
    <div style={{position: 'relative', background: `linear-gradient(176deg, #F4ECDA, ${COR.papel} 46%, #E6DBC3)`, borderRadius: 8, overflow: 'hidden', padding: '22px 30px 20px'}}>
      <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${112 * lev}%`, background: DEUSA[A].cor}} />
      <div style={{position: 'relative', display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between'}}><div style={{...no(0.15), display: 'flex', alignItems: 'flex-end', gap: 14}}>{lado(A, 'ca')}<span style={num}>{virg(o.x)}</span></div><span style={{...no(0.4), fontFamily: SERIFA, fontStyle: 'italic', fontWeight: 500, fontSize: 46, lineHeight: '64px', color: tinta}}>contra</span><div style={{...no(0.6), display: 'flex', alignItems: 'flex-end', gap: 14}}><span style={num}>{virg(o.y)}</span>{lado(B, 'cb')}</div></div>
      <div style={{position: 'relative', height: 3, background: tinta, opacity: 0.35, margin: '16px 0 12px'}} />
      <div style={{position: 'relative', height: 104}}><div style={{...no(0.9), position: 'absolute', inset: 0, display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', opacity: sobe((t - 0.9) / 0.3) * (1 - sobe((t - res) / 0.3))}}><span style={{fontFamily: SEM, fontWeight: 700, fontSize: 82, letterSpacing: '0.06em', lineHeight: '104px', color: tinta}}>CHANCE</span><span style={{fontFamily: SEM, fontWeight: 700, fontSize: 136, lineHeight: '104px', color: o.chance === 0 ? '#A8391C' : tinta, fontVariantNumeric: 'tabular-nums', transform: `scale(${1 + 0.10 * pu})`, transformOrigin: '100% 70%'}}>{v}%</span></div>
        {o.ok ? <div style={{position: 'absolute', inset: 0, textAlign: 'center', fontFamily: SEM, fontWeight: 700, fontSize: 98, letterSpacing: '0.05em', lineHeight: '104px', color: tinta, opacity: sobe((t - res - 0.25) / 0.3), transform: `scale(${entre(1.25, 1, mola(t - res - 0.25, 2.4, 0.6))})`}}>CONVERTEU</div> : null}</div>
    </div>
  </div>;
};

/** QUEM FALA: etiqueta de toda voz que não é a do narrador. Diz quem é e o que aquilo é; nunca escreve a fala. */
export const QuemFala: React.FC<{L: Linha; t: number}> = ({L, t}) => <>{((L as any).quem ?? []).filter((q: any) => t >= q.ini && t < q.fim).map((q: any) => {
  const T = t - q.ini, d = DE[q.de], D = DEUSA[d], k = janela(T, q.fim - q.ini, 0.2, 0.3), e = sai3(T / 0.45), povo = q.tipo === 'B' || q.tipo === 'V', pensa = q.tipo === 'P' || q.tipo === 'S', cor = q.tipo === 'V' ? COR.torto : D.cor, sh: React.CSSProperties = {whiteSpace: 'nowrap', textShadow: SOMBRA, lineHeight: 1};
  return <div key={q.ini} style={{opacity: k}}><div style={{...noEscuro(1400, 360, 0.95, '0% 100%'), left: 0, bottom: 0}} />
    <div style={{position: 'absolute', left: 88, bottom: 74, height: 96, display: 'flex', alignItems: 'center', transform: `translateX(${(1 - e) * -34}px)`}}>
      <div style={{position: 'relative', width: povo ? (d === 'gemini' ? 70 : 136) : 136, height: 96, display: 'flex', alignItems: povo ? 'flex-end' : 'center', justifyContent: 'center'}}>
        {pensa ? <svg width={10} height={10} style={{position: 'absolute', left: 63, top: 43, overflow: 'visible'}}>{[0, 1, 2].map((i) => { const c = (T * 0.42 + i / 3) % 1; return <ellipse key={i} cx={5} cy={5} rx={62 + 48 * c} ry={40 + 42 * c} fill="none" stroke={D.cor} strokeWidth={3} opacity={0.85 * Math.sin(Math.PI * Math.pow(c, 0.6))} />; })}</svg> : null}
        {povo ? <Bicho bicho={BICHO[d]} larg={d === 'gemini' ? 62 : 132} alt={96} marca={1} id={'qf' + Math.round(q.ini * 10)} /> : <Olho a={1} cor={D.cor} larg={132} t={t} id={'qf' + Math.round(q.ini * 10)} olhar={4 * Math.sin(T * 1.1)} />}</div>
      <div style={{...sh, marginLeft: pensa ? 44 : 26, display: q.nome ? undefined : 'none', fontFamily: SEM, fontWeight: 700, fontSize: 74, letterSpacing: '0.04em', color: COR.osso}}>{q.nome}</div>
      <div style={{width: 5, height: 58 * e, borderRadius: 3, background: cor, margin: '0 24px', opacity: q.nome ? 1 : 0, marginLeft: q.nome ? 24 : 0}} />
      <div style={{...sh, fontFamily: SEM, fontWeight: 600, fontSize: 68, letterSpacing: '0.05em', color: cor, opacity: sobe((T - 0.12) / 0.3)}}>{q.faz}</div>
    </div></div>; })}</>;

/** DUPLA: o bicho e o olho da deusa dele, com o nome da IA. Três lugares, que se enchem um a um. */
export const Dupla: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const D = DEUSA[o.deusa as Deusa], k = janela(t, o.dur, 0.25, 0.5), e = sai3(t / 0.55), x = [340, 960, 1580][o.vaga ?? 1], b = BICHO[o.deusa as Deusa];
  return <div style={{position: 'absolute', inset: 0, opacity: k}}><div style={{...noEscuro(900, 620, 0.9, '50% 100%'), left: x - 450, bottom: 0}} />
    <div style={{position: 'absolute', left: x - 320, width: 640, bottom: 104, textAlign: 'center', transform: `translateY(${(1 - e) * 36}px)`}}>
      <div style={{display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 34, height: 176}}><Bicho bicho={b} larg={b === 'pinguim' ? 104 : 212} alt={170} marca={sobe((t - 0.3) / 0.8)} id={'dp' + o.deusa} /><Olho a={o.fechado ? 0 : sai3((t - 0.1) / 0.6)} cor={D.cor} larg={196} t={t} id={'dpo' + o.deusa} /></div>
      <div style={{fontFamily: SEM, fontWeight: 700, fontSize: 112, lineHeight: 1, letterSpacing: '0.05em', color: COR.osso, textShadow: SOMBRA, marginTop: 20}}>{D.nome}</div>
      <div style={{fontFamily: SERIFA, fontStyle: 'italic', fontWeight: 600, fontSize: 70, lineHeight: 1, color: D.cor, textShadow: SOMBRA, marginTop: 14}}>{D.bicho}</div>
    </div></div>;
};

/** O ANO ANDA PARA TRÁS: número grande e a régua dos mil anos com o ponteiro voltando */
export const AnoVolta: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const k = janela(t, o.dur, 0.35, 0.45), x = pr((t - 0.55) / (o.seg ?? 1.5)), v = entre(o.de, o.ate, sobe(x)), g = x > 0 && x < 1 ? Math.sin(Math.PI * x) : 0, W = 1240, X0 = 340, px = X0 + (W * v) / 1000;
  return <div style={{position: 'absolute', inset: 0, opacity: k}}>
    <div style={{position: 'absolute', left: 0, width: 1920, top: 300, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 36}}><span style={{...cap, fontSize: 116, letterSpacing: '0.1em', color: COR.ouro}}>ANO</span><span style={{fontFamily: SEM, fontWeight: 700, fontSize: 330, lineHeight: '300px', color: COR.osso, textShadow: '0 6px 8px rgba(0,0,0,.45), 0 0 70px rgba(0,0,0,.6)', fontVariantNumeric: 'tabular-nums'}}>{Math.round(v)}</span></div>
    <svg width={1920} height={200} style={{position: 'absolute', left: 0, top: 660, overflow: 'visible', filter: 'drop-shadow(0 2px 3px rgba(0,0,0,.6))'}}><line x1={X0} x2={X0 + W} y1={60} y2={60} stroke={COR.osso} strokeWidth={4} opacity={0.5} /><line x1={X0} x2={px} y1={60} y2={60} stroke={COR.ouro} strokeWidth={9} strokeLinecap="round" />
      {Array.from({length: 11}, (_, i) => <g key={i}><line x1={X0 + (W * i) / 10} x2={X0 + (W * i) / 10} y1={60 - (i % 5 ? 12 : 20)} y2={60 + (i % 5 ? 12 : 20)} stroke={i * 100 <= v + 1 ? COR.ouro : COR.osso} strokeWidth={4} opacity={i * 100 <= v + 1 ? 1 : 0.6} />{i % 5 ? null : <text x={X0 + (W * i) / 10} y={136} textAnchor="middle" fontFamily={SEM} fontWeight={600} fontSize={44} fill={COR.osso} opacity={0.75}>{i * 100}</text>}</g>)}
      {[0, 1, 2].map((i) => <path key={i} d={`M${px - 40 - i * 34} 34 L${px - 64 - i * 34} 60 L${px - 40 - i * 34} 86`} fill="none" stroke={COR.osso} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" opacity={g * (0.35 + 0.65 * Math.sin(t * 9 - i * 1.2) ** 2)} />)}<circle cx={px} cy={60} r={17 + 5 * g} fill={COR.osso} stroke={COR.tinta} strokeWidth={4} /></svg>
  </div>;
};

/** ESCADA: bando, tribo, cidade, império. Os povos ficam no degrau do século; quem muda sobe (ou cai) na frente do público. Os degraus são de pedra de verdade, tirada da foto do paredão. */
const DEG = ['BANDO', 'TRIBO', 'CIDADE', 'IMPÉRIO'];
export const Escada: React.FC<{p: Plano; t: number}> = ({p, t}) => {
  const f = p.fonte, LG = 424, X0 = 112, topo = (i: number) => 838 - i * 148, u = pr(t / Math.max(1, p.fim - p.ini)), tm = f.muda ?? 1.3, ac: number[] = f.acende ?? [0.35, 0.5, 0.65, 0.8];
  const onde = (d: Deusa, n: number, viz: Deusa[]) => { const j = viz.indexOf(d), q = viz.length; return [X0 + n * LG + LG / 2 + (j - (q - 1) / 2) * Math.min(142, 400 / q), topo(n)] as [number, number]; };
  const no = (N: Record<string, number>, n: number) => ORDEM.filter((d) => N[d] === n), de = f.antes ?? f.niveis, para = f.niveis;
  return <div style={{position: 'absolute', inset: 0, transform: `scale(${1.0 + 0.022 * u}) translateX(${(0.5 - u) * 14}px)`, transformOrigin: '50% 60%'}}>
    {DEG.map((nome, i) => { const e = sai3((t - 0.06 * i) / 0.8), y = topo(i), luz = sobe((t - ac[i]) / 0.35), tem = ORDEM.some((d) => para[d] === i); return <div key={nome} style={{position: 'absolute', left: X0 + i * LG, top: y + (1 - e) * 120, width: LG + 1, height: 1240 - y, opacity: e}}>
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden'}}><Img src={staticFile('insumos/imagens/L_paredao.jpg')} style={{position: 'absolute', left: -1480 - i * LG, top: -70 - i * 60, width: 3300, filter: `brightness(${0.50 + 0.18 * luz}) saturate(.8)`}} /><div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, rgba(8,11,13,0) 0, rgba(8,11,13,.30) 120px, rgba(8,11,13,.92) 520px)`}} /><div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: 26, background: 'linear-gradient(90deg, rgba(0,0,0,.55), rgba(0,0,0,0))'}} /></div>
      <div style={{position: 'absolute', left: -6, right: 0, top: -5, height: 13, borderRadius: 3, background: 'linear-gradient(180deg, #D9CFBB, #8F8674)', boxShadow: '0 5px 9px rgba(0,0,0,.6)'}} />
      <div style={{position: 'absolute', left: 0, width: LG, top: 54, textAlign: 'center', fontFamily: SEM, fontWeight: 700, fontSize: 88, letterSpacing: '0.05em', lineHeight: 1, color: tem && luz > 0.5 ? COR.osso : COR.osso, opacity: entre(0.30, tem ? 1 : 0.72, luz), textShadow: SOMBRA}}>{nome}</div></div>; })}
    {ORDEM.map((d, n) => { const a = onde(d, de[d], no(de, de[d])), b = onde(d, para[d], no(para, para[d])), troca = de[d] !== para[d], x = pr((t - tm - (f.foco && DE[f.foco] !== d ? 0.25 : 0)) / 0.95), h = sobe(x), cai = para[d] < de[d], px = entre(a[0], b[0], h), py = entre(a[1], b[1], troca ? (cai ? x * x : sai3(x)) : h) - (troca ? Math.sin(Math.PI * x) * (cai ? 40 : 120) : 0), e = sai3((t - 0.45 - n * 0.14) / 0.6), D = DEUSA[d], foco = !f.foco || DE[f.foco] === d, pouso = troca && x >= 1 ? Math.exp(-(t - tm - 0.95) * 6) : 0, am = 1 - 0.10 * pouso; return <div key={d} style={{position: 'absolute', left: px - 74, top: py - 196, width: 148, height: 196, opacity: e * (foco ? 1 : 0.55), display: 'flex', alignItems: 'flex-end', justifyContent: 'center', transform: `translateY(${(1 - e) * -26}px) scale(${1 + 0.06 * pouso}, ${am})`, transformOrigin: '50% 100%'}}><Bicho bicho={BICHO[d]} larg={d === 'gemini' ? 96 : 142} alt={d === 'gemini' ? 172 : 120} cor={D.cor} marca={1} id={p.id + d} /></div>; })}
  </div>;
};
