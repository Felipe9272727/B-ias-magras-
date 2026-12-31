// bau.ts
import * as THREE from 'three';
import {
  mergeGeometries,
  toCreasedNormals,
} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { grupo, malha, pinta, rnd, type Vec } from './base';

type UV = [number, number];
type Ponto = [number, number];
type Eixo = 'x' | 'y' | 'z';
type Perfil = [number, number, string];

const TAU = Math.PI * 2;

const AL = '#969da0';
const AL_CLARO = '#b8bab5';
const AL_MEIO = '#7d8589';
const AL_ESC = '#555e64';
const ACO = '#687176';
const ACO_ESC = '#394147';
const SOMBRA = '#1b2024';
const PRETO = '#121619';
const BORRACHA = '#22272a';
const BRANCO = '#ffffff';

function corLinear(cor: string): THREE.Color {
  return new THREE.Color(cor);
}

// Um lote guarda apenas triângulos, sempre com os mesmos atributos.
class Lote {
  private readonly pontos: number[] = [];
  private readonly cores: number[] = [];
  private readonly mapas: number[] = [];
  private readonly partes: THREE.BufferGeometry[] = [];
  private readonly paleta = new Map<string, THREE.Color>();

  private vertice(p: Vec, cor: string, uv?: UV): void {
    let c = this.paleta.get(cor);
    if (!c) {
      c = corLinear(cor);
      this.paleta.set(cor, c);
    }

    this.pontos.push(p[0], p[1], p[2]);
    this.cores.push(c.r, c.g, c.b);
    this.mapas.push(uv ? uv[0] : 0, uv ? uv[1] : 0);
  }

  tri(
    a: Vec,
    b: Vec,
    c: Vec,
    cor: string,
    ua?: UV,
    ub?: UV,
    uc?: UV,
  ): void {
    this.vertice(a, cor, ua);
    this.vertice(b, cor, ub);
    this.vertice(c, cor, uc);
  }

  quad(
    a: Vec,
    b: Vec,
    c: Vec,
    d: Vec,
    cor: string,
    ua?: UV,
    ub?: UV,
    uc?: UV,
    ud?: UV,
  ): void {
    this.tri(a, b, d, cor, ua, ub, ud);
    this.tri(b, c, d, cor, ub, uc, ud);
  }

  guardar(giro = 0, pos: Vec = [0, 0, 0]): void {
    if (!this.pontos.length) return;

    const g = new THREE.BufferGeometry();

    g.setAttribute(
      'position',
      new THREE.Float32BufferAttribute(this.pontos, 3),
    );
    g.setAttribute(
      'color',
      new THREE.Float32BufferAttribute(this.cores, 3),
    );
    g.setAttribute(
      'uv',
      new THREE.Float32BufferAttribute(this.mapas, 2),
    );

    if (giro) g.rotateY(giro);
    g.translate(pos[0], pos[1], pos[2]);

    this.partes.push(g);
    this.pontos.length = 0;
    this.cores.length = 0;
    this.mapas.length = 0;
  }

  montar(
    destino: THREE.Group,
    material: THREE.MeshStandardMaterial,
    nome: string,
    abertura = 0,
  ): void {
    this.guardar();
    if (!this.partes.length) return;

    const g = mergeGeometries(this.partes, false);

    for (const parte of this.partes) parte.dispose();
    this.partes.length = 0;

    if (!g) throw new Error(`Falha ao montar ${nome}`);

    if (abertura > 0) {
      // Preserva as pequenas quinas durante o agrupamento das normais.
      g.scale(1000, 1000, 1000);
      toCreasedNormals(g, abertura);
      g.scale(0.001, 0.001, 0.001);
    } else {
      g.computeVertexNormals();
    }

    g.computeBoundingSphere();

    const objeto = malha(g, material);
    objeto.name = nome;
    destino.add(objeto);
  }
}

function caixaLocal(
  lote: Lote,
  x: number,
  y: number,
  z: number,
  l: number,
  a: number,
  p: number,
  cor: string,
): void {
  const x0 = x - l / 2;
  const x1 = x + l / 2;
  const y0 = y - a / 2;
  const y1 = y + a / 2;
  const z0 = z - p / 2;
  const z1 = z + p / 2;

  const v: Vec[] = [
    [x0, y0, z0], [x1, y0, z0],
    [x1, y1, z0], [x0, y1, z0],
    [x0, y0, z1], [x1, y0, z1],
    [x1, y1, z1], [x0, y1, z1],
  ];

  lote.quad(v[4], v[5], v[6], v[7], cor);
  lote.quad(v[1], v[0], v[3], v[2], cor);
  lote.quad(v[0], v[4], v[7], v[3], cor);
  lote.quad(v[5], v[1], v[2], v[6], cor);
  lote.quad(v[3], v[7], v[6], v[2], cor);
  lote.quad(v[0], v[1], v[5], v[4], cor);
}

function octogono(
  x: number,
  y: number,
  l: number,
  a: number,
  corte: number,
): Ponto[] {
  return [
    [x - l + corte, y - a],
    [x + l - corte, y - a],
    [x + l, y - a + corte],
    [x + l, y + a - corte],
    [x + l - corte, y + a],
    [x - l + corte, y + a],
    [x - l, y + a - corte],
    [x - l, y - a + corte],
  ];
}

function anel(
  lote: Lote,
  fora: Ponto[],
  dentro: Ponto[],
  z0: number,
  z1: number,
  cor: string,
): void {
  for (let i = 0; i < fora.length; i++) {
    const j = (i + 1) % fora.length;

    lote.quad(
      [fora[i][0], fora[i][1], z0],
      [fora[j][0], fora[j][1], z0],
      [dentro[j][0], dentro[j][1], z1],
      [dentro[i][0], dentro[i][1], z1],
      cor,
    );
  }
}

function tampa(
  lote: Lote,
  pontos: Ponto[],
  z: number,
  cor: string,
  inverter = false,
): void {
  const a: Vec = [pontos[0][0], pontos[0][1], z];

  for (let i = 1; i < pontos.length - 1; i++) {
    const b: Vec = [pontos[i][0], pontos[i][1], z];
    const c: Vec = [pontos[i + 1][0], pontos[i + 1][1], z];

    if (inverter) lote.tri(a, c, b, cor);
    else lote.tri(a, b, c, cor);
  }
}

function chapa(
  lote: Lote,
  pontos: Ponto[],
  fundo: number,
  frente: number,
  cor: string,
  borda = AL_ESC,
): void {
  tampa(lote, pontos, frente, cor);
  tampa(lote, pontos, fundo, borda);

  for (let i = 0; i < pontos.length; i++) {
    const a = pontos[i];
    const b = pontos[(i + 1) % pontos.length];

    lote.quad(
      [a[0], a[1], fundo],
      [b[0], b[1], fundo],
      [b[0], b[1], frente],
      [a[0], a[1], frente],
      borda,
    );
  }
}

// Perfil de revolução, com o eixo definido no espaço local.
function torno(
  lote: Lote,
  centro: Vec,
  eixo: Eixo,
  perfil: Perfil[],
  lados: number,
  fechar = true,
): void {
  const [x, y, z] = centro;

  function ponto(d: number, r: number, ang: number): Vec {
    const u = r * Math.cos(ang);
    const v = r * Math.sin(ang);

    if (eixo === 'x') return [x + d, y + u, z + v];
    if (eixo === 'y') return [x + v, y + d, z + u];
    return [x + u, y + v, z + d];
  }

  const aneis: Vec[][] = perfil.map(([d, r]) => {
    const linha: Vec[] = [];
    for (let i = 0; i < lados; i++) {
      linha.push(ponto(d, r, TAU * i / lados));
    }
    return linha;
  });

  for (let k = 0; k < aneis.length - 1; k++) {
    const a = aneis[k];
    const b = aneis[k + 1];

    for (let i = 0; i < lados; i++) {
      const j = (i + 1) % lados;
      lote.quad(a[i], a[j], b[j], b[i], perfil[k][2]);
    }
  }

  if (!fechar) return;

  const a = aneis[0];
  const b = aneis[aneis.length - 1];
  const ultima = perfil[perfil.length - 1];

  for (let i = 1; i < lados - 1; i++) {
    lote.tri(a[0], a[i + 1], a[i], perfil[0][2]);
    lote.tri(b[0], b[i], b[i + 1], ultima[2]);
  }
}

function pino(
  lote: Lote,
  centro: Vec,
  eixo: Eixo,
  raio: number,
  comprimento: number,
  cor: string,
  lados = 8,
): void {
  torno(
    lote,
    centro,
    eixo,
    [
      [-comprimento / 2, raio, cor],
      [comprimento / 2, raio, cor],
    ],
    lados,
  );
}

function rebite(
  lote: Lote,
  x: number,
  y: number,
  z: number,
  r = 0.0044,
  cor = AL_CLARO,
): void {
  const n = 6;
  const topo: Vec[] = [];

  for (let i = 0; i < n; i++) {
    const a = TAU * i / n + 0.17;
    topo.push([
      x + r * 0.77 * Math.cos(a),
      y + r * 0.77 * Math.sin(a),
      z + 0.0037,
    ]);
  }

  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const a = TAU * i / n + 0.17;
    const b = TAU * j / n + 0.17;

    lote.quad(
      [x + r * Math.cos(a), y + r * Math.sin(a), z - 0.0005],
      [x + r * Math.cos(b), y + r * Math.sin(b), z - 0.0005],
      topo[j],
      topo[i],
      i < 3 ? AL_MEIO : ACO,
    );
  }

  for (let i = 1; i < n - 1; i++) {
    lote.tri(topo[0], topo[i], topo[i + 1], cor);
  }
}

function texturaChapa(semente: number): THREE.CanvasTexture {
  const n = 512;

  const mapa = pinta(n, n, c => {
    const dados = c.createImageData(n, n);
    const px = dados.data;

    for (let y = 0; y < n; y++) {
      for (let x = 0; x < n; x++) {
        const i = y * n + x;
        const a = rnd(semente + i * 1.913);
        const b = rnd(semente + 71 + i * 0.731);
        const relevo =
          Math.sin(TAU * x / 8 + Math.sin(TAU * y / 16) * 0.7) *
          Math.sin(TAU * y / 8);

        const v = 34 + 13 * (a - 0.5) + 5 * relevo + 3 * (b - 0.5);

        px[i * 4] = v;
        px[i * 4 + 1] = v + 3;
        px[i * 4 + 2] = v + 5;
        px[i * 4 + 3] = 255;
      }
    }

    c.putImageData(dados, 0, 0);

    for (let i = 0; i < 650; i++) {
      const k = semente + 2000 + i * 19;
      const x = rnd(k) * n;
      const y = rnd(k + 1) * n;
      const r = 0.35 + rnd(k + 2) * 1.1;

      c.fillStyle = i % 3 === 0
        ? 'rgba(120,129,131,.15)'
        : 'rgba(7,10,13,.21)';

      c.beginPath();
      c.arc(x, y, r, 0, TAU);
      c.fill();
    }

    for (let i = 0; i < 14; i++) {
      const k = semente + 7000 + i * 17;
      const x = 30 + rnd(k) * 400;
      const y = 30 + rnd(k + 1) * 450;

      c.strokeStyle = 'rgba(127,131,128,.18)';
      c.lineWidth = 0.5 + rnd(k + 2) * 0.8;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + 5 + rnd(k + 3) * 35, y + rnd(k + 4) * 6 - 3);
      c.stroke();
    }
  }, true);

  mapa.wrapS = THREE.RepeatWrapping;
  mapa.wrapT = THREE.RepeatWrapping;
  return mapa;
}

function texturaFeltro(semente: number): THREE.CanvasTexture {
  const n = 512;

  const mapa = pinta(n, n, c => {
    const dados = c.createImageData(n, n);

    for (let i = 0; i < n * n; i++) {
      const x = i % n;
      const y = Math.floor(i / n);
      const v =
        (rnd(semente + i * 1.727) - 0.5) * 21 +
        Math.sin(TAU * (x + y) / 16) * 1.8 +
        Math.sin(TAU * (x - y) / 8) * 1.5;

      dados.data[i * 4] = 29 + v;
      dados.data[i * 4 + 1] = 43 + v;
      dados.data[i * 4 + 2] = 44 + v;
      dados.data[i * 4 + 3] = 255;
    }

    c.putImageData(dados, 0, 0);

    for (let i = 0; i < 6200; i++) {
      const k = semente + 900 + i * 7;
      const x = rnd(k) * n;
      const y = rnd(k + 1) * n;
      const a = rnd(k + 2) * Math.PI;
      const l = 1 + rnd(k + 3) * 4;

      c.strokeStyle = i % 4 === 0
        ? 'rgba(127,146,140,.22)'
        : 'rgba(7,19,21,.25)';

      c.lineWidth = 0.55;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
      c.stroke();
    }
  }, true);

  mapa.wrapS = THREE.RepeatWrapping;
  mapa.wrapT = THREE.RepeatWrapping;
  return mapa;
}

interface Nicho {
  x: number;
  y: number;
  l: number;
  a: number;
  tipo: 'fecho' | 'alca';
}

function texturaFrente(
  largura: number,
  altura: number,
  base: number,
  junta: number,
  nichos: Nicho[],
  chapaPreta: THREE.CanvasTexture,
  semente: number,
  grande: boolean,
): THREE.CanvasTexture {
  const densidade = 1536;
  const W = Math.ceil(largura * densidade);
  const H = Math.ceil(altura * densidade);

  return pinta(W, H, c => {
    const padrao = c.createPattern(
      chapaPreta.image as HTMLCanvasElement,
      'repeat',
    );

    c.fillStyle = padrao || '#24282a';
    c.fillRect(0, 0, W, H);

    const sx = W / largura;
    const sy = H / altura;
    const X = (x: number): number => W / 2 + x * sx;
    const Y = (y: number): number => H - (y - base) * sy;

    function sombra(
      x: number,
      y: number,
      l: number,
      a: number,
      intensidade: number,
    ): void {
      c.save();
      c.shadowColor = `rgba(0,0,0,${intensidade})`;
      c.shadowBlur = 12;
      c.shadowOffsetY = 5;
      c.fillStyle = '#111518';
      c.fillRect(X(x - l / 2), Y(y + a / 2), l * sx, a * sy);
      c.restore();
    }

    for (const n of nichos) {
      sombra(n.x, n.y, n.l * 2, n.a * 2, 0.85);
    }

    for (const y of [base + 0.025, junta, base + altura - 0.019]) {
      const grad = c.createLinearGradient(0, Y(y) - 47, 0, Y(y) + 47);
      grad.addColorStop(0, 'rgba(0,0,0,0)');
      grad.addColorStop(0.5, 'rgba(0,0,0,.69)');
      grad.addColorStop(1, 'rgba(0,0,0,0)');

      c.fillStyle = grad;
      c.fillRect(0, Y(y) - 47, W, 94);
    }

    for (const lado of [-1, 1]) {
      const inicio = lado < 0 ? 0 : W;
      const fim = inicio - lado * 105;
      const grad = c.createLinearGradient(inicio, 0, fim, 0);

      grad.addColorStop(0, 'rgba(0,0,0,.72)');
      grad.addColorStop(1, 'rgba(0,0,0,0)');

      c.fillStyle = grad;
      c.fillRect(Math.min(inicio, fim), 0, 105, H);
    }

    function fita(
      x: number,
      y: number,
      l: number,
      a: number,
      ang: number,
      tom: string,
      chave: number,
    ): void {
      c.save();
      c.translate(x, y);
      c.rotate(ang);

      c.beginPath();
      c.moveTo(-l / 2, -a / 2);

      for (let i = 0; i <= 9; i++) {
        c.lineTo(
          -l / 2 + (rnd(chave + i) - 0.5) * 8,
          -a / 2 + a * i / 9,
        );
      }

      c.lineTo(l / 2, a / 2);

      for (let i = 9; i >= 0; i--) {
        c.lineTo(
          l / 2 + (rnd(chave + 17 + i) - 0.5) * 8,
          -a / 2 + a * i / 9,
        );
      }

      c.closePath();
      c.shadowColor = 'rgba(0,0,0,.6)';
      c.shadowBlur = 4;
      c.shadowOffsetY = 2;
      c.fillStyle = tom;
      c.fill();

      c.shadowColor = 'transparent';
      c.clip();

      for (let i = 0; i < a; i += 2.7) {
        c.fillStyle = i % 5 < 2
          ? 'rgba(225,219,198,.08)'
          : 'rgba(22,23,21,.11)';
        c.fillRect(-l / 2, -a / 2 + i, l, 1);
      }

      for (let i = 0; i < 8; i++) {
        const u = (rnd(chave + 51 + i) - 0.5) * l;
        c.strokeStyle = 'rgba(224,219,202,.14)';
        c.lineWidth = 1.3;
        c.beginPath();
        c.moveTo(u, -a / 2);
        c.lineTo(u + rnd(chave + 83 + i) * 7, a / 2);
        c.stroke();
      }

      c.restore();
    }

    function etiqueta(
      x: number,
      y: number,
      l: number,
      a: number,
      ang: number,
      fragil: boolean,
      chave: number,
    ): void {
      const w = l * sx;
      const h = a * sy;

      c.save();
      c.translate(X(x), Y(y));
      c.rotate(ang);

      c.shadowColor = 'rgba(0,0,0,.85)';
      c.shadowOffsetY = 4;
      c.shadowBlur = 7;

      c.beginPath();
      c.moveTo(-w / 2, -h / 2 + 2);
      c.lineTo(w / 2 - 4, -h / 2);
      c.lineTo(w / 2, h / 2 - 8);
      c.lineTo(w / 2 - 8, h / 2);
      c.lineTo(-w / 2 + 1, h / 2 - 1);
      c.closePath();

      c.fillStyle = fragil ? '#c8c0aa' : '#c0ad79';
      c.fill();

      c.shadowColor = 'transparent';
      c.clip();

      const papel = c.createLinearGradient(-w / 2, 0, w / 2, h / 2);
      papel.addColorStop(0, 'rgba(54,38,22,.08)');
      papel.addColorStop(0.45, 'rgba(231,220,194,.08)');
      papel.addColorStop(1, 'rgba(78,48,20,.16)');

      c.fillStyle = papel;
      c.fillRect(-w / 2, -h / 2, w, h);

      if (fragil) {
        const vermelho = '#9f302a';

        c.strokeStyle = vermelho;
        c.lineWidth = Math.max(2, h * 0.022);
        c.strokeRect(-w * 0.475, -h * 0.435, w * 0.95, h * 0.87);

        c.save();
        c.translate(-w * 0.345, -h * 0.01);
        c.scale(h * 0.32, h * 0.32);

        // Taça quebrada.
        c.fillStyle = vermelho;
        c.beginPath();
        c.moveTo(-0.46, -1);
        c.lineTo(0.46, -1);
        c.lineTo(0.37, -0.12);
        c.lineTo(0.11, 0.12);
        c.lineTo(0.08, 0.74);
        c.lineTo(0.46, 0.84);
        c.lineTo(0.46, 0.98);
        c.lineTo(-0.46, 0.98);
        c.lineTo(-0.46, 0.84);
        c.lineTo(-0.08, 0.74);
        c.lineTo(-0.11, 0.12);
        c.lineTo(-0.37, -0.12);
        c.closePath();
        c.fill();

        c.strokeStyle = '#c7bea6';
        c.lineWidth = 0.095;
        c.beginPath();
        c.moveTo(0.13, -1.07);
        c.lineTo(-0.13, -0.57);
        c.lineTo(0.13, -0.47);
        c.lineTo(-0.16, 0.02);
        c.stroke();
        c.restore();

        c.fillStyle = vermelho;
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.font = `900 ${h * 0.46}px Poppins, sans-serif`;
        c.fillText('FRÁGIL', w * 0.104, -h * 0.056, w * 0.663);

        c.fillStyle = '#473b31';

        let u = -w * 0.185;
        const limite = w * 0.393;

        for (let i = 0; i < 95 && u < limite; i++) {
          const k = chave + 211 + i * 7;
          const espessura = 0.9 + rnd(k) * 3.3;
          c.fillRect(u, h * 0.225, espessura, h * 0.103);
          u += espessura + 1.1 + rnd(k + 1) * 2.8;
        }
      } else {
        const tinta = '#282723';

        c.fillStyle = tinta;
        c.fillRect(-w * 0.47, -h * 0.405, w * 0.94, h * 0.095);
        c.fillRect(-w * 0.47, h * 0.31, w * 0.94, h * 0.095);

        c.fillStyle = '#c0ad79';

        for (let i = 0; i < 24; i++) {
          const u = -w * 0.48 + i * w * 0.043;

          for (const v of [-0.405, 0.31]) {
            c.beginPath();
            c.moveTo(u, h * v);
            c.lineTo(u + w * 0.017, h * v);
            c.lineTo(u + w * 0.032, h * (v + 0.095));
            c.lineTo(u + w * 0.015, h * (v + 0.095));
            c.closePath();
            c.fill();
          }
        }

        c.fillStyle = tinta;
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.font = `900 ${h * 0.447}px Poppins, sans-serif`;
        c.fillText('NÃO ABRIR', 0, h * 0.017, w * 0.875);
      }

      for (let i = 0; i < 380; i++) {
        const k = chave + i * 13;
        const u = (rnd(k) - 0.5) * w;
        const v = (rnd(k + 1) - 0.5) * h;

        c.fillStyle = i % 3 === 0
          ? 'rgba(58,42,26,.15)'
          : 'rgba(212,199,171,.26)';

        c.fillRect(u, v, 0.5 + rnd(k + 2) * 2.8, 0.5 + rnd(k + 3) * 1.9);
      }

      c.fillStyle = 'rgba(75,56,35,.35)';
      c.beginPath();
      c.moveTo(w / 2 - 14, h / 2);
      c.lineTo(w / 2, h / 2 - 16);
      c.lineTo(w / 2, h / 2);
      c.closePath();
      c.fill();

      c.restore();

      fita(
        X(x - l * 0.30),
        Y(y + a * 0.47),
        w * 0.31,
        h * 0.205,
        ang - 0.095,
        'rgba(157,142,105,.84)',
        chave + 901,
      );
    }

    // Marcas de transporte e resíduos de fita antiga.
    for (let i = 0; i < (grande ? 67 : 25); i++) {
      const k = semente + 11000 + i * 23;
      const x = rnd(k) * W;
      const y = rnd(k + 1) * H;
      const l = (0.008 + rnd(k + 2) ** 2 * 0.072) * sx;
      const dy = (rnd(k + 3) - 0.5) * 19;

      c.lineWidth = 0.6 + rnd(k + 4) * 1.6;
      c.strokeStyle = `rgba(139,143,139,${0.12 + rnd(k + 5) * 0.32})`;

      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + l * 0.63, y + dy * 0.44);
      c.lineTo(x + l, y + dy);
      c.stroke();
    }

    if (grande) {
      fita(
        X(-largura * 0.419),
        Y(base + 0.101),
        sx * 0.136,
        sy * 0.036,
        -0.16,
        '#555a58',
        semente + 310,
      );

      fita(
        X(largura * 0.421),
        Y(base + 0.087),
        sx * 0.117,
        sy * 0.031,
        0.19,
        '#4c504e',
        semente + 390,
      );

      etiqueta(
        -largura * 0.193,
        base + 0.153,
        Math.min(0.314, largura * 0.22),
        0.115,
        -0.054 + rnd(semente + 12) * 0.025,
        true,
        semente + 410,
      );

      etiqueta(
        largura * 0.189,
        base + 0.141,
        Math.min(0.291, largura * 0.216),
        0.086,
        0.035 + rnd(semente + 14) * 0.035,
        false,
        semente + 531,
      );
    } else {
      const l = Math.min(0.218, largura * 0.345);

      etiqueta(
        -largura * 0.194,
        base + 0.111,
        l,
        0.081,
        -0.052,
        true,
        semente + 610,
      );

      etiqueta(
        largura * 0.194,
        base + 0.114,
        l * 0.96,
        0.068,
        0.047,
        false,
        semente + 730,
      );
    }
  });
}

export function bau(
  L: number,
  A: number,
  P: number,
  semente = 0,
): THREE.Group {
  const raiz = grupo();
  raiz.name = 'Baú de transporte';

  const metal = new Lote();
  const escuro = new Lote();
  const paineis = new Lote();
  const frontal = new Lote();
  const tecido = new Lote();

  const X = L / 2 - 0.026;
  const Z = P / 2 - 0.026;
  const B = 0.082;
  const T = A - 0.004;
  const S = A - 0.119;
  const grande = L >= 1.25;
  const chave = 1731 + semente * 3761;

  const afastamento = grande
    ? Math.min(X - 0.14, X * 0.687)
    : X - 0.117;

  const alcaY = B + (S - B) * 0.47;

  const fechos: Nicho[] = [-1, 1].map(lado => ({
    x: lado * afastamento,
    y: S - 0.04,
    l: 0.066,
    a: 0.084,
    tipo: 'fecho',
  }));

  const alca: Nicho = {
    x: 0,
    y: alcaY,
    l: 0.111,
    a: 0.059,
    tipo: 'alca',
  };

  const nichosFrente: Nicho[] = grande
    ? [...fechos, alca]
    : [...fechos];

  const mapaChapa = texturaChapa(chave);
  const mapaPano = texturaFeltro(chave + 181);
  const mapaFrente = texturaFrente(
    X * 2,
    T - B,
    B,
    S,
    nichosFrente,
    mapaChapa,
    chave,
    grande,
  );

  const matMetal = new THREE.MeshStandardMaterial({
    color: BRANCO,
    vertexColors: true,
    roughness: 0.52,
    metalness: 0.43,
  });

  const matEscuro = new THREE.MeshStandardMaterial({
    color: BRANCO,
    vertexColors: true,
    roughness: 0.82,
    metalness: 0.07,
  });

  const matChapa = new THREE.MeshStandardMaterial({
    color: BRANCO,
    vertexColors: true,
    map: mapaChapa,
    bumpMap: mapaChapa,
    bumpScale: 0.00055,
    roughness: 0.77,
    metalness: 0.11,
  });

  const matFrente = new THREE.MeshStandardMaterial({
    color: BRANCO,
    vertexColors: true,
    map: mapaFrente,
    roughness: 0.76,
    metalness: 0.08,
  });

  const matPano = new THREE.MeshStandardMaterial({
    color: BRANCO,
    vertexColors: true,
    map: mapaPano,
    bumpMap: mapaPano,
    bumpScale: 0.00035,
    roughness: 0.98,
    metalness: 0,
  });

  // A chapa é recortada onde entram as cubas das ferragens.
  function painel(
    w: number,
    nichos: Nicho[],
    frente: boolean,
  ): void {
    const lote = frente ? frontal : paineis;

    function uv(x: number, y: number): UV {
      return frente
        ? [(x + w) / (2 * w), (y - B) / (T - B)]
        : [(x + w) / 0.333, (y - B) / 0.333];
    }

    function retangulo(
      x0: number,
      x1: number,
      y0: number,
      y1: number,
    ): void {
      if (x1 - x0 < 0.00001 || y1 - y0 < 0.00001) return;

      lote.quad(
        [x0, y0, 0],
        [x1, y0, 0],
        [x1, y1, 0],
        [x0, y1, 0],
        BRANCO,
        uv(x0, y0),
        uv(x1, y0),
        uv(x1, y1),
        uv(x0, y1),
      );
    }

    const furos = nichos.map(n => ({
      x0: n.x - n.l + 0.014,
      x1: n.x + n.l - 0.014,
      y0: n.y - n.a + 0.014,
      y1: n.y + n.a - 0.014,
    }));

    const alturas = Array.from(new Set([
      B,
      T,
      ...furos.flatMap(f => [f.y0, f.y1]),
    ])).sort((a, b) => a - b);

    for (let i = 0; i < alturas.length - 1; i++) {
      const y0 = alturas[i];
      const y1 = alturas[i + 1];
      const meio = (y0 + y1) / 2;

      const ativos = furos
        .filter(f => meio > f.y0 && meio < f.y1)
        .sort((a, b) => a.x0 - b.x0);

      let x = -w;

      for (const f of ativos) {
        retangulo(x, f.x0, y0, y1);
        x = f.x1;
      }

      retangulo(x, w, y0, y1);
    }
  }

  // Extrusão horizontal dos perfis de alumínio.
  function trilho(
    x0: number,
    x1: number,
    perfil: Perfil[],
    mitra = false,
  ): void {
    for (let i = 0; i < perfil.length - 1; i++) {
      const [y0, z0, cor] = perfil[i];
      const [y1, z1] = perfil[i + 1];

      const a = mitra && x0 < 0 ? x0 - z0 : x0;
      const b = mitra && x1 > 0 ? x1 + z0 : x1;
      const c = mitra && x1 > 0 ? x1 + z1 : x1;
      const d = mitra && x0 < 0 ? x0 - z1 : x0;

      metal.quad(
        [a, y0, z0],
        [b, y0, z0],
        [c, y1, z1],
        [d, y1, z1],
        cor,
      );
    }
  }

  function molduras(w: number, frente: boolean, face: number): void {
    const limite = w - 0.048;

    trilho(-limite, limite, [
      [B - 0.004, -0.026, AL_ESC],
      [B - 0.004, 0.003, AL_MEIO],
      [B + 0.001, 0.009, AL],
      [B + 0.009, 0.009, AL_MEIO],
      [B + 0.012, 0.006, AL_ESC],
      [B + 0.015, 0.006, AL],
      [B + 0.029, 0.006, AL_CLARO],
      [B + 0.033, 0.002, AL_ESC],
      [B + 0.033, -0.002, AL_ESC],
    ]);

    trilho(-limite, limite, [
      [A - 0.034, -0.002, AL_ESC],
      [A - 0.034, 0.003, AL_MEIO],
      [A - 0.030, 0.007, AL],
      [A - 0.016, 0.007, AL_ESC],
      [A - 0.013, 0.005, AL_MEIO],
      [A - 0.010, 0.008, AL_CLARO],
      [T - 0.003, 0.008, AL],
      [T, 0.003, AL_MEIO],
      [T, -0.022, AL_ESC],
    ]);

    const perfilJunta: Perfil[] = [
      [S - 0.022, -0.001, AL_ESC],
      [S - 0.022, 0.004, AL_MEIO],
      [S - 0.018, 0.009, AL],
      [S - 0.008, 0.009, AL_CLARO],
      [S - 0.004, 0.006, ACO_ESC],
      [S - 0.003, 0.002, SOMBRA],
      [S + 0.003, 0.002, ACO_ESC],
      [S + 0.004, 0.006, AL_MEIO],
      [S + 0.008, 0.009, AL],
      [S + 0.017, 0.009, AL_CLARO],
      [S + 0.021, 0.004, AL_ESC],
      [S + 0.021, -0.001, AL_ESC],
    ];

    if (frente) {
      const a = afastamento;
      const h = fechos[0].l - 0.001;

      trilho(-w, -a - h, perfilJunta, true);
      trilho(-a + h, a - h, perfilJunta);
      trilho(a + h, w, perfilJunta, true);
    } else {
      trilho(-w, w, perfilJunta, true);
    }

    // Cantoneiras verticais com dobra de 45 graus.
    for (const [y0, y1] of [
      [B + 0.034, S - 0.018],
      [S + 0.017, A - 0.034],
    ]) {
      if (y1 <= y0) continue;

      for (const lado of [-1, 1]) {
        const x0 = lado === 1 ? w - 0.034 : -w + 0.004;
        const x1 = lado === 1 ? w - 0.004 : -w + 0.034;

        metal.quad(
          [x0, y0, 0.006],
          [x1, y0, 0.006],
          [x1, y1, 0.006],
          [x0, y1, 0.006],
          AL_MEIO,
        );

        const u = lado * (w - 0.034);

        if (lado === 1) {
          metal.quad(
            [u, y0, 0],
            [u, y0, 0.006],
            [u, y1, 0.006],
            [u, y1, 0],
            ACO,
          );
        } else {
          metal.quad(
            [u, y0, 0.006],
            [u, y0, 0],
            [u, y1, 0],
            [u, y1, 0.006],
            ACO,
          );
        }
      }

      metal.quad(
        [w - 0.004, y0, 0.006],
        [w + 0.006, y0, -0.004],
        [w + 0.006, y1, -0.004],
        [w - 0.004, y1, 0.006],
        AL_CLARO,
      );
    }

    for (const lado of [-1, 1]) {
      const x = lado * (w - 0.019);

      rebite(metal, x, B + 0.079, 0.006, 0.004);
      rebite(metal, x, S - 0.047, 0.006, 0.004);

      if (A - S > 0.108) {
        rebite(metal, x, S + 0.039, 0.006, 0.0037);
      }
    }

    const quantidade = Math.max(2, Math.ceil(2 * w / 0.43));

    for (let i = 0; i < quantidade; i++) {
      const t = (i + 0.5) / quantidade;
      const x = (t * 2 - 1) * (w - 0.066);
      const k = chave + face * 101 + i * 17;
      const desvio = (rnd(k) - 0.5) * 0.0015;

      rebite(metal, x, B + 0.022 + desvio, 0.006, 0.0038);
      rebite(metal, x, A - 0.023 - desvio, 0.007, 0.0038);
    }

    // Pequenas falhas no acabamento escovado.
    const riscos = Math.max(3, Math.floor(w * 9));

    for (let i = 0; i < riscos; i++) {
      const k = chave + face * 373 + i * 31;
      const x = (rnd(k) * 2 - 1) * (w - 0.091);
      const embaixo = rnd(k + 1) < 0.55;
      const y = embaixo
        ? B + 0.017 + rnd(k + 2) * 0.009
        : A - 0.028 + rnd(k + 2) * 0.009;
      const z = embaixo ? 0.0101 : 0.0111;
      const l = 0.006 + rnd(k + 3) * 0.025;

      metal.tri(
        [x, y, z],
        [x + l, y + 0.0015, z],
        [x + l * 0.27, y + 0.0017, z],
        i % 3 === 0 ? AL_CLARO : AL_ESC,
      );
    }
  }

  // Uma única peça curva abraça duas faces em cada canto.
  function canto(w: number, superior: boolean): void {
    const centro = w - 0.014;
    const topo = superior ? A : B - 0.004;
    const sentido = superior ? -1 : 1;

    const linhas: [number, number, number, number][] = [
      [0, 0.017, 0.003, 0.048],
      [0.005, 0.026, 0.012, 0.048],
      [0.017, 0.034, 0.012, 0.048],
      [0.030, 0.037, 0.012, 0.048],
      [0.043, 0.032, 0.011, 0.043],
      [0.053, 0.024, 0.008, 0.035],
      [0.060, 0.017, 0.003, 0.030],
    ];

    const tons = [
      AL_CLARO, AL, '#a5aaab', AL, AL_MEIO, ACO,
    ];

    const grades: Vec[][] = [];
    const n = 5;

    for (const [t, raio, d, abertura] of linhas) {
      const y = topo + sentido * t;
      const linha: Vec[] = [[w - abertura, y, d]];

      for (let j = 0; j <= n; j++) {
        const a = j * Math.PI / (2 * n);

        linha.push([
          centro + raio * Math.sin(a),
          y,
          -0.014 + raio * Math.cos(a),
        ]);
      }

      linha.push([w + d, y, -abertura]);
      grades.push(linha);
    }

    for (let i = 0; i < grades.length - 1; i++) {
      const a = grades[i];
      const b = grades[i + 1];

      for (let j = 0; j < a.length - 1; j++) {
        if (superior) {
          metal.quad(b[j], b[j + 1], a[j + 1], a[j], tons[i]);
        } else {
          metal.quad(a[j], a[j + 1], b[j + 1], b[j], tons[i]);
        }
      }

      const fim = a.length - 1;

      const a0: Vec = [a[0][0], a[0][1], -0.001];
      const b0: Vec = [b[0][0], b[0][1], -0.001];
      const a1: Vec = [w - 0.001, a[fim][1], a[fim][2]];
      const b1: Vec = [w - 0.001, b[fim][1], b[fim][2]];

      if (superior) {
        metal.quad(b0, b[0], a[0], a0, AL_ESC);
        metal.quad(b[fim], b1, a1, a[fim], AL_ESC);
      } else {
        metal.quad(a0, a[0], b[0], b0, AL_ESC);
        metal.quad(a[fim], a1, b1, b[fim], AL_ESC);
      }
    }

    const primeira = grades[0];
    const centroPlano: Vec = [w - 0.048, topo, -0.048];

    for (let i = 0; i < primeira.length - 1; i++) {
      if (superior) {
        metal.tri(centroPlano, primeira[i], primeira[i + 1], AL_MEIO);
      } else {
        metal.tri(centroPlano, primeira[i + 1], primeira[i], AL_ESC);
      }
    }

    const y = topo + sentido * 0.023;

    rebite(metal, w - 0.038, y, 0.015, 0.0046);

    pino(
      metal,
      [w + 0.017, y, -0.038],
      'x',
      0.004,
      0.006,
      AL_CLARO,
      6,
    );
  }

  function cuba(n: Nicho): void {
    const { x, y, l, a } = n;

    const exterior = octogono(x, y, l, a, 0.011);
    const chanfro = octogono(x, y, l - 0.004, a - 0.004, 0.009);
    const beira = octogono(x, y, l - 0.014, a - 0.014, 0.008);
    const fundo = octogono(x, y, l - 0.021, a - 0.021, 0.007);

    anel(metal, exterior, chanfro, -0.0006, 0.005, AL_MEIO);
    anel(metal, chanfro, beira, 0.005, 0.005, AL);
    anel(metal, beira, fundo, 0.005, -0.010, AL_ESC);
    tampa(metal, fundo, -0.010, ACO_ESC);

    for (const sx of [-1, 1]) {
      for (const sy of [-1, 1]) {
        rebite(
          metal,
          x + sx * (l - 0.011),
          y + sy * (a - 0.011),
          0.005,
          0.0037,
          AL_CLARO,
        );
      }
    }
  }

  function fecho(n: Nicho): void {
    cuba(n);

    const x = n.x;

    caixaLocal(escuro, x, S, -0.005, 0.091, 0.005, 0.004, PRETO);

    // Gancho da tampa e ponte de retenção.
    caixaLocal(metal, x, S + 0.017, -0.001, 0.055, 0.021, 0.014, ACO);
    caixaLocal(metal, x, S + 0.008, 0.007, 0.046, 0.008, 0.010, AL);
    caixaLocal(metal, x, S - 0.005, 0.003, 0.033, 0.029, 0.010, AL_MEIO);

    pino(metal, [x, S + 0.008, 0.011], 'x', 0.0048, 0.049, AL_CLARO);

    const suporte = octogono(x, S - 0.056, 0.024, 0.043, 0.006);
    chapa(metal, suporte, -0.008, 0.002, ACO, ACO_ESC);

    for (const lado of [-1, 1]) {
      caixaLocal(
        metal,
        x + lado * 0.019,
        S - 0.035,
        0.007,
        0.006,
        0.053,
        0.009,
        AL_MEIO,
      );
    }

    pino(metal, [x, S - 0.082, 0.008], 'x', 0.0058, 0.052, AL);

    torno(
      metal,
      [x, S - 0.054, 0],
      'z',
      [
        [0.002, 0.019, ACO_ESC],
        [0.008, 0.019, AL_MEIO],
        [0.012, 0.015, AL],
      ],
      10,
    );

    // As duas asas estampadas do fecho borboleta.
    for (const lado of [-1, 1]) {
      const ang = -0.115 + (rnd(chave + x * 37) - 0.5) * 0.09;
      const ca = Math.cos(ang);
      const sa = Math.sin(ang);

      const forma: Ponto[] = [
        [0.005, -0.006],
        [0.020, -0.013],
        [0.033, -0.012],
        [0.037, -0.007],
        [0.037, 0.007],
        [0.033, 0.012],
        [0.020, 0.013],
        [0.005, 0.006],
      ];

      const asa: Ponto[] = forma.map(([u, v]) => {
        const dx = lado * u;
        const dy = lado * v;

        return [
          x + dx * ca - dy * sa,
          S - 0.054 + dx * sa + dy * ca,
        ];
      });

      chapa(metal, asa, 0.011, 0.017, AL_CLARO, AL_MEIO);

      const u = lado * 0.026;

      pino(
        metal,
        [x + u * ca, S - 0.054 + u * sa, 0.018],
        'z',
        0.0035,
        0.003,
        ACO,
        6,
      );
    }

    pino(metal, [x, S - 0.054, 0.017], 'z', 0.0085, 0.009, AL, 8);
    pino(metal, [x, S - 0.054, 0.022], 'z', 0.0034, 0.003, ACO_ESC, 6);
  }

  // Tubo dobrado da alça, com seção circular ao longo da curva.
  function tuboAlca(x: number, y: number): void {
    const caminho: Ponto[] = [
      [-0.075, 0.023],
      [-0.075, -0.013],
      [-0.071, -0.023],
      [-0.061, -0.029],
      [0.061, -0.029],
      [0.071, -0.023],
      [0.075, -0.013],
      [0.075, 0.023],
    ];

    const aneis: Vec[][] = [];
    const n = 7;

    for (let i = 0; i < caminho.length; i++) {
      const antes = caminho[Math.max(0, i - 1)];
      const depois = caminho[Math.min(caminho.length - 1, i + 1)];
      const dx = depois[0] - antes[0];
      const dy = depois[1] - antes[1];
      const d = Math.hypot(dx, dy);

      const linha: Vec[] = [];

      for (let j = 0; j < n; j++) {
        const a = TAU * j / n;
        const r = 0.0053 * Math.cos(a);

        linha.push([
          x + caminho[i][0] - dy / d * r,
          y + caminho[i][1] + dx / d * r,
          0.011 + 0.0053 * Math.sin(a),
        ]);
      }

      aneis.push(linha);
    }

    for (let i = 0; i < aneis.length - 1; i++) {
      for (let j = 0; j < n; j++) {
        const k = (j + 1) % n;
        metal.quad(
          aneis[i][j],
          aneis[i][k],
          aneis[i + 1][k],
          aneis[i + 1][j],
          AL,
        );
      }
    }
  }

  function alcaMola(n: Nicho): void {
    cuba(n);

    const x = n.x;
    const y = n.y;

    for (const lado of [-1, 1]) {
      const u = x + lado * 0.071;

      caixaLocal(metal, u, y + 0.021, -0.001, 0.031, 0.025, 0.016, ACO);
      caixaLocal(metal, u, y + 0.025, 0.007, 0.026, 0.013, 0.010, AL_MEIO);

      pino(
        metal,
        [u, y + 0.022, 0.010],
        'x',
        0.009,
        0.032,
        AL,
        8,
      );

      for (let j = -1; j <= 1; j++) {
        pino(
          metal,
          [u + j * 0.006, y + 0.022, 0.010],
          'x',
          0.0102,
          0.0027,
          j === 0 ? ACO_ESC : ACO,
          7,
        );
      }
    }

    tuboAlca(x, y);

    torno(
      escuro,
      [x, y - 0.029, 0.011],
      'x',
      [
        [-0.060, 0.008, PRETO],
        [-0.056, 0.012, BORRACHA],
        [-0.049, 0.012, PRETO],
        [-0.046, 0.0108, BORRACHA],
        [0.046, 0.0108, PRETO],
        [0.049, 0.012, BORRACHA],
        [0.056, 0.012, BORRACHA],
        [0.060, 0.008, PRETO],
      ],
      9,
    );

    for (const lado of [-1, 1]) {
      pino(
        metal,
        [x + lado * 0.059, y - 0.029, 0.011],
        'x',
        0.009,
        0.005,
        ACO,
        8,
      );
    }
  }

  function dobradica(x: number): void {
    for (const lado of [-1, 1]) {
      const y = S + lado * 0.028;

      caixaLocal(metal, x, y, 0.009, 0.090, 0.037, 0.009, AL_MEIO);

      for (const sx of [-1, 1]) {
        rebite(metal, x + sx * 0.031, y, 0.0135, 0.0042);
      }
    }

    pino(metal, [x, S, 0.015], 'x', 0.007, 0.102, ACO, 8);

    for (const lado of [-1, 1]) {
      pino(
        metal,
        [x + lado * 0.032, S, 0.015],
        'x',
        0.009,
        0.028,
        AL,
        8,
      );
    }
  }

  for (let face = 0; face < 4; face++) {
    const giro = face * Math.PI / 2;
    const frente = face === 0;
    const lateral = face === 1 || face === 3;
    const w = lateral ? Z : X;
    const d = lateral ? X : Z;
    const pos: Vec = [Math.sin(giro) * d, 0, Math.cos(giro) * d];

    const nichos = frente ? nichosFrente : lateral ? [alca] : [];

    painel(w, nichos, frente);
    molduras(w, frente, face);
    canto(w, true);
    canto(w, false);

    for (const n of nichos) {
      if (n.tipo === 'fecho') fecho(n);
      else alcaMola(n);
    }

    if (face === 2) {
      dobradica(-afastamento);
      dobradica(afastamento);
      if (grande) dobradica(0);
    }

    metal.guardar(giro, pos);
    escuro.guardar(giro, pos);
    paineis.guardar(giro, pos);
    frontal.guardar(giro, pos);
  }

  // Tampo de compensado revestido, rente à face superior dos perfis.
  const tx = X - 0.022;
  const tz = Z - 0.022;

  paineis.quad(
    [-tx, T, tz],
    [tx, T, tz],
    [tx, T, -tz],
    [-tx, T, -tz],
    BRANCO,
    [0, 0],
    [2 * tx / 0.333, 0],
    [2 * tx / 0.333, 2 * tz / 0.333],
    [0, 2 * tz / 0.333],
  );

  escuro.quad(
    [-X, B, -Z],
    [X, B, -Z],
    [X, B, Z],
    [-X, B, Z],
    SOMBRA,
  );

  // Fechamento interno dos encontros entre tampo e cantoneiras.
  for (const lado of [-1, 1]) {
    const x0 = lado < 0 ? -X : tx;
    const x1 = lado < 0 ? -tx : X;

    for (const sz of [-1, 1]) {
      const z0 = sz < 0 ? -Z : Z - 0.048;
      const z1 = sz < 0 ? -Z + 0.048 : Z;

      escuro.quad(
        [x0, T - 0.004, z1],
        [x1, T - 0.004, z1],
        [x1, T - 0.004, z0],
        [x0, T - 0.004, z0],
        ACO_ESC,
      );
    }
  }

  function rodizio(x: number, z: number, indice: number): void {
    const k = chave + 4700 + indice * 43;
    const giro = (rnd(k) - 0.5) * 0.83 + (indice % 2 ? Math.PI : 0);
    const centro: Vec = [0.012, 0.034, 0];

    torno(
      escuro,
      centro,
      'z',
      [
        [-0.017, 0.016, PRETO],
        [-0.017, 0.027, BORRACHA],
        [-0.012, 0.034, BORRACHA],
        [0.012, 0.034, BORRACHA],
        [0.017, 0.027, PRETO],
        [0.017, 0.016, PRETO],
      ],
      14,
      false,
    );

    pino(metal, centro, 'z', 0.017, 0.035, ACO, 10);

    caixaLocal(metal, 0, 0.079, 0, 0.072, 0.006, 0.064, AL_ESC);
    pino(metal, [0, 0.072, 0], 'y', 0.024, 0.009, ACO, 10);
    caixaLocal(metal, 0, 0.065, 0, 0.041, 0.007, 0.053, AL_MEIO);

    const garfo: Ponto[] = [
      [0.004, 0.023],
      [0.020, 0.023],
      [0.026, 0.034],
      [0.016, 0.064],
      [-0.017, 0.064],
      [-0.009, 0.040],
    ];

    chapa(metal, garfo, 0.019, 0.024, AL_MEIO, ACO);
    chapa(metal, garfo, -0.024, -0.019, AL_MEIO, ACO);

    pino(metal, centro, 'z', 0.0067, 0.055, AL_CLARO, 8);

    const pos: Vec = [x, 0, z];

    metal.guardar(giro, pos);
    escuro.guardar(giro, pos);
  }

  // Separa as peças fixas antes de girar os rodízios.
  metal.guardar();
  escuro.guardar();
  paineis.guardar();

  let indiceRoda = 0;

  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) {
      rodizio(
        sx * (X - 0.084),
        sz * (Z - 0.073),
        indiceRoda++,
      );
    }
  }

  // O feltro tem 4 mm. A superfície de apoio permanece exatamente em A.
  function feltro(): void {
    const metade = Math.min(L * 0.286, X - 0.075);
    const fundo = -Z + Math.min(0.085, P * 0.125);
    const dobra = Z + 0.004;
    const raio = 0.012;
    const espessura = 0.004;
    const colunas = grande ? 44 : 32;

    const fase = rnd(chave + 71) * TAU;
    const fase2 = rnd(chave + 79) * TAU;
    const deslocamento = (rnd(chave + 93) - 0.5) * 0.009;

    interface Amostra {
      p: Vec;
      uv: UV;
    }

    const grade: Amostra[][] = [];

    for (let i = 0; i <= colunas; i++) {
      const u = i / colunas;
      const x = (u * 2 - 1) * metade + deslocamento;
      const onda1 = Math.sin(x * 44 + fase);
      const onda2 = Math.sin(x * 93 + fase2);
      const onda3 = Math.sin(x * 21 + fase * 0.7);

      const volume = 0.0033 * onda1 + 0.0017 * onda2 + 0.001 * onda3;
      const queda = 0.060 + onda3 * 0.0036 + onda2 * 0.0015;
      const beirada = 0.0013 * Math.sin(u * 11 + fase);
      const linha: Amostra[] = [];

      function ponto(
        px: number,
        py: number,
        pz: number,
        caminho: number,
      ): void {
        linha.push({
          p: [px, py, pz],
          uv: [(x + metade) / 0.245, caminho / 0.245],
        });
      }

      const comprimento = dobra - fundo;

      ponto(x, T, fundo + beirada, -espessura);
      ponto(x, A, fundo + beirada, 0);
      ponto(x, A, dobra, comprimento);

      for (let j = 1; j <= 4; j++) {
        const a = Math.PI * j / 8;
        const intensidade = Math.sin(a) ** 2;

        ponto(
          x + 0.0009 * onda3 * intensidade,
          A - raio * (1 - Math.cos(a)),
          dobra + raio * Math.sin(a) + volume * intensidade * 0.30,
          comprimento + raio * a,
        );
      }

      const arco = comprimento + raio * Math.PI / 2;

      for (let j = 1; j <= 3; j++) {
        const t = j / 3;
        const profundidade =
          dobra + raio +
          volume * (0.30 + t * 0.70) +
          0.0015 * Math.sin(t * Math.PI);

        ponto(
          x + 0.0009 * onda3 + t * 0.0013 * onda1,
          A - raio - (queda - raio) * t,
          profundidade,
          arco + (queda - raio) * t,
        );
      }

      const ultimo = linha[linha.length - 1].p;

      ponto(
        ultimo[0],
        ultimo[1] + 0.0007,
        ultimo[2] - espessura,
        arco + queda - raio + espessura,
      );

      ponto(
        x + 0.0009 * onda3,
        A - raio - 0.003,
        dobra + raio + volume * 0.30 - espessura,
        arco + 0.003,
      );

      grade.push(linha);
    }

    for (let i = 0; i < colunas; i++) {
      const esquerda = grade[i];
      const direita = grade[i + 1];

      for (let j = 0; j < esquerda.length - 1; j++) {
        const a = esquerda[j];
        const b = esquerda[j + 1];
        const c = direita[j + 1];
        const d = direita[j];

        const tom = j === 0
          ? '#a2a8a5'
          : j === esquerda.length - 3
            ? '#afb5ae'
            : j === esquerda.length - 2
              ? '#717b7b'
              : BRANCO;

        tecido.quad(
          a.p, b.p, c.p, d.p,
          tom,
          a.uv, b.uv, c.uv, d.uv,
        );
      }
    }

    // Espessura visível nas duas laterais do pano.
    for (const lado of [-1, 1]) {
      const linha = grade[lado < 0 ? 0 : colunas];

      for (let j = 1; j < linha.length - 3; j++) {
        const a = linha[j];
        const b = linha[j + 1];

        function avesso(p: Vec, indice: number): Vec {
          const t = Math.max(0, Math.min(1, (indice - 2) / 4));
          const ang = t * Math.PI / 2;

          return [
            p[0],
            p[1] - espessura * Math.cos(ang),
            p[2] - espessura * Math.sin(ang),
          ];
        }

        const ai = avesso(a.p, j);
        const bi = avesso(b.p, j + 1);
        const ua: UV = [a.uv[0] + 0.016, a.uv[1]];
        const ub: UV = [b.uv[0] + 0.016, b.uv[1]];

        if (lado < 0) {
          tecido.quad(
            a.p, ai, bi, b.p,
            '#949d9a',
            a.uv, ua, ub, b.uv,
          );
        } else {
          tecido.quad(
            a.p, b.p, bi, ai,
            '#949d9a',
            a.uv, b.uv, ub, ua,
          );
        }
      }
    }
  }

  feltro();

  metal.montar(raiz, matMetal, 'Perfis e ferragens', 0.88);
  escuro.montar(raiz, matEscuro, 'Borracha e recessos', 0.90);
  paineis.montar(raiz, matChapa, 'Chapa preta texturizada');
  frontal.montar(raiz, matFrente, 'Frente com etiquetas e desgaste');
  tecido.montar(raiz, matPano, 'Feltro sobre o tampo', 1.03);

  return raiz;
}
