// Efeitos da dona (na tela) e transições próprias do "Porão" (grade do teto, tábua, íris de lampião, chiado, alarme, porta).
import React from 'react';
import {TRACO, ruido} from './estilo';
import {clamp, FONTE_T, lerp, NomeEfeito, OverPorao, pop, prog, Pt, TINTA} from './tiposPorao';

const Prego: React.FC<{x: number; y: number}> = ({x, y}) => (
  <div style={{position: 'absolute', left: x - 11, top: y - 11, width: 22, height: 22, borderRadius: '50%', background: 'radial-gradient(circle at 35% 35%, #c9ced6, #4b4f58 70%)', border: `3px solid ${TINTA}`}} />
);

export const Tabua: React.FC<{w: number; h: number; tom?: number}> = ({w, h, tom = 0}) => (
  <div
    style={{
      position: 'relative', width: w, height: h, borderRadius: 10, border: `7px solid ${TINTA}`, boxSizing: 'border-box',
      background: `repeating-linear-gradient(0deg, rgba(0,0,0,0.0) 0 18px, rgba(60,30,10,0.35) 18px 21px), linear-gradient(${tom ? '#9a5f32' : '#a86d3c'}, ${tom ? '#6b3f1f' : '#7a4a28'})`,
      boxShadow: '0 14px 0 rgba(0,0,0,0.45), inset 0 6px 0 rgba(255,210,150,0.35)',
    }}
  >
    <div style={{position: 'absolute', left: w * 0.3, top: h * 0.3, width: 60, height: 26, borderRadius: '50%', border: '4px solid rgba(60,30,10,0.55)'}} />
    <Prego x={36} y={h / 2 - 4} />
    <Prego x={w - 50} y={h / 2 - 4} />
  </div>
);

// tremor de câmera somado de todos os eventos da cena
export const tremorCena = (over: OverPorao[], f: number): Pt => {
  let a = 0;
  for (const o of over) {
    const d = f - o.at;
    if (d < 0) continue;
    if (o.tipo === 'efeito') {
      if (o.nome === 'tranca') {
        if (d < 16) a = Math.max(a, 18 * (1 - d / 16));
        if (d >= 6 && d < 18) a = Math.max(a, 14 * (1 - (d - 6) / 12));
      }
      if (o.nome === 'armadilha' && d < 16) a = Math.max(a, 22 * (1 - d / 16));
      if (o.nome === 'tremor' && d < Math.max(30, Math.min(o.dur, 60))) a = Math.max(a, 12 * (1 - d / Math.max(30, Math.min(o.dur, 60))) + 3);
      if (o.nome === 'porta_abre' && d < 12) a = Math.max(a, 8 * (1 - d / 12));
      if (o.nome === 'alarme' && d < o.dur) a = Math.max(a, 1.5);
    }
    if (o.tipo === 'numero' && d < 12) a = Math.max(a, 9 * (1 - d / 12));
    if (o.tipo === 'dona' && d < o.dur) a = Math.max(a, d < 12 ? 8 : 2);
    if (o.tipo === 'selo' && d < 5) a = Math.max(a, 3 * (1 - d / 5));
  }
  return {x: Math.sin(f * 2.31) * a, y: Math.cos(f * 1.87) * a * 0.8};
};

// ---------- efeitos ----------
const NATURAL: Record<NomeEfeito, number> = {tranca: 46, apaga: 22, armadilha: 30, bilhete: 46, alarme: 20, porta_abre: 30, tremor: 30};

export const Efeito: React.FC<{nome: NomeEfeito; d: number; dur: number; porta?: Pt | null; fallBilhete?: boolean}> = (props) => {
  // se o overlay for mais curto que a animação natural, acelera (nada é cortado pelo fim do overlay)
  const nat = NATURAL[props.nome] ?? 30;
  const k = props.dur > 0 && props.dur < nat ? nat / props.dur : 1;
  return <EfeitoBase {...props} d={props.d * k} dur={props.dur * k} />;
};

const EfeitoBase: React.FC<{nome: NomeEfeito; d: number; dur: number; porta?: Pt | null; fallBilhete?: boolean}> = ({nome, d, dur, porta, fallBilhete}) => {
  if (nome === 'tranca') {
    const vida = Math.min(dur, 46);
    if (d >= vida) return null;
    const sai = prog(d, vida - 10, vida);
    const t1 = clamp(d / 6, 0, 1);
    const t2 = clamp((d - 6) / 6, 0, 1);
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 1 - sai}}>
        <div style={{position: 'absolute', left: -120, top: 380, transform: `translate(${(1 - t1) * -1400}px, ${(1 - t1) * -600}px) rotate(${-24 + (1 - t1) * -20}deg)`}}>
          <Tabua w={2200} h={150} />
        </div>
        {d >= 6 ? (
          <div style={{position: 'absolute', left: -120, top: 420, transform: `translate(${(1 - t2) * 1400}px, ${(1 - t2) * -600}px) rotate(${22 + (1 - t2) * 20}deg)`}}>
            <Tabua w={2200} h={150} tom={1} />
          </div>
        ) : null}
        {[6, 12].map((k, i) =>
          d >= k && d < k + 8 ? (
            <svg key={i} width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
              {Array.from({length: 10}).map((_, j) => {
                const a = (j / 10) * Math.PI * 2;
                const r = 60 + (d - k) * 22;
                const cx = i ? 1250 : 650;
                return <line key={j} x1={cx + Math.cos(a) * r} y1={500 + Math.sin(a) * r} x2={cx + Math.cos(a) * (r + 50)} y2={500 + Math.sin(a) * (r + 50)} stroke="#fff1c4" strokeWidth={9} strokeLinecap="round" opacity={1 - (d - k) / 8} />;
              })}
            </svg>
          ) : null,
        )}
        {d >= 8 ? (
          <div style={{position: 'absolute', left: 0, right: 0, top: 120, display: 'flex', justifyContent: 'center'}}>
            <div style={{fontFamily: FONTE_T, fontSize: 130, color: '#ffd34d', WebkitTextStroke: `7px ${TINTA}`, paintOrder: 'stroke fill', transform: `scale(${pop(d - 8, 9)}) rotate(-6deg)`, letterSpacing: 6}}>TRANCADO!</div>
          </div>
        ) : null}
      </div>
    );
  }
  if (nome === 'apaga') {
    if (d >= 22) return null;
    let op = 0;
    if (d < 6) op = Math.floor(d) % 2 === 0 ? 0.55 : 0.1;
    else if (d < 9) op = lerp(0.55, 0.8, (d - 6) / 3);
    else op = 0.8 * (1 - (d - 9) / 13);
    return (
      <div style={{position: 'absolute', inset: 0, background: '#050302', opacity: op, pointerEvents: 'none'}}>
        {d >= 9 ? (
          <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
            {[0, 1, 2].map((i) => (
              <path key={i} d={`M${940 + i * 20} ${300 - (d - 9) * 8} q${20 - i * 10} -30 0 -60 q-20 -30 0 -60`} stroke="#9a948c" strokeWidth={8} fill="none" opacity={0.6 * (1 - (d - 9) / 13)} strokeLinecap="round" />
            ))}
          </svg>
        ) : null}
      </div>
    );
  }
  if (nome === 'armadilha') {
    if (d >= 30) return null;
    const p = pop(d, 8, 4);
    const sai = prog(d, 22, 30);
    const N = 14;
    const pts = Array.from({length: N * 2}, (_, i) => {
      const a = (i / (N * 2)) * Math.PI * 2;
      const r = i % 2 ? 150 : 300 + ruido(i) * 60;
      return `${Math.cos(a) * r},${Math.sin(a) * r * 0.75}`;
    }).join(' ');
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
        {d < 4 ? <div style={{position: 'absolute', inset: 0, background: '#fff', opacity: 1 - d / 4}} /> : null}
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: 1 - sai}}>
          <g transform={`translate(960 640) scale(${p}) rotate(${-8 + d * 0.4})`}>
            <polygon points={pts} fill="#ef4444" stroke={TINTA} strokeWidth={12} strokeLinejoin="round" />
            <polygon points={pts} fill="#fde047" transform="scale(0.72)" />
            <text x={0} y={48} textAnchor="middle" fontFamily="Bangers" fontSize={170} fill="#b91c1c" stroke={TINTA} strokeWidth={6} paintOrder="stroke">POW!</text>
          </g>
        </svg>
      </div>
    );
  }
  if (nome === 'bilhete') {
    if (!fallBilhete || d >= 46) return null;
    const p = clamp(d / 40, 0, 1);
    const x = 960 + Math.sin(d / 4.5) * 120 * (1 - p);
    const y = lerp(-60, 860, p * p * 0.5 + p * 0.5);
    return (
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none', opacity: 1 - prog(d, 40, 46)}}>
        <g transform={`translate(${x} ${y}) rotate(${Math.sin(d / 4.5) * 34}) scale(1.6)`}>
          <path d="M-44 -30 L40 -36 L46 26 L-38 32 Z" fill="#f3e6c4" stroke={TRACO} strokeWidth={5} strokeLinejoin="round" />
          <path d="M-30 -16 L28 -22 M-28 -4 L30 -10 M-26 8 L8 4" stroke="#6b3b5a" strokeWidth={3.5} strokeLinecap="round" />
        </g>
      </svg>
    );
  }
  if (nome === 'alarme') {
    const vida = Math.max(20, dur);
    if (d >= vida) return null;
    const pulso = 0.5 + 0.5 * Math.sin(d * 0.55);
    const sai = 1 - prog(d, vida - 8, vida);
    const ang = d * 9;
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: sai}}>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 50%, rgba(255,0,0,0) 35%, rgba(220,20,20,0.75) 100%)', opacity: 0.35 + 0.6 * pulso}} />
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          <g transform={`translate(960 40)`}>
            <polygon points={`0,0 ${Math.cos(((ang + 70) * Math.PI) / 180) * 1600},${Math.abs(Math.sin(((ang + 70) * Math.PI) / 180)) * 1200} ${Math.cos(((ang + 90) * Math.PI) / 180) * 1600},${Math.abs(Math.sin(((ang + 90) * Math.PI) / 180)) * 1200}`} fill="#ff3b3b" opacity={0.22} />
            <rect x={-46} y={-10} width={92} height={60} rx={26} fill="#dc2626" stroke={TINTA} strokeWidth={7} />
            <rect x={-30} y={0} width={30} height={20} rx={8} fill="#fecaca" opacity={pulso} />
            <rect x={-60} y={44} width={120} height={22} rx={6} fill="#4b4f58" stroke={TINTA} strokeWidth={6} />
          </g>
        </svg>
      </div>
    );
  }
  if (nome === 'porta_abre') {
    const vida = Math.min(Math.max(dur, 30), 60);
    if (d >= vida) return null;
    const c = porta ?? {x: 1400, y: 380};
    const p = prog(d, 0, 14);
    const sai = prog(d, vida - 14, vida);
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 1 - sai}}>
        <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at ${c.x}px ${c.y}px, rgba(255,250,220,${0.95 * (1 - p * 0.5)}) 0, rgba(255,210,90,0.6) ${120 + p * 500}px, rgba(255,180,60,0) ${300 + p * 900}px)`}} />
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          <g transform={`translate(${c.x} ${c.y}) rotate(${d * 1.5})`}>
            {Array.from({length: 16}).map((_, i) => {
              const a = (i / 16) * Math.PI * 2;
              const r = 2400 * p;
              const da = 0.07;
              return <polygon key={i} points={`0,0 ${Math.cos(a - da) * r},${Math.sin(a - da) * r} ${Math.cos(a + da) * r},${Math.sin(a + da) * r}`} fill="#ffe9a8" opacity={0.35} />;
            })}
          </g>
        </svg>
        {d >= 6 ? (
          <div style={{position: 'absolute', left: 0, right: 0, top: 160, display: 'flex', justifyContent: 'center'}}>
            <div style={{fontFamily: FONTE_T, fontSize: 120, color: '#fff7d6', WebkitTextStroke: `6px ${TINTA}`, paintOrder: 'stroke fill', transform: `scale(${pop(d - 6, 10)}) rotate(-4deg)`, letterSpacing: 6}}>A PORTA ABRIU!</div>
          </div>
        ) : null}
      </div>
    );
  }
  // tremor: poeira caindo do teto (o chacoalhão vem de tremorCena)
  const vida = Math.min(Math.max(dur, 30), 60);
  if (d >= vida) return null;
  const sai = prog(d, vida - 10, vida);
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none', opacity: 1 - sai}}>
      {Array.from({length: 40}).map((_, i) => {
        const x = ruido(i) * 1920;
        const v = 8 + ruido(i + 50) * 10;
        const y = -20 + (d - ruido(i + 9) * 10) * v;
        const r = 3 + ruido(i + 3) * 6;
        return y > -20 ? <circle key={i} cx={x + Math.sin((d + i) / 5) * 6} cy={y} r={r} fill="#b8a48a" opacity={0.7} /> : null;
      })}
      {Array.from({length: 6}).map((_, i) => (
        <path key={`r${i}`} d={`M${200 + i * 300} 0 l${10 + ruido(i) * 20} ${40 + d * 2} l-14 ${20 + d}`} stroke={TINTA} strokeWidth={4} fill="none" opacity={Math.min(1, d / 6) * 0.6} />
      ))}
    </svg>
  );
};

// ---------- TRANSIÇÕES (v5: 14 quadros, centradas no corte, SEM tela preta) ----------
// As duas cenas ficam na tela juntas durante a janela (a que sai continua andando; a que entra já começou):
// a cena que entra é revelada por uma máscara/movimento e a arte da transição passa por cima.
// madeira = tábua varrendo a tela (whoosh); zoom = atravessa com zoom; iris = círculo de luz (só na troca de dia);
// grade_desce/grade_sobe = a câmera atravessa o assoalho (casa <-> porão); chiado = rádio; alarme; porta.
export type TipoTrans = 'madeira' | 'madeira_esq' | 'zoom' | 'iris' | 'grade_desce' | 'grade_sobe' | 'chiado' | 'alarme' | 'porta' | 'tabua';
export const DUR_TRANS = 14;
export const MEIA_TRANS = DUR_TRANS / 2;

export type EstiloTrans = {fora?: React.CSSProperties; dentro?: React.CSSProperties};
const suaveT = (t: number) => {
  const x = clamp(t, 0, 1);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
const xMadeira = (t: number, dir: number) => (dir > 0 ? lerp(-220, 2140, suaveT(t)) : lerp(2140, -220, suaveT(t)));

// estilo da cena que ENTRA (t: 0..1 ao longo da janela; o corte é em 0.5)
export const estiloEntra = (tipo: TipoTrans, t: number): EstiloTrans => {
  if (t >= 1) return {};
  const e = suaveT(t);
  switch (tipo) {
    case 'madeira':
    case 'tabua': {
      const x = xMadeira(t, 1);
      return {fora: {clipPath: `inset(0 ${clamp(1920 - x, 0, 1920)}px 0 0)`}};
    }
    case 'madeira_esq': {
      const x = xMadeira(t, -1);
      return {fora: {clipPath: `inset(0 0 0 ${clamp(x, 0, 1920)}px)`}};
    }
    case 'zoom':
      return {fora: {opacity: clamp((t - 0.22) / 0.45, 0, 1)}, dentro: {transform: `scale(${lerp(1.28, 1, e)})`, transformOrigin: '50% 50%'}};
    case 'iris':
      return {fora: {clipPath: `circle(${Math.round(lerp(0, 1150, e))}px at 960px 540px)`}};
    case 'grade_desce':
      return {dentro: {transform: `translateY(${1080 * (1 - e)}px)`}};
    case 'grade_sobe':
      return {dentro: {transform: `translateY(${-1080 * (1 - e)}px)`}};
    case 'chiado': {
      const op = t < 0.3 ? 0 : t < 0.42 ? 0.35 : t < 0.56 ? 0.7 : 1;
      const j = t > 0.3 && t < 0.7 ? (ruido(Math.floor(t * 40)) - 0.5) * 40 : 0;
      return {fora: {opacity: op}, dentro: {transform: `translateX(${j}px)`}};
    }
    case 'alarme':
    case 'porta':
      return {fora: {opacity: t < 0.5 ? 0 : 1}};
    default:
      return {};
  }
};

// estilo da cena que SAI (fica embaixo da que entra)
export const estiloSai = (tipo: TipoTrans, t: number): EstiloTrans => {
  if (t <= 0) return {};
  const e = suaveT(t);
  switch (tipo) {
    case 'zoom':
      return {dentro: {transform: `scale(${lerp(1, 1.4, e)})`, transformOrigin: '50% 50%'}};
    case 'iris':
      return {dentro: {transform: `scale(${lerp(1, 1.08, e)})`, transformOrigin: '50% 50%'}};
    case 'grade_desce':
      return {dentro: {transform: `translateY(${-1080 * e}px)`}};
    case 'grade_sobe':
      return {dentro: {transform: `translateY(${1080 * e}px)`}};
    case 'madeira':
    case 'tabua':
      return {dentro: {transform: `translateX(${70 * e}px)`}};
    case 'madeira_esq':
      return {dentro: {transform: `translateX(${-70 * e}px)`}};
    case 'chiado': {
      const j = t > 0.3 && t < 0.7 ? (ruido(Math.floor(t * 40) + 7) - 0.5) * 40 : 0;
      return {dentro: {transform: `translateX(${j}px)`}};
    }
    default:
      return {};
  }
};

// faixa do assoalho com a grade (junta entre a casa e o porão)
const FaixaAssoalho: React.FC<{y: number}> = ({y}) => (
  <div style={{position: 'absolute', left: 0, top: y - 110, width: 1920, height: 220}}>
    <div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(90deg, #7a4a28 0 150px, #5a3620 150px 158px)', borderTop: `10px solid ${TINTA}`, borderBottom: `10px solid ${TINTA}`, boxShadow: '0 0 40px rgba(0,0,0,0.6)'}} />
    <div style={{position: 'absolute', left: 660, top: 40, width: 600, height: 140, background: 'linear-gradient(#ffd37a, #a86d3c)', border: `10px solid ${TINTA}`, borderRadius: 14}} />
    {Array.from({length: 9}).map((_, i) => (
      <div key={i} style={{position: 'absolute', left: 690 + i * 64, top: 40, width: 30, height: 140, background: 'linear-gradient(90deg, #7b818c, #4b4f58)', border: `5px solid ${TINTA}`, boxSizing: 'border-box'}} />
    ))}
  </div>
);

// arte da transição, por cima das duas cenas
export const Transicao: React.FC<{tipo: TipoTrans; d: number}> = ({tipo, d}) => {
  const t = clamp(d / DUR_TRANS, 0, 1);
  const pico = Math.sin(Math.PI * t);
  if (tipo === 'madeira' || tipo === 'madeira_esq' || tipo === 'tabua') {
    const dir = tipo === 'madeira_esq' ? -1 : 1;
    const x = xMadeira(t, dir);
    return (
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none'}}>
        {/* rastro de vento */}
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: pico * 0.8}}>
          {Array.from({length: 9}).map((_, i) => {
            const y = 80 + i * 115 + ruido(i) * 40;
            const L = 260 + ruido(i + 3) * 320;
            return <line key={i} x1={x - dir * 150} y1={y} x2={x - dir * (150 + L)} y2={y} stroke="#fff1c4" strokeWidth={10 - (i % 3) * 2} strokeLinecap="round" opacity={0.55} />;
          })}
        </svg>
        <div style={{position: 'absolute', left: x - 130, top: -120, transform: `rotate(${dir * 6}deg)`}}>
          <div style={{transform: 'rotate(90deg) translate(0, -260px)', transformOrigin: '0 0'}}>
            <Tabua w={1320} h={260} />
          </div>
        </div>
      </div>
    );
  }
  if (tipo === 'zoom') {
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 960px 540px, rgba(255,241,196,0.45), rgba(255,241,196,0) 60%)', opacity: pico * 0.8}} />
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: pico}}>
          {Array.from({length: 22}).map((_, i) => {
            const a = (i / 22) * Math.PI * 2 + ruido(i) * 0.2;
            const r0 = 300 + t * 500 + ruido(i + 5) * 120;
            const r1 = r0 + 260 + ruido(i + 9) * 200;
            return <line key={i} x1={960 + Math.cos(a) * r0} y1={540 + Math.sin(a) * r0 * 0.62} x2={960 + Math.cos(a) * r1} y2={540 + Math.sin(a) * r1 * 0.62} stroke="#fff1c4" strokeWidth={9} strokeLinecap="round" opacity={0.7} />;
          })}
        </svg>
      </div>
    );
  }
  if (tipo === 'iris') {
    const r = lerp(0, 1150, suaveT(t));
    return (
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none', opacity: t < 0.97 ? 1 : 0}}>
        <circle cx={960} cy={540} r={r + 12} fill="none" stroke={TINTA} strokeWidth={16} />
        <circle cx={960} cy={540} r={r} fill="none" stroke="#ffd37a" strokeWidth={14} />
        <circle cx={960} cy={540} r={Math.max(0, r - 24)} fill="none" stroke="#fff1c4" strokeWidth={30} opacity={0.35} />
      </svg>
    );
  }
  if (tipo === 'grade_desce' || tipo === 'grade_sobe') {
    const e = suaveT(t);
    const y = tipo === 'grade_desce' ? 1080 * (1 - e) : 1080 * e;
    return (
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none'}}>
        <FaixaAssoalho y={y} />
      </div>
    );
  }
  if (tipo === 'chiado') {
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: pico * 0.6}}>
        <div style={{position: 'absolute', inset: 0, background: 'rgba(40,70,30,0.35)'}} />
        {Array.from({length: 14}).map((_, i) => (
          <div key={i} style={{position: 'absolute', left: (ruido(i + d * 7) - 0.5) * 200, top: ruido(i * 3 + d) * 1080, width: 2100, height: 12 + ruido(i + d) * 26, background: i % 2 ? 'rgba(255,215,122,0.45)' : 'rgba(200,255,190,0.35)'}} />
        ))}
        <div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.06) 0 2px, transparent 2px 6px)'}} />
      </div>
    );
  }
  if (tipo === 'alarme') {
    const flash = t > 0.42 && t < 0.62 ? 0.35 : 0;
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 50%, rgba(255,40,40,0.2) 30%, rgba(220,20,20,0.75) 100%)', opacity: pico * (d % 4 < 2 ? 1 : 0.6)}} />
        <div style={{position: 'absolute', inset: 0, background: '#fff', opacity: flash}} />
      </div>
    );
  }
  // porta: duas folhas de madeira fecham e abrem (cobre o corte com madeira, nunca com preto)
  const fch = t < 0.5 ? t * 2 : (1 - t) * 2;
  const e = 1 - Math.pow(1 - fch, 2);
  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: lerp(-980, 0, e), top: 0, width: 980, height: 1080, background: 'repeating-linear-gradient(90deg, #8a5a30 0 160px, #6b3f1f 160px 168px)', borderRight: `10px solid ${TINTA}`}} />
      <div style={{position: 'absolute', left: lerp(1920, 940, e), top: 0, width: 980, height: 1080, background: 'repeating-linear-gradient(90deg, #8a5a30 0 160px, #6b3f1f 160px 168px)', borderLeft: `10px solid ${TINTA}`}} />
    </div>
  );
};
