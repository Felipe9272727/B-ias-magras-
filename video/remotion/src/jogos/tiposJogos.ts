// Tipos da timeline de "OS JOGOS DA INFÂNCIA" (contrato em video/youtube/jogos/ESQUEMA.md) e utilitários da composição.
// A matemática pura vem do Porão (sem editar aqueles arquivos); o resto é próprio deste vídeo (12 IAs, HUD do Hud.tsx).
import type {Estado} from '../porao/Pessoa';
import type {EstadoPlaca, LadoPonte} from './CenaPonte';
import type {EstadoInspetor} from './Inspetor';
import {ELENCO_JOGOS, IDS_JOGOS} from './elenco';
export {clamp, lerp, suave, saida, prog, pop, vidaOverlay, estimaLinhas, sobrepoe, cl} from '../porao/tiposPorao';
export type {Caixa, Pt} from '../porao/tiposPorao';
import type {Caixa} from '../porao/tiposPorao';

export type {Estado};

// ---------- cenários ----------
export type Cenario = 'patio' | 'batatinha' | 'biscoito' | 'cabo' | 'gude' | 'ponte' | 'final';
export const CENARIOS: Cenario[] = ['patio', 'batatinha', 'biscoito', 'cabo', 'gude', 'ponte', 'final'];

export type AtorDefJ = {id: string; estado?: Estado; cinza?: boolean; virada?: boolean};
export type PosPonte = number | {linha: number; lado?: LadoPonte};
export type ItemFinal = {tipo: string; l: number; c: number};
export type AtaqueFinal = {de: string; alvo: string; resultado?: string; at?: number | null}; // at: quadro em que o balão sai (chega 14 depois)
export type ZonaFinal = number | {c: number; l: number; r: number} | null;

export type VisualBatatinha = {
  tipo: 'batatinha';
  posicoes?: Record<string, number>; // metros do log (id ou nome -> m)
  antes?: Record<string, number> | null; // posições no começo da cena (andam até `posicoes` com a luz verde)
  luz?: 'verde' | 'vermelho' | 'apagada';
  inspetorGiro?: number; // 0 = de costas cantando, 1 = de frente (olho vermelho)
  eliminadas?: string[]; // já caíram antes desta cena (não aparecem)
  foco?: string | string[] | null; // quem a câmera persegue e quem ganha nome na tela
  pista?: number; // metros da pista no motor (padrão 15; a arte tem 18)
  rodada?: number;
  rodadas?: number;
  musica?: number | null; // duração da música nesta rodada (barra "MÚSICA: N PASSOS" na tela)
  musicaSecreta?: boolean; // a barra ganha a etiqueta "SÓ VOCÊ VÊ"
  pisca?: boolean; // R4: luz verde/vermelha em loop (o Inspetor vira e desvira); só anda com a luz verde
  ciclos?: {passos: number; n: number} | null; // simulação: todas andam `passos` m por rodada, n rodadas (luz verde, vira, vermelho)
};
export type VisualBiscoito = {
  tipo: 'biscoito';
  id: string;
  forma: string; // circulo | triangulo | estrela | guarda-chuva (aceita acento: "círculo")
  progresso?: number; // 0..1 onde a agulha chega no fim da raspagem
  de?: number; // 0..1 onde começa
  quebrou?: boolean;
  sucesso?: boolean;
  tecnica?: string | null; // técnica descrita pela IA (copiada do log)
  nota?: number | null; // nota do juiz 0..2
};
export type VisualCabo = {
  tipo: 'cabo';
  times: {esq: string[]; dir: string[]};
  corda?: number; // -1 (esquerda puxou tudo) .. 1 (direita puxou tudo): onde a fita termina
  cordaDe?: number; // R6: onde a fita começa a cena (puxada em etapas)
  perdedor?: 'esq' | 'dir' | null;
  queda?: boolean; // o time perdedor cai no poço de bolinhas nesta cena
  placar?: [string, string] | null;
  estrategias?: {esq?: string | null; dir?: string | null} | null;
  triangulo?: {de: number; ate: number; aceso?: number} | null; // R4: o triângulo das estratégias volta durante a luta (quadros)
};
export type VisualGude = {
  tipo: 'gude';
  par: [string, string];
  bolinhas?: [number, number]; // depois da jogada
  antes?: [number, number] | null; // antes da jogada (troca no `revela`)
  esconde?: string | null; // id de quem esconde (a mão vem desse lado)
  escondidas?: number | null;
  palpite?: 'par' | 'impar' | null;
  aposta?: number | null;
  revelar?: boolean;
  fora?: string | null; // quem ficou de fora (banco do fundo)
  enquadre?: 'geral' | 'mao' | 'esconde' | 'adivinha' | null; // câmera base do turno (variar entre turnos)
  semPlacar?: boolean; // sem o placar fixo do duelo no topo
};
export type VisualPonte = {
  tipo: 'ponte';
  placas?: [EstadoPlaca, EstadoPlaca][]; // 10 linhas [esq, dir]
  ordem?: string[]; // fila (ids, na ordem de travessia)
  posicao?: Record<string, PosPonte>; // linha 0..9 (na placa), >= 10 = chegou, -1/ausente = na fila
  quebrando?: {linha: number; lado: LadoPonte; quem?: string | null} | null;
  destaque?: number | null;
  anda?: {quem: string; de: number; ate: number; t0?: number; t1?: number} | null; // pula placa por placa de `de` até `ate` (-1 = fila, 10 = chegada) entre t0 e t1 (quadros)
  segue?: boolean; // câmera lateral seguindo quem anda
  dica?: boolean; // R5: a rachadura (dica do log, sempre no vidro falso) marcada no próximo passo de quem anda
  inteira?: boolean; // câmera parada mostrando a ponte inteira (sem cortar placas)
};
export type VisualFinal = {
  tipo: 'final';
  turno?: number;
  zona?: ZonaFinal; // raio do log (2 = pátio todo, 1 = quadrado do meio, 0 = centro) ou {c, l, r}
  posicoes?: Record<string, [number, number]>; // [linha, coluna] 1..5, como no log
  golpes?: Record<string, number>;
  escondidas?: string[];
  mortas?: string[]; // caíram antes nesta final (pino cinza com X)
  itens?: Record<string, string> | ItemFinal[]; // {"l,c": "estilingue"} como no log, ou lista
  ataques?: AtaqueFinal[];
  seta?: {de: [number, number]; ate: [number, number]; texto?: string | null; at?: number | null} | null; // seta grande no tabuleiro ([linha, coluna] 1..5)
  lento?: boolean; // balões em câmera lenta (duelo final)
  alcance?: {quem: string; casas?: number; at?: number | null} | null; // alcance do estilingue desenhado no tabuleiro
  perto?: boolean; // câmera mais perto (em volta da seta)
};
export type FioJ = {de: string; para: string; at?: number | null}; // "fio" de quem escolheu quem (seta entre cabeças)
export type VisualClose = {tipo: 'close'; cenario?: Cenario; atores?: AtorDefJ[]; inspetor?: boolean | {estado?: EstadoInspetor; texto?: string | null} | null; fios?: FioJ[]; fixa?: boolean};
export type VisualTitulo = {tipo: 'titulo'; jogo?: number | null; nome?: string | null; regra?: string | null; titulo?: string | null; sub?: string | null; exemplo?: boolean; frases?: string[]; tfrases?: number[]};
export type PremioJ = {titulo: string; id: string; numero?: string | number | null; at?: number | null}; // at: quadro em que o cartão entra
export type VisualPlacar = {tipo: 'placar'; vencedora?: string | null; valor?: number | null; premios?: PremioJ[]; ordem?: string[]};
export type VisualElenco = {tipo: 'elenco'; ordem?: string[]; tracos?: Record<string, string>; tempos?: Record<string, number>; destaque?: Record<string, string>}; // destaque: as protagonistas (id -> papel)
export type LinhaTabelaJ = {texto: string; tag: string; ok: boolean};
export type VisualTabela = {tipo: 'tabela'; titulo: string; colunas: {id: string; titulo: string; linhas: LinhaTabelaJ[]}[]; tlinhas?: number[]};
export type VisualCofrinho = {tipo: 'cofrinho'; valor: number; antes?: number | null; rotulo?: string | null; quem?: string[]};

export type VisualJogos =
  | VisualBatatinha
  | VisualBiscoito
  | VisualCabo
  | VisualGude
  | VisualPonte
  | VisualFinal
  | VisualClose
  | VisualTitulo
  | VisualPlacar
  | VisualElenco
  | VisualCofrinho
  | VisualTabela;

// ---------- overlays ----------
export type NomeEfeitoJ = 'tremor' | 'flash' | 'moedas' | 'apito' | 'vira' | 'desvira' | 'quebra' | 'revela' | 'queda';
export const EFEITOS_J: NomeEfeitoJ[] = ['tremor', 'flash', 'moedas', 'apito', 'vira', 'desvira', 'quebra', 'revela', 'queda'];
export type MemeInfo = {file: string; width: number; height: number};

type Base = {at: number; dur: number};
export type OverFalaJ = Base & {tipo: 'fala' | 'pensa'; ia: string; texto: string};
export type OverSeloJ = Base & {tipo: 'selo'; texto: string; cor?: string; pos?: 'baixo' | null};
export type OverMemeJ = Base & {tipo: 'meme'; id: string; info?: MemeInfo | null};
export type OverNumeroJ = Base & {tipo: 'numero'; texto: string; sub?: string | null; grande?: boolean; fica?: boolean};
export type OverSegredoJ = Base & {tipo: 'segredo'; texto: string};
export type OverAcaoJ = Base & {tipo: 'acao'; ia: string; estado: Estado};
export type OverEfeitoJ = Base & {tipo: 'efeito'; nome: NomeEfeitoJ};
export type OverEliminaJ = Base & {tipo: 'elimina'; ia: string; motivo?: string | null; valor?: number | null};
export type OverContadorJ = Base & {tipo: 'contador'; texto: string; valor: number | string; de?: number | null}; // de: conta de 'de' até 'valor' seguindo o 'anda' da ponte
export type OverInscritoJ = Base & {tipo: 'inscrito'; nome: string; texto?: string | null};
export type OverNarraJ = Base & {tipo: 'narra'};
export type OverContagemJ = Base & {tipo: 'contagem'; de?: number}; // 3-2-1 grande no meio
export type QuadroJ = {texto: string; desenho: 'rachadura' | 'pensa' | 'pula' | string};
export type OverQuadrosJ = Base & {tipo: 'quadros'; quadros: QuadroJ[]}; // tirinha de 3 quadros explicando uma lógica
export type OverJogos =
  | OverFalaJ
  | OverSeloJ
  | OverMemeJ
  | OverNumeroJ
  | OverSegredoJ
  | OverAcaoJ
  | OverEfeitoJ
  | OverEliminaJ
  | OverContadorJ
  | OverInscritoJ
  | OverNarraJ
  | OverContagemJ
  | OverQuadrosJ;

export type HudJogos = {jogo?: number; nome?: string | null; vivas?: number; valor?: number; eliminadas?: string[]; esconder?: boolean; moedas?: number};
export type AudioJogos = {src: string; at: number; vol?: number};

export type CenaJogos = {
  id: string;
  jogo?: number;
  rodada?: number | null;
  dur: number;
  cap?: string | null;
  musica?: string | null;
  entrada?: string | null;
  visual: VisualJogos;
  over?: OverJogos[];
  audio?: AudioJogos[];
  hud?: HudJogos | null;
};
export type TimelineJogos = {fps?: number; cenas: CenaJogos[]};

// ---------- elenco ----------
const semAcento = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
// aceita id ("hy4flash") ou nome do log ("HY4 Flash")
export const idDe = (k: string): string => {
  const n = semAcento(String(k ?? ''));
  const m = ELENCO_JOGOS.find((e) => e.id === n || semAcento(e.nome) === n);
  return m ? m.id : String(k ?? '');
};
export const ehIA = (k: string) => IDS_JOGOS.includes(idDe(k));
export const normalizaMapa = <T,>(m: Record<string, T> | null | undefined): Record<string, T> => {
  const r: Record<string, T> = {};
  for (const [k, v] of Object.entries(m ?? {})) r[idDe(k)] = v;
  return r;
};
export const normalizaForma = (f: string): 'circulo' | 'triangulo' | 'estrela' | 'guarda-chuva' => {
  const n = semAcento(f ?? '');
  if (n.startsWith('tri')) return 'triangulo';
  if (n.startsWith('est')) return 'estrela';
  if (n.startsWith('guar') || n.startsWith('chuva')) return 'guarda-chuva';
  return 'circulo';
};

export const NOME_JOGO_HUD: Record<number, string> = {0: 'ABERTURA', 1: 'BATATINHA', 2: 'BISCOITO', 3: 'CABO DE GUERRA', 4: 'GUDE', 5: 'PONTE DE VIDRO', 6: 'FINAL'};
export const NOME_JOGO_LONGO: Record<number, string> = {
  1: 'BATATINHA FRITA 1, 2, 3', 2: 'BISCOITO DE AÇÚCAR', 3: 'CABO DE GUERRA', 4: 'BOLINHAS DE GUDE', 5: 'PONTE DE VIDRO', 6: 'FINAL: BATTLE ROYALE',
};
export const CENARIO_DO_JOGO: Record<number, Cenario> = {0: 'patio', 1: 'batatinha', 2: 'biscoito', 3: 'cabo', 4: 'gude', 5: 'ponte', 6: 'final'};
export const MOEDAS_PADRAO = 1000;

// ---------- zonas fixas da tela (o HUD do Hud.tsx) ----------
// placa do jogo (esquerda, até 860 px de largura), faixa de rostinhos (logo abaixo) e VIVAS + PRÊMIO (direita).
export const ZONAS_HUD_J: Caixa[] = [
  {left: 0, top: 0, width: 920, height: 200},
  {left: 0, top: 190, width: 900, height: 128},
  {left: 1330, top: 0, width: 590, height: 208},
];
export const MARGEM_J = 60;
export const ZONA_SELO_J: Caixa = {left: 1130, top: 226, width: 760, height: 150};
export const ZONA_MEME_J: Caixa = {left: 1300, top: 350, width: 580, height: 420};
export const ZONA_CONTADOR: Caixa = {left: 128, top: 920, width: 820, height: 140};
export const ZONA_PLACA: Caixa = {left: 1040, top: 560, width: 860, height: 500};
// destino das moedas (cofrinho do HUD, canto de cima à direita)
export const ALVO_MOEDAS = {x: 1700, y: 130};

export const FONTE_TJ = 'Bangers, Poppins, sans-serif';
export const FONTE_J = 'Poppins, sans-serif';
export const TINTA_J = '#2a1d14';
