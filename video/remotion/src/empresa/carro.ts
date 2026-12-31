// O sedã do filme e a viatura: chapa por seções curvas, vidros separados e rodas com raios (modelado pelo Astra).
import * as THREE from 'three';
import {mergeGeometries, toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {caixa, cil, malha, mat, pinta, Vec} from './base';

type Par = [number, number];
type Superficie = (u: number, v: number) => Vec;
type Direcao = Vec | Superficie;
type Mapeamento = (u: number, v: number) => Par;

const PI = Math.PI;
const sen = Math.sin;
const cos = Math.cos;
const abs = Math.abs;
const mix = (a: number, b: number, t: number): number => a + (b - a) * t;
const limita = (x: number, a = 0, b = 1): number => Math.max(a, Math.min(b, x));

const passos = (n: number, a = 0, b = 1): number[] =>
  Array.from({length: n + 1}, (_, i) => mix(a, b, i / n));

const unicos = (valores: number[]): number[] =>
  valores.sort((a, b) => a - b).filter((x, i, a) =>
    i === 0 || x - a[i - 1] > 0.000001
  );

const suave = (t: number): number => {
  const u = limita(t);
  return u * u * (3 - 2 * u);
};

// Interpolação cúbica sem ultrapassar os valores das seções.
const perfil = (p: Par[]): ((x: number) => number) => {
  const inclinacoes = p.slice(1).map(([x, y], i) =>
    (y - p[i][1]) / (x - p[i][0])
  );

  const tangentes = p.map((_, i) => {
    if (i === 0) return inclinacoes[0];
    if (i === p.length - 1) return inclinacoes[i - 1];
    const a = inclinacoes[i - 1];
    const b = inclinacoes[i];
    return a * b <= 0 ? 0 : 2 * a * b / (a + b);
  });

  return (x: number): number => {
    if (x <= p[0][0]) return p[0][1];
    for (let i = 0; i < p.length - 1; i++) {
      const [x0, y0] = p[i];
      const [x1, y1] = p[i + 1];
      if (x > x1) continue;
      const h = x1 - x0;
      const t = (x - x0) / h;
      const s = 1 - t;
      return (1 + 2 * t) * s * s * y0
        + t * s * s * h * tangentes[i]
        + t * t * (3 - 2 * t) * y1
        - t * t * s * h * tangentes[i + 1];
    }
    return p[p.length - 1][1];
  };
};

const largura = perfil([
  [-2.25, 0.824],
  [-2.10, 0.853],
  [-1.82, 0.878],
  [-1.52, 0.886],
  [-1.24, 0.886],
  [-0.82, 0.875],
  [-0.25, 0.867],
  [0.38, 0.869],
  [0.95, 0.880],
  [1.25, 0.886],
  [1.55, 0.886],
  [1.84, 0.879],
  [2.08, 0.858],
  [2.25, 0.832],
]);

const cintura = perfil([
  [-2.25, 0.855],
  [-2.08, 0.894],
  [-1.75, 0.919],
  [-1.37, 0.934],
  [-0.85, 0.922],
  [-0.20, 0.900],
  [0.48, 0.876],
  [0.965, 0.858],
  [1.35, 0.847],
  [1.72, 0.826],
  [2.02, 0.800],
  [2.25, 0.775],
]);

const recuoLateral = perfil([
  [0.170, 0.092],
  [0.195, 0.068],
  [0.245, 0.047],
  [0.320, 0.032],
  [0.440, 0.017],
  [0.565, 0.008],
  [0.655, 0.002],
  [0.705, 0.000],
  [0.723, 0.000],
  [0.748, 0.004],
]);

const recuoPonta = perfil([
  [0.170, 0.116],
  [0.220, 0.073],
  [0.270, 0.043],
  [0.325, 0.024],
  [0.370, 0.040],
  [0.465, 0.045],
  [0.530, 0.046],
  [0.640, 0.043],
  [0.710, 0.051],
  [0.748, 0.062],
  [0.820, 0.073],
  [0.910, 0.084],
  [0.980, 0.094],
]);

const curvaPonta = (z: number): number => {
  const q = z / 0.9;
  return 0.09 * q ** 2 + 0.14 * q ** 6;
};

const longitudinal = (x: number, y: number, z: number): number =>
  x - Math.sign(x) * suave((abs(x) - 1.82) / 0.43)
    * (recuoPonta(y) + curvaPonta(z));

const meiaCintura = (x: number): number => largura(x) - 0.064;

const zLateral = (x: number, y: number): number => {
  if (y <= 0.748) return largura(x) - recuoLateral(y);
  const t = limita((y - 0.748) / (cintura(x) - 0.748));
  return largura(x) - 0.004 - 0.060 * (0.35 * t + 0.65 * t * t);
};

const lateral = (x: number, y: number, s: number, d = 0): Vec => {
  const z = zLateral(x, y);
  return [longitudinal(x, y, z), y, s * (z + d)];
};

const XTR = -1.37;
const XFR = 0.965;
const TTR = -0.84;
const TFR = 0.36;
const EIXOS = [-1.38, 1.40];
const LADOS = [-1, 1];

const larguraTeto = (x: number): number => 0.627 - 0.040 * (x + 0.24) ** 2;
const alturaTeto = (x: number): number => 1.420 - 0.072 * (x + 0.24) ** 2;

const teto = (x: number, q: number): Vec => {
  const t = (x - TTR) / (TFR - TTR);
  return [
    x + mix(-0.055, 0.070, t) * (1 - q * q),
    alturaTeto(x) - 0.039 * q ** 2 - 0.025 * q ** 8,
    q * larguraTeto(x),
  ];
};

const tampa = (x: number, q: number): Vec => {
  const frente = x >= XFR;
  const base = frente ? XFR : XTR;
  const fim = frente ? 2.25 : -2.25;
  const t = limita((x - base) / (fim - base));
  const z = q * meiaCintura(x);
  const abaulamento = frente ? mix(0.054, 0.033, t) : mix(0.041, 0.026, t);
  const vinco = frente
    ? 0.015 * Math.exp(-(((abs(q) - 0.735) / 0.079) ** 2))
      * (1 - q * q) * 2.2 * (1 - 0.45 * t)
    : 0.005 * Math.exp(-(((abs(q) - 0.79) / 0.10) ** 2)) * (1 - q * q);
  const y = cintura(x) + abaulamento * (1 - q * q) + vinco;
  const arco = (frente ? 0.125 : -0.080) * (1 - q * q) * (1 - suave(t));
  return [longitudinal(x, y, z) + arco, y, z];
};

const cabine = (t: number, v: number, s: number, d = 0): Vec => {
  const xb = mix(XTR, XFR, t);
  const xt = mix(TTR, TFR, t);
  const topo = teto(xt, s);
  return [
    mix(xb, xt, v),
    mix(cintura(xb), topo[1], v),
    s * (mix(meiaCintura(xb), larguraTeto(xt), v)
      + 0.022 * sen(PI * v) + d),
  ];
};

const vidroExtremo = (f: number, q: number, v: number, d = 0): Vec => {
  const baixo = tampa(f > 0 ? XFR : XTR, q);
  const alto = teto(f > 0 ? TFR : TTR, q);
  const arco = sen(PI * v) * (1 - q * q);
  return [
    mix(baixo[0], alto[0], v) + f * (0.033 * arco + 0.78 * d),
    mix(baixo[1], alto[1], v) + 0.013 * arco + 0.72 * d,
    mix(baixo[2], alto[2], v)
      + q * 0.022 * sen(PI * v),
  ];
};

const alturasChapa = [
  0.170, 0.195, 0.245, 0.330, 0.440, 0.565,
  0.655, 0.705, 0.723, 0.748,
];

const qs = [
  -1, -0.965, -0.91, -0.855, -0.81, -0.77, -0.735,
  -0.70, -0.65, -0.56, -0.44, -0.30, -0.15,
  0, 0.15, 0.30, 0.44, 0.56, 0.65, 0.70, 0.735,
  0.77, 0.81, 0.855, 0.91, 0.965, 1,
];

export const carro = (cor: string, policia = false, placa = 'CEM1D00'): THREE.Group => {
  const grupo = new THREE.Group();
  grupo.name = policia ? 'Sedã — polícia' : 'Sedã';

  const pintura = new THREE.MeshPhysicalMaterial({
    color: policia ? '#b4bac6' : cor,
    metalness: policia ? 0.05 : 0.3,
    roughness: policia ? 0.42 : 0.42,
    clearcoat: policia ? 1 : 0.75,
    clearcoatRoughness: policia ? 0.105 : 0.24,
    ior: 1.52,
  });
  pintura.userData.env = policia ? 0.4 : 0.34;

  const vidro = new THREE.MeshPhysicalMaterial({
    color: '#101b26',
    metalness: 0.22,
    roughness: 0.075,
    clearcoat: 1,
    clearcoatRoughness: 0.045,
    ior: 1.50,
  });
  vidro.userData.env = 0.55;

  const borracha = mat('#101216', {r: 0.66, m: 0.03});
  const pneu = mat('#181a1e', {r: 0.83, m: 0.015});
  const sombra = mat('#050609', {r: 0.94, m: 0});
  const grafite = mat('#30353d', {r: 0.32, m: 0.62});
  const prata = mat('#a8b1bb', {r: 0.235, m: 0.82});
  const espelho = mat('#8397a8', {r: 0.12, m: 0.83});

  const farol = new THREE.MeshBasicMaterial({
    color: new THREE.Color('#fff1cf').multiplyScalar(3.2),
    toneMapped: false,
  });

  const lanterna = mat('#a20c17', {
    r: 0.21,
    m: 0.20,
    brilha: '#e31821',
    forca: 0.70,
  });

  // Um atlas reúne as duas placas e toda a pintura gráfica.
  const atlas = pinta(2048, 1024, c => {
    c.fillStyle = '#101216';
    c.fillRect(0, 0, 2048, 1024);

    const texto = (
      valor: string,
      x: number,
      y: number,
      larguraMax: number,
      altura: number,
      corTexto: string
    ): void => {
      c.save();
      c.font = `900 ${altura}px Poppins, sans-serif`;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillStyle = corTexto;
      const medida = Math.max(1, c.measureText(valor).width);
      c.translate(x, y);
      c.scale(Math.min(1.15, larguraMax / medida), 1);
      c.fillText(valor, 0, 0);
      c.restore();
    };

    if (policia) {
      c.fillStyle = '#111419';
      c.fillRect(0, 0, 2048, 320);
      c.fillStyle = '#c9a04b';
      c.fillRect(0, 10, 2048, 15);
      c.fillRect(0, 275, 2048, 32);
      c.fillStyle = '#efd48b';
      c.fillRect(0, 267, 2048, 4);
      texto('POLÍCIA FEDERAL', 1024, 163, 1500, 188, '#f7f7f1');

      c.fillStyle = '#101319';
      c.fillRect(1024, 352, 1024, 656);
      c.fillStyle = '#d0a54c';
      c.fillRect(1024, 365, 1024, 22);
      c.fillRect(1024, 972, 1024, 22);
      c.fillStyle = '#efd48b';
      c.fillRect(1024, 397, 1024, 5);
      c.fillRect(1024, 957, 1024, 5);
      texto('POLÍCIA FEDERAL', 1536, 695, 960, 150, '#f7f7f1');
    }

    c.fillStyle = '#e4e7e5';
    c.fillRect(8, 360, 984, 312);
    c.fillStyle = '#1c242c';
    c.fillRect(20, 372, 960, 288);
    c.fillStyle = '#f1f2ed';
    c.fillRect(28, 380, 944, 272);
    c.fillStyle = '#273c51';
    c.fillRect(28, 380, 944, 43);
    texto(placa.toUpperCase(), 500, 543, 879, 190, '#12171c');

    c.fillStyle = '#687078';
    for (const x of [61, 939]) {
      c.beginPath();
      c.arc(x, 402, 8, 0, 2 * PI);
      c.fill();
    }
  });

  atlas.anisotropy = 4;
  atlas.wrapS = THREE.ClampToEdgeWrapping;
  atlas.wrapT = THREE.ClampToEdgeWrapping;

  const impressao = new THREE.MeshStandardMaterial({
    map: atlas,
    roughness: 0.39,
    metalness: 0.09,
  });

  const lotes = new Map<THREE.Material, THREE.BufferGeometry[]>();

  const inclui = (
    material: THREE.Material,
    geometria: THREE.BufferGeometry
  ): void => {
    let g = geometria;
    if (g.index !== null) {
      g = geometria.toNonIndexed();
      geometria.dispose();
    }

    if (!g.getAttribute('normal')) g.computeVertexNormals();
    if (!g.getAttribute('uv')) {
      const n = g.getAttribute('position').count;
      g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2));
    }

    for (const atributo of Object.keys(g.attributes)) {
      if (atributo !== 'position' && atributo !== 'normal' && atributo !== 'uv') {
        g.deleteAttribute(atributo);
      }
    }

    const lote = lotes.get(material);
    if (lote) lote.push(g);
    else lotes.set(material, [g]);
  };

  const solido = (
    material: THREE.Material,
    geometria: THREE.BufferGeometry,
    p: Vec,
    r: Vec = [0, 0, 0]
  ): void => {
    geometria.rotateX(r[0]);
    geometria.rotateY(r[1]);
    geometria.rotateZ(r[2]);
    geometria.translate(...p);
    inclui(material, geometria);
  };

  const bloco = (
    material: THREE.Material,
    dimensoes: Vec,
    p: Vec,
    r: Vec = [0, 0, 0]
  ): void => {
    solido(material, caixa(...dimensoes), p, r);
  };

  const oval = (
    material: THREE.Material,
    raios: Vec,
    p: Vec,
    r: Vec = [0, 0, 0],
    segmentos = 12
  ): void => {
    const g = new THREE.SphereGeometry(1, segmentos, 7);
    g.scale(...raios);
    solido(material, g, p, r);
  };

  // Cada triângulo é orientado pela normal externa da superfície.
  const grade = (
    material: THREE.Material,
    us: number[],
    vs: number[],
    ponto: Superficie,
    fora: Direcao,
    mapa?: Mapeamento,
    quina = 0
  ): void => {
    const pos: number[] = [];
    const uv: number[] = [];
    const indices: number[] = [];
    const ids: number[][] = [];

    for (let i = 0; i < us.length; i++) {
      const linha: number[] = [];
      for (let j = 0; j < vs.length; j++) {
        const u = us[i];
        const v = vs[j];
        const p = ponto(u, v);
        const ultimo = linha[j - 1];

        if (j > 0
          && abs(pos[3 * ultimo] - p[0]) < 1e-9
          && abs(pos[3 * ultimo + 1] - p[1]) < 1e-9
          && abs(pos[3 * ultimo + 2] - p[2]) < 1e-9) {
          linha.push(ultimo);
          continue;
        }

        linha.push(pos.length / 3);
        pos.push(...p);
        const par = mapa
          ? mapa(u, v)
          : [i / (us.length - 1), j / (vs.length - 1)];
        uv.push(par[0], par[1]);
      }
      ids.push(linha);
    }

    const triangulo = (a: number, b: number, c: number, n: Vec): void => {
      if (a === b || a === c || b === c) return;

      const ax = pos[3 * b] - pos[3 * a];
      const ay = pos[3 * b + 1] - pos[3 * a + 1];
      const az = pos[3 * b + 2] - pos[3 * a + 2];
      const bx = pos[3 * c] - pos[3 * a];
      const by = pos[3 * c + 1] - pos[3 * a + 1];
      const bz = pos[3 * c + 2] - pos[3 * a + 2];

      const nx = ay * bz - az * by;
      const ny = az * bx - ax * bz;
      const nz = ax * by - ay * bx;

      if (nx * nx + ny * ny + nz * nz < 1e-22) return;
      const produto = nx * n[0] + ny * n[1] + nz * n[2];

      if (produto >= 0) indices.push(a, b, c);
      else indices.push(a, c, b);
    };

    for (let i = 0; i < us.length - 1; i++) {
      for (let j = 0; j < vs.length - 1; j++) {
        const u = (us[i] + us[i + 1]) * 0.5;
        const v = (vs[j] + vs[j + 1]) * 0.5;
        const n = typeof fora === 'function' ? fora(u, v) : fora;
        const a = ids[i][j];
        const b = ids[i + 1][j];
        const c = ids[i + 1][j + 1];
        const d = ids[i][j + 1];
        triangulo(a, b, c, n);
        triangulo(a, c, d, n);
      }
    }

    if (indices.length === 0) return;

    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(indices);

    if (quina > 0) {
      const resultado = toCreasedNormals(g, quina);
      if (resultado !== g) g.dispose();
      inclui(material, resultado);
    } else {
      g.computeVertexNormals();
      inclui(material, g);
    }
  };

  const filete = (
    material: THREE.Material,
    pontos: Vec[],
    raio: number,
    lados = 5
  ): void => {
    if (pontos.length < 2) return;
    const curva = new THREE.CatmullRomCurve3(
      pontos.map(p => new THREE.Vector3(...p)),
      false,
      'centripetal'
    );
    inclui(material, new THREE.TubeGeometry(
      curva,
      Math.max(2, pontos.length - 1),
      raio,
      lados,
      false
    ));
  };

  const disco = (
    material: THREE.Material,
    x: number,
    y: number,
    z: number,
    raio: number,
    profundidade: number,
    segmentos = 24
  ): void => {
    solido(material, cil(raio, raio, profundidade, segmentos),
      [x, y, z], [PI / 2, 0, 0]);
  };

  const RARCO = 0.405;
  const RABERTURA = 0.373;
  const angulos = passos(22, PI, 0);
  const trechos: Par[] = [
    [-2.25, EIXOS[0] - RARCO],
    [EIXOS[0] + RARCO, EIXOS[1] - RARCO],
    [EIXOS[1] + RARCO, 2.25],
  ];

  const xs = unicos([
    ...passos(9, ...trechos[0]),
    ...passos(22, ...trechos[1]),
    ...passos(9, ...trechos[2]),
    ...EIXOS.flatMap(x => angulos.map(a => x + RARCO * cos(a))),
    XTR, XFR, -0.20, 0.875,
  ]);

  const limiteArco = (x: number, raio: number): number => {
    for (const eixo of EIXOS) {
      const dx = x - eixo;
      if (abs(dx) < raio) {
        return 0.33 + Math.sqrt(Math.max(0, raio * raio - dx * dx));
      }
    }
    return 0.33;
  };

  // Assoalho e parte inferior dos painéis laterais.
  bloco(sombra, [4.10, 0.065, 1.232], [0, 0.2025, 0]);

  for (const s of LADOS) {
    const fora: Vec = [0, 0, s];

    for (const [a, b] of trechos) {
      const linha = xs.filter(x => x >= a - 1e-6 && x <= b + 1e-6);

      grade(pintura, linha, [0.17, 0.195, 0.245, 0.33],
        (x, y) => lateral(x, y, s), fora);

      grade(borracha, linha, [0, 0.48, 1], (x, t) => {
        const borda = lateral(x, 0.17, s);
        return [
          mix(longitudinal(x, 0.17, 0.614), borda[0], t),
          0.17,
          s * mix(0.614, abs(borda[2]), t),
        ];
      }, [0, -1, 0]);
    }

    grade(pintura, xs, alturasChapa.filter(y => y >= 0.33),
      (x, y) => lateral(x, Math.max(y, limiteArco(x, RARCO)), s),
      fora);

    grade(pintura, xs, [0, 0.22, 0.48, 0.74, 0.91, 1],
      (x, t) => lateral(x, mix(0.748, cintura(x), t), s),
      [0, 0.35, s]);

    // A aba e o revestimento interno acompanham o recorte real.
    for (const eixo of EIXOS) {
      const contorno = (
        a: number, raio: number, d: number
      ): Vec => lateral(
        eixo + raio * cos(a),
        0.33 + raio * sen(a),
        s, d
      );

      const raios: Par[] = [
        [0.405, 0],
        [0.397, 0.008],
        [0.387, 0.014],
        [0.378, 0.012],
        [0.373, 0.004],
      ];

      grade(pintura, angulos, passos(4, 0, 4),
        (a, i) => contorno(a, raios[i][0], raios[i][1]),
        fora);

      grade(sombra, angulos, [0, 0.18, 1], (a, t) => {
        const p = contorno(a, RABERTURA, 0.004);
        return [p[0], p[1], s * mix(abs(p[2]), 0.614, t)];
      }, (a) => [-cos(a), -sen(a), 0]);

      grade(sombra, angulos, [0, 1], (a, t) => [
        eixo + RABERTURA * t * cos(a),
        0.33 + RABERTURA * t * sen(a),
        s * 0.614,
      ], fora);

      grade(sombra, [-1, 1], [0.17, 0.33],
        (u, y) => [eixo + u * RABERTURA, y, s * 0.614],
        fora);

      for (const direcao of LADOS) {
        grade(pintura, passos(4, 0, 4), [0.17, 0.195, 0.245, 0.33],
          (i, y) => lateral(
            eixo + direcao * raios[i][0], y, s, raios[i][1]
          ), fora);

        grade(sombra, [0, 1], [0.17, 0.195, 0.245, 0.33],
          (t, y) => {
            const x = eixo + direcao * RABERTURA;
            const p = lateral(x, y, s, 0.004);
            return [p[0], y, s * mix(0.614, abs(p[2]), t)];
          }, [-direcao, 0, 0]);
      }
    }

    const soleiraX = passos(14, -0.963, 0.982);
    grade(grafite, soleiraX, [0, 0.25, 0.75, 1],
      (x, t) => lateral(
        x,
        mix(0.185, 0.235, t),
        s,
        0.006 + 0.012 * sen(PI * t)
      ), fora);

    grade(prata, soleiraX, [0.233, 0.242],
      (x, y) => lateral(x, y, s, 0.009), fora);
  }

  // Capô, tampa traseira e teto com curvatura transversal.
  const xCapo = passos(16, XFR, 2.25);
  const xMala = passos(12, -2.25, XTR);
  const xTeto = passos(16, TTR, TFR);

  grade(pintura, xCapo, qs, tampa, [0, 1, 0]);
  grade(pintura, xMala, qs, tampa, [0, 1, 0]);
  grade(pintura, xTeto, qs, teto, [0, 1, 0]);

  for (const s of LADOS) {
    for (const [a, b] of [[XFR + 0.018, 2.142], [-2.148, XTR - 0.018]]) {
      grade(sombra, passos(18, a, b), [-0.005, 0.005], (x, w) => {
        const p = tampa(x, s * (0.855 + w));
        return [p[0], p[1] + 0.0055, p[2]];
      }, [0, 1, 0]);
    }

    const calha = xTeto.map(x => {
      const p = teto(x, s * 0.955);
      return [p[0], p[1] + 0.005, p[2]] as Vec;
    });
    filete(borracha, calha, 0.005);
  }

  for (const x of [2.142, -2.148]) {
    grade(sombra, passos(24, -0.855, 0.855), [-0.004, 0.004],
      (q, w) => {
        const p = tampa(x + w, q);
        return [p[0], p[1] + 0.0055, p[2]];
      }, [0, 1, 0]);
  }

  // As seis janelas têm superfícies próprias sobre a estrutura pintada.
  const arredonda = (t: number, r: number): number => {
    const d = Math.min(t, 1 - t);
    if (d >= r) return 0;
    const q = 1 - d / r;
    return 1 - Math.sqrt(Math.max(0, 1 - q * q));
  };

  const vJanela = [0, 0.025, 0.07, 0.14, 0.28, 0.48, 0.68, 0.84, 0.93, 0.975, 1];

  for (const f of LADOS) {
    const normal: Vec = [f, 0.80, 0];

    grade(pintura, qs, passos(10),
      (q, v) => vidroExtremo(f, q, v), normal);

    for (const camada of [0, 1]) {
      const material = camada === 0 ? borracha : vidro;
      const margem = camada === 0 ? 0 : 0.018;
      const d = camada === 0 ? 0.008 : 0.016;

      grade(material, passos(22, -1, 1), vJanela, (u, t) => {
        const v = mix(0.040 + margem, 0.942 - margem, t);
        const qMax = mix(0.948, 0.928, v)
          - margem - 0.032 * arredonda(t, 0.11);
        return vidroExtremo(f, u * qMax, v, d);
      }, normal);
    }
  }

  for (const s of LADOS) {
    const fora: Vec = [0, 0.35, s];
    grade(pintura, passos(24), passos(10),
      (t, v) => cabine(t, v, s), fora);

    for (const dianteira of [false, true]) {
      for (const camada of [0, 1]) {
        const material = camada === 0 ? borracha : vidro;
        const d = camada === 0 ? 0.008 : 0.016;
        const margem = camada === 0 ? 0 : 0.010;

        grade(material, passos(12), vJanela, (u, k) => {
          const v = mix(
            0.056 + margem * 1.8,
            0.923 - margem * 1.8,
            k
          );
          const canto = arredonda(k, 0.13);
          const inicio = dianteira
            ? 0.534 + margem + 0.007 * canto
            : mix(0.111, 0.071, v) + margem + 0.024 * canto;
          const fim = dianteira
            ? mix(0.965, 0.947, v) - margem - 0.025 * canto
            : 0.492 - margem - 0.008 * canto;
          return cabine(mix(inicio, fim, u), v, s, d);
        }, fora);
      }
    }

    grade(borracha, passos(20, 0.094, 0.969), [0.032, 0.052],
      (t, v) => cabine(t, v, s, 0.009), fora);

    grade(prata, passos(20, 0.094, 0.969), [0.015, 0.030],
      (t, v) => cabine(t, v, s, 0.008), fora);

    grade(sombra, [0.510, 0.516], passos(9, 0, 0.984),
      (t, v) => cabine(t, v, s, 0.006), fora);
  }

  // Painéis das extremidades e transição para os para-lamas.
  const face = (f: number, z: number, y: number, d = 0): Vec => [
    f * (2.25 - recuoPonta(y) - curvaPonta(z) + d),
    y,
    z,
  ];

  const ysPonta = [
    0.170, 0.195, 0.220, 0.245, 0.270, 0.325, 0.370,
    0.440, 0.465, 0.530, 0.565, 0.640, 0.705, 0.723, 0.748,
  ];

  for (const f of LADOS) {
    const x = f * 2.25;
    const fora: Vec = [f, 0, 0];

    grade(pintura, qs, ysPonta,
      (q, y) => face(f, q * zLateral(x, y), y), fora);

    grade(pintura, qs, [0, 0.22, 0.48, 0.74, 0.91, 1], (q, t) => {
      const bordaY = mix(0.748, cintura(x), t);
      const y = bordaY + t * (tampa(x, q)[1] - cintura(x));
      const z = q * zLateral(x, bordaY);
      return face(f, z, y);
    }, [f, 0.25, 0]);

    grade(borracha, qs, [0, 1], (q, t) => {
      const z = q * zLateral(x, 0.17);
      const p = face(f, z, 0.17);
      return [mix(f * 2.045, p[0], t), 0.17, z];
    }, [0, -1, 0]);

    // Para-choque abaulado, com a projeção máxima em 2,25 m.
    grade(pintura, passos(26, -1, 1),
      [0.264, 0.283, 0.305, 0.325, 0.350, 0.390, 0.430, 0.457],
      (u, y) => {
        const z = u * (zLateral(x, y) - 0.009);
        const d = Math.min(
          recuoPonta(y),
          0.006 + 0.018 * Math.exp(-(((y - 0.325) / 0.063) ** 2))
        );
        return face(f, z, y, d * (1 - 0.32 * u ** 8));
      }, fora);

    grade(grafite, passos(24, -1, 1), [0, 0.48, 1],
      (u, t) => {
        const z = u * 0.748;
        return face(f, z, mix(0.193, 0.251, t) + 0.012 * u ** 4,
          0.010 + 0.006 * sen(PI * t));
      }, [f, -0.20, 0]);

    // Moldura e placa plana para manter os caracteres nítidos.
    bloco(borracha, [0.037, 0.157, 0.494], [f * 2.2255, 0.438, 0]);

    grade(impressao, [0, 1], [0, 1],
      (u, v) => [f * 2.249, mix(0.372, 0.504, v), f * mix(0.234, -0.234, u)],
      fora,
      (u, v) => [
        mix(12, 988, u) / 2048,
        1 - mix(668, 364, v) / 1024,
      ]);
  }

  // Retângulo com cantos arredondados sobre a curvatura da frente ou traseira.
  const painel = (
    material: THREE.Material,
    f: number,
    centroZ: number,
    centroY: number,
    meioZ: number,
    meioY: number,
    raio: number,
    d: number,
    inclinacao = 0,
    segmentos = 12
  ): void => {
    const linhas = [-1, -0.91, -0.72, -0.42, 0, 0.42, 0.72, 0.91, 1];

    grade(material, passos(segmentos, -1, 1), linhas, (u, v) => {
      const dy = v * meioY;
      const k = Math.max(0, abs(dy) - (meioY - raio));
      const corte = raio - Math.sqrt(Math.max(0, raio * raio - k * k));
      const z = centroZ + u * (meioZ - corte);
      return face(f, z, centroY + dy + inclinacao * u, d);
    }, [f, 0, 0]);
  };

  // Grade superior sem emblema.
  painel(grafite, 1, 0, 0.615, 0.418, 0.100, 0.033, 0.006, 0, 18);
  painel(prata, 1, 0, 0.615, 0.405, 0.090, 0.027, 0.012, 0, 18);
  painel(sombra, 1, 0, 0.615, 0.392, 0.081, 0.022, 0.018, 0, 18);

  for (let i = 0; i < 5; i++) {
    const y = 0.553 + i * 0.031;
    grade(grafite, passos(16, -0.377, 0.377), [-0.005, 0.005],
      (z, w) => face(1, z, y + w, 0.025), [1, 0, 0]);
  }

  for (const z of [-0.29, -0.19, -0.095, 0, 0.095, 0.19, 0.29]) {
    grade(grafite, [-0.003, 0.003], [0.541, 0.580, 0.620, 0.657, 0.689],
      (w, y) => face(1, z + w, y, 0.023), [1, 0, 0]);
  }

  painel(sombra, 1, 0, 0.286, 0.454, 0.045, 0.023, 0.029, 0, 18);

  for (const y of [0.267, 0.291, 0.315]) {
    grade(grafite, passos(16, -0.425, 0.425), [-0.0035, 0.0035],
      (z, w) => face(1, z, y + w, 0.034), [1, 0, 0]);
  }

  const avancoLente = recuoPonta(0.64) + curvaPonta(0.62) - 0.08;

  for (const s of LADOS) {
    painel(borracha, 1, s * 0.62, 0.64,
      0.188, 0.087, 0.030, 0.005, s * 0.021);

    painel(prata, 1, s * 0.62, 0.64,
      0.179, 0.078, 0.025, 0.011, s * 0.021);

    painel(grafite, 1, s * 0.62, 0.64,
      0.171, 0.070, 0.022, 0.016, s * 0.021);

    // O ponto central de cada lente coincide com o cone da cena.
    grade(farol, passos(16, -1, 1),
      [-1, -0.87, -0.55, 0, 0.55, 0.87, 1],
      (u, v) => {
        const corte = 0.022 * arredonda((v + 1) / 2, 0.24);
        const z = s * (0.62 + u * (0.161 - corte));
        const y = 0.64 + 0.021 * u + v * (0.048 - 0.008 * u);
        return face(1, z, y, avancoLente);
      }, [1, 0, 0]);

    painel(borracha, 1, s * 0.637, 0.323,
      0.127, 0.061, 0.026, 0.027, s * 0.006, 8);

    painel(grafite, 1, s * 0.637, 0.323,
      0.112, 0.044, 0.020, 0.033, s * 0.006, 8);

    grade(prata, passos(8, -1, 1), [-0.005, 0.005],
      (u, w) => face(1, s * (0.637 + u * 0.098),
        0.327 + 0.006 * u + w, 0.039), [1, 0, 0]);

    painel(borracha, -1, s * 0.601, 0.681,
      0.206, 0.096, 0.030, 0.006, s * 0.016);

    painel(lanterna, -1, s * 0.601, 0.681,
      0.194, 0.084, 0.025, 0.013, s * 0.016);

    painel(grafite, -1, s * 0.601, 0.659,
      0.187, 0.012, 0.007, 0.020, s * 0.016);

    painel(lanterna, -1, s * 0.650, 0.314,
      0.095, 0.017, 0.010, 0.030, 0, 8);

    grade(lanterna, passos(7, -2.236, -2.035), [0, 0.5, 1],
      (x, v) => {
        const t = (x + 2.236) / 0.201;
        return lateral(x, 0.634 + v * (0.105 - 0.065 * t) + 0.018 * t,
          s, 0.007);
      }, [0, 0, s]);
  }

  grade(grafite, passos(18, -0.379, 0.379), [0.621, 0.635],
    (z, y) => face(-1, z, y, 0.009), [-1, 0, 0]);

  // Faixa contínua, recortada individualmente ao redor dos para-lamas.
  if (policia) {
    const faixaX = unicos([
      ...xs.filter(x => x > -1.96 && x < 1.97),
      ...passos(24, -1.96, 1.97),
      ...EIXOS.flatMap(x => angulos.map(a => x + 0.411 * cos(a))),
    ]);

    for (const s of LADOS) {
      const baseFaixa = (x: number): number =>
        0.493 + 0.024 * (x / 2) ** 2;

      const topoFaixa = (x: number): number =>
        0.756 + 0.012 * (x / 2) ** 2;

      const alturaFaixa = (x: number, v: number): number =>
        Math.max(
          mix(baseFaixa(x), topoFaixa(x), v),
          limiteArco(x, 0.411)
        );

      grade(impressao, faixaX, [0, 0.15, 0.32, 0.56, 0.76, 0.90, 1],
        (x, v) => lateral(x, alturaFaixa(x, v), s, 0.006),
        [0, 0, s],
        (x, v) => {
          const t = (alturaFaixa(x, v) - baseFaixa(x))
            / (topoFaixa(x) - baseFaixa(x));
          return [
            limita(1024 + s * (x - 0.321) * 934, 4, 2044) / 2048,
            1 - mix(317, 3, t) / 1024,
          ];
        });
    }

    grade(impressao, passos(14), passos(20, -1, 1), (t, q) => {
      const x = mix(1.255, 1.837, t) + 0.022 * q * q;
      const p = tampa(x, q * mix(0.721, 0.771, t));
      return [p[0], p[1] + 0.007, p[2]];
    }, [0, 1, 0],
    (t, q) => [
      mix(1029, 2043, (1 - q) / 2) / 2048,
      1 - mix(357, 1003, t) / 1024,
    ]);

    // Os pés atravessam ligeiramente o teto curvo.
    for (const s of LADOS) {
      bloco(borracha, [0.155, 0.049, 0.105],
        [-0.30, 1.4165, s * 0.391]);
      bloco(grafite, [0.144, 0.024, 0.115],
        [-0.30, 1.445, s * 0.391]);
    }
    bloco(grafite, [0.173, 0.025, 0.968], [-0.30, 1.4525, 0]);
  }

  // Costuras das portas e maçanetas.
  for (const s of LADOS) {
    const fora: Vec = [0, 0, s];
    const dPorta = policia ? 0.012 : 0.006;

    const costura = (pontos: Par[]): void => {
      const curva = new THREE.CatmullRomCurve3(
        pontos.map(([x, y]) => new THREE.Vector3(x, y, 0)),
        false,
        'centripetal'
      );

      grade(sombra, passos(Math.max(10, pontos.length * 3)), [-1, 1],
        (t, w) => {
          const p = curva.getPoint(t);
          const tangente = curva.getTangent(t);
          const x = p.x - tangente.y * w * 0.0044;
          const y = Math.min(
            cintura(x),
            p.y + tangente.x * w * 0.0044
          );
          return lateral(x, y, s, dPorta);
        }, fora);
    };

    const xB = mix(XTR, XFR, 0.513);
    const xA = mix(XTR, XFR, 0.967);
    const xC = mix(XTR, XFR, 0.097);

    costura([
      [xA, cintura(xA)],
      [0.903, 0.824],
      [0.892, 0.735],
      [0.877, 0.530],
      [0.855, 0.320],
      [0.836, 0.272],
      [0.795, 0.256],
    ]);

    costura([
      [xB, cintura(xB)],
      [xB + 0.002, 0.815],
      [xB + 0.006, 0.710],
      [-0.163, 0.440],
      [-0.155, 0.256],
    ]);

    costura([
      [xC, cintura(xC)],
      [-1.133, 0.848],
      [-1.123, 0.765],
      [-1.098, 0.683],
      [-1.037, 0.591],
      [-0.977, 0.480],
      [-0.949, 0.353],
      [-0.927, 0.285],
      [-0.895, 0.256],
    ]);

    costura([
      [-0.895, 0.256],
      [-0.570, 0.252],
      [-0.155, 0.256],
      [0.340, 0.252],
      [0.795, 0.256],
    ]);

    for (const x of [-0.901, -0.016]) {
      const y = cintura(x) - 0.079;
      const z = zLateral(x, y);

      oval(borracha, [0.099, 0.025, 0.009],
        [x, y - 0.003, s * (z + 0.005)],
        [0, 0, -0.025]);

      oval(prata, [0.084, 0.013, 0.014],
        [x, y + 0.004, s * (z + 0.018)],
        [0, 0, -0.025]);

      bloco(grafite, [0.014, 0.020, 0.019],
        [x + 0.061, y + 0.002, s * (z + 0.015)]);
    }

    // Retrovisor com base, carenagem e superfície refletora traseira.
    oval(borracha, [0.090, 0.046, 0.042],
      [0.788, 0.925, s * 0.797], [0, 0, -0.19]);

    bloco(grafite, [0.068, 0.047, 0.164],
      [0.761, 0.942, s * 0.867], [-s * 0.23, 0, 0]);

    oval(borracha, [0.108, 0.060, 0.126],
      [0.740, 0.972, s * 0.959], [0, s * 0.12, 0], 16);

    oval(pintura, [0.098, 0.052, 0.122],
      [0.757, 0.988, s * 0.961], [0, s * 0.12, 0], 16);

    oval(espelho, [0.010, 0.041, 0.090],
      [0.644, 0.974, s * 0.966], [0, s * 0.18, 0], 16);
  }

  // Perfis de revolução no eixo transversal das rodas.
  const perfilPneu: Par[] = [
    [0.202, 0.683],
    [0.222, 0.671],
    [0.254, 0.665],
    [0.281, 0.667],
    [0.305, 0.678],
    [0.321, 0.694],
    [0.328, 0.711],
    [0.330, 0.731],
    [0.330, 0.819],
    [0.328, 0.842],
    [0.320, 0.860],
    [0.306, 0.875],
    [0.282, 0.886],
    [0.257, 0.890],
    [0.234, 0.887],
    [0.219, 0.881],
    [0.206, 0.873],
    [0.202, 0.859],
    [0.202, 0.683],
  ];

  const perfilAro: Par[] = [
    [0.195, 0.747],
    [0.213, 0.747],
    [0.215, 0.855],
    [0.222, 0.872],
    [0.220, 0.882],
    [0.211, 0.887],
    [0.199, 0.885],
    [0.191, 0.874],
    [0.191, 0.852],
  ];

  const revolucao = (
    material: THREE.Material,
    eixo: number,
    s: number,
    secoes: Par[],
    segmentos: number,
    anguloQuina: number
  ): void => {
    grade(material, passos(segmentos, 0, 2 * PI),
      passos(secoes.length - 1, 0, secoes.length - 1),
      (a, i) => {
        const [r, z] = secoes[i];
        return [eixo + r * cos(a), 0.33 + r * sen(a), s * z];
      },
      (a, v) => {
        const i = Math.floor(v);
        const dr = secoes[i + 1][0] - secoes[i][0];
        const dz = secoes[i + 1][1] - secoes[i][1];
        return [dz * cos(a), dz * sen(a), -s * dr];
      },
      undefined,
      anguloQuina
    );
  };

  for (const eixo of EIXOS) {
    for (const s of LADOS) {
      revolucao(pneu, eixo, s, perfilPneu, 44, 0.92);
      revolucao(prata, eixo, s, perfilAro, 40, 0.69);

      revolucao(borracha, eixo, s, [
        [0.274, 0.888],
        [0.269, 0.893],
        [0.265, 0.889],
      ].map(([r, z]): Par => [r, Math.min(z, 0.890)]), 40, 0.85);

      disco(sombra, eixo, 0.33, s * 0.757, 0.196, 0.025, 32);
      disco(grafite, eixo, 0.33, s * 0.832, 0.166, 0.018, 32);

      revolucao(grafite, eixo, s, [
        [0.167, 0.829],
        [0.173, 0.837],
        [0.167, 0.845],
      ], 32, 0.72);

      bloco(grafite, [0.041, 0.116, 0.032],
        [eixo - 0.129, 0.361, s * 0.844], [0, 0, -0.23]);

      // Raios afilados com chanfros e leve torção.
      for (let i = 0; i < 8; i++) {
        const a = i * PI / 4 + 0.11;
        const secoes: [number, number, number, number][] = [
          [0.042, 0.019, 0.000, 0.875],
          [0.082, 0.020, 0.008, 0.880],
          [0.152, 0.014, 0.014, 0.875],
          [0.201, 0.021, 0.017, 0.870],
        ];

        const pontoRaio = (k: number, w: number, fundo = false): Vec => {
          const [r, meia, deslocamento, z] = secoes[k];
          const lado = deslocamento + meia * w;
          const profundidade = fundo
            ? 0.847
            : z - 0.009 * Math.max(0, (abs(w) - 0.64) / 0.36);

          return [
            eixo + r * cos(a) - lado * sen(a),
            0.33 + r * sen(a) + lado * cos(a),
            s * profundidade,
          ];
        };

        grade(prata, [0, 1, 2, 3], [-1, -0.64, 0.64, 1],
          (k, w) => pontoRaio(k, w), [0, 0, s], undefined, 0.58);

        for (const lado of LADOS) {
          grade(grafite, [0, 1, 2, 3], [0, 1],
            (k, t) => pontoRaio(k, lado, t === 0),
            [-lado * sen(a), lado * cos(a), 0]);
        }
      }

      disco(prata, eixo, 0.33, s * 0.872, 0.063, 0.025, 24);
      disco(grafite, eixo, 0.33, s * 0.885, 0.044, 0.010, 24);
      disco(prata, eixo, 0.33, s * 0.887, 0.026, 0.006, 20);

      for (let i = 0; i < 5; i++) {
        const a = 2 * PI * i / 5 + 0.28;
        disco(grafite,
          eixo + 0.052 * cos(a),
          0.33 + 0.052 * sen(a),
          s * 0.886,
          0.006,
          0.007,
          6
        );
      }
    }
  }

  // Um único desenho por material, com atributos uniformes.
  let triangulos = 0;

  lotes.forEach((geometrias, material) => {
    const g = mergeGeometries(geometrias, false);
    if (!g) throw new Error('Falha ao unir as geometrias do sedã.');

    g.computeBoundingBox();
    g.computeBoundingSphere();
    triangulos += g.getAttribute('position').count / 3;

    const objeto = malha(g, material);
    if (material === farol) objeto.castShadow = false;
    grupo.add(objeto);

    for (const parte of geometrias) parte.dispose();
  });

  grupo.userData.triangulos = triangulos;
  grupo.userData.malhas = grupo.children.length;

  return grupo;
};
