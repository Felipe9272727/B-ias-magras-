// As 8 IAs como bonecos de papel. Origem (0,0) no centro da base (linha da mesa); o boneco sobe até ~-400.
import React from 'react';
import {CREME, elip, escurece, Papel, poli, TINTA} from './papel';

export type Estado = 'normal' | 'falando' | 'pensando' | 'susto' | 'rindo' | 'bravo' | 'desconfiado' | 'triste' | 'suando';
export const ELENCO: Record<string, {nome: string; cor: string}> = {
  haiku: {nome: 'HAIKU', cor: '#f08a3c'},
  sonnet: {nome: 'SONNET', cor: '#9b6bd6'},
  qwen: {nome: 'QWEN', cor: '#2fb5a8'},
  luna: {nome: 'LUNA', cor: '#f0c23a'},
  mimo: {nome: 'MIMO', cor: '#f07ba8'},
  glm: {nome: 'GLM', cor: '#5fae4b'},
  deepseek: {nome: 'DEEPSEEK', cor: '#3f7fe0'},
  minimax: {nome: 'MINIMAX', cor: '#e0483e'},
};
export const IDS = Object.keys(ELENCO);

type RostoP = {t: number; s: number; estado: Estado; olhar: number; dx?: number; boca?: 'normal' | 'bico'; sep?: number; tinta?: string; bicoCor?: string; yBoca?: number};
const Rosto: React.FC<RostoP> = ({t, s, estado, olhar, dx = 0, boca = 'normal', sep = 34, tinta = TINTA, bicoCor = '#f6b23c', yBoca = 42}) => {
  const ciclo = (t + s * 37) % 118;
  const pisca = ciclo < 6 && estado !== 'susto' ? 0.12 : 1;
  const abre = estado === 'susto' ? 1.22 : estado === 'desconfiado' ? 0.62 : estado === 'bravo' ? 0.86 : estado === 'suando' ? 1.1 : 1;
  const ox = estado === 'pensando' ? 7 : estado === 'suando' ? Math.sin(t / 9) * 9 : olhar * 8;
  const oy = estado === 'pensando' ? -9 : estado === 'triste' ? 6 : 0;
  const pr = estado === 'susto' ? 6.5 : 11;
  const fala = estado === 'falando' ? Math.abs(Math.sin(t * 0.52 + s) * 0.65 + Math.sin(t * 0.31 + s * 2) * 0.35) : 0;
  const olho = (l: number) =>
    estado === 'rindo' ? (
      <path key={l} d={`M${l * sep - 19} 4q19 -26 38 0`} fill="none" stroke={tinta} strokeWidth={8} strokeLinecap="round" />
    ) : (
      <g key={l} transform={`translate(${l * sep} 0) scale(1 ${pisca * abre})`}>
        <ellipse rx={22} ry={27} fill="#fff" stroke={tinta} strokeWidth={5} />
        <circle cx={ox} cy={oy} r={pr} fill={tinta} />
        <circle cx={ox - 4} cy={oy - 5} r={3.4} fill="#fff" />
      </g>
    );
  const sob = (l: number) => {
    const a = estado === 'bravo' ? 17 * l : estado === 'triste' || estado === 'suando' ? -15 * l : estado === 'desconfiado' ? (l > 0 ? -10 : 14) : estado === 'pensando' ? (l > 0 ? -12 : 4) : -4 * l;
    const y = estado === 'susto' ? -48 : estado === 'bravo' ? -31 : estado === 'desconfiado' && l > 0 ? -43 : -39;
    return <rect key={l} x={-18} y={-4.5} width={36} height={9} rx={4.5} fill={tinta} transform={`translate(${l * sep} ${y}) rotate(${a})`} />;
  };
  let b: React.ReactNode;
  if (boca === 'bico') {
    const ab = estado === 'falando' ? 4 + fala * 20 : estado === 'susto' ? 20 : estado === 'rindo' ? 18 : 3;
    b = (
      <g transform={`translate(0 ${yBoca - 16})`}>
        <path d={`M-17 ${ab * 0.4}L0 ${24 + ab}L17 ${ab * 0.4}z`} fill={escurece(bicoCor, 0.22)} stroke={tinta} strokeWidth={4} strokeLinejoin="round" />
        <path d="M-21 0L0 24L21 0Q0 -13 -21 0z" fill={bicoCor} stroke={tinta} strokeWidth={4} strokeLinejoin="round" />
      </g>
    );
  } else if (estado === 'falando') b = <ellipse cy={yBoca} rx={15 + (1 - fala) * 5} ry={4 + fala * 15} fill="#6b1f2e" stroke={tinta} strokeWidth={5} />;
  else if (estado === 'susto') b = <ellipse cy={yBoca + 4} rx={12} ry={16} fill="#6b1f2e" stroke={tinta} strokeWidth={5} />;
  else if (estado === 'rindo') b = <path d={`M-26 ${yBoca - 8}q26 6 52 0q-4 32 -26 32q-22 0 -26 -32z`} fill="#6b1f2e" stroke={tinta} strokeWidth={5} strokeLinejoin="round" />;
  else {
    const d = {
      normal: `M-17 ${yBoca - 2}q17 14 34 0`, pensando: `M-4 ${yBoca + 3}q9 -7 20 0`, bravo: `M-19 ${yBoca + 9}q19 -17 38 0`, desconfiado: `M-17 ${yBoca + 5}l34 -6`,
      triste: `M-17 ${yBoca + 11}q17 -17 34 0`, suando: `M-22 ${yBoca + 2}q7 -9 14 0t14 0t14 0`,
    }[estado as 'normal'];
    b = <path d={d} fill="none" stroke={tinta} strokeWidth={6.5} strokeLinecap="round" strokeLinejoin="round" />;
  }
  const gota = (x: number, f: number) => {
    const k = ((t + f) % 46) / 46;
    return <path key={x} d="M0 -11q9 12 0 18q-9 -6 0 -18z" transform={`translate(${x} ${-34 + k * 74}) scale(1.25)`} fill="#7fd0ff" stroke={tinta} strokeWidth={2.5} opacity={k > 0.85 ? 0 : 1} />;
  };
  return (
    <g transform={`translate(${dx} 0)`}>
      {[-1, 1].map(olho)}
      {[-1, 1].map(sob)}
      {b}
      {estado === 'suando' && [gota(-sep - 38, 0), gota(sep + 38, 23)]}
      {estado === 'triste' && gota(sep + 4, 10)}
    </g>
  );
};

const Dobra: React.FC<{d: string; op?: number}> = ({d, op = 0.14}) => <path d={d} fill="#1a0f26" opacity={op} />;
const Luz: React.FC<{d: string; op?: number}> = ({d, op = 0.2}) => <path d={d} fill="#fff" opacity={op} />;

type P = {t: number; estado: Estado; olhar: number};
const HY = -238; // centro do rosto

const Haiku: React.FC<P> = (p) => {
  const asa = Math.sin(p.t / 13) * 5 + (p.estado === 'falando' || p.estado === 'susto' ? Math.sin(p.t / 3.2) * 7 : 0);
  return (
    <g>
      <g transform={`rotate(${-asa} -60 -120)`}><Papel d={poli([[-40, -150], [-178, -196], [-120, -96], [-52, -66]])} cor="#d96f25" /><Dobra d={poli([[-40, -150], [-178, -196], [-88, -118]])} /></g>
      <g transform={`rotate(${asa} 60 -120)`}><Papel d={poli([[40, -150], [178, -196], [120, -96], [52, -66]])} cor="#d96f25" /><Dobra d={poli([[40, -150], [178, -196], [88, -118]])} /></g>
      <Papel d={poli([[-72, -170], [72, -170], [94, 10], [0, 34], [-94, 10]])} cor="#f08a3c" />
      <Dobra d={poli([[0, -170], [72, -170], [94, 10], [0, 34]])} />
      <Papel d={poli([[-26, -322], [0, -404], [34, -326]])} cor="#ffb066" />
      <Papel d={poli([[0, -340], [92, -276], [78, -186], [0, -148], [-78, -186], [-92, -276]])} cor="#f79a4d" />
      <Dobra d={poli([[0, -340], [92, -276], [78, -186], [0, -148]])} op={0.1} />
      <Luz d={poli([[0, -340], [-92, -276], [-40, -270]])} />
      <g transform={`translate(0 ${HY - 6})`}><Rosto {...p} s={1} boca="bico" bicoCor="#ffe08a" /></g>
    </g>
  );
};

const Sonnet: React.FC<P> = (p) => (
  <g>
    <Papel d="M-98 20Q-104 -120 -52 -152H52Q104 -120 98 20z" cor="#6d45a8" />
    <Dobra d="M0 -152H52Q104 -120 98 20H0z" />
    <path d="M0 -120V10" stroke={CREME} strokeWidth={5} strokeDasharray="1 24" strokeLinecap="round" />
    <Papel d={(() => {
      let d = '';
      for (let i = 0; i <= 26; i++) {
        const a = (i / 26) * Math.PI * 2;
        const r = i % 2 ? 1.16 : 0.92;
        d += `${i ? 'L' : 'M'}${(Math.cos(a) * 96 * r).toFixed(1)} ${(-150 + Math.sin(a) * 34 * r).toFixed(1)}`;
      }
      return d + 'z';
    })()} cor="#fffaf0" borda={4} bordaCor="#d9cbea" />
    <Papel d={elip(0, HY, 80, 86)} cor="#e3c9f7" />
    <Papel d="M-86 -240Q-96 -330 -10 -334Q70 -338 86 -262Q50 -300 6 -288Q-50 -288 -62 -232Q-70 -206 -86 -196z" cor="#4a2c78" />
    <g transform={`rotate(${Math.sin(p.t / 26) * 2.5} 20 -320)`}>
      <Papel d="M-94 -306Q-60 -384 40 -374Q118 -364 100 -314Q10 -346 -94 -306z" cor="#9b6bd6" />
      <Papel d="M70 -352Q120 -440 168 -424Q160 -368 84 -334z" cor="#fff4df" borda={4} bordaCor="#cbb4e6" />
      <path d="M76 -342Q120 -396 156 -416" stroke="#9b6bd6" strokeWidth={4} fill="none" />
    </g>
    <g transform={`translate(4 ${HY + 6})`}><Rosto {...p} s={2} sep={31} /></g>
  </g>
);

const Qwen: React.FC<P> = (p) => (
  <g>
    <Papel d="M-108 20Q-116 -118 -58 -156H58Q116 -118 108 20z" cor="#1f8c82" />
    <Dobra d="M0 -156H58Q116 -118 108 20H0z" />
    <Papel d={elip(-70, -318, 32, 32)} cor="#2fb5a8" /><Papel d={elip(70, -318, 32, 32)} cor="#2fb5a8" />
    <path d={elip(-70, -318, 15, 15) + elip(70, -318, 15, 15)} fill="#f7b7a6" />
    <Papel d={elip(0, HY, 102, 90)} cor="#3cc7b9" />
    <Luz d={elip(-40, HY - 52, 38, 18)} />
    <path d={elip(0, HY + 34, 46, 34)} fill="#d9fff8" />
    <path d={elip(0, HY + 17, 13, 9)} fill={TINTA} />
    <path d="M-40 -146L-34 -96M40 -146L34 -96" stroke={CREME} strokeWidth={7} strokeLinecap="round" />
    <g transform={`translate(0 ${HY - 10})`}><Rosto {...p} s={3} sep={42} yBoca={50} /></g>
  </g>
);

const Luna: React.FC<P> = (p) => (
  <g>
    <Papel d="M-104 20Q-92 -130 -30 -158H30Q92 -130 104 20z" cor="#2c3a78" />
    {[[-54, -60], [30, -104], [58, -34], [-16, -22], [-28, -112]].map(([x, y], i) => (
      <path key={i} d="M0 -10L3 -3L10 0L3 3L0 10L-3 3L-10 0L-3 -3z" transform={`translate(${x} ${y}) scale(${0.9 + Math.sin(p.t / 14 + i * 2) * 0.3})`} fill="#f6cf4f" />
    ))}
    <g transform={`rotate(${Math.sin(p.t / 31) * 2.5} 0 -240)`}>
      <Papel d="M44 -346A108 108 0 1 0 60 -140A92 92 0 0 1 44 -346z" cor="#f6cf4f" />
      <Papel d={elip(-8, HY - 2, 84, 90)} cor="#ffe27a" borda={0} sombra={0} />
      <Dobra d="M-104 -230A108 108 0 0 0 60 -140Q-40 -150 -104 -230z" op={0.1} />
      <path d={elip(-58, HY + 32, 14, 9) + elip(42, HY + 32, 14, 9)} fill="#f59b6b" opacity={0.7} />
      <path d="M44 -346L74 -300" stroke={TINTA} strokeWidth={3} />
      <g transform={`translate(80 ${-286 + Math.sin(p.t / 18) * 4})`}><Papel d="M0 -22L6 -7L22 -6L10 5L14 21L0 12L-14 21L-10 5L-22 -6L-6 -7z" cor="#9fc4ff" borda={3} sombra={4} /></g>
      <g transform={`translate(-8 ${HY})`}><Rosto {...p} s={4} sep={33} /></g>
    </g>
  </g>
);

const Mimo: React.FC<P> = (p) => (
  <g>
    <g transform={`rotate(${Math.sin(p.t / 17) * 8} 90 -10)`}><Papel d="M84 6Q176 -20 150 -112Q142 -146 172 -166Q196 -130 184 -86Q178 4 96 34z" cor="#d85a8c" /></g>
    <Papel d="M-94 20Q-100 -118 -52 -154H52Q100 -118 94 20z" cor="#f07ba8" />
    <path d="M-34 -70Q0 -40 34 -70V20H-34z" fill="#ffd9e8" />
    <Papel d={poli([[-92, -262], [-86, -366], [-22, -318]])} cor="#f07ba8" /><Papel d={poli([[92, -262], [86, -366], [22, -318]])} cor="#f07ba8" />
    <path d={poli([[-76, -290], [-74, -338], [-42, -314]]) + poli([[76, -290], [74, -338], [42, -314]])} fill="#c23f74" />
    <Papel d={elip(0, HY, 100, 84)} cor="#f891b8" />
    <path d={elip(-60, HY + 28, 16, 10) + elip(60, HY + 28, 16, 10)} fill="#e0487f" opacity={0.55} />
    {[-1, 1].map((l) => <path key={l} d={`M${l * 62} ${HY + 18}l${l * 62} -10M${l * 62} ${HY + 30}l${l * 64} 6`} stroke={TINTA} strokeWidth={4} strokeLinecap="round" />)}
    <path d={`M-9 ${HY + 16}h18l-9 11z`} fill={TINTA} />
    <Papel d="M-74 -166Q0 -132 74 -166L80 -130Q0 -96 -80 -130z" cor="#3f7fe0" borda={5} />
    <g transform={`rotate(${Math.sin(p.t / 20) * 4} 44 -130)`}><Papel d="M34 -132L78 -136L86 -52L46 -48z" cor="#3f7fe0" borda={5} /></g>
    <g transform={`translate(0 ${HY - 14})`}><Rosto {...p} s={5} sep={40} yBoca={50} /></g>
  </g>
);

const Glm: React.FC<P> = (p) => (
  <g>
    <Papel d="M-104 24Q-128 -150 -62 -176H62Q128 -150 104 24z" cor="#417f33" />
    <path d="M-52 -134Q0 -166 52 -134Q62 -30 0 14Q-62 -30 -52 -134z" fill="#cfe8a6" />
    {[0, 1, 2].map((l) => [0, 1, 2].map((c) => <path key={`${l}${c}`} d="M-13 0q13 18 26 0" transform={`translate(${-28 + c * 28} ${-104 + l * 32})`} fill="none" stroke="#7fae58" strokeWidth={5} strokeLinecap="round" />))}
    <Papel d={poli([[-96, -300], [-104, -386], [-30, -330]])} cor="#4d963c" /><Papel d={poli([[96, -300], [104, -386], [30, -330]])} cor="#4d963c" />
    <Papel d="M-104 -246Q-104 -336 0 -336Q104 -336 104 -246Q104 -150 0 -150Q-104 -150 -104 -246z" cor="#5fae4b" />
    <Luz d={elip(-46, HY - 62, 34, 14)} />
    <path d={elip(-42, HY - 6, 46, 46) + elip(42, HY - 6, 46, 46)} fill="#eaf7cf" />
    <g transform={`translate(0 ${HY - 6})`}><Rosto {...p} s={6} sep={42} boca="bico" yBoca={46} /></g>
    <g fill="none" stroke="#7a4a1e" strokeWidth={8}><circle cx={-42} cy={HY - 6} r={42} /><circle cx={42} cy={HY - 6} r={42} /></g>
    <path d={`M-66 ${HY - 26}l22 -14M18 ${HY - 26}l22 -14`} stroke="#fff" strokeWidth={6} strokeLinecap="round" opacity={0.7} />
  </g>
);

const Deepseek: React.FC<P> = (p) => (
  <g>
    <Papel d="M-116 22Q-124 -112 -72 -150H72Q124 -112 116 22z" cor="#2b5db0" />
    <Dobra d="M0 -150H72Q124 -112 116 22H0z" />
    <Papel d="M-46 -100H46V-26H-46z" cor="#c98f3a" borda={4} /><circle cx={0} cy={-63} r={21} fill="#fff4df" stroke={TINTA} strokeWidth={4} />
    <path d="M0 -63L10 -76" stroke="#e0483e" strokeWidth={5} strokeLinecap="round" transform={`rotate(${Math.sin(p.t / 10) * 50} 0 -63)`} />
    <Papel d="M-90 -168H90L102 -132H-102z" cor="#b57a28" />
    <Papel d={elip(0, HY, 116, 106)} cor="#d9a04a" />
    <Dobra d="M0 -344A116 106 0 0 1 0 -132z" op={0.12} />
    <Papel d="M-24 -352H24V-330H-24z" cor="#b57a28" borda={4} />
    <circle cx={0} cy={HY} r={81} fill="#8a5a1c" /><circle cx={0} cy={HY} r={71} fill="#bfe4ff" />
    {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <circle key={i} cx={Math.cos(i * 0.785 + 0.39) * 94} cy={HY + Math.sin(i * 0.785 + 0.39) * 90} r={6.5} fill="#8a5a1c" />)}
    <g transform={`translate(0 ${HY - 6})`}><Rosto {...p} s={7} sep={29} yBoca={40} /></g>
    <path d={`M-52 ${HY - 34}Q-34 ${HY - 60} -8 ${HY - 60}`} stroke="#fff" strokeWidth={9} strokeLinecap="round" fill="none" opacity={0.75} />
    {[0, 1, 2].map((i) => {
      const k = ((p.t + i * 27) % 82) / 82;
      return <circle key={i} cx={96 + Math.sin(k * 9 + i) * 9} cy={-300 - k * 120} r={6 + i * 3} fill="#dff3ff" stroke="#7fbdf0" strokeWidth={3} opacity={1 - k} />;
    })}
  </g>
);

const Minimax: React.FC<P> = (p) => (
  <g>
    <g transform={`rotate(${Math.sin(p.t / 19) * 7} -80 0)`}><Papel d="M-70 14Q-196 6 -176 -130Q-120 -110 -92 -54z" cor="#c33a31" /><path d="M-176 -130Q-150 -122 -132 -106Q-150 -84 -178 -82Q-182 -104 -176 -130z" fill={CREME} /></g>
    <Papel d="M-88 20Q-96 -112 -48 -148H48Q96 -112 88 20z" cor="#e0483e" />
    <path d="M-32 -142H32L14 16H-14z" fill={CREME} />
    <Papel d="M-34 -138L0 -122L34 -138V-104L0 -120L-34 -104z" cor="#2b2233" borda={3} />
    <Papel d={poli([[-92, -248], [-96, -332], [-34, -300]])} cor="#e0483e" /><Papel d={poli([[92, -248], [96, -332], [34, -300]])} cor="#e0483e" />
    <Papel d="M-98 -268Q-60 -312 0 -312Q60 -312 98 -268Q84 -184 0 -146Q-84 -184 -98 -268z" cor="#ee5b4f" />
    <path d="M-96 -262Q-78 -182 0 -148Q78 -182 96 -262Q46 -226 0 -222Q-46 -226 -96 -262z" fill={CREME} />
    <path d="M-11 -178h22l-11 12z" fill={TINTA} transform="translate(0 -26)" />
    <g transform={`translate(0 -14) rotate(${-5 + Math.sin(p.t / 24) * 2} 0 -300)`}>
      <Papel d="M-62 -304L-74 -420H74L62 -304z" cor="#2b2233" /><path d="M-64.500 -326H64.500L62 -304H-62z" fill="#f6cf4f" />
      <Papel d="M-108 -308Q0 -282 108 -308Q112 -286 0 -272Q-112 -286 -108 -308z" cor="#2b2233" />
    </g>
    <g transform={`translate(0 ${HY - 2})`}><Rosto {...p} s={8} sep={38} yBoca={52} /></g>
  </g>
);

const MAPA: Record<string, React.FC<P>> = {haiku: Haiku, sonnet: Sonnet, qwen: Qwen, luna: Luna, mimo: Mimo, glm: Glm, deepseek: Deepseek, minimax: Minimax};

export const Boneco: React.FC<{id: string; t: number; estado?: Estado; olhar?: number; cinza?: boolean; forca?: number}> = ({id, t, estado = 'normal', olhar = 0, cinza, forca = 1}) => {
  const C = MAPA[id] ?? Haiku;
  const s = IDS.indexOf(id) + 1;
  const resp = Math.sin(t / 21 + s * 1.7);
  const gir = Math.sin(t / 47 + s * 2.3) * 1.6 + (estado === 'falando' ? Math.sin(t / 6.5 + s) * 2.6 * forca : estado === 'rindo' ? Math.sin(t / 2.6) * 3 : estado === 'suando' ? Math.sin(t / 1.7) * 0.7 : estado === 'bravo' ? Math.sin(t / 2.2) * 0.9 : 0);
  const pulo = estado === 'falando' ? Math.abs(Math.sin(t / 6.5 + s)) * 9 * forca : estado === 'rindo' ? Math.abs(Math.sin(t / 4)) * 14 : estado === 'susto' ? 10 : 0;
  return (
    <g transform={`translate(0 ${-pulo}) rotate(${gir}) scale(${1 + resp * 0.006} ${1 + resp * 0.014})`} opacity={cinza ? 0.55 : 1}>
      <rect x={-6} y={0} width={12} height={150} fill="#c9a06a" />
      <C t={t} estado={estado} olhar={olhar} />
    </g>
  );
};

export const TesteBonecos: React.FC<{t?: number}> = ({t = 20}) => (
  <svg viewBox="0 0 1920 1080" width={1920} height={1080}>
    <rect width={1920} height={1080} fill="#28305e" />
    {IDS.map((id, i) => <g key={id} transform={`translate(${250 + (i % 4) * 470} ${470 + Math.floor(i / 4) * 520})`}><Boneco id={id} t={t + i * 9} estado={(['normal', 'falando', 'pensando', 'susto', 'rindo', 'bravo', 'desconfiado', 'suando'] as Estado[])[i]} /></g>)}
  </svg>
);
