// mede braços e mãos do filme inteiro no boneco de verdade: esticado, dentro da cabeça/corpo, salto, giro seco. uso: node bracos.mjs <pasta js> i n
import './natal_dom.mjs'; import path from 'path'; import * as THREE from 'three';
const J = path.resolve(process.argv[2]); const {dirige} = await import(J + '/filme.mjs'), {TL, cenaEm} = await import(J + '/tempo.mjs'), {IDS, Boneco} = await import(J + '/atores.mjs');
const I = +process.argv[3], N = +process.argv[4], D = dirige(), dt = 1 / 15; const B = {}; for (const q of [...IDS, 'noel']) B[q] = new Boneco(q);
const cortes = {}; for (const q of Object.keys(B)) cortes[q] = D.A[q].lugar.cortes(); const planos = D.planos.map((p) => p.t);
const sub = (a, b) => a.map((x, i) => x - b[i]), dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0), nrm = (a) => { const l = Math.hypot(...a) || 1; return a.map((x) => x / l); }, cx = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const quadro = (t, p) => { const c = D.camera(t), F = nrm(sub(c.alvo, c.pos)), R = nrm(cx(F, [0, 1, 0])), U = cx(R, F), v = sub(p, c.pos), z = dot(v, F), k = Math.tan(c.fov * Math.PI / 360); return z > 0.1 && Math.abs(dot(v, R) / (z * k * 1.778)) < 1.02 && Math.abs(dot(v, U) / (z * k)) < 1.02; };
const ev = {}; const poe = (k, t, v) => { const L = (ev[k] ??= []); const u = L[L.length - 1]; if (u && t - u.t1 < 0.35) { u.t1 = t; if (v > u.v) { u.v = v; u.tp = t; } } else L.push({t0: t, t1: t, v, tp: t}); };
const a0 = I * TL.dur / N, a1 = (I + 1) * TL.dur / N; const ant = {}; let quadros = 0;
for (let t = a0 + 0.01; t < a1; t += dt) for (const q of Object.keys(B)) {
  const p = D.A[q].pose(t); if (p.y < -5) { delete ant[q]; continue; } const b = B[q]; p.tam = D.A[q].tam.em(t)[0]; b.aplica(p, t); b.raiz.updateMatrixWorld(true); quadros++;
  for (const [m, l, k] of [[b.maoE, 'E', p.kE], [b.maoD, 'D', p.kD]]) {
    const s = l === 'E' ? 1 : -1, H = m.position, w = m.getWorldPosition(new THREE.Vector3()), vis = quadro(t, [w.x, w.y, w.z]); const d = Math.hypot(H.x - s * b.larguraOmbro, H.y - b.ombroY, H.z); const id = q + l;
    const sw = b.corpo.localToWorld(new THREE.Vector3(s * b.larguraOmbro, b.ombroY, 0)); const visB = vis || quadro(t, [(w.x + sw.x) / 2, (w.y + sw.y) / 2, (w.z + sw.z) / 2]);
    if (visB && k > 0.97 && k < 1.03) { const W = l === 'E' ? p.mundoE : p.mundoD; const g = Math.hypot(w.x - W[0], w.y - W[1], w.z - W[2]); if (g > 0.12) poe(id + ' nao alcanca', t, g); }
    if (visB && d > 0.73) poe(id + ' esticado', t, d);
    const hc = Math.hypot(H.x / 0.3, (H.y - 0.9) / 0.3, H.z / 0.3); if (vis && hc < 0.98) poe(id + ' mao na cabeca', t, 1 - hc);
    const R = H.y > 0.13 && H.y < 0.62 ? 0.2 : 0; if (vis && R && Math.hypot(H.x, H.z) < R) poe(id + ' mao no corpo', t, R - Math.hypot(H.x, H.z));
    if (vis && Math.abs(w.x) < 2.2 && w.z > -1.0 && w.z < 0.1 && w.y < 0.62 && w.y > 0.3) poe(id + ' mao dentro da mesa', t, 0.62 - w.y);
    const u = ant[q]?.[l]; const corte = cortes[q].some((c) => c > t - dt - 1e-6 && c <= t) || planos.some((c) => c > t - dt - 1e-6 && c <= t);
    if (u && !corte && vis) { const v = Math.hypot(H.x - u.p.x, H.y - u.p.y, H.z - u.p.z) / dt; if (v > 5) poe(id + ' salto', t, v); const an = 2 * Math.acos(Math.min(1, Math.abs(m.quaternion.dot(u.q)))) / dt; if (an > 14) poe(id + ' giro seco', t, an); }
    (ant[q] ??= {})[l] = {p: H.clone(), q: m.quaternion.clone()};
  } }
for (const [k, L] of Object.entries(ev)) for (const e of L) console.log([e.t0.toFixed(1), e.t1.toFixed(1), cenaEm(e.tp).nome, k, e.v.toFixed(2), 'pico', e.tp.toFixed(2)].join('\t')); console.error('ok', quadros);
