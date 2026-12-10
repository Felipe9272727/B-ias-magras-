// JOGO 4 — BOLINHAS DE GUDE (a traição): canto do recreio com a cantina fechada, mural de mãozinhas e o círculo de giz.
// Duas jogadoras frente a frente (VAGAS_GUDE). Na Frente: o monte de bolinhas de cada lado CONTADO (desenha exatamente
// `bolinhas[i]` bolinhas, até 20) com o número grande, e o close da mão fechada no meio (`maos`), que abre com `revelar`
// mostrando as `escondidas`. `palpite`/`aposta` mostram a aposta de quem adivinha.
import React from 'react';
import {clamp, ESC, FONTE, FONTE_T, ruido, TINTA} from './base';
import {Amarelinha, Bebedouro, CeuTarde, DesenhoCrianca, Folhas, Mato, Pombo, RaiosSol, Rachadura, Vinheta} from './Escola';
import {fabricaForma} from './Forma';

export const VAGAS_GUDE = [{x: 470, y: 930, altura: 540}, {x: 1450, y: 930, altura: 540}];
export const VAGA_FORA_GUDE = {x: 1640, y: 640, altura: 300}; // quem ficou de fora, sentada no banco do fundo
const CHAO = 640;

const CORES_GUDE = ['#3c7ddc', '#e2403a', '#4fb35a', '#ffc93c', '#a855f7', '#06b6d4', '#f97316'];

export const BolinhaGude: React.FC<{x: number; y: number; r: number; cor: string; giro?: number}> = ({x, y, r, cor, giro = 0}) => (
  <g>
    <circle cx={x} cy={y} r={r} fill="#d7ecf5" stroke={TINTA} strokeWidth={Math.max(1.6, r * 0.14)} />
    <path transform={`rotate(${giro} ${x} ${y})`} d={`M${x - r * 0.7} ${y + r * 0.1} Q${x - r * 0.1} ${y - r * 0.7} ${x + r * 0.2} ${y} Q${x + r * 0.5} ${y + r * 0.6} ${x + r * 0.75} ${y - r * 0.1}`} stroke={cor} strokeWidth={r * 0.42} fill="none" strokeLinecap="round" />
    <circle cx={x} cy={y} r={r} fill={cor} opacity={0.18} />
    <circle cx={x - r * 0.35} cy={y - r * 0.4} r={r * 0.25} fill="#ffffff" opacity={0.9} />
  </g>
);

// posições de um monte de n bolinhas (empilhadas em triângulo)
const monte = (n: number, cx: number, base: number, r: number) => {
  const out: {x: number; y: number; i: number}[] = [];
  let fila = 0;
  let restante = n;
  let largura = Math.min(7, Math.max(1, Math.ceil(Math.sqrt(n * 2))));
  while (restante > 0 && largura > 0) {
    const nf = Math.min(restante, largura);
    for (let k = 0; k < nf; k++) {
      const i = n - restante + k;
      out.push({x: cx + (k - (nf - 1) / 2) * r * 2.05 + (ruido(i) - 0.5) * 3, y: base - r - fila * r * 1.75, i});
    }
    restante -= nf;
    fila++;
    largura--;
  }
  return out;
};

type PropsGude = {
  frame: number;
  bolinhas?: [number, number];
  cores?: [string, string]; // cor de cada jogadora (placa do contador)
  maos?: boolean; // mostra o close da mão fechada no meio
  lado?: 'esq' | 'dir'; // quem esconde (a mão vem desse lado)
  escondidas?: number;
  revelar?: boolean;
  palpite?: 'par' | 'impar' | null;
  aposta?: number;
  peleMao?: string;
  mangaMao?: string;
  semPlacas?: boolean; // contagem e aposta vão no placar fixo da tela (ExtrasJogos.PlacarDuelo)
};

export const FundoGude: React.FC<PropsGude> = ({frame}) => {
  const {F, ret} = fabricaForma('gud-f');
  const quina = 1180;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <CeuTarde frame={frame} horizonte={260} solX={1780} solY={190} nuvens passaros />
      {/* parede da esquerda (de frente) e da direita (em perspectiva) */}
      <path d={`M-20 120 L${quina} 160 L${quina} ${CHAO} L-20 ${CHAO + 20} Z`} fill={ESC.muro} stroke={TINTA} strokeWidth={6} />
      <path d={`M${quina} 160 L1940 40 L1940 ${CHAO + 90} L${quina} ${CHAO} Z`} fill="#c99a6a" stroke={TINTA} strokeWidth={6} />
      <path d={`M${quina} 160 L1940 40 L1940 70 L${quina} 186 Z`} fill="#a4532a" stroke={TINTA} strokeWidth={4} />
      <path d={`M-20 120 L${quina} 160 L${quina} 186 L-20 148 Z`} fill="#a4532a" stroke={TINTA} strokeWidth={4} />
      {/* barra verde */}
      <path d={`M-20 ${CHAO - 160} L${quina} ${CHAO - 150} L${quina} ${CHAO} L-20 ${CHAO + 20} Z`} fill={ESC.muroFaixa} stroke={TINTA} strokeWidth={5} />
      <path d={`M${quina} ${CHAO - 150} L1940 ${CHAO - 170} L1940 ${CHAO + 90} L${quina} ${CHAO} Z`} fill={ESC.muroFaixaSombra} stroke={TINTA} strokeWidth={5} />
      {/* cantina fechada */}
      <g>
        {F(ret(560, 230, 460, 250, 8), '#a7836a', {dx: 10, rim: 980})}
        <rect x={580} y={250} width={420} height={210} fill="#7b818c" stroke={TINTA} strokeWidth={5} />
        {Array.from({length: 12}, (_, i) => <path key={i} d={`M580 ${266 + i * 17} L1000 ${266 + i * 17}`} stroke="#5b616c" strokeWidth={4} />)}
        <path d="M600 420 q40 -30 90 -6 q40 20 90 -12" stroke="#ec4899" strokeWidth={8} fill="none" strokeLinecap="round" opacity={0.8} />
        <text x={860} y={330} fontFamily={FONTE_T} fontSize={40} fill="#ffc93c" opacity={0.85} transform="rotate(-8 860 330)">FECHADO</text>
        <rect x={680} y={196} width={220} height={52} rx={6} fill="#e2403a" stroke={TINTA} strokeWidth={5} />
        <text x={790} y={236} fontFamily={FONTE_T} fontSize={42} textAnchor="middle" fill="#fff4d6" letterSpacing={4}>CANTINA</text>
        <rect x={700} y={444} width={180} height={18} fill="#3a3f47" stroke={TINTA} strokeWidth={3} />
        <rect x={770} y={448} width={40} height={30} rx={4} fill="#c99a3b" stroke={TINTA} strokeWidth={3} />
        {/* cardápio velho */}
        <g transform="translate(1060 300) rotate(4)">
          <rect x={-50} y={-60} width={100} height={130} fill={ESC.papel} stroke={TINTA} strokeWidth={4} />
          <text x={0} y={-34} fontFamily={FONTE_T} fontSize={20} textAnchor="middle" fill="#7a1f1f">LANCHE</text>
          {['COXINHA ...1', 'SUCO ...... 1', 'PIPOCA ...1', 'GELADINHO'].map((l, i) => (
            <text key={i} x={-40} y={-10 + i * 18} fontFamily={FONTE} fontWeight={600} fontSize={11} fill="#3a2410">{l}</text>
          ))}
        </g>
      </g>
      {/* mural de mãozinhas pintadas */}
      {Array.from({length: 14}, (_, i) => {
        const hx = 60 + (i % 7) * 66 + (i > 6 ? 30 : 0);
        const hy = 250 + Math.floor(i / 7) * 90 + ruido(i) * 20;
        const c = CORES_GUDE[i % CORES_GUDE.length];
        return (
          <g key={i} transform={`translate(${hx} ${hy}) rotate(${(ruido(i * 3) - 0.5) * 40}) scale(0.8)`} opacity={0.85}>
            <path d="M-18 20 Q-22 -4 -16 -10 L-20 -34 Q-16 -40 -12 -34 L-8 -14 L-8 -44 Q-3 -50 2 -44 L2 -14 L8 -40 Q13 -45 16 -38 L12 -10 L20 -28 Q26 -30 26 -22 L18 8 Q14 24 -18 20 Z" fill={c} />
          </g>
        );
      })}
      <text x={300} y={448} fontFamily={FONTE_T} fontSize={34} textAnchor="middle" fill="#ffffff" opacity={0.85} transform="rotate(-2 300 448)">TURMA DA ALEGRIA</text>
      <DesenhoCrianca x={1300} y={300} tipo="flor" s={0.6} rot={6} />
      <DesenhoCrianca x={1520} y={260} tipo="sol" s={0.55} rot={-4} />
      {/* banco do fundo (lugar de quem ficou de fora) */}
      <g>
        <ellipse cx={1610} cy={CHAO + 6} rx={190} ry={16} fill={ESC.sombraLonga} />
        {[1480, 1740].map((bx) => <rect key={bx} x={bx - 10} y={CHAO - 70} width={20} height={74} fill="#3a3f47" stroke={TINTA} strokeWidth={4} />)}
        {F('M1440 568 L1780 556 L1784 580 L1444 592 Z', '#4fb35a', {dx: 8, sw: 5, rim: 1740})}
        {F('M1446 520 L1776 508 L1778 530 L1448 542 Z', '#4fb35a', {dx: 8, sw: 5, rim: 1740})}
      </g>
      <Bebedouro x={1100} y={CHAO + 10} s={0.75} frame={frame} />
      {/* chão do recreio */}
      <path d={`M-20 ${CHAO + 20} L${quina} ${CHAO} L1940 ${CHAO + 90} L1940 1090 L-20 1090 Z`} fill={ESC.piso} stroke={TINTA} strokeWidth={6} />
      {Array.from({length: 7}, (_, i) => <path key={i} d={`M${quina + (i - 3) * 60} ${CHAO} L${quina + (i - 3) * 420} 1090`} stroke={ESC.pisoSombra} strokeWidth={3} opacity={0.5} />)}
      {[720, 820, 950].map((yy) => <path key={yy} d={`M-20 ${yy} L1940 ${yy + 20}`} stroke={ESC.pisoSombra} strokeWidth={3} opacity={0.45} />)}
      {/* círculo de giz com o triângulo da búlica */}
      <g>
        <ellipse cx={960} cy={820} rx={380} ry={110} fill="none" stroke={ESC.giz} strokeWidth={8} strokeDasharray="160 18 60 14" opacity={0.9} />
        <path d="M900 780 L1040 800 L940 860 Z" fill="none" stroke={ESC.giz} strokeWidth={6} opacity={0.8} />
        <ellipse cx={1180} cy={790} rx={18} ry={7} fill="#6e4a2a" stroke={TINTA} strokeWidth={3} />
        <ellipse cx={760} cy={850} rx={18} ry={7} fill="#6e4a2a" stroke={TINTA} strokeWidth={3} />
        {[[880, 800], [1010, 840], [1110, 812], [820, 836], [990, 790]].map(([bx, by], i) => (
          <BolinhaGude key={i} x={bx + Math.sin(frame / 30 + i) * 2} y={by} r={13} cor={CORES_GUDE[i]} giro={frame * 2 + i * 50} />
        ))}
      </g>
      <Amarelinha x={1700} y={1060} s={0.5} sy={0.38} apagada={0.4} />
      <Rachadura x={200} y={760} s={1.4} />
      <Rachadura x={1300} y={990} s={1.3} rot={160} />
      <Mato x={quina - 4} y={CHAO + 4} frame={frame} />
      <Mato x={40} y={CHAO + 30} frame={frame} s={1.1} />
      <Pombo x={1280} y={CHAO + 40} frame={frame} s={0.9} />
      {/* luz da tarde batendo na parede da direita */}
      <path d={`M${quina} 186 L1940 70 L1940 400 L${quina} 420 Z`} fill="#ffb86a" opacity={0.18} />
    </svg>
  );
};

export const FrenteGude: React.FC<PropsGude> = ({frame, bolinhas = [10, 10], cores = ['#ec4899', '#10b981'], maos = false, lado = 'esq', escondidas = 0, revelar = false, palpite = null, aposta, peleMao = '#e8b48a', mangaMao = '#ec4899', semPlacas = false}) => {
  const r = 20;
  const contador = (i: 0 | 1) => {
    const n = clamp(Math.round(bolinhas[i]), 0, 20);
    const cx = i === 0 ? 170 : 1750;
    const base = 905;
    const pts = monte(n, cx, base - 34, r);
    return (
      <g key={i}>
        {/* saquinho de pano aberto */}
        <path d={`M${cx - 150} ${base} Q${cx - 160} ${base - 60} ${cx - 120} ${base - 70} L${cx + 120} ${base - 70} Q${cx + 160} ${base - 60} ${cx + 150} ${base} Z`} fill="#c9a46a" stroke={TINTA} strokeWidth={6} />
        <path d={`M${cx - 130} ${base - 40} Q${cx} ${base - 20} ${cx + 130} ${base - 40}`} stroke="#8a6a3a" strokeWidth={4} fill="none" strokeDasharray="12 8" />
        {pts.map((p) => <BolinhaGude key={p.i} x={p.x} y={p.y + Math.sin(frame / 18 + p.i) * 0.8} r={r} cor={CORES_GUDE[p.i % CORES_GUDE.length]} />)}
        {/* placa do contador */}
        {semPlacas ? null : <g transform={`translate(${cx} ${base - 300}) rotate(${i === 0 ? -4 : 4})`}>
          <circle r={74} fill={cores[i]} stroke={TINTA} strokeWidth={7} />
          <circle r={60} fill="none" stroke="#ffffff" strokeWidth={4} opacity={0.55} />
          <text y={34} fontFamily={FONTE_T} fontSize={96} textAnchor="middle" fill="#ffffff" stroke={TINTA} strokeWidth={10} strokeLinejoin="round">{n}</text>
          <text y={34} fontFamily={FONTE_T} fontSize={96} textAnchor="middle" fill="#ffffff">{n}</text>
          <text y={-46} fontFamily={FONTE} fontWeight={800} fontSize={17} textAnchor="middle" fill="#ffffff" letterSpacing={2}>BOLINHAS</text>
        </g>}
      </g>
    );
  };
  // close da mão no meio
  const s = lado === 'esq' ? 1 : -1;
  const abre = revelar ? 1 : 0;
  const nEsc = clamp(Math.round(escondidas), 0, 20);
  const maoEl = maos ? (
    <g transform={`translate(960 ${860 + Math.sin(frame / 9) * 4}) scale(${s} 1)`}>
      <ellipse cx={0} cy={150} rx={260} ry={40} fill="rgba(40,10,30,0.35)" />
      {/* braço vindo do lado de quem esconde */}
      <path d="M-1100 380 L-150 -10 L-130 120 L-1000 560 Z" fill={mangaMao} stroke={TINTA} strokeWidth={8} strokeLinejoin="round" />
      <path d="M-330 64 L-290 180" stroke={TINTA} strokeWidth={6} opacity={0.35} />
      <path d="M-170 -4 L-40 -20 L-30 110 L-150 118 Z" fill={peleMao} stroke={TINTA} strokeWidth={8} strokeLinejoin="round" />
      {abre ? (
        <g>
          {/* palma aberta virada para cima */}
          <path d="M-60 -40 Q120 -90 190 -20 Q220 40 170 90 Q60 140 -50 110 Z" fill={peleMao} stroke={TINTA} strokeWidth={8} strokeLinejoin="round" />
          {[[-10, -60], [50, -78], [110, -74], [160, -50]].map(([fx, fy], i) => (
            <g key={i}>
              <path d={`M${fx} ${fy + 20} L${fx + 6} ${fy - 50}`} stroke={TINTA} strokeWidth={46} strokeLinecap="round" />
              <path d={`M${fx} ${fy + 20} L${fx + 6} ${fy - 50}`} stroke={peleMao} strokeWidth={32} strokeLinecap="round" />
            </g>
          ))}
          <ellipse cx={70} cy={30} rx={110} ry={56} fill="#000000" opacity={0.1} />
          {monte(nEsc, 70, 70, 19).map((p) => <BolinhaGude key={p.i} x={p.x} y={p.y} r={19} cor={CORES_GUDE[p.i % CORES_GUDE.length]} />)}
          <g data-chk="mao" transform={`scale(${s} 1)`}>
            <text x={70 * s} y={-150} fontFamily={FONTE_T} fontSize={120} textAnchor="middle" fill="#ffffff" stroke={TINTA} strokeWidth={14} strokeLinejoin="round">{nEsc}</text>
            <text x={70 * s} y={-150} fontFamily={FONTE_T} fontSize={120} textAnchor="middle" fill="#ffe27a">{nEsc}</text>
            <text x={70 * s} y={-96} fontFamily={FONTE_T} fontSize={48} textAnchor="middle" fill="#ffffff" stroke={TINTA} strokeWidth={8} strokeLinejoin="round">{nEsc % 2 === 0 ? 'PAR' : 'ÍMPAR'}</text>
            <text x={70 * s} y={-96} fontFamily={FONTE_T} fontSize={48} textAnchor="middle" fill="#ffffff">{nEsc % 2 === 0 ? 'PAR' : 'ÍMPAR'}</text>
          </g>
        </g>
      ) : (
        <g transform={`translate(0 ${Math.abs(Math.sin(frame / 3)) * -4})`}>
          {/* punho fechado */}
          <path d="M-60 -70 Q80 -110 170 -60 Q220 10 180 100 Q80 150 -50 120 Q-90 20 -60 -70 Z" fill={peleMao} stroke={TINTA} strokeWidth={8} strokeLinejoin="round" />
          {[-40, 6, 52, 98].map((fy, i) => (
            <path key={i} d={`M120 ${fy - 30} Q190 ${fy - 26} 190 ${fy + 2} Q186 ${fy + 22} 120 ${fy + 14}`} fill={peleMao} stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
          ))}
          <path d="M-20 -60 Q60 -50 100 -10 Q110 20 70 26" stroke={TINTA} strokeWidth={7} fill="none" strokeLinecap="round" />
          <path d="M100 -90 Q170 -80 190 -30" stroke="#ff9a3c" strokeWidth={8} fill="none" opacity={0.6} strokeLinecap="round" />
          {/* bolinhas tilintando lá dentro */}
          <g transform={`scale(${s} 1)`}>
            <circle cx={60 * s} cy={-170} r={60} fill="#fff4d6" stroke={TINTA} strokeWidth={7} />
            <path d={`M${40 * s} ${-120} L${70 * s} ${-100} L${70 * s} ${-118}`} fill="#fff4d6" stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
            <text x={60 * s} y={-140} fontFamily={FONTE_T} fontSize={90} textAnchor="middle" fill="#7a1f1f">?</text>
          </g>
          {[0, 1, 2].map((i) => (
            <path key={i} d={`M${200 + i * 10} ${-40 + i * 30} l${20 + Math.sin(frame / 2 + i) * 6} -6`} stroke={TINTA} strokeWidth={5} strokeLinecap="round" />
          ))}
        </g>
      )}
    </g>
  ) : null;
  const placaPalpite = palpite && !semPlacas ? (
    <g transform={`translate(960 ${150 + Math.sin(frame / 10) * 4}) rotate(${Math.sin(frame / 14) * 2})`}>
      <rect x={-220} y={-70} width={440} height={aposta !== undefined ? 150 : 110} rx={16} fill="#2f4f3f" stroke={TINTA} strokeWidth={8} />
      <rect x={-206} y={-56} width={412} height={aposta !== undefined ? 122 : 82} rx={10} fill="none" stroke="#e8d7a8" strokeWidth={3} strokeDasharray="12 6" />
      <text y={8} fontFamily={FONTE_T} fontSize={70} textAnchor="middle" fill="#fff6e0">{palpite === 'par' ? 'PAR?' : 'ÍMPAR?'}</text>
      {aposta !== undefined && <text y={64} fontFamily={FONTE_T} fontSize={40} textAnchor="middle" fill="#ffc93c">APOSTA: {aposta} {aposta === 1 ? 'BOLINHA' : 'BOLINHAS'}</text>}
    </g>
  ) : null;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <RaiosSol frame={frame} x={1950} y={120} op={0.6} />
      <Folhas frame={frame} n={6} y0={500} y1={1000} semente={4} />
      {contador(0)}
      {contador(1)}
      {maoEl}
      {placaPalpite}
      <Vinheta forca={0.5} />
    </svg>
  );
};
