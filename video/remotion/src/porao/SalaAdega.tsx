// Close da ADEGA do porão rural (1920x1080). Fundo (atrás das personagens) + Frente (na frente).
import React from 'react';
import {TRACO, LINHA, LINHA_FINA, COR, W, H, ruido, chama, PropsSala} from './estilo';

export const VAGAS_ADEGA: number[] = [260, 520, 780, 1040, 1300, 1560];
// Atrás do barril grande da Frente (x 1650-1900): só os pés (y ~ 930) aparecem embaixo dele.
export const ESCONDERIJO_ADEGA = {x: 1775, y: 930};

const LAMP = {x: 1000, y: 178}; // ponto de onde o lampião pende
const GRADE = {x: 640, w: 180}; // grade de ventilação no teto
const CHAO_PAREDE = 880; // base da parede / começo do chão
const S = {stroke: TRACO, strokeLinejoin: 'round', strokeLinecap: 'round'} as const;

const SOMBRA_TXT = {fontFamily: 'Poppins', fontWeight: 600} as const;

// ---------- utilidades ----------
const Teia: React.FC<{x: number; y: number; s: number; fx?: boolean; fy?: boolean}> = ({x, y, s, fx = false, fy = false}) => {
  const sx = fx ? -s : s;
  const sy = fy ? -s : s;
  const fios = [0, 18, 38, 60, 82, 90];
  return (
    <g transform={`translate(${x} ${y}) scale(${sx} ${sy})`} opacity={0.75} fill="none" stroke="#f1ead8" strokeWidth={2 / s} strokeLinecap="round">
      {fios.map((a) => (
        <line key={a} x1={0} y1={0} x2={Math.cos((a * Math.PI) / 180) * 150} y2={Math.sin((a * Math.PI) / 180) * 150} />
      ))}
      {[40, 75, 110, 145].map((r, i) => (
        <path key={r} d={fios.slice(0, -1).map((a, k) => {
          const a0 = (a * Math.PI) / 180; const a1 = (fios[k + 1] * Math.PI) / 180; const am = (a0 + a1) / 2;
          const px = Math.cos(a0) * r; const py = Math.sin(a0) * r;
          const qx = Math.cos(am) * (r - 7 - i); const qy = Math.sin(am) * (r - 7 - i);
          const ex = Math.cos(a1) * r; const ey = Math.sin(a1) * r;
          return `${k === 0 ? `M${px},${py}` : ''} Q${qx},${qy} ${ex},${ey}`;
        }).join(' ')} />
      ))}
    </g>
  );
};

const Garrafa: React.FC<{x: number; yb: number; h: number; cor: string; i: number; rot?: number; rotulo?: string; vazia?: boolean}> = ({x, yb, h, cor, i, rot = 0, rotulo, vazia = false}) => (
  <g transform={`rotate(${rot} ${x} ${yb})`}>
    <path d={`M${x - 17},${yb} L${x - 17},${yb - h * 0.5} Q${x - 17},${yb - h * 0.64} ${x - 6},${yb - h * 0.72} L${x - 6},${yb - h + 9} L${x + 6},${yb - h + 9} L${x + 6},${yb - h * 0.72} Q${x + 17},${yb - h * 0.64} ${x + 17},${yb - h * 0.5} L${x + 17},${yb} Z`}
      fill={cor} {...S} strokeWidth={LINHA_FINA} />
    <path d={`M${x + 8},${yb - 3} L${x + 17},${yb - 3} L${x + 17},${yb - h * 0.5} Q${x + 17},${yb - h * 0.64} ${x + 12},${yb - h * 0.68} Z`} fill="rgba(0,0,0,0.28)" />
    <path d={`M${x - 12},${yb - 6} L${x - 12},${yb - h * 0.48}`} stroke="rgba(255,255,255,0.4)" strokeWidth={3} strokeLinecap="round" />
    <rect x={x - 7} y={yb - h} width={14} height={13} rx={3} fill={vazia ? '#c9a46a' : '#8a2a22'} {...S} strokeWidth={LINHA_FINA} />
    {!vazia && <ellipse cx={x} cy={yb - h * 0.74} rx={15} ry={4} fill="rgba(220,210,190,0.35)" />}
    {rotulo && (
      <g>
        <rect x={x - 14} y={yb - h * 0.46} width={28} height={h * 0.26} rx={2} fill={COR.papel} stroke={TRACO} strokeWidth={1.8} transform={`rotate(${(i % 3) - 1} ${x} ${yb - h * 0.33})`} />
        <text x={x} y={yb - h * 0.3} fontSize={8.5} textAnchor="middle" fill="#3a2410" {...SOMBRA_TXT}>{rotulo}</text>
      </g>
    )}
  </g>
);

const Jarro: React.FC<{x: number; yb: number; r: number; cor: string; rotulo: string}> = ({x, yb, r, cor, rotulo}) => (
  <g>
    <path d={`M${x - 10},${yb - r * 2 + 4} Q${x - 10},${yb - r * 1.7} ${x - r},${yb - r * 1.2} Q${x - r - 6},${yb} ${x - r * 0.6},${yb} L${x + r * 0.6},${yb} Q${x + r + 6},${yb} ${x + r},${yb - r * 1.2} Q${x + 10},${yb - r * 1.7} ${x + 10},${yb - r * 2 + 4} Z`}
      fill={cor} {...S} strokeWidth={LINHA_FINA} />
    <path d={`M${x - r * 0.65},${yb - r * 0.4} Q${x - r * 0.9},${yb - r * 0.9} ${x - r * 0.5},${yb - r * 1.3}`} stroke="rgba(255,255,255,0.4)" strokeWidth={4} fill="none" strokeLinecap="round" />
    <rect x={x - 9} y={yb - r * 2 - 4} width={18} height={12} rx={3} fill="#c9a46a" {...S} strokeWidth={LINHA_FINA} />
    <rect x={x - r * 0.55} y={yb - r * 1.1} width={r * 1.1} height={r * 0.6} rx={3} fill={COR.papel} stroke={TRACO} strokeWidth={1.8} />
    <text x={x} y={yb - r * 0.7} fontSize={9} textAnchor="middle" fill="#3a2410" {...SOMBRA_TXT}>{rotulo}</text>
  </g>
);

const Barril: React.FC<{x: number; y: number; w: number; h: number; seed: number}> = ({x, y, w, h, seed}) => {
  const topo = (u: number) => y + 14 - 68 * u * (1 - u);
  const base = (u: number) => y + h - 14 + 68 * u * (1 - u);
  const aro = (u: number, l: number) => {
    const u2 = u + l / w;
    return `M${x + u * w},${topo(u)} L${x + u2 * w},${topo(u2)} L${x + u2 * w},${base(u2)} L${x + u * w},${base(u)} Z`;
  };
  return (
    <g>
      <path d={`M${x},${y + 14} Q${x + w / 2},${y - 20} ${x + w},${y + 14} L${x + w},${y + h - 14} Q${x + w / 2},${y + h + 20} ${x},${y + h - 14} Z`} fill={COR.madeira} {...S} strokeWidth={LINHA} />
      {[0.14, 0.28, 0.42, 0.56, 0.7, 0.84].map((t, k) => {
        const by = y + 14 + (h - 28) * t; const off = (t - 0.5) * 68;
        return <path key={k} d={`M${x + 4},${by} Q${x + w / 2},${by + off} ${x + w - 4},${by}`} fill="none" stroke={TRACO} strokeWidth={2.6} opacity={0.75} />;
      })}
      <path d={`M${x + 10},${y + 26} Q${x + w / 2},${y - 2} ${x + w - 10},${y + 26}`} fill="none" stroke={COR.madeiraRealce} strokeWidth={7} strokeLinecap="round" opacity={0.8} />
      <path d={`M${x + 8},${y + h - 30} Q${x + w / 2},${y + h + 4} ${x + w - 8},${y + h - 30}`} fill="none" stroke={COR.madeiraEscura} strokeWidth={9} strokeLinecap="round" opacity={0.55} />
      {[0.1, 0.3, 0.7, 0.9].map((u) => (
        <g key={u}>
          <path d={aro(u, 26)} fill={COR.ferro} {...S} strokeWidth={LINHA_FINA + 1} />
          <path d={`M${x + u * w + 4},${topo(u) + 8} L${x + u * w + 4},${base(u) - 8}`} stroke={COR.ferroClaro} strokeWidth={3} strokeLinecap="round" />
          <circle cx={x + u * w + 13} cy={y + h * (0.28 + ruido(seed + u * 9) * 0.1)} r={3.2} fill={COR.ferrugem} stroke={TRACO} strokeWidth={1.5} />
        </g>
      ))}
      <ellipse cx={x + w * (0.45 + ruido(seed) * 0.15)} cy={y + h * 0.42} rx={13} ry={9} fill={COR.madeiraEscura} {...S} strokeWidth={2.5} />
      <ellipse cx={x + w * (0.45 + ruido(seed) * 0.15)} cy={y + h * 0.42} rx={5} ry={3.5} fill="#2a1608" />
    </g>
  );
};

const Suporte: React.FC<{x: number; y: number; w: number}> = ({x, y, w}) => (
  <g>
    <path d={`M${x},${y} L${x + w},${y} L${x + w + 16},${CHAO_PAREDE + 26} L${x - 16},${CHAO_PAREDE + 26} Z`} fill={COR.madeiraEscura} {...S} strokeWidth={LINHA} />
    <path d={`M${x + 6},${y + 6} L${x + w - 6},${y + 6}`} stroke={COR.madeira} strokeWidth={5} strokeLinecap="round" />
    <circle cx={x + 14} cy={y + 20} r={3.2} fill={COR.ferro} stroke={TRACO} strokeWidth={1.5} />
    <circle cx={x + w - 14} cy={y + 20} r={3.2} fill={COR.ferro} stroke={TRACO} strokeWidth={1.5} />
  </g>
);

// ---------- partes do fundo ----------
const Paredes: React.FC = () => {
  const tabuas: React.ReactNode[] = [];
  const cores = [COR.tabuaFundo, COR.tabuaFundo2, '#623b22'];
  for (let i = 0; i < 21; i++) {
    const x = -10 + i * 94 + (ruido(i) - 0.5) * 8;
    const w = 94 + (ruido(i + 40) - 0.5) * 6;
    const c = cores[Math.floor(ruido(i + 7) * 3)];
    tabuas.push(
      <g key={i}>
        <rect x={x} y={150} width={w} height={520} fill={c} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        <path d={`M${x + 8},${160} Q${x + 14 + ruido(i) * 10},${300} ${x + 10},${430} T${x + 12},${660}`} fill="none" stroke="rgba(0,0,0,0.22)" strokeWidth={3} />
        <path d={`M${x + w - 22},${170} Q${x + w - 14 - ruido(i + 2) * 8},${330} ${x + w - 20},${470} T${x + w - 18},${650}`} fill="none" stroke="rgba(255,220,160,0.12)" strokeWidth={3} />
        <path d={`M${x + 4},${160} L${x + 4},${660}`} stroke="rgba(255,210,150,0.16)" strokeWidth={4} />
        {ruido(i + 11) > 0.35 && (
          <g>
            <ellipse cx={x + w * 0.5} cy={230 + ruido(i + 5) * 330} rx={11} ry={16} fill="#3a2212" stroke={TRACO} strokeWidth={2.5} />
            <ellipse cx={x + w * 0.5} cy={230 + ruido(i + 5) * 330} rx={4} ry={7} fill="#1f1008" />
          </g>
        )}
        {[170, 650].map((yy) => (
          <g key={yy}>
            <circle cx={x + 18} cy={yy} r={3.4} fill={COR.ferro} stroke={TRACO} strokeWidth={1.5} />
            <circle cx={x + w - 18} cy={yy} r={3.4} fill={COR.ferro} stroke={TRACO} strokeWidth={1.5} />
          </g>
        ))}
        {ruido(i + 23) > 0.7 && <path d={`M${x + 30},${300 + ruido(i) * 200} l10,24 l-7,10 l12,30`} fill="none" stroke="#1d0f07" strokeWidth={3.2} strokeLinecap="round" />}
      </g>,
    );
  }
  // pedras
  const pedras: React.ReactNode[] = [];
  const cp = [COR.pedra, COR.pedraEscura, COR.pedraClara, '#6c6258'];
  for (let r = 0; r < 4; r++) {
    let x = -30 + ruido(r * 3) * 60;
    let k = 0;
    while (x < W) {
      const w = 96 + ruido(r * 31 + k) * 70;
      const y = 664 + r * 56;
      pedras.push(
        <g key={`${r}-${k}`}>
          <rect x={x} y={y} width={w} height={54} rx={14} fill={cp[Math.floor(ruido(r * 17 + k * 3) * 4)]} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
          <path d={`M${x + 12},${y + 11} Q${x + w * 0.4},${y + 5} ${x + w * 0.6},${y + 10}`} fill="none" stroke="rgba(255,255,255,0.22)" strokeWidth={4} strokeLinecap="round" />
          <path d={`M${x + 8},${y + 48} L${x + w - 10},${y + 48}`} stroke="rgba(0,0,0,0.22)" strokeWidth={4} strokeLinecap="round" />
        </g>,
      );
      x += w + 3;
      k++;
    }
  }
  return (
    <g>
      <rect x={0} y={0} width={W} height={CHAO_PAREDE} fill="#3b2415" />
      {tabuas}
      {/* trilho de madeira entre tábuas e pedra */}
      <rect x={-10} y={640} width={W + 20} height={28} rx={6} fill={COR.madeiraEscura} {...S} strokeWidth={LINHA} />
      <path d="M0,650 L1920,650" stroke={COR.madeira} strokeWidth={5} />
      {pedras}
      <rect x={0} y={CHAO_PAREDE - 30} width={W} height={30} fill="rgba(10,5,2,0.28)" />
      {/* escurecimento do teto */}
      <rect x={0} y={150} width={W} height={150} fill="rgba(10,5,2,0.28)" />
    </g>
  );
};

const Teto: React.FC<{frame: number; apagada: boolean}> = ({frame, apagada}) => {
  const raf = [380, 1200, 1620];
  const g = GRADE;
  return (
    <g>
      <rect x={0} y={0} width={W} height={175} fill="#23150c" />
      {Array.from({length: 7}).map((_, i) => (
        <path key={i} d={`M0,${i * 26} L${W},${i * 26}`} stroke="#120a05" strokeWidth={4} />
      ))}
      {/* caibros */}
      {raf.map((x, i) => (
        <g key={x}>
          <rect x={x} y={-6} width={74} height={110} fill={COR.madeiraEscura} {...S} strokeWidth={LINHA} />
          <path d={`M${x + 12},0 L${x + 12},100`} stroke={COR.madeira} strokeWidth={5} opacity={0.7} />
          <ellipse cx={x + 40} cy={44 + i * 10} rx={7} ry={10} fill="#2a1608" stroke={TRACO} strokeWidth={2} />
        </g>
      ))}
      {/* grade de ventilação */}
      <g>
        <rect x={g.x - 14} y={-6} width={g.w + 28} height={112} fill={COR.madeiraEscura} {...S} strokeWidth={LINHA} />
        <rect x={g.x} y={8} width={g.w} height={88} rx={8} fill={apagada ? '#d9cfa8' : '#8e7a50'} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        <rect x={g.x} y={8} width={g.w} height={88} rx={8} fill="url(#adega-fio)" />
        {[0, 1, 2, 3, 4, 5, 6].map((i) => (
          <rect key={i} x={g.x + 10 + i * 25} y={4} width={9} height={96} rx={4} fill={COR.ferro} stroke={TRACO} strokeWidth={2.5} />
        ))}
        {[26, 70].map((yy) => (
          <rect key={yy} x={g.x - 4} y={yy} width={g.w + 8} height={10} rx={4} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={2.5} />
        ))}
        <path d={`M${g.x + 14},12 L${g.x + 14},94`} stroke="rgba(255,255,255,0.35)" strokeWidth={3} />
        {[g.x - 6, g.x + g.w + 6].map((cx) => (
          <circle key={cx} cx={cx} cy={14} r={4} fill={COR.ferrugem} stroke={TRACO} strokeWidth={2} />
        ))}
        {/* pingo de ferrugem escorrendo */}
        <path d={`M${g.x + 90},100 q4,18 -1,34`} stroke={COR.ferrugem} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.7} />
      </g>
      {/* viga mestra */}
      <path d={`M-10,98 L${W + 10},98 L${W + 10},176 L-10,176 Z`} fill={COR.madeiraEscura} {...S} strokeWidth={LINHA} />
      <path d="M0,112 L1920,112" stroke={COR.madeira} strokeWidth={6} opacity={0.65} />
      {[160, 420, 760, 1150, 1480, 1790].map((x, i) => (
        <path key={x} d={`M${x},124 q40,${6 + i},90,0`} stroke="rgba(0,0,0,0.35)" strokeWidth={3} fill="none" strokeLinecap="round" />
      ))}
      <path d="M-10,176 L1930,176" stroke="#120a05" strokeWidth={10} opacity={0.5} />
      {[90, 330, 590, 1090, 1350, 1700, 1850].map((x) => (
        <g key={x}>
          <circle cx={x} cy={138} r={4.5} fill={COR.ferro} stroke={TRACO} strokeWidth={2} />
        </g>
      ))}
      {/* poeira caindo da grade */}
      {Array.from({length: 7}).map((_, i) => {
        const t = ((frame * (0.6 + ruido(i) * 0.5) + i * 37) % 200) / 200;
        return <circle key={i} cx={g.x + 20 + ruido(i + 3) * (g.w - 40) + Math.sin(frame / 18 + i) * 6} cy={100 + t * 190} r={2 + ruido(i + 9) * 2} fill="#fff4cf" opacity={0.7 * (1 - t)} />;
      })}
    </g>
  );
};

const Prateleira: React.FC = () => {
  const linhas = [380, 500, 620, 740];
  const cores = ['#2f5a3a', '#4a2a1a', '#5a2140', '#2f5a3a', '#6a3a1c', '#3a2a5a', '#2f5a3a', '#5a2140', '#4a2a1a'];
  const rotulos = ['TINTO', '1987', 'SECO', 'NÃO BEBER', 'CASA', '1962', 'VINHO', 'SUCO?', 'TINTO'];
  const x0 = 70;
  return (
    <g>
      <rect x={x0} y={250} width={400} height={540} fill="#2b1810" stroke={TRACO} strokeWidth={LINHA} />
      <rect x={x0 + 6} y={256} width={388} height={528} fill="#3a2214" opacity={0.7} />
      {linhas.slice(0, 3).map((yb, r) => (
        <g key={yb}>
          {cores.map((c, i) => {
            const x = x0 + 34 + i * 41;
            const deitada = r === 1 && i === 8;
            if (deitada) return <g key={i}><Garrafa x={x} yb={yb} h={0} cor={c} i={i} /></g>;
            if (r === 2 && i === 4) return null; // falta uma garrafa
            return <Garrafa key={i} x={x} yb={yb} h={88 + Math.floor(ruido(r * 10 + i) * 18)} cor={cores[(i + r * 2) % 9]} i={i} rot={(ruido(i + r * 5) - 0.5) * 3} rotulo={ruido(r * 13 + i) > 0.25 ? rotulos[(i + r * 3) % 9] : undefined} vazia={ruido(i * 7 + r) > 0.85} />;
          })}
          <path d={`M${x0 + 20},${yb - 4} L${x0 + 20},${yb}`} />
        </g>
      ))}
      {/* garrafa deitada na 2ª fileira */}
      <g transform={`rotate(-90 ${x0 + 34 + 8 * 41} 500)`}>
        <Garrafa x={x0 + 34 + 8 * 41} yb={500} h={96} cor="#2f5a3a" i={3} rotulo="1º" />
      </g>
      {/* jarros na fileira de baixo */}
      <Jarro x={x0 + 70} yb={740} r={44} cor="#3f6a52" rotulo="CACHAÇA" />
      <Jarro x={x0 + 190} yb={740} r={40} cor="#5a3a52" rotulo="VELHA" />
      <Jarro x={x0 + 305} yb={740} r={46} cor="#6a5a30" rotulo="MEL" />
      {/* tábuas das prateleiras */}
      {linhas.map((y, i) => (
        <g key={y}>
          <rect x={x0 - 14} y={y} width={428} height={20} rx={4} fill={COR.madeira} {...S} strokeWidth={LINHA_FINA + 1} />
          <path d={`M${x0 - 6},${y + 5} L${x0 + 400},${y + 5}`} stroke={COR.madeiraRealce} strokeWidth={4} opacity={0.7} />
          <rect x={x0 - 14} y={y + 20} width={428} height={7} fill="rgba(0,0,0,0.3)" />
          {[x0 + 30, x0 + 370].map((bx) => (
            <path key={bx} d={`M${bx},${y + 20} l0,24 l${bx < 200 ? 22 : -22},-24`} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={LINHA_FINA} />
          ))}
          {i === 1 && <path d={`M${x0 + 140},${y} q60,-9 130,0`} stroke="#eee6cf" strokeWidth={3} fill="none" opacity={0.7} />}
        </g>
      ))}
      {/* pés da prateleira */}
      {[x0 - 10, x0 + 396].map((x) => (
        <rect key={x} x={x} y={250} width={22} height={560} rx={4} fill={COR.madeiraEscura} {...S} strokeWidth={LINHA} />
      ))}
      <rect x={x0 - 18} y={238} width={436} height={24} rx={6} fill={COR.madeira} {...S} strokeWidth={LINHA} />
      {/* caixote embaixo */}
      <g>
        <rect x={x0 + 20} y={806} width={170} height={84} rx={6} fill={COR.madeiraClara} {...S} strokeWidth={LINHA} />
        {[0, 1, 2].map((i) => <path key={i} d={`M${x0 + 24},${826 + i * 22} L${x0 + 186},${826 + i * 22}`} stroke={TRACO} strokeWidth={3} />)}
        <path d={`M${x0 + 20},${806} L${x0 + 190},${890}`} stroke={TRACO} strokeWidth={3} opacity={0.5} />
        <text x={x0 + 105} y={870} fontSize={20} fontFamily="Bangers" textAnchor="middle" fill="#3a2410" transform={`rotate(-4 ${x0 + 105} 862)`}>FRÁGIL!</text>
      </g>
      <Teia x={x0 + 14} y={262} s={0.9} />
    </g>
  );
};

const Rato: React.FC<{frame: number}> = ({frame}) => {
  const bob = Math.sin(frame / 14) * 3;
  const pisca = frame % 100 > 94;
  const orelha = Math.sin(frame / 9) * 2;
  const x = 540, y = 838;
  return (
    <g>
      <path d={`M${x - 52},${y + 44} Q${x - 56},${y - 20} ${x},${y - 28} Q${x + 56},${y - 20} ${x + 52},${y + 44} Z`} fill="#0e0704" {...S} strokeWidth={LINHA} />
      <g transform={`translate(0 ${bob})`}>
        <ellipse cx={x - 24} cy={y - 12 - orelha} rx={15} ry={17} fill="#8c7d72" {...S} strokeWidth={LINHA_FINA + 1} />
        <ellipse cx={x - 24} cy={y - 12 - orelha} rx={8} ry={10} fill="#e2a0a0" />
        <ellipse cx={x + 24} cy={y - 12 + orelha} rx={15} ry={17} fill="#8c7d72" {...S} strokeWidth={LINHA_FINA + 1} />
        <ellipse cx={x + 24} cy={y - 12 + orelha} rx={8} ry={10} fill="#e2a0a0" />
        <path d={`M${x - 34},${y + 44} Q${x - 40},${y + 4} ${x},${y + 2} Q${x + 40},${y + 4} ${x + 34},${y + 44} Z`} fill="#9a8a7c" {...S} strokeWidth={LINHA_FINA + 1} />
        {[-14, 14].map((dx) => (
          <g key={dx}>
            <ellipse cx={x + dx} cy={y + 14} rx={8} ry={pisca ? 1.5 : 9} fill="#fff" stroke={TRACO} strokeWidth={2.5} />
            {!pisca && <circle cx={x + dx - 2} cy={y + 16} r={4} fill={TRACO} />}
          </g>
        ))}
        <ellipse cx={x} cy={y + 32} rx={6} ry={4.5} fill="#e48a96" stroke={TRACO} strokeWidth={2} />
        {[-1, 1].map((s) => [0, 1].map((k) => <path key={`${s}${k}`} d={`M${x + s * 8},${y + 34 + k * 4} l${s * 30},${-4 + k * 12}`} stroke="#f0e8dc" strokeWidth={2} strokeLinecap="round" />))}
        <path d={`M${x - 18},${y + 46} q-4,-8 4,-8 M${x + 18},${y + 46} q4,-8 -4,-8`} stroke={TRACO} strokeWidth={3} fill="#e2a0a0" strokeLinecap="round" />
      </g>
    </g>
  );
};

const Passagem: React.FC<{trancada: boolean}> = ({trancada}) => {
  const x = 1400, w = 220, y = 280;
  return (
    <g>
      <path d={`M${x - 26},${CHAO_PAREDE + 10} L${x - 26},${y + 60} Q${x - 26},${y - 40} ${x + w / 2},${y - 40} Q${x + w + 26},${y - 40} ${x + w + 26},${y + 60} L${x + w + 26},${CHAO_PAREDE + 10} Z`} fill={COR.pedra} {...S} strokeWidth={LINHA} />
      {Array.from({length: 11}).map((_, i) => {
        const a = Math.PI + (i / 10) * Math.PI;
        const cx = x + w / 2 + Math.cos(a) * (w / 2 + 6); const cy = y + 70 + Math.sin(a) * 110;
        return <ellipse key={i} cx={cx} cy={cy} rx={20} ry={14} transform={`rotate(${(a * 180) / Math.PI + 90} ${cx} ${cy})`} fill={i % 2 ? COR.pedraClara : COR.pedraEscura} stroke={TRACO} strokeWidth={LINHA_FINA} />;
      })}
      <path d={`M${x},${CHAO_PAREDE + 10} L${x},${y + 60} Q${x},${y} ${x + w / 2},${y} Q${x + w},${y} ${x + w},${y + 60} L${x + w},${CHAO_PAREDE + 10} Z`} fill="url(#adega-escuro)" stroke={TRACO} strokeWidth={LINHA} />
      {/* degraus */}
      {[0, 1].map((i) => <path key={i} d={`M${x + 4},${CHAO_PAREDE - 10 - i * 30} L${x + w - 4},${CHAO_PAREDE - 10 - i * 30}`} stroke="#241810" strokeWidth={5} opacity={0.8 - i * 0.3} />)}
      <ellipse cx={x + 110} cy={y + 150} rx={14} ry={9} fill="#ffd37a" opacity={0.18} />
      {trancada && (
        <g>
          {[{a: -10, y: 440, c: COR.madeiraClara}, {a: 7, y: 560, c: COR.madeira}, {a: -4, y: 690, c: COR.madeiraClara}].map((t, i) => (
            <g key={i} transform={`rotate(${t.a} ${x + w / 2} ${t.y})`}>
              <rect x={x - 70} y={t.y - 24} width={w + 140} height={48} rx={6} fill={t.c} {...S} strokeWidth={LINHA} />
              <path d={`M${x - 60},${t.y - 12} L${x + w + 60},${t.y - 12}`} stroke={COR.madeiraRealce} strokeWidth={4} opacity={0.6} />
              <path d={`M${x + 20},${t.y + 8} q60,8 110,-2`} stroke={TRACO} strokeWidth={2.5} fill="none" opacity={0.6} />
              {[x - 50, x + w + 50].map((nx) => <circle key={nx} cx={nx} cy={t.y} r={5.5} fill={COR.ferro} stroke={TRACO} strokeWidth={2} />)}
            </g>
          ))}
          {/* corrente */}
          {Array.from({length: 13}).map((_, i) => {
            const u = i / 12;
            const cx = x - 30 + u * (w + 60); const cy = 480 + u * 200 + Math.sin(u * Math.PI) * 38;
            return <ellipse key={i} cx={cx} cy={cy} rx={i % 2 ? 9 : 14} ry={i % 2 ? 14 : 8} transform={`rotate(${28 + (i % 2) * 60} ${cx} ${cy})`} fill="none" stroke={TRACO} strokeWidth={9} />;
          })}
          {Array.from({length: 13}).map((_, i) => {
            const u = i / 12;
            const cx = x - 30 + u * (w + 60); const cy = 480 + u * 200 + Math.sin(u * Math.PI) * 38;
            return <ellipse key={i} cx={cx} cy={cy} rx={i % 2 ? 9 : 14} ry={i % 2 ? 14 : 8} transform={`rotate(${28 + (i % 2) * 60} ${cx} ${cy})`} fill="none" stroke={COR.ferroClaro} strokeWidth={4} />;
          })}
          {/* cadeado */}
          <g transform={`translate(${x + w / 2 + 10} 612)`}>
            <path d="M-20,-8 L-20,-34 Q-20,-58 0,-58 Q20,-58 20,-34 L20,-8" fill="none" stroke={TRACO} strokeWidth={14} strokeLinecap="round" />
            <path d="M-20,-8 L-20,-34 Q-20,-58 0,-58 Q20,-58 20,-34 L20,-8" fill="none" stroke={COR.ferroClaro} strokeWidth={6} strokeLinecap="round" />
            <rect x={-34} y={-12} width={68} height={56} rx={12} fill={COR.latao} {...S} strokeWidth={LINHA} />
            <path d="M-26,-4 L26,-4" stroke="#f0cf78" strokeWidth={5} strokeLinecap="round" />
            <circle cx={0} cy={16} r={7} fill={TRACO} />
            <path d="M0,16 l0,16" stroke={TRACO} strokeWidth={5} strokeLinecap="round" />
          </g>
        </g>
      )}
    </g>
  );
};

const Torneira: React.FC<{x: number; y: number; frame: number}> = ({x, y, frame}) => {
  const per = 48;
  const t = (frame % per) / per;
  const cresce = Math.min(1, t / 0.45);
  const cai = t < 0.45 ? 0 : (t - 0.45) / 0.55;
  const tipY = y + 52;
  const gy = tipY + 6 + cai * cai * (CHAO_PAREDE + 40 - tipY);
  const bate = cai > 0.97 || (frame % per) / per < 0.1;
  return (
    <g>
      <rect x={x - 12} y={y - 12} width={24} height={26} rx={6} fill={COR.latao} {...S} strokeWidth={LINHA_FINA + 1} />
      <path d={`M${x - 8},${y + 8} L${x - 8},${y + 40} Q${x - 8},${tipY} ${x},${tipY} Q${x + 8},${tipY} ${x + 8},${y + 40} L${x + 8},${y + 8} Z`} fill={COR.latao} {...S} strokeWidth={LINHA_FINA + 1} />
      <rect x={x - 26} y={y - 22} width={52} height={10} rx={5} fill={COR.ferrugem} {...S} strokeWidth={LINHA_FINA} />
      <path d={`M${x - 4},${y + 12} L${x - 4},${y + 38}`} stroke="#f0cf78" strokeWidth={3} strokeLinecap="round" />
      <path d={`M${x + 8},${y + 4} q22,2 24,-12`} stroke={TRACO} strokeWidth={5} fill="none" strokeLinecap="round" />
      {/* escorrido roxo */}
      <path d={`M${x + 12},${y + 54} q-3,60 4,140`} stroke="#6a2a6a" strokeWidth={5} opacity={0.5} fill="none" strokeLinecap="round" />
      {cai === 0 ? (
        <path d={`M${x},${tipY + 2} q${-5 * cresce},${9 * cresce + 3} 0,${12 * cresce + 3} q${5 * cresce},${-3 - 9 * cresce} 0,${-12 * cresce - 3}`} fill="#8a2f78" stroke={TRACO} strokeWidth={2} />
      ) : (
        <path d={`M${x},${gy - 12} q-6,12 0,16 q6,-4 0,-16`} fill="#8a2f78" stroke={TRACO} strokeWidth={2} />
      )}
      {bate && <ellipse cx={x} cy={CHAO_PAREDE + 50} rx={26 * (0.4 + t)} ry={5} fill="none" stroke="#b058a0" strokeWidth={2.5} opacity={0.7} />}
    </g>
  );
};

const Pista: React.FC<{x: number; y: number; digito: string | null}> = ({x, y, digito}) => {
  const legivel = digito !== null && digito !== undefined;
  return (
    <g transform={`translate(${x} ${y}) rotate(-3)`}>
      {legivel ? (
        <g>
          <rect x={-175} y={-34} width={350} height={70} rx={14} fill="#c98d52" stroke="#2b1a10" strokeWidth={3} opacity={0.9} />
          <text x={0} y={14} fontSize={40} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fill="#ffe2b0" stroke="#ffe2b0" strokeWidth={0.5} opacity={0.8} transform="translate(2 2.5)">o 1º número é {digito}</text>
          <text x={0} y={14} fontSize={40} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fill="#1c0e05" stroke="#1c0e05" strokeWidth={1}>o 1º número é {digito}</text>
          <path d="M-160,26 l36,-4 M130,26 l-30,3" stroke="#1c0e05" strokeWidth={3} strokeLinecap="round" />
          <path d="M-165,-22 l12,-8 M160,-26 l10,10" stroke="#1c0e05" strokeWidth={3} strokeLinecap="round" opacity={0.7} />
        </g>
      ) : (
        <g stroke="#1c0e05" strokeLinecap="round" fill="none">
          {Array.from({length: 11}).map((_, i) => (
            <path key={i} d={`M${-130 + i * 24 + ruido(i) * 8},${-18 + ruido(i + 3) * 36} l${14 + ruido(i + 5) * 14},${-12 + ruido(i + 8) * 26}`} strokeWidth={2 + ruido(i + 13) * 2} />
          ))}
          <path d="M-120,10 q60,-26 130,4 M-90,-22 q50,16 130,-6" strokeWidth={2} opacity={0.6} />
        </g>
      )}
    </g>
  );
};

const Calendario: React.FC = () => (
  <g transform="translate(1160 300) rotate(2)">
    <rect x={0} y={0} width={110} height={140} rx={6} fill={COR.papel} {...S} strokeWidth={LINHA_FINA + 1} />
    <rect x={0} y={0} width={110} height={30} rx={6} fill="#a8322a" {...S} strokeWidth={LINHA_FINA + 1} />
    <text x={55} y={22} fontSize={18} textAnchor="middle" fill="#fff" fontFamily="Bangers" letterSpacing={1}>1987</text>
    {Array.from({length: 20}).map((_, i) => (
      <g key={i}>
        <rect x={9 + (i % 5) * 19} y={40 + Math.floor(i / 5) * 22} width={15} height={16} fill="none" stroke="#6a5a40" strokeWidth={1.2} />
        {i < 13 && <path d={`M${10 + (i % 5) * 19},${41 + Math.floor(i / 5) * 22} l13,14 M${23 + (i % 5) * 19},${41 + Math.floor(i / 5) * 22} l-13,14`} stroke="#a8322a" strokeWidth={1.8} />}
      </g>
    ))}
    <circle cx={55} cy={-4} r={5} fill={COR.ferro} stroke={TRACO} strokeWidth={2} />
  </g>
);

const Lampiao: React.FC<{frame: number; apagada: boolean}> = ({frame, apagada}) => {
  const ang = Math.sin(frame / 17) * 1.6 + Math.sin(frame / 7) * 0.4;
  const f = chama(frame);
  return (
    <g transform={`rotate(${ang} ${LAMP.x} ${LAMP.y})`}>
      {/* corrente */}
      {Array.from({length: 7}).map((_, i) => (
        <ellipse key={i} cx={LAMP.x} cy={LAMP.y + 8 + i * 16} rx={i % 2 ? 4 : 7} ry={i % 2 ? 9 : 5} fill="none" stroke={TRACO} strokeWidth={4.5} />
      ))}
      <path d={`M${LAMP.x - 26},${LAMP.y + 130} L${LAMP.x + 26},${LAMP.y + 130} L${LAMP.x + 18},${LAMP.y + 108} L${LAMP.x - 18},${LAMP.y + 108} Z`} fill={COR.ferro} {...S} strokeWidth={LINHA_FINA + 1} />
      <path d={`M${LAMP.x - 34},${LAMP.y + 144} Q${LAMP.x - 40},${LAMP.y + 224} ${LAMP.x - 28},${LAMP.y + 230} L${LAMP.x + 28},${LAMP.y + 230} Q${LAMP.x + 40},${LAMP.y + 224} ${LAMP.x + 34},${LAMP.y + 144} Z`} fill={apagada ? '#3c3a34' : '#ffcf6a'} {...S} strokeWidth={LINHA} />
      <path d={`M${LAMP.x - 34},${LAMP.y + 130} L${LAMP.x + 34},${LAMP.y + 130} L${LAMP.x + 30},${LAMP.y + 146} L${LAMP.x - 30},${LAMP.y + 146} Z`} fill={COR.ferro} {...S} strokeWidth={LINHA_FINA + 1} />
      {!apagada && (
        <g>
          <ellipse cx={LAMP.x} cy={LAMP.y + 190} rx={22 * f} ry={34 * f} fill="#fff1c4" />
          <path d={`M${LAMP.x},${LAMP.y + 160 - 6 * f} Q${LAMP.x + 17},${LAMP.y + 192} ${LAMP.x},${LAMP.y + 218} Q${LAMP.x - 17},${LAMP.y + 192} ${LAMP.x},${LAMP.y + 160 - 6 * f}`} fill={COR.brasa} opacity={0.75} />
          <path d={`M${LAMP.x - 22},${LAMP.y + 150} L${LAMP.x - 24},${LAMP.y + 224}`} stroke="rgba(255,255,255,0.65)" strokeWidth={4} strokeLinecap="round" />
        </g>
      )}
      {[-1, 0, 1].map((k) => <path key={k} d={`M${LAMP.x + k * 22},${LAMP.y + 146} L${LAMP.x + k * 22},${LAMP.y + 230}`} stroke={TRACO} strokeWidth={4} />)}
      <path d={`M${LAMP.x - 36},${LAMP.y + 230} L${LAMP.x + 36},${LAMP.y + 230} L${LAMP.x + 30},${LAMP.y + 246} L${LAMP.x - 30},${LAMP.y + 246} Z`} fill={COR.ferro} {...S} strokeWidth={LINHA_FINA + 1} />
      <path d={`M${LAMP.x - 40},${LAMP.y + 150} Q${LAMP.x},${LAMP.y + 60} ${LAMP.x + 40},${LAMP.y + 150}`} fill="none" stroke={TRACO} strokeWidth={5} />
    </g>
  );
};

const Armadilha: React.FC = () => (
  <g transform="translate(1420 995)">
    <ellipse cx={0} cy={22} rx={120} ry={20} fill="rgba(0,0,0,0.35)" />
    <path d="M-110,10 q-30,26 -80,30" stroke={TRACO} strokeWidth={10} fill="none" strokeLinecap="round" />
    <path d="M-110,10 q-30,26 -80,30" stroke={COR.ferroClaro} strokeWidth={4} fill="none" strokeLinecap="round" />
    <ellipse cx={0} cy={6} rx={112} ry={28} fill="#5a3a22" {...S} strokeWidth={LINHA} />
    <ellipse cx={0} cy={0} rx={96} ry={22} fill={COR.ferrugem} {...S} strokeWidth={LINHA_FINA + 1} />
    {/* mandíbulas abertas */}
    <path d="M-100,0 Q-100,-96 -6,-98 L-6,-70 Q-66,-66 -70,0 Z" fill={COR.ferro} {...S} strokeWidth={LINHA} />
    <path d="M100,0 Q100,-96 6,-98 L6,-70 Q66,-66 70,0 Z" fill={COR.ferro} {...S} strokeWidth={LINHA} />
    {[-86, -70, -50, -26].map((a, i) => <path key={i} d={`M${-90 + i * 12},${-60 + i * 4 - (i === 3 ? 20 : 0)} l14,18 l-20,2 Z`} transform={`rotate(${a + 40} -50 -30)`} fill="#d8d0c0" stroke={TRACO} strokeWidth={2} />)}
    {[-1, 1].map((s) => [0, 1, 2, 3, 4].map((i) => <path key={`${s}${i}`} d={`M${s * (84 - i * 14)},${-36 - i * 12} l${s * -16},4 l${s * 6},-16 Z`} fill="#d8d0c0" stroke={TRACO} strokeWidth={2} />))}
    <path d="M-92,-20 Q-92,-70 -40,-88" stroke={COR.ferroClaro} strokeWidth={4} fill="none" strokeLinecap="round" />
    <rect x={-16} y={-12} width={32} height={20} rx={5} fill={COR.ferro} {...S} strokeWidth={LINHA_FINA} />
    <path d="M-14,-2 q14,-16 28,0" stroke={TRACO} strokeWidth={3} fill="none" />
    <circle cx={-70} cy={8} r={4} fill={COR.ferrugem} stroke={TRACO} strokeWidth={1.5} /><circle cx={70} cy={8} r={4} fill={COR.ferrugem} stroke={TRACO} strokeWidth={1.5} />
  </g>
);

const Bilhete: React.FC<{frame: number}> = ({frame}) => {
  const g = 0.6 + 0.4 * Math.sin(frame / 8);
  const x = 745, y = 990;
  return (
    <g>
      <ellipse cx={x} cy={y} rx={90} ry={34} fill="url(#adega-bilhete)" opacity={0.5 + 0.35 * g} />
      <g transform={`translate(${x} ${y}) rotate(-14)`}>
        <rect x={-36} y={-23} width={72} height={46} rx={3} fill={COR.papel} {...S} strokeWidth={LINHA_FINA} />
        <path d="M24,23 L36,10 L36,23 Z" fill="#cdbb8f" stroke={TRACO} strokeWidth={2} />
        {[-10, 0, 10].map((yy, i) => <path key={yy} d={`M-26,${yy - 2} l${40 - i * 8},${i % 2 ? 2 : -1}`} stroke="#6a4a2a" strokeWidth={2.4} strokeLinecap="round" />)}
        <path d="M-36,-23 l72,46" stroke="rgba(120,90,50,0.25)" strokeWidth={1.5} />
      </g>
      {[0, 1, 2].map((i) => <circle key={i} cx={x - 40 + i * 40} cy={y - 28 - ((frame * 0.4 + i * 17) % 26)} r={2} fill="#fff1c4" opacity={0.6 * g} />)}
    </g>
  );
};

const Chao: React.FC = () => {
  const tabuas: React.ReactNode[] = [];
  let y = CHAO_PAREDE;
  let i = 0;
  while (y < H) {
    const h = 30 + (y - CHAO_PAREDE) * 0.22;
    let x = -((ruido(i) * 200) | 0);
    while (x < W) {
      const w = 260 + ruido(i * 9 + x) * 220;
      tabuas.push(
        <g key={`${i}-${x}`}>
          <rect x={x} y={y} width={w} height={h} fill={ruido(i + x * 0.01) > 0.5 ? '#4d3020' : '#573623'} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
          <path d={`M${x + 14},${y + h * 0.35} q${w * 0.3},${-5 + ruido(i) * 10} ${w * 0.5},0`} stroke="rgba(0,0,0,0.25)" strokeWidth={3} fill="none" />
        </g>,
      );
      x += w;
    }
    y += h;
    i++;
  }
  return (
    <g>
      <rect x={0} y={CHAO_PAREDE} width={W} height={H - CHAO_PAREDE} fill="#4a2e1d" />
      {tabuas}
      {/* manchas de vinho */}
      {[{x: 1020, y: 925, rx: 120, ry: 22}, {x: 240, y: 905, rx: 90, ry: 14}, {x: 1280, y: 1030, rx: 80, ry: 16}, {x: 560, y: 1050, rx: 60, ry: 12}].map((m, k) => (
        <g key={k}>
          <ellipse cx={m.x} cy={m.y} rx={m.rx} ry={m.ry} fill="#5a1f5a" opacity={0.6} />
          <ellipse cx={m.x - 10} cy={m.y - 3} rx={m.rx * 0.6} ry={m.ry * 0.55} fill="#7a2f78" opacity={0.55} />
          <ellipse cx={m.x - m.rx * 0.4} cy={m.y - m.ry * 0.35} rx={m.rx * 0.18} ry={m.ry * 0.2} fill="#d9a8d8" opacity={0.4} />
        </g>
      ))}
      {/* cacos de garrafa */}
      <path d="M1100,1010 l18,-10 l6,14 Z M1136,1022 l12,-4 l-4,12 Z" fill="#2f5a3a" stroke={TRACO} strokeWidth={2} />
      {/* poça sob a torneira */}
      <ellipse cx={1075} cy={CHAO_PAREDE + 52} rx={44} ry={9} fill="#7a2f78" opacity={0.7} stroke={TRACO} strokeWidth={2} />
      <rect x={0} y={CHAO_PAREDE} width={W} height={26} fill="rgba(10,5,2,0.3)" />
    </g>
  );
};

// ---------- exports ----------
const Defs: React.FC = () => (
  <defs>
    <radialGradient id="adega-luz" cx="50%" cy="50%" r="50%">
      <stop offset="0" stopColor="#ffc860" stopOpacity={0.55} />
      <stop offset="0.45" stopColor="#ff9a3a" stopOpacity={0.22} />
      <stop offset="1" stopColor="#ff7a20" stopOpacity={0} />
    </radialGradient>
    <radialGradient id="adega-bilhete" cx="50%" cy="50%" r="50%">
      <stop offset="0" stopColor="#fff1a0" stopOpacity={0.9} />
      <stop offset="1" stopColor="#ffe070" stopOpacity={0} />
    </radialGradient>
    <linearGradient id="adega-fio" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#fff8d8" stopOpacity={0.5} />
      <stop offset="1" stopColor="#fff8d8" stopOpacity={0} />
    </linearGradient>
    <linearGradient id="adega-escuro" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#050302" />
      <stop offset="1" stopColor="#1a100a" />
    </linearGradient>
    <linearGradient id="adega-feixe" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#fff4cf" stopOpacity={0.5} />
      <stop offset="1" stopColor="#fff4cf" stopOpacity={0.04} />
    </linearGradient>
    <radialGradient id="adega-vinheta" cx="50%" cy="52%" r="72%">
      <stop offset="0.5" stopColor="#0a0502" stopOpacity={0} />
      <stop offset="1" stopColor="#0a0502" stopOpacity={0.7} />
    </radialGradient>
    <radialGradient id="adega-breu" gradientUnits="userSpaceOnUse" cx={740} cy={520} r={1150}>
      <stop offset="0" stopColor="#05060f" stopOpacity={0.3} />
      <stop offset="0.3" stopColor="#05060f" stopOpacity={0.8} />
      <stop offset="0.7" stopColor="#03030a" stopOpacity={0.95} />
      <stop offset="1" stopColor="#020208" stopOpacity={0.97} />
    </radialGradient>
  </defs>
);

export const FundoAdega: React.FC<PropsSala> = ({frame, apagada = false, trancada = false, armadilha = false, bilhete = false, digito = null}) => {
  const f = chama(frame);
  const g = GRADE;
  const cxGrade = g.x + g.w / 2;
  return (
    <svg width={W} height={H} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <Defs />
      <Paredes />
      <Calendario />
      <g opacity={0.2} stroke="#d8c8a0" strokeWidth={3} strokeLinecap="round" fill="none"><path d="M620,380 l30,-6 M640,384 l-10,34 M700,376 l6,30 M690,420 l40,-8 M780,372 l24,6 M820,370 l-4,30" /></g>
      <text x={610} y={470} fontSize={26} fontFamily="Poppins" fontWeight={700} fill="#2a1608" opacity={0.28} transform="rotate(-6 610 470)">SOCORRO</text>
      <Prateleira />
      <Rato frame={frame} />
      <Passagem trancada={trancada} />
      <Teia x={1600} y={286} s={0.7} fx />
      <Chao />
      {/* barris deitados */}
      <Suporte x={600} y={780} w={90} /><Suporte x={870} y={780} w={90} />
      <Barril x={560} y={560} w={420} h={290} seed={3} />
      <Suporte x={1090} y={800} w={80} /><Suporte x={1250} y={800} w={80} />
      <Barril x={1030} y={600} w={330} h={250} seed={8} />
      <Pista x={770} y={640} digito={digito} />
      <Torneira x={1075} y={760} frame={frame} />
      <Teia x={0} y={176} s={1} />
      <Teia x={1920} y={176} s={1} fx />
      <Teto frame={frame} apagada={apagada} />
      {/* aranha pendurada */}
      <g>
        <path d={`M1270,176 L1270,${224 + Math.sin(frame / 20) * 8}`} stroke="#eee6cf" strokeWidth={1.6} />
        <g transform={`translate(1270 ${232 + Math.sin(frame / 20) * 8})`}>
          <ellipse cx={0} cy={0} rx={9} ry={8} fill="#1a1010" stroke={TRACO} strokeWidth={1.5} />
          {[-1, 1].map((s) => [0, 1, 2].map((k) => <path key={`${s}${k}`} d={`M${s * 7},${-3 + k * 3} l${s * 10},${-6 + k * 7}`} stroke="#1a1010" strokeWidth={2} strokeLinecap="round" />))}
        </g>
      </g>
      {armadilha && <Armadilha />}
      {bilhete && <Bilhete frame={frame} />}
      <Lampiao frame={frame} apagada={apagada} />
      {/* feixe de luz da grade */}
      <path d={`M${g.x + 6},96 L${g.x + g.w - 6},96 L${cxGrade + 230},${CHAO_PAREDE + 90} L${cxGrade - 250},${CHAO_PAREDE + 90} Z`} fill="url(#adega-feixe)" opacity={apagada ? 0.95 : 0.22} />
      {Array.from({length: 12}).map((_, i) => {
        const t = ((frame * 0.35 + i * 53) % 700) / 700;
        return <circle key={i} cx={cxGrade + (ruido(i) - 0.5) * (80 + t * 360) + Math.sin(frame / 25 + i) * 10} cy={100 + t * 800} r={2.2 + ruido(i + 4) * 2} fill="#fff4cf" opacity={(apagada ? 0.8 : 0.45) * Math.sin(t * Math.PI)} />;
      })}
      {/* brilho do lampião */}
      {!apagada && (
        <g>
          <circle cx={LAMP.x} cy={LAMP.y + 200} r={760} fill="url(#adega-luz)" opacity={f} />
          <ellipse cx={LAMP.x} cy={940} rx={520} ry={70} fill="#ffb84a" opacity={0.16 * f} />
          <circle cx={LAMP.x} cy={LAMP.y + 195} r={120} fill="url(#adega-bilhete)" opacity={0.45 * f} />
        </g>
      )}
    </svg>
  );
};

export const FrenteAdega: React.FC<PropsSala> = ({frame, apagada = false, inundada = false}) => {
  const onda = (base: number, amp: number, fase: number, passo = 40) => {
    let d = `M-20,${H + 20} L-20,${base}`;
    for (let x = -20; x <= W + 40; x += passo) d += ` L${x},${base + Math.sin(x / 70 + frame / 9 + fase) * amp + Math.sin(x / 31 - frame / 6 + fase) * amp * 0.4}`;
    return d + ` L${W + 40},${H + 20} Z`;
  };
  return (
    <svg width={W} height={H} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <Defs />
      {inundada && (
        <g>
          <path d={onda(846, 7, 0)} fill="#2f6fb8" opacity={0.58} />
          <path d={onda(868, 6, 2)} fill="#3b86d8" opacity={0.4} />
          <path d={onda(846, 7, 0).replace(/ L-20,\d+ Z$/, '')} fill="none" stroke="#d9f1ff" strokeWidth={4} opacity={0.65} strokeLinejoin="round" />
          {/* reflexos */}
          {Array.from({length: 9}).map((_, i) => {
            const y = 880 + i * 20;
            return <path key={i} d={`M${100 + ruido(i) * 1500 + Math.sin(frame / 12 + i) * 20},${y} l${60 + ruido(i + 2) * 90},0`} stroke="#e8f6ff" strokeWidth={4} strokeLinecap="round" opacity={0.35} />;
          })}
          {!apagada && Array.from({length: 7}).map((_, i) => (
            <path key={`l${i}`} d={`M${LAMP.x - 70 + i * 4 + Math.sin(frame / 8 + i) * 10},${862 + i * 28} l${140 - i * 12},0`} stroke="#ffe08a" strokeWidth={6} strokeLinecap="round" opacity={0.5 - i * 0.05} />
          ))}
          {/* ondulações da gota */}
          {[0, 1].map((k) => {
            const t = ((frame + k * 24) % 48) / 48;
            return <ellipse key={k} cx={1075} cy={860} rx={10 + t * 50} ry={2 + t * 8} fill="none" stroke="#e8f6ff" strokeWidth={2.5} opacity={0.7 * (1 - t)} />;
          })}
          {/* bolhas */}
          {Array.from({length: 5}).map((_, i) => {
            const t = ((frame * 0.5 + i * 31) % 120) / 120;
            return <circle key={`b${i}`} cx={300 + i * 330 + Math.sin(frame / 10 + i) * 8} cy={1060 - t * 190} r={4 + ruido(i) * 4} fill="none" stroke="#e8f6ff" strokeWidth={2} opacity={0.6 * (1 - t)} />;
          })}
        </g>
      )}
      {/* poeira em primeiro plano */}
      {Array.from({length: 16}).map((_, i) => (
        <circle key={i} cx={(ruido(i) * 1920 + frame * (0.4 + ruido(i + 3) * 0.6) * (i % 2 ? 1 : -1) + 4000) % 1920} cy={(ruido(i + 20) * 1000 + Math.sin(frame / 30 + i) * 20) % 1080} r={3 + ruido(i + 9) * 5} fill="#fff1c4" opacity={0.18 + ruido(i + 5) * 0.14} />
      ))}
      {/* viga da esquerda */}
      <g>
        <path d="M-10,0 L84,0 L94,1090 L-10,1090 Z" fill={COR.madeiraEscura} {...S} strokeWidth={LINHA} />
        <path d="M62,0 L70,1090" stroke="rgba(0,0,0,0.3)" strokeWidth={14} />
        <path d="M18,10 L22,1080" stroke={COR.madeira} strokeWidth={6} opacity={0.6} />
        <ellipse cx={40} cy={380} rx={12} ry={22} fill="#2a1608" stroke={TRACO} strokeWidth={3} />
        <path d="M30,640 l22,60 l-14,12 l18,70" stroke="#1d0f07" strokeWidth={4} fill="none" strokeLinecap="round" />
        {[210, 720].map((y) => <circle key={y} cx={46} cy={y} r={7} fill={COR.ferro} stroke={TRACO} strokeWidth={3} />)}
        <Teia x={90} y={60} s={0.8} />
      </g>
      {/* barril do esconderijo */}
      <g>
        <path d="M1640,900 L1920,900 L1920,940 L1640,940 Z" fill={COR.madeiraEscura} {...S} strokeWidth={LINHA} />
        <path d="M1690,560 Q1660,720 1690,892 L1900,892 L1900,560 Z" fill={COR.madeira} {...S} strokeWidth={LINHA} />
        <path d="M1656,640 Q1640,730 1660,820 Q1760,800 1920,800 L1920,640 Q1780,620 1656,640 Z" fill="none" />
        <rect x={1664} y={520} width={256} height={410} rx={34} fill={COR.madeira} {...S} strokeWidth={LINHA} />
        {[1650, 1710, 1770, 1830, 1890].map((x) => <path key={x} d={`M${x},530 Q${x + 6},720 ${x},920`} stroke={TRACO} strokeWidth={3} opacity={0.65} fill="none" />)}
        {[580, 700, 840].map((y) => (
          <g key={y}>
            <rect x={1660} y={y} width={264} height={30} rx={8} fill={COR.ferro} {...S} strokeWidth={LINHA_FINA + 1} />
            <path d={`M1672,${y + 8} L1912,${y + 8}`} stroke={COR.ferroClaro} strokeWidth={4} strokeLinecap="round" />
            <circle cx={1690} cy={y + 18} r={4} fill={COR.ferrugem} stroke={TRACO} strokeWidth={1.5} />
          </g>
        ))}
        <path d="M1690,560 L1690,880" stroke="rgba(255,220,160,0.35)" strokeWidth={9} strokeLinecap="round" />
        <path d="M1904,540 L1904,900" stroke="rgba(0,0,0,0.3)" strokeWidth={14} />
        <rect x={1664} y={510} width={256} height={30} rx={14} fill={COR.madeiraClara} {...S} strokeWidth={LINHA} />
        <path d="M1700,522 L1880,522" stroke={COR.madeiraRealce} strokeWidth={5} strokeLinecap="round" />
        <text x={1790} y={792} fontSize={40} fontFamily="Bangers" textAnchor="middle" fill="#2a1608" opacity={0.7} transform="rotate(-3 1790 780)">RESERVA</text>
      </g>
      <rect x={0} y={0} width={W} height={H} fill="url(#adega-vinheta)" />
      {/* luz apagada: breu, só o fio de luz da grade */}
      {apagada && (
        <g>
          <rect x={0} y={0} width={W} height={H} fill="url(#adega-breu)" />
          <path d={`M${GRADE.x + 6},96 L${GRADE.x + GRADE.w - 6},96 L${GRADE.x + GRADE.w / 2 + 230},${CHAO_PAREDE + 90} L${GRADE.x + GRADE.w / 2 - 250},${CHAO_PAREDE + 90} Z`} fill="#dfe6ff" opacity={0.1} />
        </g>
      )}
    </svg>
  );
};
