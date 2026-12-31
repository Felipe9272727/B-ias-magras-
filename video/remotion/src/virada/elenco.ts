// O elenco da festa: seis adultos caricatos de massinha, cada um na cor da sua IA, todos de branco para a virada.
import * as THREE from 'three';
import {Boca, Boneco, CRANIO, doisOlhos, IRIS, MONTA, PUNHO, RAIO, SOB} from './atores';
import {caixa, caps, cil, clamp, esf, funde, grupo, lerp, malha, mat, noLugar, rnd, suave, torno, toro, Vec, v3} from './massa';

const PI = Math.PI, G = (g: number) => (g * PI) / 180;
const OURO = () => mat('#e6ab34', {rug: 0.24, metal: 0.8, relevo: 0.2});
type V3 = THREE.Vector3;

// ================================================================ ferramentas de escultura
/** superfície qualquer f(u, v) com normal calculada: se u anda para a esquerda de quem olha e v sobe, o lado de fora fica certo */
const superf = (f: (u: number, v: number) => Vec, nu: number, nv: number, m: THREE.Material, uvr: [number, number] = [1, 1]) => {
  const pos: number[] = [], nor: number[] = [], uv: number[] = [], idx: number[] = []; const e = 0.0015, a = new THREE.Vector3(), b = new THREE.Vector3();
  for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) {
    const u = i / nu, v = j / nv, p = f(u, v); const v0 = Math.max(0, v - e), v1 = Math.min(1, v + e);
    a.fromArray(f(u + e, v)).sub(new THREE.Vector3(...f(u - e, v))); b.fromArray(f(u, v1)).sub(new THREE.Vector3(...f(u, v0)));
    if (a.lengthSq() < 1e-12) { const w = v > 0.5 ? v - 0.02 : v + 0.02; a.fromArray(f(u + e, w)).sub(new THREE.Vector3(...f(u - e, w))); }
    a.cross(b); if (!(a.lengthSq() > 1e-18)) a.set(0, 1, 0); a.normalize(); pos.push(...p); nor.push(a.x, a.y, a.z); uv.push(u * uvr[0], v * uvr[1]);
    if (i < nu && j < nv) { const q = i * (nv + 1) + j; idx.push(q, q + nv + 1, q + 1, q + 1, q + nv + 1, q + nv + 2); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return malha(g, m);
};
type OpTira = {ach?: number; c?: Vec | null; n?: number; lados?: number; fecha?: boolean; fio?: number};
/** tira de massinha: mecha de cabelo, bainha, corda, alça. Achatada contra a superfície de onde nasce (c = centro dela; null = eixo do corpo) */
const tira = (pts: Vec[], raios: number[], m: THREE.Material, o: OpTira = {}) => {
  const {ach = 0.6, c = null, n = 12, lados = 8, fecha = false, fio = 0.5} = o; const k = new THREE.CatmullRomCurve3(pts.map(v3), fecha); const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  const T = new THREE.Vector3(), N = new THREE.Vector3(), W = new THREE.Vector3();
  for (let i = 0; i <= n; i++) {
    const u = i / n, P = k.getPoint(u); k.getTangent(u, T); if (c) N.set(P.x - c[0], P.y - c[1], P.z - c[2]); else N.set(P.x, 0, P.z); if (N.lengthSq() < 1e-8) N.set(0, 0, 1); W.crossVectors(T, N).normalize(); N.crossVectors(W, T).normalize();
    const x = u * (raios.length - 1), q = Math.min(raios.length - 2, Math.floor(x)), r = lerp(raios[q], raios[q + 1], x - q);
    for (let j = 0; j < lados; j++) { const a = (j / lados) * PI * 2 - PI / 2, cw = Math.cos(a) * r, cn = Math.sin(a) * r * ach; pos.push(P.x + W.x * cw + N.x * cn, P.y + W.y * cw + N.y * cn, P.z + W.z * cw + N.z * cn); uv.push((j / lados) * 1.6, u * fio); if (i < n) { const A = i * lados + j, B = i * lados + ((j + 1) % lados); idx.push(A, A + lados, B, B, A + lados, B + lados); } }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return malha(g, m);
};
/** solta: funde, prende na cabeça e deixa balançar em volta de um ponto */
const balanca = (b: Boneco, onde: THREE.Group, o: THREE.Object3D, p: Vec, f = 1, y = 0) => { const g = grupo(o); o.position.sub(v3(p)); const q = funde(g); const r = grupo(q); r.position.set(...p); onde.add(b.mole(r, f, y)); return r; };
/** roda uma vez, quando pés, braços e pernas da armação já existem */
const aoNascer = (b: Boneco, f: () => void) => { let foi = false; b.vivo.push(() => { if (!foi) { foi = true; f(); } }); };

/** pálpebra, dedo e bochecha com menos fatias que o padrão da armação: na tela é igual e o boneco fica bem mais leve */
const enxuga = (b: Boneco) => {
  for (const o of b.olhos) for (const [m, baixo] of [[o.ps, false], [o.pi, true]] as [THREE.Mesh, boolean][]) m.geometry = new THREE.SphereGeometry(o.r * 1.135, 24, 9, 0, PI * 2, baixo ? PI / 2 : 0, PI / 2);
  aoNascer(b, () => { for (const g of [b.maoE, b.maoD]) g.traverse((x) => { const m = x as THREE.Mesh, c = m.geometry as THREE.CapsuleGeometry; if (!m.isMesh || c.type !== 'CapsuleGeometry' || c.parameters.radius < 0.015) return; const q = c.parameters as unknown as {height?: number; length?: number}, h = q.height ?? q.length; if (h !== undefined) m.geometry = new THREE.CapsuleGeometry(c.parameters.radius, h, 3, 9); /* o three 0.170 chama de length */ }); for (const m of b.boch) m.geometry = new THREE.SphereGeometry(0.1, 16, 11); });
};

/** a massa da pele: um fio de luz própria segura a cor na sombra do queixo de noite */
const PELE: Record<string, string> = {gpt: '#4fc394', cla: '#f59a5e', gem: '#b388ee', dee: '#6fa6f2', qwe: '#f5cf55', mim: '#f590ba'};
const massaPele = (id: string, rug = 0.55) => mat(PELE[id], {rug, relevo: 0.65, brilha: PELE[id], brilho: 0.13});
/** braço, mão, perna e pé de fora saem da mesma massa da cabeça */
const mesmaPele = (b: Boneco, P: THREE.Material) => aoNascer(b, () => { const h = new THREE.Color(PELE[b.id]).getHex(); b.raiz.traverse((x) => { const m = x as THREE.Mesh; if (m.isMesh && m.material !== P && (m.material as THREE.MeshStandardMaterial).color?.getHex() === h) m.material = P; }); });

// ---------------------------------------------------------------- cabeça esculpida
type Calombo = [number, number, number, number, number]; // direção x, y, z, largura (rad) e altura; x diferente de zero espelha
type Cabeca = {c: Vec; r: Vec; n?: number; baixo?: number; topo?: number; b?: Calombo[]};
type Pele = {f: (d: V3) => V3; o: Cabeca; em: (az: number, el: number, fora?: number) => Vec; z: (x: number, y: number) => number};
const pele = (o: Cabeca): Pele => {
  const [rx, ry, rz] = o.r, n = o.n ?? 2; const B = (o.b ?? []).flatMap(([x, y, z, s, h]) => (x ? [1, -1] : [1]).map((l) => ({d: new THREE.Vector3(x * l, y, z).normalize(), s, h})));
  const f = (d: V3) => { const k = n === 2 ? 1 : Math.pow(Math.abs(d.x) ** n + Math.abs(d.y) ** n + Math.abs(d.z) ** n, -1 / n); let h = 0; for (const b of B) { const a = Math.acos(clamp(b.d.dot(d), -1, 1)) / b.s; if (a < 3) h += b.h * Math.exp(-a * a); } const w = 1 + (o.baixo ?? 0) * suave(-d.y * 1.15) + (o.topo ?? 0) * suave(d.y * 1.15); return new THREE.Vector3(o.c[0] + d.x * (rx * k * w + h), o.c[1] + d.y * (ry * k + h), o.c[2] + d.z * (rz * k * (1 + (w - 1) * 0.5) + h)); };
  const dir = (az: number, el: number) => new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
  const em = (az: number, el: number, fora = 0): Vec => { const d = dir(az, el), p = f(d); const q = new THREE.Vector3(d.x / rx, d.y / ry, d.z / rz).normalize(); return [p.x + q.x * fora, p.y + q.y * fora, p.z + q.z * fora]; };
  const z = (x: number, y: number) => { const d = new THREE.Vector3((x - o.c[0]) / rx, (y - o.c[1]) / ry, 0); d.z = Math.sqrt(Math.max(0.02, 1 - d.lengthSq())); d.normalize(); let p = f(d); for (let i = 0; i < 10; i++) { d.x += ((x - p.x) / rx) * 0.8; d.y += ((y - p.y) / ry) * 0.8; d.z = Math.sqrt(Math.max(0.01, 1 - d.x * d.x - d.y * d.y)); d.normalize(); p = f(d); } return p.z; };
  return {f, o, em, z};
};
const veste = (g: THREE.BufferGeometry, s: Pele, fora: number) => {
  const p = g.attributes.position, nn = g.attributes.normal, d = new THREE.Vector3(), t1 = new THREE.Vector3(), t2 = new THREE.Vector3(), e = 0.012;
  for (let i = 0; i < p.count; i++) { d.fromBufferAttribute(p, i).normalize(); t1.set(d.z, 0, -d.x); if (t1.lengthSq() < 1e-6) t1.set(1, 0, 0); t1.normalize(); t2.crossVectors(d, t1); const D = (t: V3) => s.f(d.clone().addScaledVector(t, e).normalize()).sub(s.f(d.clone().addScaledVector(t, -e).normalize())); const N = D(t1).cross(D(t2)).normalize(); if (N.dot(d) < 0) N.negate(); const q = s.f(d).addScaledVector(N, fora); p.setXYZ(i, q.x, q.y, q.z); nn.setXYZ(i, N.x, N.y, N.z); }
  p.needsUpdate = nn.needsUpdate = true; return g;
};
type OpRosto = {ox: number; oy: number; or: number; giro?: number; fundo?: number; alt?: number; tam?: number; boch?: Vec; tinta?: string};
/** cabeça, olhos e boca, todos assentados na mesma superfície */
const rosto = (b: Boneco, s: Pele, P: THREE.Material, o: OpRosto) => {
  const id = b.id; b.cab.add(malha(veste(new THREE.SphereGeometry(1, 48, 32), s, 0), P)); { const [cx, cy, cz] = s.o.c, rx = s.o.r[0] * 1.05, ry = s.o.r[1] * 1.03; let rz = 0; for (const dx of [-0.05, 0, 0.05]) for (const dy of [0.1, 0.14]) { const x = o.ox + dx, y = o.oy + dy; rz = Math.max(rz, (s.z(x, y) - cz) / Math.sqrt(Math.max(0.1, 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2))); } CRANIO[id] = [cx, cy, cz + 0.002, rx, ry, rz]; }
  doisOlhos(b, o.ox, o.oy, s.z(o.ox, o.oy) - (o.fundo ?? 0.028), o.or, P, SOB[id], o.giro ?? 0.28);
  const bo = new Boca(1, [1, 1, 1], [0, 0, 0], o.alt ?? 0.54, o.tam ?? 1, o.tinta); veste(bo.mesh.geometry, s, 0.0022); b.boca = bo; b.cab.add(bo.mesh); enxuga(b); mesmaPele(b, P);
  // a boca também não pode virar um buraco preto na luz da noite
  { const m = bo.mesh.material as THREE.MeshStandardMaterial; m.emissive.set('#ffffff'); m.emissiveMap = bo.tex; m.emissiveIntensity = 0.24; }
};
const vinco = (x: number) => Math.sqrt(Math.sin(x) ** 2 + 0.012) / 1.006;
/** cabelo colado na cabeça: vai de el `de` até el `ate`, com sulcos de pente */
const cabelo = (s: Pele, m: THREE.Material, o: {az?: [number, number]; de: (az: number) => number; ate?: (az: number) => number; esp: number | ((az: number, v: number) => number); sulcos?: number; fundo?: number; torce?: number; nu?: number; nv?: number}) => {
  const [a0, a1] = o.az ?? [0, PI * 2], aberto = !!o.az, k = o.sulcos ?? 26, fu = o.fundo ?? 0.3; const borda = (x: number, w: number) => Math.sqrt(clamp(1 - (1 - clamp(x / w)) ** 2));
  return superf((u, v) => { const az = lerp(a0, a1, u), lo = o.de(az), hi = o.ate ? o.ate(az) : PI / 2; const e = typeof o.esp === 'number' ? o.esp : o.esp(az, v); let k2 = borda(v, 0.16); if (o.ate) k2 *= borda(1 - v, 0.16); if (aberto) k2 *= borda(Math.min(u, 1 - u), 0.05); const g = vinco((az * k) / 2 + v * (o.torce ?? 0) + Math.sin(az * 3) * 0.6); const polo = o.ate ? 1 : clamp((1 - v) / 0.25); return s.em(az, lerp(lo, hi, v), -0.004 + (e + 0.004) * k2 * (1 - fu * polo * (1 - g ** 0.6))); }, o.nu ?? 108, o.nv ?? 16, m, [7, 0.35]);
};
/** camadas de mechas curtas caindo pela nuca, cada uma de um tamanho, para o corte não parecer gorro */
const nuca = (b: Boneco, s: Pele, M: THREE.Material[], a0: number, a1: number, camadas: [number, number, number, number, number][]) => camadas.forEach(([topo, fim, n, g, fora], k) => { for (let i = 0; i < n; i++) { const a = lerp(a0, a1, (i + (k % 2) * 0.5) / (n - 1 + (k % 2))), r = rnd(i * 2.7 + k * 13), r2 = rnd(i * 5.1 + k * 3), m = Math.sin(((a - a0) / (a1 - a0)) * PI), d = (r - 0.5) * 0.24, e1 = lerp(topo - 0.25, fim, m ** 0.6) + (r2 - 0.5) * 0.13; b.cab.add(tira([s.em(a, topo + (r2 - 0.5) * 0.08, 0.004), s.em(a + d * 0.3, lerp(topo, e1, 0.38), fora), s.em(a + d * 0.6, lerp(topo, e1, 0.7), fora * 0.92), s.em(a + d * 1.3, e1, fora * 0.35)], [0.006, g, g * 0.92, 0.004], M[Math.floor(r2 * M.length)], {c: EIXO, n: 11, lados: 7, ach: 0.42, fio: 0.7})); } });
const orelha = (l: number, P: THREE.Material, D: THREE.Material, p: Vec, t = 1) => noLugar(grupo(esf(0.06, P, [0, 0, 0], [0.42, 1, 0.74], [0, 0, 0], 18), tira([[l * 0.012, -0.045, 0.02], [l * 0.016, -0.01, -0.03], [l * 0.018, 0.04, -0.026], [l * 0.018, 0.052, 0.012], [l * 0.012, 0.03, 0.036]], [0.006, 0.012, 0.013, 0.012, 0.006], P, {ach: 1, c: [0, 0, 0], n: 12, lados: 7}), esf(0.032, D, [l * 0.015, -0.002, 0.004], [0.36, 1, 0.7], [0, 0, 0], 12)), p, [0, l * 0.12, l * -0.1], t);
/** traço de delineador e cílios presos na pálpebra de cima (fecham junto com ela) */
const cilios = (b: Boneco, cor: string, sombra?: string, n = 3) => { const M = mat(cor, {rug: 0.5, relevo: 0}); for (const o of b.olhos) { const R = o.r * 1.135; if (sombra) o.ps.material = mat(sombra, {rug: 0.5}); const t = toro(R, o.r * 0.055, M, [0, 0, 0], [PI / 2, 0, 0], PI); const g = grupo(t); for (let i = 0; i < n; i++) { const f = 0.62 + i * 0.36; const d = new THREE.Vector3(Math.sin(f) * o.lado, 0, Math.cos(f)); g.add(tira([[d.x * R * 0.97, 0, d.z * R * 0.97], [d.x * R * 1.2, -o.r * 0.03, d.z * R * 1.2], [d.x * R * 1.42, o.r * 0.12, d.z * R * 1.42]], [o.r * 0.075, o.r * 0.06, o.r * 0.012], M, {ach: 1, c: [0, -1, 0], n: 5, lados: 5})); } const q = funde(g); q.traverse((x) => { x.castShadow = false; }); o.ps.add(q); } };

// ---------------------------------------------------------------- roupa
type Corpo = (a: number, y: number, fora?: number) => Vec; // a = volta do corpo (0 na frente, cresce para +x)
/** molde do corpo: linhas [y, meia largura, frente, costas] ligadas por curva macia */
const molde = (L: [number, number, number, number][], pregas?: (a: number, y: number) => number): Corpo => {
  const v = (y: number, k: number) => { let i = 0; while (i < L.length - 2 && y > L[i + 1][0]) i++; const p = (j: number) => L[clamp(j, 0, L.length - 1)][k], t = clamp((y - L[i][0]) / (L[i + 1][0] - L[i][0])); const [a, b, c, d] = [p(i - 1), p(i), p(i + 1), p(i + 2)]; return b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))); };
  return (a, y, fora = 0) => { const c = Math.cos(a), k = (c + 1) / 2, rz = lerp(v(y, 3), v(y, 2), k * k * (3 - 2 * k)), q = fora + (pregas ? pregas(a, y) : 0); return [Math.sin(a) * (v(y, 1) + q), y, c * (rz + q)]; };
};
/** pano que cobre o molde de y0 a y1; `abre(y)` é o meio ângulo da abertura da frente */
const pano = (c: Corpo, m: THREE.Material, y0: number, y1: number, o: {abre?: (y: number) => number; barra?: (a: number) => number; fora?: number; nu?: number; nv?: number; uv?: [number, number]} = {}) => superf((u, v) => { const yt = lerp(y0, y1, v), ab = o.abre ? o.abre(yt) : 0, a = lerp(ab, PI * 2 - ab, u); const b0 = o.barra ? o.barra(a) : 0; return c(a, lerp(y0 + b0, y1, v), o.fora ?? 0); }, o.nu ?? 72, o.nv ?? 26, m, o.uv ?? [5, 1.6]);
/** só o pedaço de pele que aparece pela gola */
const peito = (P: THREE.Material, lx = 1, prof = 0.86) => superf((u, v) => { const y = lerp(0.36, 0.66, v), r = 0.228 * Math.sqrt(Math.max(0.03, 1 - ((y - 0.33) / 0.335) ** 2)), a = lerp(-1.5, 1.5, u); return [Math.sin(a) * r * lx, y, Math.cos(a) * r * prof]; }, 20, 14, P, [1, 0.6]);
/** peça costurada por cima (bolso, vista de botão, faixa): some nas bordas para não ficar flutuando */
const remendo = (c: Corpo, m: THREE.Material, a0: number, a1: number, y0: number, y1: number, fora = 0.007, nu = 12, nv = 12, bico = 0) => superf((u, v) => { const k = clamp(Math.min(u, 1 - u, v, 1 - v) * 9); return c(lerp(a0, a1, u), lerp(y0 - bico * (1 - Math.abs(u * 2 - 1)), y1, v), lerp(-0.004, fora, Math.sqrt(k))); }, nu, nv, m, [0.8, 0.8]);
const volta = (c: Corpo, y: number | ((a: number) => number), fora: number, r: number, m: THREE.Material, n = 40, ach = 1, a0 = 0, a1 = PI * 2) => { const N = Math.max(16, Math.round(n * 0.7)), tot = a1 - a0 > 6.2; const p = Array.from({length: tot ? N : N + 1}, (_, i) => { const a = lerp(a0, a1, i / N); return c(a, typeof y === 'number' ? y : y(a), fora); }); return tira(p, [r, r], m, {fecha: tot, n, lados: 7, ach}); };
const botao = (c: Corpo, a: number, y: number, m: THREE.Material, r = 0.013, fora = 0.01) => { const p = c(a, y, fora); return esf(r, m, p, [1, 1, 0.45], [0, a, 0], 12); };
/** manga ou perna de calça: acompanha o tubo da armação; perfil [posição 0 a 1, raio] que pode voltar para dentro na bainha */
const manga = (b: Boneco, qual: 'bE' | 'bD' | 'pE' | 'pD', m: THREE.Material, perf: [number, number][], comp = 0.45, prega = 0) => {
  const M = 20, N = perf.length; const g = new THREE.BufferGeometry(), idx: number[] = [], uv: number[] = []; const pos = new THREE.BufferAttribute(new Float32Array(N * (M + 1) * 3), 3), nor = new THREE.BufferAttribute(new Float32Array(N * (M + 1) * 3), 3);
  for (let i = 0; i < N; i++) for (let j = 0; j <= M; j++) { uv.push((j / M) * 1.6, perf[i][0] * 1.4); if (i < N - 1 && j < M) { const q = i * (M + 1) + j; idx.push(q, q + M + 1, q + 1, q + 1, q + M + 1, q + M + 2); } }
  g.setAttribute('position', pos); g.setAttribute('normal', nor); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); const x = malha(g, m); x.frustumCulled = false; (qual[0] === 'b' ? b.corpo : b.tomba).add(x);
  const C = new THREE.Vector3(), C1 = new THREE.Vector3(), E = new THREE.Vector3(), Q = new THREE.Vector3(), T = new THREE.Vector3(), d = new THREE.Vector3(), t = new THREE.Vector3();
  const NP = perf.map((_, i) => { const a = perf[Math.max(0, i - 1)], c = perf[Math.min(N - 1, i + 1)]; const ds = (c[0] - a[0]) * comp, dr = c[1] - a[1], l = Math.hypot(ds, dr) || 1; return [ds / l, -dr / l]; });
  b.vivo.push(() => {
    const s = b[qual].mesh.geometry.attributes.position as THREE.BufferAttribute; const anel = (i: number, o: V3) => { o.set(0, 0, 0); for (let j = 0; j < 12; j++) o.add(t.fromBufferAttribute(s, i * 13 + j)); return o.multiplyScalar(1 / 12); };
    for (let i = 0; i < N; i++) {
      const w = clamp(perf[i][0]) * 14, i0 = Math.min(13, Math.floor(w)); anel(i0, C); anel(i0 + 1, C1); const k0 = i0 * 13; E.fromBufferAttribute(s, k0).sub(C); Q.fromBufferAttribute(s, k0 + 3).sub(C); const E1 = new THREE.Vector3().fromBufferAttribute(s, k0 + 13).sub(C1), Q1 = new THREE.Vector3().fromBufferAttribute(s, k0 + 16).sub(C1); E.lerp(E1, w - i0).normalize(); Q.lerp(Q1, w - i0).normalize(); T.crossVectors(Q, E).normalize(); C.lerp(C1, w - i0); if (perf[i][0] < 0) C.addScaledVector(T, perf[i][0] * comp);
      for (let j = 0; j <= M; j++) { const a = (j / M) * PI * 2, r = perf[i][1] * (1 + prega * Math.sin(a * 5 + i * 0.9)); d.set(0, 0, 0).addScaledVector(E, Math.cos(a)).addScaledVector(Q, Math.sin(a)); const k = i * (M + 1) + j; pos.setXYZ(k, C.x + d.x * r, C.y + d.y * r, C.z + d.z * r); nor.setXYZ(k, d.x * NP[i][0] + T.x * NP[i][1], d.y * NP[i][0] + T.y * NP[i][1], d.z * NP[i][0] + T.z * NP[i][1]); }
    }
    pos.needsUpdate = nor.needsUpdate = true;
  });
  return x;
};
/** parte de cima do short: desce reta e fecha embaixo, para as pernas da peça aparecerem separadas */
const quadril = (m: THREE.Material, r: number, y1: number, y0 = 0.15) => { const c = molde([[y0 - 0.02, r * 0.6, r * 0.55, r * 0.55], [y0 - 0.008, r * 0.9, r * 0.82, r * 0.82], [y0 + 0.02, r * 0.98, r * 0.9, r * 0.88], [y1, r, r * 0.92, r * 0.9]]); return grupo(pano(c, m, y0 - 0.02, y1, {nu: 36, nv: 9, uv: [3, 1]}), tira([[0, y1, r * 0.92], [0, (y1 + y0) / 2, r * 0.915], [0, y0 - 0.015, r * 0.72]], [0.003, 0.0045], m, {n: 6, lados: 5})); };
/** gola de camisa: sobe por dentro, dobra e cai por cima do ombro, com a ponta na frente */
const gola = (c: Corpo, m: THREE.Material, o: {topo: number; pe: number; ponta: number; abre: number; rt?: number; fio?: THREE.Material}) => {
  const rt = o.rt ?? 0.112; const fim = (a: number) => { const d = Math.min(a, PI * 2 - a) - o.abre; return o.pe - o.ponta * Math.exp(-((d / 0.3) ** 2)); };
  const f = (u: number, v: number): Vec => { const a = lerp(o.abre, PI * 2 - o.abre, u), at = lerp(o.abre * 0.9, PI * 2 - o.abre * 0.9, u); const yb = fim(a), P = c(a, yb, 0.013); const top: Vec = [Math.sin(at) * rt, o.topo - 0.012 * Math.max(0, Math.cos(at)), Math.cos(at) * rt * 0.94]; if (v > 0.72) { const k = (v - 0.72) / 0.28; return [top[0] * (1 - 0.1 * k), top[1] - k * k * 0.05, top[2] * (1 - 0.1 * k)]; } const k = v / 0.72, h = Math.sin(k * PI) * 0.013; return [lerp(P[0], top[0], k) + Math.sin(a) * h, lerp(P[1], top[1], k ** 0.85) + h * 0.6, lerp(P[2], top[2], k) + Math.cos(a) * h]; };
  const g = grupo(superf(f, 60, 14, m, [4, 0.6])); const N = 26; const L = Array.from({length: N + 1}, (_, i) => f(i / N, 0)); g.add(tira([f(0, 0.72), f(0, 0.35), ...L, f(1, 0.35), f(1, 0.72)], [0.0065, 0.0065], o.fio ?? m, {n: 70, lados: 6, ach: 1})); return g;
};
/** sola e tiras do calçado, em volta do pé da armação */
const calcado = (b: Boneco, sola: string, faz: (l: number) => THREE.Object3D) => aoNascer(b, () => { for (const [p, l] of [[b.peE, 1], [b.peD, -1]] as [THREE.Group, number][]) { const s = p.children[1] as THREE.Mesh; if (s?.isMesh) { s.material = mat(sola, {rug: 0.8}); s.scale.set(0.95, 1.1, 1.38); } p.add(funde(grupo(faz(l)))); } });
const sobrePe = (a: number, z: number, k: number): Vec => { const s = Math.sqrt(Math.max(0.02, 1 - ((z - 0.045) / 0.1345) ** 2)); return [Math.cos(a) * 0.0903 * s * k, 0.052 + Math.sin(a) * 0.0525 * s * k, z]; };
const faixaPe = (m: THREE.Material, z0: number, z1: number, k = 1.09) => superf((u, v) => { const w = Math.min(1, Math.min(v, 1 - v) * 6); return sobrePe(lerp(PI + 0.35, -0.35, u), lerp(z1, z0, v), lerp(0.99, k, Math.sqrt(w))); }, 22, 8, m, [0.8, 0.4]);
const dedosPe = (l: number, P: THREE.Material) => grupo(...[0, 1, 2, 3, 4].map((i) => esf(0.025 - i * 0.0024, P, [l * (-0.052 + i * 0.027), 0.034, 0.162 - i * i * 0.0052], [0.95, 0.85, 1.15], [0, 0, 0], 12)));

const EIXO: Vec = [0, 0.3, 0];

// ================================================================ ChatGPT: tiozão confiante
SOB.gpt = '#14332a'; IRIS.gpt = '#7a4a1e'; PUNHO.gpt = null; RAIO.gpt = 0.31;
MONTA.gpt = (b) => {
  const P = massaPele('gpt', 0.46), D = mat('#42b487', {rug: 0.46, brilha: '#42b487', brilho: 0.12}), H = mat('#14332a', {rug: 0.62, relevo: 2}), H2 = mat('#8fa79c', {rug: 0.7, relevo: 2.2}), W = mat('#f8f7f2', {rug: 0.9, pano: 0.55, relevo: 0.7}), W2 = mat('#ffffff', {rug: 0.85, pano: 0.4, relevo: 0.6}), V = mat('#1f8a63', {rug: 0.8}), B = mat('#cdbf9f', {rug: 0.9, pano: 0.4, relevo: 0.8}), O = OURO();
  const s = pele({c: EIXO, r: [0.284, 0.282, 0.272], n: 2.25, baixo: 0.11, topo: -0.05, b: [[0.62, -0.38, 0.68, 0.34, 0.02], [0, -0.86, 0.5, 0.34, 0.016], [0.36, 0.42, 0.82, 0.3, 0.01]]});
  rosto(b, s, P, {ox: 0.103, oy: 0.336, or: 0.071, alt: 0.62, tam: 0.98, fundo: 0.026});
  // nariz de batata
  { const z = s.z(0, 0.255); b.cab.add(esf(0.047, D, [0, 0.252, z + 0.012], [1.12, 0.92, 0.95], [0, 0, 0], 22), tira([[0, 0.352, s.z(0, 0.352) - 0.012], [0, 0.315, s.z(0, 0.315) + 0.004], [0, 0.278, z + 0.022]], [0.016, 0.02, 0.028], P, {ach: 1, c: EIXO, n: 9, lados: 10}), esf(0.024, H, [0, 0.207, s.z(0, 0.207) + 0.014], [1, 1, 0.9], [0, 0, 0], 12)); for (const l of [1, -1]) b.cab.add(esf(0.026, D, [l * 0.04, 0.243, z + 0.002], [1, 0.85, 0.9], [0, 0, 0], 14)); }
  for (const l of [1, -1]) b.cab.add(orelha(l, P, D, [l * 0.296, 0.29, -0.012], 1.12));
  // bigodão: duas metades grossas que sobem na ponta e deixam a boca livre
  const zb = (x: number, y: number) => s.z(x, y); for (const l of [1, -1]) { b.cab.add(tira([[l * 0.002, 0.212, zb(0, 0.212) + 0.018], [l * 0.05, 0.208, zb(0.05, 0.208) + 0.02], [l * 0.105, 0.196, zb(0.105, 0.196) + 0.014], [l * 0.158, 0.206, zb(0.158, 0.206) + 0.008], [l * 0.186, 0.238, zb(0.186, 0.238) + 0.008]], [0.02, 0.034, 0.033, 0.02, 0.003], H, {ach: 0.82, c: EIXO, n: 16, lados: 10})); for (const [d, r] of [[0.014, 0.013], [-0.012, 0.012]]) b.cab.add(tira([[l * 0.012, 0.212 + d, zb(0, 0.212) + 0.038], [l * 0.055, 0.207 + d, zb(0.05, 0.208) + 0.041], [l * 0.105, 0.195 + d, zb(0.105, 0.196) + 0.034], [l * 0.15, 0.204 + d * 0.5, zb(0.15, 0.204) + 0.02]], [0.003, r, r, 0.003], H, {ach: 0.8, c: EIXO, n: 12, lados: 7})); }
  // cabelo só dos lados e atrás: mechas penteadas para trás, grisalhas em cima da orelha, e os fios heroicos que atravessam a careca
  b.cab.add(cabelo(s, H, {az: [G(80), G(280)], de: (a) => -0.34 - 0.36 * Math.sin(((a - G(80)) / G(200)) * PI), ate: (a) => 0.32 - 0.1 * Math.sin(((a - G(80)) / G(200)) * PI), esp: 0.018, sulcos: 26, fundo: 0.3, nu: 80, nv: 9}));
  nuca(b, s, [H], G(84), G(276), [[0.02, -0.76, 11, 0.044, 0.026], [0.3, -0.36, 12, 0.044, 0.036]]);
  for (const l of [1, -1]) for (let i = 0; i < 5; i++) { const a = l * G(70 + i * 5), e = 0.12 + i * 0.075; b.cab.add(tira([s.em(a, e - 0.2, 0.008), s.em(a + l * 0.12, e + 0.02, 0.034), s.em(a + l * 0.42, e + 0.06, 0.046), s.em(a + l * 0.72, e - 0.04, 0.042), s.em(a + l * 0.92, e - 0.17, 0.028)], [0.005, 0.024, 0.027, 0.02, 0.003], i % 2 ? H2 : mat('#5f7a6e', {rug: 0.7, relevo: 2.2}), {c: EIXO, n: 13, lados: 8, ach: 0.55, fio: 0.8})); }
  for (let i = 0; i < 5; i++) { const z = 0.1 - i * 0.055, pt = (x: number, fora: number): Vec => { const d = new THREE.Vector3(x, Math.sqrt(1 - x * x) * 0.97, z * 3 * (1 - x * x * 0.7)).normalize(), p = s.f(d); return [p.x + d.x * fora, p.y + d.y * fora, p.z + d.z * fora]; }; b.cab.add(tira([pt(-0.93, 0.012), pt(-0.72, 0.006), pt(-0.35, 0.005), pt(0.05, 0.005), pt(0.38, 0.005), pt(0.6 - i * 0.05, 0.004)], [0.012, 0.0085, 0.0075, 0.0065, 0.005, 0.0015], H, {c: EIXO, n: 24, lados: 6, ach: 0.75})); }
  // polo de piquê: gola com friso, vista de dois botões, bolso, barra reta
  const c = molde([[0.14, 0.222, 0.205, 0.2], [0.2, 0.243, 0.236, 0.214], [0.29, 0.25, 0.25, 0.216], [0.4, 0.238, 0.226, 0.205], [0.5, 0.218, 0.188, 0.178], [0.56, 0.188, 0.156, 0.15], [0.6, 0.142, 0.122, 0.12], [0.64, 0.1, 0.095, 0.095]], (a, y) => 0.0035 * Math.sin(a * 7 + y * 26) * Math.exp(-(((y - 0.26) / 0.07) ** 2)));
  const ab = (y: number) => 0.62 * suave((y - 0.475) / 0.13);
  b.tronco.add(peito(P, 0.98), cil(0.08, 0.1, 0.12, P, [0, 0.62, -0.005]), pano(c, W, 0.208, 0.632, {abre: ab}), volta(c, 0.209, -0.002, 0.0105, W2, 48), gola(c, W2, {topo: 0.663, pe: 0.605, ponta: 0.058, abre: 0.5, rt: 0.118, fio: V}));
  for (const l of [1, -1]) b.tronco.add(tira([0.632, 0.6, 0.56, 0.52, 0.478].map((y) => c(l * ab(y), y, 0.002)), [0.008, 0.008], W2, {n: 14, lados: 7, ach: 1}));
  b.tronco.add(remendo(c, W2, -0.105, 0.105, 0.385, 0.482, 0.007), botao(c, 0, 0.455, V), botao(c, 0, 0.412, V), remendo(c, W2, 0.36, 0.78, 0.36, 0.462, 0.008, 12, 12, 0.012), remendo(c, W, 0.35, 0.79, 0.438, 0.466, 0.0115));
  // corrente de ouro com medalha
  const ch: Vec[] = [[-0.115, 0.62, 0.03], [-0.1, 0.585, 0.115], [-0.05, 0.525, 0.178], [0, 0.498, 0.194], [0.05, 0.525, 0.178], [0.1, 0.585, 0.115], [0.115, 0.62, 0.03]]; b.tronco.add(tira(ch, Array.from({length: 45}, (_, i) => (i % 2 ? 0.0125 : 0.007)), O, {n: 88, lados: 7, ach: 0.9}), cil(0.028, 0.028, 0.009, O, [0, 0.462, 0.212], [PI / 2 - 0.16, 0, 0], 20), toro(0.028, 0.0045, O, [0, 0.462, 0.212], [-0.16, 0, 0]));
  // bermuda de sarja, cinto e o par meia com chinelo
  b.tronco.add(quadril(B, 0.232, 0.225, 0.155));
  const pf: [number, number][] = [[-0.1, 0.09], [0.1, 0.103], [0.4, 0.106], [0.62, 0.108], [0.66, 0.104], [0.65, 0.094], [0.5, 0.075]]; for (const q of ['pE', 'pD'] as const) manga(b, q, B, pf, 0.2);
  const ms: [number, number][] = [[-0.02, 0.066], [0.04, 0.078], [0.14, 0.083], [0.26, 0.083], [0.35, 0.084], [0.37, 0.086], [0.375, 0.079], [0.36, 0.064]]; for (const [q, l] of [['bE', 1], ['bD', -1]] as const) { manga(b, q, W, ms, 0.45, 0.012); manga(b, q, V, [[0.325, 0.082], [0.33, 0.0862], [0.345, 0.0868], [0.35, 0.082]], 0.45); b.tronco.add(esf(0.077, W, [l * 0.205, 0.56, 0], [1, 1, 1], [0, 0, 0], 22)); }
  b.maoE.add(funde(grupo(toro(0.044, 0.011, O, [0, 0.044, 0], [PI / 2, 0, 0]), cil(0.031, 0.031, 0.017, O, [0.048, 0.044, 0.006], [0, 0, PI / 2], 20), cil(0.025, 0.025, 0.004, mat('#12322a', {rug: 0.35}), [0.0575, 0.044, 0.006], [0, 0, PI / 2], 18), caps(0.002, 0.016, W2, [0.0602, 0.049, 0.009], [0.5, 0, 0])))); b.maoE.children[b.maoE.children.length - 1].traverse((x) => { x.castShadow = false; });
  calcado(b, '#1b3a31', () => faixaPe(mat('#1b3a31', {rug: 0.6}), 0.05, 0.145, 1.13));
  b.rBraco = 0.053; b.larguraOmbro = 0.208;
  return {braco: PELE.gpt, perna: '#f4f4ee', mao: PELE.gpt, pe: '#f4f4ee', pele: P, boch: [0.185, 0.175, 0.17]};
};

// ================================================================ Claude: intelectual de praia
SOB.cla = '#5e260d'; IRIS.cla = '#2f6b55'; PUNHO.cla = null; RAIO.cla = 0.32;
MONTA.cla = (b) => {
  const P = massaPele('cla'), D = mat('#e27f45', {rug: 0.55, brilha: '#e27f45', brilho: 0.12}), H = mat('#5e260d', {rug: 0.72, relevo: 2.2}), L = mat('#f3e9d4', {rug: 0.95, pano: 0.6, relevo: 1.1, dupla: true}), L2 = mat('#faf3e4', {rug: 0.95, pano: 0.5, relevo: 0.9}), C = mat('#f1eee6', {rug: 0.92, pano: 0.45, relevo: 1.6}), PA = mat('#f0dfb4', {rug: 0.9, relevo: 3, pano: 0.3}), F = mat('#2b1a18', {rug: 0.75, pano: 0.4}), A = mat('#3a2118', {rug: 0.3, verniz: 0.5}), M = mat('#8a5a32', {rug: 0.6});
  const s = pele({c: EIXO, r: [0.264, 0.292, 0.262], n: 2.12, baixo: -0.02, b: [[0.6, -0.12, 0.75, 0.26, 0.008], [0, -0.8, 0.62, 0.3, 0.02], [0.34, 0.4, 0.84, 0.28, 0.008]]});
  rosto(b, s, P, {ox: 0.1, oy: 0.345, or: 0.069, alt: 0.47, tam: 0.88, fundo: 0.027});
  // nariz comprido e reto
  { const z = s.z(0, 0.268); b.cab.add(tira([[0, 0.352, s.z(0, 0.352) - 0.008], [0, 0.315, s.z(0, 0.315) + 0.014], [0, 0.278, z + 0.034], [0, 0.262, z + 0.022]], [0.016, 0.02, 0.027, 0.012], P, {ach: 1, c: EIXO, n: 12, lados: 10}), esf(0.027, D, [0, 0.274, z + 0.03], [1.02, 0.86, 0.9], [0, 0, 0], 16)); for (const l of [1, -1]) b.cab.add(esf(0.018, D, [l * 0.027, 0.266, z + 0.008], [1, 0.85, 1], [0, 0, 0], 12)); }
  for (const l of [1, -1]) b.cab.add(orelha(l, P, D, [l * 0.268, 0.305, -0.012]));
  // barba curta: desce da costeleta, contorna a boca por baixo e fecha no queixo; bigode fino por cima
  const topoB = (a: number) => { const x = Math.min(a, 2 * PI - a); return lerp(-0.84, -0.06, suave((x - 0.42) / 0.62)); };
  b.cab.add(cabelo(s, H, {az: [G(-88), G(88)], de: () => -1.22, ate: (a) => topoB((a + 2 * PI) % (2 * PI)) + 0.34 * suave((Math.abs(a) - 1.1) / 0.4), esp: (a) => 0.021 + 0.012 * Math.exp(-((a / 0.5) ** 2)), sulcos: 64, fundo: 0.34, nu: 120, nv: 12}));
  for (const l of [1, -1]) b.cab.add(tira([[l * 0.006, 0.236, s.z(0.006, 0.236) + 0.006], [l * 0.045, 0.232, s.z(0.045, 0.232) + 0.007], [l * 0.092, 0.216, s.z(0.092, 0.216) + 0.005], [l * 0.115, 0.2, s.z(0.115, 0.2) + 0.002]], [0.006, 0.0125, 0.01, 0.002], H, {c: EIXO, n: 10, lados: 8, ach: 0.75}));
  // cabelo que sobra embaixo do chapéu
  b.cab.add(cabelo(s, H, {az: [G(80), G(280)], de: (a) => -0.12 - 0.42 * Math.sin(((a - G(80)) / G(200)) * PI) ** 0.7, ate: () => 0.72, esp: 0.024, sulcos: 30, fundo: 0.3, torce: 0.8, nu: 80, nv: 9}));
  nuca(b, s, [H, H, mat('#74340f', {rug: 0.72, relevo: 2.2})], G(82), G(278), [[0.1, -0.86, 11, 0.048, 0.03], [0.45, -0.5, 12, 0.047, 0.042]]);
  // óculos redondos de aro fino
  const zo = s.z(0.1, 0.345) + 0.034; for (const l of [1, -1]) b.cab.add(noLugar(toro(0.09, 0.0085, A), [l * 0.102, 0.343, zo], [0, l * 0.26, 0]), tira([[l * 0.186, 0.352, zo - 0.03], [l * 0.236, 0.355, 0.14], [l * 0.272, 0.35, 0.02], [l * 0.274, 0.325, -0.03]], [0.0065, 0.0065], A, {ach: 1, c: EIXO, n: 12, lados: 6})); b.cab.add(tira([[-0.017, 0.352, zo + 0.025], [0, 0.362, zo + 0.03], [0.017, 0.352, zo + 0.025]], [0.0075, 0.0075], A, {ach: 1, c: EIXO, n: 8, lados: 6}));
  // chapéu panamá: copa com vinco e beliscão, fita e aba que cai na frente
  const copa = superf((u, v) => { const a = u * 2 * PI, k = v < 0.62 ? 1 - 0.1 * (v / 0.62) : 0.9 * Math.sqrt(Math.max(0, 1 - ((v - 0.62) / 0.38) ** 2.2)), y0 = v < 0.62 ? (v / 0.62) * 0.15 : 0.15 + 0.035 * Math.sin(((v - 0.62) / 0.38) * PI / 2); let x = Math.sin(a) * 0.232 * k, z = Math.cos(a) * 0.246 * k; const top = suave(v * 1.5 - 0.35), fr = suave((z + 0.02) / 0.2); x *= 1 - 0.24 * top * fr; const y = y0 - 0.05 * Math.exp(-((x / 0.055) ** 2)) * suave((v - 0.6) / 0.25) * (0.55 + 0.45 * fr) + 0.012 * top * fr; return [x, y, z]; }, 46, 22, PA, [7, 2.5]);
  const aba = superf((u, v) => { const a = (1 - u) * 2 * PI, w = v < 0.46 ? v / 0.46 : v > 0.54 ? (1 - v) / 0.46 : 1, r = 0.215 + 0.19 * w, e = v < 0.46 ? 0.008 : v > 0.54 ? -0.008 : 0.008 * Math.cos(((v - 0.46) / 0.08) * PI); const c = Math.cos(a); const y = -0.004 + w * w * (0.045 * (c < 0 ? c * c : 0) - 0.03 * Math.max(0, c) ** 2 + 0.018 * Math.abs(Math.sin(a)) ** 3) + e; return [Math.sin(a) * (r + (v > 0.46 && v < 0.54 ? 0.008 * Math.sin(((v - 0.46) / 0.08) * PI) : 0)), y, c * r * 1.05]; }, 54, 13, PA, [9, 4]);
  const fita = superf((u, v) => { const a = u * 2 * PI, w = Math.min(1, Math.min(v, 1 - v) * 8), k = 1.0 - 0.036 * v; return [Math.sin(a) * (0.232 * k + 0.007 * w - 0.002), 0.006 + v * 0.055, Math.cos(a) * (0.246 * k + 0.007 * w - 0.002)]; }, 48, 8, F, [6, 0.5]);
  const chap = grupo(copa, aba, fita, caixa(0.014, 0.048, 0.06, F, [0.236, 0.034, 0.0], [0, 0, 0], 0.006)); noLugar(chap, [0, 0.492, -0.02], [-0.17, 0, -0.05]); balanca(b, b.cab, chap, [0, 0.49, -0.02], 0.12, 0.06);
  // camisa de linho aberta no peito, com fralda arredondada
  const c = molde([[0.1, 0.236, 0.222, 0.222], [0.17, 0.238, 0.224, 0.222], [0.26, 0.24, 0.222, 0.215], [0.36, 0.234, 0.212, 0.203], [0.46, 0.216, 0.186, 0.18], [0.54, 0.188, 0.154, 0.152], [0.59, 0.146, 0.12, 0.122], [0.64, 0.098, 0.092, 0.095]], (a, y) => 0.0055 * Math.sin(a * 6 + y * 15 + Math.sin(a * 2)) * clamp((0.5 - y) / 0.2));
  const ab = (y: number) => 0.012 + 0.72 * suave((y - 0.385) / 0.2) + 0.2 * suave((0.215 - y) / 0.07); const barra = (a: number) => 0.05 * Math.abs(Math.sin(a)) ** 4 + 0.012;
  b.tronco.add(peito(P, 0.96), cil(0.074, 0.095, 0.12, P, [0, 0.625, -0.005]));
  // peito marcado de leve
  for (const l of [1, -1]) b.tronco.add(esf(0.07, P, [l * 0.056, 0.478, 0.112], [1, 0.8, 0.62], [0, 0, 0], 20));
  b.tronco.add(pano(c, L, 0.135, 0.628, {abre: ab, barra, nu: 72, nv: 22, uv: [9, 4]}), gola(c, L2, {topo: 0.668, pe: 0.6, ponta: 0.05, abre: 0.62, rt: 0.116}));
  for (const l of [1, -1]) { b.tronco.add(tira(Array.from({length: 14}, (_, i) => { const y = lerp(0.15, 0.6, i / 13); return c(l * ab(y), y, 0.002); }), [0.011, 0.011], L2, {n: 34, lados: 8, ach: 0.55})); }
  b.tronco.add(tira(Array.from({length: 23}, (_, i) => { const a = lerp(ab(0.145), 2 * PI - ab(0.145), i / 22); return c(a, 0.135 + barra(a), 0.0); }), [0.0075, 0.0075], L2, {n: 60, lados: 6, ach: 1}));
  for (const y of [0.225, 0.285, 0.345, 0.4]) b.tronco.add(botao(c, ab(y) + 0.03, y, M, 0.0115, 0.0105));
  // bolso com caderneta e caneta
  b.tronco.add(remendo(c, L2, 0.52, 0.98, 0.35, 0.448, 0.009, 12, 12, 0.01)); { const p = c(0.74, 0.462, 0.006); b.tronco.add(noLugar(grupo(caixa(0.062, 0.06, 0.014, mat('#26443c', {rug: 0.6}), [0, 0, 0], [0, 0, 0], 0.004), caps(0.0055, 0.07, A, [0.043, 0.004, 0.002]), caps(0.0065, 0.012, OURO(), [0.043, 0.036, 0.002])), p, [-0.2, 0.74, 0.03])); }
  // calça de linho com a barra dobrada e alpargata
  b.tronco.add(quadril(C, 0.215, 0.24, 0.15));
  for (const q of ['pE', 'pD'] as const) manga(b, q, C, [[-0.1, 0.09], [0.1, 0.094], [0.4, 0.088], [0.7, 0.083], [0.72, 0.089], [0.86, 0.089], [0.9, 0.087], [0.89, 0.079], [0.7, 0.062]], 0.2, 0.012);
  for (const [q, l] of [['bE', 1], ['bD', -1]] as const) { manga(b, q, L, [[-0.02, 0.06], [0.05, 0.067], [0.16, 0.069], [0.3, 0.066], [0.44, 0.064], [0.5, 0.063], [0.51, 0.071], [0.55, 0.0735], [0.6, 0.0725], [0.63, 0.069], [0.625, 0.061], [0.58, 0.05]], 0.45, 0.022); b.tronco.add(esf(0.0665, L, [l * 0.195, 0.56, 0], [1, 1, 1], [0, 0, 0], 22)); }
  b.maoD.add(funde(grupo(toro(0.045, 0.006, M, [0, 0.05, 0], [PI / 2, 0, 0]), toro(0.045, 0.005, F, [0, 0.063, 0], [PI / 2 + 0.1, 0, 0]))));
  calcado(b, '#c2924f', () => grupo(faixaPe(L2, 0.1, 0.165, 1.05), tira(Array.from({length: 13}, (_, i) => sobrePe(lerp(0.05, PI - 0.05, i / 12), 0.03 + 0.04 * Math.sin((i / 12) * PI), 1.03)), [0.007, 0.007], L2, {c: [0, 0.04, 0.045], n: 20, lados: 6})));
  b.rBraco = 0.047; b.larguraOmbro = 0.197;
  return {braco: PELE.cla, perna: PELE.cla, mao: PELE.cla, pe: '#e9dcc0', pele: P, boch: [0.175, 0.185, 0.165]};
};

// ================================================================ Gemini: a madame
SOB.gem = '#3a1a5e'; IRIS.gem = '#2a8f86'; PUNHO.gem = null; RAIO.gem = 0.31;
MONTA.gem = (b) => {
  const P = massaPele('gem'), D = mat('#9a6bdc', {rug: 0.55, brilha: '#9a6bdc', brilho: 0.12}), H = mat('#3a1a5e', {rug: 0.5, relevo: 1.8, pano: 0.3}), W = mat('#fffdf7', {rug: 0.58, pano: 0.5, relevo: 0.8, dupla: true}), W2 = mat('#ffffff', {rug: 0.55, pano: 0.4, relevo: 0.8}), O = OURO(), PE = mat('#fff3e2', {rug: 0.22, relevo: 0, verniz: 0.5}), B = '#d01a62';
  const s = pele({c: EIXO, r: [0.276, 0.284, 0.266], baixo: -0.13, b: [[0.62, -0.2, 0.75, 0.3, 0.016], [0, -0.88, 0.5, 0.26, 0.018], [0.36, 0.45, 0.82, 0.3, 0.006]]});
  rosto(b, s, P, {ox: 0.101, oy: 0.328, or: 0.071, alt: 0.55, tam: 0.88, tinta: B});
  cilios(b, '#24103c', '#8a52d0', 3);
  { const z = s.z(0, 0.262); b.cab.add(esf(0.021, P, [0, 0.262, z + 0.012], [1, 0.9, 1.15], [0, 0, 0], 16), tira([[0, 0.33, s.z(0, 0.33) - 0.006], [0, 0.295, s.z(0, 0.295) + 0.004], [0, 0.268, z + 0.014]], [0.01, 0.013, 0.015], P, {ach: 1, c: EIXO, n: 8, lados: 8})); for (const l of [1, -1]) b.cab.add(esf(0.0125, D, [l * 0.018, 0.256, z + 0.004], [1, 0.8, 1], [0, 0, 0], 10)); b.cab.add(esf(0.0085, H, [-0.128, 0.205, s.z(-0.128, 0.205)], [1, 1, 0.6], [0, 0, 0], 8)); }
  for (const l of [1, -1]) b.cab.add(orelha(l, P, D, [l * 0.278, 0.29, -0.01], 0.86));
  // cabelo puxado para cima, com os sulcos subindo até o coque
  const linha = (a: number) => { const x = Math.min(a, 2 * PI - a); return x < 1.2 ? lerp(0.76, 0.42, suave(x / 1.2)) : lerp(0.42, -0.42, suave((x - 1.2) / 1.0)); };
  b.cab.add(cabelo(s, H, {de: linha, esp: (a, v) => 0.03 + 0.03 * v, sulcos: 40, fundo: 0.26, torce: 0.5, nu: 124, nv: 11}));
  // coque: duas voltas de massa enroladas, presas por um aro dourado
  const rolo = (R: number, h: number, y: number, tor: number) => superf((u, v) => { const a = u * 2 * PI, e = lerp(-PI / 2, PI / 2, v); const g = vinco(a * 4.5 + e * tor); const r = R * (0.86 + 0.14 * g ** 0.55); return [Math.sin(a) * Math.cos(e) * r, y + Math.sin(e) * h * (0.93 + 0.07 * g), Math.cos(a) * Math.cos(e) * r]; }, 64, 14, H, [5, 0.4]);
  const coque = grupo(rolo(0.172, 0.118, 0.1, 1.5), rolo(0.112, 0.075, 0.222, -1.6), esf(0.03, H, [0.0, 0.296, 0], [1, 0.8, 1], [0, 0, 0], 12), toro(0.142, 0.018, O, [0, 0.008, 0], [PI / 2, 0, 0]));
  // flor branca grande de lado
  const PF = mat('#ffffff', {rug: 0.75, dupla: true, pano: 0.35, relevo: 0.4}), flor = grupo(); for (let i = 0; i < 5; i++) { const pt = superf((u, v) => { const x = (u - 0.5) * 2, w = 0.008 + 0.054 * Math.sin(Math.min(1, v) ** 0.8 * PI * 0.8), dobra = 0.012 * Math.exp(-((x / 0.3) ** 2)) * (1 - v * 0.6); return [x * w, 0.006 + v * 0.1 * (1 - 0.16 * x * x), 0.01 + 0.052 * Math.sin(v * PI * 0.62) - 0.026 * v * v - dobra + 0.01 * x * x * v]; }, 10, 7, PF, [0.3, 0.3]); flor.add(noLugar(pt, [0, 0, (i % 2) * 0.004], [0, 0.18, (i / 5) * PI * 2])); } flor.add(tira([[0, 0, 0.012], [0.002, 0.004, 0.05], [0.006, 0.012, 0.078]], [0.013, 0.007, 0.011], mat('#f2b632', {rug: 0.6}), {ach: 1, c: [1, 0, 0], n: 8, lados: 7}), esf(0.017, mat('#d85a9a', {rug: 0.7}), [0, 0, 0.018], [1, 1, 0.6], [0, 0, 0], 10));
  coque.add(noLugar(flor, [0.138, 0.035, 0.112], [-0.12, 0.72, 0.25], 1.0)); noLugar(coque, [0, 0.578, -0.045], [-0.2, 0, 0.0]); balanca(b, b.cab, coque, [0, 0.56, -0.03], 0.22, 0.12);
  // mechas soltas nas têmporas
  for (const l of [1, -1]) b.cab.add(tira([s.em(l * 0.98, 0.56, 0.018), s.em(l * 1.18, 0.3, 0.03), s.em(l * 1.2, 0.02, 0.02), s.em(l * 1.12, -0.18, 0.024), s.em(l * 1.2, -0.34, 0.036), s.em(l * 1.3, -0.3, 0.05)], [0.02, 0.022, 0.017, 0.014, 0.01, 0.003], H, {c: EIXO, n: 22, lados: 8, ach: 0.7}));
  // brincos grandes que balançam
  for (const l of [1, -1]) { const br = grupo(esf(0.017, O, [0, 0, 0.006], [1, 1, 1], [0, 0, 0], 12), toro(0.041, 0.0085, O, [0, -0.058, 0.004]), esf(0.02, PE, [0, -0.058, 0.004], [1, 1, 1], [0, 0, 0], 12), esf(0.014, O, [0, -0.115, 0.004], [1, 1.5, 1], [0, 0, 0], 10)); noLugar(br, [l * 0.3, 0.228, 0.012], [0, l * 0.5, 0]); balanca(b, b.cab, br, [l * 0.3, 0.228, 0.012], 1.4, 0.2); }
  // vestido: corpete, cinto dourado, saia longa com pregas e babado atravessado de um ombro só
  const c = molde([[0.24, 0.212, 0.195, 0.19], [0.32, 0.196, 0.182, 0.176], [0.38, 0.192, 0.18, 0.172], [0.46, 0.2, 0.192, 0.172], [0.52, 0.192, 0.176, 0.158], [0.57, 0.168, 0.132, 0.136], [0.61, 0.112, 0.1, 0.105], [0.64, 0.082, 0.08, 0.084], [0.7, 0.078, 0.076, 0.08]]);
  b.tronco.add(pano(c, P, 0.3, 0.7, {nu: 44, nv: 24, uv: [2, 1]}));
  const decote = (a: number) => 0.535 + 0.035 * Math.sin(a) - 0.02 * Math.max(0, Math.cos(a)); const corp = superf((u, v) => { const a = u * 2 * PI; const y = lerp(0.3, decote(a), v); return c(a, y, 0.0095 * (v > 0.96 ? Math.sqrt(Math.max(0, 1 - ((v - 0.96) / 0.04) ** 2)) : 1) + 0.0025 * Math.sin(a * 5 + y * 40)); }, 64, 20, W2, [4, 1]); b.tronco.add(corp);
  const bab = (y: (a: number) => number, larg: number, sai: number, ond: number) => superf((u, v) => { const a = u * 2 * PI, y0 = y(a); const o = Math.sin(a * ond) * v; return c(a, y0 - v * larg * (1 - 0.12 * Math.abs(o)), 0.012 + sai * v ** 0.8 + 0.014 * o); }, 110, 6, W, [6, 0.5]);
  b.tronco.add(bab((a) => decote(a) + 0.012, 0.105, 0.036, 11), volta(c, (a) => decote(a) + 0.01, 0.011, 0.0095, W2, 56));
  // alça com babado em pé no ombro esquerdo
  const alca = superf((u, v) => { const k = lerp(-0.18, 1.18, u) * PI, o = Math.sin(u * 34) * v; return [0.145 + v * 0.085 + 0.004 * o, 0.548 + Math.sin(k) * 0.068 + v * 0.052 * Math.max(0, Math.sin(k)) + 0.012 * o, Math.cos(k) * (0.135 + 0.012 * v)]; }, 80, 8, W, [4, 0.5]); b.tronco.add(alca);
  const saia = superf((u, v) => { const a = u * 2 * PI, y = lerp(0.045, 0.385, v), k = 1 - v; const pr = Math.sin(a * 11 + Math.sin(a * 3) * 0.7) * 0.0125 * k ** 0.8; const r = 0.186 + 0.094 * k ** 0.75 + pr; return [Math.sin(a) * r, y, Math.cos(a) * r * 0.955]; }, 110, 9, W, [6, 1.2]); const barra = tira(Array.from({length: 64}, (_, i) => { const a = (i / 64) * 2 * PI, r = 0.28 + Math.sin(a * 11 + Math.sin(a * 3) * 0.7) * 0.0125; return [Math.sin(a) * r, 0.046, Math.cos(a) * r * 0.955] as Vec; }), [0.0075, 0.0075], W2, {fecha: true, n: 128, lados: 5, ach: 1}); const camada = superf((u, v) => { const a = u * 2 * PI, k = 1 - v, o = Math.sin(a * 12) * k; const r = 0.236 + 0.052 * k ** 0.8 + 0.011 * o + 0.006 * Math.sin(v * PI); return [Math.sin(a) * r, lerp(0.135, 0.243, v) + 0.006 * o, Math.cos(a) * r * 0.955]; }, 110, 6, W, [6, 0.5]); const gs = funde(grupo(saia, barra, camada)); const sg = grupo(gs); sg.position.set(0, 0.385, 0); gs.position.set(0, -0.385, 0); b.tronco.add(b.mole(sg, 0.55, 0)); b.vivo.push((_t, p) => { const k = clamp(p.senta ?? 0); sg.scale.set(1, 1 - 0.45 * k, 1 + 0.35 * k); sg.rotation.x += Math.sin(p.passo * 2) * 0.03 * p.anda; });
  b.tronco.add(volta(c, 0.383, 0.012, 0.016, O, 44, 0.6)); { const f = c(0.0, 0.383, 0.024); b.tronco.add(toro(0.021, 0.0075, O, f, [0, 0, 0])); }
  // colar de contas em duas voltas, acima do decote
  for (const [n, y, r] of [[17, 0.572, 0.0185], [13, 0.612, 0.0135]] as [number, number, number][]) for (let i = 0; i < n; i++) { const k = (i / (n - 1)) * 2 - 1, a = k * 2.1, h = lerp(y, 0.634, Math.abs(k) ** 1.8); const q = c(a, h, r * 0.75); b.tronco.add(esf(r * (1.1 - 0.35 * Math.abs(k)), i % 4 === 0 ? O : PE, q, [1, 1, 1], [0, 0, 0], 11)); }
  for (const l of [1, -1]) b.tronco.add(esf(0.056, P, [l * 0.172, 0.553, 0], [1.1, 0.95, 0.95], [0, 0, 0], 20));
  b.maoE.add(funde(grupo(toro(0.041, 0.0085, O, [0, 0.036, 0], [PI / 2, 0, 0]), toro(0.041, 0.0085, PE, [0, 0.052, 0], [PI / 2 + 0.08, 0, 0])))); b.maoD.add(funde(grupo(toro(0.04, 0.0165, O, [0, 0.042, 0], [PI / 2, 0, 0])))); 
  const U = mat(B, {rug: 0.3, verniz: 0.5}); void U;
  calcado(b, '#c9932b', (l) => grupo(dedosPe(l, P), faixaPe(O, 0.118, 0.142, 1.07), faixaPe(O, 0.06, 0.084, 1.06)));
  b.rBraco = 0.042; b.larguraOmbro = 0.185; b.ombroY = 0.55;
  return {braco: PELE.gem, perna: PELE.gem, mao: PELE.gem, pe: PELE.gem, pele: P, boch: [0.18, 0.18, 0.17]};
};

// ================================================================ DeepSeek: surfista cansado
SOB.dee = '#7a5f38'; IRIS.dee = '#c98a2a'; PUNHO.dee = null; RAIO.dee = 0.335;
MONTA.dee = (b) => {
  const P = massaPele('dee'), D = mat('#4f87dc', {rug: 0.55, brilha: '#4f87dc', brilho: 0.12}), OL = mat('#5c8ee0', {rug: 0.6, brilha: '#5c8ee0', brilho: 0.12}), H = mat('#8f7449', {rug: 0.72, relevo: 2}), H1 = mat('#f4e6c0', {rug: 0.68, relevo: 2}), H2 = mat('#dcc695', {rug: 0.7, relevo: 2}), W = mat('#f4f7fa', {rug: 0.92, pano: 0.5, relevo: 0.8, dupla: true}), W2 = mat('#ffffff', {rug: 0.85, pano: 0.4}), N = mat('#2f5fb8', {rug: 0.85, pano: 0.3}), CO = mat('#7a4c2a', {rug: 0.7}), CR = mat('#fff4e0', {rug: 0.35, relevo: 0.6});
  const s = pele({c: EIXO, r: [0.268, 0.29, 0.264], n: 2.2, baixo: 0.03, b: [[0, -0.84, 0.55, 0.3, 0.022], [0.55, -0.5, 0.66, 0.24, 0.012], [0.36, 0.42, 0.84, 0.3, 0.012], [0.62, -0.1, 0.74, 0.22, 0.007]]});
  rosto(b, s, P, {ox: 0.1, oy: 0.336, or: 0.07, alt: 0.56, tam: 0.92, fundo: 0.028});
  for (const o of b.olhos) o.pi.material = OL; // olheira de quem dormiu na praia
  for (const l of [1, -1]) b.cab.add(tira([[l * 0.05, 0.262, s.z(0.05, 0.262)], [l * 0.098, 0.246, s.z(0.098, 0.246) + 0.001], [l * 0.146, 0.262, s.z(0.146, 0.262)]], [0.002, 0.0075, 0.002], OL, {c: EIXO, n: 10, lados: 6, ach: 0.8}));
  // nariz largo com a faixa de protetor solar
  { const z = s.z(0, 0.26); b.cab.add(tira([[0, 0.352, s.z(0, 0.352) - 0.008], [0, 0.318, s.z(0, 0.318) + 0.014], [0, 0.285, s.z(0, 0.285) + 0.028], [0, 0.262, z + 0.026]], [0.015, 0.02, 0.024, 0.024], P, {ach: 1, c: EIXO, n: 10, lados: 10}), esf(0.034, P, [0, 0.254, z + 0.018], [1.12, 0.84, 0.95], [0, 0, 0], 18)); for (const l of [1, -1]) b.cab.add(esf(0.02, P, [l * 0.033, 0.246, z + 0.004], [1, 0.85, 1], [0, 0, 0], 12));
    const Z = mat('#ffffff', {rug: 0.42, relevo: 0.5, brilha: '#ffffff', brilho: 0.14}), cr = (x: number, y: number, h: number): Vec => [x, y, s.z(x, y) + h]; b.cab.add(tira([cr(-0.062, 0.282, 0.0), cr(-0.044, 0.286, 0.007), cr(-0.028, 0.291, 0.02), cr(-0.015, 0.296, 0.045), cr(0, 0.298, 0.052), cr(0.015, 0.296, 0.045), cr(0.028, 0.29, 0.02), cr(0.046, 0.285, 0.007), cr(0.066, 0.284, 0.0)], [0.009, 0.021, 0.024, 0.026, 0.0265, 0.026, 0.024, 0.02, 0.009], Z, {c: EIXO, n: 34, lados: 9, ach: 0.36})); }
  for (const l of [1, -1]) b.cab.add(orelha(l, P, D, [l * 0.272, 0.3, -0.004], 1));
  // cabelo comprido: raiz escura, mechas queimadas de sol, risca torta e topete caindo
  b.cab.add(cabelo(s, H, {de: (a) => { const x = Math.min(a, 2 * PI - a); return x < 1.15 ? lerp(0.86, 0.5, (x / 1.15) ** 2) : lerp(0.5, -0.5, suave((x - 1.15) / 0.5)); }, esp: 0.03, sulcos: 40, fundo: 0.3, nu: 120, nv: 14}));
  for (let k = 0; k < 2; k++) { const n = k ? 12 : 14; for (let i = 0; i < n; i++) { const a = lerp(G(k ? 92 : 80), G(k ? 268 : 280), i / (n - 1)), r = rnd(i * 3.1 + k * 17), r2 = rnd(i * 7.7 + k * 5), tras = (1 - Math.cos(a)) / 2, on = (i % 2 ? 1 : -1) * (0.05 + r * 0.07); const fim = lerp(0.02, -0.115, tras ** 1.5) + (r2 - 0.5) * 0.09 + k * 0.05, R = 0.308 + k * 0.024, g = 0.037 + r2 * 0.012; const P2 = (da: number, y: number, f: number): Vec => [Math.sin(a + da) * R * f, y, Math.cos(a + da) * R * f * 0.95];
    b.cab.add(tira([s.em(a * 0.94 + 0.19, 1.15, 0.03), s.em(a, 0.66, 0.045 + k * 0.016), s.em(a + on * 0.6, 0.12, 0.036 + k * 0.018), P2(-on * 0.7, lerp(0.21, fim, 0.42), 1.0), P2(on, lerp(0.21, fim, 0.76), 0.9 + r * 0.05), P2(on * 0.2, fim, 1.02 + r2 * 0.12)], [0.012, g, g * 1.05, g, g * 0.72, 0.003], [H1, H2, H1, H2, H1][Math.floor(rnd(i * 5 + k) * 5)], {c: EIXO, n: 16, lados: 8, ach: 0.5, fio: 0.8})); } }
  // franja jogada: sai da risca e abre para os dois lados do rosto
  for (const [l, n] of [[1, 5], [-1, 3]] as [number, number][]) for (let i = 0; i < n; i++) { const k = i / (n - 1), a1 = l * lerp(0.42, 1.12, k); b.cab.add(tira([s.em(-0.32 + l * 0.06, lerp(0.98, 1.36, k), 0.03), s.em(lerp(-0.32, a1, 0.45), lerp(0.98, 1.06, k), 0.072 - k * 0.012), s.em(a1, lerp(0.7, 0.62, k), 0.056), s.em(a1 + l * 0.26, lerp(0.5, 0.24, k), 0.036), s.em(a1 + l * lerp(0.42, 0.22, k), lerp(0.42, -0.06, k), 0.04)], [0.014, 0.034, 0.036, 0.024, 0.003], i % 2 ? H2 : H1, {c: EIXO, n: 16, lados: 9, ach: 0.6})); }
  for (let i = 0; i < 5; i++) { const a = -0.9 + i * 0.75; b.cab.add(tira([s.em(a, 1.3, 0.02), s.em(a + 0.1, 1.12, 0.066), s.em(a + 0.25, 0.9, 0.082 + rnd(i) * 0.02)], [0.02, 0.022, 0.003], i % 2 ? H1 : H2, {c: EIXO, n: 9, lados: 7, ach: 0.6})); }
  // corpo magro e regata cavada
  const pc = molde([[0.24, 0.206, 0.19, 0.185], [0.34, 0.206, 0.186, 0.178], [0.44, 0.21, 0.186, 0.172], [0.51, 0.206, 0.176, 0.164], [0.56, 0.182, 0.146, 0.142], [0.6, 0.128, 0.108, 0.114], [0.64, 0.088, 0.084, 0.088], [0.7, 0.08, 0.078, 0.082]]);
  b.tronco.add(pano(pc, P, 0.26, 0.7, {nu: 48, nv: 26, uv: [2, 1]})); for (const l of [1, -1]) b.tronco.add(esf(0.063, P, [l * 0.182, 0.553, 0], [1.1, 0.95, 0.95], [0, 0, 0], 20 ));
  const cr = molde([[0.17, 0.236, 0.215, 0.208], [0.24, 0.232, 0.212, 0.204], [0.34, 0.224, 0.203, 0.194], [0.44, 0.222, 0.199, 0.184], [0.51, 0.216, 0.187, 0.175], [0.56, 0.19, 0.156, 0.152], [0.6, 0.136, 0.118, 0.124], [0.64, 0.096, 0.094, 0.098]], (a, y) => 0.006 * Math.sin(a * 5 + y * 18 + Math.sin(a * 3)) * clamp((0.46 - y) / 0.2));
  // altura da borda de cima da regata: decote na frente, cava embaixo do braço, alça no meio
  const borda = (a: number) => { const x = Math.min(a, 2 * PI - a), fr = x < PI / 2; const al = fr ? 0.66 : PI - 0.6, dec = fr ? 0.495 : 0.545, d = x - al; const w = 0.17; const alto = 0.612; if (Math.abs(d) < w) return alto; const cent = fr ? d < 0 : d > 0; const q = clamp((Math.abs(d) - w) / (cent ? 0.42 : 0.5)); return cent ? lerp(alto, dec, Math.sqrt(1 - (1 - q) ** 2)) : lerp(alto, 0.452, Math.sqrt(1 - (1 - q) ** 2)); };
  b.tronco.add(superf((u, v) => { const a = u * 2 * PI, t = borda(a), y = lerp(0.2, t, v); return cr(a, y, 0); }, 112, 14, W, [6, 1.6]), volta(cr, 0.201, -0.002, 0.0095, W, 48), tira(Array.from({length: 96}, (_, i) => { const a = (i / 96) * 2 * PI; return cr(a, borda(a), 0.001); }), [0.0085, 0.0085], N, {fecha: true, n: 112, lados: 6, ach: 1}));
  for (const l of [1, -1]) b.tronco.add(tira([cr(l * 0.66, 0.605, 0.0), [l * 0.108, 0.634, 0.035], [l * 0.104, 0.63, -0.04], cr(l * (PI - 0.6), 0.605, 0.0)], [0.026, 0.024, 0.024, 0.026], W, {c: [0, 0.5, 0], n: 14, lados: 8, ach: 0.36}));
  // onda bordada no peito
  for (const [dy, m] of [[0, N], [-0.028, D]] as [number, THREE.Material][]) b.tronco.add(tira(Array.from({length: 25}, (_, i) => { const a = lerp(-0.62, 0.62, i / 24); return cr(a, 0.385 + dy + Math.sin(a * 15) * 0.011, 0.004); }), [0.002, 0.007, 0.007, 0.007, 0.002], m, {n: 64, lados: 6, ach: 0.7}));
  // colar de conchas
  for (let i = 0; i < 27; i++) { const k = (i / 26) * 2 - 1, a = k * 2.2, y = lerp(0.574, 0.634, Math.abs(k) ** 1.7), q = pc(a, y, 0.009); if (i !== 13) b.tronco.add(esf(0.0165, i % 6 === 0 ? CO : CR, q, [0.72, 1, 0.8], [0, a, k * 0.9], 8)); } { const q = pc(0, 0.553, 0.016); b.tronco.add(noLugar(superf((u, v) => { const a = lerp(-1.05, 1.05, u), r = 0.036 * v, k = 1 + 0.1 * Math.abs(Math.sin(a * 7)); return [Math.sin(a) * r * k, 0.018 - Math.cos(a) * r * k, 0.012 * Math.sin(v * PI * 0.9) * (0.8 + 0.2 * Math.abs(Math.cos(a * 7)))]; }, 28, 8, mat('#ffe3cf', {rug: 0.35, relevo: 0.6, dupla: true}), [0.5, 0.5]), q, [-0.35, 0, 0])); }
  // bermuda de surfe branca com faixa lateral e cordão
  b.tronco.add(quadril(W2, 0.222, 0.215, 0.15));
  for (const [q, l] of [['pE', 1], ['pD', -1]] as const) { const pf: [number, number][] = [[-0.1, 0.092], [0.1, 0.1], [0.4, 0.103], [0.64, 0.106], [0.68, 0.103], [0.67, 0.094], [0.5, 0.075]]; manga(b, q, W2, pf, 0.2, 0.014); manga(b, q, N, [[0.5, 0.104], [0.51, 0.1078], [0.59, 0.109], [0.6, 0.104]], 0.2, 0.014); void l; }
  for (const l of [1, -1]) b.tronco.add(tira([[l * 0.004, 0.198, 0.21], [l * 0.02, 0.17, 0.216], [l * 0.018, 0.135, 0.205]], [0.005, 0.005], N, {n: 8, lados: 6, ach: 1}));
  b.maoD.add(funde(grupo(toro(0.043, 0.0065, CO, [0, 0.052, 0], [PI / 2, 0, 0]), toro(0.043, 0.006, N, [0, 0.066, 0], [PI / 2 + 0.12, 0, 0])))); b.maoE.add(funde(grupo(toro(0.043, 0.0065, CO, [0, 0.054, 0], [PI / 2 - 0.08, 0, 0]))));
  calcado(b, '#2f5fb8', (l) => grupo(dedosPe(l, P), tira([sobrePe(0.25, 0.06, 1.06), sobrePe(0.9, 0.105, 1.1), [0, 0.066, 0.146], sobrePe(PI - 0.9, 0.105, 1.1), sobrePe(PI - 0.25, 0.06, 1.06)], [0.009, 0.0105, 0.009, 0.0105, 0.009], W2, {c: [0, 0, 0.045], n: 20, lados: 7})));
  b.rBraco = 0.046; b.larguraOmbro = 0.198; b.ombroY = 0.55;
  return {braco: PELE.dee, perna: PELE.dee, mao: PELE.dee, pe: PELE.dee, pele: P, boch: [0.175, 0.185, 0.165]};
};

// ================================================================ Qwen: a jovem elétrica
SOB.qwe = '#3a2016'; IRIS.qwe = '#7a3f9a'; PUNHO.qwe = null; RAIO.qwe = 0.32;
MONTA.qwe = (b) => {
  const P = massaPele('qwe'), D = mat('#e3b03c', {rug: 0.55, brilha: '#e3b03c', brilho: 0.12}), H = mat('#3a2016', {rug: 0.55, relevo: 1.8, pano: 0.3}), W = mat('#fff9f0', {rug: 0.9, pano: 0.6, relevo: 0.7, dupla: true}), W2 = mat('#ffffff', {rug: 0.85, pano: 0.45, relevo: 0.6}), J = mat('#eef1f5', {rug: 0.9, relevo: 0.7, pano: 0.4, dupla: true}), O = OURO(), RO = mat('#ff5a7d', {rug: 0.6}), VE = mat('#25a78b', {rug: 0.6}), B = '#a3324a';
  const s = pele({c: EIXO, r: [0.272, 0.284, 0.266], n: 2.06, baixo: -0.07, b: [[0.66, -0.22, 0.7, 0.24, 0.014], [0, -0.88, 0.5, 0.24, 0.018], [0.36, 0.45, 0.82, 0.3, 0.006]]});
  rosto(b, s, P, {ox: 0.101, oy: 0.33, or: 0.07, alt: 0.56, tam: 0.92, tinta: '#9c2340'});
  cilios(b, '#2a1410', '#f0a848', 3);
  { const z = s.z(0, 0.262); b.cab.add(tira([[0, 0.335, s.z(0, 0.335) - 0.006], [0, 0.3, s.z(0, 0.3) + 0.005], [0, 0.272, z + 0.018]], [0.011, 0.014, 0.019], P, {ach: 1, c: EIXO, n: 8, lados: 8}), esf(0.0235, P, [0, 0.264, z + 0.014], [1.08, 0.86, 1], [0, 0, 0], 16), esf(0.0062, O, [0.026, 0.262, z + 0.018], [1, 1, 1], [0, 0, 0], 7)); for (const l of [1, -1]) b.cab.add(esf(0.0145, P, [l * 0.022, 0.257, z + 0.004], [1, 0.85, 1], [0, 0, 0], 10)); }
  for (const l of [1, -1]) b.cab.add(orelha(l, P, D, [l * 0.283, 0.29, -0.008], 0.88));
  // cabelo repartido no meio, puxado para os dois coques
  b.cab.add(cabelo(s, H, {de: (a) => { const x = Math.min(a, 2 * PI - a); return x < 1.2 ? 0.8 - 0.3 * (x / 1.2) ** 2 : lerp(0.5, -0.5, suave((x - 1.2) / 0.9)); }, esp: (a) => 0.03 - 0.016 * Math.exp(-(((Math.abs(Math.sin(a))) / 0.07) ** 2)), sulcos: 36, fundo: 0.24, torce: 1.4, nu: 116, nv: 10}));
  // franja jogada de lado, com a testa livre para a sobrancelha atuar
  for (const [l, n] of [[1, 6], [-1, 3]] as [number, number][]) for (let i = 0; i < n; i++) { const k = i / (n - 1), a1 = l * lerp(l > 0 ? 0.3 : 0.62, 1.02, k), r = rnd(i * 2.3 + l); b.cab.add(tira([s.em(-0.4 + l * 0.05, lerp(0.92, 1.3, k), 0.026), s.em(lerp(-0.4, a1, 0.45), lerp(0.93, 1.02, k), 0.058 - k * 0.01), s.em(a1, lerp(0.76, 0.66, k), 0.044), s.em(a1 + l * 0.2, lerp(0.63, 0.42, k), 0.028), s.em(a1 + l * lerp(0.36, 0.2, k), lerp(0.56, 0.18, k) - r * 0.05, 0.026)], [0.012, 0.03, 0.031, 0.02, 0.003], H, {c: EIXO, n: 14, lados: 8, ach: 0.55})); }
  for (const l of [1, -1]) b.cab.add(tira([s.em(l * 0.92, 0.66, 0.026), s.em(l * 1.1, 0.4, 0.03), s.em(l * 1.13, 0.08, 0.018), s.em(l * 1.06, -0.2, 0.014), s.em(l * 1.0, -0.36, 0.02)], [0.018, 0.026, 0.021, 0.015, 0.003], H, {c: EIXO, n: 16, lados: 8, ach: 0.6}));
  // os coques altos: caracol de massa com elástico colorido
  for (const l of [1, -1]) {
    const cq = superf((u, v) => { const a = u * 2 * PI, e = lerp(-PI / 2, PI / 2, v), g = vinco(a * 1.5 + e * 3.4); const r = 0.112 * (0.8 + 0.2 * g ** 0.5); return [Math.sin(a) * Math.cos(e) * r, 0.094 + Math.sin(e) * r * 0.94, Math.cos(a) * Math.cos(e) * r]; }, 36, 20, H, [2, 1.2]);
    const g = grupo(cq, toro(0.06, 0.019, l > 0 ? RO : VE, [0, 0.004, 0], [PI / 2, 0, 0])); for (let i = 0; i < 3; i++) { const a = i * 2.2 + l; g.add(tira([[Math.sin(a) * 0.05, 0.02, Math.cos(a) * 0.05], [Math.sin(a) * 0.11, 0.028, Math.cos(a) * 0.11], [Math.sin(a) * 0.15, 0.065 + i * 0.01, Math.cos(a) * 0.15]], [0.012, 0.012, 0.002], H, {c: [0, 0.09, 0], n: 8, lados: 6})); }
    noLugar(g, [l * 0.185, 0.522, -0.015], [-0.08, 0, -l * 0.52]); balanca(b, b.cab, g, [l * 0.185, 0.522, -0.015], 0.5, 0.25);
  }
  for (const l of [1, -1]) { const br = toro(0.058, 0.0085, O, [0, -0.062, 0]); noLugar(br, [l * 0.298, 0.24 - 0.062, 0.012], [0, l * 0.9, 0]); balanca(b, b.cab, br, [l * 0.298, 0.236, 0.012], 1.5, 0.2); }
  // ombros de fora e blusa ciganinha
  const pc = molde([[0.24, 0.206, 0.19, 0.185], [0.34, 0.2, 0.184, 0.174], [0.44, 0.2, 0.186, 0.168], [0.51, 0.194, 0.172, 0.158], [0.56, 0.17, 0.134, 0.136], [0.6, 0.114, 0.1, 0.106], [0.64, 0.082, 0.08, 0.084], [0.7, 0.077, 0.075, 0.08]]);
  b.tronco.add(pano(pc, P, 0.26, 0.7, {nu: 48, nv: 26, uv: [2, 1]})); for (const l of [1, -1]) b.tronco.add(esf(0.058, P, [l * 0.175, 0.55, 0], [1.1, 0.95, 0.95], [0, 0, 0], 20));
  const bl = molde([[0.235, 0.218, 0.204, 0.196], [0.265, 0.234, 0.218, 0.21], [0.32, 0.228, 0.212, 0.202], [0.42, 0.222, 0.206, 0.188], [0.5, 0.212, 0.19, 0.175], [0.54, 0.2, 0.168, 0.16]], (a, y) => 0.005 * Math.sin(a * 16) * (1 - clamp((y - 0.24) / 0.1) * 0.8) + 0.003 * Math.sin(a * 6 + y * 22));
  b.tronco.add(pano(bl, W, 0.24, 0.515, {nu: 100, nv: 12, uv: [6, 1.4]}), volta(bl, 0.243, 0.002, 0.0125, W2, 60));
  // babado largo que cobre o começo dos braços, com pompom na ponta
  const elast = (a: number): Vec => [Math.sin(a) * 0.226, 0.535 - 0.028 * Math.cos(a) ** 2, Math.cos(a) * (Math.cos(a) > 0 ? 0.176 : 0.162)]; const bab = (u: number, v: number): Vec => { const a = u * 2 * PI, e = elast(a), o = Math.sin(a * 11) * v ** 1.3, k = 1 + 0.24 * v ** 0.7 + 0.062 * o + 0.07 * Math.sin(v * PI); return [e[0] * k, e[1] - 0.128 * v + 0.018 * Math.sin(v * PI) + 0.007 * o, e[2] * (k + 0.14 * v)]; };
  b.tronco.add(superf((u, v) => bab(1 - u, v), 110, 7, W, [7, 0.7]), tira(Array.from({length: 40}, (_, i) => elast((i / 40) * 2 * PI)), [0.0125, 0.0125], W2, {fecha: true, n: 80, lados: 7, ach: 0.9})); for (let i = 0; i < 26; i++) { const q = bab((i + 0.25) / 26, 1); b.tronco.add(esf(0.0125, [RO, VE, O][i % 3] === O ? mat('#f7b52c', {rug: 0.7}) : [RO, VE][i % 3], [q[0], q[1] - 0.007, q[2]], [1, 1, 1], [0, 0, 0], 8)); }
  for (const [q] of [['bE'], ['bD']] as const) manga(b, q, W2, [[0.02, 0.05], [0.04, 0.066], [0.12, 0.074], [0.2, 0.072], [0.23, 0.06], [0.235, 0.05]], 0.45, 0.03);
  // gargantilha e pingente
  b.tronco.add(volta(pc, (a) => 0.622 - 0.004 * Math.cos(a), 0.003, 0.0075, RO, 36), tira(Array.from({length: 15}, (_, i) => { const k = (i / 14) * 2 - 1; return pc(k * 1.7, lerp(0.535, 0.62, Math.abs(k) ** 1.7), 0.004); }), Array.from({length: 41}, (_, i) => (i % 2 ? 0.0052 : 0.0035)), O, {n: 80, lados: 5, ach: 1})); { const q = pc(0, 0.522, 0.008); b.tronco.add(noLugar(malha(new THREE.OctahedronGeometry(0.02, 0), O), q, [0, 0, 0], [0.7, 1.2, 0.5])); }
  // short jeans branco desfiado, tênis
  b.tronco.add(quadril(W2, 0.205, 0.262, 0.165)); { const sk = superf((u, v) => { const a = u * 2 * PI, k = 1 - v, p = (((a * 20) / (2 * PI)) % 1 + 1) % 1, w = p < 0.78 ? p / 0.78 : (1 - p) / 0.22; const r = 0.214 + 0.04 * k ** 0.9 + 0.015 * k * w; return [Math.sin(a) * r, lerp(0.128, 0.268, v), Math.cos(a) * r * 0.93]; }, 160, 5, J, [5, 0.6]); const g = grupo(funde(grupo(sk))); g.position.set(0, 0.268, 0); g.children[0].position.set(0, -0.268, 0); b.tronco.add(b.mole(g, 0.4, 0)); b.vivo.push((_t, p) => { g.rotation.x += Math.sin(p.passo * 2) * 0.03 * p.anda; }); }
  for (const q of ['pE', 'pD'] as const) { manga(b, q, W2, [[-0.1, 0.085], [0.1, 0.09], [0.3, 0.09], [0.36, 0.087], [0.35, 0.078], [0.2, 0.06]], 0.2); manga(b, q, W2, [[0.72, 0.056], [0.74, 0.066], [0.98, 0.068], [1, 0.05]], 0.2); }
  // pulseiras de fita do Bonfim
  b.maoD.add(funde(grupo(...([[RO, 0.034], [VE, 0.047], [mat('#f7b52c', {rug: 0.7}), 0.06]] as [THREE.Material, number][]).map(([m, y], i) => toro(0.0395, 0.0068, m, [0, y, 0], [PI / 2 + (i - 1) * 0.1, 0, 0])), tira([[-0.04, 0.05, 0.012], [-0.062, 0.03, 0.024], [-0.066, 0.0, 0.026]], [0.006, 0.007, 0.004], RO, {c: [0, 0, 0], n: 7, lados: 6}))));
  b.maoE.add(funde(grupo(toro(0.0395, 0.0075, O, [0, 0.038, 0], [PI / 2, 0, 0]), toro(0.0395, 0.0065, W2, [0, 0.053, 0], [PI / 2 + 0.08, 0, 0]))));
  calcado(b, '#ffffff', () => grupo(faixaPe(RO, -0.082, -0.055, 1.05), ...[0.078, 0.104, 0.13].map((z) => tira(Array.from({length: 7}, (_, i) => sobrePe(lerp(1.05, PI - 1.05, i / 6), z, 1.05)), [0.0065, 0.0065], VE, {c: [0, 0, 0.045], n: 8, lados: 6}))));
  void B; b.rBraco = 0.043; b.larguraOmbro = 0.188; b.ombroY = 0.548;
  return {braco: PELE.qwe, perna: PELE.qwe, mao: PELE.qwe, pe: '#fbfaf6', pele: P, boch: [0.185, 0.18, 0.17]};
};

// ================================================================ MiMo: a tia do churrasco
SOB.mim = '#6e1f2c'; IRIS.mim = '#5a7a2e'; PUNHO.mim = null; RAIO.mim = 0.35;
MONTA.mim = (b) => {
  const P = massaPele('mim'), D = mat('#e2719f', {rug: 0.55, brilha: '#e2719f', brilho: 0.12}), H = mat('#7c2a30', {rug: 0.62, relevo: 1.4, pano: 0.35}), W = mat('#fffaf2', {rug: 0.9, pano: 0.6, relevo: 0.8, dupla: true}), W2 = mat('#ffffff', {rug: 0.85, pano: 0.45, relevo: 0.7}), BO = mat('#d8437f', {rug: 0.75}), BO2 = mat('#2f9a86', {rug: 0.75}), PE = mat('#fff3e2', {rug: 0.22, relevo: 0, verniz: 0.5}), O = OURO(), AR = mat('#b3202e', {rug: 0.25, verniz: 0.5, relevo: 0});
  const s = pele({c: EIXO, r: [0.292, 0.272, 0.27], n: 2.1, baixo: 0.05, b: [[0.6, -0.36, 0.7, 0.34, 0.022], [0, -0.92, 0.42, 0.34, 0.012]]});
  rosto(b, s, P, {ox: 0.108, oy: 0.325, or: 0.071, alt: 0.6, tam: 0.94, tinta: '#a3182f'});
  cilios(b, '#4a1420', '#e58fd0', 2);
  { const z = s.z(0, 0.25); b.cab.add(esf(0.035, P, [0, 0.252, z + 0.01], [1.15, 0.9, 0.95], [0, 0, 0], 18)); for (const l of [1, -1]) b.cab.add(esf(0.017, P, [l * 0.03, 0.245, z + 0.004], [1, 0.85, 1], [0, 0, 0], 11), esf(0.055, mat('#f27fa9', {rug: 0.6, brilha: '#f27fa9', brilho: 0.13}), [l * 0.19, 0.2, s.z(0.19, 0.2) - 0.018], [1.05, 0.75, 0.4], [0, l * 0.7, 0], 16)); }
  for (const l of [1, -1]) b.cab.add(orelha(l, P, D, [l * 0.3, 0.27, 0.006], 0.95));
  // óculos gatinho com cordinha de pérola
  const zo = s.z(0.108, 0.325) + 0.036; for (const l of [1, -1]) { const g = tira(([[-0.082, 0.026], [-0.03, 0.062], [0.045, 0.07], [0.118, 0.098], [0.092, 0.02], [0.05, -0.058], [-0.02, -0.07], [-0.07, -0.036]] as [number, number][]).map(([x, y]) => [l * x, y, 0] as Vec), [0.0125, 0.0125], AR, {fecha: true, c: [0, 0, 0], n: 44, lados: 8, ach: 1}); b.cab.add(noLugar(g, [l * 0.112, 0.327, zo], [0, l * 0.3, 0]), esf(0.0095, PE, [l * 0.207, 0.41, zo - 0.012], [1, 1, 0.6], [0, 0, 0], 8), tira([[l * 0.205, 0.39, zo - 0.03], [l * 0.262, 0.375, 0.13], [l * 0.3, 0.335, 0.02]], [0.0095, 0.007], AR, {ach: 1, c: EIXO, n: 10, lados: 6})); b.cab.add(tira([[l * 0.262, 0.372, 0.135], [l * 0.298, 0.29, 0.12], [l * 0.3, 0.16, 0.09], [l * 0.24, 0.07, 0.0], [l * 0.12, 0.05, -0.14]], Array.from({length: 47}, (_, k) => (k % 2 ? 0.0088 : 0.0035)), PE, {ach: 1, c: EIXO, n: 92, lados: 5})); } b.cab.add(tira([[-0.034, 0.345, zo + 0.02], [0, 0.356, zo + 0.028], [0.034, 0.345, zo + 0.02]], [0.0105, 0.0105], AR, {ach: 1, c: EIXO, n: 8, lados: 6}));
  // brinco de pérola
  for (const l of [1, -1]) b.cab.add(esf(0.024, PE, [l * 0.318, 0.212, 0.018], [1, 1, 1], [0, 0, 0], 14), esf(0.0095, O, [l * 0.318, 0.238, 0.018], [1, 1, 1], [0, 0, 0], 7));
  // cabelo curto, cheio de cachos em caracol
  b.cab.add(cabelo(s, H, {de: (a) => { const x = Math.min(a, 2 * PI - a); return x < 1.15 ? 0.86 - 0.3 * (x / 1.15) ** 2 : lerp(0.56, -0.42, suave((x - 1.15) / 0.6)); }, esp: 0.028, sulcos: 18, fundo: 0.1, nu: 72, nv: 10}));
  const cachos = grupo(); const cacho = (p: Vec, r: number, k: number) => { const g = superf((u, v) => { const a = u * 2 * PI, e = lerp(-PI / 2, PI / 2, v), w = vinco(a * 0.5 + e * 3.2 + k); const q = r * (0.76 + 0.24 * w ** 0.5); return [Math.sin(a) * Math.cos(e) * q, Math.sin(e) * q * 0.92, Math.cos(a) * Math.cos(e) * q]; }, 12, 9, H, [1, 0.6]); const d = new THREE.Vector3(p[0], p[1] - 0.3, p[2]).normalize(); g.position.set(...p); g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); return g; };
  let i = 0; for (const [el, n, a0, a1] of [[1.32, 4, 0, 5.2], [1.0, 11, -1.1, 4.6], [0.64, 11, G(66), G(294)], [0.3, 11, G(80), G(280)], [-0.04, 10, G(84), G(276)], [-0.36, 8, G(98), G(262)]] as [number, number, number, number][]) for (let k = 0; k < n; k++, i++) { const a = lerp(a0, a1, n > 1 ? k / (n - 1) : 0) + (rnd(i) - 0.5) * 0.12, e = el + (rnd(i + 0.4) - 0.5) * 0.1, fr = Math.cos(a) > 0.35; cachos.add(cacho(s.em(a, e - (fr ? 0.13 : 0), fr ? 0.034 : 0.052 + rnd(i + 0.7) * 0.02), (fr ? 0.056 : 0.074) + rnd(i + 0.2) * 0.014, i * 1.7)); }
  b.cab.add(b.mole(funde(cachos), 0.05, 0.03));
  // bata larga: pala bordada, renda na barra e nas mangas
  const c = molde([[0.12, 0.285, 0.272, 0.262], [0.2, 0.27, 0.258, 0.244], [0.3, 0.254, 0.244, 0.226], [0.42, 0.238, 0.226, 0.204], [0.5, 0.22, 0.192, 0.18], [0.56, 0.19, 0.156, 0.152], [0.6, 0.142, 0.122, 0.124], [0.64, 0.1, 0.096, 0.098]], (a, y) => 0.009 * Math.sin(a * 10 + Math.sin(a * 2)) * clamp((0.43 - y) / 0.25));
  const ab = (y: number) => 0.36 * suave((y - 0.52) / 0.09); b.tronco.add(peito(P, 0.98), cil(0.082, 0.1, 0.12, P, [0, 0.62, -0.005]), pano(c, W, 0.13, 0.63, {abre: ab, nu: 96, nv: 16, uv: [7, 2]}));
  for (const l of [1, -1]) b.tronco.add(tira([0.632, 0.6, 0.57, 0.54, 0.518].map((y) => c(l * ab(y), y, 0.002)), [0.0085, 0.0085], BO, {n: 14, lados: 7, ach: 0.8})); b.tronco.add(volta(c, 0.632, -0.001, 0.009, BO, 36, 1, 0.36, 2 * PI - 0.36));
  // bordado: dois cordões, florzinhas e folhas na pala
  b.tronco.add(volta(c, 0.425, 0.003, 0.006, BO, 56), volta(c, 0.392, 0.003, 0.0045, BO2, 56)); const flor = (a: number, y: number, r: number, m: THREE.Material) => { for (let k = 0; k < 5; k++) { const w = (k / 5) * 2 * PI; b.tronco.add(esf(r, m, c(a + (Math.sin(w) * r * 1.35) / 0.21, y + Math.cos(w) * r * 1.35, 0.004), [1, 1, 0.5], [0, a, 0], 7)); } b.tronco.add(esf(r * 0.8, mat('#f2b632', {rug: 0.7}), c(a, y, 0.007), [1, 1, 0.6], [0, a, 0], 7)); };
  for (const a of [-0.72, -0.36, 0.36, 0.72]) flor(a, 0.47 + (Math.abs(a) > 0.5 ? 0.012 : 0), 0.0115, BO); for (const a of [0]) flor(a, 0.468, 0.0135, BO); for (const a of [-0.54, -0.18, 0.18, 0.54]) for (const l of [1, -1]) b.tronco.add(tira([c(a - l * 0.012, 0.452, 0.002), c(a + l * 0.045, 0.468, 0.006), c(a + l * 0.05, 0.49, 0.002)], [0.002, 0.0075, 0.002], BO2, {n: 6, lados: 6, ach: 0.6}));
  // renda: bicos redondos furados ao longo da barra
  const RN = 26, renda = grupo(); for (let k = 0; k < RN; k++) { const a = (k / RN) * 2 * PI, q = c(a, 0.13, 0.004); renda.add(noLugar(malha(new THREE.TorusGeometry(0.027, 0.0065, 5, 12), W2), [q[0], 0.118, q[2]], [0, a, 0])); renda.add(esf(0.0085, W2, [q[0], 0.114, q[2]], [1, 1, 0.6], [0, a, 0], 6)); } b.tronco.add(renda, volta(c, 0.143, 0.003, 0.0085, W2, 72), volta(c, 0.166, 0.003, 0.0045, BO, 72));
  // mangas largas até o cotovelo com renda
  for (const [q, l] of [['bE', 1], ['bD', -1]] as const) { manga(b, q, W, [[-0.02, 0.066], [0.05, 0.078], [0.18, 0.084], [0.34, 0.088], [0.46, 0.096], [0.48, 0.097], [0.485, 0.09], [0.44, 0.066]], 0.45, 0.02); manga(b, q, BO, [[0.405, 0.091], [0.41, 0.0965], [0.43, 0.098], [0.435, 0.093]], 0.45, 0.02); b.tronco.add(esf(0.0765, W2, [l * 0.204, 0.558, 0], [1, 1, 1], [0, 0, 0], 22)); }
  // pano de prato no ombro
  { const T = mat('#fdfbf4', {rug: 0.95, pano: 0.4, relevo: 2.4, dupla: true}), R = mat('#cf3b45', {rug: 0.9, dupla: true}); const f = (u: number, v: number, fora = 0): Vec => { const k = v * 2 - 1, x = lerp(0.105, 0.2, u) + 0.004 * Math.sin(v * 13), arco = Math.abs(k) < 0.34 ? 1 : 0; void arco; const y = k > 0 ? lerp(0.652, 0.36, Math.max(0, k - 0.2) / 0.8) : lerp(0.652, 0.4, Math.max(0, -k - 0.2) / 0.8); const zc = k > 0 ? c(Math.asin(clamp(x / 0.26)), Math.max(0.36, y - 0.03))[2] : c(PI - Math.asin(clamp(x / 0.26)), Math.max(0.36, y - 0.03))[2]; const z = lerp(0, zc + Math.sign(k) * (0.016 + fora), suave(Math.abs(k) / 0.42)); return [x, y + (0.012 + fora) * (1 - suave(Math.abs(k) / 0.4)) - (u - 0.4) ** 2 * 0.05, z + 0.006 * Math.sin(u * 9) * Math.abs(k)]; }; b.tronco.add(superf((u, v) => f(u, 1 - v), 12, 40, T, [1, 3]), ...[[0.02, 0.055], [0.075, 0.09], [0.11, 0.145], [0.9, 0.935], [0.955, 0.985]].map(([p, q]) => superf((u, v) => f(u, 1 - lerp(p, q, v), 0.0035), 12, 2, R, [1, 0.2]))); }
  // calça branca, pulseira, relógio fininho e a sandália de borracha
  for (const q of ['pE', 'pD'] as const) manga(b, q, W2, [[-0.1, 0.085], [0.1, 0.088], [0.5, 0.085], [0.74, 0.082], [0.77, 0.079], [0.76, 0.07], [0.6, 0.056]], 0.2, 0.012);
  b.maoD.add(funde(grupo(...Array.from({length: 11}, (_, k) => { const a = (k / 11) * 2 * PI; return esf(0.0115, PE, [Math.cos(a) * 0.045, 0.042, Math.sin(a) * 0.045], [1, 1, 1], [0, 0, 0], 7); })))); b.maoE.add(funde(grupo(toro(0.0445, 0.009, O, [0, 0.042, 0], [PI / 2, 0, 0]))));
  calcado(b, '#d8437f', (l) => grupo(dedosPe(l, P), tira([sobrePe(0.2, 0.05, 1.06), sobrePe(0.85, 0.1, 1.11), [0, 0.068, 0.146], sobrePe(PI - 0.85, 0.1, 1.11), sobrePe(PI - 0.2, 0.05, 1.06)], [0.0095, 0.012, 0.01, 0.012, 0.0095], BO, {c: [0, 0, 0.045], n: 20, lados: 7})));
  b.rBraco = 0.052; b.larguraOmbro = 0.206;
  return {braco: PELE.mim, perna: PELE.mim, mao: PELE.mim, pe: PELE.mim, pele: P, boch: [0.195, 0.165, 0.17]};
};
