// O mundo 3D de O VASO DA MÃE: monta a sala e a família uma vez e, a cada quadro, obedece à direção.
import * as THREE from 'three';
import {Boneco} from './atores';
import {Direcao, GENTE} from './direcao';
import {Cozinha} from './cozinha';
import {Dentuco} from './dentuco';
import {Quarto} from './quarto';
import {Quebra} from './louca';
import {clamp, noLugar, rnd, Vec} from './massa';
import {OBJ} from './objetos';
import {Palco} from './palco';
import {PRATELEIRA, Sala} from './sala';
const PEGA: Record<string, [Vec, Vec, number]> = {etiqueta: [[0, -0.1, 0.05], [0, 0.0, 0], 1.5], esfregao: [[0, -0.05, 0.05], [0, 0, 0], 1], esponja: [[0, -0.09, 0.04], [0, 0, 0], 1.1], almofada: [[0, -0.2, 0.05], [0, 0, 0], 1], pastel: [[0, -0.11, 0.06], [0, Math.PI, 0.5], 1], caco: [[0, -0.09, 0.02], [0, Math.PI + 0.25, 0.3], 0.95], biscoito: [[0, -0.1, 0.05], [0, 0.4, 0.3], 1.25], suco: [[0, -0.075, 0.075], [0, 0, 0], 1.15]};
export const montaFilme = (p: Palco, D: Direcao) => {
  const sala = new Sala(), coz = new Cozinha(), qua = new Quarto(), den = new Dentuco(); p.cena.add(sala.g, coz.g, qua.g, den.g); const bon: Record<string, Boneco> = {}; for (const id of GENTE) { const b = new Boneco(id).compacta(); b.raiz.visible = false; bon[id] = b; p.cena.add(b.raiz); }
  const livro = noLugar(OBJ.livro(), [0.02, 0.43, 0.42], [-0.15, 0.08, 0]); bon.glm.corpo.add(livro);
  const mao: Record<string, THREE.Object3D> = {}; const segura = (b: Boneco, l: 'E' | 'D', nome: string | null) => { for (const k of Object.keys(mao)) if (k.startsWith(b.id + l)) mao[k].visible = k === b.id + l + nome; b.cheia[l] = !!nome; if (!nome || !PEGA[nome] || mao[b.id + l + nome]) return; const [q, r, e] = PEGA[nome]; const o = noLugar(OBJ[nome](), q, r, e); mao[b.id + l + nome] = o; (l === 'E' ? b.maoE : b.maoD).add(o); };
  const coisas: Record<string, THREE.Object3D> = {}; for (const c of D.coisas) if (!coisas[c.id]) { const o = OBJ[c.nome](); coisas[c.id] = o; p.cena.add(o); }
  const M = 400, inst = new THREE.InstancedMesh(new THREE.TetrahedronGeometry(1, 0), new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.3, flatShading: true}), M); inst.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(M * 3), 3); inst.frustumCulled = false; inst.castShadow = true; p.cena.add(inst); const o3 = new THREE.Object3D(), cor = new THREE.Color();
  const quebra = new Quebra([0, PRATELEIRA[1] + 0.012, PRATELEIRA[2] + 0.05], 1.12, PRATELEIRA[1] + 0.012); p.cena.add(quebra.g);
  return (t: number) => {
    const lo = D.local.em(t), naSala = lo === 'sala', ev = D.vaso.em(t); sala.g.visible = naSala; coz.g.visible = lo === 'cozinha'; qua.g.visible = lo === 'quarto'; if (coz.g.visible) { const z = D.coz.em(t); coz.aplica(t, {gel: z[0], forno: z[1], pia: z[2], farelo: z[3], espuma: z[4], noite: D.noite.em(t), luz: D.noite.em(t) && D.luz(t).focoF < 0.5 ? 0.03 : 1}); } const dn = D.dentuco.em(t); den.g.visible = !!dn; if (dn) { noLugar(den.g, dn.p, [0, dn.g ?? 0, 0], dn.e ?? 1); den.aplica(t, dn.n, t - D.dentuco.desde(t), D.dentVivo.em(t)[0]); } const pv = D.provas.em(t); coz.caco.visible = pv >= 1; coz.bola.visible = pv >= 2;
    p.ilumina(D.luz(t), t); if (naSala) sala.aplica(t, {porta: D.porta.em(t)[0], colado: ev === 'colado' ? 1 : 0, tv: 1, vaso: ev !== 'quebra' && ev !== 'nada', caco: D.caco.em(t)[0], gira: D.giraVaso.em(t)[0], noite: D.noite.em(t), bag: D.bag.em(t)}); quebra.g.visible = naSala && ev === 'quebra'; if (quebra.g.visible) quebra.em(t - D.vaso.desde(t));
    const noAr = D.retratado(t); for (const id of GENTE) { const b = bon[id], a = D.A[id]; b.raiz.visible = a.lugar.em(t)[1] > -5 && !D.vazio.em(t) && !(id === 'luna' && noAr === 'qwen'); /* no close do goleiro ela só apareceria cortada pela borda */ if (!b.raiz.visible) continue; const q = a.pose(t); q.tam = 1; b.aplica(q, t); segura(b, 'D', q.segD); segura(b, 'E', q.segE); }
    for (const id of Object.keys(coisas)) { const c = D.coisas.find((x) => x.id === id && t >= x.t0 && t < x.t1), e = c?.f(t - c.t0, t); coisas[id].visible = !!e; if (e) noLugar(coisas[id], e.p, e.r ?? [0, 0, 0], e.s ?? 1); }
    let n = 0; for (const j of D.jorros) { const u = t - j.t; if (u < 0 || u > j.dur) continue; for (let i = 0; i < j.n && n < M; i++) { const s = j.s + i * 1.37, a = rnd(s) * 6.283, v = j.vel * (0.25 + rnd(s + 1) * 0.75), k = j.tam * (0.5 + rnd(s + 6)) * clamp((j.dur - u) / 0.25); const dz = Math.sin(a) * v; o3.position.set(j.p[0] + Math.cos(a) * v * u, Math.max(0.012, j.p[1] + j.sobe * (rnd(s + 2) - 0.25) * u - j.g * u * u * 0.5), j.p[2] + (dz < 0 ? -dz * 0.8 : dz) * u); o3.rotation.set(s * 3 + u * 9 * (rnd(s + 3) - 0.5), s + u * 11 * (rnd(s + 4) - 0.5), s * 2); o3.scale.set(k, k * 0.35, k * 0.9); o3.updateMatrix(); inst.setMatrixAt(n, o3.matrix); inst.setColorAt(n++, cor.set(j.cor[i % j.cor.length])); } } inst.count = n; inst.visible = n > 0; inst.instanceMatrix.needsUpdate = true; inst.instanceColor!.needsUpdate = true;
    p.desenha(D.camera(t), t, D.raio(t));
  };
};
