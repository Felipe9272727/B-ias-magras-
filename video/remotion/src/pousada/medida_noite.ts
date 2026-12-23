// Confere o roteiro sem desenhar: tranco no quadril, perna que não alcança, câmera dentro de alguém, câmera que pula no meio do plano.
import * as THREE from 'three';
import rot from './roteiro.json';
import {writeFileSync} from 'fs';
import {CenaR, montaNoite, revisa} from './noite';
const cam = new THREE.PerspectiveCamera(), G: Record<string, {raiz: THREE.Object3D; no: (n: string) => THREE.Vector3}> = {}; const R = rot as unknown as {cenas: CenaR[]}; const dir = montaNoite({cam, cena: new THREE.Scene(), desenha: () => undefined} as never, R, G as never); let n = 0; const fala = (s: string) => { if (n++ < 110) console.log(s); };
const fps = 30, ids = (process.argv[2] || undefined)?.split(','); for (const c of R.cenas) { if (ids && !ids.includes(c.id)) continue; const a: Record<string, THREE.Vector3> = {}, pe: Record<string, THREE.Vector3> = {}; let pc: THREE.Vector3 | null = null, k0 = -1; const ult: Record<string, number> = {}; const diz = (k: string, t: number, s: string) => { if (t - (ult[k] ?? -9) > 0.7) fala(`${c.id} ${t.toFixed(2)} ${s}`); ult[k] = t; };
  for (let i = 0; i < c.d * fps - 1; i++) { const t = i / fps; dir(c.t + t + 1e-4); let k = 0; while (k < c.cams.length - 1 && t >= c.cams[k + 1].t) k++; const v = cam.position.clone();
    for (const x of c.gente) { if (!G[x.q].raiz.visible) { delete a[x.q]; continue; } const g = G[x.q], h = g.no('hips'), f = g.no('foot.L'), cb = g.no('head'); if (a[x.q]) { const d = h.distanceTo(a[x.q]); if (d > 0.2) diz('q' + x.q, t, `${x.q}: quadril pulou ${(d * 100).toFixed(0)} cm`); const e = f.distanceTo(pe[x.q]); if (e > 0.62) diz('p' + x.q, t, `${x.q}: pé pulou ${(e * 100).toFixed(0)} cm`); } a[x.q] = h; pe[x.q] = f; const dc = Math.min(v.distanceTo(cb), v.distanceTo(h)); if (dc < 0.62) diz('c' + x.q, t, `câmera a ${dc.toFixed(2)} m de ${x.q} (${c.cams[k].k})`); }
    if (pc && k === k0 && v.distanceTo(pc) > 0.35 && c.cams[k].k !== 'segue') diz('cam', t, `câmera pulou ${v.distanceTo(pc).toFixed(2)} m (${c.cams[k].k})`); pc = v; k0 = k; } }
const PIS: unknown[] = []; for (const c of R.cenas) { const r = revisa(c); r.av.forEach((x) => { n++; console.log(x); }); for (const x of r.pis) { dir(x.t); PIS.push([+x.t.toFixed(3), x.q, x.modo, x.p.map((v) => +v.toFixed(2)), +cam.position.distanceTo(new THREE.Vector3(...x.p)).toFixed(2)]); } }
if (process.argv[3]) writeFileSync(process.argv[3], JSON.stringify(PIS));
console.log(`${R.cenas.length} cenas, ${n} avisos`);
