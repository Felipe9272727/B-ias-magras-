import * as THREE from 'three';
import { grupo, malha, rnd } from './base';

const TAU = Math.PI * 2;
const { sin, cos, sqrt, abs, min, max, floor, pow, atan2 } = Math;

type RGB = [number, number, number];

const sat = (x: number): number => min(1, max(0, x));
const mistura = (a: number, b: number, t: number): number =>
  a + (b - a) * t;

function transicao(a: number, b: number, x: number): number {
  const t = sat((x - a) / (b - a));
  return t * t * (3 - 2 * t);
}

function cor(hex: string, intensidade = 1): THREE.Color {
  return new THREE.Color(hex).multiplyScalar(intensidade);
}

function entre(a: string, b: string, t: number): THREE.Color {
  return new THREE.Color(a).lerp(new THREE.Color(b), sat(t));
}

// Atlas em espaço linear. Cada região ocupa 384 × 384 pixels.
const CASCA = 0;
const MIOLO = 1;
const CHAPA = 2;
const FOLHA = 3;
const TOMATE = 4;
const CEBOLA = 5;

let atlas: THREE.DataTexture | undefined;

function textura(): THREE.DataTexture {
  if (atlas) return atlas;

  const lado = 384;
  const largura = lado * 3;
  const altura = lado * 2;
  const dados = new Uint8Array(largura * altura * 4);
  const tabela = new Float32Array(256 * 256);

  for (let i = 0; i < tabela.length; i++) {
    tabela[i] = rnd(731.13 + i * 1.371);
  }

  function ruido(x: number, y: number): number {
    const ix = floor(x);
    const iy = floor(y);
    let u = x - ix;
    let v = y - iy;
    u *= u * (3 - 2 * u);
    v *= v * (3 - 2 * v);

    const x0 = ix & 255;
    const x1 = (ix + 1) & 255;
    const y0 = (iy & 255) * 256;
    const y1 = ((iy + 1) & 255) * 256;

    return mistura(
      mistura(tabela[y0 + x0], tabela[y0 + x1], u),
      mistura(tabela[y1 + x0], tabela[y1 + x1], u),
      v
    );
  }

  function pixel(tipo: number, x: number, z: number): RGB {
    const r = sqrt(x * x + z * z);
    const a = atan2(z, x);

    const largo = ruido(4.1 * x + 19, 4.1 * z + 31);
    const medio = ruido(19 * x + 51, 19 * z + 17);
    const fino = ruido(84 * x + 73, 84 * z + 29);
    const grao = ruido(173 * x + 11, 173 * z + 97);

    if (tipo === CASCA) {
      // Reserva um ponto neutro para o gergelim e os molhos.
      if (x < -0.93 && z < -0.93) return [1, 1, 1];

      const mancha = 0.52 * largo + 0.31 * medio + 0.17 * fino;
      const poro = transicao(0.73, 0.94, grao);
      const forno = transicao(0.54, 0.82, mancha);
      const brilho = 0.85 + 0.13 * fino + 0.055 * grao;

      return [
        brilho - 0.092 * forno - 0.055 * poro,
        brilho - 0.245 * forno - 0.085 * poro,
        brilho - 0.35 * forno - 0.095 * poro
      ];
    }

    if (tipo === MIOLO) {
      const cavidade = transicao(
        0.67,
        0.85,
        0.58 * fino + 0.42 * grao
      );

      const bolha = transicao(0.73, 0.91, medio);
      const tostado = transicao(0.71, 0.92, r + 0.026 * largo);
      const base =
        0.83 +
        0.12 * medio +
        0.065 * grao -
        0.31 * cavidade -
        0.105 * bolha;

      return [
        base - 0.11 * tostado,
        base - 0.34 * tostado,
        base - 0.49 * tostado
      ];
    }

    if (tipo === CHAPA) {
      // Grânulos irregulares da carne moída.
      const px = x * 32 + 0.57 * medio;
      const pz = z * 32 + 0.68 * largo;
      const ix = floor(px);
      const iz = floor(pz);
      let menor = 10;
      let segundo = 10;

      for (let j = -1; j <= 1; j++) {
        for (let i = -1; i <= 1; i++) {
          const cx = ix + i;
          const cz = iz + j;
          const id = (cx & 255) + ((cz & 255) << 8);
          const dx = cx + 0.12 + 0.76 * tabela[id] - px;
          const dz =
            cz + 0.12 + 0.76 * tabela[(id + 10391) & 65535] - pz;
          const d = dx * dx + dz * dz;

          if (d < menor) {
            segundo = menor;
            menor = d;
          } else if (d < segundo) {
            segundo = d;
          }
        }
      }

      const fissura = 1 - transicao(
        0.025,
        0.185,
        sqrt(segundo) - sqrt(menor)
      );

      const carne =
        0.49 +
        0.19 * largo +
        0.19 * medio +
        0.23 * fino +
        0.19 * grao -
        0.25 * fissura;

      const gordura =
        transicao(0.69, 0.91, 0.53 * fino + 0.47 * grao) *
        (1 - fissura);

      const faixa = abs(
        sin((x * 0.853 + z * 0.522) * 19.8 + 0.42 * medio)
      );

      const marca =
        (1 - transicao(0.14, 0.47, faixa)) *
        (1 - transicao(0.53, 0.68, r)) *
        (0.48 + 0.52 * largo);

      const queimado =
        transicao(0.53, 0.8, 0.55 * largo + 0.45 * medio) *
        (0.36 + 0.64 * fino);

      const valor =
        carne * (1 - 0.59 * marca) * (1 - 0.36 * queimado);

      return [
        valor + 0.2 * gordura,
        valor * (0.92 + 0.08 * medio) + 0.25 * gordura,
        valor * (0.86 + 0.14 * fino) + 0.29 * gordura
      ];
    }

    if (tipo === FOLHA) {
      const curva = a * 9 + 0.77 * sin(r * 6 + a * 3);
      const nervura =
        (1 - transicao(0.025, 0.18, abs(sin(curva)))) *
        transicao(0.13, 0.69, r);

      const secundaria =
        (1 - transicao(
          0.04,
          0.21,
          abs(sin(24 * r + 2.8 * sin(curva)))
        )) * 0.12;

      const v =
        0.67 +
        0.15 * largo +
        0.13 * medio +
        0.09 * fino +
        0.15 * nervura +
        secundaria;

      return [
        v * (0.91 + 0.09 * grao) + 0.08 * nervura,
        v,
        v * (0.81 + 0.17 * medio)
      ];
    }

    if (tipo === TOMATE) {
      const raio = r + 0.018 * (medio - 0.5);
      const lobulo = cos(5 * a + 0.41 * sin(3 * a));
      const parede = transicao(0.73, 0.86, raio);
      const casca = transicao(0.847, 0.897, raio);
      const centro = 1 - transicao(
        0.11,
        0.32,
        raio - 0.076 * lobulo
      );

      const bolsa =
        transicao(0.21, 0.37, raio) *
        (1 - transicao(0.61, 0.78, raio)) *
        transicao(-0.57, 0.21, lobulo);

      const polpa = 0.88 + 0.09 * medio + 0.045 * fino;
      const semente =
        bolsa *
        (1 - transicao(
          0.12,
          0.35,
          abs(sin(a * 15 + 1.1 * sin(17 * raio)))
        )) *
        (1 - transicao(
          0.16,
          0.44,
          abs(sin(raio * 22 + 0.87 * sin(5 * a)))
        ));

      return [
        (0.76 - 0.19 * bolsa - 0.21 * casca + 0.09 * centro) *
          polpa +
          0.13 * semente,
        (0.055 +
          0.091 * centro +
          0.075 * bolsa +
          0.03 * parede -
          0.065 * casca +
          0.31 * semente) * polpa,
        (0.021 +
          0.035 * centro +
          0.011 * bolsa +
          0.07 * semente) * polpa
      ];
    }

    // Anéis concêntricos e membranas da cebola roxa.
    const raio =
      r * (1 + 0.028 * sin(3 * a + 0.4)) +
      0.008 * sin(7 * a + r * 4) +
      0.009 * medio;

    const anel = abs(sin(raio * 23.4 + 0.45));
    const membrana = 1 - transicao(0.075, 0.35, anel);
    const borda = transicao(0.765, 0.9, raio);
    const fibra = 0.92 + 0.055 * medio + 0.025 * fino;

    return [
      (0.65 - 0.24 * membrana - 0.26 * borda) * fibra,
      (0.49 - 0.35 * membrana - 0.35 * borda) * fibra,
      (0.56 - 0.12 * membrana - 0.17 * borda) * fibra
    ];
  }

  for (let tipo = 0; tipo < 6; tipo++) {
    const ox = (tipo % 3) * lado;
    const oy = floor(tipo / 3) * lado;

    for (let j = 0; j < lado; j++) {
      const z = ((j + 0.5) / lado) * 2 - 1;

      for (let i = 0; i < lado; i++) {
        const x = ((i + 0.5) / lado) * 2 - 1;
        const rgb = pixel(tipo, x, z);
        const k = ((oy + j) * largura + ox + i) * 4;

        dados[k] = Math.round(sat(rgb[0]) * 255);
        dados[k + 1] = Math.round(sat(rgb[1]) * 255);
        dados[k + 2] = Math.round(sat(rgb[2]) * 255);
        dados[k + 3] = 255;
      }
    }
  }

  atlas = new THREE.DataTexture(
    dados,
    largura,
    altura,
    THREE.RGBAFormat,
    THREE.UnsignedByteType
  );

  atlas.name = 'Lanche · ingredientes';
  atlas.colorSpace = THREE.NoColorSpace;
  atlas.generateMipmaps = true;
  atlas.minFilter = THREE.LinearMipmapLinearFilter;
  atlas.magFilter = THREE.LinearFilter;
  atlas.needsUpdate = true;

  return atlas;
}

const materiais = new Map<string, THREE.MeshStandardMaterial>();
const geometrias = new Map<string, THREE.BufferGeometry>();

function material(
  nome: string,
  aspereza: number,
  relevo: number
): THREE.MeshStandardMaterial {
  const existente = materiais.get(nome);
  if (existente) return existente;

  const mapa = relevo > 0 ? textura() : null;

  const m = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    vertexColors: true,
    map: mapa,
    bumpMap: mapa,
    bumpScale: relevo,
    roughness: aspereza,
    metalness: 0,
    side: THREE.FrontSide
  });

  m.name = `Lanche · ${nome}`;
  materiais.set(nome, m);
  return m;
}

// Coordenadas em milímetros durante a modelagem.
class Forma {
  readonly p: number[] = [];
  readonly c: number[] = [];
  readonly uv: number[] = [];
  readonly f: number[] = [];

  ponto(
    x: number,
    y: number,
    z: number,
    tinta: THREE.Color,
    tipo = -1,
    u = 0,
    v = 0
  ): number {
    const i = this.p.length / 3;
    this.p.push(x, y, z);
    this.c.push(tinta.r, tinta.g, tinta.b);

    if (tipo < 0) {
      this.uv.push(0.005, 0.0075);
    } else {
      this.uv.push(
        ((tipo % 3) + 0.5 + u * 0.5) / 3,
        (floor(tipo / 3) + 0.5 + v * 0.5) / 2
      );
    }

    return i;
  }

  copia(
    i: number,
    tinta: THREE.Color,
    tipo = -1,
    u = 0,
    v = 0
  ): number {
    return this.ponto(
      this.p[i * 3],
      this.p[i * 3 + 1],
      this.p[i * 3 + 2],
      tinta,
      tipo,
      u,
      v
    );
  }

  aro(
    n: number,
    criar: (a: number, i: number) => number
  ): number[] {
    const ids: number[] = [];

    for (let i = 0; i < n; i++) {
      ids.push(criar((i / n) * TAU, i));
    }

    return ids;
  }

  tri(a: number, b: number, c: number): void {
    this.f.push(a, b, c);
  }

  // Os aros seguem de baixo para cima ou de fora para dentro.
  liga(baixo: number[], cima: number[], fechar = true): void {
    const n = baixo.length;
    const total = fechar ? n : n - 1;

    for (let i = 0; i < total; i++) {
      const j = (i + 1) % n;
      this.tri(baixo[i], cima[i], baixo[j]);
      this.tri(baixo[j], cima[i], cima[j]);
    }
  }

  tampa(aro: number[], centro: number, cima: boolean): void {
    for (let i = 0; i < aro.length; i++) {
      const j = (i + 1) % aro.length;

      if (cima) this.tri(centro, aro[j], aro[i]);
      else this.tri(centro, aro[i], aro[j]);
    }
  }

  geometria(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();

    g.setAttribute(
      'position',
      new THREE.Float32BufferAttribute(this.p, 3)
    );
    g.setAttribute(
      'color',
      new THREE.Float32BufferAttribute(this.c, 3)
    );
    g.setAttribute(
      'uv',
      new THREE.Float32BufferAttribute(this.uv, 2)
    );

    g.setIndex(this.f);
    g.scale(0.001, 0.001, 0.001);
    g.computeVertexNormals();
    g.computeBoundingSphere();

    return g;
  }
}

function peca(
  chave: string,
  acabamento: THREE.MeshStandardMaterial,
  criar: (b: Forma) => void
): THREE.Mesh {
  let geometria = geometrias.get(chave);

  if (!geometria) {
    const b = new Forma();
    criar(b);
    geometria = b.geometria();
    geometria.name = `Lanche · ${chave}`;
    geometrias.set(chave, geometria);
  }

  const objeto = malha(geometria, acabamento);
  objeto.name = chave;
  return objeto;
}

// Altura exata sobre os triângulos da cúpula.
function alturaCasca(
  b: Forma,
  limite: number,
  x: number,
  z: number
): number {
  let alto = -Infinity;

  for (let k = 0; k < limite; k += 3) {
    const ia = b.f[k] * 3;
    const ib = b.f[k + 1] * 3;
    const ic = b.f[k + 2] * 3;

    const ax = b.p[ia];
    const az = b.p[ia + 2];
    const bx = b.p[ib] - ax;
    const bz = b.p[ib + 2] - az;
    const cx = b.p[ic] - ax;
    const cz = b.p[ic + 2] - az;
    const det = bx * cz - bz * cx;

    if (abs(det) < 1e-8) continue;

    const u = ((x - ax) * cz - (z - az) * cx) / det;
    const v = (bx * (z - az) - bz * (x - ax)) / det;

    if (u < -1e-6 || v < -1e-6 || u + v > 1.000001) {
      continue;
    }

    alto = max(
      alto,
      b.p[ia + 1] * (1 - u - v) +
        b.p[ib + 1] * u +
        b.p[ic + 1] * v
    );
  }

  return alto === -Infinity ? 0 : alto;
}

function gergelim(b: Forma, m: number, triste: boolean): void {
  const limite = b.f.length;
  const quantidade = triste ? 9 : 16;
  const fase = rnd(m * 13.87 + 5.2) * TAU;

  for (let i = 0; i < quantidade; i++) {
    const k = 331.7 + m * 43.1 + i * 17.37;
    const a = fase + i * 2.39996323 + (rnd(k) - 0.5) * 0.47;
    const d =
      sqrt((i + 0.32 + 0.4 * rnd(k + 1)) / quantidade) *
      (triste ? 49 : 55);

    const x = cos(a) * d;
    const z = sin(a) * d;
    const giro = rnd(k + 2) * TAU;
    const comprimento = 3.05 + 0.83 * rnd(k + 3);
    const largura = 1.17 + 0.49 * rnd(k + 4);
    const inclinacao = 1 - 0.23 * (d / 55) ** 2;
    const tom = rnd(k + 5);

    const clara = triste
      ? entre('#b9a17a', '#c4b087', tom)
      : entre('#d1b27c', '#e2cb9e', tom);

    const lateral = clara.clone().multiplyScalar(0.77);
    const crista = clara.clone().multiplyScalar(1.04);

    function grao(
      u: number,
      v: number,
      h: number,
      tinta: THREE.Color
    ): number {
      const dx =
        comprimento * u * cos(giro) - largura * v * sin(giro);
      const dz =
        comprimento * u * sin(giro) + largura * v * cos(giro);

      const radial = (dx * cos(a) + dz * sin(a)) * (1 - inclinacao);
      const px = x + dx - radial * cos(a);
      const pz = z + dz - radial * sin(a);
      const py = alturaCasca(b, limite, px, pz);

      return b.ponto(px, py + h, pz, tinta);
    }

    const v0 = grao(-1, 0, -0.12, lateral);
    const v1 = grao(-0.56, -0.96, -0.13, lateral);
    const v2 = grao(0.31, -0.76, -0.12, lateral);
    const v3 = grao(1, 0, -0.09, lateral);
    const v4 = grao(0.31, 0.76, -0.12, lateral);
    const v5 = grao(-0.56, 0.96, -0.13, lateral);
    const p = grao(-0.36, 0, 1.17, crista);
    const q = grao(0.33, 0, 0.84, clara);

    b.tri(p, v1, v0);
    b.tri(p, v2, v1);
    b.tri(p, q, v2);
    b.tri(q, v3, v2);
    b.tri(q, v4, v3);
    b.tri(q, v5, v4);
    b.tri(q, p, v5);
    b.tri(p, v0, v5);
  }
}

function cupula(m: number, triste: boolean): THREE.Group {
  const acabamento = material(
    triste ? 'pão seco' : 'brioche',
    triste ? 0.83 : 0.49,
    triste ? 0.0006 : 0.00038
  );

  const objeto = peca(`pão-${m}-${triste}`, acabamento, b => {
    const n = 24;
    const fase = rnd(m * 7.39 + 1.6) * TAU;
    const tom = rnd(m * 3.17 + 9.4);

    const perfil: [number, number, string, string, number][] = [
      [62, 0, '#c78c4c', '#a58a60', 0.94],
      [69, 2.8, '#e2b372', '#c4ac80', 0.88],
      [72, 9.3, '#dfa45b', '#c5a779', 0.79],
      [70, 18.2, '#db8c39', '#bca074', 0.68],
      [62, 32.1, '#d47a28', '#b89a6f', 0.54],
      [48, 43.5, '#c76820', '#b39569', 0.37],
      [27, 50.1, '#b95919', '#a98e66', 0.19]
    ];

    const aros: number[][] = [];

    for (let j = 0; j < perfil.length; j++) {
      const [raio, altura, boa, ruim, uv] = perfil[j];

      const aro = b.aro(n, (a, i) => {
        const onda =
          0.74 * sin(3 * a + fase) +
          0.47 * sin(5 * a - fase * 1.3) +
          0.29 * sin(8 * a + fase * 0.7);

        const amassado =
          0.5 + 0.5 * cos(a - fase - 0.65);

        const variacao =
          rnd(m * 91.1 + i * 11.37 + j * 0.91) - 0.5;

        const r =
          raio +
          onda * (triste ? 1.85 : 0.92) +
          variacao * 0.64 -
          (triste ? 2.9 * amassado ** 5 : 0);

        const peso = altura / 52;
        const x =
          r * cos(a) * (triste ? 1.025 : 1) +
          peso * 1.04 * sin(fase);
        const z =
          r * sin(a) * (triste ? 0.964 : 1) +
          peso * 0.86 * cos(fase);

        let y = altura;

        if (j > 0) {
          y +=
            peso * (0.98 * sin(2 * a + fase) + 0.54 * onda) +
            0.34 * variacao;
        }

        if (triste) {
          y *= 0.622;
          y -=
            peso *
            (5.1 * amassado ** 4 +
              1.35 * sin(4 * a + fase) +
              0.65 * sin(7 * a));
        }

        const tinta = cor(
          triste ? ruim : boa,
          0.94 +
            0.1 * tom +
            0.034 * sin(3 * a + fase) +
            0.035 * variacao
        );

        return b.ponto(
          x,
          y,
          z,
          tinta,
          CASCA,
          uv * cos(a),
          uv * sin(a)
        );
      });

      if (j > 0) b.liga(aros[j - 1], aro);
      aros.push(aro);
    }

    const centro = b.ponto(
      1.1 * sin(fase),
      triste ? 27.6 : 52.1 + 0.65 * (tom - 0.5),
      0.9 * cos(fase),
      cor(triste ? '#a78d67' : '#b85a1c', 0.96 + 0.07 * tom),
      CASCA
    );

    b.tampa(aros[6], centro, true);

    const corte = aros[0].map((id, i) => {
      const a = (i / n) * TAU;
      return b.copia(
        id,
        cor(triste ? '#ad966c' : '#d5b177'),
        MIOLO,
        0.91 * cos(a),
        0.91 * sin(a)
      );
    });

    b.tampa(
      corte,
      b.ponto(
        0,
        0,
        0,
        cor(triste ? '#c0ab82' : '#dfc394'),
        MIOLO
      ),
      false
    );

    gergelim(b, m, triste);
  });

  const g = grupo(objeto);
  g.name = 'Coroa do brioche';
  return g;
}

export function pao(m: number): THREE.Group {
  return cupula(m, false);
}

function basePao(triste: boolean): THREE.Mesh {
  const acabamento = material(
    triste ? 'pão seco' : 'brioche',
    triste ? 0.83 : 0.49,
    triste ? 0.0006 : 0.00038
  );

  return peca(`base-${triste}`, acabamento, b => {
    const n = 22;
    const h = triste ? 18 : 24;

    const perfil: [number, number, string, string, number][] = [
      [60.8, 0, '#995321', '#816a4d', 0.3],
      [68.1, h * 0.22, '#bf6d28', '#a08761', 0.48],
      [70.5, h * 0.74, '#df9e51', '#baa174', 0.71],
      [67.3, h, '#d3a466', '#b39c73', 0.9]
    ];

    const aros: number[][] = [];

    for (let j = 0; j < perfil.length; j++) {
      const [raio, altura, boa, ruim, uv] = perfil[j];

      const aro = b.aro(n, (a, i) => {
        const r =
          raio +
          0.89 * sin(3 * a + 0.44) +
          0.59 * sin(7 * a - 0.15) +
          0.62 * (rnd(i * 3.6 + 8) - 0.5);

        const irregularidade =
          0.47 * sin(4 * a + 1.3) + 0.31 * sin(6 * a);

        const y =
          j === 0
            ? 0
            : altura +
              irregularidade * (triste ? 1.6 : 0.75) -
              (triste ? 0.8 * (1 + cos(a - 0.5)) : 0);

        return b.ponto(
          r * cos(a),
          y,
          r * sin(a) * (triste ? 0.967 : 1),
          cor(
            triste ? ruim : boa,
            0.96 + 0.065 * sin(3 * a + 1.1)
          ),
          CASCA,
          uv * cos(a),
          uv * sin(a)
        );
      });

      if (j > 0) b.liga(aros[j - 1], aro);
      aros.push(aro);
    }

    const baixo = aros[0].map((id, i) => {
      const a = (i / n) * TAU;
      return b.copia(
        id,
        cor(triste ? '#826a4c' : '#a9612c'),
        CASCA,
        0.72 * cos(a),
        0.72 * sin(a)
      );
    });

    b.tampa(
      baixo,
      b.ponto(0, 0, 0, cor('#915026'), CASCA),
      false
    );

    const corte = aros[3].map((id, i) => {
      const a = (i / n) * TAU;
      return b.copia(
        id,
        cor(triste ? '#b49e76' : '#d5af75'),
        MIOLO,
        0.91 * cos(a),
        0.91 * sin(a)
      );
    });

    b.tampa(
      corte,
      b.ponto(
        0,
        h,
        0,
        cor(triste ? '#c1ac84' : '#e0c392'),
        MIOLO
      ),
      true
    );
  });
}

function discoCarne(n: number, triste: boolean): THREE.Mesh {
  return peca(
    `carne-${n}-${triste}`,
    material(
      triste ? 'carne passada' : 'crosta grelhada',
      triste ? 0.91 : 0.69,
      triste ? 0.0009 : 0.00165
    ),
    b => {
      const lados = 36;
      const fase = rnd(n * 8.13 + 5.71) * TAU;
      const h = triste ? 12.5 : 24;

      const perfil: [number, number, string, string, number][] = [
        [66.5, 0, '#512617', '#625b53', 0.94],
        [72.9, 0.135, '#71361c', '#786f63', 0.865],
        [74.1, 0.49, '#874627', '#8b8175', 0.765],
        [72.8, 0.866, '#64301b', '#756d63', 0.665],
        [66.4, 1, '#824123', '#897d70', 0.592]
      ];

      const aros: number[][] = [];

      for (let j = 0; j < perfil.length; j++) {
        const [raio, frac, boa, ruim, uv] = perfil[j];

        const aro = b.aro(lados, (a, i) => {
          const k = n * 133.63 + i * 9.43;
          const ruidoBorda = rnd(k + 41.3) - 0.5;
          const local = rnd(k + j * 27.19 + 1.1) - 0.5;

          const r =
            raio +
            1.16 * sin(3 * a + fase) +
            0.91 * sin(7 * a - fase * 0.6) +
            0.66 * sin(11 * a + fase) +
            3.27 * ruidoBorda +
            1.68 * local -
            (triste ? 3.8 : 0);

          const ondulacao =
            0.58 * sin(4 * a + fase) +
            0.43 * sin(9 * a - 0.71) +
            1.21 * local;

          const y =
            j === 0
              ? 0
              : h * frac +
                ondulacao * (triste ? 0.58 : 1) +
                (j === 2 ? 1.39 * ruidoBorda : 0);

          const tostado = rnd(k + 12.9 + 0.29 * j);
          const tinta = cor(
            triste ? ruim : boa,
            0.76 + 0.38 * tostado + 0.16 * local
          );

          if (!triste && j > 0 && j < 4) {
            tinta.lerp(
              cor('#351b10'),
              0.72 * transicao(0.58, 0.93, rnd(k + 25.1))
            );
          }

          return b.ponto(
            r * cos(a),
            y,
            r * sin(a) * (triste ? 0.976 : 1),
            tinta,
            CHAPA,
            uv * cos(a + fase),
            uv * sin(a + fase)
          );
        });

        if (j > 0) b.liga(aros[j - 1], aro);
        aros.push(aro);
      }

      const inferior = aros[0].map((id, i) => {
        const a = (i / lados) * TAU + fase;

        return b.copia(
          id,
          cor(triste ? '#615a50' : '#592b18'),
          CHAPA,
          0.61 * cos(a),
          0.61 * sin(a)
        );
      });

      b.tampa(
        inferior,
        b.ponto(
          0,
          0,
          0,
          cor(triste ? '#777064' : '#71371e'),
          CHAPA
        ),
        false
      );

      b.tampa(
        aros[4],
        b.ponto(
          0.8 * sin(fase),
          h + (triste ? 0.2 : 0.65),
          0.7 * cos(fase),
          cor(triste ? '#978c7d' : '#94502c'),
          CHAPA
        ),
        true
      );
    }
  );
}

export function carne(
  n = 0,
  triste = false
): THREE.Group {
  const g = grupo(discoCarne(n, triste));
  g.name = 'Hambúrguer de carne';
  return g;
}

function queijo(triste: boolean): THREE.Mesh {
  return peca(
    `queijo-${triste}`,
    material(
      triste ? 'queijo frio' : 'queijo fundido',
      triste ? 0.81 : 0.46,
      0
    ),
    b => {
      const passos = [-0.965, -0.81, -0.57, -0.22, 0.22, 0.57, 0.81];
      const giro = triste ? 0.18 : 0.47;
      const queda = [1.07, 0.86, 1.17, 0.94];

      const interno: number[] = [];
      const dobra: number[] = [];
      const borda: number[] = [];
      const inferior: number[] = [];

      for (let i = 0; i < 28; i++) {
        const canto = floor(i / 7);
        const t = passos[i % 7];
        const a = canto * Math.PI * 0.5 + atan2(t, 1) + giro;
        const dx = cos(a);
        const dz = sin(a);

        const alcance =
          (triste ? 59.8 : 63.7) * sqrt(1 + t * t);

        const excesso = max(0, alcance - 69.4);
        const fator = transicao(68, 87, alcance);

        const r0 = min(alcance - 4.7, 65);
        const r1 = min(alcance - 1.8, 72.1);

        const r2 = triste
          ? alcance
          : min(alcance, 72.1) +
            max(0, alcance - 72.1) * 0.32 +
            0.37 * sin(5 * a + 0.3);

        const varia =
          0.24 * sin(3 * a + 0.7) +
          0.14 * sin(9 * a - 0.1);

        const y0 = triste ? 0 : varia * 0.53;
        const y1 = triste
          ? 0
          : -0.29 - 1.27 * fator + varia;

        const y2 = triste
          ? -0.09
          : -0.63 -
            0.79 * excesso * queda[canto] -
            0.88 * fator +
            varia;

        const espessura = triste
          ? 3.5
          : 3.35 + 0.58 * fator + 0.28 * sin(4 * a);

        const desloca = triste ? 0 : fator * 0.72;

        interno.push(
          b.ponto(
            dx * r0,
            y0,
            dz * r0,
            cor(triste ? '#b8a978' : '#e9a724')
          )
        );

        dobra.push(
          b.ponto(
            dx * r1,
            y1,
            dz * r1,
            cor(triste ? '#beaf80' : '#f2b631')
          )
        );

        borda.push(
          b.ponto(
            dx * r2,
            y2,
            dz * r2,
            cor(
              triste ? '#bfaf7f' : '#efad25',
              0.96 + 0.045 * sin(5 * a)
            )
          )
        );

        inferior.push(
          b.ponto(
            dx * (r2 - desloca),
            y2 - espessura,
            dz * (r2 - desloca),
            cor(triste ? '#9f9166' : '#c97b13')
          )
        );
      }

      b.tampa(
        interno,
        b.ponto(0, 0.12, 0, cor(triste ? '#b5a675' : '#e69e1d')),
        true
      );

      b.liga(dobra, interno);
      b.liga(borda, dobra);

      if (triste) {
        const superiorDuro = borda.map(id =>
          b.copia(id, cor('#ad9d6d'))
        );
        const inferiorDuro = inferior.map(id =>
          b.copia(id, cor('#91825a'))
        );
        b.liga(inferiorDuro, superiorDuro);
      } else {
        b.liga(inferior, borda);
      }

      const fundo = inferior.map(id =>
        b.copia(id, cor(triste ? '#93865e' : '#ae6814'))
      );

      b.tampa(
        fundo,
        b.ponto(0, -3.8, 0, cor(triste ? '#958760' : '#b87314')),
        false
      );
    }
  );
}

function alface(triste: boolean): THREE.Mesh {
  return peca(
    `alface-${triste}`,
    material(
      triste ? 'alface murcha' : 'alface crespa',
      triste ? 0.88 : 0.65,
      triste ? 0.00021 : 0.00039
    ),
    b => {
      function folha(
        a: number,
        i: number,
        camada: number
      ): number {
        const nervura =
          sin(5 * a + 0.49) +
          0.53 * sin(8 * a - 0.72);

        const crespo =
          0.91 * sin(13 * a + 0.5) +
          0.73 * sin(19 * a - 0.91) +
          0.42 * sin(7 * a + 1.6);

        const ruido = rnd(371.2 + i * 13.17 + camada * 8.3) - 0.5;

        let r: number;
        let y: number;

        if (camada === 0) {
          r = 56 + 1.52 * nervura;
          y = 2.25 + 0.41 * nervura;
        } else if (camada === 1) {
          r = 70.2 + 1.72 * nervura + 1.13 * crespo;
          y = 3.28 + 1.77 * nervura + 0.82 * crespo;
        } else {
          r =
            80.3 +
            2.31 * nervura +
            2.24 * crespo +
            2.15 * ruido;
          y =
            2.96 +
            2.13 * nervura +
            3.38 * crespo +
            1.43 * ruido;
        }

        if (triste) {
          r -= camada * 2.5;
          y =
            y * 0.41 -
            (camada === 2
              ? 5.2 + 2.74 * sin(3 * a + 0.9)
              : camada * 0.68);
        }

        const angulo =
          a +
          (camada === 2
            ? 0.012 * sin(11 * a + 0.5) + 0.017 * ruido
            : 0);

        const tom = sat(
          0.46 +
          0.19 * nervura +
          0.11 * crespo +
          0.17 * ruido
        );

        const tinta = triste
          ? entre('#414b29', '#76733d', tom)
          : camada === 0
            ? entre('#317724', '#5c9b31', tom)
            : camada === 1
              ? entre('#438d26', '#79b53b', tom)
              : entre('#559f28', '#a0c94a', tom);

        return b.ponto(
          r * cos(angulo),
          y,
          r * sin(angulo),
          tinta,
          FOLHA,
          (r / 96) * cos(angulo),
          (r / 96) * sin(angulo)
        );
      }

      const interno = b.aro(24, (a, i) => folha(a, i, 0));
      const meio = b.aro(24, (a, i) => folha(a, i, 1));
      const externo = b.aro(48, (a, i) => folha(a, i, 2));

      const centro = b.ponto(
        0,
        triste ? 0.75 : 1.93,
        0,
        cor(triste ? '#49502e' : '#377727'),
        FOLHA
      );

      b.tampa(interno, centro, true);
      b.liga(meio, interno);

      for (let i = 0; i < 24; i++) {
        const j = (i + 1) % 24;
        const p = externo[2 * i];
        const q = externo[2 * i + 1];
        const r = externo[(2 * i + 2) % 48];

        b.tri(meio[i], q, p);
        b.tri(meio[i], meio[j], q);
        b.tri(meio[j], r, q);
      }

      // Verso da mesma folha, com normais e coloração próprias.
      const quantidade = b.p.length / 3;
      const faces = b.f.length;

      for (let i = 0; i < quantidade; i++) {
        const tinta = new THREE.Color(
          b.c[3 * i] * 0.73,
          b.c[3 * i + 1] * 0.79,
          b.c[3 * i + 2] * 0.69
        );

        const id = b.copia(i, tinta);
        b.uv[2 * id] = b.uv[2 * i];
        b.uv[2 * id + 1] = b.uv[2 * i + 1];
      }

      for (let i = 0; i < faces; i += 3) {
        b.tri(
          b.f[i] + quantidade,
          b.f[i + 2] + quantidade,
          b.f[i + 1] + quantidade
        );
      }
    }
  );
}

function rodela(
  b: Forma,
  tipo: number,
  x: number,
  y: number,
  z: number,
  raio: number,
  h: number,
  fase: number,
  triste: boolean
): void {
  const cebola = tipo === CEBOLA;
  const n = 16;
  const baixo: number[] = [];
  const alto: number[] = [];
  const corteBaixo: number[] = [];
  const corteAlto: number[] = [];

  const tintaCorte = triste
    ? cebola
      ? cor('#b5a598')
      : cor('#c5a598')
    : cor('#ffffff');

  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU + fase;
    const curva =
      0.73 * sin(3 * a + fase) +
      0.49 * sin(5 * a - fase) +
      0.39 * (rnd(82.1 + i * 3.97 + fase) - 0.5);

    const r = raio + curva * (cebola ? 0.56 : 1.13);
    const px = x + r * cos(a);
    const pz = z + r * sin(a) * (cebola ? 0.971 : 0.987);

    const inclinacao =
      0.51 * sin(a + fase * 2.1) +
      0.23 * sin(3 * a - 0.34);

    const py = y + inclinacao;
    const luz = 0.92 + 0.074 * sin(3 * a + fase);

    const inferior = cebola
      ? cor(triste ? '#694052' : '#722450', luz)
      : cor(triste ? '#78382e' : '#a21e12', luz);

    const superior = cebola
      ? cor(triste ? '#87586b' : '#aa4a81', luz)
      : cor(triste ? '#9a4c3c' : '#da3020', luz);

    const id0 = b.ponto(px, py, pz, inferior);
    const id1 = b.ponto(
      px - 0.3 * cos(a),
      py + h + 0.13 * curva,
      pz - 0.3 * sin(a),
      superior
    );

    baixo.push(id0);
    alto.push(id1);

    const u = 0.91 * cos(a - fase * 0.73);
    const v = 0.91 * sin(a - fase * 0.73);

    corteBaixo.push(
      b.copia(
        id0,
        tintaCorte.clone().multiplyScalar(0.66),
        tipo,
        u,
        v
      )
    );

    corteAlto.push(b.copia(id1, tintaCorte, tipo, u, v));
  }

  b.liga(baixo, alto);

  b.tampa(
    corteBaixo,
    b.ponto(
      x,
      y,
      z,
      tintaCorte.clone().multiplyScalar(0.7),
      tipo
    ),
    false
  );

  b.tampa(
    corteAlto,
    b.ponto(
      x,
      y + h + (cebola ? 0.02 : 0.19),
      z,
      tintaCorte,
      tipo
    ),
    true
  );
}

function molho(b: Forma, triste: boolean): void {
  const fora: number[] = [];
  const acima: number[] = [];
  const dentro: number[] = [];
  const escala = triste ? 0.72 : 1;

  const luz = cor(triste ? '#a99065' : '#dfa565');
  const corpo = cor(triste ? '#9c8058' : '#d38c4a');
  const sombra = cor(triste ? '#826545' : '#ae6333');

  for (let i = 0; i < 16; i++) {
    const t = i / 15;
    const a = -0.58 + 4.27 * t;
    const dx = cos(a);
    const dz = sin(a);

    const ondula =
      2.34 * sin(4 * a + 0.56) +
      1.59 * sin(7 * a - 0.86);

    const r =
      (triste ? 52.3 : 56.9) +
      ondula -
      4.8 * (1 - sin(t * Math.PI)) ** 4;

    const x = -5.1 + r * dx;
    const z = 15.8 + r * dz;

    const gota =
      1.7 * pow(max(0, cos(5 * a + 0.3)), 5) +
      0.93 * pow(max(0, cos(3 * a - 0.5)), 4);

    const y =
      (18.62 +
        0.73 * sin(4 * a + 0.81) -
        gota) * escala;

    const espessura =
      (2.45 +
        0.45 * sin(6 * a - 0.4) +
        0.34 * gota) *
      (triste ? 0.68 : 1) *
      (0.32 + 0.68 * min(1, sin(t * Math.PI) * 5));

    fora.push(
      b.ponto(
        x + dx * espessura,
        y - 0.43 * espessura,
        z + dz * espessura,
        corpo
      )
    );

    acima.push(
      b.ponto(
        x - dx * 0.55 * espessura,
        y + espessura,
        z - dz * 0.55 * espessura,
        luz
      )
    );

    dentro.push(
      b.ponto(
        x - dx * 0.73 * espessura,
        y - 0.92 * espessura,
        z - dz * 0.73 * espessura,
        sombra
      )
    );
  }

  b.liga(fora, acima, false);
  b.liga(acima, dentro, false);
  b.liga(dentro, fora, false);

  b.tri(fora[0], dentro[0], acima[0]);
  b.tri(fora[15], acima[15], dentro[15]);
}

function salada(triste: boolean): THREE.Mesh {
  return peca(
    `salada-${triste}`,
    material(
      triste ? 'hortaliças passadas' : 'hortaliças frescas',
      triste ? 0.78 : 0.48,
      0.00017
    ),
    b => {
      const k = triste ? 0.72 : 1;

      rodela(
        b,
        TOMATE,
        -13.6,
        2.91 * k,
        6.3,
        triste ? 56.8 : 61.4,
        7.49 * k,
        0.31,
        triste
      );

      rodela(
        b,
        TOMATE,
        13.2,
        9.79 * k,
        9.4,
        triste ? 55.9 : 60.7,
        7.38 * k,
        1.83,
        triste
      );

      rodela(
        b,
        CEBOLA,
        -5.1,
        16.37 * k,
        15.8,
        triste ? 51.6 : 56.3,
        5.15 * k,
        0.72,
        triste
      );

      molho(b, triste);
    }
  );
}

/**
 * 1: base. 2: base, carne e queijo. 3: lanche completo.
 * O grupo topo mantém a origem no fundo do lanche.
 */
export function hamburguer(
  triste = false
): {
  g: THREE.Group;
  estado: (n: number) => void;
  topo: THREE.Group;
} {
  const g = new THREE.Group();
  const recheio = new THREE.Group();
  const topo = new THREE.Group();

  g.name = triste ? 'Hambúrguer triste' : 'Hambúrguer';
  recheio.name = 'Carne e queijo';
  topo.name = 'Pão e salada';

  const alturaBase = triste ? 18 : 24;
  const alturaCarne = triste ? 12.5 : 24;
  const inicioCarne = alturaBase - 0.7;
  const nivel =
    inicioCarne + alturaCarne + (triste ? 3.05 : 4.05);

  const base = basePao(triste);

  const bife = carne(0, triste);
  bife.position.set(
    triste ? -0.0016 : 0.0007,
    inicioCarne * 0.001,
    triste ? 0.0014 : -0.0005
  );
  bife.rotation.y = triste ? -0.21 : 0.09;

  const fatia = queijo(triste);
  fatia.position.set(
    triste ? 0.0028 : -0.0009,
    nivel * 0.001,
    triste ? -0.0017 : 0.0008
  );

  recheio.add(bife, fatia);

  const folhas = alface(triste);
  folhas.position.set(
    0.0005,
    nivel * 0.001,
    triste ? -0.0011 : 0.0004
  );
  folhas.rotation.y = triste ? -0.31 : 0.13;

  const rodelas = salada(triste);
  rodelas.position.y = nivel * 0.001;

  const tampa = cupula(7.3, triste);
  tampa.position.set(
    triste ? 0.0036 : -0.0011,
    (nivel + 20.63 * (triste ? 0.72 : 1)) * 0.001,
    triste ? -0.0024 : 0.0008
  );
  tampa.rotation.y = triste ? 0.36 : -0.12;

  topo.add(folhas, rodelas, tampa);
  g.add(base, recheio, topo);

  const estado = (n: number): void => {
    recheio.visible = n > 1;
    topo.visible = n > 2;
  };

  return { g, estado, topo };
}
