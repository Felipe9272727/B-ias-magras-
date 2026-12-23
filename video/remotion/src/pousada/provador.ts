// Provador: o elenco todo no saguão da pousada, em fila, e um retrato de cada um com expressões.
import * as THREE from 'three';
import {montaCasarao} from './casarao';
import {Cara, Gente, Pose} from './corpo';
import {ELENCO} from './elenco';
import {G as GESTOS, postura} from './gestos';
import {Palco, tinta} from './palco';
export const NOMES = ['fugitivo', 'atriz', 'professor', 'cozinheiro', 'dona', 'magico', 'aviadora', 'hospede', 'dono', 'vulto'];
export const CARAS: Cara[] = [{}, {riso: 1, boca: 0.7, olho: 1.05}, {olho: 1.6, boca: 1, sobr: 1}, {brava: 1, olho: 0.95, boca: 0.25}, {riso: 0.8, mira: [0.9, 0]}, {olho: 0.75, mira: [-0.8, -0.1], sobr: 0.5}];
/** t inteiro: 0 e 1 = fila de frente e de costas; 10*i + c + 10 = retrato do i com a cara c */
export const montaElenco = (p: Palco) => {
  const mat = tinta(); const casa = new THREE.Mesh(montaCasarao(), mat); casa.receiveShadow = casa.castShadow = true; casa.frustumCulled = false; p.cena.add(casa); const G = NOMES.map((n, i) => { const g = new Gente(ELENCO[n], mat, i + 1); g.raiz.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.castShadow = o.receiveShadow = true; }); p.cena.add(g.raiz); if (n === 'vulto') g.pupilas.forEach((x) => (x.visible = false)); return g; }); const longe = new THREE.Vector3(0, -50, 0);
  return (t: number) => {
    if (t > 199.5) { // folha de gestos: quatro por vez, cada um em quem costuma fazer
      const pg = Math.floor(t - 200 + 0.01), L = Object.keys(GESTOS).slice(pg * 4, pg * 4 + 4), QUEM = ['atriz', 'professor', 'cozinheiro', 'aviadora']; G.forEach((g) => (g.raiz.visible = false)); L.forEach((n, i) => { const g = G[NOMES.indexOf(QUEM[i])], x = (i - 1.5) * 1.12, gi = [0.35, -0.3, 0.3, -0.35][i], u = 1.3, po = postura((s) => ({q: 'x', T: s, t: s, ordem: {t: 0, n}}), u, 0.5); g.raiz.visible = true; g.aplica(new Pose().de('Idle_Loop', 0.4 + i), [x, 0, 0.3], gi, {inclina: po.lean, tomba: po.lado, vira: po.cab}, 0.9); for (const l of ['L', 'R'] as const) { const m = po[l]; if (!m.k) continue; const bz = m.p[1] > 0.95 && m.p[1] < 1.5 && m.p[2] > 0.1 ? ELENCO[QUEM[i]].barriga ?? 0 : 0, si = l === 'R' ? -1 : 1, w = (v: [number, number, number]) => new THREE.Vector3(si * v[0], v[1], v[2]).transformDirection(g.raiz.matrixWorld); g.braco(l, new THREE.Vector3(si * m.p[0] * (0.6 + 0.4 * ELENCO[QUEM[i]].largo), m.p[1], m.p[2] + bz).applyMatrix4(g.raiz.matrixWorld), gi, m.k, {d: w(m.d), n: w(m.n), cot: m.c, sobe: po.om}); g.dedos(l, m.f, m.k); } });
      p.cam.position.set(0, 1.5, 3.55); p.cam.lookAt(0, 1.32, 0); p.cam.fov = 38; p.cam.updateProjectionMatrix(); p.desenha({raio: 0, frente: 99, choque: 0, escuro: 0, lanterna: 0, luar: 1, cheia: 0.62, de: longe, para: longe.clone().setX(1)}, 1.3); return; }
    const f = Math.floor(t + 0.01), fila = f < 10; G.forEach((g, i) => { g.raiz.visible = fila || Math.floor(f / 10) - 1 === i; if (fila) g.aplica(new Pose().de(['Idle_Loop', 'Idle_Talking_Loop', 'Idle_Torch_Loop'][i % 3], 0.4 + i * 0.2), [((i % 5) - 2) * 0.86 + (i < 5 ? 0 : 0.43), 0, i < 5 ? -0.35 : -1.5], f === 1 ? Math.PI : 0, {riso: i % 3 === 1 ? 1 : 0}, 0.9); else if (g.raiz.visible) g.aplica(new Pose().de('Idle_Talking_Loop', 0.8), [0.4, 0, 0.6], 0.32, CARAS[f % 10], 0.9); });
    if (fila) { p.cam.position.set(0.15, 1.75, 3.0); p.cam.lookAt(0.15, 0.98, -0.8); p.cam.fov = 43; } else { const h = G[Math.floor(f / 10) - 1].no('head').y + 0.1; p.cam.position.set(0.55, h + 0.06, 2.55); p.cam.lookAt(0.4, h - 0.13, 0.6); p.cam.fov = 34; } p.cam.updateProjectionMatrix(); p.desenha({raio: 0, frente: 99, choque: 0, escuro: 0, lanterna: 0, luar: 1, cheia: 0.62, de: longe, para: longe.clone().setX(1)}, 1.3);
  };
};
