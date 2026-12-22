// A ceia de massinha: cada prato é um grupo com origem no centro da travessa (y = 0 em cima da mesa).
import * as THREE from 'three';
import {caixa, caps, cil, esf, estrela, grupo, malha, mat, noLugar, rnd, torno, toro, Vec} from './massa';

const LOUCA = () => mat('#fbf7ee', {rug: 0.22, relevo: 0.2, verniz: 0.8});
const VIDRO = () => mat('#d9f0ee', {rug: 0.06, relevo: 0, op: 0.32, verniz: 1});
/** travessa de vidro de verdade: fundo, quatro paredes finas, borda grossa e alças */
const refratario = () => { const v = VIDRO(), borda = mat('#e8fbfa', {rug: 0.08, relevo: 0, op: 0.72, verniz: 1}); const g = grupo(caixa(0.54, 0.012, 0.33, v, [0, 0.007, 0], [0, 0, 0], 0.005), ...[1, -1].flatMap((l) => [caixa(0.56, 0.175, 0.011, v, [0, 0.094, l * 0.17], [0, 0, 0], 0.004), caixa(0.011, 0.175, 0.33, v, [l * 0.275, 0.094, 0], [0, 0, 0], 0.004), caixa(0.585, 0.017, 0.022, borda, [0, 0.186, l * 0.172], [0, 0, 0], 0.007), caixa(0.022, 0.017, 0.35, borda, [l * 0.281, 0.186, 0], [0, 0, 0], 0.007), caixa(0.036, 0.015, 0.13, borda, [l * 0.306, 0.184, 0], [0, 0, 0], 0.006)])); g.traverse((x) => { x.castShadow = false; }); return g; };
const travessa = (r: number, cor = '#fbf7ee', s: Vec = [1, 1, 1]) => torno([[0.001, 0.004], [r * 0.6, 0.006], [r * 0.86, 0.02], [r, 0.05], [r * 0.985, 0.058], [r * 0.84, 0.034], [r * 0.58, 0.018], [0.001, 0.016]], cor === '#fbf7ee' ? LOUCA() : mat(cor, {rug: 0.25, relevo: 0.2, verniz: 0.8}), [0, 0, 0], [0, 0, 0], s);
const tigela = (r: number, h: number, m: THREE.Material) => torno([[0.001, 0.0], [r * 0.5, 0.0], [r * 0.85, h * 0.45], [r, h], [r * 0.95, h], [r * 0.78, h * 0.45], [r * 0.42, h * 0.1], [0.001, h * 0.08]], m);

export const peru = () => {
  const P = mat('#b8621f', {rug: 0.3, verniz: 0.75, relevo: 1.8}), E = mat('#8f4414', {rug: 0.34, verniz: 0.7, relevo: 1.6}), W = mat('#fffaf0', {rug: 0.9}); const g = grupo(travessa(0.4, '#fbf7ee', [1.15, 1, 0.86]));
  g.add(esf(0.21, P, [0, 0.19, 0], [1.2, 0.86, 1.02]), esf(0.15, P, [-0.12, 0.23, 0], [1, 0.9, 1.2]));
  for (const l of [1, -1]) { g.add(noLugar(grupo(torno([[0.001, -0.02], [0.07, 0.0], [0.092, 0.07], [0.06, 0.15], [0.028, 0.2], [0.001, 0.21]], P), cil(0.017, 0.017, 0.07, W, [0, 0.235, 0]), ...[0, 1, 2, 3, 4, 5].map((i) => caps(0.009, 0.026, W, [Math.cos(i * 1.05) * 0.018, 0.276, Math.sin(i * 1.05) * 0.018], [0, 0, 0]))), [0.13, 0.17, l * 0.14], [l * 0.35, 0, -1.0])); g.add(esf(0.085, E, [-0.1, 0.18, l * 0.19], [1.35, 0.62, 0.55], [0, l * 0.3, 0.2])); }
  for (let i = 0; i < 15; i++) { const a = (i / 15) * 6.283; const v = i % 3 === 0; g.add(esf(v ? 0.038 : 0.052, mat(v ? '#c9252d' : i % 2 ? '#5fa24a' : '#7cbf57', {rug: v ? 0.25 : 0.8, verniz: v ? 0.8 : 0}), [Math.cos(a) * 0.36, 0.055, Math.sin(a) * 0.27], [1.15, 0.6, 1], [0, a, 0], 16)); }
  return g;
};
export const tender = () => {
  const P = mat('#d8737a', {rug: 0.35, verniz: 0.6}), L = mat('#a93f49', {rug: 0.5}); const g = grupo(travessa(0.31, '#8fc4d6'), esf(0.2, P, [0, 0.155, 0], [1.12, 0.78, 0.98]));
  for (let i = -3; i <= 3; i++) for (const s of [1, -1]) { const x = i * 0.055; const R = Math.sqrt(Math.max(0, 0.205 * 0.205 - x * x)); g.add(toro(R * 0.98, 0.0042, L, [x * 0.8, 0.155, 0], [0, Math.PI / 2 + s * 0.62, 0], Math.PI)); }
  g.children.slice(2).forEach((m) => m.scale.set(1.09, 0.78, 1)); for (let i = 0; i < 9; i++) { const a = i * 2.4, r = 0.03 + i * 0.0145; g.add(esf(0.011, mat('#4a2414', {rug: 0.9}), [Math.cos(a) * r, 0.155 + Math.sqrt(Math.max(0, 0.04 - r * r)) * 0.8 + 0.002, Math.sin(a) * r], [1, 0.8, 1], [0, 0, 0], 8)); }
  for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.283 + 0.2; g.add(cil(0.05, 0.05, 0.016, mat('#ffd34f', {rug: 0.5}), [Math.cos(a) * 0.23, 0.05, Math.sin(a) * 0.21], [0.25 * Math.sin(a), 0, -0.25 * Math.cos(a)], 14), esf(0.018, mat('#d11f2f', {rug: 0.2, verniz: 1}), [Math.cos(a) * 0.23, 0.066, Math.sin(a) * 0.21], [1, 1, 1], [0, 0, 0], 12)); }
  return g;
};
export const pave = () => {
  const g = grupo(); const cam: [string, number][] = [['#6b3a1e', 0.03], ['#f7e6b5', 0.035], ['#c98d4b', 0.024], ['#f7e6b5', 0.035], ['#8a4b26', 0.028]]; let y = 0.018;
  for (const [c, h] of cam) { g.add(caixa(0.52, h, 0.31, mat(c, {rug: 0.55}), [0, y + h / 2, 0], [0, 0, 0], 0.01)); y += h; } g.add(caixa(0.52, 0.02, 0.31, mat('#fff3d6', {rug: 0.45, relevo: 2}), [0, y + 0.008, 0], [0, 0, 0], 0.01));
  const v = refratario(); g.add(v); for (let i = 0; i < 24; i++) g.add(caixa(0.034, 0.008, 0.012, mat(i % 2 ? '#5a2f18' : '#7a431f', {rug: 0.5}), [(rnd(i) - 0.5) * 0.46, y + 0.024, (rnd(i + 40) - 0.5) * 0.26], [0, rnd(i + 9) * 3, 0], 0.003));
  for (const x of [-0.17, 0, 0.17]) g.add(esf(0.026, mat('#d11f2f', {rug: 0.2, verniz: 1}), [x, y + 0.04, 0], [1, 1, 1], [0, 0, 0], 16)); return g;
};
export const rabanada = () => {
  const g = grupo(travessa(0.29, '#e9c46a')); const A = mat('#d99a45', {rug: 0.7, relevo: 2.4}), B = mat('#a8611f', {rug: 0.75, relevo: 2}); let n = 0;
  for (const [q, y, r] of [[7, 0.055, 0.17], [5, 0.112, 0.11], [3, 0.168, 0.055]] as [number, number, number][]) for (let i = 0; i < q; i++) { const a = (i / q) * 6.283 + y * 9; n++; const f = grupo(cil(0.083, 0.083, 0.042, B, [0, 0, 0], [0, 0, 0], 20), cil(0.074, 0.074, 0.047, A, [0, 0, 0], [0, 0, 0], 20)); g.add(noLugar(f, [Math.cos(a) * r, y, Math.sin(a) * r], [(rnd(n) - 0.5) * 0.5, 0, (rnd(n + 7) - 0.5) * 0.5], [1.12, 1, 0.92])); }
  for (let i = 0; i < 26; i++) { const a = rnd(i) * 6.283, r = rnd(i + 5) * 0.2; g.add(esf(0.005, mat('#fffdf5', {rug: 0.4}), [Math.cos(a) * r, 0.205 - r * 0.62, Math.sin(a) * r], [1, 1, 1], [0, 0, 0], 6)); } return g;
};
export const panetone = () => {
  const g = grupo(travessa(0.25)); g.add(cil(0.15, 0.142, 0.17, mat('#7a3f1d', {rug: 0.85, relevo: 1.4}), [0, 0.1, 0]), toro(0.1505, 0.006, mat('#e2b04a', {rug: 0.3, metal: 0.7}), [0, 0.15, 0], [Math.PI / 2, 0, 0]), toro(0.1475, 0.006, mat('#e2b04a', {rug: 0.3, metal: 0.7}), [0, 0.06, 0], [Math.PI / 2, 0, 0])); g.add(esf(0.172, mat('#b3692a', {rug: 0.5, relevo: 2.2, verniz: 0.3}), [0, 0.21, 0], [1, 0.66, 1]));
  const C = ['#c9252d', '#4fa33f', '#f2c230', '#5a2f18']; for (let i = 0; i < 16; i++) { const a = i * 2.4, r = 0.03 + 0.0085 * i; g.add(caixa(0.024, 0.018, 0.022, mat(C[i % 4], {rug: 0.35, verniz: 0.5}), [Math.cos(a) * r, 0.21 + Math.sqrt(Math.max(0, 1 - (r / 0.172) ** 2)) * 0.1135, Math.sin(a) * r], [rnd(i), rnd(i + 3) * 3, rnd(i + 6)], 0.006)); } return g;
};
export const salpicao = () => {
  const g = grupo(tigela(0.25, 0.14, mat('#4f8fc9', {rug: 0.25, verniz: 0.8, relevo: 0.3})), esf(0.215, mat('#fff0c4', {rug: 0.7, relevo: 3}), [0, 0.12, 0], [1, 0.42, 1])); const C = ['#e8b23a', '#f0c04a', '#d99a2c', '#ef8a3a', '#79b356'];
  for (let i = 0; i < 70; i++) { const a = i * 2.4, r = 0.021 * Math.sqrt(i) * 1.12; const k = i % 9 === 0; g.add(k ? esf(0.014, mat(C[4 - (i % 2)], {rug: 0.5}), [Math.cos(a) * r, 0.215 - r * 0.32, Math.sin(a) * r], [1, 1, 1], [0, 0, 0], 8) : caps(0.0052, 0.06, mat(C[i % 3], {rug: 0.6, relevo: 0}), [Math.cos(a) * r, 0.212 - r * 0.3 + rnd(i) * 0.02, Math.sin(a) * r], [rnd(i) * 1.6 + 0.7, rnd(i + 3) * 3, rnd(i + 8)])); } return g;
};
export const arroz = () => {
  const g = grupo(tigela(0.24, 0.13, mat('#e8dccb', {rug: 0.3, verniz: 0.6, relevo: 0.3})), esf(0.205, mat('#fffdf3', {rug: 0.75, relevo: 5}), [0, 0.11, 0], [1, 0.52, 1])); const y = (r: number) => 0.11 + Math.sqrt(Math.max(0, 1 - (r / 0.205) ** 2)) * 0.1066;
  for (let i = 0; i < 80; i++) { const a = i * 2.4, r = 0.0215 * Math.sqrt(i); g.add(caps(0.0068, 0.013, mat('#ffffff', {rug: 0.6, relevo: 0}), [Math.cos(a) * r, y(r), Math.sin(a) * r], [rnd(i) * 3, rnd(i + 3) * 3, 1.4])); }
  for (let i = 0; i < 22; i++) { const a = i * 2.4 + 0.5, r = 0.04 * Math.sqrt(i); g.add(esf(0.0165, mat('#3a1d2b', {rug: 0.5, relevo: 3}), [Math.cos(a) * r, y(Math.min(r, 0.19)) + 0.007, Math.sin(a) * r], [1.35, 0.8, 0.95], [0, a, 0], 9)); } return g;
};
/** o que sobra quando alguém come: a travessa suja, com migalhas */
export const vazio = (p: string) => {
  const cor: Record<string, string> = {peru: '#fbf7ee', tender: '#8fc4d6', rabanada: '#e9c46a', panetone: '#fbf7ee', salpicao: '#4f8fc9', arroz: '#e8dccb', pave: '#fbf7ee'}; const mig: Record<string, string> = {peru: '#b8621f', tender: '#d8737a', rabanada: '#d99a45', panetone: '#b3692a', salpicao: '#f0c04a', arroz: '#fffdf3', pave: '#7a431f'};
  const g = grupo(); if (p === 'pave') { const v = refratario(); g.add(v, caixa(0.5, 0.012, 0.29, mat('#8a5a36', {rug: 0.5}), [0, 0.02, 0])); } else if (p === 'salpicao' || p === 'arroz') g.add(tigela(0.245, 0.135, mat(cor[p], {rug: 0.25, verniz: 0.8, relevo: 0.3}))); else g.add(travessa(p === 'peru' ? 0.4 : p === 'tender' ? 0.31 : 0.29, cor[p], p === 'peru' ? [1.15, 1, 0.86] : [1, 1, 1]));
  for (let i = 0; i < 16; i++) { const a = i * 2.4, r = 0.035 + rnd(i) * 0.14; g.add(esf(0.008 + rnd(i + 2) * 0.011, mat(mig[p], {rug: 0.7}), [Math.cos(a) * r, 0.03, Math.sin(a) * r], [1.2, 0.7, 1], [0, a, 0], 8)); }
  if (p === 'peru') g.add(noLugar(grupo(caps(0.017, 0.2, mat('#fff4dc', {rug: 0.5})), ...[1, -1].flatMap((s) => [1, -1].map((l) => esf(0.026, mat('#fff4dc', {rug: 0.5}), [l * 0.017, s * 0.115, 0], [1, 1, 1], [0, 0, 0], 12)))), [0.02, 0.05, 0.02], [Math.PI / 2, 0, 0.7])); return g;
};
export const PRATOS3D: Record<string, () => THREE.Group> = {peru, tender, pave, rabanada, panetone, salpicao, arroz};

export const guarana = (cor = '#2f9a45', rot = '#ffd23c') => grupo(torno([[0.001, 0], [0.06, 0.0], [0.068, 0.02], [0.066, 0.2], [0.05, 0.28], [0.022, 0.33], [0.02, 0.37], [0.001, 0.37]], mat(cor, {rug: 0.12, relevo: 0, op: 0.82, verniz: 1})), cil(0.0685, 0.0685, 0.085, mat(rot, {rug: 0.5, relevo: 0}), [0, 0.13, 0]), estrela(0.03, 0.004, mat('#e23b2e', {relevo: 0}), [0, 0.13, 0.071]), cil(0.024, 0.024, 0.028, mat('#e23b2e', {rug: 0.4}), [0, 0.38, 0]));
export const copo = (cor = '#c9771e') => { const g = grupo(torno([[0.001, 0.004], [0.034, 0.004], [0.044, 0.1], [0.041, 0.1], [0.032, 0.01], [0.001, 0.01]], VIDRO()), cil(0.038, 0.032, 0.062, mat(cor, {rug: 0.1, relevo: 0, op: 0.85, verniz: 1}), [0, 0.042, 0])); g.children.forEach((m) => (m.castShadow = false)); return g; };
export const vela3 = (h = 0.2, cor = '#c92a34') => { const g = grupo(cil(0.024, 0.026, h, mat(cor, {rug: 0.45, verniz: 0.3}), [0, h / 2, 0]), torno([[0.001, 0], [0.06, 0.004], [0.075, 0.018], [0.03, 0.02], [0.001, 0.02]], mat('#d9a93c', {rug: 0.3, metal: 0.8})), caps(0.003, 0.02, mat('#2a1a14'), [0, h + 0.01, 0])); return g; };
export const chama = () => { const m = new THREE.MeshBasicMaterial({color: new THREE.Color(5, 2.3, 0.6)}); const x = malha(new THREE.SphereGeometry(0.016, 14, 12), m, [0, 0, 0], [0, 0, 0], [0.8, 1.9, 0.8]); x.castShadow = x.receiveShadow = false; return x; };
export const prato = () => grupo(torno([[0.001, 0.004], [0.07, 0.005], [0.115, 0.018], [0.113, 0.023], [0.068, 0.011], [0.001, 0.01]], LOUCA()), toro(0.1, 0.0035, mat('#c9252d', {rug: 0.4, relevo: 0}), [0, 0.018, 0], [Math.PI / 2, 0, 0]));
