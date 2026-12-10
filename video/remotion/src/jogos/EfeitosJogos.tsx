// Efeitos de tela e transições próprias de "OS JOGOS DA INFÂNCIA" (base: EfeitosPorao, copiado e adaptado).
// Transições de 14 quadros, centradas no corte, com as duas cenas juntas (nunca tela preta):
// giz (apagador de lousa varrendo), zoom (títulos e placar), bandeirinha (troca de jogo: varal de bandeirinhas descendo)
// e moeda (íris dourada do cofrinho).
import React from 'react';
import {ruido} from '../porao/estilo';
import {clamp, FONTE_TJ, lerp, NomeEfeitoJ, OverJogos, pop, prog, Pt, TINTA_J} from './tiposJogos';

const TINTA = TINTA_J;
const FONTE_T = FONTE_TJ;

// tremor de câmera somado de todos os eventos da cena
export const tremorCenaJ = (over: OverJogos[], f: number): Pt => {
  let a = 0;
  for (const o of over) {
    const d = f - o.at;
    if (d < 0) continue;
    if (o.tipo === 'efeito') {
      if (o.nome === 'tremor' && d < Math.max(30, Math.min(o.dur, 60))) a = Math.max(a, 12 * (1 - d / Math.max(30, Math.min(o.dur, 60))) + 3);
      if ((o.nome === 'quebra' || o.nome === 'queda') && d < 16) a = Math.max(a, 16 * (1 - d / 16));
      if (o.nome === 'vira' && d < 10) a = Math.max(a, 7 * (1 - d / 10));
      if (o.nome === 'apito' && d < 14) a = Math.max(a, 4 * (1 - d / 14));
    }
    if (o.tipo === 'elimina' && d >= 8 && d < 22) a = Math.max(a, 10 * (1 - (d - 8) / 14));
    if (o.tipo === 'numero' && d < 12) a = Math.max(a, 9 * (1 - d / 12));
    if ((o.tipo === 'selo' || o.tipo === 'inscrito') && d < 5) a = Math.max(a, 3 * (1 - d / 5));
  }
  return {x: Math.sin(f * 2.31) * a, y: Math.cos(f * 1.87) * a * 0.8};
};

const TextoEfeito: React.FC<{texto: string; d: number; cor: string; top?: number; fs?: number; rot?: number}> = ({texto, d, cor, top = 300, fs = 130, rot = -5}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
    <div style={{fontFamily: FONTE_T, fontSize: fs, color: cor, WebkitTextStroke: `${fs * 0.055}px ${TINTA}`, paintOrder: 'stroke fill', transform: `scale(${pop(d, 9)}) rotate(${rot}deg)`, letterSpacing: 6, textShadow: `0 ${fs * 0.05}px 0 ${TINTA}`}}>{texto}</div>
  </div>
);

const NATURAL: Record<NomeEfeitoJ, number> = {tremor: 30, flash: 12, moedas: 46, apito: 30, vira: 30, desvira: 24, quebra: 30, revela: 26, queda: 30};

// Efeito na tela (o que acontece no cenário fica a cargo de cada cena). Overlay mais curto que a animação = acelera.
export const EfeitoJ: React.FC<{nome: NomeEfeitoJ; d: number; dur: number}> = (props) => {
  const nat = NATURAL[props.nome] ?? 30;
  const k = props.dur > 0 && props.dur < nat ? nat / props.dur : 1;
  return <EfeitoBase nome={props.nome} d={props.d * k} dur={props.dur * k} />;
};

const EfeitoBase: React.FC<{nome: NomeEfeitoJ; d: number; dur: number}> = ({nome, d, dur}) => {
  if (nome === 'flash') {
    if (d >= 12) return null;
    return <div style={{position: 'absolute', inset: 0, background: '#fffbe8', opacity: d < 3 ? 0.9 : 0.9 * (1 - (d - 3) / 9), pointerEvents: 'none'}} />;
  }
  if (nome === 'moedas') {
    if (d >= 46) return null;
    return (
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none'}}>
        {Array.from({length: 26}, (_, i) => {
          const x = 200 + ruido(i) * 1520;
          const v = 16 + ruido(i + 5) * 10;
          const y = -60 + (d - ruido(i + 7) * 14) * v;
          const esq = Math.abs(Math.cos(d / 3 + i));
          return y > -60 && y < 1140 ? (
            <g key={i} transform={`translate(${x} ${y}) scale(${0.4 + 0.6 * esq} 1)`}>
              <circle r={22} fill="#f7c948" stroke={TINTA} strokeWidth={4} />
              <circle r={13} fill="none" stroke="#d4a017" strokeWidth={3} />
            </g>
          ) : null;
        })}
      </svg>
    );
  }
  if (nome === 'apito') {
    if (d >= 30) return null;
    const sai = prog(d, 22, 30);
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 1 - sai}}>
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          {Array.from({length: 3}, (_, i) => {
            const r = 60 + ((d * 14 + i * 60) % 260);
            return <path key={i} d={`M${960 - r} ${430 - r * 0.25} Q960 ${430 - r * 0.7} ${960 + r} ${430 - r * 0.25}`} stroke="#fff6e0" strokeWidth={10} fill="none" strokeLinecap="round" opacity={1 - r / 320} />;
          })}
        </svg>
        <TextoEfeito texto="PRIIIII!" d={d} cor="#fff6e0" top={300} fs={120} />
      </div>
    );
  }
  if (nome === 'vira' || nome === 'desvira') {
    const vida = nome === 'vira' ? 30 : 24;
    if (d >= vida) return null;
    const sai = prog(d, vida - 8, vida);
    const verm = nome === 'vira';
    const pulsa = 0.5 + 0.5 * Math.sin(d * 0.7);
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 1 - sai}}>
        <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 40%, ${verm ? 'rgba(220,20,30,0.8)' : 'rgba(40,190,80,0.6)'} 100%)`, opacity: 0.5 + 0.4 * pulsa}} />
        <TextoEfeito texto={verm ? 'LUZ VERMELHA!' : 'LUZ VERDE!'} d={d} cor={verm ? '#ff5a4a' : '#7dff8a'} top={330} fs={110} />
      </div>
    );
  }
  if (nome === 'quebra') {
    if (d >= 30) return null;
    const sai = prog(d, 20, 30);
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 1 - sai}}>
        {d < 4 ? <div style={{position: 'absolute', inset: 0, background: '#fff', opacity: 0.8 * (1 - d / 4)}} /> : null}
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          {Array.from({length: 9}, (_, i) => {
            const a = (i / 9) * Math.PI * 2 + 0.3;
            const L = Math.min(1, d / 6) * (380 + ruido(i) * 260);
            const mx = 960 + Math.cos(a + 0.2) * L * 0.5;
            const my = 540 + Math.sin(a + 0.2) * L * 0.5;
            return <path key={i} d={`M960 540 L${mx} ${my} L${960 + Math.cos(a) * L} ${540 + Math.sin(a) * L}`} stroke="#ffffff" strokeWidth={6} fill="none" opacity={0.75} />;
          })}
        </svg>
        <TextoEfeito texto="CRACK!" d={d} cor="#fff6e0" top={360} fs={140} rot={6} />
      </div>
    );
  }
  if (nome === 'revela') {
    if (d >= 26) return null;
    const p = prog(d, 0, 18);
    return (
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none', opacity: 1 - prog(d, 18, 26)}}>
        {Array.from({length: 16}, (_, i) => {
          const a = (i / 16) * Math.PI * 2;
          const r0 = 80 + p * 300;
          const r1 = r0 + 120 * (1 - p);
          return <line key={i} x1={960 + Math.cos(a) * r0} y1={620 + Math.sin(a) * r0 * 0.7} x2={960 + Math.cos(a) * r1} y2={620 + Math.sin(a) * r1 * 0.7} stroke="#fff3a0" strokeWidth={12 * (1 - p) + 2} strokeLinecap="round" />;
        })}
      </svg>
    );
  }
  if (nome === 'queda') {
    if (d >= 30) return null;
    return <TextoEfeito texto="PLOFT!" d={d - 4} cor="#ffc93c" top={420} fs={150} rot={-8} />;
  }
  // tremor: poeira de giz caindo (o chacoalhão vem de tremorCenaJ)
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
        return y > -20 ? <circle key={i} cx={x + Math.sin((d + i) / 5) * 6} cy={y} r={r} fill="#fff6e0" opacity={0.6} /> : null;
      })}
    </svg>
  );
};

// ---------- TRANSIÇÕES ----------
export type TipoTransJ = 'giz' | 'giz_esq' | 'zoom' | 'bandeirinha' | 'moeda';
export const DUR_TRANS_J = 14;
export const MEIA_TRANS_J = DUR_TRANS_J / 2;
export type EstiloTransJ = {fora?: React.CSSProperties; dentro?: React.CSSProperties};

const suaveT = (t: number) => {
  const x = clamp(t, 0, 1);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
const xGiz = (t: number, dir: number) => (dir > 0 ? lerp(-260, 2180, suaveT(t)) : lerp(2180, -260, suaveT(t)));
const yBand = (t: number) => lerp(-120, 1220, suaveT(t));

export const estiloEntraJ = (tipo: TipoTransJ, t: number): EstiloTransJ => {
  if (t >= 1) return {};
  const e = suaveT(t);
  switch (tipo) {
    case 'giz':
      return {fora: {clipPath: `inset(0 ${clamp(1920 - xGiz(t, 1), 0, 1920)}px 0 0)`}};
    case 'giz_esq':
      return {fora: {clipPath: `inset(0 0 0 ${clamp(xGiz(t, -1), 0, 1920)}px)`}};
    case 'zoom':
      return {fora: {opacity: clamp((t - 0.22) / 0.45, 0, 1)}, dentro: {transform: `scale(${lerp(1.28, 1, e)})`, transformOrigin: '50% 50%'}};
    case 'bandeirinha':
      return {fora: {clipPath: `inset(0 0 ${clamp(1080 - yBand(t), 0, 1080)}px 0)`}};
    case 'moeda':
      return {fora: {clipPath: `circle(${Math.round(lerp(0, 1150, e))}px at 960px 540px)`}};
    default:
      return {};
  }
};

export const estiloSaiJ = (tipo: TipoTransJ, t: number): EstiloTransJ => {
  if (t <= 0) return {};
  const e = suaveT(t);
  switch (tipo) {
    case 'zoom':
      return {dentro: {transform: `scale(${lerp(1, 1.4, e)})`, transformOrigin: '50% 50%'}};
    case 'moeda':
      return {dentro: {transform: `scale(${lerp(1, 1.08, e)}) rotate(${e * 3}deg)`, transformOrigin: '50% 50%'}};
    case 'giz':
      return {dentro: {transform: `translateX(${70 * e}px)`}};
    case 'giz_esq':
      return {dentro: {transform: `translateX(${-70 * e}px)`}};
    case 'bandeirinha':
      return {dentro: {transform: `translateY(${60 * e}px)`}};
    default:
      return {};
  }
};

// apagador de lousa (feltro + madeira) — fora de uso desde a R4
export const Apagador: React.FC = () => (
  <svg width={300} height={1300} viewBox="0 0 300 1300" style={{display: 'block'}}>
    <rect x={40} y={0} width={220} height={1300} rx={30} fill="#8a5530" stroke={TINTA} strokeWidth={12} />
    <rect x={60} y={20} width={60} height={1260} rx={20} fill="#a86d3c" opacity={0.7} />
    <rect x={180} y={0} width={110} height={1300} rx={18} fill="#3a3f47" stroke={TINTA} strokeWidth={10} />
    {Array.from({length: 26}, (_, i) => <line key={i} x1={190} y1={30 + i * 48} x2={280} y2={30 + i * 48} stroke="#4b4f58" strokeWidth={6} />)}
  </svg>
);

export const TransicaoJ: React.FC<{tipo: TipoTransJ; d: number}> = ({tipo, d}) => {
  const t = clamp(d / DUR_TRANS_J, 0, 1);
  const pico = Math.sin(Math.PI * t);
  if (tipo === 'giz' || tipo === 'giz_esq') {
    const dir = tipo === 'giz_esq' ? -1 : 1;
    const x = xGiz(t, dir);
    return (
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none'}}>
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: pico}}>
          {Array.from({length: 40}, (_, i) => {
            const y = ruido(i) * 1080;
            const dx = ruido(i + 3) * 260 + 40;
            return <circle key={i} cx={x - dir * dx} cy={y + Math.sin(d + i) * 10} r={4 + ruido(i + 8) * 10} fill="#fff6e0" opacity={0.55} />;
          })}
        </svg>
        {/* R4: sem o apagador de madeira (parecia um poste cruzando a tela); só a borda de giz */}
        <div style={{position: 'absolute', left: x - 70, top: 0, width: 140, height: 1080, opacity: pico, background: `linear-gradient(${dir > 0 ? 90 : 270}deg, rgba(255,246,224,0) 0%, rgba(255,246,224,0.85) 70%, rgba(255,246,224,0) 100%)`}} />
      </div>
    );
  }
  if (tipo === 'zoom') {
    return (
      <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 960px 540px, rgba(255,230,180,0.45), rgba(255,230,180,0) 60%)', opacity: pico * 0.8}} />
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
  if (tipo === 'bandeirinha') {
    const y = yBand(t);
    const cores = ['#e2403a', '#ffc93c', '#3c7ddc', '#4fb35a', '#ec4899', '#f97316'];
    return (
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none', overflow: 'visible'}}>
        {[0, 1].map((fila) => {
          const yy = y - fila * 90;
          const n = 14;
          return (
            <g key={fila}>
              <path d={`M-40 ${yy} Q960 ${yy + 70} 1960 ${yy}`} stroke={TINTA} strokeWidth={8} fill="none" />
              {Array.from({length: n}, (_, i) => {
                const u = (i + 0.5) / n;
                const x = -40 + u * 2000;
                const yc = yy + 70 * 4 * u * (1 - u) * 0.5;
                const bal = Math.sin(d / 2 + i + fila) * 8;
                return <path key={i} d={`M${x - 52} ${yc} L${x + 52} ${yc} L${x + bal} ${yc + 120} Z`} fill={cores[(i + fila * 2) % cores.length]} stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />;
              })}
            </g>
          );
        })}
      </svg>
    );
  }
  // moeda: anel dourado abrindo do centro
  const r = lerp(0, 1150, suaveT(t));
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none', opacity: t < 0.97 ? 1 : 0}}>
      <circle cx={960} cy={540} r={r + 14} fill="none" stroke={TINTA} strokeWidth={18} />
      <circle cx={960} cy={540} r={r} fill="none" stroke="#f7c948" strokeWidth={18} />
      <circle cx={960} cy={540} r={Math.max(0, r - 22)} fill="none" stroke="#d4a017" strokeWidth={6} strokeDasharray="14 10" />
    </svg>
  );
};
