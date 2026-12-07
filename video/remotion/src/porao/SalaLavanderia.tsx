// Close da LAVANDERIA do porão rural (1920x1080). Cartoon 2D em SVG, sem emoji, animação só pela prop `frame`.
import React from 'react';
import {TRACO, LINHA, LINHA_FINA, COR, W, H, ruido, chama, PropsSala} from './estilo';

export const VAGAS_LAVANDERIA: number[] = [260, 450, 640, 1130, 1290, 1440];
export const ESCONDERIJO_LAVANDERIA = {x: 1600, y: 925};

const T = {stroke: TRACO, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const};
const LUA = '#9cc7ff';
const LUA_ESC = '#2c4a86';

// ---------- peças pequenas ----------
const Teia: React.FC<{x: number; y: number; dx: number; dy: number; s: number}> = ({x, y, dx, dy, s}) => {
  const raios = [0, 0.25, 0.5, 0.75, 1].map((t) => ({x: x + dx * s * (1 - t), y: y + dy * s * t}));
  const rings = [0.3, 0.55, 0.8, 1];
  return (
    <g stroke="#e9e4da" strokeWidth={2} fill="none" opacity={0.75} strokeLinecap="round">
      {raios.map((r, i) => <line key={`r${i}`} x1={x} y1={y} x2={r.x} y2={r.y} />)}
      {rings.map((k, ri) => (
        <path key={`a${ri}`} d={raios.map((r, i) => {
          const px = x + (r.x - x) * k, py = y + (r.y - y) * k;
          const mx = x + (r.x - x) * (k - 0.1), my = y + (r.y - y) * (k - 0.1);
          return i === 0 ? `M${px},${py}` : `Q${(px + mx) / 2 + (i % 2 ? 4 : -4)},${(py + my) / 2 + 6} ${px},${py}`;
        }).join(' ')} />
      ))}
    </g>
  );
};

type Tipo = 'camisa' | 'calca' | 'vestido' | 'meia' | 'lencol' | 'regata';
const FORMAS: Record<Tipo, {d: string; cor: string; sombra: string; h: number}> = {
  camisa: {d: 'M-52,8 L-28,0 Q0,24 28,0 L52,8 L84,62 L58,78 L46,60 L46,138 L-46,138 L-46,60 L-58,78 L-84,62 Z', cor: '#c9d6e2', sombra: '#9fb0c2', h: 138},
  calca: {d: 'M-42,0 H42 L46,170 H12 L0,44 L-12,170 H-46 Z', cor: '#7f93b0', sombra: '#5f7392', h: 170},
  vestido: {d: 'M-28,0 H28 L38,46 L72,212 Q0,230 -72,212 L-38,46 Z', cor: '#d98a8a', sombra: '#b86666', h: 220},
  meia: {d: 'M-13,0 H13 V74 Q34,82 31,104 Q22,118 0,104 Q-13,94 -13,74 Z', cor: '#e6ddb8', sombra: '#c4b98a', h: 110},
  lencol: {d: 'M-78,0 H78 V170 Q52,182 26,170 Q0,160 -26,172 Q-52,182 -78,170 Z', cor: '#efe9dc', sombra: '#cfc6b2', h: 175},
  regata: {d: 'M-30,0 L-16,0 Q0,20 16,0 L30,0 L34,40 L40,130 L-40,130 L-34,40 Z', cor: '#e9dfc4', sombra: '#c9bc98', h: 130},
};

const Roupa: React.FC<{tipo: Tipo; x: number; y: number; frame: number; i: number; remendo?: boolean}> = ({tipo, x, y, frame, i, remendo}) => {
  const f = FORMAS[tipo];
  const a = Math.sin(frame / 22 + i * 1.7) * 3.2 + Math.sin(frame / 9 + i) * 0.8;
  return (
    <g transform={`translate(${x} ${y}) rotate(${a})`}>
      <path d={f.d} fill={f.cor} {...T} strokeWidth={LINHA_FINA + 0.5} />
      <path d={f.d} fill={f.sombra} opacity={0.5} clipPath={undefined} transform="translate(9 0) scale(0.9 0.98)" />
      <path d={f.d} fill="none" {...T} strokeWidth={LINHA_FINA + 0.5} />
      {remendo ? <rect x={-20} y={f.h * 0.5} width={34} height={30} fill="#b5654a" {...T} strokeWidth={2.5} strokeDasharray="6 4" /> : null}
      {/* prendedores */}
      <rect x={-20} y={-14} width={11} height={30} rx={3} fill={COR.madeiraClara} {...T} strokeWidth={2.5} />
      <rect x={9} y={-14} width={11} height={30} rx={3} fill={COR.madeiraClara} {...T} strokeWidth={2.5} />
    </g>
  );
};

const Aranha: React.FC<{x: number; frame: number}> = ({x, frame}) => {
  const y = 150 + 110 * (0.5 + 0.5 * Math.sin(frame / 55));
  const p = Math.sin(frame / 4) * 3;
  return (
    <g>
      <line x1={x} y1={0} x2={x} y2={y} stroke="#ddd6c8" strokeWidth={2} />
      <g transform={`translate(${x} ${y})`}>
        {[-1, 1].map((s) => [0, 1, 2, 3].map((k) => (
          <path key={`${s}${k}`} d={`M0,${k * 3 - 4} q${s * 16},${-14 + p * (k % 2 ? 1 : -1)} ${s * 24},${k * 5 + 4}`} fill="none" stroke={TRACO} strokeWidth={2.6} />
        )))}
        <ellipse cx={0} cy={4} rx={11} ry={13} fill="#2f2438" {...T} strokeWidth={2.5} />
        <circle cx={0} cy={-9} r={7} fill="#3d2f4a" {...T} strokeWidth={2.5} />
        <circle cx={-3} cy={-10} r={2} fill="#fff" /><circle cx={3} cy={-10} r={2} fill="#fff" />
        <circle cx={-3} cy={-10} r={0.9} fill={TRACO} /><circle cx={3} cy={-10} r={0.9} fill={TRACO} />
        <path d="M-4,8 l4,-4 l4,4 l-4,4 z" fill="#c0392b" />
      </g>
    </g>
  );
};

const Lampiao: React.FC<{x: number; frame: number}> = ({x, frame}) => {
  const c = chama(frame, 1.3);
  const bal = Math.sin(frame / 31) * 1.6;
  return (
    <g transform={`rotate(${bal} ${x} 40)`}>
      <line x1={x} y1={0} x2={x} y2={118} stroke={TRACO} strokeWidth={8} />
      <line x1={x} y1={0} x2={x} y2={118} stroke={COR.ferroClaro} strokeWidth={3.5} strokeDasharray="9 5" />
      <path d={`M${x - 26},150 Q${x},108 ${x + 26},150 Z`} fill={COR.ferro} {...T} strokeWidth={5} />
      <rect x={x - 34} y={146} width={68} height={12} rx={5} fill={COR.ferroClaro} {...T} strokeWidth={4} />
      <path d={`M${x - 28},158 H${x + 28} L${x + 34},232 H${x - 34} Z`} fill="#ffd98a" fillOpacity={0.55} {...T} strokeWidth={5} />
      <path d={`M${x},166 Q${x - 18 * c},196 ${x - 6},218 Q${x},226 ${x + 6},218 Q${x + 18 * c},196 ${x},166 Z`} fill={COR.brasa} {...T} strokeWidth={2.5} />
      <path d={`M${x},184 Q${x - 8},204 ${x - 2},216 Q${x},220 ${x + 3},214 Q${x + 8},202 ${x},184 Z`} fill={COR.luzForte} />
      <rect x={x - 38} y={228} width={76} height={14} rx={5} fill={COR.ferro} {...T} strokeWidth={4.5} />
      <line x1={x - 22} y1={158} x2={x - 26} y2={232} stroke={TRACO} strokeWidth={3} />
      <line x1={x + 22} y1={158} x2={x + 26} y2={232} stroke={TRACO} strokeWidth={3} />
      <path d={`M${x - 24},170 q-4,28 0,50`} stroke="#fff" strokeOpacity={0.5} strokeWidth={4} fill="none" strokeLinecap="round" />
    </g>
  );
};

// ---------- cenário ----------
const Parede: React.FC = () => {
  const linhas: React.ReactNode[] = [];
  const cores = ['#968a7b', '#8b8073', '#a09484', '#80756a', '#7a7064'];
  let n = 0;
  for (let r = 0; r < 13; r++) {
    let x = -((r % 2) * 70) - 20;
    const y = r * 68 + 20;
    while (x < W) {
      const w = 120 + ruido(n * 3.1) * 90;
      const h = 64 + ruido(n * 1.7) * 6;
      const cor = cores[Math.floor(ruido(n * 5.3) * cores.length)];
      linhas.push(<rect key={n} x={x + 2} y={y} width={w - 4} height={h - 4} rx={16} fill={cor} stroke="#4c4238" strokeWidth={3} />);
      linhas.push(<path key={`h${n}`} d={`M${x + 12},${y + 10} h${w * 0.4}`} stroke="#a89c8c" strokeWidth={4} strokeLinecap="round" opacity={0.6} />);
      x += w;
      n++;
    }
  }
  return (
    <g>
      <rect x={0} y={0} width={W} height={900} fill="#7d7164" />
      {linhas}
      {/* reboco descascado e manchas de umidade */}
      <path d="M1500,70 Q1560,40 1640,70 Q1680,130 1620,190 Q1540,200 1500,140 Z" fill="#a89a82" opacity={0.7} stroke={TRACO} strokeWidth={3} />
      <path d="M560,380 Q620,350 690,390 Q700,450 640,470 Q570,450 560,380 Z" fill="#a89a82" opacity={0.55} stroke={TRACO} strokeWidth={3} />
      <path d="M860,0 q-20,160 10,300 q30,-130 40,-300 z" fill="#4c4e48" opacity={0.35} />
      <path d="M1700,60 q-14,120 6,250 q26,-110 30,-250 z" fill="#4c4e48" opacity={0.35} />
      <rect x={0} y={780} width={W} height={120} fill="#2b3a30" opacity={0.18} />
    </g>
  );
};

const Teto: React.FC<{frame: number; bilhete: boolean}> = ({frame, bilhete}) => (
  <g>
    <rect x={0} y={0} width={W} height={70} fill={COR.tabuaFundo2} />
    {Array.from({length: 12}).map((_, i) => (
      <g key={i}>
        <rect x={i * 170 - 20} y={0} width={168} height={70} fill={i % 2 ? COR.tabuaFundo : COR.tabuaFundo2} stroke={TRACO} strokeWidth={4} />
        <ellipse cx={i * 170 + 40 + ruido(i) * 80} cy={30 + ruido(i + 9) * 24} rx={9} ry={5} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={2} />
      </g>
    ))}
    <rect x={0} y={62} width={W} height={20} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={LINHA} />
    <rect x={0} y={80} width={W} height={10} fill="rgba(0,0,0,0.25)" />
    {/* GRADE de ventilação */}
    <rect x={1030} y={-6} width={220} height={88} rx={6} fill="#120c08" stroke={TRACO} strokeWidth={LINHA} />
    <rect x={1046} y={0} width={188} height={68} fill="#3a2a14" />
    <rect x={1046} y={0} width={188} height={30} fill="#7a5a24" opacity={0.55 + 0.1 * Math.sin(frame / 9)} />
    {[0, 1, 2, 3, 4, 5, 6].map((i) => (
      <rect key={i} x={1052 + i * 28} y={-2} width={9} height={74} rx={3} fill={COR.ferro} stroke={TRACO} strokeWidth={3.5} />
    ))}
    <rect x={1030} y={34} width={220} height={9} fill={COR.ferro} stroke={TRACO} strokeWidth={3.5} />
    <rect x={1030} y={66} width={220} height={12} rx={3} fill={COR.ferrugem} stroke={TRACO} strokeWidth={4} />
    {[1042, 1238].map((cx) => <circle key={cx} cx={cx} cy={72} r={5} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={2.5} />)}
    {bilhete ? <path d="M1100,78 q10,40 -6,70" stroke={COR.papel} strokeOpacity={0.5} strokeWidth={3} fill="none" strokeDasharray="4 8" /> : null}
  </g>
);

const Chao: React.FC = () => (
  <g>
    <rect x={0} y={880} width={W} height={200} fill="#524940" />
    {Array.from({length: 10}).map((_, i) => (
      <rect key={i} x={i * 200 - 30} y={900} width={196} height={190} fill={i % 2 ? '#5b5249' : '#4e463d'} stroke="#2e2822" strokeWidth={3} opacity={0.9} />
    ))}
    <rect x={0} y={864} width={W} height={26} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={LINHA} />
    <rect x={0} y={864} width={W} height={7} fill={COR.madeira} />
    <path d="M300,990 l40,-18 l30,12 l44,-20" stroke="#2e2822" strokeWidth={4} fill="none" strokeLinecap="round" />
    <path d="M1380,1010 l-30,-14 l-24,16 l-30,-10" stroke="#2e2822" strokeWidth={4} fill="none" strokeLinecap="round" />
    {/* ralo */}
    <ellipse cx={960} cy={1010} rx={74} ry={18} fill="#2b2620" stroke={TRACO} strokeWidth={5} />
    {[-40, -20, 0, 20, 40].map((k) => <line key={k} x1={960 + k} y1={998} x2={960 + k} y2={1022} stroke={COR.ferro} strokeWidth={5} />)}
    {/* poça de sabão */}
    <ellipse cx={560} cy={1000} rx={120} ry={20} fill="#9ab9c8" opacity={0.4} />
  </g>
);

const Tanque: React.FC<{frame: number; apagada: boolean}> = ({frame, apagada}) => {
  const ciclo = (frame % 22) / 22;
  const gotaY = 574 + ciclo * ciclo * 36;
  const r = (frame % 22) * 1.6;
  return (
    <g>
      {/* cano e torneira */}
      <rect x={322} y={430} width={20} height={110} fill={COR.ferro} stroke={TRACO} strokeWidth={5} />
      <rect x={318} y={520} width={50} height={28} rx={8} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={5} />
      <rect x={322} y={540} width={20} height={26} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={4.5} />
      <circle cx={360} cy={506} r={13} fill={COR.ferrugem} stroke={TRACO} strokeWidth={4.5} />
      <rect x={353} y={497} width={14} height={4} fill={TRACO} />
      <rect x={353} y={510} width={14} height={4} fill={TRACO} />
      <path d="M326,440 v90" stroke="#aeb3bc" strokeWidth={3} opacity={0.7} />
      {/* parte de trás do tanque */}
      <rect x={100} y={560} width={460} height={50} rx={12} fill={COR.pedraEscura} stroke={TRACO} strokeWidth={LINHA} />
      <rect x={118} y={598} width={424} height={30} fill="#40656f" stroke={TRACO} strokeWidth={4} />
      <path d="M130,610 h110 M300,612 h90 M430,608 h70" stroke="#9fd0d6" strokeWidth={4} opacity={0.7} strokeLinecap="round" />
      <ellipse cx={331} cy={614} rx={r + 4} ry={(r + 4) / 4} fill="none" stroke="#bfe6ea" strokeWidth={2.5} opacity={Math.max(0, 1 - ctr(r))} />
      <ellipse cx={331} cy={gotaY + 8} rx={5} ry={8} fill="#a8d8f0" stroke={TRACO} strokeWidth={2.5} opacity={ciclo < 0.98 ? 1 : 0} />
      {/* frente do tanque */}
      <rect x={90} y={622} width={480} height={52} rx={14} fill={COR.pedraClara} stroke={TRACO} strokeWidth={LINHA} />
      <rect x={104} y={628} width={452} height={10} rx={5} fill="#c4b8a8" />
      <rect x={110} y={674} width={450} height={206} rx={10} fill={COR.pedra} stroke={TRACO} strokeWidth={LINHA} />
      <rect x={110} y={674} width={450} height={30} fill="rgba(0,0,0,0.18)" />
      <path d="M140,720 l40,60 l-10,40 M500,700 l-20,50 l30,40 M300,690 l14,36 l-20,30" stroke={COR.pedraEscura} strokeWidth={4} fill="none" strokeLinecap="round" />
      <path d="M140,760 q30,10 50,0" stroke="#6b8a5a" strokeWidth={8} opacity={0.5} strokeLinecap="round" fill="none" />
      <rect x={125} y={700} width={90} height={150} rx={14} fill={COR.pedraEscura} stroke={TRACO} strokeWidth={4.5} opacity={0.55} />
      <path d="M390,690 h120 v150 h-120 z" fill="none" stroke={TRACO} strokeWidth={3.5} strokeDasharray="14 10" opacity={0.5} />
      <rect x={120} y={864} width={430} height={18} rx={6} fill="#3e362e" opacity={0.7} />
      {/* tábua de esfregar encostada */}
      <g transform="translate(528 862) rotate(9)">
        <rect x={-48} y={-228} width={96} height={228} rx={10} fill={COR.madeiraClara} stroke={TRACO} strokeWidth={LINHA} />
        <rect x={-36} y={-206} width={72} height={180} rx={4} fill={COR.madeira} stroke={TRACO} strokeWidth={3} />
        {Array.from({length: 11}).map((_, i) => <path key={i} d={`M-34,${-196 + i * 16} q34,10 68,0`} stroke={COR.madeiraEscura} strokeWidth={5} fill="none" strokeLinecap="round" />)}
        <path d="M-30,-190 q30,6 60,0" stroke={COR.madeiraRealce} strokeWidth={2.5} fill="none" />
        <rect x={-36} y={-224} width={72} height={14} rx={7} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={3} />
      </g>
      {/* escorredor de sabão no balde de lado */}
      <g opacity={apagada ? 0.85 : 1}>
        <path d="M588,872 q0,-20 6,-34 h56 q6,14 6,34 z" fill="#8a8f98" stroke={TRACO} strokeWidth={4.5} />
        <ellipse cx={622} cy={838} rx={34} ry={7} fill="#5d626b" stroke={TRACO} strokeWidth={3.5} />
        <circle cx={612} cy={832} r={6} fill="#fff" stroke={TRACO} strokeWidth={2} />
        <circle cx={630} cy={828} r={9} fill="#fff" stroke={TRACO} strokeWidth={2} />
      </g>
    </g>
  );
};
// a "ctr" evita ondulação maior que 1 no anel da gota
const ctr = (r: number) => Math.min(1, r / 36);

const Janela: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <path d="M168,92 H438 V292 H168 Z" fill="#3a332c" stroke={TRACO} strokeWidth={LINHA} />
    <rect x={190} y={112} width={226} height={158} fill="#0d1a3c" stroke={TRACO} strokeWidth={5} />
    <rect x={190} y={112} width={226} height={158} fill="url(#lav-ceu)" />
    {/* lua e estrelas, ao fundo */}
    <circle cx={350} cy={150} r={24} fill="#eaf3ff" /><circle cx={360} cy={144} r={21} fill="#13265a" />
    {[0, 1, 2, 3, 4].map((i) => <circle key={i} cx={210 + ruido(i + 3) * 170} cy={125 + ruido(i + 7) * 60} r={1.8 + (i % 2)} fill="#dbe8ff" opacity={0.6 + 0.4 * Math.sin(frame / 12 + i)} />)}
    <path d="M190,255 q40,-30 80,-8 q50,-26 90,-4 q30,-10 56,2 V270 H190 Z" fill="#0a1228" />
    {/* basculante: duas folhas inclinadas, uma aberta */}
    <rect x={190} y={112} width={226} height={78} fill="none" stroke={TRACO} strokeWidth={6} />
    <path d="M190,190 L416,190 L416,214 L190,196 Z" fill="#5b4d3f" stroke={TRACO} strokeWidth={4} />
    <line x1={303} y1={112} x2={303} y2={270} stroke={TRACO} strokeWidth={6} />
    <line x1={190} y1={232} x2={416} y2={232} stroke={TRACO} strokeWidth={5} />
    <rect x={190} y={112} width={226} height={158} fill="#7a7468" opacity={0.28} />
    <path d="M200,120 l36,0 l-70,0 z M330,260 q30,-30 70,-90" stroke="#cbd7e6" strokeWidth={3} opacity={0.35} fill="none" />
    <path d="M214,118 q18,36 6,70 M372,226 q-10,20 -4,38" stroke="#6b6a58" strokeWidth={6} opacity={0.45} fill="none" strokeLinecap="round" />
    {[0, 1, 2].map((i) => <line key={i} x1={226 + i * 70} y1={112} x2={226 + i * 70} y2={270} stroke={COR.ferro} strokeWidth={5} opacity={0.0} />)}
    <rect x={160} y={288} width={286} height={18} rx={4} fill={COR.pedraClara} stroke={TRACO} strokeWidth={5} />
    <path d="M168,92 H438" stroke={COR.pedraClara} strokeWidth={5} />
    <Teia x={168} y={92} dx={80} dy={74} s={1} />
  </g>
);

const Espelho: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <rect x={1186} y={412} width={160} height={236} rx={54} fill={COR.madeira} stroke={TRACO} strokeWidth={LINHA} />
    <rect x={1186} y={412} width={160} height={30} rx={14} fill={COR.madeiraRealce} opacity={0.5} />
    <rect x={1204} y={430} width={124} height={200} rx={40} fill="#8fb1c4" stroke={TRACO} strokeWidth={4.5} />
    <path d="M1204,520 Q1266,470 1328,440 L1328,500 Q1270,520 1204,580 Z" fill="#b6d3e0" opacity={0.65} />
    <path d="M1250,436 L1272,500 L1244,540 L1280,590 L1262,628 M1272,500 L1318,520 M1244,540 L1210,520" stroke="#2b3947" strokeWidth={3.5} fill="none" strokeLinejoin="round" />
    <path d="M1250,436 L1272,500 L1244,540 L1280,590" stroke="#fff" strokeWidth={1.5} fill="none" opacity={0.7} transform="translate(3 2)" />
    <circle cx={1266} cy={512} r={12} fill="#fff" opacity={0.2 + 0.15 * Math.sin(frame / 14)} />
    <path d="M1186,640 l-14,26 h40 z M1346,640 l14,26 h-40 z" fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={3.5} />
    <Teia x={1346} y={414} dx={-70} dy={60} s={0.9} />
  </g>
);

const Prateleira: React.FC<{frame: number}> = ({frame}) => {
  const brasa = 0.7 + 0.3 * Math.sin(frame / 5);
  return (
    <g>
      <path d="M1410,660 v50 M1700,660 v50" stroke={TRACO} strokeWidth={9} />
      <path d="M1410,704 L1450,660 M1700,704 L1660,660" stroke={COR.madeiraEscura} strokeWidth={9} strokeLinecap="round" />
      <rect x={1380} y={640} width={350} height={28} rx={6} fill={COR.madeiraClara} stroke={TRACO} strokeWidth={LINHA} />
      <rect x={1386} y={644} width={338} height={7} fill={COR.madeiraRealce} />
      {/* ferro de passar a brasa */}
      <g transform="translate(1400 636)">
        <path d="M0,0 Q4,-60 70,-62 L110,-62 Q138,-60 146,0 Z" fill="#33363d" stroke={TRACO} strokeWidth={LINHA} />
        <path d="M18,-8 Q22,-44 70,-50 L100,-50" stroke="#6a707b" strokeWidth={5} fill="none" strokeLinecap="round" />
        <rect x={0} y={-6} width={146} height={8} rx={4} fill="#262930" stroke={TRACO} strokeWidth={3.5} />
        <path d="M60,-62 Q86,-110 130,-60 M66,-62 Q86,-100 124,-62" fill="#6f4727" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        {[0, 1, 2, 3].map((i) => <ellipse key={i} cx={34 + i * 24} cy={-30} rx={6} ry={4.5} fill={COR.brasa} opacity={brasa - i * 0.05} stroke={TRACO} strokeWidth={2.5} />)}
        <path d="M120,-66 q10,-24 18,-40" stroke="#e9e4da" strokeWidth={5} opacity={0.35 + 0.15 * Math.sin(frame / 6)} fill="none" strokeLinecap="round" />
      </g>
      {/* sabão em barra */}
      <g transform="translate(1568 640)">
        <rect x={0} y={-34} width={64} height={34} rx={7} fill="#e8d88a" stroke={TRACO} strokeWidth={4.5} />
        <rect x={5} y={-31} width={54} height={8} rx={4} fill="#fff6c0" />
        <text x={32} y={-10} fontFamily="Bangers" fontSize={16} fill="#8b5a1a" textAnchor="middle">SABÃO</text>
        <rect x={72} y={-26} width={44} height={26} rx={6} fill="#cfd8a8" stroke={TRACO} strokeWidth={4} />
      </g>
      {/* bacia de alumínio pendurada na lateral */}
      <g transform="translate(1692 548)">
        <circle cx={0} cy={-34} r={5} fill={COR.ferro} stroke={TRACO} strokeWidth={3} />
        <ellipse cx={0} cy={16} rx={74} ry={22} fill="#7b818c" stroke={TRACO} strokeWidth={LINHA} />
        <path d="M-74,16 Q-60,76 0,78 Q60,76 74,16 Z" fill="#b7bcc6" stroke={TRACO} strokeWidth={LINHA} />
        <ellipse cx={0} cy={16} rx={62} ry={14} fill="#4e535c" />
        <path d="M-52,36 Q-40,64 -14,70" stroke="#fff" strokeWidth={6} opacity={0.7} fill="none" strokeLinecap="round" />
        <path d="M30,50 l12,14 M36,40 l16,8" stroke={COR.ferrugem} strokeWidth={4} opacity={0.6} strokeLinecap="round" />
      </g>
    </g>
  );
};

const Cestos: React.FC<{apagada: boolean}> = () => {
  const vime = (x: number, y: number, w: number, h: number, id: string) => (
    <g key={id}>
      <path d={`M${x},${y} H${x + w} L${x + w - 14},${y + h} Q${x + w / 2},${y + h + 12} ${x + 14},${y + h} Z`} fill="#b98a4e" stroke={TRACO} strokeWidth={LINHA} />
      {Array.from({length: 5}).map((_, i) => <path key={i} d={`M${x + 8},${y + 16 + i * (h / 5.4)} Q${x + w / 2},${y + 28 + i * (h / 5.4)} ${x + w - 8},${y + 16 + i * (h / 5.4)}`} stroke="#7a5528" strokeWidth={4} fill="none" strokeLinecap="round" />)}
      {Array.from({length: 7}).map((_, i) => <path key={`v${i}`} d={`M${x + 16 + i * ((w - 32) / 6)},${y + 6} l${(i - 3) * 2},${h - 6}`} stroke={TRACO} strokeWidth={2.5} opacity={0.5} />)}
      <ellipse cx={x + w / 2} cy={y} rx={w / 2} ry={12} fill="#d3a465" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
    </g>
  );
  return (
    <g>
      {/* cesto pequeno à esquerda */}
      {vime(1330, 790, 100, 84, 'c1')}
      <path d="M1346,792 q20,-26 40,-6 q20,-22 40,6 z" fill="#efe9dc" stroke={TRACO} strokeWidth={4} />
      {/* esconderijo: cesto grande atrás, lençóis amontoados no chão */}
      {vime(1500, 748, 180, 140, 'c2')}
      <path d="M1496,760 q30,-52 80,-34 q50,-40 106,26 q8,24 -6,28 H1500 z" fill="#f2ece0" stroke={TRACO} strokeWidth={LINHA} />
      <path d="M1536,744 q10,16 4,34 M1620,736 q-8,18 -2,34" stroke="#cfc6b2" strokeWidth={5} fill="none" strokeLinecap="round" />
      <path d="M1688,860 q18,-40 52,-30 q26,6 30,34 q-30,22 -82,-4 z" fill="#e3dccb" stroke={TRACO} strokeWidth={LINHA} />
      <path d="M1700,846 q20,-10 40,-4" stroke="#bfb59d" strokeWidth={5} fill="none" strokeLinecap="round" />
      <path d="M1460,880 q30,-36 74,-26 q-4,28 -40,40 q-30,-4 -34,-14 z" fill="#ece5d6" stroke={TRACO} strokeWidth={LINHA} />
    </g>
  );
};

const Porta: React.FC<{trancada: boolean}> = ({trancada}) => (
  <g>
    <rect x={1766} y={330} width={160} height={540} fill="#1a110a" stroke={TRACO} strokeWidth={LINHA} />
    <rect x={1778} y={344} width={150} height={526} fill={COR.madeira} stroke={TRACO} strokeWidth={5} />
    {[0, 1, 2].map((i) => <line key={i} x1={1808 + i * 40} y1={344} x2={1808 + i * 40} y2={870} stroke={TRACO} strokeWidth={4} />)}
    <rect x={1790} y={420} width={130} height={22} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={4} />
    <rect x={1790} y={750} width={130} height={22} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={4} />
    <circle cx={1800} cy={610} r={11} fill={COR.latao} stroke={TRACO} strokeWidth={4} />
    <path d="M1790,350 v500" stroke="rgba(0,0,0,0.25)" strokeWidth={14} />
    {trancada ? (
      <g>
        {[{y: 390, a: -6}, {y: 540, a: 4}, {y: 690, a: -3}].map((p, i) => (
          <g key={i} transform={`rotate(${p.a} 1850 ${p.y})`}>
            <rect x={1740} y={p.y} width={200} height={42} rx={4} fill={COR.madeiraClara} stroke={TRACO} strokeWidth={LINHA} />
            <rect x={1744} y={p.y + 4} width={190} height={8} fill={COR.madeiraRealce} opacity={0.7} />
            {[1756, 1850, 1924].map((nx) => <circle key={nx} cx={nx} cy={p.y + 21} r={6} fill="#b9bec7" stroke={TRACO} strokeWidth={3} />)}
          </g>
        ))}
        <path d="M1770,610 q60,40 120,10 q-50,-30 -120,-10" fill="none" stroke={COR.ferro} strokeWidth={9} />
        {Array.from({length: 8}).map((_, i) => <ellipse key={i} cx={1776 + i * 15} cy={614 + Math.sin(i * 0.9) * 14} rx={9} ry={6} fill="none" stroke={COR.ferroClaro} strokeWidth={4} />)}
        <rect x={1822} y={632} width={44} height={46} rx={8} fill={COR.latao} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        <path d="M1830,632 v-18 q14,-22 28,0 v18" fill="none" stroke={COR.ferroClaro} strokeWidth={7} />
        <circle cx={1844} cy={652} r={5} fill={TRACO} />
      </g>
    ) : null}
  </g>
);

const Pano: React.FC<{frame: number; digito: string | null}> = ({frame, digito}) => {
  const a = Math.sin(frame / 40) * 1.3;
  return (
    <g transform={`rotate(${a} 700 528)`}>
      <path d="M700,520 l-62,-22 M700,520 l62,-22" stroke={TRACO} strokeWidth={4} />
      <circle cx={700} cy={526} r={8} fill={COR.ferro} stroke={TRACO} strokeWidth={3.5} />
      <path d="M620,534 H780 V738 Q750,752 720,738 Q690,728 660,740 Q636,744 620,736 Z" fill="#f4eede" stroke={TRACO} strokeWidth={LINHA} />
      {[0, 1, 2].map((i) => <rect key={i} x={620} y={556 + i * 14} width={160} height={7} fill="#c0392b" opacity={0.55} />)}
      {[0, 1, 2].map((i) => <rect key={`b${i}`} x={620} y={708 + i * 0} width={160} height={7} fill="#c0392b" opacity={i ? 0 : 0.55} />)}
      <rect x={636} y={600} width={128} height={86} rx={8} fill="#fffaf0" stroke="#b5a98c" strokeWidth={2.5} strokeDasharray="7 5" />
      {digito !== null ? (
        <text x={700} y={656} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fontSize={36} fill="#a1281d" stroke="#5e130c" strokeWidth={0.8}>{`4º → ${digito}`}</text>
      ) : (
        <path d="M646,650 q8,-14 16,0 t16,0 t16,0 t16,0 t16,0 t16,0" stroke="#d9cdb4" strokeWidth={3} fill="none" strokeLinecap="round" />
      )}
      {digito !== null ? <path d="M650,672 h100" stroke="#a1281d" strokeWidth={2.5} strokeDasharray="5 4" opacity={0.7} /> : null}
      <path d="M770,626 q-20,20 -4,50" stroke="#a89a82" strokeWidth={9} opacity={0.35} fill="none" strokeLinecap="round" />
      <path d="M628,740 l6,16 M646,744 l-4,16 M720,742 l4,14" {...T} stroke="#f4eede" strokeWidth={3.5} strokeOpacity={0.7} />
    </g>
  );
};

const Rato: React.FC<{frame: number}> = ({frame}) => {
  const pisca = frame % 90 > 84;
  return (
    <g transform="translate(112 855)">
      <path d="M-30,0 Q-30,-46 14,-46 Q50,-44 52,0 Z" fill="#1a110a" stroke={TRACO} strokeWidth={5} />
      <ellipse cx={10} cy={-16} rx={22} ry={18} fill="#8a8480" stroke={TRACO} strokeWidth={4} />
      <circle cx={-6} cy={-34} r={9} fill="#d9a9a2" stroke={TRACO} strokeWidth={3} />
      <circle cx={26} cy={-34} r={9} fill="#d9a9a2" stroke={TRACO} strokeWidth={3} />
      <ellipse cx={4} cy={-14} rx={4} ry={pisca ? 0.6 : 4.4} fill="#111" />
      <ellipse cx={20} cy={-14} rx={4} ry={pisca ? 0.6 : 4.4} fill="#111" />
      <circle cx={12} cy={-4} r={3.4} fill="#d98a8a" stroke={TRACO} strokeWidth={2} />
      <path d="M-4,-6 l-22,-2 M-4,-2 l-22,6 M28,-6 l22,-2 M28,-2 l22,6" stroke={TRACO} strokeWidth={1.8} />
    </g>
  );
};

const Socorro: React.FC = () => (
  <text x={640} y={806} transform="rotate(-4 640 806)" fontFamily="Poppins" fontSize={22} fill="#3d332a" opacity={0.28} letterSpacing={3}>SOCORRO</text>
);

const ArmadilhaUrso: React.FC<{cx: number; cy: number}> = ({cx, cy}) => (
  <g transform={`translate(${cx} ${cy})`}>
    <path d="M70,0 q60,20 120,2" fill="none" stroke={COR.ferro} strokeWidth={7} strokeDasharray="12 6" />
    <ellipse cx={0} cy={4} rx={96} ry={26} fill="rgba(0,0,0,0.35)" />
    <ellipse cx={0} cy={0} rx={84} ry={22} fill={COR.ferrugem} stroke={TRACO} strokeWidth={LINHA} />
    <ellipse cx={0} cy={-3} rx={56} ry={13} fill="#7d3c1c" stroke={TRACO} strokeWidth={4} />
    <ellipse cx={0} cy={-6} rx={14} ry={6} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={3} />
    {[-1, 1].map((s) => (
      <g key={s} transform={`scale(${s} 1)`}>
        <path d="M8,-4 C86,-6 104,-56 70,-104 L54,-94 C78,-56 58,-20 8,-17 Z" fill={COR.ferro} stroke={TRACO} strokeWidth={5} />
        <path d="M24,-9 C74,-10 92,-46 66,-90" stroke={COR.ferroClaro} strokeWidth={3} fill="none" opacity={0.7} />
        {[0.12, 0.28, 0.44, 0.6, 0.76, 0.92].map((t) => {
          const px = 52 - 40 * (1 - t) * (1 - t) * 0 - 44 * Math.pow(1 - t, 1.6) * 0 + 8 + 46 * Math.sin(t * 1.4) * 0.5, py = -18 - 76 * t;
          return <path key={t} d={`M${px + 4},${py + 7} l-16,-3 l12,-12 z`} fill="#d4c8aa" stroke={TRACO} strokeWidth={2.5} />;
        })}
        <path d="M60,-70 l10,12 M44,-40 l12,6" stroke="#e08a52" strokeWidth={3} opacity={0.8} />
      </g>
    ))}
    <rect x={-8} y={-12} width={16} height={12} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={3} />
  </g>
);

const Bilhete: React.FC<{frame: number}> = ({frame}) => {
  const pulso = 0.45 + 0.25 * Math.sin(frame / 8);
  return (
    <g transform="translate(1150 962)">
      <ellipse cx={0} cy={0} rx={96} ry={30} fill="url(#lav-glow-papel)" opacity={pulso} />
      <g transform="rotate(-14)">
        <path d="M-44,-26 L40,-30 L46,24 L-38,30 Z" fill={COR.papel} stroke={TRACO} strokeWidth={4} />
        <path d="M-36,-14 h66 M-34,-4 h60 M-34,6 h68 M-32,16 h38" stroke="#7a5a3a" strokeWidth={2.4} strokeLinecap="round" />
        <path d="M40,-30 l6,54 l-14,-16 z" fill="#d8c898" stroke={TRACO} strokeWidth={2.5} />
      </g>
    </g>
  );
};

const Poeira: React.FC<{frame: number; frio: boolean}> = ({frame, frio}) => (
  <g>
    {Array.from({length: 26}).map((_, i) => {
      const bx = ruido(i * 2.7) * W, by = 60 + ruido(i * 4.1) * 840;
      const x = (bx + frame * (0.2 + ruido(i) * 0.4) + Math.sin(frame / 30 + i) * 14) % W;
      const y = by + Math.sin(frame / 40 + i * 2) * 18;
      const emBeam = frio && x > 230 + (y - 150) * 0.28 && x < 380 + (y - 150) * 0.55;
      return <circle key={i} cx={x} cy={y} r={1.6 + ruido(i + 5) * 2} fill={emBeam ? '#dcebff' : '#ffe9b8'} opacity={emBeam ? 0.9 : 0.35} />;
    })}
  </g>
);

const Defs: React.FC = () => (
  <defs>
    <linearGradient id="lav-ceu" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#2a4a92" /><stop offset="1" stopColor="#0f1e46" />
    </linearGradient>
    <radialGradient id="lav-glow-papel"><stop offset="0" stopColor="#fff1b0" stopOpacity="0.95" /><stop offset="1" stopColor="#fff1b0" stopOpacity="0" /></radialGradient>
    <radialGradient id="lav-luz" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stopColor="#ffd37a" stopOpacity="0.8" /><stop offset="0.5" stopColor="#ff9a3a" stopOpacity="0.3" /><stop offset="1" stopColor="#ff9a3a" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="lav-vinheta" cx="0.5" cy="0.5" r="0.75">
      <stop offset="0.45" stopColor="#05030a" stopOpacity="0" /><stop offset="1" stopColor="#05030a" stopOpacity="0.78" />
    </radialGradient>
    <linearGradient id="lav-lua" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0" stopColor="#cfe3ff" stopOpacity="0.85" /><stop offset="1" stopColor="#8fb6ff" stopOpacity="0.28" />
    </linearGradient>
    <linearGradient id="lav-agua" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#4a8fb0" stopOpacity="0.62" /><stop offset="1" stopColor="#1d4560" stopOpacity="0.82" />
    </linearGradient>
    <filter id="lav-desf" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14" /></filter>
  </defs>
);

const Feixe: React.FC<{frame: number; forte: boolean}> = ({frame, forte}) => (
  <g opacity={(forte ? 1 : 0.8) * (0.9 + 0.1 * Math.sin(frame / 25))}>
    <path d="M200,288 L430,288 L720,900 L360,900 Z" fill="url(#lav-lua)" filter="url(#lav-desf)" />
    <path d="M230,296 L400,296 L600,870 L420,870 Z" fill="url(#lav-lua)" opacity={0.5} />
    <ellipse cx={540} cy={905} rx={190} ry={28} fill={LUA} opacity={0.28} />
  </g>
);

// ---------- exports ----------
export const FundoLavanderia: React.FC<PropsSala> = ({frame, apagada = false, trancada = false, armadilha = false, bilhete = false, digito = null}) => {
  const c = chama(frame, 1.3);
  const yLinha = (t: number) => (1 - t) * (1 - t) * 290 + 2 * t * (1 - t) * 392 + t * t * 300;
  const xLinha = (t: number) => 500 + 1060 * t;
  const pecas: {t: number; tipo: Tipo; remendo?: boolean}[] = [
    {t: 0.08, tipo: 'camisa'}, {t: 0.2, tipo: 'meia'}, {t: 0.29, tipo: 'meia'}, {t: 0.42, tipo: 'vestido'},
    {t: 0.57, tipo: 'calca', remendo: true}, {t: 0.7, tipo: 'regata'}, {t: 0.85, tipo: 'lencol'}, {t: 0.96, tipo: 'meia'},
  ];
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
      <Defs />
      <Parede />
      <Teto frame={frame} bilhete={bilhete} />
      <Chao />
      <Janela frame={frame} />
      <Socorro />
      <Tanque frame={frame} apagada={apagada} />
      <Pano frame={frame} digito={digito} />
      <Espelho frame={frame} />
      <Prateleira frame={frame} />
      <Porta trancada={trancada} />
      <Cestos apagada={apagada} />
      <Rato frame={frame} />
      <Teia x={1920} y={70} dx={-130} dy={110} s={1.1} />
      <Teia x={0} y={70} dx={90} dy={80} s={0.9} />
      <Teia x={760} y={70} dx={-60} dy={36} s={0.8} />
      {/* varal */}
      <path d="M500,290 Q1030,392 1560,300" stroke={TRACO} strokeWidth={7} fill="none" />
      <path d="M500,290 Q1030,392 1560,300" stroke="#c9b48a" strokeWidth={3} fill="none" />
      <circle cx={494} cy={288} r={9} fill={COR.ferro} stroke={TRACO} strokeWidth={4} />
      <circle cx={1566} cy={298} r={9} fill={COR.ferro} stroke={TRACO} strokeWidth={4} />
      {pecas.map((p, i) => <Roupa key={i} tipo={p.tipo} x={xLinha(p.t)} y={yLinha(p.t) + 8} frame={frame} i={i} remendo={p.remendo} />)}
      <Lampiao x={760} frame={frame} />
      <Aranha x={1450} frame={frame} />
      {armadilha ? <ArmadilhaUrso cx={880} cy={950} /> : null}
      {bilhete ? <Bilhete frame={frame} /> : null}
      {/* luz quente do lampião (some quando apagada) */}
      {!apagada ? (
        <g>
          <ellipse cx={760} cy={230} rx={900} ry={760} fill="url(#lav-luz)" opacity={c} />
          <ellipse cx={760} cy={200} rx={190} ry={190} fill="#ffd37a" opacity={0.12 * c} />
        </g>
      ) : null}
      {/* frio: luz da lua entrando */}
      {/* escuridão */}
      <rect x={0} y={0} width={W} height={H} fill="#0a0818" opacity={apagada ? 0.82 : 0.2} />
      {apagada ? (
        <g>
          <Feixe frame={frame} forte />
          <rect x={190} y={112} width={226} height={158} fill="url(#lav-ceu)" opacity={0.9} />
          <circle cx={350} cy={150} r={22} fill="#eaf3ff" /><circle cx={360} cy={144} r={20} fill="#13265a" />
          <path d="M190,190 L416,190 L416,214 L190,196 Z" fill="#2a3552" opacity={0.8} />
          <line x1={303} y1={112} x2={303} y2={270} stroke="#0a1020" strokeWidth={6} />
        </g>
      ) : null}
      {!apagada ? <Feixe frame={frame} forte={false} /> : null}
      <Poeira frame={frame} frio={true} />
    </svg>
  );
};

export const FrenteLavanderia: React.FC<PropsSala> = ({frame, apagada = false, inundada = false}) => {
  const lenc = Math.sin(frame / 26) * 14 + Math.sin(frame / 11) * 4;
  const onda = (y0: number, amp: number, fase: number, passo: number) => {
    let d = `M-20,${y0}`;
    for (let x = -20; x <= W + 20; x += passo) d += ` L${x},${y0 + Math.sin(x / 70 + frame / 14 + fase) * amp + Math.sin(x / 31 - frame / 9) * amp * 0.4}`;
    return d + ` L${W + 20},${H} L-20,${H} Z`;
  };
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
      <Defs />
      {inundada ? (
        <g>
          <path d={onda(846, 5, 0, 24)} fill="url(#lav-agua)" />
          <path d={onda(868, 4, 2, 24)} fill="#2b6f8e" opacity={0.35} />
          {/* reflexos */}
          {Array.from({length: 14}).map((_, i) => {
            const x = ruido(i * 3.3) * W;
            return <path key={i} d={`M${x},${880 + ruido(i) * 160} h${50 + ruido(i + 2) * 70}`} stroke="#cfeaf6" strokeWidth={3} opacity={0.35} strokeLinecap="round" transform={`translate(${Math.sin(frame / 20 + i) * 16} 0)`} />;
          })}
          <path d={`M0,${850 + Math.sin(frame / 14) * 5} ${Array.from({length: 40}).map((_, i) => `L${i * 50},${850 + Math.sin(i * 0.7 + frame / 14) * 6 + Math.sin(i * 1.9 - frame / 9) * 2.5}`).join(' ')}`} stroke="#d8f0fa" strokeWidth={4} fill="none" opacity={0.85} />
          {/* espuma de sabão */}
          {Array.from({length: 38}).map((_, i) => {
            const bx = ruido(i * 5.1) * W;
            const x = (bx + frame * (0.25 + ruido(i) * 0.5)) % W;
            const y = 846 + ruido(i * 7.7) * 110 + Math.sin(frame / 20 + i) * 4;
            const r = 8 + ruido(i + 11) * 24;
            return (
              <g key={i}>
                <circle cx={x} cy={y} r={r} fill="#f1f8fb" fillOpacity={0.85} stroke="#8fb5c6" strokeWidth={2.5} />
                <circle cx={x - r * 0.35} cy={y - r * 0.35} r={r * 0.25} fill="#fff" />
              </g>
            );
          })}
          <path d={`M60,${850 + Math.sin(frame / 14) * 5} q40,-22 80,0 q40,-26 80,2 q40,-20 70,0 q-30,16 -70,10 q-40,10 -80,4 q-40,8 -80,-2 z`} fill="#fff" fillOpacity={0.85} stroke="#8fb5c6" strokeWidth={3} />
          <path d={`M1180,${852 + Math.sin(frame / 14 + 2) * 5} q50,-26 100,0 q40,-20 90,2 q-30,18 -70,10 q-50,10 -120,-12 z`} fill="#fff" fillOpacity={0.85} stroke="#8fb5c6" strokeWidth={3} />
          {/* detritos boiando */}
          <g transform={`translate(${620 + Math.sin(frame / 30) * 30} ${862 + Math.sin(frame / 12) * 3})`}>
            <path d="M0,0 q18,-10 40,0 q-10,10 -40,0 z" fill="#e6ddb8" stroke={TRACO} strokeWidth={3} />
          </g>
          <g transform={`translate(${1340 - Math.sin(frame / 34) * 36} ${870 + Math.sin(frame / 10) * 3})`}>
            <rect x={0} y={-4} width={56} height={10} rx={4} fill={COR.madeira} stroke={TRACO} strokeWidth={3} transform="rotate(-8)" />
          </g>
        </g>
      ) : null}
      {/* escuridão geral e vinheta */}
      <rect x={0} y={0} width={W} height={H} fill="#080a1c" opacity={apagada ? 0.3 : 0.08} />
      <rect x={0} y={0} width={W} height={H} fill="url(#lav-vinheta)" />
      <rect x={0} y={0} width={W} height={120} fill="#05030a" opacity={0.28} />
      {apagada ? <rect x={0} y={0} width={W} height={H} fill="#1b3aa0" opacity={0.1} /> : null}
      {/* lençol do varal em primeiro plano, na borda */}
      <g transform={`translate(0 0) skewX(${lenc * 0.2})`}>
        <path d={`M-30,-10 H150 V${470 + lenc} Q128,${494 + lenc} 100,${478 + lenc} Q64,${502 + lenc} 40,${480 + lenc} Q10,${498 + lenc} -30,${476 + lenc} Z`} fill={apagada ? '#8e96ad' : '#e9e2d2'} stroke={TRACO} strokeWidth={LINHA + 1} />
        <path d={`M110,0 V${450 + lenc} Q96,${468 + lenc} 70,${460 + lenc} V0 Z`} fill="rgba(60,40,20,0.2)" />
        <path d={`M30,40 q8,160 -4,300 M80,10 q10,160 -6,220`} stroke="rgba(60,40,20,0.2)" strokeWidth={8} fill="none" strokeLinecap="round" />
        <path d="M30,150 q40,-6 70,10 M20,300 q50,10 90,-4" stroke="#b9ab8c" strokeWidth={9} opacity={0.45} fill="none" strokeLinecap="round" />
        <rect x={-30} y={0} width={180} height={12} fill="#6b5a45" opacity={0.6} />
        {[30, 120].map((px) => (
          <g key={px}>
            <rect x={px - 11} y={-6} width={22} height={58} rx={5} fill={COR.madeiraClara} stroke={TRACO} strokeWidth={4} />
            <line x1={px} y1={4} x2={px} y2={46} stroke={TRACO} strokeWidth={3} />
          </g>
        ))}
      </g>
      <Poeira frame={frame + 40} frio={false} />
    </svg>
  );
};
