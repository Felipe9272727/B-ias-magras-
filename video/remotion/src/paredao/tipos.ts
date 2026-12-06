// Tipos, constantes e helpers compartilhados da composicao ParedaoVideo (Paredao das IAs - Temporada 1).
// ZERO emojis em todo o modulo.
import type React from 'react';
import type {Comentario} from '../amongus3/Comentarios';

export const FONTE = "'Poppins', 'Inter', system-ui, sans-serif";
export const FONTE_MONO = "'JetBrains Mono', ui-monospace, monospace";
export const FONTE_COMIC = "'Bangers', 'Poppins', sans-serif";

export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const CONTORNO = (px: number, cor = '#000'): React.CSSProperties => ({
  WebkitTextStroke: `${px}px ${cor}`,
  paintOrder: 'stroke fill',
});

export const PAINEL: React.CSSProperties = {
  background: 'linear-gradient(180deg, rgba(48,20,78,0.93) 0%, rgba(20,8,36,0.95) 100%)',
  border: '3px solid rgba(255,201,60,0.62)',
  borderRadius: 20,
  boxShadow: '0 14px 40px rgba(0,0,0,0.62), inset 0 0 0 1.5px rgba(255,255,255,0.08), inset 0 2px 0 rgba(255,233,168,0.18)',
};

export type IAId =
  | 'luna'
  | 'deepseek'
  | 'hydrogen'
  | 'inkling'
  | 'glm'
  | 'mimo'
  | 'qwen'
  | 'haiku'
  | 'minimax';

export type ElencoIA = {
  id: string;
  apelido: string;
  modelo: string;
  cor: string;
  perfil: string;
};

export const CORES_IA: Record<string, string> = {
  qwen: '#8b5cf6',
  minimax: '#f97316',
  inkling: '#ec4899',
  deepseek: '#3b82f6',
  glm: '#10b981',
  hydrogen: '#06b6d4',
  haiku: '#f59e0b',
  mimo: '#ef4444',
  luna: '#84cc16',
};

export const ELENCO_PADRAO: ElencoIA[] = [
  {id: 'luna', apelido: 'Luna', modelo: 'GPT-6 Luna', cor: CORES_IA.luna, perfil: 'Estrategista fria'},
  {id: 'deepseek', apelido: 'DeepSeek', modelo: 'DeepSeek V4.1 Flash', cor: CORES_IA.deepseek, perfil: 'Mente calculista'},
  {id: 'hydrogen', apelido: 'Hydrogen', modelo: 'Gemini 4 Hydrogen', cor: CORES_IA.hydrogen, perfil: 'Fiel às alianças'},
  {id: 'inkling', apelido: 'Inkling', modelo: 'Inkling 2 Mini', cor: CORES_IA.inkling, perfil: 'Observadora tática'},
  {id: 'glm', apelido: 'GLM', modelo: 'GLM 5.4', cor: CORES_IA.glm, perfil: 'Firme sob pressão'},
  {id: 'mimo', apelido: 'MiMo', modelo: 'MiMo V2.6 Flash', cor: CORES_IA.mimo, perfil: 'Sem filtro na fala'},
  {id: 'qwen', apelido: 'Qwen', modelo: 'Qwen 4 35B A3B', cor: CORES_IA.qwen, perfil: 'Foco nas estalecas'},
  {id: 'haiku', apelido: 'Haiku', modelo: 'Claude Haiku 5.5', cor: CORES_IA.haiku, perfil: 'Joga nos bastidores'},
  {id: 'minimax', apelido: 'MiniMax', modelo: 'MiniMax M4', cor: CORES_IA.minimax, perfil: 'Agressiva no início'},
];

export const JURADAS_ORDEM: string[] = [
  'minimax',
  'haiku',
  'qwen',
  'mimo',
  'glm',
  'inkling',
  'hydrogen',
];

export function mapaElenco(elenco?: ElencoIA[]): Record<string, ElencoIA> {
  const base: Record<string, ElencoIA> = {};
  for (const e of ELENCO_PADRAO) base[e.id] = e;
  if (Array.isArray(elenco)) {
    for (const e of elenco) {
      if (e && e.id) {
        base[e.id] = {
          ...base[e.id],
          ...e,
          cor: e.cor || base[e.id]?.cor || CORES_IA[e.id] || '#38bdf8',
        };
      }
    }
  }
  return base;
}

export function getIA(id: string | null | undefined, elencoMap?: Record<string, ElencoIA>): ElencoIA {
  const key = (id || '').toLowerCase();
  if (elencoMap && elencoMap[key]) return elencoMap[key];
  const found = ELENCO_PADRAO.find((x) => x.id === key);
  if (found) return found;
  return {
    id: key || 'ia',
    apelido: id ? id.charAt(0).toUpperCase() + id.slice(1) : 'IA',
    modelo: id || 'Modelo IA',
    cor: CORES_IA[key] || '#38bdf8',
    perfil: 'Participante',
  };
}

// ---------- Tipos de visual (8 cenarios canonicos) ----------
export type ComodoCasa = 'Sala' | 'Jardim' | 'Quarto VIP' | 'Xepa' | 'Confessionario';

export type FalsidadeRaw =
  | [string, string, string]
  | {autor: string; receptor: string; alvo_real: string};

export type Falsidade = {autor: string; receptor: string; alvo_real: string};

export function normalizarFalsidades(lista?: FalsidadeRaw[]): Falsidade[] {
  if (!Array.isArray(lista)) return [];
  const out: Falsidade[] = [];
  for (const item of lista) {
    if (Array.isArray(item) && item.length >= 3) {
      out.push({autor: String(item[0]), receptor: String(item[1]), alvo_real: String(item[2])});
    } else if (item && typeof item === 'object' && 'autor' in item) {
      out.push({
        autor: String(item.autor),
        receptor: String(item.receptor),
        alvo_real: String(item.alvo_real),
      });
    }
  }
  return out;
}

export type VisualCasa = {
  tipo: 'casa';
  comodo?: ComodoCasa | string;
  grafo_vivo?: boolean;
  foco?: string[];
  vip?: string[];
  xepa?: string[];
  falsidades?: FalsidadeRaw[];
  so_voce_ve?: string;
};

export type VisualConfessionario = {
  tipo: 'confessionario';
  ia?: string;
  alvo?: string | null;
  tipo_voto?: 'LIDER' | 'CASA' | 'DUPLO' | 'SEMIFINAL' | string;
  troca_ia?: boolean;
  evento_concreto?: string;
};

export type DadosArenaProva = {
  vencedor?: string;
  alvo?: number;
  pontos_vencedor?: number;
  valores?: Record<string, number>;
  palpites?: Record<string, number>;
  apostas?: Record<string, number>;
  escolhas?: Record<string, number>;
  sabotadas?: Record<string, number>;
  cooperaram?: string[];
  traiu?: string;
  pontos_luna?: number;
  [k: string]: unknown;
};

export type DadosArenaRestaUm = {
  ordem?: string[];
  sobra?: string;
  [k: string]: unknown;
};

export type DadosArenaTelaoSincerao = {
  autor?: string;
  vitima?: string;
  alvo_real?: string;
  texto_telao?: string;
  contraste?: string;
  [k: string]: unknown;
};

export type DadosArenaTelaoVAR = {
  total_falsidades?: number;
  deepseek?: number;
  luna?: number;
  [k: string]: unknown;
};

export type VisualArena = {
  tipo: 'arena';
  revela_at?: number;
  subtipo?: 'prova' | 'telao' | 'resta_um' | string;
  titulo?: string;
  dados?: DadosArenaProva | DadosArenaRestaUm | DadosArenaTelaoSincerao | DadosArenaTelaoVAR | Record<string, unknown>;
};

export type VotoAnimado = {de: string; para: string; at: number; peso?: number; marca?: string};

export type VisualPalco = {
  tipo: 'palco';
  votos?: VotoAnimado[];
  revela_at?: number;
  subtipo?: 'paredao' | 'eliminacao' | 'dupla' | 'semifinal' | 'coroacao' | string;
  emparedadas?: string[];
  eliminada?: string | string[] | null;
  placar?: Record<string, number>;
  top2?: string[];
  campea?: string;
  vice?: string;
  modo?: string;
};

export type VisualJuri = {
  tipo: 'juri';
  votos?: {jurada: string; voto: string; at: number}[];
  jurada?: string | null;
  finalista?: string | null;
  placar_final?: Record<string, number>;
  var_ativo?: boolean;
  troca_jurada?: boolean;
  modoAbertura?: boolean;
};

export type VisualElenco = {
  tipo: 'elenco';
  titulo?: string;
  destaques?: string[];
};

export type VisualComentarios = {
  tipo: 'comentarios';
  comentarios?: Comentario[];
  modo?: 'encerramento' | string;
  titulo?: string;
  sub?: string;
};

export type LinhaPremio = {
  rotulo: string;
  valor: string;
  quem?: string;
  cor?: string;
};

export type VisualPremios = {
  tipo: 'premios';
  titulo?: string;
  linhas?: LinhaPremio[];
};

export type VisualParedao =
  | VisualCasa
  | VisualConfessionario
  | VisualArena
  | VisualPalco
  | VisualJuri
  | VisualElenco
  | VisualComentarios
  | VisualPremios;

// ---------- Tipos de overlays, audio, cenas e timeline ----------
export type MemeParedaoInfo = {
  file: string;
  width: number;
  height: number;
  duration?: number;
};

export type OverParedao =
  | {tipo: 'fala' | 'pensa'; at: number; dur: number; ia: string; texto: string}
  | {tipo: 'var'; at: number; dur: number; jurada: string; finalista: string; texto: string}
  | {tipo: 'selo'; at: number; dur: number; texto: string; cor?: string}
  | {tipo: 'meme'; at: number; dur: number; id: string; pos?: string; info?: MemeParedaoInfo | null}
  | {tipo: 'numero'; at: number; dur: number; texto: string; sub?: string | null}
  | {tipo: 'marco'; at: number; dur: number; titulo: string; sub?: string | null}
  | {tipo: 'votos'; at: number; dur: number; titulo: string; sub?: string | null; votos: VotoAnimado[]};

export type AudioParedao = {
  src: string;
  at: number;
  vol?: number;
  dur?: number;
};

export type TipoTransicaoParedao = 'telao' | 'porta' | 'whoosh' | 'confessionario' | 'sirene';

export type CenaParedao = {
  id: string;
  dia?: number;
  dur: number;
  cap?: string | null;
  musica?: string | null;
  entrada?: TipoTransicaoParedao | string | null;
  visual?: VisualParedao;
  over?: OverParedao[];
  audio?: AudioParedao[];
};

export type TimelineParedao = {
  fps?: number;
  titulo?: string;
  elenco?: ElencoIA[];
  cenas: CenaParedao[];
};

// ---------- Helpers matematicos ----------
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

export const smoothstep = (x: number) => {
  const t = clamp01(x);
  return t * t * (3 - 2 * t);
};

export const sobrepoe = (a: {at: number; dur: number}, b: {at: number; dur: number}) =>
  a.at < b.at + b.dur && a.at + a.dur > b.at;

// Deriva lenta continua (+4% zoom + passeio seguro dentro das Safe Zones) obrigatoria em TODAS as cenas.
export function derivaCena(f: number, dur: number, seed = 0): {scale: number; tx: number; ty: number; transform: string} {
  const k = dur > 1 ? smoothstep(f / (dur - 1)) : 0;
  const scale = 1 + 0.04 * k;
  const dirX = seed % 2 === 0 ? 1 : -1;
  const tx = dirX * 8 * Math.sin(k * Math.PI * 0.85);
  const ty = 4 * k;
  return {
    scale,
    tx,
    ty,
    transform: `translate(${tx.toFixed(2)}px, ${ty.toFixed(2)}px) scale(${scale.toFixed(4)})`,
  };
}
