// Guia de estilo do "Porão" (compartilhado por todos os componentes visuais).
// Direção de arte: CARTOON 2D de série animada moderna. Contorno grosso escuro, formas exageradas e arredondadas,
// sombras chapadas (1 tom mais escuro, sem degradê sujo), luz quente de lampião com "rim light" laranja,
// madeira velha rural, poeira no ar. Nada de emoji (regra do canal): tudo em SVG desenhado.

export const W = 1920;
export const H = 1080;

// Contorno
export const TRACO = '#2b1a10';
export const LINHA = 6; // espessura padrão do contorno em cenas 1920x1080 (objetos grandes)
export const LINHA_FINA = 3.5;

// Paleta (madeira, pedra, metal, luz)
export const COR = {
  madeiraEscura: '#4a2c18',
  madeira: '#7a4a28',
  madeiraClara: '#a86d3c',
  madeiraRealce: '#d39a5c',
  tabuaFundo: '#5a3620',
  tabuaFundo2: '#4e2f1c',
  pedra: '#7d7268',
  pedraEscura: '#5b524a',
  pedraClara: '#9d9184',
  terra: '#4a3426',
  ferro: '#4b4f58',
  ferroClaro: '#7b818c',
  ferrugem: '#a4532a',
  latao: '#c99a3b',
  luz: '#ffd37a',
  luzForte: '#fff1c4',
  brasa: '#ff6a2a',
  sombra: 'rgba(20,10,4,0.45)',
  noite: '#17213f',
  papel: '#f3e6c4',
  agua: '#3b7fd6',
};

// Close de cômodo: chão e tamanho dos personagens
export const CHAO_CLOSE = 930; // y dos pés dos personagens no close
export const ALTURA_CLOSE = 560; // altura (px) do personagem no close

// Corte geral (visão de todos os cômodos)
export const LARG = 384; // largura de cada área do porão no corte
export const CHAO = 1000;
export const TETO = 290;

// Ruído determinístico (proibido Math.random: o vídeo precisa sair igual em cada render)
export const ruido = (n: number) => {
  const x = Math.sin(n * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};

// Tremulação do lampião (0.8 a 1.0)
export const chama = (frame: number, seed = 0) => 0.9 + 0.1 * Math.sin(frame / 3.1 + seed) * Math.sin(frame / 7.3 + seed * 2.1);

// Props comuns de todo close de cômodo
export type PropsSala = {
  frame: number;
  apagada?: boolean; // a dona apagou a luz: quase tudo escuro, só um brilho fraco
  inundada?: boolean; // água até a canela/joelho, com ondas (desenhar no componente Frente)
  trancada?: boolean; // tábuas pregadas na entrada / corrente
  armadilha?: boolean; // armadilha visível no chão (ex.: armadilha de urso enferrujada)
  bilhete?: boolean; // bilhete falso caído no chão logo abaixo da grade do teto, com leve brilho
  digito?: string | null; // se não for null, a pista REAL do cômodo aparece legível com esse número
};
