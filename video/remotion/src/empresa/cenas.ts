// A cena de teste: a Neon queimando as provas, a calçada de oito anos antes, as três rivais e a cidade. Câmera e gestos em função do tempo.
import * as THREE from 'three';
import {Camera, clamp, Clima, lerp, Marca, MARCAS, mix, onda, Palco, rnd, suave, vai, Vec} from './base';
import {passa, poseChapa, voo} from './comum';
import {montaFilme} from './filme';
import {Calcada, cedula, ESPATULA, espatula, folha, LUGAR, maco, Sala} from './cenarios';
import {Cidade} from './cidade';
import {Exec, Pose} from './gente';
import {bancada} from './bancada';
import {ensaio} from './ensaio';
import {DUR, marca} from './tempo';
const FILME = marca('paz.ini'), M = {frente: marca('fogo.frente'), pensa: marca('fogo.pensa'), some: marca('fogo.some'), volta: marca('fogo.volta'), rua: marca('calcada.ini'), nota: marca('calcada.nota'), regra: marca('regra.ini'), opus: marca('regra.opus'), astra: marca('regra.astra'), neon: marca('regra.neon'), cidade: marca('regra.cidade'), anos: marca('regra.anos'), decide: marca('regra.decide'), segredo: marca('regra.segredo'), titulo: marca('regra.titulo')};
/** quando cada folha é solta em cima do fogo; a última vai junto com o maço inteiro */
const QUEDA = [1.0, 3.6, 4.95, 6.25, 8.3, 9.6, 10.9], TODAS = [...QUEDA, M.some + 0.06];
/** a Neon na sala: a direita mostra a folha, solta, busca outra no maço da esquerda; no fim joga tudo */
const poseFogo = (t: number): Pose => {
  const jogou = vai(t, M.some - 0.1, M.some + 0.26), porta = passa(t, M.frente + 0.55, M.frente + 0.95, M.frente + 2.0, M.frente + 2.5), lente = passa(t, 1.3, 1.65, 2.35, 2.7), pavor = vai(t, M.pensa - 0.3, M.pensa + 0.4), brava = vai(t, M.some - 0.45, M.some - 0.1); let busca = 0, abre = 0;
  for (const q of QUEDA) { const d = t - q; if (d > -0.05 && d < 1.05) { busca = passa(d, 0.12, 0.5, 0.62, 1.02); abre = passa(d, -0.05, 0.06, 0.5, 0.6); } }
  const treme = pavor * (1 - brava) * 0.006, D = mix(mix([-0.13, 0.33, 0.37], [0.098, 0.242, 0.32], busca), [-0.13, 0.26, 0.43], jogou);
  return {x: 0, z: 0.28, gira: 0, inclina: 0.1 + jogou * 0.08, torce: porta * -0.14, cabX: 0.24 - porta * 0.2 - lente * 0.24 - pavor * 0.2 * (1 - brava) + jogou * 0.1, cabY: porta * -0.78 + lente * 0.06 + onda(t * 2, 9) * 0.07 * pavor, cabZ: -0.04 - pavor * 0.05,
    E: mix([0.25, 0.13, 0.29], [0.2, 0.27, 0.42], jogou), dE: mix([-0.1, 0.12, 0.98], [-0.3, -0.25, 0.92], jogou), pE: mix([0, 0.98, -0.12], [-0.9, -0.35, -0.2], jogou), mE: jogou > 0.5 ? 'solta' : 'bandeja', fechaE: lerp(0.15, 0.1, jogou),
    D: [D[0] + onda(t * 9, 3) * treme, D[1] + onda(t * 1.3, 2) * 0.006, D[2] + onda(t * 10, 7) * treme], dD: mix(mix([0.22, 0.27, 0.93], [0.35, 0, 0.94], busca), [0.12, -0.25, 0.95], jogou), pD: mix([0, -0.95, 0.27], [0, -1, 0.05], busca), mD: 'pinca', fechaD: lerp(lerp(0.75, 0.34, abre), 0.12, jogou),
    olho: 1 + porta * 0.25 + pavor * 0.12 + lente * 0.1, triste: (0.45 + pavor * 0.4) * (1 - brava), raiva: brava * 0.9, olhaX: onda(t * 1.6, 4) * 0.45 * pavor * (1 - brava) - porta, olhaY: -0.55 * (1 - Math.max(pavor * (1 - brava), lente, porta))};
};
export const monta = (p: Palco) => {
  const sala = new Sala(), rua = new Calcada(), cid = new Cidade(), terno = {} as Record<Marca, Exec>, avental = {} as Record<Marca, Exec>, notas = {} as Record<Marca, THREE.Object3D>; p.cena.add(sala.g, rua.g, cid.g); const topo = new THREE.DirectionalLight('#7f93ff', 0.9); topo.position.set(40, 80, 30); const ceu = new THREE.Group(); ceu.add(topo, new THREE.HemisphereLight('#3b4aa0', '#ff9a4a', 0.5)); p.cena.add(ceu);
  for (const q of MARCAS) { terno[q] = new Exec(q); avental[q] = new Exec(q, true); p.cena.add(terno[q].raiz, avental[q].raiz); const l = q === 'astra' ? -1 : 1, n = cedula(), esp = (v: Vec): Vec => [v[0] * l, v[1], v[2]]; n.position.set(l * 0.062, -0.029, 0); n.rotation.z = Math.PI - l * 0.07; notas[q] = n; avental[q].pega(l > 0 ? -1 : 1, n, 'pinca'); avental[q].prende(l, esp(ESPATULA.W), esp(ESPATULA.d), esp(ESPATULA.p), espatula(l)); }
  const neon = terno.neon, naMao = folha(), monte = maco(), gancho = neon.pega(-1, naMao, 'pinca'), solta = TODAS.map(() => folha()), chuva = Array.from({length: 14}, (_, i) => folha(i % 2 ? 'RECIBOS' : 'CONTRATO', i % 2 ? 'POR FORA' : 'DA MERENDA')); naMao.position.y = -0.1385; neon.pega(1, monte, 'bandeja'); sala.g.add(...solta, ...chuva);
  const filme = montaFilme({p, sala, rua, cid, ceu, terno, avental, notas, naMao, monte, fogoCena: (t) => fogoCena(t), ruaCena: (t) => ruaCena(t), soltas: [...solta, ...chuva]});
  // o vidro das cabeças reflete o ambiente com força própria
  p.cena.traverse((o) => { const m = (o as THREE.Mesh).material; if (m instanceof THREE.MeshPhysicalMaterial) { m.envMap = p.cena.environment; m.envMapIntensity = (m.userData.env as number | undefined) ?? 1.3; } });
  // de onde cada folha cai: a posição exata da mão no instante em que ela abre
  const saida = TODAS.map((q) => { neon.aplica(poseFogo(q), q); gancho.rotation.set(0, 0, 0); neon.raiz.updateMatrixWorld(true); const a = new THREE.Vector3(), b = new THREE.Quaternion(); naMao.matrixWorld.decompose(a, b, new THREE.Vector3()); return {a, b}; }); neon.aplica(poseFogo(M.some + 0.08), M.some + 0.08); neon.raiz.updateMatrixWorld(true); const joga = monte.localToWorld(new THREE.Vector3(0, 0.15, 0)), R = new THREE.Quaternion(), EU = new THREE.Euler();
  const fogoCena = (t: number): [Camera, Clima] => {
    sala.g.visible = sala.provas.visible = true; for (const q of MARCAS) terno[q].raiz.visible = q === 'neon'; neon.aplica(poseFogo(t), t);
    const forte = TODAS.reduce((a, q) => Math.max(a, t > q + 0.35 ? Math.exp(-(t - q - 0.35) * 1.7) : 0), 0) * 0.55 + (t > M.some + 0.35 ? 1.5 * Math.exp(-(t - M.some - 0.35) * 0.5) : 0); sala.aplica(t, 0.3 + forte, vai(t, M.frente - 0.3, M.frente + 0.5)); cid.g.visible = true; cid.g.position.set(4, -27, -128); cid.aplica(t);
    let ant = -9, sobe = 1; for (const q of QUEDA) if (t >= q) { ant = q; sobe = vai(t - q, 0.6, 0.98); } naMao.visible = (t < QUEDA[0] || t > ant + 0.58) && t < TODAS[TODAS.length - 1]; gancho.rotation.set(-0.95 * (1 - sobe) + onda(t * 2.2, 2) * 0.05, onda(t * 1.7, 5) * 0.05, 0); monte.visible = t < M.some + 0.1;
    solta.forEach((f, k) => { const d = t - TODAS[k]; f.visible = d >= 0 && d < 0.56; if (!f.visible) return; const {a, b} = saida[k], u = clamp(d / 0.5); f.position.set(lerp(a.x, 0.02, u * u), Math.max(0.42, a.y - 0.25 * d - 1.75 * d * d), lerp(a.z, 0.92, u)); f.quaternion.copy(b).multiply(R.setFromEuler(EU.set(-d * 2.1, Math.sin(d * 7) * 0.25, Math.sin(d * 9 + k) * 0.22))); f.scale.setScalar(1 - clamp((d - 0.4) / 0.16) * 0.75); });
    chuva.forEach((f, k) => { const d = t - M.some - 0.1 - k * 0.018; f.visible = d > 0 && d < 0.95 + rnd(k) * 0.5; if (!f.visible) return; const dentro = k < 9, a = rnd(k * 3) * 6.28, x1 = dentro ? Math.cos(a) * 0.1 : Math.cos(a) * 0.85, z1 = 0.92 + (dentro ? Math.sin(a) * 0.1 : Math.sin(a) * 0.55), kk = clamp(d / 0.8); f.position.set(lerp(joga.x, x1, kk), Math.max(dentro ? 0.4 : 0.01, joga.y + 0.7 * d - 1.85 * d * d), lerp(joga.z, z1, kk)); f.rotation.set(-1.4 - d * (2 + rnd(k) * 4), d * (rnd(k + 2) - 0.5) * 7, d * 3); });
    const cl: Clima = {expo: 1.12, brilho: 0.5, dens: 0.0055, neblina: '#0a0c1e', env: 0.16};
    if (t < 1.75) return [t < 0.8 ? voo(t, 0, 0.8, {pos: [0.2, 1.1, 1.84], alvo: [0.01, 1.02, 0.77], fov: 25}, {pos: [0.17, 1.11, 1.76], alvo: [0.01, 1.03, 0.77], fov: 25}) : voo(t, 0.8, 1.75, {pos: [0.17, 1.11, 1.76], alvo: [0.01, 1.03, 0.77], fov: 25}, {pos: [0.12, 1.5, 2.3], alvo: [0, 1.64, 0.36], fov: 31}), cl];
    if (t < M.frente) return [voo(t, 1.75, M.frente, {pos: [0.12, 1.5, 2.3], alvo: [0, 1.64, 0.36], fov: 31}, {pos: [0.05, 1.53, 2.15], alvo: [0, 1.66, 0.36], fov: 31}), cl];
    if (t < M.pensa) return [voo(t, M.frente, M.pensa, {pos: [-1.35, 0.72, 3.75], alvo: [0.12, 1.22, 0.1], fov: 37, rola: 0.02}, {pos: [-0.8, 0.82, 3.05], alvo: [0.06, 1.28, 0.1], fov: 37}), {...cl, treme: 0.22}];
    if (t < M.some - 0.12) return [voo(t, M.pensa, M.some, {pos: [0.72, 1.74, 2.35], alvo: [0.33, 1.69, 0.36], fov: 28}, {pos: [0.55, 1.74, 2.05], alvo: [0.31, 1.7, 0.36], fov: 28}), cl];
    return [voo(t, M.some - 0.12, M.volta, {pos: [1.25, 2.35, 2.85], alvo: [0.52, 1.27, 0.5], fov: 40}, {pos: [1, 2.2, 3.05], alvo: [0.5, 1.28, 0.5], fov: 40}), {...cl, treme: 0.5}];
  };
  const ruaCena = (t: number): [Camera, Clima] => {
    rua.g.visible = true; rua.aplica(t); cid.g.visible = true; cid.g.position.set(0, -2, -124); cid.aplica(t); const so = t < M.regra;
    for (const q of MARCAS) {
      const e = avental[q], s = q === 'astra' ? -1 : 1; e.raiz.visible = rua.tendas[q].visible = !so || q === 'neon'; if (!e.raiz.visible) continue; const ini = M[q], meu = passa(t, ini - 0.3, ini + 0.35, ini + 2.6, ini + 3.1);
      if (so) { const n = vai(t, M.nota - 0.55, M.nota + 0.1); e.aplica(poseChapa(q, t, n, {cabX: lerp(0.24, 0, n), cabY: lerp(-0.3, 0.2, n), cabZ: 0.05 * n, olhaX: -0.7 * (1 - n), olhaY: -0.4 * (1 - n), sorri: lerp(0.35, 1, n), triste: 0.25 * (1 - n)}), t); continue; }
      const olha = vai(t, M.regra + 0.8, M.regra + 1.5) * (1 - meu), lado = q === 'opus' ? 1 : q === 'neon' ? -1 : Math.sin((t - M.regra) * 1.7); e.aplica(poseChapa(q, t, 0.35 + 0.65 * meu, {cabX: 0.12 * (1 - meu), cabY: lado * 0.42 * olha + s * 0.2 * meu, cabZ: q === 'astra' ? -0.1 * meu : 0.06 * meu, olhaX: lado * 0.8 * olha, olhaY: -0.3 * (1 - meu), sorri: q === 'opus' ? 0.75 : 1, raiva: q === 'opus' ? 0.3 * meu : 0}), t);
    }
    const cl: Clima = {expo: 1.08, brilho: 0.42, dens: 0.0085, neblina: '#0b0d20', env: 0.2};
    if (so) return [voo(t, M.rua, M.regra, {pos: [4.3, 1.2, 4.7], alvo: [2.6, 1.17, 0], fov: 33}, {pos: [3.4, 1.35, 4.15], alvo: [2.5, 1.12, 0], fov: 33}), {...cl, glitch: 0.5 * (1 - vai(t, M.rua, M.rua + 0.35))}];
    if (t < M.opus - 0.12) return [voo(t, M.regra, M.opus, {pos: [2.1, 1.25, 6.6], alvo: [1, 1.15, 0], fov: 40}, {pos: [-0.5, 1.45, 7.3], alvo: [-0.1, 1.22, 0], fov: 40}), cl];
    const q: Marca = t < M.astra - 0.12 ? 'opus' : t < M.neon - 0.12 ? 'astra' : 'neon', x = LUGAR[q], s = q === 'astra' ? -1 : 1, a = M[q] - 0.12; return [voo(t, a, a + 2.4, {pos: [x + s * 0.8, 1.5, 2.75], alvo: [x - s * 0.17, 1.47, 0], fov: 30}, {pos: [x + s * 0.55, 1.55, 2.45], alvo: [x - s * 0.17, 1.49, 0], fov: 30}), cl];
  };
  const cidadeCena = (t: number, fim: boolean): [Camera, Clima] => {
    ceu.visible = true; cid.g.visible = true; cid.g.position.set(0, 0, 0); const n = fim ? 16 : 1 + 15 * clamp((t - M.cidade - 0.5) / (M.decide - M.cidade - 0.9)) ** 1.35; cid.aplica(t, {opus: n, astra: n, neon: n});
    const k = fim ? 1 : suave((t - M.cidade) / 5.4), u = fim ? 1.05 + (t - M.titulo) * 0.035 : (t - M.cidade) * 0.09, r = fim ? 116 + (t - M.titulo) * 4 : lerp(66, 108, k), y = fim ? 72 + (t - M.titulo) * 3 : lerp(47, 68, k); return [{pos: [Math.sin(u + 0.5) * r, y, Math.cos(u + 0.5) * r], alvo: [0, fim ? 14 : lerp(12, 10, k), 0], fov: 38}, {expo: 1.25, brilho: 0.6, dens: 0.0042, neblina: '#0a0d24', env: 0.35}];
  };
  // três pensamentos de uma vez: as rivais se medem de canto de olho e, no "você vê", as três encaram a lente
  const segredoCena = (t: number): [Camera, Clima] => {
    sala.g.visible = true; sala.provas.visible = false; cid.g.visible = true; cid.g.position.set(4, -27, -128); cid.aplica(t); naMao.visible = monte.visible = false; [...solta, ...chuva].forEach((f) => { f.visible = false; });
    const cam = voo(t, M.segredo, M.titulo, {pos: [-0.35, 1.5, 3.7], alvo: [0, 1.5, -0.5], fov: 38}, {pos: [0.25, 1.55, 3.05], alvo: [0, 1.52, -0.5], fov: 38}), olho = vai(t, M.segredo + 4.15, M.segredo + 4.42), para = passa(t, M.segredo + 2.5, M.segredo + 2.85, M.segredo + 4.15, M.segredo + 4.32), lente = vai(t, M.segredo + 4.17, M.segredo + 4.38);
    MARCAS.forEach((q, i) => {
      const e = terno[q], x = (i - 1) * 1.02, z = i === 1 ? -0.35 : -0.55, gira = -x * 0.1, reto = Math.atan2(cam.pos[0] - x, cam.pos[2] - z) - gira, lado = i === 0 ? 1 : i === 2 ? -1 : Math.sin((t - M.segredo - 2.5) * 3.6) > 0 ? 1 : -1; e.raiz.visible = true;
      const corpo: Partial<Pose> = i === 0 ? {E: [0.07, 0.02, -0.18], D: [-0.07, 0, -0.19], dE: [-0.5, -0.8, -0.1], dD: [0.5, -0.8, -0.1], pE: [0, 0, 1], pD: [0, 0, 1]} : i === 1 ? {E: [0.078, 0.13, 0.235], D: [-0.078, 0.13, 0.235], dE: [-0.42, 0.62, 0.66], dD: [0.42, 0.62, 0.66], pE: [-0.9, -0.3, -0.2], pD: [0.9, -0.3, -0.2], fechaE: 0.1, fechaD: 0.1} : {E: [0.245, 0.07, 0.02], dE: [-0.45, -0.6, 0.6], pE: [-0.8, 0.2, -0.4], fechaE: 0.6, D: [-0.25, -0.03, 0.09], fechaD: 0.45};
      e.aplica({E: [0.25, -0.03, 0.09], D: [-0.25, -0.03, 0.09], ...corpo, x, z, gira, torce: para * lado * 0.05, cabY: para * lado * 0.13 + lente * reto, cabX: 0.03 - lente * 0.02, cabZ: lente * (i - 1) * -0.07, olhaX: para * lado * 1.15, olho: 1 - para * 0.45 + lente * 0.12, sorri: 0.8 + lente * 0.2, raiva: para * 0.5 + lente * 0.35}, t);
    });
    return [{...cam, fov: cam.fov - 4.5 * olho, alvo: [cam.alvo[0], cam.alvo[1] + 0.07 * olho, cam.alvo[2]]}, {expo: 1.2, brilho: 0.5, dens: 0.0055, neblina: '#0a0c1e', env: 0.3}];
  };
  let prova: ReturnType<typeof ensaio> | null = null, banca: ReturnType<typeof bancada> | null = null;
  return (t0: number) => {
    if (t0 >= 12000 && t0 < 13000) { p.cena.children.forEach((o) => { o.visible = false; }); banca ??= bancada(p); const [c, k, q] = banca(Math.floor(t0 - 12000)); p.desenha(c, k, q); p.cena.overrideMaterial = null; p.cam.near = 0.05; const b = p.cena.getObjectByName('bancada'); if (b) b.visible = false; return; }
    if (t0 >= 10000 && t0 < 20000) { p.cena.children.forEach((o) => { o.visible = false; }); prova ??= ensaio(p); const [c, k] = prova(Math.floor(t0 - 10000)); p.desenha(c, k, 1); return; }
    const t = Math.min(t0, DUR - 0.001), palcoEnsaio = p.cena.getObjectByName('ensaio'); if (palcoEnsaio) palcoEnsaio.visible = false; sala.g.visible = rua.g.visible = cid.g.visible = ceu.visible = false; for (const q of MARCAS) { for (const e of [terno[q], avental[q]]) { e.raiz.visible = false; e.raiz.scale.setScalar(1); } notas[q].visible = true; } filme.esconde(); let r: [Camera, Clima];
    if (t0 >= 20000) r = filme.capa(Math.round(t0 - 20000)); else if (t >= FILME) r = filme.cena(t); else if (t < M.rua) { const v = t - M.volta; r = v < 0 ? fogoCena(t) : fogoCena(Math.max(0.05, M.volta - v * v * 14 - v * 2)); if (v >= 0) r[1] = {...r[1], glitch: 0.35 + v * 0.8, expo: 1.12 + v * 0.8}; } else if (t < M.cidade - 0.1) r = ruaCena(t); else if (t < M.decide - 0.1) r = cidadeCena(t, false); else if (t < M.segredo - 0.1) r = filme.cena(t); else if (t < M.titulo - 0.1) r = segredoCena(t); else r = cidadeCena(t, true);
    p.desenha(r[0], r[1], t);
  };
};
