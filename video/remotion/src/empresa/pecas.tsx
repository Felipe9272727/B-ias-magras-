// Peças das telas: emblemas, fontes, mola e as palavras de cada fala no tempo certo.
import React from 'react';
import {COR, Marca} from './base';
import {Fala} from './tempo';
export const POP = 'Poppins, sans-serif', MONO = 'JetBrains Mono, monospace';
export const mola = (s: number, d = 0.4) => { const u = s / d; return u <= 0 ? 0 : u >= 1.5 ? 1 : 1 - Math.exp(-5.8 * u) * Math.cos(u * 9); };
export const Simbolo: React.FC<{q: Marca; s: number}> = ({q, s}) => <svg width={s} height={s} viewBox="0 0 100 100" style={{flexShrink: 0, filter: `drop-shadow(0 0 ${s * 0.12}px ${COR[q]})`}}>{q === 'opus' ? <path d="M50 8 L87 29 V71 L50 92 L13 71 V29 Z" fill="#0b0c14" stroke={COR[q]} strokeWidth="7" strokeLinejoin="round" /> : q === 'astra' ? <><circle cx="50" cy="50" r="35" fill="#0b0c14" stroke={COR[q]} strokeWidth="7" /><ellipse cx="50" cy="50" rx="48" ry="13" fill="none" stroke={COR[q]} strokeWidth="4" transform="rotate(-14 50 50)" /></> : <path d="M50 6 L94 50 L50 94 L6 50 Z" fill="#0b0c14" stroke={COR[q]} strokeWidth="7" strokeLinejoin="round" />}<rect x="35" y="38" width="8" height="19" rx="4" fill="#fff" /><rect x="57" y="38" width="8" height="19" rx="4" fill="#fff" /><path d="M39 69 H61" stroke="#fff" strokeWidth="5" strokeLinecap="round" /></svg>;
export const Olho: React.FC<{s: number; cor: string}> = ({s, cor}) => <svg width={s} height={s} viewBox="0 0 48 48"><path d="M4 24 Q24 4 44 24 Q24 44 4 24 Z" fill="none" stroke={cor} strokeWidth="4.5" strokeLinejoin="round" /><circle cx="24" cy="24" r="7" fill={cor} /></svg>;
/* a voz precisa ler "iá" com acento; na tela é IA */ const naTela = (w: string) => w.replace(/^iás/i, 'IAs').replace(/^iá/i, 'IA');
export const FRACA = new Set(['e', 'o', 'a', 'os', 'as', 'um', 'uma', 'de', 'da', 'do', 'das', 'dos', 'em', 'na', 'no', 'pra', 'pro', 'que', 'com', 'se', 'só', 'eu', 'ela']);
export const palavras = (f: Fala) => { const P = f.tx.split(' ').map(naTela); return P.map((w, i) => ({w, t: f.t + (f.pal?.[i] ?? (f.d * i) / P.length)})); };
