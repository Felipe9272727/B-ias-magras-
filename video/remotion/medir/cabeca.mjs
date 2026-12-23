// tremor da cabeca de quem fala: aceleracao do nariz entre quadros de 1/60 s, em pixels do 1080p. uso: node cabeca.mjs <pasta js>
import './natal_dom.mjs'; import path from 'path'; import * as THREE from 'three';
const J = path.resolve(process.argv[2]); const {dirige} = await import(J + '/filme.mjs'), {TL, cenaEm} = await import(J + '/tempo.mjs'), {Boneco} = await import(J + '/atores.mjs');
const D = dirige(), B = {}, planos = D.planos.map((p) => p.t), v = new THREE.Vector3(); let n = 0, ruim = 0, soma = 0, volta = 0; const L = [];
for (const f of TL.falas.filter((x) => x.k !== 'N')) {
  const b = (B[f.q] ??= new Boneco(f.q)); const P = []; const cortes = planos.filter((t) => t > f.t - 0.1 && t < f.t + f.d + 0.1);
  for (let i = 0; i < f.d * 60; i++) { const t = f.t + i / 60; const p = D.A[f.q].pose(t); p.tam = D.A[f.q].tam.em(t)[0]; b.aplica(p, t); v.set(0, 0.2, 0.3); b.cab.updateWorldMatrix(true, false); b.cab.localToWorld(v); const c = D.camera(t), z = Math.max(0.6, Math.hypot(v.x - c.pos[0], v.y - c.pos[1], v.z - c.pos[2])); P.push([t, v.x, v.y, v.z, 540 / (z * Math.tan((c.fov * Math.PI) / 360))]); }
  const quis = (t) => (f.curto && t < f.t + 0.6) || f.gesto === 'leque' || cenaEm(t).nome === 'pimenta'; let mx = 0, tm = 0, vv = 0, ant = null; for (let i = 1; i < P.length - 1; i++) { const [a, m, d] = [P[i - 1], P[i], P[i + 1]]; if (cortes.some((t) => t > a[0] - 0.03 && t < d[0] + 0.03)) { ant = null; continue; } if (quis(m[0])) { ant = null; continue; } const A = [1, 2, 3].map((k) => (d[k] - 2 * m[k] + a[k]) * m[4]), q = Math.hypot(...A); n++; if (ant && q > 3 && Math.hypot(...ant) > 3 && A[0] * ant[0] + A[1] * ant[1] + A[2] * ant[2] < 0) { volta++; vv++; } ant = A; soma += q; if (q > 4) ruim++; if (q > mx) { mx = q; tm = m[0]; } }
  L.push([mx, tm, f.q, f.k, cenaEm(f.t).nome, f.gesto ?? '-', vv]);
}
L.sort((a, b) => b[0] - a[0]); console.log(`quadros ${n} | tranco acima de 4 px: ${((100 * ruim) / n).toFixed(2)}% | vai-e-volta: ${((100 * volta) / n).toFixed(2)}% | medio ${(soma / n).toFixed(2)} px (sem curto, pimenta e leque)`); for (const [m, t, q, k, c, g, v] of L.slice(0, 16)) console.log(m.toFixed(1), 'px', t.toFixed(3), q, k, c, g, 'vai-e-volta', v);
