// torres.ts
import * as THREE from 'three';
import { COR, MARCAS, pinta, rnd, suave } from './base';
import type { Marca, Vec } from './base';

const ANDAR = 2.25;
const ANDARES_MAPA = 16;
const ALTURA_MAPA = ANDAR * ANDARES_MAPA;
const SAGUAO = 4.5;
const COROA = 4.65;
const MAX_LAJES = 36;
const N_CACOS = 144;
const PI2 = Math.PI * 2;

type Valores = {
  base: number;
  fatia?: number;
  solta?: number;
  brilho?: number;
};

type Cor = THREE.Color;
type Ponto = [number, number];

const cor = (s: string): Cor => new THREE.Color(s);
const tom = (c: Cor, f: number): Cor => c.clone().multiplyScalar(f);
const mistura = (a: Cor, b: Cor, f: number): Cor => a.clone().lerp(b, f);

function limite(x: number, a = 0, b = 1): number {
  return Math.max(a, Math.min(b, x));
}

function acesa(q: Marca): Cor {
  const c = cor(COR[q]);
  return c.multiplyScalar(1 / Math.max(c.r, c.g, c.b));
}

const PRETO = cor('#080d18');
const FUNDO = cor('#101b2a');
const VIDRO = cor('#182c40');
const ACO = cor('#536477');
const ALUMINIO = cor('#84909b');
const CINZA = cor('#344456');
const SOMBRA = cor('#080c13');
const QUENTE = cor('#bd9565');
const DOURADO = cor('#ffad39');
const BRANCO = cor('#b6b4a7');
const UNITARIA = new THREE.Color(1, 1, 1);

function material(mapa?: THREE.Texture): THREE.MeshBasicMaterial {
  return new THREE.MeshBasicMaterial({
    color: 0xffffff,
    vertexColors: true,
    fog: false,
    map: mapa ?? null,
    side: THREE.FrontSide
  });
}

function intensidade(m: THREE.MeshBasicMaterial, f: number): void {
  m.color.setScalar(limite(f, 0, 1.4));
}

function octogono(r: number, ch: number): Ponto[] {
  const a = r - ch;
  return [
    [-a, r], [a, r],
    [r, a], [r, -a],
    [a, -r], [-a, -r],
    [-r, -a], [-r, a]
  ];
}

// Geometria indexada com iluminação e oclusão pintadas nos vértices.
class Pecas {
  readonly pos: number[] = [];
  readonly cores: number[] = [];
  readonly indices: number[] = [];

  private cs = 1;
  private sn = 0;

  gira(a: number): void {
    this.cs = Math.cos(a);
    this.sn = Math.sin(a);
  }

  private vert(p: Vec, c: Cor): number {
    const n = this.pos.length / 3;
    this.pos.push(
      p[0] * this.cs + p[2] * this.sn,
      p[1],
      p[2] * this.cs - p[0] * this.sn
    );
    this.cores.push(c.r, c.g, c.b);
    return n;
  }

  tri(a: Vec, b: Vec, c: Vec, tinta: Cor): void {
    this.indices.push(
      this.vert(a, tinta),
      this.vert(b, tinta),
      this.vert(c, tinta)
    );
  }

  face(
    a: Vec, b: Vec, c: Vec, d: Vec,
    baixo: Cor, alto: Cor = baixo
  ): void {
    const i = this.vert(a, baixo);
    this.vert(b, baixo);
    this.vert(c, alto);
    this.vert(d, alto);
    this.indices.push(i, i + 1, i + 2, i, i + 2, i + 3);
  }

  faixa(
    r0: number, ch0: number, y0: number,
    r1: number, ch1: number, y1: number,
    tinta: Cor, luz: Cor = tinta
  ): void {
    const a = octogono(r0, ch0);
    const b = octogono(r1, ch1);

    for (let i = 0; i < 8; i++) {
      const j = (i + 1) % 8;
      const p = a[i]!;
      const q = a[j]!;
      const u = b[j]!;
      const v = b[i]!;
      const f = i % 2 === 0 ? 1 : 0.79;

      this.face(
        [p[0], y0, p[1]],
        [q[0], y0, q[1]],
        [u[0], y1, u[1]],
        [v[0], y1, v[1]],
        tom(tinta, f), tom(luz, f)
      );
    }
  }

  tampa(
    r: number, ch: number, y: number,
    tinta: Cor, direcao = 1
  ): void {
    const a = octogono(r, ch);

    for (let i = 0; i < 8; i++) {
      const p = a[i]!;
      const q = a[(i + 1) % 8]!;
      const u: Vec = [p[0], y, p[1]];
      const v: Vec = [q[0], y, q[1]];

      if (direcao > 0) this.tri([0, y, 0], u, v, tinta);
      else this.tri([0, y, 0], v, u, tinta);
    }
  }

  bloco(
    r: number, ch: number,
    y0: number, y1: number,
    parede: Cor, teto: Cor, piso: Cor = SOMBRA
  ): void {
    this.faixa(r, ch, y0, r, ch, y1, tom(parede, 0.72), parede);
    this.tampa(r, ch, y1, teto);
    this.tampa(r, ch, y0, piso, -1);
  }

  caixa(
    x: number, y: number, z: number,
    largura: number, altura: number, fundo: number,
    tinta: Cor, topo?: Cor
  ): void {
    const a = x - largura * 0.5;
    const b = x + largura * 0.5;
    const c = y - altura * 0.5;
    const d = y + altura * 0.5;
    const e = z - fundo * 0.5;
    const f = z + fundo * 0.5;

    const escura = tom(tinta, 0.69);
    const lado = tom(tinta, 0.78);
    const inferior = tom(tinta, 0.34);
    const superior = topo ?? tinta;

    this.face([a,c,f], [b,c,f], [b,d,f], [a,d,f], escura, tinta);
    this.face([b,c,e], [a,c,e], [a,d,e], [b,d,e], escura, tinta);
    this.face([b,c,f], [b,c,e], [b,d,e], [b,d,f], escura, lado);
    this.face([a,c,e], [a,c,f], [a,d,f], [a,d,e], escura, lado);
    this.face([a,d,f], [b,d,f], [b,d,e], [a,d,e], superior);
    this.face([a,c,e], [b,c,e], [b,c,f], [a,c,f], inferior);
  }

  tubo(
    x: number, z: number, y0: number, y1: number,
    r0: number, r1: number, tinta: Cor, lados = 10
  ): void {
    for (let i = 0; i < lados; i++) {
      const a = PI2 * i / lados;
      const b = PI2 * (i + 1) / lados;

      const p: Vec = [x + Math.sin(a) * r0, y0, z + Math.cos(a) * r0];
      const q: Vec = [x + Math.sin(b) * r0, y0, z + Math.cos(b) * r0];
      const u: Vec = [x + Math.sin(b) * r1, y1, z + Math.cos(b) * r1];
      const v: Vec = [x + Math.sin(a) * r1, y1, z + Math.cos(a) * r1];

      const f = 0.72 + 0.28 * Math.cos(a - 0.65);
      this.face(p, q, u, v, tom(tinta, f), tinta);
      this.tri([x, y1, z], v, u, tinta);
      this.tri([x, y0, z], q, p, tom(tinta, 0.4));
    }
  }

  haste(a: Vec, b: Vec, raio: number, tinta: Cor): void {
    const inicio = new THREE.Vector3(...a);
    const fim = new THREE.Vector3(...b);
    const eixo = fim.clone().sub(inicio).normalize();

    const ref = Math.abs(eixo.y) > 0.9
      ? new THREE.Vector3(1, 0, 0)
      : new THREE.Vector3(0, 1, 0);

    const u = new THREE.Vector3().crossVectors(eixo, ref).normalize();
    const v = new THREE.Vector3().crossVectors(eixo, u).normalize();

    const ponto = (p: THREE.Vector3, ang: number): Vec => {
      const t = p.clone()
        .addScaledVector(u, raio * Math.cos(ang))
        .addScaledVector(v, raio * Math.sin(ang));
      return [t.x, t.y, t.z];
    };

    for (let i = 0; i < 4; i++) {
      const t = i * Math.PI / 2;
      const s = t + Math.PI / 2;
      const p = ponto(inicio, t);
      const q = ponto(inicio, s);
      const r = ponto(fim, s);
      const w = ponto(fim, t);

      this.face(p, q, r, w, tom(tinta, 0.52), tinta);
      this.tri(b, w, r, tinta);
    }
  }

  geometria(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.cores, 3));
    g.setIndex(this.indices);
    g.computeBoundingSphere();
    return g;
  }
}

function objeto(
  p: Pecas, m: THREE.MeshBasicMaterial, nome: string
): THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial> {
  const mesh = new THREE.Mesh(p.geometria(), m);
  mesh.name = nome;
  return mesh;
}

// Um módulo cobre dezesseis andares e uma face inteira.
function mapaVidro(q: Marca): THREE.CanvasTexture {
  const semente = q === 'opus' ? 1300 : q === 'astra' ? 3700 : 6100;
  const luz = '#' + acesa(q).getHexString();

  const tx = pinta(1024, 3072, c => {
    const ret = (
      x: number, y: number, w: number, h: number,
      tinta: string, op = 1
    ): void => {
      c.globalAlpha = op;
      c.fillStyle = tinta;
      c.fillRect(x, y, w, h);
      c.globalAlpha = 1;
    };

    ret(0, 0, 1024, 3072, '#0a1421');

    for (let j = 0; j < ANDARES_MAPA; j++) {
      const y = j * 192;
      const andar = semente + j * 211;
      const ocupado = rnd(andar + 1);
      const faixaAcesa = rnd(andar + 2) > 0.76;

      ret(0, y, 864, 192, '#101e2e');

      for (let i = 0; i < 8; i++) {
        const k = andar + 9 + i * 19;
        const x = i * 108;
        const ocupacao = rnd(k);

        const reflexo = c.createLinearGradient(x, y, x + 44, y + 165);
        reflexo.addColorStop(0, '#0b1423');
        reflexo.addColorStop(0.42, '#20394f');
        reflexo.addColorStop(0.75, '#14283b');
        reflexo.addColorStop(1, '#0a1725');

        c.fillStyle = reflexo;
        c.fillRect(x + 3, y + 9, 102, 167);

        ret(x + 5, y + 24, 98, 135, '#030a14', 0.22 + rnd(k + 1) * 0.38);

        const acende = faixaAcesa || ocupacao > 0.30 + ocupado * 0.16;
        const energia = acende
          ? 0.30 + 0.61 * Math.pow(rnd(k + 2), 1.15)
          : 0.045 + 0.11 * rnd(k + 2);

        const altura = rnd(k + 3) > 0.84 ? 92 : 126;
        const topo = y + 22;

        const interior = c.createLinearGradient(0, topo, 0, topo + altura);
        interior.addColorStop(0, luz);
        interior.addColorStop(0.45, luz);
        interior.addColorStop(1, '#152837');

        c.globalAlpha = energia;
        c.fillStyle = interior;
        c.fillRect(x + 9, topo, 91, altura);
        c.globalAlpha = 1;

        if (acende) {
          ret(x + 11, topo + 4, 87, 6, luz, 0.43 + rnd(k + 4) * 0.42);
          ret(x + 13, topo + 12, 82, 3, '#c5b9a8', 0.15);

          if (rnd(k + 5) > 0.68) {
            const persiana = 28 + Math.floor(rnd(k + 6) * 66);
            ret(x + 9, topo, 91, persiana, '#10212c', 0.35);

            for (let t = 4; t < persiana; t += 7) {
              ret(x + 10, topo + t, 89, 2, '#0a1723', 0.46);
            }
          }

          if (rnd(k + 7) > 0.40) {
            const mesa = x + 14 + Math.floor(rnd(k + 8) * 26);
            ret(mesa, y + 120, 48, 8, '#101a24', 0.65);
            ret(mesa + 4, y + 104, 18, 16, '#14202c', 0.55);
            ret(mesa + 5, y + 105, 16, 3, luz, 0.36);
            ret(mesa + 35, y + 128, 4, 15, '#0a131d', 0.6);
          }

          if (rnd(k + 9) > 0.85) {
            ret(x + 66, topo + 8, 4, 111, '#152632', 0.54);
          }
        }

        // Reflexos oblíquos presos ao vidro.
        c.save();
        c.beginPath();
        c.rect(x + 7, y + 14, 95, 145);
        c.clip();

        const dx = rnd(k + 10) * 75;
        c.globalAlpha = 0.055 + rnd(k + 11) * 0.09;
        c.fillStyle = '#9ab6c7';
        c.beginPath();
        c.moveTo(x - 56 + dx, y + 162);
        c.lineTo(x + 6 + dx, y + 162);
        c.lineTo(x + 85 + dx, y + 12);
        c.lineTo(x + 51 + dx, y + 12);
        c.closePath();
        c.fill();
        c.restore();

        ret(x, y + 8, 6, 167, '#080f1c');
        ret(x + 6, y + 8, 2, 166, '#647686', 0.58);
        ret(x + 101, y + 9, 4, 166, '#05101b', 0.88);
        ret(x + 9, y + 149, 91, 6, '#0a1421', 0.85);
        ret(x + 8, y + 156, 93, 3, '#516070', 0.57);

        if (i === 1 || i === 5) {
          ret(x + 44, y + 14, 3, 135, '#0a1723', 0.55);
        }
      }

      ret(0, y, 864, 10, '#050c16');
      ret(0, y + 10, 864, 3, '#78838e', 0.62);
      ret(0, y + 163, 864, 14, '#1b2a3b');
      ret(0, y + 166, 864, 3, '#435367');
      ret(0, y + 177, 864, 15, '#080e18');

      if (j % 4 === 1) {
        ret(0, y + 169, 864, 4, luz, 0.37);
      }
    }

    // O último trecho do mapa reveste os chanfros.
    ret(864, 0, 160, 3072, '#0c1521');
    ret(870, 0, 8, 3072, '#607285');
    ret(878, 0, 12, 3072, '#243748');
    ret(890, 0, 12, 3072, '#080f1a');
    ret(902, 0, 85, 3072, luz, 0.15);
    ret(913, 0, 63, 3072, luz, 0.28);
    ret(924, 0, 41, 3072, luz, 0.50);
    ret(933, 0, 23, 3072, luz);
    ret(987, 0, 12, 3072, '#080f1a');
    ret(999, 0, 12, 3072, '#243748');
    ret(1011, 0, 7, 3072, '#607285');

    for (let j = 0; j < ANDARES_MAPA; j++) {
      const y = j * 192;
      ret(866, y, 34, 10, '#080e18');
      ret(989, y, 33, 10, '#080e18');
      ret(868, y + 11, 28, 3, '#84929a', 0.52);
      ret(992, y + 11, 28, 3, '#84929a', 0.52);
    }
  }, true);

  tx.wrapS = THREE.ClampToEdgeWrapping;
  tx.wrapT = THREE.RepeatWrapping;
  tx.minFilter = THREE.LinearMipmapLinearFilter;
  tx.magFilter = THREE.LinearFilter;
  tx.generateMipmaps = true;
  tx.needsUpdate = true;
  return tx;
}

function geometriaLaje(q: Marca): THREE.BufferGeometry {
  const p = new Pecas();
  const borda = mistura(ACO, acesa(q), 0.085);

  p.faixa(6.23, 1.12, -0.105, 6.42, 1.39, -0.105, SOMBRA);
  p.faixa(6.42, 1.39, -0.105, 6.48, 1.46, -0.045, PRETO, CINZA);
  p.faixa(6.48, 1.46, -0.045, 6.48, 1.46, 0.043, CINZA, borda);
  p.faixa(6.48, 1.46, 0.043, 6.41, 1.38, 0.098, borda, ACO);
  p.faixa(6.41, 1.38, 0.098, 6.23, 1.12, 0.098, ACO, FUNDO);

  return p.geometria();
}

class Fachada {
  readonly vidro: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;
  readonly lajes: THREE.InstancedMesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;

  private readonly uv: THREE.BufferAttribute;
  private readonly fases: number[] = [];
  private readonly matriz = new THREE.Matrix4();

  constructor(
    pai: THREE.Group,
    mapa: THREE.Texture,
    laje: THREE.BufferGeometry,
    estrutura: THREE.MeshBasicMaterial
  ) {
    const p = new Pecas();
    const coordenadas: number[] = [];

    const trecho = (
      x0: number, z0: number, x1: number, z1: number,
      u0: number, u1: number, fase: number, tinta: Cor
    ): void => {
      p.face(
        [x0, 0, z0], [x1, 0, z1],
        [x1, 1, z1], [x0, 1, z0],
        tinta
      );

      coordenadas.push(
        u0 / 1024, 0, u1 / 1024, 0,
        u1 / 1024, 1, u0 / 1024, 1
      );

      this.fases.push(fase, fase, fase, fase);
    };

    const perfil: [number, number, number][] = [
      [0, 0, 866],
      [0.17, 0, 889],
      [0.27, 0.035, 901],
      [0.36, 0.125, 914],
      [0.48, 0.16, 932],
      [0.66, 0.16, 957],
      [0.78, 0.125, 975],
      [0.87, 0.035, 988],
      [0.97, 0, 1001],
      [1.14, 0, 1021]
    ];

    for (let lado = 0; lado < 4; lado++) {
      p.gira(lado * Math.PI / 2);
      const fase = [0, 5, 11, 8][lado]! / ANDARES_MAPA;
      const sombra = lado % 2 === 0 ? UNITARIA : tom(UNITARIA, 0.83);

      trecho(-5.14, 6.28, 5.14, 6.28, 2, 862, fase, sombra);

      for (let i = 0; i < perfil.length - 1; i++) {
        const a = perfil[i]!;
        const b = perfil[i + 1]!;

        trecho(
          5.14 + a[0] + a[1], 6.28 - a[0] + a[1],
          5.14 + b[0] + b[1], 6.28 - b[0] + b[1],
          a[2], b[2], fase, UNITARIA
        );
      }
    }

    const geo = p.geometria();
    this.uv = new THREE.Float32BufferAttribute(coordenadas, 2);
    this.uv.setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('uv', this.uv);

    this.vidro = new THREE.Mesh(geo, material(mapa));
    this.vidro.name = 'Vidro e montantes luminosos';

    this.lajes = new THREE.InstancedMesh(laje, estrutura, MAX_LAJES);
    this.lajes.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.lajes.frustumCulled = false;
    this.lajes.name = 'Lajes dos andares';
    this.lajes.count = 0;

    pai.add(this.vidro, this.lajes);
  }

  aplica(
    inicio: number, fim: number,
    cota: number, brilho: number
  ): void {
    const altura = fim - inicio;
    const existe = altura > 0.001;

    this.vidro.visible = existe;
    this.lajes.visible = existe;
    this.lajes.count = 0;
    intensidade(this.vidro.material, brilho);

    if (!existe) return;

    this.vidro.position.y = inicio;
    this.vidro.scale.y = altura;

    // As duas partes usam a mesma origem vertical da textura.
    for (let i = 0; i < this.uv.count; i++) {
      const y = i % 4 < 2 ? cota : cota + altura;
      this.uv.setY(i, y / ALTURA_MAPA + this.fases[i]!);
    }
    this.uv.needsUpdate = true;

    const primeiro = Math.ceil((cota + 0.115) / ANDAR);
    const ultimo = Math.floor((cota + altura - 0.115) / ANDAR);

    let n = 0;
    for (let i = primeiro; i <= ultimo && n < MAX_LAJES; i++) {
      const y = inicio + i * ANDAR - cota;
      this.matriz.makeTranslation(0, y, 0);
      this.lajes.setMatrixAt(n++, this.matriz);
    }

    this.lajes.count = n;
    this.lajes.instanceMatrix.needsUpdate = true;
  }
}

function fazSaguao(q: Marca): Pecas {
  const p = new Pecas();
  const luz = acesa(q);
  const reflexo = mistura(VIDRO, luz, 0.17);
  const claro = mistura(ACO, luz, 0.16);
  const pedra = cor('#455161');

  // Soleira, sombra de contato e aro luminoso.
  p.bloco(7.75, 1.58, 0.055, 0.18, PRETO, CINZA);
  p.faixa(7.75, 1.58, 0.18, 7.68, 1.56, 0.28, CINZA, pedra);
  p.faixa(7.68, 1.56, 0.28, 7.68, 1.56, 0.43, tom(luz, 0.74), luz);
  p.faixa(7.68, 1.56, 0.43, 7.55, 1.50, 0.50, luz, tom(luz, 0.52));
  p.faixa(7.55, 1.50, 0.50, 6.88, 1.36, 0.50, pedra, CINZA);
  p.bloco(6.88, 1.36, 0.48, 0.68, CINZA, ACO);
  p.bloco(6.48, 1.22, 0.67, 0.86, FUNDO, pedra);

  p.bloco(5.92, 1.08, 0.82, 3.83, PRETO, FUNDO);

  for (let l = 0; l < 4; l++) {
    p.gira(l * Math.PI / 2);
    const entrada = l % 2 === 0;

    // Painéis de vidro, caixilhos e luz do interior.
    for (let i = 0; i < 8; i++) {
      const x = (i - 3.5) * 1.17;
      if (entrada && (i === 3 || i === 4)) continue;

      const f = 0.34 + rnd(240 + l * 71 + i * 9) * 0.42;
      const vidro = mistura(VIDRO, luz, f * 0.45);

      p.face(
        [x - 0.53, 0.94, 6.025],
        [x + 0.53, 0.94, 6.025],
        [x + 0.53, 3.58, 6.025],
        [x - 0.53, 3.58, 6.025],
        tom(vidro, 0.30), vidro
      );

      p.caixa(x, 3.45, 6.085, 0.98, 0.105, 0.12, tom(luz, f));
      p.caixa(x, 1.08, 6.08, 1.04, 0.14, 0.12, CINZA);
    }

    for (let i = 0; i <= 8; i++) {
      const x = (i - 4) * 1.17;
      if (entrada && i === 4) continue;
      p.caixa(x, 2.29, 6.12, 0.115, 2.87, 0.28, claro);
    }

    for (const sinal of [-1, 1]) {
      const x = sinal * 5.05;
      p.caixa(x, 2.27, 5.90, 0.55, 2.96, 0.82, pedra);
      p.caixa(x, 2.34, 6.35, 0.13, 2.53, 0.11, tom(luz, 0.75));
      p.caixa(x, 0.98, 6.02, 0.75, 0.31, 0.94, ACO);
    }

    if (entrada) {
      p.caixa(0, 2.20, 6.09, 2.25, 2.67, 0.20, reflexo);
      p.caixa(0, 2.18, 6.235, 0.095, 2.60, 0.12, ALUMINIO);

      for (const sinal of [-1, 1]) {
        p.caixa(sinal * 0.59, 2.09, 6.24, 1.01, 2.24, 0.10, reflexo);
        p.caixa(sinal * 0.16, 2.02, 6.36, 0.065, 0.79, 0.10, BRANCO);
        p.caixa(sinal * 1.27, 2.21, 6.28, 0.17, 2.85, 0.33, ALUMINIO);
        p.caixa(sinal * 1.42, 2.28, 6.36, 0.10, 2.53, 0.10, luz);
      }

      p.caixa(0, 3.46, 6.32, 2.66, 0.25, 0.36, tom(luz, 0.85));
      p.caixa(0, 3.69, 6.62, 3.87, 0.20, 1.73, CINZA, ACO);
      p.caixa(0, 3.58, 7.44, 3.78, 0.105, 0.14, luz);
      p.caixa(0, 3.555, 6.77, 3.35, 0.085, 0.65, tom(luz, 0.72));

      p.caixa(0, 0.77, 6.80, 3.54, 0.18, 1.03, pedra, ALUMINIO);
      p.caixa(0, 0.61, 7.25, 3.91, 0.17, 0.65, CINZA, pedra);
    } else {
      p.caixa(0, 2.97, 6.18, 8.86, 0.13, 0.18, ACO);
    }
  }

  p.gira(0);
  p.bloco(6.25, 1.19, 3.77, 3.94, PRETO, CINZA);
  p.faixa(6.25, 1.19, 3.94, 6.50, 1.37, 4.06, CINZA, ACO);
  p.faixa(6.50, 1.37, 4.06, 6.50, 1.37, 4.22, CINZA, ACO);
  p.faixa(6.50, 1.37, 4.22, 6.50, 1.37, 4.31, tom(luz, 0.66), luz);
  p.faixa(6.50, 1.37, 4.31, 6.37, 1.25, 4.42, ACO, CINZA);
  p.bloco(6.37, 1.25, 4.40, SAGUAO, FUNDO, CINZA);

  return p;
}

function simbolo(p: Pecas, q: Marca, z: number, y: number): void {
  const luz = acesa(q);
  const lados = q === 'opus' ? 6 : q === 'astra' ? 36 : 4;
  const inicio = Math.PI / 2;

  const ponto = (i: number, n: number, r: number, f: number): Vec => {
    const a = inicio + PI2 * i / n;
    return [Math.cos(a) * r, y + Math.sin(a) * r, f];
  };

  const anel = (
    n: number, externo: number, interno: number,
    frente: number, tinta: Cor
  ): void => {
    for (let i = 0; i < n; i++) {
      const a = ponto(i, n, externo, frente);
      const b = ponto(i + 1, n, externo, frente);
      const d = ponto(i, n, interno, frente);
      const c = ponto(i + 1, n, interno, frente);

      if (interno > 0) {
        p.face(a, b, c, d, tinta);

        p.face(
          ponto(i + 1, n, interno, frente - 0.12),
          ponto(i, n, interno, frente - 0.12),
          d, c, tom(tinta, 0.34), tom(tinta, 0.78)
        );
      } else {
        p.tri([0, y, frente], a, b, tinta);
      }

      p.face(
        ponto(i, n, externo, frente - 0.12),
        ponto(i + 1, n, externo, frente - 0.12),
        b, a, tom(tinta, 0.37), tom(tinta, 0.82)
      );
    }
  };

  // Halo pintado no painel, atrás do símbolo em relevo.
  for (let i = 0; i < 32; i++) {
    p.face(
      ponto(i, 32, 1.53, z),
      ponto(i + 1, 32, 1.53, z),
      ponto(i + 1, 32, 0.82, z),
      ponto(i, 32, 0.82, z),
      FUNDO, mistura(FUNDO, luz, 0.24)
    );

    p.tri(
      [0, y, z],
      ponto(i, 32, 0.82, z),
      ponto(i + 1, 32, 0.82, z),
      mistura(FUNDO, luz, 0.24)
    );
  }

  if (q === 'astra') {
    anel(lados, 1.20, 0.97, z + 0.23, luz);
    anel(32, 0.64, 0, z + 0.26, tom(luz, 0.94));
  } else if (q === 'opus') {
    anel(lados, 1.36, 0.91, z + 0.23, luz);
    anel(lados, 0.54, 0, z + 0.26, tom(luz, 0.91));
  } else {
    anel(lados, 1.43, 0.92, z + 0.23, luz);
    anel(lados, 0.55, 0, z + 0.27, tom(luz, 0.92));
  }
}

class Coroamento {
  readonly mesh: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;

  private readonly originais: number[];
  private readonly primeiro: number;
  private readonly pos: THREE.BufferAttribute;

  constructor(q: Marca, m: THREE.MeshBasicMaterial) {
    const p = new Pecas();
    const luz = acesa(q);
    const borda = mistura(ACO, luz, 0.13);
    const chapa = cor('#394b5d');
    const vermelho = cor('#ff3025');

    // A plataforma continua cobrindo a planta nas alturas pequenas.
    p.bloco(6.35, 1.23, 0, 0.12, PRETO, CINZA);
    p.faixa(6.35, 1.23, 0.12, 6.50, 1.37, 0.22, CINZA, borda);
    p.faixa(6.50, 1.37, 0.22, 6.50, 1.37, 0.35, borda, ACO);
    p.faixa(6.50, 1.37, 0.35, 6.50, 1.37, 0.45, tom(luz, 0.70), luz);
    p.faixa(6.50, 1.37, 0.45, 6.32, 1.26, 0.55, ACO, chapa);
    p.tampa(6.32, 1.26, 0.55, chapa);

    this.primeiro = p.pos.length / 3;

    p.bloco(5.67, 1.14, 0.55, 0.76, PRETO, ACO);
    p.bloco(5.31, 1.02, 0.75, 3.97, FUNDO, CINZA);

    for (let l = 0; l < 4; l++) {
      p.gira(l * Math.PI / 2);

      if (l % 2 === 0) {
        p.caixa(0, 2.30, 5.35, 3.51, 3.15, 0.13, PRETO);
        simbolo(p, q, 5.49, 2.31);

        for (const s of [-1, 1]) {
          p.caixa(s * 1.91, 2.32, 5.45, 0.14, 3.04, 0.22, borda);

          for (let i = 0; i < 4; i++) {
            const x = s * (2.28 + i * 0.54);
            p.caixa(x, 2.32, 5.38, 0.32, 2.65, 0.13, tom(luz, 0.22));
            p.caixa(x + s * 0.15, 2.34, 5.53, 0.12, 2.98, 0.36, ACO);
          }
        }

        p.caixa(0, 3.92, 5.45, 4.08, 0.12, 0.32, borda);
      } else {
        for (let i = 0; i < 7; i++) {
          const y = 1.01 + i * 0.405;
          p.caixa(0, y, 5.42, 8.08, 0.14, 0.38, chapa, ACO);
          p.caixa(0, y + 0.13, 5.38, 7.88, 0.069, 0.13, tom(luz, 0.34));
        }

        for (const s of [-1, 1]) {
          p.caixa(s * 3.86, 2.31, 5.54, 0.20, 3.10, 0.33, borda);
        }
      }

      for (const s of [-1, 1]) {
        p.caixa(s * 4.33, 2.32, 5.17, 0.24, 3.18, 0.48, ACO);
        p.caixa(s * 4.33, 2.32, 5.46, 0.11, 2.86, 0.12, tom(luz, 0.86));
      }
    }

    p.gira(0);
    p.bloco(5.55, 1.10, 3.95, 4.13, CINZA, ACO);
    p.faixa(5.55, 1.10, 4.13, 5.55, 1.10, 4.23, tom(luz, 0.68), luz);
    p.faixa(5.55, 1.10, 4.23, 5.35, 1.01, 4.36, borda, ALUMINIO);
    p.tampa(5.35, 1.01, 4.36, CINZA);

    p.bloco(3.65, 0.72, 4.36, 4.53, PRETO, ACO);
    p.bloco(3.41, 0.65, 4.53, COROA, CINZA, ACO);

    // Equipamentos recuados no terraço.
    for (const s of [-1, 1]) {
      p.caixa(s * 2.03, 4.89, -0.67, 1.36, 0.49, 1.62, chapa, ACO);

      for (let j = 0; j < 4; j++) {
        p.caixa(s * 2.03, 5.17, -1.19 + j * 0.35, 1.18, 0.075, 0.15, CINZA);
      }
    }

    p.tubo(0, 0, 4.65, 5.08, 0.59, 0.43, ACO, 12);
    p.tubo(0, 0, 5.08, 6.43, 0.19, 0.13, ALUMINIO);
    p.tubo(0, 0, 6.43, 7.64, 0.105, 0.067, BRANCO);
    p.tubo(0, 0, 6.23, 6.43, 0.23, 0.23, chapa);
    p.tubo(0, 0, 7.57, 7.73, 0.17, 0.17, CINZA);
    p.tubo(0, 0, 7.73, 8.02, 0.16, 0.115, vermelho, 12);
    p.tubo(0, 0, 8.02, 8.09, 0.115, 0.035, vermelho, 12);

    for (let i = 0; i < 3; i++) {
      const a = PI2 * i / 3;
      p.haste(
        [Math.cos(a) * 1.17, 4.69, Math.sin(a) * 1.17],
        [0, 6.14, 0], 0.048, ACO
      );
    }

    this.originais = p.pos;
    this.mesh = objeto(p, m, 'Coroamento e antena');
    this.pos = this.mesh.geometry.getAttribute('position') as THREE.BufferAttribute;
    this.pos.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;
  }

  aplica(y: number, altura: number, m: THREE.MeshBasicMaterial): void {
    const k = limite(altura / COROA);
    this.mesh.visible = k > 0.0001;
    this.mesh.material = m;
    this.mesh.position.y = y;
    this.mesh.scale.y = k;

    // O símbolo e a antena mantêm as proporções durante a subida.
    for (let i = this.primeiro; i < this.pos.count; i++) {
      this.pos.setX(i, this.originais[i * 3]! * k);
      this.pos.setZ(i, this.originais[i * 3 + 2]! * k);
    }

    this.pos.needsUpdate = true;
  }
}

function fazCorte(d: number): Pecas {
  const p = new Pecas();
  const pedra = cor('#806e58');
  const viga = cor('#865e36');
  const ferro = cor('#b8834e');
  const escuro = cor('#392a24');
  const brasa = cor('#ff8422');

  // d positivo aponta para a face superior da torre remanescente.
  const baixo = d > 0 ? -0.35 : 0;
  const alto = d > 0 ? 0 : 0.35;

  p.faixa(6.49, 1.37, baixo, 6.49, 1.37, alto, viga, QUENTE);
  p.tampa(6.49, 1.37, 0, pedra, d);

  const yLuz = d > 0 ? -0.065 : 0.065;
  p.faixa(
    6.55, 1.43, yLuz - 0.062,
    6.55, 1.43, yLuz + 0.062,
    brasa, DOURADO
  );

  // Vãos da laje e grelha de vigas.
  for (let ix = -2; ix <= 2; ix++) {
    for (let iz = -2; iz <= 2; iz++) {
      const x = ix * 2.28;
      const z = iz * 2.28;
      const k = 8000 + (ix + 2) * 37 + (iz + 2) * 103;
      const f = 0.14 + rnd(k) * 0.31;
      const tinta = mistura(escuro, DOURADO, f);

      p.caixa(x, d * 0.065, z, 1.95, 0.12, 1.95, tinta, tinta);

      if (rnd(k + 2) > 0.55) {
        p.caixa(
          x + 0.19, d * 0.152, z - 0.11,
          1.28, 0.075, 0.23, tom(DOURADO, 0.76)
        );
      }
    }
  }

  for (let i = 0; i <= 5; i++) {
    const v = (i - 2.5) * 2.28;
    const tamanho = Math.abs(v) > 5 ? 10.0 : 11.85;

    p.caixa(v, d * 0.16, 0, 0.23, 0.29, tamanho, viga, QUENTE);
    p.caixa(0, d * 0.17, v, tamanho, 0.31, 0.23, viga, QUENTE);
  }

  for (let l = 0; l < 4; l++) {
    p.gira(l * Math.PI / 2);

    p.caixa(0, d * 0.14, 5.97, 10.20, 0.27, 0.40, viga, QUENTE);
    p.caixa(0, d * 0.29, 5.92, 10.22, 0.10, 0.15, DOURADO);

    for (let i = 0; i < 9; i++) {
      const k = 9900 + l * 183 + i * 13 + (d > 0 ? 0 : 2200);
      const x = (i - 4) * 1.13 + (rnd(k) - 0.5) * 0.19;
      const z = 5.80 + rnd(k + 1) * 0.39;
      const h = 0.40 + rnd(k + 2) * 0.86;
      const dx = (rnd(k + 3) - 0.5) * 0.47;
      const dz = (rnd(k + 4) - 0.5) * 0.43;

      const a: Vec = [x, d * 0.19, z];
      const b: Vec = [x + dx * 0.30, d * (h * 0.74 + 0.16), z];
      const c: Vec = [x + dx, d * (h + 0.16), z + dz];

      p.haste(a, b, 0.061, ferro);
      p.haste(b, c, 0.052, QUENTE);

      if (i % 3 === 1) {
        p.caixa(
          x + 0.18, d * 0.28, z - 0.27,
          0.38, 0.49, 0.38, pedra, QUENTE
        );
      }
    }
  }

  p.gira(0);
  return p;
}

class Estilhacos {
  readonly mesh: THREE.InstancedMesh<
    THREE.BufferGeometry, THREE.MeshBasicMaterial
  >;

  private readonly auxiliar = new THREE.Object3D();

  constructor() {
    const p = new Pecas();

    const a: Vec = [-0.61, -0.54, -0.09];
    const b: Vec = [0.56, -0.31, -0.12];
    const c: Vec = [-0.18, 0.73, 0.01];
    const d: Vec = [0.07, -0.04, 0.27];

    p.tri(a, c, b, tom(UNITARIA, 0.48));
    p.tri(a, b, d, tom(UNITARIA, 0.72));
    p.tri(b, c, d, UNITARIA);
    p.tri(c, a, d, tom(UNITARIA, 0.82));

    const m = material();
    intensidade(m, 1.30);

    this.mesh = new THREE.InstancedMesh(p.geometria(), m, N_CACOS);
    this.mesh.name = 'Estilhaços do corte';
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.mesh.count = 0;
    this.mesh.visible = false;

    for (let i = 0; i < N_CACOS; i++) {
      const k = 14000 + i * 29;
      const f = rnd(k + 14);
      const tinta = f < 0.39
        ? mistura(QUENTE, DOURADO, rnd(k + 15))
        : f < 0.79
          ? mistura(cor('#436984'), cor('#a4c4c7'), rnd(k + 15))
          : mistura(CINZA, ACO, rnd(k + 15));

      this.mesh.setColorAt(i, tinta);
    }

    if (this.mesh.instanceColor) {
      this.mesh.instanceColor.needsUpdate = true;
    }
  }

  aplica(h: number, s: number): void {
    const ativo = s > 0.001 && s < 1;
    this.mesh.visible = ativo;
    this.mesh.count = ativo ? N_CACOS : 0;
    if (!ativo) return;

    const obj = this.auxiliar;

    for (let i = 0; i < N_CACOS; i++) {
      const k = 14000 + i * 29;
      const nasce = 0.012 + rnd(k) * 0.40;
      const duracao = 0.32 + rnd(k + 1) * 0.26;
      const t = (s - nasce) / duracao;

      if (t <= 0 || t >= 1) {
        obj.position.set(0, h, 0);
        obj.rotation.set(0, 0, 0);
        obj.scale.setScalar(0);
        obj.updateMatrix();
        this.mesh.setMatrixAt(i, obj.matrix);
        continue;
      }

      const lado = Math.floor(rnd(k + 2) * 4);
      const a = lado * Math.PI / 2;
      const x0 = (rnd(k + 3) - 0.5) * 10.48;
      const z0 = 5.54 + rnd(k + 4) * 0.93;

      let x = x0 * Math.cos(a) + z0 * Math.sin(a);
      let z = z0 * Math.cos(a) - x0 * Math.sin(a);
      let y = h + 0.12;

      if (rnd(k + 5) > 0.49) {
        const r = nasce * 0.16;
        y += nasce * 5 + x * Math.sin(r);
        x = x * Math.cos(r) - 17 * nasce;
        z += 4 * nasce;
      }

      const empurrao = 0.65 + rnd(k + 6) * 3.75;
      x += Math.sin(a) * empurrao * t + (rnd(k + 7) - 0.64) * 5.2 * t;
      z += Math.cos(a) * empurrao * t + (rnd(k + 8) - 0.5) * 3.9 * t;
      y += (0.8 + rnd(k + 9) * 3.7) * t
        - (9 + rnd(k + 10) * 19) * t * t;

      const vida = suave(limite(t * 9)) * suave(limite((1 - t) * 4));
      const tamanho = (0.085 + Math.pow(rnd(k + 11), 2) * 0.34)
        * vida * suave(limite((y - 0.12) / 0.8));

      obj.position.set(x, Math.max(0.13, y), z);
      obj.rotation.set(
        rnd(k + 12) * PI2 + t * 9,
        rnd(k + 13) * PI2 + t * 13,
        rnd(k + 16) * PI2 - t * 7
      );
      obj.scale.set(
        tamanho * (0.46 + rnd(k + 17)),
        tamanho * (0.84 + rnd(k + 18) * 1.43),
        tamanho * 0.62
      );

      obj.updateMatrix();
      this.mesh.setMatrixAt(i, obj.matrix);
    }

    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

function fazHalo(): THREE.InstancedMesh<
  THREE.BufferGeometry, THREE.MeshBasicMaterial
> {
  const p = new Pecas();
  const opacidades: number[] = [];

  const anel = (
    interno: number, externo: number,
    opInterna: number, opExterna: number,
    tinta: Cor
  ): void => {
    const a = octogono(externo, externo * 0.204);
    const b = octogono(interno, interno * 0.204);

    for (let i = 0; i < 8; i++) {
      const j = (i + 1) % 8;
      const u = a[i]!;
      const v = a[j]!;
      const w = b[j]!;
      const t = b[i]!;

      p.face(
        [u[0], 0, u[1]], [v[0], 0, v[1]],
        [w[0], 0, w[1]], [t[0], 0, t[1]],
        tinta
      );
      opacidades.push(opExterna, opExterna, opInterna, opInterna);
    }
  };

  anel(7.69, 7.95, 0.52, 0.28, UNITARIA);
  anel(7.95, 8.56, 0.28, 0.085, UNITARIA);
  anel(8.56, 9.54, 0.085, 0, UNITARIA);

  const geo = p.geometria();
  const rgba: number[] = [];

  for (let i = 0; i < opacidades.length; i++) {
    rgba.push(
      p.cores[i * 3]!,
      p.cores[i * 3 + 1]!,
      p.cores[i * 3 + 2]!,
      opacidades[i]!
    );
  }

  geo.setAttribute('color', new THREE.Float32BufferAttribute(rgba, 4));

  const m = material();
  m.transparent = true;
  m.depthWrite = false;

  const mesh = new THREE.InstancedMesh(geo, m, 3);
  mesh.name = 'Luz dos aros no piso';
  mesh.frustumCulled = false;
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  mesh.count = 0;

  return mesh;
}

type ParteSolta = {
  fachada: Fachada;
  material: THREE.MeshBasicMaterial;
  corteBase: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;
  corteFatia: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;
  cacos: Estilhacos;
};

type Torre = {
  q: Marca;
  g: THREE.Group;
  topo: THREE.Group;
  pe: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;
  fachada: Fachada;
  coroa: Coroamento;
  material: THREE.MeshBasicMaterial;
  luz: Cor;
  parte?: ParteSolta;
};

export class Torres {
  g = new THREE.Group();

  private readonly T: Torre[] = [];
  private readonly halo = fazHalo();
  private readonly matriz = new THREE.Matrix4();

  constructor() {
    this.g.name = 'Torres do placar';
    this.g.add(this.halo);

    for (const q of MARCAS) {
      const g = new THREE.Group();
      const topo = new THREE.Group();

      g.name = q;
      g.position.x = q === 'opus' ? -21 : q === 'astra' ? 21 : 0;
      g.visible = false;

      topo.name = 'Topo móvel';
      g.add(topo);

      const mapa = mapaVidro(q);
      const laje = geometriaLaje(q);
      const m = material();
      const pe = objeto(fazSaguao(q), m, 'Embasamento e entrada');
      const fachada = new Fachada(g, mapa, laje, m);
      const coroa = new Coroamento(q, m);

      g.add(pe);
      topo.add(coroa.mesh);

      const torre: Torre = {
        q, g, topo, pe, fachada, coroa,
        material: m,
        luz: acesa(q)
      };

      if (q === 'opus') {
        const mf = material();
        const mc = material();
        intensidade(mc, 1.36);

        const superior = new Fachada(topo, mapa, laje, mf);
        const corteBase = objeto(fazCorte(1), mc, 'Laje partida inferior');
        const corteFatia = objeto(fazCorte(-1), mc, 'Laje partida superior');
        const cacos = new Estilhacos();

        corteBase.visible = false;
        corteFatia.visible = false;

        g.add(corteBase, cacos.mesh);
        topo.add(corteFatia);

        torre.parte = {
          fachada: superior,
          material: mf,
          corteBase,
          corteFatia,
          cacos
        };
      }

      this.T.push(torre);
      this.g.add(g);
    }
  }

  /** Base e fatia em milhões. Solta desloca a participação do investidor. */
  aplica(v: Partial<Record<Marca, Valores>>): void {
    let nHalos = 0;

    for (const t of this.T) {
      const x = v[t.q];
      t.g.visible = !!x && x.base > 0.01;

      if (!x || !t.g.visible) continue;

      const h = x.base * 4.3;
      const valorFatia = t.parte ? Math.max(0, (x.fatia ?? 0) * 4.3) : 0;
      const f = valorFatia > 0.05 ? valorFatia : 0;
      const s = f > 0 ? limite(x.solta ?? 0) : 0;
      const b = Math.max(0, x.brilho ?? 1);

      const luzBase = limite(1.25 * b, 0, 1.4);
      const luzFatia = limite(1.25 + s * 0.9, 0, 1.4);

      intensidade(t.material, luzBase);

      const total = h + f;
      const alturaPe = Math.min(
        SAGUAO,
        h,
        total * SAGUAO / (SAGUAO + COROA)
      );

      const alturaCoroa = Math.min(
        COROA,
        Math.max(0, total - alturaPe),
        f > 0 ? f : COROA
      );

      t.pe.scale.y = alturaPe / SAGUAO;

      const fimBase = f > 0 ? h : h - alturaCoroa;

      t.fachada.aplica(
        alturaPe,
        Math.max(alturaPe, fimBase),
        alturaPe,
        luzBase
      );

      // O pivô conserva o movimento original. A saia fecha os 25 cm.
      t.topo.position.set(-17 * s, h + 0.25 + 5 * s, 4 * s);
      t.topo.rotation.set(0, 0, s * 0.16);

      const materialTopo = f > 0 && t.parte
        ? t.parte.material
        : t.material;

      t.coroa.aplica(
        f - 0.25 - alturaCoroa,
        alturaCoroa,
        materialTopo
      );

      if (t.parte) {
        const parte = t.parte;
        intensidade(parte.material, luzFatia);

        parte.fachada.aplica(
          -0.25,
          f > 0 ? f - 0.25 - alturaCoroa : -0.25,
          h,
          luzFatia
        );

        const abertura = suave(limite(s * 7.5));
        const mostraCorte = f > 0 && s > 0.0001;

        parte.corteBase.visible = mostraCorte;
        parte.corteFatia.visible = mostraCorte;

        parte.corteBase.position.set(0, h, 0);
        parte.corteFatia.position.set(0, -0.25, 0);

        parte.corteBase.scale.y = Math.max(0.001, abertura);
        parte.corteFatia.scale.y = Math.max(0.001, abertura);

        parte.cacos.aplica(h, s);
      }

      this.matriz.makeTranslation(t.g.position.x, 0.075, 0);
      this.halo.setMatrixAt(nHalos, this.matriz);
      this.halo.setColorAt(nHalos, tom(t.luz, limite(b, 0, 1.25)));
      nHalos++;
    }

    this.halo.count = nHalos;
    this.halo.visible = nHalos > 0;
    this.halo.instanceMatrix.needsUpdate = true;

    if (this.halo.instanceColor) {
      this.halo.instanceColor.needsUpdate = true;
    }
  }
}
