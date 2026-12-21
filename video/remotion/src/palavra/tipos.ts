import type {Estado} from './bonecos';
export type Dica = {ia: string; rodada: number; dica: string};
export type Visual = {
  tipo: 'mesa' | 'close' | 'duelo' | 'votos' | 'titulo' | 'regra' | 'cabeca' | 'placar' | 'cartas' | 'premios' | 'elenco';
  cenario?: string;
  partida?: number | null; // número da partida na tela
  categoria?: string;
  palavra?: string | null; // o que aparece em "SÓ VOCÊ VÊ"
  cartas?: Record<string, string>; // exceções: carta de cada IA ('' = em branco, IMPOSTORA)
  impostora?: string | null; // id | 'todas'
  dicas?: Dica[]; // já na mesa no começo da cena
  ordem?: string[];
  ia?: string;
  a?: string;
  b?: string;
  estados?: Record<string, Estado>;
  votos?: {de: string; em: string}[];
  palpites?: {dica: string; palpite: string; de?: string}[];
  pontos?: Record<string, number>;
  antes?: Record<string, number>;
  titulo?: string;
  sub?: string;
  ato?: string;
  passo?: number;
  abre?: boolean; // a cortina abre no começo da cena
  fecha?: boolean;
  premios?: {titulo: string; ia: string; numero: string; estado?: Estado}[];
  esconde?: boolean; // não mostra a tarja "SÓ VOCÊ VÊ"
  fora?: string; // quem foi a mais votada (cinza)
  tempos?: number[];
  cor?: string;
};
export type Over = {
  tipo: 'fala' | 'pensa' | 'dica' | 'selo' | 'meme' | 'numero' | 'acao' | 'narra' | 'voto' | 'palpite' | 'vira' | 'premio' | 'cena' | 'comentario' | 'foco' | 'passo' | 'cai';
  at: number;
  dur: number;
  ia?: string;
  texto?: string;
  sub?: string;
  cor?: string;
  estado?: Estado;
  k?: number;
  palpite?: string;
  rodada?: number;
  id?: string;
  nome?: string;
  lado?: 'esq' | 'dir';
  info?: {file: string; width: number; height: number};
};
export type Cena = {id: string; dur: number; musica?: string | null; visual: Visual; over: Over[]; audio?: {src: string; at: number; vol: number}[]};
export type Timeline = {fps: number; cenas: Cena[]};
