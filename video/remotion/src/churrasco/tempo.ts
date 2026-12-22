// A linha do tempo do filme (gerada por natal_tempo.py a partir do roteiro e das vozes) e as consultas que todo mundo usa.
import dados from '../../public/natal/timeline.json';
import {clamp, lerp} from './massa';

export type Fala = {t: number; d: number; k: 'N' | 'F' | 'P'; tx: string; boca: string; cena: string; q?: string; alvo?: string; cara?: string; gesto?: string; carta?: number; pal?: number[]};
export type TelaT = {tipo: string; t: number; dur: number; cena: string; tx?: string; sub?: string; q?: string; hora?: string; alvo?: string; votos?: number; outros?: [string, number][]; empate?: number; quem?: Record<string, string>; ok?: number; pontos?: [number, number]};
export type Estado = {t: number; luz: string; hora: number; pratos: Record<string, number>; kids: string[]; cracha: string; placar: number};
export type Linha = {fps: number; dur: number; cenas: {nome: string; t0: number; t1: number}[]; falas: Fala[]; marcas: Record<string, number>; telas: TelaT[]; estados: Estado[]; sons: [number, string][]};
export const TL = dados as unknown as Linha;
export const DUR = TL.dur;

const porQuem: Record<string, Fala[]> = {}; for (const f of TL.falas) if (f.k === 'F' && f.q) (porQuem[f.q] ??= []).push(f);
/** abertura da boca (0 a 1) pela amplitude da voz */
export const boca = (q: string, t: number) => { for (const f of porQuem[q] ?? []) if (t >= f.t && t < f.t + f.d) { const x = (t - f.t) * 30; const i = Math.floor(x); return lerp(Number(f.boca[i] ?? 0), Number(f.boca[i + 1] ?? 0), x - i) / 9; } return 0; };
/** 1 enquanto fala, com entrada e saída macias */
export const falando = (q: string, t: number) => { let k = 0; for (const f of porQuem[q] ?? []) if (t > f.t - 0.2 && t < f.t + f.d + 0.3) k = Math.max(k, clamp(Math.min((t - f.t + 0.2) / 0.25, (f.t + f.d + 0.3 - t) / 0.3))); return k; };
export const estadoEm = (t: number): Estado => { let e = TL.estados[0]; for (const x of TL.estados) { if (x.t > t + 1e-6) break; e = x; } return e; };
export const cenaEm = (t: number) => TL.cenas.find((c) => t < c.t1) ?? TL.cenas[TL.cenas.length - 1];
