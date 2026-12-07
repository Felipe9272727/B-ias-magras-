// Cenário do "Porão": corte lateral de uma casa rural de madeira.
// Em cima (y 0-250): a sala da dona da casa. Embaixo (y 290-1080): o porão com 5 áreas.
import React from 'react';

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
};

const ruido = (n: number) => {
  const x = Math.sin(n * 12.9898) * 43758.5453;
  return x - Math.floor(x);
};

const Tabuas: React.FC<{x: number; y: number; w: number; h: number; cor1: string; cor2: string; larg?: number; id: string}> = ({x, y, w, h, cor1, cor2, larg = 46, id}) => {
  const n = Math.ceil(w / larg);
  return (
    <g>
      {Array.from({length: n}).map((_, i) => {
        const tom = ruido(i + id.length * 7) * 0.5;
        return (
          <g key={i}>
            <rect x={x + i * larg} y={y} width={larg} height={h} fill={i % 2 ? cor1 : cor2} opacity={0.82 + tom * 0.36} />
            <line x1={x + i * larg} y1={y} x2={x + i * larg} y2={y + h} stroke="#120b06" strokeWidth={3} opacity={0.7} />
            {/* nós da madeira */}
            <ellipse cx={x + i * larg + larg * (0.3 + tom)} cy={y + h * (0.2 + ruido(i * 3 + 1) * 0.6)} rx={4} ry={7} fill="none" stroke="#1a0f08" strokeWidth={2} opacity={0.5} />
            <line x1={x + i * larg + 8} y1={y + 20} x2={x + i * larg + 10} y2={y + h - 30} stroke="#5b3c25" strokeWidth={1.5} opacity={0.35} />
          </g>
        );
      })}
    </g>
  );
};

const Lampiao: React.FC<{x: number; y: number; frame: number; seed: number; apagado: boolean}> = ({x, y, frame, seed, apagado}) => {
  const fl = apagado ? 0 : 0.85 + 0.15 * Math.sin(frame / 3.1 + seed) * Math.sin(frame / 7.3 + seed * 2);
  return (
    <g>
      {!apagado && <circle cx={x} cy={y + 30} r={260} fill={`url(#brilho)`} opacity={0.55 * fl} />}
      <line x1={x} y1={TETO} x2={x} y2={y} stroke="#1a120c" strokeWidth={3} />
      <path d={`M${x - 16} ${y} L${x + 16} ${y} L${x + 12} ${y + 8} L${x - 12} ${y + 8} Z`} fill="#3a2a1a" stroke="#120b06" strokeWidth={2} />
      <rect x={x - 13} y={y + 8} width={26} height={36} rx={6} fill={apagado ? '#2a2a2a' : '#ffd37a'} opacity={apagado ? 0.6 : 0.6 + 0.4 * fl} stroke="#120b06" strokeWidth={3} />
      {!apagado && <ellipse cx={x} cy={y + 30} rx={5} ry={9 * fl} fill="#fff4c2" />}
      <rect x={x - 15} y={y + 44} width={30} height={7} rx={2} fill="#3a2a1a" stroke="#120b06" strokeWidth={2} />
    </g>
  );
};

const Barril: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} stroke="#140c06" strokeWidth={3}>
    <ellipse cx={0} cy={0} rx={52} ry={52} fill="#6b4226" />
    <ellipse cx={0} cy={0} rx={40} ry={40} fill="#7d4f2e" />
    <ellipse cx={0} cy={0} rx={12} ry={12} fill="#3a2414" />
    <circle cx={0} cy={0} r={52} fill="none" stroke="#2f2f2f" strokeWidth={6} />
  </g>
);

const Caixa: React.FC<{x: number; y: number; w: number; h: number; cor?: string}> = ({x, y, w, h, cor = '#8a6238'}) => (
  <g stroke="#140c06" strokeWidth={3}>
    <rect x={x} y={y} width={w} height={h} fill={cor} />
    <path d={`M${x} ${y} L${x + w} ${y + h} M${x + w} ${y} L${x} ${y + h}`} strokeWidth={2} opacity={0.5} />
    <rect x={x + 4} y={y + 4} width={w - 8} height={h - 8} fill="none" strokeWidth={2} opacity={0.5} />
  </g>
);

export const CenarioPorao: React.FC<Props> = ({frame, apagadas = [], trancadas = [], inundadas = [], portaAberta = false, destaque = null}) => {
  const ap = new Set(apagadas);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id="brilho">
          <stop offset="0%" stopColor="#ffcf7a" stopOpacity={0.75} />
          <stop offset="45%" stopColor="#f59e0b" stopOpacity={0.18} />
          <stop offset="100%" stopColor="#f59e0b" stopOpacity={0} />
        </radialGradient>
        <radialGradient id="fogo">
          <stop offset="0%" stopColor="#ff6a2a" stopOpacity={0.9} />
          <stop offset="100%" stopColor="#ff3d00" stopOpacity={0} />
        </radialGradient>
        <linearGradient id="paredeCasa" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#6b4a32" />
          <stop offset="100%" stopColor="#4a3322" />
        </linearGradient>
        <linearGradient id="escuro" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#000" stopOpacity={0.55} />
          <stop offset="35%" stopColor="#000" stopOpacity={0.15} />
          <stop offset="100%" stopColor="#000" stopOpacity={0.45} />
        </linearGradient>
        <linearGradient id="agua" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#3b82f6" stopOpacity={0.55} />
          <stop offset="100%" stopColor="#1e3a8a" stopOpacity={0.8} />
        </linearGradient>
      </defs>

      {/* ===== CASA (andar de cima) ===== */}
      <rect x={0} y={0} width={1920} height={250} fill="url(#paredeCasa)" />
      {Array.from({length: 40}).map((_, i) => (
        <path key={i} d={`M${i * 48 + 24} 20 l6 10 l-6 10 l-6 -10 Z`} fill="#8a6440" opacity={0.35} />
      ))}
      <rect x={0} y={170} width={1920} height={10} fill="#3a2716" />
      {/* janela com noite */}
      <g stroke="#2a1a0e" strokeWidth={8}>
        <rect x={300} y={40} width={170} height={120} fill="#0f1d3a" />
        <line x1={385} y1={40} x2={385} y2={160} />
        <line x1={300} y1={100} x2={470} y2={100} />
      </g>
      <circle cx={440} cy={66} r={14} fill="#fef3c7" opacity={0.9} />
      {[0, 1, 2, 3, 4].map((i) => (
        <circle key={i} cx={320 + i * 30} cy={58 + (i % 2) * 22} r={2} fill="#fff" opacity={0.7} />
      ))}
      {/* quadro torto */}
      <g transform="rotate(-4 1460 80)" stroke="#2a1a0e" strokeWidth={6}>
        <rect x={1400} y={40} width={120} height={90} fill="#c9a36b" />
        <path d="M1412 118 L1440 80 L1462 104 L1480 88 L1508 118 Z" fill="#6b8f4e" strokeWidth={0} />
      </g>
      {/* mesa com o rádio da dona */}
      <g stroke="#1a0f08" strokeWidth={4}>
        <rect x={600} y={170} width={220} height={16} fill="#7a5233" />
        <rect x={612} y={186} width={14} height={64} fill="#5e3d24" />
        <rect x={794} y={186} width={14} height={64} fill="#5e3d24" />
        <rect x={640} y={118} width={110} height={52} rx={8} fill="#5a3b26" />
        <circle cx={668} cy={144} r={14} fill="#2d1f14" />
        <rect x={694} y={132} width={44} height={24} rx={3} fill="#e8c77a" />
        <line x1={736} y1={118} x2={770} y2={70} strokeWidth={3} />
      </g>
      {/* painel de alavancas (trancas e luzes do porão) */}
      <g stroke="#1a0f08" strokeWidth={4}>
        <rect x={1080} y={60} width={200} height={110} rx={6} fill="#3d2b1c" />
        {[0, 1, 2, 3, 4].map((i) => (
          <g key={i}>
            <rect x={1098 + i * 36} y={110} width={14} height={44} rx={3} fill="#1f1610" />
            <line x1={1105 + i * 36} y1={130} x2={1105 + i * 36 + (trancadas.includes(AREAS[i]) ? 14 : -14)} y2={92} strokeWidth={6} stroke="#9ca3af" />
            <circle cx={1105 + i * 36 + (trancadas.includes(AREAS[i]) ? 14 : -14)} cy={90} r={7} fill={trancadas.includes(AREAS[i]) ? '#dc2626' : '#16a34a'} />
          </g>
        ))}
      </g>
      {/* lâmpada da casa */}
      <line x1={960} y1={0} x2={960} y2={40} stroke="#1a120c" strokeWidth={3} />
      <circle cx={960} cy={48} r={14} fill="#ffe7a3" />
      <circle cx={960} cy={60} r={220} fill="url(#brilho)" opacity={0.35} />

      {/* ===== ASSOALHO (teto do porão) ===== */}
      <rect x={0} y={250} width={1920} height={40} fill="#4a3020" />
      {Array.from({length: 24}).map((_, i) => (
        <line key={i} x1={i * 82} y1={250} x2={i * 82} y2={290} stroke="#1c120a" strokeWidth={3} />
      ))}
      <rect x={0} y={250} width={1920} height={6} fill="#2a1a0e" />
      {/* grades de ventilação por onde a dona joga os bilhetes */}
      {[0, 1, 2, 3].map((i) => (
        <g key={i}>
          <rect x={i * LARG + 150} y={256} width={84} height={30} fill="#0d0905" stroke="#6b6b6b" strokeWidth={3} />
          {[0, 1, 2, 3, 4, 5].map((j) => (
            <line key={j} x1={i * LARG + 158 + j * 14} y1={256} x2={i * LARG + 158 + j * 14} y2={286} stroke="#8b8b8b" strokeWidth={3} />
          ))}
        </g>
      ))}

      {/* ===== PORÃO ===== */}
      <Tabuas x={0} y={TETO} w={1920} h={CHAO - TETO} cor1="#4a3221" cor2="#3e2a1c" id="porao" />
      {/* vigas horizontais */}
      <rect x={0} y={TETO} width={1920} height={26} fill="#2e1f14" stroke="#120b06" strokeWidth={3} />
      <rect x={0} y={640} width={1920} height={16} fill="#33231a" opacity={0.85} />
      {/* fundação de pedra e chão de terra */}
      <rect x={0} y={CHAO - 40} width={1920} height={40} fill="#4b4138" />
      {Array.from({length: 30}).map((_, i) => (
        <ellipse key={i} cx={i * 66 + 30} cy={CHAO - 20} rx={30} ry={16} fill={i % 2 ? '#5c5045' : '#6a5d50'} stroke="#2b241e" strokeWidth={3} />
      ))}
      <rect x={0} y={CHAO} width={1920} height={80} fill="#3a2c20" />
      <rect x={0} y={CHAO} width={1920} height={6} fill="#241a12" />

      {/* --- ADEGA --- */}
      <g>
        <rect x={20} y={560} width={340} height={14} fill="#5e3d24" stroke="#140c06" strokeWidth={3} />
        <rect x={20} y={760} width={340} height={14} fill="#5e3d24" stroke="#140c06" strokeWidth={3} />
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <g key={i} stroke="#140c06" strokeWidth={2}>
            <rect x={36 + i * 54} y={500} width={14} height={58} rx={5} fill={i % 2 ? '#14532d' : '#5b1a1a'} />
            <rect x={39 + i * 54} y={488} width={8} height={14} fill="#3a2414" />
          </g>
        ))}
        <Barril x={110} y={700} s={0.95} />
        <Barril x={250} y={700} s={0.95} />
        <Barril x={180} y={880} s={1.05} />
      </g>

      {/* --- DEPÓSITO --- */}
      <g>
        <rect x={LARG + 30} y={470} width={320} height={12} fill="#5e3d24" stroke="#140c06" strokeWidth={3} />
        <rect x={LARG + 30} y={630} width={320} height={12} fill="#5e3d24" stroke="#140c06" strokeWidth={3} />
        <Caixa x={LARG + 50} y={410} w={70} h={60} />
        <Caixa x={LARG + 140} y={426} w={56} h={44} cor="#9c7444" />
        <Caixa x={LARG + 230} y={400} w={90} h={70} cor="#7a5530" />
        <Caixa x={LARG + 60} y={560} w={110} h={70} cor="#9c7444" />
        <g stroke="#140c06" strokeWidth={3}>
          <rect x={LARG + 220} y={590} width={90} height={40} rx={6} fill="#7f1d1d" />
          <rect x={LARG + 250} y={580} width={30} height={12} rx={3} fill="#3f3f46" />
        </g>
        <Caixa x={LARG + 40} y={850} w={130} h={110} />
        <Caixa x={LARG + 190} y={880} w={100} h={80} cor="#9c7444" />
        <g stroke="#2a2a2a" strokeWidth={5} strokeLinecap="round">
          <line x1={LARG + 330} y1={700} x2={LARG + 300} y2={880} />
          <path d={`M${LARG + 286} ${870} l28 18`} stroke="#6b7280" strokeWidth={10} />
        </g>
      </g>

      {/* --- CALDEIRA --- */}
      <g>
        <circle cx={2 * LARG + 192} cy={820} r={150} fill="url(#fogo)" opacity={0.45 + 0.2 * Math.sin(frame / 4)} />
        <g stroke="#0d0d0d" strokeWidth={4}>
          <rect x={2 * LARG + 100} y={560} width={184} height={360} rx={40} fill="#3f3f46" />
          <rect x={2 * LARG + 112} y={580} width={160} height={14} fill="#52525b" />
          <rect x={2 * LARG + 112} y={880} width={160} height={14} fill="#52525b" />
          <rect x={2 * LARG + 150} y={780} width={84} height={70} rx={8} fill="#1c1917" />
          <rect x={2 * LARG + 160} y={792} width={64} height={46} rx={6} fill="#ea580c" opacity={0.7 + 0.3 * Math.sin(frame / 3)} />
          <circle cx={2 * LARG + 192} cy={680} r={34} fill="#d6d3d1" />
          <line x1={2 * LARG + 192} y1={680} x2={2 * LARG + 192 + 24 * Math.cos(frame / 20)} y2={680 + 24 * Math.sin(frame / 20)} stroke="#b91c1c" strokeWidth={4} />
          <path d={`M${2 * LARG + 192} 560 L${2 * LARG + 192} 330 L${2 * LARG + 360} 330`} fill="none" stroke="#52525b" strokeWidth={22} />
          <path d={`M${2 * LARG + 192} 560 L${2 * LARG + 192} 330 L${2 * LARG + 360} 330`} fill="none" stroke="#3f3f46" strokeWidth={14} />
        </g>
        {[0, 1, 2].map((i) => {
          const t = ((frame + i * 30) % 90) / 90;
          return <circle key={i} cx={2 * LARG + 300 + i * 14} cy={340 - t * 40} r={8 + t * 14} fill="#d4d4d8" opacity={0.3 * (1 - t)} />;
        })}
      </g>

      {/* --- LAVANDERIA --- */}
      <g>
        <line x1={3 * LARG + 20} y1={440} x2={3 * LARG + 364} y2={440} stroke="#d6c7a1" strokeWidth={3} />
        {[0, 1, 2].map((i) => {
          const bal = Math.sin(frame / 25 + i) * 3;
          const cores = ['#b45309', '#e5e7eb', '#1d4ed8'];
          return (
            <g key={i} transform={`rotate(${bal} ${3 * LARG + 70 + i * 100} 440)`} stroke="#140c06" strokeWidth={3}>
              <path d={`M${3 * LARG + 40 + i * 100} 440 L${3 * LARG + 100 + i * 100} 440 L${3 * LARG + 108 + i * 100} 540 L${3 * LARG + 32 + i * 100} 540 Z`} fill={cores[i]} />
            </g>
          );
        })}
        <g stroke="#1c1917" strokeWidth={4}>
          <rect x={3 * LARG + 60} y={780} width={240} height={150} rx={10} fill="#a8a29e" />
          <rect x={3 * LARG + 76} y={792} width={208} height={60} rx={8} fill="#57534e" />
          <rect x={3 * LARG + 90} y={930} width={30} height={30} fill="#78716c" />
          <rect x={3 * LARG + 240} y={930} width={30} height={30} fill="#78716c" />
          <path d={`M${3 * LARG + 300} 740 l0 -40 l-30 0`} fill="none" stroke="#9ca3af" strokeWidth={8} />
          <path d={`M${3 * LARG + 20} 900 l40 0 l-6 56 l-28 0 Z`} fill="#4b5563" />
        </g>
      </g>

      {/* --- ESCADA E PORTA --- */}
      <g>
        {Array.from({length: 9}).map((_, i) => (
          <g key={i} stroke="#140c06" strokeWidth={3}>
            <rect x={4 * LARG + 40 + i * 30} y={CHAO - 40 - (i + 1) * 70} width={130} height={16} fill="#8a5a33" />
            <rect x={4 * LARG + 40 + i * 30} y={CHAO - 24 - (i + 1) * 70} width={130} height={54} fill="#5e3d24" opacity={0.6} />
          </g>
        ))}
        <line x1={4 * LARG + 40} y1={CHAO - 40} x2={4 * LARG + 310} y2={TETO + 40} stroke="#3a2414" strokeWidth={14} />
        {/* porta no topo */}
        <g stroke="#0d0905" strokeWidth={4}>
          <rect x={4 * LARG + 230} y={TETO - 40} width={140} height={10} fill="#2a1a0e" />
          {portaAberta ? (
            <g>
              <rect x={4 * LARG + 236} y={TETO - 30} width={128} height={44} fill="#fff1c1" />
              <rect x={4 * LARG + 236} y={TETO - 140} width={18} height={112} fill="#6b4226" />
            </g>
          ) : (
            <rect x={4 * LARG + 236} y={TETO - 30} width={128} height={44} fill="#6b4226" />
          )}
        </g>
        {/* cadeado de 4 dígitos */}
        {!portaAberta && (
          <g stroke="#0d0905" strokeWidth={3}>
            <rect x={4 * LARG + 268} y={TETO + 18} width={64} height={44} rx={6} fill="#a16207" />
            <path d={`M${4 * LARG + 282} ${TETO + 18} v-14 a18 18 0 0 1 36 0 v14`} fill="none" strokeWidth={6} stroke="#71717a" />
            {[0, 1, 2, 3].map((i) => (
              <rect key={i} x={4 * LARG + 274 + i * 14} y={TETO + 30} width={11} height={20} rx={2} fill="#1c1917" />
            ))}
          </g>
        )}
      </g>

      {/* postes que separam as áreas */}
      {[1, 2, 3, 4].map((i) => (
        <g key={i}>
          <rect x={i * LARG - 12} y={TETO} width={24} height={CHAO - TETO} fill="#2b1c12" stroke="#120b06" strokeWidth={3} />
          <rect x={i * LARG - 40} y={TETO + 22} width={80} height={14} fill="#2b1c12" stroke="#120b06" strokeWidth={3} transform={`rotate(0)`} />
        </g>
      ))}

      {/* lampiões */}
      {AREAS.map((a, i) => (
        <Lampiao key={a} x={i * LARG + (a === 'escada' ? 90 : 300)} y={360} frame={frame} seed={i * 1.7} apagado={ap.has(a)} />
      ))}

      {/* placas das áreas */}
      {AREAS.map((a, i) => (
        <g key={a} transform={`rotate(${i % 2 ? 1.5 : -1.5} ${i * LARG + 120} 342)`}>
          <rect x={i * LARG + 30} y={322} width={186} height={44} rx={4} fill="#c9a26b" stroke="#2a1a0e" strokeWidth={4} />
          <circle cx={i * LARG + 42} cy={344} r={4} fill="#3a2414" />
          <circle cx={i * LARG + 204} cy={344} r={4} fill="#3a2414" />
          <text x={i * LARG + 123} y={354} textAnchor="middle" fontFamily="Bangers" fontSize={30} letterSpacing={1.5} fill="#2a1a0e">
            {NOME_AREA[a]}
          </text>
        </g>
      ))}

      {/* escuridão geral e áreas apagadas / inundadas / trancadas */}
      <rect x={0} y={TETO} width={1920} height={CHAO - TETO + 80} fill="url(#escuro)" />
      {AREAS.map((a, i) =>
        ap.has(a) ? <rect key={a} x={i * LARG} y={TETO} width={LARG} height={CHAO - TETO + 80} fill="#000" opacity={0.62} /> : null,
      )}
      {inundadas.map((a) => {
        const i = AREAS.indexOf(a);
        const onda = Math.sin(frame / 8) * 6;
        return <path key={a} d={`M${i * LARG} ${760 + onda} q96 -14 192 0 t192 0 V1080 H${i * LARG} Z`} fill="url(#agua)" />;
      })}
      {trancadas.map((a) => {
        const i = AREAS.indexOf(a);
        return (
          <g key={a} stroke="#140c06" strokeWidth={4}>
            {[0, 1].map((k) => (
              <rect key={k} x={i * LARG + 10} y={560 + k * 180} width={LARG - 20} height={28} fill="#7a5233" transform={`rotate(${k ? 8 : -8} ${i * LARG + LARG / 2} ${574 + k * 180})`} />
            ))}
          </g>
        );
      })}
      {destaque &&
        AREAS.map((a, i) => (a === destaque ? null : <rect key={a} x={i * LARG} y={TETO} width={LARG} height={CHAO - TETO + 80} fill="#000" opacity={0.35} />))}
      {/* poeira no ar */}
      {Array.from({length: 40}).map((_, i) => {
        const x = (ruido(i) * 1920 + frame * (0.2 + ruido(i + 9) * 0.4)) % 1920;
        const y = TETO + 40 + ((ruido(i + 3) * 660 + Math.sin(frame / 30 + i) * 10) % 660);
        return <circle key={i} cx={x} cy={y} r={1.5 + ruido(i + 5) * 2} fill="#ffe9b0" opacity={0.25} />;
      })}
    </svg>
  );
};
