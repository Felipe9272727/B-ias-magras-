// JOGO 3 — CABO DE GUERRA: quadra coberta da escola, duas plataformas de andaime sobre um POÇO DE BOLINHAS gigante.
// A corda atravessa a cena com a fita marcadora (`corda` -1..1: quanto a fita foi puxada para a esquerda/direita).
// Quem perde cai: o alçapão do lado perdedor abre (`alcapao`, `abertura` 0..1) e as bolinhas espirram (`respingo`).
// Fundo = quadra + poço + plataformas. Frente = corda (passa nas mãos), bolinhas da frente, luz e vinheta.
import React from 'react';
import {clamp, ESC, FONTE, FONTE_T, ruido, TINTA} from './base';
import {Bandeirinhas, DesenhoCrianca, Folhas, RaiosSol, Vinheta} from './Escola';
import {fabricaForma} from './Forma';

export const CHAO_PLATAFORMA = 620; // y dos pés em cima das plataformas
export const ALTURA_CABO = 330; // altura dos jogadores nesta cena
const PLAT_E = {x0: 30, x1: 830};
const PLAT_D = {x0: 1090, x1: 1890};
export const Y_CORDA = CHAO_PLATAFORMA - ALTURA_CABO * 0.27;
// posições dos pés (de quem fica mais perto do meio para quem fica na ponta)
export const VAGAS_CABO = {
  esq: [740, 625, 510, 395, 280, 165].map((x) => ({x, y: CHAO_PLATAFORMA})),
  dir: [1180, 1295, 1410, 1525, 1640, 1755].map((x) => ({x, y: CHAO_PLATAFORMA})),
};
// onde a fita está na tela para um valor de `corda`
export const xFita = (corda: number) => 960 + clamp(corda, -1, 1) * 260;

type PropsCabo = {
  frame: number;
  corda?: number; // -1 (esquerda ganhando) .. 1 (direita ganhando)
  alcapao?: 'esq' | 'dir' | null;
  abertura?: number; // 0..1 do alçapão aberto
  respingo?: number; // quadros desde que alguém caiu nas bolinhas (0 = nada)
  placar?: [string, string]; // nomes dos times nas placas (ex.: ['TIME HAIKU', 'TIME GLM'])
  cores?: [string, string];
};

const CORES_BOLA = ['#e2403a', '#ffc93c', '#3c7ddc', '#4fb35a', '#ec4899', '#f97316', '#a855f7'];

const bolinhas = (n: number, x0: number, x1: number, y0: number, y1: number, sem: number, r0 = 18) =>
  Array.from({length: n}, (_, i) => {
    const t = ruido(i * 1.37 + sem);
    const y = y0 + Math.pow(ruido(i * 2.71 + sem), 0.7) * (y1 - y0);
    const k = 0.7 + ((y - y0) / Math.max(1, y1 - y0)) * 0.6;
    return {x: x0 + t * (x1 - x0), y, r: r0 * k * (0.85 + ruido(i * 3.3 + sem) * 0.3), c: CORES_BOLA[Math.floor(ruido(i * 5.9 + sem) * CORES_BOLA.length)], i};
  }).sort((a, b) => a.y - b.y);

const Bola: React.FC<{x: number; y: number; r: number; c: string}> = ({x, y, r, c}) => (
  <g>
    <circle cx={x} cy={y} r={r} fill={c} stroke={TINTA} strokeWidth={Math.max(2, r * 0.16)} />
    <circle cx={x - r * 0.32} cy={y - r * 0.34} r={r * 0.28} fill="#ffffff" opacity={0.55} />
  </g>
);

export const FundoCabo: React.FC<PropsCabo> = ({frame, alcapao = null, abertura = 0, respingo = 0, placar, cores = ['#ec4899', '#10b981']}) => {
  const {F, ret} = fabricaForma('cab-f');
  const pitTopo = 760;
  const bolasFundo = bolinhas(170, -20, 1940, pitTopo - 10, 1090, 1, 20);
  const plataforma = (lado: 'esq' | 'dir') => {
    const p = lado === 'esq' ? PLAT_E : PLAT_D;
    const aberto = alcapao === lado ? clamp(abertura, 0, 1) : 0;
    const pernas = lado === 'esq' ? [p.x0 + 60, p.x0 + 300, p.x0 + 540, p.x1 - 40] : [p.x0 + 40, p.x1 - 540, p.x1 - 300, p.x1 - 60];
    // dobradiça do alçapão do lado de fora
    const piv = lado === 'esq' ? p.x0 + 20 : p.x1 - 20;
    const ang = (lado === 'esq' ? 1 : -1) * aberto * 80;
    return (
      <g key={lado}>
        {/* andaime */}
        {pernas.map((px, i) => (
          <g key={i}>
            <rect x={px - 12} y={CHAO_PLATAFORMA + 30} width={24} height={500} fill="#7b818c" stroke={TINTA} strokeWidth={5} />
            <path d={`M${px - 4} ${CHAO_PLATAFORMA + 40} L${px - 4} 1080`} stroke="#b9c0ca" strokeWidth={4} />
          </g>
        ))}
        {pernas.slice(0, -1).map((px, i) => (
          <g key={'x' + i} stroke={TINTA} strokeWidth={9} strokeLinecap="round">
            <path d={`M${px} ${CHAO_PLATAFORMA + 60} L${pernas[i + 1]} ${CHAO_PLATAFORMA + 200} M${pernas[i + 1]} ${CHAO_PLATAFORMA + 60} L${px} ${CHAO_PLATAFORMA + 200}`} />
            <path d={`M${px} ${CHAO_PLATAFORMA + 60} L${pernas[i + 1]} ${CHAO_PLATAFORMA + 200} M${pernas[i + 1]} ${CHAO_PLATAFORMA + 60} L${px} ${CHAO_PLATAFORMA + 200}`} stroke="#9aa1ab" strokeWidth={4} />
          </g>
        ))}
        {/* base fixa (moldura) */}
        {F(`M${p.x0} ${CHAO_PLATAFORMA + 18} L${p.x1} ${CHAO_PLATAFORMA + 18} L${p.x1} ${CHAO_PLATAFORMA + 50} L${p.x0} ${CHAO_PLATAFORMA + 50} Z`, '#e2403a', {rim: p.x1 - 60, dx: 10, sw: 6})}
        {Array.from({length: 10}, (_, i) => (
          <path key={'z' + i} d={`M${p.x0 + 20 + i * 80} ${CHAO_PLATAFORMA + 50} l30 -32`} stroke="#ffc93c" strokeWidth={14} />
        ))}
        <path d={`M${p.x0} ${CHAO_PLATAFORMA + 18} L${p.x1} ${CHAO_PLATAFORMA + 18} L${p.x1} ${CHAO_PLATAFORMA + 50} L${p.x0} ${CHAO_PLATAFORMA + 50} Z`} fill="none" stroke={TINTA} strokeWidth={6} />
        {/* tampo (alçapão) */}
        <g transform={`rotate(${ang} ${piv} ${CHAO_PLATAFORMA + 18})`}>
          {F(`M${p.x0 - 6} ${CHAO_PLATAFORMA - 4} L${p.x1 + 6} ${CHAO_PLATAFORMA - 4} L${p.x1 + 6} ${CHAO_PLATAFORMA + 20} L${p.x0 - 6} ${CHAO_PLATAFORMA + 20} Z`, '#a86d3c', {rim: p.x1 - 40, dx: 8, sw: 6})}
          {Array.from({length: 9}, (_, i) => <path key={i} d={`M${p.x0 + 40 + i * 90} ${CHAO_PLATAFORMA - 2} l0 20`} stroke="#6e4220" strokeWidth={3} />)}
          <path d={`M${p.x0} ${CHAO_PLATAFORMA + 1} L${p.x1} ${CHAO_PLATAFORMA + 1}`} stroke="#d39a5c" strokeWidth={4} />
        </g>
        {/* placa do time */}
        {placar && (
          <g transform={`translate(${(p.x0 + p.x1) / 2} ${CHAO_PLATAFORMA + 120}) rotate(${lado === 'esq' ? -3 : 3})`}>
            {F(ret(-190, -40, 380, 80, 10), lado === 'esq' ? cores[0] : cores[1], {dx: 8, sw: 6})}
            <text y={16} fontFamily={FONTE_T} fontSize={48} textAnchor="middle" fill="#ffffff" stroke={TINTA} strokeWidth={7} strokeLinejoin="round">{lado === 'esq' ? placar[0] : placar[1]}</text>
            <text y={16} fontFamily={FONTE_T} fontSize={48} textAnchor="middle" fill="#ffffff">{lado === 'esq' ? placar[0] : placar[1]}</text>
          </g>
        )}
      </g>
    );
  };
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="cab-f-parede" x1="0" y1="0" x2="0" y2="760" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#5a3a5a" />
          <stop offset="1" stopColor="#c98a6a" />
        </linearGradient>
      </defs>
      {/* parede do ginásio */}
      <rect x={0} y={0} width={1920} height={780} fill="url(#cab-f-parede)" />
      {/* janelões com o pôr do sol */}
      {Array.from({length: 8}, (_, i) => {
        const jx = 40 + i * 236;
        return (
          <g key={i}>
            <rect x={jx} y={90} width={190} height={170} fill="#ffb27a" stroke={TINTA} strokeWidth={6} />
            <rect x={jx} y={90} width={190} height={70} fill="#ff8a7a" />
            <circle cx={jx + 140} cy={200} r={i === 6 ? 40 : 0} fill="#fff0b8" />
            <path d={`M${jx + 63} 90 L${jx + 63} 260 M${jx + 127} 90 L${jx + 127} 260 M${jx} 175 L${jx + 190} 175`} stroke="#4a3448" strokeWidth={7} />
            {ruido(i * 4.1) < 0.4 && <path d={`M${jx + 70} 100 l20 26 l-10 12 l24 18`} stroke="#ffffff" strokeWidth={3} fill="none" />}
            {ruido(i * 2.3) < 0.25 && <rect x={jx + 2} y={92} width={60} height={82} fill="#3b2a4a" />}
          </g>
        );
      })}
      {/* treliças do teto */}
      <rect x={0} y={0} width={1920} height={60} fill="#3b2a3a" />
      <path d="M0 60 L1920 60" stroke={TINTA} strokeWidth={8} />
      {Array.from({length: 24}, (_, i) => (
        <path key={i} d={`M${i * 80} 0 L${i * 80 + 40} 60 L${i * 80 + 80} 0`} stroke="#6b5a6a" strokeWidth={5} fill="none" />
      ))}
      {/* luminárias penduradas (apagadas) */}
      {[320, 960, 1600].map((lx) => (
        <g key={lx}>
          <path d={`M${lx} 60 L${lx} 300`} stroke={TINTA} strokeWidth={4} />
          <path d={`M${lx - 46} 330 Q${lx} 270 ${lx + 46} 330 Z`} fill="#4b6a6a" stroke={TINTA} strokeWidth={5} />
          <ellipse cx={lx} cy={330} rx={46} ry={8} fill="#2b3a3a" stroke={TINTA} strokeWidth={4} />
        </g>
      ))}
      {/* faixa pintada e arquibancada */}
      <rect x={0} y={440} width={1920} height={60} fill={ESC.muroFaixa} stroke={TINTA} strokeWidth={5} />
      <text x={960} y={486} fontFamily={FONTE_T} fontSize={46} textAnchor="middle" fill="#e8f5e9" letterSpacing={12} opacity={0.9}>QUADRA  POLIESPORTIVA</text>
      {Array.from({length: 4}, (_, i) => (
        <g key={i}>
          <rect x={0} y={520 + i * 60} width={1920} height={60} fill={i % 2 ? '#8a8f99' : '#9aa1ab'} stroke={TINTA} strokeWidth={4} />
          <path d={`M0 ${524 + i * 60} L1920 ${524 + i * 60}`} stroke="#c6ccd4" strokeWidth={4} />
        </g>
      ))}
      <text x={300} y={612} fontFamily={FONTE_T} fontSize={40} fill="#3c7ddc" opacity={0.7} transform="rotate(-4 300 612)">3ºB É O MELHOR</text>
      <text x={1540} y={674} fontFamily={FONTE_T} fontSize={34} fill="#e2403a" opacity={0.7} transform="rotate(3 1540 674)">FORA DA SALA!</text>
      {/* placar velho e cesta */}
      <g transform="translate(960 380)">
        {F(ret(-150, -60, 300, 110, 10), '#2b2f36', {dx: 10, sw: 6})}
        <text x={-70} y={30} fontFamily={FONTE_T} fontSize={70} textAnchor="middle" fill="#ff4a3a">0</text>
        <text x={70} y={30} fontFamily={FONTE_T} fontSize={70} textAnchor="middle" fill="#ff4a3a">0</text>
        <text x={0} y={22} fontFamily={FONTE_T} fontSize={40} textAnchor="middle" fill="#9aa1ab">X</text>
        <text x={0} y={-38} fontFamily={FONTE} fontWeight={800} fontSize={16} textAnchor="middle" fill="#c6ccd4">CASA   ·   VISITA</text>
      </g>
      {[200, 1720].map((bx, i) => (
        <g key={bx} transform={`translate(${bx} 250) scale(${i ? -1 : 1} 1)`}>
          <rect x={-70} y={-60} width={140} height={100} fill="#f8fafc" stroke={TINTA} strokeWidth={6} />
          <rect x={-30} y={-20} width={60} height={44} fill="none" stroke="#e2403a" strokeWidth={5} />
          <ellipse cx={0} cy={46} rx={40} ry={10} fill="none" stroke="#f97316" strokeWidth={7} />
          {Array.from({length: 6}, (_, k) => <path key={k} d={`M${-38 + k * 15} 50 L${-30 + k * 12} 100`} stroke="#ffffff" strokeWidth={3} opacity={0.85} />)}
        </g>
      ))}
      <DesenhoCrianca x={1300} y={360} tipo="arcoiris" s={0.6} rot={4} />
      <DesenhoCrianca x={640} y={360} tipo="gato" s={0.6} rot={-5} />
      <Bandeirinhas x1={0} y1={70} x2={1920} y2={70} frame={frame} n={30} flecha={50} semente={7} />
      {/* poço de bolinhas: fundo escuro e camadas de bolinhas */}
      <rect x={0} y={pitTopo} width={1920} height={1080 - pitTopo} fill="#3a2a5a" />
      {bolinhas(260, -20, 1940, pitTopo + 20, 1090, 5, 24).map((b) => <Bola key={'b' + b.i} x={b.x} y={b.y} r={b.r} c={b.c} />)}
      {/* borda de espuma */}
      <rect x={-20} y={pitTopo - 30} width={1960} height={60} rx={20} fill="#3c7ddc" stroke={TINTA} strokeWidth={6} />
      <path d={`M0 ${pitTopo - 18} L1920 ${pitTopo - 18}`} stroke="#8fc0ff" strokeWidth={6} />
      {bolasFundo.map((b) => <Bola key={b.i} x={b.x} y={b.y + Math.sin(frame / 20 + b.i) * 1.5} r={b.r} c={b.c} />)}
      {plataforma('esq')}
      {plataforma('dir')}
      {/* poste do meio com a marca central */}
      <g>
        <rect x={950} y={CHAO_PLATAFORMA - 160} width={20} height={460} fill="#f8fafc" stroke={TINTA} strokeWidth={5} />
        {Array.from({length: 8}, (_, i) => <rect key={i} x={952} y={CHAO_PLATAFORMA - 150 + i * 56} width={16} height={26} fill="#e2403a" />)}
        <g transform={`translate(960 ${CHAO_PLATAFORMA - 190})`}>
          <rect x={-70} y={-34} width={140} height={56} rx={8} fill="#fff4d6" stroke={TINTA} strokeWidth={5} />
          <text y={8} fontFamily={FONTE_T} fontSize={36} textAnchor="middle" fill="#7a1f1f">MEIO</text>
        </g>
      </g>
      {respingo > 0 && (
        <g>
          {Array.from({length: 26}, (_, i) => {
            const lado = alcapao === 'dir' ? 1 : -1;
            const t = respingo / 30;
            const vx = (ruido(i * 3.7) - 0.5) * 30;
            const vy = -18 - ruido(i * 1.9) * 22;
            const x0 = 960 + lado * (300 + ruido(i) * 400);
            const bx = x0 + vx * respingo;
            const by = pitTopo + 60 + vy * respingo + 1.2 * respingo * respingo;
            return t < 2 && by < 1100 ? <Bola key={i} x={bx} y={by} r={16 + ruido(i * 2) * 8} c={CORES_BOLA[i % CORES_BOLA.length]} /> : null;
          })}
        </g>
      )}
    </svg>
  );
};

export const FrenteCabo: React.FC<PropsCabo> = ({frame, corda = 0, respingo = 0}) => {
  const fx = xFita(corda);
  const vib = Math.sin(frame * 1.3) * 2.5;
  const y = Y_CORDA;
  const d = `M-40 ${y + 6} Q480 ${y + 16 + vib} ${fx} ${y + vib * 0.5} Q1440 ${y + 16 - vib} 1960 ${y + 6}`;
  const bolasFrente = bolinhas(40, -20, 1940, 1010, 1100, 9, 30);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      {/* corda torcida */}
      <path d={d} stroke={TINTA} strokeWidth={26} fill="none" strokeLinecap="round" />
      <path d={d} stroke="#c9a46a" strokeWidth={18} fill="none" strokeLinecap="round" />
      <path d={d} stroke="#8a6a3a" strokeWidth={18} fill="none" strokeDasharray="10 12" strokeDashoffset={-corda * 300} />
      <path d={d} stroke="#f3dca8" strokeWidth={4} fill="none" transform="translate(0 -5)" />
      {/* fita marcadora */}
      <g transform={`translate(${fx} ${y + vib * 0.5}) rotate(${Math.sin(frame / 4) * 8 - corda * 14})`}>
        <path d="M-12 0 L12 0 L22 110 L0 92 L-22 110 Z" fill="#e2403a" stroke={TINTA} strokeWidth={5} strokeLinejoin="round" />
        <path d="M-6 6 L-12 96" stroke="#ff9a8a" strokeWidth={4} />
        <rect x={-18} y={-14} width={36} height={28} rx={6} fill="#ffc93c" stroke={TINTA} strokeWidth={5} />
      </g>
      {/* setas de força acima da fita */}
      {Math.abs(corda) > 0.05 && (
        <g transform={`translate(${fx} ${y - 90}) scale(${corda > 0 ? 1 : -1} 1)`} opacity={Math.min(1, Math.abs(corda) * 3)}>
          {[0, 1, 2].map((i) => (
            <path key={i} d={`M${i * 40 + ((frame * 3) % 40)} -24 L${i * 40 + 26 + ((frame * 3) % 40)} 0 L${i * 40 + ((frame * 3) % 40)} 24`} stroke={TINTA} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" />
          ))}
          {[0, 1, 2].map((i) => (
            <path key={'c' + i} d={`M${i * 40 + ((frame * 3) % 40)} -24 L${i * 40 + 26 + ((frame * 3) % 40)} 0 L${i * 40 + ((frame * 3) % 40)} 24`} stroke="#ffc93c" strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" />
          ))}
        </g>
      )}
      {bolasFrente.map((b) => <Bola key={b.i} x={b.x} y={b.y + Math.sin(frame / 15 + b.i) * 2 - (respingo > 0 && respingo < 20 ? (20 - respingo) * 1.5 * ruido(b.i) : 0)} r={b.r} c={b.c} />)}
      <RaiosSol frame={frame} x={1700} y={100} op={0.5} />
      <Folhas frame={frame} n={4} y0={300} y1={900} semente={2} />
      <Vinheta forca={0.5} />
    </svg>
  );
};
