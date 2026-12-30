// As pessoas de verdade: malhas e gestos capturados da Microsoft Rocketbox (licença MIT). O gesto move o corpo inteiro e os braços obedecem às marcas da cena.
import * as THREE from 'three';
import {type GLTF, GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {clamp, lerp, type Vec} from './base';
export type Modo = 'solta' | 'pinca' | 'bandeja' | 'punho';
/** 'vai' toca e volta (respirar em pé), 'gira' é ciclo de passo, 'para' congela no último quadro */
export type Jeito = 'vai' | 'gira' | 'para';
export type Clipe = {id: string; t: number; jeito?: Jeito};
export type Tipo = 'corpo' | 'cabeca' | 'cabelo' | 'equipo';
export type Peca = {geo: THREE.BufferGeometry; tipo: Tipo; cor: THREE.Texture | null; relevo: THREE.Texture | null; escala: THREE.Vector2};
type Qt = THREE.Quaternion; type Vt = THREE.Vector3;
const qn = () => new THREE.Quaternion(), vn = () => new THREE.Vector3(), I = new THREE.Quaternion(), CIMA = new THREE.Vector3(0, 1, 0);
export const V = (a: Vec) => new THREE.Vector3(...a);
/** os três eixos da mão a partir da direção dos dedos e da palma */
export const eixos = (d: Vec, p: Vec): [Vt, Vt, Vt] => { const y = V(d).normalize(), z = V(p); z.sub(y.clone().multiplyScalar(z.dot(y))).normalize(); return [y.clone().cross(z), y, z]; };
const base3 = (x: Vt, y: Vt, z: Vt) => qn().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
const baseOsso = (d: Vt, h: Vt) => base3(d, h, d.clone().cross(h));
const reto = (v: Vt, n: Vt) => v.clone().addScaledVector(n, -v.dot(n)).normalize();
/** parte do giro que acontece em volta de um eixo */
const torcao = (q: Qt, e: Vt) => { const k = q.x * e.x + q.y * e.y + q.z * e.z, r = new THREE.Quaternion(e.x * k, e.y * k, e.z * k, q.w); return r.lengthSq() < 1e-9 ? r.identity() : r.normalize(); };
type Gesto = {fps: number; n: number; d: number; ossos: string[]; q: Int16Array; t: number[]; anda: number; meio: Vt};
type Lado = {l: 1 | -1; cla: number; omb: number; cot: number; mao: number; tCot: number; tOmb: number; La: number; Lb: number; d1: Vt; b1: Qt; b2: Qt; b3: Qt; q0: Qt; eixo: Vt; dedos: {j: number; ax: Vt}[][]; pol: {j: number; L: Record<Modo, Qt>}[]; palma: number; pinca: Vt; punho: Vt};
export type Modelo = {id: string; fem: boolean; nomes: string[]; ix: Record<string, number>; pai: number[]; ordem: number[]; L0: Qt[]; p0: Vt[]; G0: Qt[]; P0: Vt[]; inv: THREE.Matrix4[]; pecas: Peca[]; lados: [Lado, Lado]; chao: {o: number; v: Vt}[]; perna: boolean[]; rosto: number[]; queixo: number[]; mapa: Map<string, number[]>; k: number; dz: number; topo: number};
const GESTO = new Map<string, Gesto>(), MODELO = new Map<string, Modelo>(), curto = (n: string) => n.replace(/^Bip01[ _]*/, '').replace(/[ _]/g, '');
export const modelo = (id: string) => { const m = MODELO.get(id); if (!m) throw new Error('pessoa ' + id); return m; };
export const gestos = () => [...GESTO.keys()];
/** quantos metros o corpo avança em um ciclo de dois passos */
export const passada = (id: string) => GESTO.get(id)!.anda;
export const duraGesto = (id: string) => GESTO.get(id)!.d;
/* dobra de cada junta do dedo: i é o dedo (0 indicador … 3 mínimo), k é o quanto a mão fecha */
const DOBRA: Record<Modo, (k: number, i: number) => Vec> = {
  solta: (k, i) => [-0.1 + k * (0.72 + i * 0.07), -0.08 + k * 1.15, -0.04 + k * 0.65], bandeja: (k) => [-0.12 + k * 0.45, -0.06 + k * 0.55, k * 0.4],
  pinca: (k, i) => { const m = k / 0.75; return [m * (0.62 + i * 0.09), m * (0.8 + i * 0.1), m * (0.32 + i * 0.05)]; }, punho: (k) => [k * 1.12, k * 1.5, k * 0.85],
};
const FECHA: Record<Modo, number> = {solta: 1, bandeja: 1, pinca: 0.75, punho: 1};
/** divide o peso de um osso com o osso de torção, conforme o lugar do ponto: é o que impede o pulso de virar papel de bala */
const reparte = (g: THREE.BufferGeometry, de: number, para: number, f: (v: Vt) => number) => {
  const J = g.attributes.skinIndex, W = g.attributes.skinWeight, P = g.attributes.position, v = vn();
  for (let i = 0; i < P.count; i++) for (let k = 0; k < 4; k++) if (J.getComponent(i, k) === de && W.getComponent(i, k) > 0.002) {
    const u = f(v.fromBufferAttribute(P, i)); if (u < 0.01) break; let z = -1; for (let m = 0; m < 4; m++) if (m !== k && (z < 0 || W.getComponent(i, m) < W.getComponent(i, z))) z = m; const w = W.getComponent(i, k), s = W.getComponent(i, z);
    if (s > 0.1) { if (u > 0.5) J.setComponent(i, k, para); break; } J.setComponent(i, z, para); const n = 1 / (1 - s); for (let m = 0; m < 4; m++) if (m !== z && m !== k) W.setComponent(i, m, W.getComponent(i, m) * n); W.setComponent(i, k, w * (1 - u) * n); W.setComponent(i, z, w * u * n); break;
  }
};
const degrau = (x: number, a: number, b: number) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const prepara = (id: string, gl: GLTF): Modelo => {
  gl.scene.updateMatrixWorld(true); const peles: THREE.SkinnedMesh[] = []; gl.scene.traverse((o) => { if ((o as THREE.SkinnedMesh).isSkinnedMesh) peles.push(o as THREE.SkinnedMesh); });
  const sk = peles[0].skeleton, nomes = sk.bones.map((b) => curto(b.name)), pai = sk.bones.map((b) => sk.bones.indexOf(b.parent as THREE.Bone)), G0: Qt[] = [], P0: Vt[] = [], inv = sk.boneInverses.map((m) => m.clone());
  for (const m of inv) { const p = vn(), q = qn(); m.clone().invert().decompose(p, q, vn()); G0.push(q.normalize()); P0.push(p); }
  const ix: Record<string, number> = {}; nomes.forEach((n, i) => { ix[n] = i; });
  for (const S of ['L', 'R']) for (const [n, de] of [['ForeTw', 'Forearm'], ['ArmTw', 'UpperArm']]) { const d = ix[S + de]; ix[S + n] = nomes.length; nomes.push(S + n); pai.push(d); G0.push(G0[d].clone()); P0.push(P0[d].clone()); inv.push(inv[d].clone()); }
  const L0 = G0.map((q, i) => (pai[i] < 0 ? q.clone() : G0[pai[i]].clone().invert().multiply(q))), p0 = P0.map((p, i) => (pai[i] < 0 ? p.clone() : p.clone().sub(P0[pai[i]]).applyQuaternion(G0[pai[i]].clone().invert()))), nivel = (i: number): number => (pai[i] < 0 ? 0 : 1 + nivel(pai[i])), ordem = nomes.map((_, i) => i).sort((a, b) => nivel(a) - nivel(b));
  const pecas: Peca[] = peles.map((m) => { const x = m.material as THREE.MeshStandardMaterial; return {geo: m.geometry, tipo: x.name.replace(/\..*$/, '') as Tipo, cor: x.map, relevo: x.normalMap, escala: x.normalScale.clone()}; }), geos = pecas.map((p) => p.geo);
  /** pontos da malha que seguem um osso */ const pontos = (o: number, min = 0.55) => { const r: Vt[] = []; for (const g of geos) { const J = g.attributes.skinIndex, W = g.attributes.skinWeight, P = g.attributes.position; for (let i = 0; i < P.count; i++) for (let k = 0; k < 4; k++) if (J.getComponent(i, k) === o && W.getComponent(i, k) > min) r.push(vn().fromBufferAttribute(P, i)); } return r; };
  const lados = ([1, -1] as const).map((l): Lado => {
    const S = l > 0 ? 'L' : 'R', b = (n: string) => ix[S + n], cla = b('Clavicle'), omb = b('UpperArm'), cot = b('Forearm'), mao = b('Hand'), tCot = b('ForeTw'), tOmb = b('ArmTw'), d1 = P0[cot].clone().sub(P0[omb]), d2 = P0[mao].clone().sub(P0[cot]), La = d1.length(), Lb = d2.length(); d1.normalize(); d2.normalize(); const h = d1.clone().cross(d2).normalize();
    const F = (i: number, j: number) => b(`Finger${i}${j ? j : ''}`), y0 = P0[F(2, 0)].clone().sub(P0[mao]).normalize(), s0 = P0[F(1, 0)].clone().sub(P0[F(4, 0)]), z0 = reto(l > 0 ? y0.clone().cross(s0) : s0.clone().cross(y0), y0), q0 = base3(y0.clone().cross(z0), y0, z0), Gi = (j: number) => G0[j].clone().invert(), naMao = (v: Vt) => v.clone().sub(P0[mao]).applyQuaternion(q0.clone().invert());
    // dedos: cada junta dobra em volta de um eixo fixo no osso de cima
    const dir = (i: number, j: number) => (j < 2 ? P0[F(i, j + 1)].clone().sub(P0[F(i, j)]) : P0[F(i, 2)].clone().sub(P0[F(i, 1)])).normalize(), dedos = [1, 2, 3, 4].map((i) => [0, 1, 2].map((j) => { const d = dir(i, j), ax = d.clone().cross(reto(z0, d)).normalize(), f = F(i, j); return {j: f, ax: ax.applyQuaternion(Gi(pai[f]))}; }));
    const local = (dd: {j: number; ax: Vt}[], a: Vec) => dd.map((x, j) => qn().setFromAxisAngle(x.ax, a[j]).multiply(L0[x.j]));
    const corre = (js: number[], L: Qt[]) => { const P: Vt[] = [], G: Qt[] = []; js.forEach((o, i) => { const gp = i ? G[i - 1] : G0[mao], pp = i ? P[i - 1] : P0[mao]; G.push(gp.clone().multiply(L[i])); P.push(p0[o].clone().applyQuaternion(gp).add(pp)); }); return {P, G}; };
    /** a polpa do dedo, no espaço do último osso */ const polpa = (o: number, d: Vt, p: Vt, u: number) => { const q = pontos(o, 0.5), L = Math.max(0.012, ...q.map((v) => v.sub(P0[o]).dot(d))), r = Math.max(0.004, ...pontos(o, 0.5).map((v) => v.sub(P0[o])).filter((v) => v.dot(d) > L * 0.25).map((v) => v.dot(p))); return {c: d.clone().multiplyScalar(L * u).addScaledVector(p, r).applyQuaternion(Gi(o)), n: p.clone().applyQuaternion(Gi(o))}; };
    const ind = dedos[0], poI = polpa(ind[2].j, dir(1, 2), reto(z0, dir(1, 2)), 0.6), T = [F(0, 0), F(0, 1), F(0, 2)], dT = P0[T[2]].clone().sub(P0[T[1]]).normalize(), poT = polpa(T[2], dT, reto(P0[F(1, 0)].clone().sub(P0[T[2]]), dT), 0.62);
    /** dobra o polegar até a polpa encostar num ponto */ const encosta = (alvo: Vt, lim: Vec) => { const L = T.map((o) => L0[o].clone()); for (let n = 0; n < 40; n++) for (const c of [2, 1, 0]) { const {P, G} = corre(T, L), po = poT.c.clone().applyQuaternion(G[2]).add(P[2]), a = po.sub(P[c]).normalize(), z = alvo.clone().sub(P[c]).normalize(), dq = qn().slerpQuaternions(I, qn().setFromUnitVectors(a, z), 0.5), gp = c ? G[c - 1] : G0[mao]; L[c] = gp.clone().invert().multiply(dq.multiply(G[c])); const an = L[c].angleTo(L0[T[c]]); if (an > lim[c]) L[c] = L0[T[c]].clone().slerp(L[c], lim[c] / an); } return L; };
    const fP = corre(ind.map((x) => x.j), local(ind, DOBRA.pinca(0.75, 0))), cI = poI.c.clone().applyQuaternion(fP.G[2]).add(fP.P[2]), nI = poI.n.clone().applyQuaternion(fP.G[2]), tP = encosta(cI.clone().addScaledVector(nI, 0.003), [0.95, 0.8, 0.8]);
    const fF = corre(ind.map((x) => x.j), local(ind, DOBRA.punho(1, 0))), meio = fF.P[1].clone().lerp(fF.P[2], 0.6), fora = reto(z0, dir(1, 1)).applyQuaternion(G0[ind[1].j].clone().invert()).applyQuaternion(fF.G[1]), tF = encosta(meio.clone().addScaledVector(fora, -0.012), [1, 0.85, 0.9]);
    // centro do buraco do punho fechado, por onde passa um cabo
    const buraco = vn(); let nb = 0; dedos.forEach((dd, i) => { const c = corre(dd.map((x) => x.j), local(dd, DOBRA.punho(1, i))); for (const p of c.P) { buraco.add(naMao(p)); nb++; } }); buraco.divideScalar(nb); const palma = Math.max(0.008, ...pontos(mao, 0.6).map(naMao).filter((v) => v.y > 0.04 && v.y < 0.085 && Math.abs(v.x) < 0.022).map((v) => v.z)); buraco.z = (buraco.z + palma) / 2 + 0.003;
    const pol = T.map((o, i) => ({j: o, L: {solta: L0[o].clone().slerp(tF[i], 0.3), bandeja: L0[o].clone().slerp(tP[i], 0.18), pinca: tP[i], punho: tF[i]}}));
    const comp = (o: number, fim: number, a: number, c: number, troca = false) => { const d = P0[fim].clone().sub(P0[o]), L = d.length(); d.normalize(); return (v: Vt) => { const u = degrau(v.clone().sub(P0[o]).dot(d) / L, a, c); return troca ? 1 - u : u; }; };
    for (const g of geos) { reparte(g, cot, tCot, comp(cot, mao, 0.12, 0.98)); reparte(g, omb, tOmb, comp(omb, cot, 0.08, 0.8, true)); }
    return {l, cla, omb, cot, mao, tCot, tOmb, La, Lb, d1, b1: baseOsso(d1, h).invert().multiply(G0[omb]), b2: baseOsso(d2, h).invert().multiply(G0[cot]), b3: q0.clone().invert().multiply(G0[mao]), q0, eixo: p0[mao].clone().normalize(), dedos, pol, palma, pinca: naMao(cI.clone().addScaledVector(nI, 0.0015)), punho: buraco};
  }) as [Lado, Lado];
  const chao: Modelo['chao'] = []; for (const S of ['L', 'R']) { const p = ix[S + 'Foot'], d = ix[S + 'Toe0'], pe = (o: number, v: Vt) => chao.push({o, v: v.sub(P0[o]).applyQuaternion(G0[o].clone().invert())}); pe(p, new THREE.Vector3(P0[p].x, 0, P0[p].z - 0.04)); pe(d, new THREE.Vector3(P0[d].x, 0, P0[d].z + 0.03)); }
  const fem = P0[ix.Neck].y < 1.49, perna = nomes.map((n) => /Thigh|Calf|Foot|Toe/.test(n)), queixo = nomes.map((_, i) => i).filter((i) => nomes[i] === 'MJaw' || pai[i] === ix.MJaw), rosto = nomes.map((_, i) => i).filter((i) => pai[i] === ix.Head && nomes[i] !== 'MJaw' && !/Nub/.test(nomes[i]));
  let topo = 0; for (const g of geos) { const a = g.attributes.position; for (let i = 0; i < a.count; i++) topo = Math.max(topo, a.getY(i)); }
  return {id, fem, nomes, ix, pai, ordem, L0, p0, G0, P0, inv, pecas, lados, chao, perna, rosto, queixo, mapa: new Map(), k: fem ? 1 : 0.965, dz: fem ? 0.03 : -0.005, topo};
};
const bytes = (s: string) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new Int16Array(u.buffer); };
type Bruto = {id: string; fps: number; n: number; ossos: string[]; q: string; t: number[]};
export const recebeGestos = (L: Bruto[]) => { for (const g of L) { const z = (i: number) => g.t[i * 3 + 2], anda = z(g.n - 1) - z(0), meio = vn(); for (let i = 0; i < g.n; i++) { meio.x += g.t[i * 3] / g.n; meio.z += g.t[i * 3 + 2] / g.n; } GESTO.set(g.id, {fps: g.fps, n: g.n, d: (g.n - 1) / g.fps, ossos: g.ossos.map(curto), q: bytes(g.q), t: g.t, anda: anda > 0.9 ? anda : 0, meio}); } };
export const recebePessoa = (id: string, g: GLTF) => { MODELO.set(id, prepara(id, g)); };
/** baixa as pessoas pedidas e todos os gestos */
export const carregaGente = async (pasta: string, ids: string[]) => { const L = new GLTFLoader(); await Promise.all([fetch(`${pasta}/gestos.json`).then((r) => r.json()).then((j) => recebeGestos(j as Bruto[])), ...ids.map((id) => L.loadAsync(`${pasta}/${id}.glb`).then((g) => recebePessoa(id, g)))]); };
/** um instante do gesto, com curva suave entre as amostras */
const amostra = (M: Modelo, c: Clipe, L: Qt[], r: Vt) => {
  const g = GESTO.get(c.id); if (!g) throw new Error('gesto ' + c.id); let m = M.mapa.get(c.id); if (!m) { m = g.ossos.map((o) => M.ix[o] ?? -1); M.mapa.set(c.id, m); } const jeito = c.jeito ?? (g.anda ? 'gira' : 'para'), D = 2 * g.d, u = jeito === 'gira' ? ((c.t % g.d) + g.d) % g.d : jeito === 'para' ? clamp(c.t, 0, g.d) : g.d - Math.abs((((c.t % D) + D) % D) - g.d);
  const x = u * g.fps, i = Math.min(Math.floor(x), g.n - 2), k = x - i, W = [((-0.5 * k + 1) * k - 0.5) * k, (1.5 * k - 2.5) * k * k + 1, ((-1.5 * k + 2) * k + 0.5) * k, (0.5 * k - 0.5) * k * k], J = [-1, 0, 1, 2].map((d) => (jeito === 'gira' ? (i + d + g.n - 1) % (g.n - 1) : clamp(i + d, 0, g.n - 1))), no = g.ossos.length;
  m.forEach((b, o) => { if (b < 0) return; const a = (J[1] * no + o) * 4, q = g.q, s = [0, 0, 0, 0]; for (let j = 0; j < 4; j++) { const e = (J[j] * no + o) * 4, sinal = q[a] * q[e] + q[a + 1] * q[e + 1] + q[a + 2] * q[e + 2] + q[a + 3] * q[e + 3] < 0 ? -W[j] : W[j]; for (let v = 0; v < 4; v++) s[v] += q[e + v] * sinal; } L[b].set(s[0], s[1], s[2], s[3]).normalize(); });
  const T = (v: number) => lerp(g.t[i * 3 + v], g.t[(i + 1) * 3 + v], k); r.set(T(0) - g.meio.x, T(1), g.anda ? T(2) - g.t[2] - (g.anda * u) / g.d : T(2) - g.meio.z);
};
export type Alvo = {W: Vt; d?: Vec; p?: Vec; peso: number; modo: Modo; fecha: number};
export class Corpo {
  g = new THREE.Group(); G: Qt[]; P: Vt[]; /** giro do rosto e do pescoço em relação ao descanso */ H = qn(); N = qn(); private L: Qt[]; private L2: Qt[]; private estica: number[]; private osso: THREE.Bone[]; private sk: THREE.Skeleton; private R = qn();
  constructor(public M: Modelo) { this.osso = M.nomes.map(() => { const b = new THREE.Bone(); this.g.add(b); return b; }); this.sk = new THREE.Skeleton(this.osso, M.inv); this.G = M.G0.map((q) => q.clone()); this.P = M.P0.map((p) => p.clone()); this.L = M.L0.map((q) => q.clone()); this.L2 = M.L0.map((q) => q.clone()); this.estica = M.nomes.map(() => 1); this.g.scale.setScalar(M.k); this.g.position.z = M.dz; }
  veste(geo: THREE.BufferGeometry, m: THREE.Material) { const x = new THREE.SkinnedMesh(geo, m); x.frustumCulled = false; x.castShadow = x.receiveShadow = true; this.g.add(x); x.bind(this.sk, new THREE.Matrix4()); return x; }
  /** do espaço da raiz (chão, em metros de cena) para o do modelo e de volta */
  dentro(v: Vt) { v.z -= this.M.dz; return v.divideScalar(this.M.k); }
  fora(v: Vt) { v.multiplyScalar(this.M.k); v.z += this.M.dz; return v; }
  /** o corpo inteiro no gesto; o segundo gesto e o passo entram por cima, cada um com o seu peso */
  base(c: Clipe, c2?: Clipe, k2 = 0, passo?: Clipe & {k: number}) {
    const {M, L, L2, G, P} = this, r = vn(), r2 = vn(); M.L0.forEach((q, i) => { L[i].copy(q); }); this.estica.fill(1); amostra(M, c, L, r); const soma = (x: Clipe, k: number) => { M.L0.forEach((q, i) => { L2[i].copy(q); }); amostra(M, x, L2, r2); L.forEach((q, i) => q.slerp(L2[i], k)); r.lerp(r2, k); }; if (c2 && k2 > 0.001) soma(c2, k2); if (passo && passo.k > 0.001) soma(passo, passo.k);
    for (const b of M.ordem) { const p = M.pai[b]; if (p < 0) { G[b].copy(L[b]); P[b].copy(r); } else { G[b].multiplyQuaternions(G[p], L[b]); P[b].copy(M.p0[b]).applyQuaternion(G[p]).add(P[p]); } } let min = 9; const v = vn(); for (const c0 of M.chao) min = Math.min(min, v.copy(c0.v).applyQuaternion(G[c0.o]).add(P[c0.o]).y); for (const p of P) p.y -= min;
  }
  /** inclina e torce o tronco: um terço na bacia e o resto espalhado pela coluna; as pernas ficam onde estão */
  dobra(R: Qt) {
    const {M, G, P} = this, velho = P.map((p) => p.clone()), {Pelvis, Spine, Spine1, Spine2} = M.ix, parte = new Map<number, Qt>([[Pelvis, qn().slerpQuaternions(I, R, 0.35)], [Spine, qn().slerpQuaternions(I, R, 0.6)], [Spine1, qn().slerpQuaternions(I, R, 0.8)]]), giro = (b: number) => parte.get(b) ?? R; void Spine2; this.R.copy(R);
    for (const b of M.ordem) { if (M.perna[b]) continue; const p = M.pai[b]; if (p >= 0) P[b].copy(velho[b]).sub(velho[p]).applyQuaternion(giro(p)).add(P[p]); G[b].premultiply(giro(b)); }
  }
  /** vira o rosto; vida é quanto do movimento de cabeça capturado continua por baixo */
  cabeca(E: Qt, vida: number, mexe: (nome: string, d: Vt, q: Qt) => void) {
    const {M, G, P} = this, {Head, Neck, MJaw} = M.ix, Ri = this.R.clone().invert(), C = Ri.multiply(G[Head].clone().multiply(M.G0[Head].clone().invert())); this.H.copy(this.R).multiply(E).multiply(qn().slerpQuaternions(I, C, vida)); this.N.copy(G[Neck]).multiply(M.G0[Neck].clone().invert()).slerp(this.H, 0.5);
    G[Neck].multiplyQuaternions(this.N, M.G0[Neck]); P[Head].copy(M.P0[Head]).sub(M.P0[Neck]).applyQuaternion(this.N).add(P[Neck]); G[Head].multiplyQuaternions(this.H, M.G0[Head]); const d = vn(), q = qn();
    for (const b of M.rosto) { d.set(0, 0, 0); q.identity(); mexe(M.nomes[b], d, q); P[b].copy(M.P0[b]).sub(M.P0[Head]).add(d).applyQuaternion(this.H).add(P[Head]); G[b].copy(this.H).multiply(q).multiply(M.G0[b]); }
    if (MJaw !== undefined) { d.set(0, 0, 0); q.identity(); mexe('MJaw', d, q); const Q = q.clone(); for (const b of M.queixo) { P[b].copy(M.P0[b]).sub(M.P0[MJaw]).applyQuaternion(Q).add(M.P0[MJaw]).sub(M.P0[Head]).applyQuaternion(this.H).add(P[Head]); G[b].copy(this.H).multiply(Q).multiply(M.G0[b]); } }
  }
  /** leva a mão ao alvo (no espaço do modelo): ombro, cotovelo no plano certo, pulso orientado, dedos no jeito de segurar */
  braco(i: 0 | 1, a: Alvo) {
    const {M, G, P, L} = this, S = M.lados[i], l = S.l, w = a.peso;
    if (w > 0.001) {
      const W = P[S.mao].clone().lerp(a.W, w), sobe = clamp((W.y - P[S.omb].y + 0.06) / 0.4) * 0.3 * w, vem = clamp((W.z - P[S.omb].z - 0.32) / 0.2) * 0.2 * w, Rc = qn().setFromEuler(new THREE.Euler(0, -l * vem, l * sobe)), O = P[S.omb].clone().sub(P[S.cla]).applyQuaternion(Rc).add(P[S.cla]); G[S.cla].premultiply(Rc);
      const e0 = P[S.cot].clone().sub(P[S.omb]), D = W.clone().sub(O), maxL = (S.La + S.Lb) * 0.997, est = clamp(D.length() / maxL, 1, 1.13), La = S.La * est, Lb = S.Lb * est, dist = clamp(D.length(), 0.1, maxL * est), n = D.normalize(); W.copy(O).addScaledVector(n, dist);
      const polo = V([l * 0.75, -0.9, -0.55]).applyQuaternion(this.R), pc = reto(e0, n).multiplyScalar(1 - w).addScaledVector(reto(polo, n), w), pn = reto(pc, n), k = (La * La - Lb * Lb + dist * dist) / (2 * dist), h = Math.sqrt(Math.max(0, La * La - k * k)), C = O.clone().addScaledVector(n, k).addScaledVector(pn, h), eixoC = pn.clone().cross(n).normalize(), d1 = C.clone().sub(O).normalize(), d2 = W.clone().sub(C).normalize();
      const g3 = G[S.mao].clone(); P[S.omb].copy(O); P[S.cot].copy(C); P[S.mao].copy(W); G[S.omb].copy(baseOsso(d1, reto(eixoC, d1))).multiply(S.b1); G[S.cot].copy(baseOsso(d2, reto(eixoC, d2))).multiply(S.b2); const d = a.d ? V(a.d) : d2.clone().applyQuaternion(this.R.clone().invert()), p: Vec = a.p ?? [-l, 0, 0.1], [x, y, z] = eixos([d.x, d.y, d.z], p); G[S.mao].copy(this.R).multiply(base3(x, y, z)).multiply(S.b3); G[S.mao].copy(g3.slerp(G[S.mao], w)); for (const b of [S.omb, S.cot, S.tOmb, S.tCot]) this.estica[b] = est;
      // dedos
      const junta = (j: number, q: Qt) => { const p1 = M.pai[j], x1 = qn().copy(L[j]).slerp(q, w); G[j].multiplyQuaternions(G[p1], x1); P[j].copy(M.p0[j]).applyQuaternion(G[p1]).add(P[p1]); }; S.dedos.forEach((dd, f) => { const ang = DOBRA[a.modo](a.fecha, f); dd.forEach((x1, j) => junta(x1.j, qn().setFromAxisAngle(x1.ax, ang[j]).multiply(M.L0[x1.j]))); }); for (const t of S.pol) junta(t.j, M.L0[t.j].clone().slerp(t.L[a.modo], clamp(a.fecha / FECHA[a.modo], 0, 1)));
    }
    // torção: o antebraço acompanha o pulso aos poucos e o ombro não torce
    const rel = G[S.cot].clone().invert().multiply(G[S.mao]).multiply(M.L0[S.mao].clone().invert()), T = torcao(rel, S.eixo); if (T.w < 0) T.set(-T.x, -T.y, -T.z, -T.w); P[S.tCot].copy(P[S.cot]); G[S.tCot].copy(G[S.cot]).multiply(T);
    const Rg = G[M.ix.Spine2].clone().multiply(M.G0[M.ix.Spine2].clone().invert()), dl = P[S.cot].clone().sub(P[S.omb]).normalize().applyQuaternion(Rg.clone().invert()); P[S.tOmb].copy(P[S.omb]); G[S.tOmb].copy(Rg).multiply(qn().setFromUnitVectors(S.d1, dl)).multiply(M.G0[S.omb]);
  }
  /** onde está a mão agora: origem no pulso, +y para os dedos, +z para fora da palma (espaço da raiz) */
  quadroMao(i: 0 | 1, p: Vt, q: Qt) { const S = this.M.lados[i]; this.fora(p.copy(this.P[S.mao])); q.copy(this.G[S.mao]).multiply(this.M.G0[S.mao].clone().invert()).multiply(S.q0); }
  grava() { this.osso.forEach((b, i) => { b.position.copy(this.P[i]); b.quaternion.copy(this.G[i]); b.scale.set(this.estica[i], 1, 1); }); }
}
export {CIMA};
