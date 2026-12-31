import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { pinta, rnd, type Vec } from './base';

const PI = Math.PI;
const TAU = PI * 2;
const FRENTE: Vec = [-PI / 2, 0, 0];

type Perfil = [number, number, string];
type Cor = string | THREE.Color;

function padrao(
  r: number,
  m = 0,
  mapa?: THREE.Texture
): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({
    color: 0xffffff,
    vertexColors: true,
    roughness: r,
    metalness: m,
    map: mapa ?? null
  });
}

function pintado(mapa?: THREE.Texture): THREE.MeshBasicMaterial {
  return new THREE.MeshBasicMaterial({
    vertexColors: true,
    map: mapa ?? null
  });
}

function tom(c: Cor, intensidade: number): THREE.Color {
  return new THREE.Color(c).multiplyScalar(intensidade);
}

// Cada lote termina em uma única malha.
class Lote {
  private partes: THREE.BufferGeometry[] = [];
  readonly origem = new THREE.Matrix4();

  constructor(
    readonly material: THREE.Material,
    private readonly sombra = true,
    private readonly metrico = false
  ) {}

  local(x = 0, y = 0, z = 0, ry = 0): void {
    this.origem.makeRotationY(ry);
    this.origem.setPosition(x, y, z);
  }

  add(
    geo: THREE.BufferGeometry,
    cor: Cor,
    x = 0,
    y = 0,
    z = 0,
    rot?: Vec
  ): void {
    const a = geo.index ? geo.toNonIndexed() : geo;
    if (a !== geo) geo.dispose();

    const p = a.getAttribute('position');
    const n = a.getAttribute('normal');
    const uv = a.getAttribute('uv');

    if (!a.getAttribute('color')) {
      const rgb = new THREE.Color(cor);
      const cores = new Float32Array(p.count * 3);
      for (let i = 0; i < p.count; i++) {
        cores[3 * i] = rgb.r;
        cores[3 * i + 1] = rgb.g;
        cores[3 * i + 2] = rgb.b;
      }
      a.setAttribute('color', new THREE.BufferAttribute(cores, 3));
    }

    if (this.metrico && uv && n) {
      a.computeBoundingBox();
      const dim = new THREE.Vector3();
      a.boundingBox!.getSize(dim);
      const horizontal = dim.x > dim.y;
      const u0 = rnd(x * 47.6 + y * 103.2 + z * 27.1) * 4;
      const v0 = rnd(x * 133.4 - y * 73.8 + z * 18.2) * 4;

      for (let i = 0; i < p.count; i++) {
        const px = p.getX(i);
        const py = p.getY(i);
        const pz = p.getZ(i);
        const nx = Math.abs(n.getX(i));
        const ny = Math.abs(n.getY(i));
        const nz = Math.abs(n.getZ(i));

        let u: number;
        let v: number;

        if (nz >= nx && nz >= ny) {
          u = horizontal ? py : px;
          v = horizontal ? px : py;
        } else if (nx >= ny) {
          u = pz;
          v = py;
        } else {
          u = pz;
          v = px;
        }

        uv.setXY(i, u * 2.4 + u0, v * 0.86 + v0);
      }
    }

    if (!a.getAttribute('uv')) {
      a.setAttribute(
        'uv',
        new THREE.BufferAttribute(new Float32Array(p.count * 2), 2)
      );
    }

    if (!a.getAttribute('normal')) a.computeVertexNormals();

    if (rot) {
      a.applyMatrix4(
        new THREE.Matrix4().makeRotationFromEuler(
          new THREE.Euler(rot[0], rot[1], rot[2])
        )
      );
    }

    a.translate(x, y, z);
    a.applyMatrix4(this.origem);
    a.clearGroups();
    this.partes.push(a);
  }

  box(
    cor: Cor,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    rot?: Vec
  ): void {
    this.add(new THREE.BoxGeometry(w, h, d), cor, x, y, z, rot);
  }

  arred(
    cor: Cor,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    raio: number,
    rot?: Vec
  ): void {
    this.add(
      new RoundedBoxGeometry(w, h, d, 1, raio),
      cor, x, y, z, rot
    );
  }

  cil(
    cor: Cor,
    x: number,
    y: number,
    z: number,
    rt: number,
    rb: number,
    h: number,
    lados = 16,
    rot?: Vec
  ): void {
    this.add(
      new THREE.CylinderGeometry(rt, rb, h, lados),
      cor, x, y, z, rot
    );
  }

  disco(
    cor: Cor,
    x: number,
    y: number,
    z: number,
    raio: number,
    esp: number,
    lados = 20
  ): void {
    this.cil(cor, x, y, z, raio, raio, esp, lados, FRENTE);
  }

  barra(
    cor: Cor,
    a: Vec,
    b: Vec,
    raio: number,
    lados = 8,
    raioFinal = raio
  ): void {
    const inicio = new THREE.Vector3(...a);
    const fim = new THREE.Vector3(...b);
    const eixo = fim.clone().sub(inicio);
    const meio = inicio.clone().lerp(fim, 0.5);
    const geo = new THREE.CylinderGeometry(
      raioFinal, raio, eixo.length(), lados
    );

    geo.applyQuaternion(
      new THREE.Quaternion().setFromUnitVectors(
        new THREE.Vector3(0, 1, 0),
        eixo.normalize()
      )
    );

    this.add(geo, cor, meio.x, meio.y, meio.z);
  }

  tubo(
    cor: Cor,
    pontos: Vec[],
    raio: number,
    segmentos: number,
    lados = 6
  ): void {
    const caminho = new THREE.CatmullRomCurve3(
      pontos.map(p => new THREE.Vector3(...p))
    );

    this.add(
      new THREE.TubeGeometry(caminho, segmentos, raio, lados, false),
      cor
    );
  }

  quad(
    a: Vec,
    b: Vec,
    c: Vec,
    d: Vec,
    ca: Cor,
    cb: Cor = ca,
    cc: Cor = ca,
    cd: Cor = ca
  ): void {
    const geo = new THREE.BufferGeometry();
    const pontos = [a, b, c, a, c, d];
    const cores = [ca, cb, cc, ca, cc, cd].map(k => new THREE.Color(k));

    geo.setAttribute(
      'position',
      new THREE.Float32BufferAttribute(pontos.flat(), 3)
    );

    geo.setAttribute(
      'color',
      new THREE.Float32BufferAttribute(
        cores.flatMap(k => [k.r, k.g, k.b]), 3
      )
    );

    geo.setAttribute(
      'uv',
      new THREE.Float32BufferAttribute([
        0, 0, 0, 1, 1, 1,
        0, 0, 1, 1, 1, 0
      ], 2)
    );

    geo.computeVertexNormals();
    this.add(geo, '#ffffff');
  }

  fechar(pai: THREE.Group, nome: string): void {
    if (!this.partes.length) return;

    const geo = mergeGeometries(this.partes, false);
    if (!geo) throw new Error(`Falha ao agrupar ${nome}`);

    geo.computeBoundingSphere();

    const mesh = new THREE.Mesh(geo, this.material);
    mesh.name = nome;
    mesh.castShadow = this.sombra;
    mesh.receiveShadow = this.sombra;

    pai.add(mesh);

    for (const parte of this.partes) parte.dispose();
    this.partes = [];
  }
}

// Perfil contínuo com encontros em meia-esquadria.
function moldura(
  lote: Lote,
  x: number,
  y: number,
  z: number,
  w: number,
  h: number,
  perfil: Perfil[],
  aberta = false
): void {
  function cantos(inset: number, depth: number): Vec[] {
    const a = w / 2 - inset;
    const b = h / 2 - inset;
    return [
      [x - a, y - b, z - depth],
      [x - a, y + b, z - depth],
      [x + a, y + b, z - depth],
      [x + a, y - b, z - depth]
    ];
  }

  for (let i = 0; i < perfil.length - 1; i++) {
    const p = perfil[i];
    const q = perfil[i + 1];
    const a = cantos(p[0], p[1]);
    const b = cantos(q[0], q[1]);

    for (let j = 0; j < (aberta ? 3 : 4); j++) {
      const k = (j + 1) % 4;
      const f = [0.97, 1.07, 0.91, 0.85][j];

      lote.quad(
        a[j], a[k], b[k], b[j],
        tom(p[2], f), tom(p[2], f),
        tom(q[2], f), tom(q[2], f)
      );
    }
  }
}

function torneado(
  lote: Lote,
  cor: Cor,
  x: number,
  y: number,
  z: number,
  pontos: [number, number][],
  lados: number
): void {
  lote.add(
    new THREE.LatheGeometry(
      pontos.map(([r, altura]) => new THREE.Vector2(r, altura)),
      lados
    ),
    cor, x, y, z
  );
}

function texturaMadeira(): THREE.CanvasTexture {
  return pinta(512, 1024, c => {
    const im = c.createImageData(512, 1024);
    const dados = im.data;

    for (let y = 0; y < 1024; y++) {
      const v = y / 1024 * TAU;
      const curva = Math.sin(v) * 0.034 + Math.sin(v * 3) * 0.008;

      for (let x = 0; x < 512; x++) {
        const u = x / 512 * TAU;
        const fibra = u + curva * Math.sin(u * 3 + v)
          + 0.012 * Math.sin(7 * u - 2 * v)
          + 0.003 * Math.sin(27 * u + 3 * v);

        const veio = Math.sin(fibra * 29 + 2.4 * Math.sin(3 * u + v));
        const poro = Math.pow(Math.abs(Math.sin(fibra * 78)), 12);
        const ruido = rnd(x * 157.1 + y * 19.87);
        const fino = Math.sin(fibra * 167 + Math.sin(v * 8));

        const luz = 220 + 11 * veio - 17 * poro
          + 4 * fino + 8 * Math.sin(u * 5 + Math.sin(v))
          + (ruido - 0.5) * 11;

        const i = (y * 512 + x) * 4;
        dados[i] = luz + 6;
        dados[i + 1] = luz;
        dados[i + 2] = luz - 7;
        dados[i + 3] = 255;
      }
    }

    c.putImageData(im, 0, 0);

    for (let i = 0; i < 1200; i++) {
      const x = rnd(i * 43.71) * 512;
      const y = rnd(i * 83.39) * 1024;
      const l = 2 + rnd(i * 19.6) * 26;
      c.strokeStyle = i % 5
        ? 'rgba(69,40,24,0.13)'
        : 'rgba(255,243,216,0.24)';
      c.lineWidth = 0.3 + rnd(i * 2.17) * 0.8;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + Math.sin(y * 0.016) * 0.7, y + l);
      c.stroke();
    }
  }, true);
}

function texturaTinta(): THREE.CanvasTexture {
  return pinta(256, 256, c => {
    const im = c.createImageData(256, 256);

    for (let y = 0; y < 256; y++) {
      for (let x = 0; x < 256; x++) {
        const i = (y * 256 + x) * 4;
        const a = x / 256 * TAU;
        const b = y / 256 * TAU;
        const valor = 243 + 3 * Math.sin(3 * a + Math.sin(4 * b))
          + 2 * Math.cos(5 * b - Math.cos(6 * a))
          + (rnd(x * 61.6 + y * 351.2) - 0.5) * 15;

        im.data[i] = valor;
        im.data[i + 1] = valor;
        im.data[i + 2] = valor;
        im.data[i + 3] = 255;
      }
    }

    c.putImageData(im, 0, 0);
  }, true);
}

function atlasSala(): THREE.CanvasTexture {
  return pinta(1024, 1024, c => {
    c.fillStyle = '#b8b1a0';
    c.fillRect(0, 0, 1024, 1024);

    // Mostrador.
    c.save();
    c.translate(256, 256);

    const fundo = c.createRadialGradient(-65, -80, 15, 0, 0, 253);
    fundo.addColorStop(0, '#cbc5b7');
    fundo.addColorStop(0.84, '#bdb8a9');
    fundo.addColorStop(1, '#918b7d');
    c.fillStyle = fundo;
    c.fillRect(-256, -256, 512, 512);

    c.strokeStyle = '#655f54';
    c.lineWidth = 2;
    c.beginPath();
    c.arc(0, 0, 231, 0, TAU);
    c.stroke();

    for (let i = 0; i < 60; i++) {
      c.save();
      c.rotate(i * TAU / 60);
      c.fillStyle = i % 5 ? '#57574e' : '#252e30';
      c.fillRect(
        i % 5 ? -1.5 : -3.5,
        -221,
        i % 5 ? 3 : 7,
        i % 5 ? 9 : 19
      );
      c.restore();
    }

    c.fillStyle = '#30383a';
    c.font = '800 40px Poppins';
    c.textAlign = 'center';
    c.textBaseline = 'middle';

    for (let i = 1; i <= 12; i++) {
      const ang = i * PI / 6;
      c.fillText(String(i), Math.sin(ang) * 173, -Math.cos(ang) * 173 + 2);
    }

    function ponteiro(ang: number, comprimento: number, largura: number): void {
      c.save();
      c.rotate(ang);
      c.shadowColor = 'rgba(22,22,20,0.42)';
      c.shadowOffsetX = 3;
      c.shadowOffsetY = 5;
      c.shadowBlur = 3;
      c.fillStyle = '#263337';
      c.beginPath();
      c.moveTo(-largura * 0.45, 24);
      c.lineTo(-largura * 0.5, -comprimento + 20);
      c.lineTo(0, -comprimento);
      c.lineTo(largura * 0.5, -comprimento + 20);
      c.lineTo(largura * 0.45, 24);
      c.closePath();
      c.fill();
      c.restore();
    }

    ponteiro((11 + 50 / 60) * PI / 6, 126, 17);
    ponteiro(50 * TAU / 60, 193, 10);

    c.fillStyle = '#7a6041';
    c.beginPath();
    c.arc(0, 0, 12, 0, TAU);
    c.fill();

    c.fillStyle = '#b09b75';
    c.beginPath();
    c.arc(-2, -2, 5, 0, TAU);
    c.fill();
    c.restore();

    // Etiqueta do extintor.
    c.save();
    c.translate(512, 0);
    c.fillStyle = '#bcb8a7';
    c.fillRect(0, 0, 512, 640);
    c.fillStyle = '#762f2a';
    c.fillRect(0, 0, 512, 117);
    c.fillStyle = '#cdc6af';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.font = '900 46px Poppins';
    c.fillText('EXTINTOR', 256, 59);

    c.fillStyle = '#323c3c';
    c.font = '800 31px Poppins';
    c.fillText('PÓ QUÍMICO', 256, 161);

    for (let i = 0; i < 3; i++) {
      const x = 96 + i * 160;
      c.fillStyle = ['#456355', '#873d34', '#385367'][i];
      c.beginPath();
      c.arc(x, 248, 49, 0, TAU);
      c.fill();
      c.fillStyle = '#cfc9bd';
      c.font = '900 55px Poppins';
      c.fillText(['A', 'B', 'C'][i], x, 249);
    }

    c.strokeStyle = '#5a5447';
    c.lineWidth = 3;
    c.beginPath();
    c.moveTo(31, 318);
    c.lineTo(481, 318);
    c.stroke();

    c.fillStyle = '#393c36';
    c.textAlign = 'left';
    c.font = '700 23px "JetBrains Mono"';
    c.fillText('1  RETIRE O PINO', 35, 366);
    c.fillText('2  APONTE PARA A BASE', 35, 416);
    c.fillText('3  APERTE A ALAVANCA', 35, 466);

    c.fillStyle = '#807b69';
    for (let i = 0; i < 5; i++) {
      c.fillRect(36, 504 + i * 13, 280 + rnd(71 + i) * 158, 4);
    }

    c.fillStyle = '#762f2a';
    c.fillRect(0, 590, 512, 50);
    c.fillStyle = '#c9c2ae';
    c.font = '800 26px Poppins';
    c.textAlign = 'center';
    c.fillText('4 kg', 256, 615);
    c.restore();

    // Manômetro.
    c.save();
    c.translate(128, 640);
    c.fillStyle = '#b7b3a2';
    c.fillRect(-128, -128, 256, 256);
    c.lineWidth = 20;

    for (let i = 0; i < 3; i++) {
      c.strokeStyle = ['#913e32', '#46764b', '#913e32'][i];
      c.beginPath();
      c.arc(0, 0, 84, PI * (0.82 + i * 0.45), PI * (1.27 + i * 0.45));
      c.stroke();
    }

    c.strokeStyle = '#293333';
    c.lineWidth = 8;
    c.beginPath();
    c.moveTo(2, 12);
    c.lineTo(-10, -83);
    c.stroke();
    c.fillStyle = '#343a39';
    c.beginPath();
    c.arc(0, 0, 11, 0, TAU);
    c.fill();
    c.restore();

    for (let i = 0; i < 4; i++) {
      const x = i * 128;
      c.fillStyle = '#b1aa92';
      c.fillRect(x, 800, 128, 80);
      c.strokeStyle = '#716957';
      c.lineWidth = 3;
      c.strokeRect(x + 4, 804, 120, 72);
      c.fillStyle = '#343d3d';
      c.font = '700 38px "JetBrains Mono"';
      c.textBaseline = 'middle';
      c.textAlign = 'center';
      c.fillText(`0${i + 1}`, x + 64, 841);
    }
  });
}

function recorte(
  geo: THREE.BufferGeometry,
  x: number,
  y: number,
  w: number,
  h: number
): THREE.BufferGeometry {
  const uv = geo.getAttribute('uv');

  for (let i = 0; i < uv.count; i++) {
    uv.setXY(
      i,
      (x + uv.getX(i) * w) / 1024,
      1 - (y + (1 - uv.getY(i)) * h) / 1024
    );
  }

  return geo;
}

function paredeSala(
  tinta: Lote,
  madeira: Lote,
  metal: Lote
): void {
  tinta.box('#293e47', -2.43, 1.55, 4.6, 3.8, 3.2, 0.14);
  tinta.box('#293e47', 2.44, 1.55, 4.6, 3.78, 3.2, 0.14);
  tinta.box('#293e47', 0.01, 2.675, 4.6, 1.08, 0.95, 0.14);

  const lados: [number, number][] = [
    [-4.33, -0.606],
    [0.626, 4.33]
  ];

  for (const [a, b] of lados) {
    const meio = (a + b) / 2;
    const largura = b - a;

    tinta.box('#151f25', meio, 0.467, 4.516, largura, 0.934, 0.026);
    madeira.box('#263b3d', meio, 0.466, 4.499, largura, 0.874, 0.024);

    const n = 5;
    const passo = largura / n;

    for (let i = 0; i < n; i++) {
      const x = a + (i + 0.5) * passo;
      const f = 0.965 + rnd(i * 52.6 + a * 7.4) * 0.065;

      madeira.box(
        tom('#294143', f),
        x, 0.498, 4.482,
        passo - 0.096, 0.67, 0.014
      );

      moldura(madeira, x, 0.498, 4.482, passo - 0.065, 0.709, [
        [0, 0, '#17292c'],
        [0.009, 0.012, '#3a5050'],
        [0.018, 0.015, '#304849'],
        [0.025, 0.007, '#1b3032'],
        [0.031, 0.005, '#273e40']
      ]);

      if (i > 0) {
        madeira.box(
          '#314749', a + i * passo, 0.493, 4.475,
          0.044, 0.757, 0.024
        );
      }
    }

    madeira.box('#17262b', meio, 0.061, 4.47, largura, 0.122, 0.046);
    madeira.box('#253437', meio, 0.126, 4.461, largura, 0.022, 0.056);
    madeira.box('#111c23', meio, 0.014, 4.442, largura, 0.028, 0.018);

    madeira.box('#19292d', meio, 0.878, 4.476, largura, 0.056, 0.036);
    madeira.box('#34484a', meio, 0.91, 4.463, largura, 0.037, 0.05);
    madeira.box('#3b504e', meio, 0.94, 4.452, largura, 0.02, 0.066);
    madeira.box('#202e32', meio, 0.953, 4.477, largura, 0.008, 0.051);

    metal.box('#786349', meio, 0.892, 4.441, largura, 0.006, 0.009);

    madeira.box('#1c2b30', meio, 3.1, 4.503, largura, 0.07, 0.044);
    madeira.box('#35464a', meio, 3.054, 4.491, largura, 0.018, 0.056);
  }

  madeira.box('#1c2b30', 0.01, 3.1, 4.503, 1.232, 0.07, 0.044);
  madeira.box('#35464a', 0.01, 3.054, 4.491, 1.232, 0.018, 0.056);

  // Ombreiras e travessa superior.
  madeira.box('#432e24', -0.522, 1.1, 4.599, 0.02, 2.2, 0.144);
  madeira.box('#432e24', 0.538, 1.1, 4.599, 0.024, 2.2, 0.144);
  madeira.box('#432e24', 0.007, 2.197, 4.599, 1.038, 0.006, 0.144);

  madeira.box('#261e1b', -0.523, 1.1, 4.517, 0.036, 2.2, 0.028);
  madeira.box('#261e1b', 0.533, 1.1, 4.517, 0.034, 2.2, 0.028);
  madeira.box('#261e1b', 0.005, 2.205, 4.517, 1.086, 0.034, 0.028);

  moldura(madeira, 0.01, 1.111, 4.529, 1.252, 2.374, [
    [0, 0, '#171b1c'],
    [0.008, 0.014, '#2f2721'],
    [0.015, 0.031, '#604638'],
    [0.023, 0.035, '#50382c'],
    [0.032, 0.028, '#39281f'],
    [0.041, 0.024, '#463126'],
    [0.067, 0.024, '#493327'],
    [0.075, 0.035, '#674b36'],
    [0.083, 0.038, '#4f382a'],
    [0.091, 0.023, '#30221c']
  ], true);

  for (const x of [-0.568, 0.588]) {
    madeira.box('#372820', x, 0.081, 4.487, 0.111, 0.162, 0.071);
    madeira.box('#533b2c', x, 0.163, 4.477, 0.118, 0.022, 0.077);
  }

  // Contra-testa e cavidade do trinco.
  metal.box('#8b775d', -0.509, 1.01, 4.57, 0.009, 0.163, 0.072);
  tinta.box('#171b1b', -0.502, 1.046, 4.563, 0.008, 0.037, 0.029);
  tinta.box('#171b1b', -0.502, 0.967, 4.563, 0.008, 0.034, 0.023);

  // Soleira quase rente ao piso.
  madeira.box('#36291f', 0.007, -0.007, 4.591, 1.042, 0.02, 0.218);
  metal.box('#8a7759', 0.007, 0.002, 4.493, 1.04, 0.006, 0.029);
  metal.box('#655941', 0.007, 0.002, 4.674, 1.04, 0.006, 0.025);
  tinta.box('#191f21', 0.007, 0.003, 4.646, 1.04, 0.004, 0.012);
}

function montaFolha(
  madeira: Lote,
  metal: Lote,
  escuro: Lote,
  fixo: Lote
): void {
  madeira.box('#483025', -0.5, 1.099, 0, 1, 2.18, 0.036);

  for (const lado of [1, -1]) {
    const ang = lado === 1 ? 0 : PI;
    madeira.local(-0.5, 0, 0, ang);
    metal.local(-0.5, 0, 0, ang);
    escuro.local(-0.5, 0, 0, ang);

    const largura = 0.978;

    madeira.box('#54372a', 0, 1.099, -0.021, largura, 2.17, 0.012);

    for (const x of [-0.432, 0.432]) {
      madeira.box('#57392a', x, 1.099, -0.027, 0.112, 2.164, 0.012);
    }

    madeira.box('#503426', 0, 0.097, -0.027, 0.752, 0.168, 0.012);
    madeira.box('#503426', 0, 0.969, -0.027, 0.752, 0.196, 0.012);
    madeira.box('#593b2b', 0, 2.116, -0.027, 0.752, 0.124, 0.012);
    madeira.box('#503426', 0, 1.558, -0.027, 0.074, 0.99, 0.012);

    function almofada(
      x: number,
      y: number,
      w: number,
      h: number,
      semente: number
    ): void {
      madeira.box('#291c18', x, y, -0.028, w, h, 0.009);

      moldura(madeira, x, y, -0.032, w, h, [
        [0, 0, '#2b1d18'],
        [0.006, 0.006, '#684733'],
        [0.012, 0.012, '#74513a'],
        [0.019, 0.013, '#543628'],
        [0.025, 0.006, '#39251d'],
        [0.031, 0.003, '#281b17'],
        [0.038, 0.004, '#3a271f'],
        [0.055, 0.012, '#63422f'],
        [0.062, 0.014, '#553729']
      ]);

      madeira.box(
        tom('#62412f', 0.94 + rnd(semente) * 0.085),
        x, y, -0.041,
        w - 0.124, h - 0.124, 0.011
      );
    }

    almofada(-0.206, 1.559, 0.332, 0.977, 11 + lado);
    almofada(0.206, 1.559, 0.332, 0.977, 39 + lado);
    almofada(0, 0.526, 0.744, 0.674, 67 + lado);

    // Filete acompanhando o perímetro.
    moldura(madeira, 0, 1.099, -0.033, 0.944, 2.12, [
      [0, 0, '#38261e'],
      [0.004, 0.004, '#71503a'],
      [0.009, 0.004, '#503628'],
      [0.013, 0, '#39261e']
    ]);

    const x = -0.419 * lado;
    const sentido = lado;

    escuro.arred('#28221f', x, 1.003, -0.036, 0.069, 0.222, 0.014, 0.006);
    metal.arred('#8f7858', x, 1.003, -0.045, 0.06, 0.21, 0.012, 0.005);

    for (const y of [0.915, 1.091]) {
      metal.disco('#b39a74', x, y, -0.054, 0.0054, 0.005, 10);
      escuro.box('#3a3129', x, y, -0.058, 0.006, 0.0014, 0.002,
        [0, 0, 0.4 + rnd(y * 91) * 1.4]);
    }

    metal.disco('#675740', x, 1.045, -0.054, 0.026, 0.012, 20);
    metal.disco('#ae9671', x, 1.045, -0.063, 0.021, 0.012, 20);
    metal.disco('#8e7858', x, 1.045, -0.082, 0.012, 0.035, 14);

    metal.tubo('#b19a76', [
      [x, 1.045, -0.087],
      [x + sentido * 0.009, 1.045, -0.103],
      [x + sentido * 0.043, 1.043, -0.108],
      [x + sentido * 0.113, 1.04, -0.108],
      [x + sentido * 0.129, 1.039, -0.102]
    ], 0.0125, 9, 8);

    metal.barra(
      '#967e5c',
      [x + sentido * 0.033, 1.043, -0.108],
      [x + sentido * 0.118, 1.04, -0.108],
      0.0145, 10, 0.0115
    );

    metal.disco('#b49b71', x, 0.963, -0.056, 0.018, 0.013, 18);
    metal.disco('#6f5d45', x, 0.963, -0.065, 0.012, 0.008, 16);
    escuro.disco('#191e20', x, 0.966, -0.071, 0.0058, 0.005, 12);
    escuro.box('#191e20', x, 0.957, -0.072, 0.006, 0.014, 0.005);

    // Olho mágico.
    escuro.disco('#30251e', 0, 1.568, -0.037, 0.024, 0.01, 20);
    metal.disco('#aa916a', 0, 1.568, -0.044, 0.02, 0.011, 20);
    metal.disco('#715f48', 0, 1.568, -0.052, 0.014, 0.007, 18);
    escuro.disco('#14232a', 0, 1.568, -0.058, 0.0105, 0.006, 18);

    if (lado === 1) {
      metal.disco('#a0a28e', 0.003, 1.572, -0.063, 0.0026, 0.003, 8);

      metal.box('#756043', 0, 0.057, -0.038, 0.89, 0.041, 0.009);
      for (const sx of [-0.42, 0.42]) {
        metal.disco('#a88b61', sx, 0.057, -0.045, 0.004, 0.005, 8);
      }
    }
  }

  madeira.local();
  metal.local();
  escuro.local();

  // Chapa da fechadura na borda móvel.
  metal.box('#907b5d', -1.002, 1.002, 0, 0.006, 0.198, 0.032);
  metal.box('#af9771', -1.006, 1.045, 0, 0.009, 0.024, 0.019);
  metal.box('#665744', -1.005, 0.963, 0, 0.008, 0.026, 0.015);

  for (const altura of [0.255, 1.099, 1.942]) {
    const y = altura;

    fixo.box('#806b50', 0.52, y, 4.56, 0.043, 0.116, 0.008);
    fixo.box('#937e60', 0.53, y, 4.535, 0.012, 0.115, 0.05);

    metal.box('#8d7657', -0.036, y, -0.037, 0.048, 0.112, 0.009);
    metal.box('#766044', -0.012, y, -0.021, 0.01, 0.112, 0.034);

    for (const dy of [-0.034, 0.034]) {
      metal.disco('#b49b77', -0.041, y + dy, -0.044, 0.005, 0.005, 10);
      escuro.box('#40352b', -0.041, y + dy, -0.048, 0.006, 0.0015, 0.002,
        [0, 0, dy * 19]);
    }

    for (let j = 0; j < 5; j++) {
      const yy = y + (j - 2) * 0.025;

      if (j % 2 === 0) {
        fixo.cil('#9c8563', 0.5, yy, 4.56, 0.012, 0.012, 0.023, 12);
      } else {
        metal.cil('#b09a74', 0, yy, 0, 0.012, 0.012, 0.023, 12);
      }
    }

    fixo.cil('#b29b74', 0.5, y + 0.066, 4.56, 0.008, 0.013, 0.009, 12);
    fixo.cil('#746044', 0.5, y - 0.064, 4.56, 0.012, 0.009, 0.006, 12);
  }
}

function objetosParede(
  tinta: Lote,
  madeira: Lote,
  metal: Lote,
  impresso: Lote,
  vidro: Lote
): void {
  // Placa e tecla.
  const sx = 0.817;
  tinta.arred('#16252b', sx, 1.216, 4.517, 0.104, 0.16, 0.026, 0.009);
  tinta.arred('#918b79', sx, 1.221, 4.502, 0.092, 0.148, 0.026, 0.009);
  tinta.box('#434b48', sx, 1.221, 4.485, 0.052, 0.077, 0.012);
  tinta.arred('#aaa28e', sx, 1.223, 4.477, 0.044, 0.066, 0.018,
    0.005, [-0.12, 0, 0]);

  for (const y of [1.166, 1.276]) {
    metal.disco('#686656', sx, y, 4.483, 0.0038, 0.005, 8);
  }

  // Relógio, 23h50.
  const cx = 1.65;
  const cy = 2.15;
  tinta.disco('#18282d', cx - 0.006, cy - 0.011, 4.52, 0.291, 0.017, 48);
  madeira.disco('#372c24', cx, cy, 4.487, 0.282, 0.071, 48);
  metal.disco('#88775d', cx, cy, 4.45, 0.271, 0.015, 48);
  tinta.disco('#263132', cx, cy, 4.44, 0.258, 0.013, 48);
  metal.disco('#a08b68', cx, cy, 4.433, 0.249, 0.009, 48);

  const face = recorte(
    new THREE.CircleGeometry(0.241, 56), 0, 0, 512, 512
  );
  impresso.add(face, '#ffffff', cx, cy, 4.425, [0, PI, 0]);

  // Moldura vazia. O vidro fica exatamente em z = 4.47.
  const fx = -1.55;
  const fy = 1.62;

  tinta.box('#18272c', fx - 0.007, fy - 0.011, 4.521, 1.011, 0.712, 0.016);
  madeira.box('#362a22', fx, fy, 4.504, 0.994, 0.694, 0.035);
  tinta.box('#343e3e', fx, fy, 4.485, 0.91, 0.61, 0.012);

  moldura(madeira, fx, fy, 4.519, 1, 0.7, [
    [0, 0, '#211e1b'],
    [0.005, 0.032, '#4a3529'],
    [0.012, 0.055, '#71503a'],
    [0.021, 0.06, '#573c2c'],
    [0.035, 0.058, '#493327'],
    [0.043, 0.05, '#30241e'],
    [0.052, 0.047, '#5d4431'],
    [0.056, 0.038, '#32271f']
  ]);

  moldura(metal, fx, fy, 4.468, 0.92, 0.62, [
    [0, 0, '#66543e'],
    [0.004, 0.006, '#a38c66'],
    [0.009, 0.004, '#7b694d']
  ]);

  vidro.add(
    new THREE.PlaneGeometry(0.896, 0.596),
    '#b0c5c5', fx, fy, 4.47, [0, PI, 0]
  );

  // Quadro de chaves.
  const kx = 1.49;
  const ky = 1.355;

  tinta.box('#14242a', kx - 0.007, ky - 0.009, 4.516, 0.5, 0.427, 0.025);
  madeira.box('#4b3428', kx, ky, 4.493, 0.49, 0.417, 0.048);
  tinta.box('#223333', kx, ky, 4.462, 0.443, 0.368, 0.019);

  moldura(madeira, kx, ky, 4.485, 0.49, 0.417, [
    [0, 0, '#33271f'],
    [0.006, 0.04, '#6a4b36'],
    [0.017, 0.046, '#543b2b'],
    [0.026, 0.04, '#3b2b22'],
    [0.031, 0.028, '#251e1a']
  ]);

  madeira.box('#473327', kx, ky + 0.056, 4.446, 0.425, 0.033, 0.023);

  for (let i = 0; i < 4; i++) {
    const x = kx + (1.5 - i) * 0.099;
    const y = ky + 0.058;

    impresso.add(
      recorte(new THREE.PlaneGeometry(0.061, 0.037), i * 128, 800, 128, 80),
      '#ffffff', x, ky + 0.119, 4.447, [0, PI, 0]
    );

    metal.barra('#ad9369', [x, y, 4.438], [x, y - 0.004, 4.406], 0.004, 7);
    metal.barra('#af9975', [x, y - 0.004, 4.406], [x, y + 0.008, 4.4], 0.004, 7);

    if (i === 2) continue;

    const desvio = (rnd(i * 33.4 + 21) - 0.5) * 0.026;
    const argola = new THREE.TorusGeometry(0.018, 0.0028, 5, 12);

    metal.add(argola, '#ac9976', x, y - 0.018, 4.407, [0, 0.13 * i, 0]);

    const ax = x + desvio;
    const ay = y - 0.058;

    metal.disco('#ac9369', ax, ay, 4.41, 0.012, 0.006, 12);
    metal.barra('#a48e6c', [ax, ay, 4.41], [ax + desvio, ay - 0.063, 4.41],
      0.0045, 7);

    for (let j = 0; j < 2; j++) {
      metal.box(
        '#927a54',
        ax + desvio + 0.005,
        ay - 0.053 - j * 0.009,
        4.41, 0.014 - j * 0.003, 0.005, 0.006
      );
    }

    tinta.arred(
      ['#80483a', '#526d68', '#42535a', '#82734e'][i],
      x - 0.014, y - 0.073, 4.392,
      0.03, 0.063, 0.007, 0.003,
      [0, 0, -0.15 + desvio * 8]
    );
  }
}

function extintor(
  tinta: Lote,
  metal: Lote,
  impresso: Lote
): void {
  const x = -2.57;
  const y = 0.225;
  const z = 4.308;

  tinta.box('#20292a', x, y + 0.302, 4.426, 0.105, 0.464, 0.044);
  metal.box('#514d40', x, y + 0.14, 4.401, 0.175, 0.035, 0.08);
  metal.box('#544d3e', x, y + 0.483, 4.402, 0.144, 0.064, 0.082);

  torneado(tinta, '#92372e', x, y, z, [
    [0, 0.008],
    [0.071, 0.008],
    [0.089, 0.017],
    [0.098, 0.035],
    [0.101, 0.065],
    [0.101, 0.425],
    [0.098, 0.451],
    [0.09, 0.47],
    [0.071, 0.489],
    [0.045, 0.5],
    [0.033, 0.503],
    [0.033, 0.521],
    [0, 0.521]
  ], 24);

  tinta.cil('#282b29', x, y + 0.018, z, 0.103, 0.105, 0.034, 24);
  tinta.cil('#6e2d26', x, y + 0.047, z, 0.103, 0.103, 0.012, 24);
  tinta.cil('#762e27', x, y + 0.416, z, 0.104, 0.104, 0.012, 24);

  const faixa = new THREE.CylinderGeometry(
    0.106, 0.106, 0.252, 20, 1, true, PI - 0.93, 1.86
  );

  impresso.add(
    recorte(faixa, 512, 0, 512, 640),
    '#ffffff', x, y + 0.267, z
  );

  metal.cil('#8e7957', x, y + 0.527, z, 0.032, 0.035, 0.031, 16);
  metal.cil('#a38a62', x, y + 0.555, z, 0.019, 0.025, 0.036, 12);

  tinta.box('#342e28', x - 0.043, y + 0.571, z, 0.14, 0.017, 0.039,
    [0, 0, -0.065]);
  tinta.box('#783029', x - 0.042, y + 0.604, z, 0.145, 0.017, 0.032,
    [0, 0, 0.19]);

  metal.barra(
    '#8c7958', [x + 0.008, y + 0.579, z + 0.023],
    [x + 0.008, y + 0.579, z - 0.041], 0.004, 8
  );

  metal.add(
    new THREE.TorusGeometry(0.014, 0.0027, 5, 12),
    '#ac9674', x + 0.008, y + 0.565, z - 0.043
  );

  metal.disco('#887557', x, y + 0.548, z - 0.044, 0.027, 0.029, 18);

  impresso.add(
    recorte(new THREE.CircleGeometry(0.022, 20), 0, 512, 256, 256),
    '#ffffff', x, y + 0.548, z - 0.063, [0, PI, 0]
  );

  tinta.tubo('#242824', [
    [x + 0.019, y + 0.55, z],
    [x + 0.094, y + 0.545, z],
    [x + 0.136, y + 0.47, z - 0.012],
    [x + 0.143, y + 0.332, z - 0.019],
    [x + 0.132, y + 0.189, z - 0.024],
    [x + 0.117, y + 0.118, z - 0.042]
  ], 0.0115, 18, 7);

  tinta.barra(
    '#343933', [x + 0.118, y + 0.128, z - 0.04],
    [x + 0.101, y + 0.055, z - 0.055], 0.014, 9, 0.022
  );

  metal.box('#645b46', x + 0.111, y + 0.239, z - 0.018,
    0.05, 0.022, 0.036);

  tinta.box('#662b26', x, 1.225, 4.51, 0.167, 0.184, 0.028);
  tinta.box('#b2ab92', x, 1.229, 4.491, 0.122, 0.139, 0.012);
  tinta.box('#82332a', x, 1.213, 4.481, 0.042, 0.071, 0.009);
  tinta.box('#82332a', x, 1.258, 4.481, 0.051, 0.012, 0.009);
  tinta.box('#82332a', x + 0.031, 1.232, 4.481, 0.009, 0.052, 0.009,
    [0, 0, 0.21]);
}

const LARGURA_HALL = 8.8;
const ALTURA_HALL = 2.84;
const INICIO_HALL = 4.665;
const FUNDO_HALL = 7.4;
const PROF_HALL = FUNDO_HALL - INICIO_HALL;

function papelCorredor(): THREE.CanvasTexture {
  return pinta(2048, 768, c => {
    const sx = 2048 / LARGURA_HALL;
    const sy = 768 / ALTURA_HALL;
    c.setTransform(-sx, 0, 0, -sy, 1024, 768);

    const fundo = c.createLinearGradient(0, 0, 0, ALTURA_HALL);
    fundo.addColorStop(0, '#777e78');
    fundo.addColorStop(0.35, '#b6b8a9');
    fundo.addColorStop(0.39, '#a4a999');
    fundo.addColorStop(0.42, '#d5d3bf');
    fundo.addColorStop(0.79, '#dddaca');
    fundo.addColorStop(0.97, '#b6bbae');
    fundo.addColorStop(1, '#838d85');
    c.fillStyle = fundo;
    c.fillRect(-4.4, 0, 8.8, ALTURA_HALL);

    for (let i = -44; i <= 44; i++) {
      const x = i * 0.103;
      c.fillStyle = 'rgba(72,90,76,0.052)';
      c.fillRect(x, 1.03, 0.017, 1.81);
      c.fillStyle = 'rgba(255,248,215,0.085)';
      c.fillRect(x + 0.018, 1.03, 0.006, 1.81);
    }

    c.lineWidth = 0.003;
    c.strokeStyle = 'rgba(81,98,83,0.075)';

    for (let i = -22; i < 22; i++) {
      for (let j = 0; j < 9; j++) {
        const x = i * 0.206 + (j % 2) * 0.103;
        const y = 1.12 + j * 0.206;
        c.beginPath();
        c.moveTo(x, y - 0.072);
        c.quadraticCurveTo(x + 0.08, y, x, y + 0.072);
        c.quadraticCurveTo(x - 0.08, y, x, y - 0.072);
        c.stroke();
      }
    }

    // Banhos de luz das arandelas.
    for (const x of [0.505, -1.86, 2.74]) {
      c.save();
      c.translate(x, 1.83);
      c.scale(0.76, 1.09);

      const luz = c.createRadialGradient(0, 0, 0.02, 0, 0, 0.99);
      luz.addColorStop(0, 'rgba(255,255,247,0.89)');
      luz.addColorStop(0.32, 'rgba(255,250,227,0.54)');
      luz.addColorStop(0.73, 'rgba(255,248,220,0.17)');
      luz.addColorStop(1, 'rgba(255,245,207,0)');

      c.fillStyle = luz;
      c.fillRect(-1, -1, 2, 2);
      c.restore();

      const sombra = c.createRadialGradient(
        x - 0.024, 1.76, 0.02, x - 0.024, 1.76, 0.2
      );
      sombra.addColorStop(0, 'rgba(70,77,69,0.36)');
      sombra.addColorStop(1, 'rgba(70,77,69,0)');
      c.fillStyle = sombra;
      c.fillRect(x - 0.25, 1.51, 0.5, 0.5);
    }

    // Sombra dos portais e do rodapé.
    for (const x of [-1.43, 0.07]) {
      const s = c.createLinearGradient(x - 0.1, 0, x + 0.1, 0);
      s.addColorStop(0, 'rgba(53,66,59,0)');
      s.addColorStop(0.5, 'rgba(53,66,59,0.32)');
      s.addColorStop(1, 'rgba(53,66,59,0)');
      c.fillStyle = s;
      c.fillRect(x - 0.1, 0, 0.2, 2.28);
    }

    const pe = c.createLinearGradient(0, 0.08, 0, 0.28);
    pe.addColorStop(0, 'rgba(32,44,44,0.39)');
    pe.addColorStop(1, 'rgba(32,44,44,0)');
    c.fillStyle = pe;
    c.fillRect(-4.4, 0.08, 8.8, 0.2);

    const vaso = c.createRadialGradient(0.92, 0.44, 0.06, 0.92, 0.44, 0.58);
    vaso.addColorStop(0, 'rgba(42,61,49,0.37)');
    vaso.addColorStop(1, 'rgba(42,61,49,0)');
    c.fillStyle = vaso;
    c.fillRect(0.3, 0, 1.25, 1.1);

    c.resetTransform();

    for (let i = 0; i < 25500; i++) {
      c.fillStyle = i % 2
        ? 'rgba(55,70,58,0.046)'
        : 'rgba(255,249,225,0.08)';
      c.fillRect(rnd(i * 14.31) * 2048, rnd(i * 43.17) * 768, 1.3, 1.3);
    }
  });
}

function carpeteCorredor(): THREE.CanvasTexture {
  return pinta(1536, 768, c => {
    const sx = 1536 / LARGURA_HALL;
    const sy = 768 / PROF_HALL;
    c.setTransform(sx, 0, 0, sy, 768, -INICIO_HALL * sy);

    const fundo = c.createLinearGradient(0, INICIO_HALL, 0, FUNDO_HALL);
    fundo.addColorStop(0, '#434e4d');
    fundo.addColorStop(0.11, '#667a77');
    fundo.addColorStop(0.44, '#879a8e');
    fundo.addColorStop(0.83, '#89988b');
    fundo.addColorStop(1, '#4c625e');
    c.fillStyle = fundo;
    c.fillRect(-4.4, INICIO_HALL, 8.8, PROF_HALL);

    c.fillStyle = 'rgba(61,82,76,0.34)';
    c.fillRect(-4.4, 5.125, 8.8, 1.79);

    for (const z of [5.125, 6.915]) {
      c.fillStyle = '#455f5c';
      c.fillRect(-4.4, z - 0.062, 8.8, 0.124);
      c.fillStyle = '#b2aa82';
      c.fillRect(-4.4, z - 0.039, 8.8, 0.013);
      c.fillRect(-4.4, z + 0.025, 8.8, 0.013);
      c.fillStyle = '#718078';
      c.fillRect(-4.4, z - 0.011, 8.8, 0.022);
    }

    c.strokeStyle = 'rgba(181,188,155,0.17)';
    c.lineWidth = 0.006;

    for (let i = -25; i <= 25; i++) {
      for (let j = 0; j < 9; j++) {
        const x = i * 0.189 + (j % 2) * 0.0945;
        const z = 5.264 + j * 0.189;
        c.beginPath();
        c.moveTo(x, z - 0.047);
        c.lineTo(x + 0.047, z);
        c.lineTo(x, z + 0.047);
        c.lineTo(x - 0.047, z);
        c.closePath();
        c.stroke();
      }
    }

    c.save();
    c.translate(-0.08, 6.22);
    c.scale(1.35, 0.92);
    const luz = c.createRadialGradient(0, 0, 0, 0, 0, 1.34);
    luz.addColorStop(0, 'rgba(240,239,202,0.3)');
    luz.addColorStop(1, 'rgba(240,239,202,0)');
    c.fillStyle = luz;
    c.fillRect(-1.4, -1.4, 2.8, 2.8);
    c.restore();

    c.save();
    c.translate(0.86, 6.845);
    c.scale(1, 0.73);
    const sombra = c.createRadialGradient(0, 0, 0.1, 0, 0, 0.45);
    sombra.addColorStop(0, 'rgba(13,31,28,0.7)');
    sombra.addColorStop(1, 'rgba(13,31,28,0)');
    c.fillStyle = sombra;
    c.fillRect(-0.5, -0.5, 1, 1);
    c.restore();

    c.resetTransform();

    for (let i = 0; i < 76000; i++) {
      const x = rnd(i * 36.57) * 1536;
      const y = rnd(i * 93.17) * 768;
      c.fillStyle = i % 3
        ? 'rgba(23,46,44,0.13)'
        : 'rgba(227,221,184,0.19)';
      c.fillRect(x, y, 0.65 + rnd(i * 5.2), 1 + rnd(i * 15.7) * 2);
    }
  });
}

function acoElevador(): THREE.CanvasTexture {
  return pinta(512, 1024, c => {
    const aco = c.createLinearGradient(0, 0, 512, 0);
    aco.addColorStop(0, '#7a8681');
    aco.addColorStop(0.045, '#a0aaa1');
    aco.addColorStop(0.24, '#b9beb0');
    aco.addColorStop(0.44, '#a3afa7');
    aco.addColorStop(0.67, '#c1c5b7');
    aco.addColorStop(0.94, '#9ca9a1');
    aco.addColorStop(1, '#77867e');
    c.fillStyle = aco;
    c.fillRect(0, 0, 512, 1024);

    const reflexo = c.createLinearGradient(0, 0, 0, 1024);
    reflexo.addColorStop(0, 'rgba(29,48,48,0.51)');
    reflexo.addColorStop(0.075, 'rgba(32,57,53,0.02)');
    reflexo.addColorStop(0.23, 'rgba(248,244,221,0.24)');
    reflexo.addColorStop(0.48, 'rgba(240,235,208,0.07)');
    reflexo.addColorStop(0.75, 'rgba(50,70,62,0.09)');
    reflexo.addColorStop(1, 'rgba(25,46,44,0.36)');
    c.fillStyle = reflexo;
    c.fillRect(0, 0, 512, 1024);

    for (let i = 0; i < 3700; i++) {
      const x = rnd(i * 19.17) * 512;
      const y = rnd(i * 51.23) * 1024;
      c.fillStyle = i % 2
        ? 'rgba(230,233,215,0.065)'
        : 'rgba(42,58,53,0.055)';
      c.fillRect(x, y, 0.55 + rnd(i * 35.8), 7 + rnd(i * 13.8) * 120);
    }
  });
}

function tetoCorredor(): THREE.CanvasTexture {
  return pinta(1024, 512, c => {
    c.fillStyle = '#a6afa3';
    c.fillRect(0, 0, 1024, 512);

    for (let i = 0; i <= 12; i++) {
      c.fillStyle = 'rgba(62,79,75,0.17)';
      c.fillRect(i * 85.33, 0, 1.4, 512);
    }

    for (let i = 0; i <= 4; i++) {
      c.fillStyle = 'rgba(62,79,75,0.17)';
      c.fillRect(0, i * 128, 1024, 1.3);
    }

    const grad = c.createRadialGradient(512, 222, 20, 512, 222, 242);
    grad.addColorStop(0, 'rgba(255,255,239,0.87)');
    grad.addColorStop(0.6, 'rgba(245,243,221,0.27)');
    grad.addColorStop(1, 'rgba(245,243,221,0)');
    c.fillStyle = grad;
    c.fillRect(0, 0, 1024, 512);
  });
}

function montaElevador(
  corpo: Lote,
  aco: Lote,
  luz: Lote
): void {
  const x = -0.68;
  const z = 7.4;

  corpo.box('#455451', x, 1.155, z - 0.032, 1.524, 2.31, 0.061);
  corpo.box('#313e3c', x, 1.08, z - 0.072, 1.37, 2.16, 0.053);

  for (const lado of [-1, 1]) {
    const px = x + lado * 0.707;

    corpo.box('#77867e', px, 1.118, z - 0.096, 0.094, 2.236, 0.148);
    corpo.box('#bcc1ad', px, 1.118, z - 0.174, 0.077, 2.236, 0.014);
    corpo.box('#d0cbb2', px - lado * 0.036, 1.118, z - 0.184,
      0.009, 2.236, 0.009);
    corpo.box('#63736b', px + lado * 0.04, 1.118, z - 0.178,
      0.009, 2.236, 0.012);

    const portaX = x + lado * 0.323;

    aco.add(
      new THREE.PlaneGeometry(0.634, 2.122),
      lado === 1 ? '#f1eee4' : '#ffffff',
      portaX, 1.085, z - 0.111, [0, PI, 0]
    );

    corpo.box('#66766e', portaX + lado * 0.314, 1.085, z - 0.117,
      0.008, 2.119, 0.012);
    corpo.box('#8b988c', portaX - lado * 0.312, 1.085, z - 0.117,
      0.009, 2.119, 0.012);
    corpo.box('#89968b', portaX, 0.062, z - 0.122, 0.622, 0.045, 0.012);
  }

  corpo.box('#303f3c', x, 1.085, z - 0.116, 0.012, 2.126, 0.018);
  corpo.box('#8b998e', x, 2.214, z - 0.106, 1.503, 0.15, 0.139);
  corpo.box('#bec2af', x, 2.233, z - 0.183, 1.503, 0.102, 0.017);
  corpo.box('#596a64', x, 2.167, z - 0.178, 1.33, 0.018, 0.017);
  corpo.box('#d6d1b9', x, 2.292, z - 0.179, 1.526, 0.022, 0.026);

  corpo.box('#77847a', x, 0.011, z - 0.151, 1.35, 0.022, 0.161);
  for (let i = 0; i < 3; i++) {
    corpo.box('#4a5b56', x, 0.024, z - 0.103 - i * 0.038,
      1.29, 0.006, 0.012);
  }

  // Indicador de andar.
  corpo.arred('#43534d', x, 2.235, 7.202, 0.223, 0.078, 0.015, 0.007);
  corpo.box('#273e3b', x, 2.235, 7.191, 0.203, 0.064, 0.009);

  function digito(px: number, segmentos: number[]): void {
    const pos: [number, number, number, number][] = [
      [0, 0.019, 0.021, 0.004],
      [-0.011, 0.01, 0.004, 0.016],
      [-0.011, -0.01, 0.004, 0.016],
      [0, -0.019, 0.021, 0.004],
      [0.011, -0.01, 0.004, 0.016],
      [0.011, 0.01, 0.004, 0.016],
      [0, 0, 0.021, 0.004]
    ];

    for (const i of segmentos) {
      const [dx, dy, w, h] = pos[i];
      luz.box('#d4e5c9', px + dx, 2.235 + dy, 7.183, w, h, 0.005);
    }
  }

  digito(x + 0.013, [0, 1, 2, 3, 4, 5]);
  digito(x - 0.025, [0, 1, 2, 3, 6]);

  for (const lado of [-1, 1]) {
    luz.box('#b9d3b4', x + 0.061 + lado * 0.007, 2.238, 7.183,
      0.005, 0.023, 0.005, [0, 0, lado * 0.68]);
  }

  // Botoeira.
  const bx = 0.201;

  corpo.arred('#77847a', bx - 0.005, 1.172, 7.381, 0.129, 0.345, 0.033, 0.008);
  corpo.arred('#b9bba7', bx, 1.18, 7.356, 0.111, 0.326, 0.027, 0.009);

  for (let i = 0; i < 2; i++) {
    const y = 1.232 - i * 0.09;
    corpo.disco('#50655e', bx, y, 7.336, 0.029, 0.017, 16);
    const anel = i === 0 ? luz : corpo;
    anel.disco(i === 0 ? '#dfeacb' : '#909e8d', bx, y, 7.324, 0.023, 0.01, 16);
    corpo.disco('#6b7b70', bx, y, 7.315, 0.017, 0.011, 14);

    for (const lado of [-1, 1]) {
      corpo.box('#d0d0b8', bx + lado * 0.004, y, 7.306,
        0.003, 0.012, 0.004, [0, 0, lado * (i === 0 ? 0.71 : -0.71)]);
    }
  }

  for (const dy of [-0.136, 0.136]) {
    corpo.disco('#6d7b70', bx, 1.18 + dy, 7.337, 0.004, 0.005, 8);
  }

  for (let i = 0; i < 6; i++) {
    corpo.disco(
      '#63766b',
      bx + (i % 3 - 1) * 0.012,
      1.064 + Math.floor(i / 3) * 0.012,
      7.336, 0.0026, 0.005, 6
    );
  }
}

function arandela(corpo: Lote, luz: Lote, x: number): void {
  const y = 1.83;

  corpo.arred('#6e796b', x - 0.005, y - 0.009, 7.377,
    0.161, 0.402, 0.042, 0.012);
  corpo.arred('#9a967b', x, y, 7.35, 0.143, 0.386, 0.032, 0.009);
  corpo.box('#5b695d', x, y, 7.322, 0.095, 0.339, 0.03);

  luz.arred('#fff8e8', x, y, 7.276, 0.112, 0.318, 0.101, 0.032);

  for (const dy of [-0.162, 0.162]) {
    corpo.arred('#b5a681', x, y + dy, 7.277, 0.135, 0.033, 0.12, 0.009);
    corpo.box('#746e58', x, y + dy * 1.095, 7.271, 0.117, 0.009, 0.104);
  }

  for (const dx of [-0.053, 0.053]) {
    corpo.box('#95896b', x + dx, y, 7.227, 0.008, 0.303, 0.011);
  }

  corpo.box('#ac9c79', x, y, 7.218, 0.111, 0.013, 0.01);
}

function planta(corpo: Lote): void {
  const x = 0.864;
  const z = 6.823;

  torneado(corpo, '#62766d', x, 0, z, [
    [0, 0.009],
    [0.124, 0.009],
    [0.138, 0.024],
    [0.147, 0.064],
    [0.179, 0.325],
    [0.182, 0.351],
    [0.17, 0.366],
    [0.153, 0.362],
    [0.15, 0.329]
  ], 20);

  corpo.cil('#3a493f', x, 0.336, z, 0.153, 0.151, 0.016, 20);
  corpo.cil('#879184', x, 0.351, z, 0.185, 0.184, 0.026, 20);
  corpo.cil('#394f48', x, 0.022, z, 0.137, 0.137, 0.021, 20);
  corpo.cil('#394e43', x, 0.366, z, 0.15, 0.15, 0.008, 20);

  for (let i = 0; i < 16; i++) {
    const a = i * TAU / 16;
    const dx = Math.cos(a);
    const dz = Math.sin(a);

    corpo.barra(
      i % 2 ? '#6d8276' : '#74867b',
      [x + dx * 0.149, 0.068, z + dz * 0.149],
      [x + dx * 0.18, 0.323, z + dz * 0.18],
      0.003, 5
    );
  }

  const paleta = ['#496f56', '#527963', '#658569', '#3b654f', '#709073'];

  for (let i = 0; i < 23; i++) {
    const a = i * 2.39996 + rnd(i * 65.3) * 0.2;
    const dx = Math.cos(a);
    const dz = Math.sin(a);
    const exterior = i < 13;
    const alcance = exterior
      ? 0.255 + rnd(i * 131.4 + 12) * 0.167
      : 0.099 + rnd(i * 91.2 + 4) * 0.139;
    const altura = exterior
      ? 0.43 + rnd(i * 63.2 + 1) * 0.345
      : 0.76 + rnd(i * 37.7 + 9) * 0.46;
    const largura = 0.029 + rnd(i * 71.3 + 5) * 0.033;
    const curva = exterior ? 0.32 : 0.12;
    const cor = paleta[i % paleta.length];

    function eixo(t: number): Vec {
      const r = alcance * (0.105 + 0.895 * Math.pow(t, 1.32));
      return [
        x + dx * r + 0.024 * Math.sin(t * PI + a),
        0.357 + altura * t - curva * Math.pow(t, 3.2),
        z + dz * r
      ];
    }

    corpo.barra('#49644a', eixo(0), eixo(0.27), 0.0045, 5, 0.003);

    function bordas(t: number): [Vec, Vec, Vec] {
      const p = eixo(t);
      const f = Math.max(0.02, Math.sin(PI * Math.pow(t, 0.86)));
      const w = largura * Math.pow(f, 0.72);
      const torcao = 0.36 * Math.sin(a * 2 + t * 3.4);
      const tx = -Math.sin(a + torcao);
      const tz = Math.cos(a + torcao);
      const dobra = w * 0.32;

      return [
        [p[0] - tx * w, p[1] - dobra, p[2] - tz * w],
        [p[0], p[1] + dobra * 0.23, p[2]],
        [p[0] + tx * w, p[1] - dobra * 0.72, p[2] + tz * w]
      ];
    }

    for (let j = 0; j < 6; j++) {
      const t0 = j / 6;
      const t1 = (j + 1) / 6;
      const a0 = bordas(t0);
      const a1 = bordas(t1);

      const base = 0.56 + t0 * 0.49;
      const ponta = 0.56 + t1 * 0.49;

      for (let k = 0; k < 2; k++) {
        const f = k === 0 ? 0.92 : 1.11;

        corpo.quad(
          a0[k], a1[k], a1[k + 1], a0[k + 1],
          tom(cor, base * f), tom(cor, ponta * f),
          tom(cor, ponta * f * 1.07), tom(cor, base * f * 1.07)
        );

        corpo.quad(
          a0[k + 1], a1[k + 1], a1[k], a0[k],
          tom(cor, base * 0.78), tom(cor, ponta * 0.78),
          tom(cor, ponta * 0.87), tom(cor, base * 0.87)
        );
      }
    }
  }
}

function montaCorredor(
  parede: Lote,
  piso: Lote,
  teto: Lote,
  corpo: Lote,
  aco: Lote,
  luz: Lote
): void {
  const centroZ = (INICIO_HALL + FUNDO_HALL) / 2;

  parede.add(
    new THREE.PlaneGeometry(LARGURA_HALL, ALTURA_HALL),
    '#ffffff', 0, ALTURA_HALL / 2, FUNDO_HALL, [0, PI, 0]
  );

  piso.add(
    new THREE.PlaneGeometry(LARGURA_HALL, PROF_HALL),
    '#ffffff', 0, 0, centroZ, [-PI / 2, 0, 0]
  );

  teto.add(
    new THREE.PlaneGeometry(LARGURA_HALL, PROF_HALL),
    '#ffffff', 0, ALTURA_HALL, centroZ, [PI / 2, 0, 0]
  );

  for (const lado of [-1, 1]) {
    corpo.box('#85968c', lado * 4.367, 1.42, centroZ,
      0.066, 2.84, PROF_HALL);
    corpo.box('#50675f', lado * 4.316, 0.073, centroZ,
      0.04, 0.146, PROF_HALL);
  }

  for (const [a, b] of [[-4.34, -1.445], [0.085, 4.34]]) {
    const x = (a + b) / 2;
    const w = b - a;

    corpo.box('#526b62', x, 0.064, 7.367, w, 0.128, 0.066);
    corpo.box('#7d9081', x, 0.137, 7.359, w, 0.019, 0.075);
    corpo.box('#3c544e', x, 0.014, 7.329, w, 0.028, 0.027);

    corpo.box('#82968a', x, 0.991, 7.375, w, 0.051, 0.045);
    corpo.box('#b9b7a0', x, 1.024, 7.361, w, 0.017, 0.066);
    corpo.box('#667e72', x, 0.958, 7.366, w, 0.015, 0.058);

    const n = Math.max(1, Math.round(w / 0.66));
    const passo = w / n;

    for (let i = 0; i < n; i++) {
      const px = a + passo * (i + 0.5);

      moldura(corpo, px, 0.548, 7.399, passo - 0.066, 0.701, [
        [0, 0, '#859388'],
        [0.008, 0.012, '#b0b5a2'],
        [0.016, 0.014, '#a0ad9e'],
        [0.024, 0.005, '#7e9085']
      ]);
    }
  }

  corpo.box('#77897f', 0, 2.789, 7.368, 8.68, 0.102, 0.061);
  corpo.box('#bac0ac', 0, 2.729, 7.354, 8.68, 0.021, 0.086);

  montaElevador(corpo, aco, luz);

  for (const x of [0.505, -1.86, 2.74]) {
    arandela(corpo, luz, x);
  }

  planta(corpo);

  // Luminária embutida e aletas do refletor.
  corpo.box('#62766d', -0.035, 2.821, 6.206, 1.17, 0.034, 0.631);
  corpo.box('#b8bca9', -0.035, 2.798, 6.206, 1.115, 0.024, 0.582);
  corpo.box('#61736c', -0.035, 2.782, 6.206, 1.047, 0.014, 0.519);

  for (const dz of [-0.119, 0.119]) {
    luz.box('#fffcf0', -0.035, 2.771, 6.206 + dz,
      0.991, 0.016, 0.204);
  }

  for (let i = 0; i < 7; i++) {
    corpo.box('#aeb7a7', -0.485 + i * 0.15, 2.758, 6.206,
      0.009, 0.024, 0.493);
  }

  corpo.box('#bfc4b0', -0.035, 2.754, 6.206, 1.026, 0.027, 0.014);
}

export function montaPorta(): {
  g: THREE.Group;
  folha: THREE.Group;
  acende: (k: number, tom: string) => void;
} {
  const g = new THREE.Group();
  const folha = new THREE.Group();

  g.name = 'Parede da entrada e corredor';
  folha.name = 'Folha da porta';
  folha.position.set(0.5, 0, 4.56);
  g.add(folha);

  const veio = texturaMadeira();
  const reboco = texturaTinta();

  const matMadeira = padrao(0.61, 0.035, veio);
  const matTinta = padrao(0.86, 0.015, reboco);
  const matMetal = padrao(0.51, 0.42);
  const matEscuro = padrao(0.67, 0.13);
  const matImpresso = padrao(0.73, 0, atlasSala());

  const matVidro = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    vertexColors: true,
    roughness: 0.48,
    metalness: 0.14,
    transparent: true,
    opacity: 0.085,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: 1,
    polygonOffsetUnits: 1
  });

  const tinta = new Lote(matTinta, true, true);
  const madeira = new Lote(matMadeira, true, true);
  const metal = new Lote(matMetal);
  const impresso = new Lote(matImpresso);
  const vidro = new Lote(matVidro, false);

  const folhaMadeira = new Lote(matMadeira, true, true);
  const folhaMetal = new Lote(matMetal);
  const folhaEscuro = new Lote(matEscuro);

  paredeSala(tinta, madeira, metal);
  montaFolha(folhaMadeira, folhaMetal, folhaEscuro, metal);
  objetosParede(tinta, madeira, metal, impresso, vidro);
  extintor(tinta, metal, impresso);

  tinta.fechar(g, 'Reboco, tinta e acessórios');
  madeira.fechar(g, 'Lambri, batente e molduras');
  metal.fechar(g, 'Ferragens fixas');
  impresso.fechar(g, 'Mostrador e etiquetas');
  vidro.fechar(g, 'Vidro da moldura vazia');

  folhaMadeira.fechar(folha, 'Marcenaria da folha');
  folhaMetal.fechar(folha, 'Maçanetas, fechadura e dobradiças');
  folhaEscuro.fechar(folha, 'Juntas e lentes');

  // A iluminação aparente do corredor é incorporada às superfícies.
  const mParede = pintado(papelCorredor());
  const mPiso = pintado(carpeteCorredor());
  const mTeto = pintado(tetoCorredor());
  const mCorpo = pintado();
  const mAco = pintado(acoElevador());
  const mLuz = pintado();

  const paredeHall = new Lote(mParede, false);
  const pisoHall = new Lote(mPiso, false);
  const tetoHall = new Lote(mTeto, false);
  const corpoHall = new Lote(mCorpo, false);
  const acoHall = new Lote(mAco, false);
  const luzHall = new Lote(mLuz, false);

  montaCorredor(paredeHall, pisoHall, tetoHall, corpoHall, acoHall, luzHall);

  paredeHall.fechar(g, 'Papel e luz indireta do corredor');
  pisoHall.fechar(g, 'Carpete do corredor');
  tetoHall.fechar(g, 'Forro do corredor');
  corpoHall.fechar(g, 'Elevador, arandelas, lambri e planta');
  acoHall.fechar(g, 'Aço escovado do elevador');
  luzHall.fechar(g, 'Difusores e indicadores');

  const ambiente = new THREE.Color('#192a32');
  const corLuz = new THREE.Color();
  const corAmbiente = new THREE.Color();

  const superficies: [THREE.MeshBasicMaterial, number, number][] = [
    [mParede, 0.657, 0.87],
    [mPiso, 0.575, 0.72],
    [mTeto, 0.616, 0.74],
    [mCorpo, 0.633, 0.86],
    [mAco, 0.648, 0.82]
  ];

  function acende(k: number, tom: string): void {
    const intensidade = THREE.MathUtils.clamp(k, 0, 1);

    corLuz.set(tom);

    const pico = Math.max(corLuz.r, corLuz.g, corLuz.b, 1);
    corLuz.multiplyScalar(1 / pico);

    for (const [material, ganho, residual] of superficies) {
      corAmbiente.copy(ambiente).multiplyScalar(residual);
      material.color.copy(corLuz).multiplyScalar(ganho);
      material.color.lerp(corAmbiente, 1 - intensidade);
    }

    // 0,68 linear corresponde a aproximadamente 0,84 em sRGB.
    mLuz.color.copy(corLuz).multiplyScalar(0.68 * intensidade);
  }

  acende(0, '#dfe8ff');

  return { g, folha, acende };
}
