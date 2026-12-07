// Cenário do "Porão": corte lateral (casa de bonecas) de uma casa rural de madeira.
// Em cima (y 0-250): a sala da dona da casa. Assoalho (250-290). Embaixo (290-1080): o porão com 5 áreas de 384 px.
import React from 'react';
import {TRACO, ruido, chama} from './estilo';

export const AREAS = ['adega', 'deposito', 'caldeira', 'lavanderia', 'escada'] as const;
export type Area = (typeof AREAS)[number];
export const NOME_AREA: Record<Area, string> = {adega: 'ADEGA', deposito: 'DEPÓSITO', caldeira: 'CALDEIRA', lavanderia: 'LAVANDERIA', escada: 'PÉ DA ESCADA'};
export const LARG = 384;
export const CHAO = 1000; // linha do chão do porão
export const TETO = 290; // fim do assoalho da casa
export const xArea = (a: Area) => AREAS.indexOf(a) * LARG; // borda esquerda da área
export const centroArea = (a: Area) => xArea(a) + LARG / 2;

type Props = {
  frame: number;
  apagadas?: Area[];
  trancadas?: Area[];
  inundadas?: Area[];
  portaAberta?: boolean;
  destaque?: Area | null; // área em foco (as outras escurecem um pouco)
  // v5: luz de cada cômodo (0..1). Com `luzes`, cômodo ocupado fica aceso (luz de lampião forte) e só os vazios escurecem.
  luzes?: Partial<Record<Area, number>>;
};

const T = TRACO;
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const FINO = 3;
const GROSSO = 5;

// ---------- peças pequenas ----------
const Teia: React.FC<{x: number; y: number; s?: number; flip?: boolean}> = ({x, y, s = 1, flip = false}) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} stroke="#e8e4d8" strokeWidth={1.8} fill="none" opacity={0.7} strokeLinecap="round">
    <path d="M0 0 L70 0 M0 0 L62 30 M0 0 L38 62 M0 0 L0 70" />
    <path d="M22 0 Q20 18 0 22 M44 0 Q40 32 0 44 M64 0 Q56 46 0 64" />
    <path d="M18 8 Q30 6 40 0 M0 30 Q8 20 12 14" strokeWidth={1.2} />
    <g transform="translate(40 40)"><circle r={3} fill="#2b1a10" stroke="none" /><path d="M-5 -3 l-6 -6 M5 -3 l6 -6 M-5 3 l-6 6 M5 3 l6 6" stroke="#2b1a10" strokeWidth={1.4} /></g>
  </g>
);

const Lampiao: React.FC<{x: number; y: number; frame: number; seed: number; apagado: boolean; cor: string; brilho: string}> = ({x, y, frame, seed, apagado, cor, brilho}) => {
  const fl = apagado ? 0 : chama(frame, seed);
  const bal = apagado ? 0 : Math.sin(frame / 22 + seed) * 1.8;
  return (
    <g>
      {!apagado && <circle cx={x} cy={y + 34} r={230 * (0.96 + 0.06 * fl)} fill={`url(#${brilho})`} opacity={0.75 * fl} />}
      <g transform={`rotate(${bal} ${x} ${TETO})`}>
        <line x1={x} y1={TETO} x2={x} y2={y} stroke={T} strokeWidth={4} />
        <path d={`M${x - 15} ${y + 8} Q${x} ${y - 14} ${x + 15} ${y + 8} Z`} fill="#4a3a28" stroke={T} strokeWidth={3} />
        <circle cx={x} cy={y - 8} r={4} fill="none" stroke={T} strokeWidth={3} />
        <rect x={x - 14} y={y + 8} width={28} height={36} rx={9} fill={apagado ? '#3b3b3b' : cor} stroke={T} strokeWidth={3.5} />
        {!apagado && <ellipse cx={x} cy={y + 28} rx={6} ry={11 * fl} fill="#fff6cf" />}
        {!apagado && <path d={`M${x - 9} ${y + 14} Q${x - 10} ${y + 26} ${x - 8} ${y + 36}`} stroke="#fff" strokeWidth={2.5} fill="none" opacity={0.7} strokeLinecap="round" />}
        <path d={`M${x - 17} ${y + 44} h34 l-4 8 h-26 Z`} fill="#4a3a28" stroke={T} strokeWidth={3} />
      </g>
    </g>
  );
};

const Barril: React.FC<{x: number; y: number; w?: number; h?: number}> = ({x, y, w = 96, h = 120}) => (
  <g stroke={T} strokeWidth={4} strokeLinejoin="round">
    <path d={`M${x} ${y} Q${x - w * 0.16} ${y + h / 2} ${x} ${y + h} H${x + w} Q${x + w * 1.16} ${y + h / 2} ${x + w} ${y} Z`} fill="#8a5428" />
    <path d={`M${x + w * 0.62} ${y} Q${x + w * 0.78} ${y + h / 2} ${x + w * 0.62} ${y + h} H${x + w} Q${x + w * 1.16} ${y + h / 2} ${x + w} ${y} Z`} fill="#6b3f1e" stroke="none" />
    {[0.16, 0.5, 0.84].map((t) => (
      <path key={t} d={`M${x - 4 + (t === 0.5 ? -6 : 0)} ${y + h * t} H${x + w + 4 - (t === 0.5 ? -6 : 0)}`} stroke="#3a3f48" strokeWidth={9} />
    ))}
    <path d={`M${x + 16} ${y + 6} v${h - 12} M${x + 38} ${y + 4} v${h - 8}`} strokeWidth={2} opacity={0.4} />
    <rect x={x + w * 0.38} y={y + h * 0.3} width={w * 0.24} height={h * 0.3} rx={4} fill="#e8d6a0" strokeWidth={3} />
    <circle cx={x + w * 0.5} cy={y + h * 0.65} r={5} fill="#c99a3b" strokeWidth={2.5} />
  </g>
);

const Caixote: React.FC<{x: number; y: number; w: number; h: number; cor?: string}> = ({x, y, w, h, cor = '#a8773f'}) => (
  <g stroke={T} strokeWidth={4} strokeLinejoin="round">
    <rect x={x} y={y} width={w} height={h} rx={3} fill={cor} />
    <rect x={x} y={y + h - 10} width={w} height={10} fill="#00000033" stroke="none" />
    <rect x={x + 7} y={y + 7} width={w - 14} height={h - 14} fill="none" strokeWidth={2.5} opacity={0.6} />
    <path d={`M${x + 7} ${y + 7} L${x + w - 7} ${y + h - 7}`} strokeWidth={4} />
    <circle cx={x + 7} cy={y + 7} r={2.4} fill={T} stroke="none" />
    <circle cx={x + w - 7} cy={y + h - 7} r={2.4} fill={T} stroke="none" />
  </g>
);

const Garrafa: React.FC<{x: number; y: number; cor: string; deitada?: boolean}> = ({x, y, cor, deitada = false}) => (
  <g transform={`translate(${x} ${y}) rotate(${deitada ? -90 : 0})`} stroke={T} strokeWidth={2.8} strokeLinejoin="round">
    <path d="M-9 0 Q-11 -26 -4 -34 V-52 H4 V-34 Q11 -26 9 0 Z" fill={cor} />
    <rect x={-5} y={-58} width={10} height={8} fill="#7a4a28" />
    <path d="M-5 -24 Q-6 -10 -5 -4" stroke="#fff" strokeWidth={2.2} fill="none" opacity={0.55} strokeLinecap="round" />
    <rect x={-8} y={-16} width={16} height={10} fill="#efe2b8" strokeWidth={1.8} />
  </g>
);

// parede de tábuas verticais de uma área (x local 0..384)
const ParedeTabuas: React.FC<{cor1: string; cor2: string; id: number}> = ({cor1, cor2, id}) => (
  <g>
    {Array.from({length: 8}).map((_, i) => (
      <g key={i}>
        <rect x={i * 48} y={TETO} width={48} height={CHAO - TETO} fill={i % 2 ? cor1 : cor2} />
        <rect x={i * 48 + 36} y={TETO} width={12} height={CHAO - TETO} fill="#00000022" />
        <line x1={i * 48} y1={TETO} x2={i * 48} y2={CHAO} stroke={T} strokeWidth={2.5} opacity={0.65} />
        <ellipse cx={i * 48 + 14 + ruido(i + id * 9) * 18} cy={TETO + 80 + ruido(i * 3 + id) * 520} rx={4.5} ry={8} fill="none" stroke={T} strokeWidth={2} opacity={0.35} />
        <circle cx={i * 48 + 24} cy={TETO + 60} r={2.4} fill={T} opacity={0.5} />
        <circle cx={i * 48 + 24} cy={CHAO - 60} r={2.4} fill={T} opacity={0.5} />
      </g>
    ))}
  </g>
);

// ---------- áreas (coordenadas locais; translate faz o resto) ----------
const Adega: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <ParedeTabuas cor1="#5a3a2a" cor2="#51332a" id={1} />
    {/* arco de pedra ao fundo */}
    <path d="M40 760 V520 Q40 420 192 420 Q344 420 344 520 V760 Z" fill="#3b2a24" stroke={T} strokeWidth={5} />
    {Array.from({length: 7}).map((_, i) => {
      const a = Math.PI + (i / 6) * Math.PI;
      return <line key={i} x1={192 + Math.cos(a) * 118} y1={520 + Math.sin(a) * 96} x2={192 + Math.cos(a) * 152} y2={520 + Math.sin(a) * 100 - 6} stroke={T} strokeWidth={4} />;
    })}
    {/* garrafeiro em losangos */}
    <g>
      <path d="M62 520 H322 V740 H62 Z" fill="#2c1d17" stroke={T} strokeWidth={4} />
      {Array.from({length: 4}).map((_, r) =>
        Array.from({length: 5}).map((__, c) => (
          <g key={`${r}-${c}`}>
            <circle cx={90 + c * 52} cy={554 + r * 52} r={19} fill="#1a110c" stroke="#7a4a28" strokeWidth={5} />
            <circle cx={90 + c * 52} cy={554 + r * 52} r={11} fill={['#7f1d2e', '#1f5a34', '#8a2a2a', '#5a1a3a', '#2f6a3a'][(r + c * 2) % 5]} stroke={T} strokeWidth={2.5} />
            <circle cx={87 + c * 52} cy={551 + r * 52} r={3} fill="#fff" opacity={0.5} />
          </g>
        )),
      )}
    </g>
    {/* presunto pendurado + alho */}
    <g stroke={T} strokeWidth={3.5}>
      <line x1={330} y1={TETO} x2={330} y2={375} />
      <path d="M312 375 Q318 430 336 440 Q356 430 360 395 Q350 372 330 372 Z" fill="#b5503a" />
      <path d="M322 390 Q330 384 342 390" stroke="#e89a82" fill="none" strokeWidth={2.5} />
    </g>
    {[0, 1, 2].map((i) => (
      <g key={i} transform={`translate(${46 + i * 20} 330)`} stroke={T} strokeWidth={2.4}>
        <line x1={0} y1={-40} x2={0} y2={10} />
        <path d={`M-9 12 Q-12 28 0 30 Q12 28 9 12 Q0 4 -9 12 Z`} fill="#efe6d0" />
      </g>
    ))}
    {/* barris */}
    <Barril x={10} y={870} w={90} h={130} />
    <Barril x={296} y={850} w={88} h={150} />
    <g>
      <Barril x={14} y={760} w={80} h={104} />
    </g>
    {/* garrafas no chão */}
    <Garrafa x={118} y={1000} cor="#1f5a34" />
    <Garrafa x={270} y={1000} cor="#7f1d2e" />
    <Garrafa x={286} y={1000} cor="#7f1d2e" deitada />
    {/* poça de vinho */}
    <ellipse cx={268} cy={994} rx={20} ry={4} fill="#7f1d2e" opacity={0.8} />
    {/* teias */}
    <Teia x={0} y={TETO + 6} s={1.1} />
    {/* goteira */}
    {[0, 1].map((i) => {
      const t = ((frame + i * 24) % 48) / 48;
      return <ellipse key={i} cx={150} cy={TETO + 30 + t * 700} rx={3.5} ry={6} fill="#9ec7ff" opacity={t < 0.98 ? 0.75 : 0} />;
    })}
    <text x={110} y={805} fontFamily="Poppins" fontSize={15} fill="#e6d0a0" opacity={0.0}>.</text>
  </g>
);

const Deposito: React.FC<{frame: number}> = () => (
  <g>
    <ParedeTabuas cor1="#5c4630" cor2="#533e2a" id={2} />
    {/* estante esquerda */}
    <g stroke={T} strokeWidth={4.5} strokeLinejoin="round">
      <rect x={14} y={400} width={12} height={400} fill="#6b4226" />
      <rect x={196} y={400} width={12} height={400} fill="#6b4226" />
      {[480, 590, 700].map((y) => (
        <rect key={y} x={10} y={y} width={202} height={14} rx={3} fill="#8a5a30" />
      ))}
      {/* potes de vidro */}
      {[0, 1, 2].map((i) => (
        <g key={i}>
          <rect x={34 + i * 44} y={438} width={32} height={42} rx={8} fill={['#c5a4d8', '#e8c46a', '#9ec98a'][i]} />
          <rect x={36 + i * 44} y={430} width={28} height={9} rx={3} fill="#7a7a82" />
          <path d={`M${40 + i * 44} 446 v20`} stroke="#fff" strokeWidth={3} opacity={0.6} strokeLinecap="round" />
        </g>
      ))}
      <Caixote x={34} y={528} w={54} h={62} cor="#9a6a3a" />
      <Caixote x={108} y={540} w={80} h={50} cor="#b08048" />
      {/* latas, bota, lanterna */}
      <rect x={34} y={650} width={34} height={50} rx={5} fill="#c33" />
      <rect x={34} y={662} width={34} height={14} fill="#eee" strokeWidth={2.5} />
      <rect x={80} y={654} width={30} height={46} rx={5} fill="#3a7ac8" />
      <path d="M128 700 V650 Q128 640 140 640 H150 V670 H176 Q190 672 192 686 V700 Z" fill="#6b3a1e" />
    </g>
    {/* ferramentas penduradas na parede */}
    <g stroke={T} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round">
      <rect x={240} y={410} width={124} height={12} rx={4} fill="#6b4226" />
      <path d="M262 422 V500" strokeWidth={6} stroke="#8a5a30" />
      <path d="M244 500 H280 L272 516 H252 Z" fill="#7b818c" />
      <path d="M300 422 V520 M290 520 H310" stroke="#8a5a30" strokeWidth={6} />
      <path d="M290 522 Q300 534 310 522 Z" fill="#7b818c" />
      <path d="M338 422 V484" stroke="#8a5a30" strokeWidth={6} />
      <path d="M322 484 H354 V508 H322 Z" fill="#4b4f58" />
      <path d="M330 508 V526 M346 508 V526" stroke="#4b4f58" strokeWidth={5} />
    </g>
    {/* escada de mão e vassoura */}
    <g stroke={T} strokeWidth={4} strokeLinecap="round">
      <path d="M226 640 L214 980 M276 640 L268 980" stroke="#8a5a30" strokeWidth={7} />
      {[0, 1, 2, 3, 4, 5].map((i) => <line key={i} x1={226 - i * 2.4} y1={680 + i * 54} x2={276 - i * 1.6} y2={680 + i * 54} strokeWidth={5} />)}
    </g>
    {/* pilha de caixotes à direita */}
    <Caixote x={290} y={890} w={90} h={110} cor="#a8773f" />
    <Caixote x={300} y={800} w={74} h={90} cor="#8a5a30" />
    <Caixote x={8} y={910} w={84} h={90} cor="#9a6a3a" />
    <Caixote x={18} y={846} w={64} h={64} cor="#b08048" />
    {/* o gato gordo */}
    <g transform="translate(336 800)" stroke={T} strokeWidth={4} strokeLinejoin="round">
      <ellipse cx={0} cy={-18} rx={34} ry={26} fill="#e08a3a" />
      <path d="M-18 -30 q4 8 0 16 M0 -36 q4 8 0 18 M16 -30 q4 8 0 14" stroke="#a85a1c" strokeWidth={3} fill="none" />
      <path d="M-26 -48 L-30 -66 L-14 -56 Z M26 -48 L30 -66 L14 -56 Z" fill="#e08a3a" />
      <circle cx={0} cy={-52} r={22} fill="#e08a3a" />
      <path d="M-10 -52 q4 4 8 0 M6 -52 q4 4 8 0" fill="none" strokeWidth={2.8} />
      <path d="M-4 -44 h8 l-4 5 Z" fill="#f4a0a0" strokeWidth={2.2} />
      <path d="M26 -10 Q54 -2 44 -34" fill="none" strokeWidth={9} stroke={T} />
      <path d="M26 -10 Q54 -2 44 -34" fill="none" strokeWidth={5} stroke="#e08a3a" />
    </g>
    <Teia x={384} y={TETO + 6} s={1.2} flip />
    <Teia x={0} y={380} s={0.7} />
  </g>
);

const Caldeira: React.FC<{frame: number; apagada: boolean}> = ({frame, apagada}) => {
  const pulso = apagada ? 0.2 : 0.75 + 0.25 * Math.sin(frame / 3) * Math.sin(frame / 5.3 + 1);
  return (
    <g>
      <ParedeTabuas cor1="#4a2e2c" cor2="#422826" id={3} />
      {/* tijolos */}
      <g opacity={0.9}>
        {Array.from({length: 6}).map((_, r) =>
          Array.from({length: 7}).map((__, c) => (
            <rect key={`${r}-${c}`} x={c * 56 + (r % 2 ? -28 : 0)} y={640 + r * 60} width={56} height={30} fill={(r + c) % 3 ? '#6a3a30' : '#7a4538'} stroke={T} strokeWidth={2.2} opacity={0.9} />
          )),
        )}
        <rect x={0} y={640} width={384} height={4} fill="#00000044" />
      </g>
      {/* brilho do fogo na parede */}
      <circle cx={285} cy={850} r={200} fill="url(#cp-fogo)" opacity={pulso * 0.8} />
      {/* cano */}
      <g stroke={T} strokeWidth={4.5}>
        <path d={`M290 ${TETO} V380 H384`} fill="none" stroke={T} strokeWidth={34} />
        <path d={`M290 ${TETO} V380 H384`} fill="none" stroke="#7b818c" strokeWidth={24} />
        <rect x={274} y={TETO + 24} width={32} height={14} fill="#4b4f58" />
      </g>
      {/* caldeira */}
      <g stroke={T} strokeWidth={5} strokeLinejoin="round">
        <rect x={228} y={480} width={150} height={400} rx={46} fill="#5a606a" />
        <path d="M322 482 H332 Q378 482 378 530 V830 Q378 878 332 878 H322 Q356 840 356 700 Q356 520 322 482 Z" fill="#434851" stroke="none" />
        <rect x={228} y={480} width={150} height={400} rx={46} fill="none" />
        <path d="M244 520 Q240 560 244 600" stroke="#c4cad4" strokeWidth={6} fill="none" strokeLinecap="round" />
        {[560, 700, 850].map((y) => <rect key={y} x={224} y={y} width={158} height={14} rx={5} fill="#7b818c" />)}
        {Array.from({length: 4}).map((_, i) => <circle key={i} cx={236 + i * 46} cy={567} r={3.5} fill={T} />)}
        {/* manômetro */}
        <circle cx={303} cy={640} r={34} fill="#efe6cc" />
        <circle cx={303} cy={640} r={26} fill="none" strokeWidth={2} />
        <path d="M284 654 A24 24 0 0 1 322 654" fill="none" stroke="#b91c1c" strokeWidth={5} />
        <line x1={303} y1={640} x2={303 + 22 * Math.cos(-2.4 + Math.sin(frame / 18) * 0.4)} y2={640 + 22 * Math.sin(-2.4 + Math.sin(frame / 18) * 0.4)} stroke={T} strokeWidth={4} />
        <circle cx={303} cy={640} r={4} fill={T} />
        {/* porta do forno */}
        <rect x={252} y={760} width={104} height={90} rx={22} fill="#2a2a30" />
        <rect x={266} y={772} width={76} height={62} rx={14} fill={apagada ? '#3a1810' : '#ff7a24'} stroke={T} strokeWidth={4} />
        {!apagada && <path d={`M278 834 Q${280 + Math.sin(frame / 3) * 3} 800 ${292} ${790 - pulso * 6} Q300 ${806} ${308} 784 Q318 ${806} 330 ${794 - pulso * 6} Q336 ${816} 330 834 Z`} fill="#ffd25a" stroke="none" />}
        {!apagada && <path d={`M290 834 Q296 812 306 806 Q316 816 318 834 Z`} fill="#fff3b0" stroke="none" />}
        <circle cx={256} cy={850} r={0} />
        <path d="M284 760 V744 H324 V760" fill="none" stroke="#7b818c" strokeWidth={6} />
      </g>
      {/* pés da caldeira */}
      <g stroke={T} strokeWidth={4.5}>
        <rect x={244} y={876} width={26} height={124} fill="#434851" />
        <rect x={340} y={876} width={26} height={124} fill="#434851" />
        <rect x={236} y={990} width={42} height={10} rx={3} fill="#2a2a30" />
        <rect x={332} y={990} width={42} height={10} rx={3} fill="#2a2a30" />
      </g>
      {/* fumaça saindo do cano */}
      {[0, 1, 2, 3].map((i) => {
        const t = ((frame + i * 24) % 96) / 96;
        return <circle key={i} cx={290 + Math.sin(t * 7 + i) * 8} cy={TETO + 70 - t * 50} r={10 + t * 20} fill="#d4d4d8" opacity={0.35 * (1 - t)} />;
      })}
      {/* pilha de carvão + pá */}
      <g stroke={T} strokeWidth={4} strokeLinejoin="round">
        <path d="M8 1000 Q20 930 56 920 Q70 890 96 920 Q130 930 148 1000 Z" fill="#26262c" />
        {[[40, 970], [78, 950], [110, 982], [60, 990]].map(([x, y], i) => <path key={i} d={`M${x} ${y} l9 -8 l10 6 l-4 10 Z`} fill="#3d3d46" strokeWidth={2.5} />)}
        <path d="M24 920 L8 820" stroke="#8a5a30" strokeWidth={8} />
        <path d="M-4 800 H24 L28 830 H0 Z" fill="#7b818c" />
        <rect x={150} y={930} width={44} height={70} rx={6} fill="#6b3a1e" />
        <path d="M150 950 H194 M150 976 H194" strokeWidth={2.5} />
      </g>
      {/* ferramenta atiçador */}
      <g stroke={T} strokeWidth={4} strokeLinecap="round" fill="none">
        <path d="M200 540 V700 q0 14 -16 14" stroke="#4b4f58" strokeWidth={8} />
        <path d="M200 540 V700 q0 14 -16 14" strokeWidth={3} stroke="#7b818c" />
      </g>
      <Teia x={0} y={TETO + 6} s={0.9} />
      {/* brasas voando */}
      {[0, 1, 2, 3, 4].map((i) => {
        const t = ((frame * 1.2 + i * 31) % 100) / 100;
        return <circle key={i} cx={280 + Math.sin(t * 6 + i * 2) * 28 + i * 8} cy={800 - t * 240} r={2.4 * (1 - t) + 0.6} fill="#ffb347" opacity={apagada ? 0 : 0.9 * (1 - t)} />;
      })}
    </g>
  );
};

const Lavanderia: React.FC<{frame: number}> = ({frame}) => {
  const lencois: [number, string, string][] = [[34, '#e8e4d8', '#c9c2ae'], [124, '#8fb3d8', '#6c92bd'], [210, '#e6b0b8', '#c78d96']];
  return (
    <g>
      <ParedeTabuas cor1="#3c4a60" cor2="#354357" id={4} />
      {/* azulejos na metade de baixo */}
      <g>
        {Array.from({length: 8}).map((_, r) =>
          Array.from({length: 8}).map((__, c) => (
            <rect key={`${r}-${c}`} x={c * 48} y={680 + r * 40} width={48} height={40} fill={(r + c) % 2 ? '#6d86a6' : '#7b94b4'} stroke={T} strokeWidth={2} opacity={0.85} />
          )),
        )}
        <rect x={0} y={676} width={384} height={10} fill="#d8d2c0" stroke={T} strokeWidth={3} />
      </g>
      {/* janelinha com lua */}
      <g>
        <path d="M232 340 L120 1000 H330 Z" fill="url(#cp-lua)" opacity={0.0} />
        <rect x={40} y={390} width={110} height={90} rx={8} fill="#0f1d3a" stroke={T} strokeWidth={6} />
        <circle cx={112} cy={425} r={15} fill="#e8f2ff" />
        <circle cx={118} cy={421} r={13} fill="#0f1d3a" />
        <circle cx={70} cy={420} r={1.8} fill="#fff" /><circle cx={92} cy={452} r={1.6} fill="#fff" /><circle cx={134} cy={462} r={1.4} fill="#fff" />
        <line x1={95} y1={390} x2={95} y2={480} stroke={T} strokeWidth={5} />
        <line x1={40} y1={435} x2={150} y2={435} stroke={T} strokeWidth={5} />
        <path d="M36 484 H154" stroke="#6b4226" strokeWidth={10} strokeLinecap="round" />
        <polygon points="40,480 150,480 260,1000 80,1000" fill="#9ec7ff" opacity={0.13 + 0.04 * Math.sin(frame / 20)} />
      </g>
      {/* varal */}
      <g>
        <path d="M0 400 Q192 440 384 400" fill="none" stroke={T} strokeWidth={7} />
        <path d="M0 400 Q192 440 384 400" fill="none" stroke="#e0d3b0" strokeWidth={3.5} />
        {lencois.map(([x, c1, c2], i) => {
          const bal = Math.sin(frame / 20 + i * 1.7) * 3.5;
          const y0 = 410 + Math.sin(((x + 40) / 384) * Math.PI) * 24;
          return (
            <g key={i} transform={`rotate(${bal} ${x + 40} ${y0})`} stroke={T} strokeWidth={3.5} strokeLinejoin="round">
              <path d={`M${x} ${y0} H${x + 84} L${x + 90} ${y0 + 110} Q${x + 70} ${y0 + 124} ${x + 48} ${y0 + 108} Q${x + 24} ${y0 + 122} ${x - 4} ${y0 + 108} Z`} fill={c1} />
              <path d={`M${x + 56} ${y0} H${x + 84} L${x + 90} ${y0 + 110} Q${x + 78} ${y0 + 116} ${x + 64} ${y0 + 112} Z`} fill={c2} stroke="none" />
              <rect x={x + 6} y={y0 - 8} width={10} height={16} rx={2} fill="#d94a4a" strokeWidth={2.5} />
              <rect x={x + 68} y={y0 - 8} width={10} height={16} rx={2} fill="#d94a4a" strokeWidth={2.5} />
            </g>
          );
        })}
        {/* fantasma de lençol (easter egg) */}
        <g transform={`translate(${318 + Math.sin(frame / 25) * 2} ${444 + Math.sin(frame / 25 + 1) * 3})`} stroke={T} strokeWidth={3} opacity={0.0}>
          <circle r={1} />
        </g>
      </g>
      {/* tanque de lavar */}
      <g stroke={T} strokeWidth={5} strokeLinejoin="round">
        <rect x={238} y={820} width={142} height={130} rx={10} fill="#b8b4a8" />
        <rect x={238} y={820} width={142} height={22} rx={8} fill="#d8d4c6" />
        <rect x={252} y={850} width={114} height={80} rx={10} fill="#5a6a78" />
        <path d="M252 880 H366" stroke="#ffffff55" strokeWidth={3} fill="none" />
        {/* tábua de lavar */}
        <path d="M262 856 H356 L346 928 H272 Z" fill="#9a6a3a" />
        {[0, 1, 2, 3, 4].map((i) => <line key={i} x1={268} y1={868 + i * 12} x2={350} y2={868 + i * 12} strokeWidth={2.4} />)}
        <rect x={252} y={950} width={22} height={50} fill="#8a867a" />
        <rect x={346} y={950} width={22} height={50} fill="#8a867a" />
        {/* torneira */}
        <path d="M356 820 V770 Q356 750 336 750 H316 V770" fill="none" stroke="#7b818c" strokeWidth={13} strokeLinecap="round" />
        <path d="M356 820 V770 Q356 750 336 750 H316 V770" fill="none" stroke="#c9d0da" strokeWidth={6} strokeLinecap="round" />
        <circle cx={364} cy={780} r={9} fill="#dc2626" strokeWidth={3} />
      </g>
      {/* gota da torneira */}
      {(() => {
        const t = (frame % 40) / 40;
        return <ellipse cx={316} cy={782 + t * 56} rx={3.2} ry={5} fill="#9ec7ff" opacity={0.9 * (1 - t * 0.5)} />;
      })()}
      {/* balde e escorredor */}
      <g stroke={T} strokeWidth={4} strokeLinejoin="round">
        <path d="M14 930 H70 L62 1000 H22 Z" fill="#b4883c" />
        <path d="M14 946 H70 M18 976 H66" strokeWidth={3} />
        <path d="M18 930 Q42 880 66 930" fill="none" stroke="#4b4f58" strokeWidth={4} />
        <path d="M100 1000 L110 900 H150 L160 1000 Z" fill="#9ec0d8" />
        <ellipse cx={130} cy={900} rx={20} ry={6} fill="#cfe4f2" />
        {[0, 1, 2].map((i) => {
          const t = ((frame + i * 20) % 60) / 60;
          return <circle key={i} cx={114 + i * 16} cy={890 - t * 24} r={4 + t * 5} fill="#fff" opacity={0.6 * (1 - t)} stroke="none" />;
        })}
      </g>
      <Teia x={384} y={TETO + 6} s={1} flip />
    </g>
  );
};

const Escada: React.FC<{frame: number; aberta: boolean; apagada: boolean}> = ({frame, aberta, apagada}) => {
  // escada diagonal da esquerda embaixo até a porta no teto (direita em cima)
  const degraus = Array.from({length: 10});
  return (
    <g>
      <ParedeTabuas cor1="#553822" cor2="#4c321f" id={5} />
      {/* sombra sob a escada */}
      <polygon points="30,1000 330,380 330,1000" fill="#00000040" />
      {/* vigas laterais (longarinas) */}
      <g stroke={T} strokeWidth={5} strokeLinejoin="round">
        <path d="M24 1000 L24 960 L312 360 L350 360 L350 400 L70 1000 Z" fill="#7a4a28" />
        {degraus.map((_, i) => {
          const x = 44 + i * 29;
          const y = 960 - i * 62;
          return (
            <g key={i}>
              <rect x={x} y={y} width={92} height={14} rx={3} fill="#c78a4c" />
              <rect x={x + 4} y={y + 14} width={14} height={Math.max(8, 1000 - y - 14)} fill="#6a3f20" opacity={0.0} />
              <rect x={x + 2} y={y + 14} width={88} height={40} fill="#5b3a20" strokeWidth={3.5} />
              <path d={`M${x + 10} ${y + 5} h30`} stroke="#e9b87a" strokeWidth={3} />
            </g>
          );
        })}
        {/* corrimão */}
        <path d="M44 880 L300 330" stroke={T} strokeWidth={15} strokeLinecap="round" />
        <path d="M44 880 L300 330" stroke="#c78a4c" strokeWidth={8} strokeLinecap="round" />
        {[0, 1, 2, 3, 4, 5].map((i) => <line key={i} x1={64 + i * 42} y1={840 - i * 90 + 6} x2={64 + i * 42} y2={922 - i * 90 + 18} stroke={T} strokeWidth={7} />)}
      </g>
      {/* alçapão no teto */}
      <g stroke={T} strokeWidth={5} strokeLinejoin="round">
        <rect x={240} y={TETO - 6} width={134} height={22} rx={4} fill="#2a1a0e" />
        {aberta ? (
          <g>
            <rect x={246} y={TETO - 2} width={122} height={30} fill="#fff1c1" />
            <path d={`M246 ${TETO + 6} L222 312 L260 330 L282 ${TETO + 6} Z`} fill="#8a5a30" />
          </g>
        ) : (
          <g>
            <rect x={246} y={TETO - 2} width={122} height={40} rx={4} fill="#7a4a28" />
            <path d={`M246 ${TETO + 10} H368 M246 ${TETO + 24} H368`} strokeWidth={2.5} />
            <rect x={246} y={TETO - 2} width={14} height={40} fill="#4b4f58" />
            <rect x={354} y={TETO - 2} width={14} height={40} fill="#4b4f58" />
          </g>
        )}
      </g>
      {/* cadeado de 4 dígitos */}
      {!aberta && (
        <g transform={`rotate(${Math.sin(frame / 30) * 2} 306 ${TETO + 40})`} stroke={T} strokeWidth={4}>
          <path d={`M306 ${TETO + 36} V${TETO + 56}`} stroke="#9ca3af" strokeWidth={5} />
          <path d={`M287 ${TETO + 66} v-16 a19 19 0 0 1 38 0 v16`} fill="none" stroke="#9ca3af" strokeWidth={8} />
          <rect x={274} y={TETO + 62} width={64} height={46} rx={9} fill="#c99a3b" />
          <rect x={274} y={TETO + 62} width={64} height={12} rx={6} fill="#e7bf63" strokeWidth={0} />
          {[0, 1, 2, 3].map((i) => (
            <g key={i}>
              <rect x={280 + i * 14} y={TETO + 76} width={11} height={22} rx={2.5} fill="#2b1a10" strokeWidth={2} />
              <circle cx={285.5 + i * 14} cy={TETO + 87} r={2.2} fill="#e7d9a8" stroke="none" />
            </g>
          ))}
        </g>
      )}
      {/* lampião e saída */}
      <g stroke={T} strokeWidth={4} strokeLinejoin="round">
        <rect x={6} y={560} width={32} height={26} rx={4} fill="#d8cfa0" />
        <path d="M10 590 h24 M10 598 h24" strokeWidth={2.5} />
      </g>
      <text x={20} y={578} fontFamily="Poppins" fontSize={12} fontWeight={700} textAnchor="middle" fill="#7a2a1a" opacity={0.0}>.</text>
      {/* corda velha e rabisco */}
      <g stroke="#e8e0c0" strokeWidth={3} fill="none" opacity={0.28} strokeLinecap="round">
        <path d="M60 520 l8 -10 l8 10 M92 520 l-6 -12" />
      </g>
      <Teia x={384} y={TETO + 70} s={0.9} flip />
      <Teia x={0} y={TETO + 6} s={0.8} />
      {apagada ? null : <ellipse cx={300} cy={TETO + 70} rx={0} ry={0} />}
    </g>
  );
};

// ---------- sala da dona (em cima) ----------
const Sala: React.FC<{frame: number; trancadas: Area[]}> = ({frame, trancadas}) => {
  const bal = Math.sin(frame / 28) * 5; // cadeira de balanço
  const brilhoRadio = 0.55 + 0.25 * Math.sin(frame / 4) * Math.sin(frame / 9);
  return (
    <g>
      {/* papel de parede florido */}
      <rect x={0} y={0} width={1920} height={250} fill="url(#cp-papel)" />
      <rect x={0} y={0} width={1920} height={250} fill="url(#cp-sala-luz)" />
      {/* rodapé de madeira (lambri) */}
      <rect x={0} y={172} width={1920} height={78} fill="#5a3620" />
      {Array.from({length: 40}).map((_, i) => <line key={i} x1={i * 48 + 24} y1={182} x2={i * 48 + 24} y2={250} stroke={T} strokeWidth={2.5} opacity={0.5} />)}
      <rect x={0} y={168} width={1920} height={12} fill="#8a5a30" stroke={T} strokeWidth={3.5} />
      {/* tapete */}
      <path d="M520 236 H1200 Q1230 236 1220 248 H500 Q490 236 520 236 Z" fill="#8a2f3a" stroke={T} strokeWidth={4} />
      <path d="M540 242 H1180" stroke="#e8c46a" strokeWidth={3} strokeDasharray="12 8" />
      {/* janela com lua */}
      <g stroke={T} strokeWidth={7} strokeLinejoin="round">
        <rect x={90} y={26} width={190} height={142} rx={10} fill="#10204a" />
        <circle cx={226} cy={70} r={20} fill="#fff4cf" strokeWidth={0} />
        <circle cx={234} cy={64} r={17} fill="#10204a" strokeWidth={0} />
        {[[130, 58], [160, 100], [196, 54], [120, 128], [246, 128]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={2.4} fill="#fff" strokeWidth={0} />)}
        <line x1={185} y1={26} x2={185} y2={168} /><line x1={90} y1={97} x2={280} y2={97} />
        <path d="M64 20 Q110 56 100 160 H70 Z" fill="#b84a5a" strokeWidth={5} />
        <path d="M306 20 Q260 56 270 160 H300 Z" fill="#b84a5a" strokeWidth={5} />
      </g>
      <path d="M64 20 H306" stroke={T} strokeWidth={8} />
      {/* relógio de parede + quadros */}
      <g stroke={T} strokeWidth={5}>
        <circle cx={400} cy={80} r={42} fill="#efe6cc" />
        <circle cx={400} cy={80} r={4} fill={T} />
        <line x1={400} y1={80} x2={400 + 22 * Math.cos(frame / 180)} y2={80 + 22 * Math.sin(frame / 180)} />
        <line x1={400} y1={80} x2={400 + 30 * Math.cos(frame / 15)} y2={80 + 30 * Math.sin(frame / 15)} strokeWidth={3} />
        {[0, 1, 2, 3].map((i) => <line key={i} x1={400 + 36 * Math.cos(i * 1.5708)} y1={80 + 36 * Math.sin(i * 1.5708)} x2={400 + 41 * Math.cos(i * 1.5708)} y2={80 + 41 * Math.sin(i * 1.5708)} strokeWidth={3} />)}
      </g>
      <g stroke={T} strokeWidth={5}>
        <g transform="rotate(-5 1620 80)">
          <rect x={1560} y={34} width={130} height={104} rx={4} fill="#a8773f" />
          <rect x={1572} y={46} width={106} height={80} fill="#d8e8c0" strokeWidth={3} />
          <circle cx={1625} cy={80} r={18} fill="#e8c9a0" strokeWidth={3} />
          <path d="M1590 126 Q1625 92 1660 126 Z" fill="#6a4a8a" strokeWidth={3} />
        </g>
        <g transform="rotate(3 1780 70)">
          <rect x={1720} y={34} width={100} height={84} rx={4} fill="#8a5a30" />
          <rect x={1730} y={44} width={80} height={64} fill="#f0e6c8" strokeWidth={3} />
          <path d="M1738 100 L1760 66 L1778 90 L1792 74 L1804 100 Z" fill="#6b8f4e" strokeWidth={2.5} />
        </g>
      </g>
      {/* mesa + rádio de válvula */}
      <g stroke={T} strokeWidth={5} strokeLinejoin="round">
        <rect x={600} y={176} width={230} height={18} rx={4} fill="#a86d3c" />
        <rect x={614} y={194} width={16} height={56} fill="#6b4226" />
        <rect x={800} y={194} width={16} height={56} fill="#6b4226" />
        <rect x={628} y={194} width={170} height={10} fill="#6b4226" stroke="none" />
        {/* rádio */}
        <path d="M640 176 V92 Q640 62 676 62 H756 Q792 62 792 92 V176 Z" fill="#8a5428" />
        <path d="M740 62 H756 Q792 62 792 92 V176 H770 Z" fill="#6b3f1e" stroke="none" />
        <path d="M652 176 V96 Q652 74 676 74 H734 V176 Z" fill="#d8b878" />
        {Array.from({length: 6}).map((_, i) => <line key={i} x1={662} y1={92 + i * 14} x2={726} y2={92 + i * 14} strokeWidth={2.2} opacity={0.55} />)}
        <circle cx={760} cy={104} r={16} fill="#efe6cc" /><line x1={760} y1={104} x2={768} y2={96} strokeWidth={3.5} />
        <circle cx={760} cy={146} r={11} fill="#c99a3b" /><circle cx={760} cy={146} r={4} fill={T} stroke="none" />
        <rect x={744} y={120} width={32} height={10} rx={3} fill="#3a2414" />
        {/* válvulas acesas */}
        <rect x={684} y={34} width={12} height={28} rx={6} fill="#ffb347" opacity={brilhoRadio + 0.2} />
        <rect x={706} y={40} width={12} height={22} rx={6} fill="#ffb347" opacity={brilhoRadio + 0.1} />
        <line x1={782} y1={62} x2={806} y2={20} strokeWidth={3} />
        <circle cx={806} cy={18} r={4} fill="#9ca3af" strokeWidth={2.5} />
        {/* xícara */}
        <path d="M600 176 V160 H626 V176 Z" fill="#efe6cc" strokeWidth={3.5} />
      </g>
      {[0, 1, 2].map((i) => {
        const t = ((frame + i * 18) % 54) / 54;
        return <path key={i} d={`M${706 + i * 10 - t * 3} ${42 - t * 20} q8 -8 0 -16`} stroke="#ffe08a" strokeWidth={2.4} fill="none" opacity={0.6 * (1 - t)} strokeLinecap="round" />;
      })}
      {/* cadeira de balanço com o gato */}
      <g transform={`rotate(${bal} 1020 250)`} stroke={T} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round">
        <path d="M940 250 Q1020 270 1100 250" fill="none" strokeWidth={9} />
        <path d="M960 236 L956 120 M1070 236 L1074 120" stroke="#8a5428" strokeWidth={9} />
        <rect x={946} y={110} width={140} height={18} rx={8} fill="#a86d3c" />
        {[0, 1, 2].map((i) => <line key={i} x1={976 + i * 36} y1={128} x2={976 + i * 36} y2={196} stroke="#8a5428" strokeWidth={8} />)}
        <path d="M950 196 H1084 L1092 226 H942 Z" fill="#b84a5a" />
        <path d="M952 204 H1082" stroke="#e8a0aa" strokeWidth={3} />
        <path d="M962 226 L952 250 M1074 226 L1084 250" stroke="#8a5428" strokeWidth={8} />
        {/* gato gordo dormindo */}
        <ellipse cx={1020} cy={186} rx={42} ry={22} fill="#9aa0aa" />
        <path d="M994 172 q4 10 0 20 M1020 166 q4 12 0 24 M1046 172 q4 10 0 18" stroke="#6a707a" strokeWidth={3} fill="none" />
        <circle cx={1066} cy={176} r={17} fill="#9aa0aa" />
        <path d="M1054 164 L1054 148 L1066 158 Z M1078 164 L1080 148 L1068 158 Z" fill="#9aa0aa" strokeWidth={3.5} />
        <path d="M1060 178 q4 3 8 0 M1070 178 q4 3 7 0" fill="none" strokeWidth={2.4} />
        <path d="M980 190 Q950 198 960 214" fill="none" stroke={T} strokeWidth={9} />
        <path d="M980 190 Q950 198 960 214" fill="none" stroke="#9aa0aa" strokeWidth={4.5} />
      </g>
      {[0, 1].map((i) => {
        const t = ((frame * 0.7 + i * 40) % 80) / 80;
        return <text key={i} x={1096 + t * 22} y={150 - t * 40} fontFamily="Bangers" fontSize={18 + i * 4} fill="#cfe6ff" opacity={0.85 * (1 - t)}>Z</text>;
      })}
      {/* painel de alavancas */}
      <g stroke={T} strokeWidth={5} strokeLinejoin="round">
        <rect x={1240} y={36} width={290} height={132} rx={12} fill="#3d2b1c" />
        <rect x={1252} y={48} width={266} height={108} rx={8} fill="#5a4030" strokeWidth={3} />
        <rect x={1300} y={20} width={170} height={28} rx={6} fill="#c99a3b" strokeWidth={4} />
        <text x={1385} y={42} fontFamily="Bangers" fontSize={20} textAnchor="middle" fill={T} letterSpacing={2}>TRANCAS</text>
        {AREAS.map((a, i) => {
          const t = trancadas.includes(a);
          const cx = 1290 + i * 52;
          const dx = t ? 14 : -14;
          return (
            <g key={a}>
              <rect x={cx - 11} y={120} width={22} height={28} rx={5} fill="#1f1610" strokeWidth={3.5} />
              <line x1={cx} y1={128} x2={cx + dx} y2={78} stroke="#b8bec8" strokeWidth={7} />
              <line x1={cx} y1={128} x2={cx + dx} y2={78} stroke={T} strokeWidth={13} opacity={0.0} />
              <circle cx={cx + dx} cy={74} r={10} fill={t ? '#dc2626' : '#16a34a'} strokeWidth={3.5} />
              <circle cx={cx + dx - 3} cy={71} r={3} fill="#fff" opacity={0.6} stroke="none" />
            </g>
          );
        })}
      </g>
      {/* abajur e luminária pendurada */}
      <line x1={1730} y1={0} x2={1730} y2={150} stroke={T} strokeWidth={0} />
      <g>
        <line x1={420} y1={0} x2={420} y2={0} stroke={T} />
        <line x1={900} y1={0} x2={900} y2={34} stroke={T} strokeWidth={4} />
        <path d="M870 74 Q870 40 900 40 Q930 40 930 74 Z" fill="#e8c46a" stroke={T} strokeWidth={4.5} />
        <circle cx={900} cy={80} r={9} fill="#fff4c2" />
        <circle cx={900} cy={84} r={150} fill="url(#cp-brilho)" opacity={0.35} />
      </g>
      {/* vaso de planta e cesta de tricô */}
      <g stroke={T} strokeWidth={4.5} strokeLinejoin="round">
        <path d="M1590 250 L1598 206 H1650 L1658 250 Z" fill="#b4562a" />
        <path d="M1624 206 Q1596 160 1580 140 M1624 206 Q1640 150 1660 130 M1624 206 Q1624 160 1624 118" stroke="#2d6a34" strokeWidth={9} fill="none" strokeLinecap="round" />
        <path d="M1700 250 Q1700 214 1750 214 Q1800 214 1800 250 Z" fill="#c99a3b" />
        <circle cx={1738} cy={208} r={14} fill="#d94a4a" /><path d="M1744 196 L1790 168" strokeWidth={4} />
      </g>
      <Teia x={0} y={0} s={0.9} />
      <Teia x={1920} y={0} s={1} flip />
    </g>
  );
};

// rato correndo pelo chão, de tempos em tempos (anima pelo frame)
const Rato: React.FC<{frame: number}> = ({frame}) => {
  const ciclo = Math.floor(frame / 330);
  const f = frame % 330;
  if (f > 170) return null;
  const t = f / 170;
  const dir = ciclo % 2 === 0 ? 1 : -1;
  const x = dir > 0 ? -50 + t * 2020 : 1970 - t * 2020;
  const pat = Math.sin(f * 1.3);
  return (
    <g transform={`translate(${x} ${CHAO - 4}) scale(${dir} 1)`} stroke={T} strokeWidth={3} strokeLinejoin="round">
      <path d={`M-22 -10 Q-52 ${-18 + pat * 5} -60 ${-4 + pat * 8}`} fill="none" stroke={T} strokeWidth={5} strokeLinecap="round" />
      <path d={`M-22 -10 Q-52 ${-18 + pat * 5} -60 ${-4 + pat * 8}`} fill="none" stroke="#e8a0a8" strokeWidth={2} strokeLinecap="round" />
      <ellipse cx={0} cy={-14} rx={26} ry={14} fill="#8b8b92" />
      <path d="M12 -26 Q30 -26 36 -14 L40 -10 Q30 -4 12 -2 Z" fill="#9a9aa2" />
      <circle cx={26} cy={-24} r={9} fill="#a8a8b0" /><circle cx={26} cy={-24} r={4.5} fill="#e8a0a8" strokeWidth={1.8} />
      <circle cx={34} cy={-14} r={2.6} fill={T} stroke="none" />
      <circle cx={42} cy={-10} r={3} fill="#e8a0a8" strokeWidth={1.8} />
      <line x1={-10} y1={-2} x2={-10 + pat * 7} y2={0} strokeWidth={4} strokeLinecap="round" />
      <line x1={12} y1={-2} x2={12 - pat * 7} y2={0} strokeWidth={4} strokeLinecap="round" />
    </g>
  );
};

export const CenarioPorao: React.FC<Props> = ({frame, apagadas = [], trancadas = [], inundadas = [], portaAberta = false, destaque = null, luzes}) => {
  const ap = new Set<Area>(apagadas);
  const luz = (a: Area) => (ap.has(a) ? 0 : luzes ? clamp01(luzes[a] ?? 0) : destaque ? (a === destaque ? 1 : 0.3) : 0.75);
  const cores: Record<Area, {cor: string; brilho: string}> = {
    adega: {cor: '#ffc24a', brilho: 'cp-ambar'},
    deposito: {cor: '#ffd37a', brilho: 'cp-brilho'},
    caldeira: {cor: '#ff8a4a', brilho: 'cp-brasa'},
    lavanderia: {cor: '#bfe0ff', brilho: 'cp-lunar'},
    escada: {cor: '#ffd37a', brilho: 'cp-brilho'},
  };
  const posLamp: Record<Area, number> = {adega: 230, deposito: 140, caldeira: 110, lavanderia: 280, escada: 80};
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id="cp-brilho"><stop offset="0%" stopColor="#ffcf7a" stopOpacity={0.8} /><stop offset="45%" stopColor="#f59e0b" stopOpacity={0.2} /><stop offset="100%" stopColor="#f59e0b" stopOpacity={0} /></radialGradient>
        <radialGradient id="cp-ambar"><stop offset="0%" stopColor="#ffb02a" stopOpacity={0.85} /><stop offset="50%" stopColor="#e07a10" stopOpacity={0.22} /><stop offset="100%" stopColor="#e07a10" stopOpacity={0} /></radialGradient>
        <radialGradient id="cp-brasa"><stop offset="0%" stopColor="#ff6a2a" stopOpacity={0.85} /><stop offset="50%" stopColor="#d9301a" stopOpacity={0.22} /><stop offset="100%" stopColor="#d9301a" stopOpacity={0} /></radialGradient>
        <radialGradient id="cp-lunar"><stop offset="0%" stopColor="#bfe0ff" stopOpacity={0.55} /><stop offset="50%" stopColor="#6a9ae0" stopOpacity={0.18} /><stop offset="100%" stopColor="#6a9ae0" stopOpacity={0} /></radialGradient>
        <radialGradient id="cp-fogo"><stop offset="0%" stopColor="#ff7a2a" stopOpacity={0.8} /><stop offset="100%" stopColor="#ff3d00" stopOpacity={0} /></radialGradient>
        <radialGradient id="cp-lua"><stop offset="0%" stopColor="#bfe0ff" stopOpacity={0.5} /><stop offset="100%" stopColor="#bfe0ff" stopOpacity={0} /></radialGradient>
        <radialGradient id="cp-quente" cx="50%" cy="35%" r="65%"><stop offset="0%" stopColor="#ffd98a" stopOpacity={0.75} /><stop offset="55%" stopColor="#ffb04a" stopOpacity={0.3} /><stop offset="100%" stopColor="#ff9a3a" stopOpacity={0} /></radialGradient>
        <linearGradient id="cp-sala-luz" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#000" stopOpacity={0.35} /><stop offset="40%" stopColor="#000" stopOpacity={0} /><stop offset="100%" stopColor="#000" stopOpacity={0.3} /></linearGradient>
        <linearGradient id="cp-agua" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#4a9af0" stopOpacity={0.62} /><stop offset="100%" stopColor="#173a8a" stopOpacity={0.85} /></linearGradient>
        <linearGradient id="cp-raio" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#fff0b0" stopOpacity={0.85} /><stop offset="100%" stopColor="#ffd060" stopOpacity={0} /></linearGradient>
        <linearGradient id="cp-escuro" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#000" stopOpacity={0.5} /><stop offset="35%" stopColor="#000" stopOpacity={0.1} /><stop offset="100%" stopColor="#000" stopOpacity={0.45} /></linearGradient>
        <pattern id="cp-papel" width={96} height={96} patternUnits="userSpaceOnUse">
          <rect width={96} height={96} fill="#7c4a58" />
          <rect width={96} height={96} fill="#00000000" />
          <path d="M0 0 H96 M0 48 H96" stroke="#00000000" />
          <rect x={46} width={4} height={96} fill="#6c3e4c" />
          {[[24, 24, 0], [72, 72, 1]].map(([x, y, k]) => (
            <g key={k} transform={`translate(${x} ${y})`}>
              {[0, 1, 2, 3, 4].map((p) => <ellipse key={p} cx={0} cy={-9} rx={5.5} ry={8} fill="#e8b4a0" transform={`rotate(${p * 72})`} stroke="#4a2a34" strokeWidth={1.2} />)}
              <circle r={4} fill="#f2d070" stroke="#4a2a34" strokeWidth={1.2} />
              <path d="M-18 14 q9 -8 14 2 M4 14 q9 -8 14 2" stroke="#4a8a5a" strokeWidth={3} fill="none" strokeLinecap="round" />
            </g>
          ))}
          <circle cx={72} cy={24} r={2.4} fill="#c98a90" /><circle cx={24} cy={72} r={2.4} fill="#c98a90" />
        </pattern>
        {AREAS.map((a, i) => (
          <clipPath key={a} id={`cp-clip-${a}`}><rect x={i * LARG} y={TETO} width={LARG} height={1080 - TETO} /></clipPath>
        ))}
      </defs>

      {/* terra e rocha por fora (fundo) */}
      <rect x={0} y={0} width={1920} height={1080} fill="#2a1d14" />

      {/* ===== SALA DA DONA ===== */}
      <Sala frame={frame} trancadas={trancadas} />

      {/* ===== ASSOALHO ===== */}
      <rect x={0} y={250} width={1920} height={40} fill="#6a4228" stroke={T} strokeWidth={5} />
      {Array.from({length: 24}).map((_, i) => <line key={i} x1={i * 80 + 20} y1={252} x2={i * 80 + 20} y2={288} stroke={T} strokeWidth={3} opacity={0.7} />)}
      {Array.from({length: 24}).map((_, i) => <circle key={i} cx={i * 80 + 30} cy={262} r={2} fill={T} opacity={0.6} />)}
      {/* grades de ventilação */}
      {[0, 1, 2, 3].map((i) => (
        <g key={i}>
          <rect x={i * LARG + 140} y={254} width={104} height={32} rx={4} fill="#0d0905" stroke="#8a8f98" strokeWidth={4} />
          {Array.from({length: 7}).map((_, j) => <line key={j} x1={i * LARG + 152 + j * 14} y1={256} x2={i * LARG + 152 + j * 14} y2={284} stroke="#a8adb6" strokeWidth={3.5} />)}
          <polygon points={`${i * LARG + 146},286 ${i * LARG + 238},286 ${i * LARG + 262},330 ${i * LARG + 122},330`} fill="#fff1c1" opacity={0.07} />
        </g>
      ))}
      {/* alçapão visto de cima na área da escada fica no interior (desenhado na própria área) */}

      {/* ===== PORÃO (áreas) ===== */}
      {AREAS.map((a, i) => (
        <g key={a} clipPath={`url(#cp-clip-${a})`}>
          <g transform={`translate(${i * LARG} 0)`}>
            {a === 'adega' && <Adega frame={frame} />}
            {a === 'deposito' && <Deposito frame={frame} />}
            {a === 'caldeira' && <Caldeira frame={frame} apagada={ap.has(a)} />}
            {a === 'lavanderia' && <Lavanderia frame={frame} />}
            {a === 'escada' && <Escada frame={frame} aberta={portaAberta} apagada={ap.has(a)} />}
          </g>
        </g>
      ))}

      {/* viga do teto do porão + chão */}
      <rect x={0} y={TETO} width={1920} height={22} fill="#3a2414" stroke={T} strokeWidth={5} />
      {Array.from({length: 24}).map((_, i) => <circle key={i} cx={i * 80 + 40} cy={TETO + 11} r={3} fill="#c9a36b" opacity={0.6} />)}
      <rect x={0} y={CHAO} width={1920} height={42} fill="#6a4a30" stroke={T} strokeWidth={5} />
      {Array.from({length: 40}).map((_, i) => <line key={i} x1={i * 48 + 24} y1={CHAO} x2={i * 48 + 24} y2={CHAO + 42} stroke={T} strokeWidth={2.5} opacity={0.6} />)}
      <rect x={0} y={CHAO + 42} width={1920} height={38} fill="#5b524a" stroke={T} strokeWidth={5} />
      {Array.from({length: 22}).map((_, i) => (
        <ellipse key={i} cx={i * 90 + 30} cy={CHAO + 62} rx={40} ry={13} fill={i % 2 ? '#6e655b' : '#7d7268'} stroke={T} strokeWidth={3.5} />
      ))}
      {/* terra com pedras na base */}
      <rect x={0} y={CHAO + 80} width={1920} height={0} fill="#2a1d14" />

      {/* divisórias entre as áreas (postes grossos de madeira) */}
      {[1, 2, 3, 4].map((i) => (
        <g key={i} stroke={T} strokeWidth={5} strokeLinejoin="round">
          <rect x={i * LARG - 14} y={TETO + 22} width={28} height={CHAO - TETO - 22} rx={3} fill="#4a2c18" />
          <rect x={i * LARG - 14} y={TETO + 22} width={10} height={CHAO - TETO - 22} fill="#6b4226" stroke="none" />
          <path d={`M${i * LARG - 34} ${TETO + 22} h68 l-8 30 h-52 Z`} fill="#5e3d24" />
          <circle cx={i * LARG} cy={600} r={3} fill="#c9a36b" stroke="none" />
          <circle cx={i * LARG} cy={820} r={3} fill="#c9a36b" stroke="none" />
        </g>
      ))}
      {/* bordas laterais (terra e pedra) */}
      <rect x={0} y={TETO} width={14} height={CHAO - TETO + 80} fill="#3a2a1e" stroke={T} strokeWidth={4} />
      <rect x={1906} y={TETO} width={14} height={CHAO - TETO + 80} fill="#3a2a1e" stroke={T} strokeWidth={4} />

      {/* lampiões */}
      {AREAS.map((a, i) => (
        <Lampiao key={a} x={i * LARG + posLamp[a]} y={346} frame={frame} seed={i * 1.7 + 0.5} apagado={ap.has(a)} cor={cores[a].cor} brilho={cores[a].brilho} />
      ))}

      {/* placas de madeira com o nome de cada área */}
      {AREAS.map((a, i) => {
        const cx = i * LARG + 192;
        const sw = Math.sin(frame / 34 + i * 1.3) * 1.2;
        return (
          <g key={a} transform={`rotate(${((i % 2 ? 1.2 : -1.2) + sw).toFixed(2)} ${cx} 318)`}>
            <line x1={cx - 80} y1={TETO + 20} x2={cx - 80} y2={304} stroke={T} strokeWidth={4} />
            <line x1={cx + 80} y1={TETO + 20} x2={cx + 80} y2={304} stroke={T} strokeWidth={4} />
            <rect x={cx - 128} y={300} width={256} height={58} rx={9} fill="#f0d49a" stroke={T} strokeWidth={6} />
            <path d={`M${cx - 120} 310 H${cx + 120}`} stroke="#fff0c8" strokeWidth={3} opacity={0.9} />
            <path d={`M${cx - 120} 349 H${cx + 120}`} stroke="#b8894a" strokeWidth={3} opacity={0.7} />
            <circle cx={cx - 114} cy={329} r={4.5} fill={T} />
            <circle cx={cx + 114} cy={329} r={4.5} fill={T} />
            <text x={cx} y={346} textAnchor="middle" fontFamily="Bangers" fontSize={42} letterSpacing={2} fill="#2a1408" textLength={({escada: 218, lavanderia: 206, deposito: 176, caldeira: 168} as Partial<Record<Area, number>>)[a]} lengthAdjust="spacingAndGlyphs">
              {NOME_AREA[a]}
            </text>
          </g>
        );
      })}

      {/* rato */}
      <Rato frame={frame} />

      {/* sombra geral do porão (chapada e suave; bem mais leve na v5) */}
      <rect x={0} y={TETO} width={1920} height={CHAO - TETO + 80} fill="url(#cp-escuro)" opacity={0.5} />
      {/* luz de lampião nos cômodos ocupados; escuro só nos vazios */}
      {AREAS.map((a, i) => {
        const l = luz(a);
        const fl = chama(frame, i * 1.7 + 0.5);
        return (
          <g key={`luz-${a}`}>
            {l < 0.99 ? <rect x={i * LARG} y={TETO} width={LARG} height={CHAO - TETO + 80} fill="#05030a" opacity={0.58 * (1 - l)} /> : null}
            {l > 0.01 ? <ellipse cx={i * LARG + LARG / 2} cy={600} rx={290} ry={420} fill="url(#cp-quente)" opacity={0.6 * l * (0.92 + 0.08 * fl)} style={{mixBlendMode: 'screen'}} /> : null}
          </g>
        );
      })}

      {/* luz dourada da porta aberta */}
      {portaAberta && (
        <g>
          <polygon points={`${4 * LARG + 250},${TETO + 10} ${4 * LARG + 360},${TETO + 10} ${4 * LARG + 470},${CHAO} ${4 * LARG - 40},${CHAO}`} fill="url(#cp-raio)" opacity={0.75 + 0.1 * Math.sin(frame / 10)} />
          <circle cx={4 * LARG + 310} cy={TETO + 30} r={230} fill="url(#cp-brilho)" opacity={1} />
          <rect x={4 * LARG + 246} y={TETO - 4} width={122} height={30} fill="#fff6cf" />
          {[0, 1, 2, 3, 4, 5].map((k) => (
            <circle key={k} cx={4 * LARG + 200 + ruido(k + 4) * 160 + Math.sin(frame / 25 + k) * 8} cy={TETO + 80 + ((ruido(k) * 600 + frame * (0.6 + ruido(k + 1))) % 600)} r={3} fill="#fff6c8" opacity={0.7} />
          ))}
        </g>
      )}

      {/* áreas apagadas (escuras, com brilho fraquinho de olhos de rato) */}
      {AREAS.map((a, i) =>
        ap.has(a) ? (
          <g key={a}>
            <rect x={i * LARG} y={TETO} width={LARG} height={CHAO - TETO + 80} fill="#03050c" opacity={0.82} />
            <g opacity={0.85}>
              <circle cx={i * LARG + 90 + ruido(i + 40) * 200} cy={CHAO - 30} r={3.4} fill="#ff4a3a" opacity={Math.sin(frame / 6 + i) > -0.8 ? 1 : 0} />
              <circle cx={i * LARG + 104 + ruido(i + 40) * 200} cy={CHAO - 30} r={3.4} fill="#ff4a3a" opacity={Math.sin(frame / 6 + i) > -0.8 ? 1 : 0} />
            </g>
          </g>
        ) : null,
      )}

      {/* água (inundadas) */}
      {inundadas.map((a) => {
        const i = AREAS.indexOf(a);
        const x0 = i * LARG;
        const o1 = Math.sin(frame / 9) * 6;
        const o2 = Math.sin(frame / 7 + 2) * 5;
        const topo = 790;
        const onda = (o: number, ph: number) =>
          `M${x0} ${topo + o} ` + Array.from({length: 8}).map((_, k) => `q${24} ${(k % 2 ? 1 : -1) * 12 + ph} ${48} 0`).join(' ') + ` V${CHAO + 80} H${x0} Z`;
        return (
          <g key={a}>
            <path d={onda(o1, 0)} fill="url(#cp-agua)" />
            <path d={`M${x0} ${topo + o2 + 18} ` + Array.from({length: 8}).map((_, k) => `q24 ${(k % 2 ? -1 : 1) * 8} 48 0`).join(' ')} fill="none" stroke="#bfe0ff" strokeWidth={4} opacity={0.7} strokeLinecap="round" />
            <path d={`M${x0} ${topo + o1} ` + Array.from({length: 8}).map((_, k) => `q24 ${(k % 2 ? 1 : -1) * 12} 48 0`).join(' ')} fill="none" stroke={T} strokeWidth={4} opacity={0.8} />
            {[0, 1, 2, 3, 4].map((k) => {
              const t = ((frame + k * 17) % 80) / 80;
              return <circle key={k} cx={x0 + 40 + k * 70 + Math.sin(t * 6 + k) * 8} cy={CHAO - t * 190} r={4 + (k % 3) * 2} fill="none" stroke="#e0f0ff" strokeWidth={2.5} opacity={0.7 * (1 - t)} />;
            })}
          </g>
        );
      })}

      {/* trancadas: tábuas pregadas e corrente */}
      {trancadas.map((a) => {
        const i = AREAS.indexOf(a);
        const x0 = i * LARG;
        return (
          <g key={a} stroke={T} strokeWidth={5} strokeLinejoin="round">
            {[[420, -9], [620, 7], [820, -6]].map(([y, r], k) => (
              <g key={k} transform={`rotate(${r} ${x0 + LARG / 2} ${y})`}>
                <rect x={x0 + 8} y={y - 28} width={LARG - 16} height={56} rx={4} fill={k % 2 ? '#8a5a30' : '#7a4a28'} />
                <path d={`M${x0 + 20} ${y - 8} H${x0 + LARG - 30}`} strokeWidth={2.5} opacity={0.45} />
                <ellipse cx={x0 + 120 + k * 30} cy={y + 8} rx={7} ry={4} fill="none" strokeWidth={2.2} opacity={0.5} />
                {[26, LARG - 26].map((dx) => (
                  <g key={dx}><circle cx={x0 + dx} cy={y} r={6} fill="#9ca3af" /><line x1={x0 + dx - 4} y1={y - 4} x2={x0 + dx + 4} y2={y + 4} strokeWidth={2} /></g>
                ))}
              </g>
            ))}
            <path d={`M${x0 + 20} 330 Q${x0 + LARG / 2} 600 ${x0 + LARG - 20} 900`} fill="none" stroke={T} strokeWidth={13} />
            <path d={`M${x0 + 20} 330 Q${x0 + LARG / 2} 600 ${x0 + LARG - 20} 900`} fill="none" stroke="#a8adb6" strokeWidth={7} strokeDasharray="14 7" />
            <g transform={`translate(${x0 + LARG / 2} 620)`}>
              <path d="M-14 -10 v-16 a14 14 0 0 1 28 0 v16" fill="none" stroke="#9ca3af" strokeWidth={7} />
              <rect x={-24} y={-14} width={48} height={40} rx={7} fill="#c99a3b" />
              <circle cx={0} cy={4} r={5} fill={T} stroke="none" />
            </g>
          </g>
        );
      })}

      {/* destaque: escurece as outras áreas */}
      {/* destaque: sem `luzes`, a luz acima já escurece as outras áreas */}

      {/* poeira no ar */}
      {Array.from({length: 46}).map((_, i) => {
        const x = (ruido(i) * 1920 + frame * (0.2 + ruido(i + 9) * 0.4)) % 1920;
        const y = TETO + 50 + ((ruido(i + 3) * 640 + Math.sin(frame / 30 + i) * 12) % 640);
        return <circle key={i} cx={x} cy={y} r={1.5 + ruido(i + 5) * 2.2} fill="#ffe9b0" opacity={0.28} />;
      })}
    </svg>
  );
};
