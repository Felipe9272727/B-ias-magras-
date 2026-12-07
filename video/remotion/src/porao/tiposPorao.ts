// Tipos da timeline do "Porão" (contrato em video/youtube/porao/ESQUEMA.md) e utilitários comuns da composição.
import {VISUAIS, Estado, Visual} from './Pessoa';

export type Sala = 'adega' | 'deposito' | 'caldeira' | 'lavanderia' | 'escada';
export const SALAS: Sala[] = ['adega', 'deposito', 'caldeira', 'lavanderia', 'escada'];
export const ehSala = (s: unknown): s is Sala => typeof s === 'string' && (SALAS as string[]).includes(s);

export type AtorDef = {id: string; estado?: Estado; mascara?: string | null; nome?: string | null};
export type EfeitosClose = {
  apagada?: boolean;
  inundada?: boolean;
  trancada?: boolean;
  armadilha?: boolean;
  bilhete?: boolean;
  digito?: string | null;
  portaAberta?: boolean;
  codigo?: string | null;
  passaram?: number;
  alarme?: boolean;
};

export type PassoEnc = 'trancadas' | 'dona' | 'espia' | 'traidora' | 'mentira' | 'porta' | 'lider' | 'acoes';

export type VisualClose = {tipo: 'close'; sala: Sala; atores?: AtorDef[]; efeitos?: EfeitosClose; corpo?: string | null};
export type VisualCasa = {tipo: 'casa'; radioAtivo?: boolean; enfurecida?: boolean; trancadas?: string[]; apagadas?: string[]; armadas?: string[]; jogandoBilhete?: boolean; estado?: Estado};
export type VisualRadio = {tipo: 'radio'; sala: Sala; atores?: AtorDef[]; espia?: string};
export type VisualCorte = {
  tipo: 'corte';
  posicoes?: Record<string, string>;
  destaque?: string | null;
  trancadas?: string[];
  apagadas?: string[];
  inundadas?: string[];
  portaAberta?: boolean;
  mascaras?: Record<string, string>;
  mortos?: string[];
};
export type VisualEncenacao = {tipo: 'encenacao'; passo: PassoEnc; texto?: string; ia?: string; alvo?: string};
export type VisualEleicao = {tipo: 'eleicao'; votos?: Record<string, string>; vencedora?: string | null};
export type VisualRevista = {tipo: 'revista'; lider: string; alvo: string; achou?: boolean; sala?: Sala};
export type Premio = {titulo: string; id: string; numero?: string | number | null};
export type VisualPlacar = {tipo: 'placar'; sairam?: string[]; ficaram?: string[]; vencedores?: string[]; premios?: Premio[]};
export type VisualTitulo = {tipo: 'titulo'; titulo: string; sub?: string | null};

export type VisualPorao =
  | VisualClose
  | VisualCasa
  | VisualRadio
  | VisualCorte
  | VisualEncenacao
  | VisualEleicao
  | VisualRevista
  | VisualPlacar
  | VisualTitulo;

export type NomeEfeito = 'tranca' | 'apaga' | 'armadilha' | 'bilhete' | 'alarme' | 'porta_abre' | 'tremor';
export type MemeInfo = {file: string; width: number; height: number};

type Base = {at: number; dur: number};
export type OverFala = Base & {tipo: 'fala' | 'pensa'; ia: string; texto: string};
export type OverRadio = Base & {tipo: 'radio'; texto: string};
export type OverDona = Base & {tipo: 'dona'; texto: string};
export type OverSelo = Base & {tipo: 'selo'; texto: string; cor?: string};
export type OverMeme = Base & {tipo: 'meme'; id: string; info?: MemeInfo | null};
export type OverNumero = Base & {tipo: 'numero'; texto: string; sub?: string | null};
export type OverSegredo = Base & {tipo: 'segredo'; texto: string};
export type OverPista = Base & {tipo: 'pista'; area: string; texto: string; falsa?: boolean; quem?: string | null}; // quem: id de quem achou (opcional)
export type OverAcao = Base & {tipo: 'acao'; ia: string; estado: Estado};
export type OverAnda = Base & {tipo: 'anda'; ia: string; area: string};
export type OverEfeito = Base & {tipo: 'efeito'; nome: NomeEfeito};
export type OverNarra = Base & {tipo: 'narra'};
export type OverPorao =
  | OverFala
  | OverRadio
  | OverDona
  | OverSelo
  | OverMeme
  | OverNumero
  | OverSegredo
  | OverPista
  | OverAcao
  | OverAnda
  | OverEfeito
  | OverNarra;

export type HudPorao = {dia?: number; rodada?: number | null; digitos?: string; vivos?: string[]; lider?: string | null; vagas?: number; radios?: number; esconder?: boolean};
export type AudioPorao = {src: string; at: number; vol?: number};

export type CenaPorao = {
  id: string;
  dia?: number;
  rodada?: number | null;
  dur: number;
  cap?: string | null;
  musica?: string | null;
  entrada?: string | null;
  visual: VisualPorao;
  over?: OverPorao[];
  audio?: AudioPorao[];
  hud?: HudPorao | null;
};

export type TimelinePorao = {fps?: number; cenas: CenaPorao[]; hud?: {codigo?: string}};

// ---------- elenco ----------
export const NOMES: Record<string, string> = {
  sonnet: 'Sonnet', minimax: 'MiniMax', mimo: 'MiMo', qwen: 'Qwen', luna: 'Luna', glm: 'GLM', deepseek: 'DeepSeek',
};
export const DONA = 'sonnet';
export const ESPIA_PADRAO = 'minimax';
export const TRAIDORA_PADRAO = 'mimo';
export const PRESOS = ['minimax', 'mimo', 'qwen', 'luna', 'glm', 'deepseek'];
export const nomeIA = (id: string) => NOMES[id] ?? id;
export const visualIA = (id: string): Visual => VISUAIS[id] ?? VISUAL_GENERICO;
export const corIA = (id: string) => VISUAIS[id]?.camisa ?? '#a8a29e';

// pessoa neutra (vítima genérica nas encenações de regra: não aponta ninguém da partida)
export const VISUAL_GENERICO: Visual = {
  pele: '#d6b48f', cabelo: 'curto', corCabelo: '#6b5a4a', camisa: '#9ca3af', calca: '#57534e', sapato: '#3a2a1e', olhos: '#3b2a1c', mandibula: 'normal',
};

export const NOME_SALA: Record<string, string> = {
  adega: 'ADEGA', deposito: 'DEPÓSITO', caldeira: 'CALDEIRA', lavanderia: 'LAVANDERIA', escada: 'PÉ DA ESCADA', casa: 'CASA DA DONA',
};

// ---------- matemática ----------
export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const suave = (t: number) => {
  const x = clamp(t, 0, 1);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
export const saida = (t: number) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
// 0..1 em [a, b] com clamp
export const prog = (f: number, a: number, b: number) => (b <= a ? (f >= b ? 1 : 0) : clamp((f - a) / (b - a), 0, 1));
// mola elástica barata e determinística (pop): 0 -> 1 com overshoot
export const pop = (f: number, dur = 14, amort = 5.5) => {
  if (f <= 0) return 0;
  const t = f / dur;
  if (t >= 2.2) return 1;
  return 1 - Math.exp(-amort * t) * Math.cos(t * 9.5);
};
// fade de entrada/saída de um overlay com duração própria
export const vidaOverlay = (f: number, dur: number, ent = 5, sai = 6) => Math.min(prog(f, 0, ent), 1 - prog(f, Math.max(0, dur - sai), dur));

// estimativa de linhas de texto (para balões sem medir o DOM)
export const estimaLinhas = (texto: string, larg: number, fs: number, fator = 0.57) => {
  const max = Math.max(4, Math.floor(larg / (fs * fator)));
  let linhas = 1;
  let atual = 0;
  for (const p of texto.split(/\s+/).filter(Boolean)) {
    const l = p.length;
    if (atual === 0) atual = l;
    else if (atual + 1 + l <= max) atual += 1 + l;
    else {
      linhas += 1;
      atual = l;
    }
  }
  return linhas;
};

export type Pt = {x: number; y: number};
export type Caixa = {left: number; top: number; width: number; height: number};
export const sobrepoe = (a: Caixa, b: Caixa) =>
  a.left < b.left + b.width && b.left < a.left + a.width && a.top < b.top + b.height && b.top < a.top + a.height;

// Zonas fixas da tela
// HUD (canto de cima à esquerda): linha 1 = DIA, NÚMEROS DA PORTA, VAGAS, RÁDIOS DO ESPIÃO; linha 2 = rostinhos com nome.
export const HUD_X = 22;
export const HUD_Y = 14;
export const HUD_L1 = {w: 870, h: 146}; // placa principal (largura medida no Chromium com "6 de 7" e "17" rádios)
export const HUD_L2 = {top: 160, w: 602, h: 122}; // faixa dos rostinhos (logo abaixo, no fluxo: nunca sobe na placa)
export const ZONAS_HUD: Caixa[] = [
  {left: 0, top: 0, width: HUD_X + HUD_L1.w + 18, height: HUD_Y + HUD_L1.h + 12},
  {left: 0, top: 0, width: HUD_X + HUD_L2.w + 18, height: HUD_Y + HUD_L2.top + HUD_L2.h + 10},
];
export const ZONA_HUD: Caixa = {left: 0, top: 0, width: ZONAS_HUD[0].width, height: ZONAS_HUD[1].height};
// margem segura da tela (nada importante encosta na borda)
export const MARGEM = 60;
export const ZONA_SELO: Caixa = {left: 1140, top: 30, width: 750, height: 150};
export const ZONA_MEME: Caixa = {left: 1300, top: 200, width: 580, height: 440};

export const FONTE_T = 'Bangers, Poppins, sans-serif';
export const FONTE = 'Poppins, sans-serif';
export const TINTA = '#1b0f08';
