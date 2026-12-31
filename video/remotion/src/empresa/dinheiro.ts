// dinheiro.ts
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { clamp, grupo, malha, pinta, rnd, suave, type Vec } from './base';

const ATLAS = 2048;
const TAU = Math.PI * 2;

type V = [number, number, number, number, number];
type Ret = [number, number, number, number];

const vert = (p: Vec, u = 2016, v = 2016): V =>
  [p[0], p[1], p[2], u, v];

const tex = (p: Vec, r: Ret, u: number, v: number): V =>
  vert(p, r[0] + r[2] * u, r[1] + r[3] * v);

const mistura = (a: number, b: number, t: number): number =>
  a + (b - a) * t;

const ruido = (s: number): number => rnd(s) * 2 - 1;

// Coordenadas de modelagem em milímetros.
class Pele {
  private pos: number[] = [];
  private uv: number[] = [];
  private cores: number[] = [];
  private cor = new THREE.Color();

  get triangulos(): number {
    return this.pos.length / 9;
  }

  private ponto(p: V): void {
    this.pos.push(p[0] / 1000, p[1] / 1000, p[2] / 1000);
    this.uv.push(p[3] / ATLAS, 1 - p[4] / ATLAS);
    this.cores.push(this.cor.r, this.cor.g, this.cor.b);
  }

  tri(a: V, b: V, c: V, cor = 0xffffff): void {
    this.cor.setHex(cor);
    this.ponto(a);
    this.ponto(b);
    this.ponto(c);
  }

  q(a: V, b: V, c: V, d: V, cor = 0xffffff): void {
    this.tri(a, b, c, cor);
    this.tri(a, c, d, cor);
  }

  fecha(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.cores, 3));
    g.computeVertexNormals();
    g.computeBoundingBox();
    g.computeBoundingSphere();
    return g;
  }
}

function acabamento(mapa: THREE.CanvasTexture): THREE.MeshStandardMaterial {
  mapa.wrapS = THREE.ClampToEdgeWrapping;
  mapa.wrapT = THREE.ClampToEdgeWrapping;
  mapa.magFilter = THREE.LinearFilter;
  mapa.minFilter = THREE.LinearMipmapLinearFilter;
  mapa.generateMipmaps = true;
  mapa.anisotropy = 2;

  return new THREE.MeshStandardMaterial({
    map: mapa,
    vertexColors: true,
    color: 0xffffff,
    roughness: 0.91,
    metalness: 0,
    side: THREE.FrontSide,
  });
}

function recorte(
  c: CanvasRenderingContext2D,
  r: Ret,
  desenha: (w: number, h: number) => void,
): void {
  c.save();
  c.translate(r[0], r[1]);
  c.beginPath();
  c.rect(0, 0, r[2], r[3]);
  c.clip();
  desenha(r[2], r[3]);
  c.restore();
}

function fibras(
  c: CanvasRenderingContext2D,
  w: number,
  h: number,
  quantidade: number,
  s: number,
): void {
  c.save();
  c.lineWidth = 0.85;

  for (let i = 0; i < quantidade; i++) {
    const a = s + i * 7;
    const x = rnd(a) * w;
    const y = rnd(a + 1) * h;
    const l = 1 + rnd(a + 2) * 5;
    const ang = rnd(a + 3) * TAU;

    c.strokeStyle = rnd(a + 4) > 0.5
      ? 'rgba(255,255,246,.22)'
      : 'rgba(35,49,58,.12)';

    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(x + Math.cos(ang) * l, y + Math.sin(ang) * l);
    c.stroke();
  }

  c.restore();
}

function barras(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  s: number,
): void {
  const larguras: number[] = [];
  let total = 0;

  for (let i = 0; i < 91; i++) {
    const l = i < 4 || i > 86
      ? 1
      : 1 + Math.floor(rnd(s + i * 17) * 3.75);
    larguras.push(l);
    total += l;
  }

  c.save();
  c.fillStyle = '#20262b';
  let p = x;

  larguras.forEach((l, i) => {
    const largura = l * w / total;
    if (i % 2 === 0) {
      c.fillRect(p, y, largura, h * (i % 12 === 0 ? 1 : 0.94));
    }
    p += largura;
  });

  c.restore();
}

// -----------------------------------------------------------------------------
// Papel-moeda
// -----------------------------------------------------------------------------

const NOTA: Ret = [16, 16, 2000, 900];
const CORTE: Ret = [16, 944, 1500, 1050];
const CINTA: Ret = [1552, 944, 260, 1040];

function guiloche(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  rx: number,
  ry: number,
  fase: number,
): void {
  c.save();
  c.translate(x, y);
  c.lineWidth = 1.45;

  for (let j = 0; j < 27; j++) {
    const f = j / 26;

    c.strokeStyle = j % 4 === 0
      ? 'rgba(18,78,128,.76)'
      : 'rgba(31,111,155,.43)';

    c.beginPath();

    for (let i = 0; i <= 480; i++) {
      const a = i / 480 * TAU;
      const r = 0.46 + f * 0.44
        + Math.sin(a * 17 + fase + f * 5) * 0.067
        + Math.cos(a * 7 - f * 4) * 0.055;

      const px = Math.cos(a) * rx * r;
      const py = Math.sin(a) * ry * r;

      if (i === 0) c.moveTo(px, py);
      else c.lineTo(px, py);
    }

    c.closePath();
    c.stroke();
  }

  c.restore();
}

function desenhaNota(c: CanvasRenderingContext2D): void {
  recorte(c, NOTA, (w, h) => {
    const fundo = c.createLinearGradient(0, 0, w, h);
    fundo.addColorStop(0, '#c3deea');
    fundo.addColorStop(0.25, '#89c3df');
    fundo.addColorStop(0.5, '#c5e0e9');
    fundo.addColorStop(0.76, '#75b4d3');
    fundo.addColorStop(1, '#bddce7');
    c.fillStyle = fundo;
    c.fillRect(0, 0, w, h);

    c.fillStyle = 'rgba(241,246,226,.46)';
    c.fillRect(18, 18, w - 36, h - 36);

    c.fillStyle = '#8fc3da';
    c.fillRect(42, 42, w - 84, h - 84);

    c.save();
    c.beginPath();
    c.rect(53, 53, w - 106, h - 106);
    c.clip();

    for (let j = 0; j < 109; j++) {
      c.strokeStyle = j % 5 === 0
        ? 'rgba(238,248,237,.62)'
        : 'rgba(35,101,153,.23)';
      c.lineWidth = j % 5 === 0 ? 2 : 1.2;
      c.beginPath();

      for (let x = 0; x <= w; x += 5) {
        const y = 11 + j * 8.2
          + Math.sin(x * 0.016 + j * 0.053) * 25
          + Math.cos(x * 0.035 - j * 0.12) * 6
          + Math.sin(x * 0.004 + j * 0.4) * 12;
        if (x === 0) c.moveTo(x, y);
        else c.lineTo(x, y);
      }

      c.stroke();
    }

    for (let i = 0; i < 36; i++) {
      c.strokeStyle = 'rgba(29,87,139,.16)';
      c.lineWidth = 1.1;
      c.beginPath();
      c.moveTo(150 + i * 43, 0);
      c.bezierCurveTo(
        20 + i * 43, 280,
        480 + i * 43, 580,
        240 + i * 43, h,
      );
      c.stroke();
    }

    guiloche(c, 438, 450, 410, 339, 0.8);
    guiloche(c, 1562, 450, 410, 339, 2.7);
    guiloche(c, 1000, 450, 360, 370, 1.5);

    c.restore();

    for (let i = 0; i < 4; i++) {
      const d = [29, 42, 57, 66][i];
      c.strokeStyle = ['#316f95', '#164f7c', '#e2eee5', '#347da4'][i];
      c.lineWidth = [3, 10, 5, 2][i];
      c.strokeRect(d, d, w - 2 * d, h - 2 * d);
    }

    for (let i = 0; i < 2; i++) {
      c.save();

      if (i === 1) {
        c.translate(w, h);
        c.rotate(Math.PI);
      }

      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.font = '900 280px Poppins';
      c.lineJoin = 'round';
      c.lineWidth = 15;
      c.strokeStyle = '#c9e2e8';
      c.strokeText('100', 443, 457);
      c.fillStyle = '#154b78';
      c.fillText('100', 443, 457);

      c.lineWidth = 2;
      c.strokeStyle = 'rgba(239,245,222,.68)';
      c.strokeText('100', 443, 454);

      c.font = '900 81px Poppins';
      c.fillStyle = '#174c75';
      c.fillText('100', 156, 121);

      c.fillStyle = '#194c72';
      c.font = '700 23px "JetBrains Mono"';
      c.textAlign = 'left';
      c.fillText('07  481  036', 96, 787);

      for (let j = 0; j < 42; j++) {
        c.fillStyle = j % 3 === 0 ? '#26668e' : '#b3d9e4';
        c.fillRect(318 + j * 11, 111, 6, j % 4 === 0 ? 15 : 8);
      }

      c.strokeStyle = '#25668f';
      c.lineWidth = 2.5;
      c.beginPath();
      c.moveTo(324, 770);
      c.lineTo(731, 770);
      c.moveTo(324, 777);
      c.lineTo(731, 777);
      c.stroke();

      c.restore();
    }

    // Reserva central com impressão de baixo contraste.
    const sombra = c.createLinearGradient(768, 0, 1232, 0);
    sombra.addColorStop(0, 'rgba(25,64,82,0)');
    sombra.addColorStop(0.08, 'rgba(25,64,82,.14)');
    sombra.addColorStop(0.92, 'rgba(25,64,82,.14)');
    sombra.addColorStop(1, 'rgba(25,64,82,0)');
    c.fillStyle = sombra;
    c.fillRect(768, 0, 464, h);

    fibras(c, w, h, 7200, 8001);

    for (let i = 0; i < 95; i++) {
      const x = 8 + rnd(9910 + i * 5) * (w - 16);
      const y = i % 2 ? 12 : h - 16;
      c.fillStyle = 'rgba(244,242,218,.38)';
      c.fillRect(x, y, 2 + rnd(9911 + i * 5) * 23, 2);
    }
  });
}

function desenhaCorte(c: CanvasRenderingContext2D): void {
  recorte(c, CORTE, (w, h) => {
    c.fillStyle = '#9bb7c3';
    c.fillRect(0, 0, w, h);

    const paleta = [
      '#bfd4d9', '#a7c2ce', '#cbdcdd', '#b4ced6',
      '#9dbbc9', '#c5d6d5', '#b0cad3', '#cedddd',
    ];

    for (let i = 0; i < 100; i++) {
      const y = i * h / 100;
      const esp = h / 100;
      const s = 12000 + i * 13;

      c.fillStyle = paleta[Math.floor(rnd(s) * 7.999)];
      c.fillRect(0, y, w, esp + 0.4);

      c.fillStyle = `rgba(31,67,89,${0.15 + rnd(s + 1) * 0.35})`;
      c.fillRect(0, y, w, 1.5 + rnd(s + 2) * 1.7);

      c.fillStyle = 'rgba(246,246,224,.38)';
      c.fillRect(0, y + 3.5, w, 1.2);

      c.fillStyle = `rgba(36,103,147,${0.11 + rnd(s + 3) * 0.27})`;
      c.fillRect(
        rnd(s + 4) * w * 0.65,
        y + 4,
        w * (0.12 + rnd(s + 5) * 0.42),
        2.1,
      );

      if (i % 7 === 0 || i % 13 === 0) {
        c.fillStyle = 'rgba(27,57,74,.25)';
        c.fillRect(0, y, w, 3.4);
      }
    }

    const luz = c.createLinearGradient(0, 0, w, 0);
    luz.addColorStop(0, 'rgba(30,64,80,.19)');
    luz.addColorStop(0.15, 'rgba(47,75,88,0)');
    luz.addColorStop(0.8, 'rgba(255,249,227,.04)');
    luz.addColorStop(1, 'rgba(27,52,72,.14)');
    c.fillStyle = luz;
    c.fillRect(0, 0, w, h);

    fibras(c, w, h, 2300, 17000);
  });
}

function desenhaCinta(c: CanvasRenderingContext2D): void {
  recorte(c, CINTA, (w, h) => {
    const fundo = c.createLinearGradient(0, 0, w, 0);
    fundo.addColorStop(0, '#b79b64');
    fundo.addColorStop(0.07, '#dfca94');
    fundo.addColorStop(0.5, '#ecdbab');
    fundo.addColorStop(0.93, '#e2cb94');
    fundo.addColorStop(1, '#b59a68');
    c.fillStyle = fundo;
    c.fillRect(0, 0, w, h);

    for (const x of [13, 21, w - 21, w - 13]) {
      c.fillStyle = '#8a663d';
      c.fillRect(x, 0, 2.4, h);
    }

    for (let i = 0; i < 125; i++) {
      c.fillStyle = 'rgba(128,91,49,.18)';
      c.fillRect(29, i * 8.5, 4, 4);
      c.fillRect(w - 33, i * 8.5, 4, 4);
    }

    // O percurso começa na dobra inferior da frente.
    const v = (mm: number): number => h - mm / 270 * h;

    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillStyle = '#70502e';
    c.font = '900 67px Poppins';
    c.fillText('100', w / 2, v(30));

    c.strokeStyle = '#947044';
    c.lineWidth = 3;
    c.strokeRect(40, v(119), w - 80, v(62) - v(119));

    c.fillStyle = '#6d5032';
    c.font = '900 68px Poppins';
    c.fillText('100', w / 2, v(98));
    c.font = '700 25px "JetBrains Mono"';
    c.fillText('× 100', w / 2, v(78));

    c.lineWidth = 1.6;
    c.beginPath();
    c.moveTo(56, v(87));
    c.lineTo(w - 56, v(87));
    c.stroke();

    for (const mm of [45, 135, 180, 269]) {
      c.fillStyle = 'rgba(110,77,39,.21)';
      c.fillRect(0, v(mm) - 2, w, 4);
      c.fillStyle = 'rgba(255,247,210,.45)';
      c.fillRect(0, v(mm) + 2, w, 2);
    }

    c.fillStyle = 'rgba(120,78,35,.36)';
    c.fillRect(0, v(14.05), w, 4);
    c.fillStyle = 'rgba(255,249,222,.55)';
    c.fillRect(0, v(14.05) - 2, w, 2);

    c.save();
    c.translate(w / 2, v(157));
    c.rotate(Math.PI);
    c.fillStyle = '#86643c';
    c.font = '900 48px Poppins';
    c.fillText('100', 0, 0);
    c.restore();

    fibras(c, w, h, 1900, 21000);
  });
}

let papelMoeda: THREE.MeshStandardMaterial | undefined;

function materialDinheiro(): THREE.MeshStandardMaterial {
  if (!papelMoeda) {
    papelMoeda = acabamento(pinta(ATLAS, ATLAS, c => {
      c.fillStyle = '#c2d6da';
      c.fillRect(0, 0, ATLAS, ATLAS);
      desenhaNota(c);
      desenhaCorte(c);
      desenhaCinta(c);
      c.fillStyle = '#ffffff';
      c.fillRect(1960, 1960, 88, 88);
    }));
  }
  return papelMoeda;
}

const ALTURAS = [0.85, 6, 13.6, 14.05, 24, 32.5, 41, 43.6, 44.05];
const FOLHAS = [0, 12, 29, 30, 54, 75, 93, 99, 100];

const geometriasMaco: Array<THREE.BufferGeometry | undefined> = [];

function geometriaMaco(n: number): THREE.BufferGeometry {
  const existente = geometriasMaco[n];
  if (existente) return existente;

  const papel = new Pele();
  const faixa = new Pele();
  const s = 25000 + n * 503;
  const centro = ruido(s + 1) * 1.9;
  const inclinacao = ruido(s + 2) * 0.018;

  const limite = (lado: number, z: number): number =>
    centro + lado * 18 + inclinacao * z;

  const impresso = (p: Vec): V =>
    tex(p, NOTA, (p[0] + 100) / 200, (p[2] + 45) / 90);

  for (const lado of [1, -1]) {
    const a = s + (lado === 1 ? 30 : 220);
    const fileiras: Vec[][] = [];
    const ponta = rnd(a) < 0.5 ? 1 : -1;
    const levanta = 0.65 + rnd(a + 1) * 1.7;

    for (let j = 0; j < ALTURAS.length; j++) {
      const b = a + 11 + j * 17;
      const solta = j === 3 || j === 8;
      const comprimento = j === 3
        ? 100
        : 98.45 + ruido(b) * 0.8 + (solta ? 0.45 : 0);

      const desvio = ruido(b + 1) * (solta ? 1.25 : 0.62);
      const frente = 43.45 + desvio + ruido(b + 2) * 0.22;
      const fundo = -43.45 + desvio + ruido(b + 3) * 0.22;
      const gastoF = 2.2 + rnd(b + 4) * 2.5;
      const gastoT = 2.1 + rnd(b + 5) * 2.3;

      const perfil: [number, number][] = [
        [18, 43.45],
        [57 + ruido(b + 6) * 1.4, 43.55 + desvio * 0.53],
        [comprimento - gastoF, frente],
        [comprimento - gastoF * 0.3, frente - gastoF * 0.29],
        [comprimento, frente - gastoF],
        [comprimento, fundo + gastoT],
        [comprimento - gastoT * 0.31, fundo + gastoT * 0.28],
        [comprimento - gastoT, fundo],
        [57 + ruido(b + 7) * 1.4, -43.55 + desvio * 0.53],
        [18, -43.45],
      ];

      const linha: Vec[] = perfil.map(([x, z], i): Vec => {
        const raiz = i === 0 || i === 9;
        const meio = i === 1 || i === 8;
        const f = raiz ? 0 : meio ? 0.55 : 1;
        const pontaF = Math.max(0, z * ponta / 45);
        let y = ALTURAS[j];

        if (!raiz) {
          const arco = Math.sin(j / 8 * Math.PI);
          y += f * (
            ruido(b + 8) * 0.13 * arco
            + z / 45 * ruido(a + 7) * 0.12
          );

          if (j === 0) {
            y = meio ? 0.05 : 0.19 + rnd(a + i * 13) * 0.24;
          } else if (j === 8) {
            y = meio
              ? 44.58 + ruido(a + 9) * 0.12
              : 44.25 + pontaF * 0.75;
          } else if (j === 7) {
            y = meio ? 44.12 : 43.78 - pontaF * levanta;
          } else if (j === 6 && !meio) {
            y = 40.55 - pontaF * 0.37;
          }
        }

        const zz = z * lado;
        const xx = raiz ? limite(lado, zz) : x * lado;
        return [xx, y, zz];
      });

      fileiras.push(linha);
    }

    // A folha de cima se separa do restante a partir do meio.
    const solta: Vec[] = fileiras[8].map((p, i): Vec => {
      if (i < 2 || i > 7) return fileiras[7][i];
      return [p[0], p[1] - 0.39, p[2]];
    });

    const lateral = (p: Vec, i: number, folha: number): V => {
      const u = [0, 0.17, 0.34, 0.357, 0.375, 0.625, 0.643, 0.66, 0.83, 1][i];
      return tex(p, CORTE, u, 1 - folha / 100);
    };

    for (let j = 0; j < 8; j++) {
      const baixo = j === 7 ? solta : fileiras[j];
      const alto = fileiras[j + 1];

      for (let i = 0; i < 9; i++) {
        const cor = i === 4
          ? 0xdce5e8
          : i === 3 || i === 5
            ? 0xebeeeb
            : 0xffffff;

        papel.q(
          lateral(baixo[i], i, FOLHAS[j]),
          lateral(baixo[i + 1], i + 1, FOLHAS[j]),
          lateral(alto[i + 1], i + 1, FOLHAS[j + 1]),
          lateral(alto[i], i, FOLHAS[j + 1]),
          cor,
        );
      }
    }

    const tampa = (
      linha: Vec[],
      inicio: number,
      paraCima: boolean,
      cor: number,
    ): void => {
      for (let i = inicio; i < 4; i++) {
        const a0 = impresso(linha[i]);
        const a1 = impresso(linha[i + 1]);
        const b1 = impresso(linha[8 - i]);
        const b0 = impresso(linha[9 - i]);

        if (paraCima) papel.q(a0, a1, b1, b0, cor);
        else papel.q(b0, b1, a1, a0, cor);
      }
    };

    tampa(fileiras[0], 0, false, 0xdce6e5);
    tampa(fileiras[8], 0, true, 0xffffff);
    tampa(fileiras[7], 1, true, 0xb9cdd5);
    tampa(solta, 1, false, 0xdce7e9);
  }

  // A cinta ocupa o miolo do maço e compartilha suas bordas.
  type Dobra = {
    z: number;
    y: number;
    zi: number;
    yi: number;
    t: number;
  };

  const dobras: Dobra[] = [];
  const exterior: [number, number][] = [
    [44.38, 0.9],
    [44.38, 6],
    [44.38, 13.6],
    [45, 14.05],
    [45, 24],
    [45, 32.5],
    [45, 41],
    [44.94, 43.55],
    [44.45, 44.25],
  ];

  for (let j = 0; j < 9; j++) {
    dobras.push({
      z: exterior[j][0],
      y: exterior[j][1],
      zi: 43.45,
      yi: ALTURAS[j],
      t: exterior[j][1],
    });
  }

  dobras.push(
    { z: 43.4, y: 45, zi: 43.45, yi: 44.05, t: 46.6 },
    { z: -43.4, y: 45, zi: -43.45, yi: 44.05, t: 133.4 },
  );

  for (let j = 8; j >= 0; j--) {
    dobras.push({
      z: j === 8 ? -44.45 : j === 7 ? -44.94 : -45,
      y: exterior[j][1],
      zi: -43.45,
      yi: ALTURAS[j],
      t: 180 - exterior[j][1],
    });
  }

  dobras.push(
    { z: -43.4, y: 0, zi: -43.45, yi: 0.85, t: 181.6 },
    { z: 43.4, y: 0, zi: 43.45, yi: 0.85, t: 268.4 },
  );

  const fora = (d: Dobra, lado: number, t = d.t): V =>
    tex(
      [limite(lado, d.z), d.y, d.z],
      CINTA,
      (lado + 1) / 2,
      1 - t / 270,
    );

  const dentro = (d: Dobra, lado: number): V =>
    vert([limite(lado, d.zi), d.yi, d.zi]);

  for (let i = 0; i < dobras.length; i++) {
    const d = dobras[i];
    const e = dobras[(i + 1) % dobras.length];
    const t = i === dobras.length - 1 ? 270 : e.t;

    faixa.q(
      fora(d, -1),
      fora(d, 1),
      fora(e, 1, t),
      fora(e, -1, t),
      i === 2 ? 0xc5a772 : 0xffffff,
    );

    for (const lado of [-1, 1]) {
      const a0 = dentro(d, lado);
      const a1 = dentro(e, lado);
      const b0 = vert([limite(lado, d.z), d.y, d.z]);
      const b1 = vert([limite(lado, e.z), e.y, e.z]);
      const cor = i === 2 ? 0x957645 : 0xcab17a;

      if (d.zi === e.zi && d.yi === e.yi) {
        if (lado === 1) faixa.tri(a0, b1, b0, cor);
        else faixa.tri(a0, b0, b1, cor);
      } else if (lado === 1) {
        faixa.q(a0, a1, b1, b0, cor);
      } else {
        faixa.q(a0, b0, b1, a1, cor);
      }
    }
  }

  // 344 triângulos de papel e 124 de cinta.
  const partes = [papel.fecha(), faixa.fecha()];
  const g = mergeGeometries(partes, false);

  for (const parte of partes) parte.dispose();

  if (!g) throw new Error('Falha ao unir o maço.');

  g.computeBoundingBox();
  g.computeBoundingSphere();
  geometriasMaco[n] = g;
  return g;
}

/** Maço com a base em y = 0 e seis variações determinísticas. */
export const tijolo = (n = 0): THREE.Group => {
  const variacao = ((Math.floor(n) % 6) + 6) % 6;
  return grupo(malha(geometriaMaco(variacao), materialDinheiro()));
};

// -----------------------------------------------------------------------------
// Montanha
// -----------------------------------------------------------------------------

type Pacote = {
  p: Vec;
  r: number;
  rx: number;
  rz: number;
  sy: number;
  ajuste: number;
  variacao: number;
  indice: number;
};

function separacao(a: Pacote, b: Pacote): number {
  const dx = b.p[0] - a.p[0];
  const dz = b.p[2] - a.p[2];

  const projecao = (angulo: number): number => {
    const x = Math.cos(angulo);
    const z = -Math.sin(angulo);

    const raio = (r: number): number => {
      const d = r - angulo;
      return Math.abs(Math.cos(d)) * 0.1
        + Math.abs(Math.sin(d)) * 0.045;
    };

    return Math.abs(dx * x + dz * z) / (raio(a.r) + raio(b.r));
  };

  return Math.max(
    projecao(a.r),
    projecao(a.r + Math.PI / 2),
    projecao(b.r),
    projecao(b.r + Math.PI / 2),
  );
}

/** n maços já caíram no lugar, incluindo a fração em queda. */
export class Montanha {
  g = new THREE.Group();

  private T: Pacote[] = [];
  private lotes: Array<THREE.InstancedMesh | undefined> = [];
  private auxiliar = new THREE.Object3D();

  constructor(total = 150) {
    const quantidades = [0, 0, 0, 0, 0, 0];

    let i = 0;

    for (let y = 0; i < total; y++) {
      const nx = Math.max(2, 9 - y);
      const nz = Math.max(1, 5 - Math.floor(y / 2));
      const inicio = i;

      for (let z = 0; z < nz && i < total; z++) {
        for (let x = 0; x < nx && i < total; x++, i++) {
          const variacao = (i * 5 + y * 3 + z) % 6;

          const p: Pacote = {
            p: [
              (x - (nx - 1) / 2) * 0.215 + (rnd(i) - 0.5) * 0.02,
              y * 0.046,
              (z - (nz - 1) / 2) * 0.105 + (rnd(i + 5) - 0.5) * 0.012,
            ],
            r: (rnd(i + 9) - 0.5) * 0.12,
            rx: y === 0 ? 0 : ruido(31000 + i * 7) * 0.0033,
            rz: y === 0 ? 0 : ruido(31001 + i * 7) * 0.0019,
            sy: (46.32 + ruido(31002 + i * 7) * 0.17) / 45,
            ajuste: 1,
            variacao,
            indice: quantidades[variacao]++,
          };

          // Ajusta o papel nas colisões locais sem mover os centros.
          for (let j = inicio; j < i; j++) {
            const vizinho = this.T[j];

            if (
              Math.abs(vizinho.p[0] - p.p[0]) > 0.23 ||
              Math.abs(vizinho.p[2] - p.p[2]) > 0.13
            ) continue;

            const f = separacao(vizinho, p);

            if (f < 1.002) {
              const escala = Math.max(0.9, f * 0.998);
              p.ajuste = Math.min(p.ajuste, escala);
              vizinho.ajuste = Math.min(vizinho.ajuste, escala);
            }
          }

          this.T.push(p);
        }
      }
    }

    for (let v = 0; v < 6; v++) {
      if (quantidades[v] === 0) continue;

      const lote = new THREE.InstancedMesh(
        geometriaMaco(v),
        materialDinheiro(),
        quantidades[v],
      );

      lote.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      lote.castShadow = true;
      lote.receiveShadow = true;

      this.lotes[v] = lote;
      this.g.add(lote);
    }

    this.aplica(this.T.length);

    for (const lote of this.lotes) {
      if (!lote) continue;

      lote.computeBoundingSphere();

      // Inclui toda a trajetória da queda no volume de descarte.
      if (lote.boundingSphere) lote.boundingSphere.radius += 0.8;
    }
  }

  aplica(n: number): void {
    const quantidades = [0, 0, 0, 0, 0, 0];
    const o = this.auxiliar;

    this.T.forEach((p, i) => {
      const e = clamp(n - i, 0, 1);
      if (e <= 0) return;

      const lote = this.lotes[p.variacao];
      if (!lote) return;

      const k = 1 - (1 - e) ** 2;
      const queda = 1 - k;

      o.position.set(
        p.p[0],
        p.p[1] + queda * 0.55,
        p.p[2],
      );

      o.rotation.set(
        p.rx * k,
        p.r + queda * 0.7,
        p.rz * k,
        'YXZ',
      );

      o.scale.set(p.ajuste, p.sy, p.ajuste);
      o.updateMatrix();

      lote.setMatrixAt(p.indice, o.matrix);
      quantidades[p.variacao]++;
    });

    this.lotes.forEach((lote, v) => {
      if (!lote) return;
      lote.count = quantidades[v];
      lote.visible = lote.count > 0;
      lote.instanceMatrix.needsUpdate = true;
    });
  }

  get total(): number {
    return this.T.length;
  }
}

// -----------------------------------------------------------------------------
// Impressos de cobrança
// -----------------------------------------------------------------------------

const BOLETO: Ret = [16, 16, 704, 1000];
const ENVELOPE: Ret = [752, 16, 704, 1000];
const PAPEL: Ret = [1488, 16, 544, 1000];
const COBRANCA: Ret = [16, 1056, 1200, 380];
const AVISO: Ret = [16, 1464, 1200, 380];
const ARQUIVO: Ret = [1248, 1056, 784, 512];
const INDICE: Ret = [1248, 1600, 704, 252];

function carimbo(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  ang: number,
  s: number,
): void {
  c.save();
  c.translate(x, y);
  c.rotate(ang);

  c.strokeStyle = '#b52530';
  c.lineWidth = Math.max(4, h * 0.055);
  c.strokeRect(-w / 2, -h / 2, w, h);
  c.lineWidth = Math.max(1.5, h * 0.015);
  c.strokeRect(-w / 2 + 9, -h / 2 + 9, w - 18, h - 18);

  c.fillStyle = '#b51e2d';
  c.font = `900 ${h * 0.61}px Poppins`;
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  c.fillText('VENCIDO', 0, h * 0.035, w * 0.91);

  for (let i = 0; i < 145; i++) {
    c.fillStyle = 'rgba(248,237,214,.33)';
    c.fillRect(
      ruido(s + i * 3) * w * 0.5,
      ruido(s + i * 3 + 1) * h * 0.5,
      1 + rnd(s + i * 3 + 2) * 5,
      1.5,
    );
  }

  c.restore();
}

function topoBoleto(c: CanvasRenderingContext2D): void {
  recorte(c, BOLETO, (w, h) => {
    const fundo = c.createLinearGradient(0, 0, w, h);
    fundo.addColorStop(0, '#f5f2e7');
    fundo.addColorStop(1, '#e3ddc9');
    c.fillStyle = fundo;
    c.fillRect(0, 0, w, h);

    c.fillStyle = '#344954';
    c.fillRect(30, 37, w - 60, 121);

    c.fillStyle = '#f1ebdb';
    c.textAlign = 'left';
    c.font = '900 78px Poppins';
    c.fillText('BOLETO', 52, 129);

    c.fillStyle = '#45565b';
    c.font = '700 22px "JetBrains Mono"';
    c.fillText('COBRANÇA', 43, 201);
    c.fillText('0038  1260  74', 402, 201);

    c.strokeStyle = '#78817e';
    c.lineWidth = 2.6;

    for (let j = 0; j < 5; j++) {
      const y = 226 + j * 73;
      c.strokeRect(40, y, w - 80, 73);
      c.fillStyle = '#87877c';
      c.fillRect(53, y + 11, 100 + rnd(35000 + j) * 98, 7);

      c.fillStyle = '#47545a';
      c.fillRect(53, y + 36, 200 + rnd(35010 + j) * 161, 12);

      if (j < 3) {
        c.fillStyle = '#b5b4a9';
        c.fillRect(440, y, 2, 73);
        c.fillStyle = '#63716f';
        c.fillRect(460, y + 36, 132, 12);
      }
    }

    c.setLineDash([11, 9]);
    c.beginPath();
    c.moveTo(24, 627);
    c.lineTo(w - 24, 627);
    c.stroke();
    c.setLineDash([]);

    c.fillStyle = '#525b5c';
    c.font = '700 21px "JetBrains Mono"';
    c.fillText('PARCELA  04 / 12', 43, 677);

    carimbo(c, 356, 686, 535, 143, -0.14, 36000);
    barras(c, 46, 811, 612, 105, 37000);

    c.textAlign = 'center';
    c.fillStyle = '#383e40';
    c.font = '700 18px "JetBrains Mono"';
    c.fillText('03814  27605  48190  56207  94136', w / 2, 945);

    fibras(c, w, h, 2600, 38000);
  });
}

function topoEnvelope(c: CanvasRenderingContext2D): void {
  recorte(c, ENVELOPE, (w, h) => {
    const fundo = c.createLinearGradient(0, 0, w, h);
    fundo.addColorStop(0, '#dfc8a4');
    fundo.addColorStop(0.57, '#ecd9b9');
    fundo.addColorStop(1, '#cdb38c');

    c.fillStyle = fundo;
    c.fillRect(0, 0, w, h);

    c.strokeStyle = 'rgba(98,69,44,.35)';
    c.lineWidth = 4;
    c.beginPath();
    c.moveTo(0, h);
    c.lineTo(w / 2, 528);
    c.lineTo(w, h);
    c.stroke();

    c.fillStyle = '#ddc298';
    c.beginPath();
    c.moveTo(0, 0);
    c.lineTo(w, 0);
    c.lineTo(w, 132);
    c.lineTo(w / 2 + 25, 432);
    c.quadraticCurveTo(w / 2, 451, w / 2 - 25, 432);
    c.lineTo(0, 132);
    c.closePath();
    c.fill();

    c.strokeStyle = 'rgba(104,72,45,.46)';
    c.lineWidth = 5;
    c.stroke();

    c.fillStyle = '#f0e9d6';
    c.fillRect(73, 473, 558, 323);

    c.fillStyle = '#4a4b43';
    c.font = '800 48px Poppins';
    c.fillText('COBRANÇA', 100, 549);

    c.fillStyle = '#868574';
    for (let i = 0; i < 3; i++) {
      c.fillRect(100, 570 + i * 24, 256 + rnd(39000 + i) * 145, 8);
    }

    carimbo(c, 355, 709, 456, 112, -0.09, 40000);
    barras(c, 111, 854, 482, 73, 41000);
    fibras(c, w, h, 3700, 42000);
  });
}

function bordasPapel(c: CanvasRenderingContext2D): void {
  recorte(c, PAPEL, (w, h) => {
    c.fillStyle = '#ded7c6';
    c.fillRect(0, 0, w, h);

    const cores = [
      '#e6dfce', '#f2ecdf', '#d5d1c5', '#e1dbcb',
      '#f0eadb', '#dcd5c4', '#ebe4d4',
    ];

    let y = 0;
    let i = 0;

    while (y < h) {
      const s = 47000 + i * 13;
      const esp = 3.7 + rnd(s) * 5.5;

      c.fillStyle = cores[Math.floor(rnd(s + 1) * 6.999)];
      c.fillRect(0, y, w, esp + 1);

      c.fillStyle = `rgba(66,56,47,${0.12 + rnd(s + 2) * 0.28})`;
      c.fillRect(0, y, w, 1 + rnd(s + 3));

      c.fillStyle = 'rgba(255,254,237,.42)';
      c.fillRect(0, y + 2.1, w, 0.9);

      if (i % 11 === 0) {
        c.fillStyle = 'rgba(64,53,44,.27)';
        c.fillRect(0, y, w, 3.6);
      }

      if (i % 17 === 0) {
        c.fillStyle = 'rgba(138,97,56,.23)';
        c.fillRect(0, y + 2, w, 4);
      }

      y += esp;
      i++;
    }

    const g = c.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, 'rgba(55,46,40,.26)');
    g.addColorStop(0.045, 'rgba(55,46,40,0)');
    g.addColorStop(0.935, 'rgba(55,46,40,0)');
    g.addColorStop(1, 'rgba(55,46,40,.3)');
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);

    fibras(c, w, h, 1200, 50000);
  });
}

function frenteCobranca(
  c: CanvasRenderingContext2D,
  r: Ret,
  aviso: boolean,
): void {
  recorte(c, r, (w, h) => {
    c.fillStyle = aviso ? '#ead5ae' : '#f2ecdc';
    c.fillRect(0, 0, w, h);

    const tom = aviso ? '#694c38' : '#374d57';
    c.fillStyle = tom;
    c.fillRect(0, 0, w, 20);
    c.fillRect(0, h - 12, w, 12);

    c.font = '800 36px Poppins';
    c.textAlign = 'left';
    c.fillText(aviso ? 'AVISO DE COBRANÇA' : 'BOLETO', 35, 75);

    c.font = '700 23px "JetBrains Mono"';
    c.textAlign = 'right';
    c.fillText(aviso ? '02 / 06' : '0093  4812', w - 37, 70);

    c.fillStyle = aviso ? '#b99c73' : '#a6ada5';
    c.fillRect(29, 91, w - 58, 3);

    if (aviso) {
      barras(c, 41, 143, 390, 137, 51000);
      carimbo(c, 800, 210, 666, 170, -0.075, 52000);
    } else {
      carimbo(c, 385, 214, 660, 173, -0.085, 53000);
      barras(c, 771, 137, 384, 142, 54000);
    }

    c.font = '700 20px "JetBrains Mono"';
    c.textAlign = 'left';
    c.fillStyle = tom;
    c.fillText('03814  27605  48190  56207', 35, 344);

    c.fillStyle = 'rgba(64,54,41,.23)';
    c.fillRect(0, 29, w, 3);
    c.fillStyle = 'rgba(255,255,242,.7)';
    c.fillRect(0, 33, w, 2);

    fibras(c, w, h, 1500, aviso ? 55000 : 56000);
  });
}

function frenteArquivo(c: CanvasRenderingContext2D): void {
  recorte(c, ARQUIVO, (w, h) => {
    c.fillStyle = '#558180';
    c.fillRect(0, 0, w, h);

    c.fillStyle = '#355e61';
    c.fillRect(0, 0, w, 22);
    c.fillRect(0, h - 22, w, 22);

    c.fillStyle = '#8ba8a0';
    c.fillRect(0, 24, w, 5);
    c.fillRect(0, h - 29, w, 5);

    c.fillStyle = '#e7e0cc';
    c.fillRect(62, 67, w - 124, h - 134);
    c.strokeStyle = '#b9b8a3';
    c.lineWidth = 7;
    c.strokeRect(62, 67, w - 124, h - 134);

    c.fillStyle = '#34484c';
    c.font = '800 36px Poppins';
    c.fillText('COBRANÇA', 92, 126);

    carimbo(c, 392, 224, 558, 134, -0.055, 57000);
    barras(c, 118, 325, w - 236, 76, 58000);

    c.fillStyle = '#bbb9a6';

    for (const x of [28, w - 28]) {
      c.beginPath();
      c.arc(x, h / 2, 15, 0, TAU);
      c.fill();
      c.fillStyle = '#34464a';
      c.beginPath();
      c.arc(x, h / 2, 8, 0, TAU);
      c.fill();
      c.fillStyle = '#bbb9a6';
    }

    fibras(c, w, h, 1800, 59000);
  });

  recorte(c, INDICE, (w, h) => {
    c.fillStyle = '#cfaa68';
    c.fillRect(0, 0, w, h);
    c.fillStyle = '#e8d8ab';
    c.fillRect(23, 20, w - 46, h - 40);

    c.fillStyle = '#5c503b';
    c.font = '900 77px Poppins';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('PENDENTE', w / 2, h / 2, w - 80);

    fibras(c, w, h, 600, 61000);
  });
}

let impressos: THREE.MeshStandardMaterial | undefined;

function materialBoletos(): THREE.MeshStandardMaterial {
  if (!impressos) {
    impressos = acabamento(pinta(ATLAS, ATLAS, c => {
      c.fillStyle = '#e2daca';
      c.fillRect(0, 0, ATLAS, ATLAS);

      topoBoleto(c);
      topoEnvelope(c);
      bordasPapel(c);
      frenteCobranca(c, COBRANCA, false);
      frenteCobranca(c, AVISO, true);
      frenteArquivo(c);

      c.fillStyle = '#ffffff';
      c.fillRect(1960, 1960, 88, 88);
    }));
  }

  return impressos;
}

// -----------------------------------------------------------------------------
// Volumes das torres
// -----------------------------------------------------------------------------

type Bloco = {
  h: number;
  s: number;
  tipo: number;
  largura: number;
  fundo: number;
  lado: number;
  elastico: boolean;
  cor: number;
};

function dobraFrontal(p: Pele, b: Bloco): void {
  const { h, s, fundo, tipo } = b;
  const r = tipo === 2 ? ARQUIVO : tipo === 1 ? AVISO : COBRANCA;

  const centro = ruido(s + 44) * 5;
  const meia = tipo === 2 ? 76 : 78;
  const inclinacao = ruido(s + 45) * Math.min(2.3, h * 0.027);

  const perfil: [number, number, number][] = [
    [0.255, 8.3, 1],
    [0.37, 6.2, 0.84],
    [0.94, 5.2, 0.075],
    [1, 0, 0],
  ];

  const ponto = (i: number, lado: number, interno: boolean): V => {
    const [y, z, v] = perfil[i];
    const k = i === 3 ? 0 : 1;

    return tex([
      centro + lado * (meia - (i === 0 ? 2 : 0)),
      h * y + inclinacao * lado * k - (interno ? Math.min(0.48, h * 0.008) : 0),
      fundo + z - (interno && i !== 3 ? 0.55 : 0),
    ], r, (lado + 1) / 2, v);
  };

  for (let i = 0; i < 3; i++) {
    const a = ponto(i, -1, false);
    const d = ponto(i, 1, false);
    const e = ponto(i + 1, 1, false);
    const f = ponto(i + 1, -1, false);

    const ai = ponto(i, -1, true);
    const di = ponto(i, 1, true);
    const ei = ponto(i + 1, 1, true);
    const fi = ponto(i + 1, -1, true);

    p.q(a, d, e, f);
    p.q(ai, fi, ei, di, 0xd5cbb8);
    p.q(a, f, fi, ai, 0xd9cdb6);
    p.q(d, di, ei, e, 0xe9ddc6);

    if (i === 0) p.q(a, ai, di, d, 0xc1b69f);
  }
}

function folhaEscapando(
  p: Pele,
  b: Bloco,
  lado: number,
  nivel: number,
  aba: boolean,
  s: number,
): void {
  const { h, largura } = b;
  const comprimento = aba ? 22 : 13 + rnd(s) * 16;
  const metade = aba ? 42 : 80 + rnd(s + 1) * 36;
  const centro = aba ? -56 : ruido(s + 2) * 13;
  const altura = h * nivel;
  const esp = aba ? Math.min(1.8, h * 0.018) : Math.min(0.62, h * 0.009);
  const curva = Math.min(h * 0.054, 2.3 + rnd(s + 3) * 3.2);
  const tom = aba ? 0xd1ad72 : 0xe8e2d3;
  const r = aba ? INDICE : BOLETO;

  const ponto = (i: number, z: number, baixo: boolean): V => {
    const t = [0, 0.74, 1][i];
    const recuo = i === 2 ? (aba ? 6.5 : 3.3) : 0;
    const x = largura + mistura(-1.6, comprimento, t)
      + z * t * ruido(s + 4) * 2.5;

    return tex([
      x * lado,
      altura - curva * t * t
        + (aba ? 0 : z * t * 0.7)
        - (baixo ? esp : 0),
      (centro + z * (metade - recuo)) * lado,
    ], r, (z + 1) / 2, aba ? 1 - t : 0.62 + t * 0.27);
  };

  for (let i = 0; i < 2; i++) {
    const a = ponto(i, -1, false);
    const d = ponto(i, 1, false);
    const e = ponto(i + 1, 1, false);
    const f = ponto(i + 1, -1, false);

    const ai = ponto(i, -1, true);
    const di = ponto(i, 1, true);
    const ei = ponto(i + 1, 1, true);
    const fi = ponto(i + 1, -1, true);

    p.q(a, d, e, f);
    p.q(ai, fi, ei, di, 0xddd3bf);
    p.q(a, f, fi, ai, tom);
    p.q(d, di, ei, e, tom);

    if (i === 1) p.q(e, ei, fi, f, tom);
  }
}

function elasticoFrontal(
  p: Pele,
  b: Bloco,
  frente: number,
  x0: number,
  x1: number,
): void {
  const { fundo, h, cor } = b;

  const perfil: [number, number][] = [
    [0, 0],
    [0.042, 5],
    [0.958, 5],
    [1, 0],
  ];

  const ponto = (i: number, lado: number): V => {
    const [y, z] = perfil[i];
    const centro = (x0 + x1) / 2;
    const meia = (x1 - x0) / 2;

    return vert([
      centro + lado * meia * frente,
      y * h,
      (fundo + z) * frente,
    ]);
  };

  for (let i = 0; i < 3; i++) {
    p.q(
      ponto(i, -1),
      ponto(i, 1),
      ponto(i + 1, 1),
      ponto(i + 1, -1),
      cor,
    );
  }

  p.q(ponto(0, 1), ponto(3, 1), ponto(2, 1), ponto(1, 1), 0x80512e);
  p.q(ponto(0, -1), ponto(1, -1), ponto(2, -1), ponto(3, -1), 0x9b643a);
}

function gancho(
  p: Pele,
  b: Bloco,
  lado: number,
  frente: number,
): void {
  const x0 = b.largura - 1;
  const x1 = b.largura + 10.5;
  const z = (b.fundo - 13) * frente * lado;
  const y = b.h * 0.845;
  const t = Math.min(2.5, b.h * 0.024);

  const ponto = (x: number, dy: number, dz: number): V =>
    vert([x * lado, y + dy, (z + dz) * lado]);

  const a = ponto(x0, 0, 3);
  const d = ponto(x1, 0, 3);
  const e = ponto(x1, t, 3);
  const f = ponto(x0, t, 3);

  const a1 = ponto(x0, 0, -3);
  const d1 = ponto(x1, 0, -3);
  const e1 = ponto(x1, t, -3);
  const f1 = ponto(x0, t, -3);

  p.q(a, d, e, f, 0x718182);
  p.q(d1, a1, f1, e1, 0x596b6d);
  p.q(f, e, e1, f1, 0xb1bcaf);
  p.q(a1, d1, d, a, 0x48585a);
  p.q(d, d1, e1, e, 0x96a5a1);
}

function blocoDivida(
  h: number,
  torre: number,
  k: number,
  limite: number,
): THREE.BufferGeometry {
  const s = 70000 + torre * 7919 + k * 173;
  const tipo = (k + torre * 2) % 3;

  const b: Bloco = {
    h,
    s,
    tipo,
    largura: 104 + ruido(s + 10) * 2.5,
    fundo: 147 + ruido(s + 11) * 2,
    lado: rnd(s + 12) > 0.5 ? 1 : -1,
    elastico: tipo !== 2 && (k + torre) % 4 !== 1,
    cor: rnd(s + 13) > 0.48 ? 0xb66a39 : 0xb89a5d,
  };

  const p = new Pele();
  const { largura, fundo } = b;

  dobraFrontal(p, b);

  folhaEscapando(
    p, b, b.lado,
    tipo === 2 ? 0.82 : 0.48 + ruido(s + 14) * 0.16,
    tipo === 2, s + 20,
  );

  const reservaElastico = b.elastico ? 24 : 0;

  if (tipo === 2 && p.triangulos + 40 + 28 <= limite) {
    for (const lado of [-1, 1]) {
      for (const frente of [-1, 1]) {
        gancho(p, b, lado, frente);
      }
    }
  }

  if (p.triangulos + reservaElastico + 18 + 60 <= limite) {
    folhaEscapando(
      p, b, -b.lado,
      0.28 + rnd(s + 15) * 0.14,
      false, s + 50,
    );
  }

  if (p.triangulos + reservaElastico + 18 + 108 <= limite) {
    folhaEscapando(
      p, b, b.lado,
      0.66 + rnd(s + 16) * 0.08,
      false, s + 80,
    );
  }

  const segmentos = Math.max(1, Math.min(
    8,
    Math.floor((limite - p.triangulos - reservaElastico - 12) / 16),
  ));

  const corte = 4 + rnd(s + 17) * 2.5;
  const x = largura - corte;
  const z = fundo - corte;

  const contorno: [number, number][] = [
    [-x, fundo],
    [x, fundo],
    [largura, z],
    [largura, -z],
    [x, -fundo],
    [-x, -fundo],
    [-largura, -z],
    [-largura, z],
  ];

  const aneis: Vec[][] = [];

  for (let j = 0; j <= segmentos; j++) {
    const t = j / segmentos;
    const f = j === 0 || j === segmentos ? 0 : 1;
    const a = s + 100 + j * 7;
    const dx = ruido(a) * 1.65 * f;
    const dz = ruido(a + 1) * 1.15 * f;
    const ang = ruido(a + 2) * 0.009 * f;

    aneis.push(contorno.map(([px, pz], i): Vec => [
      px + dx + pz * ang + ruido(a + i * 13) * 0.45 * f,
      h * t + ruido(a + i * 11) * Math.min(0.45, h / segmentos * 0.07) * f,
      pz + dz - px * ang,
    ]));
  }

  const pasta = tipo === 2;
  const corPasta = [0x537f7b, 0x567681, 0x7c8a75][(torre + k) % 3];

  for (let j = 0; j < segmentos; j++) {
    for (let i = 0; i < 8; i++) {
      const proximo = (i + 1) % 8;
      const t0 = j / segmentos;
      const t1 = (j + 1) / segmentos;

      const capa = pasta && (
        i === 0 || i === 4 ||
        (segmentos >= 4 && (j === 0 || j === segmentos - 1))
      );

      const a = aneis[j][i];
      const d = aneis[j][proximo];
      const e = aneis[j + 1][proximo];
      const f = aneis[j + 1][i];

      if (capa) {
        p.q(
          vert(a), vert(d), vert(e), vert(f),
          i % 2 === 0 ? corPasta : 0x486969,
        );
      } else {
        const cor = tipo === 1
          ? 0xf1dfc3
          : i % 2 === 1
            ? 0xe5dfd4
            : 0xffffff;

        const u = i % 2 === 0 ? 1 : 0.075;

        p.q(
          tex(a, PAPEL, 0, 1 - t0),
          tex(d, PAPEL, u, 1 - t0),
          tex(e, PAPEL, u, 1 - t1),
          tex(f, PAPEL, 0, 1 - t1),
          cor,
        );
      }
    }
  }

  const baixo = aneis[0];
  const alto = aneis[segmentos];

  for (let j = 1; j < 7; j++) {
    p.tri(
      vert(baixo[0]),
      vert(baixo[j + 1]),
      vert(baixo[j]),
      pasta ? corPasta : 0xc8beaa,
    );
  }

  const mapa = tipo === 1 ? ENVELOPE : BOLETO;

  const topo = (v: Vec): V =>
    tex(v, mapa, (v[0] + largura) / (largura * 2), (v[2] + fundo) / (fundo * 2));

  p.q(topo(alto[1]), topo(alto[2]), topo(alto[3]), topo(alto[4]));
  p.q(topo(alto[5]), topo(alto[6]), topo(alto[7]), topo(alto[0]));

  const centroTopo = (x0: number, x1: number, cinta: boolean): void => {
    const a: Vec = [x0, h, fundo];
    const d: Vec = [x1, h, fundo];
    const e: Vec = [x1, h, -fundo];
    const f: Vec = [x0, h, -fundo];

    if (cinta) p.q(vert(a), vert(d), vert(e), vert(f), b.cor);
    else p.q(topo(a), topo(d), topo(e), topo(f));
  };

  if (b.elastico) {
    const cx = b.lado * (largura - 15.5);
    const meia = 3.2 + rnd(s + 18) * 1.3;
    const x0 = cx - meia;
    const x1 = cx + meia;

    centroTopo(-x, x0, false);
    centroTopo(x0, x1, true);
    centroTopo(x1, x, false);

    elasticoFrontal(p, b, 1, x0, x1);
    elasticoFrontal(p, b, -1, x0, x1);
  } else {
    centroTopo(-x, x, false);
  }

  return p.fecha();
}

function recorteGeometria(g: THREE.BufferGeometry): THREE.BufferGeometry {
  const copia = new THREE.BufferGeometry();

  for (const chave of ['position', 'normal', 'uv', 'color']) {
    copia.setAttribute(chave, g.getAttribute(chave));
  }

  copia.boundingBox = g.boundingBox?.clone() ?? null;
  copia.boundingSphere = g.boundingSphere?.clone() ?? null;
  return copia;
}

type Torre = {
  o: THREE.Group;
  h: number;
  a: number;
  n: number;
  m: number;
  cortes: number[];
  assentados: THREE.Mesh;
  queda: THREE.Mesh;
  base?: THREE.Mesh;
};

/** Torres de cobranças com blocos que chegam em sequência. */
export class Boletos {
  g = new THREE.Group();
  private T: Torre[] = [];

  constructor(pos: Vec[]) {
    const material = materialBoletos();

    pos.forEach(([x, h, z], i) => {
      const n = Math.max(3, Math.round(h / 0.11));
      const m = Math.min(n, 60);
      const altura = h / n;
      const limite = Math.floor(6000 / (m + (n > m ? 1 : 0)));

      const o = new THREE.Group();
      const partes: THREE.BufferGeometry[] = [];
      const cortes = [0];

      for (let k = 0; k < m; k++) {
        const geometria = blocoDivida(altura * 1000, i, k, limite);

        geometria.rotateY((rnd(i * 3 + k) - 0.5) * 0.14);
        geometria.translate(
          (rnd(i * 7 + k) - 0.5) * 0.022,
          k * altura,
          (rnd(i * 5 + k) - 0.5) * 0.022,
        );

        partes.push(geometria);
        cortes.push(cortes[k] + geometria.getAttribute('position').count);
      }

      const unida = mergeGeometries(partes, false);
      for (const parte of partes) parte.dispose();

      if (!unida) throw new Error('Falha ao unir a torre de boletos.');

      unida.computeBoundingBox();
      unida.computeBoundingSphere();

      // Os dois desenhos compartilham os mesmos buffers.
      const assentados = malha(unida, material);
      const queda = malha(recorteGeometria(unida), material);
      o.add(assentados, queda);

      let base: THREE.Mesh | undefined;

      // Torres excepcionalmente altas compactam a parte inferior.
      if (n > m) {
        base = malha(recorteGeometria(unida), material);
        base.geometry.setDrawRange(0, cortes[1]);
        o.add(base);
      }

      o.position.set(x, 0, z);
      o.rotation.y = (rnd(i * 11) - 0.5) * 0.7;
      this.g.add(o);

      this.T.push({
        o,
        h,
        a: i,
        n,
        m,
        cortes,
        assentados,
        queda,
        base,
      });
    });

    this.aplica(1);
  }

  /** k de 0 a 1, com y0 na altura do móvel. */
  aplica(k: number, y0 = 0): void {
    this.T.forEach(t => {
      const e = suave(clamp(k * 1.7 - (t.a / this.T.length) * 0.7));
      const progresso = e * t.n;
      const completos = Math.min(t.n, Math.floor(progresso));
      const u = clamp(progresso - completos);
      const altura = t.h / t.n;

      const comprimidos = Math.min(completos, t.n - t.m);
      const visiveis = completos - comprimidos;

      t.o.visible = e > 0.01;
      t.o.position.y = y0;

      if (t.base) {
        t.base.visible = comprimidos > 0;
        t.base.scale.y = Math.max(1, comprimidos);
      }

      t.assentados.visible = visiveis > 0;
      t.assentados.position.y = comprimidos * altura;
      t.assentados.geometry.setDrawRange(0, t.cortes[visiveis]);

      t.queda.visible = u > 0 && completos < t.n;

      if (t.queda.visible) {
        const indice = Math.min(visiveis, t.m - 1);
        const inicio = t.cortes[indice];

        t.queda.geometry.setDrawRange(
          inicio,
          t.cortes[indice + 1] - inicio,
        );

        t.queda.position.y =
          (completos - indice) * altura + (1 - u) ** 2 * 0.35;
      }
    });
  }
}
