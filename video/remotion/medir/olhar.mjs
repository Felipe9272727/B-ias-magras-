// para onde a câmera olha, para o som acompanhar: trechos de perto da grelha e da piscina, e onde alguém aponta
import './natal_dom.mjs'; const {dirige} = await import('../out/js/filme.mjs'); const {TL} = await import('../out/js/tempo.mjs'); const D = dirige(); const R = {grelha: [], piscina: []}; const P = 0.2;
const perto = (c, x, z, r, d) => { const f = [c.alvo[0] - c.pos[0], c.alvo[2] - c.pos[2]], v = [x - c.pos[0], z - c.pos[2]], L = Math.hypot(...f) || 1, k = (v[0] * f[0] + v[1] * f[1]) / L, l = Math.abs(v[0] * f[1] - v[1] * f[0]) / L; return k > 0 && k < d && l < r; };
for (let t = 0; t < TL.dur; t += P) { const c = D.camera(t); for (const [n, s] of [['grelha', perto(c, -4.25, -1.55, 0.9, 3.4)], ['piscina', perto(c, 3.6, -0.75, 1.3, 5.2)]]) { const L = R[n], u = L[L.length - 1]; if (!s) continue; if (u && t - u[1] < P * 1.6) u[1] = +t.toFixed(2); else L.push([+t.toFixed(2), +t.toFixed(2)]); } }
console.log(JSON.stringify(R));
