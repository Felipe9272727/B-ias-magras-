// Por onde andou a mão? Para cada linha "quem t0 t1" do arquivo, escreve quadro a quadro o corpo, a cabeça e as duas mãos (onde estão e onde foram mandadas).
// uso: node vaso_rastro.mjs <pasta js> <lista.txt>
import './natal_dom.mjs'; import fs from 'fs'; import path from 'path'; import * as THREE from 'three';
const J = path.resolve(process.argv[2]); const {dirige} = await import(J + '/filme.mjs'), {montaFilme} = await import(J + '/mundo.mjs'), {IDS} = await import(J + '/atores.mjs');
const D = dirige(), CEN = new THREE.Scene(), f = montaFilme({cena: CEN, cam: new THREE.PerspectiveCamera(), ilumina() {}, desenha() {}}, D), V3 = THREE.Vector3; CEN.updateMatrixWorld(true); D.camera(0);
const bon = Object.fromEntries(IDS.map((q) => [q, CEN.getObjectByName(q).userData.b])), v = (a) => a.map((x) => x.toFixed(2)).join(','), cortes = D.planos.filter((p) => !p.liga).map((p) => p.t);
for (const L of fs.readFileSync(process.argv[3], 'utf8').split('\n')) {
  const [q, a, b] = L.trim().split(/\s+/); if (!q || !bon[q]) continue; console.log(`\n## ${q} ${a}-${b}  cortes: ${cortes.filter((c) => c > +a - 0.5 && c < +b + 0.5).map((c) => c.toFixed(3)).join(' ')}`);
  for (let k = Math.round(+a * 30); k / 30 <= +b; k++) { const t = k / 30; f(t); CEN.updateMatrixWorld(true); const w = bon[q], A = D.A[q], p = A.pose(t), P = (o) => o.getWorldPosition(new V3()).toArray(), alvo = (l) => (p['k' + l] > 0.5 ? `sala ${v(p['mundo' + l])}` : `corpo ${v(A.no(t, l === 'E' ? p.me : p.md))}`) + ` k${p['k' + l].toFixed(2)}`;
    console.log(`${t.toFixed(3)} pe ${v(P(w.raiz))} g${p.giro.toFixed(2)} f${p.frente.toFixed(2)} l${p.lado.toFixed(2)} cab ${v(w.cab.localToWorld(new V3(0, 0.25, 0)).toArray())} cy${p.cy.toFixed(2)} | E ${v(P(w.maoE))} <- ${alvo('E')} | D ${v(P(w.maoD))} <- ${alvo('D')}`); }
}
