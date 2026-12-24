// O lado de fora: fachada com varanda, letreiro aceso, venezianas, jardineiras, chaminé e caminho de pedra; a ponte no desfiladeiro; o raio riscando o céu.
import * as THREE from 'three';
import {clamp, lerp, matriz, novaPeca, Obra, PAD, rnd, V3} from './obra';
const HP = Math.PI / 2, CREME = '#ecdcb8', VERDE = '#2f8a80', MAD = '#6b4126', TELHA = '#b03a30', PEDRA = '#8d8794', CHAO = -0.31, Z = 4.16;
/** letras de tábua: riscos numa grade de 4 por 6, todos da mesma peça para não ter emenda no traço */
const OO: [number, number, number, number][] = [[0, 1.2, 0, 4.8], [0, 4.8, 1.2, 6], [1.2, 6, 2.8, 6], [2.8, 6, 4, 4.8], [4, 4.8, 4, 1.2], [4, 1.2, 2.8, 0], [2.8, 0, 1.2, 0], [1.2, 0, 0, 1.2]];
const LETRA: Record<string, [number, number, number, number][]> = {P: [[0, 0, 0, 6], [0, 6, 3, 6], [3, 6, 4, 5], [4, 5, 4, 4], [4, 4, 3, 3], [3, 3, 0, 3]], O: OO, U: [[0, 6, 0, 1.2], [0, 1.2, 1.2, 0], [1.2, 0, 2.8, 0], [2.8, 0, 4, 1.2], [4, 1.2, 4, 6]], S: [[4, 5.2, 3, 6], [3, 6, 1, 6], [1, 6, 0, 5], [0, 5, 0, 4], [0, 4, 4, 2], [4, 2, 4, 1], [4, 1, 3, 0], [3, 0, 1, 0], [1, 0, 0, 0.8]], A: [[0, 0, 2, 6], [2, 6, 4, 0], [0.8, 2.1, 3.2, 2.1]], D: [[0, 0, 0, 6], [0, 6, 2.6, 6], [2.6, 6, 4, 4.4], [4, 4.4, 4, 1.6], [4, 1.6, 2.6, 0], [2.6, 0, 0, 0]], N: [[0, 0, 0, 6], [0, 6, 4, 0], [4, 0, 4, 6]], T: [[2, 0, 2, 6], [0, 6, 4, 6]], E: [[4, 6, 0, 6], [0, 6, 0, 0], [0, 0, 4, 0], [0, 3, 3, 3]]};
const texto = (o: Obra, s: string, m: THREE.Matrix4, h: number, cor: string, pad = 0) => { const k = h / 6, L = (s.length * 5.7 - 1.7) * k; [...s].forEach((c, i) => { const id = novaPeca(); for (const [a, b, d, e] of LETRA[c] ?? []) { const n = Math.hypot(d - a, e - b) * k, w = Math.atan2(e - b, d - a); o.caixa([-n / 2 - 0.5 * k, -0.52 * k, 0], [n / 2 + 0.5 * k, 0.52 * k, 0.05], cor, {id, pad, m: m.clone().multiply(matriz([-L / 2 + (i * 5.7 + (a + d) / 2) * k, ((b + e) / 2) * k, 0], [0, 0, w]))}); } }); };
/** janelas da frente: centro, altura do peitoril, largura, altura */
const JAN: [number, number, number, number][] = [[-9, 0.95, 1.5, 1.35], [-6, 0.95, 1.5, 1.35], [-2.6, 1, 1, 1.35], [2.6, 1, 1, 1.35], [7, 1, 1.5, 1.35], [-7.5, 4.1, 1.4, 1.35], [-1, 4.15, 1.2, 1.35], [1.6, 4.15, 1.2, 1.35], [7.5, 4.1, 1.4, 1.35]];
export const montaFora = () => {
  const o = new Obra();
  // base de pedra, cintas, colunas dos cantos e mãos-francesas do beiral
  for (const [a, b] of [[-11.25, -0.75], [0.75, 11.25]]) o.caixa([a, -0.36, Z], [b, 0.4, Z + 0.1], PEDRA, {pad: PAD.pedra});
  o.caixa([-11.2, 3.0, Z], [11.2, 3.2, Z + 0.08], CREME); o.caixa([-11.9, 5.96, 4.76], [11.9, 6.18, 4.88], CREME);
  for (const x of [-11.1, -4, 4, 11.1]) { o.caixa([x - 0.13, 0.4, Z], [x + 0.13, 6.0, Z + 0.09], CREME); o.caixa([x - 0.05, -0.05, -0.05], [x + 0.05, 0.05, 0.85], MAD, {m: matriz([x, 5.35, Z + 0.05], [-0.78, 0, 0])}); }
  JAN.forEach(([c, y, w, h], j) => {
    for (const s of [-1, 1]) { const l = w * 0.4, x = c + s * (w / 2 + 0.13 + l / 2); o.caixa([x - l / 2, y - 0.04, Z], [x + l / 2, y + h + 0.04, Z + 0.05], VERDE); for (let i = 0; i < 6; i++) o.caixa([x - l / 2 + 0.05, y + 0.08 + i * (h / 6), Z + 0.05], [x + l / 2 - 0.05, y + 0.16 + i * (h / 6), Z + 0.075], '#47aaa0'); }
    if (Math.abs(c) === 2.6) return; o.caixa([c - w / 2 - 0.08, y - 0.36, Z], [c + w / 2 + 0.08, y - 0.12, Z + 0.28], MAD, {pad: 1}); const f = novaPeca(); for (let i = 0; i < 7; i++) { const u = c - w / 2 + (i / 6) * w; o.bola([u, y - 0.09 + 0.03 * (i % 2), Z + 0.16], [0.14, 0.11, 0.11], i % 2 ? '#2f8a4e' : '#3fa35c', {id: f}); o.bola([u + 0.05, y + 0.03 + 0.04 * ((i + j) % 2), Z + 0.2], [0.055, 0.055, 0.055], ['#ff6b5a', '#ffd23f', '#f59ac0'][(i + j) % 3]); }
  });
  // varanda: degrau, colunas, telhadinho, lampião e o letreiro de lâmpadas
  o.caixa([-2.2, -0.36, 4.1], [2.2, -0.285, 6.6], PEDRA, {pad: PAD.pedra}); o.caixa([-0.85, -0.3, Z], [0.85, -0.05, 4.66], '#a39cab', {pad: PAD.pedra});
  for (const s of [-1, 1]) { o.caixa([s * 1.85 - 0.08, -0.3, 6.02], [s * 1.85 + 0.08, 2.6, 6.18], CREME); o.caixa([s * 1.85 - 0.13, -0.3, 5.97], [s * 1.85 + 0.13, 0.1, 6.23], PEDRA); o.caixa([-0.3, -0.045, -0.045], [0.3, 0.045, 0.045], MAD, {m: matriz([s * 1.62, 2.42, 6.1], [0, 0, s * 0.78])}); }
  o.caixa([-2.05, 2.52, 6.0], [2.05, 2.7, 6.2], MAD); o.caixa([-2.35, -0.05, -0.05], [2.35, 0.09, 2.62], TELHA, {pad: PAD.telha, m: matriz([0, 3.3, Z], [0.27, 0, 0])}); o.caixa([-2.4, -0.09, 2.6], [2.4, 0.05, 2.68], CREME, {m: matriz([0, 3.3, Z], [0.27, 0, 0])});
  o.cil([0, 2.5, 5.45], 0.012, 0.012, 0.5, '#2a2430'); o.cil([0, 2.28, 5.45], 0.17, 0.05, 0.12, '#2a2430', {seg: 6}); o.cil([0, 2.1, 5.45], 0.09, 0.12, 0.26, '#ffe3a0', {seg: 6, pad: 7}); o.cil([0, 1.95, 5.45], 0.13, 0.13, 0.04, '#2a2430', {seg: 6});
  o.caixa([-1.95, 2.74, 6.5], [1.95, 3.56, 6.6], '#3a2136'); for (const [a, b, c, d] of [[-2, 2.7, 2, 2.78], [-2, 3.52, 2, 3.6], [-2, 2.7, -1.9, 3.6], [1.9, 2.7, 2, 3.6]]) o.caixa([a, b, 6.48], [c, d, 6.66], '#d8a13a'); for (const s of [-1, 1]) o.caixa([s * 1.5 - 0.05, 2.6, 6.3], [s * 1.5 + 0.05, 3.5, 6.5], MAD); texto(o, 'POUSADA', matriz([0, 2.93, 6.6]), 0.44, '#ffe3a0', 7);
  // empena com janela redonda em cima da porta e chaminé de tijolo
  { const s = new THREE.Shape(); s.moveTo(-2.55, 0); s.lineTo(2.55, 0); s.lineTo(0, 2.45); s.closePath(); o.poe(new THREE.ExtrudeGeometry(s, {depth: 4.2, bevelEnabled: false}), '#a8744c', {pad: PAD.tabua, m: matriz([0.3, 5.98, 0.75])}); const a = Math.atan2(2.45, 2.55), n = Math.hypot(2.45, 2.55); for (const l of [-1, 1]) { const m = matriz([0.3, 8.49, 0.5], [0, 0, l * -a]); o.caixa([l < 0 ? -n - 0.5 : -0.06, -0.03, 0], [l < 0 ? 0.06 : n + 0.5, 0.12, 4.75], TELHA, {pad: PAD.telha, m}); o.caixa([l < 0 ? -n - 0.5 : -0.06, -0.14, 4.7], [l < 0 ? 0.06 : n + 0.5, 0.05, 4.8], CREME, {m}); } }
  o.cil([0.3, 6.95, 4.96], 0.52, 0.52, 0.03, '#ffb84a', {rot: [HP, 0, 0], pad: 10, seg: 26}); o.poe(new THREE.TorusGeometry(0.55, 0.07, 8, 28), CREME, {m: matriz([0.3, 6.95, 4.97])}); o.caixa([0.27, 6.42, 4.97], [0.33, 7.48, 5.01], CREME); o.caixa([-0.23, 6.92, 4.97], [0.83, 6.98, 5.01], CREME);
  o.caixa([-8, 7.0, -2.7], [-7, 10.1, -1.7], '#a85a42', {pad: PAD.tijolo}); o.caixa([-8.12, 10.1, -2.82], [-6.88, 10.3, -1.58], PEDRA); o.caixa([-7.8, 10.3, -2.5], [-7.2, 10.55, -1.9], '#3a2a3a');
  // jardim: pedras até a porta, poças, postes acesos e moitas
  for (let i = 0; i < 9; i++) o.cil([0.3 * Math.sin(i * 1.4), CHAO + 0.02, 7.1 + i * 1.05], 0.5 + 0.1 * rnd(i), 0.46 + 0.1 * rnd(i), 0.05, i % 2 ? '#a39cab' : '#918a9b', {seg: 9, rot: [0, i, 0]});
  for (const [x, z, r] of [[-3.8, 8.9, 1.2], [4.4, 10.4, 1.5], [-7.2, 11.6, 1.1], [8.6, 8.2, 0.9]]) o.poe(new THREE.CylinderGeometry(r, r, 0.02, 26), '#4f78c4', {pad: 9, m: matriz([x, CHAO + 0.012, z], [0, 0, 0], [1, 1, 0.55])});
  for (const [x, z] of [[-2.7, 9.4], [2.9, 11.3]]) { o.cil([x, 0.9, z], 0.06, 0.045, 2.4, '#2a2430', {seg: 8}); o.cil([x, CHAO + 0.1, z], 0.13, 0.08, 0.2, '#2a2430', {seg: 8}); o.cil([x, 2.27, z], 0.11, 0.15, 0.32, '#ffe3a0', {seg: 6, pad: 7}); o.cil([x, 2.51, z], 0.22, 0.04, 0.17, '#2a2430', {seg: 6}); }
  for (const [x, r] of [[-10.7, 0.5], [-7.5, 0.42], [-4.6, 0.48], [-3.7, 0.36], [3.9, 0.46], [4.9, 0.38], [9.2, 0.5], [10.4, 0.42]]) { const id = novaPeca(); for (let i = 0; i < 4; i++) o.bola([x + (i - 1.5) * r * 0.5, CHAO + r * (0.55 + 0.25 * (i % 2)), Z + 0.55 + 0.12 * (i % 2)], [r * 0.62, r * 0.68, r * 0.55], i % 2 ? '#2b7350' : '#246345', {id}); }
  return o.geo();
};
/** luz de dentro vista pela janela: painéis que só aparecem para quem está na rua, atrás de quem passa correndo */
export const montaVidros = () => { const o = new Obra(); for (const [a, b] of [[-10.85, -4.15], [-3.85, 3.85], [4.15, 10.85]]) for (const [y0, y1] of [[0.02, 2.95], [3.25, 6.0]]) o.poe(new THREE.PlaneGeometry(b - a, y1 - y0), '#ffb84a', {pad: 10, m: matriz([(a + b) / 2, (y0 + y1) / 2, 2.2])}); return o.geo(); };
/** um risco de raio, feito de pedaços tortos e dois galhos; nasce lá em cima e desce até o horizonte */
export const montaRaio = (k: number) => { const o = new Obra(), id = novaPeca(); const risco = (x: number, y: number, n: number, passo: number, g: number, s: number) => { for (let i = 0; i < n; i++) { const nx = x + (rnd(k * 13 + i * 3.1 + s) - 0.5) * passo * 1.5, ny = y - passo * (0.7 + 0.5 * rnd(k * 7 + i + s)), L = Math.hypot(nx - x, ny - y), w = Math.atan2(ny - y, nx - x); o.caixa([-L / 2 - g * 0.4, -g / 2, -g / 2], [L / 2 + g * 0.4, g / 2, g / 2], '#ffffff', {id, pad: 11, m: matriz([(x + nx) / 2, (y + ny) / 2, 0], [0, 0, w])}); if (s === 0 && (i === 3 || i === 5)) risco(nx, ny, 4, passo * 0.7, g * 0.55, 20 + i); x = nx; y = ny; g *= 0.94; } }; risco(0, 44, 11, 4.4, 0.62, 0); return o.geo(); };
// ---------------- a ponte da serra, num canto longe da casa
export const PONTE: V3 = [90, 0, 0]; const TOPO = 9, VAO = 7, TAB = 26, SAG = 0.6;
/** onde o pé pisa: grama dos dois lados, tábua no meio (a ponte faz uma barriga) */
export const alturaPonte = (x: number) => { const r = (x - PONTE[0]) / VAO; return Math.abs(r) < 1 ? TOPO + 0.085 - SAG * (1 - r * r) : TOPO + 0.14; };
export const xTabua = (i: number) => -VAO + (i + 0.5) * ((2 * VAO) / TAB);
export const montaDesfiladeiro = () => {
  const [X] = PONTE, o = new Obra(); for (const s of [-1, 1]) { for (let i = 0; i < 9; i++) { const y0 = -0.4 + i * 1.05, sai = 0.75 * rnd(i * 3 + s + 5) + (8 - i) * 0.06; const a = X + s * (VAO - sai), b = X + s * 40; o.caixa([Math.min(a, b), y0, -30], [Math.max(a, b), y0 + 1.06, 34 - rnd(i + s) * 0.8], i % 2 ? '#6d6880' : '#5f5a72', {pad: PAD.pedra}); } const a = X + s * (VAO - 0.25), b = X + s * 40; o.caixa([Math.min(a, b), TOPO, -30], [Math.max(a, b), TOPO + 0.14, 34.2], '#33724e', {pad: 12}); for (const z of [-0.8, 0.8]) o.cil([X + s * (VAO + 0.35), TOPO + 0.85, z], 0.12, 0.1, 1.7, MAD, {seg: 9}); }
  o.caixa([X - 9, -0.34, -40], [X + 9, -0.18, 30], '#2f66a8', {pad: 9}); for (let i = 0; i < 46; i++) o.bola([X + (rnd(i) - 0.5) * 11.5, -0.16, -22 + rnd(i + 50) * 32], [0.5 + rnd(i + 9) * 0.7, 0.05, 0.12], '#dcecff', {pad: 9}); for (let i = 0; i < 10; i++) o.bola([X + (rnd(i + 3) - 0.5) * 9, -0.1, -16 + rnd(i + 70) * 22], [0.4 + 0.5 * rnd(i), 0.35 + 0.3 * rnd(i + 4), 0.5], '#565168', {pad: PAD.pedra});
  // relevo das paredes: pedras, mato pendurado na beirada e espuma no pé (a faixa da ponte fica livre)
  const ROCHA = ['#6a6480', '#5a556e', '#78718d', '#4f4a62'], pedra = new THREE.DodecahedronGeometry(1, 0), tufo = new THREE.IcosahedronGeometry(1, 1);
  for (const s of [-1, 1]) {
    const h = (k: number, j: number) => rnd(k * 9.7 + j * 3.1 + (s > 0 ? 500 : 0));
    for (let k = 0; k < 190; k++) { const z = -29 + 62 * h(k, 1), y = -0.1 + 8.6 * h(k, 2), i = clamp(Math.floor((y + 0.4) / 1.05), 0, 8), r = 0.38 + 0.95 * h(k, 3) * h(k, 3) + 0.22 * h(k, 4); if (Math.abs(z) < 1.3 + r) continue; const x = X + s * (VAO - 0.75 * rnd(i * 3 + s + 5) - (8 - i) * 0.06 + 0.3 * r); o.poe(pedra, ROCHA[k % 4], {m: matriz([x, Math.min(y, TOPO - 0.15 - 0.7 * r), z], [0, 0, 0], [0.62 * r, (0.6 + 0.4 * h(k, 8)) * r, (0.9 + 0.5 * h(k, 9)) * r]).multiply(matriz([0, 0, 0], [3 * h(k, 5), 3 * h(k, 6), 3 * h(k, 7)])), pad: PAD.pedra}); }
    for (let k = 0; k < 120; k++) { const z = -29.6 + k * 0.53 + 0.2 * h(k, 11); if (Math.abs(z) < 1.15) continue; const c = 0.1 + 0.22 * h(k, 12); o.poe(tufo, k % 3 ? '#33724e' : '#3f8159', {m: matriz([X + s * (VAO - 0.24), TOPO + 0.06 - 0.5 * c, z], [0, 0, 0], [0.13 + 0.08 * h(k, 13), c, 0.2 + 0.16 * h(k, 14)]), pad: 12}); }
    for (let k = 0; k < 30; k++) { const z = -28 + 60 * h(k, 21); o.poe(tufo, '#dcecff', {m: matriz([X + s * (VAO - 0.75 * rnd(s + 5) - 0.62), -0.17, z], [0, 0, 0], [0.22 + 0.2 * h(k, 22), 0.05, 0.5 + 0.7 * h(k, 23)]), pad: 9}); }
  }
  // placa de madeira na chegada
  o.cil([X + VAO + 1.7, TOPO + 0.8, 2.3], 0.07, 0.06, 1.7, MAD, {seg: 8}); const m = matriz([X + VAO + 1.7, TOPO + 1.35, 2.38], [0, -0.25, 0.04]); o.caixa([-0.95, -0.3, 0], [0.95, 0.34, 0.08], '#a4612f', {m, pad: 1}); texto(o, 'PONTE', m.clone().multiply(matriz([0, -0.17, 0.08])), 0.36, CREME);
  const pinho = (x: number, z: number, k: number) => { o.cil([x, TOPO + 0.6 * k, z], 0.17 * k, 0.12 * k, 1.5 * k, '#4a2f20'); for (let i = 0; i < 4; i++) o.cil([x, TOPO + (1.55 + i * 0.95) * k, z], (1.35 - i * 0.28) * k, 0.06, 1.45 * k, i % 2 ? '#1f5a45' : '#24664d', {seg: 11, rot: [0, i, 0]}); }; for (const [x, z, k] of [[-10, -4, 1.3], [-12.5, 1.5, 1.6], [-15, -7, 1.9], [-9.4, -11, 1.4], [10.4, -5, 1.5], [13.4, -1.5, 1.2], [15.5, -8, 1.9], [11, -13, 1.6], [18, 1, 1.7], [-12, 9, 1.5], [-16, 14, 1.9], [-10.6, 18, 1.4], [13, 9.5, 1.5], [16.5, 14, 1.9], [11.4, 19, 1.5]] as [number, number, number][]) pinho(X + x, z, k);
  return o.geo();
};
export const tabua = (o: Obra) => { o.caixa([-0.21, -0.035, -0.72], [0.21, 0.035, 0.72], '#a4703f', {pad: 1}); for (const s of [-1, 1]) o.cil([0, 0.02, s * 0.74], 0.03, 0.03, 0.62, '#d9c6a0', {rot: [0, 0, HP], seg: 6}); };
/** onde fica cada tábua: ponte inteira até `q`; depois ela parte no meio, as duas metades batem nos paredões e umas tábuas caem no rio */
export const tabuaEm = (i: number, u: number): {p: V3; r: V3} => {
  const [X] = PONTE, x = xTabua(i), s = Math.sign(x), d = VAO - Math.abs(x), y0 = TOPO + 0.05 - SAG * (1 - (x / VAO) ** 2), incl = Math.atan((2 * SAG * x) / (VAO * VAO));
  if (u <= 0) return {p: [X + x, y0 + 0.03 * Math.sin(i * 1.3 + u * 9), 0], r: [0.035 * Math.sin(i * 0.7 + u * 7), 0, incl]};
  if (Math.abs(x) < 2.2) { const y = y0 + (0.6 + rnd(i) * 1.5) * u - 5.6 * u * u, agua = y < -0.12; return {p: [X + x + (rnd(i + 3) - 0.5) * 1.8 * u, Math.max(-0.12, y), (rnd(i + 8) - 0.5) * 2.2 * u], r: agua ? [0.12, rnd(i) * 3, 0.1] : [u * (3 + 4 * rnd(i)), u * 2, incl + u * (4 + 3 * rnd(i + 1))]}; }
  const fim = Math.PI * 0.48, q = clamp(u / 0.85), th = u < 0.85 ? 0.2 + (fim - 0.2) * q * q : fim - 0.3 * Math.exp(-3.2 * (u - 0.85)) * Math.abs(Math.sin((u - 0.85) * 6.5)), an = th * (0.8 + 0.2 * (d / VAO)), k = clamp(u / 0.18); return {p: [X + lerp(x, s * (VAO - d * Math.cos(an)), k), lerp(y0, TOPO + 0.05 - d * Math.sin(an), k), 0], r: [0, 0, lerp(incl, s * an, k)]};
};
/** a ponte desmontando atrás de quem corre: a tábua treme, solta e cai no rio; `w` = segundos desde que ela soltou */
export const tabuaCai = (i: number, w: number, t: number): {p: V3; r: V3; agua: number} => {
  const b = tabuaEm(i, -t); if (w <= 0) { const k = clamp(1 + w / 0.35); return {p: [b.p[0], b.p[1] + 0.025 * k * Math.sin(w * 70), 0], r: [b.r[0] + 0.12 * k * Math.sin(w * 55), 0, b.r[2] + 0.1 * k * Math.sin(w * 47 + 1)], agua: -1}; }
  const v = 0.9, y0 = b.p[1], fim = (v + Math.sqrt(v * v + 19.6 * (y0 + 0.12))) / 9.8, a = Math.min(w, fim), y = y0 + v * a - 4.9 * a * a, x = b.p[0] + (rnd(i) - 0.5) * 1.5 * a, z = (rnd(i + 8) - 0.5) * 1.8 * a; if (w >= fim) return {p: [x, -0.13 + 0.03 * Math.sin(t * 3 + i), z + 0.7 * (w - fim)], r: [0.12, rnd(i) * 3 + 0.3 * (w - fim), 0.08], agua: w - fim};
  return {p: [x, y, z], r: [w * (2.5 + 4 * rnd(i)), w * 2 * (rnd(i + 5) - 0.5), b.r[2] + w * 6 * (rnd(i + 1) - 0.35)], agua: -1};
};
export const TABUAS = TAB;
