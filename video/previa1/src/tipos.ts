export type Deusa = 'gpt' | 'gemini' | 'claude';
export type Cam = [number, number, number];
export type Fonte = {tipo: 'imagem' | 'video' | 'tela'; arq?: string; tela?: string; fundo?: string; ini?: number; vel?: number; [k: string]: any};
export type Plano = {
  id: string; cap: string; ini: number; fim: number; q0: number; q1: number; cauda: number; estado: string; fonte: Fonte;
  camera: {de: Cam; ate: Cam} | null; curva: string; profundidade: number; passagem: {tipo: string; seg: number};
  ar: {tipo: string; forca?: number} | string | null; luz: {tipo: string; forca?: number} | string | null; mao: number; acaso: number; ano: number | null; lado: string | null;
};
export type Sobre = {tipo: string; t: number; dur: number; plano: string; iP: number; [k: string]: any};
export type OlhoT = {deusa: Deusa; nome: string | null; vaga: number; ini: number; fim: number; antes: boolean; estados: {t: number; aberto: boolean}[]};
export type AnoT = {ini: number; fim: number; passos: {t: number; v: number; seg: number}[]; grande: boolean};
export type Linha = {
  fps: number; largura: number; altura: number; total: number; dur: number; planos: Plano[]; olhos: OlhoT[]; anos: AnoT[]; sobre: Sobre[];
  fundo: {a: number; b: number; desfoque: number; escuro: number; pensa: number}[]; rascunhos: [number, number][]; fim: number; capitulos: {id: string; titulo: string; ini: number; fim: number; ano_de?: number; ano_ate?: number}[];
  trilha?: {arq: string; vol_db?: number; abaixa_db?: number} | null;
  cantos?: {ini: number; fim: number; texto: string; olhos: Record<string, boolean>; chega?: number}[];
  quem?: {ini: number; fim: number; de: string; nome: string; faz: string; tipo: string}[];
  prof?: Record<string, {foco: number; area: number; caixa: [number, number, number, number]}>; mapas?: number[];
};
