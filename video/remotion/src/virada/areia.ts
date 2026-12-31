// areia.ts
import * as THREE from 'three';
import {
  mat, malha, esf, cil, toro, caps, caixa, recorte, estrela,
  tuboCurvo, grupo, noLugar, funde, grao, rnd, suave, lerp, clamp, v3,
} from './massa';
import type { Vec } from './massa';

const PI = Math.PI;
const TAU = PI * 2;
const { sin, cos, abs, pow, sqrt } = Math;

type Material = THREE.Material;
type Ponto = [number, number];

const onda = (x: number, z: number) =>
  0.44 * sin(x * 2.13 + z * 0.91 + 0.7) * cos(z * 2.07 - x * 0.4) +
  0.29 * sin(x * 3.37 - z * 1.64 + 2.8) +
  0.18 * cos(z * 4.16 + x * 1.18) +
  0.09 * sin(x * 6.02 + z * 3.11);

/**
 * Perfil da praia em coordenadas do mundo.
 * O retângulo central, com uma pequena margem, é rigorosamente plano.
 */
export const alturaAreia = (x: number, z: number): number => {
  const d = Math.max(0, (-z - 3.4) / 2.6);
  const fundo = d <= 1
    ? -0.45 * d * d * (2 - d)
    : -0.45 - (d - 1) * 0.45;

  const foraX = suave((abs(x) - 3.06) / 1.42);
  const foraZ = Math.max(
    suave((-z - 1.66) / 1.25),
    suave((z - 2.26) / 1.54),
  );

  const margem = 1 - (1 - foraX) * (1 - foraZ);
  const seco = 1 - suave((-z - 2.65) / 0.75);

  return fundo + 0.049 * margem * seco * (0.5 + 0.5 * onda(x, z));
};

function tela(n: number) {
  const c = document.createElement('canvas');
  c.width = c.height = n;
  return c;
}

function textura(c: HTMLCanvasElement) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  return t;
}

function semSombra<T extends THREE.Object3D>(o: T): T {
  o.traverse(x => {
    x.castShadow = false;
  });
  return o;
}

function haste(
  a: Vec,
  b: Vec,
  r: number,
  m: Material,
  rFim = r,
  lados = 10,
) {
  const p = v3(a);
  const q = v3(b);
  const d = q.clone().sub(p);
  const h = d.length();
  const centro = p.add(q).multiplyScalar(0.5);
  const o = cil(rFim, r, Math.max(0.0001, h), m, [0, 0, 0], [0, 0, 0], lados);
  o.position.copy(centro);
  o.quaternion.setFromUnitVectors(
    new THREE.Vector3(0, 1, 0),
    d.normalize(),
  );
  return o;
}

function cordao(
  pts: Vec[],
  r: number,
  m: Material,
  n = 16,
  lados = 6,
) {
  const curva = new THREE.CatmullRomCurve3(pts.map(v3));
  return malha(new THREE.TubeGeometry(curva, n, r, lados, false), m);
}

function geometria(
  pos: number[],
  uv: number[],
  ind: number[],
  cores?: number[],
) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  if (cores) {
    g.setAttribute('color', new THREE.Float32BufferAttribute(cores, 3));
  }
  g.setIndex(ind);
  g.computeVertexNormals();
  return g;
}

/**
 * Superfície fechada lateralmente, construída por anéis.
 * O primeiro parâmetro percorre o comprimento da peça.
 */
function aneis(
  m: Material,
  n: number,
  lados: number,
  ponto: (u: number, a: number, i: number, j: number) => Vec,
) {
  const pos: number[] = [];
  const uv: number[] = [];
  const ind: number[] = [];

  for (let i = 0; i <= n; i++) {
    for (let j = 0; j < lados; j++) {
      const u = i / n;
      const a = TAU * j / lados;
      pos.push(...ponto(u, a, i, j));
      uv.push(j / lados, u * 2);

      if (i < n) {
        const q = i * lados + j;
        const t = i * lados + (j + 1) % lados;
        ind.push(q, q + lados, t, t, q + lados, t + lados);
      }
    }
  }

  return malha(geometria(pos, uv, ind), m);
}

// ---------------------------------------------------------------------------
// AREIA
// Uma única pintura contínua. A maior parte dos texels fica perto da roda.
// ---------------------------------------------------------------------------

const px = (x: number) =>
  x < -6 ? (x + 14) * 10 :
  x > 6 ? 944 + (x - 6) * 10 :
  512 + x * 72;

const pz = (z: number) =>
  z < -4 ? (z + 9) * 16 :
  z > 6 ? 940 + (z - 6) * 28 :
  80 + (z + 4) * 86;

function ovalPintado(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  cor: string,
  ang = 0,
) {
  c.save();
  c.translate(x, y);
  c.rotate(ang);
  c.beginPath();
  c.ellipse(0, 0, w, h, 0, 0, TAU);
  c.fillStyle = cor;
  c.fill();
  c.restore();
}

function sombraPintada(
  c: CanvasRenderingContext2D,
  x: number,
  z: number,
  w: number,
  h: number,
  intensidade: number,
  ang = 0,
) {
  c.save();
  c.translate(px(x), pz(z));
  c.rotate(ang);
  c.scale(w * 72, h * 86);

  const a = c.createRadialGradient(0, 0, 0.05, 0, 0, 1);
  a.addColorStop(0, `rgba(101,57,31,${intensidade})`);
  a.addColorStop(0.58, `rgba(122,75,40,${intensidade * 0.5})`);
  a.addColorStop(1, 'rgba(132,79,42,0)');

  c.fillStyle = a;
  c.fillRect(-1, -1, 2, 2);
  c.restore();
}

function pegada(
  c: CanvasRenderingContext2D,
  x: number,
  z: number,
  ang: number,
  lado: number,
  s: number,
  k: number,
) {
  c.save();
  c.translate(px(x), pz(z));
  c.rotate(ang);
  c.scale(s * lado, s * 1.13);

  const marca = (
    a: number, b: number, w: number, h: number, r = 0,
  ) => {
    ovalPintado(c, a + 0.9, b + 1.1, w * 1.09, h * 1.07,
      `rgba(255,236,181,${0.37 * k})`, r);
    ovalPintado(c, a, b, w, h,
      `rgba(140,87,46,${0.28 * k})`, r);
    ovalPintado(c, a - 0.3, b - 0.55, w * 0.76, h * 0.78,
      `rgba(111,65,33,${0.14 * k})`, r);
  };

  marca(0.2, 5.3, 3.25, 3.75, -0.07);
  marca(1.53, 0.25, 1.7, 4.0, 0.05);
  marca(0, -3.2, 4.05, 3.5, -0.12);
  marca(-2.8, -7.4, 1.45, 1.7, 0.05);

  for (let i = 0; i < 4; i++) {
    const r = 1.07 - i * 0.13;
    marca(-0.25 + i * 1.56, -7.65 + i * 0.59, r, r * 1.18);
  }
  c.restore();
}

function pinturaAreia() {
  const a = tela(1024);
  const c = a.getContext('2d')!;

  const base = c.createLinearGradient(0, 0, 0, 1024);
  base.addColorStop(0, '#907c60');
  base.addColorStop(0.068, '#ab9272');
  base.addColorStop(0.105, '#c7a57b');
  base.addColorStop(0.16, '#dbb98a');
  base.addColorStop(0.33, '#e4c596');
  base.addColorStop(0.68, '#e9cb9b');
  base.addColorStop(1, '#ddbc8e');
  c.fillStyle = base;
  c.fillRect(0, 0, 1024, 1024);

  // Manchas largas, sem ladrilho.
  for (let i = 0; i < 105; i++) {
    const s = 187 + i * 9.43;
    const x = rnd(s) * 1024;
    const y = rnd(s + 1) * 1024;
    const r = 22 + rnd(s + 2) * 138;

    c.save();
    c.translate(x, y);
    c.rotate((rnd(s + 3) - 0.5) * 0.75);
    c.scale(1, 0.3 + rnd(s + 4) * 0.55);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, r);
    g.addColorStop(0, i % 3
      ? 'rgba(174,111,57,0.062)'
      : 'rgba(255,239,191,0.16)');
    g.addColorStop(1, 'rgba(255,221,173,0)');
    c.fillStyle = g;
    c.fillRect(-r, -r, r * 2, r * 2);
    c.restore();
  }

  sombraPintada(c, 4.4, -1.45, 1.56, 0.95, 0.41, -0.54);
  sombraPintada(c, -4.23, -0.93, 0.59, 0.49, 0.28, -0.42);
  sombraPintada(c, -3.32, -0.73, 0.55, 0.47, 0.27, -0.69);
  sombraPintada(c, -3.73, 0.1, 0.46, 0.31, 0.23, -0.12);
  sombraPintada(c, -4.94, -0.37, 0.31, 0.17, 0.25);
  sombraPintada(c, -3.87, -1.77, 0.32, 0.24, 0.23);
  sombraPintada(c, -5.2, -2.4, 0.55, 0.36, 0.3);
  sombraPintada(c, 5.6, -2, 0.55, 0.37, 0.29);

  // Rastros entrando e saindo do mar, com passo e apoio irregulares.
  const trilha = (
    x0: number, z0: number, x1: number, z1: number,
    n: number, seed: number, intensidade: number,
  ) => {
    const dx = x1 - x0;
    const dz = z1 - z0;
    const dist = Math.hypot(dx, dz);
    const ang = Math.atan2(dx * 72, -dz * 86);

    for (let i = 0; i < n; i++) {
      const u = (i + 0.18 * rnd(seed + i * 2)) / n;
      const lado = i % 2 ? 1 : -1;
      const desvio = lado * (0.08 + rnd(seed + i * 5) * 0.038)
        + 0.058 * sin(u * 6.1 + seed);

      const x = lerp(x0, x1, u) - dz / dist * desvio;
      const z = lerp(z0, z1, u) + dx / dist * desvio;

      pegada(
        c, x, z,
        ang + lado * 0.105 + (rnd(seed + i * 7) - 0.5) * 0.17,
        lado, 0.71 + rnd(i + seed + 4) * 0.21,
        intensidade * (0.6 + rnd(seed + i * 3) * 0.4),
      );
    }
  };

  trilha(-2.84, 4.65, -2.08, -3.84, 22, 34, 0.84);
  trilha(2.18, -3.8, 3.22, 0.32, 12, 71, 0.91);
  trilha(4.42, 2.9, 1.97, 1.03, 9, 98, 0.67);
  trilha(-3.19, 0.58, -1.17, 1.72, 6, 161, 0.57);
  trilha(0.16, 4.88, 0.74, 2.24, 7, 245, 0.58);
  trilha(0.95, -1.48, 1.32, -3.75, 7, 329, 0.74);

  // Pequenos arrastos e ondulações deixados na areia.
  for (let i = 0; i < 115; i++) {
    const s = i * 8.2 + 129.7;
    const x = rnd(s) * 1024;
    const y = 90 + rnd(s + 1) * 916;
    const w = 3 + rnd(s + 2) * 18;

    c.save();
    c.translate(x, y);
    c.rotate((rnd(s + 3) - 0.5) * 1.72);
    c.lineCap = 'round';
    c.lineWidth = 0.5 + rnd(s + 4) * 0.7;
    c.strokeStyle = 'rgba(134,81,43,0.12)';
    c.beginPath();
    c.moveTo(-w, 0);
    c.quadraticCurveTo(0, -1.3 - rnd(s + 5) * 3, w, 0);
    c.stroke();
    c.restore();
  }

  const img = c.getImageData(0, 0, 1024, 1024);
  const data = img.data;

  for (let i = 0; i < 1024 * 1024; i++) {
    const k = i * 4;
    const d = (rnd(i * 1.017 + 74.2) - 0.5) * 19;
    data[k] += d;
    data[k + 1] += d * 0.91;
    data[k + 2] += d * 0.81;
  }
  c.putImageData(img, 0, 0);

  const pigmentos = [
    'rgba(124,75,37,0.32)',
    'rgba(164,93,44,0.25)',
    'rgba(255,239,202,0.66)',
    'rgba(251,217,159,0.63)',
  ];

  for (let i = 0; i < 13200; i++) {
    const s = 624 + i * 6.2;
    const r = 0.25 + pow(rnd(s + 2), 3) * 1.12;
    ovalPintado(
      c, rnd(s) * 1024, rnd(s + 1) * 1024,
      r, r * (0.4 + rnd(s + 3) * 0.56),
      pigmentos[i % pigmentos.length], rnd(s + 4) * PI,
    );
  }

  return textura(a);
}

function mapaDeLampadas() {
  const a = tela(256);
  const c = a.getContext('2d')!;
  c.fillStyle = '#000000';
  c.fillRect(0, 0, 256, 256);
  c.globalCompositeOperation = 'lighter';

  const mancha = (x: number, z: number, w: number, h: number, k: number) => {
    c.save();
    c.translate(px(x) / 4, pz(z) / 4);
    c.scale(w * 18, h * 21.5);

    const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
    g.addColorStop(0, `rgba(255,232,192,${k})`);
    g.addColorStop(0.5, `rgba(255,211,157,${k * 0.52})`);
    g.addColorStop(1, 'rgba(255,181,112,0)');
    c.fillStyle = g;
    c.fillRect(-1, -1, 2, 2);
    c.restore();
  };

  for (let i = 0; i < 7; i++) {
    mancha(-4.2 + i * 1.4, 1.28, 1.83, 2.08, 0.38);
  }
  for (let i = 0; i < 6; i++) {
    mancha(-2.8 + i * 1.12, -2.28, 1.45, 1.85, 0.34);
  }
  mancha(0, -0.1, 3.85, 2.75, 0.3);
  mancha(3.86, -0.84, 1.98, 1.65, 0.48);

  return textura(a);
}

function fazerChao() {
  const pos: number[] = [];
  const uv: number[] = [];
  const cores: number[] = [];
  const ind: number[] = [];

  const nx = 224;
  const nz = 144;

  for (let j = 0; j <= nz; j++) {
    const z = -9 + 18 * j / nz;

    for (let i = 0; i <= nx; i++) {
      const x = -14 + 28 * i / nx;
      const y = alturaAreia(x, z);

      pos.push(x, y, z);
      uv.push(px(x) / 1024, 1 - pz(z) / 1024);

      const umido = suave((-z - 2.78 + 0.08 * sin(x * 2.7)) / 1.1);
      const v = 0.978 + 0.018 * onda(x * 0.62, z * 0.82)
        + 0.008 * sin(8.12 * x + 3.6 * z);

      cores.push(
        v * (1 - 0.16 * umido),
        v * (1 - 0.12 * umido),
        v * (1 - 0.065 * umido),
      );

      if (i < nx && j < nz) {
        const q = j * (nx + 1) + i;
        const b = q + nx + 1;
        ind.push(q, b, q + 1, q + 1, b, b + 1);
      }
    }
  }

  const m = mat('#ffffff', {
    mapa: pinturaAreia(),
    rug: 0.94,
    relevo: 0.42,
  });

  m.vertexColors = true;
  m.emissive.set('#ffb45f');
  m.emissiveMap = mapaDeLampadas();
  m.emissiveIntensity = 0;

  const gr = grao().clone();
  gr.repeat.set(8.3, 7.65);
  gr.needsUpdate = true;
  m.bumpMap = gr;

  const chao = malha(geometria(pos, uv, ind, cores), m);
  chao.castShadow = false;
  chao.receiveShadow = true;
  chao.name = 'Praia • areia e fundo raso';

  return { chao, m };
}

// ---------------------------------------------------------------------------
// PALETA
// ---------------------------------------------------------------------------

function paleta() {
  return {
    creme: mat('#fff0ce', { rug: 0.69 }),
    branco: mat('#fff8e7', { rug: 0.58 }),
    ouro: mat('#eeb343', { rug: 0.44, metal: 0.28, verniz: 0.18 }),
    ouroClaro: mat('#ffcf66', { rug: 0.47, metal: 0.17 }),
    ouroFundo: mat('#a76022', { rug: 0.71 }),
    corda: mat('#b87a42', { rug: 0.88, relevo: 1.23 }),
    barbante: mat('#d7b57c', { rug: 0.88 }),
    fio: mat('#44352b', { rug: 0.8 }),
    bambu: mat('#cd9145', { rug: 0.67, verniz: 0.13 }),
    bambuClaro: mat('#e4b56b', { rug: 0.69 }),
    bambuNo: mat('#98602f', { rug: 0.77 }),
    madeira: mat('#a85e36', { rug: 0.74 }),
    madeiraMel: mat('#ca7d42', { rug: 0.63, verniz: 0.12 }),
    madeiraClara: mat('#dc9a59', { rug: 0.62 }),
    madeiraEscura: mat('#75412b', { rug: 0.8 }),
    tronco: mat('#99613e', { rug: 0.86, relevo: 1.35 }),
    troncoLuz: mat('#b47b4d', { rug: 0.83 }),
    troncoNo: mat('#76482e', { rug: 0.87 }),
    folha: mat('#28704c', { rug: 0.69, verniz: 0.12 }),
    folhaLuz: mat('#418953', { rug: 0.68, verniz: 0.14 }),
    folhaEscura: mat('#1b5941', { rug: 0.76 }),
    nervura: mat('#79a651', { rug: 0.74 }),
    coco: mat('#81983d', { rug: 0.72, verniz: 0.13 }),
    cocoLuz: mat('#a5b94b', { rug: 0.7, verniz: 0.12 }),
    cocoSeco: mat('#946038', { rug: 0.88 }),
    palha: mat('#d8a34d', { rug: 0.9, relevo: 1.32 }),
    palhaLuz: mat('#ebbb65', { rug: 0.86 }),
    palhaMedia: mat('#bf8238', { rug: 0.91 }),
    palhaEscura: mat('#99602e', { rug: 0.91 }),
    coral: mat('#dd6048', { rug: 0.72, pano: 0.22 }),
    coralEscuro: mat('#af4538', { rug: 0.74 }),
    petroleo: mat('#246b70', { rug: 0.71, pano: 0.2 }),
    turquesa: mat('#3ba49d', { rug: 0.68, pano: 0.22 }),
    panoClaro: mat('#f8e9cd', { rug: 0.87, pano: 0.4 }),
    toalha: mat('#efb55c', { rug: 0.9, pano: 0.52, relevo: 1.32 }),
    aluminio: mat('#c4c5b8', { rug: 0.47, metal: 0.37 }),
    borracha: mat('#51463a', { rug: 0.78 }),
    vidro: mat('#266655', { rug: 0.33, verniz: 0.36 }),
    terracota: mat('#ba6541', { rug: 0.77 }),
    concha: mat('#f9dfb7', { rug: 0.73, verniz: 0.12 }),
    conchaRosa: mat('#e7a47d', { rug: 0.73 }),
  };
}

type Paleta = ReturnType<typeof paleta>;

// ---------------------------------------------------------------------------
// COQUEIROS
// ---------------------------------------------------------------------------

type Copa = {
  g: THREE.Group;
  fase: number;
  angulo: number;
  forca: number;
};

function folhaDeCoqueiro(
  comprimento: number,
  largura: number,
  subida: number,
  ponta: number,
  seed: number,
  m: Material,
  p: Paleta,
) {
  const g = grupo();
  const curvaLateral = (rnd(seed + 1) - 0.5) * 0.39;
  const torcao = (rnd(seed + 2) - 0.5) * 0.6;

  const centro = (u: number): Vec => [
    comprimento * u,
    subida * 4 * u * (1 - u) + ponta * u,
    curvaLateral * u * u,
  ];

  const n = 34;
  const lados = 12;
  const folha = aneis(m, n, lados, (u, a, i) => {
    const [x, y, z] = centro(u);
    const lateral = cos(a);
    const lado = lateral >= 0 ? 1 : -1;
    const f = pow(Math.max(0, sin(PI * u)), 0.67);
    const corte = i > 5 && i < n - 2 &&
      (i + (lado > 0 ? 0 : 2)) % 5 === 0;

    const recuo = corte
      ? (0.22 + rnd(seed + i * 1.41 + lado) * 0.23) * pow(abs(lateral), 3)
      : 0;

    const w = (0.003 + largura * f * (1.16 - u * 0.33))
      * (1 - recuo);

    const dobra = w * 0.32 * lateral * lateral;
    const esp = (0.004 + 0.039 * f) * sin(a);
    const rz = w * lateral;
    const ry = esp - dobra + 0.009 * f * sin(u * 32 + lado);
    const t = torcao * u;

    return [
      x + abs(lateral) * f * 0.076,
      y + ry * cos(t) - rz * sin(t),
      z + rz * cos(t) + ry * sin(t),
    ];
  });

  g.add(folha);

  const eixo: Vec[] = [];
  for (let i = 0; i <= 8; i++) {
    const u = i / 8;
    const q = centro(u);
    q[1] += 0.011 + 0.036 * sin(PI * u);
    eixo.push(q);
  }

  g.add(semSombra(tuboCurvo(
    eixo, [0.034, 0.029, 0.021, 0.014, 0.005],
    p.nervura, 20, 7,
  )));

  return g;
}

function coqueiro(
  fixos: THREE.Group,
  copas: Copa[],
  p: Paleta,
  x: number,
  z: number,
  altura: number,
  inclinacao: number,
  seed: number,
  tamanho: number,
) {
  const base = alturaAreia(x, z);
  const curvaZ = (rnd(seed + 2) - 0.4) * 0.57;
  const curvaX = inclinacao * 0.25;

  const eixo = (u: number): Vec => [
    x + inclinacao * (u * 0.32 + u * u * 0.68) +
      curvaX * sin(u * PI),
    base - 0.065 + altura * u,
    z + curvaZ * u * u - 0.12 * sin(PI * u),
  ];

  const raio = (u: number) =>
    tamanho * (0.169 - u * 0.073 + 0.066 * Math.exp(-u * 14));

  const n = 18;
  const tronco = aneis(p.tronco, n * 4, 15, (u, a, i) => {
    const [cx, cy, cz] = eixo(u);
    const franja = [1.019, 1.045, 1, 0.963][i % 4];
    const r = raio(u) * franja * (1 + 0.026 * sin(a * 3 + u * 8 + seed));
    return [cx + r * cos(a), cy, cz + r * sin(a)];
  });
  fixos.add(tronco);

  for (let i = 0; i < n; i++) {
    const u = (i + 0.17) / n;
    const q = eixo(u);
    const r = raio(u);

    const anel = toro(
      r * 1.005, 0.013 * tamanho,
      i % 4 === 1 ? p.troncoLuz : p.troncoNo,
      q,
      [PI / 2 + 0.037 * sin(i * 2.3), 0.015, 0.047 * cos(i * 1.7)],
    );
    anel.scale.z = 0.71;
    fixos.add(anel);

    if (i % 2 === 0) {
      const a = rnd(seed + i * 3) * TAU;
      const b = a + 0.64 + rnd(i + seed + 1) * 0.49;
      const pontos: Vec[] = [];

      for (let j = 0; j <= 4; j++) {
        const v = j / 4;
        const ang = lerp(a, b, v);
        const t = u + (0.011 + 0.004 * sin(PI * v));
        const centro = eixo(t);
        const R = raio(t) * 1.023;
        pontos.push([
          centro[0] + R * cos(ang),
          centro[1],
          centro[2] + R * sin(ang),
        ]);
      }
      fixos.add(semSombra(cordao(pontos, 0.007, p.troncoLuz, 6, 5)));
    }
  }

  for (let j = 0; j < 5; j++) {
    const a = j * TAU / 5 + seed;
    const b = eixo(0.045);
    const dx = cos(a);
    const dz = sin(a);
    const l = 0.28 + rnd(seed + j) * 0.18;
    const tx = x + l * dx;
    const tz = z + l * dz;

    fixos.add(tuboCurvo([
      b,
      [x + 0.18 * dx, base + 0.083, z + 0.18 * dz],
      [tx, alturaAreia(tx, tz) - 0.012, tz],
    ], [0.081, 0.064, 0.025], p.tronco, 8, 7));
  }

  const topo = eixo(1);
  fixos.add(
    esf(0.195, p.folhaEscura, topo, [1.03, 0.91, 1.03], [0, 0, 0], 15),
  );

  const ramos = [grupo(), grupo()];

  for (let i = 0; i < 11; i++) {
    const s = seed * 17 + i * 7.13;
    const alto = i >= 7;
    const ang = i * 2.39996 + seed * 0.19;
    const L = tamanho * (alto ? 1.04 + rnd(s) * 0.37 : 1.42 + rnd(s) * 0.52);
    const w = tamanho * (0.235 + rnd(s + 1) * 0.095);
    const subida = tamanho * (alto ? 0.32 : 0.26) + rnd(s + 2) * 0.15;
    const ponta = tamanho * (alto
      ? 0.26 + rnd(s + 3) * 0.36
      : -0.64 + rnd(s + 3) * 0.39);

    const material = alto ? p.folhaLuz : i % 3 === 0 ? p.folhaEscura : p.folha;
    const folha = folhaDeCoqueiro(L, w, subida, ponta, s, material, p);

    noLugar(folha, [
      0.035 * cos(ang),
      alto ? 0.055 : -0.025,
      -0.035 * sin(ang),
    ], [0, ang, 0]);

    ramos[alto ? 1 : 0].add(folha);
  }

  for (let i = 0; i < 2; i++) {
    const g = funde(ramos[i]);
    g.position.set(...topo);
    g.name = i ? 'Coqueiro • folhas novas' : 'Coqueiro • folhas pendentes';
    copas.push({
      g,
      fase: seed * 1.31 + i * 0.79,
      angulo: seed * 0.61,
      forca: i ? 0.83 : 1,
    });
  }

  for (let i = 0; i < 6; i++) {
    const a = i * 2.39 + seed;
    const r = 0.149 + rnd(seed + i * 7) * 0.065;
    const q: Vec = [
      topo[0] + cos(a) * r,
      topo[1] - 0.107 - rnd(seed + i * 4) * 0.126,
      topo[2] + sin(a) * r,
    ];

    const m = i === 1 ? p.cocoSeco : i % 2 ? p.coco : p.cocoLuz;
    fixos.add(
      esf(0.119 * tamanho, m, q,
        [0.92, 1.18, 0.94], [0.21 * sin(a), a, 0.23 * cos(a)], 13),
      haste(
        [topo[0], topo[1] + 0.03, topo[2]],
        [q[0], q[1] + 0.069, q[2]], 0.028, p.nervura, 0.019, 7,
      ),
    );
  }
}

// ---------------------------------------------------------------------------
// FAIXA DE LETRAS RECORTADAS
// Letras geométricas com espessura, borda arredondada e fundo de massinha.
// ---------------------------------------------------------------------------

function letraRecortada(letra: string) {
  const f = new THREE.Shape();
  let largura = 0.78;

  function contorno(pts: Ponto[]) {
    f.moveTo(...pts[0]);
    for (let i = 1; i < pts.length; i++) f.lineTo(...pts[i]);
    f.closePath();
  }

  switch (letra) {
    case 'F':
      largura = 0.72;
      contorno([
        [0, 0], [0.24, 0], [0.24, 0.375], [0.63, 0.375],
        [0.63, 0.59], [0.24, 0.59], [0.24, 0.78],
        [0.72, 0.78], [0.72, 1], [0, 1],
      ]);
      break;
    case 'E':
      largura = 0.74;
      contorno([
        [0, 0], [0.74, 0], [0.74, 0.218], [0.24, 0.218],
        [0.24, 0.402], [0.65, 0.402], [0.65, 0.61],
        [0.24, 0.61], [0.24, 0.782], [0.73, 0.782],
        [0.73, 1], [0, 1],
      ]);
      break;
    case 'L':
      largura = 0.69;
      contorno([
        [0, 0], [0.69, 0], [0.69, 0.224],
        [0.25, 0.224], [0.25, 1], [0, 1],
      ]);
      break;
    case 'I':
      largura = 0.37;
      contorno([
        [0, 0], [0.37, 0], [0.37, 0.164], [0.307, 0.164],
        [0.307, 0.836], [0.37, 0.836], [0.37, 1],
        [0, 1], [0, 0.836], [0.063, 0.836],
        [0.063, 0.164], [0, 0.164],
      ]);
      break;
    case 'Z':
      largura = 0.79;
      contorno([
        [0, 0], [0.79, 0], [0.79, 0.216], [0.323, 0.216],
        [0.78, 0.794], [0.78, 1], [0.015, 1],
        [0.015, 0.785], [0.46, 0.785], [0, 0.205],
      ]);
      break;
    case 'A': {
      largura = 0.93;
      contorno([
        [0, 0], [0.25, 0], [0.31, 0.196], [0.62, 0.196],
        [0.68, 0], [0.93, 0], [0.607, 1], [0.323, 1],
      ]);
      const h = new THREE.Path();
      h.moveTo(0.373, 0.399);
      h.lineTo(0.465, 0.733);
      h.lineTo(0.557, 0.399);
      h.closePath();
      f.holes.push(h);
      break;
    }
    case 'N':
      largura = 0.88;
      contorno([
        [0, 0], [0.234, 0], [0.234, 0.565],
        [0.638, 0], [0.88, 0], [0.88, 1],
        [0.646, 1], [0.646, 0.433], [0.242, 1], [0, 1],
      ]);
      break;
    case 'V':
      largura = 0.92;
      contorno([
        [0, 1], [0.314, 0], [0.606, 0], [0.92, 1],
        [0.659, 1], [0.46, 0.301], [0.261, 1],
      ]);
      break;
    case 'O': {
      largura = 0.91;
      f.absellipse(0.455, 0.5, 0.455, 0.509, 0, TAU, false, 0);
      const h = new THREE.Path();
      h.absellipse(0.455, 0.5, 0.207, 0.286, 0, TAU, true, 0);
      f.holes.push(h);
      break;
    }
    default:
      throw new Error(`Letra ausente na faixa: ${letra}`);
  }

  const g = new THREE.ExtrudeGeometry(f, {
    depth: 0.088,
    bevelEnabled: true,
    bevelSize: 0.017,
    bevelThickness: 0.017,
    bevelSegments: 2,
    curveSegments: 12,
    steps: 1,
  });
  g.translate(-largura * 0.5, -0.5, -0.044);
  return { g, largura };
}

function faixa(raiz: THREE.Group, p: Paleta) {
  const texto = 'FELIZ ANO NOVO';
  const altura = 0.317;
  const sx = 0.38;
  const espaco = 0.061;
  const letras: {
    c: string;
    x: number;
    g: THREE.BufferGeometry;
    palavra: number;
  }[] = [];

  let x = 0;
  let palavra = 0;

  for (const c of texto) {
    if (c === ' ') {
      x += 0.179;
      palavra++;
      continue;
    }
    const l = letraRecortada(c);
    const w = l.largura * sx;
    letras.push({ c, x: x + w / 2, g: l.g, palavra });
    x += w + espaco;
  }

  const total = x - espaco;
  const yCorda = (a: number) => 2.451 + 0.057 * pow(a / 3.17, 2);
  const zCorda = -2.601;

  const pontos: Vec[] = [];
  for (let i = 0; i <= 18; i++) {
    const xx = lerp(-3.17, 3.17, i / 18);
    pontos.push([xx, yCorda(xx), zCorda]);
  }
  raiz.add(semSombra(cordao(pontos, 0.012, p.barbante, 32, 7)));

  for (let i = 0; i < letras.length; i++) {
    const l = letras[i];
    const xx = l.x - total / 2;
    const yy = yCorda(xx) - 0.175 + (rnd(831 + i) - 0.5) * 0.009;
    const g = grupo();

    const frente = l.palavra === 1 || (l.palavra === 2 && l.c === 'V')
      ? p.ouroClaro : p.branco;

    const fundo = malha(
      l.g, p.ouroFundo, [0.003, -0.006, -0.028],
      [0, 0, 0], [sx * 1.034, altura * 1.034, 0.265],
    );
    const letra = malha(
      l.g, frente, [0, 0, 0.003],
      [0, 0, 0], [sx, altura, 0.32],
    );
    g.add(fundo, letra);

    g.position.set(xx, yy, -2.573 + sin(i * 1.23) * 0.006);
    g.rotation.z = (rnd(397 + i) - 0.5) * 0.055 + xx * 0.006;
    g.rotation.y = (rnd(748 + i) - 0.5) * 0.049;

    raiz.add(g);
    raiz.add(semSombra(caps(
      0.012, 0.042, p.ouro,
      [xx, yCorda(xx) - 0.019, -2.578],
      [0.05, 0, (rnd(633 + i) - 0.5) * 0.18],
    )));
  }

  const fim = total * 0.5;
  for (const lado of [-1, 1]) {
    const xx = lado * Math.min(2.81, fim + 0.275);
    const yy = yCorda(xx) - 0.158;
    raiz.add(
      estrela(0.126, 0.019, p.ouroClaro,
        [xx, yy, -2.561], [0, 0, lado * 0.14]),
      semSombra(haste(
        [xx, yCorda(xx), -2.601],
        [xx, yy + 0.083, -2.57],
        0.009, p.barbante, 0.009, 6,
      )),
    );
    for (let i = 0; i < 3; i++) {
      const a = (i - 1) * 0.68;
      const d = lado * cos(a);
      const h = sin(a);
      raiz.add(semSombra(haste(
        [xx + d * 0.17, yy + h * 0.17, -2.565],
        [xx + d * 0.225, yy + h * 0.225, -2.565],
        0.009, p.creme, 0.009, 6,
      )));
    }
  }
}

// ---------------------------------------------------------------------------
// POSTES, VARAIS E LÂMPADAS
// ---------------------------------------------------------------------------

function poste(
  raiz: THREE.Group,
  p: Paleta,
  x: number,
  z: number,
  topo: number,
  seed: number,
) {
  const y = alturaAreia(x, z);
  const dx = (rnd(seed) - 0.5) * 0.097;
  const dz = (rnd(seed + 1) - 0.5) * 0.077;

  const eixo = (u: number): Vec => [
    x + dx * (1 - u),
    lerp(y - 0.075, topo, u),
    z + dz * (1 - u),
  ];

  raiz.add(haste(eixo(0), eixo(1), 0.072, p.bambu, 0.055, 14));

  for (let i = 0; i < 8; i++) {
    const u = 0.066 + i * 0.126 + (rnd(seed + i * 2) - 0.5) * 0.03;
    const r = lerp(0.073, 0.056, u);
    const q = eixo(u);

    raiz.add(
      cil(r + 0.006, r + 0.009, 0.025, p.bambuNo, q, [0, 0, 0], 14),
      cil(r + 0.008, r + 0.006, 0.013, p.bambuClaro,
        [q[0], q[1] + 0.017, q[2]], [0, 0, 0], 14),
    );
  }

  const a = eixo(0.018);
  const b = eixo(0.988);
  raiz.add(
    semSombra(haste(
      [a[0] - 0.025, a[1], a[2] + 0.062],
      [b[0] - 0.019, b[1], b[2] + 0.05],
      0.006, p.bambuClaro, 0.005, 5,
    )),
    cil(0.057, 0.057, 0.018, p.bambuClaro,
      [x, topo + 0.005, z], [0, 0, 0], 14),
    cil(0.04, 0.04, 0.009, p.bambuNo,
      [x, topo + 0.018, z], [0, 0, 0], 12),
  );

  for (const h of [3.04, ...(z < 0 ? [2.505] : [])]) {
    for (let i = 0; i < 4; i++) {
      const u = (h - y + 0.075) / (topo - y + 0.075);
      const q = eixo(u);
      raiz.add(semSombra(toro(
        0.065, 0.009, i % 2 ? p.corda : p.barbante,
        [q[0], h + (i - 1.5) * 0.017, q[2]],
        [PI / 2, 0, (i - 1.5) * 0.035],
      )));
    }
  }
}

function texturaHalo() {
  const a = tela(128);
  const c = a.getContext('2d')!;
  const g = c.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,232,174,0.88)');
  g.addColorStop(0.16, 'rgba(255,208,124,0.52)');
  g.addColorStop(0.36, 'rgba(255,176,77,0.21)');
  g.addColorStop(0.65, 'rgba(255,160,54,0.065)');
  g.addColorStop(1, 'rgba(255,148,47,0)');
  c.fillStyle = g;
  c.fillRect(0, 0, 128, 128);
  return textura(a);
}

function materialHalo() {
  return new THREE.MeshBasicMaterial({
    map: texturaHalo(),
    color: '#ffdb98',
    transparent: true,
    opacity: 0,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    toneMapped: false,
  });
}

function halo(
  g: THREE.Group,
  m: THREE.MeshBasicMaterial,
  q: Vec,
  tamanho: number,
  ang = 0,
) {
  const o = malha(
    new THREE.PlaneGeometry(tamanho, tamanho),
    m,
    q,
    [0, ang, 0],
  );
  o.castShadow = false;
  o.receiveShadow = false;
  g.add(o);
}

function varais(
  raiz: THREE.Group,
  halos: THREE.Group,
  p: Paleta,
  lampada: THREE.MeshStandardMaterial,
  brilho: THREE.MeshBasicMaterial,
) {
  const tras = 3.17;
  const frente = 4.97;

  for (const lado of [-1, 1]) {
    poste(raiz, p, lado * tras, -2.6, 3.105, 108 + lado * 27);
    poste(raiz, p, lado * frente, 1.4, 3.115, 175 + lado * 31);
  }

  function varal(
    a: Vec,
    b: Vec,
    flecha: number,
    quantidade: number,
    seed: number,
    bandeiras: boolean,
  ) {
    const ang = -Math.atan2(b[2] - a[2], b[0] - a[0]);
    const ponto = (u: number): Vec => [
      lerp(a[0], b[0], u),
      lerp(a[1], b[1], u) - flecha * 4 * u * (1 - u),
      lerp(a[2], b[2], u),
    ];

    const pts: Vec[] = [];
    for (let i = 0; i <= 20; i++) pts.push(ponto(i / 20));
    raiz.add(semSombra(cordao(pts, 0.012, p.fio, 36, 7)));

    for (let i = 0; i < quantidade; i++) {
      const u = (i + 0.5) / quantidade;
      const q = ponto(u);
      const fio = 0.041 + rnd(seed + i * 7.8) * 0.034;
      const r = 0.054 + rnd(seed + i * 2.9) * 0.01;
      const y = q[1] - fio - 0.077;

      raiz.add(
        semSombra(cil(0.009, 0.009, fio + 0.012, p.fio,
          [q[0], q[1] - fio * 0.5, q[2]], [0, 0, 0], 6)),
        semSombra(cil(0.026, 0.033, 0.045, p.ouroFundo,
          [q[0], q[1] - fio - 0.019, q[2]], [0, 0, 0], 10)),
        semSombra(cil(0.034, 0.034, 0.012, p.ouro,
          [q[0], q[1] - fio - 0.039, q[2]], [0, 0, 0], 10)),
        semSombra(esf(r, lampada, [q[0], y, q[2]],
          [1, 1.06, 1], [0, 0, 0], 13)),
      );

      halo(halos, brilho,
        [q[0], y, q[2] + 0.008], r * 6.7, ang * 0.57);

      if (bandeiras && i < quantidade - 1) {
        const v = (i + 1) / quantidade;
        const t = ponto(v);
        const w = 0.094 + rnd(seed + i * 9) * 0.025;
        const h = 0.147 + rnd(seed + i * 3) * 0.045;

        const contorno: Ponto[] = i % 4 === 2
          ? [[-w, 0], [w, 0], [w * 0.88, -h],
             [0, -h * 0.7], [-w * 0.88, -h]]
          : [[-w, 0], [w, 0], [0.013, -h]];

        const bandeira = recorte(
          contorno, 0.009, i % 2 ? p.ouroClaro : p.panoClaro,
          [t[0], t[1] - 0.008, t[2]],
          [0.12 + rnd(seed + i * 5.3) * 0.19, ang,
            (rnd(seed + i * 8) - 0.5) * 0.12],
        );
        raiz.add(semSombra(bandeira));
      }
    }
  }

  varal([-tras, 3.052, -2.6], [tras, 3.052, -2.6], 0.304, 13, 307, true);
  varal([-frente, 3.065, 1.4], [frente, 3.065, 1.4], 0.218, 17, 430, true);

  for (const lado of [-1, 1]) {
    varal(
      [lado * tras, 3.045, -2.6],
      [lado * frente, 3.055, 1.4],
      0.237, 7, 551 + lado * 83, false,
    );
  }

  faixa(raiz, p);
}

// ---------------------------------------------------------------------------
// QUIOSQUE
// ---------------------------------------------------------------------------

function texturaLousa() {
  const a = tela(768);
  const c = a.getContext('2d')!;

  c.fillStyle = '#203d35';
  c.fillRect(0, 0, 768, 768);

  const fundo = c.createRadialGradient(385, 315, 40, 384, 384, 510);
  fundo.addColorStop(0, 'rgba(87,121,96,0.34)');
  fundo.addColorStop(1, 'rgba(10,30,28,0.36)');
  c.fillStyle = fundo;
  c.fillRect(0, 0, 768, 768);

  for (let i = 0; i < 95; i++) {
    const s = i * 13.7;
    c.save();
    c.translate(rnd(s) * 768, rnd(s + 1) * 768);
    c.rotate((rnd(s + 2) - 0.5) * 0.53);
    c.fillStyle = `rgba(205,222,185,${0.009 + rnd(s + 3) * 0.021})`;
    c.fillRect(-85, -3, 78 + rnd(s + 4) * 194, 2 + rnd(s + 5) * 12);
    c.restore();
  }

  c.lineCap = 'round';
  c.lineJoin = 'round';
  c.textAlign = 'center';
  c.textBaseline = 'middle';

  function giz(
    texto: string,
    y: number,
    tamanho: number,
    largura: number,
    cor: string,
    ang: number,
  ) {
    c.save();
    c.translate(384, y);
    c.rotate(ang);
    c.font = `400 ${tamanho}px Bangers, "Arial Black", sans-serif`;
    const w = c.measureText(texto).width;
    c.scale(largura / Math.max(1, w), 1);

    c.strokeStyle = cor;
    c.fillStyle = cor;
    c.lineWidth = 2.4;
    c.strokeText(texto, 0, 0);
    c.fillText(texto, 0, 0);

    c.globalAlpha = 0.23;
    c.lineWidth = 1.2;
    c.strokeText(texto, -1.6, 1.7);
    c.strokeText(texto, 1.4, -1.1);
    c.restore();
  }

  function risco(pts: Ponto[], cor: string, w: number) {
    c.beginPath();
    c.moveTo(...pts[0]);
    for (let i = 1; i < pts.length; i++) c.lineTo(...pts[i]);
    c.strokeStyle = cor;
    c.lineWidth = w;
    c.stroke();
  }

  const marfim = '#ffefd1';
  const amarelo = '#ffd473';

  giz('FIADO', 138, 169, 457, amarelo, -0.042);
  risco([[142, 226], [283, 219], [442, 215], [621, 211]], amarelo, 5.4);
  risco([[194, 235], [387, 226], [554, 222]], amarelo, 2.6);

  giz('SÓ DEPOIS', 327, 125, 600, marfim, -0.016);
  giz('DA', 448, 94, 137, marfim, 0.028);
  risco([[135, 449], [218, 445], [273, 448]], amarelo, 4.5);
  risco([[499, 446], [555, 449], [635, 445]], amarelo, 4.5);

  giz('MEIA-NOITE', 583, 135, 661, amarelo, -0.026);

  for (let j = 0; j < 2; j++) {
    c.beginPath();
    for (let i = 0; i <= 80; i++) {
      const x = 159 + i * 5.6;
      const y = 680 + j * 13 + sin(i * 0.34 + j * 0.7) * 6;
      if (i === 0) c.moveTo(x, y);
      else c.lineTo(x, y);
    }
    c.lineWidth = j ? 2.7 : 4.7;
    c.strokeStyle = marfim;
    c.stroke();
  }

  for (const lado of [-1, 1]) {
    const x = 384 + lado * 276;
    for (let i = -1; i <= 1; i++) {
      risco([
        [x + lado * 14, 131 + i * 19],
        [x + lado * (i === 0 ? 53 : 41), 131 + i * 39],
      ], amarelo, 5);
    }
  }

  const img = c.getImageData(0, 0, 768, 768);
  for (let i = 0; i < 768 * 768; i++) {
    const k = i * 4;
    const v = rnd(441 + i * 1.174);
    const d = (v - 0.5) * 15;
    const desgaste = img.data[k] > 155 && v < 0.085 ? 0.67 : 1;
    for (let j = 0; j < 3; j++) {
      img.data[k + j] = img.data[k + j] * desgaste + d;
    }
  }
  c.putImageData(img, 0, 0);
  return textura(a);
}

function lousa(p: Paleta) {
  const g = grupo();
  const m = mat('#ffffff', {
    mapa: texturaLousa(),
    rug: 0.91,
    relevo: 0.33,
    brilha: '#3c3423',
    brilho: 0.13,
  });

  const w = 0.957;
  const h = 0.9;

  g.add(
    caixa(w, h, 0.065, p.madeiraEscura, [0, 0, 0], [0, 0, 0], 0.024),
    malha(new THREE.PlaneGeometry(w - 0.086, h - 0.086), m,
      [0, 0, 0.039]),
  );

  for (const lado of [-1, 1]) {
    g.add(
      caixa(w + 0.012, 0.051, 0.05, p.madeiraClara,
        [0, lado * (h / 2 - 0.018), 0.04], [0, 0, 0], 0.011),
      caixa(0.052, h - 0.048, 0.05, p.madeiraMel,
        [lado * (w / 2 - 0.018), 0, 0.04], [0, 0, 0], 0.011),
    );
    for (const outro of [-1, 1]) {
      g.add(semSombra(esf(0.012, p.ouro,
        [lado * (w * 0.5 - 0.024), outro * (h * 0.5 - 0.023), 0.067],
        [1, 1, 0.55], [0, 0, 0], 7)));
    }
  }

  return g;
}

function cocoVerde(p: Paleta, seed: number, canudo: boolean) {
  const g = grupo();
  const m = rnd(seed) > 0.44 ? p.cocoLuz : p.coco;

  g.add(
    esf(0.116, m, [0, 0.113, 0],
      [1, 1.055, 0.96], [0.05, seed, 0.06], 14),
    cil(0.061, 0.083, 0.044, p.creme,
      [0, 0.202, 0], [0, 0, 0], 12),
    cil(0.025, 0.029, 0.009, p.cocoSeco,
      [0, 0.229, 0], [0, 0, 0], 10),
  );

  if (canudo) {
    g.add(
      semSombra(cordao([
        [0.005, 0.227, 0],
        [0.017, 0.306, 0.004],
        [0.027, 0.34, 0.004],
        [0.075, 0.356, 0.003],
      ], 0.008, seed % 2 ? p.coral : p.turquesa, 9, 6)),
    );
  }
  return g;
}

function telhadoDePalha(p: Paleta) {
  const g = grupo();
  const Rx = 1.43;
  const Rz = 1.147;

  const borda = (a: number) =>
    0.023 * sin(a * 5 + 0.7) + 0.013 * sin(a * 13 + 1.2);

  const perfil = (u: number, a: number, extra = 0): Vec => {
    const r = 1 - u * 0.951;
    const y = 1.845 + u * 0.672 + 0.051 * sin(u * PI)
      + borda(a) * (1 - u);
    return [
      (Rx * r + extra) * cos(a),
      y,
      (Rz * r + extra) * sin(a),
    ];
  };

  g.add(
    aneis(p.palhaEscura, 8, 52, (u, a) => perfil(u, a, -0.025)),
    esf(1, p.palhaEscura, [0, 1.843, 0],
      [1.398, 0.093, 1.111], [0, 0, 0], 34),
  );

  const materiais = [p.palha, p.palhaMedia, p.palhaLuz, p.palha];
  const camadas = [
    { inicio: 0, fim: 0.42, n: 48 },
    { inicio: 0.295, fim: 0.676, n: 35 },
    { inicio: 0.578, fim: 0.884, n: 24 },
    { inicio: 0.805, fim: 1, n: 14 },
  ];

  for (let k = 0; k < camadas.length; k++) {
    const { inicio, fim, n } = camadas[k];
    for (let i = 0; i < n; i++) {
      const seed = 410 + k * 211.3 + i * 8.6;
      const a = TAU * (i + k * 0.37) / n;
      const lado = TAU / n;
      const queda = 0.038 + rnd(seed) * 0.072;
      const m = materiais[Math.floor(rnd(seed + 1) * materiais.length)];

      const feixe = aneis(m, 6, 8, (u, t) => {
        const v = lerp(inicio, fim, u);
        const ang = a + cos(t) * lado * 0.556
          + 0.016 * sin(u * PI + seed);
        const esp = 0.038 * sin(t) * (1 - u * 0.33);
        const q = perfil(v, ang, 0.04 + (1 - u) * 0.034 + esp);
        q[1] += 0.015 + esp * 0.48
          - queda * pow(1 - u, 3)
          - 0.009 * cos(t) * cos(t);
        return q;
      });
      g.add(feixe);

      if (i % 2 === 0 || k === 0) {
        for (let j = 0; j < 2; j++) {
          const ang = a + (j - 0.5) * lado * 0.42;
          const pts: Vec[] = [];
          for (let h = 0; h <= 4; h++) {
            const u = h / 4;
            const q = perfil(
              lerp(inicio, fim, u),
              ang + 0.012 * sin(u * 3 + seed),
              0.083 + (1 - u) * 0.038,
            );
            q[1] += 0.035 - (queda + 0.018 * j) * pow(1 - u, 3);
            pts.push(q);
          }
          g.add(semSombra(cordao(
            pts, j ? 0.006 : 0.009,
            j ? p.palhaLuz : p.palhaMedia, 6, 5,
          )));
        }
      }
    }
  }

  g.add(
    esf(0.121, p.palhaMedia, [0, 2.505, 0],
      [1, 0.79, 0.93], [0, 0, 0], 15),
    toro(0.091, 0.017, p.corda,
      [0, 2.51, 0], [PI / 2, 0, 0]),
  );

  for (let i = 0; i < 8; i++) {
    const a = i * TAU / 8;
    g.add(semSombra(haste(
      [cos(a) * 0.049, 2.495, sin(a) * 0.046],
      [cos(a) * 0.092, 2.605 + rnd(720 + i) * 0.054, sin(a) * 0.082],
      0.019, i % 2 ? p.palhaLuz : p.palha, 0.007, 6,
    )));
  }

  return g;
}

function banqueta(p: Paleta) {
  const g = grupo();
  for (let i = 0; i < 4; i++) {
    const a = PI / 4 + i * PI / 2;
    g.add(haste(
      [0.161 * cos(a), 0.002, 0.161 * sin(a)],
      [0.11 * cos(a), 0.446, 0.11 * sin(a)],
      0.026, p.madeiraMel, 0.031, 9,
    ));
  }

  g.add(
    toro(0.143, 0.015, p.madeiraEscura,
      [0, 0.158, 0], [PI / 2, 0, 0]),
    cil(0.195, 0.184, 0.057, p.madeira,
      [0, 0.447, 0], [0, 0, 0], 23),
    toro(0.18, 0.019, p.madeiraClara,
      [0, 0.47, 0], [PI / 2, 0, 0]),
    esf(0.174, p.madeiraClara, [0, 0.476, 0],
      [1, 0.105, 1], [0, 0, 0], 19),
  );

  return g;
}

function quiosque(
  fixos: THREE.Group,
  p: Paleta,
  lampada: THREE.MeshStandardMaterial,
  halos: THREE.Group,
  brilho: THREE.MeshBasicMaterial,
) {
  const g = grupo();
  const x = 4.4;
  const z = -1.5;
  const y = alturaAreia(x, z) - 0.011;
  const ang = -0.79;
  noLugar(g, [x, y, z], [0, ang, 0]);

  // Estrutura de bambu e amarrações.
  for (const lado of [-1, 1]) {
    for (const fundo of [-1, 1]) {
      const xx = lado * 0.923;
      const zz = fundo * 0.544;

      g.add(cil(0.058, 0.069, 1.991, p.bambu,
        [xx, 0.928, zz], [0, 0, 0], 12));

      for (let i = 0; i < 5; i++) {
        g.add(cil(0.066, 0.071, 0.029, p.bambuNo,
          [xx, 0.137 + i * 0.397, zz], [0, 0, 0], 12));
      }

      for (let i = 0; i < 3; i++) {
        g.add(semSombra(toro(
          0.069, 0.01, p.barbante,
          [xx, 1.709 + i * 0.019, zz], [PI / 2, 0, i * 0.045],
        )));
      }

      g.add(haste(
        [xx, 1.46, zz],
        [xx - lado * 0.311, 1.811, zz],
        0.035, p.bambu, 0.034, 9,
      ));
    }
  }

  g.add(
    caixa(2.095, 0.105, 0.112, p.madeira,
      [0, 1.806, 0.544], [0, 0, 0], 0.018),
    caixa(2.095, 0.105, 0.112, p.madeira,
      [0, 1.806, -0.544], [0, 0, 0], 0.018),
    caixa(1.942, 0.659, 0.685, p.madeiraEscura,
      [0, 0.326, 0.175], [0, 0, 0], 0.029),
  );

  for (let i = 0; i < 15; i++) {
    const xx = (i - 7) * 0.127;
    g.add(caixa(
      0.121, 0.628 + rnd(541 + i) * 0.017, 0.056,
      i % 3 === 0 ? p.madeiraMel : i % 3 === 1 ? p.madeira : p.madeiraClara,
      [xx, 0.338, 0.534 + rnd(237 + i) * 0.006],
      [0, 0, (rnd(630 + i) - 0.5) * 0.012], 0.01,
    ));

    if (i % 3 === 0) {
      g.add(semSombra(esf(0.013, p.madeiraEscura,
        [xx, 0.576, 0.567], [1, 1, 0.55], [0, 0, 0], 7)));
    }
  }

  g.add(
    caixa(2.011, 0.073, 0.097, p.madeiraEscura,
      [0, 0.102, 0.568], [0, 0, 0], 0.015),
    caixa(2.035, 0.076, 0.097, p.madeira,
      [0, 0.606, 0.567], [0, 0, 0], 0.015),
    caixa(2.179, 0.101, 0.867, p.madeiraMel,
      [0, 0.702, 0.223], [0, 0, 0], 0.033),
    caixa(2.187, 0.035, 0.087, p.madeiraClara,
      [0, 0.735, 0.628], [0, 0, 0], 0.014),
    caixa(1.91, 0.081, 0.326, p.madeira,
      [0, 1.038, -0.539], [0, 0, 0], 0.018),
    caixa(1.866, 0.39, 0.073, p.madeiraEscura,
      [0, 0.822, -0.646], [0, 0, 0], 0.012),
  );

  for (let i = 0; i < 6; i++) {
    const xx = -0.733 + i * 0.251;
    const h = 0.202 + rnd(780 + i) * 0.066;
    const m = i % 3 ? p.vidro : p.terracota;
    g.add(
      cil(0.044, 0.048, h * 0.69, m,
        [xx, 1.082 + h * 0.345, -0.51], [0, 0, 0], 10),
      esf(0.045, m, [xx, 1.082 + h * 0.68, -0.51],
        [1, 0.76, 1], [0, 0, 0], 10),
      cil(0.017, 0.021, h * 0.34, m,
        [xx, 1.082 + h * 0.86, -0.51], [0, 0, 0], 9),
      cil(0.02, 0.021, 0.022, p.barbante,
        [xx, 1.093 + h, -0.51], [0, 0, 0], 9),
    );
  }

  for (let i = 0; i < 4; i++) {
    const q = cocoVerde(p, 13 + i, i === 0 || i === 2);
    noLugar(q, [
      -0.796 + i * 0.194,
      0.754 + (i === 3 ? 0.008 : 0),
      i % 2 ? 0.124 : 0.377,
    ], [0, i * 1.18, 0], 0.94 + i * 0.025);
    g.add(q);
  }

  for (let i = 0; i < 4; i++) {
    g.add(cil(0.061, 0.049, 0.101, p.creme,
      [-0.064, 0.806 + i * 0.023, 0.071], [0, 0, 0], 12));
  }

  const placa = lousa(p);
  noLugar(placa, [0.521, 1.262, 0.661], [0, 0.105, -0.023]);
  g.add(placa);

  for (const lado of [-1, 1]) {
    const xx = 0.521 + lado * 0.323;
    g.add(semSombra(haste(
      [xx, 1.816, 0.544],
      [xx, 1.667, 0.67 - lado * 0.034],
      0.011, p.barbante, 0.011, 7,
    )));
  }

  const t = telhadoDePalha(p);
  g.add(t);

  // Luminária artesanal sob a palha.
  g.add(
    haste([-0.433, 1.855, 0.086], [-0.433, 1.594, 0.086],
      0.012, p.fio, 0.012, 6),
    cil(0.069, 0.184, 0.106, p.palhaMedia,
      [-0.433, 1.575, 0.086], [0, 0, 0], 19),
    toro(0.181, 0.012, p.palhaLuz,
      [-0.433, 1.522, 0.086], [PI / 2, 0, 0]),
    semSombra(esf(0.088, lampada,
      [-0.433, 1.479, 0.086], [1, 1.09, 1], [0, 0, 0], 15)),
  );

  fixos.add(g);

  for (const [xx, zz] of [[-0.69, 1.093], [0.061, 1.153]]) {
    const bx = x + xx * cos(ang) + zz * sin(ang);
    const bz = z - xx * sin(ang) + zz * cos(ang);
    const banco = banqueta(p);
    noLugar(banco, [bx, alturaAreia(bx, bz) - 0.012, bz],
      [0, ang + xx * 0.31, 0]);
    fixos.add(banco);
  }

  const foco = v3([-0.433, 1.428, 0.163]);
  foco.applyAxisAngle(new THREE.Vector3(0, 1, 0), ang);
  foco.add(new THREE.Vector3(x, y, z));

  const luz = new THREE.PointLight('#ffb35b', 0, 3.65, 2);
  luz.position.copy(foco);
  luz.castShadow = false;
  luz.name = 'Quiosque • luz quente';

  halo(halos, brilho, [foco.x, foco.y + 0.049, foco.z], 0.611, ang * 0.5);

  return luz;
}

// ---------------------------------------------------------------------------
// CANTO DAS CADEIRAS
// ---------------------------------------------------------------------------

function tecidoCadeira(
  p: Paleta,
  cor: Material,
  a: Vec,
  b: Vec,
  largura: number,
  encosto: boolean,
) {
  const g = grupo();
  const faixas = 9;
  const n = 8;

  const ponto = (u: number, v: number): Vec => {
    const centro = 1 - pow(v * 2 - 1, 2);
    const dobra = sin(PI * u) * centro;

    return [
      lerp(a[0], b[0], u) + (v - 0.5) * largura,
      lerp(a[1], b[1], u) - dobra * (encosto ? 0.009 : 0.037),
      lerp(a[2], b[2], u) - dobra * (encosto ? 0.029 : 0.008),
    ];
  };

  for (let f = 0; f < faixas; f++) {
    const pos: number[] = [];
    const uv: number[] = [];
    const ind: number[] = [];
    const m = f % 2 ? p.panoClaro : cor;
    const frente = m as THREE.MeshStandardMaterial;

    for (let i = 0; i <= n; i++) {
      for (let j = 0; j <= 2; j++) {
        const u = i / n;
        const v = (f + j / 2) / faixas;
        pos.push(...ponto(u, v));
        uv.push(v * 3, u);

        if (i < n && j < 2) {
          const q = i * 3 + j;
          ind.push(q, q + 1, q + 3, q + 1, q + 4, q + 3);
        }
      }
    }

    const geo = geometria(pos, uv, ind);
    const reverso = geo.clone();
    const idx = reverso.getIndex()!;
    for (let i = 0; i < idx.count; i += 3) {
      const v = idx.getX(i);
      idx.setX(i, idx.getX(i + 1));
      idx.setX(i + 1, v);
    }
    reverso.computeVertexNormals();
    reverso.translate(0, encosto ? 0 : -0.009, encosto ? -0.009 : 0);

    g.add(malha(geo, frente), malha(reverso, frente));
  }

  for (const v of [0, 1]) {
    const pts: Vec[] = [];
    for (let i = 0; i <= 6; i++) pts.push(ponto(i / 6, v));
    g.add(cordao(pts, 0.012, cor, 9, 6));
  }

  return g;
}

function cadeira(p: Paleta, cor: Material) {
  const g = grupo();
  const w = 0.548;

  for (const lado of [-1, 1]) {
    const x = lado * 0.302;
    const trave = (a: Vec, b: Vec, r = 0.019) =>
      g.add(haste(a, b, r, p.aluminio, r, 9));

    trave([x, 0.019, 0.282], [x, 0.337, -0.156]);
    trave([x, 0.019, -0.264], [x, 0.332, 0.243]);
    trave([x, 0.233, -0.119], [x, 0.855, -0.372]);
    trave([x, 0.23, 0.146], [x, 0.481, 0.147], 0.016);
    trave([x, 0.327, -0.19], [x, 0.476, -0.186], 0.015);

    g.add(
      caixa(0.071, 0.04, 0.429, p.madeiraClara,
        [x, 0.49, -0.013], [0.033, 0, 0], 0.015),
      cil(0.031, 0.031, 0.029, p.borracha,
        [x + lado * 0.013, 0.186, 0.012], [0, 0, PI / 2], 10),
      cil(0.016, 0.016, 0.037, p.aluminio,
        [x + lado * 0.019, 0.186, 0.012], [0, 0, PI / 2], 9),
    );

    for (const z of [-0.264, 0.282]) {
      g.add(caps(0.024, 0.053, p.borracha,
        [x, 0.021, z], [PI / 2, 0, 0]));
    }
  }

  for (const [y, z] of [
    [0.85, -0.37], [0.304, -0.142], [0.325, 0.243],
  ]) {
    g.add(
      haste([-0.305, y, z], [0.305, y, z],
        0.02, p.aluminio, 0.02, 10),
    );
  }

  g.add(
    tecidoCadeira(p, cor, [0, 0.307, -0.136],
      [0, 0.851, -0.357], w, true),
    tecidoCadeira(p, cor, [0, 0.334, 0.243],
      [0, 0.312, -0.139], w, false),
  );

  return g;
}

function guardaSol(p: Paleta) {
  const g = grupo();

  g.add(
    cil(0.027, 0.033, 1.818, p.madeiraClara,
      [0, 0.864, 0], [0, 0, 0], 11),
    cil(0.043, 0.042, 0.126, p.aluminio,
      [0, 0.654, 0], [0, 0, 0], 12),
    cil(0.045, 0.047, 0.032, p.borracha,
      [0, 0.702, 0], [0, 0, 0], 11),
  );

  const n = 12;
  const perfil = (u: number) =>
    0.035 + 0.171 * pow(1 - u, 0.77)
    + 0.037 * sin(PI * u)
    - 0.066 * Math.exp(-pow((u - 0.38) / 0.095, 2));

  for (let i = 0; i < n; i++) {
    const a = TAU * i / n;
    const s = 590 + i * 8.31;
    const fim = 0.665 + rnd(s) * 0.095;

    const pano = aneis(i % 2 ? p.panoClaro : p.coral, 14, 9,
      (u, t) => {
        const v = perfil(u);
        const ang = a + 0.236 * cos(t) + 0.21 * (1 - u);
        const r = v * (0.875 + 0.149 * sin(t));
        return [
          r * cos(ang),
          lerp(fim, 1.82, u) + 0.037 * cos(t) * pow(1 - u, 3),
          r * sin(ang),
        ];
      });
    g.add(pano);

    const pts: Vec[] = [];
    for (let j = 0; j <= 7; j++) {
      const u = j / 7;
      const ang = a + 0.21 * (1 - u);
      const r = perfil(u) * 1.026;
      pts.push([r * cos(ang), lerp(fim, 1.82, u), r * sin(ang)]);
    }

    if (i % 2 === 0) {
      g.add(semSombra(cordao(pts, 0.007, p.coralEscuro, 13, 5)));
    }
  }

  g.add(
    cil(0.048, 0.061, 0.084, p.madeiraMel,
      [0, 1.849, 0], [0, 0, 0], 12),
    esf(0.054, p.madeiraMel, [0, 1.894, 0],
      [1, 0.8, 1], [0, 0, 0], 12),
  );

  for (let i = 0; i < 3; i++) {
    g.add(toro(0.132, 0.016, p.barbante,
      [0, 1.113 + i * 0.025, 0], [PI / 2, 0, -0.036]));
  }

  g.add(
    esf(0.035, p.corda, [0.053, 1.143, 0.129]),
    tuboCurvo([[0.053, 1.14, 0.129], [0.081, 1.067, 0.154],
      [0.069, 0.965, 0.171]], [0.014, 0.012, 0.009], p.barbante, 9, 6),
  );

  return g;
}

function prancha(p: Paleta) {
  const g = grupo();

  const largura = (u: number) =>
    0.014 + 0.246 * pow(Math.max(0, sin(PI * u)), 0.62)
    * (1.08 - 0.21 * u);

  const altura = 1.59;
  const espessura = (u: number) => 0.012 + 0.049 * sin(PI * u);
  const curva = (u: number) => 0.074 * pow(u, 5);

  g.add(aneis(p.turquesa, 30, 18, (u, a) => [
    largura(u) * cos(a),
    altura * u,
    curva(u) + espessura(u) * sin(a),
  ]));

  // Filete de madeira laminada e pintura de sol poente.
  function painel(
    m: Material,
    inicio: number,
    fim: number,
    v0: number,
    v1: number,
    offset: number,
    diagonal = 0,
  ) {
    const pos: number[] = [];
    const uv: number[] = [];
    const ind: number[] = [];
    const n = 17;
    const l = 10;

    for (let i = 0; i <= n; i++) {
      for (let j = 0; j <= l; j++) {
        const v = lerp(v0, v1, j / l);
        const u = lerp(inicio, fim, i / n) + diagonal * v;
        const x = largura(u) * v;
        const z = curva(u) + espessura(u) * sqrt(Math.max(0, 1 - v * v));

        pos.push(x, u * altura, z + offset);
        uv.push(j / l, i / n);

        if (i < n && j < l) {
          const q = i * (l + 1) + j;
          ind.push(q, q + 1, q + l + 1,
            q + 1, q + l + 2, q + l + 1);
        }
      }
    }
    g.add(semSombra(malha(geometria(pos, uv, ind), m)));
  }

  painel(p.creme, 0.054, 0.963, -0.84, 0.84, 0.007);
  painel(p.madeiraClara, 0.064, 0.951, -0.033, 0.033, 0.014);
  painel(p.coral, 0.635, 0.722, -0.84, 0.84, 0.023, 0.049);
  painel(p.ouroClaro, 0.572, 0.612, -0.84, 0.84, 0.023, 0.049);
  painel(p.petroleo, 0.536, 0.554, -0.84, 0.84, 0.023, 0.049);

  g.add(
    recorte([
      [0, 0], [-0.098, 0.088], [-0.152, 0.199],
      [-0.069, 0.162], [0.005, 0.116],
    ], 0.019, p.petroleo, [0, 0.242, -0.038], [0, PI / 2, 0]),
  );

  return g;
}

function toalhas(p: Paleta) {
  const g = grupo();
  const tecidos = [p.petroleo, p.panoClaro, p.toalha];

  for (let i = 0; i < tecidos.length; i++) {
    const t = grupo();
    const m = tecidos[i];
    const w = 0.509 - i * 0.026;
    const d = 0.335 - i * 0.012;

    t.add(
      caixa(w, 0.083, d, m, [0, 0.045, 0], [0, 0, 0], 0.033),
      caixa(w * 0.985, 0.047, d * 0.975, m,
        [0.004, 0.083, -0.003], [0, 0, 0], 0.019),
      caps(0.022, w - 0.057, m,
        [0, 0.067, d * 0.462], [0, 0, PI / 2]),
    );

    for (const lado of [-1, 1]) {
      t.add(caixa(
        0.023, 0.012, d - 0.034,
        i === 1 ? p.coral : p.panoClaro,
        [lado * (w * 0.5 - 0.061), 0.11, -0.003],
        [0, 0, 0], 0.005,
      ));
    }

    if (i === 2) {
      for (let j = 0; j < 13; j++) {
        const x = (j - 6) * 0.031;
        t.add(semSombra(haste(
          [x, 0.086, 0.143],
          [x + 0.005 * sin(j), 0.076, 0.178 + rnd(820 + j) * 0.023],
          0.005, p.panoClaro, 0.004, 5,
        )));
      }
    }

    noLugar(t, [(rnd(924 + i) - 0.5) * 0.041, i * 0.096, 0],
      [0, (rnd(741 + i) - 0.5) * 0.193, 0]);
    g.add(t);
  }

  return g;
}

function chinelo(p: Paleta, lado: number) {
  const g = grupo();

  const sola: Ponto[] = [
    [-0.045, -0.095], [-0.063, -0.061], [-0.061, -0.018],
    [-0.053, 0.036], [-0.046, 0.089], [-0.023, 0.116],
    [0.019, 0.118], [0.044, 0.092], [0.05, 0.034],
    [0.059, -0.018], [0.064, -0.063], [0.044, -0.099],
    [0.002, -0.108],
  ];

  g.add(recorte(sola, 0.012, p.coralEscuro,
    [0, 0.014, 0], [-PI / 2, 0, 0], [1, 1, 1], true));

  g.add(recorte(sola, 0.007, p.coral,
    [0, 0.03, 0], [-PI / 2, 0, 0], [0.956, 0.969, 1], true));

  const dedo: Vec = [lado * 0.012, 0.052, 0.055];
  for (const s of [-1, 1]) {
    g.add(tuboCurvo([
      dedo,
      [s * 0.027, 0.073, 0.018],
      [s * 0.045, 0.064, -0.012],
      [s * 0.048, 0.035, -0.039],
    ], [0.008, 0.009, 0.009], p.creme, 9, 6));
  }
  g.add(esf(0.011, p.ouro, dedo, [1, 0.8, 1], [0, 0, 0], 8));
  return g;
}

function cantoEsquerdo(fixos: THREE.Group, p: Paleta) {
  const colocar = (
    o: THREE.Object3D,
    x: number,
    z: number,
    ang: number,
    altura = 0,
    incl = 0,
  ) => {
    noLugar(o, [x, alturaAreia(x, z) + altura, z], [0, ang, incl]);
    fixos.add(o);
  };

  colocar(guardaSol(p), -3.87, -1.77, 0.34, -0.015, -0.072);
  colocar(cadeira(p, p.turquesa), -4.23, -0.95, 0.53, -0.012);
  colocar(cadeira(p, p.coral), -3.32, -0.743, 0.72, -0.012);
  colocar(prancha(p), -4.94, -0.376, 0.478, -0.137, 0.168);
  colocar(toalhas(p), -3.729, 0.112, 0.254, -0.005);
  colocar(chinelo(p, -1), -3.127, 0.199, -0.547, 0.001);
  colocar(chinelo(p, 1), -2.925, 0.289, -0.104, 0.001);
}

// ---------------------------------------------------------------------------
// PEQUENOS DETALHES NA AREIA
// ---------------------------------------------------------------------------

function conchinha(p: Paleta, seed: number) {
  const g = grupo();
  const m = rnd(seed) > 0.58 ? p.conchaRosa : p.concha;
  const pos: number[] = [];
  const uv: number[] = [];
  const ind: number[] = [];
  const n = 7;
  const l = 16;

  for (let i = 0; i <= n; i++) {
    for (let j = 0; j <= l; j++) {
      const u = i / n;
      const a = lerp(-1.04, 1.04, j / l);
      const r = (0.008 + 0.062 * u) *
        (1 + 0.034 * cos(a * 24) * u);
      const x = sin(a) * r;
      const z = cos(a) * r - 0.035;
      const y = 0.004 + 0.017 * sin(PI * u) * cos(a * 0.85)
        + 0.0025 * cos(a * 24) * u;

      pos.push(x, y, z);
      uv.push(j / l, u);

      if (i < n && j < l) {
        const q = i * (l + 1) + j;
        ind.push(q, q + l + 1, q + 1,
          q + 1, q + l + 1, q + l + 2);
      }
    }
  }

  g.add(semSombra(malha(geometria(pos, uv, ind), m)));
  g.add(semSombra(esf(0.013, m, [0, 0.005, -0.025],
    [1.15, 0.6, 0.85], [0, 0, 0], 8)));

  return g;
}

function detalhesAreia(fixos: THREE.Group, p: Paleta) {
  for (let i = 0; i < 47; i++) {
    const seed = 2164 + i * 13.72;
    const x = lerp(-6.25, 6.25, rnd(seed));
    const z = lerp(-3.35, 4.62, rnd(seed + 1));
    if (abs(x) < 1.86 && z > -1.36 && z < 1.49) continue;

    const s = 0.51 + rnd(seed + 2) * 0.66;
    const q = conchinha(p, seed + 3);
    noLugar(q, [x, alturaAreia(x, z) + 0.002, z],
      [0, TAU * rnd(seed + 4), 0], s);
    fixos.add(q);
  }

  // Confetes de papel fosco, concentrados junto ao quiosque e às cadeiras.
  for (let i = 0; i < 59; i++) {
    const seed = 3087 + i * 4.961;
    const lado = i % 2 ? 1 : -1;
    const x = lado * (1.42 + rnd(seed) * 3.09);
    const z = -1.69 + rnd(seed + 1) * 4.57;
    const y = alturaAreia(x, z);

    const cor = i % 4 === 0 ? p.ouro : i % 4 === 1
      ? p.creme : i % 4 === 2 ? p.coral : p.turquesa;

    const q = caixa(
      0.014 + rnd(seed + 2) * 0.017,
      0.009,
      0.024 + rnd(seed + 3) * 0.03,
      cor,
      [x, y + 0.006, z],
      [(rnd(seed + 4) - 0.5) * 0.29, rnd(seed + 5) * TAU, 0.044],
      0.003,
    );
    fixos.add(semSombra(q));
  }
}

// ---------------------------------------------------------------------------
// CENA PÚBLICA
// ---------------------------------------------------------------------------

export class Areia {
  g: THREE.Group;

  private readonly copas: Copa[] = [];
  private readonly areia: THREE.MeshStandardMaterial;
  private readonly lampadas: THREE.MeshStandardMaterial;
  private readonly halos: THREE.MeshBasicMaterial;
  private readonly grupoHalos: THREE.Group;
  private readonly luz: THREE.PointLight;

  constructor() {
    this.g = grupo();
    this.g.name = 'Areia • Réveillon na praia';

    const p = paleta();
    const solo = fazerChao();
    this.areia = solo.m;
    this.g.add(solo.chao);

    // Clones locais para não alterar materiais compartilhados por outras cenas.
    this.lampadas = mat('#ffe3a3', {
      rug: 0.39,
      verniz: 0.21,
      relevo: 0.16,
      brilha: '#ffb449',
      brilho: 0,
    }).clone();
    this.lampadas.emissive.set('#ffbd64');

    this.halos = materialHalo();

    const fixos = grupo();
    const halos = grupo();

    coqueiro(fixos, this.copas, p, -5.2, -2.4, 3.67, 0.82, 13, 1);
    coqueiro(fixos, this.copas, p, -6.8, 0.4, 4.23, 0.97, 32, 1.09);
    coqueiro(fixos, this.copas, p, 5.6, -2, 3.91, -0.69, 55, 1.03);
    coqueiro(fixos, this.copas, p, 7.2, 1.2, 4.24, -1.04, 76, 1.1);

    varais(fixos, halos, p, this.lampadas, this.halos);
    this.luz = quiosque(fixos, p, this.lampadas, halos, this.halos);
    cantoEsquerdo(fixos, p);
    detalhesAreia(fixos, p);

    // Objetos estáticos são fundidos em conjunto para reaproveitar a paleta.
    const cenario = funde(fixos);
    cenario.name = 'Festa • cenário estático';
    this.g.add(cenario);

    for (const copa of this.copas) this.g.add(copa.g);

    this.grupoHalos = funde(halos);
    this.grupoHalos.name = 'Lâmpadas • halos quentes';
    this.grupoHalos.traverse(o => {
      o.castShadow = false;
      o.receiveShadow = false;
      o.renderOrder = 4;
    });

    this.g.add(this.grupoHalos, this.luz);
    this.aplica(0, { hora: 0 });
  }

  aplica(t: number, e: { hora: number }): void {
    // Brisa lenta, com pequenas diferenças de fase entre as duas alturas
    // de cada copa. Nenhuma transformação depende do quadro anterior.
    for (const copa of this.copas) {
      const f = copa.fase;
      const vento =
        0.63 * sin(t * 0.79 + f) +
        0.26 * sin(t * 1.31 + f * 0.73) +
        0.11 * sin(t * 2.17 + f * 1.37);

      const brisa = copa.forca * (0.67 + 0.33 * sin(0.29 * t + f * 0.21));

      copa.g.rotation.set(
        brisa * (0.026 * vento + 0.009 * cos(t * 0.66 + f)),
        copa.forca * 0.013 * sin(t * 0.56 + copa.angulo),
        brisa * (0.036 * vento + 0.012 * sin(t * 0.91 + f * 0.61)),
      );
    }

    const ligada = e.hora > 1.4;
    const respiracao =
      1 + 0.019 * sin(t * 1.18) +
      0.009 * sin(t * 2.07 + 1.31);

    const intensidade = ligada ? respiracao : 0;

    this.lampadas.emissiveIntensity = 2.86 * intensidade;
    this.halos.opacity = 0.47 * intensidade;
    this.grupoHalos.visible = ligada;

    this.areia.emissiveIntensity = 0.295 * intensidade;

    this.luz.intensity = ligada
      ? 2.12 * (1 + 0.014 * sin(t * 1.37 + 0.61))
      : 0;
  }
}
