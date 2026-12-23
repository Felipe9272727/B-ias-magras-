// Teste da escada na casa fechada: desce correndo, o vulto desce devagar, os dois sobem, e um passeio pelos cômodos.
import * as THREE from 'three';
import {DENTRO, FOGO, LUZES, montaCasarao, PISO2} from './casarao';
import {ELENCO} from './elenco';
import {pertoDe} from './coreografia';
import {BRACO_D, BRACO_E, Gente, PONTOS, Pose} from './corpo';
import {clamp, lerp, matriz, Obra, PAD, rampa, V3} from './obra';
import {Palco, tinta} from './palco';
import {anda, Andar, corrimaoEm, ESC, inclinaEm, Plano, X1} from './passada';
export const DUR_E = 20, CFG = {lamp: LUZES, fogo: FOGO, dentro: DENTRO};
export const CORTES = [5.5, 9.6, 14, 16, 18]; const T = ESC.topo, alt = (n: string) => ELENCO[n].alt;
/** todas as andanças do teste, com cada pisada marcada */
export const ANDANCAS = {
  desce: new Andar(new Plano(-0.1).chao([[-6.4, 0], [-4, 0], [-2.95, -0.9], [-2.9, -2.6], [-1.92, -3.3]], T, 0.8, 0.185).escada(2, 12, 2, 0.19, 0.885).salto([3.15, 0, -3.15], 0.4).chao([[3.15, -3.15], [3.2, -1.8], [1.2, 0.3], [-1.8, 1.0], [-4, 1.0], [-7, 1.6]], 0, 0.8, 0.185), alt('fugitivo'), 0.42, true),
  espreita: new Andar(new Plano(3.9).chao([[-2.9, -2.2], [-2.6, -2.9], [-1.93, -2.98]], T, 0.5, 0.5, 'anda').escada(1, 15, 1, 0.5, 0.955, -2.98).chao([[2.96, -2.98], [3.3, -2.7], [3.2, -1.4]], 0, 0.55, 0.5, 'anda'), alt('vulto'), 0.62, false),
  sobe: new Andar(new Plano(9.2).chao([[-1.8, 0.8], [1.2, 0.3], [3.1, -1.6], [3.15, -3.15]], 0, 0.8, 0.18).escada(14, 2, 2, 0.2, 0.9).chao([[-1.29, -3.3], [-2.5, -3.1], [-2.95, -1.6], [-4, 0], [-6.6, 0.2], [-8.2, 0.9]], T, 0.8, 0.18), alt('fugitivo'), 0.42, true),
  persegue: new Andar(new Plano(9.3).chao([[-4.9, 1.0], [-2.4, 0.9], [1.2, 0.3], [3.1, -1.6], [3.15, -3.15]], 0, 0.95, 0.225).escada(14, 2, 2, 0.225, 0.9).chao([[-1.29, -3.3], [-2.5, -3.1], [-2.95, -1.6], [-4, 0], [-6.6, 0.2]], T, 0.95, 0.225), alt('vulto'), 0.42, true),
  dona: new Andar(new Plano(13.4).chao([[-9.2, -1.2], [-8.4, -2.0], [-7.2, -2.35], [-6.1, -1.5]], 0, 0.42, 0.45, 'anda'), alt('dona'), 0.62, false),
  cozinheiro: new Andar(new Plano(15.4).chao([[6, -2.4], [7.4, -2.2], [9.3, -1.4], [9.5, 0.4]], 0, 0.55, 0.42, 'anda'), alt('cozinheiro'), 0.62, false),
};
const A = ANDANCAS;
type Vista = {p: V3; a: V3; f: number}; const mira = (x: Andar, t: number, dy = 0.15): V3 => { const o = [0, 0, 0]; let w = 0; for (let i = -6; i <= 6; i++) { const q = x.quadril(clamp(t + i * 0.05, x.ini, x.fim)), k = 7 - Math.abs(i); w += k; for (let e = 0; e < 3; e++) o[e] += q[e] * k; } return [o[0] / w, o[1] / w + dy, o[2] / w]; };
const vista = (t: number): Vista => {
  if (t < CORTES[0]) { const m = mira(A.desce, t), k = rampa(t, 0.4, 4.4); return {p: [lerp(1.0, 0.3, k), lerp(4.7, 1.55, rampa(t, 0.5, 2.9)), 1.95], a: m, f: lerp(46, 50, rampa(t, 2.2, 3.6))}; }
  if (t < CORTES[1]) { const m = mira(A.espreita, t, 0.08); return {p: [m[0] + 1.7, m[1] - 0.2, -0.35], a: [m[0] + 0.12, m[1], m[2]], f: 47}; }
  if (t < CORTES[2]) { const m = mira(A.sobe, t), n = mira(A.persegue, t), k = rampa(t, 10.4, 12); const s = rampa(t, 9.9, 12.4); return {p: [lerp(-1.5, 1.0, s), lerp(2.5, 4.7, s), 1.9], a: [lerp(m[0], n[0], 0.35 * s), lerp(m[1], n[1], 0.35 * s), lerp(m[2], n[2], 0.35 * s)], f: 48}; }
  if (t < CORTES[3]) { const u = (t - 14) / 2; return {p: [-4.7 - u * 0.5, 1.75, 3.2], a: [-8 + u * 0.3, 1.05, -1.6], f: 52}; }
  if (t < CORTES[4]) { const u = (t - 16) / 2; return {p: [4.8 + u * 0.4, 1.8, 3.1], a: [8 + u * 0.3, 1.0, -1.4], f: 52}; }
  const u = (t - 18) / 2; return {p: [-4.9 - u * 0.4, PISO2 + 1.7, 3.0], a: [-8.2, PISO2 + 0.95, -1.4], f: 52};
};
const maoNoCorrimao = (x: Andar, t: number, lado: 'L' | 'R', frente: number, k: number) => { const q = x.quadril(t), mx = clamp(q[0] + frente, ESC.x0, X1); return {lado, alvo: new THREE.Vector3(mx, corrimaoEm(mx) + 0.1, ESC.z1 - 0.01), k: k * rampa(q[0], ESC.x0 - 0.1, ESC.x0 + 0.35) * (1 - rampa(q[0], X1 - 0.5, X1 - 0.1))}; };
export const montaEscada = (p: Palco) => {
  const mat = tinta(), poe = (g: THREE.BufferGeometry) => { const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; p.cena.add(m); return m; }; poe(montaCasarao());
  const G: Record<string, Gente> = {}; ['fugitivo', 'vulto', 'dona', 'cozinheiro', 'hospede'].forEach((n, i) => { const g = (G[n] = new Gente(ELENCO[n], mat, i + 1)); g.raiz.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.castShadow = o.receiveShadow = true; }); if (g.fita) p.cena.add(g.fita); p.cena.add(g.raiz); }); for (const o of G.vulto.pupilas) o.visible = false; for (const o of G.dona.lentes) o.visible = false;
  const chama = [[-7.7, 0.62, 0], [-7.49, 0.78, 0], [-7.3, 0.56, 0], [-7.6, 0.42, 1], [-7.4, 0.46, 1]].map(([x, a, f]) => { const o = new Obra(), P = Array.from({length: 15}, (_, k) => { const u = k / 14; return new THREE.Vector2(Math.max(0.0005, (f ? 0.085 : 0.135) * (u < 0.28 ? Math.sin((u / 0.28) * Math.PI * 0.5) : Math.pow(1 - (u - 0.28) / 0.72, 1.3))), u * a); }); o.poe(new THREE.LatheGeometry(P, 16), f ? '#ffd84f' : '#ff7426', {pad: PAD.luz, m: matriz([0, 0, 0], [0, 0, 0], [1, 1, 0.35])}); const m = poe(o.geo()); m.castShadow = false; m.position.set(x, 0.05, -3.33 + f * 0.05); return m; });
  const fita = (g: Gente, x: Andar, t: number) => { const a = x.quadril(t - 0.07), b = x.quadril(t), gi = x.rumo(t), vel = clamp(Math.hypot(b[0] - a[0], (b[1] - a[1]) * 0.5, b[2] - a[2]) / 0.07 / 4.2), n = g.no('neck', [0, 0.03, -0.075]); const tr = new THREE.Vector3(-Math.sin(gi), 0, -Math.cos(gi)), la = new THREE.Vector3(Math.cos(gi), 0, -Math.sin(gi)), pts = [n.clone()]; for (let i = 0; i < PONTOS - 1; i++) { const q = pts[i].clone().addScaledVector(tr, 0.066 * (0.1 + 0.88 * vel)).addScaledVector(la, Math.sin(t * 15 - i * 0.72) * vel * 0.0085 * (i + 1)); q.y += -0.066 * Math.sqrt(Math.max(0.04, 1 - vel * 0.98)) + Math.cos(t * 13 - i * 0.7) * 0.022 * vel; pts.push(q); } g.pano(pts, la); };
  const longe = new THREE.Vector3(0, -50, 0);
  return (t: number) => {
    const v = vista(t); p.cam.position.set(...v.p); p.cam.lookAt(...v.a); p.cam.fov = v.f; p.cam.updateProjectionMatrix(); const ver = (n: string, s: boolean) => { G[n].raiz.visible = s; if (G[n].fita) G[n].fita!.visible = s; }; const [c0, c1, c2, c3, c4] = CORTES;
    const hD = t < c0, hS = t >= c1 && t < c2; ver('fugitivo', hD || hS); if (hD || hS) { const x = hD ? A.desce : A.sobe, tq = clamp(t, x.ini + 0.02, x.fim - 0.02), salto = hD ? pertoDe(t, 3.02, 3.5, 0.12) : 0; const olha = hD ? 0.9 * pertoDe(t, 3.7, 4.4, 0.2) : 0.9 * pertoDe(t, 10.9, 11.5, 0.18); anda(G.fugitivo, x, tq, 'Sprint_Loop', {inclina: inclinaEm(x, tq), olho: 1.35, boca: 0.45 + 0.2 * Math.sin(t * 7), sobr: 0.8, vira: [olha, 0.04], mira: [olha * 0.7, 0]}, {mexe: (P) => { if (salto) P.com(new Pose().de('Jump_Loop', t), salto * 0.85, [...BRACO_D, ...BRACO_E]); }}); fita(G.fugitivo, x, tq); }
    const vE = t >= c0 && t < c1, vP = t >= c1 && t < c2; ver('vulto', vE || vP); if (vE || vP) { const x = vE ? A.espreita : A.persegue, tq = clamp(t, x.ini + 0.02, x.fim - 0.02); anda(G.vulto, x, tq, vE ? 'Walk_Formal_Loop' : 'Jog_Fwd_Loop', {olho: 0.7, inclina: inclinaEm(x, tq), vira: [vE ? 0.25 * Math.sin(t * 0.9) : 0, vE ? -0.12 : 0]}, vE ? {mao: maoNoCorrimao(x, tq, 'R', 0.2, 1)} : {mexe: (P) => P.com(new Pose().de('Push_Loop', 0.4 + Math.sin(t * 9) * 0.2), 0.6, [...BRACO_D, ...BRACO_E])}); fita(G.vulto, x, tq); }
    ver('dona', t >= c2 && t < c3); if (G.dona.raiz.visible) anda(G.dona, A.dona, clamp(t, A.dona.ini + 0.02, A.dona.fim), 'Walk_Loop', {riso: 1, inclina: 0.1, vira: [0.35, 0]}); ver('cozinheiro', t >= c3 && t < c4); if (G.cozinheiro.raiz.visible) anda(G.cozinheiro, A.cozinheiro, clamp(t, A.cozinheiro.ini + 0.02, A.cozinheiro.fim), 'Walk_Loop', {inclina: 0.04, vira: [0.3 * Math.sin(t * 2), 0]});
    ver('hospede', t >= c4); if (t >= c4) G.hospede.aplica(new Pose().de('Dance_Loop', t), [-7.4, PISO2 + 0.02, 0], 0.6 + Math.sin(t * 1.3) * 0.4, {riso: 1}, t);
    chama.forEach((m, i) => { m.scale.set(1 + 0.08 * Math.sin(t * 7 + i), 0.86 + 0.2 * Math.sin(t * (9 + i * 2.3) + i * 2), 1); m.rotation.z = 0.13 * Math.sin(t * (5 + i * 1.1) + i * 1.7); });
    p.desenha({raio: 0, frente: 99, choque: 0, escuro: 1 - rampa(t, 0, 0.25), lanterna: 0, luar: 1, cheia: 0.62, de: longe, para: longe.clone().setX(1)}, t);
  };
};
