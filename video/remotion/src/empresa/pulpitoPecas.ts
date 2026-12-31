import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {caixa, COR, foto, grupo, malha, type Marca, mat, NOME, pinta, rnd, type Vec} from './base.ts';
import {desenhaSimbolo} from './locais.ts';

const TAU = Math.PI * 2;
const INCLINA = 0.1;
const COS_I = Math.cos(INCLINA);
const SIN_I = Math.sin(INCLINA);
const TAMPO_POS: Vec = [0, 1.035, 0.55];
const TAMPO_TOPO = 0.0225;

// Converte coordenadas locais do tampo inclinado para o mundo.
function doTampo(lx: number, ly: number, lz: number): THREE.Vector3 {
  return new THREE.Vector3(
    TAMPO_POS[0] + lx,
    TAMPO_POS[1] + ly * COS_I - lz * SIN_I,
    TAMPO_POS[2] + ly * SIN_I + lz * COS_I,
  );
}

// Retângulo arredondado portátil (sem depender de CanvasRenderingContext2D.roundRect).
function retRedondo(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  r: number,
): void {
  const rr = Math.min(r, w * 0.5, h * 0.5);
  c.beginPath();
  c.moveTo(x + rr, y);
  c.arcTo(x + w, y, x + w, y + h, rr);
  c.arcTo(x + w, y + h, x, y + h, rr);
  c.arcTo(x, y + h, x, y, rr);
  c.arcTo(x, y, x + w, y, rr);
  c.closePath();
}

// Desenha texto ajustando escala horizontal se ultrapassar larguraMax.
function textoAjustado(
  c: CanvasRenderingContext2D,
  txt: string,
  x: number,
  y: number,
  larguraMax: number,
): void {
  const w = c.measureText(txt).width;
  if (w > larguraMax && w > 0) {
    c.save();
    c.translate(x, y);
    c.scale(larguraMax / w, 1);
    c.fillText(txt, 0, 0);
    c.restore();
  } else {
    c.fillText(txt, x, y);
  }
}

// Normaliza atributos e remove índice para mergeGeometries seguro.
function prepara(
  geo: THREE.BufferGeometry,
  pos?: Vec,
  rot?: Vec,
  corVertice?: THREE.Color,
): THREE.BufferGeometry {
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  geo.dispose();

  if (rot) {
    g.applyMatrix4(
      new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rot[0], rot[1], rot[2])),
    );
  }
  if (pos) g.translate(pos[0], pos[1], pos[2]);

  if (!g.getAttribute('normal')) g.computeVertexNormals();
  const count = g.getAttribute('position').count;
  if (!g.getAttribute('uv')) {
    g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(count * 2), 2));
  }

  for (const nome of Object.keys(g.attributes)) {
    if (nome !== 'position' && nome !== 'normal' && nome !== 'uv' && nome !== 'color') {
      g.deleteAttribute(nome);
    }
  }

  if (corVertice) {
    const cores = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      cores[i * 3] = corVertice.r;
      cores[i * 3 + 1] = corVertice.g;
      cores[i * 3 + 2] = corVertice.b;
    }
    g.setAttribute('color', new THREE.Float32BufferAttribute(cores, 3));
  } else if (g.getAttribute('color')) {
    g.deleteAttribute('color');
  }

  return g;
}

function une(partes: THREE.BufferGeometry[], nome: string): THREE.BufferGeometry {
  const g = partes.length === 1 ? partes[0] : mergeGeometries(partes, false);
  if (partes.length > 1) {
    for (const p of partes) p.dispose();
  }
  if (!g) throw new Error(`Falha ao unir geometrias de ${nome}.`);
  g.computeBoundingBox();
  g.computeBoundingSphere();
  return g;
}

function transforma(
  geo: THREE.BufferGeometry,
  matriz: THREE.Matrix4,
  corVertice?: THREE.Color,
): THREE.BufferGeometry {
  const g = prepara(geo, undefined, undefined, corVertice);
  g.applyMatrix4(matriz);
  return g;
}

function caixaCh(w: number, h: number, d: number, segs = 1, r = 0.006): THREE.BufferGeometry {
  return new RoundedBoxGeometry(w, h, d, segs, r);
}

// Moldura retangular em meia-esquadria 45° com chanfro frontal no plano XY (40 tris).
function molduraChanfradaXY(
  largura: number,
  altura: number,
  espBarra: number,
  prof: number,
  chanfro: number,
): THREE.BufferGeometry {
  const hw = largura * 0.5;
  const hh = altura * 0.5;
  const iw = hw - espBarra;
  const ih = hh - espBarra;
  const ch = Math.min(chanfro, espBarra * 0.35, prof * 0.45);
  const zB = -prof * 0.5;
  const zF = prof * 0.5;
  const zM = zF - ch;

  const sinais: Array<[number, number]> = [
    [-1, -1],
    [1, -1],
    [1, 1],
    [-1, 1],
  ];

  const pos: number[] = [];
  const uv: number[] = [];
  const quad = (a: Vec, b: Vec, c: Vec, d: Vec): void => {
    pos.push(...a, ...b, ...c, ...a, ...c, ...d);
    uv.push(0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1);
  };

  for (let k = 0; k < 4; k++) {
    const [sx0, sy0] = sinais[k];
    const [sx1, sy1] = sinais[(k + 1) % 4];

    const e0B: Vec = [sx0 * hw, sy0 * hh, zB];
    const e1B: Vec = [sx1 * hw, sy1 * hh, zB];
    const e0M: Vec = [sx0 * hw, sy0 * hh, zM];
    const e1M: Vec = [sx1 * hw, sy1 * hh, zM];
    const fe0: Vec = [sx0 * (hw - ch), sy0 * (hh - ch), zF];
    const fe1: Vec = [sx1 * (hw - ch), sy1 * (hh - ch), zF];
    const fi0: Vec = [sx0 * (iw + ch), sy0 * (ih + ch), zF];
    const fi1: Vec = [sx1 * (iw + ch), sy1 * (ih + ch), zF];
    const i0M: Vec = [sx0 * iw, sy0 * ih, zM];
    const i1M: Vec = [sx1 * iw, sy1 * ih, zM];
    const i0B: Vec = [sx0 * iw, sy0 * ih, zB];
    const i1B: Vec = [sx1 * iw, sy1 * ih, zB];

    quad(fe0, fe1, fi1, fi0); // frente (+z)
    quad(e0M, e1M, fe1, fe0); // chanfro externo
    quad(e0B, e1B, e1M, e0M); // lateral externa
    quad(fi0, fi1, i1M, i0M); // chanfro interno
    quad(i0M, i1M, i1B, i0B); // lateral interna
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

// Filete retangular contínuo de 4 barras no plano XY (48 tris).
function fileteRetXY(
  lista: THREE.BufferGeometry[],
  largura: number,
  altura: number,
  espBarra: number,
  prof: number,
  pos: Vec,
  rot?: Vec,
): void {
  const hw = largura * 0.5;
  const hh = altura * 0.5;
  const hb = espBarra * 0.5;
  const internosH = Math.max(0.01, altura - espBarra * 2);
  const m = new THREE.Matrix4().compose(
    new THREE.Vector3(...pos),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(rot?.[0] ?? 0, rot?.[1] ?? 0, rot?.[2] ?? 0)),
    new THREE.Vector3(1, 1, 1),
  );
  const partes: Array<[Vec, Vec]> = [
    [[largura, espBarra, prof], [0, hh - hb, 0]],
    [[largura, espBarra, prof], [0, -hh + hb, 0]],
    [[espBarra, internosH, prof], [-hw + hb, 0, 0]],
    [[espBarra, internosH, prof], [hw - hb, 0, 0]],
  ];
  for (const [dim, off] of partes) {
    lista.push(
      transforma(
        caixa(dim[0], dim[1], dim[2]),
        m.clone().multiply(new THREE.Matrix4().makeTranslation(off[0], off[1], off[2])),
      ),
    );
  }
}

// Haste flexível tipo pescoço de ganso com ondulação sutil de gomos.
function hasteFlexivel(
  curva: THREE.CatmullRomCurve3,
  segs = 24,
  lados = 8,
  rMedio = 0.0052,
  amp = 0.00072,
  ciclos = 12,
): THREE.BufferGeometry {
  const frames = curva.computeFrenetFrames(segs, false);
  const pos: number[] = [];
  const uv: number[] = [];
  const idx: number[] = [];
  const bOk = new THREE.Vector3();

  for (let i = 0; i <= segs; i++) {
    const t = i / segs;
    const p = curva.getPointAt(t);
    const T = frames.tangents[i];
    const N = frames.normals[i];
    bOk.crossVectors(T, N).normalize();

    const ponta = Math.min(1, t * 7, (1 - t) * 7);
    const r = rMedio + amp * Math.sin(t * ciclos * TAU) * ponta;

    for (let j = 0; j < lados; j++) {
      const a = (j / lados) * TAU;
      const ca = Math.cos(a);
      const sa = Math.sin(a);
      pos.push(
        p.x + r * (ca * N.x + sa * bOk.x),
        p.y + r * (ca * N.y + sa * bOk.y),
        p.z + r * (ca * N.z + sa * bOk.z),
      );
      uv.push(j / lados, t);
    }
  }

  for (let i = 0; i < segs; i++) {
    for (let j = 0; j < lados; j++) {
      const jn = (j + 1) % lados;
      const a = i * lados + j;
      const b = i * lados + jn;
      const c = (i + 1) * lados + jn;
      const d = (i + 1) * lados + j;
      idx.push(a, b, c, a, c, d);
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// Garra (clip) em U abraçando o corpo do microfone (eixo Y, abertura voltada para +z).
function garraEmU(rInt = 0.0112, rExt = 0.0152, altura = 0.025, segs = 6): THREE.BufferGeometry {
  const hh = altura * 0.5;
  const angIni = Math.PI * 0.28;
  const angFim = TAU - angIni;
  const pos: number[] = [];
  const uv: number[] = [];
  const quad = (a: Vec, b: Vec, c: Vec, d: Vec): void => {
    pos.push(...a, ...b, ...c, ...a, ...c, ...d);
    uv.push(0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1);
  };

  const pt = (r: number, ang: number, y: number): Vec => [r * Math.sin(ang), y, r * Math.cos(ang)];

  for (let i = 0; i < segs; i++) {
    const a0 = angIni + (i / segs) * (angFim - angIni);
    const a1 = angIni + ((i + 1) / segs) * (angFim - angIni);

    const e0b = pt(rExt, a0, -hh);
    const e1b = pt(rExt, a1, -hh);
    const e1t = pt(rExt, a1, hh);
    const e0t = pt(rExt, a0, hh);

    const i0b = pt(rInt, a0, -hh);
    const i1b = pt(rInt, a1, -hh);
    const i1t = pt(rInt, a1, hh);
    const i0t = pt(rInt, a0, hh);

    quad(e0b, e1b, e1t, e0t); // face externa
    quad(i1b, i0b, i0t, i1t); // face interna
    quad(e0t, e1t, i1t, i0t); // topo (+y)
    quad(i0b, i1b, e1b, e0b); // base (-y)
  }

  // Tampas das duas pontas da mandíbula em U.
  quad(pt(rInt, angIni, -hh), pt(rExt, angIni, -hh), pt(rExt, angIni, hh), pt(rInt, angIni, hh));
  quad(pt(rExt, angFim, -hh), pt(rInt, angFim, -hh), pt(rInt, angFim, hh), pt(rExt, angFim, hh));

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

// -----------------------------------------------------------------------------
// Texturas procedurais (espuma, cubos de canal, folha, marca e sombra)
// -----------------------------------------------------------------------------

function texturaEspuma(): THREE.CanvasTexture {
  return pinta(256, 256, (c) => {
    c.fillStyle = '#e8e7e3';
    c.fillRect(0, 0, 256, 256);

    for (let i = 0; i < 3800; i++) {
      const s = 4100 + i * 7;
      const x = rnd(s) * 256;
      const y = rnd(s + 1) * 256;
      const r = 0.7 + rnd(s + 2) * 1.9;
      const escuro = rnd(s + 3) > 0.28;
      c.fillStyle = escuro
        ? `rgba(40,40,38,${0.18 + rnd(s + 4) * 0.34})`
        : `rgba(255,254,250,${0.12 + rnd(s + 5) * 0.18})`;
      c.beginPath();
      c.arc(x, y, r, 0, TAU);
      c.fill();
    }
  }, true);
}

type Canal = {
  linhas: string[];
  rodape: string;
  fundo: string;
  faixa: string;
  texto: string;
  acento: string;
  espuma: string;
  icone: 'nove' | 'ondas' | 'folha' | 'tela' | 'mic';
};

const CANAIS: Canal[] = [
  {
    linhas: ['CANAL', '9'],
    rodape: 'JORNALISMO',
    fundo: '#872420',
    faixa: '#1c181a',
    texto: '#d4cfc2',
    acento: '#c88c38',
    espuma: '#9e2a25',
    icone: 'nove',
  },
  {
    linhas: ['RÁDIO', 'URBANA'],
    rodape: 'IMPRENSA',
    fundo: '#1d4075',
    faixa: '#11223d',
    texto: '#d4cfc2',
    acento: '#4fa3b8',
    espuma: '#254f99',
    icone: 'ondas',
  },
  {
    linhas: ['JORNAL', 'DA VILA'],
    rodape: 'IMPRENSA',
    fundo: '#8a641b',
    faixa: '#1e1a14',
    texto: '#d4cfc2',
    acento: '#c7a454',
    espuma: '#b88924',
    icone: 'folha',
  },
  {
    linhas: ['TV', 'CIDADE'],
    rodape: 'IMPRENSA',
    fundo: '#363b44',
    faixa: '#215f63',
    texto: '#d4cfc2',
    acento: '#5ea8a4',
    espuma: '#9a9a96',
    icone: 'tela',
  },
  {
    linhas: ['PODCAST'],
    rodape: 'EP. AO VIVO',
    fundo: '#1e5436',
    faixa: '#132e20',
    texto: '#d4cfc2',
    acento: '#85b368',
    espuma: '#266e46',
    icone: 'mic',
  },
];

// Atlas 3x2 (2048x1366): 5 faces de canal + 1 célula de tampa escura.
function atlasCanais(): THREE.CanvasTexture {
  const W = 2048;
  const H = 1366;
  const cw = W / 3;
  const ch = H / 2;

  return pinta(W, H, (c) => {
    c.fillStyle = '#1d1f24';
    c.fillRect(0, 0, W, H);

    CANAIS.forEach((canal, idx) => {
      const col = idx % 3;
      const lin = Math.floor(idx / 3);
      const ox = col * cw;
      const oy = lin * ch;
      const largSegura = cw - 96;

      c.save();
      c.beginPath();
      c.rect(ox, oy, cw, ch);
      c.clip();
      c.translate(ox, oy);

      const grad = c.createLinearGradient(0, 0, 0, ch);
      grad.addColorStop(0, canal.fundo);
      grad.addColorStop(1, canal.faixa);
      c.fillStyle = grad;
      c.fillRect(0, 0, cw, ch);

      c.fillStyle = canal.faixa;
      c.fillRect(0, 0, cw, 92);
      c.fillRect(0, ch - 86, cw, 86);
      c.fillStyle = canal.acento;
      c.fillRect(0, 92, cw, 16);
      c.fillRect(0, ch - 98, cw, 12);

      c.strokeStyle = 'rgba(216,211,198,0.18)';
      c.lineWidth = 10;
      c.strokeRect(24, 24, cw - 48, ch - 48);

      // Emblema geométrico no topo da canopla.
      c.save();
      c.translate(cw * 0.5, 48);
      c.fillStyle = canal.acento;
      c.strokeStyle = canal.acento;
      c.lineWidth = 7;
      if (canal.icone === 'nove') {
        c.beginPath();
        c.arc(0, 0, 22, 0, TAU);
        c.stroke();
        c.beginPath();
        c.arc(0, 0, 8, 0, TAU);
        c.fill();
      } else if (canal.icone === 'ondas') {
        for (const r of [12, 22, 32]) {
          c.beginPath();
          c.arc(0, 12, r, Math.PI * 1.18, Math.PI * 1.82);
          c.stroke();
        }
      } else if (canal.icone === 'folha') {
        c.fillRect(-34, -14, 68, 8);
        c.fillRect(-34, 0, 44, 6);
        c.fillRect(-34, 12, 56, 6);
      } else if (canal.icone === 'tela') {
        c.strokeRect(-26, -16, 52, 32);
        c.fillRect(-10, -6, 20, 12);
      } else {
        retRedondo(c, -10, -20, 20, 28, 10);
        c.fill();
        c.beginPath();
        c.arc(0, 2, 18, 0.15, Math.PI - 0.15);
        c.stroke();
      }
      c.restore();

      // Tipografia validada com measureText.
      c.fillStyle = canal.texto;
      c.textAlign = 'center';
      c.textBaseline = 'middle';

      if (canal.linhas.length === 1) {
        c.font = '900 108px Poppins';
        textoAjustado(c, canal.linhas[0], cw * 0.5, ch * 0.5, largSegura);
      } else if (canal.linhas[1] === '9') {
        c.font = '800 84px Poppins';
        textoAjustado(c, canal.linhas[0], cw * 0.5, ch * 0.33, largSegura);
        c.font = '900 220px Poppins';
        textoAjustado(c, canal.linhas[1], cw * 0.5, ch * 0.62, largSegura);
      } else {
        c.font = '900 104px Poppins';
        textoAjustado(c, canal.linhas[0], cw * 0.5, ch * 0.40, largSegura);
        c.font = '900 94px Poppins';
        textoAjustado(c, canal.linhas[1], cw * 0.5, ch * 0.60, largSegura);
      }

      c.font = '700 30px "JetBrains Mono"';
      c.fillStyle = canal.acento;
      textoAjustado(c, canal.rodape, cw * 0.5, ch - 43, largSegura);

      // Desgaste sutil nas bordas e cantos da canopla (uso real de imprensa).
      const vin = c.createRadialGradient(cw * 0.5, ch * 0.5, cw * 0.34, cw * 0.5, ch * 0.5, cw * 0.72);
      vin.addColorStop(0, 'rgba(0,0,0,0)');
      vin.addColorStop(1, 'rgba(10,10,12,0.28)');
      c.fillStyle = vin;
      c.fillRect(0, 0, cw, ch);

      for (let d = 0; d < 28; d++) {
        const s = 6300 + idx * 197 + d * 13;
        const borda = d % 4;
        const px = borda === 0 ? 4 + rnd(s) * 26 : borda === 1 ? cw - 30 + rnd(s) * 26 : rnd(s) * cw;
        const py = borda === 2 ? 4 + rnd(s + 1) * 24 : borda === 3 ? ch - 28 + rnd(s + 1) * 24 : rnd(s + 1) * ch;
        c.fillStyle = rnd(s + 2) > 0.45 ? 'rgba(214,208,196,0.14)' : 'rgba(12,12,14,0.20)';
        c.fillRect(px, py, 3 + rnd(s + 3) * 14, 2 + rnd(s + 4) * 5);
      }

      c.restore();
    });

    // 6ª célula (col 2, lin 1): plástico fosco escuro das tampas e chanfros.
    const tx = cw * 2;
    const ty = ch;
    c.fillStyle = '#202228';
    c.fillRect(tx, ty, cw, ch);
    c.strokeStyle = '#32353f';
    c.lineWidth = 14;
    c.beginPath();
    c.arc(tx + cw * 0.5, ty + ch * 0.5, cw * 0.24, 0, TAU);
    c.stroke();
  });
}

function texturaFolhaDiscurso(): THREE.CanvasTexture {
  const W = 1024;
  const H = 1280;
  return pinta(W, H, (c) => {
    c.fillStyle = '#cfc9ba';
    c.fillRect(0, 0, W, H);

    // Fibras leves do papel.
    for (let i = 0; i < 3200; i++) {
      const s = 9200 + i * 5;
      c.fillStyle = i % 3 === 0 ? 'rgba(72,62,46,0.07)' : 'rgba(235,229,212,0.09)';
      c.fillRect(rnd(s) * W, rnd(s + 1) * H, 1 + rnd(s + 2) * 3, 1 + rnd(s + 3) * 1.5);
    }

    // Margem vertical discreta de bloco pautado.
    c.fillStyle = 'rgba(130,52,48,0.18)';
    c.fillRect(796, 170, 2, H - 240);

    // Cabeçalho do discurso.
    c.fillStyle = '#262522';
    c.font = '700 28px "JetBrains Mono"';
    c.textAlign = 'left';
    c.fillText('PRONUNCIAMENTO · IMPRENSA', 88, 118);
    c.fillStyle = '#5c584e';
    c.textAlign = 'right';
    c.fillText('PÁG. 01 / 02', W - 88, 118);

    c.fillStyle = '#2e2c27';
    c.fillRect(88, 140, W - 176, 5);
    c.fillRect(88, 152, W - 176, 2);

    // Tópicos de texto com destaques de marca-texto.
    const paragrafos = [
      {y: 220, linhas: 5, destaque: 1},
      {y: 470, linhas: 6, destaque: 3},
      {y: 760, linhas: 5, destaque: -1},
      {y: 1010, linhas: 3, destaque: 0},
    ];

    paragrafos.forEach((p, pi) => {
      c.fillStyle = '#36342f';
      c.beginPath();
      c.arc(98, p.y + 8, 7, 0, TAU);
      c.fill();

      for (let l = 0; l < p.linhas; l++) {
        const y = p.y + l * 38;
        const maxX = l === p.linhas - 1 ? 520 + rnd(pi * 31 + l) * 210 : 776;

        if (l === p.destaque) {
          c.fillStyle = 'rgba(186,154,56,0.34)';
          c.fillRect(124, y - 4, maxX - 124, 24);
        }

        let x = l === 0 ? 128 : 124;
        let wIdx = 0;
        while (x < maxX - 24) {
          const s = 15000 + pi * 500 + l * 41 + wIdx * 11;
          const lw = Math.min(24 + rnd(s) * 92, maxX - x);
          c.fillStyle = rnd(s + 1) > 0.3 ? '#34322d' : '#4a473f';
          c.fillRect(x, y, lw, 11 + rnd(s + 2) * 3);
          x += lw + 12 + rnd(s + 3) * 10;
          wIdx++;
        }
      }
    });

    // Anotações legíveis na margem a caneta azul e vermelha.
    c.save();
    c.translate(822, 566);
    c.rotate(-0.07);
    c.fillStyle = '#21407a';
    c.font = '700 34px "JetBrains Mono"';
    c.textAlign = 'left';
    c.fillText('PAUSA', 0, 0);
    c.strokeStyle = '#21407a';
    c.lineWidth = 4;
    c.beginPath();
    c.moveTo(-4, 12);
    c.quadraticCurveTo(54, 16, 112, 8);
    c.stroke();
    c.restore();

    // Seta apontando para o destaque central.
    c.strokeStyle = '#21407a';
    c.lineWidth = 4;
    c.lineCap = 'round';
    c.beginPath();
    c.moveTo(816, 588);
    c.quadraticCurveTo(790, 594, 760, 592);
    c.lineTo(776, 581);
    c.moveTo(760, 592);
    c.lineTo(775, 604);
    c.stroke();

    c.save();
    c.translate(812, 1020);
    c.rotate(0.05);
    c.fillStyle = '#7e2a26';
    c.font = '700 28px "JetBrains Mono"';
    c.textAlign = 'left';
    c.fillText('OLHAR', 0, 0);
    c.fillText('CÂMERA', 0, 32);
    c.restore();

    c.strokeStyle = '#25447a';
    c.lineWidth = 5;
    c.beginPath();
    c.moveTo(124, 1142);
    c.quadraticCurveTo(380, 1134, 650, 1144);
    c.stroke();

    c.strokeStyle = '#7e2a26';
    c.lineWidth = 4;
    c.beginPath();
    c.ellipse(235, 258, 128, 22, -0.02, 0, TAU);
    c.stroke();
  });
}

function texturaSombraContato(): THREE.CanvasTexture {
  const S = 512;
  return pinta(S, S, (c) => {
    c.clearRect(0, 0, S, S);

    c.save();
    c.translate(S * 0.5, S * 0.5);
    c.scale(1.0, 0.78);
    const ext = c.createRadialGradient(0, 0, 70, 0, 0, 245);
    ext.addColorStop(0, 'rgba(6,5,8,0.88)');
    ext.addColorStop(0.55, 'rgba(6,5,8,0.52)');
    ext.addColorStop(0.82, 'rgba(6,5,8,0.16)');
    ext.addColorStop(1, 'rgba(6,5,8,0)');
    c.fillStyle = ext;
    c.fillRect(-256, -256, 512, 512);
    c.restore();

    const padX = 96;
    const padY = 128;
    c.fillStyle = 'rgba(4,4,6,0.92)';
    retRedondo(c, padX, padY, S - padX * 2, S - padY * 2, 24);
    c.fill();

    // Sombras sutis dos dois feixes de cabos entrando sob o rodapé frontal.
    for (const cx of [146, 366]) {
      const g = c.createRadialGradient(cx, S - 108, 4, cx, S - 108, 38);
      g.addColorStop(0, 'rgba(6,5,8,0.58)');
      g.addColorStop(1, 'rgba(6,5,8,0)');
      c.fillStyle = g;
      c.fillRect(cx - 42, S - 150, 84, 84);
    }
  });
}

// Atlas 2048x1338: metade esquerda 1024x1338 (razão exata 0.540 x 0.706 = 1:1), direita = medalhão.
const ATLAS_M_W = 2048;
const ATLAS_M_H = 1338;

function materialMarca(q: Marca): THREE.MeshStandardMaterial {
  const corMarca = COR[q];
  const nomeEmpresa = NOME[q];
  const W = ATLAS_M_W;
  const H = ATLAS_M_H;
  const mx = 1536;
  const my = H * 0.5;

  const corTex = pinta(W, H, (c) => {
    // Metade esquerda (0..1024): painel frontal recuado (proporção real 1:1).
    const bg = c.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#171a24');
    bg.addColorStop(0.55, '#11141d');
    bg.addColorStop(1, '#0d1018');
    c.fillStyle = bg;
    c.fillRect(0, 0, 1024, H);

    // Linhas escovadas sutis no fundo.
    for (let i = 0; i < 160; i++) {
      const x = i * 6.4;
      c.fillStyle = i % 2 === 0 ? 'rgba(216,211,198,0.018)' : 'rgba(0,0,0,0.04)';
      c.fillRect(x, 0, 3, H);
    }

    // Halo suave e sombra de oclusão atrás do medalhão (centro em y = 0.648 -> ~455 px do topo).
    const cyMed = 455;
    const halo = c.createRadialGradient(512, cyMed, 220, 512, cyMed, 480);
    halo.addColorStop(0, `${corMarca}38`);
    halo.addColorStop(0.65, `${corMarca}10`);
    halo.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = halo;
    c.fillRect(0, 0, 1024, H);

    const aoMed = c.createRadialGradient(512, cyMed + 22, 260, 512, cyMed + 22, 345);
    aoMed.addColorStop(0, 'rgba(2,3,6,0.72)');
    aoMed.addColorStop(1, 'rgba(2,3,6,0)');
    c.fillStyle = aoMed;
    c.fillRect(140, cyMed - 340, 744, 720);

    // Vinheta de oclusão ambiental nas 4 bordas internas do nicho recuado.
    const bordas: Array<[number, number, number, number, number, number, number, number]> = [
      [0, 0, 0, 115, 0, 0, 1024, 115],
      [0, H, 0, H - 115, 0, H - 115, 1024, 115],
      [0, 0, 96, 0, 0, 0, 96, H],
      [1024, 0, 1024 - 96, 0, 1024 - 96, 0, 96, H],
    ];
    for (const [x0, y0, x1, y1, rx, ry, rw, rh] of bordas) {
      const g = c.createLinearGradient(x0, y0, x1, y1);
      g.addColorStop(0, 'rgba(2,3,6,0.68)');
      g.addColorStop(1, 'rgba(2,3,6,0)');
      c.fillStyle = g;
      c.fillRect(rx, ry, rw, rh);
    }

    // Moldura gráfica dupla no painel.
    c.strokeStyle = corMarca;
    c.lineWidth = 8;
    c.strokeRect(42, 42, 940, H - 84);
    c.strokeStyle = 'rgba(216,211,198,0.22)';
    c.lineWidth = 3;
    c.strokeRect(62, 62, 900, H - 124);

    // Linha divisória abaixo do medalhão.
    c.fillStyle = corMarca;
    c.fillRect(160, 868, 704, 8);
    c.fillStyle = 'rgba(216,211,198,0.35)';
    c.fillRect(340, 888, 344, 3);

    // Nome da empresa (1:1 sem distorção) em off-white controlado.
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.font = '900 186px Poppins';
    c.fillStyle = '#d8d3c6';
    textoAjustado(c, nomeEmpresa, 512, 1025, 860);

    // Subtítulo maior para leitura confortável de 3 a 5 m.
    c.font = '700 42px "JetBrains Mono"';
    c.fillStyle = corMarca;
    textoAjustado(c, 'COLETIVA DE IMPRENSA', 512, 1178, 860);

    // Metade direita (1024..2048): medalhão circular 1:1 do emblema em relevo.
    c.fillStyle = '#181c26';
    c.fillRect(1024, 0, 1024, H);

    const fundoMed = c.createRadialGradient(mx, my - 40, 40, mx, my, 474);
    fundoMed.addColorStop(0, '#1e2433');
    fundoMed.addColorStop(0.75, '#12151f');
    fundoMed.addColorStop(1, '#0c0e15');
    c.fillStyle = fundoMed;
    c.beginPath();
    c.arc(mx, my, 474, 0, TAU);
    c.fill();

    c.strokeStyle = corMarca;
    c.lineWidth = 20;
    c.beginPath();
    c.arc(mx, my, 442, 0, TAU);
    c.stroke();

    c.strokeStyle = 'rgba(216,211,198,0.28)';
    c.lineWidth = 5;
    c.beginPath();
    c.arc(mx, my, 410, 0, TAU);
    c.stroke();

    desenhaSimbolo(c, q, mx, my, 302);
  });

  // Mapa emissivo seletivo (emissiveIntensity = 0.72 <= 0.8).
  const emiTex = pinta(W, H, (c) => {
    c.fillStyle = '#000000';
    c.fillRect(0, 0, W, H);

    c.strokeStyle = corMarca;
    c.globalAlpha = 0.55;
    c.lineWidth = 8;
    c.strokeRect(42, 42, 940, H - 84);
    c.fillStyle = corMarca;
    c.fillRect(160, 868, 704, 8);

    c.globalAlpha = 0.65;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.font = '900 186px Poppins';
    c.fillStyle = '#cfc9bc';
    textoAjustado(c, nomeEmpresa, 512, 1025, 860);

    c.globalAlpha = 0.58;
    c.font = '700 42px "JetBrains Mono"';
    c.fillStyle = corMarca;
    textoAjustado(c, 'COLETIVA DE IMPRENSA', 512, 1178, 860);

    c.globalAlpha = 0.82;
    c.strokeStyle = corMarca;
    c.lineWidth = 18;
    c.beginPath();
    c.arc(mx, my, 442, 0, TAU);
    c.stroke();

    c.globalAlpha = 0.92;
    desenhaSimbolo(c, q, mx, my, 302);
    c.globalAlpha = 1;
  });

  return new THREE.MeshStandardMaterial({
    map: corTex,
    emissive: new THREE.Color('#ffffff'),
    emissiveMap: emiTex,
    emissiveIntensity: 0.72,
    roughness: 0.48,
    metalness: 0.14,
  });
}

// -----------------------------------------------------------------------------
// Geometrias customizadas (painel/medalhão, cubo de canal, folha, copo e água)
// -----------------------------------------------------------------------------

function geometriaPainelEMedalhao(): THREE.BufferGeometry {
  const partes: THREE.BufferGeometry[] = [];

  // Placa frontal recuada: 0.540 x 0.706, centrada em (0, 0.535, 0.752), voltada para +z.
  const placa = new THREE.PlaneGeometry(0.54, 0.706, 1, 1);
  const uvPlaca = placa.getAttribute('uv');
  for (let i = 0; i < uvPlaca.count; i++) {
    uvPlaca.setX(i, uvPlaca.getX(i) * 0.5);
  }
  partes.push(prepara(placa, [0, 0.535, 0.752]));

  // Medalhão circular em relevo 3D (48 lados) centrado em (0, 0.648, 0.752).
  const lados = 48;
  const cx = 0;
  const cy = 0.648;
  const zBase = 0.752;
  const zBorda = 0.764;
  const zFrente = 0.769;
  const rBase = 0.156;
  const rBorda = 0.153;
  const rFrente = 0.145;

  // Raios em UV compensados pelo aspecto do atlas 2048x1338 (círculo perfeito 1:1).
  const duF = 474 / ATLAS_M_W;
  const dvF = 474 / ATLAS_M_H;
  const duB = 498 / ATLAS_M_W;
  const dvB = 498 / ATLAS_M_H;

  const pos: number[] = [];
  const uv: number[] = [];
  const pushV = (x: number, y: number, z: number, u: number, v: number): void => {
    pos.push(x, y, z);
    uv.push(u, v);
  };
  const uEsc = 0.52;
  const vEsc = 0.04;

  for (let i = 0; i < lados; i++) {
    const a0 = (i / lados) * TAU;
    const a1 = ((i + 1) / lados) * TAU;
    const c0 = Math.cos(a0);
    const s0 = Math.sin(a0);
    const c1 = Math.cos(a1);
    const s1 = Math.sin(a1);

    const u0 = 0.75 + c0 * duF;
    const v0 = 0.5 + s0 * dvF;
    const u1 = 0.75 + c1 * duF;
    const v1 = 0.5 + s1 * dvF;
    pushV(cx, cy, zFrente, 0.75, 0.5);
    pushV(cx + rFrente * c0, cy + rFrente * s0, zFrente, u0, v0);
    pushV(cx + rFrente * c1, cy + rFrente * s1, zFrente, u1, v1);

    const ub0 = 0.75 + c0 * duB;
    const vb0 = 0.5 + s0 * dvB;
    const ub1 = 0.75 + c1 * duB;
    const vb1 = 0.5 + s1 * dvB;
    pushV(cx + rBorda * c0, cy + rBorda * s0, zBorda, ub0, vb0);
    pushV(cx + rBorda * c1, cy + rBorda * s1, zBorda, ub1, vb1);
    pushV(cx + rFrente * c1, cy + rFrente * s1, zFrente, u1, v1);

    pushV(cx + rBorda * c0, cy + rBorda * s0, zBorda, ub0, vb0);
    pushV(cx + rFrente * c1, cy + rFrente * s1, zFrente, u1, v1);
    pushV(cx + rFrente * c0, cy + rFrente * s0, zFrente, u0, v0);

    pushV(cx + rBase * c0, cy + rBase * s0, zBase, uEsc, vEsc);
    pushV(cx + rBase * c1, cy + rBase * s1, zBase, uEsc, vEsc);
    pushV(cx + rBorda * c1, cy + rBorda * s1, zBorda, uEsc, vEsc);

    pushV(cx + rBase * c0, cy + rBase * s0, zBase, uEsc, vEsc);
    pushV(cx + rBorda * c1, cy + rBorda * s1, zBorda, uEsc, vEsc);
    pushV(cx + rBorda * c0, cy + rBorda * s0, zBorda, uEsc, vEsc);
  }

  const med = new THREE.BufferGeometry();
  med.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  med.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  med.computeVertexNormals();
  partes.push(prepara(med));

  return une(partes, 'painel da marca');
}

// Cubo de canal de 4 faces (com chanfros laterais e UV mapeada no atlas 3x2).
function cuboCanal(indice: number): THREE.BufferGeometry {
  const s = 0.0225;
  const h = 0.0235;
  const b = 0.003;
  const si = s - b;
  const hi = h - b;

  const col = indice % 3;
  const lin = Math.floor(indice / 3);
  const u0 = col / 3 + 0.004;
  const u1 = (col + 1) / 3 - 0.004;
  const vTop = 1 - lin / 2 - 0.006;
  const vBot = 1 - (lin + 1) / 2 + 0.006;

  const tu0 = 2 / 3 + 0.02;
  const tu1 = 1 - 0.02;
  const tv0 = 0.02;
  const tv1 = 0.48;

  const pos: number[] = [];
  const uv: number[] = [];
  const quad = (
    p0: Vec,
    p1: Vec,
    p2: Vec,
    p3: Vec,
    ua: number,
    va: number,
    ub: number,
    vb: number,
  ): void => {
    pos.push(...p0, ...p1, ...p2, ...p0, ...p2, ...p3);
    uv.push(ua, va, ub, va, ub, vb, ua, va, ub, vb, ua, vb);
  };

  const faces: Array<{dir: [number, number]; right: [number, number]}> = [
    {dir: [0, 1], right: [1, 0]},
    {dir: [1, 0], right: [0, -1]},
    {dir: [0, -1], right: [-1, 0]},
    {dir: [-1, 0], right: [0, 1]},
  ];

  for (const f of faces) {
    const [nx, nz] = f.dir;
    const [rx, rz] = f.right;
    const p = (xr: number, y: number, d: number): Vec => [nx * d + rx * xr, y, nz * d + rz * xr];
    quad(p(-si, -hi, s), p(si, -hi, s), p(si, hi, s), p(-si, hi, s), u0, vBot, u1, vTop);
    quad(p(-si, hi, s), p(si, hi, s), p(si, h, si), p(-si, h, si), tu0, tv0, tu1, tv1);
    quad(p(-si, -h, si), p(si, -h, si), p(si, -hi, s), p(-si, -hi, s), tu0, tv0, tu1, tv1);
  }

  const cantos: Array<[Vec, Vec, Vec, Vec]> = [
    [[si, -hi, s], [s, -hi, si], [s, hi, si], [si, hi, s]],
    [[s, -hi, -si], [si, -hi, -s], [si, hi, -s], [s, hi, -si]],
    [[-si, -hi, -s], [-s, -hi, -si], [-s, hi, -si], [-si, hi, -s]],
    [[-s, -hi, si], [-si, -hi, s], [-si, hi, s], [-s, hi, si]],
  ];
  for (const [a, b0, c0, d0] of cantos) {
    quad(a, b0, c0, d0, tu0, tv0, tu1, tv1);
  }

  quad([-si, h, si], [si, h, si], [si, h, -si], [-si, h, -si], tu0, tv0, tu1, tv1);
  quad([-si, -h, -si], [si, -h, -si], [si, -h, si], [-si, -h, si], tu0, tv0, tu1, tv1);

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

// Folha de discurso: bloco fino com segunda folha desalinhada embaixo + folha superior curvada.
function geometriaFolhaDiscurso(): THREE.BufferGeometry {
  const w = 0.195;
  const d = 0.245;
  const nx = 8;
  const ny = 10;
  const yInf = 0.0042;
  // Folga >= 4.2 mm entre a folha inferior e a superfície impressa superior (zero z-fighting).
  const espBase = 0.0084;

  const curvaY = (u: number, v: number): number => {
    const levanta = Math.pow(u, 2.2) * Math.pow(1 - v, 2.0) * 0.0065;
    const dobraInf = Math.pow(1 - u, 2.0) * Math.pow(v, 2.4) * 0.0020;
    const ondaPapel = Math.sin(u * Math.PI) * Math.sin(v * Math.PI) * 0.0012;
    return espBase + levanta + dobraInf + ondaPapel;
  };

  const pos: number[] = [];
  const uv: number[] = [];
  const pt = (u: number, v: number, y: number): Vec => [(u - 0.5) * w, y, (v - 0.5) * d];
  const addQuad = (
    a: Vec,
    b: Vec,
    c: Vec,
    dd: Vec,
    ua: [number, number],
    ub: [number, number],
    uc: [number, number],
    ud: [number, number],
  ): void => {
    pos.push(...a, ...b, ...c, ...a, ...c, ...dd);
    uv.push(...ua, ...ub, ...uc, ...ua, ...uc, ...ud);
  };

  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    for (let i = 0; i < nx; i++) {
      const u0 = i / nx;
      const u1 = (i + 1) / nx;
      const p00 = pt(u0, v0, curvaY(u0, v0));
      const p10 = pt(u1, v0, curvaY(u1, v0));
      const p11 = pt(u1, v1, curvaY(u1, v1));
      const p01 = pt(u0, v1, curvaY(u0, v1));
      // UV orientada para leitura do orador em z = 0 olhando para +z.
      addQuad(p01, p11, p10, p00, [1 - u0, v1], [1 - u1, v1], [1 - u1, v0], [1 - u0, v0]);
    }
  }

  const uvBorda: [number, number] = [0.02, 0.02];
  for (let i = 0; i < nx; i++) {
    const u0 = i / nx;
    const u1 = (i + 1) / nx;
    addQuad(
      pt(u0, 1, yInf),
      pt(u1, 1, yInf),
      pt(u1, 1, curvaY(u1, 1)),
      pt(u0, 1, curvaY(u0, 1)),
      uvBorda,
      uvBorda,
      uvBorda,
      uvBorda,
    );
    addQuad(
      pt(u1, 0, yInf),
      pt(u0, 0, yInf),
      pt(u0, 0, curvaY(u0, 0)),
      pt(u1, 0, curvaY(u1, 0)),
      uvBorda,
      uvBorda,
      uvBorda,
      uvBorda,
    );
  }
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    addQuad(
      pt(1, v1, yInf),
      pt(1, v0, yInf),
      pt(1, v0, curvaY(1, v0)),
      pt(1, v1, curvaY(1, v1)),
      uvBorda,
      uvBorda,
      uvBorda,
      uvBorda,
    );
    addQuad(
      pt(0, v0, yInf),
      pt(0, v1, yInf),
      pt(0, v1, curvaY(0, v1)),
      pt(0, v0, curvaY(0, v0)),
      uvBorda,
      uvBorda,
      uvBorda,
      uvBorda,
    );
  }

  const folhaCima = new THREE.BufferGeometry();
  folhaCima.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  folhaCima.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  folhaCima.computeVertexNormals();

  // Segunda folha ligeiramente desalinhada por baixo, assentada no tampo (4.2 mm de altura).
  const folhaBaixo = caixa(w, yInf, d);
  const uvB = folhaBaixo.getAttribute('uv');
  for (let i = 0; i < uvB.count; i++) {
    uvB.setXY(i, 0.03 + uvB.getX(i) * 0.04, 0.03 + uvB.getY(i) * 0.04);
  }

  const mTampo = new THREE.Matrix4().compose(
    new THREE.Vector3(...TAMPO_POS),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(INCLINA, 0, 0)),
    new THREE.Vector3(1, 1, 1),
  );
  // Recuada para lz = -0.104 (folga limpa de > 25 mm da flange do microfone central).
  const mCima = mTampo.clone().multiply(
    new THREE.Matrix4().compose(
      new THREE.Vector3(-0.055, TAMPO_TOPO, -0.104),
      new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -0.065, 0)),
      new THREE.Vector3(1, 1, 1),
    ),
  );
  const mBaixo = mTampo.clone().multiply(
    new THREE.Matrix4().compose(
      new THREE.Vector3(-0.046, TAMPO_TOPO + 0.0021, -0.100),
      new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0.045, 0)),
      new THREE.Vector3(1, 1, 1),
    ),
  );

  return une([transforma(folhaCima, mCima), transforma(folhaBaixo, mBaixo)], 'folha de discurso');
}

// Copo de água com LatheGeometry de 48 lados (silhueta curva vista de perto).
function geometriaCopo(mCopo: THREE.Matrix4): THREE.BufferGeometry {
  const perfil: THREE.Vector2[] = [
    new THREE.Vector2(0.0, 0.0),
    new THREE.Vector2(0.0265, 0.0),
    new THREE.Vector2(0.028, 0.004),
    new THREE.Vector2(0.0305, 0.045),
    new THREE.Vector2(0.0345, 0.109),
    new THREE.Vector2(0.0348, 0.1125),
    new THREE.Vector2(0.0332, 0.114),
    new THREE.Vector2(0.0316, 0.112),
    new THREE.Vector2(0.028, 0.045),
    new THREE.Vector2(0.0242, 0.014),
    new THREE.Vector2(0.0, 0.013),
  ];
  const g = new THREE.LatheGeometry(perfil, 48);
  g.computeVertexNormals();
  return transforma(g, mCopo);
}

// Volume de água com 48 lados e superfície nivelada horizontalmente no mundo.
function geometriaAgua(mCopo: THREE.Matrix4): THREE.BufferGeometry {
  const lados = 48;
  const tanI = Math.tan(INCLINA);
  const yBase = 0.0155;
  const yTopo = 0.078;
  const rBase = 0.0226;
  const rTopo = 0.0282;
  const rMenisco = 0.0255;

  const pos: number[] = [];
  const uv: number[] = [];
  const v3 = (x: number, y: number, z: number): Vec => [x, y, z];
  const pushTri = (a: Vec, b: Vec, c: Vec): void => {
    pos.push(...a, ...b, ...c);
    uv.push(0.5, 0.5, 0.5, 0.5, 0.5, 0.5);
  };

  for (let i = 0; i < lados; i++) {
    const a0 = (i / lados) * TAU;
    const a1 = ((i + 1) / lados) * TAU;
    const c0 = Math.cos(a0);
    const s0 = Math.sin(a0);
    const c1 = Math.cos(a1);
    const s1 = Math.sin(a1);

    const z0t = -rTopo * s0;
    const z1t = -rTopo * s1;
    const z0m = -rMenisco * s0;
    const z1m = -rMenisco * s1;

    const yt0 = yTopo + z0t * tanI + 0.0012;
    const yt1 = yTopo + z1t * tanI + 0.0012;
    const ym0 = yTopo + z0m * tanI;
    const ym1 = yTopo + z1m * tanI;

    const b0 = v3(rBase * c0, yBase, -rBase * s0);
    const b1 = v3(rBase * c1, yBase, -rBase * s1);
    const t0 = v3(rTopo * c0, yt0, z0t);
    const t1 = v3(rTopo * c1, yt1, z1t);
    const m0 = v3(rMenisco * c0, ym0, z0m);
    const m1 = v3(rMenisco * c1, ym1, z1m);
    const centroTopo = v3(0, yTopo, 0);
    const centroBase = v3(0, yBase, 0);

    pushTri(b0, b1, t1);
    pushTri(b0, t1, t0);
    pushTri(t0, t1, m1);
    pushTri(t0, m1, m0);
    pushTri(m0, m1, centroTopo);
    pushTri(centroBase, b1, b0);
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return transforma(g, mCopo);
}

// Aplica cor da espuma com leve escurecimento de oclusão na base junto ao anel metálico.
function espumaColorida(
  perfil: THREE.Vector2[],
  lados: number,
  corHex: string,
  matriz: THREE.Matrix4,
): THREE.BufferGeometry {
  const baseCor = new THREE.Color(corHex);
  const g = prepara(new THREE.LatheGeometry(perfil, lados), undefined, undefined, baseCor);
  const pos = g.getAttribute('position');
  const cores = g.getAttribute('color');
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i);
    // y vai de -0.028 (base) a +0.0365 (topo): oclusão suave nos primeiros 16 mm.
    const k = Math.min(1, Math.max(0, (y + 0.028) / 0.018));
    const luz = 0.64 + 0.36 * (k * k * (3 - 2 * k));
    cores.setXYZ(i, baseCor.r * luz, baseCor.g * luz, baseCor.b * luz);
  }
  g.applyMatrix4(matriz);
  return g;
}

// -----------------------------------------------------------------------------
// Construtor principal do púlpito
// -----------------------------------------------------------------------------

export function pulpito(): {g: THREE.Group; marca: (q: Marca) => void} {
  const madeiraNobre: THREE.BufferGeometry[] = [];
  const madeiraEscura: THREE.BufferGeometry[] = [];
  const lataoPartes: THREE.BufferGeometry[] = [];
  const escuroPartes: THREE.BufferGeometry[] = [];
  const espumasPartes: THREE.BufferGeometry[] = [];
  const cubosPartes: THREE.BufferGeometry[] = [];

  const mTampo = new THREE.Matrix4().compose(
    new THREE.Vector3(...TAMPO_POS),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(INCLINA, 0, 0)),
    new THREE.Vector3(1, 1, 1),
  );

  // 1. RODAPÉ ESCALONADO COM RECUO INFERIOR DE 14 MM (para os cabos sumirem sob o corpo)
  madeiraEscura.push(
    // 4 sapatas recuadas + núcleo central (vão frontal livre em y = 0..0.014, z = 0.725..0.815).
    prepara(caixa(0.085, 0.014, 0.085), [-0.34, 0.007, 0.38]),
    prepara(caixa(0.085, 0.014, 0.085), [0.34, 0.007, 0.38]),
    prepara(caixa(0.085, 0.014, 0.085), [-0.34, 0.007, 0.68]),
    prepara(caixa(0.085, 0.014, 0.085), [0.34, 0.007, 0.68]),
    prepara(caixa(0.54, 0.014, 0.30), [0, 0.007, 0.52]),
    // Saia e degrau superior do rodapé.
    prepara(caixaCh(0.81, 0.042, 0.50, 1, 0.006), [0, 0.035, 0.565]),
    prepara(caixaCh(0.778, 0.038, 0.474, 1, 0.006), [0, 0.083, 0.562]),
  );
  lataoPartes.push(
    prepara(caixa(0.794, 0.008, 0.486), [0, 0.060, 0.563]),
  );

  // 2. CORPO PRINCIPAL EM MADEIRA NOBRE (0.74 x 1.0 x 0.44, centro em 0, 0.5, 0.56)
  madeiraNobre.push(
    prepara(caixa(0.74, 0.892, 0.405), [0, 0.544, 0.5425]),
    prepara(caixa(0.72, 0.042, 0.21), [0, 0.996, 0.45]),
    prepara(caixaCh(0.088, 0.892, 0.045, 1, 0.007), [-0.326, 0.544, 0.7575]),
    prepara(caixaCh(0.088, 0.892, 0.045, 1, 0.007), [0.326, 0.544, 0.7575]),
    prepara(caixaCh(0.576, 0.088, 0.045, 1, 0.007), [0, 0.946, 0.7575]),
    prepara(caixaCh(0.576, 0.072, 0.045, 1, 0.007), [0, 0.134, 0.7575]),
    prepara(caixa(0.66, 0.022, 0.16), [0, 0.64, 0.43]),
  );

  // 3. MOLDURAS CHANFRADAS EM MEIA-ESQUADRIA, CAPITÉIS E FILETES EMBUTIDOS DE LATÃO
  // Moldura frontal embutida de z = 0.749 a 0.773 (sem coplanaridade com placa em z = 0.752).
  madeiraEscura.push(
    prepara(molduraChanfradaXY(0.568, 0.734, 0.019, 0.024, 0.005), [0, 0.535, 0.761]),
    // Capitéis discretos no topo das pilastras sob o colarinho.
    prepara(caixa(0.098, 0.026, 0.054), [-0.326, 0.958, 0.759]),
    prepara(caixa(0.098, 0.026, 0.054), [0.326, 0.958, 0.759]),
  );
  fileteRetXY(lataoPartes, 0.544, 0.710, 0.008, 0.016, [0, 0.535, 0.758]);

  // Filete vertical embutido nas pilastras frontais (fora da faixa dos cabos).
  for (const lado of [-1, 1]) {
    lataoPartes.push(
      prepara(caixa(0.007, 0.74, 0.010), [lado * 0.354, 0.535, 0.779]),
    );
    // Moldura lateral chanfrada contínua + filete interno contínuo de latão (embutido 4 mm).
    const rotLat: Vec = [0, lado > 0 ? Math.PI * 0.5 : -Math.PI * 0.5, 0];
    madeiraEscura.push(
      prepara(molduraChanfradaXY(0.32, 0.71, 0.022, 0.014, 0.004), [lado * 0.372, 0.535, 0.555], rotLat),
    );
    fileteRetXY(lataoPartes, 0.278, 0.668, 0.007, 0.012, [lado * 0.371, 0.535, 0.555], rotLat);
  }

  // Aro 3D de latão embutido em z = 0.750..0.763 contornando o medalhão + 4 pinos de canto.
  const perfilAroMed: THREE.Vector2[] = [
    new THREE.Vector2(0.155, 0.0),
    new THREE.Vector2(0.163, 0.0),
    new THREE.Vector2(0.162, 0.010),
    new THREE.Vector2(0.155, 0.013),
  ];
  lataoPartes.push(
    prepara(new THREE.LatheGeometry(perfilAroMed, 48), [0, 0.648, 0.750], [Math.PI * 0.5, 0, 0]),
  );
  for (const sx of [-1, 1]) {
    for (const sy of [-1, 1]) {
      lataoPartes.push(
        prepara(
          new THREE.CylinderGeometry(0.006, 0.007, 0.007, 8),
          [sx * 0.242, 0.535 + sy * 0.324, 0.7545],
          [Math.PI * 0.5, 0, 0],
        ),
      );
    }
  }

  // 4. TAMPO PRINCIPAL INCLINADO (medidas exatas preservadas + quina arredondada)
  madeiraNobre.push(
    prepara(caixaCh(0.88, 0.045, 0.56, 3, 0.010), TAMPO_POS, [INCLINA, 0, 0]),
  );
  madeiraEscura.push(
    transforma(
      caixaCh(0.786, 0.044, 0.478, 1, 0.006),
      mTampo.clone().multiply(new THREE.Matrix4().makeTranslation(0, -0.041, 0.005)),
    ),
  );
  lataoPartes.push(
    transforma(
      caixa(0.798, 0.008, 0.49),
      mTampo.clone().multiply(new THREE.Matrix4().makeTranslation(0, -0.029, 0.005)),
    ),
  );

  // 5. PORTA-COPOS COM ARO ELEVADO E COPO DE ÁGUA (x = 0.34, atrás dos microfones)
  const mPortaCopos = mTampo
    .clone()
    .multiply(new THREE.Matrix4().makeTranslation(0.34, TAMPO_TOPO, -0.068));
  // Rebaixo de 5 mm abraçando a base do copo na inclinação de 5.7°.
  const perfilPorta: THREE.Vector2[] = [
    new THREE.Vector2(0, 0),
    new THREE.Vector2(0.043, 0),
    new THREE.Vector2(0.044, 0.009),
    new THREE.Vector2(0.039, 0.010),
    new THREE.Vector2(0.0315, 0.0095),
    new THREE.Vector2(0.0305, 0.005),
    new THREE.Vector2(0, 0.005),
  ];
  madeiraEscura.push(transforma(new THREE.LatheGeometry(perfilPorta, 32), mPortaCopos));

  const mCopo = mPortaCopos.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0.005, 0));
  const geoCopo = geometriaCopo(mCopo);
  const geoAgua = geometriaAgua(mCopo);

  // 6. CINCO MICROFONES DE IMPRENSA EM LEQUE + CABOS
  const lzBase = (0.62 - TAMPO_POS[2] - TAMPO_TOPO * SIN_I) / COS_I;
  const yBaseTampo = TAMPO_POS[1] + TAMPO_TOPO * COS_I - lzBase * SIN_I;
  const alturasPonta = [1.255, 1.278, 1.262, 1.280, 1.257];
  const perfilFlange: THREE.Vector2[] = [
    new THREE.Vector2(0.005, 0),
    new THREE.Vector2(0.0175, 0),
    new THREE.Vector2(0.016, 0.006),
    new THREE.Vector2(0.0105, 0.011),
    new THREE.Vector2(0.0055, 0.016),
  ];
  // Corpo do microfone com conector XLR escalonado e bota cônica de alívio na saída do cabo.
  const perfilCorpoMic: THREE.Vector2[] = [
    new THREE.Vector2(0, -0.160),
    new THREE.Vector2(0.0042, -0.160),
    new THREE.Vector2(0.0068, -0.146),
    new THREE.Vector2(0.0092, -0.142),
    new THREE.Vector2(0.0102, -0.124),
    new THREE.Vector2(0.0110, -0.092),
    new THREE.Vector2(0.0128, -0.028),
    new THREE.Vector2(0, -0.028),
  ];
  const perfilEspuma: THREE.Vector2[] = [
    new THREE.Vector2(0.0122, -0.028),
    new THREE.Vector2(0.0158, -0.024),
    new THREE.Vector2(0.0196, -0.012),
    new THREE.Vector2(0.0206, 0.004),
    new THREE.Vector2(0.0200, 0.019),
    new THREE.Vector2(0.0162, 0.030),
    new THREE.Vector2(0.0092, 0.035),
    new THREE.Vector2(0.0, 0.0365),
  ];

  const eixoY = new THREE.Vector3(0, 1, 0);

  for (let i = 0; i < 5; i++) {
    const canal = CANAIS[i];
    const xRef = (i - 2) * 0.085;
    const xBase = xRef * 1.7;
    const xPonta = (i - 2) * 0.068;
    const yPonta = alturasPonta[i];

    const basePos = new THREE.Vector3(xBase, yBaseTampo, 0.62);
    const pontaPos = new THREE.Vector3(xPonta, yPonta, 0.44);
    const dir = pontaPos.clone().sub(basePos).normalize();

    const frenteRef = new THREE.Vector3(-xPonta * 0.6, 0, 1).normalize();
    const direita = new THREE.Vector3().crossVectors(dir, frenteRef).normalize();
    const frente = new THREE.Vector3().crossVectors(direita, dir).normalize();
    const mMic = new THREE.Matrix4().makeBasis(direita, dir, frente);
    mMic.setPosition(pontaPos);

    // Flange de latão assentada no tampo inclinado.
    const mFlange = mTampo
      .clone()
      .multiply(new THREE.Matrix4().makeTranslation(xBase, TAMPO_TOPO, lzBase));
    lataoPartes.push(transforma(new THREE.LatheGeometry(perfilFlange, 12), mFlange));

    // Haste flexível ondulada saindo do tampo em curva até a garra.
    const pGarra = pontaPos.clone().addScaledVector(dir, -0.114);
    const pJunta = pGarra.clone().add(new THREE.Vector3(0, -0.022, 0.012));
    const curvaHaste = new THREE.CatmullRomCurve3([
      basePos.clone().add(new THREE.Vector3(0, 0.008, 0.001)),
      new THREE.Vector3(xBase * 0.96, yBaseTampo + 0.062, 0.634),
      new THREE.Vector3(xBase * 0.72 + xPonta * 0.28, (yBaseTampo + pJunta.y) * 0.52 + 0.022, 0.585),
      pJunta,
    ]);
    escuroPartes.push(prepara(hasteFlexivel(curvaHaste, 24, 8, 0.0052, 0.00072, 12)));

    // Garra em U + junta articulada + eixo e borboleta de aperto em latão.
    const qMic = new THREE.Quaternion().setFromUnitVectors(eixoY, dir);
    const mGarra = new THREE.Matrix4().compose(pGarra, qMic, new THREE.Vector3(1, 1, 1));
    escuroPartes.push(
      transforma(garraEmU(0.0110, 0.0150, 0.025, 6), mGarra),
      transforma(
        caixa(0.012, 0.028, 0.016),
        new THREE.Matrix4().makeTranslation(pJunta.x, pJunta.y + 0.008, pJunta.z),
      ),
    );
    lataoPartes.push(
      prepara(
        new THREE.CylinderGeometry(0.0040, 0.0040, 0.020, 8),
        [pJunta.x, pJunta.y + 0.005, pJunta.z],
        [0, 0, Math.PI * 0.5],
      ),
      prepara(
        caixa(0.004, 0.014, 0.009),
        [pJunta.x + (i < 2 ? -0.012 : 0.012), pJunta.y + 0.005, pJunta.z],
      ),
    );

    // Corpo do microfone com XLR cônico + anel aberto de latão na base da espuma.
    escuroPartes.push(transforma(new THREE.LatheGeometry(perfilCorpoMic, 10), mMic));
    lataoPartes.push(
      transforma(
        new THREE.CylinderGeometry(0.0136, 0.0132, 0.007, 14, 1, true),
        mMic.clone().multiply(new THREE.Matrix4().makeTranslation(0, -0.029, 0)),
      ),
    );

    // Cubo de canal (4 faces legíveis) logo abaixo da espuma.
    const mCubo = mMic.clone().multiply(new THREE.Matrix4().makeTranslation(0, -0.064, 0));
    cubosPartes.push(transforma(cuboCanal(i), mCubo));

    // Espuma texturizada com cor fechada e oclusão suave na base.
    espumasPartes.push(espumaColorida(perfilEspuma, 18, canal.espuma, mMic));

    // Cabo saindo da bota XLR, contornando a quina frontal do tampo e sumindo sob o rodapé.
    const ladoFeixe = i < 2 ? -1 : 1;
    const ordem = i < 2 ? i : i - 2;
    const xPilastra = ladoFeixe * (0.302 + ordem * 0.013);
    const pXlr = pontaPos.clone().addScaledVector(dir, -0.158);
    const xBordaTampo = i === 2 ? 0.14 : xBase + ladoFeixe * 0.020;
    const pBordaTampo = doTampo(xBordaTampo, TAMPO_TOPO + 0.006, 0.272);

    const pontosCabo: THREE.Vector3[] = [
      pXlr,
      pXlr.clone().add(new THREE.Vector3(ladoFeixe * 0.012, -0.044, 0.042)),
      doTampo(xBase + (i === 2 ? 0.06 : ladoFeixe * 0.014), TAMPO_TOPO + 0.0055, 0.155),
      pBordaTampo,
      // Ponto externo livre da quina frontal do tampo (face frontal em z = 0.830).
      new THREE.Vector3(xBordaTampo + ladoFeixe * 0.006, 1.000, 0.840),
      ...(i === 2 ? [new THREE.Vector3(0.23, 0.946, 0.816)] : []),
      new THREE.Vector3(xPilastra, 0.895 - ordem * 0.010, 0.793),
      new THREE.Vector3(xPilastra, 0.56, 0.789),
      new THREE.Vector3(xPilastra + ladoFeixe * 0.006, 0.16, 0.792),
      // Contorno externo dos dois degraus do rodapé e entrada física no vão inferior de 14 mm.
      new THREE.Vector3(xPilastra + ladoFeixe * 0.008, 0.088, 0.814),
      new THREE.Vector3(xPilastra + ladoFeixe * 0.010, 0.032, 0.826),
      new THREE.Vector3(xPilastra + ladoFeixe * 0.006, 0.007, 0.816),
      new THREE.Vector3(xPilastra * 0.84, 0.006, 0.758),
      new THREE.Vector3(xPilastra * 0.72, 0.006, 0.69),
    ];
    const curvaCabo = new THREE.CatmullRomCurve3(pontosCabo);
    escuroPartes.push(prepara(new THREE.TubeGeometry(curvaCabo, 22, 0.0028, 6, false)));
  }

  // Presilhas embutidas 5 mm na pilastra (z = 0.775..0.795) segurando os feixes de cabos.
  escuroPartes.push(
    prepara(caixa(0.034, 0.018, 0.020), [-0.308, 0.56, 0.785]),
    prepara(caixa(0.046, 0.018, 0.020), [0.315, 0.56, 0.785]),
  );

  // 7. MATERIAIS (metalness <= 0.5, roughness >= 0.45 em metais, sem transmission)
  const matNobre = foto('jacaranda', {cor: '#805237', r: 0.60, m: 0.02, esc: 1.5, rel: 0.65});
  const matEscura = foto('jacaranda', {cor: '#472a1b', r: 0.66, m: 0.02, esc: 1.8, rel: 0.55});
  const matLatao = mat('#b69156', {r: 0.48, m: 0.45});
  const matEscuro = mat('#25272e', {r: 0.52, m: 0.36});

  const texEsp = texturaEspuma();
  const matEspuma = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    vertexColors: true,
    map: texEsp,
    bumpMap: texEsp,
    bumpScale: 0.0022,
    roughness: 0.96,
    metalness: 0,
  });

  const matCubos = new THREE.MeshStandardMaterial({
    map: atlasCanais(),
    roughness: 0.54,
    metalness: 0.04,
  });

  const matFolha = new THREE.MeshStandardMaterial({
    map: texturaFolhaDiscurso(),
    roughness: 0.92,
    metalness: 0,
  });

  const matVidro = new THREE.MeshStandardMaterial({
    color: '#c6dae0',
    roughness: 0.30,
    metalness: 0.04,
    transparent: true,
    opacity: 0.34,
    depthWrite: false,
    envMapIntensity: 0.85,
  });

  const matAgua = new THREE.MeshStandardMaterial({
    color: '#82b0c2',
    roughness: 0.22,
    metalness: 0.04,
    transparent: true,
    opacity: 0.48,
    depthWrite: false,
    envMapIntensity: 0.8,
  });

  const matSombra = new THREE.MeshStandardMaterial({
    map: texturaSombraContato(),
    transparent: true,
    opacity: 0.72,
    roughness: 1,
    metalness: 0,
    depthWrite: false,
  });

  const matsMarca: Record<Marca, THREE.MeshStandardMaterial> = {
    opus: materialMarca('opus'),
    astra: materialMarca('astra'),
    neon: materialMarca('neon'),
  };

  // 8. MONTAGEM DAS 11 MALHAS FINAIS
  const mMadeiraNobre = malha(une(madeiraNobre, 'madeira nobre'), matNobre);
  const mMadeiraEscura = malha(une(madeiraEscura, 'madeira escura'), matEscura);
  const mLatao = malha(une(lataoPartes, 'latão'), matLatao);
  const mEscuro = malha(une(escuroPartes, 'microfones e cabos'), matEscuro);
  const mPainel = malha(geometriaPainelEMedalhao(), matsMarca.opus);
  const mEspumas = malha(une(espumasPartes, 'espumas'), matEspuma);
  const mCubos = malha(une(cubosPartes, 'cubos de canal'), matCubos);
  const mFolha = malha(geometriaFolhaDiscurso(), matFolha);

  const mAgua = malha(geoAgua, matAgua);
  mAgua.castShadow = false;
  mAgua.renderOrder = 1;

  const mVidroCopo = malha(geoCopo, matVidro);
  mVidroCopo.castShadow = false;
  mVidroCopo.renderOrder = 2;

  const mSombra = malha(
    prepara(new THREE.PlaneGeometry(1.18, 0.88), [0, 0.004, 0.565], [-Math.PI * 0.5, 0, 0]),
    matSombra,
  );
  mSombra.castShadow = false;
  mSombra.receiveShadow = false;

  const g = grupo(
    mMadeiraNobre,
    mMadeiraEscura,
    mLatao,
    mEscuro,
    mPainel,
    mEspumas,
    mCubos,
    mFolha,
    mAgua,
    mVidroCopo,
    mSombra,
  );
  g.name = 'Púlpito da entrevista coletiva';

  const marca = (q: Marca): void => {
    mPainel.material = matsMarca[q];
  };

  return {g, marca};
}
