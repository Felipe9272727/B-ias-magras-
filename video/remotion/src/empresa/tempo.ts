// A linha do tempo (gerada por empresa_som.py) e as consultas de voz.
import dados from '../../public/empresa/timeline.json';
import {clamp, lerp} from './base';
export type Fala = {t: number; d: number; k: 'N' | 'F' | 'P'; tx: string; boca: string; cena: string; q?: string; pal?: number[]; alvo?: string; carta?: number; lado?: 'D' | 'E'};
export type TelaT = {tipo: string; t: number; dur: number; cena: string; tx?: string; q?: string; v?: (number | string | null)[]; nota?: string[]; vira?: number; gr?: number};
export const TL = dados as unknown as {dur: number; cenas: {nome: string; t0: number; t1: number}[]; falas: Fala[]; marcas: Record<string, number>; telas: TelaT[]; sons: [number, string][]};
export const DUR = TL.dur; export const marca = (n: string) => { const v = TL.marcas[n]; if (v === undefined) throw new Error('marca ' + n); return v; };
export const cenaEm = (t: number) => TL.cenas.find((c) => t < c.t1) ?? TL.cenas[TL.cenas.length - 1];
const crua = (q: string, t: number) => { for (const f of TL.falas) if (f.q === q && f.k === 'F' && t >= f.t && t < f.t + f.d) { const x = (t - f.t) * 30, i = Math.floor(x); return lerp(Number(f.boca[i] ?? 0), Number(f.boca[i + 1] ?? 0), x - i) / 9; } return 0; };
export const voz = (q: string, t: number) => { let s = 0; for (let i = -2; i <= 2; i++) s += crua(q, t + i / 60); return s / 5; };
/** em que instante toca cada som de uma cena (os carimbos caem junto com o barulho) */
export const soa = (som: string, cena: string) => { const c = TL.cenas.find((y) => y.nome === cena)!; return TL.sons.filter((y) => y[1] === som && y[0] >= c.t0 && y[0] < c.t1).map((y) => y[0]); };
/** ano 10: em que instante (depois da marca) cada chefe levanta a proposta de salário */
export const LEILAO: Record<'opus' | 'astra', [number, number][]> = {opus: [[0.27, 0.55], [1.48, 1.72], [2.57, 2.81]], astra: [[0.86, 1.13], [2.03, 2.3], [2.93, 3.16]]};
/** quanto dura uma presença: entra em a, sai em b */
export const janela = (t: number, a: number, b: number, d = 0.25) => clamp(Math.min((t - a) / d, (b - t) / d));
