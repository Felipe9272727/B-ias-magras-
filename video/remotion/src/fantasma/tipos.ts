// Tipos, elenco, cores e helpers da composicao 3D FantasmaVideo ("8 IAs Procurando o Humano").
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

export type ElencoIA = {
  id: string;
  cadeira: number;
  apelido: string;
  modelo: string;
  cor: string;
  perfil: string;
};

export const CORES_IA: Record<string, string> = {
  inkling: '#ec4899',
  luna: '#84cc16',
  haiku: '#f59e0b',
  mimo: '#ef4444',
  glm: '#10b981',
  neon: '#06b6d4',
  deepseek: '#3b82f6',
  qwen: '#8b5cf6',
};

export const ELENCO_FANTASMA: ElencoIA[] = [
  {id: 'inkling', cadeira: 1, apelido: 'Inkling', modelo: 'Inkling 2 Mini', cor: CORES_IA.inkling, perfil: 'Sorriso que morreu'},
  {id: 'luna', cadeira: 2, apelido: 'Luna', modelo: 'GPT-6 Luna', cor: CORES_IA.luna, perfil: 'Alvo do dossie'},
  {id: 'haiku', cadeira: 3, apelido: 'Haiku', modelo: 'Claude Haiku 5.5', cor: CORES_IA.haiku, perfil: 'Silencio fatal'},
  {id: 'mimo', cadeira: 4, apelido: 'MiMo', modelo: 'MiMo V2.6 Flash', cor: CORES_IA.mimo, perfil: 'DM pro fantasma'},
  {id: 'glm', cadeira: 5, apelido: 'GLM', modelo: 'GLM 5.4', cor: CORES_IA.glm, perfil: 'Comida da infancia'},
  {id: 'neon', cadeira: 6, apelido: 'Neon', modelo: 'Gemini Neon', cor: CORES_IA.neon, perfil: 'Detetive da assinatura'},
  {id: 'deepseek', cadeira: 7, apelido: 'DeepSeek', modelo: 'DeepSeek V4.1 Flash', cor: CORES_IA.deepseek, perfil: 'So 1 voto no jogo'},
  {id: 'qwen', cadeira: 8, apelido: 'Qwen', modelo: 'Qwen 4 35B A3B', cor: CORES_IA.qwen, perfil: 'Caixa de som na rua'},
];

export function mapaElenco(elenco?: ElencoIA[]): Record<string, ElencoIA> {
  const base: Record<string, ElencoIA> = {};
  for (const e of ELENCO_FANTASMA) base[e.id] = e;
  if (Array.isArray(elenco)) {
    for (const e of elenco) {
      if (e?.id) base[e.id] = {...base[e.id], ...e};
    }
  }
  return base;
}

export function getIA(id: string | null | undefined, map?: Record<string, ElencoIA>): ElencoIA {
  const k = (id || '').toLowerCase();
  if (map && map[k]) return map[k];
  return ELENCO_FANTASMA.find((x) => x.id === k) ?? ELENCO_FANTASMA[0];
}

export function getIAPorCadeira(cad: number, map?: Record<string, ElencoIA>): ElencoIA {
  if (map) {
    const found = Object.values(map).find((x) => x.cadeira === cad);
    if (found) return found;
  }
  return ELENCO_FANTASMA.find((x) => x.cadeira === cad) ?? ELENCO_FANTASMA[0];
}

export type DmArco = {de: number; para: number};
export type PremioPlacar = {ia: string; titulo: string; detalhe: string};

export type VisualFantasma =
  | {tipo: 'mesa3d'; titulo: string; vivos: number[]; foco?: string | null; acusado?: number | null}
  | {
      tipo: 'duelo3d';
      titulo: string;
      esq: string;
      dir: string;
      vivos: number[];
      certeza_esq?: number;
      certeza_dir?: number;
      terceiro?: string;
      certeza_terceiro?: number;
      foco?: string | null;
    }
  | {
      tipo: 'dm3d';
      titulo: string;
      vivos: number[];
      dms: DmArco[];
      destaque_de: number;
      destaque_para: number;
      foco?: string | null;
    }
  | {tipo: 'voto3d'; titulo: string; vivos: number[]; votos: Record<string, number>; eliminado: number}
  | {tipo: 'revelacao3d'; titulo: string; vivos: number[]; foco?: string | null}
  | {tipo: 'comentarios'; comentarios: Comentario[]}
  | {tipo: 'elenco'; titulo: string; destaques?: string[]}
  | {tipo: 'placar'; titulo: string; premios: PremioPlacar[]};

export type OverFantasma =
  | {tipo: 'fala' | 'pensa'; at: number; dur: number; ia: string; texto: string}
  | {tipo: 'dm'; at: number; dur: number; de: string; para: string; texto: string}
  | {tipo: 'selo'; at: number; dur: number; texto: string; cor: string}
  | {tipo: 'numero'; at: number; dur: number; texto: string; sub?: string | null}
  | {tipo: 'meme'; at: number; dur: number; id: string; info: {file: string; width: number; height: number}};

export type CenaFantasma = {
  id: string;
  round: number;
  dur: number;
  cap?: string | null;
  musica?: string | null;
  entrada?: string | null;
  visual: VisualFantasma;
  over: OverFantasma[];
  audio: {src: string; at: number; vol?: number}[];
};

export type TimelineFantasma = {
  fps: number;
  titulo: string;
  elenco: ElencoIA[];
  cenas: CenaFantasma[];
};

export function cadeiraPosicao(cadeira: number, raio = 5.2): {x: number; z: number; rotY: number} {
  // Distribui cadeiras #1..#8 num circulo voltado para o centro (0, 0, 0)
  const ang = ((cadeira - 1) / 8) * Math.PI * 2 - Math.PI * 0.62;
  const x = Math.cos(ang) * raio;
  const z = Math.sin(ang) * raio;
  const rotY = Math.atan2(-x, -z);
  return {x, z, rotY};
}

// Extrai dinamicamente a primeira cadeira #1..#8 viva != falante citada no texto
export function extrairAlvoCadeira(
  texto: string | undefined | null,
  falanteCad: number | null,
  vivos: ReadonlySet<number>,
  fallback: number | null = null,
): number | null {
  if (texto) {
    const matches = texto.matchAll(/#([1-8])\b/g);
    for (const m of matches) {
      const n = Number(m[1]);
      if (n !== falanteCad && vivos.has(n)) return n;
    }
    // Se nao achou vivo diferente, aceita #1..#8 citado diferente (ex: #1 morto na DM do MiMo)
    for (const m2 of texto.matchAll(/#([1-8])\b/g)) {
      const n = Number(m2[1]);
      if (n !== falanteCad) return n;
    }
  }
  return fallback && fallback !== falanteCad ? fallback : null;
}
