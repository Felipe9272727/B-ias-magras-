// O lanche de close, o prato e a barata: enchem a tela quando acham o bicho no ano 5.
// Modelado em milímetros em volta do eixo y. O azimute 0 olha para +z e cresce para +x; a câmera do filme fica perto de FRENTE.
import * as THREE from 'three';
import {clamp, grupo, lerp, malha, rnd, Vec} from './base';

const {PI, abs, atan2, ceil, cos, exp, floor, hypot, max, min, round, sign, sin, sqrt} = Math;
const TAU = PI * 2, FRENTE = 0.47, MM = 0.001;

// ---------- contas
const degrau = (a: number, b: number, x: number) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const sino = (x: number) => exp(-x * x);
const polar = (r: number, a: number, y: number): Vec => [r * sin(a), y, r * cos(a)];
/** a volta inteira com as colunas mais juntas do lado da câmera; a emenda fica atrás */
const volta = (u: number, k = 0.4) => FRENTE + TAU * (u - 0.5) - k * sin(TAU * (u - 0.5));
/** curva macia que passa por todos os pontos; u de 0 a 1 */
const curva = (P: number[][], u: number): number[] => {
  const n = P.length - 1, x = clamp(u) * n, i = min(n - 1, floor(x)), f = x - i, a = P[max(0, i - 1)], b = P[i], c = P[i + 1], d = P[min(n, i + 2)];
  return b.map((_, k) => 0.5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * f * f + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * f * f * f));
};
const tom = (cor: string): Vec => { const c = new THREE.Color(cor); return [c.r, c.g, c.b]; };
const mescla = (a: Vec, b: Vec, k: number): Vec => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const vezes = (c: Vec, k: number): Vec => [c[0] * k, c[1] * k, c[2] * k];
/** cor numa escala de paradas */
const escala = (P: [number, Vec][], x: number): Vec => { let i = 0; while (i < P.length - 2 && x > P[i + 1][0]) i++; return mescla(P[i][1], P[i + 1][1], clamp((x - P[i][0]) / (P[i + 1][0] - P[i][0]))); };

// ---------- ruídos: sempre iguais, em qualquer máquina
const SORTE = (() => {
  const p = Array.from({length: 256}, (_, i) => i);
  for (let i = 255; i > 0; i--) { const j = floor(rnd(i * 1.37 + 9) * (i + 1)), x = p[i]; p[i] = p[j]; p[j] = x; }
  return Uint8Array.from([...p, ...p]);
})();
const GX = Array.from({length: 16}, (_, i) => cos((i * TAU) / 16)), GY = Array.from({length: 16}, (_, i) => sin((i * TAU) / 16));
const liga = (t: number) => t * t * t * (t * (t * 6 - 15) + 10), casa = (i: number, p: number) => ((i % p) + p) % p;
/** ruído macio no espaço, entre -1 e 1 */
const nuvem = (x: number, y: number, z: number) => {
  const X = floor(x), Y = floor(y), Z = floor(z), a = x - X, b = y - Y, c = z - Z, u = liga(a), v = liga(b), w = liga(c);
  const g = (i: number, j: number, k: number) => { const h = SORTE[SORTE[SORTE[(X + i) & 255] + ((Y + j) & 255)] + ((Z + k) & 255)] & 15, p = a - i, q = b - j, r = c - k, m = h < 8 ? p : q, n = h < 4 ? q : h === 12 || h === 14 ? p : r; return (h & 1 ? -m : m) + (h & 2 ? -n : n); };
  return lerp(lerp(lerp(g(0, 0, 0), g(1, 0, 0), u), lerp(g(0, 1, 0), g(1, 1, 0), u), v), lerp(lerp(g(0, 0, 1), g(1, 0, 1), u), lerp(g(0, 1, 1), g(1, 1, 1), u), v), w);
};
/** ruído macio no plano que se repete a cada (px, py) casas: textura sem emenda */
const chapado = (x: number, y: number, px = 256, py = 256, s = 0) => {
  const X = floor(x), Y = floor(y), a = x - X, b = y - Y, u = liga(a), v = liga(b), x0 = casa(X, px), x1 = casa(X + 1, px), y0 = casa(Y, py), y1 = casa(Y + 1, py);
  const g = (i: number, j: number, p: number, q: number) => { const h = SORTE[SORTE[(i + s) & 255] + j] & 15; return GX[h] * p + GY[h] * q; };
  return 1.5 * lerp(lerp(g(x0, y0, a, b), g(x1, y0, a - 1, b), u), lerp(g(x0, y1, a, b - 1), g(x1, y1, a - 1, b - 1), u), v);
};
/** o grão mais perto numa malha de uma casa: d = distância, e = distância do segundo, n = número dele, (x, y) = para que lado */
const G = {d: 0, e: 0, n: 0, x: 0, y: 0};
const graos = (x: number, y: number, px = 256, py = 256, s = 0) => {
  const X = floor(x), Y = floor(y); let d = 9, e = 9;
  for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
    const h = SORTE[SORTE[(casa(X + i, px) + s) & 255] + casa(Y + j, py)], dx = X + i + 0.1 + (0.8 * SORTE[h]) / 255 - x, dy = Y + j + 0.1 + (0.8 * SORTE[h + 101]) / 255 - y, q = dx * dx + dy * dy;
    if (q < d) { e = d; d = q; G.n = h; G.x = dx; G.y = dy; } else if (q < e) e = q;
  }
  G.d = sqrt(d); G.e = sqrt(e); return G;
};
/** o mesmo no espaço, para os grumos da carne */
const grumos = (x: number, y: number, z: number) => {
  const X = floor(x), Y = floor(y), Z = floor(z); let d = 9, e = 9;
  for (let k = -1; k <= 1; k++) for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
    const h = SORTE[SORTE[SORTE[(X + i) & 255] + ((Y + j) & 255)] + ((Z + k) & 255)], dx = X + i + SORTE[h] / 255 - x, dy = Y + j + SORTE[h + 71] / 255 - y, dz = Z + k + SORTE[h + 163] / 255 - z, q = dx * dx + dy * dy + dz * dz;
    if (q < d) { e = d; d = q; G.n = h; } else if (q < e) e = q;
  }
  G.d = sqrt(d); G.e = sqrt(e); return G;
};

// ---------- a forma: pontos, cores e faces em milímetros
type Canto = [p: Vec, c: Vec, u?: number, v?: number];
class Forma {
  p: number[] = []; c: number[] = []; t: number[] = []; f: number[] = [];
  /** linhas e colunas; visto de fora, i anda para a direita e j sobe (vira troca o lado) */
  grade(ni: number, nj: number, f: (i: number, j: number) => Canto, vira = false) {
    const b = this.p.length / 3;
    for (let j = 0; j <= nj; j++) for (let i = 0; i <= ni; i++) { const [p, c, u = 0, v = 0] = f(i, j); this.p.push(p[0], p[1], p[2]); this.c.push(c[0], c[1], c[2]); this.t.push(u, v); }
    for (let j = 0; j < nj; j++) for (let i = 0; i < ni; i++) { const a = b + j * (ni + 1) + i, d = a + ni + 1; this.face(a, a + 1, d + 1, vira); this.face(a, d + 1, d, vira); }
  }
  /** some se dois cantos caírem no mesmo lugar (ponta de cúpula) */
  face(a: number, b: number, c: number, vira = false) { if (this.junto(a, b) || this.junto(b, c) || this.junto(a, c)) return; if (vira) this.f.push(a, c, b); else this.f.push(a, b, c); }
  private junto(a: number, b: number) { const p = this.p; return abs(p[a * 3] - p[b * 3]) + abs(p[a * 3 + 1] - p[b * 3 + 1]) + abs(p[a * 3 + 2] - p[b * 3 + 2]) < 1e-4; }
  /** o outro lado do corpo, com as faces ainda para fora */
  espelha() { for (let i = 0; i < this.p.length; i += 3) this.p[i] *= -1; for (let i = 0; i < this.f.length; i += 3) { const x = this.f[i + 1]; this.f[i + 1] = this.f[i + 2]; this.f[i + 2] = x; } return this; }
  /** normais lisas: pontos no mesmo lugar, como a emenda da volta, dividem a mesma */
  private normais() {
    const {p, f} = this, n = new Float32Array(p.length), onde = new Map<string, number>(), dono = new Uint32Array(p.length / 3);
    for (let i = 0; i < dono.length; i++) { const k = `${round(p[i * 3] * 300)},${round(p[i * 3 + 1] * 300)},${round(p[i * 3 + 2] * 300)}`, q = onde.get(k); dono[i] = q ?? i; if (q === undefined) onde.set(k, i); }
    for (let k = 0; k < f.length; k += 3) {
      const a = f[k] * 3, b = f[k + 1] * 3, c = f[k + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
      for (const q of [f[k], f[k + 1], f[k + 2]]) { const d = dono[q] * 3; n[d] += x; n[d + 1] += y; n[d + 2] += z; }
    }
    for (let i = 0; i < dono.length; i++) { const d = dono[i] * 3, m = i === dono[i] ? 1 / (hypot(n[d], n[d + 1], n[d + 2]) || 1) : 1; n[i * 3] = n[d] * m; n[i * 3 + 1] = n[d + 1] * m; n[i * 3 + 2] = n[d + 2] * m; }
    return n;
  }
  /** vira geometria, em metros; luz escurece (e esquenta) os cantos onde a luz não entra */
  geo(luz?: (p: Vec, n: Vec) => number) {
    const {p, t, f} = this, n = this.normais(), c = Float32Array.from(this.c), g = new THREE.BufferGeometry();
    if (luz) for (let i = 0; i < p.length; i += 3) { const k = luz([p[i], p[i + 1], p[i + 2]], [n[i], n[i + 1], n[i + 2]]); c[i] *= k ** 0.9; c[i + 1] *= k ** 1.12; c[i + 2] *= k ** 1.25; }
    g.setAttribute('position', new THREE.Float32BufferAttribute(p.map((x) => x * MM), 3)); g.setAttribute('normal', new THREE.BufferAttribute(n, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(t, 2)); g.setIndex(f); return g;
  }
}

// ---------- o contorno do lanche: até onde ele chega em cada azimute e altura
const NA = 360, NY = 150, FUNDO = -12, PASSOS = [1.4, 3, 5.5, 9, 14, 21, 30];
class Contorno {
  private r = new Float32Array(NA * NY);
  soma(F: Forma) {
    const {p, f} = F, lado = (a: number, b: number) => hypot(p[a] - p[b], p[a + 1] - p[b + 1], p[a + 2] - p[b + 2]);
    for (let k = 0; k < f.length; k += 3) {
      const a = f[k] * 3, b = f[k + 1] * 3, c = f[k + 2] * 3, n = min(24, ceil(max(lado(a, b), lado(b, c), lado(a, c)) / 0.9));
      for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) {
        const u = i / n, v = j / n, w = 1 - u - v, x = p[a] * w + p[b] * u + p[c] * v, y = p[a + 1] * w + p[b + 1] * u + p[c + 1] * v, z = p[a + 2] * w + p[b + 2] * u + p[c + 2] * v, q = this.onde(x, y, z), d = hypot(x, z);
        if (q >= 0 && d > this.r[q]) this.r[q] = d;
      }
    }
    return this;
  }
  private onde(x: number, y: number, z: number) { const B = floor(y - FUNDO); return B < 0 || B >= NY ? -1 : B * NA + (floor((atan2(x, z) / TAU + 1) * NA) % NA); }
  /** raio do contorno, com folga para os lados: é por fora disso que o molho escorre */
  raio(a: number, y: number, da = 2, dy = 1) { let r = 0; for (let j = -dy; j <= dy; j++) for (let i = -da; i <= da; i++) { const q = this.onde(sin(a + (i * TAU) / NA), y + j, cos(a + (i * TAU) / NA)); if (q >= 0) r = max(r, this.r[q]); } return r; }
  /** quanto do céu este ponto vê, de 0 a 1 (24 raios curtos); chao = altura do prato, que ainda devolve luz */
  luz(p: Vec, n: Vec, chao = -0.4) {
    const t = abs(n[1]) < 0.9 ? [n[2], 0, -n[0]] : [0, -n[2], n[1]], m = 1 / hypot(t[0], t[1], t[2]), tx = t[0] * m, ty = t[1] * m, tz = t[2] * m, bx = n[1] * tz - n[2] * ty, by = n[2] * tx - n[0] * tz, bz = n[0] * ty - n[1] * tx;
    let soma = 0;
    for (let k = 0; k < 24; k++) {
      const e = (k + 0.5) / 24, s = sqrt(e), q = sqrt(1 - e), f = k * 2.39996, c1 = s * cos(f), c2 = s * sin(f), dx = tx * c1 + bx * c2 + n[0] * q, dy = ty * c1 + by * c2 + n[1] * q, dz = tz * c1 + bz * c2 + n[2] * q; let livre = 1;
      for (const d of PASSOS) {
        const x = p[0] + n[0] * 0.8 + dx * d, y = p[1] + n[1] * 0.8 + dy * d, z = p[2] + n[2] * 0.8 + dz * d; if (y < chao) { livre = 0.62; break; }
        const w = this.onde(x, y, z); if (w >= 0 && hypot(x, z) < this.r[w] - 0.5 - d * 0.05) { livre = 1 - exp(-d / 15); break; }
      }
      soma += livre;
    }
    return soma / 24;
  }
}

// ---------- texturas calculadas ponto a ponto
type Tinta = {r: number; g: number; b: number; h: number; x: number; y: number};
/** cor (sRGB), relevo a partir da altura h em mm, e dado (x = verniz, y = aspereza); mu e mv = mm por ponto */
const estampa = (l: number, a: number, mu: number, mv: number, repete: boolean, f: (u: number, v: number, o: Tinta) => void) => {
  const cor = new Uint8Array(l * a * 4), rel = new Uint8Array(l * a * 4), dado = new Uint8Array(l * a * 4), h = new Float32Array(l * a), o: Tinta = {r: 1, g: 1, b: 1, h: 0, x: 1, y: 1}, byte = (x: number) => round(clamp(x) * 255), viz = (i: number, n: number) => (repete ? casa(i, n) : max(0, min(n - 1, i)));
  for (let j = 0, k = 0; j < a; j++) for (let i = 0; i < l; i++, k += 4) { o.r = o.g = o.b = o.x = o.y = 1; o.h = 0; f((i + 0.5) / l, (j + 0.5) / a, o); cor[k] = byte(o.r); cor[k + 1] = byte(o.g); cor[k + 2] = byte(o.b); dado[k] = byte(o.x); dado[k + 1] = byte(o.y); dado[k + 2] = 0; cor[k + 3] = dado[k + 3] = rel[k + 3] = 255; h[k / 4] = o.h; }
  for (let j = 0, k = 0; j < a; j++) for (let i = 0; i < l; i++, k += 4) { const dx = (h[j * l + viz(i + 1, l)] - h[j * l + viz(i - 1, l)]) / (2 * mu), dy = (h[viz(j + 1, a) * l + i] - h[viz(j - 1, a) * l + i]) / (2 * mv), m = 0.5 / sqrt(1 + dx * dx + dy * dy); rel[k] = byte(0.5 - dx * m); rel[k + 1] = byte(0.5 - dy * m); rel[k + 2] = byte(0.5 + m); }
  const tx = (d: Uint8Array<ArrayBuffer>, srgb: boolean) => { const t = new THREE.DataTexture(d, l, a, THREE.RGBAFormat); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = repete ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 8; t.needsUpdate = true; return t; };
  return {cor: tx(cor, true), rel: tx(rel, false), dado: tx(dado, false)};
};
/** casca do pão: o topo no centro e a cintura na volta, 224 mm de lado; couro fino, bolhas, manchas de forno e rugas na cintura */
const texCasca = () => estampa(1024, 1024, 224 / 1024, 224 / 1024, false, (u, v, o) => {
  const x = (u - 0.5) * 224, y = (v - 0.5) * 224, q = hypot(x, y), a = atan2(x, y) / TAU + 0.5, cintura = degrau(54, 94, q);
  const largo = chapado(x / 17, y / 17, 256, 256, 3), medio = chapado(x / 5.6, y / 5.6, 256, 256, 41), fino = chapado(x / 2.2, y / 2.2, 256, 256, 77), po = chapado(x / 1.05, y / 1.05, 256, 256, 120);
  const ruga = cintura * max(0, 1 - 4.5 * abs(chapado(a * 70 + 0.5 * medio, q / 15, 70, 256, 9))) ** 2 * degrau(-0.15, 0.4, largo);
  const b = graos(x / 6.5, y / 6.5, 256, 256, 15), rb = 0.07 + 0.11 * rnd(b.n), bolha = b.n % 3 === 0 ? sqrt(max(0, 1 - (b.d / rb) ** 2)) : 0, w = graos(x / 4.2, y / 4.2, 256, 256, 200), poro = w.n % 4 === 0 ? 1 - degrau(0.04, 0.11, w.d) : 0;
  o.h = 0.2 * medio + 0.05 * fino + 0.02 * po - 0.32 * ruga + 0.13 * bolha - 0.08 * poro;
  const forno = degrau(0, 0.5, largo * 0.7 + medio * 0.35), m = 0.96 + 0.035 * fino + 0.025 * po - 0.1 * ruga - 0.05 * bolha - 0.2 * poro;
  o.r = m * (1 - 0.06 * forno); o.g = m * (1 - 0.14 * forno - 0.03 * bolha); o.b = m * (1 - 0.21 * forno - 0.05 * bolha); o.x = lerp(1, 0.3, cintura) * (0.88 + 0.2 * medio); o.y = 0.9 + 0.1 * fino + 0.06 * cintura;
});
/** miolo cortado: 36 mm que se repetem, com poros grandes e pequenos */
const texMiolo = () => estampa(256, 256, 36 / 256, 36 / 256, true, (u, v, o) => {
  const f = chapado(u * 24, v * 24, 24, 24, 50), a = graos(u * 9 + 0.12 * f, v * 9, 9, 9, 1), ra = 0.14 + 0.24 * rnd(a.n), g = 1 - degrau(ra - 0.12, ra + 0.03, a.d), b = graos(u * 26, v * 26, 26, 26, 7), rb = 0.14 + 0.26 * rnd(b.n + 3), p = 1 - degrau(rb - 0.12, rb + 0.06, b.d);
  o.h = -0.8 * g - 0.35 * p + 0.1 * f; const m = 0.97 - 0.27 * g - 0.16 * p + 0.05 * f; o.r = m; o.g = m * (1 - 0.05 * g); o.b = m * (1 - 0.1 * g); o.y = 1;
});
/** carne moída selada: 236 x 59 mm que se repetem; grumos, fios do moedor, gordura e queimado */
const texCarne = () => estampa(1024, 256, 236 / 1024, 59 / 256, true, (u, v, o) => {
  const X = u * 236, Y = v * 59, wx = X + 2.6 * chapado(u * 25, v * 6, 25, 6, 5), wy = Y + 2.6 * chapado(u * 25, v * 6, 25, 6, 90), k = graos((wx * 84) / 236, (wy * 21) / 59, 84, 21, 1), grumo = sqrt(max(0, 1 - (k.d / 0.76) ** 2)) * degrau(0, 0.2, k.e - k.d);
  const fio = 1 - 2 * abs(chapado((wx * 42) / 236, (wy * 11) / 59, 42, 11, 13)), fino = chapado(u * 190, v * 48, 190, 48, 21), largo = chapado(u * 16, v * 4, 16, 4, 31), sebo = degrau(0.3, 0.48, chapado(u * 70, v * 17, 70, 17, 41)) * degrau(0.25, 0.6, grumo), preto = degrau(-0.05, 0.55, largo + 0.35 * fio - 0.1), molhado = degrau(-0.1, 0.35, chapado(u * 30, v * 8, 30, 8, 60));
  o.h = 0.75 * grumo + 0.45 * fio + 0.12 * fino; const m = (0.5 + 0.34 * grumo + 0.1 * fio + 0.09 * fino) * (1 - 0.38 * preto);
  o.r = m + 0.2 * sebo; o.g = m * 0.95 + 0.19 * sebo; o.b = m * 0.93 + 0.15 * sebo; o.y = 0.82 - 0.3 * molhado - 0.22 * sebo;
});
/** folha de alface: 96 mm ao longo da beira, do pé (v = 0) à beira (v = 1) */
const texAlface = () => estampa(512, 512, 96 / 512, 44 / 512, true, (u, v, o) => {
  const U = u * 96, V = v * 44, n = floor(U / 24), dx = U - (n * 24 + 12 + 3 * sin(V * 0.13 + n * 2.1) * v), talo = 1 - degrau(0.25, lerp(1.7, 0.75, v), abs(dx)), r = casa(V * 0.95 - abs(dx) * 0.75 + n * 2.3 + (dx > 0 ? 3 : 0), 7.4), ramo = (1 - degrau(0.12, 0.6, abs(r - 3.7))) * (1 - degrau(9, 12, abs(dx)));
  const c = graos(u * 20, v * 9, 20, 9, 30), teia = 1 - degrau(0.02, 0.13, c.e - c.d), estufa = sqrt(max(0, 1 - (c.d / 0.8) ** 2)), f = chapado(u * 40, v * 18, 40, 18, 70), veia = max(talo, 0.7 * ramo, 0.42 * teia);
  o.h = 0.55 * estufa - 0.4 * talo - 0.22 * ramo - 0.12 * teia + 0.05 * f; const m = 0.86 + 0.07 * f + 0.06 * estufa; o.r = lerp(m * 0.95, 1.06, veia * 0.8); o.g = lerp(m, 1.03, veia * 0.7); o.b = lerp(m * 0.88, 1.12, veia * 0.8); o.y = 0.9 + 0.1 * f;
});
/** corte do tomate: 124 mm de lado; casca, polpa, gomos com gel e sementes. O canto de fora fica branco para o que não tem desenho */
const texTomate = () => estampa(512, 512, 124 / 512, 124 / 512, false, (u, v, o) => {
  const x = (u - 0.5) * 124, y = (v - 0.5) * 124, r = hypot(x, y) / 57, a = atan2(x, y); if (r > 1.12) return;
  const f = chapado(x / 3.4, y / 3.4, 256, 256, 8), p = chapado(x / 1.2, y / 1.2, 256, 256, 44), n = 7, g = casa((a / TAU) * n + 0.12 * sin(r * 5), 1), parede = abs(g - 0.5), gomo = degrau(0.42, 0.34, parede + 0.03 * f) * degrau(0.3, 0.4, r) * degrau(0.905, 0.855, r + 0.012 * f);
  const s = graos(x / 5.2, y / 5.2, 256, 256, 66), ang = a + (rnd(s.n) - 0.5) * 1.3, sx = s.x * 5.2, sy = s.y * 5.2, ao = sx * sin(ang) + sy * cos(ang), at = sx * cos(ang) - sy * sin(ang), d = hypot(ao / 1.95, at / (1.15 - 0.22 * ao)), sem = gomo * (s.n % 4 ? 1 : 0) * (1 - degrau(0.8, 1, d)), halo = gomo * (s.n % 4 ? 1 : 0) * (1 - degrau(1, 1.7, d));
  const polpa: Vec = [0.86 + 0.04 * f, 0.33 + 0.05 * f + 0.04 * p, 0.23 + 0.04 * p], gel: Vec = [0.74 + 0.05 * f, 0.27 + 0.05 * f, 0.09], nata: Vec = [0.9, 0.52, 0.4], semente: Vec = [0.93, 0.79, 0.5]; let c = mescla(polpa, nata, degrau(0.34, 0.16, r) * 0.7 + 0.25 * degrau(0.42, 0.5, parede)); c = mescla(c, gel, gomo); c = mescla(c, [0.83, 0.47, 0.15], 0.7 * halo); c = mescla(c, semente, sem); c = mescla(c, [0.7, 0.12, 0.07], degrau(0.965, 0.99, r));
  o.r = c[0]; o.g = c[1]; o.b = c[2]; o.h = -0.7 * gomo + 0.9 * sem * (1 - 0.5 * d) + 0.12 * p + 0.15 * f;
});
/** casco da barata: metade esquerda = asa (de dentro para fora, da base à ponta), direita em cima = escudo, direita embaixo = branco */
const texCasco = () => estampa(512, 512, 0.031, 0.06, false, (u, v, o) => {
  if (u < 0.5) {
    const w = u * 2, f = chapado(w * 5, v * 16, 256, 256, 12), leque = (w + 0.42 * v * (1 - w) + 0.01 * f) * 15, risco = (x: number) => max(0, 1 - 3.2 * abs(casa(x, 1) - 0.5)), veia = max(risco(leque), risco(leque * 2 + 0.25) * degrau(0.35, 0.6, v)), arco = abs(hypot(w / 0.66, v / 0.36) - 1), dobra = 1 - degrau(0.015, 0.06, arco);
    o.h = 0.055 * veia - 0.12 * dobra + 0.02 * f; const m = 0.93 - 0.24 * veia + 0.08 * f - 0.3 * dobra; o.r = m; o.g = m * (1 - 0.08 * veia); o.b = m * (1 - 0.12 * veia); return;
  }
  if (v < 0.5) return;
  // escudo: âmbar claro com duas manchas castanhas que se encostam atrás
  const x = (u - 0.75) * 4 * 7.2, z = (v - 0.75) * 4 * 6.2, f = chapado(x / 1.7, z / 1.7, 256, 256, 33), m1 = hypot((abs(x) - 2.35) / 2.35, (z - 0.35 + 0.2 * abs(x)) / 2.9), m2 = hypot(x / 2.6, (z + 2) / 1.35), mancha = max(degrau(1.12, 0.8, m1 + 0.22 * f), degrau(1.15, 0.8, m2 + 0.15 * f)), claro: Vec = [0.86 + 0.05 * f, 0.6 + 0.06 * f, 0.31], escuro: Vec = [0.35 + 0.05 * f, 0.13, 0.06], c = mescla(claro, escuro, 0.93 * mancha);
  o.r = c[0]; o.g = c[1]; o.b = c[2]; o.h = 0.05 * f;
});

// ---------- materiais: o filme e a bancada ligam o reflexo do ambiente em todo MeshPhysicalMaterial, na força de userData.env
const pele = (nome: string, env: number, o: THREE.MeshPhysicalMaterialParameters) => { const m = new THREE.MeshPhysicalMaterial({vertexColors: true, metalness: 0, ...o}); m.name = nome; m.userData.env = env; return m; };
const v2 = (x: number) => new THREE.Vector2(x, x);
const uma = <T,>(f: () => T) => { let x: T | undefined; return () => (x ??= f()); };
const MAT = {
  casca: uma(() => { const t = texCasca(); return pele('pão', 0.4, {map: t.cor, normalMap: t.rel, normalScale: v2(1), roughness: 0.62, roughnessMap: t.dado, clearcoat: 0.62, clearcoatMap: t.dado, clearcoatRoughness: 0.32, clearcoatNormalMap: t.rel, clearcoatNormalScale: v2(0.7)}); }),
  miolo: uma(() => { const t = texMiolo(); return pele('miolo', 0.35, {map: t.cor, normalMap: t.rel, normalScale: v2(0.9), roughness: 0.95}); }),
  gergelim: uma(() => pele('gergelim', 0.4, {roughness: 0.42})),
  carne: uma(() => { const t = texCarne(); return pele('carne', 0.45, {map: t.cor, normalMap: t.rel, normalScale: v2(0.9), roughness: 0.95, roughnessMap: t.dado}); }),
  queijo: uma(() => pele('queijo', 0.42, {roughness: 0.42, clearcoat: 0.4, clearcoatRoughness: 0.24, emissive: '#7a3a00', emissiveIntensity: 0.16})),
  alface: uma(() => { const t = texAlface(); return pele('alface', 0.4, {map: t.cor, normalMap: t.rel, normalScale: v2(0.8), roughness: 0.5, side: THREE.DoubleSide, emissive: '#1d3307', emissiveIntensity: 0.3}); }),
  salada: uma(() => { const t = texTomate(); return pele('tomate e cebola', 0.5, {map: t.cor, normalMap: t.rel, normalScale: v2(0.8), roughness: 0.36, clearcoat: 0.6, clearcoatRoughness: 0.14, emissive: '#4a0a02', emissiveIntensity: 0.14}); }),
  molho: uma(() => pele('molho', 0.5, {roughness: 0.34, clearcoat: 0.6, clearcoatRoughness: 0.14, emissive: '#5a3a14', emissiveIntensity: 0.1})),
  louca: uma(() => pele('louça', 0.42, {roughness: 0.34, clearcoat: 0.55, clearcoatRoughness: 0.1})),
  casco: uma(() => { const t = texCasco(); return pele('casco', 0.85, {map: t.cor, normalMap: t.rel, normalScale: v2(0.8), roughness: 0.42, clearcoat: 1, clearcoatRoughness: 0.17}); }),
  bicho: uma(() => pele('pernas e corpo', 0.75, {roughness: 0.36, clearcoat: 0.6, clearcoatRoughness: 0.2})),
  sombra: uma(() => new THREE.MeshBasicMaterial({color: '#120a07', vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -400}))
};
const BRANCO: Vec = [1, 1, 1];

// ---------- pão
const COROA = [[70.4, 2.4], [74, 5], [75.9, 10], [76.2, 15.8], [74.8, 22.4], [70.6, 29.8], [62.8, 36.8], [51.6, 42.8], [37, 47.3], [19.5, 49.9], [0, 50.7]];
const BASE = [[52, 0], [60, 0.3], [66, 2.5], [69.8, 6.8], [71.2, 11.4], [70.8, 14.8], [69.6, 16.8]];
/** quanto se anda do alto da casca até u */
const ARCO = (() => { const L = [0]; for (let i = 1; i <= 60; i++) { const a = curva(COROA, 1 - (i - 1) / 60), b = curva(COROA, 1 - i / 60); L.push(L[i - 1] + hypot(a[0] - b[0], a[1] - b[1])); } return L; })();
const arco = (u: number) => { const x = clamp(1 - u) * 60, i = min(59, floor(x)); return lerp(ARCO[i], ARCO[i + 1], x - i); };
/** o pão de cima pende um pouco para trás: a frente levanta e mostra o recheio */
const TAMPA = {x: 0.8, y: 71.6, z: -0.6, k: 0.036, a: 0.1};
const tampa = (p: Vec): Vec => { const ex = sin(TAMPA.a), ez = cos(TAMPA.a), d = p[0] * ex + p[2] * ez, k = TAMPA.k; return [p[0] - p[1] * ex * k + TAMPA.x, p[1] + d * k + TAMPA.y, p[2] - p[1] * ez * k + TAMPA.z]; };
const contornoPao = (a: number) => 1 + 0.011 * sin(2 * a + 1.1) + 0.008 * sin(3 * a + 4) + 0.004 * sin(5 * a + 0.3);
const casca = (a: number, u: number): Vec => {
  const [r, y] = curva(COROA, u), p = polar(r * contornoPao(a), a, y + 1.1 * (y / 50) * (r / 76) * sin(a + 2.2)), m = 1 / hypot(p[0], p[1] - 14, p[2]), d = 1.1 * nuvem(p[0] / 26, p[1] / 26, p[2] / 26 + 3) + 0.34 * nuvem(p[0] / 9, p[1] / 9, p[2] / 9);
  return tampa([p[0] * (1 + m * d), p[1] + (p[1] - 14) * m * d, p[2] * (1 + m * d)]);
};
const COR_COROA: [number, Vec][] = [[0.04, tom('#d6ab70')], [0.14, tom('#cb9552')], [0.3, tom('#ba7634')], [0.5, tom('#a75d23')], [0.75, tom('#934c18')], [1, tom('#864213')]];
const COR_BASE: [number, Vec][] = [[0, tom('#9a5a26')], [4, tom('#b47638')], [8.5, tom('#c99250')], [13, tom('#d3a466')], [16.8, tom('#d5ab70')]];
const TOSTADO = tom('#b27a3c'), MIOLO = tom('#d9c094');
const pao = (F: Forma, M: Forma) => {
  const ni = 80, nj = 20;
  F.grade(ni, nj, (i, j) => { const a = volta(i / ni), u = j / nj, p = casca(a, u), y = curva(COROA, u)[1], h = y / 50.7 + 0.11 * nuvem(p[0] / 21, p[1] / 21, p[2] / 21) + 0.05 * nuvem(p[0] / 7, p[1] / 7, p[2] / 7), q = arco(u) / 224; return [p, escala(COR_COROA, h), 0.5 + q * sin(a), 0.5 + q * cos(a)]; });
  // corte do pão de cima: chanfro tostado, de fora para dentro
  const corte = [[70.4, 2.4], [69.3, 0.6], [67.4, -0.7], [64, -1.3], [46, -1.3]];
  M.grade(ni, 4, (i, j) => { const a = volta(i / ni), [r, y] = corte[j], k = j === 0 ? 0 : 1, p = j === 0 ? casca(a, 0) : tampa(polar(r * contornoPao(a) + 0.5 * k * nuvem(a * 9, j, 1), a, y + 0.45 * k * nuvem(a * 11, j, 5))); return [p, mescla(TOSTADO, MIOLO, clamp(j / 3 + 0.25 * nuvem(a * 6, j, 9))), (a * 70) / 36, j * 0.09]; }, true);
  // pão de baixo: estufado pelo peso, com uma dobra comprida
  const nb = 9, lado = (a: number, r: number, y: number): Vec => { const p = polar(r * (1 + 0.012 * sin(2 * a + 3) + 0.007 * sin(3 * a + 1)), a, y), d = (y / 17) * (0.9 * nuvem(p[0] / 19, p[1] / 14, p[2] / 19) + 0.3 * nuvem(p[0] / 7, p[1] / 5, p[2] / 7)) - 0.9 * sino((y - 6 - 1.6 * sin(3 * a + 1)) / 1.5) * degrau(-0.1, 0.4, nuvem(sin(a) * 2, 4, cos(a) * 2)); return [p[0] + d * sin(a), p[1], p[2] + d * cos(a)]; };
  F.grade(ni, nb, (i, j) => { const a = volta(i / ni), [r, y] = curva(BASE, j / nb), p = lado(a, r, y), q = (105 - (y / 17) * 23) / 224; return [p, escala(COR_BASE, y + 3 * nuvem(p[0] / 16, p[1] / 9, p[2] / 16)), 0.5 + q * sin(a + 2.4), 0.5 + q * cos(a + 2.4)]; });
  const topo = [[69.6, 16.8], [68.3, 18.5], [65.5, 19.4], [50, 19.6]];
  M.grade(ni, 3, (i, j) => { const a = volta(i / ni), [r, y] = topo[j], p = j ? polar(r + 0.5 * nuvem(a * 9, j, 21), a, y + 0.3 * nuvem(a * 11, j, 25)) : lado(a, r, y); return [p, mescla(TOSTADO, MIOLO, j / 2.4), (a * 70) / 36, j * 0.09]; });
};
/** um gergelim: gota achatada, com a volta escura onde encosta na casca */
const gergelim = (F: Forma, p: THREE.Vector3, n: THREE.Vector3, giro: number, k: number, cor: Vec, volta1: Vec) => {
  const t = new THREE.Vector3(n.y, -n.x, 0.001).normalize(), b = new THREE.Vector3().crossVectors(n, t), x = t.clone().multiplyScalar(cos(giro)).addScaledVector(b, sin(giro)), y = new THREE.Vector3().crossVectors(n, x), L = 1.8 * k, W = 1.12 * k, H = 1 * k, ni = 9, anel = [[1, -0.25], [0.97, 0.42], [0.66, 0.86], [0, 1]];
  F.grade(ni, 3, (i, j) => { const a = (i / ni) * TAU, [e, h] = anel[j], c = cos(a), s = p.clone().addScaledVector(x, L * e * c).addScaledVector(y, W * e * sin(a) * (1 - 0.3 * c)).addScaledVector(n, H * h * (1 - 0.18 * c * e)); return [[s.x, s.y, s.z], j === 0 ? volta1 : vezes(cor, j === 1 ? 0.82 : 1)]; });
};
const SEMENTE = [tom('#d8bd8a'), tom('#cfae74'), tom('#dcc598'), tom('#b98a4e')];
const gergelins = (F: Forma) => {
  const feitos: number[][] = [], N = 50;
  for (let i = 0; i < N; i++) {
    // cada um nasce no lugar mais vazio entre quatro sorteios: espalhado, mas com cachos
    let m = [0, 0.5, -1]; for (let k = 0; k < 4; k++) { const a = rnd(i * 7.7 + k * 3.1 + 2) * TAU, s = sqrt(rnd(i * 5.3 + k * 9.7 + 4)) * 84, x = s * sin(a), z = s * cos(a), d = min(60, ...feitos.map((f) => hypot(f[0] - x, f[1] - z))); if (d > m[2]) m = [a, s, d, x, z]; }
    feitos.push([m[3], m[4]]); let u = 1; while (u > 0.02 && arco(u) < m[1]) u -= 0.01;
    const p = new THREE.Vector3(...casca(m[0], u)), a = new THREE.Vector3(...casca(m[0] + 0.03, u)).sub(p), b = new THREE.Vector3(...casca(m[0], u + (u > 0.97 ? -0.02 : 0.02))).sub(p), n = a.cross(b).normalize(); if (n.y < 0) n.negate();
    n.x += (rnd(i + 0.4) - 0.5) * 0.2; n.z += (rnd(i + 0.7) - 0.5) * 0.2; n.normalize(); gergelim(F, p, n, rnd(i * 3.3 + 1) * TAU, 0.84 + 0.34 * rnd(i * 2.9 + 6), SEMENTE[i % 9 === 4 ? 3 : i % 3], tom('#8a5522'));
  }
};

// ---------- carne
const beiraCarne = (a: number) => 74.4 + 1.1 * sin(a + 2.6) + sin(2 * a + 0.7) + 0.9 * sin(3 * a + 2.1) + 0.6 * sin(5 * a + 0.4);
/** a quina redonda da lateral, do alto até embaixo: [quanto andou, recuo da beira, altura, normal para fora, normal para cima] */
const QUINA = (() => {
  const L: number[][] = [];
  for (let i = 0; i <= 160; i++) { const g = PI / 2 - (i / 160) * PI, x = 10 * abs(cos(g)) ** 0.74, y = 12.8 * sign(sin(g)) * abs(sin(g)) ** 0.74, nx = (x / 10) ** 1.7 / 10, ny = (sign(y) * (abs(y) / 12.8) ** 1.7) / 12.8, m = hypot(nx, ny); L.push([i ? L[i - 1][0] + hypot(x - 10 - L[i - 1][1], y + 31.8 - L[i - 1][2]) : 0, x - 10, y + 31.8, nx / m, ny / m]); }
  return L;
})(), MEIA = QUINA[80][0], TODA = QUINA[160][0];
/** um ponto dela; cai = passa da barriga e desce reto, como o queijo */
const quina = (l: number, cai = false): number[] => {
  if (l <= 0) return [-10 + l, 44.6, 0, 1]; if (cai && l >= MEIA) return [0, 31.8 - (l - MEIA), 1, 0]; if (l >= TODA) return [-10 - (l - TODA), 19, 0, -1];
  let i = floor((l / TODA) * 160); while (i > 0 && QUINA[i][0] > l) i--; while (i < 159 && QUINA[i + 1][0] < l) i++;
  const a = QUINA[i], b = QUINA[i + 1], k = (l - a[0]) / (b[0] - a[0] || 1); return [1, 2, 3, 4].map((q) => lerp(a[q], b[q], k));
};
/** até onde o queijo desce, andando do alto da quina: quatro pontas, a beira mole e três línguas menores */
const LINGUAS = [[0.66, 5, 0.06], [-0.46, 3.4, 0.07], [1.22, 3.2, 0.05]];
const fimQueijo = (a: number) => {
  const g = a - 0.08 + PI / 4, n = 4.2; let l = 68.6 / (abs(cos(g)) ** n + abs(sin(g)) ** n) ** (1 / n) + 3 * cos(a - 0.35) + 1.3 * nuvem(2.3 * sin(a), 2.3 * cos(a), 5) - 64;
  for (let k = 0; k < 4; k++) { const d = casa(a - 0.08 - (k * PI) / 2 + PI, TAU) - PI; l += 1.8 * sino(d / 0.12); } for (const [b, c, w] of LINGUAS) l += c * exp(-(abs((a - b) / w) ** 2.6)); return l;
};
const MEIO = tom('#8a543d'), CROSTA = tom('#47261a'), FUNDO_CARNE = tom('#2a120b');
const bife = (F: Forma) => {
  const ni = 168, nj = 20;
  F.grade(ni, nj, (i, j) => {
    const a = volta(i / ni), l = lerp(TODA + 9, -9, j / nj), [q, y, nr, ny] = quina(l), p = polar(beiraCarne(a) + q, a, y), g = grumos(p[0] / 5.4, p[1] / 5.4, p[2] / 5.4), grumo = sqrt(max(0, 1 - (g.d / 0.86) ** 2)) * degrau(0, 0.16, g.e - g.d), sob = l < fimQueijo(a) - 0.5;
    let d = 1.5 * nuvem(p[0] / 15, p[1] / 15, p[2] / 15) + 1.9 * (grumo - 0.55) + 0.5 * nuvem(p[0] / 2.8, p[1] / 2.8, p[2] / 2.8); if (sob) d = min(d, 0.1) - 0.2; else if (ny < -0.5) d = min(d, 0.5);
    const selo = clamp(degrau(0.3, 0.98, abs(ny)) + 0.35 * nuvem(p[0] / 9, p[1] / 9, p[2] / 9 + 7)), c = vezes(mescla(mescla(MEIO, CROSTA, selo), FUNDO_CARNE, 0.75 * (1 - degrau(0.1, 0.6, grumo))), 0.9 + 0.25 * grumo);
    return [[p[0] + nr * d * sin(a), p[1] + ny * d, p[2] + nr * d * cos(a)], c, a / PI, l / 59];
  });
};

// ---------- queijo e molho: um lençol grosso que deita num caminho e acaba em beira redonda
const lencol = (F: Forma, A: number[], ini: number, fim: number[], nl: number, nb: number, esp: (i: number, q: number) => number, cam: (i: number, l: number) => number[], cor: (i: number, q: number, b: number) => Vec) =>
  F.grade(A.length - 1, nl + nb, (i, j) => { const q = min(1, j / nl), b = max(0, (j - nl) / nb) * PI * 0.94, g = esp(i, q), [r, y, nr, ny] = cam(i, lerp(ini, fim[i], q) + sin(b) * g * 0.5), o = 0.35 + g * (0.5 + 0.5 * cos(b)); return [polar(r + nr * o, A[i], y + ny * o), cor(i, q, b)]; }, true);
const QUEIJO = tom('#dd9820'), QUEIJO_BEIRA = tom('#e6a934'), QUEIJO_SOMBRA = tom('#b56c10');
const queijo = (F: Forma) => {
  const n = 132, A = Array.from({length: n + 1}, (_, i) => volta(i / n, 0.5)), fim = A.map(fimQueijo);
  lencol(F, A, -7, fim, 11, 4, (i, q) => 3.3 - 0.5 * sino((q - 0.5) / 0.2) + 0.9 * degrau(10, 24, fim[i]) * degrau(0.7, 1, q) + 0.25 * nuvem(A[i] * 5, q * 3, 2), (i, l) => { const [q, y, nr, ny] = quina(l, true); return [beiraCarne(A[i]) + q, y, nr, ny]; },
    (i, q, b) => vezes(mescla(mescla(QUEIJO, QUEIJO_BEIRA, degrau(0.7, 1, q)), QUEIJO_SOMBRA, degrau(1.6, 3, b)), 1 + 0.05 * nuvem(A[i] * 7, q * 4, 8)));
};
/** alto do queijo num ponto: a alface deita nele e, fora dele, fica solta */
const DOBRA = QUINA.slice(0, 81).map((k) => [k[1] + k[3] * 3.95, k[2] + k[4] * 3.95]);
const altoQueijo = (r: number, a: number) => { const d = r - beiraCarne(a); if (d <= -10) return 48.55; for (let i = 1; i <= 80; i++) if (DOBRA[i][0] >= d) return lerp(DOBRA[i - 1][1], DOBRA[i][1], (d - DOBRA[i - 1][0]) / (DOBRA[i][0] - DOBRA[i - 1][0] || 1)); return -99; };

// ---------- tomate, cebola e alface
/** do eixo até a beira de um círculo fora do centro */
const beira = (c: number, ac: number, R: number, a: number) => { const x = c * cos(a - ac), s = c * sin(a - ac); return x + sqrt(max(0, R * R - s * s)); };
const T1 = {c: 13, a: -0.65, R: 58, h: 7}, T2 = {c: 13, a: 1.15, R: 57, h: 6.7};
const beira1 = (a: number) => beira(T1.c, T1.a, T1.R, a), beira2 = (a: number) => beira(T2.c, T2.a, T2.R, a), verga = (d: number, k: number) => (d > 0 ? min(6, k * d ** 1.8) : 0);
const chao1 = (r: number, a: number) => 51.2 + 0.017 * r * cos(a - 2.4) - verga(r - 66, 0.05);
/** a rodela de cima vergou onde passa da de baixo */
const chao2 = (r: number, a: number) => chao1(min(r, 66), a) + T1.h + 0.1 - verga(r - beira1(a), 0.017);
const topo2 = (r: number, a: number) => { const b = beira2(a); return chao2(min(r, b), a) + T2.h - verga(r - b, 0.07); };
const CASCA_T = tom('#b0200f'), CASCA_T2 = tom('#c23318'), SEMENTE_T = tom('#dcbd7c');
const rodela = (F: Forma, T: typeof T1, chao: (r: number, a: number) => number, chanfro: number, fase: number) => {
  const n = 60, por = (b: number, d: number, h: number): Vec => { const R = T.R * (1 + 0.012 * sin(5 * b + fase) + 0.008 * sin(3 * b + 2 * fase)) + d, x = T.c * sin(T.a) + R * sin(b), z = T.c * cos(T.a) + R * cos(b); return [x, chao(hypot(x, z), atan2(x, z)) + h, z]; }, uv = (p: Vec): [number, number] => [0.5 + (p[0] - T.c * sin(T.a)) / 124, 0.5 + (p[2] - T.c * cos(T.a)) / 124], luz = (b: number) => 1 + 0.06 * nuvem(b * 4, fase, 3);
  F.grade(n, 2, (i, j) => { const p = por(volta(i / n), [-22, -7, -0.8][j], 0); return [p, vezes(BRANCO, 0.8), ...uv(p)]; });
  F.grade(n, 4, (i, j) => { const b = volta(i / n), k = j / 4; return [por(b, [-0.8, 0.1, 0.55, 0.1, -0.8][j] + chanfro * (k - 0.5), T.h * [0, 0.13, 0.5, 0.87, 1][j]), vezes(mescla(CASCA_T, CASCA_T2, degrau(0.6, 1, k)), luz(b)), 0.004, 0.004]; });
  F.grade(n, 4, (i, j) => { const p = por(volta(i / n), [-0.8, -4, -9, -15, -26][j] + chanfro * 0.5, T.h + [0, 0.12, 0.1, 0.05, 0][j]); return [p, BRANCO, ...uv(p)]; });
  // sementes de verdade nos gomos perto da beira
  for (let k = 0; k < 9; k++) { const p = por(T.a + (k - 4) * 0.2 + 0.1 * rnd(k + fase), -7.4 - 3.5 * rnd(k * 3 + fase) + chanfro * 0.5, T.h - 0.05), q = new THREE.Vector3(...p); gergelim(F, q, new THREE.Vector3(0, 1, 0), T.a + (k - 4) * 0.2 + PI / 2 + rnd(k) - 0.5, 0.95, SEMENTE_T, tom('#a8541c')); }
};
/** argola de cebola: casca roxa por fora, miolo branco, em volta de um centro próprio; aberta quando b0 e b1 não fecham a volta */
const ROXO = tom('#74244c'), ROXO2 = tom('#9c4676'), LILAS = tom('#c79bb8'), CEBOLA = tom('#dccbd5');
const SECAO: [number, number, Vec][] = [[-0.3, 0, ROXO], [0.3, 0.25, ROXO], [0.45, 0.58, ROXO2], [0.15, 0.9, ROXO2], [-0.35, 1, LILAS], [-1.7, 1.05, CEBOLA], [-2.9, 1, CEBOLA], [-3.3, 0.6, LILAS], [-3, 0, LILAS], [-0.3, 0, ROXO]];
const argola = (F: Forma, c: number, ac: number, R: number, alt: number, chao: (r: number, a: number) => number, b0: number, b1: number, n: number, sobe = 0) => {
  F.grade(n, SECAO.length - 1, (i, j) => { const k = i / n, b = lerp(b0, b1, k), [d, h, cor] = SECAO[j], q = R * (1 + 0.022 * sin(2 * b + R) + 0.01 * sin(5 * b + R)), x0 = c * sin(ac) + (q - 1.5) * sin(b), z0 = c * cos(ac) + (q - 1.5) * cos(b), y = chao(hypot(x0, z0), atan2(x0, z0)) + sobe, x = c * sin(ac) + (q + d) * sin(b), z = c * cos(ac) + (q + d) * cos(b); return [[x, y + alt * h, z], vezes(cor, 0.93 + 0.16 * rnd(i % n + R)), 0.004, 0.004]; });
};
const salada = (F: Forma) => {
  rodela(F, T1, chao1, -1.6, 0.4); rodela(F, T2, chao2, 1.4, 2.2);
  argola(F, 11, -0.25, 58.5, 4.1, topo2, FRENTE - PI, FRENTE + PI, 60); argola(F, 10, -0.2, 51.4, 4.2, topo2, FRENTE - PI, FRENTE + PI, 44); argola(F, 25, 1.22, 50, 4.2, topo2, -0.35, 2.75, 40, 1.2);
};
const VERDE = [tom('#335c1a'), tom('#5f8f2c'), tom('#93b64c')];
/** alface crespa: o babado cresce para a beira, em três tamanhos de onda, e as dobras tombam umas sobre as outras */
const alface = (F: Forma, n: number, s: number, fora: (a: number) => number, sobe: number, forca: (a: number) => number, a0: number, a1: number) => {
  const V = [1, 0.95, 0.88, 0.79, 0.68, 0.55, 0.4, 0.2, 0];
  F.grade(n, V.length - 1, (i, j) => {
    const v = V[j], a = a1 - a0 > 6 ? volta(i / n, 0.45) : lerp(a0, a1, i / n), q = a * 80, X = sin(a) * 80, Z = cos(a) * 80, Re = fora(a), r = lerp(50, Re, v), r0 = max(60, beira1(a) - 3), k = clamp((r - r0) / (Re - r0)), amp = forca(a) * (0.85 + 0.35 * nuvem(X / 40, s, Z / 40));
    const f1 = (q * TAU) / 19 + 2.8 * nuvem(X / 30, s + 3, Z / 30) + s * 2, f2 = (q * TAU) / 7.4 + 2.2 * nuvem(X / 12, s + 6, Z / 12), jag = j === 0 ? 1.1 * (rnd(casa(i, n) * 1.7 + s) - 0.5) : 0;
    const da = (-2.3 * k ** 1.2 * sin(2 * f1) + 0.9 * k * k * cos(f2)) / 80, rr = r + 2.2 * k * cos(f1 + 0.4) + 0.9 * k * k * sin(f2 + 1) + jag, base = 49.4 + 0.5 * sin(f1), y0 = base + k * sobe + amp * (6 * k ** 1.3 * sin(f1 + 0.5 * sin(f1)) + 1.9 * k * k * sin(f2)), ang = a + da;
    // não entra no queijo nem no tomate
    let y = max(y0, altoQueijo(rr, ang) + 0.35); if (rr < beira1(ang) + 0.8) y = min(y, chao1(rr, ang) - 0.3);
    const alto = clamp((y - 46) / 12), c = vezes(mescla(mescla(VERDE[0], VERDE[1], degrau(0.1, 0.75, k)), VERDE[2], degrau(0.72, 1, v) * 0.75 + 0.25 * alto * k), 0.92 + 0.16 * alto); return [polar(rr, ang, y), c, q / 96, v];
  });
};
const folhas = (F: Forma) => {
  alface(F, 210, 0.7, (a) => 84 + 3.5 * nuvem(1.6 * sin(a), 2, 1.6 * cos(a)) * 1.6 - 5 * sino((a - 0.62) / 0.16) - 4 * sino((a + 0.42) / 0.12), 1.5, (a) => 1 - 0.35 * sino((a - 0.62) / 0.2), 0, TAU);
  alface(F, 62, 4.3, (a) => 82 - 14 * (degrau(-0.75, -1.15, a) + degrau(-0.1, 0.2, a)), 5, () => 0.8, -1.2, 0.25); alface(F, 62, 8.9, (a) => 84 - 16 * (degrau(1.15, 0.8, a) + degrau(1.9, 2.3, a)), 4.5, () => 0.85, 0.75, 2.35);
};
const MOLHO = tom('#d9c49a'), GOTAS = [[-0.36, 6, 0.05], [0.25, 13, 0.045], [0.95, 8, 0.052]], BOCAS = [[-0.42, 0.3, 4], [0.25, 0.17, 3.4], [0.98, 0.21, 3.6]];
/** molho que escapa por baixo do pão em três bocas [onde, meia largura, quanto estufa] e escorre por cima do que encontra */
const molho = (F: Forma, veg: Contorno) => {
  const A: number[] = []; for (let a = -0.95; a < 1.42; a += lerp(0.056, 0.0125, max(...GOTAS.map((g) => sino((a - g[0]) / 0.075))))) A.push(a);
  const sobra = (a: number) => max(...BOCAS.map((b) => exp(-(abs((a - b[0]) / b[1]) ** 4)))), gota = (a: number) => max(...GOTAS.map((g) => exp(-(abs((a - g[0]) / g[2]) ** 3)))), fim: number[] = [];
  const T = A.map((a) => {
    const y0 = tampa(polar(67, a, -0.7))[1] - 2.7; let r = max(67.6, veg.raio(a, y0 - 1.5) + 0.4), P: number[][] = []; for (let x = 58; x < r - 1; x += 1.4) P.push([x, y0]); P.push([r - 0.4, y0 - 0.3]); fim.push(P.length * 1.4 - 1.4);
    for (let y = y0 - 1.4; y > 44; y -= 0.9) { r = max(veg.raio(a, y) + 0.3, r - 0.5); P.push([r, y]); } for (let k = 0; k < 3; k++) P = P.map((p, i) => (i && i < P.length - 1 ? [(P[i - 1][0] + 2 * p[0] + P[i + 1][0]) / 4, (P[i - 1][1] + 2 * p[1] + P[i + 1][1]) / 4] : p));
    const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); return {P, L};
  });
  A.forEach((a, i) => { let d = nuvem(a * 4.1, 2, 7) - 0.5; for (const [b, w, c] of BOCAS) d += c * exp(-(abs((a - b) / w) ** 3)); for (const [b, c, w] of GOTAS) d += c * exp(-(abs((a - b) / w) ** 3)); fim[i] = lerp(3, fim[i] + d, sobra(a)); });
  lencol(F, A, 0, fim, 7, 3, (i, q) => (0.4 + 0.6 * sobra(A[i])) * (2.7 + 1.1 * gota(A[i]) * degrau(0.65, 0.95, q)), (i, l) => { const {P, L} = T[i]; let k = 0; while (k < L.length - 2 && L[k + 1] < l) k++; const f = (l - L[k]) / (L[k + 1] - L[k]), a = P[max(0, k - 1)], b = P[min(P.length - 1, k + 2)], dx = b[0] - a[0], dy = b[1] - a[1], m = hypot(dx, dy) || 1; return [lerp(P[k][0], P[k + 1][0], f), lerp(P[k][1], P[k + 1][1], f), -dy / m, dx / m]; }, () => MOLHO);
};

// ---------- o lanche montado
const lanche = uma(() => {
  const F = {casca: new Forma(), miolo: new Forma(), gergelim: new Forma(), carne: new Forma(), queijo: new Forma(), alface: new Forma(), salada: new Forma(), molho: new Forma()};
  pao(F.casca, F.miolo); gergelins(F.gergelim); bife(F.carne); queijo(F.queijo); folhas(F.alface); salada(F.salada); molho(F.molho, new Contorno().soma(F.salada));
  const fora = new Contorno(); for (const f of [F.casca, F.miolo, F.carne, F.queijo, F.alface, F.salada, F.molho]) fora.soma(f);
  const luz = (p: Vec, n: Vec) => lerp(0.1, 1.04, clamp(fora.luz(p, n) * 1.18)), folha = (p: Vec, n: Vec) => luz(p, (n[0] * p[0] + n[2] * p[2]) / (hypot(p[0], p[2]) || 1) + 0.5 * n[1] < 0 ? [-n[0], -n[1], -n[2]] : n);
  const nomes = Object.keys(F) as (keyof typeof F)[]; return {fora, partes: nomes.map((k) => ({k, g: F[k].geo(k === 'alface' ? folha : luz)}))};
});
export const hamburguerClose = (): THREE.Group => { const g = grupo(...lanche().partes.map(({k, g}) => { const m = malha(g, MAT[k]()); m.name = k; return m; })); g.name = 'Lanche de close'; return g; };

// ---------- sombra pintada: a sombra do filme é grossa demais para estas medidas
const mancha = (n: number, L: [number, number][], f: (k: number, a: number) => Vec) => {
  const p: number[] = [], c: number[] = [], t: number[] = [], nj = L.length; for (const [k, alfa] of L) for (let i = 0; i < n; i++) { const q = f(k, (i / n) * TAU); p.push(q[0] * MM, q[1] * MM, q[2] * MM); c.push(1, 1, 1, alfa); }
  for (let j = 0; j < nj - 1; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + ((i + 1) % n); t.push(a + n, b + n, b, a + n, b, a); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 4)); g.setIndex(t); const m = new THREE.Mesh(g, MAT.sombra()); m.name = 'sombra'; return m;
};

// ---------- prato
const PERFIL: [number, number, number][] = [[74, 1.6, 0], [75, 0, 0], [79, 0.3, 0], [104, 7, 0], [126, 12.6, 0], [129.6, 14, 0], [130, 14.9, 0], [129, 15.5, 0], [126.4, 15.45, 0], [123.6, 15.2, 0], [123.4, 15.2, 1], [121.7, 15.1, 1], [121.5, 15.1, 0], [115, 14.95, 0], [108, 15, 0], [101, 15.3, 0], [94, 15.5, 0], [88, 15.2, 0], [84, 14.2, 0], [80, 12.4, 0], [76, 10.5, 0], [72, 9.3, 0], [66, 9, 0], [56, 9, 0]];
const LOUCA = tom('#aca79b'), FRISO = tom('#3a4d5e');
export const pratoLanche = (): THREE.Group => {
  const {fora} = lanche(), F = new Forma(), M = new Forma(), S = new Forma(), n = 84;
  F.grade(n, PERFIL.length - 1, (i, j) => { const [r, y, friso] = PERFIL[j], a = volta(i / n, 0.3); return [polar(r, a, y), friso ? FRISO : LOUCA]; });
  // altura do prato num raio, para as migalhas e a gota
  const alto = (r: number) => { for (let j = 8; j < PERFIL.length; j++) if (PERFIL[j][0] <= r) return lerp(PERFIL[j][1], PERFIL[j - 1][1], (r - PERFIL[j][0]) / (PERFIL[j - 1][0] - PERFIL[j][0])); return 9; };
  for (let k = 0; k < 13; k++) { const a = [-0.95, -0.72, -0.5, 1.75, 1.95, -0.62, 2.4, -1.3, 1.62, -0.3, -0.85, -2.2, 3][k] + 0.1 * rnd(k), r = 84 + 34 * rnd(k * 3 + 1), t = 0.7 + 1.1 * rnd(k * 5 + 2) ** 2, c = polar(r, a, alto(r) + t * 0.55); M.grade(5, 3, (i, j) => { const b = (i / 5) * TAU, e = (j / 3) * PI, d = t * (0.75 + 0.5 * rnd(casa(i, 5) + j * 7 + k * 11)); return [[c[0] + d * 1.25 * sin(e) * sin(b), c[1] - d * 0.75 * cos(e), c[2] + d * sin(e) * cos(b)], mescla(tom('#b4702f'), tom('#d8b47c'), rnd(k * 2 + j)), 0.1, 0.1]; }); }
  gergelim(M, new THREE.Vector3(...polar(97, -0.42, alto(97) + 0.15)), new THREE.Vector3(0, 1, 0), 0.7, 0.95, SEMENTE[0], tom('#7a6a55')); gergelim(M, new THREE.Vector3(...polar(109, 1.86, alto(109) + 0.15)), new THREE.Vector3(0, 1, 0), 2.1, 1, SEMENTE[1], tom('#7a6a55'));
  // gota de molho: caiu e se espalhou, com um pingo menor do lado
  for (const [r, a, R, H] of [[101, -0.13, 5.6, 2.1], [111, -0.23, 2.1, 1]]) { const c = polar(r, a, alto(r)); S.grade(18, 5, (i, j) => { const b = (i / 18) * TAU, k = [1, 0.97, 0.86, 0.62, 0.32, 0][j], q = R * k * (1 + 0.13 * sin(2 * b + 1) + 0.08 * sin(3 * b)), x = c[0] + q * 1.25 * sin(b), z = c[2] + q * cos(b); return [[x, alto(hypot(x, z)) + 0.05 + H * [0, 0.34, 0.66, 0.9, 0.98, 1][j], z], j ? MOLHO : vezes(MOLHO, 0.6)]; }); }
  const luz = (p: Vec, m: Vec) => lerp(0.2, 1, clamp(fora.luz([p[0], p[1] - 9, p[2]], m, -99) * 1.12)), h = hamburguerClose(); h.position.y = 9 * MM;
  // sombra no balcão: escapa por baixo da aba, mais para trás e para a direita
  const s = mancha(40, [[0.6, 0.7], [0.93, 0.62], [1.04, 0.34], [1.16, 0.12], [1.34, 0]], (k, a) => [130 * k * sin(a) + 7, 1.6, 130 * k * cos(a) - 6]);
  const g = grupo(malha(F.geo(luz), MAT.louca()), malha(M.geo(luz), MAT.gergelim()), malha(S.geo(luz), MAT.molho()), s, h); g.name = 'Prato com o lanche'; return g;
};

// ---------- barata
const CASCO = tom('#8a4120'), CASCO_ESCURO = tom('#5a2410'), CASCO_BEIRA = tom('#b9712f'), AMBAR = tom('#a5612a'), CLARO = tom('#c08a4c'), CASTANHO = tom('#6a2c13'), ESCURO = tom('#2c1108'), PRETO = tom('#0d0706');
/** tubo que segue os pontos, com um raio e uma cor em cada um; achata deixa mais alto que largo */
const tubo = (F: Forma, P: Vec[], R: number[], cor: (k: number) => Vec, lados = 6, achata = 1) => {
  const V = P.map((p) => new THREE.Vector3(...p)), t = V.map((_, k) => V[min(V.length - 1, k + 1)].clone().sub(V[max(0, k - 1)]).normalize()); let N = new THREE.Vector3(0, 1, 0); if (abs(t[0].y) > 0.95) N.set(1, 0, 0);
  const E = V.map((_, k) => { N = N.clone().addScaledVector(t[k], -N.dot(t[k])).normalize(); return [N, new THREE.Vector3().crossVectors(t[k], N)]; });
  F.grade(lados, P.length - 1, (i, k) => { const b = (i / lados) * TAU, q = V[k].clone().addScaledVector(E[k][0], cos(b) * R[k] * achata).addScaledVector(E[k][1], (sin(b) * R[k]) / achata); return [[q.x, q.y, q.z], cor(k), 0.75, 0.2]; });
};
const espinho = (F: Forma, p: THREE.Vector3, d: THREE.Vector3, comp: number, r: number) => tubo(F, [[p.x, p.y, p.z], [p.x + d.x * comp, p.y + d.y * comp, p.z + d.z * comp]], [r, 0.02], (k) => (k ? PRETO : ESCURO), 3);
/** bola achatada, de baixo para cima */
const bola = (F: Forma, c: Vec, r: Vec, ni: number, nj: number, cor: (p: Vec) => Vec, gira = 0) => F.grade(ni, nj, (i, j) => { const a = (i / ni) * TAU, e = (j / nj - 0.5) * PI, x = r[0] * cos(e) * sin(a), y = r[1] * sin(e), z = r[2] * cos(e) * cos(a), p: Vec = [c[0] + x, c[1] + y * cos(gira) - z * sin(gira), c[2] + y * sin(gira) + z * cos(gira)]; return [p, cor(p), 0.75, 0.2]; });
/** beira de fora da asa, da base à ponta, e a linha do dorso */
const ASA = [[5.1], [6.1], [6.75], [7], [7], [6.75], [6.2], [5.2], [3.6], [0.7]], DORSO = [[9.2], [9.6], [9.5], [9.2], [8.8], [8.2], [7.5], [6.8], [6.1], [5.5]];
const altoAsa = (x: number, s: number) => { const X = curva(ASA, s)[0]; return curva(DORSO, s)[0] - 0.028 * x * x - 1.5 * min(1.2, abs(x) / X) ** 5; };
const asas = (F: Forma) => {
  for (const l of [-1, 1]) { // a esquerda (+x) fica por cima e passa do meio
    const cima = l > 0 ? 0.42 : 0, ni = 11, nj = 20;
    F.grade(ni, nj, (i, j) => {
      const s = j / nj, X = curva(ASA, s)[0], dentro = -(0.3 + 2.7 * sin(PI * min(1, s * 1.08)) ** 0.8) * (1 - 0.6 * degrau(0.9, 1, s)), w = clamp((i - 1) / (ni - 2)), saia = i === 0 || i === ni ? 0.42 : 0, x = lerp(dentro, X, w) + (i === ni ? -0.25 : i === 0 ? 0.2 : 0), y = altoAsa(x, s) + cima - saia;
      const c = mescla(mescla(CASCO, CASCO_ESCURO, degrau(0.35, 0, s) * 0.7 + 0.25 * degrau(0.3, 0, w)), CASCO_BEIRA, 0.75 * degrau(0.72, 1, w) * degrau(0.02, 0.2, s) + 0.55 * degrau(0.8, 1, s)); return [[l * x, y, 8.6 - 31.4 * s], saia ? vezes(c, 0.45) : c, 0.01 + 0.48 * w, s];
    }, l < 0);
  }
};
const escudo = (F: Forma) => {
  const n = 30, R = [0.96, 1, 0.985, 0.93, 0.84, 0.72, 0.56, 0.36, 0];
  F.grade(n, R.length - 1, (i, j) => { const a = (i / n) * TAU, f = cos(a), e = 1 / (abs(sin(a)) ** 2.35 + abs(f) ** 2.35) ** (1 / 2.35), k = R[j] * e, x = 6.5 * k * sin(a), z = 9.7 + (f > 0 ? 5.3 : 4.7) * k * f, q = R[j], cai = f > 0 ? lerp(3, 2.5, f) : lerp(3, 0.75, -f), y = 10.5 - cai * q ** 2.3 + 0.22 * sino((abs(x) - 2.4) / 1.2) * sino((z - 9) / 2.4) - (j === 0 ? 0.5 : 0); return [[x, y, z], j === 0 ? vezes(CASCO_ESCURO, 0.7) : BRANCO, j === 0 ? 0.75 : 0.75 + x / 28.8, j === 0 ? 0.2 : 0.75 + (z - 9.7) / 24.8]; });
};
const corpo = (F: Forma) => {
  // ventre em anéis âmbar com a beira escura, por baixo das asas
  const n = 16, nj = 44;
  F.grade(n, nj, (i, j) => { const k = j / nj, z = lerp(-20.4, 13.5, k), b = (i / n) * TAU, anel = z < 3 ? casa((3 - z) / 2.55, 1) : 0, larg = sqrt(max(0, 1 - ((z + 3.5) / 17.6) ** 4)) * 5.9 * (1 + 0.055 * anel), alt = sqrt(max(0, 1 - ((z + 3) / 18) ** 4)) * 3 * (1 + 0.05 * anel), y = 5.5 + 0.02 * z, base = z < 3 ? mescla(AMBAR, ESCURO, degrau(0.55, 0.95, anel) * 0.85) : CLARO; return [[larg * cos(b), y + alt * sin(b), z], vezes(base, sin(b) < -0.2 ? 0.62 : 0.9), 0.75, 0.2]; });
  // cabeça baixa sob o escudo, olhos grandes e pretos, boca clara
  bola(F, [0, 5.3, 15.3], [2.75, 3.15, 2.2], 14, 9, (p) => mescla(CASTANHO, p[1] < 4 ? CLARO : ESCURO, p[1] < 4 ? 0.7 : degrau(5.5, 7, p[1])), -0.3); for (const l of [1, -1]) {
    bola(F, [l * 2.25, 6.3, 16], [0.75, 1.5, 1.15], 9, 7, () => PRETO, -0.3); tubo(F, [[l * 1, 3, 16.6], [l * 1.9, 2.6, 18], [l * 2.6, 1.5, 18.9], [l * 2.7, 0.8, 19]], [0.26, 0.24, 0.3, 0.05], () => AMBAR, 5); tubo(F, [[l * 0.5, 2.7, 16.8], [l * 0.9, 1.6, 17.9], [l * 1, 0.8, 18]], [0.22, 0.24, 0.04], () => AMBAR, 5);
    // cercos: dois chifrinhos em anéis na ponta do corpo
    const P: Vec[] = Array.from({length: 9}, (_, k) => [l * (1.9 + 3.1 * (k / 8) ** 0.9), 4.9 + 0.9 * (k / 8) ** 2, -19 - 5.6 * (k / 8)]); tubo(F, P, P.map((_, k) => (k === 8 ? 0.04 : 0.52 * (1 - 0.06 * k) * (k % 2 ? 1 : 0.82))), (k) => (k % 2 ? CASTANHO : ESCURO), 6, 0.85);
  }
};
type Perna = {c: Vec; t: Vec; k: Vec; a: Vec; m: Vec; p: Vec; n: number};
/** encaixe no tórax, trocanter, joelho, tornozelo, meio e ponta do tarso (lado +x); n = espinhos da tíbia */
const PERNAS: Perna[] = [
  {c: [2.6, 4.4, 10.4], t: [5.2, 3.2, 12], k: [9.8, 6, 13.6], a: [13, 1.5, 15.8], m: [13.9, 0.75, 17], p: [14.8, 0.3, 18.6], n: 6},
  {c: [3.3, 4.3, 4], t: [6.3, 3, 3], k: [12.7, 7, 1.2], a: [16.1, 1.6, -3.4], m: [16.7, 0.75, -5], p: [17.2, 0.3, -7.4], n: 9},
  {c: [3.3, 4.2, -1.6], t: [6.3, 2.9, -3.6], k: [12, 7.6, -9.4], a: [15.2, 1.7, -20.4], m: [15.7, 0.75, -22.6], p: [16, 0.3, -26.2], n: 14}
];
const perna = (F: Forma, q: Perna) => {
  const o = q.c, em = (p: Vec): Vec => [p[0] - o[0], p[1] - o[1], p[2] - o[2]], no = (a: Vec, b: Vec, k: number, y = 0): Vec => em([lerp(a[0], b[0], k), lerp(a[1], b[1], k) + y, lerp(a[2], b[2], k)]);
  tubo(F, [no(q.c, q.t, -0.25), no(q.c, q.t, 0.2), no(q.c, q.t, 0.7), no(q.c, q.t, 1.08)], [1.1, 1.55, 1.15, 0.55], () => CLARO, 7, 0.85);
  tubo(F, [no(q.t, q.k, -0.03), no(q.t, q.k, 0.18, 0.1), no(q.t, q.k, 0.45, 0.22), no(q.t, q.k, 0.78, 0.15), no(q.t, q.k, 1.02)], [0.6, 1, 1.05, 0.8, 0.5], (k) => mescla(AMBAR, CASTANHO, k / 5), 7, 1.18);
  tubo(F, [no(q.k, q.a, -0.03), no(q.k, q.a, 0.1), no(q.k, q.a, 0.6), no(q.k, q.a, 0.97), no(q.k, q.a, 1.03)], [0.4, 0.6, 0.5, 0.52, 0.3], (k) => (k > 2 ? ESCURO : CASTANHO), 6);
  const P: Vec[] = []; for (let k = 0; k <= 8; k++) P.push(k < 5 ? no(q.a, q.m, k / 5) : no(q.m, q.p, (k - 5) / 3)); tubo(F, P, P.map((_, k) => (k === 8 ? 0.06 : k % 2 ? 0.36 : 0.26)), (k) => (k % 2 ? CASTANHO : ESCURO), 5);
  // garras e espinhos
  const f = new THREE.Vector3(...em(q.p)), g = new THREE.Vector3(q.p[0] - q.m[0], 0, q.p[2] - q.m[2]).normalize(), z = new THREE.Vector3(-g.z, 0, g.x); for (const s of [1, -1]) espinho(F, f.clone().addScaledVector(g, -0.2), g.clone().multiplyScalar(0.8).addScaledVector(z, s * 0.6), 0.95, 0.14);
  const finca = (a: Vec, b: Vec, n: number, comp: number, k0: number, k1: number) => { const A = new THREE.Vector3(...em(a)), B = new THREE.Vector3(...em(b)), d = B.clone().sub(A).normalize(), u = new THREE.Vector3(0, 1, 0).addScaledVector(d, -d.y).normalize(), v = new THREE.Vector3().crossVectors(d, u); for (let k = 0; k < n; k++) { const g = [0.9, -0.9, 2.5, -2.4][k % 4] + 0.4 * (rnd(k + n) - 0.5), r = u.clone().multiplyScalar(cos(g)).addScaledVector(v, sin(g)); espinho(F, A.clone().lerp(B, lerp(k0, k1, k / (n - 1))).addScaledVector(r, 0.35), r.multiplyScalar(0.78).addScaledVector(d, 0.62).normalize(), comp * (0.8 + 0.4 * rnd(k * 3 + n)), 0.2); } };
  finca(q.k, q.a, q.n, 2, 0.14, 0.97); finca(q.t, q.k, 3 + (q.n > 6 ? 1 : 0), 1.3, 0.45, 0.95);
};
const ANTENA = [[0, 0, 0], [1.9, 3, 3.6], [6.2, 6.8, 10.6], [12.4, 8, 19.6], [19.2, 5.6, 28.6], [24.8, 0.8, 36.4], [27.6, -3.6, 41.6]];
/** a barata: sai de baixo do pão, para e mexe as antenas. Cabeça para +z, pés em y = 0 */
export class Barata {
  g = new THREE.Group(); private pernas: THREE.Group[] = []; private antenas: THREE.Mesh[] = [];
  constructor() {
    const C = new Forma(), B = new Forma(), poe = (o: THREE.Object3D, p: Vec) => { o.position.set(p[0] * MM, p[1] * MM, p[2] * MM); this.g.add(o); }; asas(C); escudo(C); corpo(B); this.g.name = 'Barata';
    this.g.add(malha(C.geo(), MAT.casco()), malha(B.geo(), MAT.bicho()), mancha(26, [[0, 0.62], [0.45, 0.58], [0.75, 0.34], [1, 0.11], [1.35, 0]], (k, a) => [11 * k * sin(a), 0.35, -2.5 + 24 * k * cos(a)]));
    for (const l of [1, -1]) {
      for (const q of PERNAS) { const F = new Forma(); perna(F, q); if (l < 0) F.espelha(); const p = grupo(malha(F.geo(), MAT.bicho())); this.pernas.push(p); poe(p, [l * q.c[0], q.c[1], q.c[2]]); }
      const A = new Forma(), n = 26, P = Array.from({length: n + 1}, (_, k) => { const p = curva(ANTENA, k / n); return [p[0] * (l > 0 ? 1 : 0.86), p[1] * (l > 0 ? 1 : 0.8), p[2] * (l > 0 ? 0.97 : 1.03)] as Vec; }); tubo(A, P, P.map((_, k) => (k < 2 ? 0.55 - 0.1 * k : lerp(0.4, 0.17, k / n))), (k) => (k < 2 ? CASTANHO : mescla(ESCURO, CASTANHO, k / n)), 5); if (l < 0) A.espelha(); const m = malha(A.geo(), MAT.bicho()); this.antenas.push(m); poe(m, [l * 1.35, 6.9, 17]);
    }
  }
  /** anda de 0 a 1: três pernas de cada vez, como o bicho de verdade; as antenas nunca param */
  aplica(t: number, anda: number) {
    this.pernas.forEach((p, i) => { const l = i < 3 ? 1 : -1, f = t * 34 + (i % 2) * PI; p.rotation.y = -l * Math.sin(f) * 0.36 * anda; p.rotation.z = l * Math.max(0, Math.cos(f)) * 0.16 * anda; });
    this.antenas.forEach((a, i) => { a.rotation.y = Math.sin(t * 7.3 + i * 2) * 0.13; a.rotation.x = Math.sin(t * 9.1 + i * 1.3) * 0.08; });
  }
}
