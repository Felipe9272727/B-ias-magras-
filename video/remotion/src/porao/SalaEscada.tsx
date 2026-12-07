// Close do PÉ DA ESCADA do porão: a saída (porta com cadeado de 4 dígitos). Cartoon 2D, SVG puro.
import React from 'react';
import {TRACO, LINHA, LINHA_FINA, COR, W, H, ruido, chama, PropsSala} from './estilo';

export type PropsEscada = PropsSala & {portaAberta?: boolean; alarme?: boolean; codigo?: string | null; passaram?: number; realceCodigo?: number};

export const VAGAS_ESCADA: number[] = [250, 460, 670, 880, 1520, 1700];
export const ESCONDERIJO_ESCADA = {x: 1230, y: 930};
export const PORTA_ESCADA = {x: 1630, y: 310};

const P = 'esc-';
const CH = 880; // linha parede/chão
const X0 = 700; // pé da escada
const Y0 = 900;
const DX = 70;
const DY = 42;
const NP = 10;
const LAND = Y0 - DY * NP; // 480
const PX = 1470; // porta
const PW = 320;
const PT = 140;
const LANT = {x: 1010, y: 215};

const Teia: React.FC<{x: number; y: number; s: number; fx?: number; fy?: number}> = ({x, y, s, fx = 1, fy = 1}) => {
  const raios = [0, 18, 38, 60, 80].map((a) => {
    const r = (a * Math.PI) / 180;
    return [Math.cos(r) * s * fx, Math.sin(r) * s * fy];
  });
  return (
    <g transform={`translate(${x} ${y})`} stroke="#e8e2d2" strokeWidth={2} fill="none" opacity={0.75} strokeLinecap="round">
      {raios.map((r, i) => (
        <line key={i} x1={0} y1={0} x2={r[0]} y2={r[1]} />
      ))}
      {[0.35, 0.62, 0.9].map((k, j) => (
        <path key={j} d={raios.map((r, i) => `${i ? 'Q' : 'M'}${r[0] * k * (i ? 0.92 : 1)} ${r[1] * k * (i ? 0.92 : 1)} ${i ? `${r[0] * k} ${r[1] * k}` : ''}`).join(' ')} />
      ))}
      <ellipse cx={s * 0.5 * fx} cy={s * 0.72 * fy} rx={5} ry={4} fill="#2b1a10" stroke="none" />
    </g>
  );
};

const Cadeado: React.FC<{x: number; y: number; s: number; codigo: string | null; aberto: boolean; frame: number; realce?: number}> = ({x, y, s, codigo, aberto, frame, realce = -1}) => {
  const dig = (codigo ?? '0000').padEnd(4, '0').slice(0, 4).split('');
  const pulso = 0.5 + 0.5 * Math.sin(frame / 6);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {!aberto && <circle cx={0} cy={20} r={120 + pulso * 10} fill={`url(#${P}foco)`} opacity={0.55} />}
      {/* haste (arco) */}
      <path d={aberto ? 'M-52 -30 L-52 -92 A52 52 0 0 1 52 -92 L52 -70' : 'M-52 -30 L-52 -80 A52 52 0 0 1 52 -80 L52 -30'} fill="none" stroke={TRACO} strokeWidth={26} strokeLinecap="round" />
      <path d={aberto ? 'M-52 -30 L-52 -92 A52 52 0 0 1 52 -92 L52 -70' : 'M-52 -30 L-52 -80 A52 52 0 0 1 52 -80 L52 -30'} fill="none" stroke={COR.ferroClaro} strokeWidth={14} strokeLinecap="round" />
      {/* corpo */}
      <rect x={-98} y={-30} width={196} height={130} rx={24} fill={COR.latao} stroke={TRACO} strokeWidth={LINHA} />
      <rect x={-98} y={60} width={196} height={40} rx={20} fill="#9b6f22" />
      <rect x={-86} y={-24} width={172} height={14} rx={7} fill="#f0c968" opacity={0.8} />
      <rect x={-98} y={-30} width={196} height={130} rx={24} fill="none" stroke={TRACO} strokeWidth={LINHA} />
      {[-78, 78].map((px) => (
        <g key={px}>
        <circle cx={px} cy={-12} r={5} fill={COR.ferrugem} stroke={TRACO} strokeWidth={2} />
        <circle cx={px} cy={84} r={5} fill={COR.ferrugem} stroke={TRACO} strokeWidth={2} />
        </g>
      ))}
      {/* rodinhas */}
      <rect x={-84} y={-4} width={168} height={84} rx={10} fill={TRACO} />
      {dig.map((d, i) => (
        <g key={i} transform={`translate(${-63 + i * 42} 38)`}>
          {/* dígito em destaque (citado num selo): anel vermelho piscando em volta da rodinha */}
          {i === realce ? <rect x={-26} y={-43} width={52} height={86} rx={10} fill="none" stroke="#ef4444" strokeWidth={7} opacity={0.45 + 0.55 * Math.abs(Math.sin(frame / 5))} /> : null}
          <rect x={-18} y={-35} width={36} height={70} rx={6} fill={i === realce && Math.sin(frame / 5) > 0 ? '#ffe08a' : '#f4ead0'} stroke={TRACO} strokeWidth={3} />
          <rect x={-18} y={-35} width={36} height={18} rx={6} fill="#c9bb98" opacity={0.7} />
          <rect x={-18} y={17} width={36} height={18} rx={6} fill="#c9bb98" opacity={0.7} />
          <text x={0} y={14} textAnchor="middle" fontFamily="Bangers" fontSize={50} fill="#1d120b" stroke="#1d120b" strokeWidth={1}>{codigo ? d : '?'}</text>
          <path d="M-9 -26 L0 -33 L9 -26" fill="none" stroke="#8a2a1a" strokeWidth={3} />
          <path d="M-9 26 L0 33 L9 26" fill="none" stroke="#8a2a1a" strokeWidth={3} />
        </g>
      ))}
    </g>
  );
};

export const FundoEscada: React.FC<PropsEscada> = ({frame, apagada = false, trancada = false, armadilha = false, portaAberta = false, alarme = false, codigo = null, passaram = 0, inundada = false, realceCodigo = -1}) => {
  const f = chama(frame, 3);
  const apag = apagada;
  const passos = Array.from({length: NP}, (_, i) => i);
  const sino = alarme ? Math.sin(frame * 1.3) * 22 : Math.sin(frame / 25) * 1.5;
  const pisca = alarme ? (Math.sin(frame * 0.55) > 0 ? 1 : 0.25) : 0.15;
  const ySub = (x: number) => Y0 - ((x - X0) / DX) * DY;
  const raio = passaram >= 4 || portaAberta;
  void inundada;
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id={`${P}lamp`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#ffd37a" stopOpacity={0.85} />
          <stop offset="0.45" stopColor="#ff9a3a" stopOpacity={0.3} />
          <stop offset="1" stopColor="#ff7a20" stopOpacity={0} />
        </radialGradient>
        <radialGradient id={`${P}foco`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#fff1c4" stopOpacity={0.9} />
          <stop offset="1" stopColor="#ffd37a" stopOpacity={0} />
        </radialGradient>
        <radialGradient id={`${P}ouro`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#fffbe6" stopOpacity={1} />
          <stop offset="0.5" stopColor="#ffd96a" stopOpacity={0.95} />
          <stop offset="1" stopColor="#f0a020" stopOpacity={0.9} />
        </radialGradient>
        <linearGradient id={`${P}vao`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#1a0f08" /><stop offset="1" stopColor="#3a2414" />
        </linearGradient>
        <linearGradient id={`${P}grade`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#fff1c4" stopOpacity={0.9} /><stop offset="1" stopColor="#fff1c4" stopOpacity={0} />
        </linearGradient>
      </defs>

      {/* PAREDE de tábuas */}
      <rect x={0} y={0} width={W} height={CH + 10} fill={COR.tabuaFundo} />
      {Array.from({length: 21}, (_, i) => (
        <g key={i}>
          <rect x={i * 96} y={0} width={96} height={CH + 10} fill={ruido(i * 3.1) > 0.5 ? COR.tabuaFundo2 : COR.tabuaFundo} stroke={TRACO} strokeWidth={LINHA_FINA} />
          <path d={`M${i * 96 + 30} ${120 + ruido(i) * 500} q6 40 -2 90`} stroke={COR.madeiraEscura} strokeWidth={3} fill="none" strokeLinecap="round" />
          <ellipse cx={i * 96 + 28 + ruido(i + 9) * 40} cy={80 + ruido(i + 4) * 700} rx={9} ry={14} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={2.5} />
          <circle cx={i * 96 + 10} cy={70} r={3} fill={TRACO} /><circle cx={i * 96 + 10} cy={790} r={3} fill={TRACO} />
        </g>
      ))}
      {/* manchas de umidade */}
      <ellipse cx={330} cy={760} rx={150} ry={70} fill="#2a1a10" opacity={0.28} />
      <ellipse cx={1050} cy={90} rx={170} ry={40} fill="#2a1a10" opacity={0.25} />

      {/* viga do teto */}
      <rect x={0} y={0} width={W} height={64} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={LINHA} />
      {[160, 520, 880, 1240, 1600].map((x, i) => (
        <g key={x}><rect x={x} y={0} width={34} height={64} fill={COR.tabuaFundo2} stroke={TRACO} strokeWidth={LINHA_FINA} /><circle cx={x + 17} cy={32 + (i % 2) * 6} r={4} fill={TRACO} /></g>
      ))}
      <rect x={0} y={52} width={W} height={12} fill={COR.madeiraClara} opacity={0.35} />

      {/* GRADE de ventilação do teto */}
      <g>
        <path d="M290 64 L560 64 L545 118 L305 118 Z" fill="#241710" stroke={TRACO} strokeWidth={LINHA} />
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <path key={i} d={`M${318 + i * 42} 66 L${312 + i * 41} 116`} stroke={COR.ferro} strokeWidth={9} strokeLinecap="round" />
        ))}
        <path d="M305 92 L545 92" stroke={COR.ferro} strokeWidth={8} />
        <path d="M290 64 L560 64 L545 118 L305 118 Z" fill="none" stroke={TRACO} strokeWidth={LINHA} />
        {[0, 1, 2, 3, 4].map((i) => (
          <polygon key={i} points={`${328 + i * 42},118 ${342 + i * 42},118 ${355 + i * 46},300 ${325 + i * 46},300`} fill={`url(#${P}grade)`} opacity={0.12 + (apag ? 0 : 0.12)} />
        ))}
        <text x={425} y={150} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fontSize={22} fill="#c9bb98" opacity={0.7}>GRADE</text>
      </g>

      {/* RABISCOS DE GIZ e contador */}
      <g fill="none" stroke="#efe9d8" strokeWidth={4} strokeLinecap="round" opacity={0.82}>
        <text x={110} y={290} fontFamily="Bangers" fontSize={58} fill="#efe9d8" stroke="none" letterSpacing={3}>SAÍDAS</text>
        <text x={352} y={290} fontFamily="Bangers" fontSize={58} fill="#ffd37a" stroke="none">{Math.min(4, passaram)}/4</text>
        {[0, 1, 2, 3].map((i) => (
          <g key={i} transform={`translate(${135 + i * 78} 355)`}>
            <path d="M-26 -8 Q-28 -38 0 -36 Q30 -38 28 -6 Q28 26 0 28 Q-28 28 -26 -8 Z" />
            {i < passaram && <path d="M-16 -2 L-4 14 L18 -22" stroke="#7bff9a" strokeWidth={7} />}
          </g>
        ))}
        <text x={118} y={445} fontFamily="Poppins" fontWeight={700} fontSize={28} fill="#efe9d8" stroke="none">3 + ? = 9</text>
        <text x={118} y={490} fontFamily="Poppins" fontWeight={700} fontSize={28} fill="#efe9d8" stroke="none">? ? ? ?</text>
        <path d="M118 505 q60 10 150 -2" />
        <text x={118} y={560} fontFamily="Poppins" fontWeight={700} fontSize={22} fill="#efe9d8" stroke="none">7 · 2 · ? · 5 ???</text>
        <text x={118} y={612} fontFamily="Poppins" fontWeight={700} fontSize={24} fill="#efe9d8" stroke="none">NÃO CONFIE EM NINGUÉM</text>
        <path d="M350 395 l24 24 m0 -24 l-24 24" opacity={0.6} />
        <text x={1070} y={790} fontFamily="Bangers" fontSize={30} fill="#8a6a50" stroke="none" opacity={0.5}>SOCORRO</text>
      </g>
      {/* calendário velho */}
      <g transform="translate(120 650) rotate(-3)">
        <rect width={92} height={112} rx={6} fill="#efe3c0" stroke={TRACO} strokeWidth={LINHA_FINA} />
        <rect width={92} height={24} rx={6} fill="#a62f22" stroke={TRACO} strokeWidth={LINHA_FINA} />
        <text x={46} y={19} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fontSize={14} fill="#fff">1987</text>
        <text x={46} y={80} textAnchor="middle" fontFamily="Bangers" fontSize={44} fill="#3a2a1a">13</text>
        <path d="M10 98 L82 98" stroke="#a62f22" strokeWidth={3} />
      </g>

      {/* RELÓGIO parado */}
      <g transform="translate(540 310)">
        <circle r={62} fill="#d9c9a3" stroke={TRACO} strokeWidth={LINHA} />
        <circle r={50} fill="#f2e7c7" stroke={TRACO} strokeWidth={LINHA_FINA} />
        {Array.from({length: 12}, (_, i) => (
          <line key={i} x1={0} y1={-42} x2={0} y2={-47} stroke={TRACO} strokeWidth={3} transform={`rotate(${i * 30})`} />
        ))}
        <line x1={0} y1={0} x2={-18} y2={-24} stroke={TRACO} strokeWidth={6} strokeLinecap="round" />
        <line x1={0} y1={0} x2={34} y2={-2} stroke={TRACO} strokeWidth={5} strokeLinecap="round" />
        <circle r={6} fill={TRACO} />
        <path d="M-30 -30 L10 20" stroke="#fff" strokeWidth={2} opacity={0.5} />
        <Teia x={-62} y={-50} s={52} />
      </g>

      {/* SINO de alarme */}
      <g transform={`translate(690 250)`}>
        <path d="M-20 -50 L60 -50 L60 -40 L-20 -40 Z" fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA_FINA} />
        <path d="M0 -50 L0 -80 L60 -80 L60 -50" fill="none" stroke={TRACO} strokeWidth={8} />
        <g transform={`rotate(${sino} 30 -42)`}>
          <path d="M30 -40 L30 -22" stroke={TRACO} strokeWidth={5} />
          <path d="M-8 52 Q-6 -2 30 -22 Q66 -2 68 52 Z" fill={COR.latao} stroke={TRACO} strokeWidth={LINHA} />
          <path d="M-4 40 L64 40" stroke="#9b6f22" strokeWidth={8} />
          <path d="M10 18 Q18 4 28 0" stroke="#f0c968" strokeWidth={6} fill="none" strokeLinecap="round" />
          <ellipse cx={30} cy={56} rx={34} ry={8} fill="#7a5410" stroke={TRACO} strokeWidth={LINHA_FINA} />
          <circle cx={30} cy={64} r={8} fill={COR.ferro} stroke={TRACO} strokeWidth={3} />
        </g>
        <text x={30} y={110} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fontSize={20} fill="#d9c9a3" opacity={0.85}>ALARME</text>
      </g>

      {/* sirene vermelha acima da escada */}
      <g transform="translate(1350 130)">
        <circle r={58} fill="#ff2a1a" opacity={pisca * 0.5} />
        <path d="M-26 20 L-22 -14 Q0 -44 22 -14 L26 20 Z" fill={`rgb(${150 + pisca * 105} ${30 + pisca * 20} 24)`} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        <rect x={-34} y={20} width={68} height={14} rx={5} fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA_FINA} />
        <path d="M-12 -2 Q-8 -20 6 -22" stroke="#fff" strokeWidth={4} fill="none" opacity={0.6} strokeLinecap="round" />
      </g>

      {/* ESCADA: lado de baixo (vão) */}
      <polygon points={`${X0},${Y0} ${X0 + DX * NP},${LAND} ${X0 + DX * NP},${Y0}`} fill="#1a0f08" stroke={TRACO} strokeWidth={LINHA} />
      {/* travessas do vão */}
      {[0, 1, 2, 3].map((i) => (
        <path key={i} d={`M${X0 + 150 + i * 140} ${Y0} L${X0 + 150 + i * 140} ${ySub(X0 + 150 + i * 140) + 30}`} stroke={COR.madeiraEscura} strokeWidth={14} />
      ))}
      {/* ESCONDERIJO sob a escada */}
      <polygon points={`1110,${Y0} 1360,${Y0} 1360,${ySub(1360) + 36} 1110,${ySub(1110) + 36}`} fill="#0b0604" stroke={TRACO} strokeWidth={LINHA} />
      <polygon points={`1110,${Y0} 1360,${Y0} 1360,${ySub(1360) + 36} 1110,${ySub(1110) + 36}`} fill="none" stroke={COR.madeiraClara} strokeWidth={4} opacity={0.4} strokeDasharray="0 0" />
      {[1110, 1360].map((x) => (
        <rect key={x} x={x - 9} y={ySub(x) + 20} width={18} height={Y0 - ySub(x) - 20} fill={COR.madeira} stroke={TRACO} strokeWidth={LINHA_FINA} />
      ))}
      {/* longarina diagonal */}
      <polygon points={`${X0 - 20},${Y0} ${X0 + 20},${Y0} ${X0 + DX * NP + 20},${LAND + 36} ${X0 + DX * NP - 20},${LAND + 36}`} fill={COR.madeira} stroke={TRACO} strokeWidth={LINHA} />
      {/* degraus */}
      {passos.map((i) => {
        const x = X0 + DX * i;
        const yt = Y0 - DY * (i + 1);
        return (
          <g key={i} transform={`translate(0 ${i === 6 ? Math.sin(frame / 7) * 1.5 : 0})`}>
            <rect x={x} y={yt + 14} width={DX} height={DY - 14} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
            <path d={`M${x + 12} ${yt + 22} l30 0`} stroke="#2b1a10" strokeWidth={3} opacity={0.5} />
            <rect x={x - 8} y={yt} width={DX + 14} height={16} rx={5} fill={COR.madeiraClara} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
            <rect x={x - 2} y={yt + 2} width={DX} height={4} rx={2} fill={COR.madeiraRealce} opacity={0.8} />
            <circle cx={x + 8} cy={yt + 9} r={2.5} fill={TRACO} />
          </g>
        );
      })}
      {/* corrimão na escada */}
      <g>
        {[1, 3, 5, 7, 9].map((i) => {
          const x = X0 + DX * i + 38;
          const yt = Y0 - DY * (i + 1);
          return <rect key={i} x={x - 6} y={yt - 120} width={12} height={122} rx={5} fill={COR.madeira} stroke={TRACO} strokeWidth={LINHA_FINA} />;
        })}
        <path d={`M${X0 + 20} ${Y0 - DY - 124} L${X0 + DX * 10 + 40} ${LAND - 126}`} stroke={TRACO} strokeWidth={22} strokeLinecap="round" />
        <path d={`M${X0 + 20} ${Y0 - DY - 124} L${X0 + DX * 10 + 40} ${LAND - 126}`} stroke={COR.madeiraClara} strokeWidth={12} strokeLinecap="round" />
      </g>
      {/* botas velhas no degrau 5 */}
      <g transform={`translate(${X0 + DX * 4 + 6} ${Y0 - DY * 5})`}>
        <path d="M0 0 L2 -36 Q4 -48 18 -46 L26 -44 L26 -22 Q50 -20 54 -6 L56 0 Z" fill="#5a3a22" stroke={TRACO} strokeWidth={LINHA_FINA + 1} strokeLinejoin="round" />
        <rect x={0} y={-4} width={56} height={6} fill={TRACO} />
        <path d="M6 -34 L20 -36" stroke={COR.madeiraRealce} strokeWidth={3} />
        <g transform="translate(60 0) scale(0.95)">
          <path d="M0 0 L2 -36 Q4 -48 18 -46 L26 -44 L26 -22 Q50 -20 54 -6 L56 0 Z" fill="#6a4426" stroke={TRACO} strokeWidth={LINHA_FINA + 1} strokeLinejoin="round" />
          <rect x={0} y={-4} width={56} height={6} fill={TRACO} />
        </g>
      </g>

      {/* PATAMAR e estrutura */}
      <rect x={X0 + DX * NP - 8} y={LAND} width={W - (X0 + DX * NP) + 20} height={34} fill={COR.madeiraClara} stroke={TRACO} strokeWidth={LINHA} />
      <rect x={X0 + DX * NP - 8} y={LAND} width={W - (X0 + DX * NP) + 20} height={7} fill={COR.madeiraRealce} opacity={0.7} />
      <rect x={1400} y={LAND + 34} width={W - 1400} height={Y0 - LAND - 34} fill="#1a0f08" />
      {[1450, 1640, 1830].map((x) => (
        <rect key={x} x={x - 16} y={LAND + 34} width={32} height={Y0 - LAND - 34} fill={COR.madeira} stroke={TRACO} strokeWidth={LINHA} />
      ))}
      <path d="M1450 560 L1640 870 M1640 560 L1450 870 M1640 560 L1830 870 M1830 560 L1640 870" stroke={COR.madeiraEscura} strokeWidth={14} />
      <path d="M1450 560 L1640 870 M1640 560 L1450 870 M1640 560 L1830 870 M1830 560 L1640 870" stroke={TRACO} strokeWidth={14} opacity={0.35} />

      {/* PORTA */}
      <rect x={PX - 26} y={PT - 28} width={PW + 52} height={LAND - PT + 28} rx={14} fill={COR.pedraEscura} stroke={TRACO} strokeWidth={LINHA} />
      {Array.from({length: 7}, (_, i) => (
        <rect key={i} x={PX - 26} y={PT - 28 + i * 52} width={26} height={50} fill={ruido(i) > 0.5 ? COR.pedra : COR.pedraEscura} stroke={TRACO} strokeWidth={LINHA_FINA} />
      ))}
      {portaAberta ? (
        <g>
          <rect x={PX} y={PT} width={PW} height={LAND - PT} fill={`url(#${P}ouro)`} />
          <circle cx={PX + PW / 2} cy={PT + 150} r={150} fill="#fffbe6" opacity={0.7} />
          <polygon points={`${PX + PW},${PT} ${PX + PW - 90},${PT + 30} ${PX + PW - 90},${LAND - 14} ${PX + PW},${LAND}`} fill={COR.madeira} stroke={TRACO} strokeWidth={LINHA} />
          <polygon points={`${PX + PW - 14},${PT + 12} ${PX + PW - 80},${PT + 36} ${PX + PW - 80},${LAND - 30} ${PX + PW - 14},${LAND - 14}`} fill={COR.madeiraEscura} />
          <circle cx={PX + PW - 56} cy={PT + 170} r={7} fill={COR.latao} stroke={TRACO} strokeWidth={3} />
        </g>
      ) : (
        <g>
          <rect x={PX} y={PT} width={PW} height={LAND - PT} fill={COR.madeira} stroke={TRACO} strokeWidth={LINHA} />
          {[0, 1, 2, 3].map((i) => (
            <g key={i}>
              <rect x={PX + i * 80} y={PT} width={80} height={LAND - PT} fill={i % 2 ? COR.madeira : '#6d4223'} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
              <path d={`M${PX + i * 80 + 20} ${PT + 40 + ruido(i) * 60} q5 50 -3 100`} stroke={COR.madeiraEscura} strokeWidth={3.5} fill="none" strokeLinecap="round" />
              <rect x={PX + i * 80 + 8} y={PT + 6} width={8} height={LAND - PT - 12} fill={COR.madeiraRealce} opacity={0.18} />
            </g>
          ))}
          {/* ferragens */}
          {[PT + 40, LAND - 70].map((y) => (
            <g key={y}>
              <rect x={PX - 4} y={y} width={PW + 8} height={32} rx={8} fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA} />
              <rect x={PX} y={y + 4} width={PW} height={6} fill={COR.ferroClaro} opacity={0.7} />
              {[0, 1, 2, 3, 4, 5, 6, 7].map((k) => (
                <circle key={k} cx={PX + 20 + k * 40} cy={y + 20} r={5} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={2.5} />
              ))}
            </g>
          ))}
          <rect x={PX + PW / 2 - 18} y={PT + 6} width={36} height={LAND - PT - 12} fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA} opacity={0.9} />
          <circle cx={PX + PW / 2} cy={PT + 120} r={9} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={3} />
          <circle cx={PX + PW / 2} cy={PT + 150} r={9} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={3} />
          <path d={`M${PX + 14} ${LAND - 4} q10 -20 -4 -44 M${PX + PW - 20} ${PT + 4} q-6 30 4 60`} stroke={COR.ferrugem} strokeWidth={5} fill="none" opacity={0.6} strokeLinecap="round" />
          {/* aldrava + argola do cadeado */}
          <rect x={PORTA_ESCADA.x - 54} y={PORTA_ESCADA.y + 38} width={108} height={26} rx={8} fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
          <path d={`M${PORTA_ESCADA.x - 30} ${PORTA_ESCADA.y + 52} q30 -34 60 0`} fill="none" stroke={TRACO} strokeWidth={12} />
          <text x={PX + PW / 2} y={PT + 28} textAnchor="middle" fontFamily="Bangers" fontSize={20} fill="#e8d9a8" stroke={TRACO} strokeWidth={0.5} opacity={0.9}>SAÍDA</text>
        </g>
      )}
      <Cadeado x={portaAberta ? PX + 60 : PORTA_ESCADA.x} y={portaAberta ? LAND - 12 : PORTA_ESCADA.y + 72} s={portaAberta ? 0.34 : 1.0} codigo={codigo ?? null} aberto={portaAberta} frame={frame} realce={realceCodigo} />
      {/* lanterninha de placa */}
      {!portaAberta && (
        <g transform="translate(1790 560)" />
      )}

      {/* LAMPIÃO */}
      <circle cx={LANT.x} cy={LANT.y} r={330 * (apag ? 0.15 : f)} fill={`url(#${P}lamp)`} opacity={apag ? 0.15 : 0.85} />
      <path d={`M${LANT.x} 64 L${LANT.x} ${LANT.y - 52}`} stroke={TRACO} strokeWidth={9} />
      <path d={`M${LANT.x} 64 L${LANT.x} ${LANT.y - 52}`} stroke={COR.ferroClaro} strokeWidth={4} strokeDasharray="10 6" />
      <g transform={`translate(${LANT.x} ${LANT.y}) rotate(${Math.sin(frame / 18) * 1.6} 0 -52)`}>
        <rect x={-34} y={-56} width={68} height={14} rx={6} fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        <path d="M-30 -42 L-36 40 L36 40 L30 -42 Z" fill={apag ? '#3a2d20' : '#ffcf6a'} stroke={TRACO} strokeWidth={LINHA} opacity={0.96} />
        {!apag && <path d={`M0 22 Q-16 0 -3 -20 Q4 -4 12 -10 Q22 6 0 22 Z`} fill="#fff1c4" stroke="#ff8a2a" strokeWidth={3} transform={`scale(${f} ${0.9 + f * 0.15})`} />}
        <path d="M-12 -38 L-16 34 M12 -38 L16 34" stroke={TRACO} strokeWidth={3} />
        <rect x={-38} y={38} width={76} height={14} rx={6} fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        <path d="M-22 -58 Q0 -86 22 -58" fill="none" stroke={TRACO} strokeWidth={5} />
      </g>

      {/* teias */}
      <Teia x={0} y={64} s={150} />
      <Teia x={W} y={64} s={160} fx={-1} />
      <Teia x={X0 + DX * NP - 10} y={LAND - 2} s={90} fy={-1} />

      {/* CHÃO */}
      <rect x={0} y={CH} width={W} height={H - CH} fill="#3b2415" />
      {[CH, 928, 984, 1050].map((y, i) => (
        <path key={i} d={`M0 ${y} L${W} ${y}`} stroke={TRACO} strokeWidth={i === 0 ? LINHA : LINHA_FINA + 1} />
      ))}
      {Array.from({length: 22}, (_, i) => (
        <path key={i} d={`M${i * 92 + ruido(i) * 40} ${CH} L${i * 92 + ruido(i) * 40 + (i - 11) * 5} ${H}`} stroke={TRACO} strokeWidth={2.5} opacity={0.6} />
      ))}
      {Array.from({length: 16}, (_, i) => (
        <ellipse key={i} cx={ruido(i * 7) * W} cy={CH + 20 + ruido(i * 2) * 170} rx={30 + ruido(i) * 40} ry={6} fill="#2a180d" opacity={0.5} />
      ))}
      <rect x={0} y={CH - 20} width={W} height={20} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
      <ellipse cx={X0 + 40} cy={Y0 + 12} rx={110} ry={14} fill={COR.sombra} />

      {/* barril + vassoura (lateral esquerda) */}
      <g transform="translate(60 880)">
        <path d="M-6 0 Q-30 -60 -6 -120 L96 -120 Q122 -60 96 0 Z" fill={COR.madeira} stroke={TRACO} strokeWidth={LINHA} />
        {[-100, -60, -20].map((y) => (
          <path key={y} d={`M${-12 + Math.abs(y + 60) * 0.1} ${y} L${100 - Math.abs(y + 60) * 0.1} ${y}`} stroke={COR.ferro} strokeWidth={8} />
        ))}
        <ellipse cx={45} cy={-120} rx={51} ry={14} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
      </g>

      {/* ARMADILHA no primeiro degrau */}
      {armadilha && (
        <g transform="translate(735 905)">
          <ellipse cx={0} cy={10} rx={86} ry={14} fill={COR.sombra} />
          <path d="M-70 4 Q-50 -80 -8 -64 L-8 -48 Q-40 -60 -56 4 Z" fill={COR.ferrugem} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
          <path d="M70 4 Q50 -80 8 -64 L8 -48 Q40 -60 56 4 Z" fill="#b8643a" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
          {[-52, -40, -28, -16, 16, 28, 40, 52].map((x) => (
            <polygon key={x} points={`${x - 5},${-26 - Math.abs(x) * 0.2} ${x},${-48 - Math.abs(x) * 0.25} ${x + 5},${-26 - Math.abs(x) * 0.2}`} fill="#d8d2c0" stroke={TRACO} strokeWidth={2} />
          ))}
          <rect x={-80} y={0} width={160} height={16} rx={6} fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
          <circle cx={0} cy={8} r={9} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={3} />
          <path d="M80 8 q50 10 78 -4" stroke={COR.ferro} strokeWidth={6} fill="none" strokeDasharray="12 5" />
        </g>
      )}

      {/* TRANCADA: tábuas pregadas + corrente na entrada da escada */}
      {trancada && (
        <g>
          {[[680, 640, 980, 700, 40], [690, 770, 1000, 590, 40], [690, 850, 980, 800, 38]].map((t, i) => (
            <g key={i}>
              <line x1={t[0]} y1={t[1]} x2={t[2]} y2={t[3]} stroke={TRACO} strokeWidth={t[4] + 10} strokeLinecap="round" />
              <line x1={t[0]} y1={t[1]} x2={t[2]} y2={t[3]} stroke={i % 2 ? COR.madeira : COR.madeiraClara} strokeWidth={t[4]} strokeLinecap="round" />
              <line x1={t[0] + 10} y1={t[1] - 8} x2={t[2] - 10} y2={t[3] - 8} stroke={COR.madeiraRealce} strokeWidth={5} opacity={0.5} />
              {[t[0] + 22, t[2] - 22].map((nx, k) => (
                <circle key={k} cx={nx} cy={k ? t[3] : t[1]} r={7} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={3} />
              ))}
            </g>
          ))}
          <path d="M650 740 Q820 800 1010 700" stroke={TRACO} strokeWidth={14} fill="none" strokeDasharray="22 6" strokeLinecap="round" />
          <path d="M650 740 Q820 800 1010 700" stroke={COR.ferroClaro} strokeWidth={7} fill="none" strokeDasharray="22 6" strokeLinecap="round" />
          <rect x={800} y={760} width={50} height={44} rx={8} fill={COR.latao} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        </g>
      )}
      <rect x={0} y={0} width={0} height={0} fill={raio ? '#fff' : 'none'} />
    </svg>
  );
};

export const FrenteEscada: React.FC<PropsEscada> = ({frame, apagada = false, inundada = false, bilhete = false, portaAberta = false, alarme = false, passaram = 0}) => {
  const f = chama(frame, 3);
  const aberta = portaAberta;
  const pisca = alarme ? (Math.sin(frame * 0.55) > 0 ? 0.34 : 0.06) : 0;
  const onda = (y: number, a: number, k: number) => {
    let d = `M0 ${y}`;
    for (let x = 0; x <= W; x += 40) d += ` L${x} ${y + Math.sin(x / 90 + frame / 9 + k) * a}`;
    return d + ` L${W} ${H} L0 ${H} Z`;
  };
  void passaram;
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id={`${P}vig`} cx="0.5" cy="0.5" r="0.75">
          <stop offset="0.45" stopColor="#000" stopOpacity={0} />
          <stop offset="1" stopColor="#0a0402" stopOpacity={0.78} />
        </radialGradient>
        <radialGradient id={`${P}esc`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#0a0604" stopOpacity={0.55} />
          <stop offset="1" stopColor="#0a0604" stopOpacity={0.94} />
        </radialGradient>
        <linearGradient id={`${P}raio`} x1="1" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#fff3b0" stopOpacity={0.75} />
          <stop offset="1" stopColor="#ffd96a" stopOpacity={0} />
        </linearGradient>
        <radialGradient id={`${P}brilho`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#fffbe6" stopOpacity={0.95} />
          <stop offset="1" stopColor="#ffcf5a" stopOpacity={0} />
        </radialGradient>
        <linearGradient id={`${P}agua`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#4a90e0" stopOpacity={0.62} />
          <stop offset="1" stopColor="#1f4f9a" stopOpacity={0.82} />
        </linearGradient>
      </defs>

      {/* cortina do esconderijo (só os pés aparecem) */}
      <g>
        <path d="M1104 700 L1366 544 L1366 884 Q1350 912 1330 890 Q1310 914 1290 888 Q1270 912 1250 890 Q1230 910 1210 888 Q1190 912 1170 890 Q1150 912 1130 886 Q1112 908 1104 886 Z" fill="#46323a" stroke={TRACO} strokeWidth={LINHA} strokeLinejoin="round" />
        {[1150, 1210, 1270, 1330].map((x) => (
          <path key={x} d={`M${x} ${690 - (x - 1104) * 0.6} L${x + 4} 880`} stroke="#2e1f26" strokeWidth={6} opacity={0.7} />
        ))}
        <ellipse cx={1230} cy={740} rx={40} ry={24} fill="#6a4a54" opacity={0.5} />
        <path d="M1104 700 L1366 544" stroke={COR.ferro} strokeWidth={9} />
        {[1130, 1190, 1250, 1310].map((x) => (
          <circle key={x} cx={x} cy={700 - (x - 1104) * 0.6} r={8} fill={COR.ferroClaro} stroke={TRACO} strokeWidth={3} />
        ))}
        <ellipse cx={1222} cy={760} rx={22} ry={13} fill="#2a1a20" opacity={0.6} />
        <path d="M1226 820 q18 -16 30 6" stroke="#2a1a20" strokeWidth={5} fill="none" />
      </g>

      {/* bilhete caído sob a grade */}
      {bilhete && (
        <g transform="translate(430 940) rotate(-8)">
          <ellipse cx={0} cy={4} rx={80 + 8 * Math.sin(frame / 8)} ry={26} fill="url(#esc-brilho)" opacity={0.7} />
          <path d="M-48 -26 L42 -34 L50 24 L-40 32 Z" fill={COR.papel} stroke={TRACO} strokeWidth={LINHA_FINA + 1} strokeLinejoin="round" />
          <path d="M-34 -14 L28 -20 M-32 -2 L32 -8 M-30 10 L10 6" stroke="#5a4630" strokeWidth={3} strokeLinecap="round" />
          <path d="M50 24 L30 18 L36 4 Z" fill="#d6c49a" stroke={TRACO} strokeWidth={2} />
        </g>
      )}

      {/* PORTA ABERTA: raios de luz dourada e poeira */}
      {aberta && (
        <g>
          <circle cx={PORTA_ESCADA.x} cy={PORTA_ESCADA.y + 20} r={360 + 14 * Math.sin(frame / 10)} fill="url(#esc-brilho)" opacity={0.5} />
          {[0, 1, 2, 3, 4, 5, 6].map((i) => {
            const ang = 195 + i * 11 + Math.sin(frame / 20 + i) * 1.5;
            const r = (ang * Math.PI) / 180;
            const len = 1150;
            const w = 0.055 + 0.015 * (i % 3);
            const x1 = PORTA_ESCADA.x + Math.cos(r - w) * len;
            const y1 = PORTA_ESCADA.y + 120 - Math.sin(r - w) * len * -1;
            const x2 = PORTA_ESCADA.x + Math.cos(r + w) * len;
            const y2 = PORTA_ESCADA.y + 120 - Math.sin(r + w) * len * -1;
            return <polygon key={i} points={`${PORTA_ESCADA.x},${PORTA_ESCADA.y + 120} ${x1},${y1} ${x2},${y2}`} fill="url(#esc-raio)" opacity={0.28 + 0.1 * Math.sin(frame / 14 + i * 2)} />;
          })}
          {Array.from({length: 40}, (_, i) => {
            const bx = 700 + ruido(i) * 1000;
            const by = 150 + ruido(i + 50) * 750;
            const x = bx + Math.sin(frame / 30 + i) * 22;
            const y = ((by - frame * (0.6 + ruido(i + 9)) * 1.2) % 760 + 760) % 760 + 140;
            return <circle key={i} cx={x} cy={y} r={2 + ruido(i + 3) * 3.2} fill="#fff6c8" opacity={0.35 + 0.4 * ruido(i + 7)} />;
          })}
        </g>
      )}

      {/* ÁGUA */}
      {inundada && (
        <g>
          <path d={onda(840, 6, 0)} fill="url(#esc-agua)" />
          <path d={onda(858, 5, 2)} fill="#8cc4ff" opacity={0.2} />
          <path d={`M0 ${840} ${Array.from({length: 49}, (_, i) => `L${i * 40} ${840 + Math.sin((i * 40) / 90 + frame / 9) * 6}`).join(' ')}`} fill="none" stroke="#d8ecff" strokeWidth={5} opacity={0.8} />
          {[0, 1, 2, 3, 4, 5].map((i) => (
            <ellipse key={i} cx={(ruido(i * 3) * W + frame * 2 * (i % 2 ? 1 : -1) + W) % W} cy={900 + i * 30} rx={50} ry={5} fill="none" stroke="#e8f4ff" strokeWidth={3} opacity={0.5} />
          ))}
        </g>
      )}

      {/* primeiro plano: poste e corrimão */}
      <g>
        <rect x={-30} y={0} width={86} height={H} fill="#1d1109" stroke={TRACO} strokeWidth={LINHA} />
        <rect x={34} y={0} width={14} height={H} fill="#3a2414" opacity={0.7} />
        <path d={`M1730 ${H + 10} L1920 ${H - 140}`} stroke={TRACO} strokeWidth={46} strokeLinecap="round" />
        <path d={`M1730 ${H + 10} L1920 ${H - 140}`} stroke="#2e1b0f" strokeWidth={30} strokeLinecap="round" />
      </g>
      {/* ESCURIDÃO */}
      {apagada ? (
        <g>
          <rect width={W} height={H} fill="#06040a" opacity={0.86} />
          <circle cx={LANT.x} cy={LANT.y} r={170} fill="url(#esc-esc)" opacity={0} />
          <circle cx={PORTA_ESCADA.x} cy={PORTA_ESCADA.y + 70} r={90} fill="url(#esc-brilho)" opacity={0.1 + 0.05 * Math.sin(frame / 5)} />
        </g>
      ) : (
        <rect width={W} height={H} fill="#3a1a08" opacity={0.1 + (1 - f) * 0.4} />
      )}

      {/* luz vermelha do alarme */}
      {alarme && <rect width={W} height={H} fill="#ff1a10" opacity={pisca} />}
      {alarme && <circle cx={1350} cy={150} r={260} fill="url(#esc-brilho)" opacity={0} />}

      {/* vinheta */}
      <rect width={W} height={H} fill="url(#esc-vig)" />

    </svg>
  );
};
