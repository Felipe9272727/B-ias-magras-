// lojaPecas.ts
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {malha, pinta, rnd} from './base';
import type {Marca, Vec} from './base';

type Ret = [number, number, number, number];
type Lote = THREE.BufferGeometry[];
type Contexto = CanvasRenderingContext2D;

interface Paleta {
  cor: string;
  clara: string;
  escura: string;
  fundo: string;
  parede: string;
  rejunte: string;
  madeira: string;
  pedra: string;
  couro: string;
  papel: string;
  ferro: string;
  sombra: string;
}

const PALETAS: Record<Marca, Paleta> = {
  opus: {
    cor: '#e97828',
    clara: '#efaa58',
    escura: '#793d22',
    fundo: '#30201c',
    parede: '#78513a',
    rejunte: '#513625',
    madeira: '#a4663b',
    pedra: '#b3a18a',
    couro: '#ad5128',
    papel: '#c5a77c',
    ferro: '#ae9981',
    sombra: '#33241e',
  },
  astra: {
    cor: '#19bda9',
    clara: '#73d3bf',
    escura: '#246a66',
    fundo: '#153536',
    parede: '#879c92',
    rejunte: '#647c75',
    madeira: '#99795a',
    pedra: '#b5b9ae',
    couro: '#328e84',
    papel: '#c3bcaa',
    ferro: '#acb7b2',
    sombra: '#283c3a',
  },
  neon: {
    cor: '#e73981',
    clara: '#f47da7',
    escura: '#862e54',
    fundo: '#301e30',
    parede: '#805966',
    rejunte: '#563d4a',
    madeira: '#8d604c',
    pedra: '#a99da3',
    couro: '#b93665',
    papel: '#c8b5a1',
    ferro: '#b8b6b3',
    sombra: '#30242e',
  },
};

const PAREDE: Ret = [4, 4, 2040, 1240];
const FRENTE: Ret = [4, 1256, 1528, 472];
const TAMPO: Ret = [4, 1740, 1528, 300];
const CARTAZ: Ret = [1544, 1256, 496, 596];
const TELA: Ret = [1544, 1864, 496, 176];

const PAINEIS: Ret[] = [
  [8, 8, 664, 272],
  [692, 8, 664, 272],
  [1376, 8, 664, 272],
];

const COZINHA: Ret = [8, 296, 832, 716];
const BEBIDAS: Ret = [856, 296, 568, 228];
const BRANCO: Ret = [1952, 928, 64, 64];

function tom(cor: string, fator: number): string {
  const c = new THREE.Color(cor);
  c.multiplyScalar(fator);
  return '#' + c.getHexString();
}

function area(c: Contexto, r: Ret, desenha: () => void): void {
  c.save();
  c.translate(r[0], r[1]);
  c.beginPath();
  c.rect(0, 0, r[2], r[3]);
  c.clip();
  desenha();
  c.restore();
}

function retangulo(
  c: Contexto,
  x: number,
  y: number,
  w: number,
  h: number,
  raio: number,
  cor: string,
  borda?: string,
  esp = 2,
): void {
  c.beginPath();
  c.roundRect(x, y, w, h, raio);
  c.fillStyle = cor;
  c.fill();
  if (borda) {
    c.strokeStyle = borda;
    c.lineWidth = esp;
    c.stroke();
  }
}

function oval(
  c: Contexto,
  x: number,
  y: number,
  rx: number,
  ry: number,
  cor: string,
  angulo = 0,
): void {
  c.beginPath();
  c.ellipse(x, y, rx, ry, angulo, 0, Math.PI * 2);
  c.fillStyle = cor;
  c.fill();
}

function caminho(
  c: Contexto,
  d: string,
  cor: string,
  borda?: string,
  esp = 3,
): void {
  const p = new Path2D(d);
  c.fillStyle = cor;
  c.fill(p);
  if (borda) {
    c.strokeStyle = borda;
    c.lineWidth = esp;
    c.stroke(p);
  }
}

function texto(
  c: Contexto,
  conteudo: string,
  x: number,
  y: number,
  tamanho: number,
  cor: string,
  largura: number,
  mono = false,
): void {
  c.font = mono
    ? `700 ${tamanho}px "JetBrains Mono", monospace`
    : `900 ${tamanho}px Poppins, sans-serif`;
  c.fillStyle = cor;
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  c.fillText(conteudo, x, y, largura);
}

function estrela(
  c: Contexto,
  x: number,
  y: number,
  raio: number,
  cor: string,
): void {
  c.save();
  c.translate(x, y);
  c.beginPath();
  for (let i = 0; i < 8; i++) {
    const a = i * Math.PI / 4;
    const r = i % 2 === 0 ? raio : raio * 0.29;
    const px = Math.cos(a) * r;
    const py = Math.sin(a) * r;
    if (i === 0) c.moveTo(px, py);
    else c.lineTo(px, py);
  }
  c.closePath();
  c.fillStyle = cor;
  c.fill();
  c.restore();
}

// Ilustrações do cardápio em uma escala comum.
function hamburguer(
  c: Contexto,
  x: number,
  y: number,
  escala: number,
): void {
  c.save();
  c.translate(x, y);
  c.scale(escala, escala);
  c.lineJoin = 'round';
  c.lineCap = 'round';

  const linha = '#45251e';

  oval(c, 0, 77, 104, 13, 'rgba(13,8,9,.32)');

  caminho(
    c,
    'M-93 39 Q-104 49 -91 66 Q-72 84 5 81 Q80 83 94 63 Q102 50 92 39 Z',
    '#d88132',
    linha,
    5,
  );
  caminho(
    c,
    'M-92 52 Q-61 68 3 67 Q71 68 96 50 Q89 78 8 78 Q-79 79 -92 52 Z',
    '#ad4d24',
  );

  retangulo(c, -100, 12, 200, 37, 18, '#6b3021', linha, 5);

  for (let i = 0; i < 23; i++) {
    const a = rnd(21 + i);
    oval(
      c,
      -89 + i * 8.1,
      24 + a * 13,
      2 + rnd(180 + i) * 5,
      1.8,
      i % 3 === 0 ? '#3b201b' : '#99502b',
      rnd(81 + i) * 0.7,
    );
  }

  caminho(
    c,
    'M-104 4 L-82 1 L-40 4 L-18 12 L23 2 L92 3 L102 16 L65 21 L35 39 L3 20 L-50 24 L-97 18 Z',
    '#f0b52f',
    linha,
    3.5,
  );
  caminho(
    c,
    'M-92 2 Q-94 -15 -67 -14 L68 -12 Q96 -12 91 6 Q36 20 -28 12 Z',
    '#c7432d',
    linha,
    4,
  );

  caminho(
    c,
    'M-103 -14 Q-99 -31 -83 -22 Q-66 -38 -49 -23 Q-37 -31 -25 -20 Q-4 -35 19 -22 Q31 -35 53 -23 Q65 -33 78 -22 Q104 -28 106 -9 Q99 3 80 -2 Q62 8 49 -5 Q29 9 15 -4 Q-8 10 -23 -4 Q-43 7 -56 -5 Q-78 6 -85 -3 Q-104 1 -103 -14 Z',
    '#71a54c',
    '#354926',
    4,
  );
  caminho(
    c,
    'M-92 -15 Q-68 -24 -42 -13 T8 -15 T60 -14 T94 -16 L85 -9 Q50 -12 31 -7 Q-25 -15 -61 -8 Z',
    '#a6bf58',
  );

  caminho(
    c,
    'M-100 -27 Q-97 -80 -44 -94 Q-16 -103 17 -98 Q83 -94 100 -38 Q107 -18 87 -15 Q-21 -6 -88 -17 Q-101 -18 -100 -27 Z',
    '#e89437',
    linha,
    5,
  );
  caminho(
    c,
    'M-97 -34 Q-69 -21 4 -24 Q76 -25 100 -40 Q106 -17 83 -16 Q-25 -7 -88 -17 Q-102 -20 -97 -34 Z',
    '#bc5925',
  );
  caminho(
    c,
    'M-79 -49 Q-59 -92 -5 -92 Q28 -92 47 -77 Q12 -84 -21 -78 Q-54 -68 -79 -49 Z',
    '#f4b957',
  );

  for (let i = 0; i < 19; i++) {
    const sx = -70 + rnd(1100 + i) * 140;
    const sy = -80 + rnd(1200 + i) * 43 + sx * sx * 0.0038;
    oval(c, sx, sy, 4.7, 1.9, '#f3d28b', rnd(1300 + i) * 2.5);
  }

  c.restore();
}

function batatas(
  c: Contexto,
  x: number,
  y: number,
  escala: number,
  cor: string,
): void {
  c.save();
  c.translate(x, y);
  c.scale(escala, escala);
  c.lineJoin = 'round';

  oval(c, 0, 85, 72, 10, 'rgba(19,8,12,.27)');

  for (let i = 0; i < 11; i++) {
    c.save();
    c.translate((i - 5) * 11, 3);
    c.rotate((i - 5) * 0.042 + (rnd(250 + i) - 0.5) * 0.22);
    const h = 78 + rnd(460 + i) * 44;
    retangulo(c, -7, -h, 15, h + 15, 3, '#ebae37', '#744121', 3);
    retangulo(c, -4, -h + 4, 5, h - 5, 2, '#f6d16b');
    c.restore();
  }

  caminho(
    c,
    'M-73 -28 Q-3 -1 73 -28 L53 78 Q0 93 -53 78 Z',
    cor,
    '#502231',
    5,
  );
  caminho(
    c,
    'M-73 -27 L-50 -21 L-34 81 L-53 77 Z',
    'rgba(255,224,186,.35)',
  );
  caminho(
    c,
    'M73 -27 L51 -20 L35 81 L53 77 Z',
    'rgba(76,14,31,.24)',
  );
  caminho(
    c,
    'M-42 8 Q-1 19 44 8 L40 20 Q0 31 -40 20 Z',
    '#efd5a8',
  );
  caminho(
    c,
    'M-38 42 Q0 52 38 42 L35 54 Q0 63 -35 54 Z',
    '#efd5a8',
  );
  c.restore();
}

function bebida(
  c: Contexto,
  x: number,
  y: number,
  escala: number,
  cor: string,
): void {
  c.save();
  c.translate(x, y);
  c.scale(escala, escala);
  c.lineJoin = 'round';

  oval(c, 0, 88, 61, 10, 'rgba(19,8,12,.27)');

  caminho(
    c,
    'M-6 -52 L9 -115 L51 -133 L55 -123 L19 -107 L6 -48 Z',
    '#e8ccac',
    '#49242a',
    3,
  );

  caminho(
    c,
    'M-58 -61 L58 -61 L43 79 Q0 93 -43 79 Z',
    '#d5c3a9',
    '#41202c',
    5,
  );
  caminho(
    c,
    'M-54 -39 Q0 -28 54 -39 L47 35 Q0 51 -47 35 Z',
    cor,
  );
  caminho(
    c,
    'M-39 -55 L-21 -54 L-13 80 L-29 78 Z',
    'rgba(255,244,216,.31)',
  );

  retangulo(c, -65, -72, 130, 18, 7, '#e6d1ae', '#49242a', 4);
  retangulo(c, -54, -80, 108, 11, 5, '#d9c4a4', '#49242a', 3);

  for (let i = 0; i < 8; i++) {
    oval(
      c,
      -29 + rnd(601 + i) * 57,
      -19 + rnd(620 + i) * 43,
      2 + rnd(650 + i) * 4,
      2 + rnd(650 + i) * 4,
      'rgba(255,234,192,.7)',
    );
  }

  c.restore();
}

function desenhaPainel(
  c: Contexto,
  p: Paleta,
  q: Marca,
  indice: number,
): void {
  const w = 664;
  const h = 272;
  const fundo = c.createLinearGradient(0, 0, w, h);

  fundo.addColorStop(0, tom(p.fundo, 1.38));
  fundo.addColorStop(1, p.fundo);
  c.fillStyle = fundo;
  c.fillRect(0, 0, w, h);

  c.lineJoin = 'round';
  c.lineCap = 'round';

  c.strokeStyle = tom(p.cor, 0.85);
  c.lineWidth = 3;
  c.beginPath();
  c.roundRect(10, 10, w - 20, h - 20, q === 'neon' ? 20 : 7);
  c.stroke();

  if (q === 'neon') {
    for (let i = 0; i < 15; i++) {
      c.fillStyle = i % 2 === 0 ? '#b77687' : '#513047';
      c.fillRect(361 + i * 18, 22, 18, 10);
      c.fillStyle = i % 2 === 0 ? '#513047' : '#b77687';
      c.fillRect(361 + i * 18, 32, 18, 10);
    }
  } else {
    retangulo(c, 366, 29, 256, 5, 2, p.cor);
  }

  const halo = c.createRadialGradient(138, 133, 26, 138, 133, 152);
  halo.addColorStop(0, q === 'astra' ? '#2c6b5e' : '#80412e');
  halo.addColorStop(1, 'rgba(46,24,25,0)');
  c.fillStyle = halo;
  c.fillRect(0, 0, 303, 272);

  c.save();
  c.globalAlpha = 0.29;
  c.strokeStyle = p.clara;
  c.lineWidth = 2;
  c.beginPath();
  c.arc(143, 135, 109, 0, Math.PI * 2);
  c.stroke();
  c.restore();

  estrela(c, 46, 58, 12, p.clara);
  estrela(c, 232, 55, 8, '#e9c28b');
  estrela(c, 244, 211, 11, p.clara);

  if (indice === 0) {
    hamburguer(c, 143, 144, 1.03);
    texto(c, 'X-BURGER', 492, 98, 50, '#e5cfa7', 280);
    texto(c, 'X-SALADA', 492, 171, 47, p.clara, 281);
  } else if (indice === 1) {
    bebida(c, 205, 121, 0.71, p.cor);
    batatas(c, 79, 126, 0.67, p.cor);
    hamburguer(c, 137, 174, 0.78);
    texto(c, 'COMBO', 492, 114, 71, '#e5cfa7', 279);
    texto(c, 'BURGER + FRITAS', 494, 181, 25, p.clara, 266, true);
  } else {
    bebida(c, 191, 146, 0.86, p.cor);
    batatas(c, 98, 146, 0.85, p.cor);
    texto(c, 'BATATA', 492, 98, 58, '#e5cfa7', 268);
    texto(c, 'REFRI', 492, 175, 59, p.clara, 266);
  }

  retangulo(c, 390, 227, 206, 4, 2, tom(p.cor, 0.8));
  oval(c, 377, 229, 3, 3, p.clara);
  oval(c, 609, 229, 3, 3, p.clara);

  for (let i = 0; i < 460; i++) {
    c.fillStyle = 'rgba(248,214,160,.045)';
    c.fillRect(rnd(5000 + i) * w, rnd(5600 + i) * h, 1.5, 1.5);
  }
}

function desenhaCozinha(c: Contexto): void {
  const fundo = c.createLinearGradient(0, 0, 0, 716);
  fundo.addColorStop(0, '#4d3327');
  fundo.addColorStop(0.42, '#9b6540');
  fundo.addColorStop(1, '#513326');
  c.fillStyle = fundo;
  c.fillRect(0, 0, 832, 716);

  for (let y = 0; y < 9; y++) {
    for (let x = -1; x < 11; x++) {
      const px = x * 86 + (y % 2) * 43;
      const py = y * 75;
      c.fillStyle = `rgba(227,174,119,${0.07 + rnd(x + y * 31) * 0.11})`;
      c.fillRect(px + 2, py + 2, 82, 71);
      c.fillStyle = 'rgba(247,201,132,.11)';
      c.fillRect(px + 3, py + 3, 79, 2);
    }
  }

  for (const x of [185, 606]) {
    const luz = c.createRadialGradient(x, 203, 10, x, 290, 299);
    luz.addColorStop(0, 'rgba(255,201,112,.68)');
    luz.addColorStop(0.6, 'rgba(227,139,60,.27)');
    luz.addColorStop(1, 'rgba(189,92,37,0)');
    c.fillStyle = luz;
    c.fillRect(0, 0, 832, 630);
  }

  c.fillStyle = '#49332a';
  c.fillRect(0, 127, 832, 15);
  c.fillStyle = '#a5734c';
  c.fillRect(0, 125, 832, 5);

  for (let i = 0; i < 6; i++) {
    const x = 90 + i * 121;
    const y = 203 + rnd(69 + i) * 75;

    retangulo(c, x - 5, 136, 10, y - 126, 4, '#62402d');
    if (i % 3 === 0) {
      retangulo(c, x - 22, y - 2, 44, 65, 8, '#765039', '#563a2b', 4);
      for (let j = 0; j < 3; j++) {
        retangulo(c, x - 13 + j * 10, y + 8, 5, 36, 2, '#ac7649');
      }
    } else if (i % 3 === 1) {
      oval(c, x, y + 24, 24, 34, '#68442f');
      oval(c, x - 5, y + 18, 13, 24, '#94603a');
    } else {
      oval(c, x, y + 26, 29, 34, '#51392c');
      oval(c, x, y + 24, 22, 27, '#75503a');
    }
  }

  c.fillStyle = '#674833';
  c.fillRect(0, 417, 832, 27);
  c.fillStyle = '#b38558';
  c.fillRect(0, 415, 832, 7);

  for (let i = 0; i < 3; i++) {
    const x = 81 + i * 148;
    const n = 3 + i;
    for (let j = 0; j < n; j++) {
      const y = 402 - j * 13;
      oval(c, x, y + 2, 55, 10, '#7d5a40');
      oval(c, x, y - 2, 55, 9, '#c29a69');
      oval(c, x, y - 4, 45, 5, '#9f754f');
    }
  }

  for (let i = 0; i < 4; i++) {
    const x = 541 + i * 61;
    const h = 69 + rnd(381 + i) * 41;
    retangulo(c, x, 413 - h, 45, h, 7, '#8c4a2b', '#68402c', 3);
    retangulo(c, x + 7, 407 - h, 31, 13, 3, '#b28a5c');
    retangulo(c, x + 3, 432 - h, 39, 31, 3, '#b87a41');
  }

  retangulo(c, 40, 483, 747, 166, 12, '#584137', '#3b2c25', 8);
  retangulo(c, 54, 494, 716, 27, 5, '#977457');

  for (let i = 0; i < 7; i++) {
    oval(c, 99 + i * 103, 555, 20, 20, '#302823');
    oval(c, 97 + i * 103, 552, 13, 13, '#82644c');
    retangulo(c, 94 + i * 103, 535, 5, 16, 2, '#bb8a57');
  }

  retangulo(c, 0, 608, 832, 26, 3, '#ae8052');
  retangulo(c, 0, 631, 832, 85, 0, '#533a2c');

  const vinheta = c.createRadialGradient(420, 335, 160, 420, 335, 535);
  vinheta.addColorStop(0, 'rgba(29,14,11,0)');
  vinheta.addColorStop(1, 'rgba(29,14,11,.64)');
  c.fillStyle = vinheta;
  c.fillRect(0, 0, 832, 716);
}

function atlasAceso(q: Marca, p: Paleta): THREE.CanvasTexture {
  return pinta(2048, 1024, c => {
    c.fillStyle = '#241b1b';
    c.fillRect(0, 0, 2048, 1024);

    PAINEIS.forEach((r, i) => {
      area(c, r, () => desenhaPainel(c, p, q, i));
    });

    area(c, COZINHA, () => desenhaCozinha(c));

    area(c, BEBIDAS, () => {
      const grad = c.createLinearGradient(0, 0, 568, 228);
      grad.addColorStop(0, p.escura);
      grad.addColorStop(1, tom(p.cor, 0.85));
      c.fillStyle = grad;
      c.fillRect(0, 0, 568, 228);

      for (let i = 0; i < 37; i++) {
        const x = rnd(171 + i) * 568;
        const y = rnd(251 + i) * 228;
        const r = 3 + rnd(290 + i) * 14;
        c.beginPath();
        c.arc(x, y, r, 0, Math.PI * 2);
        c.strokeStyle = 'rgba(244,223,184,.32)';
        c.lineWidth = 2.4;
        c.stroke();
      }

      bebida(c, 113, 125, 0.83, p.fundo);
      texto(c, 'REFRI', 361, 110, 91, '#e9d2ab', 321);
      retangulo(c, 237, 170, 241, 6, 3, '#d9b68c');
    });

    c.fillStyle = '#ffffff';
    c.fillRect(1936, 912, 96, 96);
  });
}

function veios(
  c: Contexto,
  w: number,
  h: number,
  semente: number,
  quantidade: number,
): void {
  for (let i = 0; i < quantidade; i++) {
    const x = rnd(semente + i * 3) * w;
    const a = rnd(semente + i * 3 + 1) * 9;
    const b = rnd(semente + i * 3 + 2) * 15;

    c.beginPath();
    c.moveTo(x, 0);
    c.bezierCurveTo(x + a, h * 0.23, x - b, h * 0.57, x + a * 0.3, h);
    c.strokeStyle = i % 4 === 0
      ? 'rgba(249,199,135,.11)'
      : 'rgba(49,21,11,.12)';
    c.lineWidth = 0.6 + rnd(semente + 750 + i) * 1.8;
    c.stroke();
  }
}

function atlasDecoracao(q: Marca, p: Paleta): THREE.CanvasTexture {
  return pinta(2048, 2048, c => {
    c.fillStyle = p.parede;
    c.fillRect(0, 0, 2048, 2048);

    area(c, PAREDE, () => {
      const w = PAREDE[2];
      const h = PAREDE[3];

      c.fillStyle = p.rejunte;
      c.fillRect(0, 0, w, h);

      if (q === 'opus') {
        for (let i = 0; i < 24; i++) {
          const x = i * 85;
          c.fillStyle = tom(p.parede, 0.87 + rnd(500 + i) * 0.23);
          c.fillRect(x + 1, 0, 83, h);
          c.fillStyle = 'rgba(238,176,113,.10)';
          c.fillRect(x + 3, 0, 2, h);
          c.fillStyle = 'rgba(38,18,10,.13)';
          c.fillRect(x + 79, 0, 4, h);
        }
        veios(c, w, h, 930, 635);
      } else {
        const tw = q === 'astra' ? 119 : 150;
        const th = q === 'astra' ? 72 : 90;
        for (let y = 0; y < 19; y++) {
          for (let x = -1; x < 19; x++) {
            const px = x * tw + (y % 2) * tw * 0.5;
            const py = y * th;
            const cor = tom(p.parede, 0.91 + rnd(292 + x + y * 61) * 0.15);
            retangulo(c, px + 1, py + 1, tw - 3, th - 3, 3, cor);
            c.fillStyle = 'rgba(238,227,198,.09)';
            c.fillRect(px + 4, py + 3, tw - 9, 2);
            c.fillStyle = 'rgba(22,20,25,.10)';
            c.fillRect(px + 4, py + th - 5, tw - 8, 2);
          }
        }
      }

      // A faixa atrás dos rostos recebe menos contraste.
      const suave = c.createLinearGradient(420, 0, 1630, 0);
      suave.addColorStop(0, 'rgba(47,39,37,0)');
      suave.addColorStop(0.22, 'rgba(50,43,40,.23)');
      suave.addColorStop(0.78, 'rgba(50,43,40,.23)');
      suave.addColorStop(1, 'rgba(47,39,37,0)');
      c.fillStyle = suave;
      c.fillRect(370, 279, 1300, 535);

      const topo = c.createLinearGradient(0, 0, 0, 409);
      topo.addColorStop(0, 'rgba(18,12,16,.70)');
      topo.addColorStop(0.76, 'rgba(18,12,16,.18)');
      topo.addColorStop(1, 'rgba(18,12,16,0)');
      c.fillStyle = topo;
      c.fillRect(0, 0, w, 409);

      const canto = c.createLinearGradient(0, 0, w, 0);
      canto.addColorStop(0, 'rgba(17,12,15,.55)');
      canto.addColorStop(0.09, 'rgba(17,12,15,0)');
      canto.addColorStop(0.91, 'rgba(17,12,15,0)');
      canto.addColorStop(1, 'rgba(17,12,15,.55)');
      c.fillStyle = canto;
      c.fillRect(0, 0, w, h);

      const baixo = c.createLinearGradient(0, 650, 0, h);
      baixo.addColorStop(0, 'rgba(18,13,16,0)');
      baixo.addColorStop(1, 'rgba(18,13,16,.57)');
      c.fillStyle = baixo;
      c.fillRect(0, 650, w, h - 650);

      c.fillStyle = 'rgba(26,16,14,.22)';
      c.fillRect(610, 519, 788, 15);

      for (let i = 0; i < 3800; i++) {
        c.fillStyle = i % 2 === 0
          ? 'rgba(250,215,162,.035)'
          : 'rgba(15,10,15,.045)';
        c.fillRect(rnd(7300 + i) * w, rnd(11700 + i) * h, 1.8, 1.8);
      }
    });

    area(c, FRENTE, () => {
      const w = FRENTE[2];
      const h = FRENTE[3];

      if (q === 'opus') {
        c.fillStyle = p.madeira;
        c.fillRect(0, 0, w, h);
        veios(c, w, h, 3150, 840);

        for (let i = 0; i < 12; i++) {
          const x = rnd(3410 + i) * w;
          const y = rnd(3424 + i) * h;
          for (let k = 0; k < 3; k++) {
            c.beginPath();
            c.ellipse(x, y, 5 + k * 3, 13 + k * 7, 0.08, 0, Math.PI * 2);
            c.strokeStyle = 'rgba(56,25,13,.14)';
            c.lineWidth = 1.4;
            c.stroke();
          }
        }
      } else if (q === 'astra') {
        c.fillStyle = '#72847d';
        c.fillRect(0, 0, w, h);
        const tw = w / 15;
        const th = h / 4;

        for (let y = 0; y < 4; y++) {
          for (let x = 0; x < 15; x++) {
            const px = x * tw;
            const py = y * th;
            const cor = tom('#a5bbb0', 0.91 + rnd(10 + y * 49 + x) * 0.15);
            retangulo(c, px + 2, py + 2, tw - 4, th - 4, 5, cor);

            c.fillStyle = 'rgba(233,235,209,.25)';
            c.fillRect(px + 5, py + 4, tw - 10, 3);
            c.fillRect(px + 4, py + 5, 2, th - 11);

            c.fillStyle = 'rgba(39,74,66,.22)';
            c.fillRect(px + 5, py + th - 6, tw - 10, 3);
            c.fillRect(px + tw - 6, py + 5, 3, th - 10);
          }
        }
      } else {
        c.fillStyle = '#ab365f';
        c.fillRect(0, 0, w, h);

        const grad = c.createLinearGradient(0, 0, 0, h);
        grad.addColorStop(0, '#812c4e');
        grad.addColorStop(0.26, '#cf4476');
        grad.addColorStop(0.66, '#ae315d');
        grad.addColorStop(1, '#76243e');
        c.fillStyle = grad;
        c.fillRect(0, 0, w, h);

        for (let i = 0; i < 20; i++) {
          for (let j = 0; j < 2; j++) {
            c.fillStyle = (i + j) % 2 === 0 ? '#c8baaa' : '#332934';
            c.fillRect(i * w / 20, 20 + j * 75, w / 20 + 0.5, 75.5);
          }
        }

        c.fillStyle = 'rgba(244,184,197,.15)';
        for (let i = 0; i < 23; i++) {
          c.fillRect(15 + i * 69, 183, 2, 276);
        }
      }

      const sombra = c.createLinearGradient(0, 0, 0, h);
      sombra.addColorStop(0, 'rgba(22,13,12,.35)');
      sombra.addColorStop(0.13, 'rgba(22,13,12,0)');
      sombra.addColorStop(0.85, 'rgba(22,13,12,0)');
      sombra.addColorStop(1, 'rgba(22,13,12,.26)');
      c.fillStyle = sombra;
      c.fillRect(0, 0, w, h);
    });

    area(c, TAMPO, () => {
      const w = TAMPO[2];
      const h = TAMPO[3];

      c.fillStyle = p.pedra;
      c.fillRect(0, 0, w, h);

      for (let i = 0; i < 6200; i++) {
        const x = rnd(16200 + i) * w;
        const y = rnd(22800 + i) * h;
        const a = 0.35 + rnd(29500 + i) * 2.6;

        oval(
          c,
          x,
          y,
          a,
          a * 0.58,
          i % 3 === 0 ? 'rgba(234,217,186,.21)' : 'rgba(41,34,33,.13)',
          rnd(37100 + i) * Math.PI,
        );
      }

      if (q === 'opus') {
        for (let i = 0; i < 17; i++) {
          c.beginPath();
          const y = rnd(941 + i) * h;
          c.moveTo(0, y);
          c.bezierCurveTo(460, y + 12, 830, y - 10, w, y + 4);
          c.strokeStyle = 'rgba(82,48,26,.075)';
          c.lineWidth = 1.2;
          c.stroke();
        }
      }

      c.fillStyle = 'rgba(30,22,22,.12)';
      c.fillRect(0, 0, w, 4);
      c.fillStyle = 'rgba(235,218,193,.18)';
      c.fillRect(0, h - 5, w, 3);
    });

    area(c, CARTAZ, () => {
      c.fillStyle = p.fundo;
      c.fillRect(0, 0, 496, 596);
      c.strokeStyle = p.cor;
      c.lineWidth = 8;
      c.strokeRect(18, 18, 460, 560);

      texto(c, 'HORA DO', 248, 88, 54, '#c9b89c', 417);
      texto(c, 'LANCHE', 248, 167, 82, p.clara, 419);
      hamburguer(c, 248, 363, 1.65);
      estrela(c, 80, 276, 24, p.cor);
      estrela(c, 420, 410, 19, p.clara);

      retangulo(c, 95, 530, 306, 7, 3, p.cor);
      oval(c, 74, 533, 5, 5, p.clara);
      oval(c, 422, 533, 5, 5, p.clara);
    });

    area(c, TELA, () => {
      c.fillStyle = '#192c2c';
      c.fillRect(0, 0, 496, 176);
      c.fillStyle = '#344d49';
      c.fillRect(10, 10, 476, 32);
      texto(c, 'PEDIDO', 93, 26, 22, '#9db9a4', 141, true);

      for (let i = 0; i < 3; i++) {
        c.fillStyle = i === 1 ? '#6f9581' : '#526f66';
        c.fillRect(23, 60 + i * 34, 199 + rnd(612 + i) * 98, 13);
        c.fillRect(387, 60 + i * 34, 71, 13);
      }
    });
  });
}

function texturaVidro(): THREE.CanvasTexture {
  return pinta(512, 384, c => {
    const grad = c.createLinearGradient(0, 0, 0, 384);
    grad.addColorStop(0, 'rgba(170,203,204,.23)');
    grad.addColorStop(0.23, 'rgba(151,194,193,.055)');
    grad.addColorStop(0.76, 'rgba(132,177,177,.085)');
    grad.addColorStop(1, 'rgba(112,152,155,.23)');
    c.fillStyle = grad;
    c.fillRect(0, 0, 512, 384);

    caminho(c, 'M31 0 L95 0 L264 384 L204 384 Z', 'rgba(209,224,211,.115)');
    caminho(c, 'M112 0 L125 0 L294 384 L281 384 Z', 'rgba(209,224,211,.14)');
    caminho(c, 'M371 0 L399 0 L512 262 L512 328 Z', 'rgba(210,224,211,.09)');

    c.fillStyle = 'rgba(196,217,207,.31)';
    c.fillRect(0, 0, 512, 3);
    c.fillRect(0, 380, 512, 4);
    c.fillRect(0, 0, 3, 384);
    c.fillRect(509, 0, 3, 384);
  });
}

function texturaSombra(): THREE.CanvasTexture {
  return pinta(128, 128, c => {
    const grad = c.createRadialGradient(64, 64, 4, 64, 64, 64);
    grad.addColorStop(0, 'rgba(18,11,12,.68)');
    grad.addColorStop(0.45, 'rgba(18,11,12,.46)');
    grad.addColorStop(0.77, 'rgba(18,11,12,.15)');
    grad.addColorStop(1, 'rgba(18,11,12,0)');
    c.fillStyle = grad;
    c.fillRect(0, 0, 128, 128);
  });
}

export function vesteLoja(q: Marca): {
  g: THREE.Group;
  acende: (d: number) => void;
} {
  const g = new THREE.Group();
  g.name = `interior-${q}`;

  const p = PALETAS[q];
  const opus = q === 'opus';
  const astra = q === 'astra';
  const neon = q === 'neon';

  const solidos: Lote = [];
  const metais: Lote = [];
  const decorados: Lote = [];
  const acesos: Lote = [];
  const vidros: Lote = [];
  const sombras: Lote = [];

  const decoracao = atlasDecoracao(q, p);
  const iluminacao = atlasAceso(q, p);

  const metade = Math.PI / 2;
  const cima: Vec = [-metade, 0, 0];
  const frente: Vec = [0, 0, 0];
  const origem: Vec = [0, 0, 0];

  const preto = '#27252a';
  const borracha = '#373338';
  const creme = '#c7bcaa';
  const aco = p.ferro;
  const acoEscuro = tom(aco, 0.53);

  let sistema = new THREE.Matrix4();

  // Transformações locais antes da fusão por material.
  function local(pos: Vec, rot: Vec, f: () => void): void {
    const anterior = sistema;
    const m = new THREE.Matrix4().makeRotationFromEuler(
      new THREE.Euler(rot[0], rot[1], rot[2]),
    );
    m.setPosition(pos[0], pos[1], pos[2]);
    sistema = anterior.clone().multiply(m);
    f();
    sistema = anterior;
  }

  function inclui(
    lote: Lote,
    original: THREE.BufferGeometry,
    cor: string,
    pos: Vec = origem,
    rot: Vec = frente,
    rec?: Ret,
  ): void {
    const geo = original.index ? original.toNonIndexed() : original;
    if (geo !== original) original.dispose();

    const coords = geo.getAttribute('position');
    const uv = geo.getAttribute('uv');
    const tinta = new THREE.Color(cor);
    const cores = new Float32Array(coords.count * 3);

    for (let i = 0; i < coords.count; i++) {
      cores[i * 3] = tinta.r;
      cores[i * 3 + 1] = tinta.g;
      cores[i * 3 + 2] = tinta.b;
    }

    geo.setAttribute('color', new THREE.BufferAttribute(cores, 3));

    const trecho = rec ?? (lote === acesos ? BRANCO : undefined);
    if (trecho) {
      const altura = lote === acesos ? 1024 : 2048;
      for (let i = 0; i < uv.count; i++) {
        const u = uv.getX(i);
        const v = uv.getY(i);
        uv.setXY(
          i,
          (trecho[0] + 1 + u * (trecho[2] - 2)) / 2048,
          1 - (trecho[1] + 1 + (1 - v) * (trecho[3] - 2)) / altura,
        );
      }
    }

    const m = new THREE.Matrix4().makeRotationFromEuler(
      new THREE.Euler(rot[0], rot[1], rot[2]),
    );
    m.setPosition(pos[0], pos[1], pos[2]);
    geo.applyMatrix4(sistema.clone().multiply(m));

    lote.push(geo);
  }

  function bloco(
    lote: Lote,
    cor: string,
    pos: Vec,
    tam: Vec,
    raio = 0,
    rot: Vec = frente,
  ): void {
    const [w, h, d] = tam;
    const geo = raio > 0
      ? new RoundedBoxGeometry(w, h, d, 1, Math.min(raio, w / 2, h / 2, d / 2))
      : new THREE.BoxGeometry(w, h, d);
    inclui(lote, geo, cor, pos, rot);
  }

  function disco(
    lote: Lote,
    cor: string,
    pos: Vec,
    rTopo: number,
    rBase: number,
    altura: number,
    lados = 12,
    rot: Vec = frente,
    aberto = false,
  ): void {
    inclui(
      lote,
      new THREE.CylinderGeometry(rTopo, rBase, altura, lados, 1, aberto),
      cor,
      pos,
      rot,
    );
  }

  function haste(
    lote: Lote,
    cor: string,
    a: Vec,
    b: Vec,
    raio: number,
    lados = 8,
  ): void {
    const inicio = new THREE.Vector3(...a);
    const fim = new THREE.Vector3(...b);
    const direcao = fim.clone().sub(inicio);
    const meio = inicio.add(fim).multiplyScalar(0.5);
    const geo = new THREE.CylinderGeometry(
      raio, raio, direcao.length(), lados, 1, true,
    );
    geo.applyQuaternion(
      new THREE.Quaternion().setFromUnitVectors(
        new THREE.Vector3(0, 1, 0),
        direcao.normalize(),
      ),
    );
    inclui(lote, geo, cor, [meio.x, meio.y, meio.z]);
  }

  function perfil(
    lote: Lote,
    cor: string,
    pos: Vec,
    pontos: [number, number][],
    lados = 16,
  ): void {
    const curva = pontos.map(([r, y]) => new THREE.Vector2(r, y));
    inclui(lote, new THREE.LatheGeometry(curva, lados), cor, pos);
  }

  function plano(
    lote: Lote,
    cor: string,
    pos: Vec,
    w: number,
    h: number,
    rot: Vec = frente,
    rec?: Ret,
  ): void {
    inclui(lote, new THREE.PlaneGeometry(w, h), cor, pos, rot, rec);
  }

  function face(
    lote: Lote,
    cor: string,
    a: Vec,
    b: Vec,
    c: Vec,
    d: Vec,
  ): void {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute(
      'position',
      new THREE.Float32BufferAttribute(
        [...a, ...b, ...c, ...a, ...c, ...d],
        3,
      ),
    );
    geo.setAttribute(
      'uv',
      new THREE.Float32BufferAttribute(
        [0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1],
        2,
      ),
    );
    geo.computeVertexNormals();
    inclui(lote, geo, cor);
  }

  function sombra(x: number, y: number, z: number, w: number, d: number): void {
    plano(sombras, '#ffffff', [x, y, z], w, d, cima);
  }

  function anel(
    lote: Lote,
    cor: string,
    pos: Vec,
    raio: number,
    tubo: number,
    lados = 16,
  ): void {
    inclui(lote, new THREE.TorusGeometry(raio, tubo, 6, lados), cor, pos, cima);
  }

  // Parede e caixas de luz.
  plano(decorados, '#ffffff', [0, 1.33, -2.972], 4.35, 2.65, frente, PAREDE);

  bloco(solidos, p.sombra, [0, 2.602, -2.922], [4.35, 0.068, 0.095]);
  bloco(metais, acoEscuro, [0, 2.57, -2.862], [4.31, 0.016, 0.028]);
  bloco(solidos, p.sombra, [0, 2.019, -2.932], [4.31, 0.034, 0.069]);

  for (let i = 0; i < 3; i++) {
    const x = (i - 1) * 1.405;
    const y = 2.308 + (i === 1 ? 0.004 : 0);

    bloco(solidos, p.sombra, [x, y, -2.906], [1.373, 0.557, 0.105], 0.021);
    bloco(
      metais,
      neon ? aco : tom(p.escura, 0.82),
      [x, y, -2.847],
      [1.351, 0.541, 0.025],
      0.01,
    );
    plano(acesos, '#ffffff', [x, y, -2.829], 1.322, 0.518, frente, PAINEIS[i]);

    for (const lado of [-1, 1]) {
      bloco(metais, acoEscuro, [x + lado * 0.52, 2.592, -2.907], [0.033, 0.062, 0.046]);
    }
  }

  // Passa-pratos com profundidade sugerida pela pintura.
  const janelaX = -1.555;
  const janelaY = 1.477;
  const janelaW = 0.998;
  const janelaH = 0.844;

  bloco(solidos, '#3e2c24', [janelaX, janelaY, -2.944], [1.088, 0.927, 0.048]);

  plano(
    acesos,
    '#e6cdb1',
    [janelaX, janelaY, -2.913],
    janelaW,
    janelaH,
    frente,
    COZINHA,
  );

  for (const lado of [-1, 1]) {
    bloco(
      metais,
      opus ? '#967452' : acoEscuro,
      [janelaX + lado * 0.521, janelaY, -2.885],
      [0.043, 0.922, 0.112],
    );
    bloco(
      solidos,
      '#503929',
      [janelaX + lado * 0.495, janelaY, -2.888],
      [0.012, 0.842, 0.048],
    );
  }

  bloco(metais, acoEscuro, [janelaX, 1.922, -2.883], [1.087, 0.06, 0.119]);
  bloco(solidos, p.sombra, [janelaX, 1.025, -2.891], [1.1, 0.055, 0.122]);
  bloco(metais, aco, [janelaX, 1.054, -2.846], [1.142, 0.036, 0.235], 0.012);
  bloco(metais, acoEscuro, [janelaX, 1.026, -2.732], [1.119, 0.023, 0.017]);

  for (const x of [-1.81, -1.31]) {
    disco(metais, '#6a4c35', [x, 1.828, -2.838], 0.036, 0.099, 0.078, 12);
    disco(acesos, '#efb36b', [x, 1.785, -2.838], 0.081, 0.081, 0.012, 12);
    haste(metais, acoEscuro, [x, 1.861, -2.838], [x, 1.918, -2.838], 0.009);
  }

  haste(
    metais, aco, [-2.038, 1.735, -2.787], [-1.075, 1.735, -2.787], 0.009,
  );

  for (let i = 0; i < 6; i++) {
    const x = -1.976 + i * 0.141 + rnd(30 + i) * 0.019;
    const h = 0.113 + rnd(70 + i) * 0.051;
    const papel = i % 3 === 1 ? '#c1a878' : '#c8b99b';

    local([x, 1.718, -2.775], [0.06, 0, (rnd(84 + i) - 0.5) * 0.19], () => {
      plano(solidos, papel, [0, -h / 2, 0], 0.088, h);
      bloco(metais, acoEscuro, [0, 0.009, 0.006], [0.026, 0.032, 0.015]);
      plano(solidos, '#94694d', [-0.008, -0.029, 0.005], 0.048, 0.009);
      for (let j = 0; j < 3; j++) {
        plano(
          solidos,
          '#8d7963',
          [-0.002, -0.05 - j * 0.016, 0.005],
          0.042 + rnd(201 + j + i * 4) * 0.023,
          0.004,
        );
      }
    });
  }

  // Prateleira discreta atrás da área dos personagens.
  bloco(solidos, tom(p.parede, 0.71), [-0.035, 1.529, -2.868], [1.646, 0.041, 0.196]);
  bloco(metais, tom(aco, 0.57), [-0.035, 1.523, -2.766], [1.65, 0.027, 0.015]);

  for (const x of [-0.698, 0.619]) {
    haste(
      metais,
      acoEscuro,
      [x, 1.39, -2.951],
      [x, 1.507, -2.791],
      0.013,
    );
    bloco(metais, acoEscuro, [x, 1.451, -2.948], [0.026, 0.14, 0.025]);
  }

  const papelPrateleira = astra ? '#939487' : neon ? '#98766a' : '#99714e';

  for (let i = 0; i < 6; i++) {
    const x = -0.709 + i * 0.262;
    const n = i === 1 || i === 4 ? 3 : 2;

    for (let j = 0; j < n; j++) {
      const cor = tom(papelPrateleira, 0.88 + rnd(910 + i * 3 + j) * 0.17);
      local(
        [x + (rnd(139 + i * 4 + j) - 0.5) * 0.013, 1.553 + j * 0.066, -2.858],
        [0, (rnd(701 + i * 5 + j) - 0.5) * 0.087, 0],
        () => {
          bloco(solidos, cor, [0, 0.028, 0], [0.222, 0.054, 0.155]);
          bloco(solidos, tom(cor, 1.1), [0, 0.057, 0], [0.231, 0.017, 0.166]);
          bloco(solidos, tom(cor, 0.76), [0, 0.043, 0.085], [0.046, 0.018, 0.009]);
        },
      );
    }
  }

  // Quadro da lateral esquerda.
  local([-2.143, 1.595, -1.059], [0, metade, 0], () => {
    bloco(solidos, p.sombra, [0, 0, 0], [0.493, 0.595, 0.044], 0.012);
    bloco(metais, opus ? '#986c47' : aco, [0, 0, 0.026], [0.466, 0.567, 0.016]);
    plano(decorados, '#ffffff', [0, 0, 0.04], 0.439, 0.536, frente, CARTAZ);
  });

  // Balcão de 2,70 x 0,55 x 1,05 m.
  const cx = 0.55;
  const cz = -2.2;

  sombra(cx, 0.006, cz + 0.038, 2.97, 0.85);
  sombra(cx, 0.007, -1.976, 2.88, 0.224);

  bloco(solidos, p.sombra, [cx, 0.081, cz - 0.013], [2.579, 0.158, 0.463]);
  bloco(metais, acoEscuro, [cx, 0.122, -1.975], [2.584, 0.039, 0.028]);
  bloco(solidos, p.escura, [cx, 0.553, -2.21], [2.648, 0.835, 0.489]);

  for (const lado of [-1, 1]) {
    bloco(
      solidos,
      opus ? p.madeira : astra ? '#90a99e' : p.cor,
      [cx + lado * 1.321, 0.547, cz],
      [0.035, 0.833, 0.494],
    );
  }

  if (opus) {
    bloco(solidos, '#4e301e', [cx, 0.548, -1.959], [2.643, 0.79, 0.027]);

    const n = 31;
    const passo = 2.614 / n;

    for (let i = 0; i < n; i++) {
      const x = cx - 1.307 + (i + 0.5) * passo;
      const cor = tom(p.madeira, 0.81 + rnd(270 + i) * 0.35);
      const largura = passo - 0.009;
      const z = -1.947 + rnd(420 + i) * 0.004;

      bloco(solidos, cor, [x, 0.531, z], [largura, 0.729, 0.023]);

      const rec: Ret = [
        FRENTE[0] + i * FRENTE[2] / n,
        FRENTE[1],
        FRENTE[2] / n,
        FRENTE[3],
      ];

      plano(
        decorados,
        tom('#ffffff', 0.77 + rnd(130 + i) * 0.22),
        [x, 0.531, z + 0.016],
        largura - 0.003,
        0.719,
        frente,
        rec,
      );
    }

    bloco(solidos, p.cor, [cx, 0.925, -1.948], [2.642, 0.073, 0.037]);
    bloco(metais, '#b48755', [cx, 0.883, -1.934], [2.619, 0.013, 0.017]);
    bloco(solidos, '#6d402a', [cx, 0.164, -1.948], [2.638, 0.049, 0.036]);

    for (let i = 0; i < 7; i++) {
      disco(
        metais,
        '#b18a5e',
        [-0.707 + i * 0.419, 0.924, -1.928],
        0.008,
        0.008,
        0.008,
        8,
        [metade, 0, 0],
      );
    }
  } else if (astra) {
    bloco(solidos, '#748c83', [cx, 0.534, -1.954], [2.626, 0.769, 0.029]);

    const w = 2.603 / 15;
    const h = 0.729 / 4;

    for (let j = 0; j < 4; j++) {
      for (let i = 0; i < 15; i++) {
        const x = cx - 1.3015 + (i + 0.5) * w;
        const y = 0.17 + (j + 0.5) * h;

        bloco(
          solidos,
          '#98ada2',
          [x, y, -1.942],
          [w - 0.006, h - 0.006, 0.019],
        );

        const rec: Ret = [
          FRENTE[0] + i * FRENTE[2] / 15,
          FRENTE[1] + (3 - j) * FRENTE[3] / 4,
          FRENTE[2] / 15,
          FRENTE[3] / 4,
        ];

        plano(
          decorados,
          '#ffffff',
          [x, y, -1.927],
          w - 0.005,
          h - 0.005,
          frente,
          rec,
        );
      }
    }

    bloco(solidos, p.cor, [cx, 0.927, -1.947], [2.649, 0.071, 0.04]);
    bloco(metais, aco, [cx, 0.883, -1.94], [2.634, 0.014, 0.023]);
    bloco(solidos, p.escura, [cx, 0.158, -1.947], [2.646, 0.038, 0.036]);

    for (const lado of [-1, 1]) {
      bloco(
        metais, aco, [cx + lado * 1.318, 0.542, -1.95], [0.024, 0.794, 0.041],
      );
    }
  } else {
    bloco(solidos, p.escura, [cx, 0.554, -1.953], [2.641, 0.79, 0.033]);
    plano(decorados, '#ffffff', [cx, 0.545, -1.931], 2.609, 0.763, frente, FRENTE);

    for (const y of [0.162, 0.637, 0.916]) {
      bloco(metais, aco, [cx, y, -1.939], [2.641, 0.027, 0.027], 0.009);
    }

    for (const lado of [-1, 1]) {
      bloco(
        metais, aco, [cx + lado * 1.313, 0.548, -1.946],
        [0.046, 0.8, 0.042], 0.017,
      );
    }

    for (let i = 0; i < 3; i++) {
      const y = 0.331 + i * 0.062;
      const comprimento = 1.52 - Math.abs(i - 1) * 0.21;
      bloco(metais, aco, [cx, y, -1.93], [comprimento, 0.018, 0.01]);
    }
  }

  bloco(solidos, p.sombra, [cx, 0.966, cz], [2.657, 0.042, 0.523]);
  bloco(solidos, p.pedra, [cx, 1.009, cz], [2.7, 0.082, 0.55], 0.019);
  plano(decorados, '#ffffff', [cx, 1.055, cz], 2.658, 0.508, cima, TAMPO);

  bloco(
    metais,
    neon ? aco : tom(aco, 0.78),
    [cx, 0.985, -1.927],
    [2.651, neon ? 0.026 : 0.012, 0.007],
  );

  // Caixa com a tela voltada para quem atende.
  local([-0.557, 1.059, -2.207], [0, -0.075, 0], () => {
    sombra(0, 0.004, 0.005, 0.46, 0.389);

    bloco(solidos, borracha, [0, 0.038, 0], [0.37, 0.073, 0.317], 0.013);
    bloco(metais, acoEscuro, [0, 0.051, 0.159], [0.346, 0.019, 0.012]);
    bloco(solidos, preto, [0, 0.049, 0.168], [0.09, 0.012, 0.009]);

    bloco(solidos, '#49454a', [0, 0.087, -0.009], [0.261, 0.03, 0.205], 0.01);
    bloco(metais, acoEscuro, [0, 0.161, 0.017], [0.067, 0.145, 0.067], 0.011);

    local([0, 0.258, -0.009], [0.19, 0, 0], () => {
      bloco(solidos, '#39383d', [0, 0, 0], [0.335, 0.212, 0.047], 0.014);

      bloco(solidos, preto, [0, 0, -0.023], [0.315, 0.19, 0.014]);
      plano(
        decorados,
        '#ffffff',
        [0, 0, -0.035],
        0.293,
        0.166,
        [0, Math.PI, 0],
        TELA,
      );

      bloco(solidos, '#454349', [0, -0.014, 0.03], [0.146, 0.111, 0.022], 0.007);

      for (let i = 0; i < 6; i++) {
        bloco(
          solidos, '#23242a', [-0.112 + i * 0.013, 0.058, 0.026],
          [0.006, 0.033, 0.007],
        );
      }

      bloco(solidos, p.escura, [0.095, -0.052, 0.026], [0.086, 0.025, 0.008]);
      plano(acesos, p.clara, [0.119, -0.051, 0.035], 0.013, 0.006);
    });

    bloco(solidos, '#514d4b', [0.101, 0.117, -0.083], [0.127, 0.043, 0.089]);
    bloco(solidos, creme, [0.101, 0.143, -0.084], [0.082, 0.011, 0.058]);
  });

  // Bandejas empilhadas com bordas levantadas.
  local([-0.124, 1.06, -2.184], [0, 0.048, 0], () => {
    sombra(0, 0.004, 0, 0.432, 0.364);

    for (let i = 0; i < 6; i++) {
      const cor = i % 3 === 0 ? p.escura : i % 3 === 1 ? p.cor : tom(p.cor, 0.72);
      local(
        [(rnd(920 + i) - 0.5) * 0.015, i * 0.019, (rnd(950 + i) - 0.5) * 0.012],
        [0, (rnd(980 + i) - 0.5) * 0.057, 0],
        () => {
          bloco(solidos, cor, [0, 0.008, 0], [0.339, 0.012, 0.26]);

          for (const lado of [-1, 1]) {
            bloco(solidos, cor, [0, 0.019, lado * 0.13], [0.344, 0.023, 0.012]);
            bloco(solidos, cor, [lado * 0.166, 0.019, 0], [0.012, 0.023, 0.252]);
          }
        },
      );
    }

    bloco(solidos, '#b6a78c', [0, 0.116, 0], [0.297, 0.008, 0.217]);
    for (let i = 0; i < 3; i++) {
      plano(
        solidos,
        tom(p.escura, 0.85),
        [-0.098 + i * 0.029, 0.125, 0.004],
        0.008,
        0.166,
        cima,
      );
    }
  });

  function guardanapeiro(pos: Vec, angulo: number): void {
    local(pos, [0, angulo, 0], () => {
      sombra(0, 0.004, 0, 0.208, 0.163);
      bloco(metais, aco, [0, 0.069, 0], [0.147, 0.135, 0.111], 0.016);
      bloco(solidos, p.escura, [0, 0.016, 0], [0.151, 0.026, 0.116], 0.008);
      bloco(solidos, borracha, [0, 0.075, 0.057], [0.113, 0.054, 0.012], 0.006);
      bloco(solidos, '#c3bba7', [0, 0.08, 0.065], [0.097, 0.039, 0.007]);
      face(
        solidos, '#c9c1af',
        [-0.048, 0.085, 0.071],
        [0.045, 0.085, 0.071],
        [0.034, 0.144, 0.098],
        [-0.042, 0.14, 0.1],
      );

      bloco(solidos, '#605a55', [0, 0.138, -0.006], [0.104, 0.008, 0.022]);
      bloco(solidos, creme, [0.004, 0.15, -0.007], [0.086, 0.023, 0.011]);
    });
  }

  function bisnaga(pos: Vec, cor: string, escala: number): void {
    local(pos, [0, 0, 0], () => {
      const s = escala;

      sombra(0, 0.004, 0, 0.137 * s, 0.137 * s);

      perfil(
        solidos,
        cor,
        origem,
        [
          [0.001, 0.003 * s],
          [0.039 * s, 0.003 * s],
          [0.044 * s, 0.014 * s],
          [0.044 * s, 0.135 * s],
          [0.04 * s, 0.153 * s],
          [0.027 * s, 0.168 * s],
          [0.026 * s, 0.178 * s],
        ],
        12,
      );

      disco(
        solidos, '#b4a789', [0, 0.181 * s, 0],
        0.031 * s, 0.031 * s, 0.019 * s, 12,
      );
      disco(
        solidos, cor, [0, 0.212 * s, 0],
        0.008 * s, 0.019 * s, 0.049 * s, 10,
      );
      disco(
        solidos, tom(cor, 0.58), [0, 0.238 * s, 0],
        0.008 * s, 0.008 * s, 0.008 * s, 8,
      );
      disco(
        solidos, tom(cor, 1.13), [0, 0.054 * s, 0],
        0.045 * s, 0.045 * s, 0.013 * s, 12, frente, true,
      );
    });
  }

  guardanapeiro([0.171, 1.06, -2.088], -0.09);
  bisnaga([0.337, 1.06, -2.111], '#a83a27', 1);
  bisnaga([0.448, 1.06, -2.152], '#d3a02b', 0.96);

  local([0.176, 1.06, -2.328], frente, () => {
    sombra(0, 0.004, 0, 0.19, 0.165);
    disco(metais, aco, [0, 0.065, 0], 0.061, 0.052, 0.127, 14);
    disco(solidos, '#4a4140', [0, 0.132, 0], 0.054, 0.054, 0.009, 14);
    anel(metais, aco, [0, 0.135, 0], 0.058, 0.005, 14);

    for (let i = 0; i < 13; i++) {
      const a = i * 2.39996;
      const r = 0.014 + rnd(160 + i) * 0.027;
      const x = Math.cos(a) * r;
      const z = Math.sin(a) * r;
      const h = 0.216 + rnd(330 + i) * 0.062;
      const tx = x * 1.36;
      const tz = z * 1.35;

      haste(
        solidos,
        i % 3 === 0 ? p.cor : '#c7b99d',
        [x, 0.127, z],
        [tx, h, tz],
        0.0045,
        6,
      );
      haste(
        solidos,
        i % 3 === 0 ? '#c4b89f' : p.cor,
        [tx * 0.96, h - 0.024, tz * 0.96],
        [tx, h - 0.014, tz],
        0.0049,
        6,
      );
    }
  });

  // Estufa com duas prateleiras e frente inclinada.
  local([0.87, 1.059, -2.2], frente, () => {
    sombra(0, 0.004, 0, 0.79, 0.54);

    bloco(metais, acoEscuro, [0, 0.031, 0], [0.678, 0.058, 0.433], 0.012);
    bloco(metais, aco, [0, 0.057, 0.002], [0.665, 0.023, 0.417], 0.008);
    bloco(solidos, p.escura, [0, 0.032, 0.217], [0.632, 0.021, 0.009]);
    bloco(acesos, '#ecab56', [0.231, 0.034, 0.226], [0.043, 0.009, 0.005]);

    for (const lado of [-1, 1]) {
      const x = lado * 0.321;
      bloco(metais, aco, [x, 0.235, -0.2], [0.022, 0.369, 0.021]);
      haste(metais, aco, [x, 0.06, 0.201], [x, 0.303, 0.177], 0.011);
      haste(metais, aco, [x, 0.303, 0.177], [x, 0.413, 0.099], 0.011);
      haste(metais, aco, [x, 0.412, 0.1], [x, 0.412, -0.2], 0.011);

      if (lado > 0) {
        face(
          vidros, '#ffffff',
          [x, 0.068, 0.195],
          [x, 0.068, -0.19],
          [x, 0.405, -0.19],
          [x, 0.405, 0.093],
        );
        face(
          vidros, '#ffffff',
          [x, 0.068, 0.195],
          [x, 0.405, 0.093],
          [x, 0.296, 0.17],
          [x, 0.292, 0.173],
        );
      } else {
        face(
          vidros, '#ffffff',
          [x, 0.068, -0.19],
          [x, 0.068, 0.195],
          [x, 0.405, 0.093],
          [x, 0.405, -0.19],
        );
        face(
          vidros, '#ffffff',
          [x, 0.068, 0.195],
          [x, 0.292, 0.173],
          [x, 0.296, 0.17],
          [x, 0.405, 0.093],
        );
      }
    }

    face(
      vidros, '#ffffff',
      [-0.315, 0.066, 0.201],
      [0.315, 0.066, 0.201],
      [0.315, 0.302, 0.177],
      [-0.315, 0.302, 0.177],
    );
    face(
      vidros, '#ffffff',
      [-0.315, 0.302, 0.177],
      [0.315, 0.302, 0.177],
      [0.315, 0.409, 0.1],
      [-0.315, 0.409, 0.1],
    );

    bloco(metais, aco, [0, 0.22, -0.014], [0.639, 0.012, 0.347]);
    bloco(metais, acoEscuro, [0, 0.214, 0.163], [0.632, 0.017, 0.014]);

    bloco(metais, aco, [0, 0.423, -0.046], [0.67, 0.035, 0.327], 0.009);
    bloco(solidos, p.escura, [0, 0.425, 0.114], [0.633, 0.027, 0.012]);
    bloco(acesos, '#eeb26d', [0, 0.397, 0.063], [0.581, 0.012, 0.026]);
    bloco(acesos, '#d7904e', [0, 0.203, 0.123], [0.59, 0.008, 0.013]);

    bloco(
      solidos, '#66503a', [0, 0.232, -0.203], [0.618, 0.318, 0.009],
    );

    // Papel dobrado com abas e cinta de cor.
    function embrulho(x: number, y: number, z: number, i: number): void {
      const cor = i % 3 === 0 ? '#c59e65' : i % 3 === 1 ? '#c8b287' : '#b99162';
      const cinta = i % 2 === 0 ? p.escura : '#975334';
      const s = 0.94 + rnd(1301 + i) * 0.07;

      local(
        [x, y, z],
        [0, (rnd(1400 + i) - 0.5) * 0.19, 0],
        () => {
          sombra(0, 0.004, 0, 0.192, 0.143);

          const w = 0.079 * s;
          const d = 0.06 * s;
          const h = 0.087 * s;

          const base: [number, number][] = [
            [w, d * 0.53],
            [w * 0.67, d],
            [-w * 0.67, d],
            [-w, d * 0.53],
            [-w, -d * 0.53],
            [-w * 0.67, -d],
            [w * 0.67, -d],
            [w, -d * 0.53],
          ];

          const ponto = (j: number, altura: number, fator: number): Vec => {
            const v = base[j % 8];
            return [v[0] * fator, altura, v[1] * fator];
          };

          for (let j = 0; j < 8; j++) {
            const k = j + 1;
            const variacao = 0.88 + rnd(1590 + i * 17 + j) * 0.18;

            face(
              solidos, tom(cor, variacao),
              ponto(j, 0.006, 0.85),
              ponto(j, h * 0.52, 1),
              ponto(k, h * 0.52, 1),
              ponto(k, 0.006, 0.85),
            );
            face(
              solidos, tom(cor, variacao * 1.04),
              ponto(j, h * 0.52, 1),
              ponto(j, h, 0.72),
              ponto(k, h, 0.72),
              ponto(k, h * 0.52, 1),
            );

            const a = ponto(j, h, 0.72);
            const b = ponto(k, h, 0.72);
            face(solidos, cor, a, [0, h + 0.007, 0], [0, h + 0.007, 0], b);
          }

          face(
            solidos, tom(cor, 0.77),
            [-w * 0.69, h * 0.36, d + 0.002],
            [w * 0.69, h * 0.36, d + 0.002],
            [w * 0.13, h * 0.83, d * 0.877],
            [-w * 0.12, h * 0.83, d * 0.877],
          );

          face(
            solidos, cinta,
            [-0.019, 0.013, d * 0.94 + 0.006],
            [0.019, 0.013, d * 0.94 + 0.006],
            [0.019, h * 0.54, d + 0.006],
            [-0.019, h * 0.54, d + 0.006],
          );
          face(
            solidos, cinta,
            [-0.019, h * 0.54, d + 0.006],
            [0.019, h * 0.54, d + 0.006],
            [0.019, h + 0.008, d * 0.67],
            [-0.019, h + 0.008, d * 0.67],
          );
          plano(solidos, cinta, [0, h + 0.012, -0.001], 0.038, d * 1.43, cima);
          plano(solidos, '#c8ad79', [0, h + 0.017, 0.009], 0.024, 0.012, cima);
        },
      );
    }

    for (let nivel = 0; nivel < 2; nivel++) {
      for (let fila = 0; fila < 2; fila++) {
        for (let i = 0; i < 3; i++) {
          const id = nivel * 6 + fila * 3 + i;
          if (id === 8) continue;

          embrulho(
            -0.202 + i * 0.202 + (rnd(1660 + id) - 0.5) * 0.014,
            nivel === 0 ? 0.071 : 0.229,
            fila === 0 ? 0.072 : -0.084,
            id,
          );
        }
      }
    }
  });

  // Copos encaixados, com as bordas expostas.
  function copos(x: number, z: number, n: number): void {
    local([x, 1.059, z], [0, 0, 0], () => {
      sombra(0, 0.005, 0, 0.155, 0.154);

      const h = 0.126 + (n - 1) * 0.013;

      perfil(
        solidos,
        '#c6b89e',
        origem,
        [
          [0.002, 0.004],
          [0.036, 0.004],
          [0.046, 0.125],
          [0.047, h],
          [0.042, h],
          [0.041, h - 0.031],
        ],
        14,
      );

      disco(solidos, '#776657', [0, h - 0.029, 0], 0.041, 0.041, 0.007, 14);
      disco(solidos, p.cor, [0, 0.071, 0], 0.045, 0.041, 0.032, 14, frente, true);

      for (let i = 0; i < n; i++) {
        disco(
          solidos,
          i % 3 === 0 ? '#b8a68b' : '#cfc4ab',
          [0, 0.126 + i * 0.013, 0],
          0.05,
          0.049,
          0.007,
          14,
          frente,
          true,
        );
      }
    });
  }

  copos(1.309, -2.091, 6);
  copos(1.322, -2.289, 9);

  // Máquina de refrigerante.
  local([1.655, 1.059, -2.244], frente, () => {
    sombra(0, 0.005, 0.01, 0.539, 0.51);

    bloco(solidos, '#35363a', [0, 0.37, -0.067], [0.415, 0.736, 0.25], 0.023);
    bloco(metais, acoEscuro, [0, 0.057, 0.005], [0.438, 0.109, 0.397], 0.016);
    bloco(solidos, '#22262a', [0, 0.115, 0.075], [0.384, 0.023, 0.22]);

    for (let i = 0; i < 10; i++) {
      bloco(
        metais, aco, [-0.1665 + i * 0.037, 0.132, 0.076],
        [0.017, 0.013, 0.193],
      );
    }

    bloco(metais, aco, [0, 0.114, 0.191], [0.409, 0.032, 0.019]);

    for (const lado of [-1, 1]) {
      bloco(
        metais, aco, [lado * 0.202, 0.332, -0.008],
        [0.024, 0.484, 0.196], 0.008,
      );
    }

    bloco(solidos, '#222327', [0, 0.334, 0.066], [0.372, 0.398, 0.017]);
    bloco(metais, acoEscuro, [0, 0.477, 0.112], [0.417, 0.102, 0.178], 0.013);
    bloco(solidos, p.cor, [0, 0.63, 0.006], [0.449, 0.223, 0.396], 0.024);

    bloco(metais, aco, [0, 0.629, 0.204], [0.426, 0.203, 0.024], 0.009);
    plano(acesos, '#e5d7c0', [0, 0.63, 0.222], 0.398, 0.168, frente, BEBIDAS);

    bloco(solidos, p.escura, [0, 0.751, -0.005], [0.412, 0.018, 0.354]);
    bloco(acesos, '#d7bc8b', [0, 0.514, 0.177], [0.359, 0.009, 0.034]);

    const botoes = ['#993b2c', '#bf9432', p.escura];

    for (let i = 0; i < 3; i++) {
      const x = (i - 1) * 0.123;

      bloco(solidos, preto, [x, 0.459, 0.189], [0.097, 0.105, 0.049], 0.009);
      bloco(solidos, botoes[i], [x, 0.473, 0.214], [0.078, 0.058, 0.013], 0.004);
      bloco(solidos, '#baa98d', [x, 0.475, 0.224], [0.042, 0.008, 0.005]);

      disco(metais, aco, [x, 0.394, 0.157], 0.026, 0.02, 0.046, 10);
      disco(solidos, preto, [x, 0.366, 0.157], 0.021, 0.014, 0.025, 10);

      bloco(
        metais, acoEscuro, [x, 0.31, 0.117], [0.023, 0.129, 0.012],
        0, [-0.14, 0, 0],
      );
      bloco(metais, aco, [x, 0.252, 0.128], [0.048, 0.039, 0.015], 0.006);
    }
  });

  // Mesa alta junto à vitrine esquerda.
  const mesaX = -1.872;
  const mesaZ = -0.863;

  sombra(mesaX, 0.006, mesaZ, 0.756, 1.693);

  for (const z of [-1.387, -0.338]) {
    bloco(metais, acoEscuro, [-1.875, 0.053, z], [0.482, 0.043, 0.051]);
    bloco(metais, acoEscuro, [-2.076, 0.492, z], [0.049, 0.91, 0.052]);
    bloco(metais, acoEscuro, [-1.675, 0.492, z], [0.049, 0.91, 0.052]);

    for (const x of [-2.076, -1.675]) {
      disco(solidos, borracha, [x, 0.022, z], 0.035, 0.037, 0.034, 8);
    }

    haste(metais, acoEscuro, [-2.07, 0.696, z], [-1.675, 0.941, z], 0.016);
  }

  haste(metais, aco, [-1.665, 0.273, -1.39], [-1.665, 0.273, -0.334], 0.019, 10);
  bloco(solidos, p.escura, [mesaX, 0.931, mesaZ], [0.495, 0.069, 1.264]);

  bloco(
    solidos,
    opus ? p.madeira : p.pedra,
    [mesaX, 0.982, mesaZ],
    [0.568, 0.066, 1.367],
    0.019,
  );

  if (opus) {
    plano(
      decorados, '#ffffff', [mesaX, 1.02, mesaZ],
      0.532, 1.33, cima, FRENTE,
    );
  } else {
    plano(
      decorados, '#ffffff', [mesaX, 1.02, mesaZ],
      1.326, 0.531, [-metade, 0, metade], TAMPO,
    );
  }

  bloco(
    metais,
    neon ? aco : p.escura,
    [-1.591, 0.967, mesaZ],
    [0.013, 0.024, 1.324],
  );

  guardanapeiro([-2.021, 1.025, -0.838], 0.31);
  bisnaga([-1.933, 1.025, -0.988], '#a6452c', 0.83);
  bisnaga([-2.042, 1.025, -1.042], '#c79629', 0.79);

  function banqueta(x: number, z: number, angulo: number): void {
    local([x, 0, z], [0, angulo, 0], () => {
      sombra(0, 0.006, 0, 0.549, 0.525);

      perfil(
        metais,
        acoEscuro,
        origem,
        [
          [0.002, 0.013],
          [0.18, 0.013],
          [0.194, 0.024],
          [0.193, 0.039],
          [0.165, 0.053],
          [0.076, 0.079],
          [0.039, 0.099],
        ],
        16,
      );
      disco(solidos, borracha, [0, 0.009, 0], 0.183, 0.183, 0.014, 16);
      disco(metais, aco, [0, 0.362, 0], 0.031, 0.036, 0.548, 14);
      disco(metais, acoEscuro, [0, 0.126, 0], 0.043, 0.045, 0.051, 12);

      anel(metais, aco, [0, 0.272, 0], 0.155, 0.011, 16);

      for (let i = 0; i < 3; i++) {
        const a = i * Math.PI * 2 / 3;
        haste(
          metais,
          acoEscuro,
          [0, 0.288, 0],
          [Math.cos(a) * 0.153, 0.271, Math.sin(a) * 0.153],
          0.008,
        );
      }

      disco(metais, acoEscuro, [0, 0.641, 0], 0.15, 0.054, 0.064, 16);
      disco(metais, aco, [0, 0.677, 0], 0.191, 0.183, 0.026, 18);

      perfil(
        solidos,
        p.couro,
        origem,
        [
          [0.002, 0.689],
          [0.174, 0.689],
          [0.19, 0.698],
          [0.195, 0.731],
          [0.183, 0.753],
          [0.15, 0.763],
          [0.002, 0.77],
        ],
        18,
      );

      anel(solidos, tom(p.couro, 1.25), [0, 0.744, 0], 0.188, 0.005, 18);

      if (neon) {
        for (const lado of [-1, 1]) {
          haste(
            metais,
            aco,
            [0.105, 0.657, lado * 0.115],
            [0.179, 0.907, lado * 0.115],
            0.012,
          );
        }

        bloco(
          solidos, p.couro, [0.175, 0.914, 0],
          [0.063, 0.114, 0.321], 0.025, [0, 0, -0.08],
        );
      }
    });
  }

  banqueta(-1.284, -0.505, -0.08);
  banqueta(-1.278, -1.224, 0.115);

  // Vaso alto e folhas dobradas, com duas faces geométricas.
  local([1.66, 0, -0.592], [0, 0.26, 0], () => {
    sombra(0, 0.006, 0, 0.677, 0.598);

    const vaso = opus ? '#9f5834' : astra ? '#78998b' : '#9c4565';

    perfil(
      solidos,
      vaso,
      origem,
      [
        [0.002, 0.013],
        [0.126, 0.013],
        [0.141, 0.039],
        [0.178, 0.472],
        [0.19, 0.502],
        [0.188, 0.54],
        [0.164, 0.54],
        [0.16, 0.493],
      ],
      18,
    );

    disco(solidos, '#473627', [0, 0.508, 0], 0.164, 0.164, 0.018, 18);
    anel(metais, opus ? '#ab8259' : aco, [0, 0.482, 0], 0.179, 0.008, 18);
    anel(solidos, tom(vaso, 0.68), [0, 0.091, 0], 0.148, 0.007, 18);

    const verdes = astra
      ? ['#38694f', '#497c5d', '#5a8c65', '#2e5948']
      : ['#43623c', '#607e47', '#537345', '#35553b'];

    for (let i = 0; i < 17; i++) {
      const a = i * 2.39996 + rnd(1900 + i) * 0.34;
      const dx = Math.cos(a);
      const dz = Math.sin(a);
      const sx = -dz;
      const sz = dx;

      const r = 0.029 + rnd(1950 + i) * 0.073;
      const altura = 0.324 + rnd(2000 + i) * 0.375;
      const alcance = 0.083 + rnd(2050 + i) * 0.211;
      const largura = 0.038 + rnd(2100 + i) * 0.044;
      const curva = 0.09 + rnd(2150 + i) * 0.099;
      const cor = verdes[i % verdes.length];

      const centro = (t: number): Vec => {
        const deslocamento = r + alcance * t * t;
        return [
          dx * deslocamento + sx * 0.022 * Math.sin(t * 4),
          0.523 + altura * t + curva * Math.sin(Math.PI * t),
          dz * deslocamento + sz * 0.022 * Math.sin(t * 4),
        ];
      };

      const borda = (t: number, lado: number): Vec => {
        const v = centro(t);
        const w = largura * Math.pow(Math.max(0.001, Math.sin(t * Math.PI)), 0.72);
        return [
          v[0] + sx * w * lado,
          v[1] - w * 0.46 + lado * w * 0.12,
          v[2] + sz * w * lado,
        ];
      };

      haste(solidos, '#425c38', [dx * r, 0.507, dz * r], centro(0.36), 0.005, 6);

      for (let j = 0; j < 4; j++) {
        const t = j / 4;
        const u = (j + 1) / 4;
        const a0 = centro(t);
        const a1 = centro(u);
        const l0 = borda(t, -1);
        const l1 = borda(u, -1);
        const r0 = borda(t, 1);
        const r1 = borda(u, 1);

        face(solidos, tom(cor, 1.1), a0, a1, l1, l0);
        face(solidos, cor, a0, r0, r1, a1);
        face(solidos, tom(cor, 0.63), l0, l1, a1, a0);
        face(solidos, tom(cor, 0.7), a1, r1, r0, a0);
      }
    }

    for (let i = 0; i < 9; i++) {
      const a = i * 2.39;
      const r = 0.056 + rnd(2300 + i) * 0.087;
      disco(
        solidos,
        i % 2 === 0 ? '#776044' : '#66533e',
        [Math.cos(a) * r, 0.521, Math.sin(a) * r],
        0.013,
        0.017,
        0.012,
        6,
      );
    }
  });

  // Seis malhas finais, sem grupos de materiais internos.
  const materialSolido = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.66,
    metalness: 0.035,
  });

  const materialMetal = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.49,
    metalness: 0.43,
  });

  const materialDecorado = new THREE.MeshStandardMaterial({
    map: decoracao,
    vertexColors: true,
    roughness: opus ? 0.72 : 0.59,
    metalness: 0.025,
  });

  const materialAceso = new THREE.MeshBasicMaterial({
    map: iluminacao,
    vertexColors: true,
    color: '#ffffff',
    toneMapped: true,
  });

  const materialVidro = new THREE.MeshBasicMaterial({
    map: texturaVidro(),
    vertexColors: true,
    transparent: true,
    depthWrite: false,
    opacity: 0.85,
  });

  const materialSombra = new THREE.MeshBasicMaterial({
    map: texturaSombra(),
    vertexColors: true,
    transparent: true,
    depthWrite: false,
    opacity: 0.79,
  });

  function fecha(
    lote: Lote,
    material: THREE.Material,
    nome: string,
    projeta: boolean,
    recebe: boolean,
    ordem = 0,
  ): void {
    if (lote.length === 0) return;

    const geo = mergeGeometries(lote, false);
    if (!geo) {
      throw new Error(`Não foi possível unir as geometrias de ${nome}.`);
    }

    for (const parte of lote) parte.dispose();
    lote.length = 0;

    geo.computeBoundingBox();
    geo.computeBoundingSphere();

    const objeto = malha(geo, material);
    objeto.name = `${q}-${nome}`;
    objeto.castShadow = projeta;
    objeto.receiveShadow = recebe;
    objeto.renderOrder = ordem;
    g.add(objeto);
  }

  fecha(solidos, materialSolido, 'mobiliario', true, true);
  fecha(metais, materialMetal, 'ferragens', true, true);
  fecha(decorados, materialDecorado, 'revestimentos', false, true);
  fecha(acesos, materialAceso, 'iluminacao', false, false);
  fecha(sombras, materialSombra, 'contato', false, false, 1);
  fecha(vidros, materialVidro, 'vidros', false, false, 2);

  function acende(d: number): void {
    const intensidade = Math.min(1, Math.max(0.04, d));
    materialAceso.color.setScalar(intensidade * 0.93);
  }

  acende(1);

  return {g, acende};
}
