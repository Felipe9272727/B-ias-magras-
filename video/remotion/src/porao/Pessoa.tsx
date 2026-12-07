// Personagens humanos 2D do "Porão" (cada IA tem um visual fixo). Tudo em SVG, sem emoji.
import React from 'react';

export type Cabelo = 'curto' | 'longo' | 'coque' | 'rabo' | 'cacheado' | 'careca' | 'chapeu' | 'franja';
export type Extra = 'oculos' | 'barba' | 'bigode' | 'lenco' | 'macacao' | 'avental' | 'xale' | 'suspensorio';

export type Visual = {
  pele: string;
  cabelo: Cabelo;
  corCabelo: string;
  camisa: string;
  calca: string;
  sapato: string;
  extras?: Extra[];
  saia?: boolean;
};

export type Estado = 'normal' | 'falando' | 'pensando' | 'susto' | 'morta' | 'sorriso' | 'brava';

// Visual fixo de cada IA do elenco (a cor da camisa é a cor da IA no vídeo)
export const VISUAIS: Record<string, Visual> = {
  minimax: {pele: '#e8b48a', cabelo: 'curto', corCabelo: '#1f1a17', camisa: '#f97316', calca: '#4b5563', sapato: '#3a2a1e', extras: ['oculos', 'suspensorio']},
  sonnet: {pele: '#f1c6a0', cabelo: 'coque', corCabelo: '#9ca3af', camisa: '#c2410c', calca: '#7c2d12', sapato: '#2b1d14', extras: ['xale', 'avental'], saia: true},
  qwen: {pele: '#d9a173', cabelo: 'longo', corCabelo: '#3b2417', camisa: '#8b5cf6', calca: '#1e3a5f', sapato: '#3a2a1e'},
  luna: {pele: '#f3d2b3', cabelo: 'rabo', corCabelo: '#e7b860', camisa: '#84cc16', calca: '#365314', sapato: '#4a3524', extras: ['lenco'], saia: true},
  mimo: {pele: '#a8714c', cabelo: 'cacheado', corCabelo: '#24150d', camisa: '#ef4444', calca: '#3f3f46', sapato: '#2b1d14'},
  glm: {pele: '#c98b63', cabelo: 'chapeu', corCabelo: '#5b3a22', camisa: '#10b981', calca: '#3b5b8a', sapato: '#3a2a1e', extras: ['barba', 'macacao']},
  deepseek: {pele: '#7a4a2e', cabelo: 'franja', corCabelo: '#120c08', camisa: '#3b82f6', calca: '#57534e', sapato: '#221811', extras: ['bigode']},
};

const TRACO = '#2a1d14';

type Props = {
  v: Visual;
  estado?: Estado;
  frame?: number;
  semente?: number;
  olhar?: number; // -1 esquerda, 1 direita
  altura?: number; // px na tela (o desenho tem 360 de altura)
  mascara?: Visual | null; // traidora usando o rosto da vítima (mostra o rosto da vítima, com o corpo dela)
};

export const Pessoa: React.FC<Props> = ({v, estado = 'normal', frame = 0, semente = 0, olhar = 0, altura = 280, mascara = null}) => {
  const ex = new Set(v.extras ?? []);
  const rosto = mascara ?? v;
  const morta = estado === 'morta';
  const resp = morta ? 0 : Math.sin((frame + semente * 13) / 18) * 2.2; // respiração
  const piscando = !morta && (frame + semente * 37) % 97 < 4;
  const falando = estado === 'falando';
  const boca = falando ? 4 + Math.abs(Math.sin((frame + semente) / 2.6)) * 9 : 0;
  const braco = falando ? Math.sin((frame + semente * 7) / 6) * 10 : 0;
  const dx = olhar * 4;
  const w = (altura * 200) / 360;

  const olhos = () => {
    if (morta) {
      return (
        <g stroke={TRACO} strokeWidth={4} strokeLinecap="round">
          <path d={`M${78 + dx} ${86} l10 10 M${88 + dx} ${86} l-10 10`} />
          <path d={`M${112 + dx} ${86} l10 10 M${122 + dx} ${86} l-10 10`} />
        </g>
      );
    }
    const ry = piscando ? 1.2 : estado === 'susto' ? 7.5 : 6;
    return (
      <g fill={TRACO}>
        <ellipse cx={83 + dx} cy={91} rx={estado === 'susto' ? 6 : 5} ry={ry} />
        <ellipse cx={117 + dx} cy={91} rx={estado === 'susto' ? 6 : 5} ry={ry} />
        {!piscando && <circle cx={85 + dx} cy={89} r={1.6} fill="#fff" />}
        {!piscando && <circle cx={119 + dx} cy={89} r={1.6} fill="#fff" />}
      </g>
    );
  };

  const sobrancelhas = () => {
    const brava = estado === 'brava';
    const pens = estado === 'pensando';
    return (
      <g stroke={rosto.corCabelo === '#9ca3af' ? '#6b7280' : TRACO} strokeWidth={4} strokeLinecap="round" fill="none">
        <path d={brava ? 'M73 76 L92 82' : pens ? 'M73 78 Q83 72 93 77' : 'M73 78 Q83 74 93 78'} />
        <path d={brava ? 'M127 76 L108 82' : pens ? 'M107 74 Q117 70 127 72' : 'M107 78 Q117 74 127 78'} />
      </g>
    );
  };

  const bocaEl = () => {
    if (morta) return <path d="M88 118 Q100 112 112 118" stroke={TRACO} strokeWidth={3.5} fill="none" strokeLinecap="round" />;
    if (falando) return <ellipse cx={100} cy={117} rx={9} ry={boca / 2 + 1} fill="#5a1f1f" stroke={TRACO} strokeWidth={2.5} />;
    if (estado === 'susto') return <ellipse cx={100} cy={119} rx={6} ry={8} fill="#5a1f1f" stroke={TRACO} strokeWidth={2.5} />;
    if (estado === 'sorriso') return <path d="M86 112 Q100 128 114 112" stroke={TRACO} strokeWidth={3.5} fill="#7a2a2a" strokeLinecap="round" />;
    if (estado === 'brava') return <path d="M88 120 Q100 113 112 120" stroke={TRACO} strokeWidth={3.5} fill="none" strokeLinecap="round" />;
    if (estado === 'pensando') return <path d="M92 118 L110 116" stroke={TRACO} strokeWidth={3.5} strokeLinecap="round" />;
    return <path d="M89 114 Q100 122 111 114" stroke={TRACO} strokeWidth={3.5} fill="none" strokeLinecap="round" />;
  };

  const cabeloTras = () => {
    const c = rosto.corCabelo;
    switch (rosto.cabelo) {
      case 'longo':
        return <path d="M56 80 Q54 40 100 38 Q146 40 144 80 L150 170 Q100 182 50 170 Z" fill={c} stroke={TRACO} strokeWidth={3} />;
      case 'rabo':
        return <path d="M136 70 Q176 84 162 150 Q156 168 146 160 Q160 120 132 92 Z" fill={c} stroke={TRACO} strokeWidth={3} />;
      case 'cacheado':
        return (
          <g fill={c} stroke={TRACO} strokeWidth={3}>
            {[[58, 70], [64, 46], [84, 34], [108, 32], [130, 40], [142, 62], [146, 88], [54, 94], [60, 116], [142, 112]].map(([x, y], i) => (
              <circle key={i} cx={x} cy={y} r={17} />
            ))}
          </g>
        );
      case 'coque':
        return <circle cx={100} cy={36} r={20} fill={c} stroke={TRACO} strokeWidth={3} />;
      default:
        return null;
    }
  };

  const cabeloFrente = () => {
    const c = rosto.corCabelo;
    switch (rosto.cabelo) {
      case 'curto':
        return <path d="M58 84 Q56 44 100 42 Q144 44 142 84 Q130 62 100 62 Q74 62 58 84 Z" fill={c} stroke={TRACO} strokeWidth={3} />;
      case 'franja':
        return <path d="M58 82 Q58 44 100 42 Q142 44 142 82 L134 70 L122 78 L110 66 L96 78 L84 66 L72 78 Z" fill={c} stroke={TRACO} strokeWidth={3} />;
      case 'longo':
        return <path d="M58 86 Q60 46 100 44 Q140 46 142 86 Q122 64 102 60 Q86 72 58 86 Z" fill={c} stroke={TRACO} strokeWidth={3} />;
      case 'rabo':
        return <path d="M58 84 Q60 46 100 44 Q140 46 142 84 Q124 60 100 58 Q78 60 58 84 Z" fill={c} stroke={TRACO} strokeWidth={3} />;
      case 'coque':
        return <path d="M58 84 Q60 50 100 50 Q140 50 142 84 Q126 64 100 64 Q74 64 58 84 Z" fill={c} stroke={TRACO} strokeWidth={3} />;
      case 'cacheado':
        return (
          <g fill={c} stroke={TRACO} strokeWidth={3}>
            {[[72, 56], [92, 50], [112, 50], [130, 58]].map(([x, y], i) => (
              <circle key={i} cx={x} cy={y} r={14} />
            ))}
          </g>
        );
      case 'chapeu':
        return (
          <g stroke={TRACO} strokeWidth={3}>
            <path d="M60 80 Q100 70 140 80 L136 90 Q100 84 64 90 Z" fill={c} />
            <ellipse cx={100} cy={62} rx={62} ry={12} fill="#d9b46a" />
            <path d="M68 62 Q70 22 100 20 Q130 22 132 62 Z" fill="#e3c27e" />
            <path d="M68 52 Q100 58 132 52 L132 60 Q100 66 68 60 Z" fill="#8b3a2a" />
          </g>
        );
      default:
        return null;
    }
  };

  const torsoCor = ex.has('macacao') ? '#3b5b8a' : v.camisa;

  return (
    <svg width={w} height={altura} viewBox="0 -30 200 390" style={{overflow: 'visible', display: 'block'}}>
      <ellipse cx={100} cy={352} rx={58} ry={10} fill="rgba(0,0,0,0.35)" />
      <g transform={morta ? 'rotate(-86 100 330) translate(0 30)' : `translate(0 ${-resp})`}>
        {/* pernas */}
        {v.saia ? (
          <g stroke={TRACO} strokeWidth={3}>
            <rect x={80} y={262} width={16} height={78} rx={6} fill={v.pele} />
            <rect x={104} y={262} width={16} height={78} rx={6} fill={v.pele} />
            <path d="M66 238 L134 238 L148 296 L52 296 Z" fill={v.calca} />
          </g>
        ) : (
          <g stroke={TRACO} strokeWidth={3}>
            <rect x={74} y={246} width={24} height={96} rx={8} fill={v.calca} />
            <rect x={102} y={246} width={24} height={96} rx={8} fill={v.calca} />
          </g>
        )}
        <g fill={v.sapato} stroke={TRACO} strokeWidth={3}>
          <ellipse cx={84} cy={344} rx={18} ry={9} />
          <ellipse cx={116} cy={344} rx={18} ry={9} />
        </g>
        {/* braços */}
        <g stroke={TRACO} strokeWidth={3}>
          <g transform={`rotate(${8 + braco} 66 156)`}>
            <rect x={52} y={150} width={22} height={92} rx={11} fill={v.camisa} />
            <circle cx={63} cy={246} r={11} fill={v.pele} />
          </g>
          <g transform={`rotate(${-8 - braco * 0.6} 134 156)`}>
            <rect x={126} y={150} width={22} height={92} rx={11} fill={v.camisa} />
            <circle cx={137} cy={246} r={11} fill={v.pele} />
          </g>
        </g>
        {/* tronco */}
        <path d="M66 150 Q100 136 134 150 L132 254 Q100 262 68 254 Z" fill={v.camisa} stroke={TRACO} strokeWidth={3} />
        {ex.has('macacao') && (
          <g stroke={TRACO} strokeWidth={3}>
            <path d="M76 186 L124 186 L130 254 Q100 262 70 254 Z" fill={torsoCor} />
            <path d="M80 186 L78 150 M120 186 L122 150" strokeWidth={6} stroke={torsoCor} />
            <circle cx={82} cy={192} r={3.5} fill="#e5c07b" />
            <circle cx={118} cy={192} r={3.5} fill="#e5c07b" />
          </g>
        )}
        {ex.has('suspensorio') && (
          <g stroke="#3a2a1e" strokeWidth={7} strokeLinecap="round">
            <path d="M82 150 L86 252" />
            <path d="M118 150 L114 252" />
          </g>
        )}
        {ex.has('avental') && <path d="M78 178 L122 178 L128 262 L72 262 Z" fill="#f5ecd7" stroke={TRACO} strokeWidth={3} />}
        {ex.has('xale') && <path d="M62 148 Q100 196 138 148 L140 172 Q100 222 60 172 Z" fill="#7c3aed" fillOpacity={0.0} stroke="none" />}
        {ex.has('xale') && <path d="M62 148 Q100 196 138 148 L136 170 Q100 214 64 170 Z" fill="#a16207" stroke={TRACO} strokeWidth={3} />}
        {/* pescoço e cabeça */}
        <rect x={90} y={124} width={20} height={24} fill={rosto.pele} stroke={TRACO} strokeWidth={3} />
        {ex.has('lenco') && <path d="M80 140 L120 140 L100 162 Z" fill="#facc15" stroke={TRACO} strokeWidth={3} />}
        {cabeloTras()}
        <ellipse cx={58} cy={96} rx={7} ry={11} fill={rosto.pele} stroke={TRACO} strokeWidth={3} />
        <ellipse cx={142} cy={96} rx={7} ry={11} fill={rosto.pele} stroke={TRACO} strokeWidth={3} />
        <ellipse cx={100} cy={92} rx={42} ry={46} fill={rosto.pele} stroke={TRACO} strokeWidth={3} />
        <ellipse cx={74} cy={106} rx={8} ry={5} fill="#e0767a" opacity={0.35} />
        <ellipse cx={126} cy={106} rx={8} ry={5} fill="#e0767a" opacity={0.35} />
        {sobrancelhas()}
        {olhos()}
        <path d="M100 96 Q96 106 101 108" stroke={TRACO} strokeWidth={2.5} fill="none" strokeLinecap="round" />
        {(mascara ? new Set(mascara.extras ?? []) : ex).has('barba') && (
          <path d="M60 100 Q62 140 100 142 Q138 140 140 100 Q128 124 100 124 Q72 124 60 100 Z" fill={rosto.corCabelo} stroke={TRACO} strokeWidth={3} />
        )}
        {(mascara ? new Set(mascara.extras ?? []) : ex).has('bigode') && <path d="M84 110 Q100 102 116 110 Q100 108 84 110 Z" fill={rosto.corCabelo} stroke={TRACO} strokeWidth={2.5} />}
        {bocaEl()}
        {cabeloFrente()}
        {(mascara ? new Set(mascara.extras ?? []) : ex).has('oculos') && (
          <g stroke={TRACO} strokeWidth={3} fill="rgba(255,255,255,0.15)">
            <circle cx={83 + dx} cy={91} r={12} />
            <circle cx={117 + dx} cy={91} r={12} />
            <path d={`M95 ${91} L105 91`} />
          </g>
        )}
        {mascara && (
          // costura da "máscara": só o espectador repara (linha pontilhada em volta do rosto)
          <ellipse cx={100} cy={92} rx={45} ry={49} fill="none" stroke="#dc2626" strokeWidth={3} strokeDasharray="6 6" opacity={0.85} />
        )}
      </g>
      {estado === 'pensando' && !morta && (
        <g fill="#fff" stroke={TRACO} strokeWidth={2.5} opacity={0.95}>
          <circle cx={156} cy={30} r={6} />
          <circle cx={170} cy={10} r={9} />
        </g>
      )}
    </svg>
  );
};
