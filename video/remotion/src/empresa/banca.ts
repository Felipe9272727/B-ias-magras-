import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {COR, grupo, lerp, malha, NOME, pinta, rnd, suave, type Marca, type Vec} from './base';

const TAU = Math.PI * 2;
const PI = Math.PI;

type OpLote = {sombra?: boolean; recebe?: boolean};

// Padroniza geometria para mergeGeometries: sem índice, com position/normal/uv e cor opcional.
function prepara(
  geo: THREE.BufferGeometry,
  corVertice: string | THREE.Color | null,
  escalaLuz = 1,
): THREE.BufferGeometry {
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  if (!g.getAttribute('normal')) g.computeVertexNormals();
  const n = g.getAttribute('position').count;
  if (!g.getAttribute('uv')) {
    g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(n * 2), 2));
  }
  for (const k of Object.keys(g.attributes)) {
    if (k !== 'position' && k !== 'normal' && k !== 'uv' && k !== 'color') {
      g.deleteAttribute(k);
    }
  }
  if (corVertice !== null) {
    const c = (corVertice instanceof THREE.Color ? corVertice.clone() : new THREE.Color(corVertice))
      .multiplyScalar(escalaLuz);
    const existente = g.getAttribute('color');
    if (existente) {
      const arr = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        arr[i * 3] = existente.getX(i) * c.r;
        arr[i * 3 + 1] = existente.getY(i) * c.g;
        arr[i * 3 + 2] = existente.getZ(i) * c.b;
      }
      g.setAttribute('color', new THREE.Float32BufferAttribute(arr, 3));
    } else {
      const arr = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        arr[i * 3] = c.r;
        arr[i * 3 + 1] = c.g;
        arr[i * 3 + 2] = c.b;
      }
      g.setAttribute('color', new THREE.Float32BufferAttribute(arr, 3));
    }
  } else if (g.getAttribute('color')) {
    g.deleteAttribute('color');
  }
  return g;
}

class Lote {
  private baldes = new Map<THREE.Material, {lista: THREE.BufferGeometry[]; op: OpLote}>();

  add(
    material: THREE.Material,
    geo: THREE.BufferGeometry,
    pos?: Vec,
    rot?: Vec,
    corVertice?: string | THREE.Color,
    luz = 1,
    op: OpLote = {},
  ): void {
    const usaCor = Boolean((material as THREE.MeshStandardMaterial).vertexColors);
    const g = prepara(geo, usaCor ? (corVertice ?? '#ffffff') : null, luz);
    if (rot) {
      g.applyMatrix4(
        new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rot[0], rot[1], rot[2])),
      );
    }
    if (pos) g.translate(pos[0], pos[1], pos[2]);
    this.insere(material, g, op);
  }

  addMatriz(
    material: THREE.Material,
    geo: THREE.BufferGeometry,
    matriz: THREE.Matrix4,
    corVertice?: string | THREE.Color,
    luz = 1,
    op: OpLote = {},
  ): void {
    const usaCor = Boolean((material as THREE.MeshStandardMaterial).vertexColors);
    const g = prepara(geo, usaCor ? (corVertice ?? '#ffffff') : null, luz);
    g.applyMatrix4(matriz);
    this.insere(material, g, op);
  }

  private insere(material: THREE.Material, g: THREE.BufferGeometry, op: OpLote): void {
    let b = this.baldes.get(material);
    if (!b) {
      b = {lista: [], op};
      this.baldes.set(material, b);
    }
    b.lista.push(g);
  }

  pronto(): THREE.Group {
    const g = grupo();
    this.baldes.forEach(({lista, op}, material) => {
      const geo = lista.length === 1 ? lista[0] : mergeGeometries(lista, false);
      if (!geo) throw new Error('Falha ao unir geometrias da banca.');
      if (lista.length > 1) {
        for (const parte of lista) parte.dispose();
      }
      const m = malha(geo, material);
      if (op.sombra === false) m.castShadow = false;
      if (op.recebe === false) m.receiveShadow = false;
      g.add(m);
    });
    return g;
  }
}

function torno(pontos: Array<[number, number]>, lados: number): THREE.LatheGeometry {
  return new THREE.LatheGeometry(
    pontos.map(([r, y]) => new THREE.Vector2(Math.max(0.0001, r), y)),
    lados,
  );
}

function tubo(
  pontos: Vec[],
  raio: number,
  segs: number,
  radial: number,
  fechado = false,
): THREE.TubeGeometry {
  const curva = new THREE.CatmullRomCurve3(
    pontos.map(([x, y, z]) => new THREE.Vector3(x, y, z)),
    fechado,
  );
  return new THREE.TubeGeometry(curva, segs, raio, radial, fechado);
}

function barra(a: Vec, b: Vec, raio: number, lados = 8): THREE.BufferGeometry {
  const va = new THREE.Vector3(...a);
  const vb = new THREE.Vector3(...b);
  const dir = vb.clone().sub(va);
  const comp = dir.length();
  const g = new THREE.CylinderGeometry(raio, raio, comp, lados, 1, false);
  const q = new THREE.Quaternion().setFromUnitVectors(
    new THREE.Vector3(0, 1, 0),
    dir.normalize(),
  );
  g.applyQuaternion(q);
  const meio = va.add(vb).multiplyScalar(0.5);
  g.translate(meio.x, meio.y, meio.z);
  return g;
}

// -----------------------------------------------------------------------------
// Texturas pintadas em canvas
// -----------------------------------------------------------------------------

let texMetalCache: THREE.CanvasTexture | undefined;
let texGraoCache: THREE.CanvasTexture | undefined;
let texSombraCache: THREE.CanvasTexture | undefined;

function texturaMetalEscovado(): THREE.CanvasTexture {
  if (texMetalCache) return texMetalCache;
  texMetalCache = pinta(512, 512, (c) => {
    c.fillStyle = '#c5c9ce';
    c.fillRect(0, 0, 512, 512);

    // Riscos finos de aço escovado
    for (let i = 0; i < 420; i++) {
      const y = rnd(i * 7.3) * 512;
      const a = 0.03 + rnd(i * 11.1) * 0.07;
      c.fillStyle = i % 2 ? `rgba(255,252,244,${a})` : `rgba(48,52,60,${a})`;
      c.fillRect(0, y, 512, 1 + rnd(i * 3.7) * 1.6);
    }

    // Manchas sutis de desgaste e uso na rua
    for (let i = 0; i < 46; i++) {
      const x = rnd(500 + i * 13) * 512;
      const y = rnd(600 + i * 17) * 512;
      const r = 18 + rnd(700 + i * 19) * 56;
      const grad = c.createRadialGradient(x, y, 2, x, y, r);
      grad.addColorStop(0, i % 3 === 0 ? 'rgba(82,66,52,0.13)' : 'rgba(54,58,66,0.11)');
      grad.addColorStop(1, 'rgba(54,58,66,0)');
      c.fillStyle = grad;
      c.fillRect(x - r, y - r, r * 2, r * 2);
    }

    // Arranhões diagonais de espátula e transporte
    c.lineWidth = 1;
    for (let i = 0; i < 55; i++) {
      const x = rnd(900 + i * 5) * 512;
      const y = rnd(950 + i * 7) * 512;
      const ang = (rnd(990 + i * 11) - 0.5) * 0.9;
      const len = 14 + rnd(1020 + i * 13) * 44;
      c.strokeStyle = i % 3 === 0 ? 'rgba(230,226,216,0.18)' : 'rgba(42,46,54,0.18)';
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + Math.cos(ang) * len, y + Math.sin(ang) * len);
      c.stroke();
    }
  }, true);
  return texMetalCache;
}

function texturaGraoLeve(): THREE.CanvasTexture {
  if (texGraoCache) return texGraoCache;
  texGraoCache = pinta(256, 256, (c) => {
    c.fillStyle = '#d4d0c5';
    c.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 900; i++) {
      const x = rnd(1400 + i * 3) * 256;
      const y = rnd(1401 + i * 5) * 256;
      const r = 1.2 + rnd(1402 + i * 7) * 3.2;
      c.fillStyle = i % 2 ? 'rgba(255,252,244,0.11)' : 'rgba(84,78,68,0.09)';
      c.beginPath();
      c.arc(x, y, r, 0, TAU);
      c.fill();
    }
  }, true);
  return texGraoCache;
}

function texturaChapa(seed: number): THREE.CanvasTexture {
  return pinta(512, 512, (c) => {
    // Base de aço-carbono temperado
    const base = c.createLinearGradient(0, 0, 512, 512);
    base.addColorStop(0, '#36363c');
    base.addColorStop(0.5, '#2b2a2f');
    base.addColorStop(1, '#333238');
    c.fillStyle = base;
    c.fillRect(0, 0, 512, 512);

    // Queimado escuro no centro onde a carne frita
    const q1 = c.createRadialGradient(230, 256, 20, 240, 256, 210);
    q1.addColorStop(0, 'rgba(13,10,9,0.92)');
    q1.addColorStop(0.45, 'rgba(24,17,13,0.78)');
    q1.addColorStop(0.75, 'rgba(56,36,20,0.42)');
    q1.addColorStop(1, 'rgba(40,36,34,0)');
    c.fillStyle = q1;
    c.fillRect(0, 0, 512, 512);

    // Marcas circulares de fritura das carnes
    const pontos: Array<[number, number]> = [
      [115, 155], [240, 155], [360, 155], [165, 365], [295, 365],
    ];
    for (let i = 0; i < pontos.length; i++) {
      const [px, py] = pontos[i];
      const g = c.createRadialGradient(px, py, 8, px, py, 64);
      g.addColorStop(0, 'rgba(10,7,6,0.72)');
      g.addColorStop(0.6, 'rgba(38,23,12,0.48)');
      g.addColorStop(1, 'rgba(45,28,14,0)');
      c.fillStyle = g;
      c.beginPath();
      c.arc(px, py, 64, 0, TAU);
      c.fill();
    }

    // Manchas de óleo dourado polimerizado
    for (let i = 0; i < 65; i++) {
      const s = seed * 300 + i * 19;
      const x = 30 + rnd(s) * 440;
      const y = 30 + rnd(s + 1) * 452;
      const r = 8 + rnd(s + 2) * 34;
      const og = c.createRadialGradient(x, y, 1, x, y, r);
      og.addColorStop(0, 'rgba(92,56,22,0.22)');
      og.addColorStop(1, 'rgba(92,56,22,0)');
      c.fillStyle = og;
      c.fillRect(x - r, y - r, r * 2, r * 2);
    }

    // Riscos metálicos de espátula raspando a chapa
    for (let i = 0; i < 120; i++) {
      const s = seed * 500 + i * 13;
      const x = 40 + rnd(s) * 410;
      const y = 40 + rnd(s + 1) * 432;
      const len = 18 + rnd(s + 2) * 58;
      const ang = -0.35 + rnd(s + 3) * 0.7;
      c.strokeStyle = i % 3 === 0 ? 'rgba(165,156,142,0.24)' : 'rgba(120,115,112,0.16)';
      c.lineWidth = 0.8 + rnd(s + 4) * 1.1;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + Math.cos(ang) * len, y + Math.sin(ang) * len);
      c.stroke();
    }

    // Faixa direita escura para a calha de gordura
    const calha = c.createLinearGradient(454, 0, 512, 0);
    calha.addColorStop(0, 'rgba(16,11,8,0.85)');
    calha.addColorStop(0.5, 'rgba(46,28,12,0.92)');
    calha.addColorStop(1, 'rgba(14,10,8,0.9)');
    c.fillStyle = calha;
    c.fillRect(454, 0, 58, 512);
  });
}

function texturaBotijao(q: Marca, seed: number): THREE.CanvasTexture {
  return pinta(512, 512, (c) => {
    const baseCor = new THREE.Color(COR[q]).lerp(new THREE.Color('#2c2824'), 0.22);
    c.fillStyle = '#' + baseCor.getHexString();
    c.fillRect(0, 0, 512, 512);

    // Sombreamento vertical suave (base mais gasta e suja)
    const grad = c.createLinearGradient(0, 0, 0, 512);
    grad.addColorStop(0, 'rgba(20,16,14,0.34)');
    grad.addColorStop(0.2, 'rgba(255,248,236,0.06)');
    grad.addColorStop(0.75, 'rgba(24,20,18,0.08)');
    grad.addColorStop(1, 'rgba(22,17,14,0.52)');
    c.fillStyle = grad;
    c.fillRect(0, 0, 512, 512);

    // Cordão de solda central
    c.fillStyle = 'rgba(20,16,14,0.32)';
    c.fillRect(0, 266, 512, 6);
    c.fillStyle = 'rgba(240,234,220,0.14)';
    c.fillRect(0, 262, 512, 3);

    // Desgaste e lascas de tinta na base e no bojo
    for (let i = 0; i < 85; i++) {
      const s = seed * 710 + i * 11;
      const x = rnd(s) * 512;
      const y = i < 45 ? 360 + rnd(s + 1) * 145 : 70 + rnd(s + 1) * 320;
      const w = 3 + rnd(s + 2) * 14;
      const h = 2 + rnd(s + 3) * 7;
      c.fillStyle = i % 3 === 0 ? 'rgba(92,62,42,0.45)' : 'rgba(130,132,138,0.38)';
      c.fillRect(x, y, w, h);
    }

    // Estêncil técnico genérico (sem marca real)
    c.save();
    c.fillStyle = 'rgba(214,208,195,0.72)';
    c.font = '700 28px "JetBrains Mono"';
    c.textAlign = 'center';
    c.fillText('GLP · 05 KG', 256, 210);
    c.font = '700 18px "JetBrains Mono"';
    c.fillStyle = 'rgba(214,208,195,0.52)';
    c.fillText('TARA 6.2', 256, 238);
    c.restore();
  });
}

function texturaPlaca(q: Marca, seed: number): THREE.CanvasTexture {
  // 1024 x 512 (>= 900 px de largura para leitura limpa).
  // Faixa superior (0..404): frente; faixa inferior (404..512): verso e borda ondulada.
  return pinta(1024, 512, (c) => {
    const H = 404;

    // Base kraft de papelão usado
    const fundo = c.createLinearGradient(0, 0, 1024, H);
    fundo.addColorStop(0, '#ba905a');
    fundo.addColorStop(0.45, '#b0844e');
    fundo.addColorStop(1, '#a07542');
    c.fillStyle = fundo;
    c.fillRect(0, 0, 1024, 512);

    // Linhas sutis das ondas internas do papelão
    for (let y = 0; y < H; y += 7) {
      c.fillStyle = y % 14 === 0 ? 'rgba(72,46,20,0.08)' : 'rgba(232,204,158,0.06)';
      c.fillRect(0, y, 1024, 3);
    }

    // Fibras de papel kraft
    for (let i = 0; i < 1600; i++) {
      const s = seed * 900 + i * 7;
      const x = rnd(s) * 1024;
      const y = rnd(s + 1) * H;
      const l = 2 + rnd(s + 2) * 8;
      const a = rnd(s + 3) * TAU;
      c.strokeStyle = i % 3 === 0 ? 'rgba(236,216,178,0.16)' : 'rgba(68,44,18,0.15)';
      c.lineWidth = 1;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
      c.stroke();
    }

    // Mancha de gordura orgânica no canto inferior
    const gx = q === 'astra' ? 215 : 815;
    const gy = 310;
    for (let k = 0; k < 7; k++) {
      const s = seed * 120 + k * 23;
      const ox = gx + (rnd(s) - 0.5) * 95;
      const oy = gy + (rnd(s + 1) - 0.5) * 58;
      const rr = 34 + rnd(s + 2) * 56;
      const g = c.createRadialGradient(ox, oy, 4, ox, oy, rr);
      g.addColorStop(0, 'rgba(64,39,14,0.44)');
      g.addColorStop(0.55, 'rgba(72,45,17,0.28)');
      g.addColorStop(1, 'rgba(72,45,17,0)');
      c.fillStyle = g;
      c.beginPath();
      c.arc(ox, oy, rr, 0, TAU);
      c.fill();
    }

    // Dobra diagonal no papelão (acompanha o vinco 3D)
    c.save();
    const dx1 = q === 'neon' ? 680 : 310;
    const dx2 = q === 'neon' ? 760 : 250;
    c.strokeStyle = 'rgba(54,32,12,0.34)';
    c.lineWidth = 7;
    c.beginPath();
    c.moveTo(dx1, 0);
    c.lineTo(dx2, H);
    c.stroke();
    c.strokeStyle = 'rgba(236,209,164,0.26)';
    c.lineWidth = 4;
    c.beginPath();
    c.moveTo(dx1 + 6, 0);
    c.lineTo(dx2 + 6, H);
    c.stroke();
    c.restore();

    // Borda escurecida e desgastada
    const borda = c.createRadialGradient(512, H * 0.5, 220, 512, H * 0.5, 580);
    borda.addColorStop(0, 'rgba(0,0,0,0)');
    borda.addColorStop(1, 'rgba(52,30,12,0.34)');
    c.fillStyle = borda;
    c.fillRect(0, 0, 1024, H);

    // Traço colorido de pincel por baixo do nome
    const tintaCor = new THREE.Color(COR[q]).lerp(new THREE.Color('#22140a'), 0.25);
    c.save();
    c.strokeStyle = '#' + tintaCor.getHexString();
    c.lineCap = 'round';
    c.lineWidth = 22;
    c.globalAlpha = 0.82;
    c.beginPath();
    c.moveTo(105, 326);
    c.quadraticCurveTo(512, 314 + (seed - 2) * 5, 915, 328);
    c.stroke();
    c.restore();

    // Texto principal pintado à mão com pincel grosso (Poppins 900 deformado de leve)
    const texto = `${NOME[q]} BURGER`;
    c.save();
    c.font = '900 108px Poppins';
    c.textBaseline = 'middle';
    c.textAlign = 'center';

    const larguras: number[] = [];
    let totalW = 0;
    for (let i = 0; i < texto.length; i++) {
      const ch = texto[i];
      const w = ch === ' ' ? 34 : c.measureText(ch).width * 0.96;
      larguras.push(w);
      totalW += w;
    }

    const escalaX = Math.min(1, 880 / Math.max(1, totalW));
    let cursorX = 512 - (totalW * escalaX) * 0.5;
    const baseY = 198;

    for (let i = 0; i < texto.length; i++) {
      const ch = texto[i];
      const w = larguras[i] * escalaX;
      if (ch !== ' ') {
        const s = seed * 200 + i * 31;
        const jx = (rnd(s) - 0.5) * 4.5;
        const jy = (rnd(s + 1) - 0.5) * 11;
        const ang = (rnd(s + 2) - 0.5) * 0.075;
        const sx = escalaX * (0.96 + rnd(s + 3) * 0.08);
        const sy = 1.06 + (rnd(s + 4) - 0.5) * 0.09;

        c.save();
        c.translate(cursorX + w * 0.5 + jx, baseY + jy);
        c.rotate(ang);
        c.scale(sx, sy);

        // Passada base do pincel (mais carregada)
        c.fillStyle = '#1b1109';
        c.lineJoin = 'round';
        c.lineWidth = 7;
        c.strokeStyle = 'rgba(27,17,9,0.75)';
        c.strokeText(ch, 0, 0);
        c.fillText(ch, 0, 0);

        // Falha leve de cerdas secas do pincel
        c.fillStyle = 'rgba(176,132,78,0.22)';
        c.fillRect(-w * 0.45, -18 + rnd(s + 5) * 32, w * 0.9, 3.2);
        c.restore();
      }
      cursorX += w;
    }
    c.restore();

    // Fita adesiva nos dois cantos superiores e reforço lateral
    const fitas: Array<[number, number, number, number, number]> = [
      [88, 44, 150, 44, -0.58],
      [936, 48, 154, 44, 0.54],
      [512, 22, 136, 36, (seed - 2) * 0.08],
    ];
    for (let i = 0; i < fitas.length; i++) {
      const [fx, fy, fw, fh, ang] = fitas[i];
      c.save();
      c.translate(fx, fy);
      c.rotate(ang);
      c.fillStyle = 'rgba(210,196,158,0.76)';
      c.fillRect(-fw * 0.5, -fh * 0.5, fw, fh);
      c.strokeStyle = 'rgba(130,108,74,0.38)';
      c.lineWidth = 2;
      c.strokeRect(-fw * 0.5, -fh * 0.5, fw, fh);
      // Brilho fosco da fita
      c.fillStyle = 'rgba(240,232,210,0.25)';
      c.fillRect(-fw * 0.45, -fh * 0.35, fw * 0.9, fh * 0.28);
      c.restore();
    }

    // Furos dos barbantes nos cantos superiores
    for (const hx of [82, 942]) {
      c.fillStyle = '#2e1c0e';
      c.beginPath();
      c.arc(hx, 38, 10, 0, TAU);
      c.fill();
    }

    // Faixa inferior: textura da borda ondulada (miolo do papelão)
    c.fillStyle = '#8b6336';
    c.fillRect(0, H, 1024, 512 - H);
    for (let x = 0; x < 1024; x += 10) {
      c.fillStyle = x % 20 === 0 ? 'rgba(42,24,10,0.45)' : 'rgba(208,172,118,0.22)';
      c.fillRect(x, H + 4, 5, 42);
    }
    // Verso simples do papelão (y = 454..512)
    c.fillStyle = '#9b7242';
    c.fillRect(0, 454, 1024, 58);
  });
}

function texturaLona(q: Marca, seed: number): THREE.CanvasTexture {
  return pinta(1024, 512, (c) => {
    const corMarca = new THREE.Color(COR[q]).lerp(new THREE.Color('#28221e'), 0.14);
    const hexMarca = '#' + corMarca.getHexString();
    const hexOff = '#d4cfc1';

    // 8 gomos alternados (u de 0 a 1)
    const gomoW = 1024 / 8;
    for (let i = 0; i < 8; i++) {
      const x = i * gomoW;
      c.fillStyle = i % 2 === 0 ? hexMarca : hexOff;
      c.fillRect(x, 0, gomoW + 1, 512);

      // Vinco suave no meio do gomo
      const vinco = c.createLinearGradient(x, 0, x + gomoW, 0);
      vinco.addColorStop(0, 'rgba(30,24,20,0.18)');
      vinco.addColorStop(0.18, 'rgba(255,250,240,0.06)');
      vinco.addColorStop(0.5, 'rgba(30,24,20,0.09)');
      vinco.addColorStop(0.82, 'rgba(255,250,240,0.06)');
      vinco.addColorStop(1, 'rgba(30,24,20,0.18)');
      c.fillStyle = vinco;
      c.fillRect(x, 0, gomoW, 512);

      // Costura dupla na emenda dos gomos
      c.strokeStyle = 'rgba(42,36,30,0.36)';
      c.lineWidth = 2;
      c.setLineDash([7, 5]);
      c.beginPath();
      c.moveTo(x + 4, 0);
      c.lineTo(x + 4, 512);
      c.moveTo(x + gomoW - 4, 0);
      c.lineTo(x + gomoW - 4, 512);
      c.stroke();
      c.setLineDash([]);
    }

    // Trama de lona (fios cruzados)
    for (let y = 0; y < 512; y += 4) {
      c.fillStyle = y % 8 === 0 ? 'rgba(38,32,26,0.06)' : 'rgba(255,250,240,0.04)';
      c.fillRect(0, y, 1024, 1.5);
    }
    for (let x = 0; x < 1024; x += 6) {
      c.fillStyle = 'rgba(38,32,26,0.04)';
      c.fillRect(x, 0, 1.5, 512);
    }

    // Desgaste leve de fuligem/chuva perto da borda inferior e do babado (v = 0..0.28)
    const sujeira = c.createLinearGradient(0, 340, 0, 512);
    sujeira.addColorStop(0, 'rgba(36,28,22,0)');
    sujeira.addColorStop(0.65, 'rgba(36,28,22,0.14)');
    sujeira.addColorStop(1, 'rgba(28,22,18,0.28)');
    c.fillStyle = sujeira;
    c.fillRect(0, 340, 1024, 172);

    // Bainha e costura horizontal do babado
    c.fillStyle = 'rgba(42,34,28,0.28)';
    c.fillRect(0, 392, 1024, 5);
    c.fillStyle = '#c8c0ad';
    c.fillRect(0, 496, 1024, 16);
    c.strokeStyle = 'rgba(42,36,30,0.42)';
    c.lineWidth = 2;
    c.setLineDash([8, 5]);
    c.beginPath();
    c.moveTo(0, 492);
    c.lineTo(1024, 492);
    c.stroke();
    c.setLineDash([]);

    // Manchas esparsas determinísticas
    for (let i = 0; i < 28; i++) {
      const s = seed * 410 + i * 17;
      const x = rnd(s) * 1024;
      const y = 120 + rnd(s + 1) * 370;
      const r = 14 + rnd(s + 2) * 34;
      const m = c.createRadialGradient(x, y, 2, x, y, r);
      m.addColorStop(0, 'rgba(54,44,34,0.12)');
      m.addColorStop(1, 'rgba(54,44,34,0)');
      c.fillStyle = m;
      c.fillRect(x - r, y - r, r * 2, r * 2);
    }
  });
}

function texturaLata(q: Marca, seed: number): THREE.CanvasTexture {
  return pinta(512, 256, (c) => {
    // Corpo metálico gasto
    const fundo = c.createLinearGradient(0, 0, 0, 256);
    fundo.addColorStop(0, '#a6a8ad');
    fundo.addColorStop(0.18, '#8a8e94');
    fundo.addColorStop(0.84, '#7d8086');
    fundo.addColorStop(1, '#5d5f65');
    c.fillStyle = fundo;
    c.fillRect(0, 0, 512, 256);

    // Rótulo de papel antigo colado na volta
    const corAcento = new THREE.Color(COR[q]).lerp(new THREE.Color('#3b2c1e'), 0.45);
    c.fillStyle = '#c8bfa9';
    c.fillRect(0, 54, 512, 134);
    c.fillStyle = '#' + corAcento.getHexString();
    c.fillRect(0, 54, 512, 24);
    c.fillRect(0, 168, 512, 20);

    // Inscrição manual "TROCO"
    c.fillStyle = '#241b12';
    c.font = '900 44px Poppins';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('TROCO', 256, 124);
    c.fillText('R$', 88, 124);
    c.fillText('R$', 424, 124);

    // Riscos e pontinhos de ferrugem
    for (let i = 0; i < 60; i++) {
      const s = seed * 615 + i * 9;
      const x = rnd(s) * 512;
      const y = rnd(s + 1) * 256;
      c.fillStyle = i % 2 ? 'rgba(96,52,24,0.34)' : 'rgba(40,38,36,0.22)';
      c.fillRect(x, y, 2 + rnd(s + 2) * 10, 2 + rnd(s + 3) * 5);
    }

    // Tampa metálica limpa (a fenda de moedas é modelada em 3D)
    c.fillStyle = '#8b8e94';
    c.fillRect(0, 0, 512, 34);
  });
}

function texturaPano(q: Marca, seed: number): THREE.CanvasTexture {
  return pinta(512, 512, (c) => {
    c.fillStyle = '#cfc8b8';
    c.fillRect(0, 0, 512, 512);

    const corListra = q === 'astra' ? '#2c6860' : q === 'neon' ? '#8c3254' : '#9c4b24';

    // Xadrez clássico de pano de prato
    for (let x = 28; x < 512; x += 64) {
      c.fillStyle = 'rgba(130,52,40,0.28)';
      c.fillRect(x, 0, 14, 512);
      c.fillStyle = corListra;
      c.globalAlpha = 0.42;
      c.fillRect(x + 20, 0, 5, 512);
      c.globalAlpha = 1;
    }
    for (let y = 28; y < 512; y += 64) {
      c.fillStyle = 'rgba(130,52,40,0.24)';
      c.fillRect(0, y, 512, 12);
      c.fillStyle = corListra;
      c.globalAlpha = 0.36;
      c.fillRect(0, y + 18, 512, 5);
      c.globalAlpha = 1;
    }

    // Trama de algodão
    for (let i = 0; i < 512; i += 4) {
      c.fillStyle = 'rgba(60,50,38,0.05)';
      c.fillRect(0, i, 512, 1);
      c.fillRect(i, 0, 1, 512);
    }

    // Manchas sutis de gordura e mão limpa no pano
    for (let i = 0; i < 14; i++) {
      const s = seed * 830 + i * 13;
      const x = 60 + rnd(s) * 392;
      const y = 80 + rnd(s + 1) * 380;
      const r = 22 + rnd(s + 2) * 44;
      const g = c.createRadialGradient(x, y, 4, x, y, r);
      g.addColorStop(0, 'rgba(92,66,38,0.24)');
      g.addColorStop(1, 'rgba(92,66,38,0)');
      c.fillStyle = g;
      c.fillRect(x - r, y - r, r * 2, r * 2);
    }

    // Bainha costurada nas bordas
    c.strokeStyle = 'rgba(72,62,50,0.45)';
    c.lineWidth = 3;
    c.setLineDash([7, 5]);
    c.strokeRect(14, 14, 484, 484);
    c.setLineDash([]);
  });
}

function texturaSombraContato(): THREE.CanvasTexture {
  if (texSombraCache) return texSombraCache;
  // Plano de 2.4 m x 2.0 m centrado em (-0.08, 0.004, -0.32)
  texSombraCache = pinta(512, 512, (c) => {
    c.clearRect(0, 0, 512, 512);

    const mx = (wx: number) => ((wx - (-0.08)) / 2.4 + 0.5) * 512;
    const mz = (wz: number) => ((wz - (-0.32)) / 2.0 + 0.5) * 512;

    const mancha = (wx: number, wz: number, rx: number, rz: number, alpha: number) => {
      c.save();
      c.translate(mx(wx), mz(wz));
      c.scale((rx / 2.4) * 512, (rz / 2.0) * 512);
      const g = c.createRadialGradient(0, 0, 0.12, 0, 0, 1);
      g.addColorStop(0, `rgba(4,5,10,${alpha})`);
      g.addColorStop(0.58, `rgba(4,5,10,${alpha * 0.55})`);
      g.addColorStop(1, 'rgba(4,5,10,0)');
      c.fillStyle = g;
      c.beginPath();
      c.arc(0, 0, 1, 0, TAU);
      c.fill();
      c.restore();
    };

    // Sombra ambiente difusa embaixo da mesa e da aba lateral
    mancha(0, 0, 0.72, 0.42, 0.44);
    mancha(-0.68, 0, 0.24, 0.30, 0.24);

    // Sombra de contato firme sob os 4 pés de borracha
    for (const x of [-0.535, 0.535]) {
      for (const z of [-0.235, 0.235]) {
        mancha(x, z, 0.085, 0.085, 0.78);
      }
    }

    // Sombra de contato sob a base pesada do guarda-sol em (0.02, -0.98)
    mancha(0.02, -0.98, 0.31, 0.31, 0.82);
  });
  return texSombraCache;
}

// -----------------------------------------------------------------------------
// Estruturas e objetos da banca
// -----------------------------------------------------------------------------

type Materiais = {
  metal: THREE.MeshStandardMaterial;
  chapa: THREE.MeshStandardMaterial;
  borracha: THREE.MeshStandardMaterial;
  botijao: THREE.MeshStandardMaterial;
  placa: THREE.MeshStandardMaterial;
  lona: THREE.MeshStandardMaterial;
  lampada: THREE.MeshStandardMaterial;
  itens: THREE.MeshStandardMaterial;
  lata: THREE.MeshStandardMaterial;
  bisnagas: THREE.MeshStandardMaterial;
  pano: THREE.MeshStandardMaterial;
  sombra: THREE.MeshBasicMaterial;
};

function criaMateriais(q: Marca, seed: number): Materiais {
  const metal = new THREE.MeshStandardMaterial({
    map: texturaMetalEscovado(),
    vertexColors: true,
    roughness: 0.52,
    metalness: 0.46,
    side: THREE.FrontSide,
  });

  const chapa = new THREE.MeshStandardMaterial({
    map: texturaChapa(seed),
    roughness: 0.54,
    metalness: 0.42,
    side: THREE.FrontSide,
  });

  const borracha = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.82,
    metalness: 0.08,
    side: THREE.FrontSide,
  });

  const botijao = new THREE.MeshStandardMaterial({
    map: texturaBotijao(q, seed),
    roughness: 0.56,
    metalness: 0.34,
    side: THREE.FrontSide,
  });

  const placa = new THREE.MeshStandardMaterial({
    map: texturaPlaca(q, seed),
    roughness: 0.93,
    metalness: 0,
    side: THREE.FrontSide,
  });

  const lona = new THREE.MeshStandardMaterial({
    map: texturaLona(q, seed),
    vertexColors: true,
    roughness: 0.86,
    metalness: 0,
    side: THREE.FrontSide,
  });

  const lampada = new THREE.MeshStandardMaterial({
    color: '#ffe8bd',
    emissive: '#ffbc5a',
    emissiveIntensity: 0.82,
    roughness: 0.46,
    metalness: 0,
    side: THREE.FrontSide,
  });

  const itens = new THREE.MeshStandardMaterial({
    map: texturaGraoLeve(),
    vertexColors: true,
    roughness: 0.85,
    metalness: 0,
    side: THREE.FrontSide,
  });

  const lata = new THREE.MeshStandardMaterial({
    map: texturaLata(q, seed),
    roughness: 0.50,
    metalness: 0.44,
    side: THREE.FrontSide,
  });

  const bisnagas = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.47,
    metalness: 0.04,
    side: THREE.FrontSide,
  });

  const pano = new THREE.MeshStandardMaterial({
    map: texturaPano(q, seed),
    roughness: 0.90,
    metalness: 0,
    side: THREE.FrontSide,
  });

  const sombra = new THREE.MeshBasicMaterial({
    map: texturaSombraContato(),
    transparent: true,
    depthWrite: false,
    side: THREE.FrontSide,
  });

  return {
    metal, chapa, borracha, botijao, placa, lona,
    lampada, itens, lata, bisnagas, pano, sombra,
  };
}

function constroiMesa(lote: Lote, m: Materiais): void {
  const corTampo = '#b4b8bf';
  const corAba = '#a8adb5';
  const corTubo = '#575c67';
  const corPrat = '#989da6';
  const corPino = '#c09c5a';

  // Tampo principal: topo exato em y = 0.885, x = -0.575..0.575, z = -0.28..0.28
  lote.add(m.metal, new RoundedBoxGeometry(1.15, 0.042, 0.56, 1, 0.006), [0, 0.864, 0], undefined, corTampo);

  // Saia estrutural dobrada sob o tampo
  lote.add(m.metal, new THREE.BoxGeometry(1.09, 0.028, 0.50), [0, 0.834, 0], undefined, '#6f7480');

  // Rebites aparentes na saia frontal
  const rebite = new THREE.CylinderGeometry(0.0045, 0.0045, 0.006, 6);
  rebite.rotateX(PI / 2);
  for (const rx of [-0.50, -0.25, 0, 0.25, 0.50]) {
    lote.add(m.metal, rebite, [rx, 0.864, 0.281], undefined, '#d2d4d8');
  }

  // Quatro pernas tubulares + pés de borracha sanfonados
  const perfilPe: Array<[number, number]> = [
    [0.0001, 0], [0.024, 0], [0.025, 0.011], [0.021, 0.024], [0.021, 0.038], [0.0001, 0.038],
  ];
  const geoPe = torno(perfilPe, 10);

  for (const x of [-0.535, 0.535]) {
    for (const z of [-0.235, 0.235]) {
      lote.add(m.metal, barra([x, 0.034, z], [x, 0.845, z], 0.0155, 10), undefined, undefined, corTubo);
      lote.add(m.borracha, geoPe, [x, 0, z], undefined, '#1f2026');
    }
  }

  // Travessas em X nas duas laterais (mesa dobrável) + pino central de articulação
  for (const x of [-0.535, 0.535]) {
    lote.add(m.metal, barra([x, 0.31, -0.225], [x, 0.825, 0.225], 0.009, 6), undefined, undefined, '#636874');
    lote.add(m.metal, barra([x, 0.31, 0.225], [x, 0.825, -0.225], 0.009, 6), undefined, undefined, '#545964');
    const pino = new THREE.CylinderGeometry(0.012, 0.012, 0.026, 8);
    pino.rotateZ(PI / 2);
    lote.add(m.metal, pino, [x, 0.568, 0], undefined, corPino);
  }

  // Travessas longitudinais de reforço (atrás e sob a prateleira)
  lote.add(m.metal, barra([-0.535, 0.285, -0.235], [0.535, 0.285, -0.235], 0.011, 6), undefined, undefined, corTubo);
  lote.add(m.metal, barra([-0.535, 0.285, 0.235], [0.535, 0.285, 0.235], 0.011, 6), undefined, undefined, corTubo);
  lote.add(m.metal, barra([-0.535, 0.16, -0.235], [0.535, 0.16, -0.235], 0.009, 6), undefined, undefined, '#4b505a');

  // Mãos francesas articuladas sob o tampo (trava de mesa dobrável)
  for (const x of [-0.535, 0.535]) {
    for (const z of [-0.235, 0.235]) {
      const sinal = x < 0 ? 1 : -1;
      lote.add(
        m.metal,
        barra([x, 0.69, z], [x + sinal * 0.14, 0.835, z], 0.0065, 6),
        undefined, undefined, '#7b808c',
      );
    }
  }

  // Prateleira de baixo: topo exato em y = 0.30
  lote.add(m.metal, new RoundedBoxGeometry(1.06, 0.022, 0.47, 1, 0.004), [0, 0.289, 0], undefined, corPrat);
  for (const rz of [-0.14, 0, 0.14]) {
    lote.add(m.metal, new THREE.BoxGeometry(0.98, 0.004, 0.014), [0, 0.277, rz], undefined, '#6f7480');
  }

  // Aba lateral dobrável só no lado -x: x = -0.82..-0.575, topo exato em y = 0.82
  lote.add(m.metal, new RoundedBoxGeometry(0.245, 0.022, 0.48, 1, 0.004), [-0.6975, 0.809, 0], undefined, corAba);
  // Dobradiças e braços dobráveis da aba lateral (fixados diretamente nas pernas em z = ±0.235)
  for (const z of [-0.17, 0.17]) {
    const zPerna = z < 0 ? -0.235 : 0.235;
    const dobr = new THREE.CylinderGeometry(0.008, 0.008, 0.036, 8);
    dobr.rotateX(PI / 2);
    lote.add(m.metal, dobr, [-0.575, 0.806, z], undefined, corPino);
    lote.add(m.metal, barra([-0.77, 0.798, z], [-0.535, 0.57, zPerna], 0.0075, 6), undefined, undefined, corTubo);
  }

  // Barra lateral +x para o pano de prato
  lote.add(m.metal, barra([0.575, 0.835, -0.17], [0.608, 0.835, -0.17], 0.0055, 6), undefined, undefined, '#868b96');
  lote.add(m.metal, barra([0.575, 0.835, 0.09], [0.608, 0.835, 0.09], 0.0055, 6), undefined, undefined, '#868b96');
  lote.add(m.metal, barra([0.608, 0.835, -0.18], [0.608, 0.835, 0.10], 0.006, 6), undefined, undefined, '#a2a7b0');

  // Gancho em J no canto frontal direito (+x) para as sacolas
  lote.add(
    m.metal,
    tubo(
      [
        [0.572, 0.835, 0.195],
        [0.608, 0.832, 0.195],
        [0.612, 0.795, 0.195],
        [0.604, 0.778, 0.195],
        [0.620, 0.788, 0.195],
      ],
      0.0042, 10, 5,
    ),
    undefined, undefined, '#b4b8bf',
  );
}

function constroiChapa(lote: Lote, m: Materiais): void {
  // Chapa em x = -0.29..0.49 (largura 0.78, centro x = 0.10), z = -0.23..0.23 (profundidade 0.46).
  // Superfície de fritura em y = 0.9175. Tudo abaixo de y = 0.93!

  // Corpo/chassi principal sob a placa (x = -0.29..0.445, topo em y = 0.912)
  lote.add(m.metal, new RoundedBoxGeometry(0.735, 0.027, 0.456, 1, 0.004), [0.0775, 0.8985, 0], undefined, '#a8adb6');
  // Base rebaixada da calha à direita (x = 0.445..0.489, topo em y = 0.904)
  lote.add(m.metal, new THREE.BoxGeometry(0.044, 0.019, 0.454), [0.467, 0.8945, 0], undefined, '#8e939e');

  // Placa de fritura (topo exato em y = 0.9175, 5.5 mm acima do chassi)
  lote.add(m.chapa, new THREE.BoxGeometry(0.73, 0.006, 0.44), [0.08, 0.9145, 0]);

  // Fundo escuro da calha de gordura (topo em y = 0.909, 5 mm acima da base rebaixada)
  lote.add(m.chapa, new THREE.BoxGeometry(0.040, 0.005, 0.436), [0.465, 0.9065, 0]);

  // Moldura baixa ao redor da chapa (topo em y = 0.927 <= 0.93, sem sobreposição nos cantos)
  const corMold = '#babfc7';
  // Borda frontal (+z: z em [0.220, 0.230]) e traseira (-z: z em [-0.230, -0.221])
  lote.add(m.metal, new THREE.BoxGeometry(0.78, 0.015, 0.010), [0.10, 0.9195, 0.225], undefined, corMold);
  lote.add(m.metal, new THREE.BoxGeometry(0.78, 0.010, 0.009), [0.10, 0.9175, -0.2255], undefined, corMold);
  // Borda esquerda (-x) encaixada exatamente entre z = -0.221 e z = 0.220
  lote.add(m.metal, new THREE.BoxGeometry(0.008, 0.010, 0.441), [-0.286, 0.9175, -0.0005], undefined, corMold);
  // Borda direita (+x) recortada em z = [0.010, 0.090] para escoamento real da calha à gaveta
  lote.add(m.metal, new THREE.BoxGeometry(0.010, 0.015, 0.231), [0.485, 0.9195, -0.1055], undefined, corMold);
  lote.add(m.metal, new THREE.BoxGeometry(0.010, 0.015, 0.130), [0.485, 0.9195, 0.155], undefined, corMold);

  // Bica de escoamento ligando a calha (x = 0.485) à gaveta coletora (x = 0.498..0.534), sem sobreposição coplanar
  lote.add(m.metal, new THREE.BoxGeometry(0.013, 0.005, 0.078), [0.4915, 0.9025, 0.05], undefined, '#868b96');
  lote.add(m.chapa, new THREE.BoxGeometry(0.013, 0.0035, 0.070), [0.4915, 0.90675, 0.05]);

  // Gaveta coletora de gordura saindo pela lateral +x com óleo escuro dentro
  lote.add(m.metal, new THREE.BoxGeometry(0.046, 0.018, 0.112), [0.516, 0.894, 0.05], undefined, '#8e939d');
  lote.add(m.metal, barra([0.540, 0.896, 0.025], [0.540, 0.896, 0.075], 0.0032, 6), undefined, undefined, '#c5c9d0');
  lote.add(m.chapa, new THREE.BoxGeometry(0.032, 0.005, 0.094), [0.514, 0.9055, 0.05]);

  // Frestas de ventilação do queimador na lateral +x e frente esquerda da chapa (embutidas 4 mm, salientes 4 mm)
  for (const vz of [-0.14, -0.09, -0.04]) {
    lote.add(m.borracha, new THREE.BoxGeometry(0.008, 0.004, 0.032), [0.489, 0.898, vz], undefined, '#1b1c22');
  }
  for (const vx of [-0.18, -0.11, -0.04]) {
    lote.add(m.borracha, new THREE.BoxGeometry(0.042, 0.004, 0.008), [vx, 0.899, 0.228], undefined, '#1b1c22');
  }

  // Painel frontal de controle + 2 botões rotativos de gás + botão acendedor
  lote.add(m.metal, new THREE.BoxGeometry(0.32, 0.022, 0.010), [0.22, 0.899, 0.233], undefined, '#505560');

  const perfilBotao: Array<[number, number]> = [
    [0.0001, 0], [0.013, 0], [0.013, 0.008], [0.010, 0.015], [0.0001, 0.015],
  ];
  const geoBotao = torno(perfilBotao, 12);
  geoBotao.rotateX(PI / 2);

  for (const bx of [0.13, 0.27]) {
    lote.add(m.borracha, geoBotao, [bx, 0.899, 0.236], undefined, '#202228');
    lote.add(m.borracha, new THREE.BoxGeometry(0.004, 0.019, 0.009), [bx, 0.899, 0.247], [0, 0, 0.35], '#2e3038');
    lote.add(m.borracha, new THREE.BoxGeometry(0.003, 0.006, 0.004), [bx + 0.002, 0.905, 0.252], [0, 0, 0.35], '#c95c2b');
  }
  const piezo = new THREE.CylinderGeometry(0.0055, 0.006, 0.010, 8);
  piezo.rotateX(PI / 2);
  lote.add(m.borracha, piezo, [0.355, 0.899, 0.240], undefined, '#a8342a');
}

function constroiBotijao(lote: Lote, m: Materiais): void {
  // Botijão pequeno em (0.30, 0.30..0.80, 0)
  const cx = 0.30;
  const cz = 0.0;

  // Corpo torneado com aro de base e cordão de solda central em relevo 3D
  const perfilCorpo: Array<[number, number]> = [
    [0.0001, 0.001], [0.115, 0.002], [0.114, 0.030], [0.106, 0.038],
    [0.132, 0.074], [0.1355, 0.188], [0.1395, 0.195], [0.1355, 0.202],
    [0.134, 0.292], [0.116, 0.352], [0.076, 0.384], [0.024, 0.398],
    [0.0001, 0.398],
  ];
  lote.add(m.botijao, torno(perfilCorpo, 32), [cx, 0.30, cz], [0, PI - 0.32, 0]);

  // Colarinho de proteção superior (dois arcos abertos para a alça)
  for (const lado of [0, 1]) {
    const a0 = lado * PI + 0.32;
    const arco: Vec[] = [];
    for (let i = 0; i <= 6; i++) {
      const a = a0 + (i / 6) * (PI - 0.64);
      const r = 0.078;
      arco.push([cx + Math.cos(a) * r, 0.768, cz + Math.sin(a) * r]);
    }
    lote.add(m.botijao, tubo(arco, 0.011, 8, 6));
    for (const a of [a0, a0 + PI - 0.64]) {
      lote.add(
        m.botijao,
        barra(
          [cx + Math.cos(a) * 0.086, 0.678, cz + Math.sin(a) * 0.086],
          [cx + Math.cos(a) * 0.078, 0.768, cz + Math.sin(a) * 0.078],
          0.0095, 6,
        ),
      );
    }
  }

  // Registro de latão + borboleta + regulador de pressão (topo em y = 0.796 <= 0.80)
  const latao = '#c49b52';
  const perfilValv: Array<[number, number]> = [
    [0.0001, 0], [0.017, 0], [0.017, 0.025], [0.012, 0.052], [0.018, 0.070], [0.0001, 0.070],
  ];
  lote.add(m.metal, torno(perfilValv, 10), [cx, 0.696, cz], undefined, latao);

  lote.add(m.metal, new THREE.BoxGeometry(0.058, 0.011, 0.013), [cx, 0.758, cz], [0, 0.4, 0], '#b88f46');

  const reg = new THREE.CylinderGeometry(0.032, 0.034, 0.024, 14);
  lote.add(m.metal, reg, [cx - 0.036, 0.766, cz - 0.026], undefined, '#a8adb5');
  lote.add(m.metal, new THREE.CylinderGeometry(0.016, 0.020, 0.012, 10), [cx - 0.036, 0.783, cz - 0.026], undefined, '#868b96');
  lote.add(m.metal, barra([cx, 0.760, cz], [cx - 0.036, 0.764, cz - 0.026], 0.0085, 6), undefined, undefined, latao);
  lote.add(m.borracha, new THREE.BoxGeometry(0.036, 0.008, 0.012), [cx - 0.046, 0.792, cz - 0.026], [0, -0.35, 0], '#a3322a');

  // Mangueira de gás contornando a borda traseira do tampo por fora (z = -0.304 < -0.28)
  const caminhoMangueira: Vec[] = [
    [cx - 0.052, 0.764, cz - 0.048],
    [cx - 0.068, 0.756, -0.155],
    [cx - 0.042, 0.784, -0.262],
    [cx - 0.002, 0.830, -0.304],
    [cx + 0.036, 0.882, -0.304],
    [cx + 0.052, 0.899, -0.274],
    [cx + 0.055, 0.899, -0.228],
  ];
  lote.add(m.borracha, tubo(caminhoMangueira, 0.0085, 16, 6), undefined, undefined, '#383029');

  lote.add(m.metal, new THREE.CylinderGeometry(0.0105, 0.0105, 0.012, 8), [cx - 0.056, 0.762, cz - 0.058], [PI / 2, 0, 0.3], '#c2c6ce');
  lote.add(m.metal, new THREE.CylinderGeometry(0.0105, 0.0105, 0.012, 8), [cx + 0.055, 0.899, -0.236], [PI / 2, 0, 0], latao);
}

// Saco de pão macio com relevo interno dos pães e boca torcida
function geometriaSacoPao(seed: number): THREE.BufferGeometry {
  const g = new THREE.SphereGeometry(1, 12, 9);
  const pos = g.getAttribute('position');
  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i);
    let y = pos.getY(i);
    let z = pos.getZ(i);

    const fundo = y < -0.55 ? lerp(y, -0.62, suave((-0.55 - y) / 0.45)) : y;
    x *= 0.115;
    y = (fundo + 0.62) * 0.095;
    z *= 0.095;

    const ponta = suave((x - 0.055) / 0.06);
    y = lerp(y, 0.068, ponta * 0.68);
    z *= 1 - ponta * 0.72;

    const ondaPaes =
      0.007 * Math.sin(x * 48 + seed) * Math.cos(z * 32)
      + 0.004 * Math.sin(z * 54 + y * 40);
    const dobra = 0.003 * Math.sin(x * 75 - z * 65 + seed * 3);

    y = Math.max(0.001, y + (ondaPaes + dobra) * (1 - ponta * 0.5) * suave(y / 0.03));
    z += dobra * 0.6;
    pos.setXYZ(i, x, y, z);
  }
  g.computeVertexNormals();
  return g;
}

function constroiPrateleira(lote: Lote, m: Materiais, q: Marca, seed: number): void {
  const yBase = 0.30;

  // 1. Caixa de isopor na esquerda (x = -0.355, z = -0.01) montada em matriz única
  const ix = -0.355;
  const iz = -0.01;
  const matIso = new THREE.Matrix4()
    .makeTranslation(ix, yBase, iz)
    .multiply(new THREE.Matrix4().makeRotationY(0.05 * (seed - 2)));

  const corpoIso = new RoundedBoxGeometry(0.28, 0.205, 0.225, 1, 0.012);
  const pIso = corpoIso.getAttribute('position');
  for (let i = 0; i < pIso.count; i++) {
    const py = pIso.getY(i);
    const fator = lerp(0.93, 1.0, (py + 0.1025) / 0.205);
    pIso.setX(i, pIso.getX(i) * fator);
    pIso.setZ(i, pIso.getZ(i) * fator);
  }
  corpoIso.computeVertexNormals();
  corpoIso.translate(0, 0.1025, 0);
  lote.addMatriz(m.itens, corpoIso, matIso, '#d4cfc3');

  // Tampa encaixada com beiral e friso de encaixe (separação >= 4 mm)
  const tampaIso = new RoundedBoxGeometry(0.296, 0.042, 0.242, 1, 0.010);
  tampaIso.translate(0, 0.224, 0);
  lote.addMatriz(m.itens, tampaIso, matIso, '#cfc9bc');

  const frisoIso = new THREE.BoxGeometry(0.288, 0.006, 0.234);
  frisoIso.translate(0, 0.200, 0);
  lote.addMatriz(m.itens, frisoIso, matIso, '#a8a294');

  // Alças de cordão nas duas laterais da caixa de isopor (acompanhando a rotação)
  for (const lado of [-1, 1]) {
    lote.addMatriz(
      m.itens,
      tubo(
        [
          [lado * 0.141, 0.165, -0.048],
          [lado * 0.153, 0.126, 0],
          [lado * 0.141, 0.165, 0.048],
        ],
        0.0045, 6, 5,
      ),
      matIso, '#9c8662',
    );
  }

  // 2. Saco de pão (x = -0.065, z = 0.048) montado em matriz única (boca + arame sempre alinhados)
  const sx = -0.065;
  const sz = 0.048;
  const matSaco = new THREE.Matrix4()
    .makeTranslation(sx, yBase, sz)
    .multiply(new THREE.Matrix4().makeRotationY(-0.24 + seed * 0.10));

  lote.addMatriz(m.itens, geometriaSacoPao(seed), matSaco, '#cfb68b');

  const boca = new THREE.ConeGeometry(0.026, 0.036, 8, 1, false);
  boca.rotateZ(PI / 2 + 0.16);
  boca.translate(0.116, 0.068, 0);
  lote.addMatriz(m.itens, boca, matSaco, '#d2c9b8');

  const arame = new THREE.TorusGeometry(0.012, 0.0032, 5, 8);
  arame.rotateY(PI / 2);
  arame.translate(0.097, 0.068, 0);
  lote.addMatriz(m.bisnagas, arame, matSaco, '#b83228');

  // 3. Fardo de guardanapo (x = -0.03, z = -0.125)
  const fx = -0.03;
  const fz = -0.125;
  const rotFardo: Vec = [0, 0.14 * (2 - seed), 0];
  lote.add(m.itens, new RoundedBoxGeometry(0.185, 0.115, 0.135, 1, 0.012), [fx, yBase + 0.0575, fz], rotFardo, '#cfc9ba');
  const corCinta = new THREE.Color(COR[q]).lerp(new THREE.Color('#302820'), 0.35);
  lote.add(m.itens, new RoundedBoxGeometry(0.055, 0.123, 0.143, 1, 0.005), [fx, yBase + 0.0575, fz], rotFardo, corCinta);

  // 4. Lata de dinheiro (x = 0.105, z = 0.145, longe do botijão em x = 0.30)
  const lx = 0.105;
  const lz = 0.145;
  const perfilLata: Array<[number, number]> = [
    [0.0001, 0], [0.054, 0], [0.054, 0.042], [0.056, 0.046],
    [0.054, 0.090], [0.057, 0.124], [0.055, 0.132], [0.0001, 0.131],
  ];
  lote.add(m.lata, torno(perfilLata, 24), [lx, yBase, lz], [0, PI - 0.35 + seed * 0.2, 0]);
  // Fenda reta de moedas na tampa da lata (4 mm de alívio vertical)
  lote.add(m.borracha, new THREE.BoxGeometry(0.034, 0.005, 0.006), [lx, yBase + 0.133, lz], [0, 0.4, 0], '#16161a');
}

function constroiAbaLateral(lote: Lote, m: Materiais, seed: number): void {
  // Tudo sobre a aba -x (x = -0.82..-0.575, topo em y = 0.82)
  const yAba = 0.82;

  // 1. Três bisnagas de molho (ketchup, mostarda, maionese) com tampa/bico contrastante
  const perfilBisnaga: Array<[number, number]> = [
    [0.0001, 0], [0.025, 0.004], [0.025, 0.104], [0.017, 0.120],
    [0.019, 0.123], [0.019, 0.135], [0.010, 0.141], [0.0032, 0.172], [0.0001, 0.172],
  ];
  const geoBisnagaBase = torno(perfilBisnaga, 14);

  const molhos: Array<[number, number, string, string, number]> = [
    [-0.758, 0.132, '#b62d24', '#cfc8b8', 1.0],
    [-0.692, 0.155, '#cca02c', '#cfc8b8', 0.94],
    [-0.762, 0.048, '#d2cbb6', '#a83428', 0.97],
  ];
  for (let i = 0; i < molhos.length; i++) {
    const [bx, bz, corCorpo, corTampa, escY] = molhos[i];
    const g = geoBisnagaBase.clone();
    g.scale(1, escY, 1);
    const posAttr = g.getAttribute('position');
    const cCorpo = new THREE.Color(corCorpo);
    const cTampa = new THREE.Color(corTampa);
    const cPonta = new THREE.Color('#28221e');
    const cores = new Float32Array(posAttr.count * 3);
    for (let k = 0; k < posAttr.count; k++) {
      const py = posAttr.getY(k);
      const col = py > 0.162 * escY ? cPonta : py >= 0.119 * escY ? cTampa : cCorpo;
      cores[k * 3] = col.r;
      cores[k * 3 + 1] = col.g;
      cores[k * 3 + 2] = col.b;
    }
    g.setAttribute('color', new THREE.Float32BufferAttribute(cores, 3));
    const jx = (rnd(seed * 41 + i * 7) - 0.5) * 0.008;
    const jz = (rnd(seed * 43 + i * 11) - 0.5) * 0.008;
    lote.add(m.bisnagas, g, [bx + jx, yAba, bz + jz], [0, i * 1.1 + seed * 0.4, 0], '#ffffff');
  }

  // Cestinha aramada baixa segurando as bisnagas na aba lateral
  const aroCesta: Vec[] = [
    [-0.800, yAba + 0.044, 0.010],
    [-0.658, yAba + 0.044, 0.010],
    [-0.658, yAba + 0.044, 0.192],
    [-0.800, yAba + 0.044, 0.192],
  ];
  lote.add(m.metal, tubo(aroCesta, 0.0032, 16, 5, true), undefined, undefined, '#b4b8c0');
  for (const [cxC, czC] of [
    [-0.795, 0.015], [-0.663, 0.015], [-0.663, 0.187], [-0.795, 0.187],
  ]) {
    lote.add(m.metal, barra([cxC, yAba, czC], [cxC, yAba + 0.044, czC], 0.003, 5), undefined, undefined, '#9ea3ac');
  }

  // 2. Porta-guardanapo metálico de lanchonete + maço de guardanapos dentro
  const px = -0.715;
  const pz = -0.125;
  const rotPorta: Vec = [0, 0.24 - seed * 0.08, 0];

  const formaPorta = new THREE.Shape();
  formaPorta.moveTo(-0.052, 0);
  formaPorta.lineTo(0.052, 0);
  formaPorta.lineTo(0.044, 0.105);
  formaPorta.quadraticCurveTo(0, 0.118, -0.044, 0.105);
  formaPorta.closePath();

  const furo = new THREE.Path();
  furo.moveTo(-0.028, 0.024);
  furo.lineTo(0.028, 0.024);
  furo.lineTo(0.024, 0.086);
  furo.quadraticCurveTo(0, 0.094, -0.024, 0.086);
  furo.closePath();
  formaPorta.holes.push(furo);

  const facePorta = new THREE.ExtrudeGeometry(formaPorta, {
    depth: 0.004, bevelEnabled: true, bevelThickness: 0.0015, bevelSize: 0.0015, bevelSegments: 1, curveSegments: 8,
  });
  facePorta.translate(0, 0, -0.002);

  // Base e duas faces do porta-guardanapo
  const matPorta = new THREE.Matrix4()
    .makeTranslation(px, yAba, pz)
    .multiply(new THREE.Matrix4().makeRotationY(rotPorta[1]));
  const baseP = new RoundedBoxGeometry(0.112, 0.008, 0.068, 1, 0.002);
  baseP.translate(0, 0.004, 0);
  lote.addMatriz(m.metal, baseP, matPorta, '#c0c4cc');

  for (const dz of [-0.030, 0.030]) {
    const f = facePorta.clone();
    f.translate(0, 0.006, dz);
    lote.addMatriz(m.metal, f, matPorta, '#b8bcc4');
  }

  // Pilha de guardanapos aparecendo no vão do porta-guardanapo
  const pilha = new RoundedBoxGeometry(0.086, 0.096, 0.050, 1, 0.004);
  pilha.translate(0, 0.056, 0);
  lote.addMatriz(m.itens, pilha, matPorta, '#cfc9ba');

  // 3. Espátula reserva pousada na aba lateral (clara da cestinha de bisnagas)
  const ex = -0.618;
  const ez = -0.045;
  const matEsp = new THREE.Matrix4()
    .makeTranslation(ex, yAba + 0.003, ez)
    .multiply(new THREE.Matrix4().makeRotationY(-0.22 + seed * 0.07));

  // Lâmina trapezoidal chanfrada
  const formaLam = new THREE.Shape();
  formaLam.moveTo(-0.034, -0.055);
  formaLam.lineTo(0.034, -0.055);
  formaLam.lineTo(0.026, 0.042);
  formaLam.lineTo(-0.026, 0.042);
  formaLam.closePath();
  const lam = new THREE.ExtrudeGeometry(formaLam, {
    depth: 0.0022, bevelEnabled: true, bevelThickness: 0.0008, bevelSize: 0.0008, bevelSegments: 1,
  });
  lam.rotateX(PI / 2);
  lam.translate(0, 0.003, -0.035);
  lote.addMatriz(m.metal, lam, matEsp, '#c8ccd4');

  // Haste dobrada (degrau ergonômico da espátula)
  const haste = tubo(
    [[0, 0.003, 0.006], [0, 0.016, 0.036], [0, 0.018, 0.072]],
    0.0045, 8, 6,
  );
  lote.addMatriz(m.metal, haste, matEsp, '#b6bac2');

  // Cabo de madeira escura torneado
  const perfilCabo: Array<[number, number]> = [
    [0.0001, 0], [0.009, 0.004], [0.012, 0.032], [0.013, 0.076], [0.010, 0.104], [0.0001, 0.108],
  ];
  const cabo = torno(perfilCabo, 10);
  cabo.rotateX(PI / 2);
  cabo.translate(0, 0.018, 0.068);
  lote.addMatriz(m.borracha, cabo, matEsp, '#452a1b');
}

// Malha de tecido duplo (frente + verso + borda fechada, sem DoubleSide)
function geometriaPanoDobrado(seed: number): THREE.BufferGeometry {
  const nx = 8;
  const ny = 9;
  const larg = 0.21;
  const comp = 0.29;
  const esp = 0.005;

  const pos: number[] = [];
  const uv: number[] = [];

  const ponto = (u: number, v: number, lado: number): Vec => {
    // v = 0 no topo da barra, v = 1 na ponta inferior pendurada
    const z = (u - 0.5) * larg;
    const dobraTopo = v < 0.12 ? Math.sin((v / 0.12) * PI * 0.5) : 1;
    const y = 0.835 - v * comp + (v < 0.08 ? Math.cos((v / 0.08) * PI * 0.5) * 0.008 : 0);
    const ondaDobra =
      (0.013 * Math.sin(u * PI * 3.2 + seed * 1.4) + 0.006 * Math.sin(u * PI * 6.5 - v * 2.1))
      * suave(v * 1.3);
    const balanco = 0.008 * Math.sin(v * PI) * (lado > 0 ? 1 : -0.4);
    const x = 0.608 + lado * (0.008 + esp * 0.5 * dobraTopo) + ondaDobra + balanco;
    return [x, y, z];
  };

  const quad = (a: Vec, b: Vec, c: Vec, d: Vec, ua: [number, number], ub: [number, number], uc: [number, number], ud: [number, number]) => {
    pos.push(...a, ...b, ...c, ...a, ...c, ...d);
    uv.push(...ua, ...ub, ...uc, ...ua, ...uc, ...ud);
  };

  // Duas metades (frente +x e verso -x do pano dobrado sobre a barra)
  for (const lado of [1, -1]) {
    for (let j = 0; j < ny; j++) {
      const v0 = j / ny;
      const v1 = (j + 1) / ny;
      for (let i = 0; i < nx; i++) {
        const u0 = i / nx;
        const u1 = (i + 1) / nx;
        const p00 = ponto(u0, v0, lado);
        const p10 = ponto(u1, v0, lado);
        const p11 = ponto(u1, v1, lado);
        const p01 = ponto(u0, v1, lado);
        // Normal para +x quando lado = +1, para -x quando lado = -1
        if (lado > 0) {
          quad(p00, p10, p11, p01, [u0, 1 - v0], [u1, 1 - v0], [u1, 1 - v1], [u0, 1 - v1]);
        } else {
          quad(p00, p01, p11, p10, [u0, 1 - v0], [u0, 1 - v1], [u1, 1 - v1], [u1, 1 - v0]);
        }
      }
    }
  }

  // Topo arredondado (normal +y) e bainha inferior fechada (normal -y)
  for (let i = 0; i < nx; i++) {
    const u0 = i / nx;
    const u1 = (i + 1) / nx;
    const f0 = ponto(u0, 0, 1);
    const f1 = ponto(u1, 0, 1);
    const t0 = ponto(u0, 0, -1);
    const t1 = ponto(u1, 0, -1);
    quad(t0, t1, f1, f0, [u0, 1], [u1, 1], [u1, 0.98], [u0, 0.98]);

    const fb0 = ponto(u0, 1, 1);
    const fb1 = ponto(u1, 1, 1);
    const tb0 = ponto(u0, 1, -1);
    const tb1 = ponto(u1, 1, -1);
    quad(fb0, fb1, tb1, tb0, [u0, 0.02], [u1, 0.02], [u1, 0], [u0, 0]);
  }

  // Fechamento das laterais estreitas (u = 0 normal -z; u = 1 normal +z)
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    quad(
      ponto(0, v0, -1), ponto(0, v0, 1), ponto(0, v1, 1), ponto(0, v1, -1),
      [0, 1 - v0], [0.02, 1 - v0], [0.02, 1 - v1], [0, 1 - v1],
    );
    quad(
      ponto(1, v0, -1), ponto(1, v1, -1), ponto(1, v1, 1), ponto(1, v0, 1),
      [0.98, 1 - v0], [0.98, 1 - v1], [1, 1 - v1], [1, 1 - v0],
    );
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

function geometriaSacola(seed: number, escala: number): THREE.BufferGeometry {
  const g = new THREE.CylinderGeometry(0.032, 0.068, 0.25, 10, 5, false);
  const pos = g.getAttribute('position');
  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i);
    const y = pos.getY(i);
    let z = pos.getZ(i);
    const t = (y + 0.125) / 0.25; // 0 embaixo, 1 no topo
    const ang = Math.atan2(z, x);

    // Achatamento lateral típico de sacola pendurada em maço
    x *= 0.42;
    // Pregas verticais amassadas
    const prega = 1 + 0.24 * Math.sin(ang * 5 + seed * 2) * (1 - t * 0.5)
      + 0.12 * Math.sin(y * 38 + ang * 3 + seed);
    x *= prega * escala;
    z *= prega * escala;
    // Estreita no topo onde prende no gancho
    if (t > 0.72) {
      const k = suave((t - 0.72) / 0.28);
      x *= 1 - k * 0.55;
      z *= 1 - k * 0.65;
    }
    pos.setXYZ(i, x, y * escala, z);
  }
  g.computeVertexNormals();
  return g;
}

function constroiPendurados(lote: Lote, m: Materiais, seed: number): void {
  // Pano de prato pendurado na barra +x (centro em z = -0.04)
  lote.add(m.pano, geometriaPanoDobrado(seed), [0, 0, -0.04]);

  // Maço de sacolas plásticas penduradas no gancho J em (0.612, 0.785, 0.195)
  const gx = 0.612;
  const gy = 0.782;
  const gz = 0.195;

  // Alças presas ao gancho
  for (const dz of [-0.008, 0.008]) {
    lote.add(
      m.itens,
      tubo(
        [
          [gx - 0.006, gy + 0.004, gz + dz],
          [gx + 0.004, gy - 0.022, gz + dz * 1.6],
          [gx + 0.006, gy - 0.056, gz + dz * 2.2],
        ],
        0.0042, 6, 5,
      ),
      undefined, undefined, '#d0cdc4',
    );
  }

  // Duas sacolas amassadas sobrepostas com tons diferenciados (creme + cinza-azulado claro)
  lote.add(m.itens, geometriaSacola(seed + 1, 1.0), [gx + 0.006, gy - 0.165, gz], [0.04, 0.18, 0.05], '#d4cec0');
  lote.add(m.itens, geometriaSacola(seed + 4, 0.88), [gx + 0.015, gy - 0.158, gz - 0.008], [-0.03, -0.22, 0.08], '#a8b6be');
}

function constroiPlaca(lote: Lote, m: Materiais, q: Marca, seed: number): void {
  // Placa de papelão 0.86 x 0.34, centro em (0, 0.60, 0.262)
  const W = 0.86;
  const H = 0.34;
  const T = 0.009;
  const nx = 12;
  const ny = 5;
  const uFrenteV0 = 1 - 404 / 512; // ~0.211 (topo 404 px da textura 1024x512)

  // Vinco diagonal 3D alinhado exatamente à dobra pintada no canvas
  const dobraX = q === 'neon' ? 0.175 : -0.195;
  const inclDobra = q === 'neon' ? -0.198 : 0.148;
  const ponto = (i: number, j: number, face: number): Vec => {
    const u = i / nx;
    const v = j / ny;
    let x = (u - 0.5) * W;
    let y = (v - 0.5) * H;

    // Borda recortada à mão
    if (i === 0 || i === nx) x += (rnd(seed * 73 + j * 19 + i) - 0.5) * 0.009;
    if (j === 0 || j === ny) y += (rnd(seed * 79 + i * 23 + j) - 0.5) * 0.008;

    const distDobra = x - (dobraX + y * inclDobra);
    let z = Math.abs(distDobra) * 0.018 - 0.005;
    z += 0.0025 * Math.sin(u * PI * 2.5 + seed) * Math.cos(v * PI);

    if (u > 0.82 && v < 0.25) {
      z += ((u - 0.82) / 0.18) * ((0.25 - v) / 0.25) * 0.011;
    }
    return [x, y, z + face * T * 0.5];
  };

  const pos: number[] = [];
  const uv: number[] = [];
  const quad = (
    a: Vec, b: Vec, c: Vec, d: Vec,
    ua: [number, number], ub: [number, number], uc: [number, number], ud: [number, number],
  ) => {
    pos.push(...a, ...b, ...c, ...a, ...c, ...d);
    uv.push(...ua, ...ub, ...uc, ...ua, ...uc, ...ud);
  };

  // Frente (+z) e verso (-z)
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    for (let i = 0; i < nx; i++) {
      const u0 = i / nx;
      const u1 = (i + 1) / nx;

      // Frente mapeada na faixa 0..404 px (v UV de uFrenteV0 a 1)
      const tv0 = lerp(uFrenteV0, 1, v0);
      const tv1 = lerp(uFrenteV0, 1, v1);
      quad(
        ponto(i, j, 1), ponto(i + 1, j, 1), ponto(i + 1, j + 1, 1), ponto(i, j + 1, 1),
        [u0, tv0], [u1, tv0], [u1, tv1], [u0, tv1],
      );

      // Verso mapeado na faixa de papelão liso (v UV de 0 a 0.10)
      quad(
        ponto(i, j, -1), ponto(i, j + 1, -1), ponto(i + 1, j + 1, -1), ponto(i + 1, j, -1),
        [u0, 0.01], [u0, 0.09], [u1, 0.09], [u1, 0.01],
      );
    }
  }

  // Bordas onduladas ao redor (v UV de 0.12 a 0.20)
  for (let i = 0; i < nx; i++) {
    const u0 = i / nx;
    const u1 = (i + 1) / nx;
    // Borda inferior (normal -y)
    quad(
      ponto(i, 0, -1), ponto(i + 1, 0, -1), ponto(i + 1, 0, 1), ponto(i, 0, 1),
      [u0, 0.13], [u1, 0.13], [u1, 0.19], [u0, 0.19],
    );
    // Borda superior (normal +y)
    quad(
      ponto(i, ny, 1), ponto(i + 1, ny, 1), ponto(i + 1, ny, -1), ponto(i, ny, -1),
      [u0, 0.13], [u1, 0.13], [u1, 0.19], [u0, 0.19],
    );
  }
  for (let j = 0; j < ny; j++) {
    const v0 = j / ny;
    const v1 = (j + 1) / ny;
    // Borda esquerda (normal -x)
    quad(
      ponto(0, j, -1), ponto(0, j, 1), ponto(0, j + 1, 1), ponto(0, j + 1, -1),
      [v0, 0.13], [v0, 0.19], [v1, 0.19], [v1, 0.13],
    );
    // Borda direita (normal +x)
    quad(
      ponto(nx, j, 1), ponto(nx, j, -1), ponto(nx, j + 1, -1), ponto(nx, j + 1, 1),
      [v0, 0.13], [v0, 0.19], [v1, 0.19], [v1, 0.13],
    );
  }

  const geoPlaca = new THREE.BufferGeometry();
  geoPlaca.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geoPlaca.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geoPlaca.computeVertexNormals();

  const rotZ = 0.017 * (q === 'astra' ? -1 : q === 'neon' ? 0.8 : 1);
  const matPlaca = new THREE.Matrix4()
    .makeTranslation(0, 0.60, 0.262)
    .multiply(new THREE.Matrix4().makeRotationZ(rotZ));
  lote.addMatriz(m.placa, geoPlaca, matPlaca);

  // Três tiras finas 3D de fita adesiva dobrando sobre a borda superior (assentadas na placa, face externa a 4.5 mm)
  const tirasFita: Array<[number, number, number]> = [
    [-0.31, 0.052, -0.14],
    [0.01, 0.064, (seed - 2) * 0.06],
    [0.31, 0.052, 0.12],
  ];
  for (const [tx, tw, tang] of tirasFita) {
    const uFita = tx / W + 0.5;
    const zOnda = -0.0025 * Math.sin(uFita * PI * 2.5 + seed);
    const zBase = Math.abs(tx - (dobraX + (H * 0.5) * inclDobra)) * 0.018 - 0.005 + zOnda;
    const matFita = matPlaca.clone()
      .multiply(new THREE.Matrix4().makeTranslation(tx, H * 0.5, zBase))
      .multiply(new THREE.Matrix4().makeRotationZ(tang));
    const frenteF = new THREE.BoxGeometry(tw, 0.034, 0.0045);
    frenteF.translate(0, -0.017, T * 0.5 + 0.00225);
    const topoF = new THREE.BoxGeometry(tw, 0.0045, T + 0.009);
    topoF.translate(0, 0.00225, 0);
    const versoF = new THREE.BoxGeometry(tw, 0.026, 0.0045);
    versoF.translate(0, -0.013, -(T * 0.5 + 0.00225));
    lote.addMatriz(m.itens, frenteF, matFita, '#cfc096');
    lote.addMatriz(m.itens, topoF, matFita, '#c8b88e');
    lote.addMatriz(m.itens, versoF, matFita, '#bfb087');
  }

  // Dois barbantes prendendo os cantos superiores da placa à borda frontal da mesa
  for (const sx of [-0.36, 0.36]) {
    const yFuro = 0.60 + 0.138 + sx * Math.sin(rotZ);
    lote.add(
      m.itens,
      tubo(
        [
          [sx, yFuro, 0.266],
          [sx * 1.01, yFuro + 0.048, 0.270],
          [sx, 0.844, 0.268],
        ],
        0.0028, 6, 5,
      ),
      undefined, undefined, '#9c855e',
    );
  }
}

// Cobertura de lona com 48 lados (8 gomos × 6), caimento catenário, babado ondulado e casco duplo
function geometriaLona(seed: number): THREE.BufferGeometry {
  const segs = 48;
  const aneisCopa = 4;
  const aneisBabado = 2;
  const R = 1.12;
  const yTopo = 0.245;
  const yBorda = -0.175;
  const altBabado = 0.072;

  const pontoLocal = (i: number, j: number, interno: boolean): Vec => {
    const theta = (i / segs) * TAU;
    const gomoF = ((i % 6) / 6); // 0..1 dentro de cada gomo
    const arcoGomo = Math.sin(gomoF * PI);
    const ondaBabado = 0.5 - 0.5 * Math.cos(theta * 16); // 16 ondas suaves na barra

    let r: number;
    let y: number;

    if (j <= aneisCopa) {
      const t = j / aneisCopa; // 0 no ápice, 1 na borda
      r = Math.max(0.002, t * R * (1 - 0.014 * arcoGomo * t));
      const domo = Math.pow(t, 1.18);
      const barrigaGomo = -0.019 * arcoGomo * Math.sin(t * PI);
      const dobra = 0.004 * Math.sin(theta * 24 + t * 5 + seed) * t;
      y = lerp(yTopo, yBorda, domo) + barrigaGomo + dobra;
    } else {
      const tb = (j - aneisCopa) / aneisBabado; // 0 na borda, 1 na ponta do babado
      const rBorda = R * (1 - 0.014 * arcoGomo);
      r = rBorda + 0.005 * tb + 0.006 * Math.sin(theta * 16) * tb;
      const compOnda = altBabado * (0.82 + 0.24 * ondaBabado);
      y = yBorda - tb * compOnda;
    }

    if (interno) {
      if (j <= aneisCopa) {
        y -= 0.005;
        r = Math.max(0.002, r - 0.003);
      } else {
        r = Math.max(0.002, r - 0.0045);
      }
    }

    return [r * Math.sin(theta), y, r * Math.cos(theta)];
  };

  const pos: number[] = [];
  const uv: number[] = [];
  const cor: number[] = [];
  const totalAneis = aneisCopa + aneisBabado;

  const pushTri = (
    a: Vec, b: Vec, c: Vec,
    ua: [number, number], ub: [number, number], uc: [number, number],
    luz: number,
  ) => {
    pos.push(...a, ...b, ...c);
    uv.push(...ua, ...ub, ...uc);
    cor.push(luz, luz, luz, luz, luz, luz, luz, luz, luz);
  };

  const vCoord = (j: number): number => {
    if (j <= aneisCopa) return lerp(1.0, 0.23, j / aneisCopa);
    return lerp(0.23, 0.0, (j - aneisCopa) / aneisBabado);
  };

  // Superfície externa (normal para fora/cima) e interna (normal para dentro/baixo)
  for (let j = 0; j < totalAneis; j++) {
    const v0 = vCoord(j);
    const v1 = vCoord(j + 1);
    for (let i = 0; i < segs; i++) {
      const u0 = i / segs;
      const u1 = (i + 1) / segs;

      // Externo: j vai do topo (0) até a borda (totalAneis), então dP/dj desce (-y/+r).
      // (b - a) em +theta e (d - a) descendo -> (a, d, b) aponta para fora/cima!
      const a = pontoLocal(i, j, false);
      const b = pontoLocal(i + 1, j, false);
      const c = pontoLocal(i + 1, j + 1, false);
      const d = pontoLocal(i, j + 1, false);
      pushTri(a, d, b, [u0, v0], [u0, v1], [u1, v0], 1.0);
      pushTri(b, d, c, [u1, v0], [u0, v1], [u1, v1], 1.0);

      // Interno: levemente mais escuro e quente, winding invertido para apontar para baixo/dentro
      const ai = pontoLocal(i, j, true);
      const bi = pontoLocal(i + 1, j, true);
      const ci = pontoLocal(i + 1, j + 1, true);
      const di = pontoLocal(i, j + 1, true);
      pushTri(ai, bi, di, [u0, v0], [u1, v0], [u0, v1], 0.84);
      pushTri(bi, ci, di, [u1, v0], [u1, v1], [u0, v1], 0.84);
    }
  }

  // Fechamento da bainha inferior do babado
  for (let i = 0; i < segs; i++) {
    const u0 = i / segs;
    const u1 = (i + 1) / segs;
    const e0 = pontoLocal(i, totalAneis, false);
    const e1 = pontoLocal(i + 1, totalAneis, false);
    const i0 = pontoLocal(i, totalAneis, true);
    const i1 = pontoLocal(i + 1, totalAneis, true);
    pushTri(e0, i0, e1, [u0, 0.01], [u0, 0.0], [u1, 0.01], 0.88);
    pushTri(e1, i0, i1, [u1, 0.01], [u0, 0.0], [u1, 0.0], 0.88);
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(cor, 3));
  g.computeVertexNormals();
  return g;
}

function constroiGuardaSol(lote: Lote, m: Materiais, seed: number): void {
  const mx = 0.02;
  const mz = -0.98;
  const cz = -0.63;

  // 1. Base pesada do guarda-sol em (0.02, 0, -0.98) — 48 lados com friso superior, colar metálico e tampa de enchimento
  const perfilBase: Array<[number, number]> = [
    [0.0001, 0], [0.212, 0.004], [0.208, 0.046], [0.184, 0.064],
    [0.168, 0.060], [0.062, 0.072], [0.042, 0.076], [0.0001, 0.076],
  ];
  lote.add(m.borracha, torno(perfilBase, 48), [mx, 0, mz], undefined, '#393c43');
  // Colar metálico reforçado no encaixe do mastro
  lote.add(m.metal, new THREE.CylinderGeometry(0.035, 0.040, 0.082, 24), [mx, 0.114, mz], undefined, '#747984');
  // Tampa rosqueada de enchimento (água/areia) sobre o ombro da base
  lote.add(m.borracha, new THREE.CylinderGeometry(0.017, 0.018, 0.014, 12), [mx - 0.115, 0.069, mz + 0.055], undefined, '#23252c');
  lote.add(m.metal, barra([mx + 0.028, 0.125, mz], [mx + 0.057, 0.125, mz], 0.0055, 6), undefined, undefined, '#a8adb6');
  lote.add(m.borracha, new THREE.BoxGeometry(0.012, 0.024, 0.014), [mx + 0.058, 0.125, mz], undefined, '#1f2026');

  // 2. Mastro vertical principal em (0.02, 0.14..2.50, -0.98)
  lote.add(m.metal, new THREE.CylinderGeometry(0.021, 0.022, 1.32, 14), [mx, 0.78, mz], undefined, '#7e838e');
  lote.add(m.borracha, new THREE.CylinderGeometry(0.026, 0.026, 0.055, 12), [mx, 1.44, mz], undefined, '#24262d');
  lote.add(m.metal, new THREE.CylinderGeometry(0.0185, 0.0195, 1.06, 12), [mx, 1.97, mz], undefined, '#9da2ac');
  lote.add(m.borracha, new THREE.CylinderGeometry(0.021, 0.022, 0.026, 12), [mx, 2.50, mz], undefined, '#22242b');

  // Matriz da cobertura centrada em (0.02, 2.5, -0.63) com inclinação [0.1, 0, 0]
  const matCopa = new THREE.Matrix4()
    .makeTranslation(mx, 2.5, cz)
    .multiply(new THREE.Matrix4().makeRotationX(0.1));

  // Braço articulado ligando o mastro (z = -0.98) ao miolo da cobertura (z = -0.63), bem acima da cozinheira
  const mioloCopa = new THREE.Vector3(0, -0.05, 0).applyMatrix4(matCopa);
  const topoHub = new THREE.Vector3(0, 0.18, 0).applyMatrix4(matCopa);
  lote.add(
    m.metal,
    tubo(
      [
        [mx, 2.18, mz],
        [mx, 2.30, lerp(mz, mioloCopa.z, 0.42)],
        [mx, 2.42, lerp(mz, mioloCopa.z, 0.82)],
        [mioloCopa.x, mioloCopa.y, mioloCopa.z],
      ],
      0.014, 10, 6,
    ),
    undefined, undefined, '#8f949f',
  );
  lote.add(m.metal, barra([mx, 2.48, mz], [topoHub.x, topoHub.y, topoHub.z], 0.009, 6), undefined, undefined, '#7c818c');
  lote.add(m.borracha, new THREE.BoxGeometry(0.052, 0.068, 0.056), [mx, 2.18, mz], undefined, '#24262d');

  // 3. Cobertura de lona (castShadow = false para não escurecer a banca)
  lote.addMatriz(m.lona, geometriaLona(seed), matCopa, undefined, 1, {sombra: false});

  // 4. Núcleo central, corrediça, 8 costelas, 8 varetas e ponteiras
  const hasteCentral = new THREE.CylinderGeometry(0.015, 0.015, 0.34, 10);
  hasteCentral.translate(0, 0.07, 0);
  lote.addMatriz(m.metal, hasteCentral, matCopa, '#8e939e');

  const runner = new THREE.CylinderGeometry(0.024, 0.024, 0.044, 10);
  runner.translate(0, -0.05, 0);
  lote.addMatriz(m.borracha, runner, matCopa, '#24262d');

  // Ponteira de topo (finial) no ápice da cobertura
  const ponteiraTopo = torno(
    [[0.0001, 0], [0.025, 0.004], [0.016, 0.036], [0.0001, 0.054]],
    12,
  );
  ponteiraTopo.translate(0, 0.242, 0);
  lote.addMatriz(m.borracha, ponteiraTopo, matCopa, '#272930');

  // 8 costelas + 8 varetas de sustentação + 8 ponteiras nas pontas
  const ponteiraCostela = torno(
    [[0.0001, 0], [0.008, 0.008], [0.006, 0.024], [0.0001, 0.028]],
    6,
  );

  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * TAU;
    const sx = Math.sin(a);
    const sz = Math.cos(a);

    const costela = tubo(
      [
        [sx * 0.02, 0.22, sz * 0.02],
        [sx * 0.56, 0.048, sz * 0.56],
        [sx * 1.115, -0.180, sz * 1.115],
      ],
      0.0062, 6, 5,
    );
    lote.addMatriz(m.metal, costela, matCopa, '#6b707c');

    lote.addMatriz(
      m.metal,
      barra([sx * 0.022, -0.05, sz * 0.022], [sx * 0.56, 0.042, sz * 0.56], 0.0046, 5),
      matCopa, '#7e838f',
    );

    const tip = ponteiraCostela.clone();
    const dirTip = new THREE.Vector3(sx, -0.36, sz).normalize();
    tip.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dirTip));
    tip.translate(sx * 1.112, -0.179, sz * 1.112);
    lote.addMatriz(m.borracha, tip, matCopa, '#25272e');
  }

  // 5. 16 lâmpadas quentes na borda (y perto de 2.27, 12 lados) + soquetes fechados + fio com barriga
  const perfilBulbo: Array<[number, number]> = [
    [0.0001, -0.036], [0.019, -0.024], [0.021, -0.006], [0.010, 0.012], [0.0001, 0.014],
  ];
  const geoBulbo = torno(perfilBulbo, 12);
  const geoSoquete = new THREE.CylinderGeometry(0.009, 0.011, 0.024, 8, 1, false);

  const rFio = 1.075;
  const ySoqueteTopo = -0.195;
  const pontosFio: Vec[] = [];

  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * TAU;
    const aProx = ((i + 1) / 16) * TAU;
    const bx = Math.sin(a) * rFio;
    const bz = Math.cos(a) * rFio;

    const soq = geoSoquete.clone();
    soq.translate(bx, ySoqueteTopo - 0.014, bz);
    lote.addMatriz(m.borracha, soq, matCopa, '#1c1d22');

    const bulbo = geoBulbo.clone();
    bulbo.translate(bx, ySoqueteTopo - 0.036, bz);
    lote.addMatriz(m.lampada, bulbo, matCopa, undefined, 1, {sombra: false, recebe: false});

    pontosFio.push([bx, ySoqueteTopo, bz]);
    for (let k = 1; k <= 2; k++) {
      const t = k / 3;
      const am = lerp(a, aProx, t);
      const barriga = Math.sin(t * PI) * 0.034;
      const rm = rFio - 0.012 * Math.sin(t * PI);
      pontosFio.push([Math.sin(am) * rm, ySoqueteTopo - barriga, Math.cos(am) * rm]);
    }
  }

  lote.addMatriz(m.borracha, tubo(pontosFio, 0.0036, 48, 4, true), matCopa, '#191a1f');

  const saidaCabo = new THREE.Vector3(0, ySoqueteTopo, -rFio).applyMatrix4(matCopa);
  const meioCostela = new THREE.Vector3(0, 0.04, -0.56).applyMatrix4(matCopa);
  lote.add(
    m.borracha,
    tubo(
      [
        [saidaCabo.x, saidaCabo.y, saidaCabo.z],
        [meioCostela.x, meioCostela.y - 0.02, meioCostela.z],
        [mx + 0.024, 2.15, mz + 0.01],
        [mx + 0.022, 1.42, mz + 0.02],
        [mx + 0.025, 0.65, mz + 0.015],
        [mx + 0.024, 0.08, mz + 0.01],
      ],
      0.0038, 12, 4,
    ),
    undefined, undefined, '#191a1f',
  );
}

function constroiSombra(lote: Lote, m: Materiais): void {
  const plano = new THREE.PlaneGeometry(2.4, 2.0);
  plano.rotateX(-PI / 2);
  lote.add(m.sombra, plano, [-0.08, 0.004, -0.32], undefined, undefined, 1, {
    sombra: false,
    recebe: false,
  });
}

export function banca(q: Marca): THREE.Group {
  const seed = q === 'opus' ? 1 : q === 'astra' ? 2 : 3;
  const lote = new Lote();
  const mats = criaMateriais(q, seed);

  constroiMesa(lote, mats);
  constroiChapa(lote, mats);
  constroiBotijao(lote, mats);
  constroiPrateleira(lote, mats, q, seed);
  constroiAbaLateral(lote, mats, seed);
  constroiPendurados(lote, mats, seed);
  constroiPlaca(lote, mats, q, seed);
  constroiGuardaSol(lote, mats, seed);
  constroiSombra(lote, mats);

  const g = lote.pronto();
  g.name = `Banca ${NOME[q]}`;
  return g;
}
