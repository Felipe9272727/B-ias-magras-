// O Vaso Dentuço: argila torta feita por seis crianças. Cada peça entra na ordem da partida (flores, pastel, coroa, boca, braços, olhos).
import * as THREE from 'three';
import {caps, cil, esf, grupo, malha, mat, noLugar, recorte, suave, toro, tuboCurvo, Vec} from './massa';
import {OBJ} from './objetos';
const PERFIL: [number, number][] = [[0.001, 0], [0.1, 0], [0.13, 0.02], [0.17, 0.12], [0.185, 0.22], [0.165, 0.32], [0.115, 0.39], [0.105, 0.43], [0.135, 0.47], [0.128, 0.485], [0.1, 0.44], [0.095, 0.4]];
/** raio da barriga numa altura */
const raio = (y: number) => { for (let i = 2; i < PERFIL.length - 1; i++) { const [r0, y0] = PERFIL[i], [r1, y1] = PERFIL[i + 1]; if (y >= y0 && y <= y1) return r0 + (r1 - r0) * ((y - y0) / (y1 - y0)); } return 0.12; };
/** meio de cada peça (flores, pastel, coroa, boca, braços, olhos): é por ele que a mão segura */
export const MEIO_PECA: Vec[] = [[0.02, 0.6, 0], [-0.02, 0.105, 0.16], [0.02, 0.5, 0], [0, 0.2, 0.18], [0.03, 0.25, 0.05], [0.03, 0.34, 0.13]];
export class Dentuco {
  g = new THREE.Group(); pecas: THREE.Group[] = []; bracos: THREE.Group[] = []; pal: THREE.Mesh[] = [];
  constructor() {
    const A = mat('#c9714a', {rug: 0.75, relevo: 3.4}), geo = new THREE.LatheGeometry(new THREE.SplineCurve(PERFIL.map(([x, y]) => new THREE.Vector2(x, y))).getPoints(70), 60), p = geo.attributes.position;
    // torto de propósito: cada volta da argila foi apertada por uma mão diferente
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), k = 1 + 0.05 * Math.sin(a * 3 + y * 14) + 0.035 * Math.sin(a * 2 - y * 9); p.setXYZ(i, x * k + 0.035 * Math.sin(y * 5.5), y + 0.012 * Math.sin(a * 2 + 1) * (y > 0.3 ? 1 : 0), z * k); } geo.computeVertexNormals(); this.g.add(malha(geo, A));
    const na = (a: number, y: number, fora = 0): Vec => { const r = raio(y) + fora; return [Math.sin(a) * r + 0.035 * Math.sin(y * 5.5), y, Math.cos(a) * r]; };
    // 1 flores azuis, na boca do vaso
    const F = mat('#2b62d0', {rug: 0.7, relevo: 1.4}), F2 = mat('#4c86e6', {rug: 0.7}), Mi = mat('#ffd24a', {rug: 0.6}), C = mat('#5a9a48', {rug: 0.7}), fl = grupo();
    ([[-0.07, 0.17, -0.02, -0.3], [0.05, 0.23, -0.03, 0.12], [0.13, 0.13, 0.0, 0.5], [-0.01, 0.12, 0.05, -0.05]] as number[][]).forEach(([x, h, z, inc], i) => { const g = grupo(...[0, 1, 2, 3, 4].map((k) => { const a = (k / 5) * 6.283; return esf(0.03, i % 2 ? F2 : F, [Math.cos(a) * 0.036, Math.sin(a) * 0.036, 0], [1, 1, 0.5], [0, 0, 0], 14); }), esf(0.021, Mi, [0, 0, 0.012], [1, 1, 0.7], [0, 0, 0], 12)); fl.add(noLugar(g, [x, 0.46 + h, z + 0.02], [-0.15, 0, -inc]), tuboCurvo([[0.02, 0.4, 0], [x * 0.5 + 0.01, 0.46 + h * 0.5, z * 0.5], [x, 0.46 + h, z]], [0.009, 0.008, 0.007], C, 12, 7)); });
    // 2 pastel dourado, no meio da barriga
    const pa = OBJ.pastel(), ouro = mat('#f2bb35', {rug: 0.28, metal: 0.65, relevo: 1.6}); pa.traverse((o) => { if ((o as THREE.Mesh).isMesh) (o as THREE.Mesh).material = ouro; }); const pastel = grupo(noLugar(pa, na(-0.15, 0.105, 0.0), [0.32, -0.15, 0.1], 0.62));
    // 3 coroa dourada, torta
    const K = mat('#f6c945', {rug: 0.22, metal: 0.75, relevo: 0.6}), co = grupo(toro(0.112, 0.013, K, [0, 0, 0], [Math.PI / 2, 0, 0])); for (let i = 0; i < 7; i++) { const a = (i / 7) * 6.283; co.add(noLugar(recorte([[-0.045, 0], [0.045, 0], [0, 0.095]], 0.013, K), [Math.sin(a) * 0.108, 0, Math.cos(a) * 0.108], [0, a, 0]), esf(0.015, mat(['#e0483e', '#4f8fe0', '#5fae4b'][i % 3], {rug: 0.2, verniz: 0.8}), [Math.sin(a) * 0.112, 0.1, Math.cos(a) * 0.112], [1, 1, 1], [0, 0, 0], 12)); } const coroa = grupo(noLugar(co, [0.02, 0.475, 0], [0.1, 0.2, -0.16], 1.18));
    // 4 boca vermelha com dentes demais
    const V = mat('#d8342c', {rug: 0.35, verniz: 0.5, relevo: 1}), D = mat('#fffaf0', {rug: 0.25, verniz: 0.5, relevo: 0.4}), bo = grupo(); const arco = (s: number, dy: number) => Array.from({length: 9}, (_, i) => { const a = -0.62 + (i / 8) * 1.24; return na(a, 0.205 + dy + s * Math.cos((a / 0.62) * 1.57) * 0.036, 0.008); }); bo.add(tuboCurvo(arco(0.9, 0.012), [0.012, 0.017, 0.012], V, 40, 10), tuboCurvo(arco(-1.35, 0.0), [0.012, 0.02, 0.012], V, 40, 10)); { const pts = arco(0.6, 0.008), q = arco(-1.0, 0.0), g = new THREE.BufferGeometry(), P: number[] = [], I: number[] = []; pts.forEach((a, i) => { P.push(...a, ...q[i]); if (i) { const n = i * 2; I.push(n - 2, n - 1, n, n, n - 1, n + 1); } }); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); bo.add(malha(g, mat('#5a1418', {rug: 0.8, relevo: 0, dupla: true}))); }
    for (let i = 0; i < 7; i++) { const a = -0.48 + i * 0.16; bo.add(noLugar(caps(0.0145, 0.02 + (i % 3) * 0.006, D, [0, 0, 0], [0, 0, 0], [1, 1, 0.55]), na(a, 0.222 - Math.abs(i - 3) * 0.0045, 0.012), [0, a, (i % 2 ? 1 : -1) * 0.1])); if (i > 0 && i < 6) bo.add(noLugar(caps(0.0125, 0.012, D, [0, 0, 0], [0, 0, 0], [1, 1, 0.55]), na(a + 0.05, 0.176 + Math.abs(i - 3) * 0.004, 0.012), [0, a, 0.08])); }
    // 5 braços rosa, abertos para o abraço
    const R = mat('#f58ab0', {rug: 0.6, relevo: 1.6}), br = grupo(); for (const s of [1, -1]) { const g = grupo(tuboCurvo([[0, 0, 0], [s * 0.08, -0.035, 0.03], [s * 0.16, 0.02, 0.075], [s * 0.2, 0.1, 0.1]], [0.026, 0.024, 0.022, 0.022], R, 26, 12), esf(0.036, R, [s * 0.205, 0.125, 0.105])); for (const [x, y] of [[-0.03, 0.03], [0.0, 0.042], [0.03, 0.03]]) g.add(caps(0.011, 0.02, R, [s * 0.205 + x, 0.125 + y, 0.108], [0, 0, -x * 9])); g.position.set(s * 0.165 + 0.03, 0.235, 0.02); this.bracos.push(g); br.add(g); }
    // 6 olhos azuis arregalados, um maior que o outro
    const B = mat('#fffdf8', {rug: 0.2, verniz: 0.8, relevo: 0}), I = mat('#2467ea', {rug: 0.25, verniz: 0.8, relevo: 0, brilha: '#1548c8', brilho: 0.35}), Pu = mat('#17111f', {rug: 0.18, verniz: 0.9, relevo: 0}), ol = grupo(); for (const [s, r, y] of [[-1, 0.058, 0.335], [1, 0.047, 0.35]] as number[][]) { const o = grupo(esf(r, B, [0, 0, 0], [1, 1.08, 0.7], [0, 0, 0], 24), esf(r * 0.68, I, [0, 0, r * 0.45], [1, 1, 0.5], [0, 0, 0], 24), esf(r * 0.3, Pu, [0, 0, r * 0.7], [1, 1, 0.45], [0, 0, 0], 18)); const br1 = malha(new THREE.SphereGeometry(r * 0.12, 10, 8), new THREE.MeshBasicMaterial({color: '#ffffff'}), [-r * 0.2, r * 0.22, r * 0.82]); br1.castShadow = false; o.add(br1); ol.add(noLugar(o, [s * 0.066 + 0.032, y, 0.118], [0, s * 0.2, 0])); }
    this.pecas = [fl, pastel, coroa, grupo(bo), br, ol]; this.g.add(...this.pecas); this.g.add(cil(0.105, 0.11, 0.012, A, [0, 0.006, 0]));
  }
  /** a peça n (1 a 6) solta, com a origem no meio dela */
  solta(n: number) { const p = this.pecas[n - 1].clone(), c = MEIO_PECA[n - 1]; p.position.set(-c[0], -c[1], -c[2]); return grupo(p); }
  /** n = quantas peças já entraram (a última acabou de ser apertada na argila e ainda balança) */
  aplica(t: number, n: number, s = 9, vivo = 0) { this.pecas.forEach((p, i) => { p.visible = i < n; const u = i === n - 1 && s < 0.7 ? s : 9, k = 1 + 0.12 * Math.exp(-6 * u) * Math.cos(u * 19); p.scale.set(k, 2 - k, k); }); this.bracos.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * (Math.sin(t * 2.2 + i) * 0.05 + suave(vivo) * Math.sin(t * 9) * 0.22); }); }
}
