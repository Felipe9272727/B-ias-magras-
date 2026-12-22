// O mundo 3D do churrasco: monta a laje, os bonecos das duas partidas e as partículas uma vez e, a cada quadro, obedece à direção.
import * as THREE from 'three';
import {Boneco, IDS} from './atores';
import {Direcao, GENTE, PoseX} from './direcao';
import {OBJ, vestir} from './disfarce';
import {Cenario} from './laje';
import {clamp, grupo, noLugar, rnd} from './massa';
import {Palco} from './palco';
import {estadoEm} from './tempo';

export const montaFilme = (p: Palco, D: Direcao) => {
  const cen = new Cenario(); p.cena.add(cen.g); const bon: Record<string, Boneco>[] = [{}, {}]; for (const parte of [0, 1]) for (const id of GENTE) { if (parte === 0 ? id === 'felipe' : id === 'deepseek') continue; const b = vestir(new Boneco(id), parte + 1); bon[parte][id] = b; b.raiz.visible = false; p.cena.add(b.raiz); }
  const M = 640, inst = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.5}), M); inst.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(M * 3), 3); inst.frustumCulled = false; inst.castShadow = false; p.cena.add(inst); const o3 = new THREE.Object3D(), cor = new THREE.Color();
  const nasMaos: Record<string, THREE.Object3D> = {}; const mostraMao = (b: Boneco, parte: number, l: 'E' | 'D', nome: string | null) => { const g = l === 'E' ? b.maoE : b.maoD; for (const c of g.children) if (c.userData.obj) c.visible = c.userData.obj === nome; b.cheia[l] = !!nome; if (!nome) return; const k = `${parte}${b.id}${l}${nome}`; if (!nasMaos[k]) { const o = grupo(OBJ[nome]()); o.userData.obj = nome; nasMaos[k] = o; g.add(o); } };
  return (t: number) => {
    const e = estadoEm(t), l = D.luz(t); p.ilumina(l, t); cen.aplica(t, {hora: l.hora, ondas: D.ondas, alarme: e.alarme, det: '1'});
    for (const parte of [0, 1]) for (const id of Object.keys(bon[parte])) { const b = bon[parte][id]; b.raiz.visible = false; if (parte !== e.parte - 1) continue; const a = D.A[id]; if (a.lugar.em(t)[1] < -5) continue; const q: PoseX = a.pose(t); q.tam = a.tam.em(t)[0]; b.raiz.visible = true; b.aplica(q, t); mostraMao(b, parte, 'E', q.segE); mostraMao(b, parte, 'D', q.segD); }
    for (const id of GENTE) { const [x, y, z, g, r] = D.cad[id].em(t), c = cen.cadeiras[id]; c.visible = y > -5; if (c.visible) noLugar(c, [x, y, z], [r, g, 0]); }
    let n = 0; for (const j of D.jorros) { const u = t - j.t; if (u < 0 || u > j.dur) continue; for (let i = 0; i < j.n && n < M; i++, n++) { const s = j.s + i * 1.37; const a = rnd(s) * 6.283, v = j.vel * (0.35 + rnd(s + 1) * 0.65) * j.abre; const w = j.paira ?? 0; const ar = w ? (1 - Math.exp(-2.6 * u)) / 2.6 : u; o3.position.set(j.p[0] + Math.cos(a) * v * ar + w * Math.sin(u * 3 + s) * 0.08, Math.max(0.012, j.p[1] + j.sobe * (0.4 + rnd(s + 2) * 0.6) * ar - (w ? w * u * (0.5 + rnd(s + 5) * 0.5) : j.g * u * u * 0.5)), j.p[2] + Math.sin(a) * v * ar); o3.rotation.set(u * 9 * rnd(s + 3), u * 7 * rnd(s + 4), 0); const k = j.tam * (0.6 + rnd(s + 6) * 0.8) * clamp((j.dur - u) / 0.25); o3.scale.set(k, w > 0.1 ? k * 0.25 : k, k); o3.updateMatrix(); inst.setMatrixAt(n, o3.matrix); inst.setColorAt(n, cor.set(j.cor[i % j.cor.length]).multiplyScalar(j.luz ?? 1)); } } inst.count = n; inst.visible = n > 0; if (n) { inst.instanceMatrix.needsUpdate = true; inst.instanceColor!.needsUpdate = true; }
    p.desenha(D.camera(t), t, D.raio(t));
  };
};
void IDS;
