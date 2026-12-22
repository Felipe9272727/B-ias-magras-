// lista os planos do filme depois de enxugados: inicio, fim, cena. Serve para pedir um quadro grande de cada um
import './natal_dom.mjs'; const {dirige} = await import('../out/js/filme.mjs'); const {TL, cenaEm} = await import('../out/js/tempo.mjs'); const D = dirige(); D.camera(0);
const P = D.planos.map((p) => p.t).filter((t, i, a) => t < TL.dur && (i === 0 || t > a[i - 1] + 0.05)); const F = P.map((t, i) => [t, P[i + 1] ?? TL.dur]);
if (process.argv[2] === 'tempos') { // um quadro no meio do plano; plano de mais de 4,5 s ganha dois
  const T = []; for (const [a, b] of F) { const d = b - a; if (d > 4.5) T.push(a + d * 0.22, a + d * 0.8); else T.push(a + Math.min(d * 0.62, d - 0.08)); } console.log(T.map((x) => Math.min(TL.dur - 0.2, x).toFixed(2)).join(' '));
} else if (process.argv[2] === 'pulos') { // corte entre dois planos quase iguais do mesmo assunto: parece defeito, nao corte
  const M = Math, sub = (a, b) => a.map((x, i) => x - b[i]), mod = (v) => M.hypot(...v); let n = 0;
  for (let i = 1; i < F.length; i++) { const t = F[i][0], a = D.camera(t - 0.02), b = D.camera(t + 0.02), va = sub(a.alvo, a.pos), vb = sub(b.alvo, b.pos), la = mod(va), lb = mod(vb), g = (M.acos(M.min(1, (va[0] * vb[0] + va[1] * vb[1] + va[2] * vb[2]) / (la * lb))) * 180) / M.PI, wa = la * M.tan((a.fov * M.PI) / 360) * 3.556, wb = lb * M.tan((b.fov * M.PI) / 360) * 3.556, d = mod(sub(a.alvo, b.alvo)); if (g < 16 && d < 0.22 * M.min(wa, wb) && wb / wa > 0.76 && wb / wa < 1.3) { n++; console.log(t.toFixed(2), cenaEm(t + 0.01).nome, 'angulo', g.toFixed(0), 'tamanho', (wb / wa).toFixed(2), 'alvo', d.toFixed(2)); } }
  console.log('pulos', n);
} else for (const [a, b] of F) console.log(a.toFixed(2), b.toFixed(2), (b - a).toFixed(2), cenaEm(a + 0.01).nome);
