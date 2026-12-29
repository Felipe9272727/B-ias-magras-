// Trilhas de animação: chaves no tempo que se misturam sem degrau. Tudo é função do tempo (nenhum quadro depende do anterior).
import {clamp, suave} from './massa';

export type Curva = 'suave' | 'linear' | 'mola' | 'entra' | 'sai';
export const CURVA: Record<Curva, (u: number) => number> = {suave, linear: (u) => clamp(u), mola: (u) => (u >= 1 ? 1 : u <= 0 ? 0 : 1 - Math.exp(-6.2 * u) * (Math.cos(u * 11) + (6.2 / 11) * Math.sin(u * 11))), entra: (u) => clamp(u) ** 3, sai: (u) => 1 - (1 - clamp(u)) ** 3};
export type Valor = number[] | ((t: number) => number[]);
type Chave = {t: number; v: Valor; d: number; e: Curva; n: number};
/** NaN num componente quer dizer "deixa como está"; d = 0 é corte seco */
export class Trilha {
  private ks: Chave[] = []; private ok = true; private n = 0;
  constructor(public v0: number[]) {}
  poe(t: number, v: Valor | number, d = 0.5, e: Curva = 'suave') { this.ks.push({t, v: typeof v === 'number' ? [v] : v, d, e, n: this.n++}); this.ok = false; return this; }
  /** troca seca que não cai num corte de câmera vira movimento curto (seco = instantes em que pode trocar de uma vez) */
  amacia(pode: (t: number) => boolean, cola: (t: number) => number, d = 0.28, fn = false) { let n = 0; for (const k of this.ks) if (k.d <= 0) { const x = cola(k.t); if (x !== k.t) { k.t = x; this.ok = false; } if ((fn || typeof k.v !== 'function') && !pode(k.t)) { k.d = d; n++; } } return n; }
  /** último corte seco até t: antes dele a cena era outra */
  ultimoCorte(t: number) { let r = 0; for (const k of this.ks) if (k.d <= 0 && k.t <= t && k.t > r) r = k.t; return r; }
  /** instantes de corte seco */
  cortes() { return this.ks.filter((k) => k.d <= 0).map((k) => k.t); }
  em(t: number, mapa?: (v: number[]) => number[]): number[] {
    if (!this.ok) { this.ks.sort((a, b) => a.t - b.t || a.n - b.n); this.ok = true; }
    const k = this.ks; let hi = k.length; let lo = 0; while (lo < hi) { const m = (lo + hi) >> 1; if (k[m].t <= t) lo = m + 1; else hi = m; } // lo = quantas já começaram
    let i0 = lo - 1; while (i0 >= 0 && !((k[i0].d <= 0 || (t >= k[i0].t + k[i0].d && (mapa !== undefined || typeof k[i0].v !== 'function'))) && (typeof k[i0].v === 'function' || !(k[i0].v as number[]).some(Number.isNaN)))) i0--;
    let r = mapa ? mapa(this.v0) : this.v0.slice();
    for (let i = Math.max(0, i0); i < lo; i++) { const c = k[i]; const a0 = typeof c.v === 'function' ? c.v(t) : c.v; const a = mapa ? mapa(a0) : a0; const u = c.d <= 0 ? 1 : CURVA[c.e](clamp((t - c.t) / c.d)); if (u === 0) continue; for (let j = 0; j < r.length; j++) if (!Number.isNaN(a[j]) && a[j] !== undefined) r[j] += (a[j] - r[j]) * u; }
    return r;
  }
}
/** lista de trocas secas: o último valor cujo tempo já passou */
export class Trocas<T> {
  private ks: {t: number; v: T; n: number}[] = []; private ok = true;
  constructor(public v0: T) {}
  poe(t: number, v: T) { this.ks.push({t, v, n: this.ks.length}); this.ok = false; return this; }
  em(t: number): T { if (!this.ok) { this.ks.sort((a, b) => a.t - b.t || a.n - b.n); this.ok = true; } let r = this.v0; for (const k of this.ks) { if (k.t > t) break; r = k.v; } return r; }
  /** valor de antes, valor de agora e quando trocou */
  par(t: number): {a: T; b: T; t: number} { this.em(t); let a = this.v0, b = this.v0, q = -1e9; for (const k of this.ks) { if (k.t > t) break; if (k.v !== b) { a = b; b = k.v; q = k.t; } } return {a, b, t: q}; }
  desde(t: number): number { this.em(t); let r = -1e9; for (const k of this.ks) { if (k.t > t) break; r = k.t; } return r; }
}

/** Trilha da mão. Cada chave é um ponto perto do corpo (corpo) ou um ponto da sala (mundo). A mistura parte sempre de onde a mão está: ao começar a ir
 *  para um ponto da sala, nunca passa pelo zero da sala. Saída: posição junto ao corpo, posição na sala e quanto vale a da sala. */
export class TrilhaMao {
  private ks: {t: number; v: Valor; mundo: boolean; d: number; e: Curva; n: number}[] = []; private ok = true;
  constructor(public v0: number[]) {}
  poe(t: number, v: Valor, mundo: boolean, d = 0.5, e: Curva = 'suave') { if (d > 0) d = Math.max(d, e === 'mola' ? 0.36 : 0.26); this.ks.push({t, v, mundo, d, e, n: this.ks.length}); this.ok = false; return this; }
  amacia(pode: (t: number) => boolean, cola: (t: number) => number, d = 0.28) { let n = 0; for (const k of this.ks) if (k.d <= 0) { const x = cola(k.t); if (x !== k.t) { k.t = x; this.ok = false; } if (!pode(k.t)) { k.d = d; n++; } } return n; }
  em(t: number): {l: number[]; w: number[]; k: number} {
    if (!this.ok) { this.ks.sort((a, b) => a.t - b.t || a.n - b.n); this.ok = true; }
    let hi = this.ks.length, lo = 0; while (lo < hi) { const m = (lo + hi) >> 1; if (this.ks[m].t <= t) lo = m + 1; else hi = m; }
    let i0 = lo - 1; while (i0 > 0 && !(this.ks[i0].d <= 0 || (t >= this.ks[i0].t + this.ks[i0].d && !this.ks[i0].mundo))) i0--; let l = this.v0.slice(), w = [0, 0, 0], k = 0;
    for (let i = Math.max(0, i0); i < lo; i++) {
      const c = this.ks[i]; const u = c.d <= 0 ? 1 : CURVA[c.e](clamp((t - c.t) / c.d)); if (u === 0) continue; const v = typeof c.v === 'function' ? c.v(t) : c.v; const r = 1 - u;
      if (c.mundo) { const k2 = r * k + u; w = Math.abs(k2) < 1e-6 ? v.slice(0, 3) : [0, 1, 2].map((j) => (r * k * w[j] + u * v[j]) / k2); k = k2; }
      else { const k2 = r * k, f = 1 - k2; l = Math.abs(f) < 1e-6 ? v.slice(0, 3) : [0, 1, 2].map((j) => (r * (1 - k) * l[j] + u * v[j]) / f); k = k2; }
    }
    return {l, w, k};
  }
}
