// cozinhaPecas.ts
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { malha, rnd } from './base';
import type { Vec } from './base';

const PI = Math.PI;
const TAU = PI * 2;
const FRENTE: Vec = [PI / 2, 0, 0];
const EIXO_X: Vec = [0, 0, PI / 2];
const ZERO: Vec = [0, 0, 0];

type Tom = {
  material: THREE.Material;
  cor: THREE.Color;
};

type Nivel = [number, number];
type Rotacao = Vec | THREE.Quaternion;

function acabamento(
  rugosidade: number,
  metal: number,
): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({
    color: 0xffffff,
    roughness: rugosidade,
    metalness: metal,
    vertexColors: true,
  });
}

function tinta(material: THREE.Material, cor = '#ffffff'): Tom {
  return { material, cor: new THREE.Color(cor) };
}

const metal = acabamento(0.32, 0.76);
const polido = acabamento(0.19, 0.88);
const fosco = acabamento(0.57, 0.19);
const borracha = acabamento(0.78, 0.04);
const alimento = acabamento(0.59, 0.015);
const papel = acabamento(0.8, 0.015);
const esmalte = acabamento(0.31, 0.25);

const vidro = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  vertexColors: true,
  roughness: 0.15,
  metalness: 0.08,
  transparent: true,
  opacity: 0.27,
  depthWrite: false,
});

const luminoso = new THREE.MeshBasicMaterial({
  color: 0xffffff,
  vertexColors: true,
  toneMapped: false,
});

const inox = tinta(metal, '#c2cccf');
const inoxClaro = tinta(metal, '#e1e6e4');
const inoxEscuro = tinta(metal, '#78858c');
const inoxAzul = tinta(metal, '#919fa7');
const cromado = tinta(polido, '#dae4e7');
const chumbo = tinta(metal, '#46525a');
const grafite = tinta(fosco, '#293139');
const preto = tinta(borracha, '#171e24');
const junta = tinta(borracha, '#303a40');
const creme = tinta(papel, '#f1e5cc');
const branco = tinta(papel, '#f6f2e7');
const papelPardo = tinta(papel, '#c99560');
const papelEscuro = tinta(papel, '#96623e');
const vermelho = tinta(esmalte, '#c63a32');
const verdeLed = tinta(luminoso, '#91f2ba');
const ambarLed = tinta(luminoso, '#ffbd61');
const vidroAzul = tinta(vidro, '#b9e3df');

function vetor(p: Vec): THREE.Vector3 {
  return new THREE.Vector3(p[0], p[1], p[2]);
}

function orientacao(r: Rotacao): THREE.Quaternion {
  if (r instanceof THREE.Quaternion) return r;
  return new THREE.Quaternion().setFromEuler(
    new THREE.Euler(r[0], r[1], r[2]),
  );
}

// Perfis de revolução e caixas arredondadas compartilham a mesma malha.
function perfil(
  niveis: Nivel[],
  lados: number,
  tampas = true,
  retangulo?: [number, number],
): THREE.BufferGeometry {
  const pos: number[] = [];
  const nor: number[] = [];
  const uv: number[] = [];

  const direcoes: [number, number, number, number][] = [];

  if (retangulo) {
    const [hx, hz] = retangulo;
    const passos = Math.max(1, lados);
    for (let q = 0; q < 4; q++) {
      const sx = q === 0 || q === 3 ? 1 : -1;
      const sz = q < 2 ? 1 : -1;
      for (let i = 0; i <= passos; i++) {
        const a = (q + i / passos) * PI / 2;
        direcoes.push([Math.cos(a), Math.sin(a), sx * hx, sz * hz]);
      }
    }
  } else {
    for (let i = 0; i < lados; i++) {
      const a = TAU * i / lados;
      direcoes.push([Math.cos(a), Math.sin(a), 0, 0]);
    }
  }

  const n = direcoes.length;

  function ponto(
    k: number,
    nivel: Nivel,
    radial: number,
    vertical: number,
  ): void {
    const [dx, dz, cx, cz] = direcoes[k % n]!;
    const x = cx + dx * nivel[1];
    const z = cz + dz * nivel[1];
    pos.push(x, nivel[0], z);
    nor.push(dx * radial, vertical, dz * radial);
    uv.push(k / n, nivel[0]);
  }

  for (let j = 0; j < niveis.length - 1; j++) {
    const a = niveis[j]!;
    const b = niveis[j + 1]!;
    const dy = b[0] - a[0];
    const dr = b[1] - a[1];
    const comprimento = Math.hypot(dy, dr);
    if (comprimento < 1e-8) continue;

    const radial = dy / comprimento;
    const vertical = -dr / comprimento;

    for (let i = 0; i < n; i++) {
      ponto(i, a, radial, vertical);
      ponto(i, b, radial, vertical);
      ponto(i + 1, b, radial, vertical);

      ponto(i, a, radial, vertical);
      ponto(i + 1, b, radial, vertical);
      ponto(i + 1, a, radial, vertical);
    }
  }

  if (tampas) {
    const baixo = niveis[0]!;
    const alto = niveis[niveis.length - 1]!;
    for (let i = 1; i < n - 1; i++) {
      ponto(0, baixo, 0, -1);
      ponto(i, baixo, 0, -1);
      ponto(i + 1, baixo, 0, -1);

      ponto(0, alto, 0, 1);
      ponto(i + 1, alto, 0, 1);
      ponto(i, alto, 0, 1);
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  return g;
}

function arredondada(
  x: number,
  y: number,
  z: number,
  raio: number,
  bisel = 0,
  passos = 1,
): THREE.BufferGeometry {
  if (raio <= 0) return new THREE.BoxGeometry(x, y, z);

  const r = Math.min(raio, x * 0.495, z * 0.495);
  const b = Math.min(bisel, r * 0.85, y * 0.45);
  const h = y / 2;
  const niveis: Nivel[] = b > 0
    ? [
        [-h, r - b],
        [-h + b, r],
        [h - b, r],
        [h, r - b],
      ]
    : [[-h, r], [h, r]];

  return perfil(niveis, passos, true, [x / 2 - r, z / 2 - r]);
}

function prisma(
  contorno: [number, number][],
  espessura: number,
): THREE.BufferGeometry {
  const s = new THREE.Shape();
  s.moveTo(contorno[0]![0], contorno[0]![1]);
  for (let i = 1; i < contorno.length; i++) {
    s.lineTo(contorno[i]![0], contorno[i]![1]);
  }
  s.closePath();

  const g = new THREE.ExtrudeGeometry(s, {
    depth: espessura,
    bevelEnabled: false,
    steps: 1,
    curveSegments: 1,
  });
  g.translate(0, 0, -espessura / 2);
  return g;
}

// Cada lote gera uma malha por material, com as cores nos vértices.
class Lote {
  private readonly partes = new Map<THREE.Material, THREE.BufferGeometry[]>();
  private matriz = new THREE.Matrix4();

  em(p: Vec, r: Rotacao, construir: () => void): void {
    const anterior = this.matriz;
    const local = new THREE.Matrix4().compose(
      vetor(p),
      orientacao(r),
      new THREE.Vector3(1, 1, 1),
    );
    this.matriz = anterior.clone().multiply(local);
    construir();
    this.matriz = anterior;
  }

  por(
    t: Tom,
    geometria: THREE.BufferGeometry,
    p: Vec = ZERO,
    r: Rotacao = ZERO,
  ): void {
    const g = geometria.index ? geometria.toNonIndexed() : geometria;
    if (g !== geometria) geometria.dispose();

    const local = new THREE.Matrix4().compose(
      vetor(p),
      orientacao(r),
      new THREE.Vector3(1, 1, 1),
    );
    g.applyMatrix4(this.matriz.clone().multiply(local));

    if (!g.getAttribute('normal')) g.computeVertexNormals();

    const quantidade = g.getAttribute('position').count;

    if (!g.getAttribute('uv')) {
      g.setAttribute(
        'uv',
        new THREE.BufferAttribute(new Float32Array(quantidade * 2), 2),
      );
    }

    const cores = new Float32Array(quantidade * 3);
    for (let i = 0; i < quantidade; i++) {
      cores[i * 3] = t.cor.r;
      cores[i * 3 + 1] = t.cor.g;
      cores[i * 3 + 2] = t.cor.b;
    }
    g.setAttribute('color', new THREE.BufferAttribute(cores, 3));

    let lista = this.partes.get(t.material);
    if (!lista) {
      lista = [];
      this.partes.set(t.material, lista);
    }
    lista.push(g);
  }

  caixa(
    t: Tom,
    p: Vec,
    x: number,
    y: number,
    z: number,
    raio = 0,
    bisel = 0,
    passos = 1,
  ): void {
    this.por(t, arredondada(x, y, z, raio, bisel, passos), p);
  }

  face(
    t: Tom,
    p: Vec,
    x: number,
    y: number,
    z: number,
    raio = 0.012,
    bisel = 0,
    passos = 1,
  ): void {
    this.por(t, arredondada(x, z, y, raio, bisel, passos), p, FRENTE);
  }

  torno(
    t: Tom,
    p: Vec,
    niveis: Nivel[],
    lados = 16,
    r: Rotacao = ZERO,
    tampas = true,
  ): void {
    this.por(t, perfil(niveis, lados, tampas), p, r);
  }

  cil(
    t: Tom,
    p: Vec,
    raio: number,
    altura: number,
    lados = 12,
    r: Rotacao = ZERO,
    inferior = raio,
  ): void {
    this.torno(t, p, [
      [-altura / 2, inferior],
      [altura / 2, raio],
    ], lados, r);
  }

  aro(
    t: Tom,
    p: Vec,
    externo: number,
    interno: number,
    altura: number,
    lados = 14,
    r: Rotacao = ZERO,
  ): void {
    const h = altura / 2;
    this.torno(t, p, [
      [-h, externo],
      [h, externo],
      [h, interno],
      [-h, interno],
      [-h, externo],
    ], lados, r, false);
  }

  haste(
    t: Tom,
    a: Vec,
    b: Vec,
    raio: number,
    lados = 6,
    tampas = false,
  ): void {
    const inicio = vetor(a);
    const fim = vetor(b);
    const d = fim.clone().sub(inicio);
    const h = d.length();
    if (h < 1e-7) return;

    const centro = inicio.add(fim).multiplyScalar(0.5);
    const q = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      d.normalize(),
    );

    this.torno(t, [centro.x, centro.y, centro.z], [
      [-h / 2, raio],
      [h / 2, raio],
    ], lados, q, tampas);
  }

  tubo(
    t: Tom,
    pontos: Vec[],
    raio: number,
    segmentos = 10,
    lados = 6,
  ): void {
    const curva = new THREE.CatmullRomCurve3(
      pontos.map(vetor),
      false,
      'centripetal',
    );
    this.por(t, new THREE.TubeGeometry(
      curva,
      segmentos,
      raio,
      lados,
      false,
    ));
  }

  malhas(): THREE.Mesh[] {
    const resultado: THREE.Mesh[] = [];

    this.partes.forEach((geometrias, material) => {
      const g = mergeGeometries(geometrias, false);
      if (!g) throw new Error('Geometrias incompatíveis na cozinha.');

      g.computeBoundingBox();
      g.computeBoundingSphere();

      const m = malha(g, material);
      if (material === vidro) {
        m.castShadow = false;
        m.receiveShadow = false;
        m.renderOrder = 2;
      }
      if (material === luminoso) m.castShadow = false;

      resultado.push(m);
      for (const parte of geometrias) parte.dispose();
    });

    return resultado;
  }

  grupo(nome: string): THREE.Group {
    const g = new THREE.Group();
    g.name = nome;
    g.add(...this.malhas());
    return g;
  }
}

function parafuso(
  l: Lote,
  p: Vec,
  raio = 0.009,
  r: Rotacao = FRENTE,
): void {
  l.cil(inoxClaro, p, raio, raio * 0.65, 6, r);
}

function botao(
  l: Lote,
  x: number,
  y: number,
  z: number,
  raio: number,
  angulo: number,
): void {
  l.cil(chumbo, [x, y, z], raio * 1.19, 0.012, 12, FRENTE);
  l.cil(grafite, [x, y, z + 0.014], raio, 0.025, 12, FRENTE);
  l.cil(inoxAzul, [x, y, z + 0.029], raio * 0.77, 0.007, 12, FRENTE);

  l.em([x, y, z + 0.035], [0, 0, angulo], () => {
    l.caixa(branco, [0, raio * 0.44, 0], 0.005, raio * 0.57, 0.004);
  });
}

function mostrador(
  l: Lote,
  x: number,
  y: number,
  z: number,
  texto: string,
  escala: number,
  tom: Tom,
): void {
  const segmentos: Record<string, string> = {
    '0': 'abcdef',
    '1': 'bc',
    '2': 'abdeg',
    '3': 'abcdg',
    '4': 'bcfg',
    '5': 'acdfg',
    '6': 'acdefg',
    '7': 'abc',
    '8': 'abcdefg',
    '9': 'abcdfg',
    '-': 'g',
  };

  const barras: [string, number, number, boolean][] = [
    ['a', 0, 1, true],
    ['b', 0.5, 0.5, false],
    ['c', 0.5, -0.5, false],
    ['d', 0, -1, true],
    ['e', -0.5, -0.5, false],
    ['f', -0.5, 0.5, false],
    ['g', 0, 0, true],
  ];

  for (let i = 0; i < texto.length; i++) {
    const codigo = segmentos[texto.charAt(i)] ?? '';
    const dx = (i - (texto.length - 1) / 2) * escala * 1.65;

    for (const [letra, px, py, horizontal] of barras) {
      if (!codigo.includes(letra)) continue;
      l.caixa(
        tom,
        [x + dx + px * escala, y + py * escala, z],
        escala * (horizontal ? 0.82 : 0.15),
        escala * (horizontal ? 0.15 : 0.82),
        0.004,
      );
    }
  }
}

function puxador(
  l: Lote,
  x: number,
  y: number,
  z: number,
  comprimento: number,
): void {
  const d = comprimento / 2;
  for (const s of [-1, 1]) {
    l.face(chumbo, [x, y + s * d, z], 0.052, 0.059, 0.025, 0.012);
    l.haste(
      cromado,
      [x, y + s * d, z],
      [x, y + s * d, z + 0.069],
      0.014,
      8,
      true,
    );
  }
  l.torno(cromado, [x, y, z + 0.069], [
    [-d - 0.012, 0.012],
    [-d, 0.019],
    [d, 0.019],
    [d + 0.012, 0.012],
  ], 10);
}

function geladeira(l: Lote): void {
  l.em([-3.62, 0, -1.525], ZERO, () => {
    l.caixa(inoxAzul, [0, 0.941, 0], 1.035, 1.682, 0.703, 0.041, 0.009, 2);
    l.caixa(grafite, [0, 0.091, 0.05], 0.974, 0.112, 0.58, 0.024);

    for (const x of [-0.406, 0.406]) {
      l.cil(chumbo, [x, 0.047, 0.225], 0.039, 0.094, 10);
    }

    l.face(chumbo, [0, 0.943, 0.354], 0.995, 1.602, 0.027, 0.03);
    l.face(inox, [0, 0.963, 0.381], 0.961, 1.389, 0.055, 0.03, 0.008, 2);
    l.face(inoxClaro, [0, 1.706, 0.371], 0.971, 0.102, 0.043, 0.013, 0.005);

    const fumaca = tinta(polido, '#263e47');
    const reflexo = tinta(metal, '#526c75');

    l.face(junta, [-0.047, 1.191, 0.413], 0.637, 0.695, 0.021, 0.038, 0.004, 2);
    l.face(inoxEscuro, [-0.047, 1.191, 0.426], 0.604, 0.662, 0.012, 0.032);
    l.face(fumaca, [-0.047, 1.191, 0.435], 0.571, 0.628, 0.012, 0.026);

    for (let i = 0; i < 3; i++) {
      const y = 0.982 + i * 0.169;
      l.caixa(inoxEscuro, [-0.047, y, 0.445], 0.527, 0.008, 0.009);
      l.caixa(chumbo, [-0.047, y - 0.012, 0.445], 0.523, 0.009, 0.008);
    }

    l.por(reflexo, prisma([
      [-0.303, 1.459],
      [-0.247, 1.479],
      [-0.036, 0.902],
      [-0.096, 0.902],
    ], 0.005), [0, 0, 0.452]);

    l.face(grafite, [0.286, 1.704, 0.4], 0.238, 0.066, 0.019, 0.009);
    mostrador(l, 0.258, 1.704, 0.414, '-03', 0.018, verdeLed);
    l.cil(verdeLed, [0.368, 1.706, 0.415], 0.008, 0.006, 8, FRENTE);

    puxador(l, 0.367, 1.01, 0.424, 0.57);

    for (const y of [0.431, 1.478]) {
      l.face(inoxEscuro, [-0.476, y, 0.415], 0.047, 0.117, 0.035, 0.008);
      l.cil(cromado, [-0.48, y, 0.435], 0.012, 0.093, 8);
    }

    l.face(inoxEscuro, [0, 0.202, 0.375], 0.963, 0.126, 0.046, 0.013);
    for (let i = 0; i < 4; i++) {
      l.caixa(grafite, [0, 0.164 + i * 0.025, 0.402], 0.812, 0.01, 0.012);
    }

    for (const x of [-0.441, 0.441]) {
      parafuso(l, [x, 0.203, 0.405]);
    }
  });
}

function forno(l: Lote): void {
  l.em([3.61, 0, -1.536], ZERO, () => {
    const vidroForno = tinta(polido, '#202d34');
    const vidroQuente = tinta(metal, '#594637');
    const brilhoQuente = tinta(metal, '#9a7653');

    l.caixa(inoxAzul, [0, 0.481, 0.018], 1.067, 0.853, 0.684, 0.026, 0.006);
    l.face(grafite, [0, 0.49, 0.366], 1.014, 0.762, 0.021, 0.019);

    for (const s of [-1, 1]) {
      l.face(inox, [s * 0.249, 0.494, 0.386], 0.485, 0.737, 0.031, 0.015, 0.005);
      l.caixa(chumbo, [s * 0.249, 0.793, 0.408], 0.323, 0.026, 0.032);
      l.caixa(cromado, [s * 0.249, 0.801, 0.425], 0.318, 0.013, 0.023);
      l.cil(chumbo, [s * 0.435, 0.05, 0.235], 0.037, 0.1, 10);
    }

    l.caixa(chumbo, [0, 0.928, 0], 1.058, 0.059, 0.694, 0.02);
    l.caixa(inox, [0, 1.365, 0], 1.093, 0.836, 0.719, 0.036, 0.009, 2);
    l.caixa(inoxClaro, [0, 1.78, 0], 1.087, 0.029, 0.709, 0.024, 0.005);

    l.face(grafite, [-0.101, 1.373, 0.368], 0.844, 0.768, 0.034, 0.028);
    l.face(inoxEscuro, [-0.101, 1.373, 0.391], 0.813, 0.733, 0.028, 0.026, 0.006);
    l.face(vidroForno, [-0.116, 1.384, 0.411], 0.723, 0.622, 0.027, 0.025);
    l.face(vidroQuente, [-0.132, 1.384, 0.429], 0.618, 0.52, 0.012, 0.021);

    for (let i = 0; i < 6; i++) {
      const y = 1.175 + i * 0.078;
      l.caixa(chumbo, [-0.131, y, 0.44], 0.583, 0.015, 0.009);
      l.caixa(brilhoQuente, [-0.131, y + 0.009, 0.446], 0.551, 0.006, 0.007);
    }

    l.por(tinta(metal, '#6a6054'), prisma([
      [-0.417, 1.618],
      [-0.372, 1.618],
      [-0.205, 1.15],
      [-0.249, 1.15],
    ], 0.005), [0, 0, 0.454]);

    for (const y of [1.127, 1.621]) {
      l.face(inoxClaro, [-0.497, y, 0.429], 0.048, 0.098, 0.041, 0.009);
      parafuso(l, [-0.496, y, 0.454], 0.007);
    }

    puxador(l, 0.258, 1.378, 0.429, 0.423);

    l.face(chumbo, [0.426, 1.374, 0.376], 0.187, 0.741, 0.028, 0.02);
    l.face(preto, [0.427, 1.615, 0.4], 0.149, 0.115, 0.024, 0.014);
    mostrador(l, 0.427, 1.627, 0.417, '185', 0.019, ambarLed);

    for (let i = 0; i < 3; i++) {
      l.cil(
        i === 1 ? verdeLed : inoxEscuro,
        [0.382 + i * 0.044, 1.581, 0.418],
        0.006,
        0.006,
        8,
        FRENTE,
      );
    }

    botao(l, 0.426, 1.451, 0.404, 0.045, -0.62);
    botao(l, 0.426, 1.304, 0.404, 0.045, 0.79);

    l.face(tinta(esmalte, '#598a72'), [0.426, 1.162, 0.408], 0.111, 0.052, 0.024, 0.012);
    l.face(vermelho, [0.426, 1.083, 0.408], 0.111, 0.043, 0.024, 0.01);

    for (let i = 0; i < 3; i++) {
      l.caixa(chumbo, [-0.106, 1.006 + i * 0.016, 0.411], 0.668, 0.007, 0.012);
    }

    l.caixa(inoxClaro, [-0.103, 0.983, 0.411], 0.863, 0.023, 0.09, 0.008);
  });
}

function extintor(l: Lote): void {
  const vermelhoEscuro = tinta(esmalte, '#9e2827');
  const latao = tinta(metal, '#c69b57');
  const mangueira = tinta(borracha, '#20252a');

  l.em([-4.516, 0.948, -1.699], ZERO, () => {
    l.caixa(chumbo, [0, 0.311, -0.144], 0.134, 0.446, 0.078, 0.011);
    l.cil(preto, [0, 0.028, 0], 0.124, 0.056, 16);

    l.torno(vermelho, ZERO, [
      [0.037, 0.105],
      [0.052, 0.122],
      [0.449, 0.122],
      [0.489, 0.11],
      [0.523, 0.077],
      [0.537, 0.037],
      [0.56, 0.034],
    ], 18);

    for (const y of [0.086, 0.423]) {
      l.cil(vermelhoEscuro, [0, y, 0], 0.125, 0.016, 18);
    }

    l.cil(latao, [0, 0.576, 0], 0.036, 0.045, 10);
    l.cil(chumbo, [0, 0.608, 0], 0.028, 0.035, 10);

    l.face(creme, [0, 0.274, 0.124], 0.138, 0.189, 0.009, 0.009);
    l.face(vermelhoEscuro, [0, 0.333, 0.132], 0.112, 0.034, 0.006, 0.004);
    l.caixa(inoxEscuro, [0, 0.244, 0.132], 0.091, 0.007, 0.006);
    l.caixa(inoxEscuro, [-0.012, 0.223, 0.132], 0.067, 0.007, 0.006);

    l.em([-0.052, 0.625, 0], [0, 0, 0.12], () => {
      l.caixa(vermelho, ZERO, 0.177, 0.021, 0.046, 0.009);
    });
    l.em([-0.047, 0.592, -0.012], [0, 0, -0.19], () => {
      l.caixa(chumbo, ZERO, 0.157, 0.019, 0.035, 0.007);
    });

    l.cil(latao, [0.04, 0.582, 0.051], 0.034, 0.027, 14, FRENTE);
    l.cil(branco, [0.04, 0.582, 0.067], 0.027, 0.007, 14, FRENTE);
    l.haste(grafite, [0.04, 0.582, 0.074], [0.053, 0.598, 0.074], 0.0028, 4);

    l.tubo(mangueira, [
      [0.018, 0.585, -0.012],
      [0.149, 0.587, -0.036],
      [0.19, 0.496, -0.022],
      [0.173, 0.333, 0.013],
      [0.149, 0.225, 0.033],
      [0.135, 0.158, 0.049],
    ], 0.012, 13, 7);

    l.em([0.159, 0.175, 0.046], [0, 0, -0.21], () => {
      l.cil(preto, ZERO, 0.016, 0.119, 9, ZERO, 0.031);
    });

    l.caixa(chumbo, [0.124, 0.275, 0.024], 0.084, 0.024, 0.041, 0.006);
    l.aro(latao, [-0.042, 0.583, 0.046], 0.021, 0.015, 0.006, 10, FRENTE);
  });
}

function tomada(l: Lote, x: number, y: number): void {
  const louca = tinta(fosco, '#d7d8ce');
  const interior = tinta(fosco, '#a6aaa5');

  l.face(inoxEscuro, [x, y, -1.881], 0.169, 0.117, 0.027, 0.012);
  l.face(louca, [x, y, -1.862], 0.155, 0.104, 0.018, 0.011, 0.003);

  for (const dx of [-0.036, 0.036]) {
    l.cil(interior, [x + dx, y, -1.849], 0.03, 0.012, 10, FRENTE);
    for (const s of [-1, 1]) {
      l.cil(preto, [x + dx + s * 0.012, y - 0.004, -1.84], 0.0045, 0.006, 6, FRENTE);
    }
    l.cil(preto, [x + dx, y + 0.012, -1.84], 0.004, 0.006, 6, FRENTE);
  }
}

function pia(l: Lote): void {
  l.em([4.982, 0.91, -1.589], ZERO, () => {
    const fundo = tinta(metal, '#697f88');
    const agua = tinta(polido, '#698f95');

    l.caixa(inoxEscuro, [0, 0.037, 0], 1.349, 0.074, 0.558, 0.029, 0.006);

    l.em([-0.271, 0, 0.018], ZERO, () => {
      // A borda dobra para dentro até o fundo da cuba.
      l.por(inoxClaro, perfil([
        [0.065, 0.052],
        [0.093, 0.052],
        [0.099, 0.045],
        [0.099, 0.018],
        [0.09, 0.012],
        [0.078, 0.008],
      ], 3, false, [0.29, 0.17]));

      l.por(fundo, perfil([
        [0.079, 0.009],
        [0.032, 0.005],
        [0.025, 0.002],
      ], 3, false, [0.29, 0.17]));

      l.caixa(agua, [0, 0.077, 0], 0.594, 0.009, 0.354, 0.022, 0.002);
      l.cil(chumbo, [0.109, 0.084, 0.016], 0.043, 0.008, 14);
      l.aro(cromado, [0.109, 0.09, 0.016], 0.046, 0.033, 0.007, 14);
      l.cil(inoxEscuro, [0.109, 0.092, 0.016], 0.018, 0.008, 10);
    });

    l.caixa(inox, [0.378, 0.081, 0.012], 0.532, 0.022, 0.468, 0.023, 0.005, 2);

    for (let i = 0; i < 9; i++) {
      const x = 0.163 + i * 0.054;
      l.caixa(inoxClaro, [x, 0.097, 0.016], 0.017, 0.014, 0.372, 0.007);
    }

    l.cil(chumbo, [-0.269, 0.097, -0.232], 0.055, 0.025, 14);
    l.torno(cromado, [-0.269, 0.099, -0.232], [
      [0, 0.044],
      [0.023, 0.038],
      [0.106, 0.032],
      [0.121, 0.024],
    ], 14);

    l.tubo(cromado, [
      [-0.269, 0.202, -0.232],
      [-0.269, 0.331, -0.232],
      [-0.269, 0.395, -0.196],
      [-0.269, 0.419, -0.106],
      [-0.269, 0.388, -0.02],
      [-0.269, 0.33, -0.004],
    ], 0.016, 14, 9);

    l.cil(cromado, [-0.269, 0.321, -0.004], 0.023, 0.032, 12);
    l.cil(chumbo, [-0.269, 0.301, -0.004], 0.018, 0.008, 10);

    for (const s of [-1, 1]) {
      const x = -0.269 + s * 0.113;
      l.cil(inoxEscuro, [x, 0.099, -0.227], 0.032, 0.022, 10);
      l.cil(cromado, [x, 0.136, -0.227], 0.022, 0.061, 10);
      l.caixa(cromado, [x, 0.171, -0.227], 0.087, 0.015, 0.025, 0.006);
      l.cil(
        s === 1 ? tinta(esmalte, '#5984ad') : vermelho,
        [x, 0.183, -0.227],
        0.009,
        0.008,
        8,
      );
    }

    // Escorredor de arame.
    for (const z of [-0.137, 0.159]) {
      l.haste(cromado, [0.16, 0.131, z], [0.586, 0.131, z], 0.006, 6);
      for (const x of [0.16, 0.586]) {
        l.cil(junta, [x, 0.116, z], 0.012, 0.032, 8);
      }
    }

    for (let i = 0; i < 6; i++) {
      const x = 0.184 + i * 0.075;
      l.haste(cromado, [x, 0.13, -0.137], [x, 0.229, -0.089], 0.004, 5);
      l.haste(cromado, [x, 0.229, -0.089], [x, 0.229, 0.109], 0.004, 5);
      l.haste(cromado, [x, 0.229, 0.109], [x, 0.13, 0.159], 0.004, 5);
    }
  });
}

function fritadeira(l: Lote): void {
  const oleo = tinta(esmalte, '#8b6028');
  const interior = tinta(metal, '#505d61');
  const batatas = [
    tinta(alimento, '#f5c45e'),
    tinta(alimento, '#e7a43c'),
    tinta(alimento, '#f2b94f'),
    tinta(alimento, '#ffda7b'),
    tinta(alimento, '#d99132'),
  ];

  l.em([-2.061, 0.91, -1.592], ZERO, () => {
    l.caixa(chumbo, [0, 0.022, 0], 0.873, 0.044, 0.499, 0.019);
    l.caixa(inox, [0, 0.092, 0], 0.926, 0.145, 0.553, 0.024, 0.006, 2);
    l.face(inoxEscuro, [0, 0.085, 0.281], 0.896, 0.116, 0.022, 0.011);
    l.caixa(inoxClaro, [0, 0.168, 0], 0.934, 0.023, 0.567, 0.017, 0.004);
    l.caixa(inoxEscuro, [0, 0.232, -0.244], 0.916, 0.149, 0.078, 0.014, 0.005);
    l.caixa(inoxClaro, [0, 0.306, -0.24], 0.925, 0.021, 0.091, 0.009);

    for (let lado = 0; lado < 2; lado++) {
      const x = lado === 0 ? -0.225 : 0.225;

      l.em([x, 0, 0], ZERO, () => {
        l.caixa(interior, [0, 0.184, 0.009], 0.421, 0.018, 0.427, 0.025, 0.004);
        l.caixa(oleo, [0, 0.195, 0.009], 0.388, 0.009, 0.394, 0.018);

        l.por(cromado, perfil([
          [0.178, 0.028],
          [0.194, 0.028],
          [0.199, 0.023],
          [0.199, 0.012],
          [0.192, 0.009],
        ], 2, false, [0.183, 0.184]), [0, 0, 0.009]);

        const frente = 0.187;
        const tras = -0.164;
        const base = 0.199;
        const topo = 0.282;

        for (const y of [base, topo]) {
          const w = y === topo ? 0.171 : 0.148;
          const f = y === topo ? frente : frente - 0.024;
          const t = y === topo ? tras : tras + 0.024;

          for (const s of [-1, 1]) {
            l.haste(cromado, [s * w, y, t], [s * w, y, f], 0.005, 6);
          }
          l.haste(cromado, [-w, y, f], [w, y, f], 0.005, 6);
          l.haste(cromado, [-w, y, t], [w, y, t], 0.005, 6);
        }

        for (let i = 0; i < 9; i++) {
          const u = i / 8 * 2 - 1;
          for (const s of [-1, 1]) {
            const z = s === 1 ? frente : tras;
            l.haste(
              inoxClaro,
              [u * 0.148, base, z - s * 0.024],
              [u * 0.171, topo, z],
              0.0028,
              4,
            );

            l.haste(
              inoxClaro,
              [s * 0.148, base, 0.011 + u * 0.151],
              [s * 0.171, topo, 0.011 + u * 0.175],
              0.0028,
              4,
            );
          }
        }

        for (const y of [0.227, 0.254]) {
          const d = (y - base) / (topo - base);
          const w = 0.148 + 0.023 * d;
          const f = frente - 0.024 * (1 - d);
          const t = tras + 0.024 * (1 - d);

          l.haste(inoxClaro, [-w, y, f], [w, y, f], 0.0025, 4);
          l.haste(inoxClaro, [-w, y, t], [w, y, t], 0.0025, 4);
          for (const s of [-1, 1]) {
            l.haste(inoxClaro, [s * w, y, t], [s * w, y, f], 0.0025, 4);
          }
        }

        // As batatas ficam parcialmente mergulhadas no cesto.
        for (let i = 0; i < 31; i++) {
          const n = 1130 + lado * 211 + i * 9;
          const px = (rnd(n) - 0.5) * 0.255;
          const pz = (rnd(n + 1) - 0.5) * 0.253 + 0.011;
          const h = 0.097 + rnd(n + 2) * 0.081;
          const esp = 0.014 + rnd(n + 3) * 0.007;
          const tom = batatas[Math.min(4, Math.floor(rnd(n + 4) * 5))]!;

          l.em(
            [px, 0.217 + h * 0.45 + rnd(n + 5) * 0.024, pz],
            [
              (rnd(n + 6) - 0.5) * 1.48,
              rnd(n + 7) * PI,
              (rnd(n + 8) - 0.5) * 1.42,
            ],
            () => {
              l.caixa(tom, ZERO, esp, h, esp * 0.93);
              if (i % 6 === 0) {
                l.caixa(
                  batatas[4]!,
                  [0, h / 2 + 0.002, 0],
                  esp * 0.96,
                  0.005,
                  esp * 0.9,
                );
              }
            },
          );
        }

        for (const s of [-1, 1]) {
          l.haste(cromado, [s * 0.058, 0.276, frente], [s * 0.019, 0.319, 0.288], 0.006, 6);
        }

        l.em([0, 0.327, 0.353], [0.105, 0, 0], () => {
          l.caixa(chumbo, [0, 0, -0.042], 0.054, 0.024, 0.106, 0.009);
          l.caixa(preto, ZERO, 0.062, 0.033, 0.167, 0.014, 0.005, 2);
          for (let i = 0; i < 4; i++) {
            l.caixa(junta, [0, 0.017, -0.036 + i * 0.024], 0.046, 0.006, 0.008);
          }
        });

        botao(l, -0.052, 0.083, 0.299, 0.032, lado === 0 ? -0.64 : 0.36);
        l.face(grafite, [0.074, 0.087, 0.299], 0.112, 0.055, 0.012, 0.007);
        mostrador(l, 0.074, 0.088, 0.309, lado === 0 ? '175' : '180', 0.012, ambarLed);
        l.cil(verdeLed, [-0.135, 0.089, 0.302], 0.008, 0.009, 8, FRENTE);
      });
    }
  });
}

function chapa(l: Lote): void {
  const ferro = tinta(metal, '#4d514c');
  const tempero = tinta(metal, '#655947');
  const gordura = tinta(polido, '#a28c5c');

  l.em([-0.865, 0.91, -1.589], ZERO, () => {
    l.caixa(chumbo, [0, 0.016, 0], 0.862, 0.032, 0.481, 0.014);
    l.caixa(inox, [0, 0.063, 0], 0.925, 0.095, 0.546, 0.018, 0.005);
    l.caixa(inoxEscuro, [0, 0.112, 0], 0.944, 0.029, 0.564, 0.015, 0.004);
    l.caixa(ferro, [0, 0.133, -0.009], 0.891, 0.024, 0.473, 0.009, 0.004);

    l.caixa(inoxEscuro, [0, 0.218, -0.257], 0.935, 0.209, 0.029, 0.009);
    l.caixa(inoxClaro, [0, 0.324, -0.253], 0.946, 0.016, 0.041, 0.006);

    for (const s of [-1, 1]) {
      l.por(inox, prisma([
        [-0.26, 0.124],
        [0.251, 0.124],
        [0.251, 0.318],
        [0.117, 0.318],
        [-0.227, 0.2],
        [-0.26, 0.18],
      ], 0.018), [s * 0.455, 0, 0], [0, PI / 2, 0]);

      l.haste(
        inoxClaro,
        [s * 0.455, 0.202, 0.227],
        [s * 0.455, 0.32, -0.117],
        0.006,
        6,
      );
    }

    l.caixa(chumbo, [0, 0.132, 0.256], 0.871, 0.017, 0.039, 0.007);
    l.caixa(inoxClaro, [0, 0.147, 0.278], 0.934, 0.018, 0.018, 0.006);

    for (let i = 0; i < 11; i++) {
      const n = 684 + i * 5;
      const x = (rnd(n) - 0.5) * 0.727;
      const z = (rnd(n + 1) - 0.5) * 0.333;
      const g = new THREE.CylinderGeometry(
        0.015 + rnd(n + 2) * 0.022,
        0.016 + rnd(n + 2) * 0.022,
        0.003,
        8,
      );
      g.scale(1.32, 1, 0.43);
      l.por(i % 4 === 0 ? gordura : tempero, g, [x, 0.149, z], [0, rnd(n + 3) * PI, 0]);
    }

    for (const x of [-0.276, 0, 0.276]) {
      botao(l, x, 0.063, 0.282, 0.029, x * 2.15 + 0.23);
      l.cil(ambarLed, [x + 0.059, 0.066, 0.286], 0.0065, 0.008, 8, FRENTE);
    }
  });
}

function folha(
  l: Lote,
  p: Vec,
  largura: number,
  profundidade: number,
  angulo: number,
  tom: Tom,
  semente: number,
): void {
  const g = new THREE.SphereGeometry(1, 12, 5);
  const a = g.getAttribute('position');

  for (let i = 0; i < a.count; i++) {
    const x = a.getX(i);
    const y = a.getY(i);
    const z = a.getZ(i);
    const t = Math.atan2(z, x);
    const d = Math.hypot(x, z);
    const fase = semente * 1.71;
    const recorte = 1 + d * (
      0.13 * Math.sin(5 * t + fase) +
      0.076 * Math.sin(7 * t - fase)
    );

    a.setXYZ(
      i,
      x * largura * recorte,
      y * 0.009 + d * d * (
        0.022 + Math.sin(t * 4 + fase) * 0.013
      ) + x * x * 0.013,
      z * profundidade * recorte,
    );
  }

  g.computeVertexNormals();
  l.por(tom, g, p, [
    (rnd(semente + 1) - 0.5) * 0.49,
    angulo,
    (rnd(semente + 2) - 0.5) * 0.42,
  ]);
}

function ingredientes(l: Lote): void {
  const fundo = tinta(metal, '#536064');
  const alfaces = [
    tinta(alimento, '#639340'),
    tinta(alimento, '#86b952'),
    tinta(alimento, '#a2c963'),
    tinta(alimento, '#4d803f'),
  ];

  const casca = tinta(alimento, '#b83429');
  const tomate = tinta(alimento, '#e85438');
  const miolo = tinta(alimento, '#f08a50');
  const semente = tinta(alimento, '#f4be78');
  const queijos = [
    tinta(alimento, '#efb23e'),
    tinta(alimento, '#f6c95d'),
    tinta(alimento, '#e6a033'),
  ];

  const cebola = tinta(alimento, '#dfbfda');
  const cebolaClara = tinta(alimento, '#f1e1e8');
  const cebolaRoxa = tinta(alimento, '#a76a91');

  l.em([0.433, 0.91, -1.59], ZERO, () => {
    l.caixa(chumbo, [0, 0.041, 0], 1.526, 0.082, 0.49, 0.017);
    l.caixa(inox, [0, 0.077, 0], 1.558, 0.099, 0.527, 0.018, 0.005);
    l.caixa(inoxClaro, [0, 0.129, 0], 1.573, 0.023, 0.542, 0.017, 0.004);
    l.caixa(inoxEscuro, [0, 0.176, -0.253], 1.55, 0.094, 0.027, 0.009);
    l.caixa(inoxClaro, [0, 0.225, -0.253], 1.561, 0.012, 0.034, 0.005);

    for (let i = 0; i < 4; i++) {
      const x = (i - 1.5) * 0.386;

      l.em([x, 0, 0.006], ZERO, () => {
        l.caixa(fundo, [0, 0.145, 0], 0.348, 0.017, 0.445, 0.026);
        l.por(cromado, perfil([
          [0.14, 0.029],
          [0.158, 0.029],
          [0.163, 0.023],
          [0.163, 0.012],
          [0.154, 0.008],
        ], 2, false, [0.153, 0.203]));

        if (i === 0) {
          l.caixa(alfaces[3]!, [0, 0.159, 0], 0.293, 0.025, 0.381, 0.028);

          for (let j = 0; j < 10; j++) {
            const n = 214 + j * 7;
            feuille:
            {
              const xFolha = (rnd(n) - 0.5) * 0.172;
              const zFolha = (rnd(n + 1) - 0.5) * 0.254;
              folha(
                l,
                [xFolha, 0.171 + j * 0.005, zFolha],
                0.075 + rnd(n + 2) * 0.027,
                0.082 + rnd(n + 3) * 0.035,
                rnd(n + 4) * TAU,
                alfaces[j % 4]!,
                n,
              );
              break feuille;
            }
          }
        }

        if (i === 1) {
          for (let j = 0; j < 8; j++) {
            const n = 431 + j * 6;
            const linha = Math.floor(j / 2);
            const px = (j % 2 === 0 ? -0.066 : 0.064) + (rnd(n) - 0.5) * 0.017;
            const pz = -0.133 + linha * 0.087;

            l.em(
              [px, 0.165 + linha * 0.013 + (j % 2) * 0.005, pz],
              [0.25 + rnd(n + 1) * 0.19, rnd(n + 2) * TAU, 0.12],
              () => {
                l.cil(casca, ZERO, 0.073, 0.017, 14);
                l.cil(tomate, [0, 0.011, 0], 0.065, 0.006, 14);
                l.cil(miolo, [0, 0.016, 0], 0.022, 0.005, 8);

                for (let k = 0; k < 3; k++) {
                  const a = k * TAU / 3 + j * 0.52;
                  const sx = Math.cos(a) * 0.041;
                  const sz = Math.sin(a) * 0.041;
                  const g = new THREE.CylinderGeometry(0.006, 0.006, 0.004, 5);
                  g.scale(1, 1, 0.57);
                  l.por(semente, g, [sx, 0.017, sz], [0, -a, 0]);
                }
              },
            );
          }
        }

        if (i === 2) {
          for (let j = 0; j < 8; j++) {
            const n = 508 + j * 3;
            l.em(
              [
                (rnd(n) - 0.5) * 0.024,
                0.16 + j * 0.009,
                (rnd(n + 1) - 0.5) * 0.034,
              ],
              [0, (rnd(n + 2) - 0.5) * 0.26, 0],
              () => {
                l.caixa(
                  queijos[j % 3]!,
                  ZERO,
                  0.241,
                  0.01,
                  0.263,
                  0.014,
                  0.002,
                );
              },
            );
          }
        }

        if (i === 3) {
          for (let j = 0; j < 10; j++) {
            const n = 780 + j * 6;
            const raio = 0.052 + rnd(n) * 0.023;
            const px = (j % 2 === 0 ? -0.065 : 0.06) + (rnd(n + 1) - 0.5) * 0.034;
            const pz = -0.125 + (j % 5) * 0.061;

            l.em(
              [px, 0.165 + j * 0.006, pz],
              [
                (rnd(n + 2) - 0.5) * 0.52,
                rnd(n + 3) * PI,
                (rnd(n + 4) - 0.5) * 0.43,
              ],
              () => {
                l.aro(j % 3 === 0 ? cebolaRoxa : cebola, ZERO, raio, raio - 0.012, 0.014, 12);
                if (j % 2 === 0) {
                  l.aro(
                    cebolaClara,
                    [0, 0.003, 0],
                    raio - 0.019,
                    raio - 0.029,
                    0.012,
                    10,
                  );
                }
              },
            );
          }
        }
      });
    }

    for (let i = 0; i < 4; i++) {
      const x = (i - 1.5) * 0.386;
      l.face(inoxEscuro, [x, 0.075, 0.268], 0.147, 0.039, 0.014, 0.006);
      l.face(creme, [x, 0.075, 0.278], 0.126, 0.024, 0.007, 0.003);
    }
  });
}

function tabuaEFaca(l: Lote): void {
  const madeiras = [
    tinta(fosco, '#c28c58'),
    tinta(fosco, '#d9a66e'),
    tinta(fosco, '#c99663'),
    tinta(fosco, '#ba814d'),
  ];
  const sulco = tinta(fosco, '#8c5d39');
  const cabo = tinta(borracha, '#343434');

  l.em([1.743, 0.91, -1.541], [0, -0.044, 0], () => {
    l.caixa(sulco, [0, 0.019, 0], 0.823, 0.038, 0.453, 0.04, 0.007, 2);

    for (let i = 0; i < 8; i++) {
      const x = (i - 3.5) * 0.098;
      l.caixa(
        madeiras[i % 4]!,
        [x, 0.04, 0],
        0.097,
        0.012,
        0.421,
        0.008,
        0.002,
      );
    }

    for (const s of [-1, 1]) {
      l.caixa(sulco, [0, 0.048, s * 0.181], 0.707, 0.004, 0.006);
      l.caixa(sulco, [s * 0.353, 0.048, 0], 0.006, 0.004, 0.357);
    }

    l.em([0.023, 0.057, 0.01], [0, -0.31, 0], () => {
      l.por(inoxClaro, prisma([
        [-0.281, 0.034],
        [-0.227, -0.003],
        [-0.142, -0.032],
        [0.043, -0.039],
        [0.045, 0.043],
        [-0.197, 0.044],
      ], 0.009), ZERO, [PI / 2, 0, 0]);

      l.por(cromado, prisma([
        [-0.279, 0.033],
        [-0.221, 0.004],
        [-0.141, -0.021],
        [0.043, -0.029],
        [0.043, -0.04],
        [-0.142, -0.033],
        [-0.229, -0.004],
      ], 0.004), [0, 0.008, 0], [PI / 2, 0, 0]);

      l.caixa(cromado, [0.059, 0.006, -0.012], 0.035, 0.026, 0.057, 0.007);
      l.caixa(cabo, [0.169, 0.01, -0.013], 0.207, 0.032, 0.055, 0.018, 0.006, 2);

      for (const x of [0.101, 0.166, 0.231]) {
        l.cil(cromado, [x, 0.029, -0.013], 0.0065, 0.006, 8);
      }
    });
  });
}

function bisnagas(l: Lote): void {
  const cores = [
    tinta(esmalte, '#b83c2e'),
    tinta(esmalte, '#dfa736'),
    tinta(esmalte, '#e9dfbf'),
    tinta(esmalte, '#a85336'),
  ];

  const lugares: [number, number, number][] = [
    [2.382, -1.535, 1],
    [2.56, -1.52, 0.94],
    [2.743, -1.556, 1.06],
    [2.625, -1.737, 0.92],
  ];

  lugares.forEach(([x, z, s], i) => {
    l.em([x, 0.91, z], ZERO, () => {
      const corpo = cores[i]!;
      l.torno(corpo, ZERO, [
        [0, 0.057],
        [0.009, 0.067],
        [0.034, 0.069],
        [0.181 * s, 0.067],
        [0.206 * s, 0.06],
        [0.229 * s, 0.038],
        [0.242 * s, 0.036],
      ], 14);

      l.cil(branco, [0, 0.245 * s, 0], 0.042, 0.025, 14);
      l.cil(grafite, [0, 0.23 * s, 0], 0.039, 0.008, 14);

      l.torno(i === 2 ? vermelho : branco, [0, 0.254 * s, 0], [
        [0, 0.029],
        [0.011, 0.025],
        [0.067, 0.008],
        [0.073, 0.008],
      ], 10);

      l.cil(corpo, [0, 0.254 * s + 0.077, 0], 0.009, 0.009, 8);

      for (const y of [0.049, 0.167]) {
        l.cil(corpo, [0, y * s, 0], 0.071, 0.009, 14);
      }

      l.face(creme, [0, 0.111 * s, 0.068], 0.073, 0.057, 0.008, 0.009);
    });
  });
}

function embalagens(l: Lote): void {
  const kraft = tinta(papel, '#d5ab78');
  const borda = tinta(papel, '#ae7b4c');

  l.em([-2.781, 0.91, -1.555], [0, 0.064, 0], () => {
    for (let i = 0; i < 5; i++) {
      const n = 972 + i * 4;
      l.em(
        [
          (rnd(n) - 0.5) * 0.016,
          i * 0.063,
          (rnd(n + 1) - 0.5) * 0.019,
        ],
        [0, (rnd(n + 2) - 0.5) * 0.108, 0],
        () => {
          l.por(i % 2 === 0 ? kraft : papelPardo, perfil([
            [0.002, 0.012],
            [0.028, 0.027],
            [0.034, 0.029],
            [0.039, 0.026],
            [0.059, 0.014],
            [0.063, 0.01],
          ], 1, true, [0.112, 0.105]));

          l.caixa(borda, [0, 0.034, 0], 0.289, 0.009, 0.275, 0.015);
          l.face(papelEscuro, [0, 0.03, 0.14], 0.061, 0.023, 0.009, 0.004);
          l.face(kraft, [0, 0.037, 0.146], 0.046, 0.021, 0.006, 0.004);
        },
      );
    }
  });

  for (let pilha = 0; pilha < 2; pilha++) {
    const x = -1.452 + pilha * 0.024;
    const z = -1.438 - pilha * 0.203;
    const quantidade = pilha === 0 ? 7 : 10;

    l.em([x, 0.91, z], ZERO, () => {
      const altura = 0.132 + (quantidade - 1) * 0.012;
      const cor = pilha === 0 ? branco : creme;

      l.torno(cor, ZERO, [
        [0.002, 0.047],
        [0.008, 0.052],
        [0.118, 0.073],
        [altura, 0.075],
        [altura + 0.005, 0.069],
        [altura - 0.043, 0.062],
      ], 14, ZERO, false);

      l.cil(tinta(papel, '#b6a78c'), [0, altura - 0.044, 0], 0.062, 0.005, 14);

      for (let i = 0; i < quantidade; i++) {
        const y = 0.13 + i * 0.012;
        l.torno(cor, [0, y, 0], [
          [-0.004, 0.074],
          [0, 0.079],
          [0.005, 0.078],
        ], 12, ZERO, false);
      }
    });
  }
}

function pote(
  l: Lote,
  x: number,
  z: number,
  altura: number,
  raio: number,
  conteudo: Tom,
  tampa: Tom,
  indice: number,
): void {
  l.em([x, 1.52, z], ZERO, () => {
    l.torno(vidroAzul, ZERO, [
      [0.003, raio * 0.84],
      [0.014, raio],
      [altura * 0.72, raio],
      [altura * 0.81, raio * 0.96],
      [altura * 0.87, raio * 0.79],
      [altura * 0.92, raio * 0.79],
    ], 16);

    const nivel = altura * (0.58 + 0.11 * rnd(indice));

    l.torno(conteudo, ZERO, [
      [0.014, raio * 0.81],
      [0.024, raio * 0.91],
      [nivel, raio * 0.91],
      [nivel + 0.009, raio * 0.81],
    ], 14);

    l.cil(inoxEscuro, [0, altura * 0.887, 0], raio * 0.84, 0.015, 14);

    l.torno(tampa, [0, altura * 0.918, 0], [
      [-0.008, raio * 0.88],
      [0.009, raio * 0.9],
      [0.018, raio * 0.82],
    ], 16);

    l.aro(cromado, [0, 0.014, 0], raio * 1.015, raio * 0.95, 0.009, 14);

    l.face(creme, [0, altura * 0.441, raio + 0.002], raio * 1.1, altura * 0.241, 0.008, 0.008);

    for (let i = 0; i < 5; i++) {
      const a = TAU * rnd(indice + i * 3 + 11);
      const d = raio * 0.57 * rnd(indice + i * 3 + 12);
      l.cil(
        conteudo,
        [Math.cos(a) * d, nivel + 0.01, Math.sin(a) * d],
        raio * 0.17,
        0.018,
        6,
      );
    }
  });
}

function lata(
  l: Lote,
  x: number,
  z: number,
  altura: number,
  raio: number,
  rotulo: Tom,
): void {
  l.em([x, 1.52, z], ZERO, () => {
    l.cil(inoxAzul, [0, altura / 2, 0], raio, altura, 16);
    l.cil(rotulo, [0, altura * 0.49, 0], raio + 0.0035, altura * 0.681, 16);

    for (const y of [0.011, altura - 0.011]) {
      l.torno(cromado, [0, y, 0], [
        [-0.006, raio],
        [-0.003, raio + 0.007],
        [0.004, raio + 0.007],
        [0.007, raio],
      ], 16, ZERO, false);
    }

    l.cil(inoxClaro, [0, altura + 0.002, 0], raio * 0.94, 0.007, 14);
    l.aro(inoxEscuro, [0, altura + 0.007, 0], raio * 0.72, raio * 0.65, 0.004, 12);
  });
}

function prateleira(l: Lote): void {
  const oliva = tinta(alimento, '#7a8751');
  const especiaria = tinta(alimento, '#b98049');
  const graos = tinta(alimento, '#c6a675');
  const ervas = tinta(alimento, '#6d8056');

  const azul = tinta(esmalte, '#526c75');
  const musgo = tinta(esmalte, '#70816c');
  const argila = tinta(esmalte, '#a96349');

  pote(l, -2.534, -1.736, 0.287, 0.098, oliva, musgo, 123);
  pote(l, -2.302, -1.74, 0.246, 0.091, especiaria, argila, 229);
  lata(l, -2.074, -1.738, 0.217, 0.093, tinta(papel, '#be9071'));
  lata(l, -1.864, -1.735, 0.186, 0.083, tinta(papel, '#c4c3a4'));

  pote(l, 2.516, -1.735, 0.293, 0.103, graos, azul, 373);
  pote(l, 2.273, -1.735, 0.26, 0.094, ervas, musgo, 481);
  lata(l, 2.038, -1.744, 0.226, 0.095, tinta(papel, '#8fa3a0'));
  lata(l, 1.82, -1.738, 0.182, 0.084, tinta(papel, '#d2b88e'));

  // O trecho central permanece livre atrás dos rostos.
}

function comandas(l: Lote): void {
  const impresso = tinta(papel, '#887e6e');

  l.em([-2.07, 1.445, -1.577], ZERO, () => {
    l.caixa(chumbo, [0, 0, 0], 1.181, 0.058, 0.057, 0.01, 0.004);
    l.caixa(inoxClaro, [0, 0.014, 0.032], 1.193, 0.026, 0.022, 0.005);
    l.caixa(inoxEscuro, [0, -0.013, 0.028], 1.177, 0.011, 0.026);

    for (const x of [-0.54, 0.54]) {
      l.caixa(inoxEscuro, [x, 0.031, -0.054], 0.033, 0.068, 0.142, 0.005);
      parafuso(l, [x, 0.012, 0.048], 0.006);
    }

    const posicoes = [-0.441, -0.259, -0.069, 0.135, 0.396];

    posicoes.forEach((x, i) => {
      const n = 1290 + i * 7;
      const h = 0.113 + rnd(n) * 0.062;
      const w = 0.127 + rnd(n + 1) * 0.022;

      l.em([x, -0.012, 0.038], [
        -0.066 - rnd(n + 2) * 0.14,
        0,
        (rnd(n + 3) - 0.5) * 0.104,
      ], () => {
        l.caixa(i % 3 === 0 ? creme : branco, [0, -h / 2, 0], w, h, 0.004);

        l.caixa(
          impresso,
          [-w * 0.147, -0.03, 0.005],
          w * 0.49,
          0.007,
          0.003,
        );

        for (let j = 0; j < 4; j++) {
          const largura = w * (0.38 + rnd(n + j + 4) * 0.37);
          const y = -0.052 - j * 0.013;

          l.caixa(
            impresso,
            [-w * 0.39 + largura / 2, y, 0.005],
            largura,
            0.003,
            0.003,
          );
        }

        l.caixa(grafite, [0, -0.003, 0.009], 0.031, 0.029, 0.016, 0.004);
        l.cil(cromado, [0, -0.007, 0.02], 0.007, 0.006, 8, FRENTE);
      });
    });
  });
}

function utensilios(l: Lote): void {
  const cabo = tinta(borracha, '#3e4b4d');

  l.em([1.882, 1.439, -1.625], ZERO, () => {
    l.haste(cromado, [-0.601, 0, 0], [0.601, 0, 0], 0.013, 10, true);

    for (const x of [-0.565, 0.565]) {
      l.haste(inoxEscuro, [x, 0, 0], [x, 0.061, -0.066], 0.012, 8);
      l.caixa(inoxEscuro, [x, 0.061, -0.068], 0.062, 0.015, 0.079, 0.006);
    }

    const centros = [-0.476, -0.276, -0.059, 0.165, 0.391];

    centros.forEach((x, i) => {
      const queda = i === 1 ? 0.25 : 0.222;
      const angulo = [0.055, -0.067, 0.021, -0.061, 0.077][i]!;

      l.em([x, 0, 0], [0, 0, angulo], () => {
        l.tubo(cromado, [
          [0, -0.049, 0.029],
          [0, -0.035, 0.016],
          [0, 0.015, 0.015],
          [0, 0.021, -0.007],
          [0, 0, -0.023],
          [0, -0.027, -0.018],
        ], 0.0045, 7, 5);

        l.aro(inoxClaro, [0, -0.055, 0.03], 0.017, 0.009, 0.01, 10, FRENTE);

        if (i < 4) {
          l.haste(inoxClaro, [0, -0.064, 0.027], [0, -queda, 0.029], 0.009, 7);
          l.caixa(cabo, [0, -0.113, 0.03], 0.025, 0.098, 0.022, 0.009, 0.003);
          l.cil(cromado, [0, -0.163, 0.029], 0.013, 0.012, 8);
        }

        if (i === 0 || i === 1) {
          const raio = i === 0 ? 0.064 : 0.053;
          l.em([0, -queda - 0.047, 0.045], [1.04, 0, 0], () => {
            l.torno(cromado, ZERO, [
              [-0.036, raio * 0.19],
              [-0.03, raio * 0.56],
              [-0.015, raio * 0.86],
              [0.003, raio],
              [0.009, raio],
              [0.009, raio * 0.91],
              [-0.009, raio * 0.8],
              [-0.022, raio * 0.49],
              [-0.026, raio * 0.16],
            ], 12);
          });
        }

        if (i === 2 || i === 3) {
          const largura = i === 2 ? 0.111 : 0.094;

          l.em([0, -queda - 0.046, 0.034], [0.13, 0, 0], () => {
            l.por(inoxClaro, prisma([
              [-0.013, 0.061],
              [-largura / 2, 0.025],
              [-largura / 2, -0.056],
              [largura / 2, -0.056],
              [largura / 2, 0.025],
              [0.013, 0.061],
            ], 0.009));

            l.caixa(cromado, [0, -0.055, 0.007], largura, 0.009, 0.005);

            if (i === 2) {
              for (const dx of [-0.029, -0.01, 0.01, 0.029]) {
                l.face(chumbo, [dx, -0.012, 0.007], 0.008, 0.058, 0.004, 0.003);
              }
            }
          });
        }

        if (i === 4) {
          l.cil(chumbo, [0, -0.076, 0.026], 0.02, 0.029, 10, FRENTE);
          l.cil(cromado, [0, -0.076, 0.045], 0.009, 0.008, 8, FRENTE);

          for (const s of [-1, 1]) {
            l.haste(cromado, [s * 0.006, -0.076, 0.024], [s * 0.039, -0.236, 0.028], 0.008, 6);
            l.haste(cromado, [s * 0.039, -0.236, 0.028], [s * 0.031, -0.289, 0.036], 0.008, 6);

            l.em([s * 0.031, -0.293, 0.039], [0, 0, -s * 0.12], () => {
              l.caixa(cabo, ZERO, 0.036, 0.063, 0.027, 0.011, 0.004);
              for (let k = 0; k < 3; k++) {
                l.caixa(inoxEscuro, [0, -0.019 + k * 0.016, 0.015], 0.032, 0.005, 0.006);
              }
            });
          }
        }
      });
    });
  });
}

export function equipaCozinha(): THREE.Group {
  const l = new Lote();

  geladeira(l);
  forno(l);
  extintor(l);
  pia(l);

  tomada(l, -4.989, 1.256);
  tomada(l, -1.321, 1.271);
  tomada(l, 1.198, 1.238);
  tomada(l, 5.938, 1.251);

  fritadeira(l);
  chapa(l);
  ingredientes(l);
  tabuaEFaca(l);
  bisnagas(l);
  embalagens(l);
  prateleira(l);
  comandas(l);
  utensilios(l);

  return l.grupo('Equipamento da cozinha');
}

// Braço industrial. Todas as juntas mecânicas giram em torno de X.
const roboMetal = acabamento(0.28, 0.73);
const roboFosco = acabamento(0.48, 0.41);
const roboBorracha = acabamento(0.83, 0.035);

const acoRobo = tinta(roboMetal, '#b3c0c9');
const aluminioRobo = tinta(roboMetal, '#d8e0e4');
const escuroRobo = tinta(roboFosco, '#303943');
const motorRobo = tinta(roboMetal, '#596571');
const pretoRobo = tinta(roboBorracha, '#182027');
const foleRobo = tinta(roboBorracha, '#39434a');

function eixoRobo(
  l: Lote,
  cor: Tom,
  raio: number,
  meiaLargura: number,
  lados: number,
): void {
  const r = raio;
  const w = meiaLargura;
  const interno = w * 0.655;

  l.torno(motorRobo, ZERO, [
    [-interno, r * 0.79],
    [-interno + 0.009, r],
    [interno - 0.009, r],
    [interno, r * 0.79],
  ], lados, EIXO_X);

  l.cil(escuroRobo, ZERO, r * 0.59, w * 2 + 0.009, 14, EIXO_X);

  for (const s of [-1, 1]) {
    l.em([s * w, 0, 0], [0, 0, -s * PI / 2], () => {
      l.torno(escuroRobo, ZERO, [
        [-0.008, r * 0.74],
        [0.001, r * 0.93],
        [0.012, r * 0.93],
        [0.017, r * 0.81],
      ], 14);

      l.cil(cor, [0, 0.019, 0], r * 0.651, 0.009, 14);
      l.cil(acoRobo, [0, 0.026, 0], r * 0.348, 0.009, 10);
      l.cil(motorRobo, [0, 0.032, 0], r * 0.211, 0.006, 6);

      for (let i = 0; i < 4; i++) {
        const a = TAU * i / 4 + PI / 4;
        const d = r * 0.758;
        l.cil(
          aluminioRobo,
          [Math.cos(a) * d, 0.019, Math.sin(a) * d],
          r * 0.078,
          0.007,
          6,
        );
      }
    });
  }
}

function garfoRobo(
  l: Lote,
  revestimento: Tom,
  altura: number,
  largura: number,
  raio: number,
  extensao: number,
): void {
  const espessura = largura * 0.31;

  for (const s of [-1, 1]) {
    const x = s * largura * 0.824;

    l.em([x, altura - extensao / 2, 0], [0, 0, PI / 2], () => {
      l.caixa(
        revestimento,
        ZERO,
        extensao + raio * 0.5,
        espessura,
        raio * 1.53,
        raio * 0.48,
        0.004,
        1,
      );
    });

    l.cil(
      revestimento,
      [x, altura, 0],
      raio * 0.91,
      espessura,
      14,
      EIXO_X,
    );
  }
}

function caboCorrugado(
  l: Lote,
  comprimento: number,
  espessura: number,
  sentido: number,
): void {
  const z = espessura * sentido;
  const pontos = [
    new THREE.Vector3(0, comprimento * 0.175, z * 0.76),
    new THREE.Vector3(0, comprimento * 0.237, z * 1.47),
    new THREE.Vector3(0, comprimento * 0.395, z * 1.76),
    new THREE.Vector3(0, comprimento * 0.612, z * 1.71),
    new THREE.Vector3(0, comprimento * 0.751, z * 1.42),
    new THREE.Vector3(0, comprimento * 0.822, z * 0.7),
  ];

  const curva = new THREE.CatmullRomCurve3(pontos, false, 'centripetal');
  const raio = espessura * 0.164;

  l.por(pretoRobo, new THREE.TubeGeometry(curva, 18, raio, 7, false));

  for (let i = 0; i < 13; i++) {
    const u = 0.085 + i * 0.069;
    const p = curva.getPointAt(u);
    const d = curva.getTangentAt(u).normalize();
    const q = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      d,
    );

    l.torno(foleRobo, [p.x, p.y, p.z], [
      [-0.003, raio * 1.03],
      [0, raio * 1.29],
      [0.003, raio * 1.03],
    ], 6, q, false);
  }

  for (const u of [0.035, 0.965]) {
    const p = curva.getPointAt(u);
    const d = curva.getTangentAt(u).normalize();
    const q = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      d,
    );
    l.cil(motorRobo, [p.x, p.y, p.z], raio * 1.61, 0.024, 8, q);
  }
}

function pedestalRobo(cor: Tom, claro: Tom): THREE.Group {
  const l = new Lote();

  l.torno(escuroRobo, ZERO, [
    [0, 0.139],
    [0.006, 0.151],
    [0.023, 0.151],
    [0.03, 0.143],
    [0.033, 0.12],
  ], 24);

  for (let i = 0; i < 8; i++) {
    const a = TAU * i / 8 + PI / 8;
    const x = Math.cos(a) * 0.128;
    const z = Math.sin(a) * 0.128;

    l.cil(acoRobo, [x, 0.033, z], 0.013, 0.006, 8);
    l.cil(motorRobo, [x, 0.041, z], 0.009, 0.011, 6);
  }

  l.torno(motorRobo, ZERO, [
    [0.032, 0.114],
    [0.045, 0.122],
    [0.098, 0.113],
    [0.111, 0.103],
  ], 20);

  l.cil(pretoRobo, [0, 0.116, 0], 0.106, 0.014, 20);

  l.torno(cor, ZERO, [
    [0.122, 0.101],
    [0.132, 0.111],
    [0.163, 0.108],
    [0.178, 0.098],
    [0.224, 0.079],
    [0.232, 0.073],
  ], 20);

  l.cil(acoRobo, [0, 0.132, 0], 0.113, 0.009, 20);

  l.caixa(claro, [0, 0.218, 0], 0.156, 0.084, 0.132, 0.034, 0.009, 2);
  garfoRobo(l, claro, 0.3, 0.084, 0.07, 0.085);

  l.face(escuroRobo, [0, 0.19, 0.096], 0.063, 0.032, 0.014, 0.007);
  l.face(acoRobo, [0, 0.19, 0.105], 0.034, 0.009, 0.005, 0.003);

  return l.grupo('Base giratória');
}

function segmentoRobo(
  comprimento: number,
  raio: number,
  larguraMotor: number,
  larguraFim: number,
  raioFim: number,
  cor: Tom,
  claro: Tom,
  nome: string,
): THREE.Group {
  const l = new Lote();

  eixoRobo(l, cor, raio * 1.16, larguraMotor, 18);

  const inicio = raio * 0.68;
  const fim = comprimento - raioFim * 0.99;
  const h = fim - inicio;
  const meio = (inicio + fim) / 2;
  const largura = raio * 1.73;
  const profundidade = raio * 1.56;

  l.caixa(
    claro,
    [0, meio, 0],
    largura,
    h,
    profundidade,
    raio * 0.46,
    0.009,
    2,
  );

  l.caixa(
    cor,
    [0, inicio + h * 0.586, 0],
    largura + 0.01,
    h * 0.385,
    profundidade + 0.012,
    raio * 0.49,
    0.006,
    2,
  );

  for (const u of [0.388, 0.784]) {
    l.caixa(
      motorRobo,
      [0, inicio + h * u, 0],
      largura + 0.006,
      0.009,
      profundidade + 0.008,
      raio * 0.45,
    );
  }

  for (const s of [-1, 1]) {
    l.em([s * (largura / 2 + 0.004), inicio + h * 0.199, 0], [0, 0, PI / 2], () => {
      l.caixa(
        motorRobo,
        ZERO,
        h * 0.24,
        0.009,
        profundidade * 0.61,
        0.012,
        0.003,
      );
    });

    for (let i = 0; i < 3; i++) {
      l.caixa(
        pretoRobo,
        [
          s * (largura / 2 + 0.011),
          inicio + h * (0.146 + i * 0.052),
          0,
        ],
        0.006,
        0.006,
        profundidade * 0.38,
      );
    }

    for (const u of [0.092, 0.877]) {
      l.cil(
        acoRobo,
        [s * (largura / 2 + 0.004), inicio + h * u, 0.004],
        0.0056,
        0.009,
        6,
        EIXO_X,
      );
    }
  }

  garfoRobo(l, claro, comprimento, larguraFim, raioFim, raioFim * 1.57);
  caboCorrugado(l, comprimento, raio, -1);

  return l.grupo(nome);
}

function dedoRobo(sinal: number): THREE.Mesh {
  const l = new Lote();

  // Uma única malha móvel contém o trilho, a unha e a almofada.
  const metalDedo = tinta(roboFosco, '#52616c');
  const unha = tinta(roboFosco, '#9caeb8');
  const apoio = tinta(roboFosco, '#202a30');
  const sulco = tinta(roboFosco, '#3b4549');
  const pino = tinta(roboFosco, '#d8e2e3');

  l.caixa(metalDedo, [0, -0.036, 0], 0.033, 0.023, 0.055, 0.008, 0.003);
  l.caixa(unha, [sinal * 0.002, 0.001, 0], 0.016, 0.082, 0.045, 0.006, 0.003);

  l.caixa(
    apoio,
    [-sinal * 0.008, 0.019, 0],
    0.012,
    0.052,
    0.047,
    0.005,
    0.002,
  );

  for (let i = 0; i < 4; i++) {
    l.caixa(
      sulco,
      [-sinal * 0.015, 0.001 + i * 0.012, 0],
      0.004,
      0.005,
      0.037,
    );
  }

  l.cil(pino, [0, -0.029, 0], 0.006, 0.058, 8, FRENTE);

  const m = l.malhas()[0]!;
  m.name = sinal === 1 ? 'Dedo direito' : 'Dedo esquerdo';
  m.position.set(sinal * 0.066, 0.125, 0);
  return m;
}

function garraRobo(
  cor: Tom,
  claro: Tom,
): { garra: THREE.Group; dedos: THREE.Mesh[] } {
  const l = new Lote();

  eixoRobo(l, cor, 0.041, 0.051, 14);

  l.torno(escuroRobo, ZERO, [
    [0.014, 0.033],
    [0.025, 0.041],
    [0.051, 0.037],
    [0.06, 0.031],
    [0.067, 0.03],
  ], 14);

  l.cil(acoRobo, [0, 0.052, 0], 0.039, 0.009, 14);

  l.caixa(cor, [0, 0.072, 0], 0.183, 0.029, 0.064, 0.012, 0.004, 2);
  l.caixa(escuroRobo, [0, 0.087, 0], 0.177, 0.014, 0.048, 0.007);
  l.caixa(acoRobo, [0, 0.093, 0], 0.167, 0.009, 0.022, 0.004);

  for (const s of [-1, 1]) {
    l.caixa(claro, [s * 0.086, 0.076, 0], 0.014, 0.032, 0.061, 0.005);
    l.cil(motorRobo, [s * 0.068, 0.071, 0.034], 0.005, 0.008, 6, FRENTE);
  }

  const garra = l.grupo('Punho e garra');
  const dedos = [dedoRobo(1), dedoRobo(-1)];
  garra.add(...dedos);

  return { garra, dedos };
}

export function pecasBraco(
  cor: THREE.Material,
  claro: THREE.Material,
): {
  giro: THREE.Group;
  a: THREE.Group;
  b: THREE.Group;
  garra: THREE.Group;
  dedos: THREE.Mesh[];
} {
  const pintura = tinta(cor);
  const carenagem = tinta(claro);

  const giro = pedestalRobo(pintura, carenagem);

  const a = segmentoRobo(
    0.46,
    0.059,
    0.084,
    0.071,
    0.057,
    pintura,
    carenagem,
    'Braço superior',
  );

  const b = segmentoRobo(
    0.42,
    0.049,
    0.071,
    0.051,
    0.041,
    pintura,
    carenagem,
    'Antebraço',
  );

  const { garra, dedos } = garraRobo(pintura, carenagem);

  return { giro, a, b, garra, dedos };
}
