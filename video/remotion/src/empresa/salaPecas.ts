// salaPecas.ts
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { foto, malha, pinta, rnd } from './base';
import type { Vec } from './base';

type Material = THREE.MeshStandardMaterial;
type Tinta = string | Material;
type Secao = [number, number, number, number, number?];
type Ponto = [number, number, number, number];

const PI = Math.PI;
const H = PI / 2;
const ZERO: Vec = [0, 0, 0];

const FERRO = '@343944';
const ACO = '@747780';
const LATAO = '@a17d50';
const OURO = '@bb985e';
const PRETO = '#191b22';
const SOMBRA = '#101218';
const NOGUEIRA = '#493027';
const CEREJEIRA = '#684335';
const VINHO = '#593138';
const PETROLEO = '#294448';
const PAPEL = '#bdb5a5';

function vetor(p: Vec): THREE.Vector3 {
  return new THREE.Vector3(p[0], p[1], p[2]);
}

function matriz(p: Vec, a: Vec): THREE.Matrix4 {
  return new THREE.Matrix4()
    .makeRotationFromEuler(new THREE.Euler(a[0], a[1], a[2]))
    .setPosition(p[0], p[1], p[2]);
}

function circulo(
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  r: number
): void {
  c.beginPath();
  c.arc(x, y, r, 0, PI * 2);
  c.fill();
}

function linha(
  c: CanvasRenderingContext2D,
  pontos: [number, number][],
  largura: number,
  cor: string
): void {
  c.strokeStyle = cor;
  c.lineWidth = largura;
  c.beginPath();
  pontos.forEach(([x, y], i) => {
    if (i === 0) c.moveTo(x, y);
    else c.lineTo(x, y);
  });
  c.stroke();
}

function pontilhado(
  c: CanvasRenderingContext2D,
  w: number,
  h: number,
  n: number,
  semente: number
): void {
  for (let i = 0; i < n; i++) {
    const j = semente + i * 4;
    c.fillStyle = rnd(j) > 0.5
      ? 'rgba(218,196,154,0.055)'
      : 'rgba(7,10,17,0.095)';
    c.fillRect(rnd(j + 1) * w, rnd(j + 2) * h, 1 + rnd(j + 3) * 2, 1);
  }
}

// Cada lote termina em uma única malha, inclusive os pequenos adornos.
class Oficina {
  readonly madeira = foto('jacaranda', {
    cor: '#876451', r: 0.73, esc: 1.15, rel: 0.48
  });

  readonly madeiraEscura = foto('jacaranda', {
    cor: '#604538', r: 0.78, esc: 1.35, rel: 0.36
  });

  readonly fosco = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.82, metalness: 0,
    vertexColors: true
  });

  readonly metal = new THREE.MeshStandardMaterial({
    color: 0xffffff, roughness: 0.53, metalness: 0.39,
    vertexColors: true
  });

  readonly aceso = new THREE.MeshStandardMaterial({
    color: '#a99b7c',
    emissive: '#e4b679',
    emissiveIntensity: 0.34,
    roughness: 0.76
  });

  private readonly lotes = new Map<Material, THREE.BufferGeometry[]>();
  private mundo = new THREE.Matrix4();
  private readonly sombras: number[] = [];
  private readonly opacidades: number[] = [];

  em(p: Vec, a: Vec, construir: () => void): void {
    const anterior = this.mundo;
    this.mundo = anterior.clone().multiply(matriz(p, a));
    construir();
    this.mundo = anterior;
  }

  geometria(
    g: THREE.BufferGeometry,
    cor: Tinta,
    p: Vec = ZERO,
    a: Vec = ZERO
  ): void {
    const metalica = typeof cor === 'string' && cor.startsWith('@');
    const material = typeof cor === 'string'
      ? (metalica ? this.metal : this.fosco)
      : cor;

    const geo = g.index ? g.toNonIndexed() : g;
    if (geo !== g) g.dispose();

    geo.applyMatrix4(this.mundo.clone().multiply(matriz(p, a)));

    const n = geo.getAttribute('position').count;

    if (!geo.getAttribute('normal')) geo.computeVertexNormals();

    if (!geo.getAttribute('uv')) {
      geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2));
    }

    if (typeof cor === 'string') {
      const tinta = new THREE.Color(metalica ? '#' + cor.slice(1) : cor);
      const anterior = geo.getAttribute('color');
      const cores = new Float32Array(n * 3);

      for (let i = 0; i < n; i++) {
        const f = anterior ? anterior.getX(i) : 1;
        cores[i * 3] = tinta.r * f;
        cores[i * 3 + 1] = tinta.g * f;
        cores[i * 3 + 2] = tinta.b * f;
      }

      geo.setAttribute('color', new THREE.BufferAttribute(cores, 3));
    } else {
      geo.deleteAttribute('color');
    }

    geo.clearGroups();

    let lote = this.lotes.get(material);
    if (!lote) {
      lote = [];
      this.lotes.set(material, lote);
    }
    lote.push(geo);
  }

  b(cor: Tinta, w: number, h: number, d: number, p: Vec, a: Vec = ZERO): void {
    this.geometria(new THREE.BoxGeometry(w, h, d), cor, p, a);
  }

  plano(cor: Tinta, w: number, h: number, p: Vec, a: Vec = ZERO): void {
    this.geometria(new THREE.PlaneGeometry(w, h), cor, p, a);
  }

  c(
    cor: Tinta,
    r: number,
    h: number,
    p: Vec,
    lados = 12,
    a: Vec = ZERO,
    inferior = r
  ): void {
    this.geometria(
      new THREE.CylinderGeometry(r, inferior, h, lados, 1),
      cor, p, a
    );
  }

  haste(cor: Tinta, a: Vec, b: Vec, r: number, lados = 7): void {
    const inicio = vetor(a);
    const fim = vetor(b);
    const direcao = fim.clone().sub(inicio);
    const g = new THREE.CylinderGeometry(r, r, direcao.length(), lados, 1);
    const q = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0), direcao.normalize()
    );
    g.applyQuaternion(q);
    const centro = inicio.add(fim).multiplyScalar(0.5);
    this.geometria(g, cor, [centro.x, centro.y, centro.z]);
  }

  fio(cor: Tinta, pontos: Vec[], r: number, segmentos = 12, lados = 5): void {
    const curva = new THREE.CatmullRomCurve3(pontos.map(vetor));
    this.geometria(new THREE.TubeGeometry(curva, segmentos, r, lados, false), cor);
  }

  // Perfis horizontais. Valores negativos de k produzem seções elípticas.
  perfil(
    cor: Tinta,
    secoes: Secao[],
    p: Vec = ZERO,
    k = 2,
    fundo = true,
    topo = true,
    a: Vec = ZERO
  ): void {
    const pos: number[] = [];
    const nor: number[] = [];
    const tons: number[] = [];
    const uv: number[] = [];

    const aneis: Ponto[][] = secoes.map(([, w, d, raio]) => {
      const anel: Ponto[] = [];

      if (k < 0) {
        for (let i = 0; i < -k; i++) {
          const t = i * PI * 2 / -k;
          const x = Math.cos(t);
          const z = Math.sin(t);
          const nx = x / w;
          const nz = z / d;
          const l = Math.hypot(nx, nz);
          anel.push([x * w / 2, z * d / 2, nx / l, nz / l]);
        }
      } else if (k === 0) {
        anel.push(
          [w / 2, d / 2, 0, 0], [-w / 2, d / 2, 0, 0],
          [-w / 2, -d / 2, 0, 0], [w / 2, -d / 2, 0, 0]
        );
      } else {
        const r = Math.min(raio, w * 0.499, d * 0.499);
        for (let j = 0; j < 4; j++) {
          const cx = (j === 0 || j === 3 ? 1 : -1) * (w / 2 - r);
          const cz = (j < 2 ? 1 : -1) * (d / 2 - r);
          for (let i = 0; i <= k; i++) {
            const t = (j + i / k) * H;
            const nx = Math.cos(t);
            const nz = Math.sin(t);
            anel.push([cx + r * nx, cz + r * nz, nx, nz]);
          }
        }
      }
      return anel;
    });

    const n = aneis[0].length;

    function vert(
      s: number,
      i: number,
      normal: THREE.Vector3,
      u: number,
      v: number
    ): void {
      const q = aneis[s][i];
      pos.push(q[0], secoes[s][0], q[1]);
      nor.push(normal.x, normal.y, normal.z);
      const f = secoes[s][4] ?? 1;
      tons.push(f, f, f);
      uv.push(u, v);
    }

    for (let s = 0; s + 1 < secoes.length; s++) {
      const dy = secoes[s + 1][0] - secoes[s][0];

      for (let i = 0; i < n; i++) {
        const j = (i + 1) % n;
        const q = aneis[s][i];
        const t = aneis[s][j];
        const ex = t[0] - q[0];
        const ez = t[1] - q[1];
        const l = Math.hypot(ex, ez) || 1;

        const normal = (v: number): THREE.Vector3 => {
          const baixo = aneis[s][v];
          const alto = aneis[s + 1][v];
          const nx = k === 0 ? ez / l : baixo[2];
          const nz = k === 0 ? -ex / l : baixo[3];
          const dr = (alto[0] - baixo[0]) * nx + (alto[1] - baixo[1]) * nz;
          return new THREE.Vector3(dy * nx, -dr, dy * nz).normalize();
        };

        const ni = normal(i);
        const nj = normal(j);
        const u0 = i / n;
        const u1 = (i + 1) / n;
        const v0 = s / (secoes.length - 1);
        const v1 = (s + 1) / (secoes.length - 1);

        vert(s, i, ni, u0, v0);
        vert(s + 1, i, ni, u0, v1);
        vert(s, j, nj, u1, v0);

        vert(s, j, nj, u1, v0);
        vert(s + 1, i, ni, u0, v1);
        vert(s + 1, j, nj, u1, v1);
      }
    }

    function tampa(s: number, cima: boolean): void {
      const normal = new THREE.Vector3(0, cima ? 1 : -1, 0);
      const adicionar = (i: number): void => {
        const q = aneis[s][i];
        vert(s, i, normal, 0.5 + q[0] / secoes[s][1], 0.5 - q[1] / secoes[s][2]);
      };
      for (let i = 1; i < n - 1; i++) {
        adicionar(0);
        adicionar(cima ? i + 1 : i);
        adicionar(cima ? i : i + 1);
      }
    }

    if (fundo) tampa(0, false);
    if (topo) tampa(secoes.length - 1, true);

    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(tons, 3));
    this.geometria(g, cor, p, a);
  }

  red(
    cor: Tinta,
    w: number,
    h: number,
    d: number,
    r: number,
    p: Vec,
    a: Vec = ZERO,
    k = 2
  ): void {
    const e = Math.min(r * 0.52, h * 0.31);
    this.perfil(cor, [
      [-h / 2, w - e * 2, d - e * 2, Math.max(0.001, r - e), 0.78],
      [-h / 2 + e, w, d, r, 0.94],
      [h / 2 - e, w, d, r],
      [h / 2, w - e * 2, d - e * 2, Math.max(0.001, r - e), 1.05]
    ], p, k, true, true, a);
  }

  torno(
    cor: Tinta,
    perfil: [number, number, number?][],
    p: Vec,
    lados = 14,
    fundo = true,
    topo = true
  ): void {
    this.perfil(
      cor,
      perfil.map(([y, r, f]): Secao => [y, r * 2, r * 2, 0, f]),
      p, -lados, fundo, topo
    );
  }

  contato(x: number, y: number, z: number, rx: number, rz: number, op = 0.39): void {
    const n = 14;
    const adicionar = (a: number, r: number, alpha: number): void => {
      const p = new THREE.Vector3(
        x + Math.cos(a) * rx * r, y, z + Math.sin(a) * rz * r
      ).applyMatrix4(this.mundo);
      this.sombras.push(p.x, p.y, p.z);
      this.opacidades.push(0.009, 0.008, 0.012, alpha);
    };

    for (let i = 0; i < n; i++) {
      const a = i * PI * 2 / n;
      const b = (i + 1) * PI * 2 / n;
      adicionar(a, 0, op);
      adicionar(b, 1, 0);
      adicionar(a, 1, 0);
    }
  }

  fechar(nome: string): THREE.Group {
    const g = new THREE.Group();
    g.name = nome;

    for (const [material, geos] of this.lotes) {
      const unida = mergeGeometries(geos, false);
      if (!unida) throw new Error(`Geometria incompatível em ${nome}`);
      unida.computeBoundingSphere();

      const m = malha(unida, material);
      if (material.transparent || material === this.aceso) {
        m.castShadow = false;
      }
      g.add(m);
      for (const geo of geos) geo.dispose();
    }

    if (this.sombras.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(this.sombras, 3));
      geo.setAttribute('color', new THREE.Float32BufferAttribute(this.opacidades, 4));

      const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({
        vertexColors: true,
        transparent: true,
        depthWrite: false,
        polygonOffset: true,
        polygonOffsetFactor: -1,
        polygonOffsetUnits: -1
      }));
      m.renderOrder = 1;
      m.name = 'Sombras de contato';
      g.add(m);
    }

    return g;
  }
}

function materialTapete(): Material {
  const mapa = pinta(1536, 1024, c => {
    const w = 1536;
    const h = 1024;

    c.fillStyle = '#292531';
    c.fillRect(0, 0, w, h);

    for (let y = 0; y < h; y += 3) {
      c.fillStyle = y % 2
        ? 'rgba(112,81,74,0.095)'
        : 'rgba(8,14,25,0.12)';
      c.fillRect(0, y, w, 1);
    }

    for (let x = 0; x < w; x += 5) {
      c.fillStyle = 'rgba(139,112,91,0.032)';
      c.fillRect(x, 0, 2, h);
    }

    const borda = (m: number, esp: number, cor: string): void => {
      c.strokeStyle = cor;
      c.lineWidth = esp;
      c.strokeRect(m, m, w - 2 * m, h - 2 * m);
    };

    borda(6, 12, '#1d1b25');
    borda(19, 4, '#50403d');
    borda(30, 2, '#725444');
    borda(60, 45, '#302530');
    borda(87, 4, '#654838');
    borda(98, 3, '#483938');
    borda(108, 1, '#725544');

    const losango = (x: number, y: number, r: number, cor: string): void => {
      c.strokeStyle = cor;
      c.lineWidth = 2;
      c.beginPath();
      c.moveTo(x - r, y);
      c.lineTo(x, y - r * 0.68);
      c.lineTo(x + r, y);
      c.lineTo(x, y + r * 0.68);
      c.closePath();
      c.stroke();
    };

    for (let x = 62; x < w - 40; x += 45) {
      for (const y of [58, h - 58]) {
        losango(x, y, 18, '#614538');
        c.fillStyle = '#735440';
        circulo(c, x, y, 2.5);
      }
    }

    for (let y = 105; y < h - 85; y += 45) {
      for (const x of [58, w - 58]) losango(x, y, 16, '#624537');
    }

    c.save();
    c.beginPath();
    c.rect(112, 112, w - 224, h - 224);
    c.clip();

    for (let j = 0; j < 13; j++) {
      for (let i = 0; i < 15; i++) {
        const x = 112 + i * 104 + (j % 2) * 52;
        const y = 112 + j * 70.7;
        losango(x, y, 51, '#332d36');
        losango(x, y, 8, '#423438');
      }
    }
    c.restore();

    for (const x of [137, w - 137]) {
      for (const y of [137, h - 137]) {
        const sx = x < w / 2 ? 1 : -1;
        const sy = y < h / 2 ? 1 : -1;
        linha(c, [
          [x, y + 105 * sy], [x, y], [x + 105 * sx, y]
        ], 4, '#594036');
        losango(x + 25 * sx, y + 25 * sy, 16, '#62483d');
      }
    }

    const sombra = c.createRadialGradient(765, 500, 20, 765, 500, 730);
    sombra.addColorStop(0, 'rgba(7,8,16,0.34)');
    sombra.addColorStop(0.62, 'rgba(7,8,16,0.12)');
    sombra.addColorStop(1, 'rgba(7,8,16,0)');
    c.fillStyle = sombra;
    c.fillRect(0, 0, w, h);
    pontilhado(c, w, h, 37000, 4700);
  });

  mapa.anisotropy = 4;
  return new THREE.MeshStandardMaterial({
    map: mapa, roughness: 0.98, metalness: 0,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1
  });
}

function materialCouro(): Material {
  const mapa = pinta(1536, 512, c => {
    c.fillStyle = '#243137';
    c.fillRect(0, 0, 1536, 512);

    for (let i = 0; i < 29000; i++) {
      const j = i * 5 + 3400;
      const x = rnd(j) * 1536;
      const y = rnd(j + 1) * 512;
      c.strokeStyle = rnd(j + 2) > 0.5
        ? 'rgba(108,126,122,0.10)'
        : 'rgba(7,12,16,0.17)';
      c.lineWidth = 0.8;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + rnd(j + 3) * 4, y + rnd(j + 4) * 2 - 1);
      c.stroke();
    }

    c.strokeStyle = '#131e22';
    c.lineWidth = 4;
    c.strokeRect(10, 10, 1516, 492);
    c.setLineDash([5, 4]);
    c.lineWidth = 1.5;
    c.strokeStyle = '#74624d';
    c.strokeRect(18, 18, 1500, 476);
    c.setLineDash([]);

    const desgaste = c.createRadialGradient(778, 245, 5, 778, 245, 680);
    desgaste.addColorStop(0, 'rgba(114,116,96,0.085)');
    desgaste.addColorStop(1, 'rgba(114,116,96,0)');
    c.fillStyle = desgaste;
    c.fillRect(0, 0, 1536, 512);
  });

  mapa.anisotropy = 4;
  return new THREE.MeshStandardMaterial({
    map: mapa, roughness: 0.91, metalness: 0
  });
}

function gravura(indice: number): Material {
  const mapa = pinta(768, 960, c => {
    c.fillStyle = indice === 0 ? '#a4967e' : '#27343e';
    c.fillRect(0, 0, 768, 960);

    if (indice === 0) {
      c.fillStyle = '#83483a';
      circulo(c, 474, 315, 197);

      c.fillStyle = '#303941';
      c.beginPath();
      c.moveTo(0, 700);
      c.lineTo(0, 505);
      c.lineTo(380, 290);
      c.lineTo(380, 700);
      c.fill();

      c.fillStyle = '#1d2c33';
      c.fillRect(117, 430, 220, 383);
      c.fillStyle = '#5d635b';
      c.fillRect(337, 430, 83, 383);

      for (let i = 0; i < 7; i++) {
        const y = 469 + i * 43;
        c.fillStyle = i === 2 || i === 5 ? '#b39a68' : '#4c5d5b';
        c.fillRect(145, y, 160, 12);
        c.fillStyle = '#303f42';
        c.fillRect(355, y, 42, 12);
      }

      c.fillStyle = '#4a423e';
      c.fillRect(430, 554, 205, 259);
      c.fillStyle = '#30343a';
      c.fillRect(548, 430, 87, 383);
      c.fillStyle = '#6c392f';
      c.fillRect(0, 797, 768, 29);
      c.fillStyle = '#26343a';
      c.fillRect(0, 826, 768, 134);
      linha(c, [[46, 98], [238, 98]], 5, '#534f49');
      linha(c, [[46, 115], [146, 115]], 3, '#655b50');
    } else {
      c.fillStyle = '#1a2933';
      c.fillRect(44, 46, 680, 868);

      for (let i = 0; i < 12; i++) {
        const r = 284 - i * 17;
        c.strokeStyle = i % 4 === 0 ? '#926a48' : '#476360';
        c.lineWidth = i % 4 === 0 ? 7 : 3;
        c.beginPath();
        c.arc(388, 433, r, -2.75 + i * 0.07, 2.1 + i * 0.07);
        c.stroke();
      }

      c.fillStyle = '#92624a';
      circulo(c, 389, 435, 58);
      c.fillStyle = '#263842';
      circulo(c, 389, 435, 33);

      linha(c, [
        [93, 810], [211, 692], [364, 692], [542, 515], [542, 232],
        [668, 106]
      ], 12, '#a48c67');

      for (const [x, y] of [[211, 692], [364, 692], [542, 515], [542, 232]]) {
        c.fillStyle = '#b9a37a';
        circulo(c, x, y, 16);
        c.fillStyle = '#33434a';
        circulo(c, x, y, 8);
      }

      for (let i = 0; i < 5; i++) {
        c.fillStyle = '#725544';
        c.fillRect(470 + i * 33, 812 - i * 8, 19, 39 + i * 8);
      }
    }

    pontilhado(c, 768, 960, 19000, 8170 + indice * 400);
  });

  return new THREE.MeshStandardMaterial({ map: mapa, roughness: 0.89 });
}

function moldura(
  o: Oficina,
  w: number,
  h: number,
  esp: number,
  z: number,
  tinta: Tinta
): void {
  for (const s of [-1, 1]) {
    o.b(tinta, w, esp, 0.043, [0, s * (h - esp) / 2, z]);
    o.b(tinta, esp, h - esp * 2, 0.043, [s * (w - esp) / 2, 0, z]);
  }
}

function quadro(o: Oficina, indice: number): void {
  o.b(PRETO, 0.98, 1.19, 0.022, [0, 0, 0.019]);
  o.b('#8e806b', 0.928, 1.138, 0.018, [0, 0, 0.038]);
  o.plano(gravura(indice), 0.782, 0.9775, [0, 0, 0.052]);
  moldura(o, 1.02, 1.23, 0.046, 0.052, o.madeiraEscura);
  moldura(o, 0.93, 1.14, 0.009, 0.047, LATAO);
}

function acabamentos(o: Oficina): void {
  const trecho = (largura: number): void => {
    o.b(o.madeiraEscura, largura, 0.119, 0.038, [0, 0.0605, 0.023]);
    o.b('#513e36', largura, 0.018, 0.047, [0, 0.126, 0.028]);
    o.b(PRETO, largura, 0.014, 0.046, [0, 0.012, 0.027]);

    o.b('#242734', largura, 0.108, 0.047, [0, 3.045, 0.027]);
    o.b('#383946', largura, 0.031, 0.074, [0, 3.078, 0.041]);
    o.b('#484651', largura, 0.015, 0.057, [0, 2.993, 0.033]);
  };

  for (const s of [-1, 1]) {
    o.em([s * 4.24, 0, 0.805], [0, -s * H, 0], () => trecho(7.45));
    o.em([s * 2.43, 0, 4.53], [0, PI, 0], () => trecho(3.62));
  }

  o.em([0, 0, -2.92], ZERO, () => trecho(8.38));
  o.b('#272a36', 1.25, 0.108, 0.047, [0, 3.045, 4.503]);
  o.b('#393a45', 1.25, 0.031, 0.074, [0, 3.078, 4.489]);

  // Aro, recessão escura e difusor recuado.
  for (const x of [-2.42, 0, 2.42]) {
    for (const z of [-1.05, 2.63]) {
      o.c('#343744', 0.177, 0.018, [x, 3.086, z], 16);
      o.c(PRETO, 0.151, 0.014, [x, 3.071, z], 16);
      o.c(o.aceso, 0.114, 0.008, [x, 3.061, z], 16);
      for (const dx of [-0.063, 0.063]) {
        o.b('#50505a', 0.009, 0.01, 0.182, [x + dx, 3.053, z]);
      }
    }
  }
}

function paredePorta(o: Oficina): void {
  // O interior da moldura fica livre entre o fundo e o vidro.
  o.em([-1.55, 1.62, 4.53], [0, PI, 0], () => {
    o.b('#252831', 0.965, 0.665, 0.013, [0, 0, 0.012]);
    moldura(o, 1, 0.7, 0.042, 0.043, o.madeiraEscura);
    moldura(o, 0.916, 0.616, 0.008, 0.038, LATAO);

    const vidro = new THREE.MeshStandardMaterial({
      color: '#73828a',
      roughness: 0.49,
      metalness: 0.08,
      transparent: true,
      opacity: 0.105,
      depthWrite: false
    });
    o.plano(vidro, 0.902, 0.602, [0, 0, 0.05]);
  });

  o.em([-0.79, 1.18, 4.53], [0, PI, 0], () => {
    o.red('#252833', 0.105, 0.019, 0.159, 0.01, [0, 0, 0.016], [H, 0, 0], 1);
    o.b('#827e76', 0.087, 0.139, 0.013, [0, 0, 0.031]);
    o.b('#424550', 0.055, 0.084, 0.009, [0, 0, 0.042]);
    o.b('#99958b', 0.046, 0.07, 0.018, [0, 0, 0.054], [-0.12, 0, 0]);
    o.b('#566c67', 0.019, 0.005, 0.005, [0, 0.022, 0.066]);
  });

  o.em([1.22, 0, 4.53], [0, PI, 0], () => {
    o.b(FERRO, 0.12, 0.4, 0.034, [0, 0.685, 0.034]);
    o.b(FERRO, 0.16, 0.037, 0.146, [0, 0.438, 0.104]);

    o.torno('#8e302e', [
      [0.45, 0.077, 0.62],
      [0.466, 0.091, 0.9],
      [0.49, 0.097],
      [0.792, 0.097],
      [0.819, 0.089],
      [0.842, 0.064],
      [0.855, 0.033],
      [0.881, 0.029]
    ], [0, 0, 0.151], 16);

    o.c('#292833', 0.098, 0.026, [0, 0.469, 0.151], 16);
    o.c('#73302e', 0.1, 0.017, [0, 0.763, 0.151], 16);
    o.c(LATAO, 0.032, 0.048, [0, 0.896, 0.151], 10);
    o.b(FERRO, 0.18, 0.019, 0.045, [0.042, 0.928, 0.151], [0, 0, -0.13]);
    o.b('#7f2b2c', 0.154, 0.016, 0.034, [0.045, 0.955, 0.151], [0, 0, 0.08]);

    o.c(ACO, 0.028, 0.018, [-0.031, 0.901, 0.188], 12, [H, 0, 0]);
    o.c('#a9a892', 0.021, 0.008, [-0.031, 0.901, 0.203], 12, [H, 0, 0]);
    o.b('#413d38', 0.003, 0.025, 0.005, [-0.034, 0.904, 0.21], [0, 0, 0.4]);

    o.fio(PRETO, [
      [-0.038, 0.9, 0.147], [-0.143, 0.859, 0.153],
      [-0.146, 0.737, 0.164], [-0.116, 0.585, 0.18]
    ], 0.012, 11, 6);
    o.c(FERRO, 0.018, 0.094, [-0.116, 0.558, 0.18], 8, [0, 0, -0.1], 0.026);

    o.b('#b3a691', 0.102, 0.137, 0.01, [0, 0.64, 0.249]);
    o.b('#83302e', 0.085, 0.025, 0.006, [0, 0.683, 0.258]);
    for (let i = 0; i < 4; i++) {
      o.b('#534b48', 0.072 - (i % 2) * 0.015, 0.005, 0.005,
        [0, 0.653 - i * 0.017, 0.259]);
    }

    o.b('#702e30', 0.222, 0.224, 0.012, [0, 1.31, 0.018]);
    o.b('#b6a48b', 0.055, 0.101, 0.007, [0, 1.3, 0.029]);
    o.b('#b6a48b', 0.087, 0.014, 0.007, [0.012, 1.368, 0.029]);
    o.fio('#b6a48b', [
      [-0.025, 1.352, 0.03], [-0.057, 1.34, 0.03], [-0.058, 1.284, 0.03]
    ], 0.005, 5, 4);
  });
}

function pasta(o: Oficina, x: number, y: number, z: number, i: number): void {
  const cores = ['#354352', '#3c4d55', '#61373a', '#494c52', '#756044', '#2b4143'];
  const h = 0.287 + rnd(i + 111) * 0.018;
  const w = 0.065 + rnd(i + 51) * 0.009;

  o.em([x, y, z], [0, (rnd(i + 86) - 0.5) * 0.055, 0], () => {
    o.b(cores[i % cores.length], w, h, 0.232, [0, h / 2, 0]);
    o.b('#222a32', w * 0.78, 0.011, 0.225, [0, h - 0.006, 0.004]);
    o.b('#b3ab98', w * 0.75, 0.101, 0.006, [0, h * 0.7, 0.119]);
    o.b(i % 3 ? '#6e6a62' : '#824c40', w * 0.55, 0.008, 0.005,
      [0, h * 0.77, 0.125]);
    o.b('#67625b', w * 0.47, 0.005, 0.005, [0, h * 0.66, 0.125]);
    o.c(ACO, 0.014, 0.007, [0, 0.059, 0.12], 8, [H, 0, 0]);
    o.c(SOMBRA, 0.009, 0.005, [0, 0.059, 0.127], 8, [H, 0, 0]);
  });
}

function caixaArquivo(
  o: Oficina,
  x: number,
  y: number,
  z: number,
  i: number,
  w = 0.285
): void {
  const h = 0.198 + 0.013 * (i % 3);

  o.em([x, y, z], [0, (rnd(250 + i) - 0.5) * 0.066, 0], () => {
    o.b(i % 2 ? '#766451' : '#685846', w, h, 0.278, [0, h / 2, 0]);
    o.b('#463e35', w + 0.006, 0.014, 0.285, [0, h - 0.022, 0]);
    o.b(i % 2 ? '#8a7459' : '#816c56', w + 0.014, 0.034, 0.292,
      [0, h + 0.001, 0]);
    o.b('#302d2b', 0.082, 0.025, 0.007, [0, h - 0.056, 0.143]);
    o.b('#aea28d', 0.122, 0.047, 0.008, [-0.029, 0.062, 0.144]);
    o.b('#605951', 0.08, 0.006, 0.005, [-0.042, 0.068, 0.151]);
    o.b('#625749', 0.055, 0.005, 0.005, [-0.054, 0.054, 0.151]);
  });
}

function livros(o: Oficina, x: number, y: number, z: number, n: number, id: number): void {
  const cores = ['#56353a', '#3b4b54', '#795b3d', '#334a42', '#42383e', '#6a4434'];
  let pos = x;

  for (let i = 0; i < n; i++) {
    const j = id + i;
    const w = 0.027 + rnd(j + 340) * 0.024;
    const h = 0.205 + rnd(j + 433) * 0.09;
    const d = 0.157 + rnd(j + 430) * 0.046;
    const inclinacao = i === n - 1 ? -0.115 : 0;

    o.em([pos + w * 0.5, y + Math.abs(inclinacao) * w * 0.5, z + rnd(j) * 0.015],
      [0, 0, inclinacao], () => {
        const cor = cores[j % cores.length];
        o.b(cor, w, h, d, [0, h / 2, 0]);
        o.b('#968a71', w * 0.76, 0.005, d - 0.016, [0, h + 0.002, -0.002]);
        o.b('#9a7e54', w * 0.78, 0.006, 0.005, [0, h * 0.78, d / 2 + 0.003]);
        o.b('#a18763', w * 0.7, 0.012, 0.005, [0, h * 0.61, d / 2 + 0.003]);
        if (i % 3 === 0) {
          o.b('#8c7048', w * 0.77, 0.005, 0.005, [0, 0.031, d / 2 + 0.003]);
        }
      });
    pos += w + 0.005;
  }
}

function trofeu(o: Oficina): void {
  o.red(PRETO, 0.214, 0.047, 0.168, 0.012, [0, 0.0235, 0], ZERO, 1);
  o.b(o.madeiraEscura, 0.176, 0.066, 0.141, [0, 0.076, 0]);
  o.b(LATAO, 0.119, 0.037, 0.007, [0, 0.075, 0.075]);
  o.b('#685439', 0.073, 0.005, 0.004, [0, 0.076, 0.081]);

  o.torno(OURO, [
    [0.109, 0.073, 0.82], [0.12, 0.074], [0.135, 0.046],
    [0.15, 0.025], [0.192, 0.021], [0.211, 0.034],
    [0.224, 0.052], [0.25, 0.074], [0.295, 0.087],
    [0.33, 0.092], [0.339, 0.098], [0.35, 0.098],
    [0.35, 0.089], [0.333, 0.083, 0.65], [0.28, 0.068, 0.42],
    [0.25, 0.042, 0.3]
  ], ZERO, 16, true, false);

  o.c('#725634', 0.043, 0.008, [0, 0.249, 0], 12);

  for (const s of [-1, 1]) {
    o.fio(OURO, [
      [s * 0.082, 0.316, 0],
      [s * 0.132, 0.327, 0],
      [s * 0.142, 0.287, 0],
      [s * 0.117, 0.249, 0],
      [s * 0.061, 0.234, 0]
    ], 0.009, 10, 6);
  }
}

function estante(o: Oficina): void {
  o.em([-4.24, 0, 0.43], [0, H, 0], () => {
    const w = 2.42;

    o.contato(0, 0.005, 0.276, 1.48, 0.49, 0.62);
    o.b(PRETO, 2.258, 0.083, 0.348, [0, 0.045, 0.236]);
    o.b(o.madeiraEscura, 2.37, 0.07, 0.425, [0, 0.113, 0.245]);
    o.b('#362b2b', 2.345, 2.222, 0.034, [0, 1.25, 0.055]);

    for (const s of [-1, 1]) {
      o.b(o.madeira, 0.057, 2.341, 0.414, [s * 1.174, 1.2515, 0.244]);
      o.b(o.madeiraEscura, 0.026, 2.286, 0.022, [s * 1.16, 1.26, 0.459]);
      o.b(o.madeiraEscura, 0.039, 1.77, 0.358, [s * 0.394, 1.522, 0.252]);
    }

    o.red(o.madeira, w + 0.055, 0.064, 0.477, 0.018, [0, 2.439, 0.25], ZERO, 1);
    o.b(LATAO, 2.396, 0.009, 0.017, [0, 2.398, 0.461]);

    for (const y of [0.604, 1.047, 1.492, 1.939]) {
      o.b(o.madeira, 2.31, 0.037, 0.373, [0, y, 0.253]);
      o.b('#674535', 2.306, 0.049, 0.02, [0, y - 0.004, 0.449]);
      o.b('#251d20', 2.28, 0.011, 0.018, [0, y - 0.033, 0.425]);
    }

    for (let i = 0; i < 4; i++) {
      const x = -0.864 + i * 0.576;
      o.b(o.madeiraEscura, 0.566, 0.425, 0.047, [x, 0.367, 0.423]);
      o.b(o.madeira, 0.50, 0.358, 0.014, [x, 0.367, 0.453]);
      const px = x + (i % 2 ? -0.204 : 0.204);
      o.b(FERRO, 0.024, 0.113, 0.021, [px, 0.441, 0.47]);
      o.b(LATAO, 0.012, 0.094, 0.022, [px, 0.441, 0.49]);
    }

    for (let i = 0; i < 7; i++) {
      pasta(o, -1.086 + i * 0.084, 0.623, 0.307 + rnd(i) * 0.012, i);
    }
    caixaArquivo(o, -0.173, 0.623, 0.271, 1);
    caixaArquivo(o, 0.154, 0.623, 0.276, 2);
    livros(o, 0.453, 0.623, 0.313, 11, 79);

    livros(o, -1.101, 1.066, 0.304, 10, 42);
    o.em([0.012, 1.066, 0.283], [0, -0.12, 0], () => trofeu(o));

    for (let i = 0; i < 6; i++) {
      pasta(o, 0.485 + i * 0.089, 1.066, 0.3 + rnd(i + 20) * 0.017, 22 + i);
    }

    caixaArquivo(o, -0.934, 1.511, 0.275, 3, 0.305);
    caixaArquivo(o, -0.588, 1.511, 0.263, 4);
    livros(o, -0.345, 1.511, 0.302, 9, 115);

    for (let i = 0; i < 4; i++) {
      const h = 0.035 + (i % 2) * 0.008;
      o.em([0.794 + rnd(i + 100) * 0.023, 1.515 + i * 0.044, 0.291],
        [0, (rnd(i + 400) - 0.5) * 0.15, 0], () => {
          o.b(i % 2 ? VINHO : PETROLEO, 0.29, h, 0.201, [0, h / 2, 0]);
          o.b('#a3967f', 0.269, h * 0.62, 0.007, [0, h / 2, 0.105]);
        });
    }

    for (let i = 0; i < 5; i++) {
      pasta(o, -1.054 + i * 0.088, 1.958, 0.295 + rnd(i + 33) * 0.023, 33 + i);
    }
    caixaArquivo(o, -0.153, 1.958, 0.271, 6);
    caixaArquivo(o, 0.171, 1.958, 0.257, 5);
    livros(o, 0.46, 1.958, 0.291, 8, 143);
  });
}

function copo(o: Oficina, x: number, y: number, z: number, cheio: boolean): void {
  o.contato(x, y + 0.004, z, 0.073, 0.069, 0.43);
  o.torno('#a6a293', [
    [0, 0.028, 0.67], [0.006, 0.033], [0.082, 0.041],
    [0.089, 0.043], [0.092, 0.04], [0.092, 0.036],
    [0.083, 0.036, 0.72], [0.015, 0.026, 0.42]
  ], [x, y, z], 12, true, false);

  o.c(cheio ? '#38231b' : '#6c675d', cheio ? 0.035 : 0.026,
    0.005, [x, y + (cheio ? 0.074 : 0.015), z], 12);
}

function cafeteira(o: Oficina): void {
  o.contato(0, 0.005, 0, 0.286, 0.255, 0.55);
  o.red(PRETO, 0.357, 0.046, 0.375, 0.027, [0, 0.026, 0]);
  o.red('#323740', 0.326, 0.348, 0.235, 0.043, [0, 0.204, -0.058]);

  o.b('#1d242b', 0.282, 0.204, 0.018, [0, 0.165, 0.066]);
  o.red(ACO, 0.317, 0.048, 0.294, 0.019, [0, 0.357, -0.018], ZERO, 1);
  o.red('#22262d', 0.338, 0.106, 0.31, 0.029, [0, 0.307, -0.003]);
  o.red('#454b53', 0.284, 0.021, 0.216, 0.015, [0, 0.391, -0.049], ZERO, 1);

  o.b(FERRO, 0.291, 0.017, 0.145, [0, 0.054, 0.108]);
  for (let i = 0; i < 7; i++) {
    o.b(ACO, 0.019, 0.009, 0.127, [-0.119 + i * 0.04, 0.066, 0.108]);
  }

  for (const x of [-0.102, 0.102]) {
    o.c(ACO, 0.026, 0.019, [x, 0.309, 0.158], 12, [H, 0, 0]);
    o.c(PRETO, 0.018, 0.018, [x, 0.309, 0.174], 10, [H, 0, 0]);
    o.b('#b9af98', 0.004, 0.013, 0.005, [x, 0.316, 0.186]);
  }

  o.b('#121b1d', 0.102, 0.035, 0.009, [0, 0.312, 0.156]);
  for (const x of [-0.026, 0, 0.026]) {
    o.b('#72937d', 0.014, 0.006, 0.006, [x, 0.313, 0.164]);
  }

  o.c(ACO, 0.053, 0.031, [-0.033, 0.243, 0.113], 12);
  o.c(FERRO, 0.04, 0.019, [-0.033, 0.219, 0.113], 12);
  o.c(ACO, 0.009, 0.033, [-0.033, 0.197, 0.117], 8);
  o.haste(PRETO, [-0.011, 0.233, 0.127], [0.112, 0.223, 0.196], 0.014);

  o.fio(ACO, [
    [0.119, 0.259, 0.096], [0.14, 0.197, 0.131], [0.142, 0.134, 0.175]
  ], 0.007, 7, 5);
  o.c(PRETO, 0.011, 0.04, [0.142, 0.133, 0.175], 8);

  copo(o, -0.033, 0.071, 0.118, true);

  o.fio(PRETO, [
    [-0.125, 0.084, -0.117], [-0.181, 0.031, -0.162],
    [-0.263, 0.012, -0.205], [-0.323, 0.027, -0.215],
    [-0.343, 0.14, -0.219]
  ], 0.005, 9, 5);
}

function aparador(o: Oficina): void {
  o.em([4.24, 0, 3.064], [0, -H, 0], () => {
    o.contato(0, 0.005, 0.333, 1.21, 0.54, 0.58);

    for (const x of [-0.791, 0.791]) {
      for (const z of [0.138, 0.456]) {
        o.c(FERRO, 0.035, 0.15, [x, 0.079, z], 8, ZERO, 0.024);
        o.c(LATAO, 0.027, 0.018, [x, 0.016, z], 8);
      }
    }

    o.b(o.madeiraEscura, 1.792, 0.687, 0.449, [0, 0.477, 0.273]);
    o.b(PRETO, 1.74, 0.644, 0.025, [0, 0.484, 0.507]);

    for (let i = 0; i < 3; i++) {
      const x = (i - 1) * 0.578;
      o.b(o.madeira, 0.565, 0.617, 0.033, [x, 0.487, 0.53]);
      o.b(o.madeiraEscura, 0.503, 0.551, 0.013, [x, 0.487, 0.553]);

      if (i === 1) {
        for (let j = 0; j < 12; j++) {
          o.b(CEREJEIRA, 0.014, 0.526, 0.015, [x - 0.227 + j * 0.041, 0.487, 0.567]);
        }
      }

      o.b(FERRO, 0.148, 0.02, 0.022, [x, 0.713, 0.569]);
      o.b(LATAO, 0.152, 0.012, 0.016, [x, 0.713, 0.588]);
    }

    o.b(LATAO, 1.8, 0.012, 0.474, [0, 0.827, 0.29]);
    o.red('#34363a', 1.865, 0.061, 0.565, 0.022, [0, 0.8635, 0.299]);

    o.em([-0.432, 0.894, 0.306], [0, 0.062, 0], () => cafeteira(o));

    o.red(o.madeiraEscura, 0.547, 0.023, 0.341, 0.023, [0.35, 0.906, 0.297]);
    o.red('#313036', 0.519, 0.011, 0.309, 0.017, [0.35, 0.924, 0.297], ZERO, 1);

    copo(o, 0.211, 0.93, 0.348, false);
    copo(o, 0.351, 0.93, 0.33, false);
    copo(o, 0.262, 0.93, 0.213, false);

    o.torno('#555052', [
      [0, 0.054], [0.009, 0.063], [0.128, 0.063], [0.14, 0.055]
    ], [0.502, 0.93, 0.244], 12);
    o.c(LATAO, 0.064, 0.014, [0.502, 1.077, 0.244], 12);
    o.c('#44352c', 0.016, 0.019, [0.502, 1.092, 0.244], 8);

    o.b('#4e4d50', 0.102, 0.141, 0.019, [-0.757, 1.047, 0.017]);
    for (const y of [1.015, 1.078]) {
      o.c(PRETO, 0.022, 0.012, [-0.757, y, 0.033], 8, [H, 0, 0]);
    }
  });
}

function almofada(
  o: Oficina,
  cor: string,
  w: number,
  h: number,
  d: number,
  r: number,
  p: Vec,
  a: Vec = ZERO
): void {
  o.perfil(cor, [
    [-h * 0.5, w - 0.092, d - 0.092, r * 0.74, 0.61],
    [-h * 0.4, w - 0.034, d - 0.034, r * 0.9, 0.76],
    [-h * 0.2, w - 0.008, d - 0.008, r, 0.92],
    [h * 0.19, w, d, r],
    [h * 0.28, w - 0.006, d - 0.006, r, 0.77],
    [h * 0.31, w + 0.002, d + 0.002, r, 1.06],
    [h * 0.355, w - 0.011, d - 0.011, r, 0.97],
    [h * 0.448, w - 0.066, d - 0.066, r * 0.85, 1.04],
    [h * 0.5, w - 0.147, d - 0.147, r * 0.63, 1.07]
  ], p, 3, true, true, a);
}

function sofa(o: Oficina): void {
  o.em([4.24, 0, 0.271], [0, -H, 0], () => {
    o.contato(0, 0.005, 0.511, 1.32, 0.749, 0.68);

    for (const x of [-0.862, 0.862]) {
      for (const z of [0.209, 0.808]) {
        o.c(o.madeiraEscura, 0.048, 0.144, [x, 0.081, z], 8, ZERO, 0.032);
        o.c(FERRO, 0.033, 0.019, [x, 0.013, z], 8);
      }
    }

    o.red(o.madeiraEscura, 1.975, 0.114, 0.817, 0.055, [0, 0.164, 0.504]);
    o.red('#29262d', 2.025, 0.195, 0.838, 0.092, [0, 0.265, 0.496], ZERO, 3);

    o.b('#543b38', 1.77, 0.027, 0.032, [0, 0.208, 0.915]);
    o.b('#191b22', 1.74, 0.018, 0.017, [0, 0.342, 0.918]);

    o.red('#332c33', 1.966, 0.684, 0.247, 0.092,
      [0, 0.579, 0.172], [-0.104, 0, 0], 3);

    for (const s of [-1, 1]) {
      const x = s * 0.401;

      almofada(o, s < 0 ? '#4a3639' : '#473439',
        0.791, 0.205, 0.684, 0.083,
        [x, 0.424 + s * 0.003, 0.605], [0.015, s * 0.006, 0]);

      almofada(o, s < 0 ? '#4d393b' : '#493639',
        0.792, 0.222, 0.583, 0.092,
        [x, 0.723 + s * 0.006, 0.341], [H - 0.164, s * 0.012, 0]);

      for (const dx of [-0.179, 0.179]) {
        o.c('#33272d', 0.016, 0.009,
          [x + dx, 0.733, 0.453], 8, [H - 0.164, 0, 0]);
      }

      o.perfil('#3a2c32', [
        [0.211, 0.204, 0.783, 0.067, 0.62],
        [0.298, 0.232, 0.835, 0.082, 0.84],
        [0.563, 0.234, 0.848, 0.083],
        [0.617, 0.223, 0.835, 0.086],
        [0.645, 0.19, 0.801, 0.079, 1.06],
        [0.655, 0.133, 0.732, 0.058, 1.1]
      ], [s * 0.919, 0, 0.511], 3);

      o.red('#4d3739', 0.233, 0.066, 0.82, 0.069,
        [s * 0.919, 0.648, 0.523], ZERO, 3);
    }

    almofada(o, '#374649', 0.376, 0.157, 0.365, 0.075,
      [-0.604, 0.635, 0.588], [1.056, -0.324, 0.116]);
  });
}

function luminariaPiso(o: Oficina): void {
  o.em([3.565, 0, 1.837], ZERO, () => {
    o.contato(0, 0.005, 0, 0.336, 0.332, 0.62);
    o.torno(FERRO, [
      [0.005, 0.187, 0.6], [0.014, 0.209],
      [0.033, 0.207], [0.047, 0.178], [0.065, 0.083], [0.078, 0.042]
    ], ZERO, 18);
    o.c(LATAO, 0.036, 0.043, [0, 0.086, 0], 12);
    o.c(FERRO, 0.014, 1.432, [0, 0.811, 0], 10);
    o.c(LATAO, 0.019, 0.086, [0, 1.361, 0], 10);

    o.torno('#74614e', [
      [1.393, 0.264, 0.72], [1.409, 0.268],
      [1.746, 0.171], [1.759, 0.174],
      [1.765, 0.167], [1.75, 0.16, 0.62],
      [1.416, 0.251, 0.7], [1.393, 0.257, 0.82]
    ], ZERO, 24, false, false);

    o.c(o.aceso, 0.244, 0.009, [0, 1.418, 0], 20);
    o.c('#4d4139', 0.269, 0.012, [0, 1.395, 0], 24);
    o.c('#514238', 0.176, 0.012, [0, 1.758, 0], 20);
    o.c(LATAO, 0.03, 0.048, [0, 1.78, 0], 10);

    o.c(LATAO, 0.003, 0.217, [-0.123, 1.329, 0.071], 6);
    o.c('#6b523c', 0.013, 0.035, [-0.123, 1.213, 0.071], 8);

    o.fio(PRETO, [
      [0.142, 0.012, 0.04], [0.301, 0.009, 0.089],
      [0.453, 0.009, 0.019], [0.565, 0.009, 0.137]
    ], 0.005, 9);
  });
}

function planta(o: Oficina): void {
  o.em([3.713, 0, -2.347], [0, 0.38, 0], () => {
    o.contato(0, 0.005, 0, 0.411, 0.406, 0.65);
    o.torno('#3d3d43', [
      [0.006, 0.175, 0.6], [0.024, 0.205, 0.91],
      [0.054, 0.208], [0.066, 0.19], [0.095, 0.186],
      [0.42, 0.241], [0.463, 0.251], [0.478, 0.265],
      [0.507, 0.264], [0.519, 0.253],
      [0.519, 0.232], [0.488, 0.226, 0.65], [0.453, 0.22, 0.5]
    ], ZERO, 20, true, false);
    o.c('#27201c', 0.222, 0.019, [0, 0.457, 0], 18);
    o.c('@77614b', 0.251, 0.014, [0, 0.447, 0], 20);

    for (let i = 0; i < 19; i++) {
      const angulo = i * 2.39996;
      const altura = 0.94 + rnd(1100 + i) * 0.951;
      const alcance = 0.188 + rnd(1120 + i) * 0.233;
      const largura = 0.043 + rnd(1190 + i) * 0.046;
      const queda = 0.095 + rnd(1070 + i) * 0.188;
      const inicio = rnd(1080 + i) * 0.105;
      const curva = (rnd(1010 + i) - 0.5) * 0.146;
      const cores = ['#2b4a39', '#35533d', '#294837', '#394f3b', '#3c5a44'];

      o.em(ZERO, [0, angulo, 0], () => {
        const raiz: Vec = [inicio, 0.461, 0];
        const base: Vec = [alcance * 0.35, altura - 0.26, curva * 0.3];

        o.haste('#40553c', raiz, base, 0.007, 6);

        const pos: number[] = [];
        const cor: number[] = [];
        const bordas: Vec[][] = [];

        for (let j = 0; j <= 6; j++) {
          const t = j / 6;
          const x = base[0] + alcance * t;
          const y = base[1] + 0.47 * Math.sin(t * 1.66) - queda * t * t;
          const z = curva * (0.3 + t);
          const w = largura * Math.pow(Math.sin(PI * t), 0.73);
          const dobra = w * 0.37;

          bordas.push([
            [x - dobra * 0.17, y - dobra, z - w],
            [x, y, z],
            [x + dobra * 0.17, y - dobra * 0.84, z + w]
          ]);
        }

        const add = (v: Vec, f: number): void => {
          pos.push(v[0], v[1], v[2]);
          cor.push(f, f, f);
        };

        for (let j = 0; j < 6; j++) {
          for (let l = 0; l < 2; l++) {
            const a = bordas[j][l];
            const b = bordas[j + 1][l];
            const c = bordas[j][l + 1];
            const d = bordas[j + 1][l + 1];
            const f = l === 0 ? 0.81 : 1.04;

            if (j !== 0) {
              add(a, f); add(c, 1.08); add(b, f);
              add(a, f * 0.71); add(b, f * 0.71); add(c, 0.76);
            }
            if (j !== 5) {
              add(c, 1.08); add(d, f); add(b, f);
              add(c, 0.76); add(b, f * 0.71); add(d, f * 0.71);
            }
          }
        }

        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        geo.setAttribute('color', new THREE.Float32BufferAttribute(cor, 3));
        geo.computeVertexNormals();
        o.geometria(geo, cores[i % cores.length]);
      });
    }
  });
}

function cabideiro(o: Oficina): void {
  o.em([-3.488, 0, 3.809], [0, 0.39, 0], () => {
    o.contato(0, 0.005, 0, 0.436, 0.423, 0.59);

    o.torno(o.madeiraEscura, [
      [0.052, 0.051], [0.123, 0.069], [0.161, 0.051],
      [0.209, 0.034], [1.51, 0.029], [1.543, 0.043],
      [1.585, 0.043], [1.61, 0.03], [1.82, 0.029],
      [1.852, 0.043], [1.88, 0.051], [1.907, 0.034], [1.921, 0.014]
    ], ZERO, 12);

    o.c(LATAO, 0.039, 0.017, [0, 1.617, 0], 12);
    o.c(LATAO, 0.042, 0.026, [0, 0.242, 0], 12);

    for (let i = 0; i < 4; i++) {
      o.em(ZERO, [0, i * H, 0], () => {
        o.haste(o.madeiraEscura, [0, 0.137, 0], [0.28, 0.035, 0], 0.029, 8);
        o.c(FERRO, 0.029, 0.025, [0.277, 0.017, 0], 8);
      });
    }

    for (let i = 0; i < 6; i++) {
      o.em(ZERO, [0, i * PI / 3, 0], () => {
        const y = i % 2 ? 1.56 : 1.703;
        o.fio(o.madeira, [
          [0.016, y, 0], [0.105, y + 0.03, 0],
          [0.191, y + 0.078, 0], [0.218, y + 0.154, 0]
        ], 0.016, 7, 6);
        o.c(LATAO, 0.023, 0.032, [0.218, y + 0.158, 0], 8);
      });
    }

    // Um cachecol esquecido quebra a simetria do cabideiro.
    o.em([0.19, 0, 0.002], [0, 0.17, -0.031], () => {
      o.red('#4a343a', 0.118, 0.747, 0.044, 0.018, [0, 1.404, 0.013], ZERO, 1);
      o.red('#614047', 0.108, 0.586, 0.037, 0.014, [0.025, 1.474, 0.053],
        [0, 0, 0.057], 1);
      for (let i = 0; i < 4; i++) {
        o.b('#8b6751', 0.11, 0.007, 0.007, [0, 1.068 + i * 0.014, 0.039]);
      }
    });
  });
}

export function equipaSala(): THREE.Group {
  const o = new Oficina();

  o.plano(materialTapete(), 4.04, 2.69, [0, 0.001, 0.522], [-H, 0, 0]);

  acabamentos(o);
  estante(o);
  aparador(o);
  sofa(o);
  luminariaPiso(o);
  planta(o);
  cabideiro(o);

  o.em([-4.24, 1.688, 2.665], [0, H, 0], () => quadro(o, 0));
  o.em([4.24, 1.825, 0.278], [0, -H, 0], () => quadro(o, 1));

  paredePorta(o);
  return o.fechar('Escritório das chefes');
}

function tampo(o: Oficina): void {
  // O último anel deixa um encaixe real para o couro.
  o.perfil(o.madeira, [
    [0.716, 2.715, 0.87, 0.044],
    [0.726, 2.75, 0.9, 0.05],
    [0.739, 2.758, 0.908, 0.051],
    [0.748, 2.785, 0.935, 0.057],
    [0.763, 2.8, 0.95, 0.063],
    [0.782, 2.8, 0.95, 0.063],
    [0.798, 2.793, 0.943, 0.061],
    [0.807, 2.781, 0.931, 0.055],
    [0.81, 2.765, 0.915, 0.051],
    [0.81, 2.377, 0.745, 0.042],
    [0.809, 2.377, 0.745, 0.042]
  ], [0, 0, 0.5], 4, true, false);

  o.perfil(LATAO, [
    [0.741, 2.771, 0.921, 0.055, 0.85],
    [0.745, 2.788, 0.938, 0.058],
    [0.75, 2.791, 0.941, 0.059]
  ], [0, 0, 0.5], 3, false, false);

  o.perfil(o.madeiraEscura, [
    [0.689, 2.613, 0.815, 0.03],
    [0.702, 2.65, 0.845, 0.037],
    [0.716, 2.699, 0.866, 0.044]
  ], [0, 0, 0.5], 2);

  o.perfil(materialCouro(), [
    [0.809, 2.377, 0.745, 0.042],
    [0.81, 2.377, 0.745, 0.042]
  ], [0, 0, 0.5], 4, false, true);
}

function painelFrente(o: Oficina): void {
  o.b(o.madeiraEscura, 2.58, 0.555, 0.048, [0, 0.415, 0.896]);

  for (const y of [0.168, 0.663]) {
    o.b(o.madeira, 2.584, 0.058, 0.036, [0, y, 0.933]);
    o.b('#77503d', 2.565, 0.012, 0.015, [0, y + (y < 0.4 ? 0.035 : -0.035), 0.951]);
  }

  for (const x of [-1.244, -0.444, 0.444, 1.244]) {
    o.b(o.madeira, 0.076, 0.459, 0.035, [x, 0.415, 0.933]);
    o.b(o.madeiraEscura, 0.031, 0.422, 0.014, [x, 0.415, 0.955]);
    o.b(LATAO, 0.009, 0.384, 0.007, [x, 0.415, 0.965]);
  }

  for (const x of [-0.844, 0, 0.844]) {
    const w = x === 0 ? 0.792 : 0.704;

    o.em([x, 0.415, 0.92], [H, 0, 0], () => {
      o.perfil(o.madeira, [
        [0.004, w, 0.399, 0.018],
        [0.012, w - 0.013, 0.386, 0.016],
        [0.021, w - 0.025, 0.374, 0.014],
        [0.027, w - 0.049, 0.35, 0.012],
        [0.029, w - 0.077, 0.322, 0.011],
        [0.019, w - 0.091, 0.308, 0.009],
        [0.018, w - 0.117, 0.282, 0.008],
        [0.03, w - 0.15, 0.249, 0.006]
      ], ZERO, 1);
    });
  }

  o.b(LATAO, 2.492, 0.009, 0.012, [0, 0.142, 0.949]);
  o.b(o.madeiraEscura, 2.49, 0.038, 0.059, [0, 0.119, 0.9]);
}

function gaveteiro(o: Oficina, lado: number): void {
  const x = lado * 1.026;

  o.contato(x, 0.006, 0.487, 0.448, 0.614, 0.64);

  o.b(PRETO, 0.441, 0.078, 0.664, [x, 0.045, 0.49]);
  o.b(o.madeiraEscura, 0.49, 0.042, 0.721, [x, 0.098, 0.492]);
  o.b(o.madeira, 0.523, 0.586, 0.77, [x, 0.409, 0.491]);

  for (const s of [-1, 1]) {
    const xx = x + s * 0.246;
    o.b(o.madeiraEscura, 0.038, 0.603, 0.806, [xx, 0.402, 0.484]);
    o.b('#825740', 0.013, 0.56, 0.018, [xx, 0.406, 0.072]);
  }

  o.b(SOMBRA, 0.456, 0.586, 0.03, [x, 0.408, 0.09]);

  const gavetas: [number, number][] = [
    [0.219, 0.192], [0.412, 0.173], [0.601, 0.182]
  ];

  for (let i = 0; i < gavetas.length; i++) {
    const [y, h] = gavetas[i];
    const z = 0.071 - (i === 1 && lado < 0 ? 0.012 : 0);

    o.red(o.madeira, 0.438, 0.032, h, 0.01, [x, y, z], [-H, 0, 0], 1);
    o.b(o.madeiraEscura, 0.385, h - 0.045, 0.012, [x, y, z - 0.022]);

    for (const s of [-1, 1]) {
      o.c(LATAO, 0.014, 0.032, [x + s * 0.071, y + 0.018, z - 0.043],
        8, [H, 0, 0]);
    }
    o.haste(LATAO, [x - 0.081, y + 0.018, z - 0.06],
      [x + 0.081, y + 0.018, z - 0.06], 0.008, 8);

    if (i === 2) {
      o.c(LATAO, 0.013, 0.007, [x, y - 0.032, z - 0.032], 10, [H, 0, 0]);
      o.b(PRETO, 0.004, 0.013, 0.005, [x, y - 0.033, z - 0.039]);
    }
  }

  for (const s of [-1, 1]) {
    const px = x + s * 0.174;
    for (const z of [0.227, 0.747]) {
      o.c(FERRO, 0.036, 0.025, [px, 0.016, z], 8);
    }
  }
}

function luminariaMesa(o: Oficina): void {
  o.contato(0, 0.004, 0, 0.087, 0.167, 0.58);

  o.perfil(FERRO, [
    [0, 0.138, 0.218, 0.051, 0.66],
    [0.008, 0.152, 0.232, 0.057],
    [0.022, 0.15, 0.23, 0.057],
    [0.035, 0.119, 0.196, 0.045],
    [0.042, 0.091, 0.151, 0.039]
  ], ZERO, 3);

  o.c(LATAO, 0.038, 0.022, [0, 0.05, -0.017], 12);
  o.torno(LATAO, [
    [0.057, 0.027], [0.075, 0.031], [0.091, 0.019],
    [0.117, 0.013], [0.288, 0.012], [0.304, 0.021], [0.323, 0.021]
  ], [0, 0, -0.017], 12);

  for (const s of [-1, 1]) {
    o.fio(LATAO, [
      [0, 0.298, -0.017],
      [0, 0.322, s * 0.095],
      [0, 0.351, s * 0.145],
      [0, 0.405, s * 0.151]
    ], 0.008, 8, 6);

    o.c(OURO, 0.016, 0.022, [0, 0.41, s * 0.151], 10, [H, 0, 0]);
  }

  // Cúpula de esmalte verde, com a abertura voltada ao tampo.
  o.em([0, 0.411, 0], [0, 0, -0.125], () => {
    o.perfil('#205048', [
      [-0.052, 0.159, 0.278, 0.047, 0.72],
      [-0.046, 0.165, 0.285, 0.049],
      [-0.031, 0.163, 0.285, 0.05],
      [0.008, 0.149, 0.277, 0.054],
      [0.038, 0.117, 0.258, 0.055],
      [0.059, 0.071, 0.221, 0.033],
      [0.065, 0.034, 0.176, 0.016]
    ], ZERO, 3, false, true);

    o.perfil(LATAO, [
      [-0.057, 0.161, 0.28, 0.048],
      [-0.05, 0.167, 0.287, 0.05]
    ], ZERO, 3, false, false);

    o.red(o.aceso, 0.142, 0.012, 0.259, 0.038, [0, -0.047, 0], ZERO, 2);
  });

  o.c(LATAO, 0.0025, 0.127, [-0.049, 0.287, -0.093], 6);
  o.c(OURO, 0.007, 0.019, [-0.049, 0.217, -0.093], 8);

  o.c(PRETO, 0.012, 0.014, [0, 0.04, 0.071], 8);
  o.c(LATAO, 0.007, 0.016, [0, 0.052, 0.071], 8);
}

function portaCanetas(o: Oficina): void {
  o.contato(0, 0.004, 0, 0.079, 0.079, 0.58);

  o.torno('#30373b', [
    [0, 0.046, 0.6], [0.008, 0.053],
    [0.107, 0.054], [0.115, 0.056],
    [0.12, 0.052], [0.12, 0.046],
    [0.111, 0.044, 0.56], [0.022, 0.043, 0.36]
  ], ZERO, 14, true, false);

  o.c(PRETO, 0.043, 0.009, [0, 0.024, 0], 12);
  o.c(LATAO, 0.056, 0.009, [0, 0.108, 0], 14);
  o.c(FERRO, 0.054, 0.009, [0, 0.012, 0], 14);

  const cores = ['#65383b', '#243a4a', '#b38344', '#23252d', '#6f716a'];

  for (let i = 0; i < 5; i++) {
    const a = i * 2.32;
    const x = Math.cos(a) * 0.024;
    const z = Math.sin(a) * 0.026;
    const h = 0.159 + rnd(940 + i) * 0.049;

    o.em([x, 0.037, z], [Math.sin(a) * 0.12, 0, -Math.cos(a) * 0.12], () => {
      o.c(cores[i], 0.0052, h, [0, h / 2, 0], 7);
      if (i === 2) {
        o.c('#bca586', 0.0007, 0.017, [0, h + 0.0085, 0], 7, ZERO, 0.0052);
      } else {
        o.c(i % 2 ? ACO : LATAO, 0.006, 0.014, [0, h - 0.012, 0], 7);
        o.c(PRETO, 0.0042, 0.009, [0, h + 0.0045, 0], 7);
      }
    });
  }
}

function telefone(o: Oficina): void {
  o.contato(0, 0.004, 0, 0.091, 0.164, 0.61);

  o.red(PRETO, 0.155, 0.032, 0.245, 0.021, [0, 0.018, 0]);
  o.red('#333842', 0.151, 0.043, 0.229, 0.019,
    [0, 0.048, 0.001], [-0.105, 0, 0]);

  o.em([0, 0.071, 0.001], [-0.105, 0, 0], () => {
    o.b('#141e25', 0.077, 0.009, 0.046, [0.024, 0.003, 0.069]);
    o.b('#516862', 0.065, 0.006, 0.032, [0.024, 0.011, 0.069]);
    o.b('#253933', 0.043, 0.004, 0.005, [0.022, 0.017, 0.073]);

    for (let j = 0; j < 4; j++) {
      for (let i = 0; i < 3; i++) {
        o.b(j === 3 && i === 2 ? '#7c4442' : '#676c70',
          0.017, 0.009, 0.015,
          [0.003 + i * 0.022, 0.009, 0.022 - j * 0.026]);
      }
    }

    for (const z of [-0.084, 0.084]) {
      o.red('#191d24', 0.051, 0.023, 0.053, 0.011,
        [-0.044, 0.011, z], ZERO, 1);
    }

    o.red('#252832', 0.036, 0.031, 0.176, 0.014,
      [-0.044, 0.046, 0.001], ZERO, 2);

    for (const s of [-1, 1]) {
      o.red('#21252c', 0.054, 0.044, 0.061, 0.018,
        [-0.044, 0.039, s * 0.086], [s * 0.135, 0, 0], 2);
      o.b('#393d44', 0.038, 0.006, 0.009, [-0.044, 0.062, s * 0.089]);
    }
  });

  const cabo: Vec[] = [[-0.049, 0.074, -0.106], [-0.059, 0.027, -0.137]];

  for (let i = 0; i <= 24; i++) {
    const angulo = i * PI / 2;
    cabo.push([
      -0.056 + i * 0.0032,
      0.013 + Math.cos(angulo) * 0.005,
      -0.141 + Math.sin(angulo) * 0.009
    ]);
  }
  cabo.push([0.037, 0.012, -0.134], [0.037, 0.023, -0.111]);
  o.fio(PRETO, cabo, 0.0026, 33, 4);
}

function bandeja(o: Oficina): void {
  o.contato(0, 0.004, 0, 0.093, 0.209, 0.5);
  o.red(o.madeiraEscura, 0.158, 0.018, 0.351, 0.014, [0, 0.01, 0], ZERO, 2);

  for (const s of [-1, 1]) {
    o.b('#493935', 0.009, 0.04, 0.331, [s * 0.074, 0.031, 0.004]);
    o.b(LATAO, 0.006, 0.007, 0.327, [s * 0.074, 0.054, 0.004]);
  }

  o.b(o.madeira, 0.147, 0.048, 0.012, [0, 0.033, 0.169]);
  o.b(FERRO, 0.078, 0.018, 0.014, [0, 0.021, -0.173]);

  for (let i = 0; i < 3; i++) {
    const y = 0.022 + i * 0.005;
    o.em([(rnd(812 + i) - 0.5) * 0.009, y, -0.012 + i * 0.008],
      [0, (rnd(722 + i) - 0.5) * 0.049, 0], () => {
        o.b(i === 0 ? '#82714e' : i === 1 ? '#a69d8b' : PAPEL,
          0.126, 0.004, 0.281, ZERO);

        if (i === 2) {
          o.b('#666765', 0.068, 0.002, 0.009, [-0.017, 0.005, 0.109]);
          for (let j = 0; j < 7; j++) {
            const w = 0.074 + rnd(670 + j) * 0.026;
            o.b('#8b887e', w, 0.002, 0.003, [-0.05 + w / 2, 0.005, 0.08 - j * 0.014]);
          }
          o.b('#80524b', 0.034, 0.002, 0.014, [0.031, 0.005, -0.094],
            [0, -0.11, 0]);
        }
      });
  }
}

export function mesaChefe(): THREE.Group {
  const o = new Oficina();

  tampo(o);
  painelFrente(o);
  gaveteiro(o, -1);
  gaveteiro(o, 1);

  o.b(o.madeiraEscura, 1.534, 0.078, 0.062, [0, 0.663, 0.152]);
  o.b('#674334', 1.52, 0.014, 0.022, [0, 0.627, 0.113]);

  // A faixa de trabalho central permanece completamente desocupada.
  o.em([-1.31, 0.81, 0.696], ZERO, () => luminariaMesa(o));
  o.em([-1.31, 0.81, 0.295], ZERO, () => portaCanetas(o));
  o.em([1.31, 0.81, 0.273], ZERO, () => telefone(o));
  o.em([1.31, 0.81, 0.699], ZERO, () => bandeja(o));

  return o.fechar('Mesa de diretoria');
}
