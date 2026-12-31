// balcaoPecas.ts
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {
  caixa, cil, COR, malha, mat, NOME, pinta, rnd,
  type Marca, type Vec,
} from './base';
import { Letreiro } from './locais';

const PI = Math.PI;
const VOLTA = PI * 2;
const CIMA: Vec = [-PI / 2, 0, 0];
const ZERO: Vec = [0, 0, 0];

type Par = [number, number];
type Secao = [number, number, number, number];

// Contornos anti-horários vistos de +Z.
function contorno(
  largura: number,
  altura: number,
  raio: number,
  passos = 2,
): Par[] {
  const pontos: Par[] = [];
  const r = Math.min(raio, largura * 0.499, altura * 0.499);
  const x = largura / 2 - r;
  const y = altura / 2 - r;

  for (let i = 0; i < 4; i++) {
    const cx = i === 0 || i === 3 ? x : -x;
    const cy = i < 2 ? y : -y;

    for (let j = 0; j <= passos; j++) {
      const a = (i + j / passos) * PI / 2;
      pontos.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
    }
  }
  return pontos;
}

function anel(
  z: number,
  largura: number,
  altura: number,
  raio: number,
  passos = 2,
): Vec[] {
  return contorno(largura, altura, raio, passos)
    .map(([x, y]): Vec => [x, y, z]);
}

// A mesma construção serve para carcaças, aros e embalagens.
function pele(
  aneis: Vec[][],
  fundo: boolean,
  topo: boolean,
  largura = 1,
  altura = 1,
): THREE.BufferGeometry {
  const p: number[] = [];
  const uv: number[] = [];
  const indices: number[] = [];
  const n = aneis[0].length;

  const ponto = (v: Vec): number => {
    const i = p.length / 3;
    p.push(v[0], v[1], v[2]);
    uv.push(0.5 + v[0] / largura, 0.5 + v[1] / altura);
    return i;
  };

  if (aneis.length > 1) {
    for (const a of aneis) {
      for (const v of a) ponto(v);
    }

    for (let j = 0; j < aneis.length - 1; j++) {
      for (let i = 0; i < n; i++) {
        const a = j * n + i;
        const b = j * n + (i + 1) % n;
        indices.push(a, b, b + n, a, b + n, a + n);
      }
    }
  }

  const tampa = (a: Vec[], frente: boolean): void => {
    const centro: Vec = [0, 0, 0];
    for (const v of a) {
      centro[0] += v[0] / n;
      centro[1] += v[1] / n;
      centro[2] += v[2] / n;
    }

    const c = ponto(centro);
    const inicio = p.length / 3;
    for (const v of a) ponto(v);

    for (let i = 0; i < n; i++) {
      const x = inicio + i;
      const y = inicio + (i + 1) % n;
      if (frente) indices.push(c, x, y);
      else indices.push(c, y, x);
    }
  };

  if (fundo) tampa(aneis[0], false);
  if (topo) tampa(aneis[aneis.length - 1], true);

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

function perfil(
  secoes: Secao[],
  passos = 2,
  fundo = true,
  topo = true,
): THREE.BufferGeometry {
  return pele(
    secoes.map(([z, w, h, r]) => anel(z, w, h, r, passos)),
    fundo,
    topo,
    secoes[0][1],
    secoes[0][2],
  );
}

function arred(
  w: number,
  h: number,
  d: number,
  r: number,
  chanfro: number,
  passos = 2,
): THREE.BufferGeometry {
  const b = Math.min(chanfro, d * 0.45, r * 0.8);
  const z = d / 2;

  return perfil([
    [-z, w - 2 * b, h - 2 * b, r - b],
    [-z + b, w, h, r],
    [z - b, w, h, r],
    [z, w - 2 * b, h - 2 * b, r - b],
  ], passos);
}

// Duas faces físicas, cada uma com sua própria normal.
function verso(g: THREE.BufferGeometry): THREE.BufferGeometry {
  const a = g.index ? g.toNonIndexed() : g.clone();
  const b = a.clone();

  for (const nome of ['position', 'normal', 'uv']) {
    const at = b.getAttribute(nome);
    if (!at) continue;

    for (let i = 0; i < at.count; i += 3) {
      for (let k = 0; k < at.itemSize; k++) {
        const x = at.getComponent(i + 1, k);
        at.setComponent(i + 1, k, at.getComponent(i + 2, k));
        at.setComponent(i + 2, k, x);
      }
    }
  }

  const normal = b.getAttribute('normal');
  if (normal) {
    for (let i = 0; i < normal.count; i++) {
      normal.setXYZ(
        i,
        -normal.getX(i),
        -normal.getY(i),
        -normal.getZ(i),
      );
    }
  }

  const unida = mergeGeometries([a, b], false);
  if (!unida) throw new Error('Falha ao montar as duas faces.');
  return unida;
}

const escalaMapa = new WeakMap<THREE.Material, number>();

// Projeção por face para manter o grão na escala da peça.
function projeta(g: THREE.BufferGeometry, escala: number): void {
  const p = g.getAttribute('position');
  const uv = g.getAttribute('uv');
  const a = new THREE.Vector3();
  const b = new THREE.Vector3();
  const c = new THREE.Vector3();

  for (let i = 0; i < p.count; i += 3) {
    a.fromBufferAttribute(p, i);
    b.fromBufferAttribute(p, i + 1).sub(a);
    c.fromBufferAttribute(p, i + 2).sub(a);
    b.cross(c);

    const x = Math.abs(b.x);
    const y = Math.abs(b.y);
    const z = Math.abs(b.z);

    for (let j = i; j < i + 3; j++) {
      const u = x > y && x > z ? p.getZ(j) : p.getX(j);
      const v = y > x && y > z ? p.getZ(j) : p.getY(j);
      uv.setXY(j, u * escala, v * escala);
    }
  }
}

// Só as partes móveis ficam separadas.
class Lote {
  private partes = new Map<THREE.Material, THREE.BufferGeometry[]>();

  por(
    geometria: THREE.BufferGeometry,
    material: THREE.Material,
    pos: Vec = ZERO,
    rot: Vec = ZERO,
  ): void {
    const g = geometria.index
      ? geometria.toNonIndexed()
      : geometria.clone();

    g.clearGroups();

    if (!g.getAttribute('normal')) g.computeVertexNormals();
    if (!g.getAttribute('uv')) {
      g.setAttribute(
        'uv',
        new THREE.Float32BufferAttribute(
          new Float32Array(g.getAttribute('position').count * 2),
          2,
        ),
      );
    }

    for (const nome of Object.keys(g.attributes)) {
      if (nome !== 'position' && nome !== 'normal' && nome !== 'uv') {
        g.deleteAttribute(nome);
      }
    }

    g.applyMatrix4(
      new THREE.Matrix4().makeRotationFromEuler(
        new THREE.Euler(rot[0], rot[1], rot[2]),
      ),
    );
    g.translate(pos[0], pos[1], pos[2]);

    const escala = escalaMapa.get(material);
    if (escala !== undefined) projeta(g, escala);

    const lista = this.partes.get(material);
    if (lista) lista.push(g);
    else this.partes.set(material, [g]);
  }

  bloco(
    w: number,
    h: number,
    d: number,
    m: THREE.Material,
    pos: Vec,
    rot: Vec = ZERO,
  ): void {
    this.por(caixa(w, h, d), m, pos, rot);
  }

  haste(
    a: Vec,
    b: Vec,
    raio: number,
    material: THREE.Material,
    lados = 6,
  ): void {
    const inicio = new THREE.Vector3(...a);
    const fim = new THREE.Vector3(...b);
    const dir = fim.clone().sub(inicio);
    const comprimento = dir.length();

    if (comprimento < 0.00001) return;

    const g = cil(raio, raio, comprimento, lados).clone();
    const q = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      dir.normalize(),
    );

    g.applyQuaternion(q);
    inicio.lerp(fim, 0.5);
    this.por(g, material, [inicio.x, inicio.y, inicio.z]);
  }

  fecha(destino: THREE.Group): void {
    for (const [material, lista] of this.partes) {
      const g = mergeGeometries(lista, false);
      if (!g) throw new Error('Geometrias incompatíveis no balcão.');
      const objeto = malha(g, material);

      if (material.transparent || material instanceof THREE.MeshBasicMaterial) {
        objeto.castShadow = false;
      }

      destino.add(objeto);
      for (const parte of lista) parte.dispose();
    }

    this.partes.clear();
  }
}

function elipse(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  rx: number,
  ry: number,
  giro: number,
  cor: string,
): void {
  c.beginPath();
  c.ellipse(x, y, rx, ry, giro, 0, VOLTA);
  c.fillStyle = cor;
  c.fill();
}

function materialImpresso(
  mapa: THREE.CanvasTexture,
  rugosidade = 0.72,
  cor = '#cfc9bd',
): THREE.MeshStandardMaterial {
  mapa.anisotropy = 4;
  return new THREE.MeshStandardMaterial({
    map: mapa,
    color: cor,
    roughness: rugosidade,
  });
}

function materialGasto(isopor: boolean): THREE.MeshStandardMaterial {
  const mapa = pinta(512, 512, (c) => {
    c.fillStyle = isopor ? '#c4c2b5' : '#b3ab96';
    c.fillRect(0, 0, 512, 512);

    const total = isopor ? 4400 : 2200;

    for (let i = 0; i < total; i++) {
      const x = rnd(1000 + i * 7) * 512;
      const y = rnd(1001 + i * 7) * 512;
      const r = 0.4 + rnd(1002 + i * 7) * (isopor ? 3.4 : 1.2);

      if (isopor) {
        elipse(c, x, y, r, r * 0.86, 0.4, 'rgba(72,66,49,0.12)');
        elipse(c, x - 0.35, y - 0.65, r * 0.85, r * 0.72, 0.4,
          'rgba(239,235,214,0.20)');
      } else {
        c.fillStyle = i % 3
          ? 'rgba(76,58,32,0.13)'
          : 'rgba(228,213,178,0.18)';
        c.fillRect(x, y, r, r);
      }
    }

    for (let i = 0; i < 42; i++) {
      const x = rnd(50000 + i * 5) * 512;
      const y = rnd(50001 + i * 5) * 512;
      const r = 6 + 48 * rnd(50002 + i * 5);
      const mancha = c.createRadialGradient(x, y, 0, x, y, r);
      mancha.addColorStop(0, isopor
        ? 'rgba(112,79,42,0.095)'
        : 'rgba(88,63,26,0.12)');
      mancha.addColorStop(1, 'rgba(75,52,24,0)');
      c.fillStyle = mancha;
      c.fillRect(x - r, y - r, r * 2, r * 2);
    }

    c.lineCap = 'round';
    for (let i = 0; i < 66; i++) {
      const x = rnd(54000 + i * 4) * 512;
      const y = rnd(54001 + i * 4) * 512;
      const d = 3 + rnd(54002 + i * 4) * 30;
      c.strokeStyle = i % 4
        ? 'rgba(69,52,31,0.12)'
        : 'rgba(236,222,188,0.24)';
      c.lineWidth = 0.4 + rnd(54003 + i * 4) * 1.2;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + d, y + (rnd(57000 + i) - 0.5) * 12);
      c.stroke();
    }
  }, true);

  const m = new THREE.MeshStandardMaterial({
    map: mapa,
    roughness: isopor ? 0.92 : 0.66,
    bumpMap: mapa,
    bumpScale: isopor ? 0.0008 : 0.00018,
  });

  escalaMapa.set(m, isopor ? 5.8 : 4.1);
  return m;
}

// ---------------------------------------------------------------------
// Registradora
// ---------------------------------------------------------------------

const LEGENDAS: string[][] = [
  ['C', 'ANULA', 'PLU', '0', '00', ',', 'DIN', 'SUB', 'TOTAL'],
  ['FC', 'DESC', '01', '1', '2', '3', 'CRÉD', 'CX', ''],
  ['%', 'ACR', '02', '4', '5', '6', 'DÉB', 'RET', 'ENT'],
  ['X', 'PREÇO', '03', '7', '8', '9', 'VALE', 'QTD', 'SOMA'],
  ['PAPEL', 'HORA', '04', '05', '06', '07', '08', '09', '10'],
];

function teclado(): THREE.Group {
  const g = new THREE.Group();
  const lote = new Lote();

  const base = mat('#383832', { r: 0.74 });
  const borda = mat('#777260', { r: 0.7 });
  const passoX = 0.037;
  const passoY = 0.039;

  const mapa = pinta(1152, 640, (c) => {
    c.fillStyle = '#3b3930';
    c.fillRect(0, 0, 1152, 640);

    for (let j = 0; j < 5; j++) {
      for (let i = 0; i < 9; i++) {
        const s = LEGENDAS[j][i];
        if (!s) continue;

        const x = i * 128;
        const y = (4 - j) * 128;
        const numero = i >= 3 && i <= 5 && j < 4;
        const total = i === 8 && j === 0;
        const apagar = i === 0 && j < 2;
        const funcao = i >= 6 && j < 4;
        const cor = total ? '#d17b32'
          : apagar ? '#ae4c3b'
          : numero ? '#c7c2b3'
          : funcao ? '#537e77'
          : j === 4 ? '#9b9b81'
          : '#888c89';

        c.fillStyle = cor;
        c.fillRect(x, y, 128, 128);

        const luz = c.createLinearGradient(x, y, x, y + 128);
        luz.addColorStop(0, 'rgba(240,231,200,0.18)');
        luz.addColorStop(0.23, 'rgba(240,231,200,0.04)');
        luz.addColorStop(0.82, 'rgba(39,31,21,0.04)');
        luz.addColorStop(1, 'rgba(39,31,21,0.32)');
        c.fillStyle = luz;
        c.fillRect(x, y, 128, 128);

        c.strokeStyle = 'rgba(37,35,25,0.18)';
        c.lineWidth = 3;
        c.strokeRect(x + 9, y + 9, 110, 110);

        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.fillStyle = apagar || funcao ? '#e0d8c2' : '#242a29';

        let tamanho = numero ? 66 : s.length === 1 ? 53 : 33;
        c.font = `800 ${tamanho}px Poppins`;
        const medida = c.measureText(s).width;

        if (medida > 100) tamanho = Math.floor(tamanho * 100 / medida);
        c.font = `800 ${tamanho}px Poppins`;
        c.fillText(s, x + 64, y + 65, 104);

        if (numero && s === '5') {
          c.fillStyle = '#777261';
          c.fillRect(x + 50, y + 103, 28, 5);
        }

        for (let k = 0; k < 14; k++) {
          const seed = 60000 + (j * 9 + i) * 51 + k * 3;
          c.fillStyle = 'rgba(91,69,38,0.18)';
          c.fillRect(
            x + 8 + 112 * rnd(seed),
            y + 8 + 112 * rnd(seed + 1),
            1 + 3 * rnd(seed + 2),
            1.4,
          );
        }
      }
    }
  });

  const teclas = materialImpresso(mapa, 0.59, '#ded9ce');

  lote.por(arred(0.358, 0.215, 0.010, 0.011, 0.0025),
    borda, [0, 0, 0.001]);
  lote.por(arred(0.346, 0.203, 0.009, 0.008, 0.002),
    base, [0, 0, 0.006]);

  for (let j = 0; j < 5; j++) {
    for (let i = 0; i < 9; i++) {
      if (!LEGENDAS[j][i]) continue;

      const id = j * 9 + i;
      const total = i === 8 && j === 0;
      const w = 0.033;
      const h = total ? 0.073 : 0.034;
      const altura = 0.0125 + rnd(62000 + id) * 0.0015;

      const tecla = pele([
        anel(0, w, h, 0.0035, 1),
        anel(altura - 0.0028, w - 0.0028, h - 0.003, 0.0035, 1),
        anel(altura, w - 0.006, h - 0.006, 0.0028, 1),
      ], false, true, w, h);

      const uv = tecla.getAttribute('uv');
      for (let k = 0; k < uv.count; k++) {
        const u = uv.getX(k);
        const v = uv.getY(k);
        uv.setXY(k, (i + 0.02 + u * 0.96) / 9, (j + 0.02 + v * 0.96) / 5);
      }

      lote.por(tecla, teclas, [
        (i - 4) * passoX + (rnd(63000 + id) - 0.5) * 0.0007,
        (j - 2) * passoY + (total ? passoY / 2 : 0),
        0.009,
      ], [0, 0, (rnd(64000 + id) - 0.5) * 0.025]);
    }
  }

  lote.fecha(g);
  return g;
}

function cupom(): THREE.Mesh {
  const mapa = pinta(256, 512, (c) => {
    c.fillStyle = '#d0c7ad';
    c.fillRect(0, 0, 256, 512);

    c.textAlign = 'center';
    c.fillStyle = '#49473e';
    c.font = '900 27px Poppins';
    c.fillText('LANCHONETE', 128, 49, 220);
    c.font = '700 15px JetBrains Mono';
    c.fillText('CUPOM DE VENDA', 128, 77);
    c.fillText('----------------------', 128, 103);

    const linhas = [
      ['01  LANCHE', '8,90'],
      ['01  SUCO', '3,00'],
      ['01  FRITAS', '5,00'],
      ['SUBTOTAL', '16,90'],
      ['DINHEIRO', '20,00'],
      ['TROCO', '3,10'],
    ];

    linhas.forEach(([nome, valor], i) => {
      const y = 138 + i * 33;
      c.textAlign = 'left';
      c.fillText(nome, 17, y);
      c.textAlign = 'right';
      c.fillText(valor, 239, y);
    });

    c.textAlign = 'center';
    c.fillText('----------------------', 128, 343);
    c.font = '700 20px JetBrains Mono';
    c.fillText('OBRIGADO!', 128, 381);

    for (let i = 0; i < 49; i++) {
      c.fillStyle = '#555143';
      c.fillRect(30 + i * 4, 403, 1 + rnd(70000 + i) * 2.4, 46);
    }

    for (let i = 0; i < 380; i++) {
      c.fillStyle = 'rgba(109,76,33,0.10)';
      c.fillRect(
        rnd(71000 + i * 2) * 256,
        rnd(71001 + i * 2) * 512,
        1.4, 1.5,
      );
    }
  });

  const p: number[] = [];
  const uv: number[] = [];
  const indices: number[] = [];
  const linhas = 9;
  const colunas = 12;

  for (let j = 0; j <= linhas; j++) {
    const v = j / linhas;
    const curva = v * 1.55;

    for (let i = 0; i <= colunas; i++) {
      const u = i / colunas;
      const ponta = j === linhas ? (i % 2) * 0.0018 : 0;

      p.push(
        (u - 0.5) * 0.058 + v * v * 0.003,
        0.078 * Math.sin(curva) + ponta + (u - 0.5) * v * 0.004,
        -0.046 * (1 - Math.cos(curva)) + 0.002 * Math.sin(u * PI) * v,
      );
      uv.push(u, v);

      if (i < colunas && j < linhas) {
        const a = j * (colunas + 1) + i;
        const b = a + colunas + 1;
        indices.push(a, a + 1, b + 1, a, b + 1, b);
      }
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();

  return malha(
    verso(geo),
    materialImpresso(mapa, 0.88, '#d7d1c3'),
    [-0.151, 0.288, -0.048],
  );
}

function interiorGaveta(): THREE.MeshStandardMaterial {
  const mapa = pinta(768, 768, (c) => {
    c.fillStyle = '#454844';
    c.fillRect(0, 0, 768, 768);

    for (let i = 0; i < 5; i++) {
      const x = i * 153.6;
      const sombra = c.createLinearGradient(x, 0, x + 153.6, 0);
      sombra.addColorStop(0, '#222622');
      sombra.addColorStop(0.16, '#464943');
      sombra.addColorStop(0.76, '#4c4d45');
      sombra.addColorStop(1, '#242722');
      c.fillStyle = sombra;
      c.fillRect(x, 0, 153.6, 768);
    }

    for (const y of [0, 444, 768]) {
      const sombra = c.createLinearGradient(0, y - 35, 0, y + 35);
      sombra.addColorStop(0, 'rgba(16,18,16,0)');
      sombra.addColorStop(0.5, 'rgba(15,16,14,0.65)');
      sombra.addColorStop(1, 'rgba(16,18,16,0)');
      c.fillStyle = sombra;
      c.fillRect(0, y - 35, 768, 70);
    }

    for (let i = 0; i < 1300; i++) {
      const seed = 80000 + i * 4;
      const x = rnd(seed) * 768;
      const y = rnd(seed + 1) * 768;
      const r = 0.3 + rnd(seed + 2) * 1.7;
      elipse(c, x, y, r, r * 0.7, rnd(seed + 3) * PI,
        i % 3 ? 'rgba(189,164,113,0.32)' : 'rgba(29,27,22,0.55)');
    }

    for (let i = 0; i < 85; i++) {
      const x = rnd(86000 + i * 3) * 768;
      const y = rnd(86001 + i * 3) * 768;
      c.strokeStyle = 'rgba(172,166,144,0.19)';
      c.lineWidth = 0.7 + rnd(86002 + i * 3);
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + 8, y + 14 + rnd(87000 + i) * 50);
      c.stroke();
    }
  });

  return materialImpresso(mapa, 0.79, '#d9d4c9');
}

function montaGaveta(): THREE.Group {
  const g = new THREE.Group();
  const lote = new Lote();

  const metal = mat('#82847c', { r: 0.56, m: 0.42 });
  const chapa = mat('#60645f', { r: 0.62, m: 0.32 });
  const escuro = mat('#30332f', { r: 0.72, m: 0.15 });
  const borracha = mat('#222520', { r: 0.85 });
  const mola = mat('#aaa999', { r: 0.49, m: 0.46 });
  const frente = mat('#a9a590', { r: 0.59, m: 0.24 });
  const latao = mat('#b79b61', { r: 0.5, m: 0.45 });

  lote.bloco(0.37, 0.006, 0.37, chapa, [0, 0.014, 0]);
  lote.por(new THREE.PlaneGeometry(0.364, 0.362),
    interiorGaveta(), [0, 0.021, 0], CIMA);

  for (let i = 0; i <= 5; i++) {
    const x = -0.183 + i * 0.0732;
    const externa = i === 0 || i === 5;
    const h = externa ? 0.072 : 0.055;

    lote.bloco(0.004, h, 0.368, chapa, [x, 0.016 + h / 2, 0]);
    lote.bloco(0.0058, 0.004, 0.365, metal, [x, 0.016 + h, 0]);
  }

  lote.bloco(0.37, 0.054, 0.004, chapa, [0, 0.043, 0.03]);
  lote.bloco(0.37, 0.005, 0.006, metal, [0, 0.071, 0.03]);
  lote.bloco(0.37, 0.071, 0.005, chapa, [0, 0.051, -0.182]);

  // Os cinco grampos estão abaixados sobre os nichos vazios.
  for (let i = 0; i < 5; i++) {
    const x = -0.1464 + i * 0.0732;
    const z = -0.018 + (rnd(88000 + i) - 0.5) * 0.012;
    const y = 0.027 + rnd(88100 + i) * 0.0015;

    lote.bloco(0.047, 0.012, 0.014, escuro, [x, 0.065, -0.151]);
    lote.haste([x - 0.025, 0.071, -0.15],
      [x + 0.025, 0.071, -0.15], 0.0032, mola, 8);

    for (const lado of [-1, 1]) {
      const a: Vec = [x + lado * 0.014, 0.071, -0.15];
      const b: Vec = [x + lado * 0.014, 0.067, -0.115];
      const d: Vec = [x + lado * 0.009, y + 0.003, z];

      lote.haste(a, b, 0.0019, mola, 5);
      lote.haste(b, d, 0.0019, mola, 5);
    }

    lote.haste([x - 0.014, y, z], [x + 0.014, y, z],
      0.004, borracha, 8);
  }

  // Um único clipe de papel esquecido.
  const pontos = [
    [-0.005, -0.010], [-0.005, 0.009], [-0.003, 0.013],
    [0.001, 0.014], [0.005, 0.011], [0.005, -0.011],
    [0.003, -0.015], [-0.002, -0.016], [-0.008, -0.012],
    [-0.008, 0.008], [-0.007, 0.011],
  ].map(([x, z]) => new THREE.Vector3(x, 0, z));

  const curva = new THREE.CatmullRomCurve3(pontos);
  lote.por(new THREE.TubeGeometry(curva, 20, 0.00095, 5, false),
    mola, [0.075, 0.025, 0.113], [0, -0.56, 0]);

  // Espelho da gaveta e puxador fundido.
  lote.por(arred(0.385, 0.115, 0.014, 0.009, 0.003),
    frente, [0, 0.064, 0.193]);
  lote.por(arred(0.363, 0.084, 0.006, 0.006, 0.0018),
    chapa, [0, 0.064, 0.199]);
  lote.por(arred(0.351, 0.073, 0.006, 0.005, 0.0015),
    frente, [0, 0.064, 0.203]);

  lote.por(arred(0.128, 0.036, 0.008, 0.008, 0.002),
    escuro, [-0.012, 0.073, 0.207]);

  for (const lado of [-1, 1]) {
    lote.bloco(0.012, 0.019, 0.016, chapa,
      [-0.012 + lado * 0.051, 0.078, 0.211]);
  }

  lote.por(arred(0.113, 0.016, 0.014, 0.006, 0.0025),
    metal, [-0.012, 0.082, 0.22]);

  for (const lado of [-1, 1]) {
    for (const y of [0.038, 0.092]) {
      lote.por(cil(0.0036, 0.0036, 0.003, 8),
        metal, [lado * 0.163, y, 0.207], [PI / 2, 0, 0]);
      lote.bloco(0.0047, 0.0009, 0.0015, escuro,
        [lado * 0.163, y, 0.209], [0, 0, lado * 0.65]);
    }
  }

  // Cilindro, miolo e chave pendurada.
  const xFecho = 0.125;
  const yFecho = 0.065;

  lote.por(cil(0.014, 0.014, 0.008, 16),
    escuro, [xFecho, yFecho, 0.208], [PI / 2, 0, 0]);
  lote.por(cil(0.0115, 0.012, 0.008, 16),
    metal, [xFecho, yFecho, 0.212], [PI / 2, 0, 0]);
  lote.por(cil(0.0075, 0.0075, 0.006, 12),
    latao, [xFecho, yFecho, 0.216], [PI / 2, 0, 0]);

  lote.bloco(0.003, 0.009, 0.011, escuro,
    [xFecho, yFecho, 0.219], [0, 0, -0.22]);
  lote.bloco(0.0033, 0.006, 0.018, latao,
    [xFecho, yFecho, 0.227], [0, 0, -0.22]);
  lote.por(arred(0.017, 0.02, 0.004, 0.005, 0.001, 1),
    latao, [xFecho - 0.002, yFecho - 0.006, 0.237],
    [0.15, -0.17, -0.22]);
  lote.por(new THREE.TorusGeometry(0.009, 0.0012, 5, 12),
    mola, [xFecho - 0.005, yFecho - 0.021, 0.238],
    [0.18, -0.14, -0.22]);

  lote.fecha(g);
  return g;
}

function texturaAsa(): THREE.MeshStandardMaterial {
  const mapa = pinta(256, 256, (c) => {
    c.fillStyle = '#ac9977';
    c.fillRect(0, 0, 256, 256);

    for (let i = 0; i < 11; i++) {
      c.strokeStyle = i % 2
        ? 'rgba(83,62,38,0.35)'
        : 'rgba(202,179,130,0.5)';
      c.lineWidth = 2 + rnd(90100 + i) * 3;
      c.beginPath();
      c.moveTo(0, 145);
      c.quadraticCurveTo(100, 90 + i * 9, 255, i * 25);
      c.stroke();
    }

    for (let i = 0; i < 5; i++) {
      c.strokeStyle = 'rgba(80,59,38,0.42)';
      c.lineWidth = 4;
      c.beginPath();
      c.moveTo(140 + i * 17, 0);
      c.bezierCurveTo(
        177 + i * 12, 70, 106 + i * 23, 146, 185 + i * 9, 256,
      );
      c.stroke();
    }

    elipse(c, 177, 100, 22, 17, -0.32, '#685338');
    elipse(c, 177, 100, 13, 9, -0.32, '#b8a37b');
    elipse(c, 180, 99, 6, 6, 0, '#59432c');

    for (let i = 0; i < 480; i++) {
      c.fillStyle = 'rgba(61,42,21,0.25)';
      c.fillRect(rnd(91000 + i * 2) * 256,
        rnd(91001 + i * 2) * 256, 1.8, 1.8);
    }
  });

  return materialImpresso(mapa, 0.95, '#d8d1bf');
}

export class Registradora {
  g = new THREE.Group();

  private gav = new THREE.Group();
  private asa: THREE.Group[] = [];
  private bicho = new THREE.Group();

  visor = new Letreiro(512, 150, 0.27, (c, s) => {
    c.fillStyle = '#07140d';
    c.fillRect(0, 0, 512, 150);

    c.fillStyle = '#10291a';
    c.font = '700 104px JetBrains Mono';
    c.textAlign = 'right';
    c.textBaseline = 'middle';
    c.fillText('8888888', 490, 82);

    c.fillStyle = '#5dffa0';
    c.fillText(s, 490, 82);

    c.fillStyle = 'rgba(2,17,9,0.13)';
    for (let i = 0; i < 150; i += 4) c.fillRect(0, i, 512, 1);
  }, 1.4);

  constructor() {
    const lote = new Lote();

    const plastico = materialGasto(false);
    const sombra = mat('#262924', { r: 0.76 });
    const base = mat('#53564f', { r: 0.61, m: 0.27 });
    const metal = mat('#96998e', { r: 0.53, m: 0.42 });
    const borracha = mat('#252822', { r: 0.87 });
    const junta = mat('#686659', { r: 0.76 });
    const papel = mat('#c7bea6', { r: 0.89 });
    const miolo = mat('#89704d', { r: 0.9 });

    // Caixa de aço com vão livre para a gaveta.
    lote.bloco(0.4, 0.008, 0.4, base, [0, 0.004, 0]);
    lote.bloco(0.4, 0.012, 0.4, sombra, [0, 0.125, 0]);
    lote.bloco(0.4, 0.13, 0.012, base, [0, 0.065, -0.194]);

    for (const lado of [-1, 1]) {
      lote.bloco(0.012, 0.13, 0.385, base,
        [lado * 0.194, 0.065, -0.0075]);
      lote.bloco(0.006, 0.105, 0.378, junta,
        [lado * 0.197, 0.065, -0.008]);

      for (const z of [-0.159, 0.155]) {
        lote.bloco(0.024, 0.009, 0.035, borracha,
          [lado * 0.169, 0.0045, z]);
      }

      for (let i = 0; i < 5; i++) {
        lote.bloco(0.004, 0.005, 0.065, sombra,
          [lado * 0.2, 0.042 + i * 0.011, -0.119]);
      }
    }

    const s = new THREE.Shape();
    s.moveTo(-0.193, 0.137);
    s.lineTo(0.193, 0.137);
    s.lineTo(0.193, 0.166);
    s.lineTo(-0.022, 0.264);
    s.lineTo(-0.193, 0.274);
    s.closePath();

    const corpo = new THREE.ExtrudeGeometry(s, {
      depth: 0.38,
      bevelEnabled: true,
      bevelSize: 0.006,
      bevelThickness: 0.006,
      bevelSegments: 3,
      curveSegments: 2,
      steps: 1,
    });

    corpo.translate(0, 0, -0.19);
    corpo.rotateY(-PI / 2);
    lote.por(corpo, plastico);

    lote.bloco(0.389, 0.004, 0.012, junta, [0, 0.143, 0.196]);
    lote.bloco(0.381, 0.005, 0.008, junta, [0, 0.255, -0.195]);

    const teclas = teclado();
    teclas.position.set(0, 0.2225, 0.091);
    teclas.rotation.x = Math.atan(0.1 / 0.22) - PI / 2;
    this.g.add(teclas);

    // Carretel lateral com eixo e guia de saída.
    lote.por(arred(0.082, 0.133, 0.015, 0.009, 0.003),
      junta, [-0.151, 0.278, -0.108], CIMA);
    lote.por(arred(0.074, 0.119, 0.012, 0.008, 0.002),
      plastico, [-0.151, 0.284, -0.108], CIMA);

    for (const lado of [-1, 1]) {
      lote.por(arred(0.008, 0.047, 0.067, 0.003, 0.0015, 1),
        junta, [-0.151 + lado * 0.035, 0.302, -0.113]);
    }

    lote.por(cil(0.029, 0.029, 0.059, 20),
      papel, [-0.151, 0.316, -0.116], [0, 0, PI / 2]);
    lote.por(cil(0.009, 0.009, 0.067, 12),
      miolo, [-0.151, 0.316, -0.116], [0, 0, PI / 2]);
    lote.por(cil(0.004, 0.004, 0.076, 10),
      metal, [-0.151, 0.316, -0.116], [0, 0, PI / 2]);

    lote.bloco(0.067, 0.007, 0.013, sombra,
      [-0.151, 0.29, -0.049]);
    lote.bloco(0.066, 0.004, 0.005, metal,
      [-0.151, 0.295, -0.041]);

    this.g.add(cupom());

    // Coluna e moldura do visor fluorescente.
    lote.por(arred(0.079, 0.079, 0.049, 0.009, 0.004),
      junta, [0.04, 0.292, -0.13]);
    lote.por(arred(0.068, 0.073, 0.043, 0.009, 0.003),
      plastico, [0.04, 0.295, -0.128]);

    const suporteVisor = new THREE.Group();
    const tela = new Lote();
    const bezel = mat('#353c35', { r: 0.61 });
    const vidro = mat('#12251c', { r: 0.5, m: 0.1 });

    tela.por(arred(0.300, 0.1, 0.05, 0.012, 0.005),
      plastico, [0, 0, 0]);
    tela.por(arred(0.286, 0.092, 0.01, 0.008, 0.0025),
      bezel, [0, 0, 0.024]);
    tela.por(arred(0.276, 0.083, 0.006, 0.005, 0.0015),
      vidro, [0, 0, 0.029]);

    for (let i = 0; i < 7; i++) {
      tela.bloco(0.019, 0.003, 0.003, junta,
        [-0.093 + i * 0.031, 0.018, -0.026]);
    }

    tela.fecha(suporteVisor);
    this.visor.o.position.set(0, 0, 0.036);
    suporteVisor.add(this.visor.o);
    suporteVisor.position.set(0.04, 0.345, -0.117);
    suporteVisor.rotation.x = -0.12;
    this.g.add(suporteVisor);

    // Plaqueta de patrimônio desbotada.
    const patrimonio = pinta(384, 72, (c) => {
      c.fillStyle = '#878679';
      c.fillRect(0, 0, 384, 72);
      c.strokeStyle = '#45483d';
      c.lineWidth = 3;
      c.strokeRect(4, 4, 376, 64);
      c.fillStyle = '#30342e';
      c.font = '700 31px JetBrains Mono';
      c.textBaseline = 'middle';
      c.fillText('CX 03   •   009714', 16, 38, 350);
    });

    lote.por(new THREE.PlaneGeometry(0.099, 0.0185),
      materialImpresso(patrimonio), [0.114, 0.153, 0.203]);

    lote.fecha(this.g);

    this.gav = montaGaveta();
    this.g.add(this.gav);

    // A mariposa mantém o voo e a abertura originais.
    const asaMat = texturaAsa();
    const corpoMat = mat('#655036', { r: 0.91 });
    const antenaMat = mat('#423526', { r: 0.92 });

    for (const lado of [1, -1]) {
      const forma = new THREE.Shape();
      forma.moveTo(0, 0.012);
      forma.quadraticCurveTo(lado * 0.026, 0.036, lado * 0.043, 0.013);
      forma.quadraticCurveTo(lado * 0.041, 0.002, lado * 0.033, -0.004);
      forma.quadraticCurveTo(lado * 0.032, -0.014, lado * 0.018, -0.023);
      forma.quadraticCurveTo(lado * 0.006, -0.017, 0, -0.009);
      forma.closePath();

      const geo = new THREE.ShapeGeometry(forma, 5);
      const pos = geo.getAttribute('position');
      const uv = geo.getAttribute('uv');

      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i);
        const y = pos.getY(i);
        uv.setXY(i, Math.abs(x) / 0.044, (y + 0.024) / 0.055);
        pos.setZ(i, 0.002 * Math.sin(Math.abs(x) * 105));
      }
      geo.computeVertexNormals();

      const pivô = new THREE.Group();
      pivô.add(malha(verso(geo), asaMat, ZERO, CIMA));
      this.asa.push(pivô);
      this.bicho.add(pivô);
    }

    const detalhes = new Lote();
    const abdomen = new THREE.SphereGeometry(0.0044, 8, 6);
    abdomen.scale(1, 1, 3.5);
    detalhes.por(abdomen, corpoMat);
    detalhes.por(new THREE.SphereGeometry(0.0046, 7, 5),
      antenaMat, [0, 0, -0.013]);

    for (const lado of [-1, 1]) {
      detalhes.haste([0, 0.001, -0.014],
        [lado * 0.008, 0.004, -0.026],
        0.00055, antenaMat, 4);
    }

    detalhes.fecha(this.bicho);
    this.bicho.visible = false;
    this.g.add(this.bicho);
  }

  aplica(t: number, abre: number, voo: number): void {
    this.gav.position.z = 0.31 * abre;
    this.bicho.visible = voo > 0;

    const f = Math.sin(t * 46) * 0.95;

    this.asa.forEach((a, i) => {
      a.rotation.z = (i ? -1 : 1) * (0.2 + f);
    });

    this.bicho.position.set(
      -0.04 + Math.sin(voo * 6) * 0.05 + voo * 0.06,
      0.06 + voo * 0.36,
      0.33 + Math.cos(voo * 7) * 0.03 + voo * 0.05,
    );
    this.bicho.rotation.set(-0.5, Math.sin(voo * 5) * 0.8, 0);
  }
}

// ---------------------------------------------------------------------
// Caixa de carne
// ---------------------------------------------------------------------

function texturaCarne(variante: number): THREE.MeshStandardMaterial {
  const seed = 120000 + variante * 20000;
  const mapa = pinta(512, 512, (c) => {
    const fundo = c.createRadialGradient(233, 240, 25, 252, 251, 246);
    fundo.addColorStop(0, ['#873c35', '#76342e', '#814038'][variante]);
    fundo.addColorStop(0.48, '#74332c');
    fundo.addColorStop(0.72, '#684139');
    fundo.addColorStop(0.87, '#69564a');
    fundo.addColorStop(1, '#77705d');
    c.fillStyle = fundo;
    c.fillRect(0, 0, 512, 512);

    // Fibras curtas seguindo o corte do músculo.
    c.lineCap = 'round';

    for (let i = 0; i < 1100; i++) {
      const n = seed + i * 7;
      const x = rnd(n) * 512;
      const y = rnd(n + 1) * 512;
      const d = 4 + rnd(n + 2) * 36;
      const a = -0.58 + 0.3 * Math.sin(y * 0.023) + variante * 0.29;
      const dx = d * Math.cos(a);
      const dy = d * Math.sin(a);

      c.strokeStyle = i % 4 === 0
        ? 'rgba(198,123,93,0.16)'
        : i % 5 === 0
          ? 'rgba(167,148,105,0.13)'
          : 'rgba(57,21,20,0.18)';

      c.lineWidth = 0.5 + rnd(n + 3) * 3.2;
      c.beginPath();
      c.moveTo(x, y);
      c.quadraticCurveTo(
        x + dx * 0.5,
        y + dy * 0.5 + (rnd(n + 4) - 0.5) * 9,
        x + dx, y + dy,
      );
      c.stroke();
    }

    // Áreas oxidadas e gordura amarelada junto à borda.
    for (let i = 0; i < 46; i++) {
      const n = seed + 8000 + i * 6;
      const a = rnd(n) * VOLTA;
      const r = 142 + rnd(n + 1) * 90;
      const x = 256 + Math.cos(a) * r;
      const y = 256 + Math.sin(a) * r;
      const tamanho = 18 + rnd(n + 2) * 64;
      const gradiente = c.createRadialGradient(x, y, 0, x, y, tamanho);

      gradiente.addColorStop(0, i % 3
        ? 'rgba(101,102,76,0.48)'
        : 'rgba(116,88,60,0.51)');
      gradiente.addColorStop(1, 'rgba(115,94,64,0)');
      c.fillStyle = gradiente;
      c.fillRect(x - tamanho, y - tamanho, tamanho * 2, tamanho * 2);
    }

    for (let i = 0; i < 16; i++) {
      const n = seed + 8800 + i * 9;
      const a = rnd(n) * VOLTA;
      const r = 175 + rnd(n + 1) * 38;
      const x = 256 + Math.cos(a) * r;
      const y = 256 + Math.sin(a) * r;

      elipse(c, x, y, 13 + rnd(n + 2) * 30,
        3 + rnd(n + 3) * 8, a + PI / 2,
        i % 3 ? 'rgba(183,155,109,0.51)' : 'rgba(145,135,93,0.64)');
    }

    // Marmoreio irregular com pequenas ramificações.
    for (let i = 0; i < 25; i++) {
      const n = seed + 9400 + i * 31;
      let x = rnd(n) * 480;
      let y = rnd(n + 1) * 470;
      const angulo = -0.9 + rnd(n + 2) * 2.5;
      const espessura = 1.4 + rnd(n + 3) * 6.5;

      for (let j = 0; j < 6; j++) {
        const a = angulo + (rnd(n + 4 + j * 3) - 0.5) * 1.6;
        const d = 9 + rnd(n + 5 + j * 3) * 27;
        const xx = x + Math.cos(a) * d;
        const yy = y + Math.sin(a) * d;

        c.strokeStyle = j % 3
          ? 'rgba(200,163,124,0.56)'
          : 'rgba(176,136,100,0.62)';
        c.lineWidth = espessura * (1 - j * 0.12);
        c.beginPath();
        c.moveTo(x, y);
        c.quadraticCurveTo(
          (x + xx) / 2 + 5,
          (y + yy) / 2 - 4,
          xx, yy,
        );
        c.stroke();

        if (j === 2 || j === 4) {
          c.lineWidth = espessura * 0.35;
          c.beginPath();
          c.moveTo(x, y);
          c.lineTo(x + Math.cos(a + 1.1) * 19, y + Math.sin(a + 1.1) * 19);
          c.stroke();
        }

        x = xx;
        y = yy;
      }
    }

    // Vincos do filme esticado contra a carne.
    for (let i = 0; i < 52; i++) {
      const n = seed + 11000 + i * 8;
      const a = rnd(n) * VOLTA;
      const r = 215 + rnd(n + 1) * 38;
      const x = 256 + Math.cos(a) * r;
      const y = 256 + Math.sin(a) * r;
      const d = 25 + rnd(n + 2) * 83;
      const dx = Math.cos(a + 0.18) * d;
      const dy = Math.sin(a + 0.18) * d;

      c.beginPath();
      c.moveTo(x, y);
      c.quadraticCurveTo(
        x - dx * 0.48 + 5,
        y - dy * 0.5 - 3,
        x - dx,
        y - dy,
      );
      c.strokeStyle = 'rgba(54,37,31,0.24)';
      c.lineWidth = 3 + rnd(n + 3) * 3.5;
      c.stroke();

      c.strokeStyle = 'rgba(216,211,188,0.35)';
      c.lineWidth = 0.9 + rnd(n + 4) * 1.8;
      c.stroke();
    }

    for (let i = 0; i < 90; i++) {
      const n = seed + 12000 + i * 5;
      const x = rnd(n) * 512;
      const y = rnd(n + 1) * 512;
      const r = 0.7 + rnd(n + 2) * 3.8;
      elipse(c, x, y, r, r * 0.8, 0, 'rgba(43,24,19,0.26)');
      elipse(c, x - r * 0.25, y - r * 0.35,
        r * 0.55, r * 0.24, -0.4, 'rgba(221,210,188,0.47)');
    }

    // Etiqueta colada no próprio filme.
    c.save();
    c.translate(286 + variante * 9, 177 + variante * 13);
    c.rotate([-0.13, 0.19, -0.22][variante]);

    c.fillStyle = 'rgba(42,23,17,0.38)';
    c.fillRect(-87, -52, 185, 120);
    c.fillStyle = '#cbc4a9';
    c.fillRect(-92, -58, 185, 120);

    c.fillStyle = '#633529';
    c.fillRect(-92, -58, 185, 26);
    c.fillStyle = '#e1d9c0';
    c.font = '900 17px Poppins';
    c.textBaseline = 'middle';
    c.textAlign = 'center';
    c.fillText('CORTE BOVINO', 0, -44, 170);

    c.fillStyle = '#413e32';
    c.textAlign = 'left';
    c.font = '700 13px JetBrains Mono';
    c.fillText(`LOTE  0${34 + variante}7`, -82, -17);
    c.fillText(['0,438 kg', '0,512 kg', '0,476 kg'][variante], -82, 1);

    c.strokeStyle = '#873e2a';
    c.lineWidth = 2.5;
    c.beginPath();
    c.arc(61, -7, 19, 0, VOLTA);
    c.stroke();
    c.textAlign = 'center';
    c.fillStyle = '#873e2a';
    c.font = '900 13px Poppins';
    c.fillText('FRIO', 61, -6);

    c.fillStyle = '#393a30';
    for (let i = 0; i < 47; i++) {
      c.fillRect(-81 + i * 3.4, 17,
        0.8 + rnd(seed + 13000 + i) * 2.1, 32);
    }
    c.restore();

    const brilho = c.createLinearGradient(45, 455, 410, 31);
    brilho.addColorStop(0, 'rgba(215,211,191,0)');
    brilho.addColorStop(0.42, 'rgba(215,211,191,0)');
    brilho.addColorStop(0.48, 'rgba(215,211,191,0.10)');
    brilho.addColorStop(0.52, 'rgba(225,222,203,0.18)');
    brilho.addColorStop(0.58, 'rgba(215,211,191,0.025)');
    brilho.addColorStop(1, 'rgba(215,211,191,0)');
    c.fillStyle = brilho;
    c.fillRect(0, 0, 512, 512);
  });

  mapa.anisotropy = 4;
  return new THREE.MeshStandardMaterial({
    map: mapa,
    color: '#d7cfc1',
    roughness: 0.31,
    metalness: 0,
    bumpMap: mapa,
    bumpScale: 0.00038,
  });
}

function materialSelagem(): THREE.MeshStandardMaterial {
  const mapa = pinta(256, 256, (c) => {
    c.fillStyle = '#9d8d7d';
    c.fillRect(0, 0, 256, 256);

    for (let i = 0; i < 64; i++) {
      const x = i * 4;
      c.strokeStyle = i % 2
        ? 'rgba(216,211,192,0.33)'
        : 'rgba(79,62,50,0.29)';
      c.lineWidth = 1.4;
      c.beginPath();
      c.moveTo(x, 0);
      c.lineTo(x + 8, 256);
      c.stroke();

      c.beginPath();
      c.moveTo(0, x);
      c.lineTo(256, x + 6);
      c.stroke();
    }

    for (let i = 0; i < 39; i++) {
      const a = rnd(190000 + i * 3) * VOLTA;
      const r = 85 + rnd(190001 + i * 3) * 75;
      elipse(c, 128 + Math.cos(a) * r, 128 + Math.sin(a) * r,
        5 + rnd(190002 + i * 3) * 18, 4, a,
        'rgba(100,43,31,0.29)');
    }
  });

  return new THREE.MeshStandardMaterial({
    map: mapa,
    roughness: 0.32,
    color: '#c8bbab',
    bumpMap: mapa,
    bumpScale: 0.0004,
  });
}

function corteEmbalado(
  lote: Lote,
  id: number,
  pos: Vec,
  rot: Vec,
  carne: THREE.Material,
  selagem: THREE.Material,
  superior: boolean,
): void {
  const n = superior ? 24 : 16;
  const seed = 200000 + id * 200;
  const rx = 0.048 + rnd(seed) * 0.005;
  const ry = 0.043 + rnd(seed + 1) * 0.005;
  const fase = rnd(seed + 2) * VOLTA;
  const espessura = superior
    ? 0.044 + rnd(seed + 3) * 0.007
    : 0.046;

  const curva = (escala: number, z: number, relevo: number): Vec[] => {
    const pontos: Vec[] = [];

    for (let i = 0; i < n; i++) {
      const a = VOLTA * i / n;
      const x = Math.cos(a);
      const y = Math.sin(a);
      const r = 1
        + 0.07 * Math.sin(3 * a + fase)
        + 0.035 * Math.sin(5 * a - fase)
        + (rnd(seed + 10 + i) - 0.5) * 0.064;

      pontos.push([
        rx * Math.sign(x) * Math.pow(Math.abs(x), 0.78) * escala * r,
        ry * Math.sign(y) * Math.pow(Math.abs(y), 0.78) * escala * r,
        z + relevo * (
          0.6 * Math.sin(a * 3 + fase)
          + 0.4 * (rnd(seed + 50 + i) - 0.5)
        ),
      ]);
    }

    return pontos;
  };

  const h = espessura / 2;
  const aneis = superior
    ? [
      curva(0.85, -h, 0.002),
      curva(0.99, -h + 0.006, 0.0025),
      curva(1, 0.001, 0.0035),
      curva(0.98, h - 0.008, 0.003),
      curva(0.87, h - 0.002, 0.0032),
      curva(0.56, h + 0.001, 0.003),
    ]
    : [
      curva(0.85, -h, 0.002),
      curva(1, -h + 0.007, 0.002),
      curva(0.99, h - 0.006, 0.002),
      curva(0.85, h, 0.003),
    ];

  lote.por(pele(aneis, true, true, rx * 2.18, ry * 2.18),
    carne, pos, rot);

  if (!superior) return;

  const borda = (escala: number, z: number): Vec[] => {
    const pontos: Vec[] = [];

    for (let i = 0; i < n; i++) {
      const a = i * VOLTA / n;
      const x = Math.cos(a);
      const y = Math.sin(a);
      const irregular = 1 + (rnd(seed + 90 + i) - 0.5) * 0.047;

      pontos.push([
        0.059 * Math.sign(x) * Math.pow(Math.abs(x), 0.44)
          * escala * irregular,
        0.053 * Math.sign(y) * Math.pow(Math.abs(y), 0.44)
          * escala * irregular,
        z + 0.0028 * Math.sin(a * 5 + fase)
          + (rnd(seed + 125 + i) - 0.5) * 0.003,
      ]);
    }
    return pontos;
  };

  // Aba soldada com a borda virada sobre si mesma.
  const aba = pele([
    borda(0.99, -0.002),
    borda(1, 0.001),
    borda(0.94, 0.0035),
    curva(0.93, 0.006, 0.0025),
  ], false, false, 0.122, 0.11);

  lote.por(aba, selagem, pos, rot);
}

function aguaDoFundo(): THREE.MeshStandardMaterial {
  const mapa = pinta(640, 420, (c) => {
    c.fillStyle = '#8e8271';
    c.fillRect(0, 0, 640, 420);

    for (let i = 0; i < 33; i++) {
      const n = 230000 + i * 6;
      const x = rnd(n) * 640;
      const y = rnd(n + 1) * 420;
      const r = 28 + rnd(n + 2) * 107;
      const grad = c.createRadialGradient(x, y, 0, x, y, r);

      grad.addColorStop(0, i % 4
        ? 'rgba(119,49,38,0.70)'
        : 'rgba(119,145,140,0.68)');
      grad.addColorStop(1, 'rgba(108,59,43,0)');
      c.fillStyle = grad;
      c.fillRect(x - r, y - r, r * 2, r * 2);
    }

    for (let i = 0; i < 145; i++) {
      const n = 231000 + i * 4;
      const x = rnd(n) * 640;
      const y = rnd(n + 1) * 420;
      const r = 0.7 + rnd(n + 2) * 5;

      elipse(c, x, y, r, r * 0.75, 0, 'rgba(67,43,36,0.33)');
      elipse(c, x, y - 0.5, r * 0.76, r * 0.5, 0,
        'rgba(185,173,149,0.3)');
      elipse(c, x - r * 0.3, y - r * 0.2, r * 0.4, 0.65, -0.3,
        'rgba(206,208,184,0.58)');
    }
  });

  return new THREE.MeshStandardMaterial({
    map: mapa,
    color: '#c9beb0',
    roughness: 0.27,
    bumpMap: mapa,
    bumpScale: 0.00035,
  });
}

function geloGasto(
  lote: Lote,
  id: number,
  pos: Vec,
  materiais: THREE.Material[],
  escala: number,
): void {
  const seed = 240000 + id * 90;
  const w = (0.019 + rnd(seed) * 0.018) * escala;
  const h = (0.015 + rnd(seed + 1) * 0.018) * escala;
  const d = (0.016 + rnd(seed + 2) * 0.017) * escala;
  const r = Math.min(w, h, d) * 0.26;
  const geo = arred(w, h, d, r, r * 0.7, 1);
  const p = geo.getAttribute('position');

  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i);
    const y = p.getY(i);
    const z = p.getZ(i);

    p.setXYZ(
      i,
      x + 0.0016 * Math.sin(y * 221 + z * 156 + id),
      y + 0.0014 * Math.cos(x * 195 - z * 110 + id),
      z + 0.0018 * Math.sin(x * 130 + y * 158 + id * 0.4),
    );
  }

  geo.computeVertexNormals();

  lote.por(geo, materiais[id % materiais.length], pos, [
    rnd(seed + 4) * 1.1,
    rnd(seed + 5) * VOLTA,
    rnd(seed + 6) * 0.75,
  ]);
}

function rotuloCaixa(rotulo: [string, string]): THREE.MeshStandardMaterial {
  const mapa = pinta(640, 220, (c) => {
    c.fillStyle = '#a81622';
    c.fillRect(0, 0, 640, 220);

    c.strokeStyle = '#f6e9d8';
    c.lineWidth = 8;
    c.strokeRect(13, 13, 614, 194);

    c.fillStyle = '#fff6e6';
    c.textAlign = 'center';
    c.textBaseline = 'middle';

    rotulo.forEach((x, i) => {
      let h = 92;
      c.font = `900 ${h}px Poppins`;
      const w = c.measureText(x).width;
      if (w > 560) h *= 560 / w;
      c.font = `900 ${h}px Poppins`;
      c.fillText(x, 320, 74 + i * 84);
    });

    for (let i = 0; i < 230; i++) {
      const n = 260000 + i * 4;
      const x = rnd(n) * 640;
      const y = rnd(n + 1) * 220;

      c.fillStyle = i % 2
        ? 'rgba(101,59,30,0.15)'
        : 'rgba(239,218,180,0.17)';
      c.fillRect(x, y, 0.5 + rnd(n + 2) * 3, 0.7 + rnd(n + 3) * 2);
    }

    for (let i = 0; i < 12; i++) {
      const x = 35 + rnd(262000 + i * 2) * 570;
      const h = 3 + rnd(262001 + i * 2) * 12;
      c.fillStyle = 'rgba(199,180,145,0.56)';
      c.beginPath();
      c.moveTo(x, 220);
      c.lineTo(x + 2, 220 - h);
      c.lineTo(x + 7, 220);
      c.closePathOnFill;
      c.fill();
    }
  });

  return materialImpresso(mapa, 0.77, '#cfc8bf');
}

export const caixaCarne = (
  rotulo: [string, string] = ['VENCE', 'AMANHÃ'],
): THREE.Group => {
  const g = new THREE.Group();
  const lote = new Lote();

  const iso = materialGasto(true);
  const rebaixo = mat('#9f9c8d', { r: 0.89 });
  const sujo = mat('#958a74', { r: 0.86 });

  // Casco contínuo, com fundo, parede interna e encaixe da tampa.
  const casco = perfil([
    [0, 0.424, 0.284, 0.015],
    [0.006, 0.436, 0.296, 0.017],
    [0.015, 0.44, 0.3, 0.018],
    [0.151, 0.44, 0.3, 0.018],
    [0.160, 0.44, 0.3, 0.018],
    [0.166, 0.434, 0.294, 0.015],
    [0.170, 0.426, 0.286, 0.013],
    [0.170, 0.409, 0.269, 0.011],
    [0.166, 0.405, 0.265, 0.01],
    [0.160, 0.405, 0.265, 0.01],
    [0.156, 0.396, 0.256, 0.009],
    [0.039, 0.39, 0.25, 0.012],
    [0.029, 0.382, 0.242, 0.015],
    [0.025, 0.366, 0.226, 0.017],
  ], 3);

  lote.por(casco, iso, ZERO, CIMA);

  // Frisos prensados nas laterais.
  for (const lado of [-1, 1]) {
    for (let i = 0; i < 3; i++) {
      lote.por(arred(0.151, 0.009, 0.005, 0.003, 0.001, 1),
        rebaixo,
        [lado * 0.219, 0.046 + i * 0.016, -0.004],
        [0, lado * PI / 2, 0]);
    }

    lote.por(arred(0.103, 0.024, 0.005, 0.008, 0.002, 2),
      rebaixo, [lado * 0.219, 0.124, -0.004],
      [0, lado * PI / 2, 0]);
    lote.por(arred(0.088, 0.012, 0.005, 0.005, 0.0015, 1),
      sujo, [lado * 0.221, 0.126, -0.004],
      [0, lado * PI / 2, 0]);
  }

  // Tampa apoiada no chão, inclinada atrás da caixa.
  const tampa = perfil([
    [-0.012, 0.422, 0.282, 0.014],
    [-0.007, 0.438, 0.298, 0.018],
    [0.006, 0.438, 0.298, 0.018],
    [0.012, 0.428, 0.288, 0.015],
    [0.012, 0.405, 0.265, 0.012],
    [0.020, 0.398, 0.258, 0.011],
    [0.020, 0.382, 0.242, 0.01],
    [0.013, 0.373, 0.233, 0.01],
    [0.010, 0.36, 0.22, 0.012],
  ], 3);

  const inclinacao = -0.245;
  const centroTampa: Vec = [0.003, 0.149, -0.211];

  lote.por(tampa, iso, centroTampa, [inclinacao, 0.018, -0.012]);

  // Impressões e sujeira na face interna da tampa.
  const manchas = pinta(512, 256, (c) => {
    c.fillStyle = '#bab7a7';
    c.fillRect(0, 0, 512, 256);

    for (let i = 0; i < 1350; i++) {
      const n = 270000 + i * 4;
      const r = 0.4 + rnd(n) * 2.2;
      elipse(c, rnd(n + 1) * 512, rnd(n + 2) * 256,
        r, r * 0.8, rnd(n + 3), 'rgba(82,73,49,0.11)');
    }

    for (let i = 0; i < 12; i++) {
      const n = 276000 + i * 5;
      const x = rnd(n) * 512;
      const y = 135 + rnd(n + 1) * 120;
      const r = 5 + rnd(n + 2) * 38;
      const grad = c.createRadialGradient(x, y, 0, x, y, r);
      grad.addColorStop(0, 'rgba(119,68,42,0.24)');
      grad.addColorStop(1, 'rgba(119,68,42,0)');
      c.fillStyle = grad;
      c.fillRect(x - r, y - r, 2 * r, 2 * r);
    }

    c.strokeStyle = 'rgba(94,87,65,0.21)';
    c.lineWidth = 3;
    c.strokeRect(10, 10, 492, 236);
  });

  const posManchas = new THREE.Vector3(0, 0, 0.0145)
    .applyEuler(new THREE.Euler(inclinacao, 0.018, -0.012))
    .add(new THREE.Vector3(...centroTampa));

  lote.por(new THREE.PlaneGeometry(0.343, 0.205),
    materialImpresso(manchas, 0.92, '#e0dacb'),
    [posManchas.x, posManchas.y, posManchas.z],
    [inclinacao, 0.018, -0.012]);

  // Água turva acumulada no fundo.
  const agua = pele([
    anel(0, 0.383, 0.244, 0.016, 3),
  ], false, true, 0.383, 0.244);

  lote.por(agua, aguaDoFundo(), [0, 0.043, 0], CIMA);

  const carnes = [0, 1, 2].map(texturaCarne);
  const selagem = materialSelagem();

  const posicoes: Par[] = [
    [-0.127, -0.058],
    [-0.002, -0.059],
    [0.126, -0.056],
    [-0.126, 0.056],
    [0.001, 0.057],
    [0.126, 0.057],
  ];

  // Uma abertura no canto traseiro deixa aparecer a água e o gelo.
  for (let i = 0; i < posicoes.length; i++) {
    if (i === 2) continue;

    const [x, z] = posicoes[i];

    corteEmbalado(
      lote,
      i,
      [x, 0.067 + (rnd(280000 + i) - 0.5) * 0.005, z],
      [
        -PI / 2 + (rnd(280010 + i) - 0.5) * 0.1,
        (rnd(280020 + i) - 0.5) * 0.09,
        (rnd(280030 + i) - 0.5) * 0.23,
      ],
      carnes[(i + 1) % 3],
      selagem,
      false,
    );

    corteEmbalado(
      lote,
      i + 6,
      [
        x + (rnd(280040 + i) - 0.5) * 0.008,
        0.117 + (rnd(280050 + i) - 0.5) * 0.011,
        z + (rnd(280060 + i) - 0.5) * 0.008,
      ],
      [
        -PI / 2 + (rnd(280070 + i) - 0.5) * 0.21,
        (rnd(280080 + i) - 0.5) * 0.17,
        (rnd(280090 + i) - 0.5) * 0.31,
      ],
      carnes[i % 3],
      selagem,
      true,
    );
  }

  const gelos = [
    mat('#a9b8b5', { r: 0.37, m: 0.035 }),
    mat('#9caeac', { r: 0.32, m: 0.045 }),
    mat('#bdc3b9', { r: 0.42, m: 0.025 }),
    mat('#8ea4a2', { r: 0.36, m: 0.04 }),
  ];

  for (let i = 0; i < 10; i++) {
    const coluna = i % 3;
    const linha = Math.floor(i / 3);

    geloGasto(lote, i, [
      0.087 + coluna * 0.034 + (rnd(290000 + i) - 0.5) * 0.011,
      0.057 + rnd(290020 + i) * 0.016,
      -0.104 + linha * 0.027 + (rnd(290040 + i) - 0.5) * 0.009,
    ], gelos, 1.03);
  }

  for (let i = 0; i < 5; i++) {
    geloGasto(lote, i + 10, [
      0.1 + (i % 3) * 0.031,
      0.084 + rnd(290060 + i) * 0.012,
      -0.089 + Math.floor(i / 3) * 0.036,
    ], gelos, 0.94);
  }

  const soltos: Vec[] = [
    [-0.18, 0.103, -0.102],
    [-0.062, 0.105, -0.108],
    [0.061, 0.107, -0.106],
    [-0.18, 0.095, 0.006],
    [-0.062, 0.099, 0.009],
    [0.063, 0.098, 0.006],
    [0.18, 0.091, 0.006],
    [-0.06, 0.101, 0.108],
    [0.062, 0.099, 0.107],
  ];

  soltos.forEach((pos, i) => {
    geloGasto(lote, 15 + i, pos, gelos, 0.68);
  });

  lote.por(
    new THREE.PlaneGeometry(0.36, 0.124),
    rotuloCaixa(rotulo),
    [0, 0.085, 0.154],
  );

  lote.fecha(g);
  return g;
};

// ---------------------------------------------------------------------
// Moscas
// ---------------------------------------------------------------------

export class Moscas {
  g = new THREE.Group();
  private M: THREE.Group[] = [];

  constructor(n = 4) {
    const corpo = mat('#171914', { r: 0.57, m: 0.15 });
    const asa = mat('#aab4c8', { r: 0.48, op: 0.4 });
    const asaGeo = verso(new THREE.CircleGeometry(0.006, 8));

    for (let i = 0; i < n; i++) {
      const m = new THREE.Group();
      const abdome = new THREE.SphereGeometry(0.0055, 8, 6);
      abdome.scale(0.83, 0.84, 1.18);
      m.add(malha(abdome, corpo));

      for (const lado of [-1, 1]) {
        const a = malha(asaGeo, asa,
          [lado * 0.007, 0.004, 0],
          [-1.2, 0, lado * 0.5]);
        a.castShadow = false;
        m.add(a);
      }

      this.M.push(m);
      this.g.add(m);
    }
  }

  aplica(t: number): void {
    this.M.forEach((m, i) => {
      const a = t * (2.6 + i * 0.7) + i * 2.1;

      m.position.set(
        Math.cos(a) * (0.12 + 0.05 * Math.sin(t * 5.3 + i)),
        0.1 + 0.05 * Math.sin(t * 3.1 + i * 1.7) + i * 0.016,
        Math.sin(a * 1.3) * 0.1,
      );
      m.rotation.y = -a;
    });
  }
}

// ---------------------------------------------------------------------
// Celular
// ---------------------------------------------------------------------

function costasCelular(q: Marca): THREE.MeshStandardMaterial {
  const mapa = pinta(512, 1024, (c) => {
    c.fillStyle = COR[q];
    c.fillRect(0, 0, 512, 1024);

    const veludo = c.createLinearGradient(0, 0, 512, 1024);
    veludo.addColorStop(0, 'rgba(236,229,209,0.08)');
    veludo.addColorStop(0.45, 'rgba(41,33,37,0.025)');
    veludo.addColorStop(1, 'rgba(27,24,32,0.17)');
    c.fillStyle = veludo;
    c.fillRect(0, 0, 512, 1024);

    for (let i = 0; i < 8500; i++) {
      const n = 320000 + i * 3;
      c.fillStyle = i % 2
        ? 'rgba(35,25,32,0.095)'
        : 'rgba(214,219,202,0.105)';
      c.fillRect(
        rnd(n) * 512,
        rnd(n + 1) * 1024,
        0.8 + rnd(n + 2) * 1.3,
        1.3,
      );
    }

    // Símbolos próprios das três lanchonetes.
    c.save();
    c.translate(256, 513);
    c.fillStyle = '#24282b';
    c.strokeStyle = '#24282b';
    c.lineJoin = 'round';
    c.lineCap = 'round';

    if (q === 'opus') {
      c.lineWidth = 25;
      c.beginPath();
      c.arc(0, 0, 67, -0.98, 4.47);
      c.stroke();

      c.lineWidth = 11;
      c.beginPath();
      c.arc(0, 0, 38, 0.5, 4.35);
      c.stroke();

      c.beginPath();
      c.arc(51, -50, 15, 0, VOLTA);
      c.fill();
    } else if (q === 'astra') {
      c.beginPath();
      for (let i = 0; i < 8; i++) {
        const a = i * PI / 4 - PI / 2;
        const r = i % 2 ? 30 : i % 4 ? 75 : 90;
        const x = Math.cos(a) * r;
        const y = Math.sin(a) * r;
        if (i === 0) c.moveTo(x, y);
        else c.lineTo(x, y);
      }
      c.closePath();
      c.fill();

      c.fillStyle = COR[q];
      c.beginPath();
      c.arc(0, 0, 17, 0, VOLTA);
      c.fill();

      c.fillStyle = '#24282b';
      c.beginPath();
      c.arc(64, -60, 9, 0, VOLTA);
      c.fill();
    } else {
      c.lineWidth = 24;
      c.beginPath();
      c.moveTo(-58, 63);
      c.lineTo(-58, -59);
      c.lineTo(55, 59);
      c.lineTo(55, -63);
      c.stroke();

      c.lineWidth = 10;
      c.beginPath();
      c.moveTo(-81, 36);
      c.lineTo(-81, -38);
      c.moveTo(78, -36);
      c.lineTo(78, 38);
      c.stroke();
    }

    c.fillStyle = '#24282b';
    c.font = '900 46px Poppins';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText(NOME[q], 0, 136, 224);
    c.restore();

    c.fillStyle = 'rgba(31,35,36,0.3)';
    for (let i = 0; i < 5; i++) {
      c.fillRect(229 + i * 13, 933, 6, 6);
    }

    for (let i = 0; i < 27; i++) {
      const n = 350000 + i * 4;
      const x = i % 2 ? 8 + rnd(n) * 26 : 477 + rnd(n) * 28;
      const y = 36 + rnd(n + 1) * 937;

      c.strokeStyle = 'rgba(224,211,186,0.16)';
      c.lineWidth = 1.1;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + (rnd(n + 2) - 0.5) * 6, y + 3 + rnd(n + 3) * 15);
      c.stroke();
    }
  });

  mapa.anisotropy = 4;

  return new THREE.MeshStandardMaterial({
    map: mapa,
    color: '#dedbd2',
    roughness: 0.81,
    metalness: 0,
    bumpMap: mapa,
    bumpScale: 0.00009,
  });
}

function telaCelular(q: Marca): THREE.MeshBasicMaterial {
  const mapa = pinta(200, 400, (c) => {
    c.fillStyle = '#0a1220';
    c.fillRect(0, 0, 200, 400);
    c.fillStyle = COR[q];
    c.fillRect(0, 0, 200, 52);

    for (let i = 0; i < 5; i++) {
      c.fillStyle = i % 2 ? '#26324a' : COR[q];
      c.globalAlpha = 0.85;
      c.fillRect(i % 2 ? 16 : 66, 78 + i * 58, 118, 42);
    }
  });

  return new THREE.MeshBasicMaterial({
    map: mapa,
    color: new THREE.Color(1.5, 1.5, 1.5),
  });
}

function circulo3D(raio: number, z: number, n: number): Vec[] {
  const a: Vec[] = [];

  for (let i = 0; i < n; i++) {
    const angulo = VOLTA * i / n;
    a.push([Math.cos(angulo) * raio, Math.sin(angulo) * raio, z]);
  }
  return a;
}

function vidroCamera(): THREE.MeshStandardMaterial {
  const mapa = pinta(128, 128, (c) => {
    const grad = c.createRadialGradient(54, 49, 3, 64, 64, 64);
    grad.addColorStop(0, '#101b23');
    grad.addColorStop(0.34, '#142234');
    grad.addColorStop(0.54, '#293644');
    grad.addColorStop(0.71, '#111820');
    grad.addColorStop(0.92, '#273539');
    grad.addColorStop(1, '#0c1118');

    c.fillStyle = grad;
    c.fillRect(0, 0, 128, 128);

    c.strokeStyle = '#52636a';
    c.lineWidth = 3;
    c.beginPath();
    c.arc(64, 64, 48, 0.3, 4.2);
    c.stroke();

    c.strokeStyle = '#344c5b';
    c.lineWidth = 2;
    c.beginPath();
    c.arc(64, 64, 30, 0, VOLTA);
    c.stroke();

    elipse(c, 65, 65, 19, 19, 0, '#0b121a');
    elipse(c, 43, 40, 17, 7, -0.6, '#82979e');
    elipse(c, 78, 81, 8, 4, -0.6, '#415972');
    elipse(c, 51, 36, 4, 3, -0.2, '#afb9b7');
  });

  return new THREE.MeshStandardMaterial({
    map: mapa,
    roughness: 0.34,
    metalness: 0.11,
    color: '#d1d4d1',
  });
}

function moduloCamera(lote: Lote, q: Marca): void {
  const preto = mat('#202329', { r: 0.55, m: 0.22 });
  const aro = mat('#69717a', { r: 0.49, m: 0.47 });
  const interno = mat('#303942', { r: 0.5, m: 0.32 });
  const vidro = vidroCamera();
  const flash = mat('#c7be98', { r: 0.52, m: 0.08 });
  const micros = mat('#10141a', { r: 0.75 });
  const moldura = mat(COR[q], { r: 0.69, m: 0.035 });

  // A face local +Z do módulo aponta para as costas.
  const costas: Vec = [0, PI, 0];

  lote.por(arred(0.032, 0.043, 0.0038, 0.0085, 0.0014, 3),
    moldura, [0.019, 0.098, 0.0021], costas);

  lote.por(arred(0.029, 0.040, 0.0032, 0.0072, 0.0012, 3),
    preto, [0.019, 0.098, 0.0012], costas);

  for (let i = 0; i < 2; i++) {
    const x = 0.023;
    const y = 0.107 - i * 0.018;

    const borda = pele([
      circulo3D(0.008, 0, 16),
      circulo3D(0.0083, 0.0006, 16),
      circulo3D(0.0078, 0.0012, 16),
      circulo3D(0.0068, 0.0012, 16),
      circulo3D(0.0064, 0.00085, 16),
    ], false, false);

    lote.por(borda, aro, [x, y, -0.0002], costas);

    const lente = pele([
      circulo3D(0.0064, 0.00085, 16),
    ], false, true, 0.0128, 0.0128);

    lote.por(lente, vidro, [x, y, -0.0002], costas);
  }

  const bordaFlash = pele([
    circulo3D(0.0038, 0, 12),
    circulo3D(0.0038, 0.0008, 12),
    circulo3D(0.0031, 0.0008, 12),
  ], false, false);

  lote.por(bordaFlash, interno, [0.0112, 0.106, -0.00035], costas);

  lote.por(pele([
    circulo3D(0.0031, 0.0008, 12),
  ], false, true), flash, [0.0112, 0.106, -0.00035], costas);

  lote.por(cil(0.0015, 0.0015, 0.0012, 8),
    micros, [0.0113, 0.094, -0.0006], [PI / 2, 0, 0]);
}

export const celular = (q: Marca): THREE.Group => {
  const g = new THREE.Group();
  g.scale.setScalar(1.2);

  const lote = new Lote();
  const y = 0.045;
  const w = 0.0796;
  const h = 0.1596;
  const passos = 4;

  const capa = mat(COR[q], { r: 0.78, m: 0.02 });
  const aro = mat('#424952', { r: 0.49, m: 0.44 });
  const moldura = mat('#15191f', { r: 0.52, m: 0.19 });
  const preto = mat('#0b1016', { r: 0.73 });
  const botoes = mat('#858989', { r: 0.53, m: 0.42 });

  // Capa contínua com os dois chanfros e a aba frontal.
  const lateral = perfil([
    [0.00175, 0.0748, 0.1548, 0.0096],
    [0.00225, 0.0776, 0.1576, 0.0108],
    [0.00355, w, h, 0.0118],
    [0.00755, w, h, 0.0118],
    [0.00915, 0.0782, 0.1582, 0.0111],
    [0.00965, 0.0766, 0.1566, 0.0103],
  ], passos, false, false);

  lote.por(lateral, capa, [0, y, 0]);

  // A estampa ocupa a própria face traseira da capa.
  const traseira = pele([
    anel(0.00175, 0.0748, 0.1548, 0.0096, passos),
  ], true, false, 0.0748, 0.1548);

  const uv = traseira.getAttribute('uv');
  for (let i = 0; i < uv.count; i++) {
    uv.setX(i, 1 - uv.getX(i));
  }

  lote.por(traseira, costasCelular(q), [0, y, 0]);

  const filete = perfil([
    [0.00965, 0.0766, 0.1566, 0.0103],
    [0.01005, 0.0757, 0.1557, 0.0099],
    [0.01025, 0.0749, 0.1549, 0.0095],
  ], passos, false, false);

  lote.por(filete, aro, [0, y, 0]);

  const bezel = perfil([
    [0.01025, 0.0749, 0.1549, 0.0095],
    [0.0107, 0.0737, 0.1537, 0.0089],
    [0.0108, 0.070, 0.148, 0.0073],
  ], passos, false, false);

  lote.por(bezel, moldura, [0, y, 0]);

  const tela = pele([
    anel(0.0108, 0.07, 0.148, 0.0073, passos),
  ], false, true, 0.07, 0.148);

  lote.por(tela, telaCelular(q), [0, y, 0]);

  // Botões encaixados nas laterais.
  for (let i = 0; i < 3; i++) {
    const lado = i === 2 ? 1 : -1;
    const altura = i === 2 ? 0.023 : 0.0125;
    const cy = i === 2 ? 0.066 : 0.086 - i * 0.016;

    lote.por(arred(0.0038, altura + 0.002, 0.0019,
      0.0017, 0.00055, 1),
    moldura, [lado * 0.0395, cy, 0.0057],
    [0, lado * PI / 2, 0]);

    lote.por(arred(0.0028, altura, 0.0016,
      0.0013, 0.00045, 1),
    botoes, [lado * 0.0401, cy, 0.0057],
    [0, lado * PI / 2, 0]);
  }

  // Conector e furos do alto-falante na borda inferior.
  lote.por(arred(0.012, 0.0036, 0.0016, 0.0017, 0.0005, 1),
    preto, [0, y - h / 2, 0.00565], [PI / 2, 0, 0]);

  lote.por(arred(0.0078, 0.0014, 0.0011, 0.00065, 0.0003, 1),
    aro, [0, y - h / 2 - 0.00045, 0.00565], [PI / 2, 0, 0]);

  for (const lado of [-1, 1]) {
    for (let i = 0; i < 4; i++) {
      lote.por(cil(0.00085, 0.00085, 0.001, 6),
        preto, [lado * (0.013 + 0.00345 * i),
          y - h / 2 - 0.00015, 0.00565]);
    }
  }

  moduloCamera(lote, q);
  lote.fecha(g);

  return g;
};
