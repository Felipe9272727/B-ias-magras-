import React from 'react';
import {TRACO, LINHA, LINHA_FINA, COR, W, H, ruido, chama, PropsSala} from './estilo';

// DEPÓSITO do porão rural: close em tela cheia (1920x1080). Pés das personagens em y = 930.
export const VAGAS_DEPOSITO: number[] = [260, 490, 720, 950, 1180, 1410];
export const ESCONDERIJO_DEPOSITO: {x: number; y: number} = {x: 1650, y: 930};

const FONTE = 'Poppins, sans-serif';
const FONTE_T = 'Bangers, Poppins, sans-serif';
const LAMPADA = {x: 1240, y: 300};
const GATO = {x: 450, y: 262};
const GRADE = {x1: 850, x2: 1010, y: 84};

const ST = {stroke: TRACO, strokeWidth: LINHA, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const};
const STF = {stroke: TRACO, strokeWidth: LINHA_FINA, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const};

// ---------- peças ----------
type PCaixote = {x: number; y: number; w: number; h: number; rot?: number; seed?: number; label?: string; tipo?: 'papel' | 'tinta'; cor?: string; escura?: string};
const Caixote: React.FC<PCaixote> = ({x, y, w, h, rot = 0, seed = 1, label, tipo = 'papel', cor = COR.madeiraClara, escura = COR.madeira}) => {
  const fs = label ? Math.min(h * 0.2, (w * 0.78) / (label.length * 0.62)) : 0;
  return (
    <g transform={`rotate(${rot} ${x + w / 2} ${y + h})`}>
      <rect x={x} y={y} width={w} height={h} rx={8} fill={cor} {...ST} />
      <rect x={x + 4} y={y + h * 0.62} width={w - 8} height={h * 0.34} rx={4} fill={escura} opacity={0.55} />
      <rect x={x + 6} y={y + 6} width={w - 12} height={7} rx={3} fill={COR.madeiraRealce} opacity={0.7} />
      <line x1={x + 5} y1={y + h * 0.34} x2={x + w - 5} y2={y + h * 0.34} {...STF} />
      <line x1={x + 5} y1={y + h * 0.68} x2={x + w - 5} y2={y + h * 0.68} {...STF} />
      <rect x={x + 8} y={y + 4} width={14} height={h - 8} rx={4} fill={escura} {...STF} />
      <rect x={x + w - 22} y={y + 4} width={14} height={h - 8} rx={4} fill={escura} {...STF} />
      <path d={`M${x + 22} ${y + h - 8} L${x + w - 22} ${y + 10}`} stroke={TRACO} strokeWidth={4} opacity={0.5} />
      {[0, 1].map((i) => [0, 1, 2].map((j) => (
        <circle key={`${i}${j}`} cx={x + (i ? w - 15 : 15)} cy={y + 14 + j * ((h - 28) / 2)} r={2.6} fill={TRACO} />
      )))}
      <ellipse cx={x + w * (0.35 + ruido(seed) * 0.3)} cy={y + h * 0.5} rx={7} ry={4} fill="none" stroke={TRACO} strokeWidth={2} opacity={0.5} />
      {label && tipo === 'papel' && (
        <g transform={`rotate(${ruido(seed + 3) * 6 - 3} ${x + w / 2} ${y + h / 2})`}>
          <rect x={x + w * 0.14} y={y + h * 0.36} width={w * 0.72} height={h * 0.3} rx={3} fill={COR.papel} {...STF} />
          <text x={x + w / 2} y={y + h * 0.36 + h * 0.3 * 0.7} textAnchor="middle" fontFamily={FONTE} fontWeight={700} fontSize={fs} fill="#3a2414">{label}</text>
        </g>
      )}
      {label && tipo === 'tinta' && (
        <text x={x + w / 2} y={y + h * 0.58} textAnchor="middle" fontFamily={FONTE_T} fontSize={fs * 1.25} fill="#a62a1c" stroke="#3a0e08" strokeWidth={1.5} transform={`rotate(-4 ${x + w / 2} ${y + h / 2})`}>{label}</text>
      )}
    </g>
  );
};

const Teia: React.FC<{x: number; y: number; sx: number; sy: number; s: number; op?: number}> = ({x, y, sx, sy, s, op = 0.7}) => {
  const raios = 6;
  const pts: [number, number][] = [];
  for (let i = 0; i < raios; i++) {
    const a = (i / (raios - 1)) * (Math.PI / 2);
    pts.push([Math.cos(a), Math.sin(a)]);
  }
  const arcos: React.ReactNode[] = [];
  for (let r = 1; r <= 4; r++) {
    const k = (r / 4) * s;
    let d = `M${x + sx * pts[0][0] * k} ${y + sy * pts[0][1] * k}`;
    for (let i = 1; i < raios; i++) {
      const mx = (pts[i][0] + pts[i - 1][0]) / 2, my = (pts[i][1] + pts[i - 1][1]) / 2;
      d += ` Q${x + sx * mx * k * 0.78} ${y + sy * my * k * 0.78} ${x + sx * pts[i][0] * k} ${y + sy * pts[i][1] * k}`;
    }
    arcos.push(<path key={r} d={d} fill="none" stroke="#e8e2d6" strokeWidth={1.8} />);
  }
  return (
    <g opacity={op}>
      {pts.map((p, i) => <line key={i} x1={x} y1={y} x2={x + sx * p[0] * s} y2={y + sy * p[1] * s} stroke="#e8e2d6" strokeWidth={2} />)}
      {arcos}
    </g>
  );
};

const Chave: React.FC<{x: number; y: number; rot: number; cor?: string}> = ({x, y, rot, cor = COR.latao}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <line x1={0} y1={0} x2={0} y2={34} stroke={TRACO} strokeWidth={4} />
    <circle cx={0} cy={4} r={9} fill="none" stroke={TRACO} strokeWidth={8} />
    <circle cx={0} cy={4} r={9} fill="none" stroke={cor} strokeWidth={3.4} />
    <rect x={-3} y={12} width={6} height={30} fill={cor} {...STF} />
    <rect x={3} y={30} width={8} height={5} fill={cor} {...STF} />
    <rect x={3} y={38} width={6} height={4} fill={cor} {...STF} />
  </g>
);

const Pote: React.FC<{x: number; y: number; cor: string}> = ({x, y, cor}) => (
  <g>
    <rect x={x} y={y} width={44} height={62} rx={9} fill="#9fd0c8" opacity={0.85} {...ST} />
    <rect x={x + 5} y={y + 22} width={34} height={34} rx={6} fill={cor} />
    <rect x={x + 4} y={y - 8} width={36} height={12} rx={4} fill={COR.ferro} {...STF} />
    <rect x={x + 8} y={y + 8} width={5} height={30} rx={2} fill="#fff" opacity={0.5} />
  </g>
);

const Saco: React.FC<{x: number; y: number; w?: number; h?: number; rot?: number; label?: string}> = ({x, y, w = 130, h = 120, rot = 0, label}) => (
  <g transform={`rotate(${rot} ${x + w / 2} ${y + h})`}>
    <path d={`M${x + 14} ${y + 24} Q${x - 8} ${y + h * 0.5} ${x + 6} ${y + h - 10} Q${x + w / 2} ${y + h + 10} ${x + w - 6} ${y + h - 10} Q${x + w + 8} ${y + h * 0.5} ${x + w - 14} ${y + 24} Q${x + w / 2} ${y + 36} ${x + 14} ${y + 24} Z`} fill="#c9a96a" {...ST} />
    <path d={`M${x + 14} ${y + 24} Q${x + w / 2 - 6} ${y - 6} ${x + w / 2 - 10} ${y - 14} L${x + w / 2 + 12} ${y - 12} Q${x + w / 2 + 8} ${y + 4} ${x + w - 14} ${y + 24}`} fill="#b8975a" {...ST} />
    <path d={`M${x + w / 2 - 22} ${y + 22} Q${x + w / 2} ${y + 34} ${x + w / 2 + 22} ${y + 22}`} fill="none" stroke="#6b4a24" strokeWidth={6} strokeLinecap="round" />
    <path d={`M${x + 22} ${y + 50} L${x + 34} ${y + h - 18} M${x + w - 30} ${y + 52} L${x + w - 22} ${y + h - 22}`} stroke="#9a7b44" strokeWidth={3} fill="none" />
    <path d={`M${x + 30} ${y + 60} Q${x + 50} ${y + 70} ${x + 70} ${y + 60}`} stroke="#9a7b44" strokeWidth={3} fill="none" />
    {label && <text x={x + w / 2} y={y + h * 0.66} textAnchor="middle" fontFamily={FONTE_T} fontSize={26} fill="#5a2a14" opacity={0.8}>{label}</text>}
  </g>
);

const Prateleira: React.FC<{x: number; w: number; tiers: number[]; topo?: number}> = ({x, w, tiers, topo = 200}) => (
  <g>
    {[x, x + w - 30].map((px, i) => (
      <g key={i} transform={`rotate(${i ? -0.7 : 0.9} ${px + 15} 880)`}>
        <rect x={px} y={topo} width={30} height={690} rx={6} fill={COR.madeiraEscura} {...ST} />
        <rect x={px + 5} y={topo + 6} width={7} height={678} fill={COR.madeira} opacity={0.6} />
      </g>
    ))}
    {tiers.map((ty, i) => (
      <g key={i}>
        <path d={`M${x - 14} ${ty} Q${x + w / 2} ${ty + (i % 2 ? 7 : -7)} ${x + w + 14} ${ty} L${x + w + 14} ${ty + 24} Q${x + w / 2} ${ty + 24 + (i % 2 ? 7 : -7)} ${x - 14} ${ty + 24} Z`} fill={COR.madeira} {...ST} />
        <path d={`M${x} ${ty + 4} Q${x + w / 2} ${ty + 4} ${x + w} ${ty + 4}`} stroke={COR.madeiraRealce} strokeWidth={4} fill="none" opacity={0.8} />
        <rect x={x} y={ty + 26} width={w} height={8} fill={COR.sombra} />
      </g>
    ))}
    <path d={`M${x + 30} ${tiers[0] + 24} L${x + 110} ${tiers[0] + 110}`} stroke={TRACO} strokeWidth={9} />
    <path d={`M${x + 30} ${tiers[0] + 24} L${x + 110} ${tiers[0] + 110}`} stroke={COR.madeira} strokeWidth={4} />
  </g>
);

// ---------- FUNDO ----------
export const FundoDeposito: React.FC<PropsSala> = ({frame, apagada = false, inundada = false, trancada = false, armadilha = false, bilhete = false}) => {
  const f = frame;
  const fl = apagada ? 0 : chama(f, 1.3);
  const balanco = 2.4 * Math.sin(f / 21);
  const olho = f % 160 > 104 && f % 160 < 126; // gato abre um olho
  const aranha = 30 + 24 * Math.sin(f / 26);
  const planks: React.ReactNode[] = [];
  for (let i = 0; i < 21; i++) {
    const x = i * 96 - 6;
    planks.push(
      <g key={i}>
        <rect x={x} y={0} width={96} height={890} fill={i % 2 ? COR.tabuaFundo : COR.tabuaFundo2} />
        <rect x={x + 8} y={0} width={9} height={890} fill={COR.madeira} opacity={0.18} />
        <path d={`M${x + 56} ${60 + ruido(i) * 300} q${6 * (ruido(i + 5) - 0.5)} 120 ${10 * (ruido(i + 9) - 0.5)} ${200 + ruido(i + 2) * 200}`} stroke={TRACO} strokeWidth={2.4} fill="none" opacity={0.35} />
        <ellipse cx={x + 30 + ruido(i + 11) * 40} cy={150 + ruido(i + 21) * 600} rx={9} ry={14} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={2.4} opacity={0.7} />
      </g>,
    );
    planks.push(<line key={`l${i}`} x1={x} y1={0} x2={x} y2={890} stroke={TRACO} strokeWidth={4} opacity={0.75} />);
  }
  const soalho: React.ReactNode[] = [];
  for (let r = 0; r < 4; r++) {
    const y = 880 + r * 56 + r * r * 4;
    soalho.push(<line key={`h${r}`} x1={0} y1={y} x2={W} y2={y} stroke={TRACO} strokeWidth={r ? 4 : 6} opacity={0.85} />);
    for (let c = 0; c < 8; c++) {
      const x = ((c * 270 + r * 130 + ruido(r * 9 + c) * 40) % 2000) - 20;
      soalho.push(<line key={`v${r}${c}`} x1={x} y1={y} x2={x + (r - 1) * 12} y2={y + 56 + r * 4} stroke={TRACO} strokeWidth={3} opacity={0.7} />);
    }
  }
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id="dep-lamp" cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor={COR.luzForte} stopOpacity={0.55} />
          <stop offset="0.3" stopColor={COR.luz} stopOpacity={0.3} />
          <stop offset="1" stopColor={COR.brasa} stopOpacity={0} />
        </radialGradient>
        <linearGradient id="dep-teto" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#0c0604" stopOpacity={0.75} />
          <stop offset="1" stopColor="#0c0604" stopOpacity={0} />
        </linearGradient>
        <linearGradient id="dep-feixe" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#fff6d8" stopOpacity={apagada ? 0.35 : 0.42} />
          <stop offset="1" stopColor="#fff6d8" stopOpacity={0.04} />
        </linearGradient>
        <linearGradient id="dep-chao" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#4a2c18" />
          <stop offset="1" stopColor="#2f1a0e" />
        </linearGradient>
      </defs>
      {/* parede */}
      <rect width={W} height={H} fill={COR.tabuaFundo2} />
      {planks}
      <rect x={0} y={0} width={W} height={500} fill="url(#dep-teto)" />
      {/* rabisco quase apagado */}
      <text x={1030} y={560} fontFamily={FONTE_T} fontSize={34} fill="#2b1a10" opacity={0.45} transform="rotate(-6 1030 560)">SOCORRO</text>
      <path d="M1032 570 l190 -20" stroke="#2b1a10" strokeWidth={2} opacity={0.25} />
      {/* piso */}
      <rect x={0} y={880} width={W} height={200} fill="url(#dep-chao)" />
      {soalho}
      <rect x={0} y={872} width={W} height={14} fill={COR.madeiraEscura} {...STF} />
      {/* teto e vigas */}
      <rect x={0} y={0} width={W} height={84} fill={COR.madeiraEscura} />
      {[0, 1, 2, 3, 4, 5, 6].map((i) => <rect key={i} x={i * 310 - 30} y={0} width={46} height={84} fill={COR.madeira} opacity={0.35} />)}
      <rect x={0} y={72} width={W} height={20} fill="#331c0e" {...ST} />
      {/* grade de ventilação */}
      <rect x={GRADE.x1 - 14} y={GRADE.y - 70} width={GRADE.x2 - GRADE.x1 + 28} height={86} rx={6} fill="#1b1008" {...ST} />
      <rect x={GRADE.x1} y={GRADE.y - 56} width={GRADE.x2 - GRADE.x1} height={58} fill={apagada ? '#1c2a48' : '#fff0c0'} />
      {[0, 1, 2, 3, 4, 5, 6].map((i) => <rect key={i} x={GRADE.x1 + 8 + i * 22} y={GRADE.y - 58} width={9} height={62} fill={COR.ferro} stroke={TRACO} strokeWidth={3} />)}
      <rect x={GRADE.x1} y={GRADE.y - 34} width={GRADE.x2 - GRADE.x1} height={9} fill={COR.ferro} stroke={TRACO} strokeWidth={3} />
      <polygon points={`${GRADE.x1},${GRADE.y} ${GRADE.x2},${GRADE.y} 1110,905 760,905`} fill="url(#dep-feixe)" />
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => {
        const t = ((f * 0.5 + i * 130) % 800) / 800;
        return <circle key={i} cx={GRADE.x1 + 30 + ruido(i) * 100 + (t * (ruido(i + 4) * 160 - 80))} cy={GRADE.y + t * 800} r={3 + ruido(i + 2) * 2} fill="#fffbe6" opacity={0.7 * Math.sin(t * Math.PI)} />;
      })}
      {/* prateleiras */}
      <Prateleira x={50} w={590} tiers={[330, 560, 790]} />
      <Prateleira x={1500} w={380} tiers={[330, 560, 790]} />
      {/* esquerda: topo */}
      <Caixote x={82} y={206} w={150} h={124} rot={-1.5} seed={2} label="BATATA" />
      <Caixote x={246} y={236} w={120} h={94} rot={1.5} seed={4} label="PREGOS" cor={COR.madeira} escura={COR.madeiraEscura} />
      <Caixote x={560} y={216} w={70} h={114} rot={-1} seed={6} label="NÃO MEXER" tipo="tinta" />
      {/* gato dormindo na caixa */}
      <g>
        <path d={`M${GATO.x - 10} ${GATO.y + 52} q-34 30 -24 60`} stroke={TRACO} strokeWidth={14} fill="none" strokeLinecap="round" />
        <path d={`M${GATO.x - 10} ${GATO.y + 52} q-34 30 -24 60`} stroke="#1a1a24" strokeWidth={7} fill="none" strokeLinecap="round" />
        <g transform={`translate(0 ${GATO.y + 70}) scale(1 ${1 + 0.035 * Math.sin(f / 13)}) translate(0 ${-(GATO.y + 70)})`}>
          <ellipse cx={GATO.x + 62} cy={GATO.y + 30} rx={74} ry={34} fill="#1a1a24" {...ST} />
          <path d={`M${GATO.x + 10} ${GATO.y + 14} q50 -14 100 -4`} stroke="#4a4a64" strokeWidth={5} fill="none" strokeLinecap="round" />
          <ellipse cx={GATO.x + 118} cy={GATO.y + 22} rx={30} ry={25} fill="#1a1a24" {...ST} />
          <path d={`M${GATO.x + 98} ${GATO.y + 4} l-4 -28 l24 14 Z M${GATO.x + 126} ${GATO.y + 2} l12 -26 l12 26 Z`} fill="#1a1a24" {...ST} />
          <path d={`M${GATO.x + 101} ${GATO.y - 6} l-1 -12 l10 6 Z`} fill="#8a4a5a" />
          {olho ? (
            <g>
              <ellipse cx={GATO.x + 130} cy={GATO.y + 22} rx={7} ry={5} fill="#ffe14a" stroke={TRACO} strokeWidth={2} />
              <rect x={GATO.x + 129} y={GATO.y + 18} width={2.6} height={8} rx={1.3} fill={TRACO} />
              <path d={`M${GATO.x + 104} ${GATO.y + 26} q8 5 16 0`} stroke="#6a6a86" strokeWidth={3} fill="none" strokeLinecap="round" />
            </g>
          ) : (
            <path d={`M${GATO.x + 104} ${GATO.y + 25} q8 6 16 0 M${GATO.x + 122} ${GATO.y + 25} q8 6 16 0`} stroke="#6a6a86" strokeWidth={3.4} fill="none" strokeLinecap="round" />
          )}
          <ellipse cx={GATO.x + 140} cy={GATO.y + 35} rx={4} ry={3} fill="#c06a7a" />
          <path d={`M${GATO.x + 138} ${GATO.y + 36} l30 -6 M${GATO.x + 138} ${GATO.y + 40} l30 6`} stroke="#8a8aa0" strokeWidth={1.6} />
        </g>
        <Caixote x={GATO.x - 20} y={GATO.y + 40} w={190} h={30} rot={0} seed={8} cor={COR.madeira} escura={COR.madeiraEscura} />
      </g>
      {/* direita: topo */}
      <Caixote x={1750} y={226} w={120} h={104} rot={1.5} seed={9} label="NÃO MEXER" tipo="tinta" />
      <Pote x={1530} y={268} cor="#6aa23a" />
      <Pote x={1584} y={272} cor="#d8782a" />
      <Pote x={1640} y={266} cor="#b8334a" />
      {/* meio e baixo, esquerda */}
      <Caixote x={90} y={440} w={140} h={120} rot={1} seed={12} cor={COR.madeira} escura={COR.madeiraEscura} />
      <Caixote x={250} y={470} w={110} h={90} rot={-2} seed={14} label="PREGOS" />
      <Saco x={470} y={444} w={120} h={116} rot={3} label="MILHO" />
      <Caixote x={80} y={680} w={190} h={110} rot={-1} seed={16} label="BATATA" />
      <Caixote x={300} y={702} w={140} h={88} rot={2} seed={18} cor={COR.madeira} escura={COR.madeiraEscura} />
      <Saco x={470} y={676} w={130} h={114} rot={-4} />
      {/* ferramentas penduradas */}
      <g transform="translate(700 330) rotate(-9)">
        <path d="M-12 -6 q-6 40 6 62 l28 0 q12 -22 6 -62 q-14 -10 -40 0 Z" fill={COR.madeira} {...ST} />
        <ellipse cx={2} cy={22} rx={9} ry={14} fill={COR.sombra} stroke={TRACO} strokeWidth={3} />
        <path d="M-22 56 L36 56 L26 316 L-6 336 Z" fill={COR.ferroClaro} {...ST} />
        <path d="M36 56 L26 316 l10 2 l8 -30 l-8 -8 l8 -8 l-8 -8 l8 -8 l-8 -8 l8 -8 l-8 -8 l8 -8 l-8 -8 l8 -8 l-8 -8 l8 -8 l-8 -8 l8 -8 Z" fill={COR.ferro} stroke={TRACO} strokeWidth={2.5} />
        <path d="M-14 64 L-8 300" stroke="#fff" strokeWidth={5} opacity={0.4} />
        <path d="M-2 120 L8 100 M0 200 L10 180" stroke={COR.ferrugem} strokeWidth={6} opacity={0.6} />
        <circle cx={2} cy={-6} r={6} fill={COR.ferro} {...STF} />
      </g>
      <g transform="translate(786 300) rotate(2.5)">
        <rect x={-6} y={0} width={13} height={430} rx={5} fill={COR.madeiraClara} {...ST} />
        <rect x={-3} y={6} width={3.5} height={410} fill={COR.madeiraRealce} opacity={0.7} />
        <path d="M-8 10 L58 -6 Q70 24 54 52 L26 40 L-8 34 Z" fill={COR.ferro} {...ST} />
        <path d="M-2 14 L50 2" stroke={COR.ferroClaro} strokeWidth={5} opacity={0.9} />
        <path d="M30 28 L40 44" stroke={COR.ferrugem} strokeWidth={5} opacity={0.8} />
        <rect x={-10} y={30} width={20} height={14} rx={3} fill={COR.ferro} {...STF} />
      </g>
      <g transform="translate(738 380) rotate(10)">
        <rect x={-6} y={0} width={13} height={118} rx={5} fill={COR.madeiraClara} {...ST} />
        <rect x={-3} y={6} width={3.5} height={100} fill={COR.madeiraRealce} opacity={0.7} />
        <path d="M-34 -12 L-34 18 L36 18 L36 -4 L12 -4 L8 -16 L-30 -16 Z" fill={COR.ferro} {...ST} />
        <path d="M-28 -10 L4 -10" stroke={COR.ferroClaro} strokeWidth={5} />
      </g>
      {[[700, 330], [786, 300], [738, 372]].map((p, i) => <circle key={i} cx={p[0]} cy={p[1]} r={6} fill={COR.ferro} {...STF} />)}
      {/* quadro de chaves */}
      <g transform="rotate(-1.5 1110 400)">
        <rect x={1034} y={334} width={170} height={130} rx={8} fill={COR.madeira} {...ST} />
        <rect x={1044} y={344} width={150} height={110} rx={4} fill={COR.madeiraEscura} opacity={0.5} />
        <rect x={1062} y={318} width={114} height={30} rx={4} fill={COR.papel} {...STF} />
        <text x={1119} y={341} textAnchor="middle" fontFamily={FONTE_T} fontSize={24} fill="#5a2a14">CHAVES</text>
        {[0, 1, 2, 3, 4].map((i) => (
          <g key={i}>
            <circle cx={1060 + i * 30} cy={364} r={4.5} fill={COR.ferro} {...STF} />
            {i !== 2 && <Chave x={1060 + i * 30} y={364} rot={(ruido(i + 40) - 0.5) * 10 + Math.sin(f / 30 + i) * 1.2} cor={i % 2 ? COR.latao : COR.ferroClaro} />}
          </g>
        ))}
        <circle cx={1090} cy={364} r={5} fill={COR.ferro} {...STF} />
      </g>
      {/* carrinho de mão */}
      <g>
        <path d="M600 760 L790 736 L770 828 Q690 850 628 820 Z" fill="#3f7a6a" {...ST} />
        <path d="M606 764 L784 742" stroke="#7ac0a8" strokeWidth={6} opacity={0.8} />
        <path d="M640 800 Q690 818 744 806 L736 826 Q690 836 650 824 Z" fill="#2c5a4e" opacity={0.7} />
        <path d="M788 738 L930 700 M772 826 L920 772" stroke={TRACO} strokeWidth={14} strokeLinecap="round" />
        <path d="M788 738 L930 700 M772 826 L920 772" stroke={COR.madeiraClara} strokeWidth={7} strokeLinecap="round" />
        <path d="M670 836 L650 884 M752 828 L772 884" stroke={TRACO} strokeWidth={14} strokeLinecap="round" />
        <path d="M670 836 L650 884 M752 828 L772 884" stroke={COR.madeira} strokeWidth={7} strokeLinecap="round" />
        <circle cx={606} cy={846} r={36} fill="#222" {...ST} />
        <circle cx={606} cy={846} r={14} fill={COR.ferroClaro} {...STF} />
        {[0, 1, 2, 3, 4, 5].map((i) => <line key={i} x1={606} y1={846} x2={606 + 28 * Math.cos(i * 1.05)} y2={846 + 28 * Math.sin(i * 1.05)} stroke={COR.ferro} strokeWidth={2.4} />)}
        <path d="M630 752 q10 -30 40 -20 q-6 24 -40 20 Z" fill="#6a8a3a" stroke={TRACO} strokeWidth={3} />
      </g>
      {/* sacos no chão e lata de querosene */}
      <Saco x={1020} y={770} w={150} h={116} rot={-2} label="MILHO" />
      <Saco x={1130} y={740} w={130} h={146} rot={5} />
      <g>
        <rect x={1262} y={792} width={66} height={92} rx={9} fill="#c8402a" {...ST} />
        <rect x={1270} y={800} width={9} height={76} rx={3} fill="#ff9a7a" opacity={0.55} />
        <rect x={1262} y={826} width={66} height={32} fill={COR.papel} {...STF} />
        <text x={1295} y={848} textAnchor="middle" fontFamily={FONTE} fontWeight={800} fontSize={11} fill="#3a2414">QUEROSENE</text>
        <path d="M1278 792 q17 -34 34 0" fill="none" stroke={TRACO} strokeWidth={9} />
        <path d="M1278 792 q17 -34 34 0" fill="none" stroke={COR.ferro} strokeWidth={4} />
        <rect x={1300} y={778} width={22} height={16} rx={3} fill={COR.ferro} {...STF} />
      </g>
      {/* porta do depósito */}
      <g>
        <rect x={1304} y={262} width={188} height={622} rx={14} fill={COR.madeiraEscura} {...ST} />
        <path d="M1322 884 L1322 292 Q1398 262 1474 292 L1474 884 Z" fill="#241309" {...ST} />
        {[0, 1, 2, 3].map((i) => <line key={i} x1={1322 + i * 38 + 19} y1={284} x2={1322 + i * 38 + 19} y2={884} stroke={TRACO} strokeWidth={3.5} opacity={0.8} />)}
        <path d="M1322 420 L1474 420 M1322 700 L1474 700" stroke={COR.ferro} strokeWidth={14} />
        <path d="M1322 420 L1474 420 M1322 700 L1474 700" stroke={TRACO} strokeWidth={3} />
        <circle cx={1450} cy={560} r={10} fill={COR.latao} {...STF} />
        <rect x={1328} y={196} width={140} height={48} rx={6} fill={COR.madeira} transform="rotate(-2 1398 220)" {...ST} />
        <text x={1398} y={232} textAnchor="middle" fontFamily={FONTE_T} fontSize={30} fill="#f0d9a0" transform="rotate(-2 1398 220)">DEPÓSITO</text>
        {trancada && (
          <g>
            <path d="M1296 330 L1500 470" stroke={TRACO} strokeWidth={46} strokeLinecap="round" />
            <path d="M1296 330 L1500 470" stroke={COR.madeiraClara} strokeWidth={36} strokeLinecap="round" />
            <path d="M1304 340 L1480 456" stroke={COR.madeiraRealce} strokeWidth={5} opacity={0.8} />
            <path d="M1500 560 L1296 700" stroke={TRACO} strokeWidth={46} strokeLinecap="round" />
            <path d="M1500 560 L1296 700" stroke={COR.madeira} strokeWidth={36} strokeLinecap="round" />
            <path d="M1296 596 L1500 600" stroke={TRACO} strokeWidth={46} strokeLinecap="round" />
            <path d="M1296 596 L1500 600" stroke={COR.madeiraClara} strokeWidth={36} strokeLinecap="round" />
            {[[1312, 340], [1484, 456], [1486, 568], [1310, 694], [1312, 596], [1486, 600]].map((p, i) => <circle key={i} cx={p[0]} cy={p[1]} r={5.5} fill={COR.ferro} {...STF} />)}
            {Array.from({length: 14}).map((_, i) => (
              <ellipse key={i} cx={1310 + i * 14 + (i % 2) * 2} cy={514 + Math.sin(i * 0.9) * 6 + (i % 2 ? 4 : 0)} rx={9} ry={5.5} fill="none" stroke={COR.ferroClaro} strokeWidth={4} transform={`rotate(${i % 2 ? 80 : 0} ${1310 + i * 14} 514)`} />
            ))}
            <rect x={1382} y={500} width={32} height={34} rx={6} fill={COR.latao} {...ST} />
            <path d="M1388 500 q10 -22 20 0" fill="none" stroke={COR.ferroClaro} strokeWidth={5} />
          </g>
        )}
      </g>
      {/* teias e aranha */}
      <Teia x={0} y={84} sx={1} sy={1} s={210} />
      <Teia x={W} y={84} sx={-1} sy={1} s={180} />
      <Teia x={640} y={330} sx={-1} sy={1} s={90} op={0.55} />
      <Teia x={1500} y={330} sx={1} sy={1} s={90} op={0.55} />
      <g>
        <line x1={150} y1={84} x2={150} y2={84 + aranha + 26} stroke="#e8e2d6" strokeWidth={1.8} />
        <ellipse cx={150} cy={84 + aranha + 36} rx={11} ry={9} fill="#1a1a1a" stroke={TRACO} strokeWidth={2} />
        {[-1, 1].map((s) => [0, 1, 2].map((j) => <path key={`${s}${j}`} d={`M${150 + s * 8} ${84 + aranha + 34 + j * 3} l${s * 13} ${-8 + j * 8}`} stroke={TRACO} strokeWidth={2.2} fill="none" />))}
      </g>
      {/* rato espiando */}
      <g>
        <ellipse cx={30} cy={880} rx={34} ry={14} fill="#120a05" {...STF} />
        <ellipse cx={46} cy={868} rx={22} ry={16} fill="#8a8a96" {...STF} />
        <circle cx={34} cy={850} r={9} fill="#d89aa0" {...STF} />
        <circle cx={52} cy={846} r={9} fill="#d89aa0" {...STF} />
        <circle cx={56} cy={866} r={Math.sin(f / 20) > 0.92 ? 0.6 : 3} fill="#111" />
        <circle cx={68} cy={872} r={3.2} fill="#d86a7a" />
        <path d="M66 874 l22 -2 M66 876 l20 6" stroke="#ddd" strokeWidth={1.4} />
      </g>
      {/* armadilha de urso */}
      {armadilha && (
        <g>
          <ellipse cx={1432} cy={968} rx={118} ry={30} fill={COR.sombra} />
          <path d="M1432 968 q130 40 330 -10" stroke={COR.ferro} strokeWidth={5} fill="none" strokeDasharray="14 5" />
          <path d="M1316 968 a116 28 0 0 1 232 0 a116 28 0 0 1 -232 0 Z" fill={COR.ferrugem} {...ST} />
          <ellipse cx={1432} cy={968} rx={80} ry={16} fill="#2f1608" {...STF} />
          <path d="M1332 964 Q1350 880 1432 872 Q1360 900 1352 962 Z" fill={COR.ferrugem} {...ST} />
          <path d="M1532 964 Q1514 880 1432 872 Q1504 900 1512 962 Z" fill="#8c421f" {...ST} />
          {[0, 1, 2, 3, 4].map((i) => <path key={`a${i}`} d={`M${1342 + i * 7 + 4} ${934 - i * 12} l-16 ${-10} l8 22 Z`} fill={COR.ferroClaro} {...STF} />)}
          {[0, 1, 2, 3, 4].map((i) => <path key={`b${i}`} d={`M${1522 - i * 7 - 4} ${934 - i * 12} l16 ${-10} l-8 22 Z`} fill={COR.ferroClaro} {...STF} />)}
          <rect x={1400} y={956} width={64} height={22} rx={5} fill={COR.ferro} {...ST} />
          <circle cx={1432} cy={967} r={5} fill={COR.ferrugem} {...STF} />
        </g>
      )}
      {/* bilhete caído sob a grade */}
      {bilhete && (
        <g transform="rotate(-8 930 960)">
          <ellipse cx={936} cy={966} rx={64} ry={16} fill={COR.sombra} />
          <path d="M880 936 L986 930 L992 984 L884 992 Z" fill={COR.papel} {...ST} />
          <path d="M986 930 l-16 24 l22 -2 Z" fill="#d8c898" {...STF} />
          {[0, 1, 2].map((i) => <path key={i} d={`M894 ${950 + i * 11} q${20 + i * 4} ${-6 + i * 3} ${60 - i * 6} ${i % 2 ? 2 : -2}`} stroke="#6a4a2a" strokeWidth={2.4} fill="none" />)}
          <ellipse cx={934} cy={962} rx={84 + 6 * Math.sin(f / 8)} ry={26} fill="#fff6c0" opacity={0.16 + 0.08 * Math.sin(f / 8)} />
          <path d={`M${1000 + 4 * Math.sin(f / 6)} 920 l5 -14 l5 14 l14 5 l-14 5 l-5 14 l-5 -14 l-14 -5 Z`} fill="#fffbe0" opacity={0.6 + 0.4 * Math.sin(f / 6)} />
        </g>
      )}
      {/* lampião */}
      <g transform={`rotate(${balanco} ${LAMPADA.x} 84)`}>
        <line x1={LAMPADA.x} y1={84} x2={LAMPADA.x} y2={LAMPADA.y - 62} stroke={TRACO} strokeWidth={8} />
        <line x1={LAMPADA.x} y1={84} x2={LAMPADA.x} y2={LAMPADA.y - 62} stroke={COR.ferroClaro} strokeWidth={3} strokeDasharray="10 5" />
        <path d={`M${LAMPADA.x - 22} ${LAMPADA.y - 28} q22 -50 44 0`} fill="none" stroke={TRACO} strokeWidth={8} />
        <path d={`M${LAMPADA.x - 30} ${LAMPADA.y - 26} L${LAMPADA.x - 18} ${LAMPADA.y - 52} L${LAMPADA.x + 18} ${LAMPADA.y - 52} L${LAMPADA.x + 30} ${LAMPADA.y - 26} Z`} fill={COR.ferro} {...ST} />
        <path d={`M${LAMPADA.x - 28} ${LAMPADA.y - 24} L${LAMPADA.x - 24} ${LAMPADA.y + 40} L${LAMPADA.x + 24} ${LAMPADA.y + 40} L${LAMPADA.x + 28} ${LAMPADA.y - 24} Z`} fill={apagada ? '#3c4660' : '#ffe9a0'} opacity={apagada ? 0.7 : 0.95} {...ST} />
        {!apagada && <path d={`M${LAMPADA.x} ${LAMPADA.y + 32} q-16 -20 -5 -44 q4 14 9 8 q10 14 -4 36 Z`} fill={COR.brasa} transform={`translate(${LAMPADA.x} ${LAMPADA.y + 32}) scale(${0.95 + 0.1 * fl} ${0.92 + 0.16 * fl}) translate(${-LAMPADA.x} ${-(LAMPADA.y + 32)})`} />}
        {!apagada && <path d={`M${LAMPADA.x} ${LAMPADA.y + 28} q-8 -14 -2 -28 q9 12 2 28 Z`} fill="#fff6c8" />}
        <line x1={LAMPADA.x - 14} y1={LAMPADA.y - 24} x2={LAMPADA.x - 14} y2={LAMPADA.y + 40} stroke={TRACO} strokeWidth={3} />
        <line x1={LAMPADA.x + 14} y1={LAMPADA.y - 24} x2={LAMPADA.x + 14} y2={LAMPADA.y + 40} stroke={TRACO} strokeWidth={3} />
        <rect x={LAMPADA.x - 34} y={LAMPADA.y + 38} width={68} height={16} rx={5} fill={COR.ferro} {...ST} />
      </g>
      {!apagada && <circle cx={LAMPADA.x + balanco * 6} cy={LAMPADA.y + 10} r={700 * (0.9 + 0.1 * fl)} fill="url(#dep-lamp)" />}
      {!apagada && <circle cx={LAMPADA.x + balanco * 6} cy={LAMPADA.y + 10} r={34} fill={COR.luzForte} opacity={0.5 * fl} />}
      {inundada && <ellipse cx={960} cy={900} rx={900} ry={20} fill={COR.sombra} opacity={0.5} />}
    </svg>
  );
};

// ---------- FRENTE ----------
export const FrenteDeposito: React.FC<PropsSala> = ({frame, apagada = false, inundada = false, bilhete = false, digito = null}) => {
  const f = frame;
  const poeira: React.ReactNode[] = [];
  for (let i = 0; i < 26; i++) {
    const vx = 0.25 + ruido(i + 3) * 0.6;
    const x = (ruido(i) * 2100 + f * vx * 1.4) % 2000 - 40;
    const y = ((ruido(i + 50) * 1200 - f * (0.3 + ruido(i + 9) * 0.5) + 2400) % 1150) - 30 + 8 * Math.sin(f / 15 + i);
    const r = 2 + ruido(i + 20) * (i < 5 ? 7 : 3.4);
    poeira.push(<circle key={i} cx={x} cy={y} r={r} fill={i < 5 ? 'url(#depf-bokeh)' : '#fff3cf'} opacity={apagada ? 0.18 : i < 5 ? 0.5 : 0.5 * (0.6 + 0.4 * Math.sin(f / 10 + i))} />);
  }
  const onda = (y0: number, amp: number, fase: number, off: number) => {
    let d = `M-20 ${y0}`;
    for (let x = -20; x <= 1960; x += 40) d += ` L${x} ${y0 + amp * Math.sin(x / 70 + f / 9 + fase) + off * Math.sin(x / 31 - f / 6)}`;
    return d;
  };
  const sup = onda(840, 7, 0, 2.5);
  const olho = f % 160 > 104 && f % 160 < 126;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id="depf-vinheta" cx="50%" cy="48%" r="75%">
          <stop offset="0.45" stopColor="#0a0402" stopOpacity={0} />
          <stop offset="1" stopColor="#0a0402" stopOpacity={0.78} />
        </radialGradient>
        <radialGradient id="depf-bokeh" cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor="#fff3cf" stopOpacity={0.9} />
          <stop offset="1" stopColor="#fff3cf" stopOpacity={0.15} />
        </radialGradient>
        <linearGradient id="depf-agua" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#4a9aa0" stopOpacity={0.55} />
          <stop offset="1" stopColor="#1c3a52" stopOpacity={0.82} />
        </linearGradient>
        <radialGradient id="depf-escuro" cx="50%" cy="60%" r="70%">
          <stop offset="0" stopColor="#0a1020" stopOpacity={0.6} />
          <stop offset="0.5" stopColor="#060a18" stopOpacity={0.84} />
          <stop offset="1" stopColor="#030510" stopOpacity={0.95} />
        </radialGradient>
      </defs>
      {/* pilha de caixas: esconde o corpo, só os pés aparecem embaixo */}
      <g>
        <ellipse cx={1650} cy={892} rx={130} ry={14} fill={COR.sombra} />
        <Caixote x={1558} y={780} w={184} h={110} seed={21} label="PREGOS" />
        <Caixote x={1566} y={680} w={100} h={100} seed={23} rot={-2} cor={COR.madeira} escura={COR.madeiraEscura} />
        <Caixote x={1668} y={684} w={78} h={96} seed={25} rot={2} label="BATATA" />
        <Caixote x={1576} y={586} w={160} h={96} seed={27} rot={1.5} label="NÃO MEXER" tipo="tinta" />
        <Caixote x={1584} y={492} w={92} h={94} seed={29} rot={-2} />
        <Saco x={1680} y={470} w={100} h={118} rot={6} />
        <Caixote x={1596} y={410} w={110} h={84} seed={31} rot={3} cor={COR.madeira} escura={COR.madeiraEscura} />
        <Caixote x={1612} y={326} w={96} h={84} seed={33} rot={-3} label="BATATA" />
      </g>
      {/* caixa de ferramentas vermelha com a etiqueta (pista real) */}
      <g>
        <ellipse cx={130} cy={1008} rx={150} ry={20} fill={COR.sombra} />
        <path d="M60 880 q70 -70 140 0" fill="none" stroke={TRACO} strokeWidth={14} />
        <path d="M60 880 q70 -70 140 0" fill="none" stroke={COR.ferroClaro} strokeWidth={6} />
        <rect x={14} y={870} width={232} height={134} rx={16} fill="#b8281c" {...ST} />
        <rect x={14} y={870} width={232} height={44} rx={16} fill="#d8402e" {...ST} />
        <path d="M30 884 L190 884" stroke="#ff9a82" strokeWidth={6} opacity={0.8} />
        <rect x={108} y={896} width={44} height={34} rx={6} fill={COR.ferroClaro} {...ST} />
        <circle cx={130} cy={912} r={5} fill={TRACO} />
        <path d="M30 960 l30 -22 l16 12 M180 940 l30 20 M60 990 l50 -12" stroke="#6a1610" strokeWidth={5} fill="none" opacity={0.6} />
        <circle cx={34} cy={980} r={5} fill={TRACO} /><circle cx={226} cy={980} r={5} fill={TRACO} />
        <path d="M130 912 q40 40 60 70" stroke="#e8e0cc" strokeWidth={3} fill="none" />
        <g transform={`rotate(${-8 + 2.2 * Math.sin(f / 18)} 190 982)`}>
          <path d="M190 982 l10 6" stroke="#e8e0cc" strokeWidth={3} />
          <rect x={150} y={976} width={196} height={96} rx={8} fill="#e8d6a2" {...ST} />
          <circle cx={168} cy={992} r={7} fill="#2b1a10" opacity={0.7} />
          <path d="M150 1048 l30 -16 l-4 24 Z" fill="#cdb882" opacity={0.7} />
          <path d="M300 1066 q40 -20 46 -50" stroke="#a87a3a" strokeWidth={6} opacity={0.3} fill="none" />
          {digito !== null && digito !== undefined ? (
            <text x={248} y={1042} textAnchor="middle" fontFamily="Poppins" fontWeight={800} fontSize={52} fill="#2a1408" stroke="#2a1408" strokeWidth={0.8} letterSpacing={1}>{`2º = ${digito}`}</text>
          ) : (
            <g>
              <path d="M186 1024 q18 -22 36 0 q18 22 38 -6 M200 1050 q30 -10 60 4 q20 8 40 -6" stroke="#5a4a3a" strokeWidth={5} fill="none" opacity={0.35} />
              <ellipse cx={262} cy={1030} rx={60} ry={22} fill="#a88a58" opacity={0.45} />
            </g>
          )}
        </g>
      </g>
      {/* pá encostada na borda esquerda */}
      <g transform="rotate(4 20 1080)">
        <rect x={-6} y={300} width={22} height={560} rx={9} fill={COR.madeiraClara} {...ST} />
        <rect x={0} y={310} width={5} height={520} fill={COR.madeiraRealce} opacity={0.7} />
        <path d="M-6 860 L18 860 L28 1000 Q10 1040 -20 1010 L-20 880 Z" fill={COR.ferro} {...ST} />
        <path d="M2 870 L12 990" stroke={COR.ferroClaro} strokeWidth={6} opacity={0.8} />
        <rect x={-10} y={286} width={40} height={30} rx={10} fill={COR.madeira} {...ST} />
      </g>
      {/* balde e vassoura na borda direita */}
      <g>
        <ellipse cx={1832} cy={1052} rx={92} ry={16} fill={COR.sombra} />
        <path d="M1900 560 L1850 900" stroke={TRACO} strokeWidth={18} strokeLinecap="round" />
        <path d="M1900 560 L1850 900" stroke={COR.madeiraClara} strokeWidth={9} strokeLinecap="round" />
        <path d="M1780 900 L1800 1060 L1900 1060 L1920 900 Z" fill={COR.ferroClaro} {...ST} />
        <ellipse cx={1850} cy={900} rx={70} ry={14} fill={COR.ferro} {...ST} />
        <ellipse cx={1850} cy={902} rx={56} ry={9} fill="#1a1c22" />
        <path d="M1796 940 L1806 1040" stroke="#fff" strokeWidth={6} opacity={0.35} />
        <path d="M1790 980 L1912 986 M1798 1018 L1906 1022" stroke={COR.ferro} strokeWidth={4} opacity={0.6} />
        <path d="M1880 1000 q10 20 4 30" stroke={COR.ferrugem} strokeWidth={5} opacity={0.6} fill="none" />
      </g>
      {/* teia pendurada na frente */}
      <Teia x={W} y={0} sx={-1} sy={1} s={260} op={0.45} />
      {/* água da inundação */}
      {inundada && (
        <g>
          <path d={`${sup} L1960 1100 L-20 1100 Z`} fill="url(#depf-agua)" />
          <path d={sup} fill="none" stroke="#bfe8e8" strokeWidth={5} opacity={0.9} />
          <path d={onda(868, 6, 1.7, 2)} fill="none" stroke="#9ad4d8" strokeWidth={3.5} opacity={0.6} />
          <path d={onda(920, 8, 3.1, 3)} fill="none" stroke="#7ab8c4" strokeWidth={3} opacity={0.4} />
          <path d={onda(990, 9, 4.4, 3)} fill="none" stroke="#6aa6bc" strokeWidth={3} opacity={0.3} />
          {[0, 1, 2, 3, 4, 5, 6].map((i) => {
            const x = 140 + i * 280 + 30 * Math.sin(f / 40 + i);
            return <path key={i} d={`M${x} ${896 + (i % 3) * 36} l${70 + (i % 2) * 30} 0`} stroke="#d8f6f6" strokeWidth={4} strokeLinecap="round" opacity={0.3 + 0.2 * Math.sin(f / 12 + i)} />;
          })}
          {[0, 1, 2, 3, 4].map((i) => {
            const t = ((f * 0.7 + i * 53) % 160) / 160;
            return <circle key={`b${i}`} cx={330 + i * 330 + 20 * Math.sin(f / 9 + i)} cy={1040 - t * 190} r={5 + (i % 3) * 2} fill="none" stroke="#e4fafa" strokeWidth={2.4} opacity={0.7 * (1 - t)} />;
          })}
          <g transform={`translate(${720 + 14 * Math.sin(f / 33)} ${828 + 5 * Math.sin(f / 11)}) rotate(${6 * Math.sin(f / 19)})`}>
            <rect x={0} y={0} width={120} height={22} rx={6} fill={COR.madeira} {...ST} />
            <path d="M12 6 L100 6" stroke={COR.madeiraRealce} strokeWidth={4} />
          </g>
          <g transform={`translate(${1270 + 10 * Math.sin(f / 27 + 1)} ${832 + 4 * Math.sin(f / 13)})`}>
            <path d="M0 18 q22 -20 44 0 Z" fill="#d8402e" {...ST} />
            <rect x={-4} y={16} width={52} height={7} rx={3} fill="#fff" {...STF} />
          </g>
        </g>
      )}
      {/* poeira e vinheta */}
      {poeira}
      <rect width={W} height={H} fill="url(#depf-vinheta)" />
      {/* escuridão (luz apagada) */}
      {apagada && (
        <g>
          <rect width={W} height={H} fill="url(#depf-escuro)" />
          <polygon points={`${GRADE.x1},${GRADE.y} ${GRADE.x2},${GRADE.y} 1060,905 810,905`} fill="#8aa6e0" opacity={0.1} />
          <g opacity={0.9}>
            <ellipse cx={GATO.x + 130} cy={GATO.y + 22} rx={6} ry={olho ? 5 : 1.2} fill="#ffe14a" />
            {!olho && <ellipse cx={GATO.x + 130} cy={GATO.y + 22} rx={11} ry={11} fill="#ffe14a" opacity={0.0} />}
          </g>
        </g>
      )}
      {apagada && bilhete && <ellipse cx={934} cy={962} rx={90 + 8 * Math.sin(f / 8)} ry={28} fill="#e8f0ff" opacity={0.2 + 0.1 * Math.sin(f / 8)} />}
      {!apagada && <rect width={W} height={H} fill={COR.brasa} opacity={0.035 * chama(f, 1.3)} />}
    </svg>
  );
};
