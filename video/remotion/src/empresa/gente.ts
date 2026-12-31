// O elenco. As três chefes: corpo de executiva, mãos de robô e a cabeça de vidro escuro com o símbolo da marca aceso e o rosto de luz. O resto é gente comum, com rosto de gente.
import * as THREE from 'three';
import {caixa, cil, clamp, COR, grupo, lerp, malha, Marca, mat, onda, pinta, rnd, Vec} from './base';
import {Clipe, Corpo, duraGesto, eixos, Jeito, Modelo, modelo, Modo, passada, V} from './corpo';
import {aventalDe, boneDe, centroCabeca, panoGente, panoIA, porBaixo, recorta, tecidoAvental, tecidoBone} from './roupa';
export {eixos}; export type {Modo};
export type Pose = {x: number; z: number; y?: number; gira: number; inclina?: number; torce?: number; cabY?: number; cabX?: number; cabZ?: number; E: Vec; D: Vec; fechaE?: number; fechaD?: number; olho?: number; raiva?: number; triste?: number; boca?: number; olhaX?: number; olhaY?: number; sorri?: number; aceso?: number; /* direção dos dedos e da palma (espaço do tronco) e o jeito de segurar */ dE?: Vec; dD?: Vec; pE?: Vec; pD?: Vec; mE?: Modo; mD?: Modo; /* passo: metros percorridos, quanto do corpo anda e qual andar */ anda?: number; passo?: number; andar?: string; /* o gesto do corpo inteiro e um segundo por cima (k é o peso) */ corpo?: Clipe; por?: Clipe & {k: number}; /* quanto o braço obedece ao alvo (sem isso, a distância até o descanso decide) */ pesoE?: number; pesoD?: number; /* quanto do balanço de cabeça capturado continua */ vida?: number; /* olho parado, sem piscar */ fixa?: boolean};
/** gente comum: quem é (arquivo da pessoa), a marca que veste e se usa avental e boné */
export type Humano = {quem: string; marca?: Marca; avental?: boolean; bone?: boolean; s?: number; jeito?: string};
const esp = (v?: Vec): Vec | undefined => (v ? [-v[0], v[1], v[2]] : undefined), neg = (n?: number) => (n === undefined ? undefined : -n);
/** a mesma pose no espelho: o que a direita fazia, a esquerda faz */
export const espelha = (p: Pose): Pose => ({...p, gira: -p.gira, torce: neg(p.torce), cabY: neg(p.cabY), cabZ: neg(p.cabZ), olhaX: neg(p.olhaX), E: esp(p.D)!, D: esp(p.E)!, fechaE: p.fechaD, fechaD: p.fechaE, dE: esp(p.dD), dD: esp(p.dE), pE: esp(p.pD), pD: esp(p.pE), mE: p.mD, mD: p.mE, pesoE: p.pesoD, pesoD: p.pesoE});
/** a cor do tubo de neon em luz linear: a que sai na tela com o tom da marca, sem lavar para branco */
export const TUBO: Record<Marca, [number, number, number]> = {opus: [1.5, 0.17, 0], astra: [0, 0.58, 0.41], neon: [1.35, 0, 0.24]};
const FORMA: Record<Marca, () => THREE.Shape> = {
  opus: () => poli(6, 0.235, 0.05, Math.PI / 6), astra: () => { const s = new THREE.Shape(); s.absarc(0, 0, 0.215, 0, Math.PI * 2, false); return s; }, neon: () => poli(4, 0.262, 0.07, 0),
};
/** polígono de cantos redondos */
function poli(n: number, r: number, c: number, g: number) { const P = Array.from({length: n}, (_, i) => new THREE.Vector2(Math.sin(g + (i / n) * Math.PI * 2) * r, Math.cos(g + (i / n) * Math.PI * 2) * r)), s = new THREE.Shape(); P.forEach((p, i) => { const a = P[(i + n - 1) % n], b = P[(i + 1) % n], e = p.clone().add(a.clone().sub(p).setLength(c)), f = p.clone().add(b.clone().sub(p).setLength(c)); if (!i) s.moveTo(e.x, e.y); else s.lineTo(e.x, e.y); s.quadraticCurveTo(p.x, p.y, f.x, f.y); }); s.closePath(); return s; }
const macio = (x: number, a: number, b: number) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
/** o jeito de cada uma ficar parada: a Opus firme, a Astra contida, a Neon sem sossego */
const PARADA: Record<Marca, string> = {opus: 'f_parada1', astra: 'f_parada2', neon: 'f_nervosa'};
/** a cabeça de neon em relação ao corpo, e onde fica o centro dela a partir da junta do pescoço */
const CABECA = 0.82, NO_PESCOCO = new THREE.Vector3(0, 0.203, 0.026);
type Rosto = (nome: string, d: THREE.Vector3, q: THREE.Quaternion) => void;
const EU = new THREE.Euler(), quieto: Rosto = () => undefined;
/** o rosto de gente: pisca, franze, sorri, fala e olha */
const rosto = (p: Pose, t: number, s: number): Rosto => {
  const ciclo = 2.7 + rnd(s) * 1.9, f = (t + s * 1.7) % ciclo, pisca = f < 0.2 ? 1 - Math.abs(f / 0.1 - 1) : 0, ab = p.olho ?? 1, fecha = clamp(Math.max(pisca, (1 - ab) * 0.75), 0, 1), arre = Math.max(0, ab - 1), ra = p.raiva ?? 0, tr = p.triste ?? 0, so = p.sorri ?? 0, bo = p.boca ?? 0, vaga = onda(t * 0.55, s + 8) * 0.05;
  return (n, d, q) => {
    const l = n[0] === 'L' ? 1 : n[0] === 'R' ? -1 : 0;
    switch (n.slice(1)) {
      case 'EyeBlinkTop': d.set(0, -0.0097 * fecha + 0.0022 * arre, -0.0006 * fecha); break; case 'EyeBlinkBottom': d.set(0, 0.0014 * fecha + 0.001 * so, 0); break;
      case 'InnerEyebrow': d.set(-l * 0.002 * ra, 0.0052 * tr - 0.0052 * ra + 0.003 * arre, 0); break; case 'MiddleEyebrow': d.set(0, 0.003 * tr - 0.0045 * ra + 0.002 * arre, 0); break; case 'OuterEyebrow': d.set(0, 0.0028 * ra - 0.0022 * tr + 0.004 * arre, 0); break;
      case 'MouthCorner': d.set(l * (0.0042 * so - 0.002 * bo), 0.0062 * so - 0.0052 * tr - 0.0018 * ra, -0.0022 * so); break; case 'Cheek': d.set(l * 0.001 * so, 0.004 * so, 0.0012 * so); break; case 'Caninus': d.set(0, 0.0016 * so, 0); break; case 'UpperLip': case 'Upperlip': d.set(0, 0.0014 * bo + 0.0008 * so, 0); break;
      case 'Eye': q.setFromEuler(EU.set(-(p.olhaY ?? 0) * 0.3 + (1 - ab) * 0.05, (p.olhaX ?? 0) * 0.42 + vaga, 0)); break; case 'Jaw': q.setFromEuler(EU.set(0.17 * bo + 0.03 * arre, 0, 0)); break;
    }
  };
};
type Preso = {o: number; g: THREE.Group};
export class Exec {
  raiz = new THREE.Group(); /** marco do peito: é nele que as marcas das mãos e os objetos de duas mãos são contados */ tronco = new THREE.Group(); cab = new THREE.Group(); maoE = new THREE.Group(); maoD = new THREE.Group(); luz!: THREE.PointLight; corpo: Corpo; M: Modelo; private s: number; private centro: THREE.Vector3; private jeito: string; private olhos: THREE.Mesh[] = []; private barras: THREE.Mesh[] = []; private neonM!: THREE.MeshStandardMaterial; private rosto!: THREE.MeshStandardMaterial; private halo!: THREE.MeshBasicMaterial; private presos: Preso[] = []; private panos: THREE.SkinnedMesh[] = []; private bones: THREE.Mesh[] = [];
  constructor(public id: Marca, avental = false, private h?: Humano) {
    const quem = h?.quem ?? (avental ? 'vendedora' : id), M = this.M = modelo(quem), c = this.corpo = new Corpo(M); this.s = h ? 7 + (h.s ?? 0) * 3.7 : id.charCodeAt(0) % 29; this.jeito = h?.jeito ?? (h ? `${M.fem ? 'f' : 'm'}_parada${1 + (h.s ?? 0) % 3}` : PARADA[id]); this.raiz.add(c.g, this.tronco, this.cab, this.maoE, this.maoD); this.tronco.position.y = 0.9;
    if (h) {
      const B = h.bone ? boneDe(M) : null, m = h.marca ?? id; this.centro = centroCabeca(M).sub(M.P0[M.ix.Head]);
      for (const p of M.pecas) { const x = c.veste(B && p.tipo === 'cabelo' ? recorta('bone' + quem, p.geo, (v) => !B.corta(v)) : h.avental && p.tipo === 'corpo' ? porBaixo(M) : p.geo, panoGente(quem, p, h.marca)); if (p.tipo === 'cabelo' && !M.fem) x.castShadow = false; } if (h.avental) this.panos.push(c.veste(aventalDe(M), tecidoAvental(m)));
      if (B) { const g = grupo(malha(B.copa, tecidoBone(m)), malha(B.aba, tecidoBone(m))); g.position.copy(B.c).add(M.P0[M.ix.Head]); this.bones.push(...(g.children as THREE.Mesh[])); this.gruda('Head', g); } return;
    }
    // --- as chefes
    this.centro = NO_PESCOCO; const cor = COR[id], metal = mat('#23262f', {r: 0.3, m: 0.85}), s = FORMA[id](); this.neonM = new THREE.MeshStandardMaterial({color: '#000', emissive: new THREE.Color(...TUBO[id]), emissiveIntensity: 1});
    for (const p of M.pecas) { if (p.tipo === 'cabelo') continue; if (p.tipo === 'cabeca') c.veste(recorta('pescoco' + quem, p.geo, (v) => v.z > -0.15 && (v.y < 1.495 || (v.z < -0.05 && v.y < 1.53 && Math.abs(v.x) < 0.06))), mat('#14161d', {r: 0.34, m: 0.7})); else c.veste(avental && p.tipo === 'corpo' ? porBaixo(M) : p.geo, panoIA(id, p, avental)); }
    if (avental) c.veste(aventalDe(M), tecidoAvental(id));
    /* o encaixe da cabeça e o colar aceso na base do pescoço */ this.gruda('Neck', grupo(malha(cil(0.041, 0.047, 0.1, 30), metal, [0, 1.5, -0.062]), ...[1.478, 1.5, 1.522].map((y) => malha(new THREE.TorusGeometry(0.0455, 0.0045, 10, 34), mat('#3a3f4d', {r: 0.25, m: 0.9}), [0, y, -0.062], [Math.PI / 2, 0, 0])))); const colar = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.0062, 12, 64), this.neonM); colar.scale.set(0.985, 1.08, 1); const cg = grupo(colar); cg.position.set(0, 1.452, -0.052); cg.rotation.x = Math.PI / 2 + 0.44; this.gruda('Spine2', cg);
    if (!avental) { /* a marca em um alfinete aceso na lapela */ const P = M.pecas.find((p) => p.tipo === 'corpo')!.geo, a = P.attributes.position, nn = P.attributes.normal, v = new THREE.Vector3(), alvo = new THREE.Vector3(0.082, 1.262, 0.2); let b = 0, d = 9; for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i); const k = (v.x - alvo.x) ** 2 + (v.y - alvo.y) ** 2 + Math.max(0, 0.12 - v.z) ** 2 * 0.4; if (k < d && nn.getZ(i) > 0.3) { d = k; b = i; } } const pino = new THREE.Mesh(new THREE.ExtrudeGeometry(s, {depth: 0.03, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.012, bevelSegments: 2, curveSegments: 24}), this.neonM), n = new THREE.Vector3().fromBufferAttribute(nn, b).normalize(), g = grupo(pino); pino.scale.setScalar(0.062); g.position.fromBufferAttribute(a, b).addScaledVector(n, 0.002); g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), n); this.gruda('Spine2', g); }
    const H = new THREE.Group(); H.scale.setScalar(CABECA); this.cab.add(H); const vidro = new THREE.ExtrudeGeometry(s, {depth: 0.13, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.028, bevelSegments: 6, curveSegments: 40}); vidro.translate(0, 0, -0.065); const vd = malha(vidro, new THREE.MeshPhysicalMaterial({color: '#0a0b12', roughness: 0.14, specularIntensity: 0.22})); vd.receiveShadow = false; H.add(vd);
    this.rosto = new THREE.MeshStandardMaterial({color: '#000', emissive: new THREE.Color(cor).lerp(new THREE.Color('#ffffff'), 0.5), emissiveIntensity: 2.2});
    const pts = s.getSpacedPoints(90).map((p) => new THREE.Vector3(p.x * 0.97, p.y * 0.97, 0)), curva = new THREE.CatmullRomCurve3(pts.slice(0, -1), true); for (const z of [0.098, -0.098]) { const n = new THREE.Mesh(new THREE.TubeGeometry(curva, 120, 0.0095, 10, true), this.neonM); n.position.z = z; H.add(n); }
    if (id === 'astra') { const an = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.007, 10, 90), this.neonM); an.rotation.set(Math.PI / 2 - 0.32, 0.22, 0); H.add(an); }
    for (const l of [1, -1]) { const o = new THREE.Mesh(new THREE.CapsuleGeometry(0.021, 0.042, 8, 16), this.rosto); o.position.set(l * 0.075, 0.035, 0.106); o.scale.z = 0.3; H.add(o); this.olhos.push(o); }
    /* halo: o contorno desfocado, somado por cima do vidro */ const lado = 0.96, tx = pinta(512, 512, (k) => { k.translate(256, 256); k.scale(512 / lado, -512 / lado); k.lineJoin = 'round'; const traca = () => { k.beginPath(); pts.forEach((p, i) => (i ? k.lineTo(p.x, p.y) : k.moveTo(p.x, p.y))); k.closePath(); }; for (let i = 0; i < 44; i++) { k.strokeStyle = cor; k.globalAlpha = 0.0085 + 0.012 * (i / 43) ** 2; k.lineWidth = lerp(0.23, 0.024, (i / 43) ** 0.8); traca(); k.stroke(); } });
    this.halo = new THREE.MeshBasicMaterial({map: tx, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false}); const hl = new THREE.Mesh(new THREE.PlaneGeometry(lado, lado), this.halo); hl.position.z = 0.1045; hl.renderOrder = 3; H.add(hl);
    for (let i = 0; i < 7; i++) { const b = new THREE.Mesh(caixa(0.0125, 0.02, 0.006), this.rosto); b.position.set((i - 3) * 0.0195, -0.085, 0.106); H.add(b); this.barras.push(b); }
    /* a luz do rosto fica abaixo do queixo: na altura da cabeça ela aparecia refletida no vidro, como uma bochecha */ this.luz = new THREE.PointLight(cor, 0.16, 2.6, 1.8); this.luz.position.set(0, 0.46, 0.46); this.tronco.add(this.luz);
  }
  /** prende um enfeite a um osso; as posições são as do corpo em repouso */
  private gruda(osso: string, o: THREE.Object3D) { const g = new THREE.Group(); g.add(o); this.corpo.g.add(g); this.presos.push({o: this.M.ix[osso], g}); }
  /** troca de patrão: avental e boné passam para a cor da outra marca */
  uniforme(q: Marca) { for (const m of this.panos) m.material = tecidoAvental(q); for (const m of this.bones) m.material = tecidoBone(q); }
  /** pendura um objeto na mão: 'pinca' entre o polegar e o indicador (o objeto desce em -y a partir da borda), 'bandeja' deitado na palma (o objeto cresce em +y) */
  pega(l: 1 | -1, o: THREE.Object3D, modo: 'pinca' | 'bandeja') { const a = new THREE.Group(), S = this.M.lados[l > 0 ? 0 : 1]; if (modo === 'pinca') { a.position.copy(S.pinca); a.rotation.x = -1.2967; } else a.position.set(0, 0.06, S.palma + 0.002); const gancho = new THREE.Group(); gancho.add(o); a.add(gancho); (l > 0 ? this.maoE : this.maoD).add(a); return gancho; }
  /** prende um objeto montado no espaço do tronco, já no lugar em que esta mão (pulso W, dedos d, palma p) o segura */
  prende(l: 1 | -1, W: Vec, d: Vec, p: Vec, o: THREE.Object3D) { const [x, y, z] = eixos(d, p), a = new THREE.Group(), S = this.M.lados[l > 0 ? 0 : 1]; o.applyMatrix4(new THREE.Matrix4().makeBasis(x, y, z).setPosition(...W).invert()); a.position.copy(S.punho).sub(new THREE.Vector3(0, 0.082, 0.036)); a.add(o); (l > 0 ? this.maoE : this.maoD).add(a); }
  /** E e D são pontos do pulso no espaço do tronco (x para a esquerda dela, y a partir da cintura, z para a frente) */
  aplica(p: Pose, t: number) {
    const {corpo: c, M, s} = this, R = new THREE.Quaternion().setFromEuler(new THREE.Euler(p.inclina ?? 0, p.torce ?? 0, 0, 'YXZ')), k = p.passo ?? 0, an = p.andar ?? (M.fem ? 'f_anda' : 'm_anda'); this.raiz.position.set(p.x, p.y ?? 0, p.z); this.raiz.rotation.y = p.gira; this.tronco.quaternion.copy(R);
    c.base(p.corpo ? {jeito: 'vai' as Jeito, ...p.corpo} : {id: this.jeito, t: t + s * 2.3, jeito: 'vai'}, p.por ? {jeito: 'vai' as Jeito, ...p.por} : undefined, p.por?.k ?? 0, k > 0.001 ? {id: an, t: ((p.anda ?? 0) / passada(an)) * duraGesto(an), jeito: 'gira', k} : undefined); c.dobra(R);
    const E = new THREE.Quaternion().setFromEuler(new THREE.Euler((p.cabX ?? 0) + onda(t, s + 1) * 0.008 - (p.boca ?? 0) * 0.04, (p.cabY ?? 0) + onda(t * 0.8, s + 2) * 0.012, (p.cabZ ?? 0) + onda(t * 0.6, s + 5) * 0.008, 'YXZ')); c.cabeca(E, p.vida ?? (this.h ? 0.55 : 0.4), this.h ? rosto(p, t, s) : quieto);
    for (const i of [0, 1] as const) { const l = i ? -1 : 1, W = i ? p.D : p.E, d = i ? p.dD : p.dE, longe = Math.hypot(W[0] - l * 0.25, W[1] + 0.03, W[2] - 0.09), w = (i ? p.pesoD : p.pesoE) ?? macio(longe, 0.015, 0.13) * (d ? 1 : 1 - k); c.braco(i, {W: c.dentro(V(W).applyQuaternion(R).add(this.tronco.position)), d, p: i ? p.pD : p.pE, peso: w, modo: (i ? p.mD : p.mE) ?? 'solta', fecha: (i ? p.fechaD : p.fechaE) ?? 0.35}); }
    c.grava(); c.quadroMao(0, this.maoE.position, this.maoE.quaternion); c.quadroMao(1, this.maoD.position, this.maoD.quaternion); c.fora(this.cab.position.copy(this.centro).applyQuaternion(c.H).add(c.P[M.ix.Head])); this.cab.quaternion.copy(c.H); for (const x of this.presos) { x.g.quaternion.copy(c.G[x.o]).multiply(M.G0[x.o].clone().invert()); x.g.position.copy(M.P0[x.o]).applyQuaternion(x.g.quaternion).negate().add(c.P[x.o]); }
    if (this.h) return;
    const ciclo = 3.1 + rnd(s) * 1.2, f = (t + s) % ciclo, pisca = f < 0.16 && !p.fixa ? Math.abs(f / 0.08 - 1) : 1, ab = (p.olho ?? 1) * lerp(0.08, 1, pisca), ra = p.raiva ?? 0, tr = p.triste ?? 0;
    this.olhos.forEach((o, i) => { const l = i ? -1 : 1; o.scale.set(1 + (1 - ab) * 0.25, Math.max(0.12, ab), 0.3); o.rotation.z = l * (tr * 0.5 - ra * 0.62); o.position.x = l * 0.075 + (p.olhaX ?? 0) * 0.03; o.position.y = 0.035 + (p.olhaY ?? 0) * 0.03; });
    this.barras.forEach((b, i) => { const j = i - 3, v = p.boca ?? 0, a = v * (0.55 + 0.45 * Math.abs(Math.sin(t * 17 + i * 1.9))) * (1 - Math.abs(j) * 0.13); b.scale.y = 0.42 + a * 4.4; b.position.y = -0.085 + ((p.sorri ?? 0) - tr * 0.7) * j * j * 0.0028; });
    const ac = p.aceso ?? 1; this.neonM.emissiveIntensity = ac * (1 + (p.boca ?? 0) * 0.35); this.halo.opacity = 0.85 * ac * (1 + (p.boca ?? 0) * 0.3); this.rosto.emissiveIntensity = 2.2 * ac; this.luz.intensity = 0.16 * ac * (1 + (p.boca ?? 0) * 0.6);
  }
}
export const placaTexto = (tx: string[], l: number, a: number, fundo: string, tinta: string, tam: number, fonte = 'Poppins') => pinta(l, a, (c) => { c.fillStyle = fundo; c.fillRect(0, 0, l, a); c.fillStyle = tinta; c.textAlign = 'center'; c.textBaseline = 'middle'; tx.forEach((s, i) => { c.font = `900 ${tam}px ${fonte}`; c.fillText(s, l / 2, (a * (i + 1)) / (tx.length + 1)); }); });
