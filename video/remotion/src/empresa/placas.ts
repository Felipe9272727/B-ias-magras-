// Placas e avisos corporativos em 8 estilos físicos com texto proporcional e acabamento de miniatura.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {clamp, COR, grupo, lerp, malha, Marca, mat, NOME, pinta, rnd, suave, Vec} from './base';

export type Estilo =
  | 'quadro'
  | 'papelao'
  | 'faixa'
  | 'papel'
  | 'acrilico'
  | 'etiqueta'
  | 'diploma'
  | 'adesivo';

export type OpcoesPlaca = {
  largura?: number;
  altura?: number;
  q?: Marca;
  destaque?: number;
};

const TAU = Math.PI * 2;
const Z_PAREDE = -0.012;

// Paleta segura para evitar estouro de branco e bloom.
const BRANCO = '#d8d3c6';
const PAPEL_BASE = '#cfc9ba';
const PERGAMINHO = '#cfc7b4';
const TINTA_ESCURA = '#1d1e20';

type PadraoDim = {l: number; a: number};
const DIM_PADRAO: Record<Estilo, PadraoDim> = {
  quadro: {l: 0.64, a: 0.80},
  papelao: {l: 0.58, a: 0.40},
  faixa: {l: 1.60, a: 0.56},
  papel: {l: 0.24, a: 0.34},
  acrilico: {l: 0.58, a: 0.34},
  etiqueta: {l: 0.28, a: 0.44},
  diploma: {l: 0.58, a: 0.42},
  adesivo: {l: 0.76, a: 0.32},
};

// -----------------------------------------------------------------------------
// Utilitários determinísticos, cores, texturas auxiliares e geometria
// -----------------------------------------------------------------------------

function semente(estilo: Estilo, linhas: string[], q?: Marca): number {
  const texto = `${estilo}|${q ?? ''}|${linhas.join('\n')}`;
  let h = 2166136261;
  for (let i = 0; i < texto.length; i++) {
    h ^= texto.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return ((h >>> 0) % 99991) + 17;
}

function misturaCor(hexA: string, hexB: string, k: number): string {
  const a = new THREE.Color(hexA);
  const b = new THREE.Color(hexB);
  a.lerp(b, clamp(k));
  return '#' + a.getHexString();
}

function corMarca(q: Marca | undefined, neutro: string, suaviza = 0.14): string {
  if (!q) return neutro;
  return misturaCor(COR[q], '#1e2024', suaviza);
}

function dimCanvas(l: number, a: number, maior = 1280): [number, number] {
  const r = clamp(l / Math.max(0.01, a), 0.36, 3.2);
  if (r >= 1) return [maior, Math.max(400, Math.round(maior / r))];
  return [Math.max(400, Math.round(maior * r)), maior];
}

// Padroniza atributos (position, normal, uv) e remove índices antes de unir.
function normaliza(g: THREE.BufferGeometry): THREE.BufferGeometry {
  const out = g.index ? g.toNonIndexed() : g.clone();
  if (!out.getAttribute('normal')) out.computeVertexNormals();
  const pos = out.getAttribute('position');
  if (!out.getAttribute('uv')) {
    out.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.count * 2), 2));
  }
  for (const chave of Object.keys(out.attributes)) {
    if (chave !== 'position' && chave !== 'normal' && chave !== 'uv') {
      out.deleteAttribute(chave);
    }
  }
  return out;
}

function junta(geometrias: THREE.BufferGeometry[]): THREE.BufferGeometry {
  const prontas = geometrias.map(normaliza);
  for (const g of geometrias) g.dispose();
  if (prontas.length === 1) return prontas[0];
  const unida = mergeGeometries(prontas, false);
  for (const g of prontas) g.dispose();
  if (!unida) throw new Error('Falha ao unir geometrias da placa.');
  unida.computeBoundingBox();
  unida.computeBoundingSphere();
  return unida;
}

function transforma(
  g: THREE.BufferGeometry,
  pos?: Vec,
  rot?: Vec,
): THREE.BufferGeometry {
  if (rot) {
    const m = new THREE.Matrix4().makeRotationFromEuler(
      new THREE.Euler(rot[0], rot[1], rot[2]),
    );
    g.applyMatrix4(m);
  }
  if (pos) g.translate(pos[0], pos[1], pos[2]);
  return g;
}

function caixaEm(l: number, a: number, p: number, pos: Vec): THREE.BufferGeometry {
  const g = new THREE.BoxGeometry(l, a, p);
  g.translate(pos[0], pos[1], pos[2]);
  return g;
}

let materialFitaCache: THREE.MeshStandardMaterial | undefined;

function materialFitaCrepe(): THREE.MeshStandardMaterial {
  if (materialFitaCache) return materialFitaCache;
  const tex = pinta(512, 128, c => {
    const grad = c.createLinearGradient(0, 0, 0, 128);
    grad.addColorStop(0, '#c6b992');
    grad.addColorStop(0.14, '#d3c8a4');
    grad.addColorStop(0.5, '#d1c59f');
    grad.addColorStop(0.86, '#cfc39c');
    grad.addColorStop(1, '#c2b48d');
    c.fillStyle = grad;
    c.fillRect(0, 0, 512, 128);

    // Rugas transversais características do papel crepe.
    for (let x = 0; x < 512; x += 3) {
      const k = rnd(700 + x * 1.9);
      c.fillStyle = k > 0.5
        ? `rgba(88,72,42,${0.04 + (k - 0.5) * 0.14})`
        : `rgba(216,210,186,${0.04 + k * 0.1})`;
      c.fillRect(x, 0, 1.8, 128);
    }

    // Micro-vincos diagonais de colagem manual.
    c.strokeStyle = 'rgba(76,62,36,0.14)';
    c.lineWidth = 1.6;
    for (let i = 0; i < 14; i++) {
      const x0 = rnd(910 + i * 7) * 512;
      c.beginPath();
      c.moveTo(x0, 0);
      c.quadraticCurveTo(x0 + (rnd(911 + i * 7) - 0.5) * 34, 64, x0 + (rnd(912 + i * 7) - 0.5) * 42, 128);
      c.stroke();
    }

    granulaFibras(c, 512, 128, 380, 1103, 'rgba(74,60,34,0.12)', 'rgba(216,210,190,0.10)');
  });
  materialFitaCache = new THREE.MeshStandardMaterial({
    map: tex,
    color: '#ffffff',
    roughness: 0.84,
    metalness: 0,
    transparent: true,
    opacity: 0.94,
    side: THREE.FrontSide,
  });
  return materialFitaCache;
}

// Forma retangular com cantos arredondados em sentido anti-horário.
function formaRetanguloArredondado(w: number, h: number, raio: number): THREE.Shape {
  const r = Math.min(raio, w * 0.45, h * 0.45);
  const x = w * 0.5;
  const y = h * 0.5;
  const s = new THREE.Shape();
  s.moveTo(-x + r, -y);
  s.lineTo(x - r, -y);
  s.quadraticCurveTo(x, -y, x, -y + r);
  s.lineTo(x, y - r);
  s.quadraticCurveTo(x, y, x - r, y);
  s.lineTo(-x + r, y);
  s.quadraticCurveTo(-x, y, -x, y - r);
  s.lineTo(-x, -y + r);
  s.quadraticCurveTo(-x, -y, -x + r, -y);
  return s;
}

// Moldura retangular extrudada com furo interno e chanfro frontal/traseiro.
function geometriaMoldura(
  w: number,
  h: number,
  borda: number,
  profundidade: number,
  chanfro: number,
  zTras: number,
): THREE.BufferGeometry {
  const s = new THREE.Shape();
  const ox = w * 0.5 - chanfro;
  const oy = h * 0.5 - chanfro;
  s.moveTo(-ox, -oy);
  s.lineTo(ox, -oy);
  s.lineTo(ox, oy);
  s.lineTo(-ox, oy);
  s.closePath();

  const ix = Math.max(0.01, w * 0.5 - borda + chanfro);
  const iy = Math.max(0.01, h * 0.5 - borda + chanfro);
  const furo = new THREE.Path();
  furo.moveTo(-ix, -iy);
  furo.lineTo(-ix, iy);
  furo.lineTo(ix, iy);
  furo.lineTo(ix, -iy);
  furo.closePath();
  s.holes.push(furo);

  const miolo = Math.max(0.002, profundidade - chanfro * 2);
  const g = new THREE.ExtrudeGeometry(s, {
    depth: miolo,
    bevelEnabled: true,
    bevelThickness: chanfro,
    bevelSize: chanfro,
    bevelSegments: 2,
    curveSegments: 1,
  });
  g.translate(0, 0, zTras + chanfro);
  return g;
}

// Ilhós torneado orientado com eixo em +z, indo de zTras até zFrente (5 segmentos de perfil).
function geometriaIlhos(
  raioFuro: number,
  raioAba: number,
  zTras: number,
  zFrente: number,
  lados: number,
): THREE.BufferGeometry {
  const esp = zFrente - zTras;
  const aba = Math.min(0.0018, esp * 0.3);
  const pts = [
    new THREE.Vector2(raioFuro, zTras),
    new THREE.Vector2(raioAba, zTras + aba * 0.45),
    new THREE.Vector2(raioAba, zFrente - aba * 0.45),
    new THREE.Vector2(raioFuro * 1.18, zFrente),
    new THREE.Vector2(raioFuro, zFrente - aba * 0.2),
    new THREE.Vector2(raioFuro, zTras),
  ];
  const g = new THREE.LatheGeometry(pts, lados);
  g.rotateX(Math.PI * 0.5);
  return g;
}

// Fita adesiva fechada com perfil assimétrico: u=0 cola na parede, u=1 assenta sobre a placa.
function geometriaFitaAssimetrica(
  comp: number,
  larg: number,
  perfil: (u: number) => [number, number], // [zTras, zFrente]
  seed: number,
  segs = 8,
): THREE.BufferGeometry {
  const pos: number[] = [];
  const uv: number[] = [];

  const empurraTri = (
    a: Vec,
    b: Vec,
    c: Vec,
    ua: [number, number],
    ub: [number, number],
    uc: [number, number],
  ): void => {
    pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    uv.push(ua[0], ua[1], ub[0], ub[1], uc[0], uc[1]);
  };

  const quad = (a: Vec, b: Vec, c: Vec, d: Vec, u0: number, u1: number): void => {
    empurraTri(a, b, c, [u0, 0], [u1, 0], [u1, 1]);
    empurraTri(a, c, d, [u0, 0], [u1, 1], [u0, 1]);
  };

  const cimaInf: Vec[] = [];
  const cimaSup: Vec[] = [];
  const baseInf: Vec[] = [];
  const baseSup: Vec[] = [];

  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const xBase = (u - 0.5) * comp;
    // Pontas rasgadas levemente irregulares.
    const rasgoInf = i === 0 || i === segs ? (rnd(seed + i * 7) - 0.5) * larg * 0.24 : 0;
    const rasgoSup = i === 0 || i === segs ? (rnd(seed + i * 13 + 3) - 0.5) * larg * 0.24 : 0;
    const [zT, zF] = perfil(u);
    const y0 = -larg * 0.5;
    const y1 = larg * 0.5;

    cimaInf.push([xBase + rasgoInf, y0, zF]);
    cimaSup.push([xBase + rasgoSup, y1, zF]);
    baseInf.push([xBase + rasgoInf, y0, Math.max(Z_PAREDE, zT)]);
    baseSup.push([xBase + rasgoSup, y1, Math.max(Z_PAREDE, zT)]);
  }

  for (let i = 0; i < segs; i++) {
    const u0 = i / segs;
    const u1 = (i + 1) / segs;
    quad(cimaInf[i], cimaInf[i + 1], cimaSup[i + 1], cimaSup[i], u0, u1);
    quad(baseInf[i], baseSup[i], baseSup[i + 1], baseInf[i + 1], u0, u1);
    quad(baseInf[i], baseInf[i + 1], cimaInf[i + 1], cimaInf[i], u0, u1);
    quad(cimaSup[i], cimaSup[i + 1], baseSup[i + 1], baseSup[i], u0, u1);
  }

  quad(baseInf[0], cimaInf[0], cimaSup[0], baseSup[0], 0, 0.05);
  quad(cimaInf[segs], baseInf[segs], baseSup[segs], cimaSup[segs], 0.95, 1);

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

// -----------------------------------------------------------------------------
// Motor tipográfico proporcional com measureText (1 a 4 linhas, zero vazamento)
// -----------------------------------------------------------------------------

type EstiloTexto = {
  fonteDestaque: string;
  fonteNormal: string;
  corDestaque: string;
  corNormal: string;
  contornoCor?: string;
  contornoRazao?: number;
  sombraCor?: string;
  pesoDestaque?: number;
  gapRel?: number;
  inclinacaoMax?: number;
  semente?: number;
  pincel?: boolean;
  fundoPincel?: string;
  sublinhadoDestaque?: string;
  alinhamento?: 'center' | 'left';
};

type LinhaMedida = {
  texto: string;
  fonte: string;
  tam: number;
  destaque: boolean;
  altura: number;
};

function medeLinhas(
  c: CanvasRenderingContext2D,
  linhasOrig: string[],
  destaqueOrig: number | undefined,
  w: number,
  h: number,
  op: EstiloTexto,
): LinhaMedida[] {
  const linhas = linhasOrig.map(l => l.trim()).filter(l => l.length > 0);
  if (linhas.length === 0 || w <= 4 || h <= 4) return [];

  const n = linhas.length;
  const idx = Number.isFinite(destaqueOrig)
    ? clamp(Math.trunc(destaqueOrig as number), 0, n - 1)
    : 0;
  const pesoDest = n === 1 ? 1.0 : (op.pesoDestaque ?? 1.55);
  const gapRel = op.gapRel ?? 0.30;
  const margemContorno = op.contornoRazao ? op.contornoRazao * 2.2 : 0;
  const wUtil = w * (0.96 - margemContorno);
  const REF = 100;

  const largRef: number[] = [];
  const altRef: number[] = [];

  for (let i = 0; i < n; i++) {
    const isDest = i === idx;
    c.font = (isDest ? op.fonteDestaque : op.fonteNormal).replace('{S}', String(REF));
    const m = c.measureText(linhas[i]);
    largRef.push(Math.max(1, m.width));
    const asc = m.actualBoundingBoxAscent || REF * 0.78;
    const desc = m.actualBoundingBoxDescent || REF * 0.16;
    altRef.push(Math.max(REF * 0.92, (asc + desc) * 1.12));
  }

  const tamMaxLarg = largRef.map(lr => (wUtil / lr) * REF);

  const somaPesos = n === 1 ? 1 : pesoDest + (n - 1);
  const alturaRelTotal = somaPesos * 1.08 + (n - 1) * gapRel;
  const tamVert = h / Math.max(0.5, alturaRelTotal);

  const tamDest = Math.min(tamVert * pesoDest, tamMaxLarg[idx]);
  const tams = new Array<number>(n).fill(tamDest);

  if (n > 1) {
    const tetoSec = Math.min(tamVert, tamDest * 0.88);
    const maxSec = tams
      .map((_, i) => (i === idx ? Infinity : tamMaxLarg[i]))
      .filter(v => Number.isFinite(v));
    const menorSec = Math.min(...maxSec);
    const maiorSec = Math.max(...maxSec);
    const alvoSec = maiorSec <= menorSec * 1.65 ? Math.min(tetoSec, menorSec) : tetoSec;

    for (let i = 0; i < n; i++) {
      if (i !== idx) {
        tams[i] = Math.min(alvoSec, tamMaxLarg[i]);
      }
    }
  }

  const calculaAlturas = (escala: number): {alturas: number[]; gaps: number[]; total: number} => {
    const alturas = tams.map((t, i) => (t * escala * altRef[i]) / REF);
    const gaps: number[] = [];
    for (let i = 0; i < n - 1; i++) {
      gaps.push(Math.min(alturas[i], alturas[i + 1]) * gapRel);
    }
    const total = alturas.reduce((s, v) => s + v, 0) + gaps.reduce((s, v) => s + v, 0);
    return {alturas, gaps, total};
  };

  let escala = 1;
  const inicial = calculaAlturas(1);
  if (inicial.total > h) {
    escala = h / inicial.total;
  }

  const final = calculaAlturas(escala);
  return linhas.map((texto, i) => {
    const tam = Math.max(8, tams[i] * escala);
    const isDest = i === idx;
    return {
      texto,
      fonte: (isDest ? op.fonteDestaque : op.fonteNormal).replace('{S}', tam.toFixed(2)),
      tam,
      destaque: isDest,
      altura: final.alturas[i],
    };
  });
}

// Desenha uma linha letra a letra com leve variação orgânica e falhas de cerdas secas.
function desenhaTextoPincel(
  c: CanvasRenderingContext2D,
  texto: string,
  tam: number,
  cor: string,
  corFundo: string,
  seed: number,
): void {
  const chars = Array.from(texto);
  const largTotal = c.measureText(texto).width;
  let cursor = -largTotal * 0.5;

  c.save();
  c.textAlign = 'left';
  c.textBaseline = 'middle';

  for (let k = 0; k < chars.length; k++) {
    const ch = chars[k];
    const wCh = c.measureText(ch).width;
    if (ch.trim().length > 0) {
      const s = seed + k * 13.7;
      const dy = (rnd(s) - 0.5) * tam * 0.045;
      const rot = (rnd(s + 1) - 0.5) * 0.068;
      const cx = cursor + wCh * 0.5;

      c.save();
      c.translate(cx, dy);
      c.rotate(rot);
      c.textAlign = 'center';

      // Passada principal do marcador + segunda passada leve para corpo de pincel.
      c.fillStyle = cor;
      c.fillText(ch, 0, 0);
      c.globalAlpha = 0.34;
      c.fillText(ch, tam * 0.015, -tam * 0.012);

      // Micro-falhas de cerdas secas na borda da letra.
      c.globalAlpha = 0.32;
      c.strokeStyle = corFundo;
      c.lineWidth = Math.max(1.2, tam * 0.018);
      for (let f = 0; f < 2; f++) {
        const fy = (rnd(s + 4 + f * 3) - 0.5) * tam * 0.52;
        c.beginPath();
        c.moveTo(-wCh * 0.38, fy);
        c.lineTo(wCh * 0.38, fy + (rnd(s + 5 + f * 3) - 0.5) * tam * 0.08);
        c.stroke();
      }
      c.restore();
    }
    cursor += wCh;
  }
  c.restore();
}

function desenhaLinhas(
  c: CanvasRenderingContext2D,
  linhasOrig: string[],
  destaqueOrig: number | undefined,
  x: number,
  y: number,
  w: number,
  h: number,
  op: EstiloTexto,
): void {
  const medidas = medeLinhas(c, linhasOrig, destaqueOrig, w, h, op);
  if (medidas.length === 0) return;

  const gapRel = op.gapRel ?? 0.30;
  const gaps: number[] = [];
  for (let i = 0; i < medidas.length - 1; i++) {
    gaps.push(Math.min(medidas[i].altura, medidas[i + 1].altura) * gapRel);
  }
  const totalH =
    medidas.reduce((s, m) => s + m.altura, 0) +
    gaps.reduce((s, g) => s + g, 0);

  let cursorY = y + (h - totalH) * 0.5;
  const alinhamento = op.alinhamento ?? 'center';
  const anchorX = alinhamento === 'left' ? x : x + w * 0.5;
  const seed = op.semente ?? 101;

  c.save();
  c.textAlign = alinhamento;
  c.textBaseline = 'middle';
  c.lineJoin = 'round';
  c.lineCap = 'round';

  for (let i = 0; i < medidas.length; i++) {
    const m = medidas[i];
    const cy = cursorY + m.altura * 0.5;
    const cor = m.destaque ? op.corDestaque : op.corNormal;

    c.save();
    c.translate(anchorX, cy);
    if (op.inclinacaoMax) {
      c.rotate((rnd(seed + i * 19.7) - 0.5) * 2 * op.inclinacaoMax);
    }
    c.font = m.fonte;

    if (op.sombraCor) {
      c.fillStyle = op.sombraCor;
      c.fillText(m.texto, m.tam * 0.035, m.tam * 0.045);
    }

    if (op.contornoCor && op.contornoRazao) {
      c.strokeStyle = op.contornoCor;
      c.lineWidth = Math.max(2, m.tam * op.contornoRazao);
      c.strokeText(m.texto, 0, 0);
    }

    if (op.pincel) {
      desenhaTextoPincel(c, m.texto, m.tam, cor, op.fundoPincel ?? '#99754d', seed + i * 97);
    } else {
      c.fillStyle = cor;
      c.fillText(m.texto, 0, 0);
    }

    if (m.destaque && op.sublinhadoDestaque) {
      const largLinha = Math.min(w * 0.94, c.measureText(m.texto).width * 1.02);
      const sx = alinhamento === 'left' ? 0 : -largLinha * 0.5;
      const sy = m.altura * 0.44;
      c.strokeStyle = op.sublinhadoDestaque;
      c.lineWidth = Math.max(4, m.tam * 0.085);
      c.beginPath();
      if (op.pincel) {
        c.moveTo(sx, sy + (rnd(seed + 41) - 0.5) * 5);
        c.quadraticCurveTo(
          sx + largLinha * 0.5,
          sy + (rnd(seed + 42) - 0.5) * 10,
          sx + largLinha,
          sy + (rnd(seed + 43) - 0.5) * 6,
        );
      } else {
        c.moveTo(sx, sy);
        c.lineTo(sx + largLinha, sy);
      }
      c.stroke();
    }

    c.restore();
    cursorY += m.altura + (gaps[i] ?? 0);
  }

  c.restore();
}

function granulaFibras(
  c: CanvasRenderingContext2D,
  w: number,
  h: number,
  qtd: number,
  seed: number,
  escura: string,
  clara: string,
): void {
  c.save();
  c.lineWidth = 1;
  for (let i = 0; i < qtd; i++) {
    const k = seed + i * 7.3;
    const x = rnd(k) * w;
    const y = rnd(k + 1) * h;
    const comp = 2 + rnd(k + 2) * 8;
    const ang = rnd(k + 3) * TAU;
    c.strokeStyle = i % 3 === 0 ? clara : escura;
    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(x + Math.cos(ang) * comp, y + Math.sin(ang) * comp);
    c.stroke();
  }
  c.restore();
}

function sombraInternaBordas(
  c: CanvasRenderingContext2D,
  w: number,
  h: number,
  esp: number,
  alfaTopo: number,
  alfaBase: number,
): void {
  const gTopo = c.createLinearGradient(0, 0, 0, esp);
  gTopo.addColorStop(0, `rgba(14,12,10,${alfaTopo})`);
  gTopo.addColorStop(1, 'rgba(14,12,10,0)');
  c.fillStyle = gTopo;
  c.fillRect(0, 0, w, esp);

  const gBase = c.createLinearGradient(0, h, 0, h - esp * 0.85);
  gBase.addColorStop(0, `rgba(14,12,10,${alfaBase})`);
  gBase.addColorStop(1, 'rgba(14,12,10,0)');
  c.fillStyle = gBase;
  c.fillRect(0, h - esp * 0.85, w, esp * 0.85);

  const gEsq = c.createLinearGradient(0, 0, esp, 0);
  gEsq.addColorStop(0, `rgba(14,12,10,${alfaTopo * 0.85})`);
  gEsq.addColorStop(1, 'rgba(14,12,10,0)');
  c.fillStyle = gEsq;
  c.fillRect(0, 0, esp, h);

  const gDir = c.createLinearGradient(w, 0, w - esp * 0.85, 0);
  gDir.addColorStop(0, `rgba(14,12,10,${alfaBase})`);
  gDir.addColorStop(1, 'rgba(14,12,10,0)');
  c.fillStyle = gDir;
  c.fillRect(w - esp * 0.85, 0, esp * 0.85, h);
}

// -----------------------------------------------------------------------------
// 1. QUADRO — moldura chanfrada, passe-partout 3D, cartaz motivacional, vidro fosco
// -----------------------------------------------------------------------------

function criaQuadro(
  linhas: string[],
  w: number,
  h: number,
  q: Marca | undefined,
  destaque: number | undefined,
  seed: number,
): THREE.Group {
  const bordaMoldura = clamp(Math.min(w, h) * 0.068, 0.024, 0.044);
  const wVao = Math.max(0.06, w - bordaMoldura * 2);
  const hVao = Math.max(0.06, h - bordaMoldura * 2);
  const passeL = clamp(Math.min(wVao, hVao) * 0.095, 0.022, 0.056);

  // Malha 1: moldura externa chanfrada + fundo traseiro (encosta em z = -0.012).
  const moldura = geometriaMoldura(w, h, bordaMoldura, 0.032, 0.005, Z_PAREDE);
  const fundo = caixaEm(w - bordaMoldura * 0.8, h - bordaMoldura * 0.8, 0.004, [0, 0, Z_PAREDE + 0.002]);
  const geoMoldura = junta([moldura, fundo]);
  const metalica = q === 'astra' || q === 'neon';
  const matMoldura = metalica
    ? mat('#2c323b', {r: 0.48, m: 0.46})
    : mat('#3a2518', {r: 0.58, m: 0.04});

  // Malha 2: passe-partout chanfrado em 3D (z = +0.001 a +0.006, 4 mm à frente do cartaz).
  const geoPasse = normaliza(
    geometriaMoldura(wVao + 0.008, hVao + 0.008, passeL + 0.004, 0.005, 0.0015, 0.001),
  );
  const matPasse = mat('#d1cbbd', {r: 0.88, m: 0});

  // Malha 3: cartaz motivacional (z = -0.003, 5 mm à frente do fundo traseiro).
  const wArte = Math.max(0.05, wVao - passeL * 2 + 0.006);
  const hArte = Math.max(0.05, hVao - passeL * 2 + 0.006);
  const [cw, ch] = dimCanvas(wArte, hArte, 1280);
  const acento = corMarca(q, '#b59a5b', 0.16);
  const fundoBase = q === 'opus'
    ? '#221914'
    : q === 'astra'
      ? '#132225'
      : q === 'neon'
        ? '#231420'
        : '#1b222c';
  const fundoTopo = misturaCor(fundoBase, acento, 0.14);

  const tex = pinta(cw, ch, c => {
    const grad = c.createLinearGradient(0, 0, cw * 0.4, ch);
    grad.addColorStop(0, fundoTopo);
    grad.addColorStop(1, fundoBase);
    c.fillStyle = grad;
    c.fillRect(0, 0, cw, ch);

    // Desenho geométrico corporativo minimalista no fundo.
    c.save();
    const minL = Math.min(cw, ch);
    c.strokeStyle = misturaCor(acento, fundoBase, 0.58);
    c.lineWidth = Math.max(3, minL * 0.0045);

    const cx = cw * 0.5;
    const cy = ch * 0.52;
    for (let i = 1; i <= 3; i++) {
      c.beginPath();
      c.arc(cx, cy, minL * (0.19 + i * 0.13), 0, TAU);
      c.stroke();
    }

    c.fillStyle = misturaCor(acento, fundoBase, 0.78);
    c.beginPath();
    c.moveTo(0, ch);
    c.lineTo(cw * 0.42, ch);
    c.lineTo(0, ch * 0.58);
    c.closePath();
    c.fill();

    c.fillStyle = misturaCor(acento, fundoBase, 0.82);
    c.beginPath();
    c.arc(cw * 0.84, ch * 0.2, minL * 0.16, 0, TAU);
    c.fill();

    const pad = minL * 0.068;
    c.strokeStyle = misturaCor(acento, BRANCO, 0.25);
    c.lineWidth = Math.max(3, minL * 0.004);
    c.strokeRect(pad, pad, cw - pad * 2, ch - pad * 2);

    const barW = cw * 0.22;
    c.fillStyle = acento;
    c.fillRect((cw - barW) * 0.5, pad + minL * 0.052, barW, Math.max(5, minL * 0.01));
    c.fillRect((cw - barW * 0.55) * 0.5, ch - pad - minL * 0.095, barW * 0.55, Math.max(3, minL * 0.006));

    // Rodapé tipográfico corporativo discreto para reforçar a seriedade irônica.
    const legenda = q ? `CULTURA ${NOME[q]}  ·  EXCELÊNCIA OPERACIONAL` : 'CULTURA CORPORATIVA  ·  VISÃO & RESULTADO';
    const tamLeg = clamp(minL * 0.022, 13, 22);
    c.font = `700 ${tamLeg.toFixed(1)}px "JetBrains Mono"`;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillStyle = 'rgba(216,211,198,0.44)';
    c.fillText(legenda, cw * 0.5, ch - pad - minL * 0.045, cw - pad * 2.8);
    c.restore();

    granulaFibras(c, cw, ch, 900, seed, 'rgba(0,0,0,0.08)', 'rgba(216,211,198,0.05)');

    const mx = cw * 0.12;
    const my = ch * 0.17;
    desenhaLinhas(c, linhas, destaque, mx, my, cw - mx * 2, ch - my * 2.25, {
      fonteDestaque: '900 {S}px Poppins',
      fonteNormal: '800 {S}px Poppins',
      corDestaque: BRANCO,
      corNormal: misturaCor(BRANCO, acento, 0.28),
      sombraCor: 'rgba(10,12,16,0.45)',
      pesoDestaque: 1.25,
      gapRel: 0.32,
      semente: seed,
    });

    // Sombra interna projetada pelo passe-partout 3D nas 4 bordas do cartaz.
    sombraInternaBordas(c, cw, ch, minL * 0.055, 0.36, 0.20);
  });

  const geoCartaz = new THREE.PlaneGeometry(wArte, hArte);
  geoCartaz.translate(0, 0, -0.003);
  const matCartaz = mat('#ffffff', {r: 0.84, mapa: tex});

  // Malha 4: vidro fosco sem reflexo forte (z = +0.011, 5 mm à frente do passe-partout).
  const geoVidro = new THREE.PlaneGeometry(wVao + 0.004, hVao + 0.004);
  geoVidro.translate(0, 0, 0.011);
  const matVidro = new THREE.MeshStandardMaterial({
    color: '#cfd5d1',
    roughness: 0.62,
    metalness: 0.04,
    transparent: true,
    opacity: 0.12,
    depthWrite: false,
    side: THREE.FrontSide,
  });
  const meshVidro = malha(geoVidro, matVidro);
  meshVidro.castShadow = false;
  meshVidro.receiveShadow = false;

  const g = grupo(
    malha(geoMoldura, matMoldura),
    malha(geoPasse, matPasse),
    malha(geoCartaz, matCartaz),
    meshVidro,
  );
  g.name = 'Placa · quadro';
  return g;
}

// -----------------------------------------------------------------------------
// 2. PAPELÃO — pedaço rasgado espesso, pincel letra a letra, fitas assimétricas
// -----------------------------------------------------------------------------

function contornoRasgado(w: number, h: number, seed: number): [number, number][] {
  const pts: [number, number][] = [];
  const segX = 11;
  const segY = 8;
  const ampX = w * 0.026;
  const ampY = h * 0.032;

  const empurra = (x: number, y: number, nx: number, ny: number, idx: number): void => {
    const canto = Math.min(1, Math.hypot(Math.abs(x) - w * 0.5, Math.abs(y) - h * 0.5) / (Math.min(w, h) * 0.12));
    const dente = (rnd(seed + idx * 17.3) - 0.5) * 2;
    const rasgo = Math.sin(idx * 1.9 + seed) * 0.45 + dente * 0.75;
    const recuo = (1 - canto) * 0.55;
    pts.push([
      x + nx * (rasgo * ampX - recuo * ampX),
      y + ny * (rasgo * ampY - recuo * ampY),
    ]);
  };

  let k = 1;
  for (let i = 0; i < segX; i++) empurra(lerp(-w * 0.5, w * 0.5, i / segX), -h * 0.5, 0, -1, k++);
  for (let i = 0; i < segY; i++) empurra(w * 0.5, lerp(-h * 0.5, h * 0.5, i / segY), 1, 0, k++);
  for (let i = 0; i < segX; i++) empurra(lerp(w * 0.5, -w * 0.5, i / segX), h * 0.5, 0, 1, k++);
  for (let i = 0; i < segY; i++) empurra(-w * 0.5, lerp(h * 0.5, -h * 0.5, i / segY), -1, 0, k++);
  return pts;
}

function criaPapelao(
  linhas: string[],
  w: number,
  h: number,
  q: Marca | undefined,
  destaque: number | undefined,
  seed: number,
): THREE.Group {
  const borda = contornoRasgado(w, h, seed);
  const esp = 0.0065;
  const zEmpeno = (x: number, y: number): number => {
    const ux = x / (w * 0.5);
    const uy = y / (h * 0.5);
    return Math.max(0, 1 - 0.55 * (ux * ux + uy * uy)) * 0.0028
      + Math.sin(ux * 2.6 + seed) * 0.0007;
  };

  const posF: number[] = [];
  const uvF: number[] = [];
  const posB: number[] = [];
  const uvB: number[] = [];

  const triF = (a: Vec, b: Vec, c: Vec): void => {
    for (const p of [a, b, c]) {
      posF.push(p[0], p[1], p[2]);
      uvF.push(clamp(p[0] / w + 0.5, 0, 1), clamp(p[1] / h + 0.5, 0, 1));
    }
  };
  const triB = (a: Vec, b: Vec, c: Vec): void => {
    for (const p of [a, b, c]) {
      posB.push(p[0], p[1], p[2]);
      uvB.push(0.5, 0.5);
    }
  };

  const centroF: Vec = [0, 0, Z_PAREDE + esp + zEmpeno(0, 0)];
  const centroT: Vec = [0, 0, Z_PAREDE];
  const n = borda.length;

  const meioF: Vec[] = borda.map(([x, y]) => {
    const mx = x * 0.55;
    const my = y * 0.55;
    return [mx, my, Z_PAREDE + esp + zEmpeno(mx, my)];
  });
  const extF: Vec[] = borda.map(([x, y]) => [x, y, Z_PAREDE + esp + zEmpeno(x, y)]);
  const extT: Vec[] = borda.map(([x, y]) => [x, y, Z_PAREDE]);

  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    triF(centroF, meioF[i], meioF[j]);
    triF(meioF[i], extF[i], extF[j]);
    triF(meioF[i], extF[j], meioF[j]);
    triB(centroT, extT[j], extT[i]);
    triB(extT[i], extT[j], extF[j]);
    triB(extT[i], extF[j], extF[i]);
  }

  const geoFrente = new THREE.BufferGeometry();
  geoFrente.setAttribute('position', new THREE.Float32BufferAttribute(posF, 3));
  geoFrente.setAttribute('uv', new THREE.Float32BufferAttribute(uvF, 2));
  geoFrente.computeVertexNormals();

  const geoBorda = new THREE.BufferGeometry();
  geoBorda.setAttribute('position', new THREE.Float32BufferAttribute(posB, 3));
  geoBorda.setAttribute('uv', new THREE.Float32BufferAttribute(uvB, 2));
  geoBorda.computeVertexNormals();

  const [cw, ch] = dimCanvas(w, h, 1280);
  const corSub = q ? corMarca(q, '#7a2c24', 0.28) : '#7c2b22';
  const tex = pinta(cw, ch, c => {
    const grad = c.createLinearGradient(0, 0, cw, ch);
    grad.addColorStop(0, '#a68259');
    grad.addColorStop(0.5, '#99754d');
    grad.addColorStop(1, '#8c6943');
    c.fillStyle = grad;
    c.fillRect(0, 0, cw, ch);

    // Caneluras horizontais sutis do papelão ondulado.
    const passo = Math.max(8, ch / 44);
    for (let y = 0; y < ch; y += passo) {
      c.fillStyle = 'rgba(56,36,18,0.085)';
      c.fillRect(0, y, cw, passo * 0.42);
      c.fillStyle = 'rgba(218,195,158,0.055)';
      c.fillRect(0, y + passo * 0.42, cw, passo * 0.24);
    }

    // Dobra diagonal marcante de caixa reaproveitada.
    c.save();
    c.strokeStyle = 'rgba(46,28,12,0.20)';
    c.lineWidth = Math.max(5, ch * 0.011);
    c.beginPath();
    c.moveTo(cw * 0.08, ch * 0.02);
    c.lineTo(cw * 0.28, ch);
    c.stroke();
    c.strokeStyle = 'rgba(216,194,158,0.12)';
    c.lineWidth = Math.max(2, ch * 0.005);
    c.beginPath();
    c.moveTo(cw * 0.08 + 5, ch * 0.02);
    c.lineTo(cw * 0.28 + 5, ch);
    c.stroke();

    // Mancha sutil de uso/umidade perto de uma das quinas.
    const mxU = cw * (0.76 + (rnd(seed + 51) - 0.5) * 0.08);
    const myU = ch * (0.74 + (rnd(seed + 52) - 0.5) * 0.1);
    const rMancha = Math.min(cw, ch) * 0.22;
    const mancha = c.createRadialGradient(mxU, myU, rMancha * 0.15, mxU, myU, rMancha);
    mancha.addColorStop(0, 'rgba(62,38,16,0.12)');
    mancha.addColorStop(0.7, 'rgba(62,38,16,0.07)');
    mancha.addColorStop(1, 'rgba(62,38,16,0)');
    c.fillStyle = mancha;
    c.beginPath();
    c.arc(mxU, myU, rMancha, 0, TAU);
    c.fill();
    c.restore();

    granulaFibras(c, cw, ch, 2600, seed + 7, 'rgba(58,36,18,0.14)', 'rgba(214,192,155,0.12)');

    // Vinheta leve nas bordas rasgadas.
    const vinheta = c.createRadialGradient(cw * 0.5, ch * 0.5, Math.min(cw, ch) * 0.3, cw * 0.5, ch * 0.5, Math.max(cw, ch) * 0.68);
    vinheta.addColorStop(0, 'rgba(0,0,0,0)');
    vinheta.addColorStop(1, 'rgba(46,28,12,0.22)');
    c.fillStyle = vinheta;
    c.fillRect(0, 0, cw, ch);

    // Sombra suave nos 4 cantos onde as fitas crepe assentam sobre o papelão.
    for (const sx of [0, 1]) {
      for (const sy of [0, 1]) {
        const fx = sx === 0 ? cw * 0.05 : cw * 0.95;
        const fy = sy === 0 ? ch * 0.06 : ch * 0.94;
        const rs = Math.min(cw, ch) * 0.16;
        const sg = c.createRadialGradient(fx, fy, rs * 0.1, fx, fy, rs);
        sg.addColorStop(0, 'rgba(34,22,10,0.24)');
        sg.addColorStop(1, 'rgba(34,22,10,0)');
        c.fillStyle = sg;
        c.fillRect(fx - rs, fy - rs, rs * 2, rs * 2);
      }
    }

    const mx = cw * 0.115;
    const my = ch * 0.145;
    desenhaLinhas(c, linhas, destaque, mx, my, cw - mx * 2, ch - my * 2, {
      fonteDestaque: '900 {S}px Poppins',
      fonteNormal: '800 {S}px Poppins',
      corDestaque: '#1b1815',
      corNormal: '#26211c',
      pesoDestaque: 1.22,
      gapRel: 0.28,
      inclinacaoMax: 0.022,
      semente: seed + 31,
      pincel: true,
      fundoPincel: '#99754d',
      sublinhadoDestaque: corSub,
    });
  });

  // Malha 3: 4 fitas crepe assimétricas (u=0 cola na parede, u=1 assenta sobre o papelão).
  const fitas: THREE.BufferGeometry[] = [];
  const compFita = clamp(Math.min(w, h) * 0.28, 0.075, 0.135);
  const largFita = clamp(Math.min(w, h) * 0.074, 0.02, 0.032);
  const cantos: [number, number][] = [[-1, 1], [1, 1], [-1, -1], [1, -1]];

  for (let i = 0; i < cantos.length; i++) {
    const [sx, sy] = cantos[i];
    const ang = Math.atan2(-sy, -sx) + (rnd(seed + 80 + i * 9) - 0.5) * 0.14;
    const cx = sx * w * 0.495;
    const cy = sy * h * 0.485;
    const cosA = Math.cos(ang);
    const sinA = Math.sin(ang);

    const gFita = geometriaFitaAssimetrica(
      compFita,
      largFita,
      u => {
        const xLocal = (u - 0.5) * compFita;
        const wx = cx + xLocal * cosA;
        const wy = cy + xLocal * sinA;
        const zFace = Z_PAREDE + esp + Math.max(0, zEmpeno(wx, wy));
        const sobe = suave((u - 0.30) / 0.16);
        // Base sempre assentada (parede -> degrau -> face); frente >= 4.2 mm acima da face.
        const zT = lerp(Z_PAREDE, zFace, sobe);
        const zF = lerp(Z_PAREDE + 0.0022, zFace + 0.0042, sobe);
        return [zT, zF];
      },
      seed + 120 + i * 17,
      8,
    );
    transforma(gFita, [cx, cy, 0], [0, 0, ang]);
    fitas.push(gFita);
  }

  const geoFitas = junta(fitas);
  const matFrente = mat('#ffffff', {r: 0.92, mapa: tex});
  const matBorda = mat('#795a3a', {r: 0.95, m: 0});

  const g = grupo(
    malha(geoFrente, matFrente),
    malha(geoBorda, matBorda),
    malha(geoFitas, materialFitaCrepe()),
  );
  g.name = 'Placa · papelão';
  return g;
}

// -----------------------------------------------------------------------------
// 3. FAIXA — lona de inauguração estanque (12x6), barriga, vincos, ilhós e cordas
// -----------------------------------------------------------------------------

function criaFaixa(
  linhas: string[],
  w: number,
  h: number,
  q: Marca | undefined,
  destaque: number | undefined,
  seed: number,
): THREE.Group {
  const nx = 12;
  const ny = 6;
  const esp = 0.0032;

  const pontoLona = (u: number, v: number, zOff: number): Vec => {
    const x = (u - 0.5) * w;
    const centroX = Math.sin(Math.PI * u);
    const centroY = Math.sin(Math.PI * v);
    const caimento = -h * 0.036 * centroX * (0.55 + 0.45 * v);
    const y = (v - 0.5) * h + caimento;

    const barriga = 0.024 * centroX * (0.45 + 0.55 * centroY);
    const dDiag1 = Math.sin((u * 3.8 + v * 2.2) * Math.PI) * Math.exp(-3.2 * Math.hypot(u, v));
    const dDiag2 = Math.sin(((1 - u) * 3.8 + v * 2.2) * Math.PI) * Math.exp(-3.2 * Math.hypot(1 - u, v));
    const dDiag3 = Math.sin((u * 3.8 + (1 - v) * 2.2) * Math.PI) * Math.exp(-3.2 * Math.hypot(u, 1 - v));
    const dDiag4 = Math.sin(((1 - u) * 3.8 + (1 - v) * 2.2) * Math.PI) * Math.exp(-3.2 * Math.hypot(1 - u, 1 - v));
    const vincoDobra = -0.0032 * Math.exp(-Math.pow((u - 0.5) * 14, 2)) * centroY;
    const vincos = (dDiag1 + dDiag2 + dDiag3 + dDiag4) * 0.0045 + vincoDobra;

    const z = Z_PAREDE + zOff + Math.max(0, barriga + vincos);
    return [x, y, z];
  };

  // Malha 1: face frontal (12x6 = 144 tris).
  const posF: number[] = [];
  const uvF: number[] = [];
  const empurraF = (p: Vec, u: number, v: number): void => {
    posF.push(p[0], p[1], p[2]);
    uvF.push(u, v);
  };
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    for (let i = 0; i < nx; i++) {
      const u0 = i / nx;
      const u1 = (i + 1) / nx;
      const a = pontoLona(u0, v0, esp);
      const b = pontoLona(u1, v0, esp);
      const c = pontoLona(u1, v1, esp);
      const d = pontoLona(u0, v1, esp);
      empurraF(a, u0, v0); empurraF(b, u1, v0); empurraF(c, u1, v1);
      empurraF(a, u0, v0); empurraF(c, u1, v1); empurraF(d, u0, v1);
    }
  }
  const geoFrente = new THREE.BufferGeometry();
  geoFrente.setAttribute('position', new THREE.Float32BufferAttribute(posF, 3));
  geoFrente.setAttribute('uv', new THREE.Float32BufferAttribute(uvF, 2));
  geoFrente.computeVertexNormals();

  // Malha 2: verso (12x6 = 144 tris) + bordas perimetrais na mesma grade (72 tris, sem T-junction).
  const posB: number[] = [];
  const uvB: number[] = [];
  const triB = (a: Vec, b: Vec, c: Vec): void => {
    posB.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    uvB.push(0.5, 0.5, 0.5, 0.5, 0.5, 0.5);
  };
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    for (let i = 0; i < nx; i++) {
      const u0 = i / nx;
      const u1 = (i + 1) / nx;
      const a = pontoLona(u0, v0, 0);
      const b = pontoLona(u1, v0, 0);
      const c = pontoLona(u1, v1, 0);
      const d = pontoLona(u0, v1, 0);
      triB(a, c, b);
      triB(a, d, c);
    }
  }
  for (let i = 0; i < nx; i++) {
    const u0 = i / nx;
    const u1 = (i + 1) / nx;
    triB(pontoLona(u0, 0, 0), pontoLona(u1, 0, 0), pontoLona(u1, 0, esp));
    triB(pontoLona(u0, 0, 0), pontoLona(u1, 0, esp), pontoLona(u0, 0, esp));
    triB(pontoLona(u1, 1, 0), pontoLona(u0, 1, 0), pontoLona(u0, 1, esp));
    triB(pontoLona(u1, 1, 0), pontoLona(u0, 1, esp), pontoLona(u1, 1, esp));
  }
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    triB(pontoLona(1, v0, 0), pontoLona(1, v1, 0), pontoLona(1, v1, esp));
    triB(pontoLona(1, v0, 0), pontoLona(1, v1, esp), pontoLona(1, v0, esp));
    triB(pontoLona(0, v1, 0), pontoLona(0, v0, 0), pontoLona(0, v0, esp));
    triB(pontoLona(0, v1, 0), pontoLona(0, v0, esp), pontoLona(0, v1, esp));
  }
  const geoVerso = new THREE.BufferGeometry();
  geoVerso.setAttribute('position', new THREE.Float32BufferAttribute(posB, 3));
  geoVerso.setAttribute('uv', new THREE.Float32BufferAttribute(uvB, 2));
  geoVerso.computeVertexNormals();

  // Malha 3 (4 ilhós) e Malha 4 (4 cordas).
  const ilhosPos: [number, number][] = [
    [0.032, 0.085],
    [0.968, 0.085],
    [0.032, 0.915],
    [0.968, 0.915],
  ];
  const geoIlhosLista: THREE.BufferGeometry[] = [];
  const geoCordasLista: THREE.BufferGeometry[] = [];
  const rFuro = clamp(Math.min(w, h) * 0.017, 0.006, 0.011);
  const rAba = rFuro * 1.72;
  const rCorda = clamp(Math.min(w, h) * 0.008, 0.0032, 0.0052);
  const zCordaMin = Z_PAREDE + Math.max(0.0045, rCorda + 0.0006);

  for (let i = 0; i < ilhosPos.length; i++) {
    const [u, v] = ilhosPos[i];
    const p = pontoLona(u, v, 0);
    const ilhos = geometriaIlhos(rFuro, rAba, Math.max(Z_PAREDE, p[2] - 0.001), p[2] + esp + 0.0018, 12);
    ilhos.translate(p[0], p[1], 0);
    geoIlhosLista.push(ilhos);

    const dirX = u < 0.5 ? -1 : 1;
    const dirY = v < 0.5 ? -0.45 : 0.45;
    const ext = clamp(Math.min(w, h) * 0.28, 0.11, 0.22);
    const curv = new THREE.CatmullRomCurve3([
      new THREE.Vector3(p[0] - dirX * rFuro * 0.3, p[1], p[2] + esp + 0.0025),
      new THREE.Vector3(p[0] + dirX * rAba * 0.85, p[1] + dirY * 0.008, Math.max(zCordaMin, p[2] + esp * 0.6)),
      new THREE.Vector3(p[0] + dirX * ext * 0.55, p[1] + dirY * ext * 0.32 - 0.014, zCordaMin + 0.0012),
      new THREE.Vector3(p[0] + dirX * ext, p[1] + dirY * ext * 0.55 - 0.006, zCordaMin),
    ]);
    geoCordasLista.push(new THREE.TubeGeometry(curv, 10, rCorda, 5, false));
  }

  const geoIlhos = junta(geoIlhosLista);
  const geoCordas = junta(geoCordasLista);

  // Arte da lona de inauguração.
  const [cw, ch] = dimCanvas(w, h, 1536);
  const corTema = corMarca(q, '#a6342a', 0.14);
  const corSec = q ? misturaCor(COR[q], '#242933', 0.55) : '#263447';

  const tex = pinta(cw, ch, c => {
    c.fillStyle = BRANCO;
    c.fillRect(0, 0, cw, ch);

    const faixaH = ch * 0.115;
    c.fillStyle = corTema;
    c.fillRect(0, 0, cw, faixaH);
    c.fillRect(0, ch - faixaH, cw, faixaH);

    // Bandeirolas festivas laterais.
    c.fillStyle = corSec;
    const bandW = cw * 0.055;
    for (const lado of [0, 1]) {
      const bx = lado === 0 ? cw * 0.068 : cw - cw * 0.068;
      const s = lado === 0 ? 1 : -1;
      c.beginPath();
      c.moveTo(bx, faixaH * 1.15);
      c.lineTo(bx + s * bandW, ch * 0.5);
      c.lineTo(bx, ch - faixaH * 1.15);
      c.closePath();
      c.fill();
    }

    // Costura dupla da bainha.
    c.save();
    c.strokeStyle = 'rgba(42,38,34,0.34)';
    c.lineWidth = Math.max(2, ch * 0.005);
    c.setLineDash([12, 8]);
    const bm = Math.min(cw, ch) * 0.035;
    c.strokeRect(bm, bm, cw - bm * 2, ch - bm * 2);
    c.restore();

    // Sombras diagonais sutis acompanhando os vincos tensionados a partir dos 4 ilhós.
    c.save();
    for (const [u, v] of ilhosPos) {
      const ix = u * cw;
      const iy = (1 - v) * ch;
      const tx = cw * 0.5;
      const ty = ch * 0.5;
      for (let k = -1; k <= 1; k += 2) {
        const vx = lerp(ix, tx, 0.42) + k * cw * 0.03;
        const vy = lerp(iy, ty, 0.42) - k * ch * 0.04;
        const gv = c.createLinearGradient(ix, iy, vx, vy);
        gv.addColorStop(0, 'rgba(34,30,26,0.14)');
        gv.addColorStop(1, 'rgba(34,30,26,0)');
        c.strokeStyle = gv;
        c.lineWidth = Math.max(8, ch * 0.032);
        c.beginPath();
        c.moveTo(ix, iy);
        c.lineTo(vx, vy);
        c.stroke();
      }
    }
    c.restore();

    // Sombra suave da dobra vertical central.
    const dobra = c.createLinearGradient(cw * 0.47, 0, cw * 0.53, 0);
    dobra.addColorStop(0, 'rgba(32,28,24,0)');
    dobra.addColorStop(0.48, 'rgba(32,28,24,0.09)');
    dobra.addColorStop(0.54, 'rgba(216,211,198,0.08)');
    dobra.addColorStop(1, 'rgba(32,28,24,0)');
    c.fillStyle = dobra;
    c.fillRect(cw * 0.47, 0, cw * 0.06, ch);

    // Poeira sutil de rua na bainha inferior.
    const poeira = c.createLinearGradient(0, ch * 0.84, 0, ch);
    poeira.addColorStop(0, 'rgba(64,54,42,0)');
    poeira.addColorStop(1, 'rgba(64,54,42,0.16)');
    c.fillStyle = poeira;
    c.fillRect(0, ch * 0.84, cw, ch * 0.16);

    granulaFibras(c, cw, ch, 1200, seed + 13, 'rgba(40,36,30,0.06)', 'rgba(216,211,198,0.05)');

    // Furo escuro real pintado no centro de cada ilhós + anel de oclusão do metal.
    const rFuroPx = (rFuro / w) * cw * 1.08;
    const rAbaPx = (rAba / w) * cw * 1.25;
    for (const [u, v] of ilhosPos) {
      const ix = u * cw;
      const iy = (1 - v) * ch;
      const halo = c.createRadialGradient(ix, iy, rFuroPx, ix, iy, rAbaPx * 1.35);
      halo.addColorStop(0, 'rgba(22,20,18,0.45)');
      halo.addColorStop(1, 'rgba(22,20,18,0)');
      c.fillStyle = halo;
      c.beginPath();
      c.arc(ix, iy, rAbaPx * 1.35, 0, TAU);
      c.fill();

      c.fillStyle = '#151413';
      c.beginPath();
      c.arc(ix, iy, rFuroPx, 0, TAU);
      c.fill();
    }

    const mx = cw * 0.135;
    const my = faixaH + ch * 0.065;
    desenhaLinhas(c, linhas, destaque, mx, my, cw - mx * 2, ch - my * 2, {
      fonteDestaque: '900 {S}px Poppins',
      fonteNormal: '800 {S}px Poppins',
      corDestaque: TINTA_ESCURA,
      corNormal: '#1e2229',
      sublinhadoDestaque: corTema,
      sombraCor: 'rgba(30,26,22,0.12)',
      pesoDestaque: 1.3,
      gapRel: 0.24,
      semente: seed,
    });
  });

  const g = grupo(
    malha(geoFrente, mat('#ffffff', {r: 0.72, mapa: tex})),
    malha(geoVerso, mat('#bfb9aa', {r: 0.85, m: 0})),
    malha(geoIlhos, mat('#aba598', {r: 0.48, m: 0.46})),
    malha(geoCordas, mat('#b4a280', {r: 0.92, m: 0})),
  );
  g.name = 'Placa · faixa';
  return g;
}

// -----------------------------------------------------------------------------
// 4. PAPEL — folha A4 impressa às pressas, fita crepe assimétrica, canto levantado
// -----------------------------------------------------------------------------

function criaPapel(
  linhas: string[],
  w: number,
  h: number,
  q: Marca | undefined,
  destaque: number | undefined,
  seed: number,
): THREE.Group {
  const nx = 10;
  const ny = 14;
  const esp = 0.0018;

  const pontoFolha = (u: number, v: number, zOff: number): Vec => {
    const dCanto = Math.max(0, u * 0.82 + (1 - v) * 0.76 - 0.95) / 0.63;
    const dobra = suave(clamp(dCanto));
    const levanta = Math.pow(dobra, 1.85) * Math.min(w, h) * 0.14;
    const recuoX = -Math.pow(dobra, 2.2) * w * 0.032;
    const recuoY = Math.pow(dobra, 2.2) * h * 0.028;

    const ondulacao =
      Math.sin(u * Math.PI) *
      (1 - v) *
      0.0022 *
      (0.6 + 0.4 * Math.sin(v * 5 + seed));

    const x = (u - 0.5) * w + recuoX;
    const y = (v - 0.5) * h + recuoY;
    const z = Z_PAREDE + zOff + Math.max(0, levanta + ondulacao);
    return [x, y, z];
  };

  // Malha 1: face frontal (280 tris).
  const posF: number[] = [];
  const uvF: number[] = [];
  const empurraF = (p: Vec, u: number, v: number): void => {
    posF.push(p[0], p[1], p[2]);
    uvF.push(u, v);
  };
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    for (let i = 0; i < nx; i++) {
      const u0 = i / nx;
      const u1 = (i + 1) / nx;
      const a = pontoFolha(u0, v0, esp);
      const b = pontoFolha(u1, v0, esp);
      const c = pontoFolha(u1, v1, esp);
      const d = pontoFolha(u0, v1, esp);
      empurraF(a, u0, v0); empurraF(b, u1, v0); empurraF(c, u1, v1);
      empurraF(a, u0, v0); empurraF(c, u1, v1); empurraF(d, u0, v1);
    }
  }
  const geoFrente = new THREE.BufferGeometry();
  geoFrente.setAttribute('position', new THREE.Float32BufferAttribute(posF, 3));
  geoFrente.setAttribute('uv', new THREE.Float32BufferAttribute(uvF, 2));
  geoFrente.computeVertexNormals();

  // Malha 2: verso (280 tris) + bordas finas (96 tris).
  const posB: number[] = [];
  const uvB: number[] = [];
  const triB = (a: Vec, b: Vec, c: Vec): void => {
    posB.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    uvB.push(0.5, 0.5, 0.5, 0.5, 0.5, 0.5);
  };
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    for (let i = 0; i < nx; i++) {
      const u0 = i / nx;
      const u1 = (i + 1) / nx;
      const a = pontoFolha(u0, v0, 0);
      const b = pontoFolha(u1, v0, 0);
      const c = pontoFolha(u1, v1, 0);
      const d = pontoFolha(u0, v1, 0);
      triB(a, c, b);
      triB(a, d, c);
    }
  }
  for (let i = 0; i < nx; i++) {
    const u0 = i / nx;
    const u1 = (i + 1) / nx;
    triB(pontoFolha(u0, 0, 0), pontoFolha(u1, 0, 0), pontoFolha(u1, 0, esp));
    triB(pontoFolha(u0, 0, 0), pontoFolha(u1, 0, esp), pontoFolha(u0, 0, esp));
    triB(pontoFolha(u1, 1, 0), pontoFolha(u0, 1, 0), pontoFolha(u0, 1, esp));
    triB(pontoFolha(u1, 1, 0), pontoFolha(u0, 1, esp), pontoFolha(u1, 1, esp));
  }
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    triB(pontoFolha(1, v0, 0), pontoFolha(1, v1, 0), pontoFolha(1, v1, esp));
    triB(pontoFolha(1, v0, 0), pontoFolha(1, v1, esp), pontoFolha(1, v0, esp));
    triB(pontoFolha(0, v1, 0), pontoFolha(0, v0, 0), pontoFolha(0, v0, esp));
    triB(pontoFolha(0, v1, 0), pontoFolha(0, v0, esp), pontoFolha(0, v1, esp));
  }
  const geoVerso = new THREE.BufferGeometry();
  geoVerso.setAttribute('position', new THREE.Float32BufferAttribute(posB, 3));
  geoVerso.setAttribute('uv', new THREE.Float32BufferAttribute(uvB, 2));
  geoVerso.computeVertexNormals();

  // Malha 3: 2 fitas crepe assimétricas descendo da parede sobre a borda superior da folha.
  const compFita = clamp(w * 0.34, 0.068, 0.115);
  const largFita = clamp(w * 0.09, 0.019, 0.028);
  const fitas: THREE.BufferGeometry[] = [];
  const zFaceTopo = Z_PAREDE + esp;
  const posicoes: [number, number, number][] = [
    [-w * 0.34, h * 0.495, -Math.PI * 0.5 + 0.14 + (rnd(seed + 4) - 0.5) * 0.16],
    [w * 0.33, h * 0.495, -Math.PI * 0.5 - 0.18 + (rnd(seed + 9) - 0.5) * 0.16],
  ];
  for (let i = 0; i < posicoes.length; i++) {
    const [fx, fy, ang] = posicoes[i];
    const gFita = geometriaFitaAssimetrica(
      compFita,
      largFita,
      u => {
        // u=0 na parede acima da folha, degrau na borda (u~0.44), u=1 assentado sobre o papel.
        const sobe = suave((u - 0.38) / 0.12);
        const zT = lerp(Z_PAREDE, zFaceTopo, sobe);
        const zF = lerp(Z_PAREDE + 0.0018, zFaceTopo + 0.0042, sobe);
        return [zT, zF];
      },
      seed + 60 + i * 23,
      8,
    );
    transforma(gFita, [fx, fy, 0], [0, 0, ang]);
    fitas.push(gFita);
  }
  const geoFitas = junta(fitas);

  // Arte de folha A4 impressa às pressas (assimétrica, toner falhando, marca de dedo e amassado).
  const [cw, ch] = dimCanvas(w, h, 1280);
  const acento = q ? corMarca(q, '#24272b', 0.24) : '#24272b';
  const tex = pinta(cw, ch, c => {
    c.fillStyle = PAPEL_BASE;
    c.fillRect(0, 0, cw, ch);

    // Leve desalinhamento de folha puxada torta pela impressora.
    c.save();
    c.translate(cw * 0.5, ch * 0.5);
    c.rotate((rnd(seed + 2) - 0.5) * 0.028);
    c.translate(-cw * 0.5, -ch * 0.5);

    const mx = cw * 0.085;
    const my = ch * 0.095;

    // Faixa superior grossa de "AVISO" improvisado no editor de texto (assimétrica, sem caixa fechada rígida).
    const barraH = ch * 0.042;
    c.fillStyle = acento;
    c.fillRect(mx, my, cw - mx * 2.15, barraH);

    // Riscos sutis de rolete / toner acabando na faixa e em uma coluna do texto.
    for (let i = 0; i < 8; i++) {
      const ly = my + barraH * (0.14 + i * 0.11);
      c.fillStyle = 'rgba(207,201,186,0.22)';
      c.fillRect(mx, ly, cw - mx * 2.15, 1.8);
    }

    // Linha dupla simples sob a faixa e tracejado improvisado no rodapé.
    c.fillStyle = '#36383b';
    c.fillRect(mx, my + barraH + ch * 0.012, (cw - mx * 2.15) * 0.72, Math.max(3, ch * 0.004));

    c.save();
    c.strokeStyle = 'rgba(40,42,45,0.42)';
    c.lineWidth = 2.5;
    c.setLineDash([14, 9]);
    c.beginPath();
    c.moveTo(mx, ch - my - ch * 0.055);
    c.lineTo(cw - mx * 1.15, ch - my - ch * 0.055);
    c.stroke();
    c.restore();

    const padX = mx + cw * 0.02;
    const topoTxt = my + barraH + ch * 0.065;
    const altTxt = ch - my - ch * 0.10 - topoTxt;
    desenhaLinhas(c, linhas, destaque, padX, topoTxt, cw - mx * 2.15, altTxt, {
      fonteDestaque: '900 {S}px Poppins',
      fonteNormal: '800 {S}px Poppins',
      corDestaque: TINTA_ESCURA,
      corNormal: '#2c2e32',
      pesoDestaque: 1.22,
      gapRel: 0.34,
      semente: seed,
      sublinhadoDestaque: acento,
    });

    // Faixa vertical discreta de falha de toner (cartucho fraco).
    const xFalha = cw * (0.64 + (rnd(seed + 37) - 0.5) * 0.1);
    const gFalha = c.createLinearGradient(xFalha - cw * 0.03, 0, xFalha + cw * 0.03, 0);
    gFalha.addColorStop(0, 'rgba(207,201,186,0)');
    gFalha.addColorStop(0.5, 'rgba(207,201,186,0.22)');
    gFalha.addColorStop(1, 'rgba(207,201,186,0)');
    c.fillStyle = gFalha;
    c.fillRect(xFalha - cw * 0.03, my, cw * 0.06, ch - my * 2);
    c.restore();

    // Vinco horizontal da folha dobrada ao meio + leve vinco diagonal no canto levantado.
    const vinco = c.createLinearGradient(0, ch * 0.485, 0, ch * 0.515);
    vinco.addColorStop(0, 'rgba(54,48,38,0)');
    vinco.addColorStop(0.5, 'rgba(54,48,38,0.12)');
    vinco.addColorStop(0.65, 'rgba(216,211,198,0.08)');
    vinco.addColorStop(1, 'rgba(54,48,38,0)');
    c.fillStyle = vinco;
    c.fillRect(0, ch * 0.485, cw, ch * 0.03);

    c.strokeStyle = 'rgba(54,48,38,0.10)';
    c.lineWidth = Math.max(4, cw * 0.012);
    c.beginPath();
    c.moveTo(cw * 0.58, ch);
    c.lineTo(cw, ch * 0.72);
    c.stroke();

    // Marca sutil de polegar perto da margem direita.
    const gx = cw * 0.91;
    const gy = ch * 0.56;
    const gDedo = c.createRadialGradient(gx, gy, cw * 0.01, gx, gy, cw * 0.075);
    gDedo.addColorStop(0, 'rgba(72,62,48,0.11)');
    gDedo.addColorStop(1, 'rgba(72,62,48,0)');
    c.fillStyle = gDedo;
    c.beginPath();
    c.ellipse(gx, gy, cw * 0.065, ch * 0.045, -0.35, 0, TAU);
    c.fill();

    // Sombra suave onde as duas fitas crepe assentam no topo da folha.
    for (const ux of [0.16, 0.83]) {
      const fx = cw * ux;
      const sg = c.createRadialGradient(fx, ch * 0.03, cw * 0.015, fx, ch * 0.04, cw * 0.11);
      sg.addColorStop(0, 'rgba(42,36,26,0.22)');
      sg.addColorStop(1, 'rgba(42,36,26,0)');
      c.fillStyle = sg;
      c.fillRect(fx - cw * 0.11, 0, cw * 0.22, ch * 0.12);
    }

    granulaFibras(c, cw, ch, 1400, seed + 19, 'rgba(58,52,42,0.07)', 'rgba(218,214,200,0.06)');
  });

  const g = grupo(
    malha(geoFrente, mat('#ffffff', {r: 0.92, mapa: tex})),
    malha(geoVerso, mat('#c5bfb0', {r: 0.94, m: 0})),
    malha(geoFitas, materialFitaCrepe()),
  );
  g.name = 'Placa · papel';
  return g;
}

// -----------------------------------------------------------------------------
// 5. ACRÍLICO — placa fosca texturizada, 4 parafusos afastadores, tarja embutida
// -----------------------------------------------------------------------------

function geometriaParafusoAfastamento(raio: number): THREE.BufferGeometry {
  const rHaste = raio * 0.72;
  const rTampa = raio;
  const pts = [
    new THREE.Vector2(0, Z_PAREDE),
    new THREE.Vector2(rHaste, Z_PAREDE),
    new THREE.Vector2(rHaste, 0.004),
    new THREE.Vector2(rTampa, 0.012),
    new THREE.Vector2(rTampa, 0.0185),
    new THREE.Vector2(rTampa * 0.76, 0.020),
    new THREE.Vector2(0, 0.020),
  ];
  const g = new THREE.LatheGeometry(pts, 14);
  g.rotateX(Math.PI * 0.5);
  return g;
}

function criaAcrilico(
  linhas: string[],
  w: number,
  h: number,
  q: Marca | undefined,
  destaque: number | undefined,
  seed: number,
): THREE.Group {
  const raioCanto = clamp(Math.min(w, h) * 0.045, 0.008, 0.018);

  // Malha 1: 4 parafusos de afastamento torneados (encostam em z = -0.012).
  const rParaf = clamp(Math.min(w, h) * 0.032, 0.008, 0.013);
  const mxP = Math.max(rParaf * 2.4, w * 0.068);
  const myP = Math.max(rParaf * 2.4, h * 0.115);
  const parafusos: THREE.BufferGeometry[] = [];
  for (const sx of [-1, 1]) {
    for (const sy of [-1, 1]) {
      const p = geometriaParafusoAfastamento(rParaf);
      p.translate(sx * (w * 0.5 - mxP), sy * (h * 0.5 - myP), 0);
      parafusos.push(p);
    }
  }
  const geoParafusos = junta(parafusos);
  const matMetal = mat('#b6bbc1', {r: 0.46, m: 0.48});

  // Malha 2: placa de acrílico fosco chanfrada (z = +0.004 a +0.011) com textura jateada sutil.
  const shapePlaca = formaRetanguloArredondado(w - 0.002, h - 0.002, raioCanto);
  const geoPlaca = normaliza(
    new THREE.ExtrudeGeometry(shapePlaca, {
      depth: 0.005,
      bevelEnabled: true,
      bevelThickness: 0.001,
      bevelSize: 0.001,
      bevelSegments: 1,
      curveSegments: 8,
    }),
  );
  geoPlaca.translate(0, 0, 0.005);

  // Mapeamento UV planar exato [0,1]x[0,1] para alinhar halos dos 4 furos aos parafusos.
  const posP = geoPlaca.getAttribute('position');
  const uvP = geoPlaca.getAttribute('uv');
  for (let i = 0; i < posP.count; i++) {
    uvP.setXY(i, clamp(posP.getX(i) / w + 0.5, 0, 1), clamp(posP.getY(i) / h + 0.5, 0, 1));
  }

  const [aw, ah] = dimCanvas(w, h, 640);
  const texPlaca = pinta(aw, ah, c => {
    const grad = c.createLinearGradient(0, 0, aw, ah);
    grad.addColorStop(0, '#d2d7d5');
    grad.addColorStop(0.5, '#c7cecd');
    grad.addColorStop(1, '#bcc4c4');
    c.fillStyle = grad;
    c.fillRect(0, 0, aw, ah);

    // Faixa diagonal acetinada muito suave.
    const brilho = c.createLinearGradient(0, ah * 0.1, aw, ah * 0.9);
    brilho.addColorStop(0, 'rgba(216,211,198,0)');
    brilho.addColorStop(0.45, 'rgba(216,211,198,0.09)');
    brilho.addColorStop(0.55, 'rgba(216,211,198,0.09)');
    brilho.addColorStop(1, 'rgba(216,211,198,0)');
    c.fillStyle = brilho;
    c.fillRect(0, 0, aw, ah);

    granulaFibras(c, aw, ah, 700, seed + 71, 'rgba(30,38,44,0.03)', 'rgba(216,211,198,0.04)');

    // Halo sutil de oclusão ao redor dos 4 furos dos parafusos.
    const rHalo = (rParaf / w) * aw * 2.3;
    for (const sx of [-1, 1]) {
      for (const sy of [-1, 1]) {
        const px = (0.5 + (sx * (w * 0.5 - mxP)) / w) * aw;
        const py = (0.5 - (sy * (h * 0.5 - myP)) / h) * ah;
        const hGrad = c.createRadialGradient(px, py, rHalo * 0.35, px, py, rHalo);
        hGrad.addColorStop(0, 'rgba(28,34,40,0.28)');
        hGrad.addColorStop(1, 'rgba(28,34,40,0)');
        c.fillStyle = hGrad;
        c.beginPath();
        c.arc(px, py, rHalo, 0, TAU);
        c.fill();
      }
    }
  });

  const matAcrilico = new THREE.MeshStandardMaterial({
    map: texPlaca,
    color: '#ffffff',
    roughness: 0.46,
    metalness: 0.04,
    transparent: true,
    opacity: 0.88,
    depthWrite: true,
    side: THREE.FrontSide,
  });
  const meshPlaca = malha(geoPlaca, matAcrilico);
  meshPlaca.renderOrder = 1;

  // Malha 3: tarja lateral 3D embutida em z = 0.010 até z = 0.015 (sem vão de ar).
  const tarjaW = clamp(w * 0.055, 0.018, 0.036);
  const tarjaH = Math.max(0.06, h - myP * 2.2);
  const tarjaX = -w * 0.5 + mxP * 1.9 + tarjaW * 0.5;
  const shapeTarja = formaRetanguloArredondado(tarjaW, tarjaH, tarjaW * 0.22);
  const geoTarja = normaliza(
    new THREE.ExtrudeGeometry(shapeTarja, {
      depth: 0.0038,
      bevelEnabled: true,
      bevelThickness: 0.0006,
      bevelSize: 0.0006,
      bevelSegments: 1,
      curveSegments: 4,
    }),
  );
  geoTarja.translate(tarjaX, 0, 0.0106);
  const corTarja = corMarca(q, '#3f5968', 0.14);
  const matTarja = mat(corTarja, {r: 0.50, m: 0.06});

  // Malha 4: serigrafia frontal (z = +0.0155, 4.5 mm à frente do acrílico, renderOrder = 2).
  const xTextoEsq = tarjaX + tarjaW * 0.5 + w * 0.038;
  const xTextoDir = w * 0.5 - mxP * 1.65;
  const wTexto = Math.max(0.08, xTextoDir - xTextoEsq);
  const hTexto = Math.max(0.06, h - myP * 1.5);
  const cxTexto = (xTextoEsq + xTextoDir) * 0.5;

  const [cw, ch] = dimCanvas(wTexto, hTexto, 1280);
  const tex = pinta(cw, ch, c => {
    c.clearRect(0, 0, cw, ch);

    c.fillStyle = corTarja;
    c.fillRect(cw * 0.02, ch * 0.04, cw * 0.28, Math.max(4, ch * 0.012));
    c.fillStyle = 'rgba(34,42,48,0.28)';
    c.fillRect(cw * 0.02, ch * 0.94, cw * 0.96, Math.max(2, ch * 0.006));

    desenhaLinhas(c, linhas, destaque, cw * 0.02, ch * 0.10, cw * 0.96, ch * 0.80, {
      fonteDestaque: '900 {S}px Poppins',
      fonteNormal: '800 {S}px Poppins',
      corDestaque: '#181e24',
      corNormal: '#2d3740',
      pesoDestaque: 1.25,
      gapRel: 0.30,
      alinhamento: 'left',
      semente: seed,
    });
  });

  const geoSerigrafia = new THREE.PlaneGeometry(wTexto, hTexto);
  geoSerigrafia.translate(cxTexto, 0, 0.0155);
  const matSerigrafia = new THREE.MeshStandardMaterial({
    map: tex,
    color: '#ffffff',
    roughness: 0.55,
    metalness: 0,
    transparent: true,
    alphaTest: 0.04,
    depthWrite: false,
    side: THREE.FrontSide,
  });
  const meshSerigrafia = malha(geoSerigrafia, matSerigrafia);
  meshSerigrafia.castShadow = false;
  meshSerigrafia.renderOrder = 2;

  const g = grupo(
    malha(geoParafusos, matMetal),
    meshPlaca,
    malha(geoTarja, matTarja),
    meshSerigrafia,
  );
  g.name = 'Placa · acrílico';
  return g;
}

// -----------------------------------------------------------------------------
// 6. ETIQUETA — cartão kraft estanque com ilhós e barbante atravessando o furo
// -----------------------------------------------------------------------------

function criaEtiqueta(
  linhas: string[],
  w: number,
  h: number,
  q: Marca | undefined,
  destaque: number | undefined,
  seed: number,
): THREE.Group {
  const chanfro = Math.min(w * 0.24, h * 0.16);
  const raioBase = Math.min(w, h) * 0.045;
  const esp = 0.004;
  const yFuro = h * 0.5 - Math.max(chanfro * 0.52, h * 0.085);
  const rFuro = clamp(Math.min(w, h) * 0.042, 0.008, 0.014);

  const shape = new THREE.Shape();
  shape.moveTo(-w * 0.5 + raioBase, -h * 0.5);
  shape.lineTo(w * 0.5 - raioBase, -h * 0.5);
  shape.quadraticCurveTo(w * 0.5, -h * 0.5, w * 0.5, -h * 0.5 + raioBase);
  shape.lineTo(w * 0.5, h * 0.5 - chanfro);
  shape.lineTo(w * 0.5 - chanfro, h * 0.5);
  shape.lineTo(-w * 0.5 + chanfro, h * 0.5);
  shape.lineTo(-w * 0.5, h * 0.5 - chanfro);
  shape.lineTo(-w * 0.5, -h * 0.5 + raioBase);
  shape.quadraticCurveTo(-w * 0.5, -h * 0.5, -w * 0.5 + raioBase, -h * 0.5);

  const furo = new THREE.Path();
  furo.absarc(0, yFuro, rFuro, 0, TAU, true);
  shape.holes.push(furo);

  // Malha 1: frente do cartão em z = Z_PAREDE + esp.
  const divCurva = 12;
  const geoFrente = normaliza(new THREE.ShapeGeometry(shape, divCurva));
  const posF = geoFrente.getAttribute('position');
  const uvF = geoFrente.getAttribute('uv');
  for (let i = 0; i < posF.count; i++) {
    const x = posF.getX(i);
    const y = posF.getY(i);
    posF.setZ(i, Z_PAREDE + esp);
    uvF.setXY(i, clamp(x / w + 0.5, 0, 1), clamp(y / h + 0.5, 0, 1));
  }
  geoFrente.computeVertexNormals();

  // Malha 2: verso em z = Z_PAREDE + paredes laterais na mesma subdivisão (12, sem T-junction).
  const geoVerso = normaliza(new THREE.ShapeGeometry(shape, divCurva));
  const posV = geoVerso.getAttribute('position');
  for (let i = 0; i < posV.count; i += 3) {
    const x1 = posV.getX(i + 1);
    const y1 = posV.getY(i + 1);
    const x2 = posV.getX(i + 2);
    const y2 = posV.getY(i + 2);
    posV.setXYZ(i + 1, x2, y2, Z_PAREDE);
    posV.setXYZ(i + 2, x1, y1, Z_PAREDE);
    posV.setZ(i, Z_PAREDE);
  }
  geoVerso.computeVertexNormals();

  const contornoExt = shape.getPoints(divCurva);
  const posLat: number[] = [];
  const uvLat: number[] = [];
  const addQuad = (a: Vec, b: Vec, c: Vec, d: Vec): void => {
    posLat.push(
      a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2],
      a[0], a[1], a[2], c[0], c[1], c[2], d[0], d[1], d[2],
    );
    uvLat.push(0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1);
  };
  for (let i = 0; i < contornoExt.length - 1; i++) {
    const p0 = contornoExt[i];
    const p1 = contornoExt[i + 1];
    if (p0.distanceToSquared(p1) < 1e-8) continue;
    addQuad(
      [p0.x, p0.y, Z_PAREDE],
      [p1.x, p1.y, Z_PAREDE],
      [p1.x, p1.y, Z_PAREDE + esp],
      [p0.x, p0.y, Z_PAREDE + esp],
    );
  }

  const geoLaterais = new THREE.BufferGeometry();
  geoLaterais.setAttribute('position', new THREE.Float32BufferAttribute(posLat, 3));
  geoLaterais.setAttribute('uv', new THREE.Float32BufferAttribute(uvLat, 2));
  geoLaterais.computeVertexNormals();
  const geoCorpo = junta([geoVerso, geoLaterais]);

  // Malha 3: ilhós metálico no furo do topo.
  const geoIlhos = normaliza(
    geometriaIlhos(rFuro * 0.86, rFuro * 1.55, Z_PAREDE, Z_PAREDE + esp + 0.0022, 18),
  );
  geoIlhos.translate(0, yFuro, 0);

  // Malha 4: barbante atravessando o furo (z >= Z_PAREDE + rBarbante) + nó acima da borda.
  const alturaAlca = clamp(h * 0.28, 0.075, 0.14);
  const rBarbante = clamp(Math.min(w, h) * 0.011, 0.0024, 0.0038);
  const zDentroFuro = Z_PAREDE + rBarbante + 0.0005;
  const zSobreBorda = Z_PAREDE + esp + rBarbante + 0.0012;
  const curvAlca = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-rFuro * 0.22, yFuro - rFuro * 0.05, zDentroFuro),
    new THREE.Vector3(-rFuro * 0.30, yFuro + rFuro * 0.85, zSobreBorda),
    new THREE.Vector3(-rFuro * 0.32, h * 0.5 + alturaAlca * 0.18, zSobreBorda - 0.001),
    new THREE.Vector3(-w * 0.085, h * 0.5 + alturaAlca * 0.66, Z_PAREDE + rBarbante + 0.0015),
    new THREE.Vector3(0, h * 0.5 + alturaAlca, Z_PAREDE + rBarbante + 0.0006),
    new THREE.Vector3(w * 0.085, h * 0.5 + alturaAlca * 0.66, Z_PAREDE + rBarbante + 0.0015),
    new THREE.Vector3(rFuro * 0.32, h * 0.5 + alturaAlca * 0.18, zSobreBorda - 0.001),
    new THREE.Vector3(rFuro * 0.30, yFuro + rFuro * 0.85, zSobreBorda),
    new THREE.Vector3(rFuro * 0.22, yFuro - rFuro * 0.05, zDentroFuro),
  ]);
  const geoAlca = new THREE.TubeGeometry(curvAlca, 24, rBarbante, 6, false);

  // Nó apertado acima da borda superior, garantindo minZ >= Z_PAREDE.
  const yNo = h * 0.5 + alturaAlca * 0.18;
  const rNo = rBarbante * 2.0;
  const rTuboNo = rBarbante * 0.85;
  const zCentroNo = Math.max(zSobreBorda - 0.001, Z_PAREDE + rNo * 0.62 + rTuboNo + 0.0008);
  const curvNo = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-rNo, yNo, zCentroNo),
    new THREE.Vector3(0, yNo + rBarbante * 0.55, zCentroNo + rNo * 0.72),
    new THREE.Vector3(rNo, yNo, zCentroNo),
    new THREE.Vector3(0, yNo - rBarbante * 0.55, zCentroNo - rNo * 0.55),
  ], true);
  const geoNo = new THREE.TubeGeometry(curvNo, 12, rTuboNo, 5, true);
  const geoBarbante = junta([geoAlca, geoNo]);

  // Arte do cartão kraft com leve desgaste nas bordas chanfradas.
  const [cw, ch] = dimCanvas(w, h, 1280);
  const corAcento = corMarca(q, '#4a3522', 0.28);
  const tex = pinta(cw, ch, c => {
    const grad = c.createLinearGradient(0, 0, cw, ch);
    grad.addColorStop(0, '#c0a176');
    grad.addColorStop(0.55, '#b49367');
    grad.addColorStop(1, '#a48358');
    c.fillStyle = grad;
    c.fillRect(0, 0, cw, ch);

    granulaFibras(c, cw, ch, 2400, seed + 29, 'rgba(66,44,20,0.14)', 'rgba(218,198,162,0.12)');

    // Desgaste e escurecimento suave nas bordas e nos ombros chanfrados.
    sombraInternaBordas(c, cw, ch, Math.min(cw, ch) * 0.045, 0.16, 0.18);
    const chX = (chanfro / w) * cw;
    const chY = (chanfro / h) * ch;
    c.save();
    c.strokeStyle = 'rgba(58,38,18,0.28)';
    c.lineWidth = Math.max(12, Math.min(cw, ch) * 0.032);
    c.beginPath();
    c.moveTo(0, chY);
    c.lineTo(chX, 0);
    c.moveTo(cw - chX, 0);
    c.lineTo(cw, chY);
    c.stroke();
    c.restore();

    const fyCanvas = (0.5 - yFuro / h) * ch;
    c.strokeStyle = corAcento;
    c.lineWidth = Math.max(8, Math.min(cw, ch) * 0.024);
    c.beginPath();
    c.arc(cw * 0.5, fyCanvas, (rFuro / w) * cw * 1.65, 0, TAU);
    c.stroke();

    const topoArea = fyCanvas + Math.max(ch * 0.095, (rFuro / h) * ch * 2.5);
    const padX = cw * 0.09;
    const baseY = ch * 0.92;
    c.strokeStyle = 'rgba(42,30,18,0.52)';
    c.lineWidth = Math.max(3, Math.min(cw, ch) * 0.005);
    c.strokeRect(padX, topoArea, cw - padX * 2, baseY - topoArea);

    const faixaH = (baseY - topoArea) * 0.06;
    c.fillStyle = corAcento;
    c.fillRect(padX, topoArea, cw - padX * 2, faixaH);

    c.strokeStyle = 'rgba(46,32,18,0.10)';
    c.lineWidth = 2;
    for (let i = 1; i < 5; i++) {
      const ly = lerp(topoArea + faixaH, baseY, i / 5);
      c.beginPath();
      c.moveTo(padX + cw * 0.03, ly);
      c.lineTo(cw - padX - cw * 0.03, ly);
      c.stroke();
    }

    const tx = padX + cw * 0.05;
    const ty = topoArea + faixaH + (baseY - topoArea) * 0.06;
    const tw = cw - tx * 2;
    const th = baseY - ty - (baseY - topoArea) * 0.06;
    desenhaLinhas(c, linhas, destaque, tx, ty, tw, th, {
      fonteDestaque: '900 {S}px Poppins',
      fonteNormal: '800 {S}px Poppins',
      corDestaque: '#1e1710',
      corNormal: '#2c2218',
      pesoDestaque: 1.22,
      gapRel: 0.30,
      semente: seed,
      sublinhadoDestaque: corAcento,
    });
  });

  const g = grupo(
    malha(geoFrente, mat('#ffffff', {r: 0.90, mapa: tex})),
    malha(geoCorpo, mat('#8f704a', {r: 0.93, m: 0})),
    malha(geoIlhos, mat('#b08f52', {r: 0.48, m: 0.46})),
    malha(geoBarbante, mat('#bfb294', {r: 0.94, m: 0})),
  );
  g.name = 'Placa · etiqueta';
  return g;
}

// -----------------------------------------------------------------------------
// 7. DIPLOMA — moldura fina, arabescos, faixa e selo/fitas assentados no papel
// -----------------------------------------------------------------------------

function geometriaSeloDentado(raio: number, zBase: number, zTopo: number): THREE.BufferGeometry {
  // 24 pontas = 48 segmentos na silhueta circular de destaque.
  const lados = 48;
  const pos: number[] = [];
  const uv: number[] = [];

  const tri = (a: Vec, b: Vec, c: Vec): void => {
    pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    uv.push(0.5, 0.5, 0.5, 0.5, 0.5, 0.5);
  };

  const zMeio = lerp(zBase, zTopo, 0.80);
  const extT: Vec[] = [];
  const extF: Vec[] = [];
  const med: Vec[] = [];

  for (let i = 0; i < lados; i++) {
    const a = (i / lados) * TAU;
    const r = i % 2 === 0 ? raio : raio * 0.87;
    const c = Math.cos(a);
    const s = Math.sin(a);
    extT.push([r * c, r * s, zBase]);
    extF.push([r * 0.96 * c, r * 0.96 * s, zMeio]);
    med.push([raio * 0.68 * c, raio * 0.68 * s, zTopo]);
  }
  const centro: Vec = [0, 0, zTopo + (zTopo - zBase) * 0.08];

  for (let i = 0; i < lados; i++) {
    const j = (i + 1) % lados;
    tri(extT[i], extT[j], extF[j]);
    tri(extT[i], extF[j], extF[i]);
    tri(extF[i], extF[j], med[j]);
    tri(extF[i], med[j], med[i]);
    tri(med[i], med[j], centro);
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

function geometriaFitaSelo(comp: number, larg: number, zBase: number, esp: number): THREE.BufferGeometry {
  const s = new THREE.Shape();
  s.moveTo(-larg * 0.5, 0);
  s.lineTo(-larg * 0.5, -comp);
  s.lineTo(0, -comp + larg * 0.55);
  s.lineTo(larg * 0.5, -comp);
  s.lineTo(larg * 0.5, 0);
  s.closePath();

  const g = new THREE.ExtrudeGeometry(s, {
    depth: esp,
    bevelEnabled: false,
    curveSegments: 1,
  });
  g.translate(0, 0, zBase);
  return g;
}

function desenhaArabescoCanto(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  tam: number,
  sx: number,
  sy: number,
  cor: string,
): void {
  c.save();
  c.translate(x, y);
  c.scale(sx, sy);
  c.strokeStyle = cor;
  c.lineWidth = Math.max(2.5, tam * 0.036);
  c.lineCap = 'round';

  c.beginPath();
  c.moveTo(0, tam * 0.85);
  c.bezierCurveTo(tam * 0.05, tam * 0.25, tam * 0.25, tam * 0.05, tam * 0.85, 0);
  c.stroke();

  c.beginPath();
  c.moveTo(tam * 0.14, tam * 0.62);
  c.bezierCurveTo(tam * 0.36, tam * 0.58, tam * 0.42, tam * 0.22, tam * 0.22, tam * 0.22);
  c.bezierCurveTo(tam * 0.10, tam * 0.22, tam * 0.14, tam * 0.38, tam * 0.28, tam * 0.34);
  c.stroke();

  c.beginPath();
  c.moveTo(tam * 0.62, tam * 0.14);
  c.bezierCurveTo(tam * 0.58, tam * 0.36, tam * 0.22, tam * 0.42, tam * 0.22, tam * 0.22);
  c.stroke();

  c.fillStyle = cor;
  c.beginPath();
  c.arc(tam * 0.10, tam * 0.10, tam * 0.055, 0, TAU);
  c.fill();
  c.restore();
}

function criaDiploma(
  linhas: string[],
  w: number,
  h: number,
  q: Marca | undefined,
  destaque: number | undefined,
  seed: number,
): THREE.Group {
  const borda = clamp(Math.min(w, h) * 0.048, 0.016, 0.028);
  const wVao = Math.max(0.06, w - borda * 2);
  const hVao = Math.max(0.06, h - borda * 2);
  const zPapel = -0.003;

  // Malha 1: moldura fina chanfrada + fundo traseiro (encosta em z = -0.012).
  const moldura = geometriaMoldura(w, h, borda, 0.026, 0.004, Z_PAREDE);
  const fundo = caixaEm(w - borda * 0.8, h - borda * 0.8, 0.004, [0, 0, Z_PAREDE + 0.002]);
  const geoMoldura = junta([moldura, fundo]);
  const matMoldura = mat('#362117', {r: 0.54, m: 0.05});

  const rSelo = clamp(Math.min(wVao, hVao) * 0.105, 0.026, 0.044);
  const seloX = wVao * 0.5 - rSelo * 1.95;
  const seloY = -hVao * 0.5 + rSelo * 1.95;

  // Malha 2: pergaminho impresso em z = -0.003 (5 mm à frente do fundo traseiro).
  const wPapel = wVao + 0.006;
  const hPapel = hVao + 0.006;
  const [cw, ch] = dimCanvas(wPapel, hPapel, 1408);
  const corFaixa = corMarca(q, '#7d2830', 0.20);
  const corOuroTinta = '#8c6f3b';

  const tex = pinta(cw, ch, c => {
    const grad = c.createRadialGradient(cw * 0.5, ch * 0.48, Math.min(cw, ch) * 0.15, cw * 0.5, ch * 0.5, Math.max(cw, ch) * 0.72);
    grad.addColorStop(0, '#d5cebc');
    grad.addColorStop(0.75, PERGAMINHO);
    grad.addColorStop(1, '#bdb49e');
    c.fillStyle = grad;
    c.fillRect(0, 0, cw, ch);

    granulaFibras(c, cw, ch, 1800, seed + 41, 'rgba(72,56,34,0.075)', 'rgba(220,214,196,0.06)');

    const minL = Math.min(cw, ch);
    const m1 = minL * 0.058;
    const m2 = minL * 0.082;

    c.strokeStyle = corOuroTinta;
    c.lineWidth = Math.max(4, minL * 0.0065);
    c.strokeRect(m1, m1, cw - m1 * 2, ch - m1 * 2);
    c.strokeStyle = '#3a3228';
    c.lineWidth = Math.max(2, minL * 0.0028);
    c.strokeRect(m2, m2, cw - m2 * 2, ch - m2 * 2);

    const tamA = minL * 0.155;
    desenhaArabescoCanto(c, m2, m2, tamA, 1, 1, corOuroTinta);
    desenhaArabescoCanto(c, cw - m2, m2, tamA, -1, 1, corOuroTinta);
    desenhaArabescoCanto(c, m2, ch - m2, tamA, 1, -1, corOuroTinta);
    desenhaArabescoCanto(c, cw - m2, ch - m2, tamA, -1, -1, corOuroTinta);

    // Faixa ornamental (ribbon) no topo.
    const fxW = cw * 0.44;
    const fxH = minL * 0.052;
    const fxX = (cw - fxW) * 0.5;
    const fxY = m2 + minL * 0.042;
    c.fillStyle = corFaixa;
    c.fillRect(fxX, fxY, fxW, fxH);
    for (const s of [-1, 1]) {
      const bx = s < 0 ? fxX : fxX + fxW;
      c.fillStyle = misturaCor(corFaixa, '#1c1412', 0.25);
      c.beginPath();
      c.moveTo(bx, fxY + fxH * 0.22);
      c.lineTo(bx + s * fxH * 0.9, fxY + fxH * 0.22);
      c.lineTo(bx + s * fxH * 0.55, fxY + fxH * 0.68);
      c.lineTo(bx + s * fxH * 0.9, fxY + fxH * 1.14);
      c.lineTo(bx, fxY + fxH * 1.14);
      c.closePath();
      c.fill();
    }
    c.strokeStyle = '#c9ae72';
    c.lineWidth = Math.max(2, fxH * 0.06);
    c.strokeRect(fxX + 5, fxY + 5, fxW - 10, fxH - 10);

    // Linha e assinatura caligráfica no rodapé esquerdo.
    const assY = ch - m2 - minL * 0.095;
    c.strokeStyle = 'rgba(54,46,36,0.55)';
    c.lineWidth = Math.max(2, minL * 0.003);
    c.beginPath();
    c.moveTo(cw * 0.16, assY);
    c.lineTo(cw * 0.44, assY);
    c.stroke();

    c.strokeStyle = 'rgba(38,44,58,0.68)';
    c.lineWidth = Math.max(2.5, minL * 0.004);
    c.beginPath();
    c.moveTo(cw * 0.20, assY - minL * 0.02);
    c.bezierCurveTo(cw * 0.24, assY - minL * 0.075, cw * 0.27, assY + minL * 0.015, cw * 0.31, assY - minL * 0.032);
    c.bezierCurveTo(cw * 0.34, assY - minL * 0.055, cw * 0.36, assY - minL * 0.005, cw * 0.40, assY - minL * 0.022);
    c.stroke();

    // Sombra projetada atrás do selo dourado e das duas fitas em V.
    const scx = (seloX / wPapel + 0.5) * cw;
    const scy = (0.5 - seloY / hPapel) * ch;
    const srPx = (rSelo / wPapel) * cw;
    c.save();
    for (const s of [-1, 1]) {
      c.save();
      c.translate(scx + s * srPx * 0.32 + srPx * 0.08, scy + srPx * 0.16);
      c.rotate(-s * 0.28);
      c.fillStyle = 'rgba(36,28,18,0.22)';
      c.fillRect(-srPx * 0.26, 0, srPx * 0.52, srPx * 1.68);
      c.restore();
    }
    const sgSelo = c.createRadialGradient(scx + srPx * 0.08, scy + srPx * 0.1, srPx * 0.35, scx + srPx * 0.08, scy + srPx * 0.1, srPx * 1.28);
    sgSelo.addColorStop(0, 'rgba(36,28,18,0.34)');
    sgSelo.addColorStop(1, 'rgba(36,28,18,0)');
    c.fillStyle = sgSelo;
    c.beginPath();
    c.arc(scx + srPx * 0.08, scy + srPx * 0.1, srPx * 1.28, 0, TAU);
    c.fill();
    c.restore();

    const tx = cw * 0.14;
    const ty = fxY + fxH + minL * 0.055;
    const th = assY - minL * 0.08 - ty;
    desenhaLinhas(c, linhas, destaque, tx, ty, cw - tx * 2, th, {
      fonteDestaque: '900 {S}px Poppins',
      fonteNormal: '800 {S}px Poppins',
      corDestaque: '#221d17',
      corNormal: '#3d3428',
      pesoDestaque: 1.22,
      gapRel: 0.30,
      semente: seed,
      sublinhadoDestaque: corOuroTinta,
    });

    // Sombra interna da moldura sobre as 4 bordas do pergaminho.
    sombraInternaBordas(c, cw, ch, minL * 0.052, 0.30, 0.18);
  });

  const geoPergaminho = new THREE.PlaneGeometry(wPapel, hPapel);
  geoPergaminho.translate(0, 0, zPapel);
  const matPergaminho = mat('#ffffff', {r: 0.88, mapa: tex});

  // Malha 3: selo dourado 3D (assentado em zPapel até +0.0074) + filete interno (zPapel até +0.0045).
  const selo = geometriaSeloDentado(rSelo, zPapel, 0.0074);
  selo.translate(seloX, seloY, 0);
  const filete = geometriaMoldura(wVao + 0.008, hVao + 0.008, 0.005, 0.0075, 0.001, zPapel);
  const geoOuro = junta([selo, filete]);
  const matOuro = mat('#c4a259', {r: 0.48, m: 0.46});

  // Malha 4: fitas em V assentadas rente ao pergaminho (z = -0.003 até +0.0012, 4.2 mm de frente).
  const compFita = rSelo * 1.65;
  const largFita = rSelo * 0.48;
  const fitaEsq = transforma(geometriaFitaSelo(compFita, largFita, zPapel, 0.0042), [seloX - rSelo * 0.30, seloY - rSelo * 0.12, 0], [0, 0, -0.28]);
  const fitaDir = transforma(geometriaFitaSelo(compFita, largFita, zPapel, 0.0042), [seloX + rSelo * 0.30, seloY - rSelo * 0.12, 0], [0, 0, 0.28]);
  const geoFitasSelo = junta([fitaEsq, fitaDir]);
  const matFitaSelo = mat(corFaixa, {r: 0.64, m: 0.04});

  const g = grupo(
    malha(geoMoldura, matMoldura),
    malha(geoPergaminho, matPergaminho),
    malha(geoOuro, matOuro),
    malha(geoFitasSelo, matFitaSelo),
  );
  g.name = 'Placa · diploma';
  return g;
}

// -----------------------------------------------------------------------------
// 8. ADESIVO — vinil de vitrine sem fundo, contorno fino e cantoneiras plotadas
// -----------------------------------------------------------------------------

function criaAdesivo(
  linhas: string[],
  w: number,
  h: number,
  q: Marca | undefined,
  destaque: number | undefined,
  seed: number,
): THREE.Group {
  const [cw, ch] = dimCanvas(w, h, 1408);
  const corDest = q ? misturaCor(COR[q], BRANCO, 0.48) : BRANCO;
  const corContorno = q ? misturaCor(COR[q], '#12151a', 0.72) : '#181c22';

  const tex = pinta(cw, ch, c => {
    c.clearRect(0, 0, cw, ch);

    const mx = cw * 0.055;
    const my = ch * 0.11;
    desenhaLinhas(c, linhas, destaque, mx, my, cw - mx * 2, ch - my * 2, {
      fonteDestaque: '900 {S}px Poppins',
      fonteNormal: '800 {S}px Poppins',
      corDestaque: corDest,
      corNormal: BRANCO,
      contornoCor: corContorno,
      contornoRazao: 0.065,
      pesoDestaque: 1.22,
      gapRel: 0.26,
      semente: seed,
    });

    // Cantoneiras e filetes sutis recortados em vinil (mesmo contorno fino, sem caixa nem fundo).
    const minL = Math.min(cw, ch);
    const padX = cw * 0.022;
    const padY = ch * 0.042;
    const braco = clamp(minL * 0.11, 28, 64);
    const espVinil = clamp(minL * 0.015, 5, 10);
    const espContorno = espVinil * 0.48;

    const tracaCantoneiras = (): void => {
      c.beginPath();
      // Superior esquerda
      c.moveTo(padX, padY + braco);
      c.lineTo(padX, padY);
      c.lineTo(padX + braco, padY);
      // Superior direita
      c.moveTo(cw - padX - braco, padY);
      c.lineTo(cw - padX, padY);
      c.lineTo(cw - padX, padY + braco);
      // Inferior esquerda
      c.moveTo(padX, ch - padY - braco);
      c.lineTo(padX, ch - padY);
      c.lineTo(padX + braco, ch - padY);
      // Inferior direita
      c.moveTo(cw - padX - braco, ch - padY);
      c.lineTo(cw - padX, ch - padY);
      c.lineTo(cw - padX, ch - padY - braco);
      // Filete central discreto no topo e na base
      const fW = cw * 0.14;
      c.moveTo(cw * 0.5 - fW, padY);
      c.lineTo(cw * 0.5 + fW, padY);
      c.moveTo(cw * 0.5 - fW, ch - padY);
      c.lineTo(cw * 0.5 + fW, ch - padY);
      c.stroke();
    };

    c.save();
    c.lineCap = 'round';
    c.lineJoin = 'round';
    c.strokeStyle = corContorno;
    c.lineWidth = espVinil + espContorno * 2;
    tracaCantoneiras();
    c.strokeStyle = corDest;
    c.lineWidth = espVinil;
    tracaCantoneiras();
    c.restore();
  });

  // Plano único em z = -0.008 (4 mm à frente da vitrine/parede em -0.012, sem caixa atrás).
  const geo = new THREE.PlaneGeometry(w, h);
  geo.translate(0, 0, Z_PAREDE + 0.004);
  const material = new THREE.MeshStandardMaterial({
    map: tex,
    color: '#ffffff',
    roughness: 0.46,
    metalness: 0.02,
    transparent: true,
    alphaTest: 0.04,
    depthWrite: false,
    side: THREE.FrontSide,
  });

  const m = malha(geo, material);
  m.castShadow = false;
  m.receiveShadow = false;

  const g = grupo(m);
  g.name = 'Placa · adesivo';
  return g;
}

// -----------------------------------------------------------------------------
// API pública
// -----------------------------------------------------------------------------

export function placa(
  estilo: Estilo,
  linhas: string[],
  op?: OpcoesPlaca,
): THREE.Group {
  const pad = DIM_PADRAO[estilo];
  const w = Math.max(0.08, op?.largura ?? pad.l);
  const h = Math.max(0.08, op?.altura ?? pad.a);
  const q = op?.q;
  const destaque = op?.destaque;
  const seed = semente(estilo, linhas, q);

  switch (estilo) {
    case 'quadro':
      return criaQuadro(linhas, w, h, q, destaque, seed);
    case 'papelao':
      return criaPapelao(linhas, w, h, q, destaque, seed);
    case 'faixa':
      return criaFaixa(linhas, w, h, q, destaque, seed);
    case 'papel':
      return criaPapel(linhas, w, h, q, destaque, seed);
    case 'acrilico':
      return criaAcrilico(linhas, w, h, q, destaque, seed);
    case 'etiqueta':
      return criaEtiqueta(linhas, w, h, q, destaque, seed);
    case 'diploma':
      return criaDiploma(linhas, w, h, q, destaque, seed);
    case 'adesivo':
      return criaAdesivo(linhas, w, h, q, destaque, seed);
  }
}
