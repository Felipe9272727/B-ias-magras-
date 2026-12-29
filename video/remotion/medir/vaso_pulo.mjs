// Alguma coisa pula na tela? Anda o filme a 30 quadros por segundo no mundo de verdade e anota mão, cabeça, corpo, objeto ou câmera que dá um tranco no meio de um plano.
// Tranco = a posição muda de um quadro para o outro sem combinar com o quadro anterior (segunda diferença). Corte de câmera zera a conta.
// uso: node vaso_pulo.mjs <pasta js> i n saida.json   (junta: node vaso_pulo.mjs junta arquivos...)
import './natal_dom.mjs'; import fs from 'fs'; import path from 'path'; import * as THREE from 'three';
if (process.argv[2] === 'junta') {
  const L = process.argv.slice(3).flatMap((f) => JSON.parse(fs.readFileSync(f, 'utf8'))).sort((a, b) => a.t - b.t), K = {}, T = [];
  for (const x of L) { const k = `${x.q}|${x.tipo}`, u = K[k]; if (u && x.t - u.t1 < 0.3) { u.t1 = x.t; u.n++; if (x.v > u.v) { u.v = x.v; u.tp = x.t; } } else T.push((K[k] = {...x, t1: x.t, tp: x.t, n: 1})); }
  for (const tipo of ['mao', 'cabeca', 'corpo', 'vira', 'objeto', 'nasce', 'camera', 'punho']) { const E = T.filter((x) => x.tipo === tipo).sort((a, b) => b.v - a.v); console.log(`\n== ${tipo} (${E.length})`); for (const e of E.slice(0, 70)) console.log(`${e.tp.toFixed(2)}  ${e.cena}  ${e.q}  ${e.v.toFixed(2)}${e.n > 1 ? `  (${e.n} quadros)` : ''}`); }
  process.exit(0);
}
const J = path.resolve(process.argv[2]), I = +process.argv[3], N = +process.argv[4]; const {dirige} = await import(J + '/filme.mjs'), {montaFilme} = await import(J + '/mundo.mjs'), {TL, cenaEm} = await import(J + '/tempo.mjs'), {IDS} = await import(J + '/atores.mjs');
const D = dirige(), CEN = new THREE.Scene(), f = montaFilme({cena: CEN, cam: new THREE.PerspectiveCamera(), ilumina() {}, desenha() {}}, D), V3 = THREE.Vector3; CEN.updateMatrixWorld(true); D.camera(0);
const cortes = D.planos.filter((p) => !p.liga).map((p) => p.t), bon = Object.fromEntries(IDS.map((q) => [q, CEN.getObjectByName(q).userData.b])), dt = 1 / 30, S = [], t0 = (TL.dur * I) / N, t1 = (TL.dur * (I + 1)) / N; let ant = {}, ic = cortes.findIndex((c) => c > t0); if (ic < 0) ic = cortes.length;
/** dentro do quadro? (com folga) */
const noQuadro = (P, c) => { const C = new V3(...c.pos), F = new V3(...c.alvo).sub(C).normalize(), R = F.clone().cross(new V3(0, 1, 0)).normalize(), U = R.clone().cross(F), v = P.clone().sub(C), z = v.dot(F), tv = Math.tan((c.fov * Math.PI) / 360); return z > 0.1 && Math.abs(v.dot(R) / z / tv / 1.7778) < 1.02 && v.dot(U) / z / tv < 1.02 && v.dot(U) / z / tv > -1.02; };
for (let k = Math.ceil(t0 / dt); k * dt < t1; k++) {
  const t = k * dt; if (D.vazio.em(t)) { ant = {}; continue; } while (ic < cortes.length && cortes[ic] <= t + 1e-6) { ant = {}; ic++; }
  f(t); CEN.updateMatrixWorld(true); const c = D.camera(t), cena = cenaEm(t).nome, novo = {}, conta = (id, q, tipo, P, lim) => { const u = ant[id], p = P.clone(); novo[id] = {p, v: u ? p.clone().sub(u.p) : null}; if (u?.v) { const a = novo[id].v.clone().sub(u.v).length(); if (a > lim && noQuadro(P, c)) S.push({t: +t.toFixed(3), cena, q, tipo, v: +a.toFixed(3)}); } };
  for (const q of IDS) { const b = bon[q]; if (!b.raiz.visible || D.A[q].lugar.em(t)[1] < -5) continue; const e = D.A[q].escala; conta(q + 'E', q + ' E', 'mao', b.maoE.getWorldPosition(new V3()), 0.13 * e); conta(q + 'D', q + ' D', 'mao', b.maoD.getWorldPosition(new V3()), 0.13 * e); conta(q + 'c', q, 'cabeca', b.cab.localToWorld(new V3(0, 0.25, 0)), 0.06 * e); conta(q + 'r', q, 'corpo', b.raiz.getWorldPosition(new V3()), 0.045); conta(q + 'v', q, 'vira', new V3(0, 0, 1).transformDirection(b.cab.matrixWorld), 0.3); [['E', b.maoE], ['D', b.maoD]].forEach(([l, m], i) => { if (b.voltas[i] > 2 && noQuadro(m.getWorldPosition(new V3()), c)) S.push({t: +t.toFixed(3), cena, q: q + ' ' + l, tipo: 'punho', v: b.voltas[i]}); }); }
  D.coisas.forEach((o, i) => { if (t < o.t0 || t >= o.t1) return; const e = o.f(t - o.t0, t); if (!e) return; const P = new V3(...e.p); conta('o' + i, o.id || o.nome, 'objeto', P, 0.1); if (Object.keys(ant).length && !ant['o' + i] && noQuadro(P, c)) S.push({t: +t.toFixed(3), cena, q: o.id || o.nome, tipo: 'nasce', v: 1}); });
  { const id = 'cam', P = new V3(...c.pos), u = ant[id]; novo[id] = {p: P, v: u ? P.clone().sub(u.p) : null}; if (u?.v) { const a = novo[id].v.clone().sub(u.v).length(); if (a > 0.02) S.push({t: +t.toFixed(3), cena, q: 'pos', tipo: 'camera', v: +a.toFixed(3)}); } }
  ant = novo;
}
fs.writeFileSync(process.argv[5], JSON.stringify(S)); console.log(I, S.length);
