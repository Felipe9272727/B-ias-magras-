// Avatares SVG expressivos das 9 IAs do Paredao das IAs (T1) + biblioteca de icones SVG inline.
// ZERO emojis em todo o arquivo.
import React from 'react';
import {CORES_IA, ElencoIA, FONTE, getIA} from './tipos';

export type HumorIA =
  | 'neutro'
  | 'falando'
  | 'pensando'
  | 'desconfiado'
  | 'chocado'
  | 'vitorioso'
  | 'eliminado'
  | 'lider'
  | 'traido';

// ---------- Icones SVG inline (substituicao 100% de emojis) ----------
export const IconeCoroa: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#fbbf24'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path
      d="M3 18h18l-1.5-10-4.5 4-3-6-3 6-4.5-4L3 18z"
      fill={cor}
      stroke="#1e1b08"
      strokeWidth={1.8}
      strokeLinejoin="round"
    />
    <rect x={3.5} y={18.5} width={17} height={2.5} rx={1.2} fill="#f59e0b" stroke="#1e1b08" strokeWidth={1.4} />
  </svg>
);

export const IconeOlho: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#38bdf8'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path
      d="M2.2 12s3.8-6.5 9.8-6.5S21.8 12 21.8 12s-3.8 6.5-9.8 6.5S2.2 12 2.2 12z"
      stroke={cor}
      strokeWidth={2.2}
      strokeLinejoin="round"
      fill="rgba(56,189,248,0.14)"
    />
    <circle cx={12} cy={12} r={3.4} fill={cor} />
    <circle cx={13.2} cy={10.8} r={1.1} fill="#fff" />
  </svg>
);

export const IconeCamera: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#ef4444'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <rect x={2.5} y={6} width={13.5} height={12} rx={2.5} stroke={cor} strokeWidth={2.2} fill="rgba(239,68,68,0.14)" />
    <path d="M16 10l5.5-3.2v10.4L16 14v-4z" fill={cor} />
    <circle cx={6.5} cy={10} r={1.5} fill={cor} />
  </svg>
);

export const IconeVAR: React.FC<{size?: number; cor?: string}> = ({size = 24, cor = '#ef4444'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <rect x={2} y={4} width={20} height={16} rx={3} stroke={cor} strokeWidth={2.2} fill="rgba(239,68,68,0.15)" />
    <path d="M11 8.5L6.5 12 11 15.5V8.5zM17.5 8.5L13 12l4.5 3.5V8.5z" fill={cor} />
  </svg>
);

export const IconeMala: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#ec4899'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2" stroke={cor} strokeWidth={2.2} strokeLinecap="round" />
    <rect x={3} y={7} width={18} height={13} rx={3} fill="rgba(236,72,153,0.2)" stroke={cor} strokeWidth={2.2} />
    <path d="M3 12.5h18" stroke={cor} strokeWidth={2} />
    <rect x={10} y={10.5} width={4} height={4} rx={1} fill={cor} />
  </svg>
);

export const IconeAlvo: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#ef4444'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <circle cx={12} cy={12} r={8.5} stroke={cor} strokeWidth={2.1} />
    <circle cx={12} cy={12} r={4.2} stroke={cor} strokeWidth={2.1} />
    <circle cx={12} cy={12} r={1.6} fill={cor} />
    <path d="M12 1.8v3.2M12 19v3.2M1.8 12h3.2M19 12h3.2" stroke={cor} strokeWidth={2} strokeLinecap="round" />
  </svg>
);

export const IconeMicrofone: React.FC<{size?: number; cor?: string}> = ({size = 20, cor = '#fff'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <rect x={8.5} y={3} width={7} height={11} rx={3.5} fill={cor} />
    <path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3.5M8.5 21.5h7" stroke={cor} strokeWidth={2.2} strokeLinecap="round" />
  </svg>
);

export const IconePensamento: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#c084fc'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path
      d="M7.5 16.5h9a4 4 0 0 0 .8-7.9A5.2 5.2 0 0 0 7.2 7.4a3.8 3.8 0 0 0 .3 9.1z"
      fill="rgba(192,132,252,0.22)"
      stroke={cor}
      strokeWidth={2}
      strokeLinejoin="round"
    />
    <circle cx={6.2} cy={19.5} r={1.6} fill={cor} />
    <circle cx={3.6} cy={21.4} r={1} fill={cor} />
  </svg>
);

export const IconeTrofeu: React.FC<{size?: number; cor?: string}> = ({size = 28, cor = '#fbbf24'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path
      d="M7 4h10v5.5a5 5 0 0 1-10 0V4z"
      fill={cor}
      stroke="#1e1b08"
      strokeWidth={1.8}
      strokeLinejoin="round"
    />
    <path d="M7 6H4v2.5A3.5 3.5 0 0 0 7.5 12M17 6h3v2.5A3.5 3.5 0 0 1 16.5 12" stroke={cor} strokeWidth={2} strokeLinecap="round" />
    <path d="M12 14.5V19M8.5 19h7v2H8.5v-2z" stroke={cor} strokeWidth={2} strokeLinecap="round" fill={cor} />
  </svg>
);

export const IconeAlerta: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#fbbf24'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path d="M12 3L2.5 20h19L12 3z" fill="rgba(251,191,36,0.2)" stroke={cor} strokeWidth={2.2} strokeLinejoin="round" />
    <path d="M12 9.5v4.5" stroke={cor} strokeWidth={2.4} strokeLinecap="round" />
    <circle cx={12} cy={17.2} r={1.3} fill={cor} />
  </svg>
);

export const IconeEstaleca: React.FC<{size?: number; cor?: string}> = ({size = 20, cor = '#fbbf24'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <circle cx={12} cy={12} r={9} fill="rgba(251,191,36,0.22)" stroke={cor} strokeWidth={2.2} />
    <path d="M12 6.5v11M15 9.2c0-1.1-1.3-1.9-3-1.9s-3 .8-3 1.9 1.2 1.8 3 2.1 3 1 3 2.2-1.3 2-3 2-3-.8-3-2" stroke={cor} strokeWidth={2} strokeLinecap="round" />
  </svg>
);

export const IconeX: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#ef4444'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <circle cx={12} cy={12} r={9.5} stroke={cor} strokeWidth={2.2} fill="rgba(239,68,68,0.16)" />
    <path d="M8.5 8.5l7 7M15.5 8.5l-7 7" stroke={cor} strokeWidth={2.6} strokeLinecap="round" />
  </svg>
);

export const IconeCheck: React.FC<{size?: number; cor?: string}> = ({size = 20, cor = '#4ade80'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <circle cx={12} cy={12} r={9.5} stroke={cor} strokeWidth={2.2} fill="rgba(74,222,128,0.16)" />
    <path d="M7.5 12.2l3.1 3.1 6-6.2" stroke={cor} strokeWidth={2.5} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const IconeBalanca: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#fbbf24'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path d="M12 4v16M7 20h10M5 8h14" stroke={cor} strokeWidth={2.2} strokeLinecap="round" />
    <path d="M5 8l-2.5 5.5h5L5 8zM19 8l-2.5 5.5h5L19 8z" fill="rgba(251,191,36,0.22)" stroke={cor} strokeWidth={1.8} strokeLinejoin="round" />
  </svg>
);

// ---------- Acessorio unico por IA (silhueta instantaneamente reconhecivel) ----------
const AcessorioIA: React.FC<{id: string; cor: string; f: number}> = ({id, cor, f}) => {
  const pulso = 0.7 + 0.3 * Math.sin(f / 8);
  switch (id) {
    case 'luna':
      // Lua crescente iluminada acima do visor
      return (
        <g>
          <path d="M84 18a14 14 0 1 0 15 19 10.5 10.5 0 1 1-15-19z" fill="#d9f99d" stroke="#0f172a" strokeWidth={3} />
          <circle cx={96} cy={16} r={3.5} fill="#ecfccb" opacity={pulso} />
        </g>
      );
    case 'deepseek':
      // Barbatana/sonar azul de profundidade + dois anéis de radar
      return (
        <g>
          <path d="M55 24C64 8 88 8 98 24" stroke="#60a5fa" strokeWidth={4.5} strokeLinecap="round" fill="none" />
          <path d="M64 16C71 7 83 7 90 16" stroke="#93c5fd" strokeWidth={3} strokeLinecap="round" fill="none" opacity={pulso} />
          <circle cx={76} cy={22} r={5} fill="#2563eb" stroke="#0f172a" strokeWidth={2.5} />
        </g>
      );
    case 'hydrogen':
      // Halo orbital de atomo de hidrogenio
      return (
        <g>
          <ellipse cx={76} cy={22} rx={26} ry={8} stroke="#67e8f9" strokeWidth={3.2} fill="none" />
          <circle cx={76 + Math.cos(f / 9) * 26} cy={22 + Math.sin(f / 9) * 8} r={4.5} fill="#ecfeff" stroke="#0891b2" strokeWidth={2} />
        </g>
      );
    case 'inkling':
      // Crista estilizada de tinta / tentaculo neon
      return (
        <g>
          <path d="M46 36C44 18 58 10 74 16C84 6 104 12 106 32" fill={cor} stroke="#0f172a" strokeWidth={3.5} strokeLinejoin="round" />
          <circle cx={65} cy={22} r={4} fill="#fbcfe8" />
          <circle cx={88} cy={21} r={3} fill="#fbcfe8" />
        </g>
      );
    case 'glm':
      // Crista geometrica losango esmeralda
      return (
        <g>
          <polygon points="76,6 90,22 76,34 62,22" fill="#34d399" stroke="#0f172a" strokeWidth={3.2} strokeLinejoin="round" />
          <polygon points="76,13 82,22 76,27 70,22" fill="#d1fae5" opacity={pulso} />
        </g>
      );
    case 'mimo':
      // Orelhas/antenas de audio duplas vermelhas
      return (
        <g>
          <path d="M44 40L36 14L58 28Z" fill="#ef4444" stroke="#0f172a" strokeWidth={3.2} strokeLinejoin="round" />
          <path d="M108 40L116 14L94 28Z" fill="#ef4444" stroke="#0f172a" strokeWidth={3.2} strokeLinejoin="round" />
          <path d="M45 34L41 21L53 29Z" fill="#fecaca" />
          <path d="M107 34L111 21L99 29Z" fill="#fecaca" />
        </g>
      );
    case 'qwen':
      // Tiara dourada/violeta de cofre (500 estalecas!)
      return (
        <g>
          <path d="M48 30Q76 14 104 30" stroke="#c4b5fd" strokeWidth={5} fill="none" strokeLinecap="round" />
          <circle cx={76} cy={20} r={9} fill="#fbbf24" stroke="#0f172a" strokeWidth={3} />
          <circle cx={76} cy={20} r={4} fill="#fef3c7" />
        </g>
      );
    case 'haiku':
      // Folha/emblema zen ambar na testa
      return (
        <g>
          <path d="M76 8C88 12 94 22 76 32C58 22 64 12 76 8Z" fill="#fcd34d" stroke="#0f172a" strokeWidth={3} strokeLinejoin="round" />
          <path d="M76 12v18" stroke="#92400e" strokeWidth={2.2} strokeLinecap="round" />
        </g>
      );
    case 'minimax':
      // Dupla antena de onda/frequencia laranja
      return (
        <g>
          <path d="M58 28L52 10M94 28L100 10" stroke="#fb923c" strokeWidth={4.5} strokeLinecap="round" />
          <circle cx={52} cy={10} r={5} fill="#fed7aa" stroke="#0f172a" strokeWidth={2.5} />
          <circle cx={100} cy={10} r={5} fill="#fed7aa" stroke="#0f172a" strokeWidth={2.5} />
        </g>
      );
    default:
      return <circle cx={76} cy={20} r={6} fill={cor} stroke="#0f172a" strokeWidth={2.5} />;
  }
};

// ---------- Avatar Completo (busto + torso estilizado + expressoes dinamicas) ----------
export const AvatarParedao: React.FC<{
  id: string;
  size?: number;
  f?: number;
  humor?: HumorIA;
  lider?: boolean;
  eliminado?: boolean;
  falando?: boolean;
  vip?: boolean;
  xepa?: boolean;
  virado?: boolean;
  elencoMap?: Record<string, ElencoIA>;
}> = ({
  id,
  size = 160,
  f = 0,
  humor = 'neutro',
  lider = false,
  eliminado = false,
  falando = false,
  vip = false,
  xepa = false,
  virado = false,
  elencoMap,
}) => {
  const ia = getIA(id, elencoMap);
  const cor = ia.cor || CORES_IA[ia.id] || '#38bdf8';
  const effHumor: HumorIA = eliminado ? 'eliminado' : falando ? 'falando' : humor;
  const respira = eliminado ? 0 : Math.sin(f / 11 + ia.id.charCodeAt(0)) * 2.4;
  const pisca = !eliminado && (f + ia.id.charCodeAt(0) * 17) % 105 > 100;
  const bocaAberta = effHumor === 'falando' ? 4 + Math.abs(Math.sin(f / 2.2)) * 8 : 0;

  return (
    <div
      style={{
        position: 'relative',
        width: size,
        height: size * 1.12,
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        flex: 'none',
        filter: eliminado ? 'grayscale(0.92) brightness(0.68)' : undefined,
      }}
    >
      <svg
        width={size}
        height={size * 1.12}
        viewBox="0 0 152 170"
        style={{
          overflow: 'visible',
          transform: `${virado ? 'scaleX(-1) ' : ''}translateY(${respira.toFixed(2)}px)`,
        }}
      >
        <defs>
          <linearGradient id={`grad_${ia.id}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={cor} />
            <stop offset="100%" stopColor="#0f172a" stopOpacity={0.85} />
          </linearGradient>
          <radialGradient id={`visor_${ia.id}`} cx="35%" cy="30%" r="75%">
            <stop offset="0%" stopColor="#1e293b" />
            <stop offset="100%" stopColor="#050814" />
          </radialGradient>
        </defs>

        {/* Sombra de base */}
        <ellipse cx={76} cy={158} rx={48} ry={9} fill="rgba(0,0,0,0.45)" />

        {/* Aura sutil quando falando ou lider */}
        {(falando || lider || effHumor === 'vitorioso') && !eliminado ? (
          <circle
            cx={76}
            cy={86}
            r={64 + Math.sin(f / 6) * 3}
            fill="none"
            stroke={lider || effHumor === 'vitorioso' ? '#fbbf24' : cor}
            strokeWidth={3.5}
            strokeDasharray={lider ? '10 6' : undefined}
            opacity={0.7}
          />
        ) : null}

        {/* Torso / Jaqueta do Reality */}
        <path
          d="M32 154 C32 118 46 106 76 106 C106 106 120 118 120 154 Z"
          fill={`url(#grad_${ia.id})`}
          stroke="#090d1a"
          strokeWidth={4.5}
          strokeLinejoin="round"
        />
        {/* Lapela / ziper estilizado */}
        <path d="M58 110 L76 134 L94 110" fill="none" stroke="#fff" strokeWidth={3} strokeOpacity={0.75} strokeLinejoin="round" />
        <line x1={76} y1={134} x2={76} y2={153} stroke="#fff" strokeWidth={2.5} strokeOpacity={0.45} />
        {/* Cracha de peito VIP / XEPA */}
        {vip ? (
          <rect x={85} y={128} width={24} height={13} rx={4} fill="#fbbf24" stroke="#090d1a" strokeWidth={2} />
        ) : xepa ? (
          <rect x={85} y={128} width={24} height={13} rx={4} fill="#64748b" stroke="#090d1a" strokeWidth={2} />
        ) : null}

        {/* Pescoço */}
        <rect x={66} y={96} width={20} height={15} rx={6} fill="#1e293b" stroke="#090d1a" strokeWidth={3.5} />

        {/* Cabeca / Capacete-Monitor estilizado */}
        <rect
          x={32}
          y={26}
          width={88}
          height={76}
          rx={30}
          fill={cor}
          stroke="#090d1a"
          strokeWidth={4.5}
        />
        {/* Brilho superior da cabeca */}
        <path d="M46 35 Q76 28 106 35" stroke="#fff" strokeWidth={4} strokeOpacity={0.42} strokeLinecap="round" fill="none" />

        {/* Fones laterais de reality */}
        <rect x={22} y={50} width={12} height={28} rx={6} fill="#1e293b" stroke="#090d1a" strokeWidth={3.5} />
        <rect x={118} y={50} width={12} height={28} rx={6} fill="#1e293b" stroke="#090d1a" strokeWidth={3.5} />
        <circle cx={28} cy={64} r={3} fill={cor} />
        <circle cx={124} cy={64} r={3} fill={cor} />

        {/* Visor / Tela de Rosto */}
        <rect
          x={42}
          y={40}
          width={68}
          height={50}
          rx={18}
          fill={`url(#visor_${ia.id})`}
          stroke="#090d1a"
          strokeWidth={3.5}
        />

        {/* Olhos expressivos */}
        {effHumor === 'eliminado' ? (
          <g stroke="#ef4444" strokeWidth={4} strokeLinecap="round">
            <path d="M54 55l12 12M66 55l-12 12" />
            <path d="M86 55l12 12M98 55l-12 12" />
          </g>
        ) : pisca ? (
          <g stroke="#f8fafc" strokeWidth={3.8} strokeLinecap="round">
            <path d="M54 62h13M85 62h13" />
          </g>
        ) : effHumor === 'chocado' || effHumor === 'traido' ? (
          <g>
            <circle cx={60} cy={60} r={8.5} fill="#fff" />
            <circle cx={92} cy={60} r={8.5} fill="#fff" />
            <circle cx={60} cy={60} r={3} fill="#0f172a" />
            <circle cx={92} cy={60} r={3} fill="#0f172a" />
          </g>
        ) : effHumor === 'desconfiado' ? (
          <g>
            <rect x={52} y={58} width={16} height={7} rx={3.5} fill={cor} />
            <rect x={84} y={58} width={16} height={7} rx={3.5} fill={cor} />
            <path d="M51 54l18 4M101 54l-18 4" stroke="#f8fafc" strokeWidth={3} strokeLinecap="round" />
          </g>
        ) : effHumor === 'pensando' ? (
          <g>
            <circle cx={60} cy={58} r={6.5} fill="#e9d5ff" />
            <circle cx={92} cy={58} r={6.5} fill="#e9d5ff" />
            <circle cx={62} cy={56} r={2.5} fill="#1e1b4b" />
            <circle cx={94} cy={56} r={2.5} fill="#1e1b4b" />
          </g>
        ) : effHumor === 'vitorioso' || effHumor === 'lider' ? (
          <g stroke="#fde047" strokeWidth={4.2} strokeLinecap="round" fill="none">
            <path d="M53 63 Q60 53 67 63" />
            <path d="M85 63 Q92 53 99 63" />
          </g>
        ) : (
          <g>
            <circle cx={60} cy={60} r={6.8} fill="#f8fafc" />
            <circle cx={92} cy={60} r={6.8} fill="#f8fafc" />
            <circle cx={61.5} cy={59.5} r={3.4} fill={cor} />
            <circle cx={93.5} cy={59.5} r={3.4} fill={cor} />
            <circle cx={63} cy={57.5} r={1.4} fill="#fff" />
            <circle cx={95} cy={57.5} r={1.4} fill="#fff" />
          </g>
        )}

        {/* Boca / Onda de voz */}
        {effHumor === 'falando' ? (
          <rect
            x={64}
            y={74 - bocaAberta * 0.25}
            width={24}
            height={Math.max(4, bocaAberta)}
            rx={5}
            fill={cor}
            stroke="#fff"
            strokeWidth={1.6}
          />
        ) : effHumor === 'chocado' ? (
          <circle cx={76} cy={78} r={5.5} fill="#ef4444" stroke="#fff" strokeWidth={1.8} />
        ) : effHumor === 'traido' || effHumor === 'eliminado' ? (
          <path d="M65 81 Q76 73 87 81" stroke="#f87171" strokeWidth={3.4} strokeLinecap="round" fill="none" />
        ) : effHumor === 'desconfiado' ? (
          <path d="M66 78 L86 75" stroke="#e2e8f0" strokeWidth={3.2} strokeLinecap="round" />
        ) : effHumor === 'pensando' ? (
          <circle cx={81} cy={78} r={3.2} fill="#c084fc" />
        ) : (
          <path d="M66 76 Q76 84 86 76" stroke="#f8fafc" strokeWidth={3.2} strokeLinecap="round" fill="none" />
        )}

        {/* Acessorio unico da IA */}
        <AcessorioIA id={ia.id} cor={cor} f={f} />

        {/* Coroa dourada do Lider ou Campea */}
        {lider ? (
          <g transform="translate(54, -14) scale(1.85)">
            <path d="M3 16h18l-1.5-9-4.5 3.6-3-5.6-3 5.6-4.5-3.6L3 16z" fill="#fbbf24" stroke="#090d1a" strokeWidth={1.6} strokeLinejoin="round" />
            <rect x={3.5} y={16} width={17} height={2.5} rx={1} fill="#f59e0b" stroke="#090d1a" strokeWidth={1.3} />
          </g>
        ) : null}

        {/* X vermelho de eliminacao */}
        {eliminado ? (
          <g stroke="#ef4444" strokeWidth={7} strokeLinecap="round" opacity={0.9}>
            <path d="M34 36 L118 120" />
            <path d="M118 36 L34 120" />
          </g>
        ) : null}
      </svg>
    </div>
  );
};

// ---------- Cabeca / Medalhao compacto para baloes, placares, votos e grafos ----------
export const CabecaIA: React.FC<{
  id: string;
  size?: number;
  f?: number;
  borda?: string;
  eliminado?: boolean;
  lider?: boolean;
  humor?: HumorIA;
  elencoMap?: Record<string, ElencoIA>;
}> = ({id, size = 56, f = 0, borda, eliminado = false, lider = false, humor = 'neutro', elencoMap}) => {
  const ia = getIA(id, elencoMap);
  const cor = ia.cor || CORES_IA[ia.id] || '#38bdf8';
  const corBorda = borda ?? (eliminado ? '#ef4444' : cor);
  return (
    <div
      style={{
        position: 'relative',
        width: size,
        height: size,
        borderRadius: Math.round(size * 0.24),
        background: `radial-gradient(circle at 30% 25%, ${cor}44, #090e1e 85%)`,
        border: `${size >= 60 ? 3.5 : 2.5}px solid ${corBorda}`,
        overflow: 'hidden',
        flex: 'none',
        boxShadow: '0 4px 12px rgba(0,0,0,0.45)',
      }}
    >
      <div style={{position: 'absolute', left: -size * 0.14, top: size * 0.02}}>
        <AvatarParedao
          id={ia.id}
          size={size * 1.28}
          f={f}
          humor={humor}
          eliminado={eliminado}
          lider={lider}
          elencoMap={elencoMap}
        />
      </div>
    </div>
  );
};

// ---------- Placa de nome da IA ----------
export const EtiquetaIA: React.FC<{
  id: string;
  sub?: string;
  tamanho?: 'sm' | 'md' | 'lg';
  destaque?: boolean;
  elencoMap?: Record<string, ElencoIA>;
}> = ({id, sub, tamanho = 'md', destaque = false, elencoMap}) => {
  const ia = getIA(id, elencoMap);
  const fs = tamanho === 'lg' ? 28 : tamanho === 'sm' ? 16 : 21;
  return (
    <div
      style={{
        display: 'inline-flex',
        flexDirection: 'column',
        alignItems: 'center',
        background: destaque ? `linear-gradient(180deg, ${ia.cor}, #0f172a)` : 'rgba(24,10,40,0.92)',
        border: `2.5px solid ${ia.cor}`,
        borderRadius: 10,
        padding: tamanho === 'sm' ? '2px 9px' : '4px 14px',
        boxShadow: destaque ? `0 0 18px ${ia.cor}88` : '0 4px 10px rgba(0,0,0,0.5)',
      }}
    >
      <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: fs, color: '#fff', lineHeight: 1.05, whiteSpace: 'nowrap'}}>
        {ia.apelido}
      </span>
      {sub ? (
        <span style={{fontFamily: FONTE, fontWeight: 700, fontSize: Math.max(11, fs - 8), color: '#cbd5e1', lineHeight: 1.1, whiteSpace: 'nowrap'}}>
          {sub}
        </span>
      ) : null}
    </div>
  );
};
