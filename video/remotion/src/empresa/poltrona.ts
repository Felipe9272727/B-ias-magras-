import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {grupo, malha, mat, pinta, rnd, suave} from './base';
import type {Vec} from './base';

const PI = Math.PI;
const TAU = PI * 2;
const seno = Math.sin;
const cosseno = Math.cos;

type Tom = string | THREE.Color;
type Perfil = [number, number, string, number?];

function acabamento(r: number, m = 0): THREE.MeshStandardMaterial {
  const material = mat('#ffffff', {r, m}).clone();
  material.vertexColors = true;
  return material;
}

function corLinear(c: Tom, intensidade = 1): THREE.Color {
  return new THREE.Color(c).multiplyScalar(intensidade);
}

// Anéis fechados, com polos compartilhados nas extremidades.
class Forma {
  private pos: number[] = [];
  private cores: number[] = [];
  private indices: number[] = [];

  ponto(x: number, y: number, z: number, cor: Tom, luz = 1): number {
    const c = corLinear(cor, luz);
    const i = this.pos.length / 3;
    this.pos.push(x, y, z);
    this.cores.push(c.r, c.g, c.b);
    return i;
  }

  anel(n: number, f: (i: number, a: number) => number): number[] {
    return Array.from({length: n}, (_, i) => f(i, TAU * i / n));
  }

  quad(a: number, b: number, c: number, d: number): void {
    this.indices.push(a, b, d, b, c, d);
  }

  liga(a: number[], b: number[]): void {
    const n = Math.max(a.length, b.length);
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      if (a.length === 1) {
        this.indices.push(a[0], b[j], b[i]);
      } else if (b.length === 1) {
        this.indices.push(a[i], a[j], b[0]);
      } else {
        this.quad(a[i], a[j], b[j], b[i]);
      }
    }
  }

  fecha(aneis: number[][]): void {
    for (let i = 1; i < aneis.length; i++) {
      this.liga(aneis[i - 1], aneis[i]);
    }
  }

  geometria(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.cores, 3));
    g.setIndex(this.indices);
    g.computeVertexNormals();
    return g;
  }
}

class Lote {
  private partes = new Map<THREE.Material, THREE.BufferGeometry[]>();

  add(
    material: THREE.Material,
    forma: Forma | THREE.BufferGeometry,
    pos?: Vec,
    rot?: Vec
  ): void {
    const g = forma instanceof Forma ? forma.geometria() : forma;
    if (rot) {
      g.applyMatrix4(
        new THREE.Matrix4().makeRotationFromEuler(
          new THREE.Euler(rot[0], rot[1], rot[2])
        )
      );
    }
    if (pos) g.translate(...pos);

    let lista = this.partes.get(material);
    if (!lista) {
      lista = [];
      this.partes.set(material, lista);
    }
    lista.push(g);
  }

  pronto(): THREE.Group {
    const g = grupo();
    this.partes.forEach((lista, material) => {
      const geo = lista.length === 1
        ? lista[0]
        : mergeGeometries(lista, false);
      if (!geo) throw new Error('Geometrias incompatíveis na poltrona.');
      if (lista.length > 1) {
        for (const parte of lista) parte.dispose();
      }
      g.add(malha(geo, material));
    });
    return g;
  }
}

function torno(
  perfil: Perfil[],
  lados: number,
  achatamento = 1,
  irregularidade = 0
): Forma {
  const f = new Forma();
  const aneis = perfil.map(([r, y, c, luz]) => {
    if (r === 0) return [f.ponto(0, y, 0, c, luz)];
    return f.anel(lados, (i, a) => {
      const s = 1 + irregularidade * (i % 2 === 0 ? 1 : -1);
      return f.ponto(
        r * s * cosseno(a), y, -r * s * seno(a) * achatamento,
        c, (luz ?? 1) * (1 + 0.035 * seno(3 * a + 0.7))
      );
    });
  });
  f.fecha(aneis);
  return f;
}

function fio(
  caminho: Vec[],
  raio: number,
  lados: number,
  cor: string,
  fechado = false
): Forma {
  const f = new Forma();
  const p = caminho.map(v => new THREE.Vector3(...v));
  const n = p.length;
  const aneis: number[][] = [];
  let eixo = new THREE.Vector3(0, 0, 1);

  for (let i = 0; i < n; i++) {
    const antes = p[fechado ? (i + n - 1) % n : Math.max(0, i - 1)];
    const depois = p[fechado ? (i + 1) % n : Math.min(n - 1, i + 1)];
    const t = depois.clone().sub(antes).normalize();

    if (Math.abs(t.dot(eixo)) > 0.98) {
      eixo = Math.abs(t.y) < 0.9
        ? new THREE.Vector3(0, 1, 0)
        : new THREE.Vector3(1, 0, 0);
    }
    eixo.addScaledVector(t, -eixo.dot(t)).normalize();
    const outro = new THREE.Vector3().crossVectors(t, eixo);
    aneis.push(f.anel(lados, (_, a) => {
      const q = p[i].clone()
        .addScaledVector(eixo, raio * cosseno(a))
        .addScaledVector(outro, raio * seno(a));
      return f.ponto(q.x, q.y, q.z, cor, 0.94 + 0.06 * seno(a));
    }));
  }

  f.fecha(aneis);
  if (fechado) {
    f.liga(aneis[n - 1], aneis[0]);
  } else {
    f.liga([f.ponto(p[0].x, p[0].y, p[0].z, cor)], aneis[0]);
    const q = p[n - 1];
    f.liga(aneis[n - 1], [f.ponto(q.x, q.y, q.z, cor)]);
  }
  return f;
}

function tacha(
  f: Forma,
  x: number,
  y: number,
  z: number,
  r: number,
  c: string,
  lados: number,
  luz = 1
): void {
  const a = f.anel(lados, (_, ang) =>
    f.ponto(x + r * cosseno(ang), y + r * seno(ang), z, c, luz * 0.58)
  );
  const b = f.anel(lados, (_, ang) =>
    f.ponto(
      x + r * 0.76 * cosseno(ang),
      y + r * 0.76 * seno(ang),
      z + r * 0.55, c, luz
    )
  );
  f.liga(a, b);
  f.liga(b, [f.ponto(x, y, z + r * 0.82, c, luz * 1.12)]);
}

// -----------------------------------------------------------------------------
// Poltrona
// -----------------------------------------------------------------------------

const COURO = '#603421';
const COURO_CLARO = '#804b30';
const VINCO = '#321a13';
const NOGUEIRA = '#49291c';
const LATAO = '#c09758';

type Camada = [number, number, number, number, string, number?];

function estofado(
  camadas: Camada[],
  cantos: number,
  centroZ: number,
  assento = false
): Forma {
  const f = new Forma();
  const aneis = camadas.map(([w, d, y, raio, c, luz], j) => {
    if (w === 0 || d === 0) {
      return [f.ponto(0, y, centroZ, c, luz)];
    }

    return f.anel(cantos * 4, i => {
      const quadrante = Math.floor(i / cantos);
      const t = (i % cantos) / (cantos - 1);
      const a = (quadrante + t) * PI / 2;
      const sx = quadrante === 0 || quadrante === 3 ? 1 : -1;
      const sz = quadrante < 2 ? -1 : 1;
      const x = sx * (w - raio) + raio * cosseno(a);
      const z = sz * (d - raio) - raio * seno(a);

      const dobra = assento
        ? Math.pow(Math.abs(x) / 0.285, 3)
          * (0.5 + 0.5 * seno(18 * a + 0.6))
          * Math.exp(-Math.pow((y - 0.447) / 0.036, 2))
        : 0;
      const variacao = 0.985 + rnd(1000 + i * 7 + j * 31) * 0.03;
      const altura = y - dobra * 0.004;
      const tom = (luz ?? 1) * variacao * (1 - dobra * 0.19);
      return f.ponto(x, altura, centroZ + z, c, tom);
    });
  });
  f.fecha(aneis);
  return f;
}

function encosto(lote: Lote, couro: THREE.Material): void {
  const f = new Forma();
  const botoes = new Forma();
  const nx = 40;
  const ny = 30;
  const grade: number[][] = [];
  const contorno: Vec[] = [];

  function superficie(i: number, j: number): Vec {
    const u = 2 * i / nx - 1;
    const v = j / ny;
    const largura = 0.337 + 0.056 * suave(v)
      + 0.009 * seno(PI * v) - 0.035 * Math.pow(v, 12);
    const x = largura * u;
    const teto = 1.08 - 0.035 * u * u - 0.032 * Math.pow(u, 10);
    const y = 0.365 + (teto - 0.365) * v;
    const qx = (i - 5) / 10;
    const qy = (j - 25) / 12;
    const a = Math.abs(seno(PI * (qx + qy)));
    const b = Math.abs(seno(PI * (qx - qy)));
    const gomo = Math.pow(a * b, 0.43);
    const botao = Math.exp(-10 * (a * a + b * b));
    const margem = suave(Math.min(i, nx - i, j, ny - j) / 3);
    const volume = margem * (0.033 * gomo - 0.012 * botao);
    const z = -0.24 - 0.115 * (y - 0.5)
      - 0.033 + volume - 0.012 * (1 - margem)
      + 0.0018 * seno(7 * u + 13 * v) * margem;
    return [x, y, z];
  }

  for (let j = 0; j <= ny; j++) {
    const linha: number[] = [];
    for (let i = 0; i <= nx; i++) {
      const [x, y, z] = superficie(i, j);
      const a = Math.abs(seno(PI * ((i - 5) / 10 + (j - 25) / 12)));
      const b = Math.abs(seno(PI * ((i - 5) / 10 - (j - 25) / 12)));
      const cheio = Math.pow(a * b, 0.38);
      const borda = suave(Math.min(i, nx - i, j, ny - j) / 2.5);
      const c = new THREE.Color(VINCO).lerp(
        new THREE.Color(COURO_CLARO),
        0.22 + 0.69 * cheio
      );
      const luz = (0.78 + 0.22 * borda)
        * (0.96 + 0.08 * rnd(315 + i * 13 + j * 71));
      linha.push(f.ponto(x, y, z, c, luz));

      if (
        j >= 7 && j <= 25 && (j - 7) % 6 === 0 &&
        i >= 4 && i <= 36 &&
        Math.abs(seno(PI * ((i - 5) / 10 + (j - 25) / 12))) < 0.001 &&
        Math.abs(seno(PI * ((i - 5) / 10 - (j - 25) / 12))) < 0.001
      ) {
        tacha(botoes, x, y, z + 0.010, 0.012, '#502919', 8);
      }
    }
    grade.push(linha);
  }

  for (let j = 0; j < ny; j++) {
    for (let i = 0; i < nx; i++) {
      f.quad(
        grade[j][i], grade[j][i + 1],
        grade[j + 1][i + 1], grade[j + 1][i]
      );
    }
  }

  const frente: number[] = [];
  function beira(i: number, j: number): void {
    frente.push(grade[j][i]);
    contorno.push(superficie(i, j));
  }

  for (let i = 0; i < nx; i++) beira(i, 0);
  for (let j = 0; j < ny; j++) beira(nx, j);
  for (let i = nx; i > 0; i--) beira(i, ny);
  for (let j = ny; j > 0; j--) beira(0, j);

  function moldura(
    sx: number, sy: number, profundidade: number, c: string, luz: number
  ): number[] {
    return contorno.map(([x, y]) => {
      const yy = 0.71 + (y - 0.71) * sy;
      return f.ponto(
        x * sx, yy, -0.24 - 0.115 * (yy - 0.5) - profundidade, c, luz
      );
    });
  }

  const centro = [f.ponto(0, 0.71, -0.394, COURO, 0.77)];
  f.fecha([
    centro,
    moldura(0.93, 0.94, 0.128, COURO, 0.78),
    moldura(0.993, 0.994, 0.107, COURO, 0.92),
    moldura(1.009, 0.996, 0.064, COURO_CLARO, 0.88),
    moldura(1.004, 0.997, 0.042, VINCO, 0.95),
    frente
  ]);

  lote.add(couro, f);
  lote.add(couro, botoes);
}

function braco(
  lado: number,
  lote: Lote,
  couro: THREE.Material,
  metal: THREE.Material
): void {
  const f = new Forma();
  const tachinhas = new Forma();

  // Seção do rolo, do pé interno até a volta do braço.
  const perfil: [number, number][] = [
    [0.291, 0.232], [0.371, 0.232],
    [0.391, 0.246], [0.396, 0.282],
    [0.391, 0.392], [0.390, 0.473],
    [0.399, 0.516], [0.417, 0.550],
    [0.429, 0.583], [0.430, 0.615],
    [0.420, 0.644], [0.402, 0.665],
    [0.376, 0.678], [0.351, 0.680],
    [0.324, 0.674], [0.300, 0.657],
    [0.285, 0.631], [0.280, 0.598],
    [0.285, 0.557], [0.290, 0.505],
    [0.287, 0.356], [0.282, 0.269]
  ];

  const secoes: [number, number, number, string, number][] = [
    [-0.328, 0.84, 0.91, VINCO, 0.78],
    [-0.284, 0.99, 0.99, COURO, 0.85],
    [-0.177, 1.00, 1.00, COURO, 0.96],
    [0.012, 0.99, 0.99, COURO, 1.00],
    [0.190, 1.00, 1.00, COURO, 0.98],
    [0.279, 1.00, 1.00, COURO_CLARO, 0.93],
    [0.307, 0.98, 0.985, COURO, 1.05],
    [0.320, 0.94, 0.962, VINCO, 0.95],
    [0.326, 0.93, 0.953, COURO_CLARO, 1.02],
    [0.330, 0.87, 0.932, COURO, 0.85]
  ];

  const aneis: number[][] = [
    [f.ponto(lado * 0.35, 0.52, -0.330, VINCO)]
  ];

  secoes.forEach(([z, sx, sy, c, luz], j) => {
    const anel = perfil.map(([px, py], i) => {
      const x = 0.353 + (px - 0.353) * sx;
      const y = 0.49 + (py - 0.49) * sy;
      const alto = suave((py - 0.53) / 0.15);
      const gasto = 0.93 + 0.14 * alto + 0.04 * rnd(i * 97 + j + 17);
      return f.ponto(lado * x, y, z, c, luz * gasto);
    });
    if (lado < 0) anel.reverse();
    aneis.push(anel);
  });

  aneis.push([f.ponto(lado * 0.35, 0.527, 0.334, COURO, 0.98)]);
  f.fecha(aneis);

  const trilha: [number, number][] = [
    [0.307, 0.292], [0.308, 0.351], [0.309, 0.410],
    [0.309, 0.469], [0.309, 0.526], [0.305, 0.577],
    [0.308, 0.611], [0.324, 0.636], [0.350, 0.650],
    [0.380, 0.647], [0.400, 0.628], [0.405, 0.600],
    [0.396, 0.569], [0.378, 0.538], [0.371, 0.490],
    [0.370, 0.431], [0.370, 0.372], [0.370, 0.313]
  ];

  trilha.forEach(([x, y], i) => {
    const n = i * 13 + (lado > 0 ? 42 : 78);
    tacha(
      tachinhas,
      lado * (x + (rnd(n) - 0.5) * 0.0016),
      y + (rnd(n + 1) - 0.5) * 0.0018,
      0.337, 0.0068, LATAO, 6, 0.83 + 0.24 * rnd(n + 2)
    );
  });

  lote.add(couro, f);
  lote.add(metal, tachinhas);
}

export function poltrona(): THREE.Group {
  const lote = new Lote();
  const couro = acabamento(0.58, 0.035);
  const madeira = acabamento(0.53, 0.05);
  const metal = acabamento(0.48, 0.43);

  const pe: Perfil[] = [
    [0, 0, '#25160f'],
    [0.031, 0, '#321c13'],
    [0.038, 0.009, NOGUEIRA],
    [0.039, 0.019, '#71442a'],
    [0.029, 0.032, NOGUEIRA],
    [0.024, 0.055, '#57311f'],
    [0.032, 0.070, '#74452c'],
    [0.040, 0.082, NOGUEIRA],
    [0.039, 0.099, '#613a24'],
    [0.028, 0.112, '#382015'],
    [0.044, 0.128, '#70432a'],
    [0.044, 0.158, NOGUEIRA],
    [0, 0.158, NOGUEIRA]
  ];

  for (const lado of [-1, 1]) {
    for (const frente of [-1, 1]) {
      lote.add(
        madeira, torno(pe, 10),
        [lado * 0.323, 0, frente > 0 ? 0.246 : -0.260]
      );
    }
  }

  lote.add(madeira, estofado([
    [0, 0, 0.137, 0, '#2a180f'],
    [0.361, 0.278, 0.137, 0.038, NOGUEIRA],
    [0.380, 0.296, 0.150, 0.046, '#72452b'],
    [0.385, 0.302, 0.170, 0.048, NOGUEIRA],
    [0.379, 0.297, 0.188, 0.045, '#311d14'],
    [0, 0, 0.188, 0, NOGUEIRA]
  ], 5, -0.008));

  lote.add(couro, estofado([
    [0, 0, 0.169, 0, VINCO],
    [0.369, 0.294, 0.169, 0.044, VINCO],
    [0.392, 0.310, 0.186, 0.054, COURO],
    [0.399, 0.319, 0.211, 0.056, COURO_CLARO, 0.92],
    [0.398, 0.320, 0.236, 0.056, COURO],
    [0.393, 0.315, 0.247, 0.054, VINCO],
    [0.397, 0.318, 0.255, 0.055, COURO, 1.08],
    [0.397, 0.318, 0.315, 0.055, COURO],
    [0.389, 0.308, 0.352, 0.053, VINCO],
    [0, 0, 0.352, 0, VINCO]
  ], 6, -0.006));

  encosto(lote, couro);
  braco(-1, lote, couro, metal);
  braco(1, lote, couro, metal);

  // O último polo fixa o contato do personagem em y = 0.50.
  lote.add(couro, estofado([
    [0, 0, 0.336, 0, VINCO],
    [0.238, 0.231, 0.336, 0.057, VINCO],
    [0.266, 0.254, 0.350, 0.064, COURO, 0.78],
    [0.280, 0.267, 0.372, 0.068, COURO],
    [0.284, 0.274, 0.399, 0.071, COURO_CLARO, 0.95],
    [0.282, 0.273, 0.421, 0.070, COURO],
    [0.277, 0.268, 0.432, 0.068, VINCO, 0.86],
    [0.283, 0.275, 0.439, 0.070, '#8c5436'],
    [0.280, 0.270, 0.445, 0.070, COURO],
    [0.272, 0.261, 0.462, 0.071, COURO_CLARO, 0.91],
    [0.254, 0.244, 0.479, 0.073, COURO_CLARO],
    [0.221, 0.209, 0.490, 0.074, '#76452c'],
    [0.158, 0.149, 0.497, 0.069, '#704029'],
    [0.079, 0.075, 0.499, 0.036, '#693b26'],
    [0, 0, 0.500, 0, '#673a25']
  ], 8, 0.04, true));

  const g = lote.pronto();
  g.name = 'Poltrona do investidor';
  return g;
}

// -----------------------------------------------------------------------------
// Mesinha
// -----------------------------------------------------------------------------

function tampoPintado(): THREE.CanvasTexture {
  return pinta(512, 512, c => {
    c.fillStyle = '#69432c';
    c.fillRect(0, 0, 512, 512);

    c.save();
    c.translate(256, 256);
    c.rotate(-0.27);

    for (let i = 0; i < 140; i++) {
      const y = -380 + i * 5.5;
      c.strokeStyle = i % 4 === 0
        ? 'rgba(44,22,12,0.22)'
        : 'rgba(177,119,69,0.14)';
      c.lineWidth = 0.5 + rnd(i * 19) * 2;
      c.beginPath();
      for (let j = 0; j <= 42; j++) {
        const x = -380 + j * 19;
        const curva = 5 * seno(x * 0.019 + i * 0.16)
          + 2 * seno(x * 0.057 + i * 0.4)
          + 14 * Math.exp(-Math.pow((x + 82) / 85, 2))
            * seno(i * 0.12);
        if (j === 0) c.moveTo(x, y + curva);
        else c.lineTo(x, y + curva);
      }
      c.stroke();
    }
    c.restore();

    const verniz = c.createRadialGradient(228, 214, 30, 256, 256, 256);
    verniz.addColorStop(0, 'rgba(215,153,95,0.09)');
    verniz.addColorStop(0.85, 'rgba(32,13,7,0.05)');
    verniz.addColorStop(1, 'rgba(32,13,7,0.30)');
    c.fillStyle = verniz;
    c.fillRect(0, 0, 512, 512);

    for (const r of [232, 237]) {
      c.strokeStyle = '#a77a47';
      c.lineWidth = r === 232 ? 2.8 : 1.3;
      c.beginPath();
      c.arc(256, 256, r, 0, TAU);
      c.stroke();
    }

    function sombra(x: number, z: number, rx: number, rz: number): void {
      c.save();
      c.translate(256 + x * 512 / 0.48, 256 + z * 512 / 0.48);
      c.scale(rx * 512 / 0.48, rz * 512 / 0.48);
      const s = c.createRadialGradient(0, 0, 0.1, 0, 0, 1);
      s.addColorStop(0, 'rgba(24,11,6,0.53)');
      s.addColorStop(0.66, 'rgba(24,11,6,0.32)');
      s.addColorStop(1, 'rgba(24,11,6,0)');
      c.fillStyle = s;
      c.fillRect(-1, -1, 2, 2);
      c.restore();
    }

    sombra(-0.084, -0.086, 0.093, 0.083);
    sombra(0.101, 0.023, 0.101, 0.095);
    sombra(-0.052, 0.139, 0.093, 0.032);
  });
}

function oculos(
  lote: Lote,
  escuro: THREE.Material,
  metal: THREE.Material
): void {
  const pos: Vec = [-0.051, 0.569, 0.140];
  const rot: Vec = [0, -0.18, 0];

  for (const l of [-1, 1]) {
    const aro: Vec[] = [];
    for (let i = 0; i < 14; i++) {
      const a = i * TAU / 14;
      const v = 0.025 * seno(a);
      aro.push([
        l * 0.036 + 0.0315 * cosseno(a) * (1 + 0.09 * seno(a)),
        0.54 * v,
        -0.842 * v
      ]);
    }
    lote.add(escuro, fio(aro, 0.0031, 5, '#38251d', true), pos, rot);

    const haste: Vec[] = [
      [l * 0.067, 0.005, -0.008],
      [l * 0.072, -0.002, -0.019],
      [l * 0.042, -0.012, -0.032],
      [-l * 0.041, -0.013, -0.035],
      [-l * 0.058, -0.011, -0.024]
    ];
    lote.add(escuro, fio(haste, 0.0025, 4, '#4b3020'), pos, rot);
  }

  lote.add(metal, fio([
    [-0.011, 0.004, -0.006],
    [-0.006, 0.009, -0.010],
    [0, 0.011, -0.011],
    [0.006, 0.009, -0.010],
    [0.011, 0.004, -0.006]
  ], 0.0025, 4, '#c49d65'), pos, rot);
}

export function mesinha(): THREE.Group {
  const lote = new Lote();
  const madeira = acabamento(0.54, 0.045);
  const metal = acabamento(0.48, 0.45);
  const porcelana = acabamento(0.46, 0.025);
  const escuro = acabamento(0.54, 0.08);
  const bebida = acabamento(0.47, 0.02);
  const tecido = acabamento(0.81);
  tecido.emissive.set('#f4a153');
  tecido.emissiveIntensity = 0.23;

  const madeiraClara = '#805333';
  const marfim = '#c6bb9e';
  const ouro = '#b68c50';
  const sombra = '#382318';

  lote.add(madeira, torno([
    [0, 0, sombra],
    [0.137, 0, sombra],
    [0.151, 0.009, NOGUEIRA],
    [0.153, 0.022, madeiraClara],
    [0.143, 0.034, NOGUEIRA],
    [0.099, 0.046, '#684029'],
    [0.065, 0.066, madeiraClara],
    [0.049, 0.091, NOGUEIRA],
    [0.053, 0.111, '#75492d'],
    [0.041, 0.130, sombra],
    [0.033, 0.183, '#704329'],
    [0.030, 0.330, NOGUEIRA],
    [0.041, 0.389, madeiraClara],
    [0.053, 0.409, NOGUEIRA],
    [0.046, 0.439, '#73472c'],
    [0.081, 0.477, NOGUEIRA],
    [0.118, 0.488, madeiraClara],
    [0, 0.488, NOGUEIRA]
  ], 14));

  lote.add(madeira, torno([
    [0, 0.481, sombra],
    [0.197, 0.481, sombra],
    [0.215, 0.490, madeiraClara],
    [0.220, 0.506, NOGUEIRA],
    [0.234, 0.509, '#8d613d'],
    [0.240, 0.521, NOGUEIRA],
    [0.240, 0.539, '#72482e'],
    [0.233, 0.550, '#825737']
  ], 24));

  const topo = new THREE.CircleGeometry(0.233, 24);
  topo.rotateX(-PI / 2);
  topo.translate(0, 0.55, 0);
  const verniz = new THREE.MeshStandardMaterial({
    map: tampoPintado(), roughness: 0.52, metalness: 0.025
  });
  lote.add(verniz, topo);

  const cafe: Vec = [0.101, 0.55, 0.023];

  lote.add(porcelana, torno([
    [0, 0.001, '#81735b'],
    [0.047, 0.001, '#9c8c70'],
    [0.074, 0.005, '#afa183'],
    [0.089, 0.015, marfim],
    [0.089, 0.020, '#b49865'],
    [0.082, 0.021, marfim],
    [0.054, 0.011, '#b9ad91'],
    [0, 0.009, '#a6997d']
  ], 18), cafe);

  lote.add(porcelana, torno([
    [0, 0.010, '#8b7d64'],
    [0.030, 0.010, '#a99a7e'],
    [0.035, 0.017, marfim],
    [0.043, 0.034, '#b9aa8b'],
    [0.049, 0.078, marfim],
    [0.050, 0.087, '#b79965'],
    [0.048, 0.092, '#c9bea2'],
    [0.043, 0.091, '#b9aa8d'],
    [0.041, 0.077, '#86755b'],
    [0.030, 0.029, '#766248'],
    [0, 0.029, '#67523d']
  ], 16), cafe);

  const alca: Vec[] = [];
  for (let i = 0; i <= 8; i++) {
    const a = PI * i / 8;
    alca.push([
      0.043 + 0.031 * seno(a),
      0.056 + 0.026 * cosseno(a),
      -0.006 * seno(a)
    ]);
  }
  lote.add(porcelana, fio(alca, 0.0074, 6, marfim), cafe);

  lote.add(bebida, torno([
    [0, 0.080, '#24130d'],
    [0.037, 0.080, '#321b10'],
    [0.043, 0.082, '#67412a']
  ].reverse() as Perfil[], 16), cafe);

  const colher: Vec = [0.064, 0.573, 0.082];
  lote.add(metal, torno([
    [0, -0.004, '#867761'],
    [0.012, -0.003, '#b6aa90'],
    [0.014, 0.001, '#c4b99f'],
    [0.011, 0.0025, '#978b74'],
    [0, 0.0005, '#8e806a']
  ], 8, 0.70), colher);

  lote.add(metal, fio([
    [0.074, 0.574, 0.082],
    [0.095, 0.575, 0.085],
    [0.139, 0.576, 0.092],
    [0.164, 0.578, 0.096],
    [0.171, 0.578, 0.097]
  ], 0.0036, 4, '#bdb19a'));

  const abajur: Vec = [-0.084, 0.55, -0.086];
  lote.add(metal, torno([
    [0, 0.001, '#54402b'],
    [0.067, 0.001, '#705333'],
    [0.075, 0.008, ouro],
    [0.073, 0.018, '#9b7446'],
    [0.051, 0.027, '#c19b61'],
    [0.030, 0.035, '#785833'],
    [0.019, 0.052, ouro],
    [0.012, 0.066, '#9b7444'],
    [0.011, 0.161, '#bb9458'],
    [0.020, 0.174, '#88653b'],
    [0.020, 0.191, '#b88e52'],
    [0.008, 0.200, '#765432'],
    [0.006, 0.331, '#b38c57'],
    [0.013, 0.342, '#c39e64'],
    [0, 0.351, ouro]
  ], 12), abajur);

  // A própria cúpula fornece o brilho quente.
  lote.add(tecido, torno([
    [0.103, 0.202, '#9d7148'],
    [0.111, 0.191, '#92633c'],
    [0.113, 0.198, '#c39d69'],
    [0.099, 0.235, '#ccb17d'],
    [0.075, 0.296, '#c7ab79'],
    [0.063, 0.326, '#c1a372'],
    [0.062, 0.332, '#936e42'],
    [0.055, 0.327, '#9f8054'],
    [0.103, 0.202, '#89633e']
  ], 28, 1, 0.032), abajur);

  oculos(lote, escuro, metal);

  const g = lote.pronto();
  g.name = 'Mesinha do investidor';
  return g;
}

// -----------------------------------------------------------------------------
// Jornal
// -----------------------------------------------------------------------------

export type Capa = {
  titulo: string;
  linha: string;
  figura: 'grafico' | 'barata' | 'camburao' | 'fabrica' | 'porta';
};

const PAPEL = '#c9c2ae';
const TINTA = '#201f1b';
const CINZA = '#777264';
const LARGURA = 2048;
const ALTURA = 1320;

type Contexto = CanvasRenderingContext2D;

function traco(
  c: Contexto,
  pontos: [number, number][],
  espessura: number,
  cor = TINTA
): void {
  c.beginPath();
  pontos.forEach(([x, y], i) => {
    if (i === 0) c.moveTo(x, y);
    else c.lineTo(x, y);
  });
  c.strokeStyle = cor;
  c.lineWidth = espessura;
  c.stroke();
}

function poligono(
  c: Contexto,
  pontos: [number, number][],
  cor = TINTA
): void {
  c.beginPath();
  pontos.forEach(([x, y], i) => {
    if (i === 0) c.moveTo(x, y);
    else c.lineTo(x, y);
  });
  c.closePath();
  c.fillStyle = cor;
  c.fill();
}

function elipse(
  c: Contexto, x: number, y: number, rx: number, ry: number,
  cor = TINTA, giro = 0
): void {
  c.fillStyle = cor;
  c.beginPath();
  c.ellipse(x, y, rx, ry, giro, 0, TAU);
  c.fill();
}

function texto(
  c: Contexto,
  s: string,
  x: number,
  y: number,
  largura: number,
  altura: number,
  fonte = '900 100px Poppins',
  cor = TINTA
): void {
  if (!s.trim() || largura <= 0 || altura <= 0) return;

  c.save();
  c.font = fonte;
  c.textAlign = 'left';
  c.textBaseline = 'alphabetic';
  const m = c.measureText(s);
  const cima = m.actualBoundingBoxAscent || 76;
  const baixo = m.actualBoundingBoxDescent || 12;
  const w = Math.max(1, m.width);
  const h = Math.max(1, cima + baixo);
  c.translate(x + largura * 0.5, y + altura * 0.5);
  c.scale(largura / w, altura / h);
  c.fillStyle = cor;
  c.fillText(s, -w / 2, (cima - baixo) / 2);
  c.restore();
}

function linhasEquilibradas(
  c: Contexto, titulo: string, maximo: number
): string[] {
  const palavras = titulo.trim().split(/\s+/).filter(Boolean);
  if (!palavras.length) return [''];
  c.font = '900 100px Poppins';

  const n = palavras.length;
  const espaco = c.measureText(' ').width;
  const somas = [0];
  for (const palavra of palavras) {
    somas.push(somas[somas.length - 1] + c.measureText(palavra).width);
  }

  function largura(a: number, b: number): number {
    return somas[b] - somas[a] + Math.max(0, b - a - 1) * espaco;
  }

  const limite = Math.min(maximo, n);
  const custo: number[][] = [];
  const corte: number[][] = [];
  let melhor = -Infinity;
  let quantidade = 1;

  for (let k = 0; k <= limite; k++) {
    custo.push(new Array<number>(n + 1).fill(Infinity));
    corte.push(new Array<number>(n + 1).fill(0));
  }
  custo[0][0] = 0;

  for (let k = 1; k <= limite; k++) {
    const alvo = largura(0, n) / k;
    for (let b = k; b <= n; b++) {
      for (let a = k - 1; a < b; a++) {
        const w = largura(a, b);
        const desvio = (w - alvo) / Math.max(1, alvo);
        const valor = custo[k - 1][a] + desvio * desvio;
        if (valor < custo[k][b]) {
          custo[k][b] = valor;
          corte[k][b] = a;
        }
      }
    }

    let maior = 0;
    let fim = n;
    for (let q = k; q > 0; q--) {
      const inicio = corte[q][fim];
      maior = Math.max(maior, largura(inicio, fim));
      fim = inicio;
    }
    const tamanho = Math.min(194000 / Math.max(1, maior), 610 / k);
    const nota = tamanho / (1 + 0.26 * custo[k][n]) - 7 * k;
    if (nota > melhor) {
      melhor = nota;
      quantidade = k;
    }
  }

  const linhas: string[] = [];
  let fim = n;
  for (let k = quantidade; k > 0; k--) {
    const inicio = corte[k][fim];
    linhas.unshift(palavras.slice(inicio, fim).join(' '));
    fim = inicio;
  }
  return linhas;
}

function colunas(
  c: Contexto,
  x: number, y: number, w: number, h: number,
  quantidade: number, semente: number
): void {
  if (h < 13) return;
  const espaco = 22;
  const l = (w - espaco * (quantidade - 1)) / quantidade;

  for (let i = 0; i < quantidade; i++) {
    const inicio = x + i * (l + espaco);
    if (i > 0) {
      c.fillStyle = '#807b6c';
      c.fillRect(inicio - espaco / 2, y, 1.8, h);
    }
    const linhas = Math.floor(h / 13);
    for (let j = 0; j < linhas; j++) {
      const n = semente + i * 739 + j * 37;
      const recuo = j % 8 === 0 ? 12 : 0;
      const fim = inicio + l * (j % 8 === 7 ? 0.45 + 0.4 * rnd(n) : 1);
      let cursor = inicio + recuo;
      let palavra = 0;
      while (cursor < fim - 4) {
        const t = n + 11 * palavra;
        const largura = Math.min(8 + rnd(t) * 31, fim - cursor);
        c.fillStyle = rnd(t + 3) > 0.35 ? '#525044' : '#686457';
        c.fillRect(cursor, y + j * 13, largura, 4.8 + rnd(t + 1) * 2);
        cursor += largura + 4 + rnd(t + 2) * 3;
        palavra++;
      }
    }
  }
}

function ilustracao(
  c: Contexto,
  figura: Capa['figura'],
  x: number, y: number, w: number, h: number
): void {
  c.save();
  c.beginPath();
  c.rect(x, y, w, h);
  c.clip();
  c.translate(x, y);
  c.scale(w / 800, h / 420);
  c.fillStyle = '#aaa492';
  c.fillRect(0, 0, 800, 420);
  c.lineCap = 'round';
  c.lineJoin = 'round';

  for (let j = 0; j < 17; j++) {
    for (let i = 0; i < 33; i++) {
      elipse(
        c, 10 + 25 * i + (j % 2) * 12, 10 + j * 25,
        1.8, 1.8, '#918c7d'
      );
    }
  }

  if (figura === 'grafico') {
    for (let i = 0; i < 5; i++) {
      traco(c, [[65, 60 + i * 69], [747, 60 + i * 69]], 3, '#827e70');
    }
    const alturas = [64, 108, 83, 171, 141, 239, 278];
    alturas.forEach((a, i) => {
      c.fillStyle = i === 6 ? TINTA : '#555246';
      c.fillRect(100 + i * 89, 357 - a, 59, a);
      traco(c, [
        [106 + i * 89, 353 - a], [153 + i * 89, 353 - a]
      ], 5, PAPEL);
    });
    traco(c, [[60, 40], [60, 358], [753, 358]], 12);
    const curva: [number, number][] = [
      [85, 281], [202, 204], [293, 236],
      [410, 136], [500, 163], [675, 49]
    ];
    traco(c, curva, 37, PAPEL);
    traco(c, curva, 20);
    poligono(c, [[630, 26], [746, 15], [690, 118]]);
    elipse(c, 293, 236, 17, 17);
    elipse(c, 500, 163, 17, 17);
  }

  if (figura === 'barata') {
    c.save();
    c.translate(396, 217);
    c.rotate(-0.19);
    elipse(c, 10, 132, 252, 23, '#858071');

    for (const l of [-1, 1]) {
      const pernas: [number, number][][] = [
        [[l * 48, -59], [l * 139, -114], [l * 207, -89]],
        [[l * 75, -5], [l * 162, -15], [l * 229, 27]],
        [[l * 76, 57], [l * 158, 91], [l * 176, 151]]
      ];
      for (const perna of pernas) {
        traco(c, perna, 13);
        const p = perna[1];
        traco(c, [p, [p[0] + l * 19, p[1] - 18]], 5);
      }

      c.strokeStyle = TINTA;
      c.lineWidth = 7;
      c.beginPath();
      c.moveTo(l * 23, -100);
      c.bezierCurveTo(l * 49, -190, l * 169, -207, l * 234, -142);
      c.stroke();
    }

    elipse(c, 0, 26, 94, 132);
    elipse(c, 0, -83, 65, 52);
    elipse(c, -27, -96, 10, 10, PAPEL);
    elipse(c, 27, -96, 10, 10, PAPEL);
    traco(c, [[0, -53], [0, 134]], 6, PAPEL);
    for (const l of [-1, 1]) {
      c.beginPath();
      c.moveTo(l * 10, -42);
      c.quadraticCurveTo(l * 114, -9, l * 24, 115);
      c.strokeStyle = PAPEL;
      c.lineWidth = 6;
      c.stroke();
    }
    c.restore();
  }

  if (figura === 'camburao') {
    elipse(c, 400, 358, 333, 22, '#797566');
    poligono(c, [
      [80, 148], [112, 94], [490, 94], [547, 115],
      [629, 201], [709, 223], [738, 263], [732, 318],
      [78, 318], [60, 276]
    ]);
    poligono(c, [
      [479, 121], [532, 134], [596, 200], [479, 200]
    ], PAPEL);
    c.fillStyle = PAPEL;
    c.fillRect(108, 126, 310, 80);
    for (let i = 0; i < 8; i++) {
      c.fillStyle = TINTA;
      c.fillRect(122 + i * 39, 118, 12, 94);
    }
    c.fillStyle = PAPEL;
    c.fillRect(85, 230, 613, 38);
    c.fillStyle = TINTA;
    c.fillRect(305, 64, 135, 30);
    c.fillRect(322, 44, 101, 24);
    traco(c, [[297, 46], [261, 21]], 10);
    traco(c, [[448, 46], [485, 21]], 10);
    traco(c, [[372, 32], [372, 8]], 9);
    traco(c, [[456, 118], [456, 296]], 6, PAPEL);
    for (const px of [198, 598]) {
      elipse(c, px, 316, 63, 63);
      elipse(c, px, 316, 33, 33, PAPEL);
      elipse(c, px, 316, 15, 15);
    }
    c.fillStyle = PAPEL;
    c.fillRect(685, 236, 36, 21);
    c.fillRect(84, 281, 42, 15);
  }

  if (figura === 'fabrica') {
    for (let i = 0; i < 5; i++) {
      elipse(c, 548 + i * 38, 62 - 7 * i, 37 + i * 5, 22 + i * 3, '#696557');
    }
    poligono(c, [[493, 285], [506, 73], [563, 73], [578, 285]]);
    c.fillStyle = PAPEL;
    c.fillRect(505, 103, 60, 15);
    c.fillRect(505, 141, 60, 15);
    poligono(c, [[623, 278], [631, 111], [675, 111], [689, 278]]);

    poligono(c, [
      [65, 352], [65, 214], [228, 129], [228, 214],
      [385, 129], [385, 214], [542, 129], [542, 214],
      [737, 214], [737, 352]
    ]);
    for (let i = 0; i < 3; i++) {
      poligono(c, [
        [112 + i * 157, 199], [208 + i * 157, 151],
        [208 + i * 157, 199]
      ], PAPEL);
    }
    for (let i = 0; i < 6; i++) {
      c.fillStyle = PAPEL;
      c.fillRect(98 + i * 69, 244, 43, 54);
      c.fillStyle = TINTA;
      c.fillRect(117 + i * 69, 242, 5, 60);
    }
    c.fillStyle = PAPEL;
    c.fillRect(548, 245, 147, 107);
    for (let i = 0; i < 5; i++) {
      c.fillStyle = TINTA;
      c.fillRect(548, 253 + i * 19, 147, 5);
    }
    traco(c, [[36, 356], [763, 356]], 13);
  }

  if (figura === 'porta') {
    c.fillStyle = TINTA;
    c.fillRect(142, 45, 516, 326);
    c.fillStyle = '#b8b19e';
    c.fillRect(171, 78, 458, 274);
    for (let i = 0; i < 12; i++) {
      c.fillStyle = '#59564b';
      c.fillRect(171, 84 + i * 22, 458, 7);
    }
    c.fillStyle = TINTA;
    c.fillRect(131, 35, 538, 36);
    traco(c, [[99, 369], [700, 369]], 17);
    traco(c, [[235, 88], [400, 179], [559, 88]], 8);
    c.save();
    c.translate(400, 208);
    c.rotate(-0.085);
    c.fillStyle = PAPEL;
    c.fillRect(-190, -67, 380, 134);
    c.strokeStyle = TINTA;
    c.lineWidth = 11;
    c.strokeRect(-190, -67, 380, 134);
    texto(c, 'FECHADO', -168, -39, 336, 78);
    c.restore();

    c.beginPath();
    c.arc(399, 311, 26, PI, TAU);
    c.strokeStyle = TINTA;
    c.lineWidth = 14;
    c.stroke();
    c.fillStyle = TINTA;
    c.fillRect(361, 309, 76, 49);
    elipse(c, 399, 329, 7, 7, PAPEL);
  }

  c.restore();
  c.strokeStyle = TINTA;
  c.lineWidth = 5;
  c.strokeRect(x, y, w, h);
}

function papel(c: Contexto): void {
  c.fillStyle = PAPEL;
  c.fillRect(0, 0, LARGURA, ALTURA);

  for (let i = 0; i < 9500; i++) {
    const n = i * 5 + 211;
    c.fillStyle = i % 3 === 0
      ? 'rgba(74,56,30,0.080)'
      : 'rgba(247,236,208,0.075)';
    c.fillRect(
      rnd(n) * LARGURA, rnd(n + 1) * ALTURA,
      0.6 + rnd(n + 2) * 2.3, 0.7 + rnd(n + 3)
    );
  }
}

function dobraImpressa(c: Contexto): void {
  const x = LARGURA / 2;
  const vinco = c.createLinearGradient(x - 33, 0, x + 32, 0);
  vinco.addColorStop(0, 'rgba(56,39,22,0)');
  vinco.addColorStop(0.43, 'rgba(56,39,22,0.06)');
  vinco.addColorStop(0.5, 'rgba(56,39,22,0.16)');
  vinco.addColorStop(0.56, 'rgba(252,238,204,0.10)');
  vinco.addColorStop(1, 'rgba(252,238,204,0)');
  c.fillStyle = vinco;
  c.fillRect(x - 33, 0, 65, ALTURA);
}

function capaPintada(capa: Capa): THREE.CanvasTexture {
  const mapa = pinta(LARGURA, ALTURA, c => {
    papel(c);

    texto(c, 'ECONOMIA', 55, 61, 251, 35, '700 100px JetBrains Mono');
    texto(c, 'NEGÓCIOS', 1741, 61, 252, 35, '700 100px JetBrains Mono');
    texto(c, 'DIÁRIO DA CHAPA', 345, 26, 1358, 130);
    c.fillStyle = TINTA;
    c.fillRect(46, 174, 1956, 10);
    c.fillRect(46, 191, 1956, 3);

    const linhas = linhasEquilibradas(c, capa.titulo.toUpperCase(), 3);
    const h = linhas.length === 1 ? 291 : linhas.length === 2 ? 449 : 537;
    const intervalo = 19;
    const alturaLinha = (h - intervalo * (linhas.length - 1)) / linhas.length;
    const topo = 218;

    c.font = '900 100px Poppins';
    const medidas = linhas.map(l => c.measureText(l).width);
    const maior = Math.max(1, ...medidas);
    linhas.forEach((l, i) => {
      const largura = 1940 * Math.max(0.58, medidas[i] / maior);
      texto(
        c, l, (LARGURA - largura) / 2,
        topo + i * (alturaLinha + intervalo),
        largura, alturaLinha
      );
    });

    const linhaY = topo + h + 27;
    const fina = capa.linha.trim();
    if (fina) {
      c.font = '800 100px Poppins';
      const largura = Math.min(1916, c.measureText(fina).width * 0.75);
      texto(
        c, fina, (LARGURA - largura) / 2,
        linhaY, largura, 59, '800 100px Poppins', '#38362e'
      );
    }

    const regraY = linhaY + (fina ? 82 : 5);
    c.fillStyle = TINTA;
    c.fillRect(49, regraY, 1950, 6);

    const materiaY = regraY + 23;
    const altura = 1273 - materiaY;
    const alturaFigura = Math.min(altura - 42, 473);

    ilustracao(c, capa.figura, 52, materiaY, 935, alturaFigura);
    c.fillStyle = TINTA;
    c.fillRect(52, materiaY + alturaFigura + 13, 935, 4);

    if (altura > alturaFigura + 50) {
      colunas(
        c, 52, materiaY + alturaFigura + 26, 935,
        altura - alturaFigura - 26, 3, 121
      );
    }

    const chamadas: Record<Capa['figura'], string> = {
      grafico: 'O MERCADO EM NÚMEROS',
      barata: 'CRISE NO BALCÃO',
      camburao: 'OPERAÇÃO NA CIDADE',
      fabrica: 'A INDÚSTRIA AVANÇA',
      porta: 'O FIM DE UMA ERA'
    };

    texto(
      c, chamadas[capa.figura], 1059, materiaY + 3,
      932, 62, '900 100px Poppins'
    );
    c.fillStyle = TINTA;
    c.fillRect(1059, materiaY + 81, 932, 4);
    colunas(c, 1059, materiaY + 103, 932, altura - 103, 3, 541);

    c.fillStyle = CINZA;
    c.fillRect(48, 1284, 1952, 3);
    dobraImpressa(c);
  });
  mapa.anisotropy = 2;
  return mapa;
}

function mioloPintado(): THREE.CanvasTexture {
  return pinta(LARGURA, ALTURA, c => {
    papel(c);

    for (let pagina = 0; pagina < 2; pagina++) {
      const x = 49 + 1024 * pagina;
      texto(
        c, 'DIÁRIO DA CHAPA', x, 44, 470, 51,
        '900 100px Poppins'
      );
      texto(
        c, pagina === 0 ? 'MERCADO' : 'CIDADES',
        x + 696, 52, 225, 35, '700 100px JetBrains Mono'
      );
      c.fillStyle = TINTA;
      c.fillRect(x, 115, 925, 6);
      texto(
        c, pagina === 0 ? 'BALANÇO DO DIA' : 'GIRO DA CAPITAL',
        x, 153, 923, 104
      );
      colunas(c, x, 291, 923, 301, 3, 317 + 71 * pagina);
      c.fillStyle = TINTA;
      c.fillRect(x, 601, 923, 5);
      ilustracao(
        c, pagina === 0 ? 'grafico' : 'fabrica',
        x, 627, 589, 311
      );
      colunas(c, x + 611, 627, 312, 312, 1, 127 + pagina * 153);
      colunas(c, x, 968, 923, 304, 3, 815 + pagina * 61);
    }
    dobraImpressa(c);
  });
}

function materialJornal(mapa: THREE.Texture): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({
    map: mapa,
    color: '#f2f0ea',
    roughness: 0.94,
    metalness: 0,
    emissive: '#ffffff',
    emissiveMap: mapa,
    emissiveIntensity: 0.115,
    vertexColors: true,
    side: THREE.FrontSide
  });
}

function trocaMapa(
  material: THREE.MeshStandardMaterial,
  mapa: THREE.Texture
): void {
  material.map = mapa;
  material.emissiveMap = mapa;
}

const ANGULO = 12 * PI / 180;

// Integra a direção da folha para conservar sua largura durante a virada.
function curvaPapel(
  u: number, v: number, lado: number, k: number, solta: boolean
): Vec {
  const q = solta ? k * k * (3 - 2 * k) : 0;
  const pulso = q * (1 - q);
  const passos = 12;
  let x = 0;
  let z = 0;

  for (let i = 0; i < passos; i++) {
    const t = u * (i + 0.5) / passos;
    const ondulacao = 0.068 * seno(TAU * t + 2.2 * v)
      + 0.027 * seno(3 * PI * t - 4.1 * v)
      - 0.026 * (1 - t);
    const base = -ANGULO + ondulacao;
    const progresso = q + pulso * (0.64 * (v - 0.5) - 0.58 * t);
    const a = solta
      ? base + (PI - 2 * base) * progresso
      : base;

    x += 0.31 * u / passos * cosseno(a);
    z += 0.31 * u / passos * seno(a);
  }

  const altura = 0.4 * (v - 0.5)
    + 0.0032 * u * seno(PI * u + 4.2 * v)
    + 0.0017 * u * u * seno(3 * PI * v + 0.8)
    + (solta ? 0.047 * pulso * u * seno(PI * v) : 0);

  return [
    solta ? x : lado * x,
    altura,
    z + (solta ? 0.0055 + 0.009 * pulso * (1 - u) : 0)
  ];
}

function jornalAberto(verso: boolean): THREE.BufferGeometry {
  const nx = 24;
  const ny = 10;
  const pos: number[] = [];
  const uv: number[] = [];
  const cores: number[] = [];
  const indices: number[] = [];

  for (let j = 0; j <= ny; j++) {
    const v = j / ny;
    for (let i = 0; i <= nx; i++) {
      const s = 2 * i / nx - 1;
      const u = Math.abs(s);
      const p = curvaPapel(u, v, s < 0 ? -1 : 1, 0, false);
      pos.push(...p);
      uv.push(verso ? 1 - i / nx : i / nx, v);
      const luz = (0.965 + 0.035 * suave(u * 10))
        * (1 - 0.025 * Math.pow(u, 5));
      cores.push(luz, luz, luz);
    }
  }

  for (let j = 0; j < ny; j++) {
    for (let i = 0; i < nx; i++) {
      const a = j * (nx + 1) + i;
      const b = a + 1;
      const d = a + nx + 1;
      const e = d + 1;
      if (verso) indices.push(a, d, b, b, d, e);
      else indices.push(a, b, d, b, e, d);
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(cores, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

const FOLHA_X = 16;
const FOLHA_Y = 12;
const VERTICES_FOLHA = (FOLHA_X + 1) * (FOLHA_Y + 1);

function geometriaFolha(): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry();
  const pos = new THREE.BufferAttribute(
    new Float32Array(VERTICES_FOLHA * 2 * 3), 3
  );
  pos.setUsage(THREE.DynamicDrawUsage);
  const uv: number[] = [];
  const cores: number[] = [];
  const indices: number[] = [];

  for (let face = 0; face < 2; face++) {
    for (let j = 0; j <= FOLHA_Y; j++) {
      for (let i = 0; i <= FOLHA_X; i++) {
        const u = i / FOLHA_X;
        const v = j / FOLHA_Y;
        uv.push(face === 0 ? 0.5 + u * 0.5 : 0.5 - u * 0.5, v);
        const luz = 0.925 + 0.075 * suave(u * 9);
        cores.push(luz, luz, luz);
      }
    }

    for (let j = 0; j < FOLHA_Y; j++) {
      for (let i = 0; i < FOLHA_X; i++) {
        const a = face * VERTICES_FOLHA + j * (FOLHA_X + 1) + i;
        const b = a + 1;
        const d = a + FOLHA_X + 1;
        const e = d + 1;
        if (face === 0) indices.push(a, b, d, b, e, d);
        else indices.push(a, d, b, b, d, e);
      }
    }
  }

  g.setAttribute('position', pos);
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(cores, 3));
  g.setIndex(indices);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), 0.41);
  return g;
}

export class Jornal {
  readonly g: THREE.Group;

  private readonly mapas: THREE.CanvasTexture[];
  private readonly frente: THREE.MeshStandardMaterial;
  private readonly pagina: THREE.MeshStandardMaterial;
  private readonly folha: THREE.Mesh;
  private readonly geoFolha: THREE.BufferGeometry;

  constructor(capas: Capa[]) {
    const miolo = mioloPintado();
    this.mapas = capas.map(capaPintada);
    if (this.mapas.length === 0) this.mapas.push(miolo);

    this.frente = materialJornal(this.mapas[0]);
    this.pagina = materialJornal(this.mapas[0]);
    const verso = materialJornal(miolo);

    const exterior = malha(jornalAberto(false), this.frente);
    const interior = malha(jornalAberto(true), verso);
    this.geoFolha = geometriaFolha();
    this.folha = malha(this.geoFolha, this.pagina);

    exterior.name = 'Capa do jornal';
    interior.name = 'Miolo do jornal';
    this.folha.name = 'Folha em movimento';

    this.g = grupo(exterior, interior, this.folha);
    this.g.name = 'Diário da Chapa';
    this.vira(0);
  }

  mostra(i: number): void {
    const indice = Number.isFinite(i)
      ? Math.max(0, Math.min(this.mapas.length - 1, Math.trunc(i)))
      : 0;
    const mapa = this.mapas[indice];
    trocaMapa(this.frente, mapa);
    trocaMapa(this.pagina, mapa);
  }

  vira(k: number): void {
    const t = Number.isFinite(k) ? Math.max(0, Math.min(1, k)) : 0;
    this.folha.visible = t > 0 && t < 1;

    const pos = this.geoFolha.getAttribute('position');
    for (let j = 0; j <= FOLHA_Y; j++) {
      for (let i = 0; i <= FOLHA_X; i++) {
        const p = curvaPapel(i / FOLHA_X, j / FOLHA_Y, 1, t, true);
        const a = j * (FOLHA_X + 1) + i;
        pos.setXYZ(a, ...p);
        pos.setXYZ(a + VERTICES_FOLHA, ...p);
      }
    }

    pos.needsUpdate = true;
    this.geoFolha.computeVertexNormals();
  }
}
