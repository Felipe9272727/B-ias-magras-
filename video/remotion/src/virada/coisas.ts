// coisas.ts
import * as THREE from 'three';
import {
  mat, malha, esf, cil, toro, caps, caixa, recorte, tuboCurvo,
  grupo, noLugar, funde, rnd, lerp, suave, v3,
} from './massa';
import type { Vec } from './massa';

type M = THREE.Material;
type Par = [number, number];
type Tela = 'fora' | 'pix' | 'ganhou';

const PI = Math.PI;
const TAU = 2 * PI;
const H = PI / 2;
const zero: Vec = [0, 0, 0];

const marfim = () => mat('#fff0cb', { rug: 0.46, verniz: 0.23 });
const ouro = () => mat('#efb84e', { metal: 0.38, rug: 0.34, relevo: 0.55 });
const verde = () => mat('#40864b', { rug: 0.57 });
const verdeEscuro = () => mat('#205440', { rug: 0.58 });
const gelo = () => mat('#c5e9ed', {
  rug: 0.26, verniz: 0.48, relevo: 0.35,
});
const vidro = () => mat('#c4ebee', {
  op: 0.23, rug: 0.18, verniz: 0.72, relevo: 0,
});
const bordaVidro = () => mat('#d8f2ed', {
  rug: 0.22, verniz: 0.54, relevo: 0.18,
});
const reflexo = () => mat('#fff9da', {
  rug: 0.27, relevo: 0, brilha: '#fff0bc', brilho: 0.22,
});
const prato = () => mat('#fff2d8', {
  rug: 0.35, verniz: 0.46, relevo: 0.48,
});
const petroleo = () => mat('#11666a', {
  rug: 0.38, verniz: 0.32,
});
const madeira = () => mat('#dba469', { rug: 0.67, relevo: 1.3 });
const madeiraClara = () => mat('#efc58c', { rug: 0.67, relevo: 1.15 });
const madeiraEscura = () => mat('#9e603b', { rug: 0.66, relevo: 1.25 });

/** Revolução de perfil curto, com controle explícito da tesselação. */
function perfil(
  pts: Par[], m: M, p: Vec = zero, seg = 28,
  s: Vec = [1, 1, 1],
) {
  return malha(
    new THREE.LatheGeometry(
      pts.map(([r, y]) => new THREE.Vector2(r, y)), seg,
    ),
    m, p, zero, s,
  );
}

function oval(
  p: Vec, dimensoes: Vec, m: M, rot: Vec = zero, seg = 16,
) {
  return esf(1, m, p, dimensoes, rot, seg);
}

function aro(
  raio: number, fio: number, y: number, m: M,
  x = 0, z = 0, sx = 1, sz = 1,
) {
  const a = toro(raio, fio, m, [x, y, z], [H, 0, 0]);
  a.scale.set(sx, sz, 1);
  return a;
}

function haste(
  a: Vec, b: Vec, r: number, m: M, r2 = r, seg = 12,
) {
  const A = v3(a), B = v3(b);
  const d = B.clone().sub(A);
  const centro = A.clone().lerp(B, 0.5);
  const q = cil(r2, r, d.length(), m, zero, zero, seg);
  q.position.copy(centro);
  q.quaternion.setFromUnitVectors(
    new THREE.Vector3(0, 1, 0), d.normalize(),
  );
  return q;
}

function curva(
  pontos: Vec[], r: number, m: M, n = 14, lados = 6,
) {
  return tuboCurvo(pontos, [r, r], m, n, lados);
}

function cordao(
  pontos: Vec[], raio: number, m: M, lados = 6,
) {
  const c = new THREE.CatmullRomCurve3(
    pontos.map(v3), true, 'centripetal',
  );
  return malha(
    new THREE.TubeGeometry(c, pontos.length, raio, lados, true), m,
  );
}

/**
 * Superfície paramétrica com UVs contínuas.
 * A opção de recorte permite vazados reais na renda.
 */
function superficie(
  nu: number,
  nv: number,
  ponto: (u: number, v: number) => Vec,
  m: M,
  inverter = false,
  fecharU = false,
  incluir?: (i: number, j: number) => boolean,
) {
  const pos: number[] = [];
  const uv: number[] = [];
  const ind: number[] = [];

  for (let j = 0; j <= nv; j++) {
    for (let i = 0; i <= nu; i++) {
      const u = i / nu, v = j / nv;
      pos.push(...ponto(u, v));
      uv.push(u, v);
    }
  }

  for (let j = 0; j < nv; j++) {
    for (let i = 0; i < nu; i++) {
      if (incluir && !incluir(i, j)) continue;

      const a = j * (nu + 1) + i;
      const b = a + 1;
      const c = a + nu + 1;
      const d = c + 1;

      if (inverter) ind.push(a, c, b, b, c, d);
      else ind.push(a, b, c, b, d, c);
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(ind);
  g.computeVertexNormals();

  if (fecharU) {
    const normal = g.getAttribute('normal');
    const a = new THREE.Vector3();
    const b = new THREE.Vector3();

    for (let j = 0; j <= nv; j++) {
      const i = j * (nu + 1);
      a.fromBufferAttribute(normal, i);
      b.fromBufferAttribute(normal, i + nu);
      a.add(b).normalize();
      normal.setXYZ(i, a.x, a.y, a.z);
      normal.setXYZ(i + nu, a.x, a.y, a.z);
    }
  }

  return malha(g, m);
}

/** Folha de massinha dobrada na nervura central. */
function folha(
  comprimento: number, largura: number, m: M,
  p: Vec, rot: Vec = zero,
) {
  const f = grupo();

  const g = superficie(6, 10, (u, v) => {
    const k = u * 2 - 1;
    const l = largura * Math.pow(Math.sin(PI * v), 0.72);
    return [
      k * l,
      comprimento * v,
      comprimento * 0.12 * Math.sin(PI * v)
        - Math.abs(k) * l * 0.32
        + comprimento * 0.09 * v * v,
    ];
  }, m);

  const verso = g.geometry.clone();
  const idx = verso.getIndex()!;
  for (let i = 0; i < idx.count; i += 3) {
    const a = idx.getX(i);
    idx.setX(i, idx.getX(i + 1));
    idx.setX(i + 1, a);
  }
  verso.translate(0, 0, -0.005);
  verso.computeVertexNormals();

  f.add(g, malha(verso, m));
  f.add(curva([
    [0, 0, 0.003],
    [0, comprimento * 0.48, comprimento * 0.143 + 0.003],
    [0, comprimento * 0.91, comprimento * 0.111 + 0.003],
  ], 0.0026, verdeEscuro(), 8, 5));

  noLugar(f, p, rot);
  return f;
}

// -----------------------------------------------------------------------------
// Bebidas
// -----------------------------------------------------------------------------

export function taca(): THREE.Group {
  const g = grupo();
  const cristal = vidro();
  const luz = bordaVidro();

  const champagne = mat('#eaa62d', {
    rug: 0.28, verniz: 0.48, relevo: 0.3,
    brilha: '#ee9019', brilho: 0.075,
  });
  const espuma = mat('#ffe699', {
    rug: 0.36, verniz: 0.28, relevo: 0.42,
  });

  // Base em -0.088, lábio em +0.152.
  g.add(
    perfil([
      [0, -0.088], [0.031, -0.088], [0.039, -0.086],
      [0.041, -0.082], [0.038, -0.078],
      [0.018, -0.074], [0.0105, -0.069],
      [0.0087, -0.061], [0.0087, 0.034],
      [0.011, 0.043], [0.019, 0.050], [0, 0.053],
    ], luz, zero, 28),
    aro(0.037, 0.0027, -0.083, cristal),
    perfil([
      [0, 0.035], [0.011, 0.037], [0.027, 0.045],
      [0.040, 0.060], [0.049, 0.081],
      [0.052, 0.104], [0.050, 0.128], [0.045, 0.150],
    ], cristal, zero, 36),
    aro(0.045, 0.002, 0.150, luz),
  );

  g.add(
    perfil([
      [0, 0.044], [0.014, 0.047], [0.026, 0.054],
      [0.035, 0.066], [0.0425, 0.083],
      [0.0455, 0.103], [0.045, 0.116],
      [0.041, 0.119], [0, 0.119],
    ], champagne, zero, 32),
    aro(0.041, 0.0024, 0.120, espuma),
  );

  // Cordões de bolhas com tamanhos diferentes.
  for (let i = 0; i < 18; i++) {
    const h = 0.061 + rnd(13 + i) * 0.055;
    const a = i * 2.399 + 0.35;
    const r = 0.033 + 0.011 * suave((h - 0.063) / 0.035);
    const b = 0.0016 + rnd(75 + i) * 0.0021;
    g.add(esf(b, espuma, [
      Math.sin(a) * r, h, Math.cos(a) * r,
    ], [1, 1.14, 1], zero, 7));
  }

  for (let i = 0; i < 10; i++) {
    const a = i * 2.4;
    const r = 0.010 + 0.026 * rnd(113 + i);
    g.add(esf(
      0.002 + rnd(262 + i) * 0.002,
      espuma,
      [Math.sin(a) * r, 0.120, Math.cos(a) * r],
      [1, 0.65, 1], zero, 7,
    ));
  }

  g.add(
    curva([
      [-0.032, 0.063, 0.028],
      [-0.043, 0.086, 0.030],
      [-0.044, 0.111, 0.030],
      [-0.040, 0.136, 0.029],
    ], 0.002, reflexo(), 10, 5),
    curva([
      [0.035, 0.080, 0.036],
      [0.039, 0.096, 0.037],
      [0.039, 0.109, 0.037],
    ], 0.0015, reflexo(), 7, 5),
  );

  return funde(g);
}

function rodelaLimao(r: number) {
  const g = grupo();

  const casca = mat('#589831', { rug: 0.5, relevo: 1.45 });
  const polpa = mat('#d4e870', { rug: 0.41, verniz: 0.24 });
  const miolo = mat('#f1f2ad', { rug: 0.48 });

  g.add(
    cil(r, r, 0.017, casca, zero, [H, 0, 0], 24),
    cil(r * 0.85, r * 0.85, 0.021, miolo, zero, [H, 0, 0], 24),
    cil(r * 0.74, r * 0.74, 0.025, polpa, zero, [H, 0, 0], 24),
  );

  for (let i = 0; i < 7; i++) {
    const a = i * TAU / 7 + 0.12;
    const x = Math.sin(a) * r * 0.72;
    const y = Math.cos(a) * r * 0.72;

    for (const lado of [-1, 1]) {
      g.add(haste(
        [0, 0, lado * 0.014],
        [x, y, lado * 0.014],
        0.0014, miolo, 0.0011, 6,
      ));
    }
  }

  g.add(cil(
    r * 0.10, r * 0.10, 0.030, miolo, zero, [H, 0, 0], 10,
  ));

  return g;
}

export function copo(): THREE.Group {
  const g = grupo();

  const bebida = mat('#c4d96b', {
    rug: 0.34, verniz: 0.38, relevo: 0.6,
  });
  const canudo = mat('#eb765a', { rug: 0.48 });
  const canudoClaro = mat('#fff2cc', { rug: 0.48 });

  g.add(
    perfil([
      [0, -0.070], [0.040, -0.070], [0.048, -0.068],
      [0.052, -0.060], [0.059, 0.062],
      [0.061, 0.077], [0.060, 0.081],
    ], vidro(), zero, 32),
    aro(0.059, 0.003, 0.080, bordaVidro()),
    cil(0.050, 0.046, 0.011, bordaVidro(), [0, -0.063, 0]),
    perfil([
      [0, -0.054], [0.043, -0.054], [0.047, -0.049],
      [0.053, 0.048], [0.052, 0.058], [0, 0.058],
    ], bebida, zero, 28),
  );

  for (let i = 0; i < 6; i++) {
    const a = 0.4 + i * 2.4;
    const r = i === 0 ? 0.006 : 0.032;
    const q = 0.021 + rnd(33 + i) * 0.008;
    g.add(caixa(
      q, q * 0.88, q * 0.94, gelo(),
      [r * Math.cos(a), 0.061 + rnd(i + 92) * 0.011, r * Math.sin(a)],
      [rnd(i) * 0.55, a, rnd(i + 75) * 0.4], 0.005,
    ));
  }

  const limao = rodelaLimao(0.039);
  noLugar(limao, [-0.049, 0.080, 0.017], [0.08, -0.32, 0.28]);
  g.add(limao);

  const A: Vec = [0.017, 0.025, -0.020];
  const B: Vec = [0.044, 0.144, -0.027];
  const C: Vec = [0.071, 0.170, -0.030];

  g.add(
    curva([A, [0.039, 0.126, -0.026], B, C],
      0.0058, canudo, 16, 8),
    esf(0.004, mat('#773d35'), C, [1, 0.55, 1], [0, 0, -0.75], 8),
  );

  for (let i = 0; i < 5; i++) {
    const u = 0.34 + 0.115 * i;
    const p = v3(A).lerp(v3(B), u);
    const q = v3(A).lerp(v3(B), u + 0.046);
    g.add(haste(
      p.toArray() as Vec, q.toArray() as Vec,
      0.0065, canudoClaro, 0.0065, 8,
    ));
  }

  g.add(curva([
    [-0.033, -0.046, 0.041],
    [-0.036, 0.010, 0.045],
    [-0.039, 0.054, 0.047],
  ], 0.0024, reflexo(), 8, 5));

  return funde(g);
}

// -----------------------------------------------------------------------------
// Impressos e telas
// -----------------------------------------------------------------------------

type Contexto = CanvasRenderingContext2D;

function canvas(
  w: number, h: number,
  desenhar: (c: Contexto, w: number, h: number) => void,
) {
  const el = document.createElement('canvas');
  el.width = w;
  el.height = h;

  const c = el.getContext('2d')!;
  desenhar(c, w, h);

  const t = new THREE.CanvasTexture(el);
  t.colorSpace = THREE.SRGBColorSpace;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 2;
  t.needsUpdate = true;
  return t;
}

function retangulo(
  c: Contexto, x: number, y: number, w: number, h: number,
  r: number, cor: string,
) {
  const q = Math.min(r, w / 2, h / 2);
  c.beginPath();
  c.moveTo(x + q, y);
  c.arcTo(x + w, y, x + w, y + h, q);
  c.arcTo(x + w, y + h, x, y + h, q);
  c.arcTo(x, y + h, x, y, q);
  c.arcTo(x, y, x + w, y, q);
  c.closePath();
  c.fillStyle = cor;
  c.fill();
}

function circulo(
  c: Contexto, x: number, y: number, r: number, cor: string,
) {
  c.beginPath();
  c.arc(x, y, r, 0, TAU);
  c.fillStyle = cor;
  c.fill();
}

function linha(
  c: Contexto, pts: Par[], cor: string, largura: number,
) {
  c.beginPath();
  c.moveTo(...pts[0]);
  for (let i = 1; i < pts.length; i++) c.lineTo(...pts[i]);
  c.strokeStyle = cor;
  c.lineWidth = largura;
  c.lineCap = 'round';
  c.lineJoin = 'round';
  c.stroke();
}

function texto(
  c: Contexto, valor: string, x: number, y: number,
  px: number, cor: string, max: number,
  peso = 800, alinhar: CanvasTextAlign = 'center',
  bangers = false,
) {
  c.save();
  c.font = bangers
    ? `${px}px Bangers, sans-serif`
    : `${peso} ${px}px Poppins, sans-serif`;
  c.textAlign = alinhar;
  c.textBaseline = 'middle';
  c.fillStyle = cor;
  c.fillText(valor, x, y, max);
  c.restore();
}

function brilhoImpresso(
  c: Contexto, x: number, y: number, r: number, cor: string,
) {
  c.beginPath();
  for (let i = 0; i < 8; i++) {
    const a = i * PI / 4;
    const s = i % 2 ? r * 0.25 : r;
    const X = x + Math.sin(a) * s;
    const Y = y - Math.cos(a) * s;
    if (!i) c.moveTo(X, Y);
    else c.lineTo(X, Y);
  }
  c.closePath();
  c.fillStyle = cor;
  c.fill();
}

function confetes(
  c: Contexto, w: number, h: number, n: number, seed: number,
) {
  const cores = ['#ffd679', '#fb855d', '#65d7b3', '#fff0be'];
  for (let i = 0; i < n; i++) {
    const x = rnd(seed + i * 4) * w;
    const y = rnd(seed + i * 4 + 1) * h;
    const r = 5 + rnd(seed + i * 4 + 2) * 10;

    c.save();
    c.translate(x, y);
    c.rotate(rnd(seed + i * 4 + 3) * PI);
    if (i % 3 === 0) {
      brilhoImpresso(c, 0, 0, r, cores[i % 4]);
    } else {
      retangulo(c, -3, -r / 2, 6, r, 3, cores[i % 4]);
    }
    c.restore();
  }
}

function relogio(c: Contexto, x: number, y: number, r: number) {
  circulo(c, x, y + 10, r + 9, '#112e38');
  circulo(c, x, y, r + 8, '#f6aa5c');
  circulo(c, x, y, r, '#fff2d5');

  for (let i = 0; i < 12; i++) {
    const a = i * TAU / 12;
    const sx = Math.sin(a), sy = -Math.cos(a);
    linha(c, [
      [x + sx * r * 0.78, y + sy * r * 0.78],
      [x + sx * r * 0.90, y + sy * r * 0.90],
    ], '#183c43', i % 3 === 0 ? 8 : 4);
  }

  linha(c, [
    [x - 17, y - r * 0.52], [x, y],
    [x - 4, y - r * 0.72],
  ], '#123d44', 12);
  circulo(c, x, y, 10, '#ed6548');
  circulo(c, x + r * 0.76, y + r * 0.65, 40, '#ec694c');
  texto(c, '!', x + r * 0.76, y + r * 0.65 + 3, 55,
    '#ffffff', 40, 900);
}

const telas = new Map<Tela, THREE.CanvasTexture>();

function mapaCelular(tipo: Tela) {
  const anterior = telas.get(tipo);
  if (anterior) return anterior;

  const tex = canvas(540, 1024, (c, w, h) => {
    const escuro = '#103d43';
    const papel = '#fff8ea';
    const amarelo = '#ffd26d';
    const vermelho = '#dc493e';
    const esmeralda = '#08754e';

    if (tipo === 'fora') {
      const fundo = c.createLinearGradient(0, 0, 0, h);
      fundo.addColorStop(0, '#184d55');
      fundo.addColorStop(1, '#0b3039');
      c.fillStyle = fundo;
      c.fillRect(0, 0, w, h);

      retangulo(c, 165, 83, 210, 12, 6, '#56b8a6');
      relogio(c, 270, 285, 116);

      texto(c, 'BANCO', 270, 501, 79, papel, 455, 900);
      texto(c, 'FORA DO AR', 270, 594, 83, amarelo, 476, 900);

      retangulo(c, 47, 687, 446, 161, 29, '#fff2d9');
      texto(c, 'volta à', 270, 734, 48, escuro, 375, 700);
      texto(c, 'meia-noite', 270, 796, 55, escuro, 392, 900);

      for (let i = 0; i < 3; i++) {
        circulo(c, 246 + i * 24, 920, 6, '#6bc6b6');
      }
    } else if (tipo === 'pix') {
      c.fillStyle = '#f5f5e9';
      c.fillRect(0, 0, w, h);

      c.fillStyle = '#104a42';
      c.fillRect(0, 0, w, 196);

      linha(c, [[58, 94], [37, 115], [58, 136]], '#c6e8d4', 7);
      texto(c, 'EXTRATO', 291, 119, 60, '#ffffff', 365, 900);

      for (let i = 0; i < 6; i++) {
        const y = 266 + i * 119;
        const recebido = i < 5;

        retangulo(
          c, 23, y - 49, 494, 99, 20,
          recebido ? '#d7eee0' : '#f8e2d9',
        );

        if (recebido) {
          circulo(c, 75, y, 31, '#098556');
          linha(c, [
            [60, y], [71, y + 11], [91, y - 12],
          ], '#ffffff', 8);

          texto(c, 'Pix recebido', 122, y + 2,
            43, esmeralda, 352, 800, 'left');
        } else {
          c.save();
          c.setLineDash([12, 11]);
          linha(c, [[52, y + 17], [382, y + 17]], '#cb9d90', 4);
          c.restore();

          circulo(c, 450, y, 34, vermelho);
          texto(c, '?', 450, y + 3, 56, '#ffffff', 44, 900);
        }
      }
      retangulo(c, 188, 959, 164, 9, 5, '#8ca49b');
    } else {
      const fundo = c.createLinearGradient(0, 0, w, h);
      fundo.addColorStop(0, '#0e594e');
      fundo.addColorStop(1, '#092e39');
      c.fillStyle = fundo;
      c.fillRect(0, 0, w, h);

      confetes(c, w, h, 70, 1500);

      retangulo(c, 32, 152, 476, 704, 40, '#e9a842');
      retangulo(c, 43, 163, 454, 682, 32, '#fff1c8');

      brilhoImpresso(c, 270, 238, 53, '#eea238');
      brilhoImpresso(c, 193, 226, 18, '#15876c');
      brilhoImpresso(c, 347, 226, 18, '#15876c');

      texto(c, 'BILHETE', 270, 332, 66, escuro, 402, 900);
      texto(c, 'PREMIADO', 270, 413, 70, '#087759', 421, 900);

      c.save();
      c.setLineDash([11, 10]);
      linha(c, [[80, 481], [460, 481]], '#c6ac75', 4);
      c.restore();

      texto(c, 'R$ 300', 270, 594, 126, '#133d43', 413, 900);
      texto(c, 'MILHÕES', 270, 712, 84, '#bd582c', 410, 900);

      for (const x of [43, 497]) {
        circulo(c, x, 480, 22, '#10483f');
      }

      brilhoImpresso(c, 270, 793, 23, '#e8a038');
      retangulo(c, 181, 955, 178, 9, 5, '#a6d5bd');
    }
  });

  telas.set(tipo, tex);
  return tex;
}

/** Placa frontal arredondada com UV mapeada no retângulo inteiro. */
function frente(
  w: number, h: number, r: number, m: M, p: Vec,
) {
  const x = w / 2, y = h / 2;
  const f = new THREE.Shape();

  f.moveTo(-x + r, -y);
  f.lineTo(x - r, -y);
  f.quadraticCurveTo(x, -y, x, -y + r);
  f.lineTo(x, y - r);
  f.quadraticCurveTo(x, y, x - r, y);
  f.lineTo(-x + r, y);
  f.quadraticCurveTo(-x, y, -x, y - r);
  f.lineTo(-x, -y + r);
  f.quadraticCurveTo(-x, -y, -x + r, -y);
  f.closePath();

  const g = new THREE.ShapeGeometry(f, 6);
  const pos = g.getAttribute('position');
  const uv = g.getAttribute('uv');

  for (let i = 0; i < pos.count; i++) {
    uv.setXY(i, pos.getX(i) / w + 0.5, pos.getY(i) / h + 0.5);
  }
  return malha(g, m, p);
}

export function celular(tela: Tela): THREE.Group {
  const g = grupo();
  const capa = mat('#284b52', { rug: 0.46, verniz: 0.25 });
  const preto = mat('#10181f', { rug: 0.29, verniz: 0.42 });
  const aluminio = mat('#739294', {
    metal: 0.5, rug: 0.34, relevo: 0.4,
  });

  // O dorso repousa contra a palma.
  const y = 0.032, z = 0.053;

  g.add(
    caixa(0.120, 0.220, 0.022, capa, [0, y, z], zero, 0.010),
    caixa(0.115, 0.215, 0.011, preto,
      [0, y, z + 0.009], zero, 0.005),
    caixa(0.006, 0.036, 0.009, aluminio,
      [-0.060, y + 0.032, z], zero, 0.0025),
    caixa(0.006, 0.022, 0.009, aluminio,
      [0.060, y + 0.020, z], zero, 0.0025),
  );

  const mapa = mapaCelular(tela);
  const display = new THREE.MeshStandardMaterial({
    color: '#ffffff',
    map: mapa,
    emissiveMap: mapa,
    emissive: new THREE.Color('#ffffff'),
    emissiveIntensity: 0.68,
    roughness: 0.42,
    metalness: 0,
    toneMapped: false,
  });

  const telaMesh = frente(
    0.108, 0.2048, 0.010, display, [0, y, z + 0.019],
  );
  telaMesh.castShadow = false;
  g.add(telaMesh);

  // Ilha de câmera no verso e lente com reflexo azul.
  g.add(
    caixa(0.040, 0.041, 0.010, capa,
      [-0.030, y + 0.078, z - 0.013], zero, 0.005),
    cil(0.012, 0.012, 0.009, preto,
      [-0.034, y + 0.081, z - 0.021], [H, 0, 0], 16),
    cil(0.007, 0.007, 0.006, aluminio,
      [-0.034, y + 0.081, z - 0.026], [H, 0, 0], 14),
    esf(0.004, marfim(),
      [-0.019, y + 0.069, z - 0.020], [1, 1, 0.65], zero, 8),
  );

  return funde(g);
}

// -----------------------------------------------------------------------------
// Objetos de mão
// -----------------------------------------------------------------------------

export function leque(): THREE.Group {
  const g = grupo();

  const palha = mat('#e7b866', { rug: 0.81, relevo: 1.6, dupla: true });
  const clara = mat('#f4d695', { rug: 0.78, relevo: 1.5, dupla: true });
  const nervura = mat('#b77b3d', { rug: 0.71, relevo: 1.25 });
  const fita = mat('#16786e', { rug: 0.68, pano: 0.25 });
  const coral = mat('#d76b4b', { rug: 0.7 });

  const n = 14;
  const abertura = 1.17;
  const base = 0.064;

  const ponto = (u: number, v: number): Vec => {
    const a = (u * 2 - 1) * abertura;
    const gomo = Math.sin(PI * u * n);
    const r = 0.036 + v * (
      0.222 + 0.009 * Math.abs(gomo) + 0.003 * Math.sin(a * 5)
    );
    return [
      Math.sin(a) * r,
      base + Math.cos(a) * r,
      0.012 * gomo * (0.23 + v * 0.77)
        + 0.020 * Math.cos(a) * v * v,
    ];
  };

  for (let i = 0; i < n; i++) {
    g.add(superficie(4, 7,
      (u, v) => ponto((i + u) / n, v),
      i % 2 ? palha : clara,
    ));
  }

  for (let i = 0; i <= n; i++) {
    const u = i / n;
    const a = ponto(u, 0.02);
    const b = ponto(u, 1);
    g.add(
      haste([0, base, -0.002], a, 0.004, nervura, 0.0032, 7),
      haste(a, b, 0.0032, nervura, 0.0025, 7),
    );
  }

  for (const [v, r, m] of [
    [0.13, 0.004, fita],
    [0.21, 0.0026, coral],
    [0.77, 0.0026, nervura],
    [0.86, 0.0045, fita],
    [0.94, 0.0027, coral],
    [1, 0.004, nervura],
  ] as [number, number, M][]) {
    const pts: Vec[] = [];
    for (let i = 0; i <= n * 4; i++) {
      const p = ponto(i / (n * 4), v);
      p[2] += 0.0036;
      pts.push(p);
    }
    g.add(curva(pts, r, m, n * 5, 5));
  }

  g.add(
    caps(0.014, 0.144, madeira(),
      [0, -0.001, -0.003], zero, [1, 1, 0.72]),
    caixa(0.036, 0.050, 0.022, nervura,
      [0, base + 0.006, 0], zero, 0.009),
    cil(0.010, 0.010, 0.030, ouro(),
      [0, base + 0.005, 0], [H, 0, 0], 16),
    aro(0.014, 0.003, -0.063, fita),
    aro(0.014, 0.003, -0.052, fita),
  );

  return funde(g);
}

export function espeto(): THREE.Group {
  const g = grupo();

  const queijo = mat('#f9d687', {
    rug: 0.56, verniz: 0.13, relevo: 1.25,
  });
  const tostado = mat('#c27635', { rug: 0.68, relevo: 1.55 });
  const grelha = mat('#794127', { rug: 0.77, relevo: 1.5 });
  const palito = madeiraClara();

  g.add(
    cil(0.006, 0.007, 0.382, palito, [0, 0.084, 0], zero, 10),
    cil(0.0007, 0.006, 0.026, palito, [0, 0.288, 0], zero, 10),
  );

  for (let i = 0; i < 2; i++) {
    const q = grupo();

    q.add(caixa(0.081, 0.090, 0.065, queijo,
      zero, zero, 0.012));

    for (let k = 0; k < 3; k++) {
      const y = -0.025 + k * 0.024;
      const rot = 0.13 + rnd(i * 31 + k) * 0.13;

      for (const lado of [-1, 1]) {
        q.add(
          oval([0, y, lado * 0.0317],
            [0.037, 0.0064, 0.0038],
            tostado, [0, 0, rot], 10),
          oval([-0.003, y, lado * 0.035],
            [0.027, 0.0029, 0.0022],
            grelha, [0, 0, rot], 9),
        );
      }

      q.add(oval([0.039, y + 0.004, 0],
        [0.003, 0.005, 0.024], tostado, [0.17, 0, 0], 9));
    }

    for (let j = 0; j < 6; j++) {
      const s = 79 + i * 10 + j;
      q.add(esf(
        0.0018 + rnd(s * 2) * 0.0023, tostado,
        [(rnd(s) - 0.5) * 0.060, (rnd(s + 40) - 0.5) * 0.066, 0.033],
        [1.4, 0.8, 0.64], zero, 7,
      ));
    }

    noLugar(q, [0, 0.119 + i * 0.093, 0],
      [0.012 * i, i ? 0.17 : -0.09, i ? -0.033 : 0.025]);
    g.add(q);
  }

  return funde(g);
}

function cacho() {
  const g = grupo();
  const uvas = [
    mat('#653462', { rug: 0.49, verniz: 0.25 }),
    mat('#84446f', { rug: 0.48, verniz: 0.27 }),
    mat('#4c315f', { rug: 0.5, verniz: 0.21 }),
  ];
  const galho = mat('#815637', { rug: 0.8 });

  g.add(
    tuboCurvo([
      [0.012, 0.052, 0],
      [0.004, 0.018, 0.003],
      [-0.004, -0.025, 0],
      [0.004, -0.100, -0.002],
    ], [0.007, 0.006, 0.005, 0.003], galho, 12, 7),
    curva([
      [0.002, 0.019, 0],
      [-0.016, 0.022, 0],
      [-0.031, 0.032, 0.003],
    ], 0.0035, galho, 7, 6),
  );

  const andares: [number, number, number][] = [
    [5, 0.034, -0.035],
    [5, 0.038, -0.066],
    [4, 0.027, -0.096],
    [3, 0.018, -0.125],
    [1, 0, -0.151],
  ];

  let id = 0;
  for (let j = 0; j < andares.length; j++) {
    const [n, raio, y] = andares[j];

    for (let i = 0; i < n; i++, id++) {
      const a = TAU * i / n + j * 0.72;
      const r = 0.0205 + 0.0037 * rnd(33 + id);
      const p: Vec = [
        Math.sin(a) * raio + (rnd(50 + id) - 0.5) * 0.006,
        y + (rnd(91 + id) - 0.5) * 0.009,
        Math.cos(a) * raio,
      ];

      g.add(esf(
        r, uvas[Math.floor(rnd(112 + id) * 3)],
        p, [1, 1.08, 0.98], zero, 12,
      ));
    }
  }

  g.add(
    folha(0.078, 0.032, verde(), [-0.004, 0.013, 0.007],
      [0.14, 0.1, 1.13]),
    folha(0.060, 0.023, verdeEscuro(), [0.006, 0.015, -0.002],
      [-0.19, -0.1, -1.04]),
  );

  return g;
}

export function uva(): THREE.Group {
  const g = grupo();
  const u = cacho();
  noLugar(u, [0, -0.036, 0.013], [0.05, 0.14, -0.12]);
  g.add(u);
  return funde(g);
}

// -----------------------------------------------------------------------------
// Mesa de madeira e toalha de renda
// -----------------------------------------------------------------------------

export function mesa(): THREE.Group {
  const g = grupo();

  const pano = mat('#fff9eb', {
    rug: 0.83, pano: 0.37, relevo: 1.15, dupla: true,
  });
  const bordado = mat('#e9dfc9', {
    rug: 0.86, pano: 0.33, relevo: 1.24, dupla: true,
  });
  const fio = mat('#fff9e9', {
    rug: 0.78, pano: 0.34, relevo: 1.15,
  });

  // Travessas sob o tampo e pés de madeira levemente abertos.
  for (let i = 0; i < 4; i++) {
    const a = PI / 4 + i * H;
    const x = Math.sin(a), z = Math.cos(a);

    const pe = grupo(
      perfil([
        [0, 0], [0.034, 0], [0.041, 0.006],
        [0.043, 0.017], [0.036, 0.040],
        [0.028, 0.080], [0.026, 0.215],
        [0.034, 0.279], [0.044, 0.302],
        [0.045, 0.324], [0.038, 0.343],
        [0.038, 0.374], [0, 0.374],
      ], madeira(), zero, 18),
      aro(0.038, 0.0055, 0.309, madeiraEscura()),
      aro(0.035, 0.004, 0.033, madeiraClara()),
    );

    pe.position.set(x * 0.465, 0.003, z * 0.465);
    pe.quaternion.setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      new THREE.Vector3(-x * 0.137, 1, -z * 0.137).normalize(),
    );
    g.add(pe);
  }

  for (const s of [-1, 1]) {
    g.add(
      caixa(0.607, 0.062, 0.035, madeira(),
        [0, 0.337, s * 0.294], zero, 0.009),
      caixa(0.035, 0.062, 0.607, madeira(),
        [s * 0.294, 0.337, 0], zero, 0.009),
    );
  }

  g.add(
    perfil([
      [0, 0.362], [0.587, 0.362], [0.609, 0.366],
      [0.619, 0.377], [0.620, 0.400],
      [0.615, 0.412], [0.604, 0.420], [0, 0.420],
    ], madeiraClara(), zero, 64),
    aro(0.612, 0.007, 0.379, madeira()),
  );

  // Plano central nivelado para apoiar toda a louça.
  g.add(perfil([
    [0, 0.424], [0.566, 0.424], [0.589, 0.425],
    [0.602, 0.428], [0.603, 0.430], [0, 0.430],
  ], pano, zero, 80));

  const ondas = 24;
  const n = ondas * 12;

  const queda = (u: number, v: number): Vec => {
    const a = TAU * u;
    const dobra =
      0.65 * Math.sin(12 * a + 0.32)
      + 0.23 * Math.sin(24 * a - 0.8)
      + 0.12 * Math.sin(7 * a + 1.7);

    const drapeado = suave((v - 0.05) / 0.71);
    const arco = Math.min(1, v / 0.27) * H;

    const r = 0.597 + 0.036 * Math.sin(arco)
      + drapeado * (0.013 + 0.027 * dobra);

    const festao = 0.5 - 0.5 * Math.cos(ondas * a);
    const baixo = suave((v - 0.66) / 0.34);

    const y = 0.430 - 0.036 * (1 - Math.cos(arco))
      - Math.max(0, v - 0.27) * 0.174
      - baixo * (0.026 * festao + 0.008 * Math.cos(a * 6))
      + drapeado * 0.006 * Math.sin(12 * a + 0.4);

    return [Math.sin(a) * r, y, Math.cos(a) * r];
  };

  const nv = 24;

  // Cada motivo contém um losango e dois pequenos ilhoses vazados.
  const aberto = (i: number, j: number) => {
    const x = i % 12;
    if (j < 11 || j >= 22) return false;

    const sx = Math.abs(x - 5.5);
    const sy = Math.abs(j - 16.5);

    const losango = sx + sy * 0.93 < 3.15;
    const ilhos = (x === 1 || x === 10) && (j === 13 || j === 14);
    const gota = (x === 5 || x === 6) && j === 21;

    return losango || ilhos || gota;
  };

  g.add(superficie(
    n, nv, queda, pano, true, true,
    (i, j) => !aberto(i, j),
  ));

  const passamanaria = (v: number, r: number, m: M, fora: number) => {
    const pts: Vec[] = [];
    for (let i = 0; i < n; i++) {
      const u = i / n;
      const p = queda(u, v);
      p[0] += Math.sin(u * TAU) * fora;
      p[2] += Math.cos(u * TAU) * fora;
      pts.push(p);
    }
    g.add(cordao(pts, r, m, 5));
  };

  passamanaria(0.39, 0.0037, bordado, 0.003);
  passamanaria(0.455, 0.0028, fio, 0.003);
  passamanaria(0.94, 0.0033, bordado, 0.003);
  passamanaria(1, 0.0052, fio, 0.001);

  // Bordado dos losangos, seguindo o volume de cada dobra.
  for (let i = 0; i < ondas; i++) {
    const pts: Vec[] = [];
    const contorno: Par[] = [
      [6, 12.7], [8, 14.7], [10, 17], [8, 19.1],
      [6, 21], [4, 19.1], [2, 17], [4, 14.7],
    ];

    for (const [x, y] of contorno) {
      const u = (12 * i + x) / n;
      const p = queda(u, y / nv);
      p[0] += Math.sin(TAU * u) * 0.004;
      p[2] += Math.cos(TAU * u) * 0.004;
      pts.push(p);
    }

    g.add(cordao(pts, 0.0027, bordado, 5));
  }

  return funde(g);
}

// -----------------------------------------------------------------------------
// Garrafa de espumante
// -----------------------------------------------------------------------------

function garrafa(aberta: boolean) {
  const g = grupo();

  const verdeGarrafa = mat('#174839', {
    rug: 0.30, verniz: 0.55, relevo: 0.43, metal: 0.08,
  });
  const escuro = mat('#0a2725', { rug: 0.43, relevo: 0.4 });
  const folhaOuro = mat('#dba340', {
    metal: 0.42, rug: 0.38, relevo: 1.3,
  });
  const rotulo = mat('#f2deae', { rug: 0.72, relevo: 0.78 });
  const lacre = mat('#a43f36', { rug: 0.5, verniz: 0.23 });

  g.add(
    perfil([
      [0, 0.009], [0.029, 0.004], [0.046, 0],
      [0.055, 0.004], [0.059, 0.014],
      [0.060, 0.039], [0.060, 0.210],
      [0.059, 0.231], [0.055, 0.246],
      [0.049, 0.261], [0.040, 0.274],
      [0.031, 0.290], [0.025, 0.308],
      [0.021, 0.337], [0.020, 0.392],
      [0.023, 0.397], [0.024, 0.407],
      [0.023, 0.416], [0.020, 0.420],
      [0.014, 0.420], [0.013, 0.414],
      [0.013, 0.393],
    ], verdeGarrafa, zero, 32),
    cil(0.013, 0.013, 0.007, escuro,
      [0, 0.391, 0], zero, 16),
    aro(0.022, 0.0038, 0.405, verdeGarrafa),
  );

  // Rótulo sem marca, com medalhão em relevo.
  g.add(
    perfil([
      [0.061, 0.073], [0.062, 0.077],
      [0.062, 0.188], [0.061, 0.192],
    ], rotulo, zero, 32),
    aro(0.062, 0.0027, 0.083, folhaOuro),
    aro(0.062, 0.0027, 0.183, folhaOuro),
    oval([0, 0.135, 0.061], [0.035, 0.036, 0.008],
      verdeEscuro(), zero, 18),
    oval([0, 0.135, 0.069], [0.024, 0.025, 0.005],
      folhaOuro, zero, 16),
    oval([0, 0.135, 0.075], [0.012, 0.013, 0.004],
      lacre, zero, 12),
  );

  if (aberta) {
    g.add(
      superficie(32, 5, (u, v) => {
        const a = u * TAU;
        const r = lerp(0.034, 0.024, v)
          + 0.0017 * Math.sin(a * 11) * v;
        const topo = 0.370 + 0.007 * Math.sin(5 * a)
          + 0.004 * Math.cos(9 * a);
        return [
          r * Math.sin(a), lerp(0.295, topo, v), r * Math.cos(a),
        ];
      }, folhaOuro, false, true),
      aro(0.033, 0.004, 0.299, folhaOuro),
      aro(0.027, 0.003, 0.332, lacre),
    );

    const aba = recorte([
      [-0.012, 0.012], [0.007, 0.015],
      [0.013, -0.012], [0.004, -0.028], [-0.009, -0.016],
    ], 0.003, folhaOuro, [0.021, 0.363, 0.018],
    [0.28, 0.53, -0.45]);
    g.add(aba);
  } else {
    g.add(
      perfil([
        [0.034, 0.292], [0.035, 0.300], [0.028, 0.323],
        [0.024, 0.352], [0.024, 0.389],
        [0.028, 0.400], [0.028, 0.419],
        [0.024, 0.428], [0.015, 0.431], [0, 0.431],
      ], folhaOuro, zero, 24),
      aro(0.033, 0.0035, 0.300, ouro()),
      aro(0.025, 0.0032, 0.364, lacre),
      aro(0.028, 0.0025, 0.405, ouro()),
    );
  }

  return g;
}

export function estourado(): THREE.Group {
  const g = grupo();
  const b = garrafa(true);

  // Pivô no gargalo, com o corpo pendendo para baixo.
  b.position.y = -0.353;
  g.add(b);
  return funde(g);
}

// -----------------------------------------------------------------------------
// Banquete
// -----------------------------------------------------------------------------

function louca(rx: number, rz: number) {
  const g = grupo();
  const escala: Vec = [rx, 1, rz];

  g.add(
    perfil([
      [0, 0.002], [0.55, 0.002], [0.63, 0.004],
      [0.72, 0.010], [0.92, 0.023], [0.987, 0.031],
      [1, 0.037], [0.983, 0.043], [0.94, 0.044],
      [0.84, 0.035], [0.71, 0.022], [0.59, 0.017],
      [0, 0.017],
    ], prato(), zero, 40, escala),
  );

  const pts: Vec[] = [];
  for (let i = 0; i < 48; i++) {
    const a = i / 48 * TAU;
    pts.push([
      Math.sin(a) * rx * 0.925,
      0.045,
      Math.cos(a) * rz * 0.925,
    ]);
  }
  g.add(cordao(pts, 0.0036, petroleo(), 6));
  return g;
}

function frutas() {
  const g = louca(0.232, 0.192);

  const laranja = mat('#e98a37', { rug: 0.64, relevo: 1.65 });
  const casca = mat('#eac456', { rug: 0.62, relevo: 1.2 });
  const pera = mat('#a9bb58', { rug: 0.58, relevo: 1.15 });
  const cabo = madeiraEscura();

  for (const [x, y, z, r] of [
    [-0.092, 0.079, -0.041, 0.061],
    [0.012, 0.080, -0.077, 0.063],
    [-0.050, 0.074, 0.053, 0.055],
  ] as [number, number, number, number][]) {
    g.add(
      esf(r, laranja, [x, y, z], [1.02, 0.96, 1], zero, 18),
      oval([x, y + r * 0.94, z], [0.012, 0.004, 0.012],
        verdeEscuro(), zero, 9),
      folha(0.048, 0.015, verde(), [x, y + r * 0.95, z],
        [0.27, 0.3, -1.17]),
    );
  }

  const p = grupo(
    perfil([
      [0, 0], [0.029, 0.003], [0.043, 0.017],
      [0.048, 0.035], [0.045, 0.053], [0.034, 0.070],
      [0.023, 0.086], [0.019, 0.103], [0.012, 0.111],
      [0, 0.112],
    ], pera, zero, 20),
    haste([0, 0.103, 0], [0.009, 0.137, 0.004],
      0.005, cabo, 0.0035, 7),
    folha(0.052, 0.017, verde(), [0.006, 0.121, 0.002],
      [0.2, 0.18, -1.02]),
  );
  noLugar(p, [0.108, 0.032, -0.058], [0.13, 0.1, -0.24]);
  g.add(p);

  for (let i = 0; i < 2; i++) {
    const banana = grupo();
    const pontos: Vec[] = [
      [-0.084, 0.032, 0],
      [-0.055, 0.010, 0.003],
      [-0.011, 0, 0.005],
      [0.035, 0.004, 0.002],
      [0.075, 0.024, 0],
      [0.088, 0.043, -0.003],
    ];

    banana.add(
      tuboCurvo(pontos,
        [0.007, 0.018, 0.023, 0.022, 0.016, 0.007],
        casca, 18, 9),
      haste([-0.083, 0.031, 0], [-0.094, 0.043, 0],
        0.0075, cabo, 0.005, 7),
      esf(0.007, cabo, [0.088, 0.043, -0.003],
        [1, 0.73, 1], zero, 7),
    );

    noLugar(banana, [
      -0.023 + i * 0.014, 0.136 + i * 0.020, -0.028 + i * 0.025,
    ], [0.12, 0.23 + i * 0.15, -0.06]);
    g.add(banana);
  }

  const u = cacho();
  noLugar(u, [0.139, 0.104, 0.040],
    [-1.32, 0.16, -0.92], 0.93);
  g.add(u);

  return g;
}

function balde() {
  const g = grupo();

  const metal = mat('#91b7b8', {
    rug: 0.34, metal: 0.46, relevo: 0.78, verniz: 0.22,
  });
  const sombra = mat('#4b777b', {
    rug: 0.42, metal: 0.33, relevo: 0.7,
  });
  const prata = mat('#c5d9d5', {
    rug: 0.29, metal: 0.54, relevo: 0.42,
  });

  g.add(
    perfil([
      [0, 0.002], [0.099, 0.002], [0.113, 0.006],
      [0.120, 0.017], [0.125, 0.043],
      [0.153, 0.200], [0.158, 0.227],
      [0.156, 0.235], [0.148, 0.236],
      [0.142, 0.221], [0.112, 0.038],
      [0.105, 0.021], [0, 0.021],
    ], metal, zero, 36),
    aro(0.154, 0.007, 0.232, prata),
    aro(0.118, 0.005, 0.019, sombra),
    aro(0.135, 0.0035, 0.104, prata),
    aro(0.139, 0.0035, 0.127, prata),
    cil(0.139, 0.134, 0.017, sombra, [0, 0.190, 0], zero, 32),
  );

  const b = garrafa(false);
  noLugar(b, [-0.018, 0.052, -0.013], [-0.12, -0.2, 0.23]);
  g.add(b);

  // Cubos de gelo acompanham o contorno da boca e deixam o gargalo livre.
  for (let i = 0; i < 19; i++) {
    const a = i * 2.39996;
    const r = i < 12
      ? 0.105 + 0.012 * rnd(290 + i)
      : 0.061 + 0.017 * rnd(312 + i);
    const x = Math.sin(a) * r;
    const z = Math.cos(a) * r;

    if (Math.hypot(x + 0.056, z + 0.034) < 0.069) continue;

    const d = 0.038 + rnd(102 + i) * 0.019;
    g.add(caixa(
      d, d * 0.87, d * 0.94, gelo(),
      [x, 0.213 + rnd(i + 113) * 0.025, z],
      [rnd(81 + i) * 0.61, a, rnd(i + 29) * 0.51],
      0.009,
    ));
  }

  for (const lado of [-1, 1]) {
    g.add(
      cil(0.019, 0.019, 0.020, prata,
        [lado * 0.151, 0.190, 0], [0, 0, H], 16),
      toro(0.028, 0.006, ouro(),
        [lado * 0.163, 0.165, 0], [0, H, 0]),
    );
  }

  return g;
}

function rabanadas() {
  const g = louca(0.242, 0.157);

  const crosta = mat('#9f532d', { rug: 0.76, relevo: 1.75 });
  const miolo = mat('#e5a052', { rug: 0.69, relevo: 1.8 });
  const canela = mat('#b86c36', { rug: 0.76, relevo: 1.4 });
  const acucar = mat('#fff0cc', { rug: 0.86, relevo: 1.25 });

  const posicoes: [number, number, number, number, number][] = [
    [-0.132, 0.041, -0.010, -0.37, -0.08],
    [-0.050, 0.057, -0.029, -0.14, -0.16],
    [0.042, 0.060, -0.021, 0.23, -0.12],
    [0.128, 0.048, 0.003, 0.43, 0.09],
    [-0.043, 0.087, 0.042, -0.35, -0.11],
    [0.061, 0.091, 0.043, 0.13, 0.13],
  ];

  posicoes.forEach(([x, y, z, a, incl], i) => {
    const fatia = grupo();

    fatia.add(
      oval([0, 0, 0], [0.060, 0.021, 0.079], crosta, zero, 16),
      oval([0, 0.008, 0], [0.053, 0.019, 0.071],
        miolo, zero, 16),
    );

    for (let k = 0; k < 5; k++) {
      const s = i * 31 + k;
      const ang = rnd(315 + s) * TAU;
      const distancia = 0.23 + rnd(119 + s) * 0.49;

      fatia.add(oval([
        Math.sin(ang) * distancia * 0.052,
        0.008 + 0.019 * Math.sqrt(1 - distancia * distancia),
        Math.cos(ang) * distancia * 0.069,
      ], [
        0.007 + rnd(722 + s) * 0.008, 0.0026, 0.009,
      ], canela, [0, ang, 0], 8));
    }

    for (let k = 0; k < 12; k++) {
      const s = 1400 + i * 17 + k;
      const ang = rnd(s) * TAU;
      const dist = 0.13 + rnd(s + 124) * 0.72;
      fatia.add(esf(
        0.0016 + rnd(s + 45) * 0.0017,
        acucar,
        [
          Math.sin(ang) * 0.052 * dist,
          0.010 + 0.019 * Math.sqrt(1 - dist * dist),
          Math.cos(ang) * 0.069 * dist,
        ],
        [1.2, 0.65, 1], zero, 6,
      ));
    }

    noLugar(fatia, [x, y, z], [incl, a, incl * 0.6]);
    g.add(fatia);
  });

  return g;
}

function lentilha() {
  const g = grupo();

  const caldo = mat('#765032', {
    rug: 0.43, verniz: 0.33, relevo: 0.7,
  });
  const graos = [
    mat('#a47b3e', { rug: 0.52, verniz: 0.16 }),
    mat('#b89451', { rug: 0.54, verniz: 0.16 }),
    mat('#8c693b', { rug: 0.55, verniz: 0.16 }),
  ];

  g.add(
    perfil([
      [0, 0.002], [0.072, 0.002], [0.081, 0.007],
      [0.083, 0.015], [0.103, 0.026],
      [0.126, 0.047], [0.140, 0.074],
      [0.147, 0.103], [0.147, 0.118],
      [0.143, 0.124], [0.135, 0.124],
      [0.131, 0.116], [0.126, 0.090],
      [0.113, 0.062], [0.087, 0.033],
      [0.058, 0.021], [0, 0.021],
    ], petroleo(), zero, 36),
    aro(0.141, 0.005, 0.122, prato()),
    aro(0.081, 0.0045, 0.012, prato()),
    aro(0.141, 0.0036, 0.087, ouro()),
    cil(0.130, 0.124, 0.014, caldo,
      [0, 0.099, 0], zero, 32),
  );

  for (let i = 0; i < 83; i++) {
    const a = i * 2.399963;
    const r = Math.sqrt((i + 0.5) / 83) * 0.120;
    const s = 0.008 + rnd(i + 319) * 0.004;

    g.add(oval([
      Math.sin(a) * r,
      0.108 + rnd(i + 229) * 0.005,
      Math.cos(a) * r,
    ], [s, s * 0.48, s * 0.88], graos[i % 3],
    [0.12, a, rnd(i + 76) * 0.22], 8));
  }

  for (let i = 0; i < 12; i++) {
    const a = i * 2.4;
    const r = 0.018 + 0.086 * rnd(i + 492);
    g.add(oval([
      Math.sin(a) * r, 0.118, Math.cos(a) * r,
    ], [0.006, 0.002, 0.013], verde(),
    [0.1, a, 0.1], 7));
  }

  return g;
}

function vela(altura: number) {
  const g = grupo();

  const cera = mat('#ffe2a3', {
    rug: 0.59, relevo: 0.77,
    brilha: '#ffac4b', brilho: 0.18,
  });
  const pavio = mat('#563628', { rug: 0.9 });
  const chama = mat('#ffb444', {
    rug: 0.48, relevo: 0,
    brilha: '#ff9229', brilho: 1.55,
  });
  const nucleo = mat('#fff4ba', {
    rug: 0.52, relevo: 0,
    brilha: '#ffdf77', brilho: 1.8,
  });

  g.add(
    perfil([
      [0, 0], [0.037, 0], [0.045, 0.006],
      [0.047, 0.018], [0.048, altura - 0.008],
      [0.046, altura],
    ], vidro(), zero, 24),
    aro(0.046, 0.0036, altura, bordaVidro()),
    aro(0.042, 0.0038, 0.007, bordaVidro()),
    cil(0.040, 0.039, altura - 0.028, cera,
      [0, (altura - 0.028) / 2 + 0.011, 0], zero, 24),
    haste([0, altura - 0.020, 0], [0.002, altura + 0.005, 0],
      0.0028, pavio, 0.002, 6),
  );

  const fogo = tuboCurvo([
    [0, altura - 0.002, 0],
    [0.002, altura + 0.012, 0],
    [0.004, altura + 0.027, 0],
    [-0.004, altura + 0.045, 0.001],
    [-0.010, altura + 0.057, 0.003],
  ], [0.005, 0.014, 0.011, 0.006, 0.0008], chama, 12, 9);

  fogo.castShadow = false;
  g.add(
    fogo,
    oval([0.002, altura + 0.012, 0.009],
      [0.007, 0.014, 0.005], nucleo, [0, 0, -0.15], 10),
  );

  return g;
}

export function banquete(): THREE.Group {
  const g = grupo();
  const y = 0.430;

  g.add(
    noLugar(balde(), [-0.288, y, -0.200], [0, 0.23, 0]),
    noLugar(frutas(), [0.202, y, -0.184], [0, -0.19, 0]),
    noLugar(rabanadas(), [-0.180, y, 0.229], [0, -0.13, 0]),
    noLugar(lentilha(), [0.242, y, 0.226], [0, 0.16, 0]),
    noLugar(vela(0.115), [-0.473, y, 0.063]),
    noLugar(vela(0.092), [0.019, y, -0.438]),
    noLugar(vela(0.136), [0.474, y, 0.018]),
  );

  return funde(g);
}

// -----------------------------------------------------------------------------
// Bilhete premiado
// -----------------------------------------------------------------------------

let mapaBilhete: THREE.CanvasTexture | undefined;

function impressaoBilhete() {
  if (mapaBilhete) return mapaBilhete;

  mapaBilhete = canvas(1008, 624, (c, w, h) => {
    const papel = '#fff1c9';
    const tinta = '#103e40';
    const verdeBilhete = '#096c59';
    const ocre = '#e9a442';
    const terracota = '#b84c2d';

    c.fillStyle = papel;
    c.fillRect(0, 0, w, h);

    // Trama de segurança impressa, discreta o suficiente para os planos gerais.
    c.save();
    c.globalAlpha = 0.17;
    for (let i = -8; i < 30; i++) {
      c.beginPath();
      for (let x = 0; x <= w; x += 8) {
        const y = i * 29 + Math.sin(x * 0.024 + i * 0.19) * 19;
        if (!x) c.moveTo(x, y);
        else c.lineTo(x, y);
      }
      c.lineWidth = 2;
      c.strokeStyle = '#c38b3e';
      c.stroke();
    }
    c.restore();

    retangulo(c, 18, 17, w - 36, h - 34, 26, verdeBilhete);
    retangulo(c, 27, 26, w - 54, h - 52, 20, papel);

    retangulo(c, 42, 40, w - 84, 127, 18, verdeBilhete);
    texto(c, 'BOLÃO DA VIRADA', 504, 108, 77,
      '#fff3cc', 838, 900);

    const numeros = ['04', '13', '22', '37', '48', '59'];

    numeros.forEach((s, i) => {
      const x = 143 + i * 144.4;
      circulo(c, x, 259, 57, '#d5a44f');
      circulo(c, x, 254, 54, '#fff9e8');
      circulo(c, x, 254, 47, i === 5 ? terracota : verdeBilhete);
      texto(c, s, x, 258, 53, '#fff7dd', 85, 900);
    });

    c.save();
    c.setLineDash([11, 9]);
    linha(c, [[60, 333], [948, 333]], '#bb965e', 4);
    c.restore();

    texto(c, 'PREMIADO', 504, 393, 75, terracota, 630, 900);
    brilhoImpresso(c, 204, 390, 32, ocre);
    brilhoImpresso(c, 804, 390, 32, ocre);

    texto(c, 'R$ 300 MILHÕES', 504, 509, 108,
      tinta, 889, 900);

    for (const x of [27, 981]) {
      circulo(c, x, 333, 18, '#c99650');
    }
  });

  return mapaBilhete;
}

export function bilhete(): THREE.Group {
  const g = grupo();

  const latão = mat('#ba8442', {
    metal: 0.46, rug: 0.37, relevo: 0.74,
  });
  const papel = mat('#f2d799', { rug: 0.74, relevo: 0.66 });
  const fundo = mat('#bd9155', { rug: 0.75, relevo: 0.9 });
  const mapa = impressaoBilhete();

  const tinta = new THREE.MeshStandardMaterial({
    color: '#ffffff',
    map: mapa,
    emissive: new THREE.Color('#ffffff'),
    emissiveMap: mapa,
    emissiveIntensity: 0.13,
    roughness: 0.73,
    metalness: 0,
  });

  g.add(
    caixa(0.326, 0.032, 0.156, madeiraEscura(),
      [0, 0.016, -0.012], zero, 0.015),
    caixa(0.297, 0.018, 0.129, madeira(),
      [0, 0.037, -0.012], zero, 0.008),
    caixa(0.107, 0.141, 0.030, madeira(),
      [0, 0.111, -0.034], [-0.12, 0, 0], 0.010),
    caixa(0.335, 0.034, 0.043, latão,
      [0, 0.088, -0.003], zero, 0.009),
  );

  const impresso = grupo(
    caixa(0.420, 0.260, 0.012, fundo, zero, zero, 0.0055),
    caixa(0.416, 0.256, 0.008, papel, [0, 0, 0.006],
      zero, 0.0038),
    frente(0.413, 0.255, 0.009, tinta, [0, 0, 0.0145]),
  );

  noLugar(impresso, [0, 0.220, -0.010], [-0.085, 0, 0]);
  g.add(impresso);

  for (const lado of [-1, 1]) {
    g.add(
      caixa(0.031, 0.037, 0.031, latão,
        [lado * 0.145, 0.097, 0.017], [-0.08, 0, 0], 0.008),
      esf(0.007, ouro(), [lado * 0.145, 0.101, 0.035],
        [1, 1, 0.52], zero, 10),
    );
  }

  return funde(g);
}

// -----------------------------------------------------------------------------
// Cadeira de plástico
// -----------------------------------------------------------------------------

export function cadeira(cor: string): THREE.Group {
  const g = grupo();

  const plastico = mat(cor, {
    rug: 0.43, verniz: 0.27, relevo: 0.72,
  });

  const acento = mat(
    '#' + new THREE.Color(cor).multiplyScalar(0.73).getHexString(),
    { rug: 0.5, verniz: 0.17, relevo: 0.81 },
  );

  // Face superior do assento em 0.200.
  g.add(
    caixa(0.618, 0.043, 0.482, plastico,
      [0, 0.1785, 0.004], zero, 0.020),
    caixa(0.584, 0.048, 0.049, plastico,
      [0, 0.166, 0.222], [-0.12, 0, 0], 0.020),
  );

  // Pequenas nervuras moldadas na parte traseira do assento.
  for (let i = -3; i <= 3; i++) {
    g.add(caps(0.0065, 0.123, acento,
      [i * 0.062, 0.199, -0.107], [H, 0, 0], [1, 1, 0.67]));
  }

  for (const lado of [-1, 1]) {
    for (const frente of [-1, 1]) {
      const x = lado * 0.267;
      const z = frente * 0.192;

      const a: Vec = [lado * 0.306, 0.018, frente * 0.227];
      const b: Vec = [x, 0.177, z];

      g.add(
        haste(a, b, 0.026, plastico, 0.037, 14),
        oval([a[0], 0.013, a[2]], [0.034, 0.013, 0.037],
          plastico, zero, 12),
        caixa(0.048, 0.055, 0.046, plastico,
          [x, 0.157, z], zero, 0.013),
      );
    }

    g.add(
      caixa(0.040, 0.054, 0.384, plastico,
        [lado * 0.278, 0.151, -0.005], zero, 0.013),

      tuboCurvo([
        [lado * 0.281, 0.176, 0.168],
        [lado * 0.306, 0.232, 0.171],
        [lado * 0.316, 0.305, 0.150],
        [lado * 0.316, 0.323, 0.123],
      ], [0.025, 0.022, 0.021, 0.023],
      plastico, 12, 10),

      tuboCurvo([
        [lado * 0.316, 0.321, 0.148],
        [lado * 0.320, 0.330, 0.054],
        [lado * 0.318, 0.337, -0.105],
        [lado * 0.295, 0.344, -0.255],
      ], [0.024, 0.026, 0.025, 0.023],
      plastico, 14, 12),

      caixa(0.068, 0.028, 0.330, plastico,
        [lado * 0.313, 0.337, -0.028], [0.068, 0, 0], 0.013),
    );
  }

  // Encosto inclinado para trás, com vãos verticais reais.
  const encosto = grupo();

  for (const lado of [-1, 1]) {
    encosto.add(tuboCurvo([
      [lado * 0.280, -0.022, 0],
      [lado * 0.290, 0.097, -0.005],
      [lado * 0.292, 0.248, -0.010],
      [lado * 0.278, 0.369, -0.004],
      [lado * 0.248, 0.401, 0],
    ], [0.030, 0.030, 0.027, 0.027, 0.026],
    plastico, 16, 12));
  }

  encosto.add(
    caixa(0.547, 0.075, 0.043, plastico,
      [0, 0.040, -0.006], zero, 0.019),
    tuboCurvo([
      [-0.251, 0.399, 0],
      [-0.147, 0.419, -0.016],
      [0, 0.425, -0.022],
      [0.147, 0.419, -0.016],
      [0.251, 0.399, 0],
    ], [0.028, 0.030, 0.030, 0.030, 0.028],
    plastico, 22, 12),
    caixa(0.512, 0.060, 0.038, plastico,
      [0, 0.375, -0.010], zero, 0.017),
  );

  for (let i = -3; i <= 3; i++) {
    const x = i * 0.071;
    const meio = -0.022 + 0.020 * Math.pow(i / 3, 2);

    encosto.add(
      caixa(0.047, 0.316, 0.030, plastico,
        [x, 0.209, meio], [0, -x * 0.38, -x * 0.075], 0.014),
      caps(0.005, 0.213, acento,
        [x, 0.211, meio + 0.015], zero, [1, 1, 0.75]),
    );
  }

  noLugar(encosto, [0, 0.183, -0.204], [-0.263, 0, 0]);
  g.add(encosto);

  return funde(g);
}

// -----------------------------------------------------------------------------
// Isopor, gelo e latas
// -----------------------------------------------------------------------------

function lata(cor: M, faixa: M) {
  const g = grupo();
  const aluminio = mat('#d3ddda', {
    metal: 0.58, rug: 0.29, relevo: 0.43,
  });
  const escuro = mat('#486164', { rug: 0.4, metal: 0.28 });

  g.add(
    perfil([
      [0, 0.003], [0.033, 0.003],
      [0.038, 0.006], [0.039, 0.013],
      [0.043, 0.023], [0.043, 0.133],
      [0.041, 0.144], [0.036, 0.151],
      [0.036, 0.157], [0, 0.157],
    ], cor, zero, 22),
    aro(0.035, 0.0034, 0.156, aluminio),
    aro(0.036, 0.003, 0.007, aluminio),
    cil(0.033, 0.033, 0.004, aluminio,
      [0, 0.157, 0], zero, 20),
    aro(0.043, 0.003, 0.043, faixa),
    aro(0.043, 0.003, 0.113, faixa),
  );

  const f = superficie(24, 1, (u, v) => {
    const a = u * TAU;
    return [
      0.044 * Math.sin(a),
      0.066 + 0.021 * v + 0.011 * Math.sin(a),
      0.044 * Math.cos(a),
    ];
  }, faixa, false, true);
  g.add(f);

  g.add(
    oval([0, 0.160, -0.012], [0.012, 0.002, 0.008],
      escuro, zero, 9),
    oval([0, 0.164, 0.004], [0.009, 0.003, 0.016],
      aluminio, zero, 10),
    oval([0, 0.167, 0.008], [0.004, 0.0015, 0.006],
      escuro, zero, 8),
  );

  return g;
}

export function isopor(): THREE.Group {
  const g = grupo();

  const branco = mat('#f6f3e4', { rug: 0.89, relevo: 1.85 });
  const sombra = mat('#c6d6d1', { rug: 0.84, relevo: 1.58 });
  const alca = mat('#6faeb2', { rug: 0.53, verniz: 0.18 });
  const azul = mat('#238c9a', { rug: 0.37, metal: 0.24 });
  const coral = mat('#d95842', { rug: 0.38, metal: 0.22 });
  const amarela = mat('#e3a437', { rug: 0.39, metal: 0.21 });

  g.add(
    caixa(0.642, 0.064, 0.419, branco,
      [0, 0.032, 0], zero, 0.026),
    caixa(0.638, 0.238, 0.049, branco,
      [0, 0.151, 0.185], zero, 0.019),
    caixa(0.638, 0.238, 0.049, branco,
      [0, 0.151, -0.185], zero, 0.019),
    caixa(0.050, 0.239, 0.367, branco,
      [-0.295, 0.151, 0], zero, 0.019),
    caixa(0.050, 0.239, 0.367, branco,
      [0.295, 0.151, 0], zero, 0.019),
    caixa(0.535, 0.129, 0.313, sombra,
      [0, 0.124, 0], zero, 0.021),
  );

  for (const s of [-1, 1]) {
    g.add(
      caixa(0.647, 0.031, 0.054, branco,
        [0, 0.270, s * 0.187], zero, 0.014),
      caixa(0.055, 0.031, 0.376, branco,
        [s * 0.297, 0.270, 0], zero, 0.014),
      caixa(0.028, 0.063, 0.139, sombra,
        [s * 0.322, 0.177, 0], zero, 0.012),
      curva([
        [s * 0.331, 0.197, -0.057],
        [s * 0.352, 0.172, -0.052],
        [s * 0.356, 0.151, 0],
        [s * 0.352, 0.172, 0.052],
        [s * 0.331, 0.197, 0.057],
      ], 0.009, alca, 14, 7),
    );
  }

  // Tampa recuada, apoiada atrás da borda.
  const tampa = grupo(
    caixa(0.657, 0.423, 0.046, branco,
      [0, 0.2115, 0], zero, 0.021),
    caixa(0.550, 0.321, 0.032, sombra,
      [0, 0.2115, 0.027], zero, 0.015),
    caixa(0.521, 0.293, 0.032, branco,
      [0, 0.2115, 0.035], zero, 0.015),
  );

  for (const s of [-1, 1]) {
    tampa.add(caixa(0.023, 0.225, 0.024, branco,
      [s * 0.181, 0.210, 0.053], zero, 0.011));
  }

  noLugar(tampa, [0, 0.262, -0.211], [-0.40, 0, 0]);
  g.add(tampa);

  const latas: [number, number, number, number, number, M][] = [
    [-0.196, 0.168, -0.075, -0.13, 0.14, coral],
    [-0.069, 0.171, -0.078, 0.10, -0.12, azul],
    [0.074, 0.165, -0.078, -0.13, 0.18, amarela],
    [0.198, 0.163, -0.044, 0.06, -0.11, coral],
    [-0.126, 0.170, 0.072, 0.20, 0.23, amarela],
    [0.034, 0.170, 0.070, 0.15, -0.18, azul],
    [0.157, 0.160, 0.090, 0.23, 0.15, coral],
  ];

  for (const [x, y, z, rx, rz, cor] of latas) {
    g.add(noLugar(lata(cor, marfim()), [x, y, z],
      [rx, x * 3.2, rz]));
  }

  for (let i = 0; i < 52; i++) {
    const x = (rnd(2100 + i * 3) - 0.5) * 0.486;
    const z = (rnd(2101 + i * 3) - 0.5) * 0.275;
    const d = 0.033 + rnd(2102 + i * 3) * 0.028;

    const perto = latas.some(([X, , Z]) =>
      Math.hypot(x - X, z - Z) < 0.047,
    );
    if (perto) continue;

    g.add(caixa(
      d, d * 0.84, d * 0.92, gelo(),
      [x, 0.212 + rnd(i + 944) * 0.042, z],
      [rnd(i + 5) * 0.74, rnd(i + 7) * PI, rnd(i + 15) * 0.62],
      0.009,
    ));
  }

  // Rebaixo frontal e fecho.
  g.add(
    caixa(0.175, 0.047, 0.014, sombra,
      [0, 0.232, 0.213], zero, 0.007),
    caixa(0.116, 0.027, 0.025, branco,
      [0, 0.242, 0.222], zero, 0.011),
    caixa(0.064, 0.046, 0.023, alca,
      [0, 0.196, 0.224], zero, 0.009),
  );

  return funde(g);
}

// -----------------------------------------------------------------------------
// Caixa de som
// -----------------------------------------------------------------------------

export function som(): THREE.Group {
  const g = grupo();

  const corpo = mat('#23313a', {
    rug: 0.65, relevo: 1.15,
  });
  const borracha = mat('#111c25', {
    rug: 0.77, relevo: 1.12,
  });
  const cone = mat('#35464f', {
    rug: 0.61, relevo: 1.1,
  });
  const metal = mat('#627982', {
    rug: 0.41, metal: 0.35, relevo: 0.55,
  });
  const bronze = mat('#c78952', {
    rug: 0.4, metal: 0.34, relevo: 0.64,
  });
  const leds = [
    mat('#39ddb7', {
      brilha: '#24e7b4', brilho: 1.05, relevo: 0, rug: 0.4,
    }),
    mat('#fc9267', {
      brilha: '#ff7142', brilho: 0.96, relevo: 0, rug: 0.4,
    }),
    mat('#f6cf64', {
      brilha: '#ffbd43', brilho: 0.91, relevo: 0, rug: 0.4,
    }),
  ];

  g.add(
    caixa(0.473, 0.785, 0.310, corpo,
      [0, 0.416, 0], zero, 0.044),
    caixa(0.430, 0.719, 0.036, borracha,
      [0, 0.406, 0.149], zero, 0.017),
  );

  for (const s of [-1, 1]) {
    g.add(
      caixa(0.083, 0.042, 0.265, borracha,
        [s * 0.159, 0.021, 0], zero, 0.014),
      caixa(0.030, 0.690, 0.054, metal,
        [s * 0.220, 0.411, 0.106], zero, 0.014),
      caixa(0.025, 0.665, 0.050, borracha,
        [s * 0.227, 0.405, -0.108], zero, 0.012),
    );
  }

  const falante = (y: number, fase: number) => {
    const f = grupo();

    f.add(
      cil(0.161, 0.161, 0.025, corpo,
        [0, 0, 0.005], [H, 0, 0], 40),
      toro(0.151, 0.012, metal, [0, 0, 0.021]),
      toro(0.134, 0.013, borracha, [0, 0, 0.027]),
    );

    const membrana = perfil([
      [0, 0.035], [0.040, 0.032], [0.063, 0.020],
      [0.091, 0.023], [0.115, 0.032], [0.127, 0.036],
    ], cone, [0, 0, 0.003], 36);

    // Perfil de frente para o observador.
    membrana.rotation.x = H;
    const geom = membrana.geometry;
    const idx = geom.getIndex()!;
    for (let i = 0; i < idx.count; i += 3) {
      const q = idx.getX(i);
      idx.setX(i, idx.getX(i + 1));
      idx.setX(i + 1, q);
    }
    geom.computeVertexNormals();

    f.add(
      membrana,
      toro(0.108, 0.003, corpo, [0, 0, 0.037]),
      toro(0.084, 0.003, corpo, [0, 0, 0.030]),
      oval([0, 0, 0.039], [0.061, 0.061, 0.021],
        borracha, zero, 22),
      oval([0, 0, 0.051], [0.043, 0.043, 0.013],
        cone, zero, 18),
    );

    // Segmentos luminosos ao redor da suspensão.
    for (let i = 0; i < 12; i++) {
      const a = i * TAU / 12 + 0.024;
      const arco = toro(0.149, 0.0038,
        leds[(Math.floor(i / 4) + fase) % 3],
        [0, 0, 0.037], [0, 0, a], TAU / 12 - 0.064);
      arco.castShadow = false;
      f.add(arco);
    }

    for (let i = 0; i < 8; i++) {
      const a = i * TAU / 8 + PI / 8;
      f.add(cil(
        0.0055, 0.0055, 0.007, bronze,
        [Math.sin(a) * 0.166, Math.cos(a) * 0.166, 0.022],
        [H, 0, 0], 8,
      ));
    }

    noLugar(f, [0, y, 0.161]);
    return f;
  };

  g.add(falante(0.223, 0), falante(0.569, 1));

  // Painel superior, botões e alça de transporte.
  g.add(
    caixa(0.335, 0.018, 0.149, borracha,
      [0, 0.812, 0.008], zero, 0.008),
    curva([
      [-0.149, 0.796, -0.084],
      [-0.143, 0.859, -0.084],
      [-0.113, 0.879, -0.084],
      [0, 0.884, -0.084],
      [0.113, 0.879, -0.084],
      [0.143, 0.859, -0.084],
      [0.149, 0.796, -0.084],
    ], 0.017, borracha, 24, 10),
  );

  for (let i = 0; i < 3; i++) {
    const x = -0.116 + i * 0.078;
    const r = i === 0 ? 0.027 : 0.020;
    g.add(
      cil(r, r + 0.002, 0.025, metal,
        [x, 0.832, 0.023], zero, 18),
      cil(r * 0.83, r * 0.83, 0.007, corpo,
        [x, 0.848, 0.023], zero, 16),
      caixa(0.004, 0.005, r * 0.78, marfim(),
        [x, 0.853, 0.023 - r * 0.33], zero, 0.0015),
    );
  }

  for (let i = 0; i < 5; i++) {
    g.add(esf(0.0055, leds[i < 3 ? 0 : i === 3 ? 2 : 1],
      [0.074 + i * 0.017, 0.824, 0.022],
      [1, 0.66, 1], zero, 8));
  }

  return funde(g);
}

// -----------------------------------------------------------------------------
// Boia
// -----------------------------------------------------------------------------

export function boia(): THREE.Group {
  const g = grupo();

  const branco = mat('#fff4e4', {
    rug: 0.42, verniz: 0.43, relevo: 0.74,
  });
  const vermelho = mat('#db493e', {
    rug: 0.41, verniz: 0.44, relevo: 0.79,
  });
  const costura = mat('#e8cbb6', {
    rug: 0.52, verniz: 0.18, relevo: 0.89,
  });
  const valvula = mat('#b2302d', {
    rug: 0.47, verniz: 0.24, relevo: 0.72,
  });

  const R = 0.345;
  const r = 0.075;
  const altura = 0.075;
  const paineis = 12;

  // As costuras são depressões do próprio volume inflado.
  const ponto = (a: number, b: number): Vec => {
    const cost = Math.pow(Math.abs(Math.cos(a * paineis / 2)), 22);
    const barriga = 1 - 0.045 * cost;
    const q = r * barriga;

    const radial = R + q * Math.cos(b);
    const achatado = Math.sin(b) < -0.85
      ? 0.003 * suave((-Math.sin(b) - 0.85) / 0.15)
      : 0;

    return [
      Math.sin(a) * radial,
      altura + q * Math.sin(b) + achatado,
      Math.cos(a) * radial,
    ];
  };

  for (let i = 0; i < paineis; i++) {
    const m = i % 2 === 0 ? vermelho : branco;

    const painel = superficie(8, 20, (u, v) => {
      const a = (i + u) / paineis * TAU;
      return ponto(a, v * TAU);
    }, m);

    // Une as normais nas duas bordas da seção circular.
    const normal = painel.geometry.getAttribute('normal');
    const A = new THREE.Vector3();
    const B = new THREE.Vector3();
    for (let j = 0; j <= 8; j++) {
      const k = 20 * 9 + j;
      A.fromBufferAttribute(normal, j);
      B.fromBufferAttribute(normal, k);
      A.add(B).normalize();
      normal.setXYZ(j, A.x, A.y, A.z);
      normal.setXYZ(k, A.x, A.y, A.z);
    }

    g.add(painel);

    const a = i / paineis * TAU;
    const pts: Vec[] = [];

    for (let k = 0; k < 20; k++) {
      const b = k / 20 * TAU;
      const p = ponto(a, b);
      p[0] += Math.sin(a) * Math.cos(b) * 0.0015;
      p[1] += Math.sin(b) * 0.0015;
      p[2] += Math.cos(a) * Math.cos(b) * 0.0015;
      pts.push(p);
    }

    g.add(cordao(pts, 0.0027, costura, 5));
  }

  const a = TAU / 24;
  const x = Math.sin(a) * R;
  const z = Math.cos(a) * R;

  g.add(
    oval([x, 0.149, z], [0.021, 0.006, 0.018],
      valvula, [0, a, 0], 12),
    cil(0.009, 0.011, 0.014, vermelho,
      [x, 0.158, z], zero, 12),
    cil(0.010, 0.010, 0.006, valvula,
      [x, 0.167, z], zero, 12),
  );

  return funde(g);
}

// ---------------------------------------------------------------- o que o filme usa por nome
const CADEIRAS: Record<string, string> = {gpt: '#1f7f5c', cla: '#d2622a', gem: '#7443ba', dee: '#2f68c4', qwe: '#d9a21f', mim: '#cf4f86'};
export const CADEIRA = (id: string): THREE.Object3D => cadeira(CADEIRAS[id] ?? '#2f68c4');
export const OBJ: Record<string, () => THREE.Object3D> = {taca, copo, celular: () => celular('fora'), pix: () => celular('pix'), ganhou: () => celular('ganhou'), leque, espeto, uva, bilhete};
export const veste = 0;
