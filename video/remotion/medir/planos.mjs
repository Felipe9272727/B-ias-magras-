// lista os planos do filme depois de enxugados: inicio, fim, cena. Serve para pedir um quadro grande de cada um
import './natal_dom.mjs'; const {dirige} = await import('../out/js/filme.mjs'); const {TL, cenaEm} = await import('../out/js/tempo.mjs'); const D = dirige(); D.camera(0);
const P = D.planos.map((p) => p.t).filter((t, i, a) => t < TL.dur && (i === 0 || t > a[i - 1] + 0.05)); const F = P.map((t, i) => [t, P[i + 1] ?? TL.dur]);
if (process.argv[2] === 'tempos') { // um quadro no meio do plano; plano de mais de 4,5 s ganha dois
  const T = []; for (const [a, b] of F) { const d = b - a; if (d > 4.5) T.push(a + d * 0.22, a + d * 0.8); else T.push(a + Math.min(d * 0.62, d - 0.08)); } console.log(T.map((x) => Math.min(TL.dur - 0.2, x).toFixed(2)).join(' '));
} else for (const [a, b] of F) console.log(a.toFixed(2), b.toFixed(2), (b - a).toFixed(2), cenaEm(a + 0.01).nome);
