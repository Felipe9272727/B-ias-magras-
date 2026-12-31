import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {
  caixa, cil, clamp, COR, foto, malha, mat, NOME, pinta, rnd, suave,
  type Marca, type Vec,
} from './base';
import { TUBO } from './gente';
import { emblema } from './roupa';

const PI = Math.PI;
const MEIA = PI / 2;

const ACO = '#586779';
const FERRO = '#303c50';
const GRAFITE = '#192333';
const BORDA = '#8797a6';
const ZINCO = '#b6c4c8';
const MARFIM = '#e1dbcc';
const PRETO = '#111722';
const VIDRO = '#243c50';
const AMARELO = '#efa934';
const VERMELHO = '#b83932';

type Tom = string | THREE.Color | THREE.Material;
type Giro = Vec | THREE.Quaternion;

const luz = (cor: string, forca = 1) =>
  new THREE.Color(cor).multiplyScalar(forca);

const vetor = (p: Vec) => new THREE.Vector3(...p);

const vertical = new THREE.Vector3(0, 1, 0);

const TORRES: [number, number][] = [
  [-8, 21],
  [-4.2, 17],
];

// Cada material resulta em uma única malha estática.
class Oficina {
  private lotes = new Map<THREE.Material, THREE.BufferGeometry[]>();

  private metal = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.54,
    metalness: 0.38,
    emissive: '#070b12',
  });

  private iluminado = new THREE.MeshBasicMaterial({
    vertexColors: true,
  });

  readonly tijolo = foto('tijolo', {
    cor: '#ad8270',
    esc: 0.18,
    r: 0.86,
  });

  readonly concreto = foto('cimento', {
    cor: '#a5a5a1',
    esc: 0.37,
    r: 0.84,
  });

  readonly portao = foto('portaaco', {
    cor: '#a9b7c2',
    esc: 0.45,
    r: 0.58,
    m: 0.27,
  });

  readonly borracha = mat('#10151c', {
    r: 0.94,
    m: 0.03,
  });

  readonly aluminio = mat('#a9b9c2', {
    r: 0.39,
    m: 0.57,
  });

  readonly sinal = new THREE.MeshBasicMaterial({
    color: new THREE.Color('#ff2813').multiplyScalar(3),
    fog: true,
  });

  readonly adesivo: THREE.MeshBasicMaterial;

  constructor(q: Marca) {
    const mapa = pinta(1024, 256, (c) => {
      c.clearRect(0, 0, 1024, 256);
      c.fillStyle = '#fff9e9';
      c.font = '700 184px "JetBrains Mono"';
      c.textAlign = 'center';
      c.textBaseline = 'middle';

      for (let i = 0; i < 3; i++) {
        c.fillText(`0${i + 1}`, 128 + i * 256, 137);
      }

      emblema(c, q, 896, 128, 98, '#ffffff', 0.16);
    });

    this.adesivo = new THREE.MeshBasicMaterial({
      map: mapa,
      transparent: true,
      alphaTest: 0.12,
      depthWrite: false,
    });
  }

  por(
    geometria: THREE.BufferGeometry,
    tom: Tom,
    p: Vec = [0, 0, 0],
    giro?: Giro,
  ) {
    const g = geometria.index
      ? geometria.toNonIndexed()
      : geometria;

    let material: THREE.Material;

    if (typeof tom === 'string' || tom instanceof THREE.Color) {
      const cor = typeof tom === 'string'
        ? new THREE.Color(tom)
        : tom;

      material = typeof tom === 'string'
        ? this.metal
        : this.iluminado;

      const n = g.getAttribute('position').count;
      const cores = new Float32Array(n * 3);

      for (let i = 0; i < n; i++) {
        cores[i * 3] = cor.r;
        cores[i * 3 + 1] = cor.g;
        cores[i * 3 + 2] = cor.b;
      }

      g.setAttribute('color', new THREE.BufferAttribute(cores, 3));
    } else {
      material = tom;
    }

    if (!g.getAttribute('uv')) {
      const n = g.getAttribute('position').count;
      g.setAttribute('uv', new THREE.BufferAttribute(
        new Float32Array(n * 2), 2,
      ));
    }

    if (!g.getAttribute('normal')) g.computeVertexNormals();

    if (giro) {
      if (giro instanceof THREE.Quaternion) {
        g.applyQuaternion(giro);
      } else {
        g.applyQuaternion(
          new THREE.Quaternion().setFromEuler(
            new THREE.Euler(...giro),
          ),
        );
      }
    }

    g.translate(...p);

    let lote = this.lotes.get(material);
    if (!lote) {
      lote = [];
      this.lotes.set(material, lote);
    }
    lote.push(g);
  }

  bloco(
    tom: Tom,
    x: number, y: number, z: number,
    l: number, a: number, p: number,
    giro?: Giro,
  ) {
    this.por(caixa(l, a, p), tom, [x, y, z], giro);
  }

  redondo(
    tom: Tom,
    x: number, y: number, z: number,
    l: number, a: number, p: number,
    raio: number,
    giro?: Giro,
  ) {
    this.por(
      new RoundedBoxGeometry(l, a, p, 1, raio),
      tom, [x, y, z], giro,
    );
  }

  cilindro(
    tom: Tom,
    x: number, y: number, z: number,
    cima: number, baixo: number, altura: number,
    lados = 16,
    giro?: Giro,
  ) {
    this.por(
      cil(cima, baixo, altura, lados),
      tom, [x, y, z], giro,
    );
  }

  disco(
    tom: Tom,
    x: number, y: number, z: number,
    raio: number,
    lados = 16,
    giro: Vec = [-MEIA, 0, 0],
  ) {
    this.por(
      new THREE.CircleGeometry(raio, lados),
      tom, [x, y, z], giro,
    );
  }

  aro(
    tom: Tom,
    x: number, y: number, z: number,
    raio: number, espessura: number,
    lados = 16,
    arco = 2 * PI,
    giro: Vec = [MEIA, 0, 0],
  ) {
    this.por(
      new THREE.TorusGeometry(
        raio, espessura, 5, lados, arco,
      ),
      tom, [x, y, z], giro,
    );
  }

  haste(tom: Tom, de: Vec, ate: Vec, raio: number, lados = 7) {
    const a = vetor(de);
    const b = vetor(ate);
    const d = b.clone().sub(a);
    const h = d.length();
    if (h < 0.001) return;

    const meio = a.add(b).multiplyScalar(0.5);
    const giro = new THREE.Quaternion().setFromUnitVectors(
      vertical, d.normalize(),
    );

    this.por(
      new THREE.CylinderGeometry(
        raio, raio, h, lados, 1, true,
      ),
      tom,
      [meio.x, meio.y, meio.z],
      giro,
    );
  }

  viga(
    tom: Tom,
    de: Vec, ate: Vec,
    largura: number,
    profundidade = largura,
  ) {
    const a = vetor(de);
    const b = vetor(ate);
    const d = b.clone().sub(a);
    const h = d.length();
    if (h < 0.001) return;

    const meio = a.add(b).multiplyScalar(0.5);
    const giro = new THREE.Quaternion().setFromUnitVectors(
      vertical, d.normalize(),
    );

    this.bloco(
      tom, meio.x, meio.y, meio.z,
      largura, h, profundidade, giro,
    );
  }

  plano(
    tom: Tom,
    x: number, y: number, z: number,
    l: number, a: number,
    giro?: Vec,
  ) {
    this.por(
      new THREE.PlaneGeometry(l, a),
      tom, [x, y, z], giro,
    );
  }

  face(tom: Tom, pontos: Vec[]) {
    const posicoes: number[] = [];
    const uv: number[] = [];

    for (let i = 1; i < pontos.length - 1; i++) {
      posicoes.push(...pontos[0], ...pontos[i], ...pontos[i + 1]);
      uv.push(0, 0, 1, 0, 1, 1);
    }

    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(
      posicoes, 3,
    ));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.computeVertexNormals();
    this.por(g, tom);
  }

  decalque(
    indice: number,
    x: number, y: number, z: number,
    l: number, a: number,
    giro?: Vec,
  ) {
    const g = new THREE.PlaneGeometry(l, a);
    const uv = g.getAttribute('uv');

    for (let i = 0; i < uv.count; i++) {
      uv.setX(i, (indice + 0.018 + uv.getX(i) * 0.964) / 4);
    }

    this.por(g, this.adesivo, [x, y, z], giro);
  }

  // Curvas curtas preservam o raio dos cotovelos.
  tubo(tom: Tom, pontos: Vec[], raio: number, curva = 0.28) {
    if (pontos.length < 2) return;

    let inicio = vetor(pontos[0]);

    for (let i = 1; i < pontos.length - 1; i++) {
      const anterior = vetor(pontos[i - 1]);
      const centro = vetor(pontos[i]);
      const seguinte = vetor(pontos[i + 1]);

      const r = Math.min(
        curva,
        centro.distanceTo(anterior) * 0.42,
        centro.distanceTo(seguinte) * 0.42,
      );

      const a = centro.clone().add(
        anterior.sub(centro).normalize().multiplyScalar(r),
      );

      const b = centro.clone().add(
        seguinte.sub(centro).normalize().multiplyScalar(r),
      );

      this.haste(
        tom,
        [inicio.x, inicio.y, inicio.z],
        [a.x, a.y, a.z],
        raio, 8,
      );

      this.por(
        new THREE.TubeGeometry(
          new THREE.QuadraticBezierCurve3(a, centro, b),
          4, raio, 8, false,
        ),
        tom,
      );

      inicio = b;
    }

    this.haste(
      tom,
      [inicio.x, inicio.y, inicio.z],
      pontos[pontos.length - 1],
      raio, 8,
    );
  }

  fechar(destino: THREE.Group) {
    for (const [material, geometrias] of this.lotes) {
      if (!geometrias.length) continue;

      const g = mergeGeometries(geometrias, false);
      g.computeBoundingSphere();

      const m = malha(g, material);

      if (material instanceof THREE.MeshBasicMaterial) {
        m.castShadow = false;
        m.receiveShadow = false;
      } else {
        m.castShadow = true;
        m.receiveShadow = true;
      }

      destino.add(m);

      for (const antiga of geometrias) antiga.dispose();
    }

    this.lotes.clear();
  }
}

function luzJanela(semente: number): THREE.Color {
  const v = rnd(semente * 17 + 51);
  const brilho = rnd(semente * 37 + 91);

  if (v < 0.13) {
    return luz('#35516a', 0.32 + brilho * 0.28);
  }

  if (v < 0.31) {
    return luz('#b8e0eb', 0.46 + brilho * 0.76);
  }

  return luz(
    v > 0.74 ? '#ffda91' : '#ffb966',
    0.49 + brilho * 1.18,
  );
}

// O eixo local da fachada acompanha a face externa.
function janela(
  o: Oficina,
  x: number, y: number, z: number,
  largura: number, altura: number,
  colunas: number, linhas: number,
  semente: number,
  lado: -1 | 0 | 1 = 0,
) {
  const giro: Vec = [0, lado * MEIA, 0];

  const ponto = (u: number, v: number, d: number): Vec => [
    x + (lado ? lado * d : u),
    y + v,
    z + (lado ? -lado * u : d),
  ];

  const barra = (
    tom: Tom,
    u: number, v: number, d: number,
    l: number, a: number, p: number,
  ) => {
    const pos = ponto(u, v, d);
    o.bloco(tom, ...pos, l, a, p, giro);
  };

  barra(GRAFITE, 0, 0, 0.055, largura, altura, 0.15);

  const dx = (largura - 0.15) / colunas;
  const dy = (altura - 0.15) / linhas;

  for (let i = 0; i < colunas; i++) {
    for (let j = 0; j < linhas; j++) {
      const u = (i - (colunas - 1) / 2) * dx;
      const v = (j - (linhas - 1) / 2) * dy;
      const p = ponto(u, v, 0.19);

      o.plano(
        luzJanela(semente + i * 11 + j * 71),
        ...p,
        dx - 0.063, dy - 0.065, giro,
      );
    }
  }

  for (let i = 0; i <= colunas; i++) {
    barra(
      FERRO,
      (i - colunas / 2) * dx, 0, 0.225,
      i === 0 || i === colunas ? 0.095 : 0.065,
      altura, 0.09,
    );
  }

  for (let j = 0; j <= linhas; j++) {
    barra(
      ACO,
      0, (j - linhas / 2) * dy, 0.235,
      largura, 0.075, 0.095,
    );
  }

  barra(BORDA, 0, -altura / 2 - 0.045, 0.18, largura + 0.18, 0.11, 0.34);
}

function galpao(o: Oficina, q: Marca) {
  const cor = COR[q];

  // As docas ficam recuadas para receber o caminhão dentro do lote.
  o.bloco(o.tijolo, 0, 3.64, -1.6, 25, 6.72, 13.8);

  for (const s of [-1, 1]) {
    o.bloco(o.tijolo, s * 10, 2.57, 6.9, 5, 4.58, 3.2);
    o.bloco(o.tijolo, s * 5, 2.57, 6.48, 5, 4.58, 2.36);
    o.bloco(o.concreto, s * 10, 0.68, 8.55, 4.96, 0.8, 0.2);
    o.bloco(o.concreto, s * 12.53, 0.65, 0, 0.2, 0.74, 17);
  }

  o.bloco(o.tijolo, 0, 5.93, 6.91, 25, 2.14, 3.18);

  o.bloco(o.concreto, 0, 6.98, 0, 25.27, 0.27, 17.22);
  o.bloco(FERRO, 0, 7.14, 0, 25.36, 0.15, 17.31);

  for (let i = 0; i <= 5; i++) {
    const x = -12.5 + i * 5;

    o.bloco(o.concreto, x, 3.64, 8.56, 0.4, 6.72, 0.46);
    o.bloco(BORDA, x, 3.62, 8.84, 0.19, 6.64, 0.11);
    o.bloco(FERRO, x, 0.7, 8.66, 0.52, 0.84, 0.53);
    o.bloco(ZINCO, x, 6.82, 8.68, 0.5, 0.25, 0.56);

    if (i > 0 && i < 5) {
      o.bloco(FERRO, x, 4.69, 7.12, 0.36, 0.36, 3.04);
    }
  }

  o.bloco(FERRO, 0, 4.96, 8.59, 25.4, 0.4, 0.49);
  o.bloco(BORDA, 0, 5.17, 8.79, 25.45, 0.09, 0.19);

  o.bloco(FERRO, 0, 6.91, 8.69, 25.45, 0.28, 0.35);
  o.bloco(cor, 0, 6.91, 8.9, 25.34, 0.145, 0.105);

  for (let i = 0; i < 5; i++) {
    janela(
      o, -10 + 5 * i, 6.01, 8.52,
      4.36, 1.35, 5, 2, 100 + i * 120,
    );
  }

  janela(o, -10, 2.96, 8.52, 3.86, 2.54, 4, 3, 801);

  for (const s of [-1, 1] as const) {
    for (let i = 0; i < 4; i++) {
      const z = -6.3 + i * 4.18;

      janela(
        o, s * 12.52, 5.72, z,
        3.48, 1.76, 4, 2,
        1200 + i * 85 + (s + 1) * 440, s,
      );

      if (i === 1 || i === 2) {
        janela(
          o, s * 12.52, 2.98, z,
          3.36, 2.07, 4, 2,
          2200 + i * 53 + (s + 1) * 150, s,
        );
      }
    }

    for (let i = 0; i <= 4; i++) {
      const z = -8.42 + i * 4.21;
      o.bloco(o.concreto, s * 12.56, 3.64, z, 0.35, 6.72, 0.33);
    }

    o.bloco(FERRO, s * 12.65, 4.53, 0, 0.25, 0.25, 17.1);
    o.bloco(BORDA, s * 12.65, 6.86, 0, 0.28, 0.19, 17.2);
  }

  // Entrada de funcionários.
  o.bloco(FERRO, 9.26, 1.89, 8.64, 2.38, 3.22, 0.26);

  for (const s of [-1, 1]) {
    const x = 9.26 + s * 0.535;
    o.bloco(ACO, x, 1.83, 8.83, 1.015, 3, 0.15);
    o.bloco(GRAFITE, x, 2.22, 8.95, 0.78, 1.42, 0.11);
    o.plano(luz('#94c6d8', 0.61), x, 2.22, 9.07, 0.65, 1.28);

    o.bloco(ZINCO, x, 0.68, 8.97, 0.88, 0.39, 0.085);
    o.haste(ZINCO, [9.26 + s * 0.16, 1.24, 9.08],
      [9.26 + s * 0.16, 1.72, 9.08], 0.042);
  }

  o.bloco(FERRO, 9.26, 3.63, 9.02, 2.88, 0.18, 1.25);
  o.bloco(cor, 9.26, 3.64, 9.69, 2.9, 0.14, 0.12);
  o.bloco(luz('#fff1c4', 2.4), 9.26, 3.48, 9.29, 1.46, 0.09, 0.27);

  o.bloco(ACO, 11.39, 1.93, 8.76, 1.19, 1.81, 0.43);
  o.bloco(BORDA, 11.39, 1.92, 9.02, 1.04, 1.62, 0.12);

  for (let i = 0; i < 5; i++) {
    o.bloco(FERRO, 11.39, 2.12 + i * 0.105, 9.115, 0.79, 0.052, 0.08);
  }

  o.bloco(AMARELO, 11.39, 1.57, 9.11, 0.38, 0.34, 0.08);
  o.bloco(luz('#55ef9d', 1.6), 11.68, 1.22, 9.13, 0.11, 0.11, 0.09);

  for (const x of [11.12, 11.65]) {
    o.tubo(ZINCO, [
      [x, 2.74, 8.89],
      [x, 4.32, 8.89],
      [12.2, 4.32, 8.89],
    ], 0.055, 0.16);
  }
}

function cobertura(o: Oficina) {
  const angulo = Math.atan2(3.1, 5);
  const comprimento = Math.hypot(5, 3.1);

  o.bloco(FERRO, 0, 7.24, -5.66, 25.12, 0.27, 5.8);
  o.bloco(BORDA, 0, 7.54, -8.48, 25.25, 0.57, 0.25);

  for (let i = 0; i < 5; i++) {
    const x = -12.5 + i * 5;
    const forma = new THREE.Shape();

    forma.moveTo(0, 0);
    forma.lineTo(5, 0);
    forma.lineTo(0, 3.1);
    forma.closePath();

    const dente = new THREE.ExtrudeGeometry(forma, {
      depth: 11.35,
      bevelEnabled: false,
      steps: 1,
    });

    o.por(dente, FERRO, [x, 7.12, -2.8]);

    o.bloco(
      i % 2 ? '#36485b' : '#3c4d62',
      x + 2.5, 8.73, 2.88,
      comprimento + 0.13, 0.17, 11.67,
      [0, 0, -angulo],
    );

    for (let j = 0; j < 8; j++) {
      const z = -2.66 + j * 1.58;
      o.bloco(
        ACO,
        x + 2.53, 8.84, z,
        comprimento + 0.06, 0.08, 0.075,
        [0, 0, -angulo],
      );
    }

    o.bloco(BORDA, x, 10.28, 2.88, 0.29, 0.23, 11.78);
    o.bloco(GRAFITE, x + 4.91, 7.29, 2.88, 0.24, 0.24, 11.67);

    // Panos de vidro verticais do lanternim.
    janela(
      o, x - 0.025, 8.64, 2.88,
      10.92, 2.43, 10, 2,
      3100 + i * 340, -1,
    );

    // Bandeiras triangulares seguem a inclinação da cobertura.
    for (let j = 0; j < 5; j++) {
      const a = 0.19 + j * 0.81;
      const b = a + 0.72;
      const ya = 10.22 - 0.62 * a - 0.24;
      const yb = 10.22 - 0.62 * b - 0.24;

      o.face(luzJanela(5400 + i * 100 + j * 13), [
        [x + a, 7.39, 8.625],
        [x + b, 7.39, 8.625],
        [x + b, yb, 8.625],
        [x + a, ya, 8.625],
      ]);

      const h = 10.01 - 0.62 * a - 7.33;

      o.bloco(
        ACO, x + a - 0.05, 7.33 + h / 2, 8.7,
        0.08, h, 0.13,
      );
    }

    o.bloco(BORDA, x + 2.5, 7.29, 8.7, 5, 0.15, 0.21);

    o.viga(
      BORDA,
      [x - 0.035, 10.28, 8.73],
      [x + 5.04, 7.13, 8.73],
      0.165, 0.22,
    );

    o.bloco(ACO, x, 8.72, 8.7, 0.17, 3.16, 0.23);
    o.bloco(FERRO, x + 1.23, 8.46, 8.705, 2.31, 0.081, 0.12);

    for (const z of [-2.74, 8.49]) {
      o.bloco(
        FERRO, x - 0.06, 8.65, z,
        0.2, 3.08, 0.19,
      );
    }
  }

  for (const s of [-1, 1]) {
    o.bloco(BORDA, s * 12.49, 7.52, -5.69, 0.23, 0.52, 5.63);
  }
}

function docas(o: Oficina, q: Marca) {
  const cor = COR[q];

  o.bloco(FERRO, 0, 4.76, 8.8, 15.36, 0.22, 1.85);
  o.bloco(BORDA, 0, 4.93, 8.81, 15.43, 0.14, 1.92);
  o.bloco(cor, 0, 4.82, 9.81, 15.4, 0.21, 0.13);

  for (let i = 0; i < 3; i++) {
    const x = -5 + i * 5;
    const z = i === 1 ? 5.34 : 7.7;
    const frente = z + 0.25;

    o.bloco(o.concreto, x, 0.76, z + 0.1, 4.66, 0.96, 0.42);
    o.bloco(ACO, x, 1.22, z + 0.21, 4.52, 0.15, 0.52);
    o.bloco(PRETO, x, 2.9, z + 0.04, 3.98, 3.39, 0.17);

    // Folhas articuladas e juntas horizontais.
    for (let j = 0; j < 8; j++) {
      const y = 1.47 + j * 0.395;

      o.bloco(o.portao, x, y, frente, 3.54, 0.368, 0.105);

      o.bloco(
        j % 2 ? ACO : BORDA,
        x, y - 0.15, frente + 0.09,
        3.46, 0.047, 0.065,
      );

      if (j === 5) {
        for (let n = -1; n <= 1; n++) {
          const xx = x + n * 1.02;
          o.bloco(GRAFITE, xx, y, frente + 0.12, 0.88, 0.27, 0.1);
          o.plano(
            luzJanela(6200 + i * 23 + n),
            xx, y, frente + 0.225,
            0.73, 0.17,
          );
        }
      }
    }

    for (const s of [-1, 1]) {
      const xx = x + s * 1.92;

      o.bloco(FERRO, xx, 2.87, frente, 0.24, 3.42, 0.37);
      o.bloco(BORDA, xx, 2.9, frente + 0.235, 0.1, 3.26, 0.11);

      o.redondo(
        o.borracha,
        x + s * 1.58, 0.95, z + 0.51,
        0.36, 1.15, 0.4, 0.067,
      );

      o.bloco(
        AMARELO,
        x + s * 1.58, 1.38, z + 0.735,
        0.29, 0.13, 0.07,
      );

      for (let j = 0; j < 3; j++) {
        o.bloco(
          ZINCO, x + s * 1.57,
          1.67 + j * 1.18, frente + 0.16,
          0.13, 0.105, 0.1,
        );
      }

      o.viga(
        FERRO,
        [x + s * 2.05, 4.03, 8.69],
        [x + s * 2.05, 4.73, 9.53],
        0.104,
      );
    }

    o.bloco(FERRO, x, 4.47, frente, 4.09, 0.23, 0.42);
    o.bloco(o.borracha, x, 1.3, z + 0.49, 2.54, 0.12, 0.47);

    o.bloco(GRAFITE, x, 4.39, 9.27, 1.29, 0.25, 0.49);
    o.bloco(luz('#ffdf9c', 2.9), x, 4.34, 9.56, 1.06, 0.14, 0.12);
    o.bloco(luz('#ffd88d', 2.1), x, 4.23, 9.27, 1.05, 0.09, 0.34);

    o.bloco(GRAFITE, x - 1.75, 4.84, 9.91, 0.94, 0.61, 0.12);
    o.decalque(i, x - 1.75, 4.84, 10.035, 0.79, 0.58);

    o.bloco(PRETO, x + 2.05, 2.03, frente + 0.27, 0.27, 0.65, 0.17);
    o.disco(
      luz(i === 1 ? '#ff4631' : '#66ff9a', 2.1),
      x + 2.05, 2.14, frente + 0.42,
      0.083, 8, [0, 0, 0],
    );

    for (const s of [-1, 1]) {
      const xx = x + s * 2.11;
      const zz = i === 1 ? 8.2 : 9.13;

      o.cilindro(AMARELO, xx, 0.88, zz, 0.095, 0.12, 1.2, 10);
      o.cilindro(GRAFITE, xx, 1.12, zz, 0.125, 0.125, 0.22, 10);
    }
  }
}

function caminhao(o: Oficina, q: Marca) {
  const cor = COR[q];

  o.bloco(PRETO, 0, 0.83, 9.22, 1.73, 0.35, 5.76);

  for (const s of [-1, 1]) {
    o.bloco(FERRO, s * 0.69, 0.95, 9.28, 0.19, 0.26, 5.89);
  }

  for (const z of [7.18, 8.14, 11.54]) {
    o.haste(PRETO, [-1.09, 0.752, z], [1.09, 0.752, z], 0.119, 8);

    for (const s of [-1, 1]) {
      const x = s * 1.04;

      o.cilindro(
        o.borracha,
        x, 0.752, z,
        0.465, 0.465, 0.34, 16,
        [0, 0, MEIA],
      );

      o.cilindro(
        BORDA,
        s * 1.235, 0.752, z,
        0.286, 0.286, 0.1, 12,
        [0, 0, MEIA],
      );

      o.cilindro(
        FERRO,
        s * 1.313, 0.752, z,
        0.175, 0.175, 0.075, 10,
        [0, 0, MEIA],
      );

      o.disco(
        ZINCO,
        s * 1.395, 0.752, z,
        0.086, 8, [0, s * MEIA, 0],
      );
    }
  }

  // Baú isotérmico com cantoneiras e travessas.
  o.redondo(cor, 0, 2.53, 8.22, 2.55, 2.66, 4.46, 0.105);
  o.bloco(ZINCO, 0, 1.27, 8.22, 2.64, 0.19, 4.54);
  o.bloco(MARFIM, 0, 3.88, 8.22, 2.61, 0.12, 4.51);

  for (const s of [-1, 1]) {
    for (const z of [6.04, 10.41]) {
      o.bloco(ZINCO, s * 1.27, 2.55, z, 0.119, 2.72, 0.13);
    }

    o.bloco(
      MARFIM, s * 1.305, 1.68, 8.22,
      0.076, 0.18, 4.28,
    );

    o.bloco(
      BORDA, s * 1.31, 3.64, 8.22,
      0.08, 0.11, 4.32,
    );

    o.decalque(
      3, s * 1.37, 2.68, 8.25,
      1.69, 1.69, [0, s * MEIA, 0],
    );

    for (let i = 0; i < 4; i++) {
      o.bloco(
        luz('#ff962e', 1.4),
        s * 1.37, 1.37, 6.49 + i * 1.12,
        0.074, 0.11, 0.2,
      );
    }
  }

  o.bloco(cor, 0, 3.96, 8.22, 2.26, 0.065, 4.14);
  o.decalque(3, 0, 4.052, 8.22, 1.83, 1.83, [-MEIA, 0, 0]);

  for (const x of [-1.03, 1.03]) {
    o.bloco(ZINCO, x, 3.995, 8.22, 0.075, 0.085, 4.19);
  }

  // Cabine avançada.
  o.redondo(cor, 0, 1.74, 11.53, 2.45, 1.7, 2.06, 0.17);
  o.redondo(cor, 0, 2.64, 11.45, 2.38, 1.08, 1.86, 0.19);

  o.bloco(GRAFITE, 0, 2.57, 12.36, 2.21, 1.03, 0.16, [-0.13, 0, 0]);

  for (const s of [-1, 1]) {
    o.bloco(
      VIDRO, s * 0.526, 2.595, 12.47,
      0.974, 0.82, 0.085, [-0.13, 0, 0],
    );

    o.bloco(
      luz('#92c6d6', 0.23),
      s * 0.526, 2.86, 12.49,
      0.91, 0.105, 0.08, [-0.13, 0, 0],
    );

    o.bloco(
      GRAFITE, s * 1.199, 2.57, 11.54,
      0.11, 0.99, 1.4,
    );

    o.bloco(
      VIDRO, s * 1.284, 2.59, 11.55,
      0.077, 0.79, 1.21,
    );

    o.bloco(
      BORDA, s * 1.27, 1.9, 11.01,
      0.1, 0.09, 0.35,
    );

    o.bloco(
      FERRO, s * 1.19, 1.22, 10.83,
      0.31, 0.15, 0.58,
    );

    o.haste(
      FERRO,
      [s * 1.15, 2.75, 12.04],
      [s * 1.51, 2.75, 12.15],
      0.043,
    );

    o.redondo(
      GRAFITE, s * 1.51, 2.56, 12.15,
      0.2, 0.48, 0.22, 0.059,
    );

    o.bloco(
      BORDA, s * 1.51, 2.56, 12.285,
      0.14, 0.34, 0.07,
    );

    o.haste(
      PRETO,
      [s * 0.13, 2.165, 12.61],
      [s * 0.84, 2.36, 12.58],
      0.025, 5,
    );
  }

  o.redondo(cor, 0, 3.19, 11.47, 2.48, 0.23, 2.01, 0.095);
  o.bloco(GRAFITE, 0, 3.13, 12.48, 2.39, 0.12, 0.23);

  for (const x of [-0.86, -0.43, 0, 0.43, 0.86]) {
    o.bloco(luz('#ffab3e', 1.8), x, 3.225, 12.56, 0.145, 0.084, 0.09);
  }

  o.bloco(GRAFITE, 0, 1.57, 12.61, 1.46, 0.67, 0.17);

  for (let i = 0; i < 4; i++) {
    o.bloco(
      ACO, 0, 1.32 + i * 0.144, 12.73,
      1.32, 0.055, 0.076,
    );
  }

  for (const s of [-1, 1]) {
    o.bloco(PRETO, s * 0.958, 1.57, 12.61, 0.39, 0.57, 0.2);
    o.bloco(
      luz('#eaffff', 2.2),
      s * 0.958, 1.65, 12.764,
      0.292, 0.24, 0.1,
    );
    o.bloco(
      luz('#ffad41', 1.7),
      s * 0.958, 1.409, 12.764,
      0.292, 0.102, 0.1,
    );
  }

  o.redondo(BORDA, 0, 1.038, 12.58, 2.52, 0.29, 0.37, 0.072);
  o.bloco(MARFIM, 0, 1.06, 12.82, 0.55, 0.16, 0.075);
  o.bloco(GRAFITE, 0, 1.06, 12.88, 0.38, 0.048, 0.04);
}

function chamines(o: Oficina) {
  for (const [x, h] of TORRES) {
    const z = -5.2;
    const raio = (y: number) => 1.45 - 0.4 * y / h;

    o.cilindro(o.tijolo, x, h / 2, z, 1.05, 1.45, h, 24);
    o.cilindro(o.concreto, x, 7.7, z, 1.53, 1.62, 0.87, 20);
    o.cilindro(FERRO, x, 8.17, z, 1.51, 1.54, 0.2, 20);

    const aneis = [9.1, 11.65, 14.2, 16.75, 19.3];

    for (const y of aneis) {
      if (y > h - 2.9) continue;
      const r = raio(y);

      o.cilindro(FERRO, x, y, z, r + 0.08, r + 0.09, 0.145, 20);
      o.cilindro(BORDA, x, y + 0.125, z, r + 0.1, r + 0.1, 0.073, 20);
    }

    o.cilindro(MARFIM, x, h - 2.18, z, 1.15, 1.185, 1.48, 24);
    o.cilindro(VERMELHO, x, h - 1.04, z, 1.15, 1.17, 0.81, 24);

    for (const y of [h - 2.98, h - 1.43, h - 0.58]) {
      o.cilindro(FERRO, x, y, z, 1.2, 1.2, 0.14, 24);
    }

    o.cilindro(GRAFITE, x, h - 0.19, z, 1.22, 1.16, 0.35, 24);

    o.por(
      new THREE.RingGeometry(0.79, 1.23, 24),
      BORDA, [x, h + 0.04, z], [-MEIA, 0, 0],
    );

    o.disco(PRETO, x, h + 0.043, z, 0.785, 24);

    // Escada e gaiola acompanham a conicidade da chaminé.
    const frente = (y: number) => z + raio(y) + 0.25;
    const y0 = 7.75;
    const y1 = h + 0.46;

    for (const s of [-1, 1]) {
      o.haste(
        ZINCO,
        [x + s * 0.32, y0, frente(y0)],
        [x + s * 0.32, y1, frente(y1)],
        0.043,
      );
    }

    for (let y = y0 + 0.23; y < h + 0.23; y += 0.365) {
      o.bloco(
        BORDA, x, y, frente(y),
        0.71, 0.05, 0.065,
      );
    }

    for (let y = 9.44; y < h; y += 1.56) {
      o.aro(
        BORDA, x, y, frente(y),
        0.45, 0.032, 8, PI,
      );

      for (const s of [-1, 1]) {
        o.haste(
          FERRO,
          [x + s * 0.32, y, frente(y) - 0.33],
          [x + s * 0.32, y, frente(y) + 0.035],
          0.045, 5,
        );
      }
    }

    for (const a of [PI / 4, PI / 2, 3 * PI / 4]) {
      o.haste(
        BORDA,
        [
          x + Math.cos(a) * 0.45,
          9.44,
          frente(9.44) + Math.sin(a) * 0.45,
        ],
        [
          x + Math.cos(a) * 0.45,
          h - 0.07,
          frente(h - 0.07) + Math.sin(a) * 0.45,
        ],
        0.025, 5,
      );
    }

    const bx = x + 0.82;
    const bz = z + 0.32;

    o.cilindro(FERRO, bx, h + 0.26, bz, 0.082, 0.105, 0.52, 8);
    o.cilindro(PRETO, bx, h + 0.54, bz, 0.19, 0.19, 0.13, 10);
    o.cilindro(o.sinal, bx, h + 0.72, bz, 0.137, 0.171, 0.27, 10);
    o.cilindro(FERRO, bx, h + 0.883, bz, 0.147, 0.15, 0.063, 10);
  }
}

function silo(o: Oficina, q: Marca) {
  const x = 9.44;
  const z = -5.65;
  const r = 1.92;

  for (const dx of [-1.13, 1.13]) {
    for (const dz of [-1.1, 1.1]) {
      o.bloco(FERRO, x + dx, 8.39, z + dz, 0.24, 2.22, 0.24);
      o.bloco(BORDA, x + dx, 7.47, z + dz, 0.48, 0.18, 0.48);
    }
  }

  o.cilindro(ACO, x, 8.55, z, r, 0.56, 1.95, 24);
  o.cilindro(o.aluminio, x, 12.13, z, r, r, 5.32, 28);
  o.cilindro(BORDA, x, 15.22, z, 0.55, r + 0.08, 0.93, 28);

  for (const y of [9.49, 10.87, 12.24, 13.62, 14.78]) {
    o.cilindro(ACO, x, y, z, r + 0.07, r + 0.07, 0.131, 24);
  }

  o.cilindro(COR[q], x, 14.18, z, r + 0.075, r + 0.075, 0.41, 28);
  o.cilindro(FERRO, x, 15.74, z, 0.56, 0.58, 0.23, 16);
  o.cilindro(ZINCO, x, 15.97, z, 0.38, 0.42, 0.32, 16);
  o.cilindro(ACO, x, 16.19, z, 0.55, 0.55, 0.13, 16);

  for (let i = 0; i < 10; i++) {
    const a = i * 2 * PI / 10;

    o.haste(
      BORDA,
      [x + Math.cos(a) * 1.96, 14.83, z + Math.sin(a) * 1.96],
      [x + Math.cos(a) * 0.55, 15.67, z + Math.sin(a) * 0.55],
      0.036, 5,
    );
  }

  o.bloco(FERRO, x, 13.48, z + r + 0.09, 1.69, 1.69, 0.18);
  o.bloco(COR[q], x, 13.48, z + r + 0.22, 1.5, 1.5, 0.1);
  o.decalque(3, x, 13.48, z + r + 0.33, 1.34, 1.34);

  // Passarela e guarda-corpo.
  const y = 11.76;
  const pz = -3.16;

  o.bloco(FERRO, 8.19, y, pz, 7.86, 0.23, 1.08);
  o.bloco(BORDA, 8.19, y + 0.15, pz, 7.88, 0.1, 1.05);

  for (let i = 0; i < 7; i++) {
    const xx = 4.31 + i * 1.29;
    o.bloco(AMARELO, xx, y + 0.71, pz + 0.47, 0.076, 1.13, 0.076);

    if (i % 2 === 0) {
      o.viga(
        FERRO,
        [xx, y - 0.13, pz + 0.41],
        [xx, y - 1.13, pz - 0.55],
        0.11,
      );
    }
  }

  for (const dy of [0.66, 1.24]) {
    o.bloco(AMARELO, 8.19, y + dy, pz + 0.47, 7.86, 0.074, 0.074);
  }

  for (const xx of [4.5, 5.16]) {
    o.bloco(ZINCO, xx, 9.99, -3.02, 0.087, 5.23, 0.087);
  }

  for (let yy = 7.64; yy < 12.13; yy += 0.36) {
    o.bloco(BORDA, 4.83, yy, -3.02, 0.73, 0.059, 0.076);
  }

  o.tubo(BORDA, [
    [6.08, 7.48, -6.86],
    [6.08, 15.34, -6.86],
    [7.18, 15.34, -6.86],
    [7.18, 15.94, -5.65],
    [9.44, 15.94, -5.65],
  ], 0.154, 0.34);

  for (const yy of [8.2, 10.25, 12.3, 14.35]) {
    o.cilindro(FERRO, 6.08, yy, -6.86, 0.215, 0.215, 0.126, 10);
  }

  o.tubo(ACO, [
    [11.37, 13.12, -5.65],
    [11.94, 13.12, -5.65],
    [11.94, 8.06, -5.65],
    [10.64, 8.06, -5.65],
  ], 0.115, 0.24);
}

function exaustor(
  o: Oficina,
  x: number, y: number, z: number,
  r: number,
  semente: number,
) {
  o.cilindro(ACO, x, y, z, r, r + 0.078, 0.29, 16);
  o.disco(PRETO, x, y + 0.161, z, r - 0.085, 20);

  for (let i = 0; i < 6; i++) {
    const a = i * PI / 3 + rnd(semente) * PI;
    const c = Math.cos(a);
    const s = Math.sin(a);

    o.bloco(
      BORDA,
      x + c * r * 0.46,
      y + 0.209,
      z + s * r * 0.46,
      r * 0.73, 0.055, r * 0.19,
      [0, -a + 0.36, 0],
    );
  }

  o.cilindro(ZINCO, x, y + 0.27, z, r * 0.19, r * 0.22, 0.14, 10);
  o.aro(BORDA, x, y + 0.26, z, r - 0.052, 0.044, 16);

  for (let i = 0; i < 4; i++) {
    o.bloco(
      FERRO, x, y + 0.38, z,
      r * 1.88, 0.047, 0.046,
      [0, i * PI / 4, 0],
    );
  }
}

function climatizador(
  o: Oficina,
  x: number, y: number, z: number,
  largura: number, profundidade: number,
  semente: number,
) {
  const h = 1.39;

  for (const s of [-1, 1]) {
    o.bloco(
      FERRO, x + s * largura * 0.37, y + 0.13, z,
      0.21, 0.26, profundidade + 0.16,
    );
  }

  o.bloco(BORDA, x, y + 0.91, z, largura, h, profundidade);
  o.bloco(ZINCO, x, y + 1.66, z, largura + 0.13, 0.135, profundidade + 0.13);

  const frente = z + profundidade / 2;
  o.bloco(FERRO, x, y + 0.92, frente + 0.07, largura - 0.24, 1.03, 0.12);

  for (let i = 0; i < 6; i++) {
    o.bloco(
      BORDA, x, y + 0.51 + i * 0.165, frente + 0.18,
      largura - 0.4, 0.067, 0.15,
      [-0.2, 0, 0],
    );
  }

  for (const s of [-1, 1]) {
    o.bloco(
      ACO, x + s * (largura / 2 - 0.06), y + 0.93, frente + 0.14,
      0.11, 1.26, 0.14,
    );
  }

  const dois = largura > 3.2;
  const r = Math.min(
    profundidade * 0.37,
    largura * (dois ? 0.205 : 0.37),
  );

  if (dois) {
    for (const s of [-1, 1]) {
      exaustor(o, x + s * largura * 0.247, y + 1.86, z, r, semente + s);
    }
  } else {
    exaustor(o, x, y + 1.86, z, r, semente);
  }
}

function maquinas(o: Oficina) {
  climatizador(o, 1.04, 7.4, -5.87, 4.88, 2.53, 31);
  climatizador(o, -10.99, 7.4, -5.89, 2.37, 2.62, 46);

  // Bases horizontais encaixadas nas águas inclinadas.
  o.bloco(FERRO, -9.01, 8.47, 4.09, 2.57, 1.14, 2.7);
  o.bloco(ACO, -9.01, 9.08, 4.09, 2.68, 0.17, 2.81);
  climatizador(o, -9.01, 9.17, 4.09, 2.48, 2.5, 78);

  o.bloco(FERRO, -9.02, 8.48, 0.14, 2.42, 1.18, 2.42);
  o.bloco(BORDA, -9.02, 9.14, 0.14, 2.5, 0.18, 2.5);
  exaustor(o, -9.02, 9.37, 0.14, 1.01, 94);

  // Dutos de chapa dobrada.
  o.bloco(BORDA, -9.04, 9.41, 2.02, 1.26, 0.77, 1.83);
  o.bloco(ZINCO, -9.04, 9.84, 2.02, 1.32, 0.1, 1.83);

  for (const z of [1.34, 2.21, 2.84]) {
    o.bloco(ACO, -9.04, 9.43, z, 1.39, 0.93, 0.089);
  }

  o.bloco(BORDA, -1.17, 8.21, -3.72, 4.03, 0.84, 0.98);
  o.bloco(BORDA, -3.06, 8.21, -4.45, 0.86, 0.84, 2.39);
  o.bloco(BORDA, 0.66, 8.21, -4.35, 0.85, 0.84, 1.78);

  for (const x of [-2.72, -1.8, -0.86, 0.09, 0.76]) {
    o.bloco(ACO, x, 8.21, -3.72, 0.087, 0.96, 1.11);
  }

  for (const x of [-3.61, 1.39, 6.39]) {
    o.bloco(FERRO, x, 8.64, 1.21, 1.37, 1.14, 1.49);
    o.cilindro(BORDA, x, 9.49, 1.21, 0.58, 0.65, 0.79, 14);
    o.cilindro(GRAFITE, x, 9.92, 1.21, 0.62, 0.62, 0.18, 14);
    o.cilindro(ZINCO, x, 10.12, 1.21, 0.75, 0.73, 0.18, 14);
    o.cilindro(BORDA, x, 10.29, 1.21, 0.31, 0.74, 0.18, 14);
  }

  o.tubo(ZINCO, [
    [-12.95, 1.15, 5.16],
    [-12.95, 7.91, 5.16],
    [-12.95, 8.07, -3.44],
    [-10.68, 8.07, -3.44],
    [-10.68, 8.07, -4.95],
  ], 0.158, 0.34);

  o.tubo(VERMELHO, [
    [-12.94, 0.49, 7.16],
    [-12.94, 4.21, 7.16],
    [-12.94, 4.21, -6.72],
    [-12.94, 7.93, -6.72],
    [-11.41, 7.93, -6.72],
  ], 0.107, 0.31);

  o.tubo(ZINCO, [
    [12.97, 0.49, 6.78],
    [12.97, 4.17, 6.78],
    [12.97, 4.17, -5.89],
    [12.97, 8.01, -5.89],
    [11.86, 8.01, -5.89],
  ], 0.127, 0.32);

  for (const s of [-1, 1]) {
    for (let i = 0; i < 6; i++) {
      const z = -5.93 + i * 2.45;

      o.bloco(FERRO, s * 12.88, 4.13, z, 0.46, 0.105, 0.1);
    }
  }

  o.tubo(VERMELHO, [
    [-12.16, 0.47, 9.07],
    [-12.16, 1.34, 9.07],
    [-8.05, 1.34, 9.07],
    [-8.05, 4.47, 9.07],
    [-8.05, 4.47, 8.41],
  ], 0.085, 0.21);

  for (const x of [-11.56, -10.1, -8.68]) {
    o.bloco(ACO, x, 1.33, 8.95, 0.101, 0.33, 0.33);
  }

  o.cilindro(
    FERRO, -8.05, 2.05, 9.22,
    0.125, 0.125, 0.31, 8, [MEIA, 0, 0],
  );

  o.aro(
    VERMELHO, -8.05, 2.05, 9.43,
    0.25, 0.036, 10, 2 * PI, [0, 0, 0],
  );

  for (let i = 0; i < 3; i++) {
    o.bloco(
      VERMELHO, -8.05, 2.05, 9.43,
      0.49, 0.044, 0.044, [0, 0, i * PI / 3],
    );
  }
}

function guarita(o: Oficina, q: Marca) {
  const x = 11.91;
  const z = 11.08;

  o.bloco(o.concreto, x, 0.48, z, 2.93, 0.4, 2.77);
  o.redondo(MARFIM, x, 1.21, z, 2.63, 1.3, 2.49, 0.083);
  o.bloco(FERRO, x, 2.22, z, 2.55, 1.34, 2.42);

  janela(o, x, 2.23, z + 1.22, 2.41, 1.18, 3, 1, 7201);

  for (const s of [-1, 1] as const) {
    janela(
      o, x + s * 1.28, 2.23, z,
      2.21, 1.16, 2, 1, 7217 + s * 12, s,
    );
  }

  for (const dx of [-1.27, 1.27]) {
    for (const dz of [-1.2, 1.2]) {
      o.bloco(MARFIM, x + dx, 2.22, z + dz, 0.12, 1.46, 0.12);
    }
  }

  o.redondo(FERRO, x, 3.03, z, 3.15, 0.26, 2.96, 0.067);
  o.bloco(COR[q], x, 3.04, z + 1.51, 3.13, 0.135, 0.1);
  o.bloco(BORDA, x, 3.19, z, 2.95, 0.108, 2.76);

  o.bloco(COR[q], x, 1.1, z + 1.28, 1.17, 0.83, 0.11);
  o.decalque(3, x, 1.1, z + 1.395, 0.74, 0.74);

  o.bloco(luz('#ffe1a0', 1.9), x, 2.86, z + 1.37, 1.5, 0.074, 0.17);

  o.cilindro(ACO, x + 0.8, 3.51, z - 0.59, 0.059, 0.076, 0.66, 7);
  o.redondo(
    GRAFITE, x + 0.8, 3.83, z - 0.51,
    0.22, 0.24, 0.5, 0.055, [0.22, 0, 0],
  );
}

function poste(
  o: Oficina,
  x: number, z: number,
  direcao: number,
) {
  const h = 6.12;

  o.cilindro(o.concreto, x, 0.65, z, 0.26, 0.36, 0.74, 8);
  o.cilindro(FERRO, x, 3.45, z, 0.082, 0.145, 5.71, 9);
  o.cilindro(BORDA, x, 1.13, z, 0.166, 0.18, 0.21, 9);

  o.tubo(ACO, [
    [x, h - 0.47, z],
    [x, h + 0.44, z],
    [x + direcao * 1.24, h + 0.44, z + 0.33],
  ], 0.086, 0.22);

  const xx = x + direcao * 1.25;

  o.redondo(
    FERRO, xx, h + 0.38, z + 0.33,
    1.1, 0.26, 0.63, 0.09,
  );

  o.bloco(
    luz('#d4efff', 3.1),
    xx, h + 0.219, z + 0.33,
    0.89, 0.105, 0.49,
  );

  o.bloco(
    luz('#d4efff', 1.8),
    xx, h + 0.317, z + 0.674,
    0.84, 0.092, 0.078,
  );
}

function grade(
  o: Oficina,
  inicio: number, fim: number,
  fixo: number,
  lateral: boolean,
) {
  const comprimento = fim - inicio;
  const meio = (inicio + fim) / 2;

  const trecho = (
    tom: Tom,
    u: number, y: number,
    l: number, a: number, p: number,
  ) => {
    if (lateral) {
      o.bloco(tom, fixo, y, u, p, a, l);
    } else {
      o.bloco(tom, u, y, fixo, l, a, p);
    }
  };

  trecho(o.concreto, meio, 0.58, comprimento, 0.6, 0.29);
  trecho(BORDA, meio, 0.93, comprimento + 0.04, 0.12, 0.34);
  trecho(FERRO, meio, 1.68, comprimento, 0.087, 0.085);

  const n = Math.ceil(comprimento / 2.48);

  for (let i = 0; i <= n; i++) {
    trecho(
      FERRO,
      inicio + comprimento * i / n,
      1.31, 0.119, 1.02, 0.119,
    );
  }

  const barras = Math.ceil(comprimento / 0.57);

  for (let i = 0; i < barras; i++) {
    trecho(
      ACO,
      inicio + (i + 0.5) * comprimento / barras,
      1.32, 0.047, 0.72, 0.047,
    );
  }
}

function patio(o: Oficina, q: Marca) {
  const piso = 0.346;

  for (const x of [-7.46, -2.51, 2.51, 7.46]) {
    o.plano(MARFIM, x, piso, 10.92, 0.135, 3.97, [-MEIA, 0, 0]);
  }

  for (const x of [-5, 5]) {
    o.plano(AMARELO, x, piso, 9.31, 3.86, 0.15, [-MEIA, 0, 0]);

    for (let i = 0; i < 5; i++) {
      o.plano(
        AMARELO,
        x - 1.49 + i * 0.73, piso, 9.92,
        0.15, 0.91,
        [-MEIA, 0, 0.61],
      );
    }

    o.plano(MARFIM, x, piso, 12.42, 0.22, 0.74, [-MEIA, 0, 0]);

    o.face(MARFIM, [
      [x - 0.48, piso, 12.1],
      [x + 0.48, piso, 12.1],
      [x, piso, 11.43],
    ]);
  }

  for (let i = 0; i < 6; i++) {
    o.plano(
      MARFIM, 9.17, piso, 9.54 + i * 0.49,
      1.45, 0.24, [-MEIA, 0, 0],
    );
  }

  for (let i = 0; i < 7; i++) {
    o.plano(
      AMARELO,
      -12.24 + i * 0.63, piso, 10.2,
      0.135, 1.66, [-MEIA, 0, -0.52],
    );
  }

  for (const s of [-1, 1]) {
    grade(o, -12.67, 12.63, s * 14.73, true);

    o.bloco(
      o.concreto, s * 13.87, 0.42, -0.55,
      0.29, 0.28, 22.83,
    );

    for (let i = 0; i < 8; i++) {
      o.bloco(
        i % 2 ? GRAFITE : AMARELO,
        s * 13.87, 0.586, 6.28 + i * 0.58,
        0.32, 0.1, 0.54,
      );
    }
  }

  grade(o, -14.73, 14.73, -12.68, false);
  grade(o, -14.7, -7.94, 12.65, false);
  grade(o, 10.19, 14.7, 12.65, false);

  // Portão independente para pedestres.
  for (const x of [8.04, 10.07]) {
    o.bloco(FERRO, x, 1.57, 12.65, 0.19, 2.58, 0.21);
    o.bloco(BORDA, x, 2.9, 12.65, 0.26, 0.12, 0.28);
  }

  for (const y of [0.47, 1.46, 2.53]) {
    o.bloco(ACO, 9.055, y, 12.65, 1.88, 0.105, 0.11);
  }

  for (let i = 0; i < 8; i++) {
    o.bloco(ACO, 8.26 + i * 0.226, 1.51, 12.65, 0.048, 2.04, 0.057);
  }

  o.bloco(AMARELO, 9.82, 1.42, 12.77, 0.19, 0.15, 0.13);
  o.bloco(GRAFITE, 7.81, 1.44, 12.69, 0.23, 0.45, 0.22);
  o.bloco(luz('#58ffab', 1.8), 7.81, 1.52, 12.845, 0.124, 0.1, 0.08);

  guarita(o, q);
  poste(o, -13.72, 10.54, 1);
  poste(o, 13.79, 8.83, -1);

  // Cancela elevada deixa a entrada de carga livre.
  o.redondo(AMARELO, -7.99, 1.03, 11.79, 0.49, 1.5, 0.53, 0.07);
  o.bloco(FERRO, -7.99, 1.79, 11.79, 0.58, 0.25, 0.58);

  const a = 0.23;

  for (let i = 0; i < 8; i++) {
    const d = 0.28 + i * 0.47;
    o.bloco(
      i % 2 ? VERMELHO : MARFIM,
      -7.99 + Math.sin(a) * d,
      1.8 + Math.cos(a) * d,
      11.79,
      0.145, 0.47, 0.16,
      [0, 0, -a],
    );
  }

  o.cilindro(
    FERRO, -7.99, 1.79, 12.11,
    0.147, 0.147, 0.12, 10, [MEIA, 0, 0],
  );
}

function suporteLetreiro(o: Oficina, q: Marca) {
  for (const x of [-3.5, 9.5]) {
    o.cilindro(FERRO, x, 9.4, 7.2, 0.16, 0.16, 5, 8);
    o.bloco(ACO, x, 10.33, 7.2, 0.56, 0.25, 0.61);

    o.viga(
      FERRO,
      [x, 8.22, 5.51],
      [x, 12.07, 7.12],
      0.19,
    );

    for (const s of [-1, 1]) {
      o.viga(
        ACO,
        [x, 9.14, 7.17],
        [x + s * 1.19, 10.57, 7.17],
        0.127,
      );
    }
  }

  o.redondo('#0c0e18', 3, 13.4, 7.2, 16.6, 6, 0.4, 0.14);

  for (const s of [-1, 1]) {
    o.bloco(
      FERRO, 3, 13.4 + s * 2.99, 7.19,
      16.65, 0.127, 0.49,
    );

    o.bloco(
      FERRO, 3 + s * 8.29, 13.4, 7.19,
      0.125, 6, 0.49,
    );

    o.bloco(
      luz(COR[q], 0.79),
      3, 13.4 + s * 2.885, 7.477,
      16.24, 0.051, 0.077,
    );

    o.bloco(
      luz(COR[q], 0.79),
      3 + s * 8.113, 13.4, 7.477,
      0.051, 5.79, 0.077,
    );
  }
}

function letreiro(q: Marca) {
  const tx = pinta(1024, 360, (c) => {
    c.clearRect(0, 0, 1024, 360);
    emblema(c, q, 190, 180, 128, '#ffffff', 0.16);

    c.fillStyle = '#ffffff';
    let f = 210;

    do {
      c.font = `900 ${f}px Poppins`;
      if (c.measureText(NOME[q]).width <= 628) break;
      f -= 4;
    } while (f > 40);

    c.textBaseline = 'middle';
    c.fillText(NOME[q], 360, 192);
  });

  const placa = new THREE.Mesh(
    new THREE.PlaneGeometry(16, 5.6),
    new THREE.MeshBasicMaterial({
      map: tx,
      transparent: true,
      depthWrite: false,
      color: new THREE.Color(...TUBO[q]).multiplyScalar(1.5),
      fog: false,
    }),
  );

  placa.position.set(3, 13.4, 7.5);
  placa.renderOrder = 2;

  return placa;
}

function bruma() {
  return pinta(128, 128, (c) => {
    const gradiente = c.createRadialGradient(64, 64, 0, 64, 64, 64);

    gradiente.addColorStop(0, 'rgba(255,255,255,.68)');
    gradiente.addColorStop(0.24, 'rgba(255,255,255,.56)');
    gradiente.addColorStop(0.55, 'rgba(255,255,255,.29)');
    gradiente.addColorStop(0.81, 'rgba(255,255,255,.09)');
    gradiente.addColorStop(1, 'rgba(255,255,255,0)');

    c.fillStyle = gradiente;
    c.fillRect(0, 0, 128, 128);
  });
}

// Os dezoito flocos compartilham material, geometria e chamada de desenho.
function criarFumaca() {
  const planos: THREE.BufferGeometry[] = [];

  for (let j = 0; j < TORRES.length; j++) {
    const [x, h] = TORRES[j];

    for (let i = 0; i < 9; i++) {
      const g = new THREE.PlaneGeometry(1, 1);

      g.translate(x, h, -5.2);

      g.setAttribute(
        'ordem',
        new THREE.Float32BufferAttribute([i, i, i, i], 1),
      );

      g.setAttribute(
        'torre',
        new THREE.Float32BufferAttribute([j, j, j, j], 1),
      );

      planos.push(g);
    }
  }

  const geometria = mergeGeometries(planos, false);

  for (const p of planos) p.dispose();

  const tempo = { value: 0 };
  const abertura = { value: 1 };

  const material = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    depthTest: true,
    fog: true,

    uniforms: {
      ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),
      mapa: { value: bruma() },
      tempo,
      abertura,
      corFumo: { value: new THREE.Color('#aab3cf') },
    },

    vertexShader: `
      #include <common>
      #include <fog_pars_vertex>

      attribute float ordem;
      attribute float torre;

      uniform float tempo;
      uniform float abertura;

      varying vec2 vUv;
      varying float vOpacidade;

      void main() {
        vUv = uv;

        float u = fract(
          tempo * 0.2 + ordem / 9.0 + torre * 0.047
        );

        vec3 centro = position - vec3(uv - 0.5, 0.0);

        centro.x += u * 7.0
          + sin(tempo * 0.7 + ordem + torre) * 0.6;

        centro.y += u * 11.0;

        centro.z += sin(
          tempo * 0.43 + ordem * 1.31 + torre
        ) * u * 0.86;

        vec4 mvPosition = modelViewMatrix * vec4(centro, 1.0);

        float tamanho = 2.6 + u * 8.0;

        mvPosition.xy += (uv - 0.5)
          * vec2(tamanho, tamanho * 0.97);

        vOpacidade = abertura
          * clamp(u * 6.0, 0.0, 1.0)
          * (1.0 - u) * 0.34;

        gl_Position = projectionMatrix * mvPosition;

        #include <fog_vertex>
      }
    `,

    fragmentShader: `
      #include <common>
      #include <fog_pars_fragment>

      uniform sampler2D mapa;
      uniform vec3 corFumo;

      varying vec2 vUv;
      varying float vOpacidade;

      void main() {
        float alpha = texture2D(mapa, vUv).a * vOpacidade;

        if (alpha < 0.001) discard;

        gl_FragColor = vec4(corFumo, alpha);

        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }
    `,
  });

  const malhaFumo = new THREE.Mesh(geometria, material);

  malhaFumo.frustumCulled = false;
  malhaFumo.castShadow = false;
  malhaFumo.receiveShadow = false;
  malhaFumo.renderOrder = 1;

  return { malhaFumo, tempo, abertura };
}

export class Fabrica {
  g = new THREE.Group();

  private sobe = new THREE.Group();
  private fumo = criarFumaca();
  private sinal: THREE.MeshBasicMaterial;
  private luzMarca: THREE.PointLight;

  constructor(q: Marca) {
    const o = new Oficina(q);

    galpao(o, q);
    cobertura(o);
    docas(o, q);
    caminhao(o, q);
    chamines(o);
    silo(o, q);
    maquinas(o);
    patio(o, q);
    suporteLetreiro(o, q);

    this.sinal = o.sinal;

    o.fechar(this.sobe);

    this.sobe.add(letreiro(q), this.fumo.malhaFumo);

    this.luzMarca = new THREE.PointLight(COR[q], 260, 60, 1.4);
    this.luzMarca.position.set(3, 13, 16.5);

    this.sobe.add(this.luzMarca);

    const terreno = malha(
      caixa(30, 0.2, 26),
      foto('asfalto', {
        cor: '#394252',
        esc: 0.48,
        r: 0.9,
        m: 0.04,
      }),
      [0, 0.18, 0],
    );

    terreno.castShadow = false;
    terreno.receiveShadow = true;

    this.g.add(terreno, this.sobe);

    this.aplica(0, 1);
  }

  aplica(t: number, k = 1) {
    const abertura = clamp(k);
    const subida = suave(abertura);

    this.g.visible = abertura > 0.001;
    this.sobe.visible = abertura > 0.001;
    this.sobe.position.y = -27 * (1 - subida);

    this.fumo.tempo.value = t;
    this.fumo.abertura.value = abertura;

    this.luzMarca.intensity = 260 * subida;

    const fase = t * 0.83 - Math.floor(t * 0.83);
    const pulso = Math.pow(Math.max(0, Math.cos(fase * 2 * PI)), 8);

    this.sinal.color
      .set('#ff2813')
      .multiplyScalar(1.35 + 3.2 * pulso);
  }
}
