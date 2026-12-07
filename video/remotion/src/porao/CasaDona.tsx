// Close da sala da dona da casa (a vilã), em cima do porão. 1920x1080.
import React from 'react';
import {TRACO, LINHA, LINHA_FINA, W, H, ruido, chama} from './estilo';

export type PropsCasa = {
  frame: number;
  radioAtivo?: boolean;
  trancadas?: string[];
  apagadas?: string[];
  jogandoBilhete?: boolean;
  enfurecida?: boolean;
  balanco?: number; // ângulo (graus) da cadeira de balanço; sem isso, balanço suave padrão
  alavanca?: number; // 0..1: alavancas das áreas trancadas descendo agora (1 = já trancadas)
  armadas?: string[]; // áreas com armadilha: alavanca até o meio, luz amarela piscando e plaquinha ARMADA
  arma?: number; // 0..1: alavancas das áreas armadas indo para o meio agora (1 = já armadas)
};

// Onde a dona fica: sentada na cadeira de balanço (x = centro, y = chão sob a cadeira, altura = da pessoa sentada)
export const VAGA_DONA = {x: 1330, y: 905, altura: 470};

const AREAS = ['adega', 'deposito', 'caldeira', 'lavanderia', 'escada'];
const NOMES = ['ADEGA', 'DEPÓSITO', 'CALDEIRA', 'LAVANDERIA', 'ESCADA'];
const CHAO_Y = 820;

const Defs: React.FC = () => (
  <defs>
    <radialGradient id="casa-lamp" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stopColor="#ffd37a" stopOpacity="0.7" />
      <stop offset="100%" stopColor="#ffd37a" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="casa-lua" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stopColor="#dfe8ff" stopOpacity="0.55" />
      <stop offset="100%" stopColor="#dfe8ff" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="casa-vig" cx="50%" cy="50%" r="70%">
      <stop offset="55%" stopColor="#0d0505" stopOpacity="0" />
      <stop offset="100%" stopColor="#0d0505" stopOpacity="0.65" />
    </radialGradient>
    <radialGradient id="casa-radio" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stopColor="#ffb347" stopOpacity="0.8" />
      <stop offset="100%" stopColor="#ffb347" stopOpacity="0" />
    </radialGradient>
    <pattern id="casa-flor" x="0" y="0" width="90" height="90" patternUnits="userSpaceOnUse">
      <rect width="90" height="90" fill="#a8896a" />
      <circle cx="22" cy="22" r="9" fill="#b9777a" opacity="0.7" />
      <circle cx="22" cy="22" r="3" fill="#d9c48a" />
      <circle cx="67" cy="67" r="9" fill="#b9777a" opacity="0.7" />
      <circle cx="67" cy="67" r="3" fill="#d9c48a" />
      <path d="M45 8 q8 12 0 24 q-8 -12 0 -24 M45 58 q8 12 0 24 q-8 -12 0 -24" fill="#7b8f62" opacity="0.6" />
      <path d="M0 45 H90" stroke="#8d6f52" strokeWidth="2" opacity="0.4" />
    </pattern>
  </defs>
);

const Janela: React.FC<{frame: number}> = ({frame}) => (
  <g>
    <rect x={80} y={140} width={310} height={400} rx={14} fill="#6b4a2c" stroke={TRACO} strokeWidth={LINHA} />
    <rect x={100} y={160} width={270} height={360} rx={8} fill="#17213f" stroke={TRACO} strokeWidth={LINHA_FINA} />
    {Array.from({length: 18}).map((_, i) => (
      <circle key={i} cx={110 + ruido(i) * 250} cy={170 + ruido(i + 40) * 150} r={1.5 + ruido(i + 9) * 1.6} fill="#fff" opacity={0.5 + 0.5 * Math.abs(Math.sin(frame / 10 + i))} />
    ))}
    <circle cx={290} cy={250} r={110} fill="url(#casa-lua)" />
    <circle cx={290} cy={250} r={46} fill="#f4f1d8" stroke="#cfc9a0" strokeWidth={3} />
    <circle cx={275} cy={240} r={9} fill="#d8d3ae" />
    <circle cx={302} cy={266} r={6} fill="#d8d3ae" />
    {/* silhueta de árvores secas */}
    <path d="M100 520 V430 l30 -40 l10 20 l25 -50 l8 30 l22 -20 V520 Z" fill="#0b1226" />
    <path d="M310 520 V440 l20 -30 l8 20 l22 -35 V520 Z" fill="#0b1226" />
    <rect x={100} y={335} width={270} height={10} fill="#6b4a2c" stroke={TRACO} strokeWidth={3} />
    <rect x={231} y={160} width={10} height={360} fill="#6b4a2c" stroke={TRACO} strokeWidth={3} />
    <rect x={64} y={525} width={342} height={26} rx={8} fill="#8a5c34" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
    {/* cortina de renda */}
    <path d="M70 130 H225 Q200 330 215 520 H90 Z" fill="#efe3c8" opacity={0.85} stroke={TRACO} strokeWidth={LINHA_FINA} />
    <path d="M395 130 H250 Q275 330 260 520 H380 Z" fill="#efe3c8" opacity={0.85} stroke={TRACO} strokeWidth={LINHA_FINA} />
    {Array.from({length: 7}).map((_, i) => (
      <g key={i} fill="none" stroke="#c9b88f" strokeWidth={2.5}>
        <circle cx={115 + (i % 2) * 40} cy={200 + i * 45} r={11} />
        <circle cx={330 + (i % 2) * 20} cy={200 + i * 45} r={11} />
      </g>
    ))}
    <rect x={55} y={118} width={360} height={16} rx={8} fill="#4a2c18" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
  </g>
);

const Fogao: React.FC<{frame: number; furia: boolean}> = ({frame, furia}) => {
  const f = chama(frame, 2);
  return (
    <g>
      <rect x={512} y={150} width={44} height={400} fill="#3b3d44" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
      <rect x={502} y={300} width={64} height={14} fill="#51545c" stroke={TRACO} strokeWidth={3} />
      <path d="M440 560 H640 Q665 560 665 585 V840 H415 V585 Q415 560 440 560 Z" fill="#4b4f58" stroke={TRACO} strokeWidth={LINHA} />
      <rect x={400} y={540} width={280} height={34} rx={10} fill="#5e626c" stroke={TRACO} strokeWidth={LINHA} />
      <rect x={410} y={548} width={150} height={7} rx={3} fill="#7b818c" />
      <path d="M455 640 H625 V800 H455 Z" fill="#20130c" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
      <circle cx={540} cy={760} r={120 * f} fill="url(#casa-lamp)" opacity={0.7} />
      <path d={`M490 800 Q500 ${720 - 25 * f} 520 ${745} Q535 ${690 - 30 * f} 555 745 Q580 ${715 - 20 * f} 590 800 Z`} fill="#ff6a2a" stroke={TRACO} strokeWidth={3} />
      <path d={`M515 800 Q525 ${750 - 12 * f} 540 770 Q555 ${745 - 10 * f} 565 800 Z`} fill="#ffd37a" />
      <path d="M455 640 V800 M495 640 V800 M535 640 V800 M575 640 V800 M625 640 V800" stroke="#2b1a10" strokeWidth={4} opacity={0.6} />
      <circle cx={430} cy={620} r={8} fill="#c99a3b" stroke={TRACO} strokeWidth={3} />
      <circle cx={430} cy={655} r={8} fill="#c99a3b" stroke={TRACO} strokeWidth={3} />
      {/* panela com vapor */}
      <path d="M455 520 H535 L530 565 H460 Z" fill="#8c929c" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
      <rect x={440} y={505} width={110} height={16} rx={8} fill="#7b818c" stroke={TRACO} strokeWidth={LINHA_FINA} />
      <path d="M432 528 h-25 M552 528 h25" stroke={TRACO} strokeWidth={6} strokeLinecap="round" />
      {[0, 1, 2].map((i) => {
        const t = ((frame + i * 20) % 60) / 60;
        return <path key={i} d={`M${490 + i * 14} ${500 - t * 70} q10 -14 0 -26 q-10 -14 0 -26`} stroke="#f3e6c4" strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.7 * (1 - t)} />;
      })}
    </g>
  );
};

const Retrato: React.FC<{x: number; y: number; rot: number; w?: number; h?: number}> = ({x, y, rot, w = 170, h = 210}) => (
  <g transform={`rotate(${rot} ${x + w / 2} ${y})`}>
    <line x1={x + w / 2} y1={y - 60} x2={x + 15} y2={y} stroke={TRACO} strokeWidth={2.5} />
    <line x1={x + w / 2} y1={y - 60} x2={x + w - 15} y2={y} stroke={TRACO} strokeWidth={2.5} />
    <rect x={x} y={y} width={w} height={h} rx={8} fill="#8a5c34" stroke={TRACO} strokeWidth={LINHA} />
    <rect x={x + 14} y={y + 14} width={w - 28} height={h - 28} fill="#d8c59c" stroke={TRACO} strokeWidth={3} />
    {[0.25, 0.5, 0.75].map((p, i) => (
      <g key={i}>
        <circle cx={x + 14 + (w - 28) * p} cy={y + 85 - (i === 1 ? 14 : 0)} r={17} fill="#e8d6b0" stroke="#5a4630" strokeWidth={3} />
        <rect x={x + 14 + (w - 28) * p - 20} y={y + 105 - (i === 1 ? 14 : 0)} width={40} height={60} rx={14} fill="#6a5238" />
        {/* rosto riscado */}
        <path d={`M${x + 14 + (w - 28) * p - 14} ${y + 70 - (i === 1 ? 14 : 0)} L${x + 14 + (w - 28) * p + 14} ${y + 100 - (i === 1 ? 14 : 0)} M${x + 14 + (w - 28) * p + 14} ${y + 70 - (i === 1 ? 14 : 0)} L${x + 14 + (w - 28) * p - 14} ${y + 100 - (i === 1 ? 14 : 0)}`} stroke="#b01818" strokeWidth={5} strokeLinecap="round" />
      </g>
    ))}
  </g>
);

const Cuco: React.FC<{frame: number}> = ({frame}) => {
  const bal = Math.sin(frame / 8) * 9;
  const sai = frame % 150 > 125; // passarinho pula na hora cheia
  return (
    <g>
      <path d="M1010 140 L1075 80 L1140 140 Z" fill="#7a4a28" stroke={TRACO} strokeWidth={LINHA} strokeLinejoin="round" />
      <rect x={1020} y={140} width={110} height={190} rx={8} fill="#8a5c34" stroke={TRACO} strokeWidth={LINHA} />
      <rect x={1052} y={160} width={46} height={40} rx={20} fill="#20130c" stroke={TRACO} strokeWidth={3} />
      {sai && (
        <g>
          <ellipse cx={1075} cy={182} rx={17} ry={13} fill="#d8b04a" stroke={TRACO} strokeWidth={3} />
          <path d="M1090 178 L1108 184 L1090 188 Z" fill="#ff7a2a" stroke={TRACO} strokeWidth={2} />
          <circle cx={1081} cy={178} r={3} fill={TRACO} />
        </g>
      )}
      <circle cx={1075} cy={250} r={36} fill="#f3e6c4" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
      <path d="M1075 250 V225 M1075 250 L1093 258" stroke={TRACO} strokeWidth={4} strokeLinecap="round" />
      {[...Array(12)].map((_, i) => (
        <circle key={i} cx={1075 + 29 * Math.sin((i * Math.PI) / 6)} cy={250 - 29 * Math.cos((i * Math.PI) / 6)} r={2} fill={TRACO} />
      ))}
      <line x1={1075} y1={330} x2={1075 + bal * 0.4} y2={405} stroke={TRACO} strokeWidth={3} />
      <circle cx={1075 + bal} cy={420} r={20} fill="#c99a3b" stroke={TRACO} strokeWidth={4} />
      <line x1={1040} y1={330} x2={1040} y2={370} stroke={TRACO} strokeWidth={3} />
      <path d="M1040 370 l-14 28 l28 0 Z" fill="#6a8a3a" stroke={TRACO} strokeWidth={3} />
    </g>
  );
};

const Painel: React.FC<{frame: number; trancadas: string[]; apagadas: string[]; furia: boolean; alavanca?: number; armadas?: string[]; arma?: number}> = ({
  frame, trancadas, apagadas, furia, alavanca = 1, armadas = [], arma = 1,
}) => (
  <g>
    <rect x={1160} y={110} width={420} height={330} rx={14} fill="#5b3a22" stroke={TRACO} strokeWidth={LINHA} />
    <rect x={1175} y={125} width={390} height={300} rx={8} fill="#3d2a1c" stroke={TRACO} strokeWidth={3} />
    <rect x={1250} y={90} width={240} height={40} rx={8} fill="#c99a3b" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
    <text x={1370} y={120} textAnchor="middle" fontFamily="Bangers" fontSize={30} fill={TRACO} letterSpacing={2}>CONTROLE</text>
    {AREAS.map((a, i) => {
      const x = 1215 + i * 77;
      const tr0 = trancadas.includes(a);
      const ar0 = !tr0 && armadas.includes(a);
      const pa = ar0 ? Math.max(0, Math.min(1, arma)) : 0;
      const desce = tr0 ? Math.max(0, Math.min(1, alavanca)) : ar0 ? 0.5 * pa : 0;
      const tr = tr0 && desce > 0.55;
      const ar = ar0 && pa > 0.55;
      const ap = apagadas.includes(a);
      const yAl = 262 + (365 - 262) * desce;
      const luz = tr ? '#e02020' : ar ? '#facc15' : ap ? '#2a2a2a' : '#46d36a';
      const brilha = tr || ar || !ap;
      const piscar = tr ? 0.75 + 0.25 * Math.sin(frame / 4 + i) : ar ? 0.55 + 0.45 * Math.sin(frame / 2.5 + i) : 1;
      return (
        <g key={a}>
          <rect x={x - 33} y={140} width={66} height={38} rx={5} fill="#f3e6c4" stroke={TRACO} strokeWidth={3} />
          <text x={x} y={165} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fontSize={NOMES[i].length > 7 ? 9.5 : 13} fill={TRACO}>{NOMES[i]}</text>
          {brilha && <circle cx={x} cy={208} r={30} fill={luz} opacity={0.35 * piscar} />}
          <circle cx={x} cy={208} r={16} fill={luz} stroke={TRACO} strokeWidth={4} opacity={ap && !tr ? 1 : piscar} />
          {brilha && <circle cx={x - 5} cy={203} r={4} fill="#fff" opacity={0.7} />}
          <rect x={x - 6} y={240} width={12} height={150} rx={6} fill="#20130c" stroke={TRACO} strokeWidth={3} />
          {/* alavanca: cima = livre, baixo = trancado */}
          <g>
            <line x1={x} y1={315} x2={x} y2={yAl} stroke="#9aa0ab" strokeWidth={9} strokeLinecap="round" />
            <circle cx={x} cy={yAl + (yAl > 315 ? 7 : -7)} r={14} fill={tr ? '#c42020' : ar ? '#f59e0b' : '#d8a21e'} stroke={TRACO} strokeWidth={4} />
            {tr0 && desce > 0 && desce < 1 ? <circle cx={x} cy={yAl} r={30} fill="none" stroke="#fff1c4" strokeWidth={5} opacity={1 - desce} /> : null}
            {ar0 && pa > 0 && pa < 1 ? <circle cx={x} cy={yAl} r={30} fill="none" stroke="#fde047" strokeWidth={5} opacity={1 - pa} /> : null}
            <circle cx={x} cy={315} r={9} fill="#4b4f58" stroke={TRACO} strokeWidth={3} />
          </g>
          {ar ? (
            <g transform={`translate(${x} 234) rotate(-7)`}>
              <rect x={-36} y={-13} width={72} height={26} rx={5} fill="#facc15" stroke={TRACO} strokeWidth={3} />
              <text x={0} y={7} textAnchor="middle" fontFamily="Bangers" fontSize={19} fill={TRACO} letterSpacing={1}>ARMADA</text>
            </g>
          ) : null}
        </g>
      );
    })}
  </g>
);

const Radio: React.FC<{frame: number; ativo: boolean}> = ({frame, ativo}) => (
  <g transform={ativo ? `translate(${Math.sin(frame * 2.3) * 1.6} ${Math.cos(frame * 2.9) * 1.2})` : undefined}>
    {/* mesinha */}
    <path d="M1590 640 H1880 V672 H1590 Z" fill="#8a5c34" stroke={TRACO} strokeWidth={LINHA} />
    <path d="M1610 672 V880 M1860 672 V880" stroke={TRACO} strokeWidth={22} strokeLinecap="round" />
    <path d="M1610 672 V880 M1860 672 V880" stroke="#7a4a28" strokeWidth={12} strokeLinecap="round" />
    <rect x={1640} y={700} width={190} height={14} rx={4} fill="#6a3f20" stroke={TRACO} strokeWidth={3} />
    {/* toalhinha de crochê */}
    <path d="M1610 646 q10 20 20 0 q10 20 20 0 q10 20 20 0 q10 20 20 0" fill="none" stroke="#efe3c8" strokeWidth={5} />
    {/* corpo do rádio */}
    <rect x={1625} y={410} width={235} height={232} rx={26} fill="#7a4a28" stroke={TRACO} strokeWidth={LINHA + 1} />
    <rect x={1637} y={422} width={30} height={208} rx={14} fill="#a86d3c" opacity={0.6} />
    {/* alto-falante */}
    <rect x={1655} y={440} width={110} height={140} rx={14} fill="#d8c59c" stroke={TRACO} strokeWidth={4} />
    {Array.from({length: 9}).map((_, i) => (
      <line key={i} x1={1668} y1={455 + i * 14} x2={1752} y2={455 + i * 14} stroke="#8a7550" strokeWidth={4} strokeLinecap="round" />
    ))}
    {/* mostrador */}
    <rect x={1655} y={590} width={110} height={36} rx={8} fill={ativo ? '#ffcf70' : '#5a4630'} stroke={TRACO} strokeWidth={4} />
    <line x1={1672} y1={598} x2={1672} y2={618} stroke={TRACO} strokeWidth={2} opacity={0.5} />
    <line x1={1710} y1={598} x2={1710} y2={618} stroke={TRACO} strokeWidth={2} opacity={0.5} />
    <line x1={1740} y1={598} x2={1740} y2={618} stroke={TRACO} strokeWidth={2} opacity={0.5} />
    <line x1={1672 + (ativo ? 22 + 10 * Math.sin(frame / 20) : 5)} y1={594} x2={1672 + (ativo ? 22 + 10 * Math.sin(frame / 20) : 5)} y2={622} stroke="#c42020" strokeWidth={3} />
    {/* botões */}
    <circle cx={1805} cy={465} r={20} fill="#c99a3b" stroke={TRACO} strokeWidth={4} />
    <line x1={1805} y1={465} x2={1815} y2={452} stroke={TRACO} strokeWidth={3} />
    <circle cx={1805} cy={540} r={20} fill="#c99a3b" stroke={TRACO} strokeWidth={4} />
    <line x1={1805} y1={540} x2={1793} y2={528} stroke={TRACO} strokeWidth={3} />
    <circle cx={1805} cy={600} r={9} fill={ativo ? '#ff3a2a' : '#4a2c18'} stroke={TRACO} strokeWidth={3} />
    {/* antena */}
    <path d="M1830 410 L1895 300 M1830 410 L1780 290" stroke={TRACO} strokeWidth={5} strokeLinecap="round" />
    <circle cx={1895} cy={300} r={6} fill="#c99a3b" stroke={TRACO} strokeWidth={3} />
    <circle cx={1780} cy={290} r={6} fill="#c99a3b" stroke={TRACO} strokeWidth={3} />
    {ativo && (
      <g>
        <circle cx={1710} cy={560} r={150 + 25 * Math.sin(frame / 3)} fill="url(#casa-radio)" />
        {/* alto-falante pulsando */}
        <rect x={1655} y={440} width={110} height={140} rx={14} fill="#ffcf70" opacity={0.18 + 0.18 * Math.abs(Math.sin(frame / 2.3))} />
        {[0, 1, 2, 3, 4].map((i) => {
          const t = ((frame + i * 6) % 30) / 30;
          const r = 24 + t * 190;
          return (
            <g key={i} opacity={1 - t}>
              <path d={`M${1625 - r * 0.25} ${510 - r} A${r} ${r} 0 0 0 ${1625 - r * 0.25} ${510 + r}`} fill="none" stroke={TRACO} strokeWidth={13 - t * 6} strokeLinecap="round" />
              <path d={`M${1625 - r * 0.25} ${510 - r} A${r} ${r} 0 0 0 ${1625 - r * 0.25} ${510 + r}`} fill="none" stroke={i % 2 ? '#ff9a3d' : '#ffd37a'} strokeWidth={8 - t * 4} strokeLinecap="round" />
            </g>
          );
        })}
        {[0, 1, 2].map((i) => {
          const t = ((frame + i * 8) % 24) / 24;
          const r = 20 + t * 120;
          return <path key={i} d={`M${1860 + r * 0.2} ${520 - r * 0.8} A${r} ${r} 0 0 1 ${1860 + r * 0.2} ${520 + r * 0.8}`} fill="none" stroke="#ffd37a" strokeWidth={7 - t * 4} strokeLinecap="round" opacity={1 - t} />;
        })}
        {[0, 1, 2, 3, 4, 5].map((i) => {
          const t = ((frame * 1.6 + i * 10) % 60) / 60;
          return <circle key={i} cx={1680 + ruido(i) * 120} cy={420 - t * 120} r={5} fill="#ffd37a" opacity={1 - t} />;
        })}
        {/* faísca na antena */}
        {frame % 8 < 4 ? <path d="M1895 300 l14 -18 l-6 14 l16 -10" fill="none" stroke="#fff1c4" strokeWidth={4} strokeLinecap="round" /> : null}
      </g>
    )}
  </g>
);

const Gato: React.FC<{frame: number}> = ({frame}) => {
  const resp = Math.sin(frame / 14) * 5;
  const rab = Math.sin(frame / 18) * 10;
  return (
    <g transform="translate(810 975)">
      <ellipse cx={0} cy={0} rx={105} ry={22} fill={TRACO} opacity={0.3} />
      <path d={`M60 -15 Q130 -20 ${125 + rab} -75`} fill="none" stroke={TRACO} strokeWidth={30} strokeLinecap="round" />
      <path d={`M60 -15 Q130 -20 ${125 + rab} -75`} fill="none" stroke="#e08a3a" strokeWidth={20} strokeLinecap="round" />
      <ellipse cx={0} cy={-45 - resp * 0.3} rx={88} ry={55 + resp * 0.5} fill="#e08a3a" stroke={TRACO} strokeWidth={LINHA} />
      <path d="M-40 -85 q10 25 0 45 M0 -98 q10 25 0 50 M40 -85 q10 25 0 45" stroke="#b5622a" strokeWidth={9} fill="none" strokeLinecap="round" />
      <ellipse cx={-55} cy={-12} rx={30} ry={17} fill="#f2a95c" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
      <ellipse cx={-52} cy={-84} rx={44} ry={38} fill="#e08a3a" stroke={TRACO} strokeWidth={LINHA} transform="translate(-30 20)" />
      <path d="M-120 -80 l5 -38 l28 20 Z M-66 -96 l22 -34 l8 40 Z" fill="#e08a3a" stroke={TRACO} strokeWidth={LINHA_FINA + 1} strokeLinejoin="round" />
      <path d="M-112 -52 q8 6 16 0 M-76 -52 q8 6 16 0" stroke={TRACO} strokeWidth={4} fill="none" strokeLinecap="round" />
      <path d="M-98 -38 l6 6 l6 -6 Z" fill="#f08a8a" stroke={TRACO} strokeWidth={2} />
      <path d="M-125 -42 h-30 M-125 -34 l-28 8 M-65 -42 h30 M-65 -34 l28 8" stroke={TRACO} strokeWidth={2} />
      {[0, 1].map((i) => {
        const t = ((frame + i * 30) % 60) / 60;
        return <text key={i} x={-40 + i * 25 + t * 20} y={-130 - t * 60} fontFamily="Bangers" fontSize={26 + i * 6} fill="#cfd8ff" opacity={1 - t} stroke={TRACO} strokeWidth={1}>z</text>;
      })}
    </g>
  );
};

const Tapete: React.FC = () => (
  <g>
    <ellipse cx={1230} cy={955} rx={560} ry={78} fill="#7e2f3a" stroke={TRACO} strokeWidth={LINHA} />
    <ellipse cx={1230} cy={955} rx={500} ry={62} fill="none" stroke="#e0b25a" strokeWidth={6} strokeDasharray="14 10" />
    <ellipse cx={1230} cy={955} rx={420} ry={48} fill="#9a4350" stroke="#5e1f28" strokeWidth={4} />
    <ellipse cx={1230} cy={955} rx={300} ry={34} fill="none" stroke="#efe3c8" strokeWidth={5} strokeDasharray="4 12" strokeLinecap="round" />
    <ellipse cx={1230} cy={955} rx={150} ry={18} fill="#e0b25a" opacity={0.6} />
  </g>
);

const Alcapao: React.FC<{frame: number; bilhete: boolean}> = ({frame, bilhete}) => (
  <g>
    <path d="M150 960 L420 960 L470 1040 L100 1040 Z" fill="#2b1a10" stroke={TRACO} strokeWidth={LINHA} strokeLinejoin="round" />
    <path d="M165 970 L405 970 L445 1030 L125 1030 Z" fill="#090604" />
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <line key={i} x1={178 + i * 46} y1={968} x2={146 + i * 55} y2={1032} stroke="#7b818c" strokeWidth={9} strokeLinecap="round" />
    ))}
    {[0, 1, 2].map((i) => (
      <line key={i} x1={150 - i * 14} y1={990 + i * 20} x2={420 + i * 20} y2={990 + i * 20} stroke="#7b818c" strokeWidth={7} opacity={0.0} />
    ))}
    <line x1={140} y1={1000} x2={430} y2={1000} stroke="#7b818c" strokeWidth={8} strokeLinecap="round" />
    <line x1={118} y1={1020} x2={452} y2={1020} stroke="#7b818c" strokeWidth={8} strokeLinecap="round" />
    <circle cx={150} cy={965} r={6} fill="#3b3d44" />
    <circle cx={420} cy={965} r={6} fill="#3b3d44" />
    {/* luz fraca do porão subindo */}
    <ellipse cx={285} cy={1005} rx={80} ry={20} fill="#ffb347" opacity={0.18 + 0.05 * Math.sin(frame / 5)} />
    <text x={285} y={952} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fontSize={16} fill="#f3e6c4" opacity={0.75}>PORÃO</text>
    {bilhete && (() => {
      const t = (frame % 54) / 54;
      const y = 700 + t * 330;
      const x = 285 + Math.sin(t * 9) * 45;
      const rot = Math.sin(t * 9) * 35;
      return (
        <g transform={`translate(${x} ${y}) rotate(${rot})`} opacity={t > 0.9 ? (1 - t) * 10 : 1}>
          <rect x={-26} y={-32} width={52} height={64} rx={4} fill="#f3e6c4" stroke={TRACO} strokeWidth={4} />
          <path d="M-16 -18 h30 M-16 -6 h24 M-16 6 h30 M-16 18 h16" stroke="#6a5238" strokeWidth={3} strokeLinecap="round" />
          <path d="M26 -8 l8 6 l-8 4" fill="none" stroke={TRACO} strokeWidth={3} opacity={0} />
        </g>
      );
    })()}
  </g>
);

export const FundoCasa: React.FC<PropsCasa> = ({frame, radioAtivo = false, trancadas = [], apagadas = [], jogandoBilhete = false, enfurecida = false, balanco, alavanca, armadas = [], arma}) => {
  const bal = balanco ?? Math.sin(frame / 22) * 2.2;
  const f = chama(frame, 5);
  const furia = enfurecida;
  const tremor = furia ? Math.sin(frame * 1.7) * 3 : 0;
  const lx = 960 + (furia ? Math.sin(frame / 5) * 40 : Math.sin(frame / 25) * 6);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <Defs />
      <rect width={W} height={H} fill="url(#casa-flor)" />
      {/* papel de parede descascando e manchas */}
      <rect x={0} y={0} width={W} height={CHAO_Y} fill="#3a2418" opacity={0.28} />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <path key={i} d={`M${150 + i * 320} 0 Q${170 + i * 320 + ruido(i) * 40} 300 ${140 + i * 320} ${CHAO_Y}`} stroke="#6a4a30" strokeWidth={3} fill="none" opacity={0.25} />
      ))}
      <path d="M720 0 H900 L860 70 L800 40 L760 95 Z" fill="#e8dcc0" stroke="#7a5c40" strokeWidth={3} />
      <path d="M1640 380 q-60 40 -20 100 q60 -30 20 -100 Z" fill="#cdb98f" stroke="#7a5c40" strokeWidth={3} />
      <ellipse cx={700} cy={300} rx={80} ry={55} fill="#5a3a22" opacity={0.25} />
      <ellipse cx={1560} cy={720} rx={70} ry={40} fill="#5a3a22" opacity={0.2} />
      {/* rodapé e chão de tábuas */}
      <rect x={0} y={CHAO_Y - 24} width={W} height={34} fill="#6a4026" stroke={TRACO} strokeWidth={LINHA} />
      <rect x={0} y={CHAO_Y} width={W} height={H - CHAO_Y} fill="#7a4a28" />
      {Array.from({length: 9}).map((_, i) => (
        <g key={i}>
          <line x1={0} y1={CHAO_Y + 10 + i * 30 + i * i * 0.5} x2={W} y2={CHAO_Y + 10 + i * 30 + i * i * 0.5} stroke={TRACO} strokeWidth={3 + i * 0.3} opacity={0.6} />
          {Array.from({length: 7}).map((__, j) => (
            <line key={j} x1={j * 330 + ruido(i * 7 + j) * 260} y1={CHAO_Y + 10 + i * 30 + i * i * 0.5} x2={j * 330 + ruido(i * 7 + j) * 260 - 10} y2={CHAO_Y + 40 + i * 30 + i * i * 0.5} stroke={TRACO} strokeWidth={3} opacity={0.45} />
          ))}
        </g>
      ))}
      <Janela frame={frame} />
      <Fogao frame={frame} furia={furia} />
      <Retrato x={780} y={190} rot={-6 + tremor * 0.3} />
      <Retrato x={1620} y={110} rot={4} w={120} h={150} />
      <Cuco frame={frame} />
      <Painel frame={frame} trancadas={trancadas} apagadas={apagadas} furia={furia} alavanca={alavanca} armadas={armadas} arma={arma} />
      {/* calendário e rabisco (easter egg) */}
      <rect x={880} y={500} width={90} height={110} rx={4} fill="#f3e6c4" stroke={TRACO} strokeWidth={4} />
      <rect x={880} y={500} width={90} height={28} fill="#b02a2a" stroke={TRACO} strokeWidth={4} />
      <text x={925} y={590} textAnchor="middle" fontFamily="Bangers" fontSize={44} fill={TRACO}>13</text>
      <text x={1000} y={700} fontFamily="Poppins" fontSize={14} fill="#6a4a30" opacity={0.4} transform="rotate(-4 1000 700)">ninguém sai</text>
      {/* tapete e alçapão */}
      <Tapete />
      <Alcapao frame={frame} bilhete={jogandoBilhete} />
      <Radio frame={frame} ativo={radioAtivo} />
      {/* cadeira de balanço: costas e assento (atrás da dona) */}
      <g transform={`rotate(${bal} ${VAGA_DONA.x} 930)`}>
        <path d="M1195 920 Q1330 975 1465 920" fill="none" stroke={TRACO} strokeWidth={22} strokeLinecap="round" />
        <path d="M1195 920 Q1330 975 1465 920" fill="none" stroke="#a86d3c" strokeWidth={12} strokeLinecap="round" />
        <path d="M1235 905 L1215 470 M1425 905 L1445 470" stroke={TRACO} strokeWidth={24} strokeLinecap="round" />
        <path d="M1235 905 L1215 470 M1425 905 L1445 470" stroke="#7a4a28" strokeWidth={13} strokeLinecap="round" />
        <path d="M1205 495 Q1330 450 1455 495 L1450 580 Q1330 535 1210 580 Z" fill="#a86d3c" stroke={TRACO} strokeWidth={LINHA} />
        {[0, 1, 2, 3, 4].map((i) => (
          <line key={i} x1={1225 + i * 20 - i * 0} y1={590} x2={1228 + i * 18} y2={850} stroke={TRACO} strokeWidth={10} strokeLinecap="round" />
        ))}
        {[0, 1, 2, 3, 4].map((i) => (
          <line key={i} x1={1435 - i * 20} y1={590} x2={1432 - i * 18} y2={850} stroke={TRACO} strokeWidth={10} strokeLinecap="round" />
        ))}
        <path d="M1215 855 Q1330 880 1445 855 L1450 890 Q1330 915 1210 890 Z" fill="#7e2f3a" stroke={TRACO} strokeWidth={LINHA} />
        <path d="M1240 505 Q1330 478 1425 505 L1420 560 Q1330 530 1245 560 Z" fill="#c8813f" opacity={0.7} />
      </g>
      {/* lâmpada pendurada */}
      <g transform={`rotate(${furia ? Math.sin(frame / 4) * 12 : Math.sin(frame / 30) * 1.5} 960 0)`}>
        <circle cx={960} cy={290} r={380 * f} fill="url(#casa-lamp)" opacity={furia ? 0.5 + 0.3 * Math.sin(frame * 2.3) : 0.8} />
        <line x1={960} y1={0} x2={960} y2={185} stroke={TRACO} strokeWidth={5} />
        <path d="M925 235 Q960 160 995 235 Z" fill="#3b6a4a" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        <ellipse cx={960} cy={240} rx={20} ry={14 * f} fill="#fff1c4" stroke={TRACO} strokeWidth={3} />
      </g>
      <Gato frame={frame} />
      {/* sombra grande na parede quando enfurecida */}
      {furia && (
        <g opacity={0.45 + 0.1 * Math.sin(frame / 6)}>
          <path d={`M1100 ${CHAO_Y} Q1050 560 1180 430 Q1200 330 1290 350 Q1380 330 1400 440 Q1520 560 1440 ${CHAO_Y} Z`} fill="#0d0505" transform={`translate(${tremor} 0) scale(1 1)`} />
          <path d="M1100 600 q-90 -120 -140 -260 M1440 600 q80 -140 120 -280" stroke="#0d0505" strokeWidth={34} strokeLinecap="round" fill="none" />
        </g>
      )}
      <rect width={W} height={H} fill="url(#casa-vig)" />
    </svg>
  );
};

export const FrenteCasa: React.FC<PropsCasa> = ({frame, radioAtivo = false, enfurecida = false, balanco}) => {
  const furia = enfurecida;
  const lx = VAGA_DONA.x;
  const bal = balanco ?? Math.sin(frame / 22) * 2.2;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <Defs />
      {/* braços da cadeira (na frente da dona) + tricô no colo */}
      <g transform={`rotate(${bal} ${lx} 930)`}>
        <path d="M1225 745 Q1330 775 1435 745" fill="none" stroke="none" />
        {/* meia-lua do balanço */}
        <path d="M1130 940 Q1330 1010 1530 940" fill="none" stroke={TRACO} strokeWidth={22} strokeLinecap="round" />
        <path d="M1130 940 Q1330 1010 1530 940" fill="none" stroke="#a86d3c" strokeWidth={12} strokeLinecap="round" />
        <path d="M1190 905 L1200 960 M1470 905 L1460 960" stroke={TRACO} strokeWidth={12} strokeLinecap="round" />
        {/* braço esquerdo e direito */}
        <path d="M1210 740 L1175 760 Q1170 772 1190 772 L1260 760" fill="#a86d3c" stroke={TRACO} strokeWidth={LINHA} strokeLinejoin="round" />
        <path d="M1450 740 L1485 760 Q1490 772 1470 772 L1400 760" fill="#a86d3c" stroke={TRACO} strokeWidth={LINHA} strokeLinejoin="round" />
        <line x1={1210} y1={772} x2={1215} y2={900} stroke={TRACO} strokeWidth={14} strokeLinecap="round" />
        <line x1={1450} y1={772} x2={1445} y2={900} stroke={TRACO} strokeWidth={14} strokeLinecap="round" />
        <path d="M1195 790 V890 M1465 790 V890" stroke="#7a4a28" strokeWidth={6} />
        {/* manta de tricô no colo */}
        <path d="M1235 790 Q1330 830 1425 790 L1440 880 Q1330 915 1220 880 Z" fill="#6f8f5a" stroke={TRACO} strokeWidth={LINHA} />
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <path key={i} d={`M${1245 + i * 28} 808 q8 20 0 45 M${1253 + i * 28} 815 q-8 18 0 40`} stroke="#4c6a3a" strokeWidth={4} fill="none" strokeLinecap="round" />
        ))}
        {/* novelo e agulhas */}
        <circle cx={1395} cy={868} r={26} fill="#d65a6a" stroke={TRACO} strokeWidth={4} />
        <path d="M1380 855 q20 10 30 -4 M1375 870 q25 12 40 -4" stroke="#9a2f40" strokeWidth={3} fill="none" />
        <path d="M1395 868 Q1470 940 1380 985" stroke="#d65a6a" strokeWidth={5} fill="none" strokeLinecap="round" />
        <line x1={1280} y1={800} x2={1350} y2={745} stroke={TRACO} strokeWidth={8} strokeLinecap="round" />
        <line x1={1290} y1={815} x2={1364} y2={760} stroke={TRACO} strokeWidth={8} strokeLinecap="round" />
        <line x1={1280} y1={800} x2={1350} y2={745} stroke="#e8d6b0" strokeWidth={4} strokeLinecap="round" />
        <line x1={1290} y1={815} x2={1364} y2={760} stroke="#e8d6b0" strokeWidth={4} strokeLinecap="round" />
      </g>
      {/* xícara de café fumegando na mesinha do rádio (na frente) */}
      <g transform={furia ? 'translate(-40 390) rotate(-85 1550 634)' : 'translate(0 0)'}>
        <g>
          <ellipse cx={1550} cy={634} rx={42} ry={10} fill={TRACO} opacity={0.3} />
          <path d="M1515 585 H1585 L1578 632 Q1550 646 1522 632 Z" fill="#efe3c8" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
          <path d="M1585 597 q28 4 20 22 q-6 10 -24 8" fill="none" stroke={TRACO} strokeWidth={6} />
          <ellipse cx={1550} cy={586} rx={35} ry={8} fill="#3a1f10" stroke={TRACO} strokeWidth={3} />
          <path d="M1525 610 q25 10 50 0" stroke="#d65a6a" strokeWidth={4} fill="none" />
        </g>
        {!furia && [0, 1, 2].map((i) => {
          const t = ((frame + i * 17) % 52) / 52;
          return <path key={i} d={`M${1538 + i * 12 + Math.sin(t * 6 + i) * 6} ${575 - t * 90} q10 -12 0 -22 q-10 -12 0 -22`} stroke="#f3e6c4" strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.75 * (1 - t)} />;
        })}
      </g>
      {/* objetos derrubados no chão quando enfurecida */}
      {furia && (
        <g>
          <ellipse cx={1500} cy={1030} rx={38} ry={9} fill="#3a1f10" opacity={0.7} />
          <path d="M1700 1020 l25 -12 l30 14 l-10 18 l-40 -4 Z" fill="#8a5c34" stroke={TRACO} strokeWidth={4} />
          <path d="M1000 1000 l60 8 M1020 990 l30 30" stroke="#f3e6c4" strokeWidth={5} strokeLinecap="round" />
          <rect x={620} y={1010} width={60} height={40} rx={4} fill="#d8c59c" stroke={TRACO} strokeWidth={4} transform="rotate(14 650 1030)" />
        </g>
      )}
      {/* poeira no ar */}
      {Array.from({length: 24}).map((_, i) => {
        const t = ((frame * (0.2 + ruido(i) * 0.3) + ruido(i + 3) * 500) % 500) / 500;
        return <circle key={i} cx={ruido(i + 11) * 1920 + Math.sin(frame / 40 + i) * 14} cy={60 + t * 700} r={1.5 + ruido(i + 6) * 2} fill="#ffe9b0" opacity={0.25 * Math.sin(t * Math.PI)} />;
      })}
      {furia && <rect width={W} height={H} fill="#c01010" opacity={0.22 + 0.06 * Math.sin(frame / 3)} style={{mixBlendMode: 'multiply'}} />}
      {furia && <rect width={W} height={H} fill="#ff2a1a" opacity={0.12} />}
    </svg>
  );
};
