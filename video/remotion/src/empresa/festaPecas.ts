// festaPecas.ts
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {COR, NOME, grupo, malha, pinta, rnd} from './base';
import type {Marca, Vec} from './base';

const TAU = Math.PI * 2;
const {sin, cos, sqrt, abs, pow} = Math;

type Cor = string | THREE.Color;
type Perfil = [number, number, string, number?];
type Pintor = (
  cor: THREE.Color,
  angulo: number,
  altura: number,
  raio: number,
) => void;

const zero: Vec = [0, 0, 0];

function corLinear(c: Cor): THREE.Color {
  return typeof c === 'string' ? new THREE.Color(c) : c.clone();
}

function misturar(a: string, b: string, t: number): THREE.Color {
  return new THREE.Color(a).lerp(new THREE.Color(b), t);
}

function limitar(x: number): number {
  return Math.max(0, Math.min(1, x));
}

function padrao(
  rugosidade: number,
  metal = 0,
): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({
    color: 0xffffff,
    vertexColors: true,
    roughness: rugosidade,
    metalness: metal,
    side: THREE.FrontSide,
  });
}

// Todas as peças de um lote terminam com os mesmos atributos.
class Lote {
  private readonly partes: THREE.BufferGeometry[] = [];

  constructor(private readonly rgba = false) {}

  add(
    geometria: THREE.BufferGeometry,
    cor: Cor = '#ffffff',
    pos: Vec = zero,
    rot: Vec = zero,
    alfa = 1,
  ): void {
    const g = geometria.index
      ? geometria.toNonIndexed()
      : geometria;

    const n = g.getAttribute('position').count;

    if (!g.getAttribute('normal')) {
      g.computeVertexNormals();
    }

    if (!g.getAttribute('uv')) {
      g.setAttribute(
        'uv',
        new THREE.BufferAttribute(new Float32Array(n * 2), 2),
      );
    }

    const anterior = g.getAttribute('color');
    const canais = this.rgba ? 4 : 3;
    const cores = new Float32Array(n * canais);
    const tinta = corLinear(cor);

    for (let i = 0; i < n; i++) {
      const k = i * canais;
      cores[k] = tinta.r * (anterior ? anterior.getX(i) : 1);
      cores[k + 1] = tinta.g * (anterior ? anterior.getY(i) : 1);
      cores[k + 2] = tinta.b * (anterior ? anterior.getZ(i) : 1);

      if (this.rgba) {
        cores[k + 3] = alfa * (
          anterior && anterior.itemSize === 4
            ? anterior.getW(i)
            : 1
        );
      }
    }

    g.setAttribute('color', new THREE.BufferAttribute(cores, canais));

    if (rot[0] || rot[1] || rot[2]) {
      g.applyMatrix4(
        new THREE.Matrix4().makeRotationFromEuler(
          new THREE.Euler(rot[0], rot[1], rot[2]),
        ),
      );
    }

    if (pos[0] || pos[1] || pos[2]) {
      g.translate(pos[0], pos[1], pos[2]);
    }

    this.partes.push(g);
  }

  giro(
    perfil: Perfil[],
    lados = 32,
    pos: Vec = zero,
    rot: Vec = zero,
    pintar?: Pintor,
  ): void {
    this.add(revolucao(perfil, lados, pintar), '#ffffff', pos, rot);
  }

  fechar(): THREE.BufferGeometry {
    const g = mergeGeometries(this.partes, false);

    if (!g) {
      throw new Error('Não foi possível reunir as geometrias da festa.');
    }

    for (const parte of this.partes) {
      parte.dispose();
    }

    this.partes.length = 0;
    g.computeBoundingSphere();
    return g;
  }

  objeto(material: THREE.Material, nome: string): THREE.Mesh {
    const m = malha(this.fechar(), material);
    m.name = nome;
    return m;
  }
}

// O perfil percorre o fundo, a parede externa e depois a interna.
function revolucao(
  perfil: Perfil[],
  lados: number,
  pintar?: Pintor,
): THREE.BufferGeometry {
  const pos: number[] = [];
  const normais: number[] = [];
  const uv: number[] = [];
  const cores: number[] = [];
  const indices: number[] = [];

  const ultimo = perfil.length - 1;
  const passo = lados + 1;

  for (let j = 0; j <= ultimo; j++) {
    const [r, y, tinta, alfa = 1] = perfil[j];

    const antes = perfil[Math.max(0, j - 1)];
    const depois = perfil[Math.min(ultimo, j + 1)];

    let nr = 0;
    let ny = 0;

    if (j > 0) {
      const dr = r - antes[0];
      const dy = y - antes[1];
      const d = Math.hypot(dr, dy) || 1;
      nr += dy / d;
      ny -= dr / d;
    }

    if (j < ultimo) {
      const dr = depois[0] - r;
      const dy = depois[1] - y;
      const d = Math.hypot(dr, dy) || 1;
      nr += dy / d;
      ny -= dr / d;
    }

    const d = Math.hypot(nr, ny) || 1;
    nr /= d;
    ny /= d;

    if (r === 0) {
      nr = 0;
      ny = ny < 0 ? -1 : 1;
    }

    for (let i = 0; i <= lados; i++) {
      const u = i / lados;
      const a = TAU * (u - 0.5);
      const s = sin(a);
      const c = cos(a);
      const tintaLocal = new THREE.Color(tinta);

      if (pintar) {
        pintar(tintaLocal, a, y, r);
      }

      pos.push(r * s, y, r * c);
      normais.push(nr * s, ny, nr * c);
      uv.push(u, j / ultimo);
      cores.push(tintaLocal.r, tintaLocal.g, tintaLocal.b, alfa);

      if (j < ultimo && i < lados) {
        const k = j * passo + i;

        if (r > 0) {
          indices.push(k, k + 1, k + passo);
        }

        if (perfil[j + 1][0] > 0) {
          indices.push(k + 1, k + passo + 1, k + passo);
        }
      }
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(normais, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(cores, 4));
  g.setIndex(indices);
  return g;
}

function grade(
  nx: number,
  ny: number,
  ponto: (u: number, v: number, i: number, j: number) => Vec,
  inverter = false,
  fecharCostura = false,
): THREE.BufferGeometry {
  const p: number[] = [];
  const uv: number[] = [];
  const ind: number[] = [];

  for (let j = 0; j <= ny; j++) {
    for (let i = 0; i <= nx; i++) {
      const u = i / nx;
      const v = j / ny;
      const [x, y, z] = ponto(u, v, i, j);

      p.push(x, y, z);
      uv.push(u, 1 - v);

      if (i === nx || j === ny) continue;

      const a = j * (nx + 1) + i;
      const b = a + 1;
      const c = a + nx + 1;
      const d = c + 1;

      if (inverter) {
        ind.push(a, c, b, b, c, d);
      } else {
        ind.push(a, b, c, b, d, c);
      }
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(ind);
  g.computeVertexNormals();

  if (fecharCostura) {
    const n = g.getAttribute('normal');
    const a = new THREE.Vector3();
    const b = new THREE.Vector3();

    for (let j = 0; j <= ny; j++) {
      const i = j * (nx + 1);
      a.fromBufferAttribute(n, i);
      b.fromBufferAttribute(n, i + nx);
      a.add(b).normalize();
      n.setXYZ(i, a.x, a.y, a.z);
      n.setXYZ(i + nx, a.x, a.y, a.z);
    }
  }

  return g;
}

function colorir(
  g: THREE.BufferGeometry,
  fn: (x: number, y: number, z: number, i: number) => THREE.Color,
): THREE.BufferGeometry {
  const p = g.getAttribute('position');
  const cores = new Float32Array(p.count * 3);

  for (let i = 0; i < p.count; i++) {
    const c = fn(p.getX(i), p.getY(i), p.getZ(i), i);
    cores[i * 3] = c.r;
    cores[i * 3 + 1] = c.g;
    cores[i * 3 + 2] = c.b;
  }

  g.setAttribute('color', new THREE.BufferAttribute(cores, 3));
  return g;
}

function elipsoide(
  rx: number,
  ry: number,
  rz: number,
  lados = 8,
  aneis = 5,
): THREE.BufferGeometry {
  return new THREE.SphereGeometry(1, lados, aneis).scale(rx, ry, rz);
}

function grao(
  rx: number,
  ry: number,
  rz: number,
): THREE.BufferGeometry {
  const g = new THREE.IcosahedronGeometry(1, 0);
  const p = g.getAttribute('position');
  const n = g.getAttribute('normal');

  for (let i = 0; i < p.count; i++) {
    n.setXYZ(i, p.getX(i), p.getY(i), p.getZ(i));
  }

  return g.scale(rx, ry, rz);
}

function tubo(
  pontos: Vec[],
  raio: number,
  segmentos: number,
  lados = 5,
): THREE.BufferGeometry {
  const curva = new THREE.CatmullRomCurve3(
    pontos.map(([x, y, z]) => new THREE.Vector3(x, y, z)),
  );

  return new THREE.TubeGeometry(curva, segmentos, raio, lados, false);
}

function reflexoInox(
  c: THREE.Color,
  a: number,
  y: number,
): void {
  const faixa = (centro: number, foco: number): number =>
    pow(Math.max(0, cos(a - centro)), foco);

  const luz =
    0.65 +
    0.34 * faixa(-0.68, 9) +
    0.68 * faixa(0.93, 52) +
    0.44 * faixa(-2.3, 24) +
    0.19 * faixa(2.65, 13) -
    0.24 * faixa(0.44, 19);

  c.multiplyScalar(luz * (0.98 + 0.02 * sin(y * 780)));
  c.b *= 1.025;
}

function reflexoVidro(
  c: THREE.Color,
  a: number,
  y: number,
): void {
  const claro =
    pow(Math.max(0, cos(a + 0.93 + 0.55 * y)), 43) +
    0.85 * pow(Math.max(0, cos(a - 1.16)), 65) +
    0.34 * pow(Math.max(0, cos(a + 2.62)), 24);

  c.multiplyScalar(0.83 + claro * 2.2);
}

// -----------------------------------------------------------------------------
// Taça
// -----------------------------------------------------------------------------

export function taca(cheia = 1): THREE.Group {
  const lote = new Lote(true);
  const nivel = limitar(Number.isFinite(cheia) ? cheia : 1);
  const lados = 28;

  const gelo = '#d5f3fa';
  const brilho = '#f3ffff';

  lote.giro([
    [0,       -0.0520, gelo,    0.16],
    [0.0270,  -0.0520, gelo,    0.22],
    [0.0323,  -0.0517, brilho,  0.40],
    [0.0330,  -0.0508, brilho,  0.58],
    [0.0323,  -0.0498, brilho,  0.40],
    [0.0230,  -0.0490, gelo,    0.16],
    [0.0100,  -0.0475, gelo,    0.24],
    [0.0048,  -0.0450, brilho,  0.34],
    [0.0030,  -0.0410, gelo,    0.35],
    [0.0025,  -0.0340, brilho,  0.27],
    [0.0024,   0.0330, brilho,  0.26],
    [0.0029,   0.0400, gelo,    0.32],
    [0.0045,   0.0450, brilho,  0.35],
    [0.0071,   0.0490, brilho,  0.28],
  ], lados, zero, zero, reflexoVidro);

  // A parede interna é desenhada antes do líquido e da parede externa.
  const interno: Perfil[] = [
    [0.0281, 0.1821, brilho, 0.12],
    [0.0287, 0.1720, gelo,   0.06],
    [0.0302, 0.1450, gelo,   0.06],
    [0.0305, 0.1170, gelo,   0.07],
    [0.0285, 0.0940, gelo,   0.08],
    [0.0235, 0.0770, gelo,   0.09],
    [0.0160, 0.0650, gelo,   0.12],
    [0.0080, 0.0580, brilho, 0.17],
    [0,      0.0565, brilho, 0.21],
  ];

  lote.giro(interno, lados, zero, zero, reflexoVidro);

  function raioInterno(y: number): number {
    for (let i = 1; i < interno.length; i++) {
      const a = interno[i - 1];
      const b = interno[i];

      if (y >= b[1]) {
        const k = limitar((y - b[1]) / (a[1] - b[1]));
        return b[0] + (a[0] - b[0]) * k;
      }
    }

    return 0;
  }

  if (nivel > 0.001) {
    const fundo = 0.0570;
    const topo = fundo + 0.105 * nivel;
    const raio = Math.max(0.0001, raioInterno(topo) - 0.0006);
    const altura = topo - fundo;

    const qtdBolhas = Math.floor(12 + 24 * nivel);

    for (let i = 0; i < qtdBolhas; i++) {
      const t = 0.06 + 0.88 * rnd(420 + i * 13);
      const y = fundo + altura * t;

      const a = (i % 5) * 2.39996 + 0.27 * sin(i * 4.2);
      const r = raioInterno(y) * (
        0.21 + 0.60 * rnd(426 + (i % 5) * 17)
      );

      const rb = Math.min(
        altura * 0.035,
        0.00032 + 0.00049 * rnd(903 + i * 19),
      );

      lote.add(
        new THREE.OctahedronGeometry(rb),
        '#fff9d6',
        [r * sin(a), y, r * cos(a)],
        zero,
        0.82,
      );
    }

    const liquido: Perfil[] = [
      [0, fundo, '#b9610c', 0.62],
    ];

    for (const p of [...interno].reverse()) {
      if (p[1] <= fundo || p[1] >= topo) continue;

      liquido.push([
        Math.max(0, p[0] - 0.0006),
        p[1],
        p[1] < 0.08 ? '#d78b17' : '#edb735',
        0.58,
      ]);
    }

    const menisco = Math.min(0.0010, altura * 0.12);

    liquido.push(
      [raio,        topo,                  '#f2c046', 0.65],
      [raio * 0.94, topo - menisco,        '#ffda72', 0.63],
      [raio * 0.35, topo - menisco * 1.1,  '#f4bf38', 0.57],
      [0,           topo - menisco * 1.1,  '#e8a92a', 0.61],
    );

    lote.giro(liquido, lados, zero, zero, (c, a, y) => {
      const luz = 0.91 + 0.14 * cos(a + 0.8) + 0.08 * sin(3 * a);
      c.multiplyScalar(luz + 0.12 * (y - fundo) / 0.105);
    });

    if (nivel > 0.035) {
      const faixa = Math.min(0.0023, raio * 0.2);

      lote.giro([
        [raio - faixa,       topo - 0.00075, '#ffe9a7', 0.68],
        [raio - 0.0002,     topo - 0.00035, '#fff1bf', 0.85],
        [raio - 0.0003,     topo + 0.00065, '#fff9da', 0.88],
        [raio - faixa,       topo + 0.00028, '#fff0bb', 0.81],
        [raio - faixa * 1.4, topo - 0.00065, '#ffe3a2', 0.58],
      ], lados);

      for (let i = 0; i < 22; i++) {
        const a = TAU * (i + 0.25 * rnd(i + 75)) / 22;
        const r = raio - faixa * (0.38 + 0.73 * rnd(i + 132));
        const b = 0.00045 + 0.00055 * rnd(i * 23 + 41);

        lote.add(
          new THREE.OctahedronGeometry(b),
          '#fff8dc',
          [r * sin(a), topo + 0.00035, r * cos(a)],
          zero,
          0.87,
        );
      }
    }
  }

  lote.giro([
    [0.0071, 0.0490, brilho, 0.28],
    [0.0110, 0.0540, gelo,   0.21],
    [0.0177, 0.0615, gelo,   0.17],
    [0.0250, 0.0745, gelo,   0.13],
    [0.0296, 0.0930, gelo,   0.11],
    [0.0316, 0.1170, gelo,   0.10],
    [0.0313, 0.1450, gelo,   0.10],
    [0.0298, 0.1720, gelo,   0.12],
    [0.0290, 0.1821, brilho, 0.24],
    [0.0289, 0.1828, brilho, 0.54],
    [0.0286, 0.1830, brilho, 0.64],
    [0.0282, 0.1828, brilho, 0.48],
    [0.0281, 0.1821, brilho, 0.23],
  ], lados, zero, zero, reflexoVidro);

  const vidro = padrao(0.105);
  vidro.transparent = true;
  vidro.depthWrite = false;
  vidro.opacity = 1;
  vidro.envMapIntensity = 1.2;

  const m = lote.objeto(vidro, 'Cristal · espumante e pé');
  m.castShadow = false;
  m.receiveShadow = false;

  const resultado = grupo(m);
  resultado.name = 'Taça da virada';
  return resultado;
}

// -----------------------------------------------------------------------------
// Balde e garrafa
// -----------------------------------------------------------------------------

function texturaGarrafa(): THREE.CanvasTexture {
  return pinta(1536, 1536, c => {
    const w = 1536;
    const h = 1536;

    const verde = c.createLinearGradient(0, 0, w, 0);
    verde.addColorStop(0, '#102d21');
    verde.addColorStop(0.22, '#153a29');
    verde.addColorStop(0.42, '#244d32');
    verde.addColorStop(0.6, '#163c26');
    verde.addColorStop(0.83, '#0c261c');
    verde.addColorStop(1, '#102d21');

    c.fillStyle = verde;
    c.fillRect(0, 0, w, h);

    const y = 680;
    const topo = y - 221;
    const base = y + 221;

    c.fillStyle = '#ede4cb';
    c.fillRect(0, topo, w, base - topo);

    for (let i = 0; i < 2900; i++) {
      c.fillStyle = i % 2
        ? 'rgba(114,91,49,0.043)'
        : 'rgba(255,255,255,0.10)';

      c.fillRect(
        rnd(6000 + i * 2) * w,
        topo + rnd(6001 + i * 2) * 442,
        1 + 3 * rnd(12000 + i),
        1.4,
      );
    }

    c.fillStyle = '#183c32';
    c.fillRect(0, topo, w, 22);
    c.fillRect(0, base - 22, w, 22);

    c.fillStyle = '#b38b43';
    for (const dy of [27, 35, 405, 413]) {
      c.fillRect(0, topo + dy, w, 3);
    }

    for (const x of [0, 768, 1536]) {
      c.save();
      c.translate(x, y);

      c.strokeStyle = '#bc984c';
      c.lineWidth = 3;

      for (let i = 0; i < 16; i++) {
        const a = i * TAU / 16;
        const r = i % 2 ? 30 : 41;

        c.beginPath();
        c.moveTo(13 * sin(a), -119 + 13 * cos(a));
        c.lineTo(r * sin(a), -119 + r * cos(a));
        c.stroke();
      }

      c.beginPath();
      c.arc(0, -119, 9, 0, TAU);
      c.fillStyle = '#b68d39';
      c.fill();

      c.textAlign = 'center';
      c.textBaseline = 'middle';

      c.fillStyle = '#14392f';
      c.font = '900 114px Poppins';
      c.fillText('VIRADA', 0, -7, 570);

      c.strokeStyle = '#a98036';
      c.lineWidth = 3;
      c.beginPath();
      c.moveTo(-211, 64);
      c.lineTo(211, 64);
      c.stroke();

      c.fillStyle = '#214235';
      c.font = '800 34px Poppins';
      c.fillText('ESPUMANTE BRUT', 0, 99);

      c.fillStyle = '#8f6b2e';
      c.font = '700 23px "JetBrains Mono"';
      c.fillText('EDIÇÃO DA MEIA-NOITE', 0, 149);

      c.restore();
    }
  });
}

export function baldeGarrafa(): THREE.Group {
  const metal = new Lote();
  const garrafa = new Lote();
  const gelo = new Lote(true);

  const prata = '#c3d0d6';
  const prataClara = '#ecf2f3';
  const prataEscura = '#7c929d';

  metal.giro([
    [0,      0.0000, prataEscura],
    [0.0780, 0.0000, prataEscura],
    [0.0840, 0.0020, prata],
    [0.0860, 0.0050, prataClara],
    [0.0860, 0.0100, prata],
    [0.0848, 0.0120, prataEscura],
    [0.0865, 0.0150, prata],
    [0.0900, 0.0350, prata],
    [0.1080, 0.1560, prata],
    [0.1100, 0.1710, prataClara],
    [0.1105, 0.1760, prataEscura],
    [0.1120, 0.1790, prata],
    [0.1170, 0.1810, prataClara],
    [0.1200, 0.1840, prataClara],
    [0.1190, 0.1870, prata],
    [0.1160, 0.1890, prataClara],
    [0.1125, 0.1880, prataClara],
    [0.1080, 0.1840, prataEscura],
    [0.1060, 0.1720, '#728995'],
    [0.0820, 0.0180, '#718994'],
    [0,      0.0180, '#526773'],
  ], 44, zero, zero, reflexoInox);

  // Alças articuladas, recolhidas contra o balde.
  for (const sinal of [-1, 1]) {
    const x = sinal * 0.111;

    const pontos: Vec[] = [
      [x,                  0.145, -0.028],
      [sinal * 0.115,      0.141, -0.032],
      [sinal * 0.116,      0.123, -0.034],
      [sinal * 0.114,      0.103, -0.022],
      [sinal * 0.112,      0.097,  0.000],
      [sinal * 0.114,      0.103,  0.022],
      [sinal * 0.116,      0.123,  0.034],
      [sinal * 0.115,      0.141,  0.032],
      [x,                  0.145,  0.028],
    ];

    metal.add(tubo(pontos, 0.00275, 20, 6), '#e2e8e8');

    for (const z of [-0.028, 0.028]) {
      metal.add(
        elipsoide(0.006, 0.009, 0.009, 8, 4),
        '#a6b7bf',
        [sinal * 0.1055, 0.145, z],
      );

      metal.add(
        elipsoide(0.0035, 0.005, 0.005, 8, 4),
        '#ebebe3',
        [sinal * 0.111, 0.145, z],
      );
    }
  }

  const inclinacao = 0.235;
  const rot: Vec = [0, 0, -inclinacao];
  const origem: Vec = [
    -0.026,
    0.42 - 0.320 * cos(inclinacao) - 0.014 * sin(inclinacao),
    -0.010,
  ];

  const perfilGarrafa: Perfil[] = [
    [0,      0.008, '#9aa99b'],
    [0.030,  0.001, '#b4c3b8'],
    [0.039,  0.000, '#bccabc'],
    [0.043,  0.006, '#e0e6d5'],
    [0.0435, 0.015, '#ffffff'],
    [0.0435, 0.108, '#ffffff'],
    [0.0435, 0.198, '#ffffff'],
    [0.0420, 0.210, '#ffffff'],
    [0.0385, 0.220, '#e3eddf'],
    [0.0310, 0.230, '#ffffff'],
    [0.0230, 0.240, '#ffffff'],
    [0.0172, 0.250, '#ddeddd'],
    [0.0155, 0.265, '#ffffff'],
    [0.0150, 0.295, '#ffffff'],
    [0,      0.295, '#ffffff'],
  ];

  const vidroGarrafa = revolucao(
    perfilGarrafa,
    40,
    (c, a) => {
      const k =
        pow(Math.max(0, cos(a + 1.03)), 36) +
        0.5 * pow(Math.max(0, cos(a - 0.93)), 32);

      c.multiplyScalar(0.96 + 0.37 * k);
    },
  );

  const uvGarrafa = vidroGarrafa.getAttribute('uv');
  const posGarrafa = vidroGarrafa.getAttribute('position');

  for (let i = 0; i < uvGarrafa.count; i++) {
    uvGarrafa.setY(i, limitar(posGarrafa.getY(i) / 0.274));
  }

  garrafa.add(vidroGarrafa, '#ffffff', origem, rot);

  const ouro = '#edbd5d';
  const ouroClaro = '#ffe1a0';
  const ouroEscuro = '#ad7022';

  const lacre = revolucao([
    [0.0238, 0.2395, ouroEscuro],
    [0.0239, 0.2415, ouroClaro],
    [0.0224, 0.2440, ouro],
    [0.0182, 0.2510, ouro],
    [0.0166, 0.2680, ouroClaro],
    [0.0160, 0.2850, ouro],
    [0.0160, 0.2970, ouroEscuro],
    [0.0180, 0.2990, ouroClaro],
    [0.0187, 0.3040, ouro],
    [0.0181, 0.3090, ouroClaro],
    [0.0155, 0.3130, ouro],
    [0.0153, 0.3185, ouroClaro],
    [0.0140, 0.3200, ouroClaro],
    [0,      0.3200, ouro],
  ], 36, (c, a, y) => {
    const amassado =
      0.92 +
      0.11 * sin(17 * a + 46 * y) +
      0.06 * sin(9 * a - 140 * y);

    c.multiplyScalar(amassado);
    reflexoInox(c, a, y);
  });

  const lp = lacre.getAttribute('position');

  for (let i = 0; i < lp.count; i++) {
    const y = lp.getY(i);
    if (y >= 0.316 || y <= 0.243) continue;

    const a = Math.atan2(lp.getX(i), lp.getZ(i));
    const k = 1 + 0.019 * sin(a * 17 + y * 51);

    lp.setX(i, lp.getX(i) * k);
    lp.setZ(i, lp.getZ(i) * k);
  }

  lacre.computeVertexNormals();
  metal.add(lacre, '#ffffff', origem, rot);

  // O volume inferior evita vazios entre os cubos.
  gelo.giro([
    [0,      0.145, '#78a8b7', 0.66],
    [0.098,  0.150, '#8fb8c8', 0.65],
    [0.104,  0.172, '#abd5e0', 0.70],
    [0.103,  0.178, '#cce9ed', 0.69],
    [0,      0.177, '#9bc9d6', 0.64],
  ], 24);

  for (let i = 0; i < 21; i++) {
    const externo = i < 14;
    const j = externo ? i : i - 14;
    const total = externo ? 14 : 7;

    const a = TAU * (j + (externo ? 0 : 0.39)) / total;
    const r = externo
      ? 0.087 + 0.002 * rnd(173 + i)
      : 0.059 + 0.003 * rnd(273 + i);

    const x = r * sin(a);
    const z = r * cos(a);

    const dx = 0.024 + 0.007 * rnd(300 + i * 7);
    const dy = 0.023 + 0.009 * rnd(301 + i * 7);
    const dz = 0.022 + 0.008 * rnd(302 + i * 7);

    const cubo = new RoundedBoxGeometry(dx, dy, dz, 1, 0.0037);

    colorir(cubo, (px, py, pz) => {
      const k = limitar(
        0.5 + py / dy + 0.13 * px / dx + 0.1 * pz / dz,
      );
      return misturar('#88b6ca', '#f0fcff', k);
    });

    gelo.add(
      cubo,
      '#ffffff',
      [x, 0.179 + 0.012 * rnd(304 + i * 7), z],
      [
        0.55 * (rnd(305 + i * 7) - 0.5),
        a + rnd(306 + i * 7) * 0.65,
        0.54 * (rnd(307 + i * 7) - 0.5),
      ],
      0.75 + 0.16 * rnd(803 + i),
    );
  }

  const inox = padrao(0.235, 0.76);
  inox.envMapIntensity = 1.15;

  const verde = padrao(0.225, 0.09);
  verde.map = texturaGarrafa();

  const cristal = padrao(0.17, 0.04);
  cristal.transparent = true;
  cristal.depthWrite = false;
  cristal.envMapIntensity = 1.05;

  const mGelo = gelo.objeto(cristal, 'Gelo lapidado');
  mGelo.castShadow = false;

  const resultado = grupo(
    metal.objeto(inox, 'Inox, alças e lacre dourado'),
    garrafa.objeto(verde, 'Espumante VIRADA'),
    mGelo,
  );

  resultado.name = 'Balde da virada';
  return resultado;
}

// -----------------------------------------------------------------------------
// Mesa e tecido
// -----------------------------------------------------------------------------

function texturaLinho(): THREE.CanvasTexture {
  const textura = pinta(256, 256, c => {
    c.fillStyle = '#faf9f5';
    c.fillRect(0, 0, 256, 256);

    for (let i = 0; i < 128; i++) {
      const a = 0.018 + rnd(21000 + i) * 0.034;
      c.fillStyle = `rgba(127,118,100,${a})`;
      c.fillRect(i * 2, 0, 1, 256);

      c.fillStyle = `rgba(150,142,124,${a})`;
      c.fillRect(0, i * 2, 256, 1);
    }

    for (let i = 0; i < 1050; i++) {
      const x = Math.floor(rnd(23000 + i * 2) * 128) * 2;
      const y = Math.floor(rnd(23001 + i * 2) * 128) * 2;

      c.fillStyle = i % 2
        ? 'rgba(255,255,255,0.50)'
        : 'rgba(153,142,121,0.07)';

      c.fillRect(x, y, 1, 2);
    }
  }, true);

  textura.anisotropy = 2;
  return textura;
}

function fazerToalha(tecido: Lote): void {
  const lados = 144;

  // Os anéis finais formam a bainha e duas linhas de bordado.
  const linhas: [number, number, number, string][] = [
    [0.000, 0.7800, 0.00, '#fffdf9'],
    [0.240, 0.7800, 0.00, '#fffdf9'],
    [0.495, 0.7800, 0.00, '#fffdf9'],
    [0.535, 0.7800, 0.00, '#fffdf9'],
    [0.546, 0.7780, 0.02, '#fdfbf7'],
    [0.550, 0.7700, 0.06, '#f7f6f2'],
    [0.548, 0.7470, 0.15, '#f8f7f4'],
    [0.544, 0.6750, 0.38, '#fbfaf6'],
    [0.543, 0.5650, 0.69, '#faf9f5'],
    [0.541, 0.4470, 0.91, '#f8f7f3'],
    [0.540, 0.3670, 1.00, '#faf9f4'],
    [0.540, 0.3550, 1.00, '#f9f7ee'],
    [0.540, 0.3525, 1.00, '#d6c49d'],
    [0.540, 0.3500, 1.00, '#f7f3e8'],
    [0.540, 0.3390, 1.00, '#f7f5ec'],
    [0.540, 0.3355, 1.00, '#d8c8a6'],
    [0.540, 0.3325, 1.00, '#f6f3e9'],
    [0.541, 0.3230, 1.00, '#f5f2e9'],
    [0.538, 0.3200, 1.00, '#e8e4d9'],
  ];

  const g = grade(
    lados,
    linhas.length - 1,
    (u, _v, _i, j) => {
      const a = TAU * u;
      const [r, y, queda] = linhas[j];

      const fase =
        17 * a +
        0.52 * sin(5 * a + 0.4) +
        0.16 * sin(3 * a) * queda;

      const dobra =
        0.014 * sin(fase) +
        0.0055 * sin(2 * fase + 0.8) +
        0.004 * cos(9 * a - 0.3);

      const raio = r + queda * dobra;

      const ondulado =
        pow(queda, 3) *
        (0.004 * (1 + sin(7 * a)) +
          0.0025 * (1 + cos(fase)));

      return [raio * sin(a), y + ondulado, raio * cos(a)];
    },
    true,
    true,
  );

  const cores: number[] = [];
  const uv = g.getAttribute('uv');

  for (let j = 0; j < linhas.length; j++) {
    const [r, y, queda, tinta] = linhas[j];

    for (let i = 0; i <= lados; i++) {
      const a = TAU * i / lados;
      const fase = 17 * a + 0.52 * sin(5 * a + 0.4);

      const c = new THREE.Color(tinta);
      c.multiplyScalar(
        1 - queda * (0.047 + 0.054 * cos(fase - 0.55)),
      );

      cores.push(c.r, c.g, c.b);

      const dist = r + (0.78 - y);
      const k = j * (lados + 1) + i;
      uv.setXY(k, dist * sin(a) * 5, dist * cos(a) * 5);
    }
  }

  g.setAttribute('color', new THREE.Float32BufferAttribute(cores, 3));

  const n = g.getAttribute('normal');
  for (let i = 0; i <= lados; i++) {
    n.setXYZ(i, 0, 1, 0);
  }

  tecido.add(g);
}

function fazerPe(metal: Lote): void {
  metal.giro([
    [0,      0.000, '#56646b'],
    [0.217,  0.000, '#56646b'],
    [0.226,  0.004, '#788891'],
    [0.230,  0.010, '#bcc7ce'],
    [0.229,  0.015, '#d2dadd'],
    [0.222,  0.020, '#8798a0'],
    [0.193,  0.024, '#a7b5bb'],
    [0.112,  0.035, '#c5cfd3'],
    [0.075,  0.052, '#9baab2'],
    [0.056,  0.079, '#b7c3ca'],
    [0.048,  0.115, '#c8d1d6'],
    [0.046,  0.595, '#b9c5cb'],
    [0.051,  0.646, '#a8b8be'],
    [0.076,  0.685, '#c8d2d5'],
    [0.158,  0.719, '#9aaab4'],
    [0.220,  0.735, '#8899a3'],
    [0.220,  0.752, '#8d9ca5'],
    [0,      0.752, '#657781'],
  ], 36, zero, zero, reflexoInox);

  metal.giro([
    [0,      0.750, '#59676b'],
    [0.532,  0.750, '#75838a'],
    [0.544,  0.754, '#a1b0b5'],
    [0.545,  0.767, '#9eacb0'],
    [0.539,  0.774, '#b9c5c8'],
    [0,      0.774, '#828e92'],
  ], 36, zero, zero, reflexoInox);
}

// -----------------------------------------------------------------------------
// Louça e lentilhas
// -----------------------------------------------------------------------------

function fazerPrato(
  louca: Lote,
  comida: Lote,
  x: number,
  z: number,
  semente: number,
): void {
  const centro: Vec = [x, 0.780, z];

  louca.giro([
    [0,      0.0020, '#d8dedc'],
    [0.053,  0.0020, '#e1e4df'],
    [0.057,  0.0000, '#c5cecc'],
    [0.062,  0.0000, '#d1d7d3'],
    [0.065,  0.0040, '#eaece7'],
    [0.078,  0.0070, '#e3e9e6'],
    [0.099,  0.0160, '#ecede6'],
    [0.107,  0.0200, '#fffef5'],
    [0.109,  0.0220, '#d8b16b'],
    [0.1085, 0.0240, '#f2d397'],
    [0.105,  0.0250, '#fffdf4'],
    [0.099,  0.0240, '#f7f5ec'],
    [0.096,  0.0230, '#d0b47b'],
    [0.093,  0.0220, '#f9f8f0'],
    [0.081,  0.0175, '#f7f6ef'],
    [0.075,  0.0130, '#edf0ea'],
    [0.065,  0.0100, '#f5f5ef'],
    [0,      0.0090, '#f6f4e9'],
  ], 32, centro);

  comida.giro([
    [0,      0.0100, '#513119'],
    [0.064,  0.0100, '#6d4422'],
    [0.074,  0.0140, '#885426'],
    [0.073,  0.0165, '#a36a30'],
    [0.057,  0.0190, '#995e29'],
    [0.028,  0.0220, '#8c5524'],
    [0,      0.0230, '#a66c2d'],
  ], 24, centro);

  const quantidade = 111;

  for (let i = 0; i < quantidade; i++) {
    const id = semente + i * 11;
    const t = sqrt((i + 0.5) / quantidade);
    const a = i * 2.399963 + semente * 0.01 + 0.09 * rnd(id);
    const r = 0.069 * t;

    const px = x + r * sin(a);
    const pz = z + r * cos(a);
    const py = 0.780 + 0.0173 + 0.0065 * (1 - t * t)
      + 0.0018 * rnd(id + 1);

    const tamanho = 0.0048 + 0.00165 * rnd(id + 2);
    const tinta = misturar(
      '#70421e',
      '#c58c43',
      0.12 + 0.85 * rnd(id + 3),
    );

    if (i % 9 === 0) {
      tinta.lerp(new THREE.Color('#938044'), 0.47);
    }

    comida.add(
      grao(tamanho, tamanho * 0.49, tamanho * 0.91),
      tinta,
      [px, py, pz],
      [
        0.26 * (rnd(id + 4) - 0.5),
        a,
        0.38 * (rnd(id + 5) - 0.5),
      ],
    );
  }

  for (let i = 0; i < 14; i++) {
    const id = semente + 1800 + i * 5;
    const a = i * 2.39996 + rnd(id);
    const r = 0.058 * sqrt(rnd(id + 1));
    const y = 0.809 - 0.0065 * pow(r / 0.069, 2);

    if (i % 4 === 0) {
      comida.add(
        new THREE.BoxGeometry(0.0067, 0.0037, 0.0054),
        '#d47a32',
        [x + r * sin(a), y, z + r * cos(a)],
        [0.18, a, 0.2],
      );
    } else {
      comida.add(
        new THREE.OctahedronGeometry(1).scale(0.003, 0.0013, 0.0065),
        i % 2 ? '#52733a' : '#718b43',
        [x + r * sin(a), y, z + r * cos(a)],
        [0.2, a + 0.8, 0.15],
      );
    }
  }
}

// -----------------------------------------------------------------------------
// Frutas
// -----------------------------------------------------------------------------

function fazerUvas(comida: Lote): void {
  const cx = -0.347;
  const cz = 0.198;

  let indice = 0;

  function uva(x: number, y: number, z: number): void {
    const id = 31000 + indice * 9;
    const r = 0.0154 + 0.0021 * rnd(id);

    const tinta = misturar(
      '#392344',
      '#76466d',
      0.12 + 0.80 * rnd(id + 1),
    );

    const g = elipsoide(r, r * 1.065, r * 0.98, 8, 5);

    colorir(g, (px, py, pz) => {
      const c = tinta.clone();
      const k = limitar(
        0.42 + 0.4 * py / r - 0.23 * px / r + 0.12 * pz / r,
      );

      c.lerp(new THREE.Color('#a58aa6'), 0.18 * k);
      c.multiplyScalar(0.81 + 0.26 * k);
      return c;
    });

    comida.add(
      g,
      '#ffffff',
      [
        cx + x + 0.003 * (rnd(id + 2) - 0.5),
        0.780 + y,
        cz + z + 0.003 * (rnd(id + 3) - 0.5),
      ],
      [0.16 * rnd(id + 4), rnd(id + 5) * TAU, 0.1],
    );

    indice++;
  }

  for (let linha = 0; linha < 5; linha++) {
    const n = [4, 4, 3, 2, 1][linha];

    for (let j = 0; j < n; j++) {
      uva(
        (j - (n - 1) * 0.5) * 0.030 + linha * 0.005,
        0.0176,
        -0.058 + linha * 0.029,
      );
    }
  }

  for (let linha = 0; linha < 4; linha++) {
    const n = [3, 3, 2, 1][linha];

    for (let j = 0; j < n; j++) {
      uva(
        (j - (n - 1) * 0.5) * 0.030 + 0.005,
        0.0435,
        -0.043 + linha * 0.030,
      );
    }
  }

  uva(-0.013, 0.067, -0.025);
  uva(0.017, 0.067, -0.028);
  uva(0.003, 0.066, 0.001);

  comida.add(
    tubo([
      [cx + 0.004, 0.831, cz + 0.018],
      [cx - 0.003, 0.848, cz - 0.022],
      [cx - 0.012, 0.856, cz - 0.060],
      [cx - 0.033, 0.863, cz - 0.079],
      [cx - 0.046, 0.860, cz - 0.082],
    ], 0.0026, 10),
    '#7d6330',
  );

  const folha = grade(8, 6, (u, v) => {
    const s = u * 2 - 1;
    const largura =
      0.033 * pow(Math.max(0, sin(Math.PI * v)), 0.68) *
      (0.82 + 0.18 * cos(v * 6 * Math.PI));

    return [
      cx - 0.012 - 0.059 * v + s * largura * 0.31,
      0.856 - 0.016 * v - 0.008 * abs(s) + 0.004 * sin(v * Math.PI),
      cz - 0.052 + 0.033 * v + s * largura,
    ];
  }, true);

  colorir(folha, (_x, _y, _z, i) => {
    const t = abs((i % 9) / 4 - 1);
    return misturar('#849649', '#415f31', t);
  });

  comida.add(folha);

  comida.add(
    tubo([
      [cx - 0.012, 0.857, cz - 0.052],
      [cx - 0.041, 0.853, cz - 0.035],
      [cx - 0.071, 0.841, cz - 0.019],
    ], 0.00095, 6, 4),
    '#9aa65b',
  );
}

function fazerRoma(comida: Lote): void {
  const local = new Lote();

  local.giro([
    [0,      0.000, '#7c1826'],
    [0.012,  0.000, '#8c1e2a'],
    [0.023,  0.003, '#a72534'],
    [0.036,  0.011, '#b62c39'],
    [0.046,  0.023, '#c13943'],
    [0.052,  0.036, '#bc303b'],
    [0.054,  0.047, '#d05b50'],
    [0.0535, 0.050, '#e59a79'],
    [0.050,  0.051, '#f3d6aa'],
    [0.046,  0.050, '#f5ddb6'],
    [0.043,  0.046, '#c65b4b'],
    [0.039,  0.044, '#9c2533'],
    [0.013,  0.043, '#8d1e2a'],
    [0.008,  0.049, '#f1d6a9'],
    [0,      0.050, '#f6dfbc'],
  ], 32, zero, zero, (c, a, y) => {
    c.multiplyScalar(
      0.97 + 0.07 * cos(5 * a + 0.15) +
      0.025 * sin(11 * a + 130 * y),
    );
  });

  for (let setor = 0; setor < 6; setor++) {
    const angulo = TAU * setor / 6 + 0.12;

    const parede = grade(2, 4, (u, v) => {
      const r = 0.006 + 0.040 * v;
      const a = angulo + (u - 0.5) * (0.15 - 0.07 * v)
        + 0.04 * sin(v * Math.PI);

      return [
        r * sin(a),
        0.0488 + 0.0025 * (1 - abs(2 * u - 1))
          + 0.001 * sin(v * 5),
        r * cos(a),
      ];
    }, true);

    local.add(parede, '#efd3a7');

    for (let anel = 0; anel < 4; anel++) {
      const n = anel + 1;

      for (let j = 0; j < n; j++) {
        const id = 37000 + setor * 113 + anel * 13 + j * 3;
        const a =
          angulo + TAU / 6 * (j + 0.5) / n +
          0.027 * (rnd(id) - 0.5);

        const r = 0.012 + anel * 0.0095
          + 0.0015 * (rnd(id + 1) - 0.5);

        const tinta = misturar(
          '#96132b',
          '#eb3544',
          0.13 + 0.82 * rnd(id + 2),
        );

        const g = grao(0.0049, 0.0055, 0.0056);

        colorir(g, (x, y, z) => {
          const k = limitar(0.50 + y * 75 - x * 32 + z * 17);
          const c = tinta.clone();
          c.multiplyScalar(0.72 + 0.43 * k);
          c.lerp(new THREE.Color('#ff9990'), 0.13 * pow(k, 3));
          return c;
        });

        local.add(
          g,
          '#ffffff',
          [
            r * sin(a),
            0.048 + 0.0017 * rnd(id + 9),
            r * cos(a),
          ],
          [0.15, a, 0.12 * sin(id)],
        );
      }
    }
  }

  comida.add(
    local.fechar(),
    '#ffffff',
    [0.346, 0.784, 0.195],
    [0.20, -0.15, -0.07],
  );

  for (let i = 0; i < 4; i++) {
    comida.add(
      grao(0.0048, 0.0041, 0.0055),
      i % 2 ? '#c3283d' : '#a81531',
      [
        0.298 + i * 0.015,
        0.7843,
        0.262 + 0.008 * sin(i * 2.3),
      ],
      [0.2, i * 1.7, 0.12],
    );
  }
}

// -----------------------------------------------------------------------------
// Guardanapos e velas
// -----------------------------------------------------------------------------

function fazerGuardanapo(
  tecido: Lote,
  metal: Lote,
  sinal: number,
): void {
  const cx = sinal * 0.394;
  const cz = -0.002;
  const angulo = sinal * 0.085;

  function transformar(x: number, y: number, z: number): Vec {
    return [
      cx + x * cos(angulo) + z * sin(angulo),
      0.780 + y,
      cz - x * sin(angulo) + z * cos(angulo),
    ];
  }

  for (let i = 0; i < 3; i++) {
    const g = new RoundedBoxGeometry(
      0.158 - i * 0.003,
      0.0065,
      0.074 - i * 0.003,
      1,
      0.0028,
    );

    const uv = g.getAttribute('uv');
    const p = g.getAttribute('position');

    for (let j = 0; j < p.count; j++) {
      uv.setXY(j, p.getX(j) * 5, p.getZ(j) * 5);
    }

    tecido.add(
      g,
      ['#e4e0d5', '#f5f1e6', '#fffaf0'][i],
      transformar(i * 0.001, 0.0034 + i * 0.0062, i * 0.0015),
      [0, angulo, 0],
    );
  }

  const aba = grade(8, 4, (u, v) => {
    const x = -0.073 + 0.146 * u;
    const z = -0.031 + v * (0.021 + 0.030 * u);
    const y = 0.0202 + 0.002 * sin(Math.PI * v)
      + 0.0007 * cos(3 * Math.PI * u);

    return transformar(x, y, z);
  }, true);

  tecido.add(aba, '#fff9ed');

  const fita = grade(16, 4, (u, _v, _i, j) => {
    const a = TAU * u;
    const x = [-0.012, -0.010, 0, 0.010, 0.012][j];
    const y = 0.0125 + 0.013 * cos(a);
    const z = 0.0405 * sin(a);

    return transformar(x, y + 0.001, z);
  }, false, true);

  colorir(fita, (_x, _y, _z, i) => {
    const j = Math.floor(i / 17);
    return new THREE.Color(
      j === 0 || j === 4 ? '#ffe1a1' : '#c79c58',
    );
  });

  metal.add(fita);

  metal.add(
    elipsoide(0.008, 0.0033, 0.009, 8, 4),
    '#e4bc76',
    transformar(0, 0.0275, 0),
    [0, angulo, 0],
  );
}

function fazerVela(
  metal: Lote,
  louca: Lote,
  fogo: Lote,
  x: number,
  z: number,
  altura: number,
  id: number,
): void {
  const pos: Vec = [x, 0.780, z];

  metal.giro([
    [0,      0.000, '#866235'],
    [0.027,  0.000, '#97703a'],
    [0.032,  0.002, '#c59752'],
    [0.033,  0.005, '#e4b870'],
    [0.032,  0.008, '#f2cf8b'],
    [0.029,  0.008, '#c09457'],
    [0.026,  0.005, '#a77b43'],
    [0,      0.005, '#a47b48'],
  ], 20, pos, zero, reflexoInox);

  const cera = revolucao([
    [0,      0.005,          '#d5be91'],
    [0.022,  0.005,          '#ead7ad'],
    [0.024,  0.007,          '#f5e6c3'],
    [0.024,  altura - 0.012, '#fff0c9'],
    [0.0237, altura - 0.003, '#ffdda1'],
    [0.022,  altura,         '#ffdfab'],
    [0.016,  altura - 0.001, '#ffd18a'],
    [0.010,  altura - 0.004, '#efad57'],
    [0,      altura - 0.005, '#e6a44a'],
  ], 20);

  const p = cera.getAttribute('position');

  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i);

    if (y >= altura - 0.0041) {
      const a = Math.atan2(p.getX(i), p.getZ(i));
      const raio = Math.hypot(p.getX(i), p.getZ(i));
      const irregular = 0.0011 * sin(3 * a + id)
        + 0.0007 * cos(5 * a - id);

      p.setY(i, y + irregular * raio / 0.024);
    }
  }

  cera.computeVertexNormals();
  louca.add(cera, '#ffffff', pos);

  louca.add(
    new THREE.CylinderGeometry(0.00085, 0.0011, 0.010, 5),
    '#382920',
    [x, 0.780 + altura - 0.0005, z],
    [0, 0, -0.11],
  );

  const chama = revolucao([
    [0,      0.000, '#e96920'],
    [0.0038, 0.002, '#ff952a'],
    [0.0052, 0.007, '#ffbe3f'],
    [0.0040, 0.013, '#ffe586'],
    [0.0022, 0.019, '#fff3b3'],
    [0.0009, 0.024, '#ffcd54'],
    [0,      0.028, '#ff8a21'],
  ], 9);

  const fp = chama.getAttribute('position');
  const fc = chama.getAttribute('color');

  for (let i = 0; i < fp.count; i++) {
    const t = fp.getY(i) / 0.028;
    fp.setX(i, fp.getX(i) + t * t * (0.003 + id * 0.00065));
    fp.setZ(i, fp.getZ(i) + 0.0014 * sin(t * 4 + id));

    const k = 1.65 + 1.2 * sin(t * Math.PI);
    fc.setXYZW(
      i,
      fc.getX(i) * k,
      fc.getY(i) * k,
      fc.getZ(i) * k,
      1,
    );
  }

  chama.computeVertexNormals();

  fogo.add(
    chama,
    '#ffffff',
    [x + 0.0005, 0.780 + altura + 0.001, z],
  );
}

export function mesaFesta(): THREE.Group {
  const tecido = new Lote();
  const metal = new Lote();
  const louca = new Lote();
  const comida = new Lote();
  const fogo = new Lote();

  fazerToalha(tecido);
  fazerPe(metal);

  for (let i = 0; i < 3; i++) {
    const a = TAU * i / 3;
    const r = 0.394;

    fazerPrato(
      louca,
      comida,
      r * sin(a),
      r * cos(a),
      40000 + i * 3000,
    );
  }

  fazerUvas(comida);
  fazerRoma(comida);

  fazerGuardanapo(tecido, metal, -1);
  fazerGuardanapo(tecido, metal, 1);

  fazerVela(metal, louca, fogo, -0.164, 0.289, 0.054, 0);
  fazerVela(metal, louca, fogo,  0.166, 0.290, 0.066, 1);
  fazerVela(metal, louca, fogo,  0.000, -0.377, 0.060, 2);

  const linho = padrao(0.91);
  linho.map = texturaLinho();
  linho.color.multiplyScalar(0.36);

  const inox = padrao(0.285, 0.73);
  inox.envMapIntensity = 1.05;

  const porcelana = padrao(0.31, 0.025);
  const alimento = padrao(0.375, 0.015);

  const luzChama = new THREE.MeshBasicMaterial({
    vertexColors: true,
    side: THREE.FrontSide,
    toneMapped: false,
  });

  const chamas = fogo.objeto(luzChama, 'Três chamas');
  chamas.castShadow = false;
  chamas.receiveShadow = false;

  const resultado = grupo(
    tecido.objeto(linho, 'Toalha de linho e guardanapos'),
    metal.objeto(inox, 'Pedestal, argolas e castiçais'),
    louca.objeto(porcelana, 'Porcelana e velas de cera'),
    comida.objeto(alimento, 'Lentilhas, uvas e romã'),
    chamas,
  );

  resultado.name = 'Mesa da virada';
  return resultado;
}

// -----------------------------------------------------------------------------
// Impressão dos papéis
// -----------------------------------------------------------------------------

function textoAjustado(
  c: CanvasRenderingContext2D,
  texto: string,
  x: number,
  y: number,
  largura: number,
  tamanho: number,
  peso = 900,
  fonte = 'Poppins',
): void {
  c.save();
  c.font = `${peso} ${tamanho}px "${fonte}"`;
  c.textAlign = 'center';
  c.textBaseline = 'middle';

  const medido = c.measureText(texto).width;
  const fator = Math.min(1, largura / Math.max(1, medido));

  c.translate(x, y);
  c.scale(fator, 1);
  c.fillText(texto, 0, 0);
  c.restore();
}

function retanguloCurvo(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  r: number,
): void {
  c.beginPath();
  c.moveTo(x + r, y);
  c.lineTo(x + w - r, y);
  c.quadraticCurveTo(x + w, y, x + w, y + r);
  c.lineTo(x + w, y + h - r);
  c.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  c.lineTo(x + r, y + h);
  c.quadraticCurveTo(x, y + h, x, y + h - r);
  c.lineTo(x, y + r);
  c.quadraticCurveTo(x, y, x + r, y);
  c.closePath();
}

function papelBase(
  c: CanvasRenderingContext2D,
  w: number,
  h: number,
  cor: string,
): void {
  c.fillStyle = cor;
  c.fillRect(0, 0, w, h + 64);

  for (let i = 0; i < 6800; i++) {
    const x = rnd(50000 + i * 3) * w;
    const y = rnd(50001 + i * 3) * h;

    c.fillStyle = i % 3
      ? 'rgba(125,103,71,0.036)'
      : 'rgba(255,255,255,0.19)';

    c.fillRect(x, y, 0.7 + rnd(50002 + i * 3) * 3.4, 1);
  }
}

function texturaBilhete(): THREE.CanvasTexture {
  const w = 1260;
  const h = 1800;

  const textura = pinta(w, h + 64, c => {
    const tinta = '#103e3d';
    const verde = '#176457';
    const dourado = '#c39b50';
    const vermelho = '#c92d36';
    const papel = '#faf4e3';

    papelBase(c, w, h, papel);

    c.fillStyle = tinta;
    retanguloCurvo(c, 36, 38, 1188, 343, 28);
    c.fill();

    c.strokeStyle = dourado;
    c.lineWidth = 4;
    retanguloCurvo(c, 49, 51, 1162, 317, 19);
    c.stroke();

    c.save();
    c.beginPath();
    c.rect(55, 56, 1150, 305);
    c.clip();

    for (const lado of [-1, 1]) {
      const x = lado < 0 ? 70 : 1190;
      const y = 85;

      for (let i = 0; i < 24; i++) {
        const a = i * TAU / 24;
        const r = i % 2 ? 100 : 151;

        c.beginPath();
        c.moveTo(x + 29 * sin(a), y + 29 * cos(a));
        c.lineTo(x + r * sin(a), y + r * cos(a));
        c.strokeStyle = 'rgba(229,199,129,0.32)';
        c.lineWidth = i % 2 ? 2 : 4;
        c.stroke();
      }
    }

    c.restore();

    c.fillStyle = '#edcc8d';
    textoAjustado(c, 'BOLÃO DA', 630, 142, 920, 115);

    c.fillStyle = '#fffaf0';
    textoAjustado(c, 'VIRADA', 630, 276, 1040, 183);

    c.fillStyle = verde;
    textoAjustado(c, '3 COTAS DE R$ 50', 630, 464, 1120, 94);

    c.strokeStyle = '#b4a57b';
    c.lineWidth = 3;
    c.beginPath();
    c.moveTo(69, 532);
    c.lineTo(1191, 532);
    c.stroke();

    c.fillStyle = tinta;
    textoAjustado(
      c,
      'DEZENAS DO BOLÃO',
      630,
      584,
      1030,
      46,
      800,
    );

    const escolhidas = new Set([7, 13, 24, 35, 42, 58]);
    const dx = 110;
    const dy = 110;
    const x0 = 135;
    const y0 = 672;

    for (let i = 0; i < 60; i++) {
      const numero = i + 1;
      const x = x0 + (i % 10) * dx;
      const y = y0 + Math.floor(i / 10) * dy;
      const marcada = escolhidas.has(numero);

      c.beginPath();
      c.arc(x, y, 46, 0, TAU);

      if (marcada) {
        c.fillStyle = vermelho;
        c.fill();

        c.strokeStyle = '#8f2028';
        c.lineWidth = 2;
        c.stroke();
      } else {
        c.fillStyle = '#f4efdd';
        c.fill();

        c.strokeStyle = '#a5b1a1';
        c.lineWidth = 2.5;
        c.stroke();
      }

      c.fillStyle = marcada ? '#fffdf5' : tinta;
      textoAjustado(
        c,
        String(numero).padStart(2, '0'),
        x,
        y + 2,
        79,
        59,
        700,
        'JetBrains Mono',
      );

      if (marcada) {
        c.strokeStyle = vermelho;
        c.lineWidth = 3;
        c.beginPath();
        c.ellipse(x, y, 50, 49, -0.11, 0.21, TAU + 0.04);
        c.stroke();
      }
    }

    c.save();
    c.translate(630, 1402);
    c.rotate(-0.075);

    c.fillStyle = 'rgba(250,244,227,0.96)';
    retanguloCurvo(c, -539, -111, 1078, 222, 21);
    c.fill();

    c.strokeStyle = vermelho;
    c.lineWidth = 13;
    retanguloCurvo(c, -539, -111, 1078, 222, 21);
    c.stroke();

    c.lineWidth = 4;
    retanguloCurvo(c, -522, -94, 1044, 188, 11);
    c.stroke();

    c.fillStyle = vermelho;
    textoAjustado(c, 'PREMIADO', 0, 5, 997, 159);

    for (let i = 0; i < 440; i++) {
      const x = rnd(72000 + i * 2) * 1060 - 530;
      const y = rnd(72001 + i * 2) * 204 - 102;

      c.fillStyle = 'rgba(250,244,227,0.53)';
      c.fillRect(x, y, 1 + 4 * rnd(i + 73000), 1.8);
    }

    c.restore();

    c.strokeStyle = '#8da196';
    c.lineWidth = 2.5;
    c.setLineDash([13, 10]);
    c.beginPath();
    c.moveTo(62, 1585);
    c.lineTo(1198, 1585);
    c.stroke();
    c.setLineDash([]);

    c.fillStyle = tinta;

    let x = 82;

    for (let i = 0; i < 145 && x < 770; i++) {
      const largura = 2 + Math.floor(rnd(73050 + i) * 6);
      const altura = i % 13 === 0 ? 93 : 80;

      c.fillRect(x, 1620, largura, altura);
      x += largura + 2 + Math.floor(rnd(74000 + i) * 4);
    }

    textoAjustado(
      c,
      '03  071324  354258  03',
      422,
      1742,
      687,
      31,
      700,
      'JetBrains Mono',
    );

    c.fillStyle = verde;
    textoAjustado(c, 'COTA', 1000, 1647, 310, 42, 800);
    textoAjustado(c, '1 / 3', 1000, 1714, 310, 79);

    const desgaste = c.createLinearGradient(0, 0, w, h);
    desgaste.addColorStop(0, 'rgba(144,110,58,0.16)');
    desgaste.addColorStop(0.065, 'rgba(144,110,58,0)');
    desgaste.addColorStop(0.92, 'rgba(144,110,58,0)');
    desgaste.addColorStop(1, 'rgba(144,110,58,0.11)');

    c.fillStyle = desgaste;
    c.fillRect(0, 0, w, h);
  });

  textura.anisotropy = 4;
  return textura;
}

function texturaProposta(
  q: Marca,
  linhas: string[], titulo?: string): THREE.CanvasTexture {
  const w = 1260;
  const h = 1620;

  const textura = pinta(w, h + 64, c => {
    papelBase(c, w, h, '#fcfaf3');

    const faixa = COR[q];
    const tinta = '#172933';

    c.fillStyle = faixa;
    c.fillRect(0, 0, w, 296);

    c.fillStyle = 'rgba(255,255,255,0.17)';
    c.fillRect(0, 0, w, 12);

    c.fillStyle = tinta;
    textoAjustado(
      c,
      titulo ?? 'PROPOSTA DA ' + NOME[q],
      w * 0.5,
      154,
      1160,
      126,
    );

    c.fillStyle = tinta;
    c.fillRect(0, 296, w, 10);

    const conteudo = linhas.slice(0, 3);
    const n = conteudo.length;

    const centros =
      n === 1 ? [874] :
      n === 2 ? [695, 1110] :
      [578, 921, 1264];

    for (let i = 0; i < n; i++) {
      const y = centros[i];

      c.fillStyle = tinta;
      textoAjustado(
        c,
        conteudo[i],
        630,
        y,
        1105,
        n === 1 ? 210 : 184,
      );

      if (i < n - 1) {
        const meio = (centros[i] + centros[i + 1]) / 2;

        c.strokeStyle = '#d2d1c7';
        c.lineWidth = 4;
        c.beginPath();
        c.moveTo(104, meio);
        c.lineTo(1156, meio);
        c.stroke();
      }
    }

    c.fillStyle = faixa;
    c.fillRect(96, 1498, 1068, 12);

    c.fillStyle = '#a2a49b';
    c.fillRect(96, 1530, 1068, 2);
  });

  textura.anisotropy = 4;
  return textura;
}

// -----------------------------------------------------------------------------
// Papel com frente, verso e espessura real
// -----------------------------------------------------------------------------

function montarPapel(
  textura: THREE.CanvasTexture,
  largura: number,
  comprimento: number,
  alturaImpressa: number,
  pendurado: boolean,
  gasto: boolean,
): THREE.Group {
  const lote = new Lote();
  const nx = 14;
  const ny = 20;
  const espessura = 0.00032;
  const fracao = alturaImpressa / (alturaImpressa + 64);

  function ponto(u: number, v: number, frente: boolean): Vec {
    const s = u * 2 - 1;
    const t = v * 2 - 1;

    const cantoLateral = pow(abs(s), 12);
    const cantoVertical = pow(abs(t), 15);
    const canto = cantoLateral * cantoVertical;

    const corte = gasto
      ? canto * (0.002 + 0.0013 * sin(2.7 * s + 1.9 * t + 1.2))
      : 0.00035 * canto;

    const irregularX = gasto
      ? 0.00037 * cantoLateral *
        (sin(37 * v + 0.3) + 0.43 * sin(77 * v))
      : 0;

    const irregularZ = gasto
      ? 0.00035 * cantoVertical *
        (sin(27 * u) + 0.51 * sin(44 * u + 0.2))
      : 0;

    const x = s * (largura * 0.5 - corte) + irregularX;
    const z = (v - 0.5) * comprimento - t * corte + irregularZ;
    const lado = frente ? espessura : 0;

    if (pendurado) {
      const ondulacao =
        0.0035 * sin(2.2 * Math.PI * u + 0.3) * sin(Math.PI * v)
        + 0.0040 * s * s * v
        + 0.0100 * v * v
        + 0.0038 * sin(4.6 * v) * v
        + 0.0020 * s * v;

      const avanco = v * comprimento - t * corte + irregularZ;
      const y = -Math.max(0, avanco);

      return [x, y, ondulacao + lado];
    }

    const curva =
      0.0010 * s * s +
      0.00065 * t * t +
      0.0005 * (1 + sin(3.3 * s + 0.9)) * (0.35 + 0.65 * v) +
      (gasto ? 0.0023 : 0.0006) * canto *
        (1 + 0.4 * sin(s * 2.3 - t));

    return [x, 0.004 + curva + lado, z];
  }

  const frente = grade(
    nx,
    ny,
    (u, v) => ponto(u, v, true),
    true,
  );

  const frenteUV = frente.getAttribute('uv');

  for (let i = 0; i < frenteUV.count; i++) {
    frenteUV.setY(i, 1 - (1 - frenteUV.getY(i)) * fracao);
  }

  lote.add(frente);

  const verso = grade(
    nx,
    ny,
    (u, v) => ponto(u, v, false),
    false,
  );

  const versoUV = verso.getAttribute('uv');

  for (let i = 0; i < versoUV.count; i++) {
    versoUV.setXY(
      i,
      0.06 + versoUV.getX(i) * 0.88,
      (0.24 + 0.5 * versoUV.getY(i)) * (1 - fracao),
    );
  }

  lote.add(verso, gasto ? '#f5f0e4' : '#fcfaf4');

  const bordas: Array<(t: number) => [number, number]> = [
    t => [t, 0],
    t => [1, t],
    t => [1 - t, 1],
    t => [0, 1 - t],
  ];

  for (let i = 0; i < bordas.length; i++) {
    const segmentos = i % 2 === 0 ? nx : ny;

    const borda = grade(segmentos, 1, (u, v) => {
      const [a, b] = bordas[i](u);
      return ponto(a, b, v < 0.5);
    });

    const uv = borda.getAttribute('uv');

    for (let j = 0; j < uv.count; j++) {
      uv.setXY(j, 0.5, (1 - fracao) * 0.5);
    }

    lote.add(borda, gasto ? '#d0ba91' : '#e1ded1');
  }

  const material = padrao(0.86);
  material.map = textura;

  const m = lote.objeto(material, 'Papel impresso');
  const resultado = grupo(m);

  return resultado;
}

export function bilhete(): THREE.Group {
  const resultado = montarPapel(
    texturaBilhete(),
    0.21,
    0.30,
    1800,
    false,
    true,
  );

  resultado.name = 'Bolão da virada · premiado';
  return resultado;
}

export function bilheteMao(): THREE.Group {
  const resultado = montarPapel(
    texturaBilhete(),
    0.21,
    0.30,
    1800,
    true,
    true,
  );

  resultado.name = 'Bolão da virada · na mão';
  return resultado;
}

export function propostaPapel(
  q: Marca,
  linhas: string[],
  titulo?: string,
): THREE.Group {
  const resultado = montarPapel(
    texturaProposta(q, linhas, titulo),
    0.21,
    0.27,
    1620,
    false,
    false,
  );

  resultado.name = 'Proposta da ' + NOME[q];
  return resultado;
}
