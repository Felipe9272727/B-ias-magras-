import {Plano} from './tipos';
import {entre, pr} from './tema';

// Ritmo do movimento: começa e termina devagar (nunca parado), com aceleração contínua. 0 a 1.
export function ritmo(u: number, curva = 'suave') {
  u = pr(u); const v0 = curva === 'reta' ? 1 : curva === 'chega' ? 0.18 : 0.28, r = 0.34;
  const S = (x: number) => (x < r ? r * (Math.pow(x / r, 3) - 0.5 * Math.pow(x / r, 4)) : x - r / 2);
  const W = curva === 'chega' ? (() => { const g = 1 - u; return 1 - r / 2 - S(g); })() : u <= 0.5 ? S(u) : 1 - r - S(1 - u), tot = curva === 'chega' ? 1 - r / 2 : 1 - r;
  return (v0 * u + (1 - v0) * W) / (v0 + (1 - v0) * tot);
}
export type Vista = {c: [number, number]; z: number; jan: [number, number]; par: [number, number]; dolly: number; u: number};
const PADRAO: [[number, number, number], [number, number, number]][] = [
  [[0.5, 0.5, 1.04], [0.515, 0.49, 1.13]], [[0.5, 0.5, 1.14], [0.5, 0.505, 1.05]], [[0.47, 0.5, 1.09], [0.53, 0.5, 1.09]], [[0.53, 0.51, 1.08], [0.475, 0.49, 1.12]],
];
/** camera do contrato (centro x, y e aproximação) para a janela da imagem. Os extremos são presos à borda antes de interpolar: assim o caminho nunca bate nem dá tranco. */
export function vista(p: Plano, t: number, w: number, h: number, W: number, H: number): Vista {
  const ai = w / h, at = W / H, jan: [number, number] = ai > at ? [at / ai, 1] : [1, ai / at], [d0, a0] = p.camera ? [p.camera.de, p.camera.ate] : PADRAO[Math.floor(p.acaso * 4) % 4];
  const folga = 0.006 + 0.010 * p.profundidade;
  const prende = ([x, y, z]: readonly number[]) => {
    const q = Math.max(z, 1 / (1 - 2 * folga) * Math.max(jan[0], jan[1]) * 1.002), f = (c: number, j: number) => { const m = 0.5 * j / q + folga; return m >= 0.5 ? 0.5 : Math.min(1 - m, Math.max(m, c)); };
    return [f(x, jan[0]), f(y, jan[1]), q];
  };
  const de = prende(d0), ate = prende(a0), dur = p.fim - p.ini + p.cauda, u = (t - p.ini) / dur, k = ritmo(u, p.curva);
  const z = de[2] * Math.pow(ate[2] / de[2], k), zm = Math.sqrt(de[2] * ate[2]), dx = ate[0] - de[0], dy = ate[1] - de[1];
  let c: [number, number] = [entre(de[0], ate[0], k), entre(de[1], ate[1], k)];
  if (p.mao) { const s = (a: number, b: number) => Math.sin(t * a + b + p.acaso * 40) + 0.55 * Math.sin(t * a * 1.83 + b * 2.1) + 0.3 * Math.sin(t * a * 2.9 + b * 0.7); c = [c[0] + p.mao * 0.0016 * s(0.83, 0.3), c[1] + p.mao * 0.0013 * s(0.71, 2.4)]; }
  // profundidade: o bicho segue a câmera pedida; fundo anda menos, primeiro plano anda mais
  const lado = Math.abs(dx) > 0.006 ? Math.sign(dx) : p.acaso < 0.5 ? 1 : -1, A = 0.0075 * p.profundidade;
  const par: [number, number] = [p.profundidade * 0.16 * dx * (k - 0.5) + lado * A * 2 * (k - 0.5), p.profundidade * 0.16 * dy * (k - 0.5) + A * 0.5 * Math.sign(dy || 1) * (k - 0.5)];
  return {c, z, jan, par, dolly: p.profundidade * 0.42 * Math.log(z / zm), u};
}
