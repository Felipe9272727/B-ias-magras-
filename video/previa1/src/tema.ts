import {Deusa} from './tipos';

// um estilo só: papel de caderno de campo, tinta escura, ouro das marcas. Cada deusa tem uma cor, usada no olho, no mapa e no placar.
export const COR = {osso: '#F5EEE0', papel: '#EFE6D3', tinta: '#12171A', ouro: '#E9B84F', torto: '#FF8D5C', cinza: '#B9BDB2', noite: '#0C1012'};
export const DEUSA: Record<Deusa, {nome: string; povo: string; bicho: string; plural: string; cor: string; rgb: [number, number, number]}> = {
  gpt: {nome: 'CHATGPT', povo: 'Krávi', bicho: 'caranguejo', plural: 'CARANGUEJOS', cor: '#62CE9E', rgb: [0.27, 0.78, 0.56]},
  gemini: {nome: 'GEMINI', povo: 'Nivai', bicho: 'pinguim', plural: 'PINGUINS', cor: '#8CBBFA', rgb: [0.42, 0.66, 1.0]},
  claude: {nome: 'CLAUDE', povo: 'Octari', bicho: 'polvo', plural: 'POLVOS', cor: '#F5A06A', rgb: [0.98, 0.52, 0.26]},
};
export const SERIFA = "'Spectral', Georgia, serif";
export const SEM = "'Barlow Condensed', 'Arial Narrow', sans-serif";

export const pr = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const sobe = (x: number) => { const t = pr(x); return t * t * (3 - 2 * t); };            // 0 a 1 com começo e fim macios
export const sai3 = (x: number) => 1 - Math.pow(1 - pr(x), 3);                                    // chega e assenta
export const entre = (a: number, b: number, x: number) => a + (b - a) * x;
export const mola = (t: number, f = 1.5, z = 0.45) => { if (t <= 0) return 0; const w = 2 * Math.PI * f, wd = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t)); };
export const sorte = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const janela = (t: number, dur: number, entra = 0.45, saida = 0.4) => sobe(t / entra) * (1 - sobe((t - dur + saida) / saida));
export const SOMBRA = '0 2px 3px rgba(0,0,0,.6), 0 0 9px rgba(0,0,0,.5), 0 0 28px rgba(0,0,0,.55)';
