// O teatro de papel: o CENÁRIO DO FUNDO desenha a palavra secreta (as IAs não olham para trás: só o público vê).
import React from 'react';
import {CREME, elip, escurece, H, Papel, poli, rnd, W} from './papel';

type C = {t: number};
const onda = (y: number, amp: number, passo: number, fase: number, base = 700) => {
  let d = `M-80 ${base}L-80 ${y}`;
  for (let x = -80; x <= W + 80; x += passo) d += `Q${x + passo / 2} ${y - amp * (1 + Math.sin(fase + x) * 0.25)} ${x + passo} ${y}`;
  return d + `L${W + 80} ${base}z`;
};
const G: React.FC<{x: number; y: number; r?: number; s?: number; children: React.ReactNode}> = ({x, y, r = 0, s = 1, children}) => (
  <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}>{children}</g>
);

const Brigadeiro: React.FC<C> = ({t}) => (
  <g>
    {[[250, 330, 1.5], [960, 250, 1.95], [1670, 330, 1.5], [600, 520, 0.95], [1320, 520, 0.95]].map(([x, y, s], k) => (
      <G key={k} x={x} y={y + Math.sin(t / 30 + k) * 5} s={s} r={Math.sin(t / 40 + k * 2) * 2}>
        <Papel d={(() => { let d = ''; for (let i = 0; i <= 28; i++) { const a = (i / 28) * Math.PI; const r = i % 2 ? 1.1 : 0.94; d += `${i ? 'L' : 'M'}${(Math.cos(a) * 128 * r).toFixed(1)} ${(26 + Math.sin(a) * 84 * r).toFixed(1)}`; } return d + 'z'; })()} cor="#f4c9d8" />
        <Papel d={elip(0, -12, 106, 98)} cor="#6b3a22" />
        {Array.from({length: 26}, (_, i) => { const a = i * 2.4; const r = 14 + (i / 26) * 80; return <rect key={i} x={-9} y={-3} width={18} height={6} rx={3} fill={i % 4 === 0 ? '#c98a5a' : '#3c1c0e'} transform={`translate(${Math.cos(a) * r} ${-12 + Math.sin(a) * r * 0.9}) rotate(${i * 67})`} />; })}
      </G>
    ))}
  </g>
);

const Capivara: React.FC<C> = ({t}) => (
  <g>
    <Papel d={onda(430, 60, 260, 1)} cor="#4f8a3f" /><Papel d={onda(520, 18, 160, t / 30)} cor="#3f8fc0" />
    {[[430, 420, 1.55, 1], [1440, 410, 1.75, -1], [960, 330, 0.95, 1]].map(([x, y, s, l], k) => (
      <g key={k} transform={`translate(${x} ${y + Math.sin(t / 34 + k) * 4}) scale(${s * l} ${s})`}>
        <Papel d="M-150 70Q-168 -46 -40 -58Q10 -64 40 -44Q54 -96 118 -92Q178 -86 180 -40Q180 0 140 6Q112 12 100 14Q104 60 84 84H52V50H-84V84H-116V60z" cor="#a5713f" />
        <Papel d="M56 -88q-10 -28 12 -30q16 2 12 28z" cor="#7e5228" borda={4} />
        <circle cx={104} cy={-56} r={7} fill="#2b2233" /><path d="M162 -58q14 6 14 18" stroke="#2b2233" strokeWidth={6} fill="none" strokeLinecap="round" />
        <g transform="translate(92 -104)"><Papel d={elip(0, 0, 19, 17)} cor="#f59a2e" borda={3} sombra={3} /><path d="M0 -16q8 -10 16 -6" stroke="#4f8a3f" strokeWidth={5} fill="none" /></g>
      </g>
    ))}
    {[120, 760, 1180, 1800].map((x, i) => <G key={i} x={x} y={600} r={Math.sin(t / 25 + i) * 3}><Papel d={poli([[-46, 0], [-60, -150], [-20, -30], [-6, -200], [14, -30], [52, -160], [44, 0]])} cor="#2f6a35" /></G>)}
  </g>
);

const Elevador: React.FC<C> = ({t}) => {
  const ab = 74 + Math.sin(t / 48) * 62;
  const andar = 1 + (Math.floor(t / 28) % 9);
  return (
    <g>
      {[330, 1590].map((x) => <g key={x}><Papel d={`M${x - 200} 90h400v600h-400z`} cor="#5d6a80" /><path d={`M${x} 110V700`} stroke="#39435a" strokeWidth={8} />{[-1, 1].map((l) => <path key={l} d={`M${x + l * 100} 300l-26 40h52z`} transform={l > 0 ? `rotate(180 ${x + 100} 320)` : ''} fill="#f6cf4f" />)}</g>)}
      <Papel d="M640 60h640v640h-640z" cor="#8a96ad" /><path d="M690 170h540v530h-540z" fill="#f7e3a8" />
      <path d="M720 440h480M720 440v26M1200 440v26" stroke="#c98f3a" strokeWidth={10} />
      <Papel d={`M690 170h${270 - ab}v530h${-(270 - ab)}z`} cor="#b7c2d6" /><Papel d={`M${960 + ab} 170h${270 - ab}v530h${-(270 - ab)}z`} cor="#b7c2d6" />
      <Papel d="M880 84h160v66h-160z" cor="#2b2233" borda={4} /><text x={960} y={134} textAnchor="middle" fontSize={52} fontFamily="Bangers" fill="#ff7a5c">{andar}</text>
    </g>
  );
};

const Dente = 'M-120 -90Q-130 -190 -50 -180Q0 -160 50 -180Q130 -190 120 -90Q112 -20 84 70Q66 130 44 70Q24 0 0 0Q-24 0 -44 70Q-66 130 -84 70Q-112 -20 -120 -90z';
const Dentista: React.FC<C> = ({t}) => (
  <g>
    <Papel d="M560 660V250Q560 90 960 90Q1360 90 1360 250V660z" cor="#c63d4d" />
    {Array.from({length: 7}, (_, i) => <Papel key={i} d={`M${610 + i * 101} 150q50 ${-22 + Math.abs(i - 3) * 8} 96 0v78q-48 34 -96 0z`} cor="#fffdf4" borda={3} sombra={4} bordaCor="#d9d2bb" />)}
    {[[270, 400, 1.55, 0], [1650, 400, 1.55, 1]].map(([x, y, s, k]) => <G key={k} x={x} y={y + Math.sin(t / 28 + k * 2) * 7} s={s} r={Math.sin(t / 36 + k) * 4}><Papel d={Dente} cor="#fffdf4" bordaCor="#bfe0ea" /><path d="M-62 -128q10 -20 34 -18" stroke="#bfe0ea" strokeWidth={12} strokeLinecap="round" fill="none" /></G>)}
    <G x={960} y={380} r={-28 + Math.sin(t / 9) * 7} s={1.5}><Papel d="M-170 -14H60V14H-170z" cor="#3f7fe0" borda={4} /><Papel d="M60 -16H140V16H60z" cor="#fff4df" borda={4} />{[0, 1, 2, 3, 4].map((i) => <rect key={i} x={66 + i * 15} y={-46} width={10} height={32} fill="#7fd0ff" />)}</G>
  </g>
);

const Zumbi: React.FC<C> = ({t}) => (
  <g>
    <Papel d={elip(1450, 220, 130, 130)} cor="#e9f0b8" /><path d={elip(1410, 190, 22, 22) + elip(1490, 260, 30, 30)} fill="#cfd993" />
    <Papel d={onda(500, 70, 420, 2)} cor="#33503a" />
    {[[300, 470, -6], [720, 440, 4], [1230, 450, -3], [1680, 480, 7]].map(([x, y, r], k) => <G key={k} x={x} y={y} r={r}><Papel d="M-70 110V-60Q-70 -130 0 -130Q70 -130 70 -60V110z" cor="#7d8794" /><path d="M0 -92v90M-34 -58h68" stroke="#4d5663" strokeWidth={13} strokeLinecap="round" /></G>)}
    {[[500, 1], [960, 1.5], [1460, 1.1]].map(([x, s], k) => {
      const m = Math.sin(t / 15 + k * 2);
      return (
        <G key={k} x={x} y={600 - 26 * m} s={s} r={m * 7}>
          <Papel d="M-26 120V-60H26V120z" cor="#5c7f52" /><Papel d="M-52 -56Q-66 -128 -46 -132Q-32 -134 -30 -90Q-30 -168 -12 -168Q4 -168 0 -94Q8 -178 24 -174Q38 -170 28 -92Q44 -146 58 -138Q70 -130 50 -56Q0 -30 -52 -56z" cor="#7fae6a" />
          <path d="M-20 10l40 12M-20 30l40 12" stroke="#c63d4d" strokeWidth={7} />
        </G>
      );
    })}
  </g>
);

const Feijoada: React.FC<C> = ({t}) => (
  <g>
    {[0, 1, 2].map((i) => <path key={i} d={`M${800 + i * 160} 170q-46 -46 0 -92t0 -92`} transform={`translate(${Math.sin(t / 20 + i * 2) * 12} ${Math.sin(t / 26 + i) * 8})`} stroke={CREME} strokeWidth={20} strokeLinecap="round" fill="none" opacity={0.5} />)}
    <Papel d="M430 330h110v80h-110zM1380 330h110v80h-110z" cor="#8f4a25" /><Papel d="M520 240H1400Q1420 640 1240 690H680Q500 640 520 240z" cor="#b4622f" />
    <Papel d={elip(960, 246, 452, 82)} cor="#8f4a25" /><path d={elip(960, 252, 412, 62)} fill="#2a1512" />
    {Array.from({length: 34}, (_, i) => <ellipse key={i} cx={960 + (rnd(i) - 0.5) * 730} cy={250 + (rnd(i + 50) - 0.5) * 78 + Math.sin(t / 16 + i) * 3} rx={19} ry={12} fill={i % 6 === 0 ? '#c9573f' : '#4b2620'} stroke="#160a08" strokeWidth={3} transform={`rotate(${rnd(i * 3) * 50 - 25} ${960 + (rnd(i) - 0.5) * 730} 250)`} />)}
    {[[230, 470], [1690, 470]].map(([x, y], k) => <G key={k} x={x} y={y} r={Math.sin(t / 32 + k) * 5} s={1.4}><Papel d={elip(0, 0, 100, 100)} cor="#f59a2e" /><path d={elip(0, 0, 82, 82)} fill="#ffc15c" />{[0, 1, 2, 3, 4, 5].map((i) => <path key={i} d="M0 0L0 -76" stroke="#fff1cf" strokeWidth={8} transform={`rotate(${i * 60})`} />)}</G>)}
  </g>
);

const Praia: React.FC<C> = ({t}) => (
  <g>
    <G x={1500} y={200} r={t / 9}>{Array.from({length: 12}, (_, i) => <path key={i} d="M-20 -128L0 -194L20 -128z" fill="#ffd45e" transform={`rotate(${i * 30})`} />)}<Papel d={elip(0, 0, 112, 112)} cor="#f6b23c" /></G>
    <Papel d={onda(380 + Math.sin(t / 30) * 6, 30, 200, 0)} cor="#2f8fc4" /><Papel d={onda(450 + Math.sin(t / 24 + 1) * 9, 34, 240, 1)} cor="#57b8dd" />
    <Papel d={onda(545, 26, 640, 2)} cor="#f1d08c" />
    <G x={330} y={600} r={Math.sin(t / 40) * 2}><Papel d="M-22 40Q10 -180 -34 -360L4 -370Q46 -180 26 40z" cor="#a06a36" />{[-150, -100, -40, 10, 60].map((a, i) => <path key={i} d="M0 0Q90 -76 210 -10Q100 -28 0 26z" transform={`translate(-14 -362) rotate(${a + Math.sin(t / 22 + i) * 4})`} fill="#3f9a4b" stroke={CREME} strokeWidth={5} strokeLinejoin="round" />)}</G>
    <G x={1080} y={560} r={-14}><Papel d="M-8 60V-250H8V60z" cor="#fff4df" borda={3} />{[0, 1, 2, 3].map((i) => <path key={i} d={`M${-220 + i * 110} -190Q${-150 + i * 80} -330 0 -340Q${-60 + i * 90} -320 ${-110 + i * 110} -190z`} fill={i % 2 ? '#fff4df' : '#e0483e'} stroke={CREME} strokeWidth={5} strokeLinejoin="round" />)}</G>
  </g>
);

const Bola: React.FC = () => (<g><Papel d={elip(0, 0, 96, 96)} cor="#ffffff" bordaCor="#d5d9e0" /><path d={poli([[0, -36], [34, -11], [21, 29], [-21, 29], [-34, -11]])} fill="#2b2233" />{[0, 1, 2, 3, 4].map((i) => <path key={i} d="M0 -36V-66M-24 -84L0 -66L24 -84" stroke="#2b2233" strokeWidth={7} fill="none" transform={`rotate(${i * 72})`} />)}</g>);
const Futebol: React.FC<C> = ({t}) => (
  <g>
    <Papel d="M-40 470H1960V720H-40z" cor="#3f9a4b" />{[0, 1, 2, 3, 4, 5].map((i) => <path key={i} d={`M${i * 340 - 40} 474h170v240h-170z`} fill="#358641" />)}
    {Array.from({length: 23}, (_, i) => <path key={i} d={`M${410 + i * 50} 130V560`} stroke="#dfe7f2" strokeWidth={3} opacity={0.55} />)}{Array.from({length: 9}, (_, i) => <path key={i} d={`M400 ${150 + i * 50}H1520`} stroke="#dfe7f2" strokeWidth={3} opacity={0.55} />)}
    <Papel d="M380 110H1540V580H1512V138H408V580H380z" cor="#fffdf4" bordaCor="#c5ccd8" />
    <G x={960 + Math.sin(t / 34) * 330} y={300 - Math.abs(Math.cos(t / 34)) * 60} r={t * 3} s={1.15}><Bola /></G>
    {[190, 1730].map((x, k) => <G key={x} x={x} y={560} r={Math.sin(t / 18 + k) * 5}><Papel d="M-6 0V-330H6V0z" cor="#fff4df" borda={3} /><Papel d={k ? 'M6 -330L-130 -286L6 -240z' : 'M-6 -330L130 -286L-6 -240z'} cor="#f6cf4f" /></G>)}
  </g>
);

const Corpo: React.FC<{eletrica?: boolean}> = ({eletrica}) => (
  <g>
    <Papel d={eletrica ? 'M-20 -40Q-110 -90 -130 -10Q-116 40 -132 100Q-120 210 0 176Q120 210 132 100Q116 40 142 -40Q80 -70 40 -10Q10 0 -20 -40z' : 'M0 -90Q-96 -92 -92 -10Q-88 26 -108 60Q-150 190 0 194Q150 190 108 60Q88 26 92 -10Q96 -92 0 -90z'} cor={eletrica ? '#e0483e' : '#c98540'} />
    <Papel d="M-17 -340H17V-20H-17z" cor="#5a3418" borda={4} /><Papel d="M-30 -416H30L22 -336H-22z" cor="#5a3418" borda={4} />
    {eletrica ? <path d="M-54 40h108v24h-108zM-54 90h108v24h-108z" fill="#2b2233" /> : <><circle cx={0} cy={36} r={42} fill="#3a1f0e" stroke="#f6cf4f" strokeWidth={6} /><path d="M-46 124h92v16h-92z" fill="#3a1f0e" /></>}
    {[-9, -3, 3, 9].map((x) => <path key={x} d={`M${x} -400V128`} stroke="#fff4df" strokeWidth={2.2} />)}
  </g>
);
const Violao: React.FC<C> = ({t}) => (
  <g>
    {[[330, 420, -16, 1.15, 0], [960, 420, 6, 1.2, 0], [1590, 420, 16, 1.15, 0]].map(([x, y, r, s], k) => <G key={k} x={x} y={y} r={r + Math.sin(t / 30 + k) * 3} s={s}><Corpo /></G>)}
    {Array.from({length: 7}, (_, i) => { const k = ((t + i * 31) % 160) / 160; return <G key={i} x={160 + i * 270} y={420 - k * 330} r={Math.sin(t / 14 + i) * 14}><g opacity={1 - k}><Papel d={elip(-14, 26, 20, 15)} cor="#f6cf4f" borda={3} /><path d="M4 24V-46q30 8 28 40" stroke="#f6cf4f" strokeWidth={9} fill="none" strokeLinecap="round" /></g></G>; })}
  </g>
);
const Cafe: React.FC<C> = ({t}) => (
  <g>
    {[[330, 440, 1.1], [960, 390, 1.6], [1590, 440, 1.1]].map(([x, y, s], k) => (
      <G key={k} x={x} y={y} s={s}>
        {[0, 1].map((i) => <path key={i} d={`M${-34 + i * 68} -110q-30 -34 0 -66t0 -66`} transform={`translate(${Math.sin(t / 18 + i + k) * 8} 0)`} stroke={CREME} strokeWidth={14} strokeLinecap="round" fill="none" opacity={0.5} />)}
        <Papel d="M118 -50q80 -8 74 54q-8 62 -92 60l6 -30q48 0 52 -34q2 -28 -44 -22z" cor="#fff4df" bordaCor="#d9c3a0" /><Papel d="M-130 -82H130Q126 92 60 130H-60Q-126 92 -130 -82z" cor="#fffdf4" bordaCor="#d9c3a0" />
        <path d={elip(0, -80, 118, 22)} fill="#4a2615" /><Papel d={elip(0, 146, 178, 20)} cor="#fffdf4" bordaCor="#d9c3a0" />
        <path d={elip(0, 24, 34, 44)} fill="#7a4524" /><path d="M-6 -16q22 40 6 80" stroke="#fffdf4" strokeWidth={7} fill="none" />
      </G>
    ))}
    {Array.from({length: 12}, (_, i) => <G key={i} x={70 + i * 164} y={120 + (i % 3) * 60} r={i * 40 + t * 0.4} s={0.8}><Papel d={elip(0, 0, 25, 35)} cor="#7a4524" borda={4} /><path d="M-4 -32q14 30 4 64" stroke="#3c1c0e" strokeWidth={6} fill="none" /></G>)}
  </g>
);
// a verdade da final: atrás das IAs não tem nada, só a parede do teatro
const Vazio: React.FC<C> = ({t}) => (
  <g>
    {Array.from({length: 7}, (_, l) => Array.from({length: 15}, (_, c) => <rect key={`${l}-${c}`} x={-70 + c * 140 + (l % 2) * 70} y={40 + l * 92} width={132} height={84} rx={6} fill={rnd(l * 20 + c) > 0.6 ? '#4a3a52' : '#54425d'} />))}
    <G x={960} y={250} r={Math.sin(t / 42) * 5}><path d="M0 -250V0" stroke="#2b2233" strokeWidth={5} /><Papel d="M-30 0H30L20 34H-20z" cor="#8a96ad" borda={4} /><circle cy={52} r={24} fill="#ffe9a8" opacity={0.75 + rnd(Math.floor(t / 3)) * 0.25} /></G>
    <G x={420} y={530} r={-14}><Papel d="M-120 -10H120V14H-120z" cor="#a06a36" borda={4} /></G>
    <path d="M1610 330q36 60 -8 128M1660 60l-70 60M1640 80l-50 90" stroke="#2f2338" strokeWidth={5} fill="none" />
  </g>
);

// a palavra que não existia: elas mesmas inventaram o churrasco
const Espeto: React.FC<{t: number; f: number}> = ({t, f}) => (
  <g transform={`rotate(${Math.sin(t / 30 + f) * 1.5})`}>
    <Papel d="M-430 -7H430V7H-430z" cor="#b7c2d6" borda={3} /><Papel d="M-560 -20H-430V20H-560z" cor="#7a4a2b" borda={4} />
    {[-300, -120, 60, 240].map((x, i) => <g key={x}><Papel d={`M${x - 74} -46Q${x} -72 ${x + 74} -46Q${x + 92} 0 ${x + 74} 48Q${x} 70 ${x - 74} 48Q${x - 92} 0 ${x - 74} -46z`} cor={i % 2 ? '#8f3b24' : '#a8492b'} borda={5} /><path d={`M${x - 60} -40Q${x} -62 ${x + 60} -40`} stroke="#f4d9a0" strokeWidth={14} fill="none" strokeLinecap="round" /><path d={`M${x - 40} -6l24 34M${x} -10l24 34`} stroke="#5a2212" strokeWidth={7} strokeLinecap="round" /></g>)}
  </g>
);
const Churrasco: React.FC<C> = ({t}) => (
  <g>
    {[0, 1, 2, 3].map((i) => { const k = ((t + i * 45) % 180) / 180; return <path key={i} d="M0 0q-60 -50 0 -110t0 -110" transform={`translate(${560 + i * 270 + Math.sin(t / 20 + i) * 16} ${330 - k * 190})`} stroke={CREME} strokeWidth={26} strokeLinecap="round" fill="none" opacity={0.42 * (1 - k)} />; })}
    <Papel d="M330 470H1590L1530 760H390z" cor="#4d5663" />
    {Array.from({length: 13}, (_, i) => { const h = 110 + Math.sin(t / 5 + i * 1.7) * 34; const x = 390 + i * 95; return <g key={i}><path d={`M${x - 46} 500Q${x - 52} ${500 - h * 0.6} ${x} ${500 - h}Q${x + 52} ${500 - h * 0.6} ${x + 46} 500z`} fill="#f2762e" stroke={CREME} strokeWidth={5} /><path d={`M${x - 24} 500Q${x - 26} ${500 - h * 0.35} ${x} ${500 - h * 0.6}Q${x + 26} ${500 - h * 0.35} ${x + 24} 500z`} fill="#ffd45e" /></g>; })}
    <Papel d="M310 486H1610V524H310z" cor="#2b2233" />
    <G x={1010} y={190} s={1.05} r={-2}><Espeto t={t} f={0} /></G><G x={930} y={330} s={1.05} r={2}><Espeto t={t} f={2} /></G>
  </g>
);

export const CENARIOS: Record<string, {C: React.FC<C>; ceu: string; ceu2: string}> = {
  BRIGADEIRO: {C: Brigadeiro, ceu: '#7a3b63', ceu2: '#a8527c'}, CAPIVARA: {C: Capivara, ceu: '#2f7a86', ceu2: '#54a9a0'}, ELEVADOR: {C: Elevador, ceu: '#36405c', ceu2: '#4a5678'},
  DENTISTA: {C: Dentista, ceu: '#2f7f95', ceu2: '#58abbb'}, ZUMBI: {C: Zumbi, ceu: '#29234f', ceu2: '#4c3b75'}, FEIJOADA: {C: Feijoada, ceu: '#8a4a2a', ceu2: '#b8733c'},
  PRAIA: {C: Praia, ceu: '#3b86c6', ceu2: '#7cc0e4'}, FUTEBOL: {C: Futebol, ceu: '#28508f', ceu2: '#4b82c4'}, 'VIOLÃO': {C: Violao, ceu: '#5b2f68', ceu2: '#86508f'},
  'CAFÉ': {C: Cafe, ceu: '#5f3a3a', ceu2: '#8b5a4c'}, CHURRASCO: {C: Churrasco, ceu: '#7c2f2a', ceu2: '#b9543a'}, VAZIO: {C: Vazio, ceu: '#3a2c44', ceu2: '#3a2c44'},
};

// cortina: abre 0 (fechada) .. 1 (aberta)
export const Cortina: React.FC<{t: number; abre: number; cor?: string; y?: number}> = ({t, abre, cor = '#a3243a', y: yb = 760}) => {
  const larg = 1010 - abre * 955;
  const lado = (l: number) => (
    <g key={l} transform={l > 0 ? `translate(${W} 0) scale(-1 1)` : ''}>
      {Array.from({length: 7}, (_, i) => {
        const w = larg / 7;
        const x = i * w;
        const b = Math.sin(t / 26 + i * 0.9 + l) * 7;
        return <path key={i} d={`M${x} -20H${x + w + 2}Q${x + w + b} 420 ${x + w + b * 1.4} ${yb}Q${x + w / 2 + b} ${yb + 30} ${x + b * 1.4} ${yb}Q${x + b} 420 ${x} -20z`} fill={i % 2 ? cor : escurece(cor, 0.24)} stroke={i === 6 ? CREME : 'none'} strokeWidth={i === 6 ? 6 : 0} />;
      })}
    </g>
  );
  return <g>{[-1, 1].map(lado)}</g>;
};
export const Sanefa: React.FC<{cor?: string}> = ({cor = '#a3243a'}) => (
  <g>
    <Papel d={`M-20 -20H1940V38${Array.from({length: 14}, () => 'q-70 74 -140 0').join('')}z`} cor={escurece(cor, 0.12)} />
    {Array.from({length: 15}, (_, i) => <circle key={i} cx={1940 - i * 140} cy={46} r={9} fill="#f6cf4f" />)}
  </g>
);

export const Mesa: React.FC<{y?: number; cor?: string}> = ({y = 640, cor = '#7a4a2b'}) => (
  <g>
    <Papel d={`M-40 ${y}H1960V${y + 46}H-40z`} cor={escurece(cor, -0.16)} />
    <path d={`M-40 ${y + 46}H1960V${H + 60}H-40z`} fill={cor} />
    {Array.from({length: 9}, (_, i) => <path key={i} d={`M${i * 240 - 20} ${y + 50}q14 200 -6 460`} stroke={escurece(cor, 0.2)} strokeWidth={5} fill="none" />)}
    <path d={`M-40 ${y + 46}H1960v18H-40z`} fill="#120a1c" opacity={0.25} />
  </g>
);

export const Fundo: React.FC<{cenario: string; t: number; escuro?: number}> = ({cenario, t, escuro = 0}) => {
  const c = CENARIOS[cenario] ?? CENARIOS.VAZIO;
  return (
    <g>
      <rect x={-60} y={-60} width={W + 120} height={H} fill={c.ceu} />
      <path d={`M960 -60L-200 760H2120z`} fill={c.ceu2} opacity={0.7} />
      <c.C t={t} />
      <path d="M-80 698H2000V1200H-80z" fill="#5a3626" /><path d="M-80 698H2000V722H-80z" fill="#8a5a3c" />
      {Array.from({length: 11}, (_, i) => <path key={i} d={`M${960 + (i - 5) * 200} 722L${960 + (i - 5) * 330} 1200`} stroke="#432618" strokeWidth={6} />)}
      {escuro > 0 && <rect x={-60} y={-60} width={W + 120} height={H + 120} fill="#150d22" opacity={escuro} />}
    </g>
  );
};

export const TesteCenarios: React.FC = () => (
  <svg viewBox="0 0 1920 1080" width={1920} height={1080}>
    {Object.keys(CENARIOS).map((k, i) => (
      <svg key={k} x={(i % 4) * 480} y={Math.floor(i / 4) * 360} width={476} height={268} viewBox="0 0 1920 1080"><Fundo cenario={k} t={40} /><Cortina t={3} abre={1} /><Mesa /><Sanefa /></svg>
    ))}
  </svg>
);
