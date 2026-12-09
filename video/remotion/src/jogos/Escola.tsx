// Peças da ESCOLA ABANDONADA (cartoon, fim de tarde) reaproveitadas pelos cenários dos jogos.
// Céu de pôr do sol, prédio com pintura descascada, bandeirinhas rasgadas, amarelinha, bebedouro, escorregador,
// pneus pintados, desenhos de criança, árvore, folhas voando, pombo, raios de sol e vinheta.
// Luz: sol baixo à DIREITA (rim laranja à direita, sombras longas para a esquerda).
import React, {useId} from 'react';
import {ESC, FONTE, FONTE_T, ruido, TINTA} from './base';
import {fabricaForma} from './Forma';

const usaBase = (p: string) => p + useId().replace(/[^a-zA-Z0-9]/g, '');

// ---------- céu ----------
export const CeuTarde: React.FC<{frame: number; horizonte?: number; solX?: number; solY?: number; nuvens?: boolean; passaros?: boolean}> = ({frame, horizonte = 520, solX = 1600, solY, nuvens = true, passaros = true}) => {
  const b = usaBase('ceu');
  const sy = solY ?? horizonte - 70;
  return (
    <g>
      <defs>
        <linearGradient id={b + 'g'} x1="0" y1="0" x2="0" y2={horizonte} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={ESC.ceu1} />
          <stop offset="0.45" stopColor={ESC.ceu2} />
          <stop offset="0.8" stopColor={ESC.ceu3} />
          <stop offset="1" stopColor={ESC.ceu4} />
        </linearGradient>
        <radialGradient id={b + 's'} cx={solX} cy={sy} r={420} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#fff6d0" stopOpacity="0.95" />
          <stop offset="0.25" stopColor="#ffd38a" stopOpacity="0.55" />
          <stop offset="1" stopColor="#ff9c5b" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect x={-20} y={-20} width={1960} height={horizonte + 40} fill={`url(#${b}g)`} />
      <circle cx={solX} cy={sy} r={420} fill={`url(#${b}s)`} />
      <circle cx={solX} cy={sy} r={78 + Math.sin(frame / 20) * 2} fill={ESC.sol} stroke="#ffcf7a" strokeWidth={6} />
      {/* faixas de luz no sol (cartoon) */}
      <path d={`M${solX - 70} ${sy + 18} L${solX + 70} ${sy + 18} M${solX - 60} ${sy + 38} L${solX + 60} ${sy + 38}`} stroke="#ffb86a" strokeWidth={8} strokeLinecap="round" opacity={0.6} />
      {nuvens &&
        [0, 1, 2, 3, 4].map((i) => {
          const nx = ((ruido(i * 7) * 2200 + frame * (0.25 + ruido(i) * 0.3)) % 2300) - 200;
          const ny = 70 + ruido(i * 3) * (horizonte - 260);
          const s = 0.7 + ruido(i * 11) * 0.8;
          return (
            <g key={i} transform={`translate(${nx} ${ny}) scale(${s})`} opacity={0.9}>
              <path d="M-120 30 Q-130 -6 -86 -4 Q-80 -40 -36 -34 Q-14 -64 24 -44 Q60 -60 78 -26 Q128 -28 124 14 Q130 38 96 38 L-96 40 Q-126 42 -120 30 Z" fill="#ffc7a8" stroke="#c2557a" strokeWidth={4} strokeLinejoin="round" />
              <path d="M-100 34 L100 32 Q110 22 96 18 L-90 20 Z" fill="#e98a8a" opacity={0.6} />
              <path d="M-60 -10 Q-40 -26 -20 -22 M20 -36 Q40 -44 56 -30" stroke="#fff0dc" strokeWidth={4} fill="none" strokeLinecap="round" />
            </g>
          );
        })}
      {passaros &&
        [0, 1, 2].map((i) => {
          const px = ((frame * (1.6 + i * 0.3) + i * 500) % 2200) - 140;
          const py = 120 + i * 46 + Math.sin(frame / 14 + i) * 10;
          const asa = Math.sin(frame / 3 + i * 2) * 8;
          return <path key={i} d={`M${px - 16} ${py - asa} Q${px - 8} ${py - 6} ${px} ${py} Q${px + 8} ${py - 6} ${px + 16} ${py - asa}`} stroke="#3b2340" strokeWidth={4} fill="none" strokeLinecap="round" />;
        })}
    </g>
  );
};

// ---------- desenhos de criança (giz de cera) ----------
export type TipoDesenho = 'sol' | 'casa' | 'bonecos' | 'arcoiris' | 'flor' | 'gato';
export const DesenhoCrianca: React.FC<{x: number; y: number; tipo: TipoDesenho; s?: number; rot?: number; papel?: boolean}> = ({x, y, tipo, s = 1, rot = 0, papel = true}) => {
  const giz = {fill: 'none', strokeWidth: 5, strokeLinecap: 'round', strokeLinejoin: 'round'} as const;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      {papel && (
        <g>
          <path d="M-70 -60 L70 -64 L74 58 L-66 62 Z" fill="#fbf3dc" stroke={TINTA} strokeWidth={4} strokeLinejoin="round" />
          <path d="M40 -63 L70 -64 L72 -34 Z" fill="#e6d8b4" stroke={TINTA} strokeWidth={3} strokeLinejoin="round" />
          <rect x={-10} y={-72} width={22} height={14} fill="#e9d48a" opacity={0.85} transform="rotate(-6)" />
        </g>
      )}
      {tipo === 'sol' && (
        <g>
          <circle cx={0} cy={0} r={26} {...giz} stroke="#f59e0b" fill="#fde68a" />
          {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => {
            const a = (i / 8) * Math.PI * 2;
            return <path key={i} d={`M${Math.cos(a) * 34} ${Math.sin(a) * 34} L${Math.cos(a) * 48} ${Math.sin(a) * 48}`} {...giz} stroke="#f59e0b" />;
          })}
          <circle cx={-9} cy={-5} r={3} fill="#3b2a1c" /><circle cx={9} cy={-5} r={3} fill="#3b2a1c" />
          <path d="M-10 8 Q0 16 10 8" {...giz} strokeWidth={3.4} stroke="#3b2a1c" />
        </g>
      )}
      {tipo === 'casa' && (
        <g>
          <path d="M-40 40 L-40 -4 L40 -4 L40 40 Z" {...giz} stroke="#dc2626" />
          <path d="M-50 -2 L0 -44 L50 -2" {...giz} stroke="#7c3aed" />
          <path d="M-10 40 L-10 14 L10 14 L10 40" {...giz} stroke="#2563eb" />
          <path d="M20 4 L32 4 L32 16 L20 16 Z" {...giz} stroke="#16a34a" />
          <path d="M28 -30 L28 -50 L38 -50 L38 -22" {...giz} stroke="#57534e" />
        </g>
      )}
      {tipo === 'bonecos' && (
        <g>
          {[-36, 0, 36].map((bx, i) => (
            <g key={i} stroke={['#2563eb', '#db2777', '#16a34a'][i]} {...giz}>
              <circle cx={bx} cy={-22} r={11} fill="none" />
              <path d={`M${bx} -11 L${bx} 18 M${bx} 18 L${bx - 10} 40 M${bx} 18 L${bx + 10} 40 M${bx - 16} 0 L${bx + 16} 0`} />
            </g>
          ))}
          <path d="M-60 46 L60 46" {...giz} stroke="#65a30d" />
        </g>
      )}
      {tipo === 'arcoiris' && (
        <g>
          {['#ef4444', '#f59e0b', '#facc15', '#22c55e', '#3b82f6', '#8b5cf6'].map((c, i) => (
            <path key={c} d={`M${-54 + i * 7} 30 A${54 - i * 7} ${54 - i * 7} 0 0 1 ${54 - i * 7} 30`} {...giz} stroke={c} />
          ))}
          <path d="M-62 34 q10 -12 20 0 q10 -12 20 0 M42 34 q10 -12 20 0" {...giz} stroke="#93c5fd" />
        </g>
      )}
      {tipo === 'flor' && (
        <g>
          <path d="M0 50 L0 0 M0 30 Q-20 20 -24 30" {...giz} stroke="#16a34a" />
          {[0, 72, 144, 216, 288].map((a) => (
            <circle key={a} cx={Math.cos((a * Math.PI) / 180) * 16} cy={-14 + Math.sin((a * Math.PI) / 180) * 16} r={11} {...giz} stroke="#ec4899" />
          ))}
          <circle cx={0} cy={-14} r={8} fill="#fde047" stroke="#f59e0b" strokeWidth={4} />
        </g>
      )}
      {tipo === 'gato' && (
        <g>
          <path d="M-30 40 Q-34 0 0 -4 Q34 0 30 40 Z M-24 -2 L-20 -30 L-6 -8 M24 -2 L20 -30 L6 -8" {...giz} stroke="#f97316" />
          <circle cx={-10} cy={12} r={3} fill="#3b2a1c" /><circle cx={10} cy={12} r={3} fill="#3b2a1c" />
          <path d="M-40 18 L-18 20 M40 18 L18 20 M30 34 Q54 30 50 6" {...giz} strokeWidth={3.4} stroke="#f97316" />
        </g>
      )}
    </g>
  );
};

// ---------- bandeirinhas de festa junina (velhas, algumas rasgadas) ----------
export const Bandeirinhas: React.FC<{x1: number; y1: number; x2: number; y2: number; frame: number; n?: number; flecha?: number; semente?: number}> = ({x1, y1, x2, y2, frame, n = 16, flecha = 60, semente = 0}) => {
  const cores = ['#e2403a', '#ffc93c', '#3c7ddc', '#4fb35a', '#ec4899', '#f97316'];
  const pt = (t: number) => ({x: x1 + (x2 - x1) * t, y: y1 + (y2 - y1) * t + Math.sin(t * Math.PI) * flecha + Math.sin(frame / 20 + t * 4) * 3});
  const pts = Array.from({length: 33}, (_, i) => pt(i / 32));
  return (
    <g>
      <path d={pts.map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(' ')} stroke={TINTA} strokeWidth={3} fill="none" />
      {Array.from({length: n}, (_, i) => {
        const t = (i + 0.5) / n;
        const p = pt(t);
        if (ruido(i + semente * 31) < 0.1) return null; // caiu
        const rasgada = ruido(i * 3 + semente) < 0.2;
        const c = cores[Math.floor(ruido(i * 5 + semente) * cores.length)];
        const bal = Math.sin(frame / 9 + i * 1.3) * 7;
        return (
          <g key={i} transform={`translate(${p.x} ${p.y}) rotate(${bal})`}>
            <path d={rasgada ? 'M-14 0 L14 0 L14 22 L6 18 L2 30 L-4 22 L-14 34 Z' : 'M-14 0 L14 0 L14 34 L0 24 L-14 34 Z'} fill={c} stroke={TINTA} strokeWidth={2.6} strokeLinejoin="round" />
            <path d="M-10 4 L-10 26" stroke="#ffffff" strokeWidth={2.4} opacity={0.35} />
          </g>
        );
      })}
    </g>
  );
};

// ---------- amarelinha de giz (deitada no chão; achatar com sy) ----------
export const Amarelinha: React.FC<{x: number; y: number; s?: number; sy?: number; rot?: number; apagada?: number}> = ({x, y, s = 1, sy = 0.42, rot = 0, apagada = 0}) => {
  const caixas: [number, number, string][] = [[0, 0, '1'], [0, -1, '2'], [0, -2, '3'], [-0.5, -3, '4'], [0.5, -3, '5'], [0, -4, '6'], [-0.5, -5, '7'], [0.5, -5, '8'], [0, -6, '9']];
  const L0 = 90;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s} ${s * sy})`} opacity={0.9 - apagada * 0.5}>
      {caixas.map(([cx, cy, n]) => (
        <g key={n}>
          <rect x={cx * L0 - L0 / 2} y={cy * L0 - L0} width={L0} height={L0} fill="none" stroke={ESC.giz} strokeWidth={7} strokeLinejoin="round" strokeDasharray={n === '6' ? '60 10 200 14' : undefined} />
          <text x={cx * L0} y={cy * L0 - L0 / 2 + 22} fontFamily={FONTE_T} fontSize={58} textAnchor="middle" fill={ESC.giz} opacity={0.9}>{n}</text>
        </g>
      ))}
      <path d={`M${-L0} ${-6 * L0 - L0} Q0 ${-8.4 * L0} ${L0} ${-6 * L0 - L0} Z`} fill="none" stroke={ESC.giz} strokeWidth={7} />
      <text x={0} y={-7.3 * L0} fontFamily={FONTE_T} fontSize={52} textAnchor="middle" fill={ESC.giz}>CÉU</text>
      <circle cx={-0.5 * L0} cy={-3.5 * L0} r={12} fill="#6b7280" stroke={TINTA} strokeWidth={4} />
    </g>
  );
};

// ---------- bebedouro de inox com gota pingando ----------
export const Bebedouro: React.FC<{x: number; y: number; s?: number; frame: number}> = ({x, y, s = 1, frame}) => {
  const {F} = fabricaForma(usaBase('beb'));
  const f = (frame % 40) / 40;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={-30} cy={0} rx={90} ry={12} fill={ESC.sombraLonga} />
      {F('M-40 -150 L40 -150 L34 0 L-34 0 Z', '#b9c2cc', {rim: 20, dx: 10, sh: '#8a939e'})}
      {F('M-62 -190 L62 -190 L56 -150 L-56 -150 Z', '#dfe5ea', {rim: 40, dx: 10, sh: '#a3acb6'})}
      <ellipse cx={0} cy={-186} rx={48} ry={9} fill="#6b7682" stroke={TINTA} strokeWidth={4} />
      <path d="M8 -192 q0 -14 10 -14 l6 0" stroke={TINTA} strokeWidth={9} fill="none" strokeLinecap="round" />
      <path d="M8 -192 q0 -14 10 -14 l6 0" stroke="#dfe5ea" strokeWidth={4} fill="none" strokeLinecap="round" />
      <rect x={-24} y={-132} width={48} height={30} rx={4} fill="#f3e6c4" stroke={TINTA} strokeWidth={3} />
      <text x={0} y={-112} fontFamily={FONTE} fontWeight={800} fontSize={11} textAnchor="middle" fill="#7a1f1f">ÁGUA</text>
      <path d="M-20 -60 l30 10 M-18 -46 l18 6" stroke="#ffffff" strokeWidth={3} opacity={0.6} strokeLinecap="round" />
      <path d="M-26 -20 q6 -10 14 -4 q4 10 -6 12 Z" fill={ESC.ferrugem} opacity={0.8} />
      {f < 0.7 && <path d={`M24 ${-198 + f * 30} q-5 8 0 12 q5 -4 0 -12 Z`} fill="#9fd6e8" stroke={TINTA} strokeWidth={2} />}
      <ellipse cx={-50} cy={2} rx={26} ry={6} fill="#9fd6e8" opacity={0.6} stroke={TINTA} strokeWidth={2} />
    </g>
  );
};

// ---------- escorregador velho ----------
export const Escorregador: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => {
  const {F} = fabricaForma(usaBase('esc'));
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d="M-160 0 L180 0 L210 14 L-190 14 Z" fill={ESC.sombraLonga} />
      {/* escada */}
      <path d="M-120 0 L-80 -260 M-60 0 L-20 -260" stroke={TINTA} strokeWidth={14} strokeLinecap="round" />
      <path d="M-120 0 L-80 -260 M-60 0 L-20 -260" stroke="#3c7ddc" strokeWidth={8} strokeLinecap="round" />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <path key={i} d={`M${-114 + i * 6.4} ${-38 - i * 40} L${-54 + i * 6.4} ${-38 - i * 40}`} stroke={TINTA} strokeWidth={8} strokeLinecap="round" />
      ))}
      {/* plataforma */}
      {F('M-96 -272 L10 -272 L10 -252 L-96 -252 Z', '#e2403a', {rim: -10, dx: 8, sw: 5})}
      <path d="M-90 -272 L-90 -320 L6 -320 L6 -272" stroke={TINTA} strokeWidth={8} fill="none" strokeLinejoin="round" />
      <path d="M-90 -272 L-90 -320 L6 -320 L6 -272" stroke="#ffc93c" strokeWidth={4} fill="none" strokeLinejoin="round" />
      {/* rampa */}
      {F('M0 -272 Q60 -250 120 -110 Q150 -40 210 -20 L210 4 Q140 0 100 -90 Q50 -230 -4 -248 Z', '#ffc93c', {rim: 90, dx: 10, sh: '#d39a24'})}
      <path d="M20 -250 Q70 -220 110 -120 Q140 -50 200 -24" stroke="#fff1b0" strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.7} />
      <path d="M60 -170 q10 6 6 18 M150 -40 q12 2 14 12" stroke={ESC.ferrugem} strokeWidth={6} strokeLinecap="round" fill="none" />
      <path d="M100 -90 L104 0 M190 -16 L192 0" stroke={TINTA} strokeWidth={8} strokeLinecap="round" />
    </g>
  );
};

// ---------- pneus pintados meio enterrados ----------
export const Pneus: React.FC<{x: number; y: number; s?: number; n?: number}> = ({x, y, s = 1, n = 5}) => {
  const cores = ['#e2403a', '#ffc93c', '#3c7ddc', '#4fb35a', '#ec4899', '#f97316'];
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {Array.from({length: n}, (_, i) => {
        const px = i * 74;
        const c = cores[i % cores.length];
        return (
          <g key={i}>
            <path d={`M${px - 38} 0 A38 46 0 0 1 ${px + 38} 0 Z`} fill="#2b2f36" stroke={TINTA} strokeWidth={5} />
            <path d={`M${px - 38} 0 A38 46 0 0 1 ${px + 38} 0 L${px + 22} 0 A22 28 0 0 0 ${px - 22} 0 Z`} fill={c} stroke={TINTA} strokeWidth={4} />
            <path d={`M${px - 26} -24 Q${px - 10} -40 ${px + 8} -40`} stroke="#ffffff" strokeWidth={4} opacity={0.45} fill="none" strokeLinecap="round" />
            {ruido(i * 9) < 0.5 && <path d={`M${px + 10} -30 l6 10 l-8 4`} stroke="#2b2f36" strokeWidth={5} fill="none" />}
          </g>
        );
      })}
    </g>
  );
};

// ---------- árvore com folhas balançando ----------
export const Arvore: React.FC<{x: number; y: number; s?: number; frame: number; seca?: boolean}> = ({x, y, s = 1, frame, seca = false}) => {
  const {F} = fabricaForma(usaBase('arv'));
  const bal = Math.sin(frame / 30) * 2;
  const copa: [number, number, number][] = [[-90, -330, 80], [0, -380, 96], [90, -320, 82], [-40, -270, 74], [56, -260, 70], [-130, -260, 56], [130, -250, 58]];
  const c1 = seca ? '#b8743a' : '#5d8a3a';
  const c2 = seca ? '#8a4f24' : '#3f6a2a';
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={-120} cy={4} rx={200} ry={20} fill={ESC.sombraLonga} />
      {F('M-30 0 Q-20 -120 -26 -240 L-60 -300 L-44 -306 L-10 -262 L6 -330 L22 -326 L16 -250 L56 -296 L68 -286 L28 -226 Q22 -110 34 0 Z', '#7a4a28', {rim: 10, dx: 10, sw: 5})}
      <path d="M-8 -60 q8 -10 4 -24 M10 -140 q-6 -10 0 -20" stroke="#4a2c18" strokeWidth={4} fill="none" strokeLinecap="round" />
      <g transform={`rotate(${bal} 0 -200)`}>
        {copa.map(([cx, cy, r], i) => <circle key={'o' + i} cx={cx} cy={cy} r={r + 6} fill={TINTA} />)}
        {copa.map(([cx, cy, r], i) => <circle key={'s' + i} cx={cx} cy={cy} r={r} fill={c2} />)}
        {copa.map(([cx, cy, r], i) => <circle key={'f' + i} cx={cx + 12} cy={cy - 10} r={r - 12} fill={c1} />)}
        {copa.map(([cx, cy, r], i) => <path key={'r' + i} d={`M${cx + r * 0.3} ${cy - r * 0.7} Q${cx + r * 0.8} ${cy - r * 0.4} ${cx + r * 0.8} ${cy + r * 0.1}`} stroke="#ffb86a" strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.7} />)}
      </g>
    </g>
  );
};

// ---------- folhas secas voando (anima com o frame) ----------
export const Folhas: React.FC<{frame: number; n?: number; x0?: number; x1?: number; y0?: number; y1?: number; semente?: number}> = ({frame, n = 10, x0 = 0, x1 = 1920, y0 = 200, y1 = 1000, semente = 0}) => (
  <g>
    {Array.from({length: n}, (_, i) => {
      const r = ruido(i * 13 + semente);
      const vel = 1.2 + r * 2.2;
      const span = x1 - x0 + 200;
      const fx = x0 - 100 + ((frame * vel + r * span) % span);
      const fy = y0 + ruido(i * 7 + semente) * (y1 - y0) + Math.sin(frame / 12 + i) * 24;
      const rot = frame * (3 + r * 4) + i * 40;
      const cor = ['#c2662d', '#e0a526', '#9a4a1c', '#d98b3a'][i % 4];
      return (
        <g key={i} transform={`translate(${1920 - fx} ${fy}) rotate(${rot}) scale(${0.7 + r * 0.6} ${0.4 + 0.6 * Math.abs(Math.sin(frame / 8 + i))})`}>
          <path d="M-14 0 Q0 -12 14 0 Q0 12 -14 0 Z" fill={cor} stroke={TINTA} strokeWidth={2.6} />
          <path d="M-12 0 L12 0" stroke={TINTA} strokeWidth={1.6} />
        </g>
      );
    })}
  </g>
);

// ---------- pombo bicando ----------
export const Pombo: React.FC<{x: number; y: number; s?: number; frame: number; virado?: boolean}> = ({x, y, s = 1, frame, virado = false}) => {
  const bica = (frame % 50) < 8 ? 14 : 0;
  return (
    <g transform={`translate(${x} ${y}) scale(${virado ? -s : s} ${s})`}>
      <ellipse cx={0} cy={2} rx={30} ry={6} fill={ESC.sombraLonga} />
      <path d="M-6 0 L-8 -12 M6 0 L4 -12" stroke="#e86a4a" strokeWidth={4} strokeLinecap="round" />
      <path d="M-34 -24 Q-30 -44 0 -42 Q26 -40 26 -22 Q20 -10 0 -10 Q-24 -10 -34 -24 Z" fill="#8a93a6" stroke={TINTA} strokeWidth={4} strokeLinejoin="round" />
      <path d="M-30 -26 L-48 -30 L-34 -18 Z" fill="#6b7389" stroke={TINTA} strokeWidth={3} strokeLinejoin="round" />
      <path d="M-14 -36 Q0 -30 10 -36" stroke="#6b7389" strokeWidth={4} fill="none" />
      <g transform={`translate(18 ${-38 + bica}) rotate(${bica * 2})`}>
        <circle cx={6} cy={-6} r={12} fill="#8a93a6" stroke={TINTA} strokeWidth={4} />
        <path d="M0 4 Q6 10 12 4" stroke="#5aa58a" strokeWidth={4} fill="none" />
        <circle cx={10} cy={-8} r={3} fill="#ff7a2a" stroke={TINTA} strokeWidth={1.6} />
        <path d="M16 -4 L26 -2 L16 2 Z" fill="#e0a526" stroke={TINTA} strokeWidth={2} strokeLinejoin="round" />
      </g>
    </g>
  );
};

// ---------- raios de sol entrando pela direita ----------
export const RaiosSol: React.FC<{frame: number; x?: number; y?: number; op?: number}> = ({frame, x = 2000, y = 200, op = 1}) => {
  const b = usaBase('rai');
  return (
    <g opacity={op}>
      <defs>
        <linearGradient id={b} x1={x} y1={y} x2={x - 1600} y2={y + 700} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#ffe2a0" stopOpacity="0.5" />
          <stop offset="1" stopColor="#ffe2a0" stopOpacity="0" />
        </linearGradient>
      </defs>
      {[0, 1, 2, 3].map((i) => {
        const a = 0.42 + i * 0.12 + Math.sin(frame / 50 + i) * 0.015;
        const larg = 0.035 + ruido(i) * 0.03;
        const L = 2400;
        return (
          <path key={i} d={`M${x} ${y} L${x - Math.cos(a - larg) * L} ${y + Math.sin(a - larg) * L} L${x - Math.cos(a + larg) * L} ${y + Math.sin(a + larg) * L} Z`} fill={`url(#${b})`} opacity={0.5 + 0.2 * Math.sin(frame / 25 + i * 2)} />
        );
      })}
    </g>
  );
};

// ---------- vinheta (escurece as bordas, calor no centro) ----------
export const Vinheta: React.FC<{forca?: number; cor?: string}> = ({forca = 0.55, cor = '#2a0f2a'}) => {
  const b = usaBase('vin');
  return (
    <g>
      <defs>
        <radialGradient id={b} cx={960} cy={560} r={1150} gradientUnits="userSpaceOnUse">
          <stop offset="0.55" stopColor={cor} stopOpacity="0" />
          <stop offset="1" stopColor={cor} stopOpacity={forca} />
        </radialGradient>
      </defs>
      <rect x={0} y={0} width={1920} height={1080} fill={`url(#${b})`} />
    </g>
  );
};

// ---------- prédio da escola (fachada com pintura descascada) ----------
export const PredioEscola: React.FC<{x: number; y: number; w: number; h: number; frame: number; nome?: boolean; janelas?: number}> = ({x, y, w, h, frame, nome = true, janelas = 6}) => {
  const {F, ret} = fabricaForma(usaBase('pre'));
  const jw = Math.min(150, (w - 80) / janelas - 30);
  const jh = h * 0.36;
  const faixaY = y + h * 0.72;
  return (
    <g>
      {F(ret(x, y, w, h, 6), ESC.muro, {rim: x + w - 60, dx: 18, sh: ESC.muroSombra})}
      {/* telhado */}
      {F(`M${x - 30} ${y + 8} L${x + w + 30} ${y + 8} L${x + w - 10} ${y - 46} L${x + 10} ${y - 46} Z`, '#a4532a', {rim: x + w - 80, dx: 14})}
      {Array.from({length: Math.floor(w / 40)}, (_, i) => (
        <path key={i} d={`M${x + 20 + i * 40} ${y - 42} L${x + 6 + i * 40} ${y + 4}`} stroke="#7a3a1c" strokeWidth={3} />
      ))}
      {/* barra verde de escola */}
      <rect x={x} y={faixaY} width={w} height={h - (faixaY - y)} fill={ESC.muroFaixa} stroke={TINTA} strokeWidth={5} />
      <path d={`M${x} ${faixaY + 10} L${x + w} ${faixaY + 10}`} stroke={ESC.muroFaixaSombra} strokeWidth={6} />
      {/* janelas */}
      {Array.from({length: janelas}, (_, i) => {
        const jx = x + 50 + i * ((w - 100) / janelas) + ((w - 100) / janelas - jw) / 2;
        const jy = y + h * 0.18;
        const quebrada = ruido(i * 3.3) < 0.35;
        const tabua = ruido(i * 7.1) < 0.25;
        return (
          <g key={i}>
            <rect x={jx - 8} y={jy - 8} width={jw + 16} height={jh + 16} fill="#a7836a" stroke={TINTA} strokeWidth={4} />
            <rect x={jx} y={jy} width={jw} height={jh} fill="#3b2a4a" stroke={TINTA} strokeWidth={4} />
            <path d={`M${jx} ${jy + jh * 0.55} L${jx + jw} ${jy + jh * 0.25} L${jx + jw} ${jy} L${jx + jw * 0.6} ${jy} Z`} fill="#ffb27a" opacity={0.35} />
            <path d={`M${jx + jw / 2} ${jy} L${jx + jw / 2} ${jy + jh} M${jx} ${jy + jh / 2} L${jx + jw} ${jy + jh / 2}`} stroke="#5a4636" strokeWidth={6} />
            {quebrada && <path d={`M${jx + jw * 0.1} ${jy + jh * 0.1} l${jw * 0.18} ${jh * 0.12} l-${jw * 0.06} ${jh * 0.14} l${jw * 0.16} ${jh * 0.06}`} stroke="#e8f4ff" strokeWidth={3} fill="none" />}
            {tabua && (
              <g>
                <rect x={jx - 14} y={jy + jh * 0.3} width={jw + 28} height={22} fill="#8a5a30" stroke={TINTA} strokeWidth={4} transform={`rotate(-12 ${jx + jw / 2} ${jy + jh * 0.3})`} />
                <rect x={jx - 14} y={jy + jh * 0.62} width={jw + 28} height={22} fill="#7a4a28" stroke={TINTA} strokeWidth={4} transform={`rotate(10 ${jx + jw / 2} ${jy + jh * 0.62})`} />
              </g>
            )}
            <path d={`M${jx - 8} ${jy + jh + 8} L${jx + jw + 8} ${jy + jh + 8}`} stroke="#ffffff" strokeWidth={4} opacity={0.4} />
          </g>
        );
      })}
      {/* pintura descascada mostrando tijolo */}
      {[0, 1, 2, 3, 4].map((i) => {
        const px = x + 60 + ruido(i * 5.5) * (w - 160);
        const py = y + h * (0.6 + ruido(i * 2.2) * 0.1);
        return (
          <g key={i}>
            <path d={`M${px} ${py} q20 -16 46 -6 q22 4 26 22 q-10 18 -36 14 q-30 2 -36 -30 Z`} fill={ESC.tijolo} stroke={TINTA} strokeWidth={3} />
            <path d={`M${px + 8} ${py + 4} l50 0 M${px + 18} ${py + 16} l40 0 M${px + 30} ${py + 4} l0 12`} stroke={ESC.tijoloEsc} strokeWidth={3} />
          </g>
        );
      })}
      {/* manchas de infiltração escorrendo */}
      {[0.15, 0.48, 0.81].map((fx, i) => (
        <path key={i} d={`M${x + w * fx} ${y + 10} q-6 40 2 80 q4 30 -4 60`} stroke="#9c7a54" strokeWidth={10} opacity={0.4} fill="none" strokeLinecap="round" />
      ))}
      {/* nome da escola com letras faltando */}
      {nome && (
        <g>
          <rect x={x + w / 2 - 300} y={y + 18} width={600} height={50} rx={6} fill="#f3e6c4" stroke={TINTA} strokeWidth={5} transform={`rotate(-1 ${x + w / 2} ${y + 40})`} />
          <text x={x + w / 2} y={y + 56} fontFamily={FONTE_T} fontSize={38} textAnchor="middle" fill="#2c5d55" letterSpacing={3} transform={`rotate(-1 ${x + w / 2} ${y + 40})`}>ESC LA EST DUAL RECREI  FELIZ</text>
          <path d={`M${x + w / 2 + 230} ${y + 70} q2 16 -2 30`} stroke="#9c7a54" strokeWidth={5} opacity={0.6} fill="none" />
        </g>
      )}
      {/* relógio parado */}
      <g transform={`translate(${x + w - 70} ${y + 44})`}>
        <circle r={28} fill="#f3e6c4" stroke={TINTA} strokeWidth={5} />
        <path d="M0 0 L0 -18 M0 0 L12 6" stroke={TINTA} strokeWidth={4} strokeLinecap="round" />
        <path d="M-10 -24 L8 20" stroke={TINTA} strokeWidth={2} opacity={0.6} />
      </g>
      {/* trepadeira */}
      <path d={`M${x + 8} ${y + h} q20 -60 4 -120 q-10 -50 16 -110`} stroke="#3f6a2a" strokeWidth={6} fill="none" />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <ellipse key={i} cx={x + 14 + Math.sin(i * 2) * 10} cy={y + h - 30 - i * 40} rx={12} ry={7} fill="#5d8a3a" stroke={TINTA} strokeWidth={2.4} transform={`rotate(${i * 50 + Math.sin(frame / 20 + i) * 8} ${x + 14} ${y + h - 30 - i * 40})`} />
      ))}
    </g>
  );
};

// ---------- tufo de mato nas rachaduras ----------
export const Mato: React.FC<{x: number; y: number; s?: number; frame: number}> = ({x, y, s = 1, frame}) => {
  const b = Math.sin(frame / 15 + x) * 4;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d={`M-20 0 Q-24 -30 ${-30 + b} -46 M-8 0 Q-6 -40 ${-4 + b} -60 M6 0 Q10 -34 ${20 + b} -48 M16 0 Q24 -20 ${34 + b} -28`} stroke={TINTA} strokeWidth={9} fill="none" strokeLinecap="round" />
      <path d={`M-20 0 Q-24 -30 ${-30 + b} -46 M-8 0 Q-6 -40 ${-4 + b} -60 M6 0 Q10 -34 ${20 + b} -48 M16 0 Q24 -20 ${34 + b} -28`} stroke={ESC.grama} strokeWidth={4.5} fill="none" strokeLinecap="round" />
    </g>
  );
};

// ---------- rachadura no cimento ----------
export const Rachadura: React.FC<{x: number; y: number; s?: number; rot?: number}> = ({x, y, s = 1, rot = 0}) => (
  <path transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} d="M0 0 l30 6 l14 -10 l26 8 l10 18 M44 -4 l6 -18 l16 -6" stroke={ESC.pisoSombra} strokeWidth={4} fill="none" strokeLinejoin="round" strokeLinecap="round" />
);
