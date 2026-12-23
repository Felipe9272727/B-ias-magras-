// tremor da cabeca de quem fala: aceleracao do nariz entre quadros de 1/60 s, em pixels do 1080p. uso: node cabeca.mjs <pasta js>
import './natal_dom.mjs'; import path from 'path'; import * as THREE from 'three';
const J = path.resolve(process.argv[2]); const {dirige} = await import(J + '/filme.mjs'), {TL} = await import(J + '/tempo.mjs'), {Boneco} = await import(J + '/atores.mjs');
const D = dirige(), B = {}, planos = D.planos.map((p) => p.t), v = new THREE.Vector3(); let n = 0, ruim = 0, soma = 0; const L = [];
for (const f of TL.falas.filter((x) => x.k !== 'N')) {
  const b = (B[f.q] ??= new Boneco(f.q)); const P = []; const cortes = planos.filter((t) => t > f.t - 0.1 && t < f.t + f.d + 0.1);
  for (let i = 0; i < f.d * 60; i++) { const t = f.t + i / 60; const p = D.A[f.q].pose(t); p.tam = D.A[f.q].tam.em(t)[0]; b.aplica(p, t); v.set(0, 0.2, 0.3); b.cab.updateWorldMatrix(true, false); b.cab.localToWorld(v); const c = D.camera(t), z = Math.max(0.6, Math.hypot(v.x - c.pos[0], v.y - c.pos[1], v.z - c.pos[2])); P.push([t, v.x, v.y, v.z, 540 / (z * Math.tan((c.fov * Math.PI) / 360))]); }
  let mx = 0, tm = 0; for (let i = 1; i < P.length - 1; i++) { const [a, m, d] = [P[i - 1], P[i], P[i + 1]]; if (cortes.some((t) => t > a[0] - 0.03 && t < d[0] + 0.03)) continue; const q = Math.hypot(...[1, 2, 3].map((k) => d[k] - 2 * m[k] + a[k])) * m[4]; n++; soma += q; if (q > 4) ruim++; if (q > mx) { mx = q; tm = m[0]; } }
  L.push([mx, tm, f.q, f.k]);
}
L.sort((a, b) => b[0] - a[0]); console.log(`quadros ${n} | tranco acima de 4 px: ${((100 * ruim) / n).toFixed(2)}% | medio ${(soma / n).toFixed(2)} px`); for (const [m, t, q, k] of L.slice(0, 14)) console.log(m.toFixed(1), 'px', t.toFixed(3), q, k);
