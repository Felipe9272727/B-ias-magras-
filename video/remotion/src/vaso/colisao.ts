// Ninguém atravessa ninguém: cada corpo vira um punhado de esferas e, antes de desenhar, quem está em pé dá o passo que falta até caber.
// Quem está sentado (ou em cima de um caixote) não sai do lugar: os outros é que desviam. Móvel também não anda.
import type {Vec} from './massa';
export type Bola = {p: Vec; r: number};
/** cabeça larga vira duas esferas lado a lado; o focinho é uma terceira */
const cabeca = (rx: number, rz: number, k = 1): Bola[] => [...[1, -1].map((s) => ({p: [s * (rx - rz) * k, 0.63 + 0.27 * k, 0] as Vec, r: rz * k + 0.012})), {p: [0, 0.63 + 0.156 * k, rz * k * 0.78] as Vec, r: 0.12 * k}];
const tronco = (q: number, p = 0.2): Bola[] => [{p: [0, 0.25, 0], r: q}, {p: [0, 0.47, 0], r: p}];
/** nas medidas do boneco (antes da escala de cada um) */
export const CORPOS: Record<string, Bola[]> = {
  haiku: [...tronco(0.255), ...cabeca(0.315, 0.288), {p: [0, 0.93, -0.38], r: 0.1}], glm: [...tronco(0.24), ...cabeca(0.3, 0.288)], deepseek: [...tronco(0.262), ...cabeca(0.324, 0.291)], qwen: [...tronco(0.25), ...cabeca(0.321, 0.288)],
  mimo: [{p: [0, 0.27, 0.04], r: 0.295}, {p: [0, 0.47, 0], r: 0.24}, ...cabeca(0.36, 0.3)], luna: [{p: [0, 0.17, 0], r: 0.33}, {p: [0, 0.45, 0], r: 0.2}, ...cabeca(0.33, 0.294, 1.2), {p: [0, 0.42, -0.31], r: 0.17}],
  sonnet: [{p: [0, 0.1, 0], r: 0.372}, {p: [0, 0.3, 0], r: 0.3}, {p: [0, 0.47, 0], r: 0.26}, ...cabeca(0.324, 0.291)],
};
export type Movel = {x: number; z: number; w?: number; d?: number; giro?: number; r?: number; topo: number};
/** o que não anda, por cômodo (x, z, tamanho e altura) */
export const MOVEIS: Record<string, Movel[]> = {
  sala: [{x: 0, z: -0.78, w: 2.78, d: 0.86, topo: 0.92}, {x: 0, z: -2.3, w: 2.58, d: 0.5, topo: 3}, {x: -3.1, z: 0.35, w: 1.05, d: 0.6, giro: 1.15, topo: 1.26}, {x: -3.35, z: -1.95, r: 0.26, topo: 1}, {x: -1.58, z: -2.2, r: 0.24, topo: 1.7}],
  cozinha: [{x: -0.25, z: -2.32, w: 3.74, d: 0.64, topo: 0.9}, {x: 2.35, z: -2.28, w: 0.95, d: 0.66, topo: 0.95}, {x: -2.72, z: -2.2, w: 0.88, d: 0.74, giro: 0.18, topo: 3}, {x: 0, z: 0.05, r: 0.6, topo: 0.76}, {x: -2.36, z: -0.42, w: 0.74, d: 0.48, giro: 0.6, topo: 0.9}],
  quarto: [{x: 0, z: -1.15, w: 4.62, d: 2.1, topo: 0.8}],
};
const PAREDE: Record<string, [number, number]> = {sala: [3.9, -2.62], cozinha: [3.6, -2.62], quarto: [3.5, -2.3]};
export type Vivo = {q: string; x: number; z: number; peso: number; b: {x: number; y: number; z: number; r: number}[]; dx: number; dz: number};
export const separa = (V: Vivo[], comodo: string, extra: Movel[], folga: (a: string, b: string) => number) => {
  const M = [...(MOVEIS[comodo] ?? []), ...extra], [px, pz] = PAREDE[comodo] ?? [9, -9];
  for (let it = 0; it < 14; it++) {
    let maior = 0;
    for (let i = 0; i < V.length; i++) for (let j = i + 1; j < V.length; j++) {
      const A = V[i], B = V[j], w = A.peso + B.peso; if (w <= 0) continue; const X = B.x + B.dx - A.x - A.dx, Z = B.z + B.dz - A.z - A.dz; if (Math.hypot(X, Z) > 1.9) continue; const f = folga(A.q, B.q); let m = 0, nx = 0, nz = 0;
      for (const a of A.b) for (const b of B.b) { const dy = b.y - a.y, R = a.r + b.r + f, q = R * R - dy * dy; if (R <= 0 || q <= 0) continue; const dx = b.x + B.dx - a.x - A.dx, dz = b.z + B.dz - a.z - A.dz, h = Math.hypot(dx, dz), falta = Math.sqrt(q) - h; if (falta > m) { m = falta; const g = h > 0.02 ? h : Math.hypot(X, Z) || 1; nx = (h > 0.02 ? dx : X) / g; nz = (h > 0.02 ? dz : Z) / g; if (!nx && !nz) nx = 1; } }
      if (m > 0) { maior = Math.max(maior, m); A.dx -= (nx * m * A.peso) / w; A.dz -= (nz * m * A.peso) / w; B.dx += (nx * m * B.peso) / w; B.dz += (nz * m * B.peso) / w; }
    }
    for (const A of V) { if (A.peso <= 0) continue; for (const a of A.b) {
      for (const o of M) {
        const dy = Math.max(0, a.y - o.topo); if (dy >= a.r) continue; const R = Math.sqrt(a.r * a.r - dy * dy); const X = a.x + A.dx - o.x, Z = a.z + A.dz - o.z; let nx = 0, nz = 0, m = 0;
        if (o.r) { const h = Math.hypot(X, Z) || 1e-3; m = R + o.r - h; nx = X / h; nz = Z / h; }
        else { const c = Math.cos(o.giro ?? 0), s = Math.sin(o.giro ?? 0), u = X * c - Z * s, v = X * s + Z * c, W = o.w! / 2, D = o.d! / 2, cu = Math.max(-W, Math.min(W, u)), cv = Math.max(-D, Math.min(D, v)); let du = u - cu, dv = v - cv; const h = Math.hypot(du, dv); if (h > 1e-6) { m = R - h; du /= h; dv /= h; } else { const e = [W - u, W + u, D - v, D + v], k = e.indexOf(Math.min(...e)); m = R + e[k]; du = k === 0 ? 1 : k === 1 ? -1 : 0; dv = k === 2 ? 1 : k === 3 ? -1 : 0; } nx = du * c + dv * s; nz = -du * s + dv * c; }
        if (m > 0) { maior = Math.max(maior, m); A.dx += nx * m; A.dz += nz * m; }
      }
      const fz = pz + a.r - (a.z + A.dz); if (fz > 0) A.dz += fz; const fx = Math.abs(a.x + A.dx) + a.r - px; if (fx > 0) A.dx -= Math.sign(a.x + A.dx) * fx;
    } }
    if (maior < 0.002) break;
  }
  return V;
};
