// O mundo 3D de O VASO DA MÃE: monta os cômodos e a família uma vez e, a cada quadro, obedece à direção.
import * as THREE from 'three';
import {Boneco} from './atores';
import {Cozinha} from './cozinha';
import {Dentuco} from './dentuco';
import {Direcao, GENTE, Jorro} from './direcao';
import {Quebra} from './louca';
import {clamp, noLugar, rnd, Vec} from './massa';
import {OBJ} from './objetos';
import {Palco} from './palco';
import {centroPega, Pegada, pegadaDe, PINCA} from './pegada';
import {Quarto} from './quarto';
import {PRATELEIRA, Sala} from './sala';
import {cenaEm} from './tempo';
const CIMA = new THREE.Vector3(0, 1, 0);
/** cada coisa na mão nasce uma vez, no lugar exato onde os dedos apertam */
const maos = () => {
  const preso: Record<string, {g: THREE.Group; p: Pegada}> = {}, q = new THREE.Quaternion(), r = new THREE.Quaternion();
  return (b: Boneco, l: 'E' | 'D', nome: string | null, giro: number) => {
    const eu = `${b.id}${l}|`, k = eu + nome; for (const c of Object.keys(preso)) if (c.startsWith(eu)) preso[c].g.visible = c === k;
    const p = nome ? pegadaDe(nome, b.escala) : null; if (!nome || !p) return; const mao = l === 'E' ? b.maoE : b.maoD;
    if (!preso[k]) {
      const g = new THREE.Group(), o = OBJ[nome](), [a, f] = centroPega(p, b.garra); o.scale.setScalar(p.e);
      if (p.tipo === 'cabo') { o.position.y = p.sobe ?? 0; if (p.vira) o.rotation.x = Math.PI; } else if (p.tipo === 'pinca') g.rotation.set(Math.PI + PINCA, 0, p.gira ?? 0); else g.rotation.x = p.vira ? -Math.PI / 2 : Math.PI / 2;
      g.add(o); g.position.set(0, -a - (b.garra > 1 ? 0.02 : 0), -f); mao.add(g); preso[k] = {g, p};
    }
    // copo não derrama: fica em pé na sala, não importa o que o braço faça
    if (p.tipo === 'cabo' && p.empe) preso[k].g.quaternion.copy(mao.getWorldQuaternion(q).invert()).multiply(r.setFromAxisAngle(CIMA, giro));
  };
};
const MAX = 400, O3 = new THREE.Object3D(), COR = new THREE.Color();
/** farelo, caco, gota e pena: uma malha só para cada formato */
const particulas = (p: Palco) => {
  const nova = (g: THREE.BufferGeometry, m: THREE.Material) => { const i = new THREE.InstancedMesh(g, m, MAX); i.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3), 3); i.frustumCulled = false; i.castShadow = true; p.cena.add(i); return i; };
  const pena = new THREE.SphereGeometry(1, 12, 8); { const a = pena.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i), z = a.getZ(i); a.setXYZ(i, x * 1.35, a.getY(i) * 0.14 + x * x * 0.22, z * 0.42 * (1 - 0.35 * x)); } pena.computeVertexNormals(); }
  const lasca = nova(new THREE.TetrahedronGeometry(1, 0), new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.3, flatShading: true})), pluma = nova(pena, new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.95}));
  const uma = (j: Jorro, P: Vec, i: number, u: number) => {
    const s = j.s + i * 1.37, a = rnd(s) * 6.283, v = j.vel * (0.25 + rnd(s + 1) * 0.75), k = j.tam * (0.5 + rnd(s + 6)) * clamp((j.dur - u) / 0.25), dz = Math.sin(a) * v, z = dz < 0 ? -dz * 0.8 : dz;
    if (j.pena) { const f = (1 - Math.exp(-3.4 * u)) / 3.4, bal = Math.sin(u * 2.6 + s) * 0.07 * clamp(u); O3.position.set(P[0] + Math.cos(a) * v * f * 2.4 + bal, Math.max(0.02 + rnd(s + 7) * 0.012, P[1] + j.sobe * (rnd(s + 2) - 0.1) * f * 2.4 - 0.34 * (0.6 + rnd(s + 5)) * u * clamp(u * 1.6)), P[2] + z * f * 2.4); O3.rotation.set(Math.sin(u * 2.6 + s) * 0.6, s + u * 0.8, Math.cos(u * 2.1 + s) * 0.5); O3.scale.setScalar(k); }
    else { O3.position.set(P[0] + Math.cos(a) * v * u, Math.max(0.012, P[1] + j.sobe * (rnd(s + 2) - 0.25) * u - j.g * u * u * 0.5), P[2] + z * u); O3.rotation.set(s * 3 + u * 9 * (rnd(s + 3) - 0.5), s + u * 11 * (rnd(s + 4) - 0.5), s * 2); O3.scale.set(k, k * 0.35, k * 0.9); }
    O3.updateMatrix(); return COR.set(j.cor[i % j.cor.length]);
  };
  return (J: Jorro[], t: number) => {
    const n = [0, 0], M = [lasca, pluma]; for (const j of J) { const u = t - j.t; if (u < 0 || u > j.dur) continue; const P = typeof j.p === 'function' ? j.p(j.t) : j.p, w = j.pena ? 1 : 0; for (let i = 0; i < j.n && n[w] < MAX; i++) { const c = uma(j, P, i, u); M[w].setMatrixAt(n[w], O3.matrix); M[w].setColorAt(n[w]++, c); } }
    M.forEach((m, w) => { m.count = n[w]; m.visible = n[w] > 0; m.instanceMatrix.needsUpdate = true; m.instanceColor!.needsUpdate = true; });
  };
};
export const montaFilme = (p: Palco, D: Direcao) => {
  const sala = new Sala(), coz = new Cozinha(), qua = new Quarto(), den = new Dentuco(), bon: Record<string, Boneco> = {}, segura = maos(), voa = particulas(p); p.cena.add(sala.g, coz.g, qua.g, den.g); sala.g.name = 'sala'; coz.g.name = 'cozinha'; qua.g.name = 'quarto'; den.g.name = 'dentuco';
  for (const id of GENTE) { const b = new Boneco(id).compacta(); b.raiz.visible = false; b.raiz.name = id; b.raiz.userData.b = b; bon[id] = b; p.cena.add(b.raiz); }
  // a enciclopédia vai no braço, encostada no peito, com a capa para a frente
  const livro = noLugar(OBJ.livro(), [0, 0.4, 0.3], [-0.12, 0, 0]); bon.glm.corpo.add(livro);
  const coisas: Record<string, THREE.Object3D> = {}; for (const c of D.coisas) if (!coisas[c.id]) { const o = c.nome.startsWith('peca') ? den.solta(Number(c.nome.slice(4))) : OBJ[c.nome](); coisas[c.id] = o; o.name = `coisa ${c.id}`; p.cena.add(o); }
  /** vassoura, caixote e vaso velho somem junto com quem está com eles */
  const dono: Record<string, string> = {}; for (const c of D.coisas) { const q = GENTE.find((x) => c.id.endsWith('_' + x)); if (q) dono[c.id] = q; } const sumiu = (id: string, t: number) => { const q = dono[id]; return !!q && D.A[q].lugar.em(t)[1] > -5 && !D.visivel(q, t); };
  const quebra = new Quebra([0, PRATELEIRA[1] + 0.012, PRATELEIRA[2] + 0.05], 1.12, PRATELEIRA[1] + 0.012); p.cena.add(quebra.g); const val = <T,>(v: T | ((t: number) => T), t: number): T => (typeof v === 'function' ? (v as (t: number) => T)(t) : v);
  return (t: number) => {
    const lo = D.local.em(t), naSala = lo === 'sala', ev = D.vaso.em(t), noite = D.noite.em(t); sala.g.visible = naSala; coz.g.visible = lo === 'cozinha'; qua.g.visible = lo === 'quarto'; p.ilumina(D.luz(t), t);
    if (coz.g.visible) { const [gel, forno, pia, farelo, espuma] = D.coz.em(t), pv = D.provas.em(t); coz.aplica(t, {gel, forno, pia, farelo, espuma, noite, luz: noite && D.luz(t).focoF < 0.5 ? 0.03 : 1, pote: D.pote.em(t), banco: D.banco.em(t), cacos: D.cacos.em(t)}); coz.caco.visible = pv >= 1; coz.bola.visible = pv >= 2; coz.carrinho.visible = D.carrinho.em(t); }
    if (naSala) sala.aplica(t, {porta: D.porta.em(t)[0], colado: ev === 'colado' ? 1 : 0, tv: 1, vaso: ev !== 'quebra' && ev !== 'nada', caco: D.caco.em(t)[0], gira: D.giraVaso.em(t)[0], tomba: D.tomba.em(t)[0], noite, bag: D.bag.em(t), bola: val(D.bola.em(t), t), tubo: D.tubo.em(t), dobra: D.dobra.em(t)[0], nicho: D.nicho.em(t)});
    quebra.g.visible = naSala && ev === 'quebra'; if (quebra.g.visible) quebra.em(t - D.vaso.desde(t));
    const dn = D.dentuco.em(t); den.g.visible = !!dn; if (dn) { const r = dn.r ? val(dn.r, t) : [0, dn.g ?? 0, 0] as Vec; noLugar(den.g, val(dn.p, t), r, dn.e ?? 1); den.aplica(t, dn.n, t - D.dentuco.desde(t), D.dentVivo.em(t)[0], D.dentPisca.em(t)[0]); }
    for (const id of GENTE) { const b = bon[id]; b.raiz.visible = D.visivel(id, t); if (!b.raiz.visible) continue; const q = D.A[id].pose(t); q.tam = 1; b.aplica(q, t); segura(b, 'D', q.segD, q.giro); segura(b, 'E', q.segE, q.giro); if (id === 'glm') livro.visible = q.segE === 'livro'; }
    for (const id of Object.keys(coisas)) { const c = D.coisas.find((x) => x.id === id && t >= x.t0 && t < x.t1), e = c && !sumiu(id, t) ? c.f(t - c.t0, t) : null; coisas[id].visible = !!e; if (e) { noLugar(coisas[id], e.p, e.r ?? [0, 0, 0], e.s ?? 1); if (e.q) coisas[id].quaternion.set(...e.q); } }
    const corte = Math.max(D.local.desde(t), cenaEm(t).t0) - 0.03; voa(D.jorros.filter((j) => j.t >= corte), t); p.desenha(D.camera(t), t, D.raio(t));
  };
};
