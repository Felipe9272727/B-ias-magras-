import React, {useMemo} from 'react';
import {Deusa, Sobre} from './tipos';
import {COR, DEUSA, entre, janela, mola, pr, sai3, SEM, SERIFA, sobe, SOMBRA, sorte} from './tema';
import {quebra} from './fontes';
import {Olho} from './Olho';

const cap: React.CSSProperties = {fontFamily: SEM, fontWeight: 600, letterSpacing: '0.14em', lineHeight: 1, textShadow: SOMBRA};
/** texto que entra palavra por palavra, já quebrado de forma equilibrada */
const Corrido: React.FC<{texto: string; t: number; fonte: string; css: React.CSSProperties; max: number; alt: number; centro?: boolean; passo?: number}> = ({texto, t, fonte, css, max, alt, centro, passo = 0.055}) => {
  const P = useMemo(() => texto.trim().split(/\s+/), [texto]), L = useMemo(() => quebra(P, fonte, max), [P, fonte, max]);
  return <div style={{position: 'relative', height: L.linhas * alt, width: max}}>{P.map((p, i) => { const k = sai3((t - i * passo) / 0.5); return k <= 0 ? null : <span key={i} style={{position: 'absolute', whiteSpace: 'pre', lineHeight: `${alt}px`, ...css, left: 0, top: 0, opacity: k, transform: `translate(${L[i].x + (centro ? (max - L.larg[L[i].linha]) / 2 : 0)}px, ${L[i].linha * alt + (1 - k) * 16}px)`}}>{p}</span>; })}</div>;
};

/** PENSAMENTO: a imagem perde o foco e a cor, e a frase vem em itálico com um eco visual que se afasta. Nada disso aparece em fala normal. */
export const Pensamento: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const D = DEUSA[(o.deusa ?? 'gpt') as Deusa], k = janela(t, o.dur, 0.5, 0.5), dir = o.lado === 'direita', max = 1180, x = dir ? 1920 - max - 150 : 190, y = o.y ?? 360, fonte = '500 italic 74px Spectral', css: React.CSSProperties = {fontFamily: SERIFA, fontStyle: 'italic', fontWeight: 500, fontSize: 74, color: COR.osso, textShadow: SOMBRA};
  return <div style={{position: 'absolute', left: x, top: y, opacity: k}}>
    <svg width={260} height={260} viewBox="-130 -130 260 260" style={{position: 'absolute', left: -116, top: -106, overflow: 'visible'}}>{[0, 1, 2, 3].map((i) => { const c = (t * 0.34 + i / 4) % 1; return <circle key={i} r={30 + 120 * c} fill="none" stroke={D.cor} strokeWidth={2.6} opacity={0.75 * Math.sin(Math.PI * Math.pow(c, 0.6))} />; })}<circle r={10} fill={D.cor} /></svg>
    <div style={{...cap, fontSize: 38, color: D.cor, marginLeft: 62, marginTop: 6}}>{D.nome} PENSA</div>
    <div style={{position: 'relative', marginTop: 46}}>
      {[2, 1].map((n) => { const d = 0.20 * n, kk = sobe((t - d - 0.2) / 0.8); return <div key={n} style={{position: 'absolute', left: 0, top: 0, opacity: 0.20 / n * kk, transform: `translate(${n * 15 + 5 * Math.sin(t * 0.8 + n)}px, ${n * 11}px) scale(${1 + n * 0.012})`, transformOrigin: '0 0'}}><Corrido texto={o.texto} t={t - d - 0.25} fonte={fonte} css={{...css, textShadow: 'none', color: D.cor}} max={max} alt={96} /></div>; })}
      <Corrido texto={o.texto} t={t - 0.25} fonte={fonte} css={css} max={max} alt={96} />
    </div>
  </div>;
};

/** RECADO secreto: um bilhete dobrado que vai do olho de uma ao olho da outra. */
export const Recado: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const A = DEUSA[(o.de ?? 'claude') as Deusa], B = DEUSA[(o.para ?? 'gemini') as Deusa], k = janela(t, o.dur, 0.45, 0.45), v = sobe((t - 0.25) / 1.25), x0 = 250, x1 = 1230, xb = entre(x0, x1, v), arco = (x: number) => -52 * Math.sin(Math.PI * (x - x0) / (x1 - x0)), abre = sobe((t - 1.15) / 0.6), larg = 1480, fonte = '500 58px Spectral';
  const pts = Array.from({length: 60}, (_, i) => { const x = entre(x0, x1, i / 59); return `${x},${84 + arco(x)}`; });
  return <div style={{position: 'absolute', left: 220, top: o.y ?? 560, width: larg, opacity: k}}>
    <svg width={larg} height={170} style={{position: 'absolute', left: 0, top: -150, overflow: 'visible', filter: 'drop-shadow(0 2px 4px rgba(0,0,0,.6))'}}>
      <polyline points={pts.join(' ')} fill="none" stroke={COR.osso} strokeWidth={3} strokeDasharray="2 13" strokeLinecap="round" opacity={0.75} />
      <g transform={`translate(${xb} ${84 + arco(xb)}) rotate(${entre(-9, 9, v)}) scale(${1 - 0.25 * abre})`} opacity={1 - 0.65 * abre}><path d="M-34 -22 H34 V22 H-34 Z" fill={COR.papel} stroke={COR.tinta} strokeWidth={2.5} /><path d="M-34 -22 L0 6 L34 -22" fill="none" stroke={COR.tinta} strokeWidth={2.5} /></g>
    </svg>
    <div style={{position: 'absolute', left: 84, top: -114}}><Olho a={1} cor={A.cor} larg={128} t={t} id={'ra' + o.plano} olhar={7} /><div style={{...cap, fontSize: 34, color: A.cor, textAlign: 'center', width: 190, marginLeft: -31, marginTop: 6}}>{A.nome}</div></div>
    <div style={{position: 'absolute', left: 1268, top: -114}}><Olho a={entre(0.25, 1, sobe((t - 1.2) / 0.5))} cor={B.cor} larg={128} t={t} id={'rb' + o.plano} olhar={-7} /><div style={{...cap, fontSize: 34, color: B.cor, textAlign: 'center', width: 190, marginLeft: -31, marginTop: 6}}>{B.nome}</div></div>
    <div style={{position: 'absolute', left: 0, top: 56, width: larg, transformOrigin: '50% 0', transform: `perspective(1400px) rotateX(${(1 - abre) * -78}deg)`, opacity: sobe((t - 1.1) / 0.25)}}>
      <div style={{background: COR.papel, padding: '34px 70px 40px', boxShadow: '0 24px 60px rgba(0,0,0,.5)', clipPath: 'polygon(0 0, 100% 0, 100% calc(100% - 46px), calc(100% - 46px) 100%, 0 100%)', position: 'relative'}}>
        <div style={{...cap, textShadow: 'none', fontSize: 30, color: '#8B4A2B'}}>RECADO SECRETO</div>
        <div style={{marginTop: 18}}><Corrido texto={o.texto} t={t - 1.55} fonte={fonte} css={{fontFamily: SERIFA, fontWeight: 500, fontSize: 58, color: COR.tinta}} max={larg - 140} alt={76} passo={0.06} /></div>
        <svg width={48} height={48} style={{position: 'absolute', right: 0, bottom: 0}}><path d="M0 48 L48 0 L0 0 Z" fill="#CFC3A8" /></svg>
        <div style={{position: 'absolute', left: 0, right: 0, top: '50%', height: 2, background: 'linear-gradient(90deg, rgba(90,70,40,0), rgba(90,70,40,.20), rgba(90,70,40,0))'}} />
      </div>
    </div>
  </div>;
};

/** marca dourada da família: espiral (Taru), faixa (Orin), anel (Tuma). É desenhada como quem pinta. */
export const Marca: React.FC<{marca: string; k: number; tam: number; apaga?: number}> = ({marca, k, tam, apaga = 0}) => {
  const esp = useMemo(() => { const P: string[] = []; for (let i = 0; i <= 150; i++) { const a = (i / 150) * Math.PI * 2 * 2.55, r = 5 + 38 * (i / 150); P.push(`${(r * Math.cos(a - 1.2)).toFixed(2)},${(r * Math.sin(a - 1.2)).toFixed(2)}`); } return P.join(' '); }, []);
  const tr = {fill: 'none', stroke: COR.ouro, strokeLinecap: 'round' as const, pathLength: 1, strokeDasharray: '1 1.2', strokeDashoffset: 1 - k};
  return <svg width={tam} height={tam} viewBox="-54 -54 108 108" style={{overflow: 'visible', opacity: 1 - 0.8 * apaga, filter: 'drop-shadow(0 2px 5px rgba(0,0,0,.6))'}}>
    {marca === 'espiral' ? <polyline points={esp} strokeWidth={9} {...tr} /> : marca === 'faixa' ? <><path d="M-44 -26 C-16 -8 14 10 46 30" strokeWidth={17} {...tr} /><path d="M-34 -46 C-52 -10 -44 34 -12 48 M30 -46 C52 -14 48 30 16 48" strokeWidth={3.5} {...tr} stroke={COR.osso} opacity={0.75} /></> : <><circle r={35} strokeWidth={10} transform="rotate(-90)" {...tr} /><circle r={11} fill={COR.osso} opacity={0.85 * k} /></>}
  </svg>;
};
export const Nome: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const k = janela(t, o.dur, 0.3, 0.45), e = sai3((t - 0.35) / 0.6), e2 = sai3((t - 0.6) / 0.6), dir = o.lado === 'direita', mk = o.marca ?? 'espiral', D = o.deusa ? DEUSA[o.deusa as Deusa] : null;
  return <div style={{position: 'absolute', [dir ? 'right' : 'left']: 0, bottom: 0, width: 1150, height: 380, opacity: k}}>
    <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at ${dir ? 100 : 0}% 100%, rgba(0,0,0,.78), rgba(0,0,0,0) 70%)`}} />
    <div style={{position: 'absolute', [dir ? 'right' : 'left']: 96, bottom: 84, display: 'flex', alignItems: 'center', gap: 34, flexDirection: dir ? 'row-reverse' : 'row'}}>
      {o.marca === null ? null : <Marca marca={mk} k={sobe((t - 0.1) / 1.3)} tam={138} apaga={o.acabou ? sobe((t - 1.6) / 1.0) : 0} />}
      <div style={{overflow: 'hidden', padding: '0 8px 8px', textAlign: dir ? 'right' : 'left'}}>
        <div style={{fontFamily: SERIFA, fontWeight: 600, fontSize: 124, lineHeight: '122px', color: COR.osso, textShadow: SOMBRA, transform: `translateY(${(1 - e) * 130}px)`}}>{o.nome}</div>
        {o.papel || D ? <div style={{...cap, fontSize: 42, letterSpacing: '0.07em', color: COR.ouro, marginTop: 6, opacity: e2, transform: `translateY(${(1 - e2) * 26}px)`}}>{o.papel ?? `povo ${D!.povo}`}</div> : null}
      </div>
    </div>
  </div>;
};

/** SELO: etiqueta de espécime de museu, batida em cima da cena. */
export const Selo: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const s = pr(1 - sobe((t - o.dur + 0.3) / 0.3)), b = mola(t, 2.6, 0.55), esc = t < 0 ? 0 : entre(1.5, 1, b), gira = o.gira ?? entre(-3.4, 2.6, sorte(o.t)), esq = o.lado === 'esquerda', linhas = String(o.texto).split('\n'), tam = o.tamanho ?? (o.texto.length > 26 ? 64 : 78);
  return <div style={{position: 'absolute', [esq ? 'left' : 'right']: 110, top: o.y ?? 640, opacity: s * sobe(t / 0.09), transform: `rotate(${gira}deg) scale(${esc})`, transformOrigin: '50% 50%', filter: `drop-shadow(0 ${8 + 26 * (1 - pr(b))}px ${14 + 30 * (1 - pr(b))}px rgba(0,0,0,.55))`}}>
    <div style={{background: COR.papel, padding: '20px 40px 22px 78px', maxWidth: 900, position: 'relative', clipPath: 'polygon(0 24%, 34px 0, 100% 0, 100% 100%, 34px 100%, 0 76%)'}}>
      <div style={{position: 'absolute', left: 30, top: '50%', width: 22, height: 22, marginTop: -11, borderRadius: '50%', background: '#2B2A26', boxShadow: '0 0 0 5px #C9B98F'}} />
      <div style={{position: 'absolute', left: 64, right: 12, top: 10, bottom: 10, border: '2.5px solid rgba(43,42,38,.45)'}} />
      {linhas.map((l, i) => <div key={i} style={{fontFamily: SEM, fontWeight: 700, fontSize: tam, lineHeight: 1.04, letterSpacing: '0.045em', color: COR.tinta, textTransform: 'uppercase'}}>{l}</div>)}
    </div>
  </div>;
};

/** NÚMERO grande. Com "%", mostra também de quantos em cem. */
export const Numero: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const k = janela(t, o.dur, 0.35, 0.45), c = sai3((t - 0.1) / 1.25), v = entre(o.de ?? 0, o.valor, c), casas = o.casas ?? 0, pc = o.sufixo === '%', cor = o.deusa ? DEUSA[o.deusa as Deusa].cor : COR.ouro;
  return <div style={{position: 'absolute', left: 0, width: 1920, top: o.y ?? 250, textAlign: 'center', opacity: k}}>
    <div style={{fontFamily: SEM, fontWeight: 700, fontSize: 400, lineHeight: '360px', color: COR.osso, textShadow: '0 6px 8px rgba(0,0,0,.45), 0 0 70px rgba(0,0,0,.6)', fontVariantNumeric: 'tabular-nums', transform: `scale(${entre(0.92, 1, sai3(t / 0.7))})`}}>{o.prefixo ?? ''}{v.toLocaleString('pt-BR', {minimumFractionDigits: casas, maximumFractionDigits: casas})}<span style={{fontSize: 250, color: cor, marginLeft: 8}}>{o.sufixo ?? ''}</span></div>
    {pc ? <svg width={1220} height={60} style={{marginTop: 26}}>{Array.from({length: 100}, (_, i) => <rect key={i} x={10 + i * 12} y={i < v ? 4 : 14} width={7} height={i < v ? 46 : 26} rx={2} fill={i < v ? cor : COR.osso} opacity={i < v ? 1 : 0.34} />)}</svg> : null}
    {o.rotulo ? <div style={{fontFamily: SERIFA, fontWeight: 500, fontSize: 66, lineHeight: 1.2, color: COR.osso, textShadow: SOMBRA, marginTop: pc ? 14 : 34, opacity: sobe((t - 0.5) / 0.5)}}>{o.rotulo}</div> : null}
  </div>;
};

/** TÍTULO de capítulo (ou do filme, com "grande": true) */
export const Titulo: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const k = janela(t, o.dur, 0.2, 0.55), tx = String(o.texto ?? ''), P = tx.split(' '), g = o.grande, tam = o.tamanho ?? (g ? 178 : tx.length > 22 ? 118 : 146), fonte = `600 ${tam}px Spectral`, L = useMemo(() => quebra(P, fonte, 1640), [tx, fonte]), alt = tam * 1.06, y = 540 - (L.linhas * alt) / 2 + (o.sobre ? 24 : 0);
  return <div style={{position: 'absolute', inset: 0, opacity: k}}>
    {o.sobre ? <div style={{...cap, position: 'absolute', left: 0, width: 1920, textAlign: 'center', top: y - 92, fontSize: 44, letterSpacing: '0.2em', color: COR.ouro, opacity: sobe((t - 0.25) / 0.6)}}>{o.sobre}</div> : null}
    {P.map((p, i) => { const e = sai3((t - 0.15 - i * 0.09) / 0.85), l = L[i]; return <div key={i} style={{position: 'absolute', left: 960 - L.larg[l.linha] / 2 + l.x - 12, top: y + l.linha * alt, height: alt * 1.1, padding: '0 12px', overflow: 'hidden'}}><div style={{fontFamily: SERIFA, fontWeight: 600, fontSize: tam, lineHeight: `${alt}px`, color: COR.osso, whiteSpace: 'pre', textShadow: '0 3px 6px rgba(0,0,0,.5), 0 0 60px rgba(0,0,0,.5)', letterSpacing: `${(1 - e) * 0.05}em`, transform: `translateY(${(1 - e) * alt}px)`}}>{p}</div></div>; })}
    <svg width={1920} height={30} style={{position: 'absolute', left: 0, top: y + L.linhas * alt + 26}}><line x1={960 - 260 * sobe((t - 0.5) / 1.2)} x2={960 + 260 * sobe((t - 0.5) / 1.2)} y1={8} y2={8} stroke={COR.ouro} strokeWidth={4} strokeLinecap="round" /></svg>
  </div>;
};
