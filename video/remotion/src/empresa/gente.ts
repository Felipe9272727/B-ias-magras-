// O executivo de cabeça de neon: corpo adulto de terno (ou avental), cabeça de vidro escuro com o símbolo da marca aceso e rosto de luz.
import * as THREE from 'three';
import {caixa, cil, clamp, COR, grupo, lerp, malha, Marca, mat, onda, pinta, rnd, Vec} from './base';
export type Pose = {x: number; z: number; y?: number; gira: number; inclina?: number; torce?: number; cabY?: number; cabX?: number; cabZ?: number; E: Vec; D: Vec; fechaE?: number; fechaD?: number; palmaE?: number; palmaD?: number; olho?: number; raiva?: number; triste?: number; boca?: number; olhaX?: number; olhaY?: number; sorri?: number; aceso?: number};
const FORMA: Record<Marca, () => THREE.Shape> = {
  opus: () => poli(6, 0.235, 0.05, Math.PI / 6), astra: () => { const s = new THREE.Shape(); s.absarc(0, 0, 0.215, 0, Math.PI * 2, false); return s; }, neon: () => poli(4, 0.262, 0.07, 0),
};
/** polígono de cantos redondos */
function poli(n: number, r: number, c: number, g: number) { const P = Array.from({length: n}, (_, i) => new THREE.Vector2(Math.sin(g + (i / n) * Math.PI * 2) * r, Math.cos(g + (i / n) * Math.PI * 2) * r)), s = new THREE.Shape(); P.forEach((p, i) => { const a = P[(i + n - 1) % n], b = P[(i + 1) % n], e = p.clone().add(a.clone().sub(p).setLength(c)), f = p.clone().add(b.clone().sub(p).setLength(c)); if (!i) s.moveTo(e.x, e.y); else s.lineTo(e.x, e.y); s.quadraticCurveTo(p.x, p.y, f.x, f.y); }); s.closePath(); return s; }
const V = (a: Vec) => new THREE.Vector3(...a), O = new THREE.Object3D(), CIMA = new THREE.Vector3(0, 1, 0);
const osso = (a: number, b: number, l: number, m: THREE.Material) => { const g = new THREE.CylinderGeometry(b, a, l, 20, 1); g.translate(0, l / 2, 0); const x = malha(g, m); const j = malha(new THREE.SphereGeometry(a, 18, 14), m), k = malha(new THREE.SphereGeometry(b, 18, 14), m, [0, l, 0]); return grupo(x, j, k); };
const mira = (o: THREE.Object3D, de: THREE.Vector3, ate: THREE.Vector3) => { o.position.copy(de); o.quaternion.setFromUnitVectors(CIMA, ate.clone().sub(de).normalize()); };
const LB = 0.3, LA = 0.27;
const mao = (l: 1 | -1, m: THREE.Material, punho: THREE.Material) => {
  /* mão: +y para os dedos, +z é a palma */ const g = new THREE.Group(), dedos: THREE.Group[] = []; g.add(malha(cil(0.041, 0.041, 0.05, 20), punho, [0, -0.012, 0])); const p = malha(new THREE.SphereGeometry(0.05, 20, 16), m, [0, 0.052, 0]); p.scale.set(0.9, 1.08, 0.5); g.add(p);
  for (let i = 0; i < 4; i++) { const d = new THREE.Group(); d.position.set((i - 1.5) * 0.0205, 0.092 - Math.abs(i - 1.4) * 0.004, 0); const a = osso(0.0115, 0.0105, 0.036, m), b = new THREE.Group(); b.position.y = 0.036; b.add(osso(0.0105, 0.0085, 0.034, m)); d.add(a, b); g.add(d); dedos.push(d); }
  const t = new THREE.Group(); t.position.set(-l * 0.036, 0.034, 0.006); t.rotation.z = l * 0.75; t.add(osso(0.0135, 0.0105, 0.05, m)); g.add(t); return {g, fecha: (k: number) => { dedos.forEach((d, i) => { d.rotation.x = k * (1.15 + i * 0.05); d.children[1].rotation.x = k * 1.35; }); t.rotation.x = k * 0.75; }};
};
export class Exec {
  raiz = new THREE.Group(); tronco = new THREE.Group(); cab = new THREE.Group(); luz: THREE.PointLight; private bracos: {b: THREE.Group; a: THREE.Group; m: ReturnType<typeof mao>; l: 1 | -1}[] = []; private olhos: THREE.Mesh[] = []; private barras: THREE.Mesh[] = []; private neonM: THREE.MeshStandardMaterial; private rosto: THREE.MeshStandardMaterial; maoE: THREE.Group; maoD: THREE.Group;
  constructor(public id: Marca, avental = false) {
    const cor = COR[id], pano = mat(avental ? '#c9ccd6' : id === 'opus' ? '#23252f' : id === 'astra' ? '#1b2a33' : '#2a1b2c', {r: 0.82}), calca = mat('#191b24', {r: 0.86}), couro = mat('#0c0c10', {r: 0.28}), camisa = mat('#e9ebf2', {r: 0.7}), luva = mat('#17181f', {r: 0.42});
    // pernas e sapatos
    for (const l of [1, -1]) { const p = new THREE.LatheGeometry([[0.001, 0.06], [0.062, 0.06], [0.058, 0.25], [0.066, 0.48], [0.082, 0.75], [0.09, 0.9]].map(([a, b]) => new THREE.Vector2(a, b)), 24); this.raiz.add(malha(p, calca, [l * 0.088, 0, 0])); const s = malha(new THREE.SphereGeometry(0.07, 22, 14, 0, Math.PI * 2, 0, Math.PI / 2), couro, [l * 0.095, 0, 0.045]); s.scale.set(0.78, 0.95, 1.95); this.raiz.add(s); }
    const T = this.tronco; T.position.y = 0.9; this.raiz.add(T);
    const casaco = new THREE.LatheGeometry([[0.001, -0.12], [0.176, -0.12], [0.18, -0.05], [0.163, 0.07], [0.158, 0.17], [0.178, 0.3], [0.197, 0.42], [0.19, 0.5], [0.15, 0.555], [0.085, 0.585], [0.055, 0.6], [0.001, 0.6]].map(([a, b]) => new THREE.Vector2(a, b)), 44), c = malha(casaco, pano); c.scale.z = 0.66; T.add(c);
    const frente = (y: number) => { const P = [[-0.12, 0.176], [-0.05, 0.18], [0.07, 0.163], [0.17, 0.158], [0.3, 0.178], [0.42, 0.197], [0.5, 0.19], [0.555, 0.15], [0.585, 0.085]]; let i = 0; while (i < P.length - 2 && y > P[i + 1][0]) i++; return lerp(P[i][1], P[i + 1][1], clamp((y - P[i][0]) / (P[i + 1][0] - P[i][0]))) * 0.66; };
    /** pedaço de pano colado na frente do corpo (o contorno é dado no plano e a profundidade segue o peito) */
    const cola = (pts: [number, number][], m: THREE.Material, fora: number) => { const s = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y))), g = new THREE.ShapeGeometry(s, 4); const q = new THREE.ExtrudeGeometry(s, {depth: 0.006, bevelEnabled: false, steps: 1}); void g; let gq: THREE.BufferGeometry = q.toNonIndexed(); for (let v = 0; v < 3; v++) gq = parte(gq); const a = gq.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i), R = frente(y) / 0.66; a.setZ(i, a.getZ(i) + 0.66 * Math.sqrt(Math.max(0.0001, R * R - x * x)) + fora); } gq.computeVertexNormals(); T.add(malha(gq, m)); };
    if (!avental) {
      cola([[-0.052, 0.565], [0.052, 0.565], [0.006, 0.2], [-0.006, 0.2]], camisa, 0.001); cola([[-0.016, 0.545], [0.016, 0.545], [0.012, 0.515], [0.024, 0.27], [0, 0.235], [-0.024, 0.27], [-0.012, 0.515]], mat(cor, {r: 0.5, brilha: cor, forca: 0.22}), 0.006);
      for (const l of [1, -1]) { const L: [number, number][] = [[0.05, 0.572], [0.092, 0.545], [0.118, 0.44], [0.085, 0.425], [0.1, 0.4], [0.008, 0.19], [0.003, 0.215]]; cola((l > 0 ? L : [...L].reverse()).map(([x, y]) => [x * l, y]), mat(id === 'opus' ? '#30333f' : id === 'astra' ? '#25404b' : '#3d2540', {r: 0.6}), 0.007); }
      for (const y of [0.14, 0.05]) T.add(malha(cil(0.009, 0.009, 0.006, 14), couro, [0.012, y, frente(y) + 0.006], [Math.PI / 2, 0, 0]));
    } else {
      cola([[-0.1, 0.44], [0.1, 0.44], [0.125, 0.2], [0.14, -0.11], [-0.14, -0.11], [-0.125, 0.2]], mat(cor, {r: 0.8}), 0.004); cola([[-0.07, 0.1], [0.07, 0.1], [0.07, 0.01], [-0.07, 0.01]], mat(cor, {r: 0.95}), 0.013); for (const l of [1, -1]) cola((l > 0 ? [[0.075, 0.44], [0.095, 0.44], [0.075, 0.57], [0.06, 0.575]] as [number, number][] : [[-0.06, 0.575], [-0.075, 0.57], [-0.095, 0.44], [-0.075, 0.44]] as [number, number][]), mat(cor, {r: 0.8}), 0.005);
      const saia = malha(caixa(0.29, 0.3, 0.012), mat(cor, {r: 0.8}), [0, -0.24, 0.128], [-0.04, 0, 0]); T.add(saia);
    }
    T.add(malha(new THREE.TorusGeometry(0.056, 0.015, 12, 30), camisa, [0, 0.592, 0.004], [Math.PI / 2 - 0.12, 0, 0]), malha(cil(0.036, 0.042, 0.12, 20), mat('#2b2d36', {r: 0.3, m: 0.9}), [0, 0.63, 0]));
    // cabeça
    const s = FORMA[id](), H = this.cab; H.position.y = 0.86; T.add(H); const vidro = new THREE.ExtrudeGeometry(s, {depth: 0.13, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.028, bevelSegments: 6, curveSegments: 40}); vidro.translate(0, 0, -0.065); H.add(malha(vidro, mat('#0b0c14', {r: 0.16, m: 0.35, env: 2.2})));
    this.neonM = new THREE.MeshStandardMaterial({color: '#000', emissive: new THREE.Color(cor), emissiveIntensity: 2.6}); this.rosto = new THREE.MeshStandardMaterial({color: '#000', emissive: new THREE.Color(cor).lerp(new THREE.Color('#ffffff'), 0.72), emissiveIntensity: 2.1});
    const pts = s.getSpacedPoints(90).map((p) => new THREE.Vector3(p.x * 0.97, p.y * 0.97, 0)), curva = new THREE.CatmullRomCurve3(pts.slice(0, -1), true); for (const z of [0.098, -0.098]) { const n = new THREE.Mesh(new THREE.TubeGeometry(curva, 120, 0.0095, 10, true), this.neonM); n.position.z = z; H.add(n); }
    if (id === 'astra') { const an = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.007, 10, 90), this.neonM); an.rotation.set(Math.PI / 2 - 0.32, 0.22, 0); H.add(an); }
    for (const l of [1, -1]) { const o = new THREE.Mesh(new THREE.CapsuleGeometry(0.021, 0.042, 8, 16), this.rosto); o.position.set(l * 0.075, 0.035, 0.106); o.scale.z = 0.3; H.add(o); this.olhos.push(o); }
    for (let i = 0; i < 7; i++) { const b = new THREE.Mesh(caixa(0.0125, 0.02, 0.006), this.rosto); b.position.set((i - 3) * 0.0195, -0.085, 0.106); H.add(b); this.barras.push(b); }
    this.luz = new THREE.PointLight(cor, 0.5, 2.6, 1.8); this.luz.position.set(0, 0.8, 0.32); T.add(this.luz);
    for (const l of [1, -1] as const) { const b = osso(0.063, 0.05, LB, pano), a = osso(0.05, 0.037, LA, pano), m = mao(l, luva, camisa); T.add(b, a, m.g, malha(new THREE.SphereGeometry(0.074, 22, 16), pano, [l * 0.186, 0.478, 0])); this.bracos.push({b, a, m, l}); }
    this.maoE = this.bracos[0].m.g; this.maoD = this.bracos[1].m.g;
  }
  /** E e D são pontos do pulso no espaço do tronco (x para a esquerda dela, y a partir da cintura, z para a frente) */
  aplica(p: Pose, t: number) {
    const s = this.id.charCodeAt(0); this.raiz.position.set(p.x, p.y ?? 0, p.z); this.raiz.rotation.y = p.gira; this.tronco.rotation.set((p.inclina ?? 0) + onda(t * 0.9, s) * 0.012, p.torce ?? 0, onda(t * 0.7, s + 3) * 0.01); this.tronco.position.y = 0.9 + Math.sin(t * 1.5 + s) * 0.0025;
    this.cab.rotation.set((p.cabX ?? 0) + onda(t, s + 1) * 0.022 - (p.boca ?? 0) * 0.05, (p.cabY ?? 0) + onda(t * 0.8, s + 2) * 0.03, (p.cabZ ?? 0) + onda(t * 0.6, s + 5) * 0.018); this.cab.position.y = 0.86 + Math.sin(t * 1.9 + s) * 0.004;
    const ciclo = 3.1 + rnd(s) * 1.2, f = (t + s) % ciclo, pisca = f < 0.16 ? Math.abs(f / 0.08 - 1) : 1, ab = (p.olho ?? 1) * lerp(0.08, 1, pisca), ra = p.raiva ?? 0, tr = p.triste ?? 0;
    this.olhos.forEach((o, i) => { const l = i ? -1 : 1; o.scale.set(1 + (1 - ab) * 0.25, Math.max(0.12, ab), 0.3); o.rotation.z = l * (tr * 0.5 - ra * 0.62); o.position.x = l * 0.075 + (p.olhaX ?? 0) * 0.03; o.position.y = 0.035 + (p.olhaY ?? 0) * 0.03; });
    this.barras.forEach((b, i) => { const k = i - 3, v = p.boca ?? 0, a = v * (0.55 + 0.45 * Math.abs(Math.sin(t * 17 + i * 1.9))) * (1 - Math.abs(k) * 0.13); b.scale.y = 0.42 + a * 4.4; b.position.y = -0.085 + ((p.sorri ?? 0) - tr * 0.7) * k * k * 0.0028; });
    const ac = p.aceso ?? 1; this.neonM.emissiveIntensity = 2.6 * ac * (1 + (p.boca ?? 0) * 0.5); this.rosto.emissiveIntensity = 2.1 * ac; this.luz.intensity = 0.5 * ac * (1 + (p.boca ?? 0) * 0.6);
    for (const r of this.bracos) {
      const o = new THREE.Vector3(r.l * 0.196, 0.468, 0), alvo = V(r.l > 0 ? p.E : p.D), d = alvo.clone().sub(o); const L = clamp(d.length(), 0.12, LB + LA - 0.004); d.setLength(L); const fim = o.clone().add(d), n = d.clone().normalize(); const a = (LB * LB - LA * LA + L * L) / (2 * L), h = Math.sqrt(Math.max(0, LB * LB - a * a)); const polo = new THREE.Vector3(r.l * 0.75, -0.9, -0.55); polo.sub(n.clone().multiplyScalar(polo.dot(n))).normalize(); const cot = o.clone().add(n.multiplyScalar(a)).add(polo.multiplyScalar(h));
      mira(r.b, o, cot); mira(r.a, cot, fim); r.m.g.position.copy(fim); r.m.g.quaternion.setFromUnitVectors(CIMA, fim.clone().sub(cot).normalize()); O.rotation.set(0, (r.l > 0 ? p.palmaE : p.palmaD) ?? (r.l > 0 ? 1.4 : -1.4), 0); O.updateMatrix(); r.m.g.quaternion.multiply(O.quaternion); r.m.fecha((r.l > 0 ? p.fechaE : p.fechaD) ?? 0.35);
    }
  }
}
/** cada triângulo vira quatro (para o pano dobrar no peito) */
const parte = (g: THREE.BufferGeometry) => { const a = g.attributes.position, S: number[] = [], P = (i: number) => new THREE.Vector3().fromBufferAttribute(a, i); for (let i = 0; i < a.count; i += 3) { const A = P(i), B = P(i + 1), C = P(i + 2), ab = A.clone().lerp(B, 0.5), bc = B.clone().lerp(C, 0.5), ca = C.clone().lerp(A, 0.5); for (const v of [A, ab, ca, ab, B, bc, ca, bc, C, ab, bc, ca]) S.push(v.x, v.y, v.z); } const r = new THREE.BufferGeometry(); r.setAttribute('position', new THREE.Float32BufferAttribute(S, 3)); return r; };
export const placaTexto = (tx: string[], l: number, a: number, fundo: string, tinta: string, tam: number, fonte = 'Poppins') => pinta(l, a, (c) => { c.fillStyle = fundo; c.fillRect(0, 0, l, a); c.fillStyle = tinta; c.textAlign = 'center'; c.textBaseline = 'middle'; tx.forEach((s, i) => { c.font = `900 ${tam}px ${fonte}`; c.fillText(s, l / 2, (a * (i + 1)) / (tx.length + 1)); }); });
