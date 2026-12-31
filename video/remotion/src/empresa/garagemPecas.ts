// garagemPecas.ts
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {caixa, cil, foto, pinta, rnd, type Vec} from './base';

const PI = Math.PI;
const TAU = PI * 2;
const MEIA = PI / 2;
const ZERO: Vec = [0, 0, 0];

type Cor = string | THREE.Color;
type Ponto = [number, number];

function vetor(p: Vec): THREE.Vector3 {
  return new THREE.Vector3(p[0], p[1], p[2]);
}

function tom(cor: string, intensidade: number): THREE.Color {
  return new THREE.Color(cor).multiplyScalar(intensidade);
}

function material(
  roughness: number,
  metalness: number
): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({
    color: 0xffffff,
    roughness,
    metalness,
    vertexColors: true,
    side: THREE.FrontSide,
  });
}

function perfil(pontos: Ponto[], comprimento: number): THREE.BufferGeometry {
  const forma = new THREE.Shape();
  forma.moveTo(pontos[0][0], pontos[0][1]);
  for (let i = 1; i < pontos.length; i++) {
    forma.lineTo(pontos[i][0], pontos[i][1]);
  }
  forma.closePath();

  return new THREE.ExtrudeGeometry(forma, {
    depth: comprimento,
    bevelEnabled: false,
    steps: 1,
    curveSegments: 1,
  }).translate(0, 0, -comprimento / 2);
}

function torneado(pontos: Ponto[], lados: number): THREE.LatheGeometry {
  return new THREE.LatheGeometry(
    pontos.map(([r, y]) => new THREE.Vector2(r, y)),
    lados
  );
}

// Cada lote termina em uma única malha, com a cor gravada nos vértices.
class Lote {
  private readonly partes: THREE.BufferGeometry[] = [];

  constructor(
    private readonly nome: string,
    private readonly superficie: THREE.MeshStandardMaterial
  ) {}

  peca(
    geometria: THREE.BufferGeometry,
    cor: Cor,
    pos: Vec = ZERO,
    rot: Vec = ZERO
  ): void {
    const b = geometria.index ? geometria.toNonIndexed() : geometria;
    const n = b.getAttribute('position').count;

    if (!b.getAttribute('normal')) b.computeVertexNormals();

    if (!b.getAttribute('uv')) {
      b.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2));
    }

    if (!b.getAttribute('color')) {
      const c = new THREE.Color(cor);
      const cores = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        cores[i * 3] = c.r;
        cores[i * 3 + 1] = c.g;
        cores[i * 3 + 2] = c.b;
      }
      b.setAttribute('color', new THREE.BufferAttribute(cores, 3));
    }

    for (const chave of Object.keys(b.attributes)) {
      if (
        chave !== 'position' &&
        chave !== 'normal' &&
        chave !== 'uv' &&
        chave !== 'color'
      ) b.deleteAttribute(chave);
    }

    const matriz = new THREE.Matrix4().makeRotationFromEuler(
      new THREE.Euler(rot[0], rot[1], rot[2])
    );
    matriz.setPosition(pos[0], pos[1], pos[2]);
    b.applyMatrix4(matriz);
    this.partes.push(b);
  }

  bloco(
    tamanho: Vec,
    pos: Vec,
    cor: Cor,
    rot: Vec = ZERO
  ): void {
    this.peca(caixa(...tamanho), cor, pos, rot);
  }

  arredondado(
    tamanho: Vec,
    raio: number,
    pos: Vec,
    cor: Cor,
    rot: Vec = ZERO
  ): void {
    this.peca(
      new RoundedBoxGeometry(...tamanho, 1, raio),
      cor,
      pos,
      rot
    );
  }

  cilindro(
    r: number,
    h: number,
    pos: Vec,
    cor: Cor,
    rot: Vec = ZERO,
    lados = 10
  ): void {
    this.peca(cil(r, r, h, lados), cor, pos, rot);
  }

  haste(
    a: Vec,
    b: Vec,
    raio: number,
    cor: Cor,
    lados = 6
  ): void {
    const inicio = vetor(a);
    const fim = vetor(b);
    const direcao = fim.clone().sub(inicio);
    const comprimento = direcao.length();
    if (comprimento < 0.0001) return;

    const q = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      direcao.normalize()
    );
    const meio = inicio.add(fim).multiplyScalar(0.5);
    const geo = new THREE.CylinderGeometry(
      raio, raio, comprimento, lados, 1, true
    );
    geo.applyQuaternion(q);
    this.peca(geo, cor, [meio.x, meio.y, meio.z]);
  }

  tubo(
    pontos: Vec[],
    raio: number,
    cor: Cor,
    segmentos = 16,
    lados = 6
  ): void {
    const curva = new THREE.CatmullRomCurve3(
      pontos.map(vetor),
      false,
      'centripetal'
    );
    this.peca(
      new THREE.TubeGeometry(curva, segmentos, raio, lados, false),
      cor
    );
  }

  finalizar(g: THREE.Group): void {
    if (!this.partes.length) return;
    const geometria = mergeGeometries(this.partes, false);
    if (!geometria) throw new Error(`Falha ao unir ${this.nome}`);

    geometria.computeBoundingBox();
    geometria.computeBoundingSphere();

    const objeto = new THREE.Mesh(geometria, this.superficie);
    objeto.name = this.nome;
    objeto.castShadow = true;
    objeto.receiveShadow = true;
    g.add(objeto);

    for (const parte of this.partes) parte.dispose();
    this.partes.length = 0;
  }
}

function superficie(
  grupo: THREE.Group,
  nome: string,
  geometria: THREE.BufferGeometry,
  mat: THREE.MeshStandardMaterial,
  pos: Vec,
  rot: Vec = ZERO,
  sombra = false
): void {
  const objeto = new THREE.Mesh(geometria, mat);
  objeto.name = nome;
  objeto.position.set(...pos);
  objeto.rotation.set(...rot);
  objeto.castShadow = sombra;
  objeto.receiveShadow = true;
  grupo.add(objeto);
}

function estrutura(
  concreto: Lote,
  pintura: Lote,
  ferro: Lote
): void {
  const secao: Ponto[] = [
    [-0.255, 0.02],
    [-0.255, -0.31],
    [-0.222, -0.348],
    [0.222, -0.348],
    [0.255, -0.31],
    [0.255, 0.02],
  ];

  for (const z of [-5.6, -2.4, 1.87]) {
    concreto.peca(perfil(secao, 15.96), '#ffffff', [0, 3, z], [0, MEIA, 0]);

    for (const x of [-6.15, -3.7, -1.25, 1.25, 3.7, 6.15]) {
      pintura.bloco(
        [0.014, 0.285, 0.008],
        [x, 2.832, z + 0.258],
        '#353a42'
      );
      pintura.bloco(
        [0.014, 0.006, 0.427],
        [x, 2.648, z],
        '#343942'
      );
    }

    for (let i = 0; i < 12; i++) {
      const x = -7.15 + i * 1.3;
      ferro.cilindro(
        0.013, 0.009, [x, 2.79, z + 0.26],
        '#45494d', [MEIA, 0, 0], 6
      );
    }
  }

  for (const x of [-3.7, 3.7]) {
    concreto.peca(
      perfil([
        [-0.205, 0.01],
        [-0.205, -0.114],
        [-0.18, -0.142],
        [0.18, -0.142],
        [0.205, -0.114],
        [0.205, 0.01],
      ], 13.87),
      '#f1f2f4',
      [x, 3, 0.02]
    );

    for (const z of [-2.4, 2.6]) {
      concreto.bloco([0.79, 0.19, 0.79], [x, 2.82, z], '#e4e6eb');
      concreto.bloco([0.69, 0.105, 0.69], [x, 2.678, z], '#ebedf0');
      concreto.bloco([0.61, 0.066, 0.61], [x, 2.596, z], '#d9dde3');
    }
  }

  concreto.bloco([0.84, 0.165, 0.79], [0, 2.63, -5.6], '#e1e4eb');

  // Sapatas escuras e juntas de assentamento.
  for (const [x, z] of [
    [-3.7, -2.4], [3.7, -2.4],
    [-3.7, 2.6], [3.7, 2.6], [0, -5.6],
  ]) {
    concreto.bloco([0.625, 0.076, 0.625], [x, 0.038, z], '#b2b7bf');
    pintura.bloco([0.6, 0.011, 0.6], [x, 0.082, z], '#343a43');
  }
}

function eletrica(pintura: Lote, ferro: Lote, borracha: Lote): void {
  const x = -2.72;
  const z0 = -6.3;
  const comprimento = 9.85;
  const centro = z0 + comprimento / 2;
  const y = 2.424;

  // Longarinas dobradas e fundo vazado da eletrocalha.
  for (const s of [-1, 1]) {
    const xx = x + s * 0.19;
    pintura.bloco([0.014, 0.117, comprimento], [xx, y + 0.055, centro], '#505861');
    ferro.bloco([0.034, 0.012, comprimento], [xx - s * 0.009, y + 0.118, centro], '#737b80');
    ferro.bloco([0.033, 0.014, comprimento], [xx - s * 0.009, y, centro], '#646c72');

    for (let i = 0; i < 35; i++) {
      const z = z0 + 0.14 + i * 0.28;
      borracha.bloco(
        [0.006, 0.035, 0.124],
        [xx + s * 0.01, y + 0.058, z],
        '#252c34'
      );
    }
  }

  for (let i = 0; i < 36; i++) {
    pintura.bloco(
      [0.365, 0.018, 0.036],
      [x, y + 0.009, z0 + i * 0.28],
      i % 4 === 0 ? '#575e65' : '#414951'
    );
  }

  const cabos = [
    '#171b22', '#29272b', '#31383e',
    '#442925', '#1a2027', '#293532',
  ];

  for (let j = 0; j < cabos.length; j++) {
    const pontos: Vec[] = [];
    for (let i = 0; i <= 15; i++) {
      pontos.push([
        x - 0.137 + j * 0.054 + 0.012 * Math.sin(i * 1.47 + j),
        y + 0.04 + (j % 2) * 0.023 + 0.008 * Math.sin(i * 2.1 + j),
        z0 + comprimento * i / 15,
      ]);
    }
    borracha.tubo(pontos, j % 3 === 0 ? 0.022 : 0.017, cabos[j], 32, 6);
  }

  for (const z of [-5.89, -4.12, -2.03, -0.82, 0.85, 2.95]) {
    pintura.bloco([0.535, 0.034, 0.045], [x, y - 0.026, z], '#464c52');

    for (const s of [-1, 1]) {
      const xx = x + s * 0.239;
      ferro.haste([xx, y - 0.052, z], [xx, 2.985, z], 0.008, '#71777d');
      ferro.cilindro(0.019, 0.024, [xx, y - 0.053, z], '#747677', ZERO, 6);
      pintura.bloco([0.067, 0.023, 0.067], [xx, 2.974, z], '#454c55');
    }
  }

  // Eletrodutos encostados na parede e curvas de descida.
  for (let n = 0; n < 2; n++) {
    const yy = 2.368 + 0.069 * n;
    const zz = -6.414 + n * 0.008;
    const cor = n === 0 ? '#555d64' : '#626970';

    ferro.haste([-7.8, yy, zz], [7.8, yy, zz], 0.018, cor, 8);

    for (const xx of [-6.35, -4.76, -3.02, -1.42, 1.43, 3.05, 4.78, 6.4]) {
      pintura.bloco([0.033, 0.145, 0.035], [xx, 2.402, -6.456], '#41464d');
      ferro.cilindro(0.025, 0.037, [xx, yy, zz], '#747a7d', [0, 0, MEIA], 8);
    }

    const xx = -5.76 + n * 0.073;
    ferro.tubo([
      [xx + 0.44, yy, zz],
      [xx + 0.18, yy, zz],
      [xx + 0.05, yy - 0.037, zz],
      [xx, yy - 0.15, zz],
      [xx, 1.68, zz],
      [xx, 0.38, zz],
    ], 0.019, cor, 13, 8);

    for (const h of [0.55, 1.36, 1.95]) {
      pintura.bloco([0.06, 0.031, 0.081], [xx, h, -6.431], '#424a50');
    }
  }

  for (const [xx, yy] of [
    [-5.72, 1.52], [-2.72, 2.39], [3.08, 2.397], [5.76, 2.4],
  ]) {
    pintura.arredondado(
      [0.278, 0.217, 0.128], 0.018,
      [xx, yy, -6.41], '#4b535a'
    );
    ferro.arredondado(
      [0.254, 0.195, 0.019], 0.008,
      [xx, yy, -6.336], '#626970'
    );
    for (const sx of [-1, 1]) {
      for (const sy of [-1, 1]) {
        ferro.cilindro(
          0.009, 0.009,
          [xx + sx * 0.103, yy + sy * 0.075, -6.322],
          '#848880', [MEIA, 0, 0], 6
        );
      }
    }
    pintura.bloco([0.073, 0.029, 0.006], [xx, yy, -6.322], '#343a40');
  }

  // Desvio de cabos até a caixa de passagem.
  for (let i = 0; i < 3; i++) {
    borracha.tubo([
      [x - 0.1 + i * 0.055, y + 0.065, -5.75],
      [x - 0.1 + i * 0.055, y + 0.058, -6.02],
      [x - 0.072 + i * 0.053, 2.35 - i * 0.025, -6.18],
      [x - 0.062 + i * 0.054, 2.31, -6.31],
      [x - 0.062 + i * 0.054, 2.36, -6.368],
    ], 0.013, cabos[i], 10, 6);
  }

  // Ramais sobre a face da viga.
  for (const z of [-5.6, -2.4]) {
    const zz = z + 0.295;
    ferro.haste([-6.9, 2.747, zz], [6.9, 2.747, zz], 0.013, '#565e65', 8);

    for (const xx of [-5.7, -4.31, -3.08, -1.8, -0.52, 0.75, 2.02, 3.29, 4.56, 5.83]) {
      pintura.bloco([0.024, 0.045, 0.052], [xx, 2.747, zz - 0.014], '#454b51');
    }

    for (const xx of [-2.72, 2.12]) {
      pintura.arredondado(
        [0.15, 0.127, 0.085], 0.012,
        [xx, 2.747, zz], '#555c60'
      );
      ferro.bloco([0.124, 0.104, 0.01], [xx, 2.747, zz + 0.047], '#686e71');
    }
  }
}

function sprinklers(pintura: Lote, ferro: Lote): void {
  for (let i = 0; i < 3; i++) {
    const y = 2.75 - i * 0.02;
    const z = -3 + i * 2.7;

    for (const x of [-6.12, -4.3, -1.7, 0.1, 1.92, 4.38, 6.13]) {
      pintura.cilindro(
        0.069, 0.052, [x, y, z], '#502f2b', [0, 0, MEIA], 12
      );
      ferro.bloco([0.027, 0.15, 0.026], [x, y + 0.123, z], '#4f5356');
      ferro.bloco([0.086, 0.021, 0.064], [x, y + 0.2, z], '#555a5e');
    }

    for (const x of [-5.24, -1.96, 1.72, 5.23]) {
      pintura.cilindro(
        0.075, 0.131, [x, y, z], '#704037', [0, 0, MEIA], 12
      );
      pintura.cilindro(
        0.038, 0.089, [x, y - 0.074, z], '#65352e', ZERO, 8
      );
      ferro.cilindro(
        0.032, 0.033, [x, y - 0.13, z], '#8a7050', ZERO, 6
      );
      ferro.cilindro(
        0.021, 0.028, [x, y - 0.155, z], '#96794f', ZERO, 8
      );

      for (const s of [-1, 1]) {
        ferro.haste(
          [x + s * 0.017, y - 0.163, z],
          [x + s * 0.025, y - 0.198, z],
          0.0055, '#977d55', 5
        );
        ferro.haste(
          [x + s * 0.025, y - 0.198, z],
          [x + s * 0.007, y - 0.221, z],
          0.0055, '#977d55', 5
        );
      }

      pintura.cilindro(0.0075, 0.046, [x, y - 0.189, z], '#812e28', ZERO, 6);
      ferro.cilindro(0.034, 0.006, [x, y - 0.227, z], '#92754c', ZERO, 10);
      ferro.cilindro(0.009, 0.011, [x, y - 0.233, z], '#aa8958', ZERO, 6);
    }
  }
}

function ventilacao(pintura: Lote, ferro: Lote, borracha: Lote): void {
  const x = 2.69;
  const y = 2.393;
  const frente = -1.47;
  const fundo = -6.455;
  const comprimento = frente - fundo;
  const centro = (frente + fundo) / 2;
  const w = 0.788;
  const h = 0.367;

  pintura.peca(
    perfil([
      [-w / 2 + 0.024, -h / 2],
      [w / 2 - 0.024, -h / 2],
      [w / 2, -h / 2 + 0.024],
      [w / 2, h / 2 - 0.024],
      [w / 2 - 0.024, h / 2],
      [-w / 2 + 0.024, h / 2],
      [-w / 2, h / 2 - 0.024],
      [-w / 2, -h / 2 + 0.024],
    ], comprimento),
    '#56616a',
    [x, y, centro]
  );

  for (const s of [-1, 1]) {
    ferro.bloco(
      [0.019, 0.019, comprimento],
      [x + s * (w / 2 - 0.023), y - h / 2 - 0.005, centro],
      '#747e84'
    );
  }

  for (const z of [-6.05, -5.04, -4.03, -3.02, -2.01, -1.49]) {
    for (const s of [-1, 1]) {
      ferro.bloco(
        [0.023, h + 0.036, 0.03],
        [x + s * (w / 2 + 0.006), y, z], '#717b81'
      );
      ferro.bloco(
        [w + 0.035, 0.018, 0.03],
        [x, y + s * (h / 2 + 0.009), z], '#727b80'
      );

      for (const sy of [-1, 1]) {
        ferro.cilindro(
          0.012, 0.01,
          [x + s * (w / 2 + 0.021), y + sy * 0.137, z],
          '#8c8c83', [0, 0, MEIA], 6
        );
      }
    }
  }

  // Nervuras diagonais de chapa prensada.
  for (let i = 0; i < 4; i++) {
    const z = -5.995 + i * 1.01;
    for (const s of [-1, 1]) {
      const xx = x + s * (w / 2 + 0.004);
      ferro.haste([xx, y - 0.133, z], [xx, y + 0.133, z + 0.897], 0.005, '#616b72', 5);
      ferro.haste([xx, y + 0.133, z], [xx, y - 0.133, z + 0.897], 0.005, '#616b72', 5);
    }
    ferro.haste(
      [x - 0.331, y - h / 2 - 0.004, z],
      [x + 0.331, y - h / 2 - 0.004, z + 0.897],
      0.005, '#636c72', 5
    );
    ferro.haste(
      [x + 0.331, y - h / 2 - 0.004, z],
      [x - 0.331, y - h / 2 - 0.004, z + 0.897],
      0.005, '#636c72', 5
    );
  }

  for (const z of [-5.31, -3.93, -2.12]) {
    pintura.bloco([0.978, 0.026, 0.05], [x, y - 0.216, z], '#424b53');

    for (const s of [-1, 1]) {
      const xx = x + s * 0.459;
      ferro.haste([xx, y - 0.241, z], [xx, 2.986, z], 0.009, '#72797c');
      ferro.cilindro(0.018, 0.024, [xx, y - 0.239, z], '#777b79', ZERO, 6);
      pintura.bloco([0.086, 0.02, 0.073], [xx, 2.976, z], '#545b61');
    }
  }

  borracha.bloco([0.746, 0.334, 0.015], [x, y, frente + 0.011], '#111820');

  for (const s of [-1, 1]) {
    pintura.bloco(
      [0.039, 0.402, 0.068],
      [x + s * 0.382, y, frente + 0.038], '#727d82'
    );
    pintura.bloco(
      [0.731, 0.032, 0.068],
      [x, y + s * 0.181, frente + 0.038], '#717a80'
    );

    for (const sy of [-1, 1]) {
      ferro.cilindro(
        0.01, 0.011,
        [x + s * 0.382, y + sy * 0.158, frente + 0.077],
        '#90918c', [MEIA, 0, 0], 6
      );
    }
  }

  for (let i = 0; i < 8; i++) {
    ferro.bloco(
      [0.718, 0.012, 0.052],
      [x, y - 0.142 + i * 0.04, frente + 0.048],
      i % 3 === 0 ? '#798387' : '#69757c',
      [-0.42, 0, 0]
    );
  }

  for (const dx of [-0.18, 0, 0.18]) {
    pintura.bloco([0.013, 0.32, 0.014], [x + dx, y, frente + 0.083], '#525d64');
  }
}

function texturaEspelho(): THREE.CanvasTexture {
  return pinta(768, 768, c => {
    const fundo = c.createLinearGradient(0, 0, 0, 768);
    fundo.addColorStop(0, '#17202a');
    fundo.addColorStop(0.45, '#424b56');
    fundo.addColorStop(0.55, '#28333c');
    fundo.addColorStop(1, '#111a24');
    c.fillStyle = fundo;
    c.fillRect(0, 0, 768, 768);

    const projeta = (x: number, y: number): Ponto => {
      const u = (x - 384) / 384;
      const v = (y - 384) / 384;
      const k = 1 / Math.sqrt(1 + 0.38 * (u * u + v * v));
      return [384 + u * 384 * k, 384 + v * 384 * k];
    };

    function linha(
      pontos: Ponto[],
      largura: number,
      cor: string
    ): void {
      c.beginPath();
      const p = projeta(...pontos[0]);
      c.moveTo(p[0], p[1]);

      for (let i = 1; i < pontos.length; i++) {
        const a = pontos[i - 1];
        const b = pontos[i];
        for (let j = 1; j <= 16; j++) {
          const t = j / 16;
          const q = projeta(
            a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t
          );
          c.lineTo(q[0], q[1]);
        }
      }
      c.strokeStyle = cor;
      c.lineWidth = largura;
      c.stroke();
    }

    for (const y of [34, 158, 265]) {
      linha([[-280, y - 55], [340, y], [1130, y - 33]], 43, '#222d36');
      linha([[-280, y - 34], [340, y + 20], [1130, y - 12]], 5, '#56616b');
    }

    for (const x of [-70, 136, 615, 931]) {
      linha([[x, -120], [374 + (x - 374) * 0.33, 340]], 14, '#2a3540');
    }

    linha([[-500, 379], [1230, 379]], 120, '#313c48');
    linha([[-500, 409], [1230, 409]], 30, '#243d50');
    linha([[-500, 391], [1230, 391]], 5, '#85764a');

    for (const [x, largura] of [[-18, 104], [181, 50], [549, 47], [817, 103]]) {
      linha([[x, 44], [x, 521]], largura, '#202b34');
      linha([[x - largura * 0.29, 47], [x - largura * 0.29, 517]], largura * 0.3, '#4a545d');
      linha([[x, 395], [x, 478]], largura, '#6d5e38');
      for (let i = 0; i < 3; i++) {
        linha([
          [x - largura * 0.43, 407 + i * 25],
          [x + largura * 0.43, 389 + i * 25],
        ], 10, '#23282d');
      }
    }

    for (const x of [-390, 51, 706, 1200]) {
      linha([[375 + (x - 375) * 0.12, 436], [x, 1190]], 10, '#766a46');
    }

    linha([[-120, 190], [254, 228]], 13, '#49302e');
    linha([[576, 222], [1110, 168]], 13, '#49302e');

    c.lineCap = 'round';
    for (const [x, y, w] of [[32, 94, 185], [475, 136, 152], [290, 287, 73]]) {
      linha([[x, y], [x + w, y + 7]], 28, 'rgba(152,186,210,0.10)');
      linha([[x, y], [x + w, y + 7]], 8, '#91a2ab');
    }

    const vinheta = c.createRadialGradient(356, 328, 145, 384, 384, 383);
    vinheta.addColorStop(0, 'rgba(9,15,24,0)');
    vinheta.addColorStop(0.77, 'rgba(12,24,35,0.12)');
    vinheta.addColorStop(1, 'rgba(5,12,20,0.78)');
    c.fillStyle = vinheta;
    c.fillRect(0, 0, 768, 768);

    for (let i = 0; i < 1450; i++) {
      c.fillStyle = `rgba(178,195,200,${0.018 + rnd(31100 + i) * 0.09})`;
      const r = 0.4 + rnd(32100 + i) * 1.5;
      c.fillRect(rnd(33100 + i) * 768, rnd(34100 + i) * 768, r, r);
    }

    c.beginPath();
    c.arc(383, 384, 344, 3.89, 4.64);
    c.lineWidth = 4;
    c.strokeStyle = 'rgba(165,185,196,0.24)';
    c.stroke();
  });
}

function espelho(
  g: THREE.Group,
  pintura: Lote,
  ferro: Lote,
  borracha: Lote
): void {
  const pos: Vec = [-3.405, 1.957, -1.894];
  const rot: Vec = [0.087, 0.48, -0.035];
  const base = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...rot));

  function local(x: number, y: number, z: number): Vec {
    const p = new THREE.Vector3(x, y, z).applyMatrix4(base);
    return [p.x + pos[0], p.y + pos[1], p.z + pos[2]];
  }

  pintura.arredondado([0.161, 0.265, 0.038], 0.012, [-3.63, 1.94, -2.104], '#383f46');
  ferro.haste([-3.63, 1.93, -2.09], local(0, 0, -0.103), 0.024, '#60676b', 8);
  ferro.haste([-3.63, 1.845, -2.085], local(0, -0.019, -0.102), 0.012, '#5b6266');

  for (const h of [1.85, 2.03]) {
    ferro.cilindro(0.013, 0.014, [-3.63, h, -2.075], '#818480', [MEIA, 0, 0], 6);
  }

  const casco = torneado([
    [0.001, -0.112],
    [0.085, -0.104],
    [0.19, -0.077],
    [0.273, -0.049],
    [0.307, -0.023],
    [0.311, 0.003],
    [0.290, 0.009],
  ], 36).rotateX(MEIA);

  pintura.peca(casco, '#884633', pos, rot);
  borracha.peca(new THREE.TorusGeometry(0.29, 0.012, 6, 40), '#22272a', local(0, 0, 0.007), rot);
  pintura.peca(new THREE.TorusGeometry(0.308, 0.011, 6, 40), '#a15436', pos, rot);

  for (let i = 0; i < 6; i++) {
    const angulo = TAU * i / 6 + 0.23;
    const parafuso = cil(0.006, 0.006, 0.009, 6).rotateX(MEIA);
    ferro.peca(
      parafuso, '#9a8b78',
      local(Math.cos(angulo) * 0.308, Math.sin(angulo) * 0.308, 0.012),
      rot
    );
  }

  // Calota esférica com mapeamento circular do reflexo.
  const pontos: number[] = [0, 0, 0.066];
  const normais: number[] = [0, 0, 1];
  const uv: number[] = [0.5, 0.5];
  const indices: number[] = [];
  const lados = 40;
  const aneis = 9;
  const raio = 0.285;
  const esfera = 0.785;

  for (let j = 1; j <= aneis; j++) {
    const r = raio * j / aneis;
    const d = Math.sqrt(esfera * esfera - r * r);
    for (let i = 0; i < lados; i++) {
      const a = TAU * i / lados;
      const x = r * Math.cos(a);
      const y = r * Math.sin(a);
      pontos.push(x, y, 0.066 + d - esfera);
      normais.push(x / esfera, y / esfera, d / esfera);
      uv.push(0.5 + x / (raio * 2), 0.5 + y / (raio * 2));

      const atual = 1 + (j - 1) * lados + i;
      const proximo = 1 + (j - 1) * lados + (i + 1) % lados;
      if (j === 1) {
        indices.push(0, atual, proximo);
      } else {
        indices.push(atual - lados, atual, proximo);
        indices.push(atual - lados, proximo, proximo - lados);
      }
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pontos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(normais, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(indices);

  const mapa = texturaEspelho();
  superficie(g, 'Espelho convexo', geo, new THREE.MeshStandardMaterial({
    map: mapa,
    color: '#c2ced5',
    roughness: 0.21,
    metalness: 0.24,
    emissiveMap: mapa,
    emissive: '#758491',
    emissiveIntensity: 0.18,
  }), pos, rot);
}

function texturaExtintor(): THREE.CanvasTexture {
  return pinta(384, 480, c => {
    c.fillStyle = '#812a2b';
    c.fillRect(0, 0, 384, 480);

    c.strokeStyle = '#d1c5b5';
    c.lineWidth = 8;
    c.strokeRect(13, 13, 358, 454);

    c.fillStyle = '#ddd2bf';
    c.beginPath();
    c.moveTo(144, 90);
    c.quadraticCurveTo(144, 69, 165, 69);
    c.lineTo(195, 69);
    c.quadraticCurveTo(216, 69, 216, 90);
    c.lineTo(216, 253);
    c.lineTo(144, 253);
    c.closePath();
    c.fill();

    c.fillRect(164, 48, 33, 30);
    c.fillRect(143, 38, 76, 13);

    c.lineWidth = 13;
    c.strokeStyle = '#ddd2bf';
    c.lineCap = 'round';
    c.beginPath();
    c.moveTo(208, 56);
    c.bezierCurveTo(283, 55, 275, 126, 267, 160);
    c.stroke();

    c.beginPath();
    c.moveTo(248, 146);
    c.lineTo(285, 154);
    c.lineTo(274, 199);
    c.lineTo(230, 191);
    c.closePath();
    c.fill();

    c.fillRect(171, 272, 39, 43);
    c.beginPath();
    c.moveTo(121, 304);
    c.lineTo(260, 304);
    c.lineTo(191, 361);
    c.closePath();
    c.fill();

    c.font = '900 47px Poppins';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('EXTINTOR', 192, 413, 322);

    for (let i = 0; i < 420; i++) {
      c.fillStyle = `rgba(44,25,26,${rnd(35810 + i) * 0.24})`;
      c.fillRect(rnd(36100 + i) * 384, rnd(36600 + i) * 480, 1 + rnd(37000 + i) * 4, 1.5);
    }
  });
}

function extintor(
  g: THREE.Group,
  pintura: Lote,
  ferro: Lote,
  borracha: Lote
): void {
  const x = 3.615;
  const z = -1.951;

  pintura.arredondado([0.323, 0.405, 0.027], 0.009, [x, 1.847, -2.105], '#562729');
  superficie(
    g, 'Sinal do extintor',
    new THREE.PlaneGeometry(0.307, 0.387),
    new THREE.MeshStandardMaterial({
      map: texturaExtintor(),
      roughness: 0.68,
      metalness: 0.08,
    }),
    [x, 1.847, -2.086]
  );

  for (const sx of [-1, 1]) {
    for (const sy of [-1, 1]) {
      ferro.cilindro(
        0.0065, 0.009,
        [x + sx * 0.14, 1.847 + sy * 0.18, -2.077],
        '#84827a', [MEIA, 0, 0], 6
      );
    }
  }

  pintura.bloco([0.155, 0.67, 0.034], [x, 0.964, -2.093], '#452c2d');
  pintura.bloco([0.235, 0.039, 0.187], [x, 0.601, -2.02], '#513031');

  const corpo = torneado([
    [0.001, 0],
    [0.074, 0],
    [0.095, 0.008],
    [0.107, 0.027],
    [0.111, 0.055],
    [0.111, 0.495],
    [0.109, 0.515],
    [0.1, 0.536],
    [0.083, 0.556],
    [0.052, 0.572],
    [0.032, 0.578],
    [0.031, 0.607],
    [0.001, 0.607],
  ], 24);

  pintura.peca(corpo, '#8d2928', [x, 0.625, z]);

  borracha.cilindro(0.116, 0.043, [x, 0.652, z], '#28282b', ZERO, 24);
  pintura.cilindro(0.113, 0.023, [x, 1.102, z], '#a3382d', ZERO, 24);
  pintura.cilindro(0.114, 0.016, [x, 0.735, z], '#682626', ZERO, 24);

  for (const h of [0.789, 1.036]) {
    ferro.cilindro(0.115, 0.021, [x, h, z], '#56595a', ZERO, 24);
    ferro.bloco([0.035, 0.031, 0.017], [x + 0.048, h, z + 0.105], '#747674');
  }

  // Etiqueta desbotada, acompanhando a curvatura do cilindro.
  const etiqueta = new THREE.CylinderGeometry(
    0.117, 0.117, 0.174, 14, 1, true, -0.76, 1.52
  );
  pintura.peca(etiqueta, '#b9b5a3', [x, 0.91, z]);

  for (let i = 0; i < 5; i++) {
    pintura.peca(
      new THREE.CylinderGeometry(
        0.121, 0.121, i === 0 ? 0.017 : 0.005,
        10, 1, true, -0.57, i % 2 ? 0.91 : 1.14
      ),
      i === 0 ? '#8b3832' : '#55544a',
      [x, 0.962 - i * 0.025, z]
    );
  }

  ferro.cilindro(0.038, 0.055, [x, 1.243, z], '#89734f', ZERO, 8);
  ferro.bloco([0.112, 0.038, 0.047], [x + 0.025, 1.274, z], '#7f6748');

  pintura.arredondado(
    [0.163, 0.023, 0.04], 0.009,
    [x + 0.04, 1.315, z], '#5e2424', [0, 0, 0.16]
  );
  pintura.bloco([0.132, 0.015, 0.037], [x + 0.049, 1.288, z], '#732a27', [0, 0, -0.09]);

  ferro.cilindro(0.038, 0.029, [x - 0.021, 1.265, z + 0.037], '#938469', [MEIA, 0, 0], 16);
  pintura.cilindro(0.031, 0.008, [x - 0.021, 1.265, z + 0.055], '#bdb9a4', [MEIA, 0, 0], 16);
  pintura.bloco([0.004, 0.024, 0.005], [x - 0.018, 1.274, z + 0.062], '#34373a', [0, 0, -0.39]);

  ferro.peca(
    new THREE.TorusGeometry(0.022, 0.003, 4, 12),
    '#a0906e', [x + 0.072, 1.256, z + 0.025], [0.2, 0.3, 0]
  );

  borracha.tubo([
    [x - 0.049, 1.273, z],
    [x - 0.126, 1.25, z + 0.018],
    [x - 0.157, 1.18, z + 0.059],
    [x - 0.165, 1.013, z + 0.076],
    [x - 0.151, 0.85, z + 0.071],
    [x - 0.142, 0.776, z + 0.059],
  ], 0.014, '#1d2227', 19, 8);

  borracha.peca(
    cil(0.018, 0.035, 0.137, 10),
    '#22262b', [x - 0.139, 0.71, z + 0.059], [0, 0, -0.06]
  );
  ferro.cilindro(0.019, 0.029, [x - 0.144, 0.786, z + 0.059], '#746a56', ZERO, 8);
}

function saida(g: THREE.Group, pintura: Lote, ferro: Lote): void {
  const x = -2.14;
  const y = 2.194;
  const z = -5.179;

  for (const s of [-1, 1]) {
    ferro.haste([x + s * 0.273, y + 0.13, z], [x + s * 0.273, 2.975, z], 0.007, '#484f53');
  }

  pintura.arredondado([0.815, 0.291, 0.079], 0.018, [x, y, z], '#252f32');
  ferro.bloco([0.781, 0.256, 0.014], [x, y, z + 0.042], '#4c5756');

  const mapa = pinta(1024, 320, c => {
    c.fillStyle = '#15544a';
    c.fillRect(0, 0, 1024, 320);
    c.strokeStyle = '#8caea0';
    c.lineWidth = 8;
    c.strokeRect(15, 15, 994, 290);

    c.fillStyle = '#b5c9b8';
    c.beginPath();
    c.moveTo(53, 160);
    c.lineTo(166, 61);
    c.lineTo(166, 123);
    c.lineTo(277, 123);
    c.lineTo(277, 197);
    c.lineTo(166, 197);
    c.lineTo(166, 259);
    c.closePath();
    c.fill();

    c.font = '900 180px Poppins';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('SAÍDA', 639, 174, 627);

    const grad = c.createLinearGradient(0, 0, 0, 320);
    grad.addColorStop(0, 'rgba(8,18,20,0.29)');
    grad.addColorStop(0.52, 'rgba(8,18,20,0.04)');
    grad.addColorStop(1, 'rgba(8,18,20,0.32)');
    c.fillStyle = grad;
    c.fillRect(0, 0, 1024, 320);

    for (let i = 0; i < 600; i++) {
      c.fillStyle = `rgba(20,32,31,${rnd(38100 + i) * 0.16})`;
      c.fillRect(rnd(38800 + i) * 1024, rnd(39500 + i) * 320, 2, 2);
    }
  });

  superficie(
    g, 'Saída de emergência',
    new THREE.PlaneGeometry(0.758, 0.237),
    new THREE.MeshStandardMaterial({
      map: mapa,
      roughness: 0.65,
      emissiveMap: mapa,
      emissive: '#4c7664',
      emissiveIntensity: 0.085,
    }),
    [x, y, z + 0.054]
  );
}

function batentes(
  concreto: Lote,
  pintura: Lote,
  ferro: Lote,
  borracha: Lote
): void {
  for (const x of [-4.05, -1.35, 1.35, 4.05]) {
    const z = -5.991;
    const largura = 1.57;

    concreto.peca(
      perfil([
        [-0.127, 0.009],
        [-0.127, 0.043],
        [-0.072, 0.132],
        [-0.052, 0.143],
        [0.063, 0.143],
        [0.081, 0.13],
        [0.125, 0.046],
        [0.125, 0.009],
      ], largura),
      '#a4a6a5', [x, 0, z], [0, MEIA, 0]
    );

    for (const s of [-1, 1]) {
      const xx = x + s * 0.534;
      pintura.bloco(
        [0.253, 0.009, 0.104],
        [xx, 0.091, z + 0.105],
        '#9b7e33',
        [1.017, 0, 0]
      );
      pintura.bloco([0.253, 0.008, 0.105], [xx, 0.148, z - 0.004], '#887132');

      borracha.cilindro(0.033, 0.007, [x + s * 0.317, 0.148, z], '#30353a', ZERO, 10);
      ferro.cilindro(0.019, 0.011, [x + s * 0.317, 0.155, z], '#656561', ZERO, 6);
    }

    borracha.bloco([1.492, 0.012, 0.207], [x, 0.009, z], '#282d32');
  }
}

function ralo(pintura: Lote, ferro: Lote, borracha: Lote): void {
  const x = -2.26;
  const inicio = -4.91;
  const fim = -0.53;
  const tamanho = fim - inicio;
  const z = (inicio + fim) / 2;

  borracha.bloco([0.262, 0.008, tamanho], [x, 0.009, z], '#11171d');

  for (const s of [-1, 1]) {
    ferro.bloco([0.018, 0.019, tamanho + 0.041], [x + s * 0.132, 0.016, z], '#4a4e50');
    pintura.bloco([0.012, 0.013, tamanho], [x + s * 0.112, 0.018, z], '#343a3e');
  }

  for (let i = 0; i <= 6; i++) {
    const zz = inicio + tamanho * i / 6;
    ferro.bloco([0.251, 0.019, 0.027], [x, 0.018, zz], '#545858');

    for (const s of [-1, 1]) {
      ferro.cilindro(0.009, 0.007, [x + s * 0.095, 0.031, zz], '#696b65', ZERO, 6);
    }
  }

  for (let i = 0; i < 6; i++) {
    const zz = inicio + tamanho * i / 6;
    for (let j = 0; j < 11; j++) {
      const p = zz + (j + 0.73) * tamanho / 6 / 11.5;
      const cor = tom('#53595b', 0.7 + rnd(41010 + i * 17 + j) * 0.42);
      ferro.bloco([0.225, 0.015, 0.022], [x, 0.022, p], cor);
    }
  }

  ferro.bloco([0.014, 0.01, tamanho], [x, 0.02, z], '#3b4145');
}

function cone(pintura: Lote, borracha: Lote): void {
  const x = 3.134;
  const z = -4.674;
  const rot: Vec = [0, 0.29, 0];

  borracha.arredondado([0.401, 0.046, 0.401], 0.018, [x, 0.027, z], '#25282a', rot);
  borracha.arredondado([0.343, 0.027, 0.343], 0.012, [x, 0.058, z], '#343332', rot);

  pintura.peca(
    torneado([
      [0.156, 0.069],
      [0.157, 0.082],
      [0.143, 0.105],
      [0.044, 0.581],
      [0.041, 0.603],
      [0.029, 0.61],
      [0.022, 0.606],
      [0.022, 0.558],
    ], 20),
    '#99502d', [x, 0, z]
  );

  for (const [a, b] of [[0.246, 0.305], [0.408, 0.463]]) {
    const raio = (h: number): number => 0.143 - (h - 0.105) * 0.099 / 0.476 + 0.004;
    pintura.peca(
      new THREE.CylinderGeometry(raio(b), raio(a), b - a, 20, 1, true),
      '#a6a496', [x, (a + b) / 2, z]
    );
  }

  borracha.cilindro(0.022, 0.008, [x, 0.563, z], '#191d20', ZERO, 12);
  pintura.cilindro(0.158, 0.015, [x, 0.085, z], '#7f4128', ZERO, 20);
}

interface SecaoCapa {
  largura: number;
  frente: number;
  tras: number;
  alturaFrente: number;
  alturaTras: number;
  expoente: number;
  dobra: number;
}

function capaCarro(): THREE.BufferGeometry {
  const secoes: SecaoCapa[] = [];

  function anel(
    largura: number,
    frente: number,
    tras: number,
    alturaFrente: number,
    alturaTras: number,
    expoente: number,
    dobra: number
  ): void {
    secoes.push({largura, frente, tras, alturaFrente, alturaTras, expoente, dobra});
  }

  // Barra revirada, saia e volumes dos para-choques.
  anel(0.714, 1.404, -1.427, 0.124, 0.119, 5.7, 0.51);
  anel(0.745, 1.431, -1.456, 0.095, 0.089, 5.8, 0.77);
  anel(0.771, 1.457, -1.476, 0.087, 0.081, 5.8, 0.93);
  anel(0.788, 1.472, -1.489, 0.104, 0.099, 5.9, 1);
  anel(0.785, 1.472, -1.489, 0.121, 0.116, 5.9, 0.98);
  anel(0.773, 1.459, -1.478, 0.131, 0.128, 5.9, 0.91);

  for (let i = 0; i <= 9; i++) {
    const t = i / 9;
    const curva = Math.sin(t * PI * 0.8);
    anel(
      0.785 + curva * 0.035,
      1.472 + curva * 0.064,
      -1.487 - curva * 0.044,
      0.15 + t * 0.447,
      0.15 + t * 0.492,
      5.8 - t * 0.62,
      0.99 - t * 0.47
    );
  }

  anel(0.817, 1.522, -1.521, 0.653, 0.713, 5.1, 0.46);
  anel(0.807, 1.495, -1.506, 0.712, 0.783, 4.9, 0.42);
  anel(0.793, 1.432, -1.488, 0.754, 0.847, 4.8, 0.36);
  anel(0.782, 1.306, -1.468, 0.777, 0.903, 4.7, 0.33);
  anel(0.774, 1.109, -1.442, 0.793, 0.956, 4.5, 0.31);
  anel(0.764, 0.886, -1.402, 0.813, 1.002, 4.35, 0.29);
  anel(0.758, 0.673, -1.362, 0.835, 1.046, 4.2, 0.29);
  anel(0.747, 0.554, -1.332, 0.874, 1.089, 4.15, 0.28);

  // Para-brisa inclinado e teto curto de um compacto.
  anel(0.729, 0.476, -1.303, 0.947, 1.134, 4.1, 0.26);
  anel(0.703, 0.382, -1.266, 1.046, 1.19, 4, 0.23);
  anel(0.679, 0.285, -1.223, 1.148, 1.243, 3.95, 0.2);
  anel(0.657, 0.192, -1.172, 1.244, 1.294, 3.9, 0.18);
  anel(0.64, 0.115, -1.119, 1.321, 1.341, 3.85, 0.16);
  anel(0.616, 0.051, -1.071, 1.373, 1.39, 3.8, 0.14);
  anel(0.571, -0.021, -1.009, 1.417, 1.425, 3.6, 0.12);
  anel(0.488, -0.116, -0.931, 1.442, 1.448, 3.4, 0.11);
  anel(0.349, -0.231, -0.801, 1.459, 1.462, 3, 0.08);
  anel(0.193, -0.354, -0.669, 1.468, 1.47, 2.6, 0.05);
  anel(0.077, -0.451, -0.574, 1.471, 1.472, 2.2, 0.02);

  const n = 112;
  const pos: number[] = [];
  const cores: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  const cinza = new THREE.Color('#646a71');

  for (let j = 0; j < secoes.length; j++) {
    const s = secoes[j];
    for (let i = 0; i < n; i++) {
      const a = i * TAU / n;
      const sen = Math.sin(a);
      const cos = Math.cos(a);
      const d = Math.pow(
        Math.pow(Math.abs(sen), s.expoente) +
        Math.pow(Math.abs(cos), s.expoente),
        1 / s.expoente
      );

      const u = sen / d;
      const v = cos / d;
      const t = (v + 1) / 2;
      let x = u * s.largura;
      let z = s.tras + (s.frente - s.tras) * t;
      let y = s.alturaTras + (s.alturaFrente - s.alturaTras) * t;

      const lateral = Math.pow(Math.abs(u), 5);
      const baixo = Math.max(0, 1 - y / 0.95);

      const vinco =
        Math.sin(a * 17 + 1.41 * y + 0.68 * Math.sin(a * 4)) * 0.012 +
        Math.sin(a * 29 - y * 3.6 + Math.cos(7 * a)) * 0.007 +
        Math.sin(a * 9 + y * 2.2) * 0.009;

      const pregas =
        Math.sin(a * 42 + 3.7 * y + 0.7 * Math.sin(a * 11)) *
        0.006 * baixo;

      const pneuFrente = Math.exp(-Math.pow((z - 0.924) / 0.293, 2));
      const pneuTras = Math.exp(-Math.pow((z + 0.982) / 0.292, 2));
      const roda = (pneuFrente + pneuTras) * lateral;
      const saliencia = roda * Math.exp(-Math.pow((y - 0.36) / 0.297, 2));

      const espelho =
        lateral *
        Math.exp(-Math.pow((z - 0.397) / 0.16, 2)) *
        Math.exp(-Math.pow((y - 0.946) / 0.12, 2));

      const tracao =
        Math.sin(23 * (z - 0.35) - 7.2 * y + 0.37 * Math.sin(z * 12)) *
        Math.exp(-Math.pow((z - 0.34 - (0.93 - y) * 0.39) / 0.5, 2)) *
        lateral * Math.max(0, 1 - Math.abs(y - 0.66) / 0.59);

      const dobra = s.dobra * (vinco + pregas) + 0.014 * tracao;

      x += sen * dobra + Math.sign(u) * (0.035 * saliencia + 0.108 * espelho);
      z += cos * dobra;

      y += baixo * (
        0.012 * Math.sin(7 * a + 0.22) +
        0.006 * Math.sin(19 * a + 0.79)
      );
      y += 0.028 * roda * Math.exp(-Math.pow((y - 0.11) / 0.123, 2));
      y += 0.008 * s.dobra * Math.sin(6 * a - 2.1 * y);

      // Costuras longitudinais e pequenas tensões no tecido.
      const costura = Math.pow(Math.abs(Math.sin(2 * a)), 85);
      const costuraAlta = costura * Math.min(1, y * 2.1);
      const afundamento = 0.0038 * costuraAlta;
      x -= sen * afundamento;
      z -= cos * afundamento;

      const barra = j <= 1 ? 0.59 : j === 4 ? 0.78 : j === 5 ? 0.83 : 1;
      const oclusao = 0.64 + Math.min(1, y / 0.73) * 0.36;
      const variacao =
        0.966 +
        0.027 * Math.sin(a * 5 + y * 3.4) +
        0.021 * Math.sin(a * 13 - y * 5.3) +
        0.023 * (rnd(44000 + i + j * n) - 0.5);

      const valor = barra * oclusao * variacao *
        (1 - costuraAlta * 0.12) *
        (1 + Math.min(0.085, dobra * 2.5));

      pos.push(x, y, z);
      cores.push(cinza.r * valor, cinza.g * valor, cinza.b * valor);
      uvs.push(i / n, j / (secoes.length - 1));

      if (j < secoes.length - 1) {
        const a0 = j * n + i;
        const b0 = j * n + (i + 1) % n;
        indices.push(a0, b0, b0 + n, a0, b0 + n, a0 + n);
      }
    }
  }

  const topo = pos.length / 3;
  pos.push(0, 1.473, -0.512);
  cores.push(cinza.r, cinza.g, cinza.b);
  uvs.push(0.5, 1);

  const ultimo = (secoes.length - 1) * n;
  for (let i = 0; i < n; i++) {
    indices.push(ultimo + i, ultimo + (i + 1) % n, topo);
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(cores, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function carroCoberto(
  g: THREE.Group,
  borracha: Lote,
  pintura: Lote
): void {
  const x = -4.187;
  const z = -4.365;

  const tecido = new THREE.MeshPhysicalMaterial({
    color: '#4d545f',
    vertexColors: true,
    roughness: 0.93,
    metalness: 0,
    sheen: 0.19,
    sheenColor: '#626975',
    sheenRoughness: 0.87,
    side: THREE.FrontSide,
  });

  superficie(g, 'Compacto sob capa cinza', capaCarro(), tecido, [x, 0, z], ZERO, true);

  borracha.arredondado([1.378, 0.226, 2.738], 0.074, [x, 0.244, z], '#22262b');

  for (const sx of [-1, 1]) {
    for (const dz of [-0.982, 0.924]) {
      const xx = x + sx * 0.678;
      borracha.cilindro(0.289, 0.173, [xx, 0.29, z + dz], '#1e2227', [0, 0, MEIA], 18);
      pintura.cilindro(0.166, 0.013, [xx + sx * 0.087, 0.29, z + dz], '#383e43', [0, 0, MEIA], 14);
    }
  }
}

function mancha(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  rx: number,
  ry: number,
  semente: number,
  cor: string,
  rot = 0
): void {
  c.save();
  c.translate(x, y);
  c.rotate(rot);
  c.beginPath();

  const fase = rnd(semente) * TAU;
  for (let i = 0; i <= 56; i++) {
    const a = i * TAU / 56;
    const r =
      0.89 +
      0.078 * Math.sin(a * 3 + fase) +
      0.075 * Math.sin(a * 5 - fase * 1.4) +
      0.053 * Math.cos(a * 9 + fase) +
      0.042 * (rnd(semente + i % 56 + 1) - 0.5);

    const px = Math.cos(a) * rx * r;
    const py = Math.sin(a) * ry * r;
    if (i === 0) c.moveTo(px, py);
    else c.lineTo(px, py);
  }

  c.closePath();
  c.fillStyle = cor;
  c.fill();
  c.restore();
}

function sombraChao(
  c: CanvasRenderingContext2D,
  x: number,
  z: number,
  rx: number,
  rz: number,
  intensidade: number,
  rot = 0
): void {
  c.save();
  c.translate(x, z);
  c.rotate(rot);
  c.scale(rx, rz);
  const grad = c.createRadialGradient(0, 0, 0.1, 0, 0, 1);
  grad.addColorStop(0, `rgba(10,15,21,${intensidade})`);
  grad.addColorStop(0.61, `rgba(10,15,21,${intensidade * 0.72})`);
  grad.addColorStop(1, 'rgba(10,15,21,0)');
  c.fillStyle = grad;
  c.fillRect(-1, -1, 2, 2);
  c.restore();
}

function pneu(
  c: CanvasRenderingContext2D,
  pontos: Ponto[],
  semente: number,
  intensidade: number
): void {
  const [a, b, d, e] = pontos;

  function curva(t: number): Ponto {
    const u = 1 - t;
    return [
      u * u * u * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * d[0] + t * t * t * e[0],
      u * u * u * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * d[1] + t * t * t * e[1],
    ];
  }

  c.save();
  c.lineCap = 'round';

  for (let j = 0; j < 9; j++) {
    const deslocamento = (j - 4) * 0.018;
    c.beginPath();

    for (let i = 0; i <= 72; i++) {
      const t = i / 72;
      const p = curva(t);
      const q = curva(Math.min(1, t + 0.003));
      const r = curva(Math.max(0, t - 0.003));
      const angulo = Math.atan2(q[1] - r[1], q[0] - r[0]);
      const dx = -Math.sin(angulo) * deslocamento;
      const dz = Math.cos(angulo) * deslocamento;
      if (i === 0) c.moveTo(p[0] + dx, p[1] + dz);
      else c.lineTo(p[0] + dx, p[1] + dz);
    }

    c.lineWidth = j === 1 || j === 7 ? 0.024 : 0.013;
    c.strokeStyle = `rgba(25,30,35,${intensidade * (0.29 + 0.59 * rnd(semente + j))})`;
    c.setLineDash(j % 3 === 0 ? [0.035, 0.017] : [0.16, 0.025, 0.43, 0.075]);
    c.lineDashOffset = rnd(semente + j + 19) * 0.4;
    c.stroke();
  }

  c.setLineDash([]);
  for (let i = 1; i < 67; i++) {
    const t = i / 67;
    const p = curva(t);
    const q = curva(t + 0.002);
    const a0 = Math.atan2(q[1] - p[1], q[0] - p[0]);

    if (rnd(semente + i + 53) < 0.27) continue;
    c.save();
    c.translate(p[0], p[1]);
    c.rotate(a0);
    c.strokeStyle = `rgba(20,26,32,${intensidade * (0.18 + rnd(semente + i + 90) * 0.32)})`;
    c.lineWidth = 0.008;
    c.beginPath();
    c.moveTo(-0.016, -0.073);
    c.lineTo(0.012, -0.015);
    c.moveTo(0.012, 0.015);
    c.lineTo(-0.016, 0.073);
    c.stroke();
    c.restore();
  }

  c.restore();
}

function texturaChao(): THREE.CanvasTexture {
  const largura = 3072;
  const altura = 2048;
  const esc = largura / 12.6;

  return pinta(largura, altura, c => {
    c.setTransform(esc, 0, 0, esc, 6.3 * esc, 6.48 * esc);
    c.textBaseline = 'middle';
    c.textAlign = 'center';

    // Pintura antiga das quatro vagas.
    for (let i = 0; i < 4; i++) {
      const x = -4.05 + i * 2.7;
      const z = -1.622;
      c.save();
      c.translate(x, z);
      c.scale(1, 1.16);
      c.font = '900 0.535px Poppins';
      c.fillStyle = 'rgba(177,158,94,0.69)';
      c.fillText(String(17 + i), 0, 0, 0.87);

      c.globalCompositeOperation = 'destination-out';
      c.fillStyle = 'rgba(0,0,0,0.86)';
      c.fillRect(-0.45, -0.017, 0.9, 0.019);
      c.fillRect(-0.016, -0.265, 0.018, 0.53);
      c.restore();
    }

    c.save();
    c.translate(-3.22, 0.038);
    c.rotate(-0.065);
    c.beginPath();
    c.moveTo(-1.023, 0);
    c.lineTo(-0.361, -0.43);
    c.lineTo(-0.361, -0.168);
    c.lineTo(0.943, -0.168);
    c.lineTo(0.943, 0.168);
    c.lineTo(-0.361, 0.168);
    c.lineTo(-0.361, 0.43);
    c.closePath();
    c.fillStyle = 'rgba(166,150,94,0.62)';
    c.fill();
    c.restore();

    // Falhas na tinta, descascados e riscos de arrasto.
    c.save();
    c.globalCompositeOperation = 'destination-out';

    for (let i = 0; i < 3300; i++) {
      const numero = i % 5;
      const x = numero < 4
        ? -4.05 + numero * 2.7 + (rnd(50200 + i) - 0.5) * 1.03
        : -3.22 + (rnd(50200 + i) - 0.5) * 2.12;
      const z = numero < 4
        ? -1.622 + (rnd(54100 + i) - 0.5) * 0.73
        : 0.038 + (rnd(54100 + i) - 0.5) * 0.9;

      const tamanho = 0.002 + Math.pow(rnd(57800 + i), 3) * 0.023;
      c.fillStyle = `rgba(0,0,0,${0.2 + rnd(61500 + i) * 0.8})`;
      c.fillRect(x, z, tamanho * (0.65 + rnd(65100 + i) * 1.9), tamanho);
    }

    for (let i = 0; i < 86; i++) {
      const x = -5.3 + rnd(69000 + i) * 10.6;
      const z = -1.94 + rnd(69100 + i) * 0.65;
      c.beginPath();
      c.moveTo(x, z);
      c.lineTo(x + 0.055 + rnd(69300 + i) * 0.22, z - 0.042);
      c.strokeStyle = 'rgba(0,0,0,0.54)';
      c.lineWidth = 0.004 + rnd(69400 + i) * 0.012;
      c.stroke();
    }
    c.restore();

    // Sombra de contato e sujeira acumulada.
    sombraChao(c, -4.187, -4.365, 1.22, 2.02, 0.77);
    sombraChao(c, -4.187, -4.365, 0.97, 1.74, 0.71);
    sombraChao(c, 0.9, -3.5, 1.21, 2.61, 0.5, -0.3);
    sombraChao(c, 3.134, -4.674, 0.36, 0.32, 0.51);

    for (const x of [-4.05, -1.35, 1.35, 4.05]) {
      sombraChao(c, x, -5.983, 1.067, 0.274, 0.57);
    }

    for (const [x, z] of [[-3.7, -2.4], [3.7, -2.4], [0, -5.6]]) {
      sombraChao(c, x, z, 0.77, 0.68, 0.51);
      sombraChao(c, x, z, 0.53, 0.49, 0.48);
    }

    for (const x of [-4.865, -3.509]) {
      for (const z of [-5.347, -3.441]) {
        sombraChao(c, x, z, 0.216, 0.339, 0.69);
      }
    }

    const parede = c.createLinearGradient(0, -6.48, 0, -5.99);
    parede.addColorStop(0, 'rgba(22,26,32,0.47)');
    parede.addColorStop(0.46, 'rgba(22,26,32,0.16)');
    parede.addColorStop(1, 'rgba(22,26,32,0)');
    c.fillStyle = parede;
    c.fillRect(-6.3, -6.48, 12.6, 0.49);

    for (let i = 0; i < 37; i++) {
      const x = -5.97 + rnd(70000 + i) * 11.94;
      const z = -6.16 + rnd(70100 + i) * 5.01;
      mancha(
        c, x, z,
        0.08 + rnd(70200 + i) * 0.62,
        0.065 + rnd(70300 + i) * 0.34,
        70400 + i * 71,
        `rgba(38,36,32,${0.025 + rnd(70500 + i) * 0.068})`,
        rnd(70600 + i) * PI
      );
    }

    const oleo: [number, number, number, number][] = [
      [-1.24, -3.19, 0.48, 0.69],
      [-0.92, -2.83, 0.25, 0.19],
      [4.28, -3.57, 0.47, 0.79],
      [3.996, -3.13, 0.23, 0.26],
      [-4.14, -2.346, 0.26, 0.3],
      [0.17, -2.426, 0.37, 0.52],
      [2.31, -1.72, 0.2, 0.25],
      [-2.535, -1.114, 0.11, 0.184],
    ];

    for (let i = 0; i < oleo.length; i++) {
      const [x, z, rx, rz] = oleo[i];
      mancha(c, x, z, rx, rz, 75000 + i * 80, 'rgba(32,30,28,0.27)', 0.31);
      mancha(c, x - 0.015, z + 0.022, rx * 0.78, rz * 0.77, 75000 + i * 80, 'rgba(21,25,28,0.23)', 0.31);
      mancha(c, x + 0.053, z, rx * 0.47, rz * 0.49, 75900 + i * 80, 'rgba(20,23,26,0.17)', 0.35);

      for (let j = 0; j < 15; j++) {
        const k = 77000 + i * 50 + j;
        const r = 0.004 + rnd(k + 17) * 0.024;
        c.beginPath();
        c.ellipse(
          x + (rnd(k) - 0.5) * rx * 2.8,
          z + (rnd(k + 499) - 0.5) * rz * 2.6,
          r, r * 0.75, rnd(k + 294) * PI, 0, TAU
        );
        c.fillStyle = 'rgba(30,30,29,0.26)';
        c.fill();
      }
    }

    pneu(c, [
      [-2.047, -5.341], [-2.023, -3.151],
      [-2.013, -1.071], [-4.955, 1.167],
    ], 78100, 0.187);
    pneu(c, [
      [-0.678, -5.34], [-0.624, -3.203],
      [-0.764, -1.283], [-3.414, 1.418],
    ], 78400, 0.158);
    pneu(c, [
      [3.378, -5.08], [3.372, -3.04],
      [3.146, -1.03], [5.57, 1.342],
    ], 78700, 0.153);
    pneu(c, [
      [4.752, -5.08], [4.715, -3.04],
      [4.583, -1.03], [6.27, 0.496],
    ], 79000, 0.131);
    pneu(c, [
      [-5.59, 0.679], [-3.97, 0.496],
      [-3.43, -0.856], [-3.453, -3.709],
    ], 79300, 0.115);

    // Borda úmida da canaleta.
    const trilho = c.createLinearGradient(-2.505, 0, -2.015, 0);
    trilho.addColorStop(0, 'rgba(12,20,25,0)');
    trilho.addColorStop(0.23, 'rgba(12,20,25,0.24)');
    trilho.addColorStop(0.5, 'rgba(12,20,25,0.45)');
    trilho.addColorStop(0.77, 'rgba(12,20,25,0.24)');
    trilho.addColorStop(1, 'rgba(12,20,25,0)');
    c.fillStyle = trilho;
    c.fillRect(-2.505, -4.96, 0.49, 4.49);

    // Marca de umidade junto à poça.
    mancha(c, -0.239, -1.675, 0.798, 0.55, 80301, 'rgba(20,31,38,0.3)', -0.19);

    for (let i = 0; i < 1450; i++) {
      const x = -6.25 + rnd(81000 + i) * 12.5;
      const z = -6.42 + rnd(83000 + i) * 7.8;
      const r = 0.002 + rnd(85000 + i) * 0.008;
      c.fillStyle = `rgba(28,30,31,${0.08 + rnd(87000 + i) * 0.17})`;
      c.fillRect(x, z, r, r * 1.3);
    }
  });
}

function chao(g: THREE.Group): void {
  const mapa = texturaChao();
  mapa.anisotropy = 2;

  const mat = new THREE.MeshStandardMaterial({
    map: mapa,
    roughness: 0.88,
    metalness: 0,
    transparent: true,
    depthWrite: false,
    polygonOffset: false,
  });

  superficie(
    g, 'Pintura gasta, óleo e pneus',
    new THREE.PlaneGeometry(12.6, 8.4),
    mat, [0, 0.0075, -2.28], [-MEIA, 0, 0]
  );
}

function poca(g: THREE.Group): void {
  const pos: number[] = [];
  const uv: number[] = [];
  const cores: number[] = [];
  const indices: number[] = [];

  const centroX = -0.239;
  const centroZ = -1.675;
  const n = 76;
  const base = new THREE.Color('#ffffff');

  pos.push(centroX, 0.013, centroZ);
  uv.push(0.5, 0.5);
  cores.push(base.r, base.g, base.b);

  for (let j = 0; j < 3; j++) {
    const raio = [0.61, 0.964, 1][j];
    const intensidade = [1, 0.88, 0.56][j];

    for (let i = 0; i < n; i++) {
      const a = i * TAU / n;
      const forma =
        0.91 +
        0.103 * Math.sin(3 * a + 0.73) +
        0.056 * Math.cos(5 * a - 1.29) +
        0.034 * Math.sin(9 * a + 0.47) +
        0.019 * Math.cos(17 * a - 0.12) +
        0.016 * rnd(89100 + i);

      const u = Math.cos(a) * forma * raio;
      const v = Math.sin(a) * forma * raio;
      const x = centroX + 0.717 * u + 0.099 * v;
      const z = centroZ - 0.087 * u + 0.449 * v;

      pos.push(x, j === 2 ? 0.012 : 0.013, z);
      uv.push(0.5 + u * 0.44, 0.5 - v * 0.44);
      cores.push(intensidade, intensidade, intensidade);

      const a0 = 1 + j * n + i;
      const b0 = 1 + j * n + (i + 1) % n;
      if (j === 0) {
        indices.push(0, b0, a0);
      } else {
        indices.push(a0 - n, b0, a0);
        indices.push(a0 - n, b0 - n, b0);
      }
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(cores, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();

  const mapa = pinta(768, 512, c => {
    const grad = c.createLinearGradient(22, 26, 663, 494);
    grad.addColorStop(0, '#343f49');
    grad.addColorStop(0.39, '#222e3a');
    grad.addColorStop(0.68, '#35424c');
    grad.addColorStop(1, '#16212a');
    c.fillStyle = grad;
    c.fillRect(0, 0, 768, 512);

    c.save();
    c.translate(354, 251);
    c.rotate(-0.127);

    c.fillStyle = 'rgba(10,16,24,0.38)';
    c.fillRect(-490, -141, 1000, 63);
    c.fillStyle = 'rgba(14,22,31,0.3)';
    c.fillRect(149, -320, 98, 720);

    const reflexo = c.createLinearGradient(0, -45, 0, 19);
    reflexo.addColorStop(0, 'rgba(120,148,168,0)');
    reflexo.addColorStop(0.43, 'rgba(135,159,181,0.2)');
    reflexo.addColorStop(0.52, 'rgba(143,165,185,0.49)');
    reflexo.addColorStop(0.64, 'rgba(135,159,181,0.16)');
    reflexo.addColorStop(1, 'rgba(120,148,168,0)');
    c.fillStyle = reflexo;
    c.fillRect(-341, -45, 368, 64);

    c.fillStyle = 'rgba(123,147,167,0.15)';
    c.fillRect(182, 127, 273, 12);
    c.fillStyle = 'rgba(87,65,52,0.19)';
    c.fillRect(-400, 72, 900, 19);
    c.restore();

    for (let i = 0; i < 280; i++) {
      c.fillStyle = `rgba(14,21,27,${rnd(90000 + i) * 0.11})`;
      c.fillRect(rnd(90300 + i) * 768, rnd(90600 + i) * 512, 1.7, 1.1);
    }
  });

  superficie(
    g, 'Poça rasa',
    geo,
    new THREE.MeshStandardMaterial({
      map: mapa,
      vertexColors: true,
      roughness: 0.105,
      metalness: 0.16,
      emissiveMap: mapa,
      emissive: '#536777',
      emissiveIntensity: 0.065,
    }),
    ZERO
  );
}

function texturaParede(): THREE.CanvasTexture {
  return pinta(3072, 768, c => {
    const esc = 240;
    c.setTransform(esc, 0, 0, -esc, 1536, 768);

    function trinca(
      origem: Ponto,
      destino: Ponto,
      seed: number,
      espessura: number,
      subdivisoes: number
    ): void {
      let pontos: Ponto[] = [origem, destino];

      for (let k = 0; k < subdivisoes; k++) {
        const proximos: Ponto[] = [];
        for (let j = 0; j < pontos.length - 1; j++) {
          const a = pontos[j];
          const b = pontos[j + 1];
          const dx = b[0] - a[0];
          const dy = b[1] - a[1];
          const desvio = (rnd(seed + k * 197 + j) - 0.5) * 0.49;
          proximos.push(a);
          proximos.push([
            (a[0] + b[0]) * 0.5 - dy * desvio,
            (a[1] + b[1]) * 0.5 + dx * desvio,
          ]);
        }
        proximos.push(pontos[pontos.length - 1]);
        pontos = proximos;
      }

      c.beginPath();
      c.moveTo(...pontos[0]);
      for (let i = 1; i < pontos.length; i++) c.lineTo(...pontos[i]);
      c.lineJoin = 'round';
      c.lineCap = 'round';
      c.strokeStyle = 'rgba(28,31,35,0.14)';
      c.lineWidth = espessura * 2.7;
      c.stroke();
      c.strokeStyle = 'rgba(19,24,30,0.58)';
      c.lineWidth = espessura;
      c.stroke();
    }

    // Marcas de água sob juntas, chumbadores e passagens.
    for (const [x, y, largura, comprimento] of [
      [-5.87, 2.95, 0.48, 1.82],
      [-4.83, 2.96, 0.32, 0.97],
      [-3.12, 2.98, 0.4, 1.56],
      [-2.7, 2.37, 0.33, 1.08],
      [-1.76, 2.96, 0.27, 0.64],
      [-0.47, 2.94, 0.25, 1.37],
      [1.3, 2.94, 0.37, 1.12],
      [2.72, 2.34, 0.78, 1.94],
      [3.58, 2.97, 0.32, 0.89],
      [4.98, 2.96, 0.53, 1.86],
      [5.78, 2.38, 0.48, 1.25],
    ]) {
      const seed = Math.floor((x + 7) * 1171);
      const base = c.createLinearGradient(0, y, 0, y - comprimento);
      base.addColorStop(0, 'rgba(33,37,35,0.18)');
      base.addColorStop(0.68, 'rgba(34,38,35,0.059)');
      base.addColorStop(1, 'rgba(34,38,35,0)');
      c.fillStyle = base;
      c.fillRect(x - largura / 2, y - comprimento, largura, comprimento);

      for (let i = 0; i < 34; i++) {
        const xx = x + (rnd(seed + i) - 0.5) * largura;
        const h = comprimento * (0.19 + 0.81 * rnd(seed + i + 47));
        const w = 0.003 + Math.pow(rnd(seed + i + 90), 2) * 0.036;
        const alfa = 0.05 + rnd(seed + i + 132) * 0.16;

        const grad = c.createLinearGradient(0, y, 0, y - h);
        grad.addColorStop(0, `rgba(46,43,36,${alfa})`);
        grad.addColorStop(0.51, `rgba(37,39,35,${alfa * 0.75})`);
        grad.addColorStop(0.9, `rgba(38,39,36,${alfa * 0.35})`);
        grad.addColorStop(1, 'rgba(38,39,36,0)');

        c.beginPath();
        c.moveTo(xx - w, y);
        c.bezierCurveTo(
          xx + w * 0.4, y - h * 0.33,
          xx - w * 1.6, y - h * 0.68,
          xx, y - h
        );
        c.lineTo(xx + w * 0.36, y - h);
        c.bezierCurveTo(
          xx + w * 0.63, y - h * 0.68,
          xx + w * 1.38, y - h * 0.26,
          xx + w, y
        );
        c.closePath();
        c.fillStyle = grad;
        c.fill();
      }
    }

    trinca([-5.41, 3.07], [-4.96, 2.25], 93001, 0.008, 5);
    trinca([-4.96, 2.25], [-5.33, 1.62], 93002, 0.008, 5);
    trinca([-4.96, 2.25], [-4.51, 1.997], 93003, 0.004, 4);

    trinca([-2.175, 2.95], [-1.793, 2.428], 93101, 0.007, 5);
    trinca([-1.793, 2.428], [-1.931, 1.753], 93102, 0.006, 5);
    trinca([-1.931, 1.753], [-1.566, 1.211], 93103, 0.005, 5);
    trinca([-1.931, 1.753], [-2.274, 1.522], 93104, 0.004, 4);

    trinca([1.721, 0.044], [1.976, 0.678], 93201, 0.009, 5);
    trinca([1.976, 0.678], [1.743, 1.289], 93202, 0.005, 5);
    trinca([1.976, 0.678], [2.271, 0.958], 93203, 0.005, 4);

    trinca([4.783, 2.957], [4.327, 2.293], 93301, 0.008, 5);
    trinca([4.327, 2.293], [4.605, 1.746], 93302, 0.006, 5);
    trinca([4.327, 2.293], [3.983, 2.003], 93303, 0.004, 4);

    const umidade = c.createLinearGradient(0, 0, 0, 0.58);
    umidade.addColorStop(0, 'rgba(22,25,30,0.53)');
    umidade.addColorStop(0.24, 'rgba(25,29,32,0.24)');
    umidade.addColorStop(1, 'rgba(26,30,32,0)');
    c.fillStyle = umidade;
    c.fillRect(-6.4, 0, 12.8, 0.58);

    for (let i = 0; i < 175; i++) {
      const x = -6.4 + rnd(94000 + i) * 12.8;
      const y = 0.03 + rnd(94300 + i) * 0.173;
      mancha(
        c, x, y,
        0.022 + rnd(94600 + i) * 0.15,
        0.013 + rnd(94900 + i) * 0.09,
        95500 + i * 64,
        `rgba(29,34,32,${0.04 + rnd(95200 + i) * 0.14})`
      );
    }

    for (let i = 0; i < 87; i++) {
      const x = -6.36 + rnd(108000 + i) * 12.72;
      const y = 1.09 + (rnd(108100 + i) - 0.5) * 0.063;
      mancha(
        c, x, y,
        0.008 + rnd(108200 + i) * 0.044,
        0.003 + rnd(108300 + i) * 0.011,
        108400 + i * 63,
        'rgba(48,51,54,0.37)'
      );
    }
  });
}

function parede(g: THREE.Group): void {
  superficie(
    g,
    'Trincas e infiltrações',
    new THREE.PlaneGeometry(12.8, 3.2),
    new THREE.MeshStandardMaterial({
      map: texturaParede(),
      transparent: true,
      depthWrite: false,
      roughness: 0.97,
    }),
    [0, 1.6, -6.477]
  );
}

export function equipaGaragem(): THREE.Group {
  const g = new THREE.Group();
  g.name = 'Garagem subterrânea — equipamentos';

  // A cópia preserva o material fotográfico compartilhado pela cena.
  const cimento = foto('cimento', {
    cor: '#737b8a',
    r: 0.96,
    esc: 1.13,
    rel: 0.68,
  }).clone();

  cimento.vertexColors = true;
  cimento.side = THREE.FrontSide;

  const concreto = new Lote('Concreto e batentes', cimento);
  const pintura = new Lote('Chapas e pintura industrial', material(0.66, 0.24));
  const ferro = new Lote('Ferragens e galvanizados', material(0.46, 0.61));
  const borracha = new Lote('Borracha e cavidades', material(0.91, 0.025));

  estrutura(concreto, pintura, ferro);
  eletrica(pintura, ferro, borracha);
  sprinklers(pintura, ferro);
  ventilacao(pintura, ferro, borracha);

  espelho(g, pintura, ferro, borracha);
  extintor(g, pintura, ferro, borracha);
  saida(g, pintura, ferro);

  batentes(concreto, pintura, ferro, borracha);
  ralo(pintura, ferro, borracha);
  cone(pintura, borracha);
  carroCoberto(g, borracha, pintura);

  concreto.finalizar(g);
  pintura.finalizar(g);
  ferro.finalizar(g);
  borracha.finalizar(g);

  chao(g);
  poca(g);
  parede(g);

  return g;
}
