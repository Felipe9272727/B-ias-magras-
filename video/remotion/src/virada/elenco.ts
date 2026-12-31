// O elenco da festa: seis adultos caricatos de massinha, cada um na cor da sua IA, todos de branco para a virada.
import * as THREE from 'three';
import {Boca, Boneco, Cfg, CRANIO, doisOlhos, feijao, IRIS, MONTA, PUNHO, RAIO, SOB} from './atores';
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
    a.cross(b); if (a.lengthSq() < 1e-16) a.set(0, 1, 0); a.normalize(); pos.push(...p); nor.push(a.x, a.y, a.z); uv.push(u * uvr[0], v * uvr[1]);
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
  const id = b.id; b.cab.add(malha(veste(new THREE.SphereGeometry(1, 60, 42), s, 0), P)); CRANIO[id] = [...s.o.c, ...s.o.r];
  doisOlhos(b, o.ox, o.oy, s.z(o.ox, o.oy) - (o.fundo ?? 0.028), o.or, P, SOB[id], o.giro ?? 0.28);
  const bo = new Boca(1, [1, 1, 1], [0, 0, 0], o.alt ?? 0.54, o.tam ?? 1, o.tinta); veste(bo.mesh.geometry, s, 0.0022); b.boca = bo; b.cab.add(bo.mesh);
};
/** cabelo colado na cabeça: vai de el `de` até el `ate`, com sulcos de pente */
const cabelo = (s: Pele, m: THREE.Material, o: {az?: [number, number]; de: (az: number) => number; ate?: (az: number) => number; esp: number | ((az: number, v: number) => number); sulcos?: number; fundo?: number; torce?: number; nu?: number; nv?: number}) => {
  const [a0, a1] = o.az ?? [0, PI * 2], aberto = !!o.az, k = o.sulcos ?? 26, fu = o.fundo ?? 0.3; const borda = (x: number, w: number) => Math.sqrt(clamp(1 - (1 - clamp(x / w)) ** 2));
  return superf((u, v) => { const az = lerp(a0, a1, u), lo = o.de(az), hi = o.ate ? o.ate(az) : PI / 2; const e = typeof o.esp === 'number' ? o.esp : o.esp(az, v); let k2 = borda(v, 0.16); if (o.ate) k2 *= borda(1 - v, 0.16); if (aberto) k2 *= borda(Math.min(u, 1 - u), 0.05); const g = Math.abs(Math.sin((az * k) / 2 + v * (o.torce ?? 0) + Math.sin(az * 3) * 0.6)); const polo = o.ate ? 1 : clamp((1 - v) / 0.25); return s.em(az, lerp(lo, hi, v), -0.004 + (e + 0.004) * k2 * (1 - fu * polo * (1 - g ** 0.6))); }, o.nu ?? 108, o.nv ?? 16, m, [7, 0.35]);
};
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
/** peça costurada por cima (bolso, vista de botão, faixa): some nas bordas para não ficar flutuando */
const remendo = (c: Corpo, m: THREE.Material, a0: number, a1: number, y0: number, y1: number, fora = 0.007, nu = 12, nv = 12, bico = 0) => superf((u, v) => { const k = Math.min(1, Math.min(u, 1 - u, v, 1 - v) * 9); return c(lerp(a0, a1, u), lerp(y0 - bico * (1 - Math.abs(u * 2 - 1)), y1, v), lerp(-0.004, fora, Math.sqrt(k))); }, nu, nv, m, [0.8, 0.8]);
const volta = (c: Corpo, y: number | ((a: number) => number), fora: number, r: number, m: THREE.Material, n = 40, ach = 1, a0 = 0, a1 = PI * 2) => { const N = 20, tot = a1 - a0 > 6.2; const p = Array.from({length: tot ? N : N + 1}, (_, i) => { const a = lerp(a0, a1, i / N); return c(a, typeof y === 'number' ? y : y(a), fora); }); return tira(p, [r, r], m, {fecha: tot, n, lados: 7, ach}); };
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

const PELE: Record<string, string> = {gpt: '#4fc394', cla: '#f59a5e', gem: '#b388ee', dee: '#6fa6f2', qwe: '#f5cf55', mim: '#f590ba'};
const EIXO: Vec = [0, 0.3, 0];

// ================================================================ ChatGPT: tiozão confiante
SOB.gpt = '#14332a'; IRIS.gpt = '#7a4a1e'; PUNHO.gpt = null; RAIO.gpt = 0.31;
MONTA.gpt = (b) => {
  const P = mat(PELE.gpt, {rug: 0.44, verniz: 0.3}), D = mat('#36a479', {rug: 0.5}), H = mat('#14332a', {rug: 0.62, relevo: 2}), H2 = mat('#8fa79c', {rug: 0.7, relevo: 2.2}), W = mat('#f8f7f2', {rug: 0.86, pano: 0.55, relevo: 1.8}), W2 = mat('#ffffff', {rug: 0.8, pano: 0.4}), V = mat('#1f8a63', {rug: 0.8}), B = mat('#ded5c2', {rug: 0.9, pano: 0.4, relevo: 1.6}), O = OURO();
  const s = pele({c: EIXO, r: [0.284, 0.282, 0.272], n: 2.25, baixo: 0.11, topo: -0.05, b: [[0.62, -0.38, 0.68, 0.34, 0.02], [0, -0.86, 0.5, 0.34, 0.016], [0.36, 0.42, 0.82, 0.3, 0.01]]});
  rosto(b, s, P, {ox: 0.103, oy: 0.336, or: 0.071, alt: 0.62, tam: 0.98, fundo: 0.026});
  // nariz de batata
  { const z = s.z(0, 0.255); b.cab.add(esf(0.047, D, [0, 0.252, z + 0.012], [1.12, 0.92, 0.95], [0, 0, 0], 22), esf(0.026, P, [0, 0.292, s.z(0, 0.292) - 0.002], [0.8, 1.5, 0.8], [0, 0, 0], 14)); for (const l of [1, -1]) b.cab.add(esf(0.026, D, [l * 0.04, 0.243, z + 0.002], [1, 0.85, 0.9], [0, 0, 0], 14)); }
  for (const l of [1, -1]) b.cab.add(orelha(l, P, D, [l * 0.296, 0.29, -0.012], 1.12));
  // bigodão: duas metades grossas que sobem na ponta e deixam a boca livre
  const zb = (x: number, y: number) => s.z(x, y); for (const l of [1, -1]) { b.cab.add(tira([[l * 0.002, 0.212, zb(0, 0.212) + 0.018], [l * 0.05, 0.208, zb(0.05, 0.208) + 0.02], [l * 0.105, 0.196, zb(0.105, 0.196) + 0.014], [l * 0.158, 0.206, zb(0.158, 0.206) + 0.008], [l * 0.186, 0.238, zb(0.186, 0.238) + 0.008]], [0.02, 0.034, 0.033, 0.02, 0.003], H, {ach: 0.82, c: EIXO, n: 16, lados: 10})); for (const [d, r] of [[0.014, 0.013], [-0.012, 0.012]]) b.cab.add(tira([[l * 0.012, 0.212 + d, zb(0, 0.212) + 0.038], [l * 0.055, 0.207 + d, zb(0.05, 0.208) + 0.041], [l * 0.105, 0.195 + d, zb(0.105, 0.196) + 0.034], [l * 0.15, 0.204 + d * 0.5, zb(0.15, 0.204) + 0.02]], [0.003, r, r, 0.003], H, {ach: 0.8, c: EIXO, n: 12, lados: 7})); }
  // cabelo só dos lados e atrás, grisalho em cima das orelhas, e os três fios heroicos da careca
  b.cab.add(cabelo(s, H, {az: [G(74), G(286)], de: (a) => -0.42 - 0.2 * Math.sin((a - G(74)) / G(212) * PI) + 0.34 * Math.exp(-(((Math.min(a, 2 * PI - a) - G(88)) / 0.2) ** 2)), ate: (a) => 0.36 - 0.1 * Math.cos(a), esp: 0.036, sulcos: 58, fundo: 0.42, torce: 1.2, nu: 150, nv: 14}));
  for (const l of [1, -1]) for (let i = 0; i < 4; i++) { const a = l * G(72 + i * 9), e = 0.2 + i * 0.045; b.cab.add(tira([s.em(a, e - 0.24, 0.01), s.em(a + l * 0.09, e - 0.05, 0.034), s.em(a + l * 0.3, e + 0.03, 0.036), s.em(a + l * 0.52, e - 0.02, 0.024)], [0.004, 0.021, 0.02, 0.003], H2, {c: EIXO, n: 10, lados: 8, ach: 0.7})); }
  for (let i = 0; i < 3; i++) { const e = [0.72, 0.9, 1.1][i], k = -0.13 + i * 0.13; b.cab.add(tira([[-0.235, 0.41 + i * 0.012, -0.05 - k * 0.3], [-0.15, 0.527 + i * 0.006, 0.02 - k], [0, 0.592 - Math.abs(k) * 0.12, 0.03 - k], [0.13, 0.553, -0.0 - k], [0.195, 0.497, -0.03 - k * 0.8]], [0.012, 0.0095, 0.008, 0.006, 0.002], H, {c: EIXO, n: 18, lados: 6, ach: 0.8})); void e; }
  // polo de piquê: gola com friso, vista de dois botões, bolso, barra reta
  const c = molde([[0.14, 0.222, 0.205, 0.2], [0.2, 0.243, 0.236, 0.214], [0.29, 0.25, 0.25, 0.216], [0.4, 0.238, 0.226, 0.205], [0.5, 0.218, 0.188, 0.178], [0.56, 0.188, 0.156, 0.15], [0.6, 0.142, 0.122, 0.12], [0.64, 0.1, 0.095, 0.095]], (a, y) => 0.0035 * Math.sin(a * 7 + y * 26) * Math.exp(-(((y - 0.22) / 0.07) ** 2)));
  const ab = (y: number) => 0.62 * suave((y - 0.475) / 0.13);
  b.tronco.add(feijao(P, 0.98, 0.86), cil(0.08, 0.1, 0.12, P, [0, 0.62, -0.005]), pano(c, W, 0.165, 0.632, {abre: ab}), volta(c, 0.166, -0.003, 0.0105, W, 48), gola(c, W2, {topo: 0.663, pe: 0.605, ponta: 0.058, abre: 0.5, rt: 0.118, fio: V}));
  for (const l of [1, -1]) b.tronco.add(tira([0.632, 0.6, 0.56, 0.52, 0.478].map((y) => c(l * ab(y), y, 0.002)), [0.008, 0.008], W2, {n: 14, lados: 7, ach: 1}));
  b.tronco.add(remendo(c, W2, -0.105, 0.105, 0.385, 0.482, 0.007), botao(c, 0, 0.455, V), botao(c, 0, 0.412, V), remendo(c, W2, 0.36, 0.78, 0.36, 0.462, 0.008, 12, 12, 0.012), remendo(c, W, 0.35, 0.79, 0.438, 0.466, 0.0115));
  // corrente de ouro com medalha
  const ch: Vec[] = [[-0.115, 0.62, 0.03], [-0.1, 0.585, 0.115], [-0.05, 0.525, 0.178], [0, 0.498, 0.194], [0.05, 0.525, 0.178], [0.1, 0.585, 0.115], [0.115, 0.62, 0.03]]; b.tronco.add(tira(ch, Array.from({length: 45}, (_, i) => (i % 2 ? 0.0125 : 0.007)), O, {n: 88, lados: 7, ach: 0.9}), cil(0.028, 0.028, 0.009, O, [0, 0.462, 0.212], [PI / 2 - 0.16, 0, 0], 20), toro(0.028, 0.0045, O, [0, 0.462, 0.212], [-0.16, 0, 0]));
  // bermuda de sarja, cinto e o par meia com chinelo
  b.tronco.add(torno([[0.001, 0.105], [0.12, 0.11], [0.2, 0.15], [0.228, 0.21], [0.001, 0.22]], B, [0, 0, 0], [0, 0, 0], [1, 1, 0.92], 36));
  const pf: [number, number][] = [[-0.1, 0.09], [0, 0.1], [0.3, 0.103], [0.5, 0.104], [0.62, 0.105], [0.66, 0.102], [0.65, 0.092], [0.5, 0.075]]; for (const q of ['pE', 'pD'] as const) manga(b, q, B, pf, 0.2);
  const ms: [number, number][] = [[-0.02, 0.066], [0.04, 0.078], [0.14, 0.083], [0.26, 0.083], [0.35, 0.084], [0.37, 0.086], [0.375, 0.079], [0.36, 0.064]]; for (const [q, l] of [['bE', 1], ['bD', -1]] as const) { manga(b, q, W, ms, 0.45, 0.012); manga(b, q, V, [[0.325, 0.082], [0.33, 0.0862], [0.345, 0.0868], [0.35, 0.082]], 0.45); b.tronco.add(esf(0.077, W, [l * 0.205, 0.56, 0], [1, 1, 1], [0, 0, 0], 22)); }
  b.maoE.add(funde(grupo(toro(0.047, 0.012, O, [0, 0.056, 0], [PI / 2, 0, 0]), cil(0.031, 0.031, 0.017, O, [0.05, 0.056, 0.012], [0, 0.2, PI / 2], 20), cil(0.025, 0.025, 0.004, mat('#12322a', {rug: 0.2, verniz: 0.5}), [0.0605, 0.056, 0.0145], [0, 0.2, PI / 2], 18), caps(0.002, 0.016, W2, [0.064, 0.058, 0.017], [0.5, 0, 0])))); b.maoE.children[b.maoE.children.length - 1].traverse((x) => { x.castShadow = false; });
  calcado(b, '#1b3a31', () => faixaPe(mat('#1b3a31', {rug: 0.6}), 0.05, 0.145, 1.13));
  b.rBraco = 0.053; b.larguraOmbro = 0.208;
  return {braco: PELE.gpt, perna: '#f4f4ee', mao: PELE.gpt, pe: '#f4f4ee', pele: P, boch: [0.185, 0.175, 0.17]};
};

// ================================================================ provisórios até a vez de cada um
for (const id of ['cla', 'gem', 'dee', 'qwe', 'mim']) { SOB[id] = '#2a1a16'; IRIS[id] = '#6b3f1f'; MONTA[id] = (b: Boneco): Cfg => { const P = mat(PELE[id], {rug: 0.55}); rosto(b, pele({c: EIXO, r: [0.288, 0.285, 0.276]}), P, {ox: 0.104, oy: 0.33, or: 0.075}); b.tronco.add(feijao(mat('#fbf7ee', {rug: 0.85, pano: 0.7}))); return {braco: PELE[id], perna: '#fbf7ee', mao: PELE[id], pe: PELE[id], pele: P, boch: [0.185, 0.175, 0.17]}; }; }
void [caixa, rnd, balanca, dedosPe, cilios, noLugar];
