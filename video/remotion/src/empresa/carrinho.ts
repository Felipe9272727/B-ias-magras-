// carrinho.ts
import * as THREE from 'three';
import {COR, MARCAS, NOME, pinta, rnd} from './base';
import type {Marca, Vec} from './base';
import {emblema} from './roupa';

const PI = Math.PI;
const TAU = PI * 2;

type UV = [number, number];
type Perfil = [number, number];
type Estado = {
  x: number;
  z: number;
  y?: number;
  gira?: number;
  aceso?: number;
  e?: number;
};

const soma = (a: Vec, b: Vec): Vec =>
  [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

const sub = (a: Vec, b: Vec): Vec =>
  [a[0] - b[0], a[1] - b[1], a[2] - b[2]];

const mul = (a: Vec, k: number): Vec =>
  [a[0] * k, a[1] * k, a[2] * k];

const cruz = (a: Vec, b: Vec): Vec => [
  a[1] * b[2] - a[2] * b[1],
  a[2] * b[0] - a[0] * b[2],
  a[0] * b[1] - a[1] * b[0]
];

const norma = (a: Vec): Vec =>
  mul(a, 1 / (Math.hypot(a[0], a[1], a[2]) || 1));

function base(eixo: Vec): [Vec, Vec, Vec] {
  const w = norma(eixo);
  const u = norma(
    Math.abs(w[1]) < 0.9
      ? cruz([0, 1, 0], w)
      : cruz(w, [0, 0, 1])
  );
  return [u, cruz(w, u), w];
}

// Cada lote já nasce como uma geometria única, sem índices.
class Lote {
  private p: number[] = [];
  private n: number[] = [];
  private t: number[] = [];
  private c: number[] = [];
  private tinta = new THREE.Color();

  tri(
    cor: string,
    a: Vec,
    b: Vec,
    c: Vec,
    ua: UV = [0, 0],
    ub: UV = [1, 0],
    uc: UV = [1, 1],
    normais?: [Vec, Vec, Vec]
  ) {
    const normal = normais
      ? undefined
      : norma(cruz(sub(b, a), sub(c, a)));

    this.p.push(...a, ...b, ...c);

    if (normais) {
      this.n.push(...normais[0], ...normais[1], ...normais[2]);
    } else if (normal) {
      this.n.push(...normal, ...normal, ...normal);
    }

    this.t.push(...ua, ...ub, ...uc);
    const {r, g, b: azul} = this.tinta.set(cor);
    this.c.push(r, g, azul, r, g, azul, r, g, azul);
  }

  quad(
    cor: string,
    a: Vec,
    b: Vec,
    c: Vec,
    d: Vec,
    u0 = 0,
    v0 = 0,
    u1 = 1,
    v1 = 1
  ) {
    this.tri(cor, a, b, c, [u0, v0], [u1, v0], [u1, v1]);
    this.tri(cor, a, c, d, [u0, v0], [u1, v1], [u0, v1]);
  }

  geometria(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.t, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.computeBoundingBox();
    g.computeBoundingSphere();
    return g;
  }
}

function viga(
  l: Lote,
  cor: string,
  a: Vec,
  b: Vec,
  largura: number,
  espessura = largura
) {
  const [u, v] = base(sub(b, a));
  const x = mul(u, largura / 2);
  const y = mul(v, espessura / 2);

  const cantos = (p: Vec): Vec[] => [
    sub(sub(p, x), y),
    sub(soma(p, x), y),
    soma(soma(p, x), y),
    soma(sub(p, x), y)
  ];

  const A = cantos(a);
  const B = cantos(b);

  for (let i = 0; i < 4; i++) {
    const j = (i + 1) % 4;
    l.quad(cor, A[i], A[j], B[j], B[i]);
  }

  l.quad(cor, A[3], A[2], A[1], A[0]);
  l.quad(cor, B[0], B[1], B[2], B[3]);
}

function bloco(
  l: Lote,
  cor: string,
  x: number,
  y: number,
  z: number,
  largura: number,
  altura: number,
  fundo: number
) {
  viga(
    l, cor,
    [x, y - altura / 2, z],
    [x, y + altura / 2, z],
    largura, fundo
  );
}

// Perfil de revolução em torno de um eixo arbitrário.
function giro(
  l: Lote,
  origem: Vec,
  eixo: Vec,
  lados: number,
  perfil: Perfil[],
  cores: string[],
  suave = false
) {
  const [u, v, w] = base(eixo);
  const raios: Vec[] = [];

  for (let j = 0; j < lados; j++) {
    const a = TAU * j / lados;
    raios.push(soma(mul(u, Math.cos(a)), mul(v, Math.sin(a))));
  }

  const pontos = perfil.map(([h, r]) =>
    raios.map(dir => soma(soma(origem, mul(w, h)), mul(dir, r)))
  );

  const tangente = (i: number, faixa: number): Perfil => {
    let a = faixa;
    let b = faixa + 1;

    if (suave) {
      a = Math.max(0, i - 1);
      b = Math.min(perfil.length - 1, i + 1);
    }

    return [
      perfil[b][0] - perfil[a][0],
      perfil[b][1] - perfil[a][1]
    ];
  };

  const normal = (i: number, j: number, faixa: number): Vec => {
    const [dh, dr] = tangente(i, faixa);
    return norma(sub(mul(raios[j], dh), mul(w, dr)));
  };

  for (let i = 0; i < perfil.length - 1; i++) {
    const cor = cores[Math.min(i, cores.length - 1)];

    for (let j = 0; j < lados; j++) {
      const k = (j + 1) % lados;
      const a = pontos[i][j];
      const b = pontos[i][k];
      const c = pontos[i + 1][k];
      const d = pontos[i + 1][j];

      const na = normal(i, j, i);
      const nb = normal(i, k, i);
      const nc = normal(i + 1, k, i);
      const nd = normal(i + 1, j, i);

      if (perfil[i][1] > 0) {
        l.tri(cor, a, b, c, [0, 0], [1, 0], [1, 1], [na, nb, nc]);
      }

      if (perfil[i + 1][1] > 0) {
        l.tri(cor, a, c, d, [0, 0], [1, 1], [0, 1], [na, nc, nd]);
      }
    }
  }
}

function tubo(
  l: Lote,
  cor: string,
  a: Vec,
  b: Vec,
  raio: number,
  lados = 6,
  tampas = false
) {
  const eixo = sub(b, a);
  const h = Math.hypot(...eixo);
  if (h < 0.000001) return;

  const perfil: Perfil[] = tampas
    ? [[0, 0], [0, raio], [h, raio], [h, 0]]
    : [[0, raio], [h, raio]];

  giro(l, a, eixo, lados, perfil, [cor]);
}

function caminho(
  l: Lote,
  cor: string,
  pontos: Vec[],
  raio: number,
  lados = 5
) {
  for (let i = 1; i < pontos.length; i++) {
    tubo(l, cor, pontos[i - 1], pontos[i], raio, lados);
  }
}

// Chapa dobrada com cantos arredondados e dois chanfros.
function gabinete(
  l: Lote,
  cor: string,
  x: number,
  y: number,
  z: number,
  largura: number,
  altura: number,
  fundo: number,
  raio: number,
  chanfro: number
) {
  const anel = (h: number, recuo: number): Vec[] => {
    const p: Vec[] = [];

    for (let i = 0; i < 4; i++) {
      const sx = i === 0 || i === 3 ? 1 : -1;
      const sz = i < 2 ? -1 : 1;
      const cx = x + sx * (largura / 2 - raio);
      const cz = z + sz * (fundo / 2 - raio);

      for (let j = 0; j < 3; j++) {
        const a = i * PI / 2 + j * PI / 4;
        p.push([
          cx + (raio - recuo) * Math.cos(a),
          h,
          cz - (raio - recuo) * Math.sin(a)
        ]);
      }
    }

    return p;
  };

  const baixo = y - altura / 2;
  const alto = y + altura / 2;

  const aneis = [
    anel(baixo, chanfro),
    anel(baixo + chanfro, 0),
    anel(alto - chanfro, 0),
    anel(alto, chanfro)
  ];

  for (let k = 0; k < 3; k++) {
    const A = aneis[k];
    const B = aneis[k + 1];

    for (let i = 0; i < A.length; i++) {
      const j = (i + 1) % A.length;
      l.quad(cor, A[i], A[j], B[j], B[i]);
    }
  }

  const A = aneis[0];
  const B = aneis[3];

  for (let i = 1; i < A.length - 1; i++) {
    l.tri(cor, A[0], A[i + 1], A[i]);
    l.tri(cor, B[0], B[i], B[i + 1]);
  }
}

function texturaToldo(q: Marca): THREE.Texture {
  const t = pinta(512, 1024, c => {
    const w = 512;
    const h = 1024;

    for (let i = 0; i < 2; i++) {
      const x = i * 256;
      c.fillStyle = i === 0 ? COR[q] : '#f2e7cb';
      c.fillRect(x, 0, 256, h);

      const dobra = c.createLinearGradient(x, 0, x + 256, 0);
      dobra.addColorStop(0, 'rgba(35,20,24,.22)');
      dobra.addColorStop(0.035, 'rgba(255,255,255,.13)');
      dobra.addColorStop(0.35, 'rgba(255,255,255,.035)');
      dobra.addColorStop(0.8, 'rgba(0,0,0,.015)');
      dobra.addColorStop(1, 'rgba(47,27,20,.15)');
      c.fillStyle = dobra;
      c.fillRect(x, 0, 256, h);

      c.fillStyle = 'rgba(255,255,255,.19)';
      c.fillRect(x + 5, 0, 2, h);
      c.fillStyle = 'rgba(25,17,18,.16)';
      c.fillRect(x + 249, 0, 2, h);
    }

    for (let i = 0; i < 2900; i++) {
      c.fillStyle = i % 2
        ? 'rgba(31,23,19,.046)'
        : 'rgba(255,255,255,.065)';
      c.fillRect(rnd(i + 701) * w, rnd(i + 3401) * h, 1.5, 3);
    }

    const sombra = c.createLinearGradient(0, 710, 0, 1010);
    sombra.addColorStop(0, 'rgba(30,16,14,.32)');
    sombra.addColorStop(0.14, 'rgba(30,16,14,.07)');
    sombra.addColorStop(0.8, 'rgba(30,16,14,0)');
    sombra.addColorStop(1, 'rgba(30,16,14,.11)');
    c.fillStyle = sombra;
    c.fillRect(0, 710, w, 314);

    c.fillStyle = 'rgba(45,26,24,.26)';
    c.fillRect(0, 720, w, 7);
    c.fillStyle = 'rgba(255,246,218,.52)';
    c.fillRect(0, 729, w, 3);

    const onda = (deslocamento: number) => {
      c.beginPath();
      c.moveTo(0, 901 + deslocamento);

      for (let i = 0; i < 2; i++) {
        const x = i * 256;
        c.bezierCurveTo(
          x + 28, 1023 + deslocamento,
          x + 228, 1023 + deslocamento,
          x + 256, 901 + deslocamento
        );
      }
    };

    onda(0);
    c.lineTo(w, h);
    c.lineTo(0, h);
    c.closePath();
    c.save();
    c.clip();
    c.clearRect(0, 0, w, h);
    c.restore();

    onda(-10);
    c.strokeStyle = '#e5cda0';
    c.lineWidth = 10;
    c.stroke();

    onda(-22);
    c.strokeStyle = 'rgba(64,39,26,.38)';
    c.lineWidth = 2;
    c.setLineDash([7, 5]);
    c.stroke();
    c.setLineDash([]);

    c.fillStyle = 'rgba(255,255,255,.17)';
    c.fillRect(0, 15, w, 4);
  }, true);

  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.ClampToEdgeWrapping;
  t.anisotropy = 4;
  t.needsUpdate = true;
  return t;
}

function texturaPlaca(q: Marca): THREE.Texture {
  return pinta(1024, 416, c => {
    const fundo = c.createLinearGradient(0, 0, 0, 416);
    fundo.addColorStop(0, '#282731');
    fundo.addColorStop(0.55, '#171720');
    fundo.addColorStop(1, '#101119');
    c.fillStyle = fundo;
    c.fillRect(0, 0, 1024, 416);

    c.strokeStyle = COR[q];
    c.lineWidth = 9;
    c.strokeRect(15, 15, 994, 386);
    c.strokeStyle = 'rgba(244,231,200,.52)';
    c.lineWidth = 2;
    c.strokeRect(29, 29, 966, 358);

    c.fillStyle = '#101119';
    c.beginPath();
    c.arc(211, 208, 158, 0, TAU);
    c.fill();

    c.strokeStyle = COR[q];
    c.lineWidth = 4;
    c.stroke();

    emblema(c, q, 211, 208, 116, COR[q], 0.17);

    c.textAlign = 'left';
    c.textBaseline = 'middle';
    c.font = '900 143px Poppins';
    c.fillStyle = '#fff1d5';
    c.fillText(NOME[q], 404, 151, 565);

    c.font = '800 90px Poppins';
    c.fillStyle = COR[q];
    c.fillText('BURGER', 410, 276, 530);

    c.fillStyle = '#d9c9a9';
    c.fillRect(411, 341, 526, 3);

    for (const x of [45, 979]) {
      for (const y of [45, 371]) {
        c.fillStyle = '#080b10';
        c.beginPath();
        c.arc(x + 2, y + 3, 10, 0, TAU);
        c.fill();

        c.fillStyle = '#b8b8ae';
        c.beginPath();
        c.arc(x, y, 8, 0, TAU);
        c.fill();

        c.strokeStyle = '#44464b';
        c.lineWidth = 3;
        c.beginPath();
        c.moveTo(x - 4, y + 4);
        c.lineTo(x + 4, y - 4);
        c.stroke();
      }
    }

    for (let i = 0; i < 900; i++) {
      c.fillStyle = 'rgba(255,245,216,.045)';
      c.fillRect(rnd(1100 + i) * 1024, rnd(9200 + i) * 416, 2, 1);
    }
  });
}

// Atlas compartilhado pelas portas, pelo cesto e pela chapa.
function texturaOficina(): THREE.Texture {
  return pinta(1024, 1024, c => {
    c.clearRect(0, 0, 1024, 1024);

    const inox = c.createLinearGradient(0, 0, 512, 420);
    inox.addColorStop(0, '#b2b5b6');
    inox.addColorStop(0.32, '#e3e2da');
    inox.addColorStop(0.58, '#b7bfc0');
    inox.addColorStop(1, '#868f95');

    c.fillStyle = inox;
    c.fillRect(0, 0, 512, 488);

    for (let i = 0; i < 620; i++) {
      c.fillStyle = i % 2
        ? 'rgba(255,255,255,.07)'
        : 'rgba(30,37,42,.045)';
      c.fillRect(
        rnd(3300 + i) * 90,
        rnd(5100 + i) * 488,
        390 + rnd(6400 + i) * 34,
        0.7
      );
    }

    c.strokeStyle = 'rgba(46,56,61,.55)';
    c.lineWidth = 4;
    c.strokeRect(19, 19, 474, 450);
    c.strokeStyle = 'rgba(255,255,255,.7)';
    c.lineWidth = 3;
    c.strokeRect(23, 23, 466, 442);

    for (let i = 0; i < 5; i++) {
      const y = 305 + i * 24;
      c.fillStyle = '#474f54';
      c.fillRect(105, y, 302, 10);
      c.fillStyle = '#777f81';
      c.fillRect(109, y + 7, 294, 5);
      c.fillStyle = '#e1e0d6';
      c.fillRect(105, y - 3, 302, 3);
    }

    for (const x of [40, 472]) {
      for (const y of [42, 446]) {
        c.fillStyle = '#676b6d';
        c.beginPath();
        c.arc(x, y, 6, 0, TAU);
        c.fill();
        c.fillStyle = '#eae6d9';
        c.fillRect(x - 3, y - 4, 5, 3);
      }
    }

    c.save();
    c.beginPath();
    c.rect(544, 0, 480, 488);
    c.clip();

    for (let i = -500; i < 1030; i += 42) {
      for (const sentido of [-1, 1]) {
        c.strokeStyle = '#959fa1';
        c.lineWidth = 9;
        c.beginPath();
        c.moveTo(544 + i, 0);
        c.lineTo(544 + i + sentido * 488, 488);
        c.stroke();

        c.strokeStyle = '#e5e3d8';
        c.lineWidth = 3;
        c.beginPath();
        c.moveTo(543 + i, 0);
        c.lineTo(543 + i + sentido * 488, 488);
        c.stroke();
      }
    }
    c.restore();

    const ferro = c.createRadialGradient(500, 760, 10, 500, 760, 570);
    ferro.addColorStop(0, '#514a40');
    ferro.addColorStop(0.55, '#393b39');
    ferro.addColorStop(1, '#22282b');

    c.fillStyle = ferro;
    c.fillRect(0, 512, 1024, 512);

    for (let i = 0; i < 2200; i++) {
      const x = rnd(i + 201) * 1024;
      const y = 518 + rnd(i + 3501) * 500;
      c.fillStyle = i % 3
        ? 'rgba(8,9,8,.15)'
        : 'rgba(245,211,142,.13)';
      c.fillRect(x, y, 1 + rnd(i + 101) * 5, 1.5);
    }

    for (let i = 0; i < 65; i++) {
      const x = rnd(i + 7800) * 1000;
      const y = 536 + rnd(i + 510) * 440;

      c.strokeStyle = 'rgba(225,219,192,.09)';
      c.lineWidth = 1.5;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x - 35 - rnd(80 + i) * 160, y + 9);
      c.stroke();
    }
  });
}

function texturaVidro(): THREE.Texture {
  return pinta(512, 256, c => {
    const g = c.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0, 'rgba(215,247,255,.56)');
    g.addColorStop(0.17, 'rgba(182,226,230,.22)');
    g.addColorStop(0.7, 'rgba(155,195,204,.12)');
    g.addColorStop(1, 'rgba(125,170,182,.36)');

    c.fillStyle = g;
    c.fillRect(0, 0, 512, 256);

    for (const [x, w] of [[13, 43], [68, 9], [382, 21]]) {
      c.fillStyle = 'rgba(248,255,255,.24)';
      c.beginPath();
      c.moveTo(x, 256);
      c.lineTo(x + w, 256);
      c.lineTo(x + w + 133, 0);
      c.lineTo(x + 133, 0);
      c.closePath();
      c.fill();
    }

    c.fillStyle = 'rgba(236,255,255,.42)';
    c.fillRect(0, 0, 512, 4);
  });
}

const INOX = '#c3c8c9';
const CLARO = '#e2e1d8';
const ACO = '#818c94';
const CHUMBO = '#48535c';
const PRETO = '#191d21';
const BORRACHA = '#222428';
const LAT = '#ca9e53';
const BRANCO = '#ffffff';

function rodas(metal: Lote, objetos: Lote) {
  const x = -0.278;
  const y = 0.286;

  tubo(metal, CHUMBO, [x, y, -0.423], [x, y, 0.423], 0.018, 8);

  for (const s of [-1, 1]) {
    const z = s * 0.389;
    const centro: Vec = [x, y, z];

    bloco(metal, CHUMBO, x, 0.303, s * 0.285, 0.099, 0.062, 0.065);

    giro(
      objetos, centro, [0, 0, 1], 24,
      [
        [-0.014, 0.244],
        [-0.023, 0.261],
        [-0.016, 0.280],
        [0, 0.286],
        [0.016, 0.280],
        [0.023, 0.261],
        [0.014, 0.244]
      ],
      ['#292a2c', '#242528', '#16191b', '#16191b', '#242528', '#292a2c'],
      true
    );

    giro(
      metal, centro, [0, 0, 1], 24,
      [
        [0.017, 0.249],
        [0.013, 0.230],
        [-0.013, 0.230],
        [-0.017, 0.249]
      ],
      [CLARO, ACO, INOX]
    );

    for (let i = 0; i < 16; i++) {
      const a = TAU * i / 16;
      const b = a + (i % 2 === 0 ? 0.41 : -0.41);

      tubo(
        metal,
        i % 2 === 0 ? INOX : ACO,
        [
          x + Math.cos(b) * 0.031,
          y + Math.sin(b) * 0.031,
          z + (i % 2 === 0 ? 0.022 : -0.022)
        ],
        [
          x + Math.cos(a) * 0.234,
          y + Math.sin(a) * 0.234,
          z
        ],
        0.0026, 3
      );
    }

    giro(
      metal, centro, [0, 0, s], 8,
      [
        [-0.033, 0.039],
        [0, 0.027],
        [0.033, 0.039],
        [0.033, 0]
      ],
      [ACO, INOX, CLARO]
    );

    giro(
      metal, centro, [0, 0, s], 6,
      [[0.034, 0.018], [0.047, 0.018], [0.047, 0]],
      [CHUMBO, INOX]
    );
  }
}

function portas(metal: Lote, objetos: Lote, oficina: Lote) {
  const porta = (
    origem: Vec,
    direita: Vec,
    frente: Vec,
    largura: number,
    altura: number,
    lado: number
  ) => {
    const p = (x: number, y: number, z: number): Vec =>
      soma(
        soma(origem, mul(direita, x)),
        soma([0, y, 0], mul(frente, z))
      );

    const caixaLocal = (
      lote: Lote,
      cor: string,
      x: number,
      y: number,
      z: number,
      w: number,
      h: number,
      d: number
    ) => {
      const centro = p(x, y, z);
      const lateral = Math.abs(frente[0]) > 0.5;

      bloco(
        lote, cor, ...centro,
        lateral ? d : w,
        h,
        lateral ? w : d
      );
    };

    caixaLocal(objetos, PRETO, 0, 0, 0.006, largura, altura, 0.012);
    caixaLocal(
      metal, ACO, 0, 0, 0.016,
      largura - 0.017, altura - 0.017, 0.013
    );

    const w = largura / 2 - 0.014;
    const h = altura / 2 - 0.014;

    oficina.quad(
      BRANCO,
      p(-w, -h, 0.027),
      p(w, -h, 0.027),
      p(w, h, 0.027),
      p(-w, h, 0.027),
      0.004, 0.528, 0.496, 0.996
    );

    const hx = lado * (largura * 0.24);
    const hy = altura * 0.23;

    for (const s of [-1, 1]) {
      caixaLocal(metal, CHUMBO, hx + s * 0.049, hy, 0.041, 0.015, 0.019, 0.03);
      caixaLocal(
        metal, INOX,
        -lado * (largura / 2 - 0.014), s * altura * 0.294,
        0.034, 0.025, 0.054, 0.014
      );
    }

    caixaLocal(metal, CLARO, hx, hy, 0.058, 0.114, 0.018, 0.016);
  };

  porta([-0.28, 0.56, -0.32], [-1, 0, 0], [0, 0, -1], 0.514, 0.382, -1);
  porta([0.28, 0.56, -0.32], [-1, 0, 0], [0, 0, -1], 0.514, 0.382, 1);
  porta([0.6, 0.565, 0], [0, 0, -1], [1, 0, 0], 0.493, 0.38, 1);
}

function estruturaInferior(metal: Lote, objetos: Lote) {
  // Sapata dianteira e suporte do reservatório.
  bloco(metal, CHUMBO, 0.475, 0.284, 0, 0.11, 0.032, 0.22);
  bloco(metal, ACO, 0.475, 0.153, 0, 0.046, 0.258, 0.055);
  bloco(metal, INOX, 0.475, 0.035, 0, 0.07, 0.035, 0.274);
  bloco(objetos, BORRACHA, 0.475, 0.012, 0, 0.082, 0.024, 0.29);

  bloco(metal, CHUMBO, 0.135, 0.038, 0.096, 0.278, 0.018, 0.245);

  for (const x of [0.015, 0.255]) {
    bloco(metal, ACO, x, 0.168, 0.003, 0.021, 0.258, 0.023);
  }

  const centro: Vec = [0.135, 0, 0.099];

  giro(
    objetos, centro, [0, 1, 0], 12,
    [
      [0.047, 0.072],
      [0.064, 0.099],
      [0.087, 0.109],
      [0.176, 0.109],
      [0.205, 0.098],
      [0.224, 0.069],
      [0.232, 0.035],
      [0.232, 0]
    ],
    ['#354951', '#53707b', '#60818a', '#587985', '#6c8c93', '#64848d', '#48626b'],
    true
  );

  giro(
    metal, centro, [0, 1, 0], 12,
    [[0.125, 0.111], [0.136, 0.111]],
    ['#92a5a6']
  );

  giro(
    metal, centro, [0, 1, 0], 8,
    [[0.229, 0.024], [0.251, 0.024], [0.251, 0]],
    [LAT, '#e3be78']
  );

  tubo(metal, LAT, [0.135, 0.249, 0.099], [0.184, 0.249, 0.099], 0.009, 6);
  tubo(objetos, '#b44b36', [0.135, 0.258, 0.099], [0.135, 0.27, 0.099], 0.022, 6, true);

  caminho(
    objetos, '#302c2a',
    [
      [0.181, 0.249, 0.099],
      [0.239, 0.231, 0.162],
      [0.282, 0.181, 0.18],
      [0.321, 0.171, 0.181],
      [0.352, 0.192, 0.177],
      [0.365, 0.235, 0.166],
      [0.365, 0.306, 0.156]
    ],
    0.008, 5
  );

  // Barra de empurrar com luva de borracha.
  for (const s of [-1, 1]) {
    const z = s * 0.258;

    bloco(metal, CHUMBO, -0.605, 0.705, z, 0.034, 0.086, 0.06);

    tubo(metal, INOX, [-0.614, 0.703, z], [-0.765, 0.867, z], 0.017, 6);
    tubo(metal, INOX, [-0.765, 0.867, z], [-0.831, 0.88, z], 0.017, 6);

    giro(
      metal, [-0.831, 0.88, 0], [0, 0, s], 6,
      [[0.223, 0.025], [0.265, 0.025], [0.265, 0]],
      [INOX, ACO]
    );
  }

  tubo(objetos, BORRACHA, [-0.831, 0.88, -0.228], [-0.831, 0.88, 0.228], 0.024, 8);
}

function toldo(pano: Lote, metal: Lote) {
  const x = 0.765;
  const z = 0.485;
  const topo = 2.202;
  const beiral = 1.993;
  const fim = 1.825;

  for (const s of [-1, 1]) {
    const X = s * x;
    const Z = s * z;

    const a: Vec = [-X, beiral, Z];
    const b: Vec = [X, beiral, Z];
    const c: Vec = [X, topo, 0];
    const d: Vec = [-X, topo, 0];

    pano.quad(BRANCO, a, b, c, d, 0, 0.315, 5, 0.992);

    const baixo = (p: Vec): Vec => [p[0], p[1] - 0.006, p[2]];

    pano.quad(
      '#d4cfc1',
      baixo(b), baixo(a), baixo(d), baixo(c),
      5, 0.315, 0, 0.992
    );

    const aba = (
      p: Vec,
      q: Vec,
      recuo: Vec,
      repeticoes: number
    ) => {
      const A: Vec = [p[0], fim, p[2]];
      const B: Vec = [q[0], fim, q[2]];

      pano.quad(BRANCO, A, B, q, p, 0, 0, repeticoes, 0.30);
      pano.quad(
        '#d6d0c3',
        soma(B, recuo), soma(A, recuo),
        soma(p, recuo), soma(q, recuo),
        repeticoes, 0, 0, 0.30
      );
    };

    aba(a, b, [0, 0, -s * 0.006], 5);

    const l: Vec = [X, beiral, Z];
    const r: Vec = [X, beiral, -Z];
    const p: Vec = [X, topo, 0];

    pano.tri(BRANCO, l, r, p, [0, 0.315], [3, 0.315], [1.5, 0.992]);

    const recuo: Vec = [-s * 0.006, 0, 0];

    pano.tri(
      '#d6d0c3',
      soma(r, recuo), soma(l, recuo), soma(p, recuo),
      [3, 0.315], [0, 0.315], [1.5, 0.992]
    );

    aba(l, r, recuo, 3);

    // Longarinas, tesouras e mãos-francesas.
    bloco(metal, ACO, 0, 2.031, s * 0.31, 1.358, 0.029, 0.027);
    bloco(metal, INOX, s * 0.578, 2.021, 0, 0.027, 0.027, 0.824);

    for (const t of [-1, 1]) {
      const px = s * 0.578;
      const pz = t * 0.301;

      bloco(metal, INOX, px, 1.448, pz, 0.033, 1.166, 0.033);
      bloco(metal, CHUMBO, px, 0.9, pz, 0.052, 0.061, 0.052);
      bloco(metal, ACO, px, 1.997, pz, 0.045, 0.062, 0.045);

      viga(
        metal, ACO,
        [px, 1.84, pz],
        [px - s * 0.17, 2.022, pz],
        0.018
      );

      viga(
        metal, INOX,
        [px, 1.996, t * 0.451],
        [px, 2.179, 0],
        0.022
      );
    }
  }

  bloco(metal, ACO, 0, 2.175, 0, 1.449, 0.022, 0.023);
}

function iluminacao(lamp: Lote, objetos: Lote, metal: Lote) {
  for (const s of [-1, 1]) {
    const z = s * 0.349;

    const pontos: Vec[] = [];

    for (let i = 0; i <= 6; i++) {
      const u = i / 6;
      const x = -0.637 + 1.274 * u;
      const y = 1.958 - 0.151 * 4 * u * (1 - u);
      pontos.push([x, y, z]);
    }

    caminho(objetos, '#29282a', pontos, 0.0051, 4);

    for (let i = 1; i < pontos.length - 1; i++) {
      const [x, y] = pontos[i];

      tubo(
        objetos, '#302e2d',
        [x, y - 0.039, z],
        [x, y + 0.002, z],
        0.017, 6
      );

      tubo(
        metal, LAT,
        [x, y - 0.045, z],
        [x, y - 0.033, z],
        0.018, 5
      );

      giro(
        lamp, [x, y - 0.078, z], [0, 1, 0], 8,
        [
          [-0.036, 0],
          [-0.024, 0.027],
          [0, 0.036],
          [0.024, 0.026],
          [0.037, 0]
        ],
        ['#f1e9d9', '#fffaf0', BRANCO, '#fff0dd'],
        true
      );
    }
  }
}

function chapa(metal: Lote, objetos: Lote, oficina: Lote) {
  const x = 0.108;
  const z = -0.045;

  bloco(metal, ACO, x, 0.886, z, 0.661, 0.034, 0.438);
  bloco(objetos, '#2c3030', x, 0.909, z, 0.642, 0.023, 0.418);

  oficina.quad(
    BRANCO,
    [-0.206, 0.925, 0.157],
    [0.422, 0.925, 0.157],
    [0.422, 0.925, -0.247],
    [-0.206, 0.925, -0.247],
    0.005, 0.008, 0.995, 0.493
  );

  bloco(metal, INOX, x, 0.949, 0.168, 0.661, 0.079, 0.014);

  for (const s of [-1, 1]) {
    bloco(metal, INOX, x + s * 0.324, 0.936, z, 0.014, 0.059, 0.421);
  }

  // Dois hambúrgueres e pão tostando.
  for (const [px, pz] of [[-0.093, -0.066], [0.091, 0.036]]) {
    giro(
      objetos, [px, 0.926, pz], [0, 1, 0], 12,
      [
        [0, 0.06],
        [0.009, 0.069],
        [0.027, 0.065],
        [0.031, 0]
      ],
      ['#532d20', '#77422a', '#905233']
    );

    for (let i = -1; i <= 1; i++) {
      const dz = i * 0.023;

      objetos.quad(
        '#55321e',
        [px - 0.042, 0.962, pz + dz + 0.006],
        [px + 0.042, 0.962, pz + dz - 0.009],
        [px + 0.042, 0.962, pz + dz - 0.015],
        [px - 0.042, 0.962, pz + dz]
      );
    }
  }

  for (const pz of [-0.125, 0.041]) {
    giro(
      objetos, [0.287, 0.926, pz], [0, 1, 0], 10,
      [
        [0, 0.063],
        [0.012, 0.072],
        [0.03, 0.066],
        [0.047, 0.043],
        [0.051, 0]
      ],
      ['#955329', '#c77e39', '#dc9c4f', '#e1ac63'],
      true
    );
  }

  // Espátula na beirada de serviço.
  bloco(metal, CLARO, 0.084, 0.934, -0.157, 0.088, 0.006, 0.098);

  viga(
    metal, INOX,
    [0.084, 0.936, -0.202],
    [0.084, 0.965, -0.261],
    0.025, 0.008
  );

  viga(
    objetos, '#49372b',
    [0.084, 0.965, -0.258],
    [0.084, 1.001, -0.361],
    0.031, 0.023
  );
}

function protetor(metal: Lote, vidro: Lote) {
  const a = -0.244;
  const b = 0.457;
  const y0 = 0.884;
  const y1 = 1.191;
  const z0 = 0.272;
  const z1 = 0.235;

  const A: Vec = [a, y0, z0];
  const B: Vec = [b, y0, z0];
  const C: Vec = [b, y1, z1];
  const D: Vec = [a, y1, z1];

  vidro.quad(BRANCO, A, B, C, D);

  const dentro = (p: Vec): Vec => [p[0], p[1], p[2] - 0.006];

  vidro.quad(BRANCO, dentro(B), dentro(A), dentro(D), dentro(C));

  viga(metal, INOX, A, D, 0.017);
  viga(metal, INOX, B, C, 0.017);
  viga(metal, ACO, A, B, 0.019);
  viga(metal, CLARO, D, C, 0.019);

  for (const s of [-1, 1]) {
    const x = s === 1 ? b : a;
    const p: Vec = [x, y0, z0];
    const q: Vec = [x, y0, 0.015];
    const r: Vec = [x, y1, 0.015];
    const t: Vec = [x, y1, z1];
    const recuo: Vec = [-s * 0.006, 0, 0];

    if (s > 0) {
      vidro.quad(BRANCO, p, q, r, t);
      vidro.quad(
        BRANCO,
        soma(q, recuo), soma(p, recuo),
        soma(t, recuo), soma(r, recuo)
      );
    } else {
      vidro.quad(BRANCO, q, p, t, r);
      vidro.quad(
        BRANCO,
        soma(p, recuo), soma(q, recuo),
        soma(r, recuo), soma(t, recuo)
      );
    }

    viga(metal, INOX, t, r, 0.015);
    viga(metal, ACO, q, r, 0.014);
  }
}

function molhos(metal: Lote, objetos: Lote) {
  bloco(metal, ACO, -0.409, 0.884, 0.146, 0.286, 0.018, 0.131);
  bloco(metal, INOX, -0.409, 0.921, 0.206, 0.286, 0.065, 0.01);

  for (const s of [-1, 1]) {
    bloco(metal, INOX, -0.409 + s * 0.138, 0.921, 0.146, 0.01, 0.065, 0.121);
  }

  const cores = ['#c52b22', '#e9a827', '#eee3bd'];
  const alturas = [0.145, 0.16, 0.135];

  for (let i = 0; i < 3; i++) {
    const x = -0.502 + i * 0.092;
    const z = 0.145 + (i === 1 ? -0.009 : 0);
    const h = alturas[i];
    const origem: Vec = [x, 0.893, z];

    giro(
      objetos, origem, [0, 1, 0], 9,
      [
        [0, 0.031],
        [0.012, 0.038],
        [h - 0.024, 0.036],
        [h - 0.008, 0.029],
        [h, 0.021]
      ],
      [cores[i]],
      true
    );

    giro(
      objetos, origem, [0, 1, 0], 7,
      [
        [h - 0.002, 0.023],
        [h + 0.013, 0.023],
        [h + 0.016, 0.012],
        [h + 0.052, 0.004],
        [h + 0.052, 0]
      ],
      ['#e6ded0', '#f5eee0', '#fff2d7', '#e6d2a7']
    );
  }
}

function embalagens(lata: Lote, objetos: Lote) {
  const caixa = (
    x: number,
    y: number,
    z: number,
    giroY: number,
    cor: string
  ) => {
    const ponto = (dx: number, dy: number, dz: number): Vec => [
      x + dx * Math.cos(giroY) + dz * Math.sin(giroY),
      y + dy,
      z - dx * Math.sin(giroY) + dz * Math.cos(giroY)
    ];

    const nivel = (h: number, w: number, d: number): Vec[] => [
      ponto(-w, h, d),
      ponto(w, h, d),
      ponto(w, h, -d),
      ponto(-w, h, -d)
    ];

    const A = nivel(0, 0.092, 0.076);
    const B = nivel(0.026, 0.105, 0.088);
    const C = nivel(0.032, 0.105, 0.088);
    const D = nivel(0.065, 0.087, 0.071);

    for (let i = 0; i < 4; i++) {
      const j = (i + 1) % 4;

      objetos.quad('#b58d5e', A[i], A[j], B[j], B[i]);
      objetos.quad('#efe1bd', B[i], B[j], C[j], C[i]);
      objetos.quad(cor, C[i], C[j], D[j], D[i]);
    }

    objetos.quad('#e5c99d', D[0], D[1], D[2], D[3]);

    lata.quad(
      BRANCO,
      ponto(-0.023, 0.07, 0.067),
      ponto(0.023, 0.07, 0.067),
      ponto(0.023, 0.07, -0.067),
      ponto(-0.023, 0.07, -0.067)
    );

    lata.quad(
      BRANCO,
      ponto(-0.023, 0.033, 0.093),
      ponto(0.023, 0.033, 0.093),
      ponto(0.023, 0.066, 0.076),
      ponto(-0.023, 0.066, 0.076)
    );
  };

  for (let i = 0; i < 3; i++) {
    caixa(
      -0.409 + (rnd(150 + i) - 0.5) * 0.009,
      0.87 + i * 0.071,
      -0.128,
      (rnd(300 + i) - 0.5) * 0.13,
      i === 1 ? '#c9a374' : '#d4b283'
    );
  }
}

function cesto(metal: Lote, objetos: Lote, oficina: Lote) {
  const x = 0.531;
  const z = -0.043;
  const y = 0.879;

  const nivel = (h: number, w: number, d: number): Vec[] => [
    [x - w, y + h, z + d],
    [x + w, y + h, z + d],
    [x + w, y + h, z - d],
    [x - w, y + h, z - d]
  ];

  const A = nivel(0, 0.051, 0.084);
  const B = nivel(0.101, 0.068, 0.118);

  bloco(metal, ACO, x, y, z, 0.109, 0.013, 0.176);

  for (let i = 0; i < 4; i++) {
    const j = (i + 1) % 4;

    oficina.quad(
      BRANCO, A[i], A[j], B[j], B[i],
      0.535, 0.53, 0.995, 0.995
    );

    const interior = (p: Vec): Vec => [
      x + (p[0] - x) * 0.91,
      p[1],
      z + (p[2] - z) * 0.945
    ];

    oficina.quad(
      '#babfc0',
      interior(A[j]), interior(A[i]), interior(B[i]), interior(B[j]),
      0.535, 0.53, 0.995, 0.995
    );

    viga(metal, CLARO, B[i], B[j], 0.011);
  }

  viga(metal, INOX, [x, 0.972, -0.158], [x, 1.013, -0.236], 0.012);
  viga(objetos, BORRACHA, [x, 1.013, -0.23], [x, 1.048, -0.329], 0.023);

  for (let i = 0; i < 9; i++) {
    const px = x + (rnd(i + 30) - 0.5) * 0.083;
    const pz = z + (rnd(i + 90) - 0.5) * 0.141;
    const h = 0.048 + rnd(i + 50) * 0.048;

    viga(
      objetos,
      ['#e5a333', '#f2bf51', '#d68d25'][i % 3],
      [px, 0.934, pz],
      [
        px + (rnd(i + 190) - 0.5) * 0.039,
        0.96 + h,
        pz + (rnd(i + 240) - 0.5) * 0.05
      ],
      0.014, 0.015
    );
  }
}

export class Carrinhos {
  g = new THREE.Group();

  private I: THREE.InstancedMesh[] = [];

  private lata = new THREE.MeshStandardMaterial({
    roughness: 0.39,
    metalness: 0.29,
    vertexColors: true,
    side: THREE.FrontSide
  });

  private pano = new THREE.MeshStandardMaterial({
    roughness: 0.91,
    metalness: 0,
    vertexColors: true,
    alphaTest: 0.48,
    emissive: '#ffffff',
    emissiveIntensity: 0.075,
    side: THREE.FrontSide
  });

  private placa = new THREE.MeshStandardMaterial({
    roughness: 0.54,
    metalness: 0.12,
    vertexColors: true,
    emissive: '#ffffff',
    emissiveIntensity: 0.24,
    side: THREE.FrontSide
  });

  private lamp: THREE.InstancedMesh;

  private T = {} as Record<Marca, {
    pano: THREE.Texture;
    placa: THREE.Texture;
  }>;

  constructor(private n: number) {
    const lata = new Lote();
    const metal = new Lote();
    const objetos = new Lote();
    const pano = new Lote();
    const placa = new Lote();
    const oficina = new Lote();
    const vidro = new Lote();
    const lamp = new Lote();

    for (const q of MARCAS) {
      this.T[q] = {
        pano: texturaToldo(q),
        placa: texturaPlaca(q)
      };
    }

    this.pano.map = this.pano.emissiveMap = this.T.opus.pano;
    this.placa.map = this.placa.emissiveMap = this.T.opus.placa;

    const mMetal = new THREE.MeshStandardMaterial({
      roughness: 0.32,
      metalness: 0.61,
      vertexColors: true,
      side: THREE.FrontSide
    });

    const mObjetos = new THREE.MeshStandardMaterial({
      roughness: 0.72,
      metalness: 0.035,
      vertexColors: true,
      side: THREE.FrontSide
    });

    const mOficina = new THREE.MeshStandardMaterial({
      map: texturaOficina(),
      roughness: 0.46,
      metalness: 0.39,
      vertexColors: true,
      alphaTest: 0.42,
      side: THREE.FrontSide
    });

    const mVidro = new THREE.MeshStandardMaterial({
      map: texturaVidro(),
      color: '#d3eff2',
      roughness: 0.17,
      metalness: 0.11,
      vertexColors: true,
      transparent: true,
      opacity: 0.78,
      depthWrite: false,
      side: THREE.FrontSide
    });

    const mLamp = new THREE.MeshBasicMaterial({
      color: BRANCO,
      vertexColors: true,
      side: THREE.FrontSide
    });

    // Corpo de 1,20 × 0,52 × 0,64 m e balcão a 0,87 m.
    gabinete(
      lata, BRANCO,
      0, 0.56, 0,
      1.2, 0.52, 0.64,
      0.033, 0.009
    );

    bloco(metal, ACO, 0, 0.316, 0, 1.185, 0.029, 0.649);
    bloco(objetos, PRETO, 0, 0.822, 0, 1.241, 0.019, 0.681);

    gabinete(
      metal, INOX,
      0, 0.846, 0,
      1.3, 0.048, 0.74,
      0.024, 0.008
    );

    // Placa encaixada em uma moldura de inox.
    bloco(objetos, PRETO, 0.17, 0.616, 0.33, 0.82, 0.351, 0.019);
    bloco(metal, CLARO, 0.17, 0.616, 0.344, 0.807, 0.338, 0.012);

    placa.quad(
      BRANCO,
      [-0.227, 0.455, 0.355],
      [0.567, 0.455, 0.355],
      [0.567, 0.777, 0.355],
      [-0.227, 0.777, 0.355]
    );

    rodas(metal, objetos);
    portas(metal, objetos, oficina);
    estruturaInferior(metal, objetos);

    toldo(pano, metal);
    iluminacao(lamp, objetos, metal);

    chapa(metal, objetos, oficina);
    molhos(metal, objetos);
    embalagens(lata, objetos);
    cesto(metal, objetos, oficina);
    protetor(metal, vidro);

    const poe = (
      lote: Lote,
      material: THREE.Material,
      sombra = true
    ): THREE.InstancedMesh => {
      const I = new THREE.InstancedMesh(lote.geometria(), material, n);
      I.frustumCulled = false;
      I.castShadow = sombra;
      I.receiveShadow = sombra;
      I.instanceMatrix.setUsage(THREE.DynamicDrawUsage);

      this.g.add(I);
      this.I.push(I);
      return I;
    };

    poe(lata, this.lata);
    poe(metal, mMetal);
    poe(objetos, mObjetos);
    poe(pano, this.pano);
    poe(placa, this.placa);
    poe(oficina, mOficina);

    this.lamp = poe(lamp, mLamp, false);

    const protecao = poe(vidro, mVidro, false);
    protecao.renderOrder = 2;
  }

  /** Cada carrinho recebe posição, giro, escala e intensidade. Null esconde. */
  aplica(q: Marca, f: (i: number) => Estado | null) {
    this.lata.color.set(COR[q]).multiplyScalar(0.5);

    this.pano.map = this.pano.emissiveMap = this.T[q].pano;
    this.placa.map = this.placa.emissiveMap = this.T[q].placa;

    const O = new THREE.Object3D();
    const C = new THREE.Color();

    for (let i = 0; i < this.n; i++) {
      const d = f(i);

      O.position.set(d?.x ?? 0, d?.y ?? 0, d?.z ?? 0);
      O.rotation.y = d?.gira ?? 0;
      O.scale.setScalar(d ? Math.max(0.0001, d.e ?? 1) : 0.0001);
      O.updateMatrix();

      for (const I of this.I) {
        I.setMatrixAt(i, O.matrix);
      }

      this.lamp.setColorAt(
        i,
        C.set('#ffcf86').multiplyScalar(0.06 + 2.2 * (d?.aceso ?? 1))
      );
    }

    for (const I of this.I) {
      I.instanceMatrix.needsUpdate = true;
    }

    if (this.lamp.instanceColor) {
      this.lamp.instanceColor.needsUpdate = true;
    }
  }
}
