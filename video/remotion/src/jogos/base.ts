// Base visual de "OS JOGOS DA INFÂNCIA": paleta da escola abandonada no fim de tarde e utilidades de cor.
// Mesmo estilo do Porão (cartoon, contorno grosso, sombra chapada, rim light quente), mas com luz de pôr do sol.
export {W, H, ruido} from '../porao/estilo';

export const TINTA = '#2a1d14'; // contorno (igual ao da Pessoa)
export const L = 6; // contorno de objeto grande
export const LF = 3.5; // contorno fino
export const RIM = '#ff9a3c'; // luz do sol baixo (rim light)

export const ESC = {
  ceu1: '#3b2f6b',
  ceu2: '#c2557a',
  ceu3: '#ff9c5b',
  ceu4: '#ffd59a',
  sol: '#fff0b8',
  muro: '#e8c48f', // pintura creme velha
  muroSombra: '#b98d62',
  muroFaixa: '#3f7f74', // barra verde-escola descascando
  muroFaixaSombra: '#2c5d55',
  reboco: '#a7836a',
  tijolo: '#b4583c',
  tijoloEsc: '#8a3f2b',
  piso: '#c9a27a', // cimento do pátio na luz quente
  pisoSombra: '#9b7656',
  pisoClaro: '#e0bd92',
  quadra: '#4f7d6a',
  quadraSombra: '#3a5e50',
  giz: '#fff6e0',
  ferro: '#4b4f58',
  ferroClaro: '#7b818c',
  ferrugem: '#a4532a',
  vidro: '#9fd6e8',
  grama: '#7a9a3a',
  gramaEsc: '#566f26',
  sombraLonga: 'rgba(60,20,60,0.32)',
  papel: '#f3e6c4',
  colete: '#d9dde2',
  coleteSombra: '#a9b0ba',
  vermelho: '#e2403a',
  amarelo: '#ffc93c',
  azul: '#3c7ddc',
  verde: '#4fb35a',
};

const rgb = (c: string): [number, number, number] => {
  const h = c.replace('#', '');
  const f = h.length === 3 ? h.split('').map((x) => x + x).join('') : h;
  return [parseInt(f.slice(0, 2), 16), parseInt(f.slice(2, 4), 16), parseInt(f.slice(4, 6), 16)];
};
export const mix = (a: string, b: string, t: number): string => {
  const [r1, g1, b1] = rgb(a);
  const [r2, g2, b2] = rgb(b);
  const f = (x: number, y: number) => Math.round(x + (y - x) * t).toString(16).padStart(2, '0');
  return `#${f(r1, r2)}${f(g1, g2)}${f(b1, b2)}`;
};
export const escurece = (c: string, t = 0.32) => mix(c, '#2a1240', t);
export const clareia = (c: string, t = 0.28) => mix(c, '#ffffff', t);
export const pelesombra = (c: string) => mix(c, '#7a2e3a', 0.3);

export const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
// 0..1 entre a e b
export const prog = (f: number, a: number, b: number) => (b <= a ? (f >= b ? 1 : 0) : clamp((f - a) / (b - a), 0, 1));
export const saida = (t: number) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
// pulinho elástico (0..1 -> ~1 com overshoot)
export const elastico = (t: number) => {
  const x = clamp(t, 0, 1);
  return x === 0 ? 0 : x === 1 ? 1 : Math.pow(2, -10 * x) * Math.sin((x * 10 - 0.75) * ((2 * Math.PI) / 3)) + 1;
};

export const FONTE_T = 'Bangers';
export const FONTE = 'Poppins';
