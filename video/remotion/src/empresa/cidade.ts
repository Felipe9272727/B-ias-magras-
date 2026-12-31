// cidade.ts
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {clamp, COR, MARCAS, pinta, rnd, suave} from './base';
import type {Marca} from './base';

const PASSO = 15;
const RUA = 4.4;
const QUADRA = PASSO - RUA;
const CALCADA = QUADRA + 1;
const PISO = 0.16;
const LIMITE = 170000;
const TAU = Math.PI * 2;

type Ponto = [number, number, number];
type UV = [number, number, number, number, number];
type Luz = [number, number, number];
type Rota = {
  x: number;
  z: number;
  dir: 0 | 1;
  s: number;
  v: number;
};

type Terreno = {
  x: number;
  z: number;
  n: number;
  dist: number;
  praca: boolean;
};

type Sinal = {
  feixes: THREE.InstancedMesh;
  simbolos: THREE.InstancedMesh;
};

const AZUL = '#35435d';
const PEDRA = '#536079';
const CONCRETO = '#414e67';
const METAL = '#35445d';
const SOMBRA = '#151e32';
const VIDRO = '#243751';
const MARFIM = '#69738a';
const BRONZE = '#655953';

const SOLIDO: UV = [0, 0, 0, 1, 1];

const escolhe = <T>(lista: readonly T[], n: number): T =>
  lista[Math.min(lista.length - 1, Math.floor(rnd(n) * lista.length))];

const inteiro = (n: number, a: number, b: number): number =>
  a + Math.floor(rnd(n) * (b - a + 1));

const acabamento = (t: THREE.CanvasTexture, repete = false) => {
  t.wrapS = repete ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  t.wrapT = repete ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 4;
  t.needsUpdate = true;
  return t;
};

const ret = (
  c: CanvasRenderingContext2D,
  cor: string,
  x: number,
  y: number,
  w: number,
  h: number
) => {
  c.fillStyle = cor;
  c.fillRect(x, y, w, h);
};

const linha = (
  c: CanvasRenderingContext2D,
  cor: string,
  largura: number,
  x: number,
  y: number,
  a: number,
  b: number
) => {
  c.strokeStyle = cor;
  c.lineWidth = largura;
  c.beginPath();
  c.moveTo(x, y);
  c.lineTo(a, b);
  c.stroke();
};

const disco = (
  c: CanvasRenderingContext2D,
  cor: string,
  x: number,
  y: number,
  r: number
) => {
  c.fillStyle = cor;
  c.beginPath();
  c.arc(x, y, r, 0, TAU);
  c.fill();
};

const halo = (
  c: CanvasRenderingContext2D,
  x: number,
  y: number,
  r: number,
  cor: string
) => {
  const g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, cor);
  g.addColorStop(1, 'rgba(255,178,92,0)');
  c.fillStyle = g;
  c.fillRect(x - r, y - r, r * 2, r * 2);
};

// Cada coluna do atlas corresponde a uma linguagem de fachada.
function atlasFachadas(semente: number): THREE.CanvasTexture {
  const paredes = [
    '#39445b', '#20334e', '#50566a', '#343d52',
    '#39485f', '#303b50', '#414a5e', '#413e50'
  ];

  const quentes = [
    ['#f2c58e', '#99704f'],
    ['#efb577', '#885838'],
    ['#eed4aa', '#947b5e'],
    ['#dfad7f', '#72513d']
  ];

  const textura = pinta(2048, 2048, c => {
    ret(c, '#1e293e', 0, 0, 2048, 2048);

    for (let tipo = 0; tipo < 8; tipo++) {
      c.save();
      c.translate(tipo * 256, 0);
      c.beginPath();
      c.rect(0, 0, 256, 2048);
      c.clip();

      for (let andar = 0; andar < 32; andar++) {
        const y = andar * 64;
        const n = semente * 1709 + tipo * 7103 + andar * 137.17;
        const comercial = tipo === 1;
        const inteiroAceso = comercial && rnd(n + 41) < 0.105;
        const ocupado = rnd(n + 14) < (comercial ? 0.56 : 0.73);
        const tomAndar = rnd(n + 17);
        const grupo = inteiro(n + 27, 0, 3);

        ret(c, paredes[tipo], 0, y, 256, 64);
        ret(c, `rgba(6,13,28,${0.03 + rnd(n) * 0.1})`, 0, y, 256, 64);

        if (tipo === 1) {
          const reflexo = c.createLinearGradient(0, y, 256, y);
          reflexo.addColorStop(0, '#20344e');
          reflexo.addColorStop(0.34, '#344b68');
          reflexo.addColorStop(0.38, '#2a405d');
          reflexo.addColorStop(0.8, '#1c2e48');
          reflexo.addColorStop(1, '#2a415f');
          c.fillStyle = reflexo;
          c.fillRect(0, y, 256, 64);
          ret(c, '#16263e', 0, y + 49, 256, 13);
          ret(c, '#40526a', 0, y + 61, 256, 2);
        } else if (tipo === 2) {
          for (let k = 0; k < 4; k++) {
            ret(c, '#393f53', 0, y + k * 16, 256, 1);
            ret(c, '#5a6071', 0, y + k * 16 + 1, 256, 1);
          }
          ret(c, '#242d41', 0, y + 58, 256, 6);
          ret(c, '#646b7d', 0, y + 56, 256, 2);
        } else if (tipo === 3) {
          for (let k = 0; k < 16; k++) {
            ret(c, '#293447', k * 16, y, 1.5, 64);
            ret(c, '#414b5f', k * 16 + 2, y, 1, 64);
          }
        } else if (tipo === 4) {
          ret(c, '#18273f', 0, y + 13, 256, 35);
          ret(c, '#53627b', 0, y + 48, 256, 3);
          ret(c, '#243149', 0, y + 51, 256, 7);
        } else if (tipo === 5) {
          ret(c, '#121d30', 0, y + 9, 256, 42);
          ret(c, '#43526a', 0, y + 51, 256, 10);
          ret(c, '#202c42', 0, y + 61, 256, 3);

          for (let k = 0; k < 4; k++) {
            const x = k * 64;
            ret(c, '#2e3b53', x, y + 8, 7, 44);
            ret(c, '#48556b', x, y + 8, 2, 44);
            if (rnd(n + k * 19) < 0.26) {
              ret(c, '#847c6b', x + 13, y + 15, 34, 2);
              ret(c, 'rgba(219,185,132,.08)', x + 8, y + 18, 48, 14);
            }
          }

          linha(c, '#29364c', 3, 0, y + 43, 128, y + 17);
          linha(c, '#29364c', 3, 128, y + 17, 256, y + 43);
          ret(c, '#526078', 0, y + 37, 256, 2);
          ret(c, '#29374d', 0, y + 45, 256, 2);
          continue;
        } else if (tipo === 6) {
          for (let a = 0; a < 16; a++) {
            for (let b = 0; b < 4; b++) {
              const x = a * 16;
              const v = y + b * 16;
              ret(c, '#596276', x, v, 15, 15);
              ret(c, '#222e43', x + 2, v + 2, 11, 11);
              ret(c, '#141f33', x + 4, v + 3, 9, 9);
              if (rnd(n + a * 29 + b * 7) < 0.035) {
                ret(c, '#736452', x + 4, v + 4, 7, 7);
              }
            }
          }
          ret(c, '#263248', 0, y + 60, 256, 4);
          continue;
        } else if (tipo === 7) {
          for (let b = 0; b < 8; b++) {
            ret(c, '#313446', 0, y + b * 8, 256, 1);
            for (let a = -1; a < 11; a++) {
              ret(c, '#353748', a * 26 + (b % 2) * 13, y + b * 8, 1, 8);
            }
          }
        } else {
          ret(c, '#253148', 0, y + 53, 256, 11);
          ret(c, '#4a566e', 0, y + 52, 256, 2);
        }

        for (let apt = 0; apt < 4; apt++) {
          const x = apt * 64;
          const a = n + apt * 29.37;
          const par = Math.floor(apt / 2);
          const familia = n + par * 93.1;
          const vizinho = rnd(familia + 9) < 0.18;
          const escolhido = apt === grupo;
          const acesa = inteiroAceso || (
            ocupado &&
            (escolhido ? rnd(a + 4) < 0.53 :
              vizinho ? rnd(a + 4) < 0.34 : rnd(a + 4) < 0.052)
          );

          const fria = comercial
            ? tomAndar < 0.17
            : rnd(familia + 73) < 0.052;

          const paleta = fria
            ? ['#a4becb', '#586e84']
            : escolhe(quentes, inteiroAceso ? n + 22 : familia + 21);

          const margem = [7, 2, 13, 7, 2, 4, 3, 14][tipo];
          const cima = [9, 4, 8, 19, 15, 8, 8, 7][tipo];
          const altura = [40, 43, 43, 26, 31, 40, 40, 45][tipo];
          const largura = 64 - margem * 2;
          const u = x + margem;
          const v = y + cima;

          if (tipo === 2 || tipo === 7) {
            ret(c, '#5c6072', u - 4, v - 3, largura + 8, altura + 7);
            ret(c, '#292e42', u - 3, v - 2, largura + 6, altura + 4);
            ret(c, '#687084', u - 5, v + altura + 2, largura + 10, 3);
          }

          ret(c, '#121b30', u - 1, v - 1, largura + 2, altura + 2);

          const vidro = c.createLinearGradient(u, v, u, v + altura);
          vidro.addColorStop(0, comercial ? '#293e59' : '#24334b');
          vidro.addColorStop(0.35, comercial ? '#233852' : '#1c2a42');
          vidro.addColorStop(1, '#111c31');
          c.fillStyle = vidro;
          c.fillRect(u + 1, v + 1, largura - 2, altura - 2);

          if (acesa) {
            const luz = c.createLinearGradient(u, v, u, v + altura);
            luz.addColorStop(0, paleta[0]);
            luz.addColorStop(0.57, paleta[0]);
            luz.addColorStop(1, paleta[1]);

            c.save();
            c.globalAlpha = inteiroAceso
              ? 0.48 + rnd(a + 32) * 0.18
              : 0.47 + rnd(a + 32) * 0.47;
            c.fillStyle = luz;
            c.fillRect(u + 2, v + 2, largura - 4, altura - 4);
            c.restore();

            if (rnd(a + 34) < 0.44) {
              const persiana = 5 + Math.floor(rnd(a + 35) * altura * 0.55);
              ret(c, 'rgba(17,25,39,.38)', u + 2, v + 2, largura - 4, persiana);
              for (let l = 3; l < persiana; l += 3) {
                ret(c, 'rgba(14,22,38,.25)', u + 2, v + l, largura - 4, 1);
              }
            }

            if (!comercial && rnd(a + 38) < 0.72) {
              const lado = rnd(a + 39) < 0.5;
              const w = largura * (0.15 + rnd(a + 40) * 0.33);
              ret(c, 'rgba(30,29,42,.49)', lado ? u + 2 : u + largura - w - 2,
                v + 2, w, altura - 4);
            }

            if (rnd(a + 42) < 0.35) {
              ret(c, 'rgba(28,29,42,.48)', u + 4, v + altura - 9,
                largura * 0.48, 7);
            }
          }

          const caixilho = comercial ? '#42536c' : '#38445b';
          ret(c, caixilho, u, v, largura, 1.5);
          ret(c, '#172338', u, v + altura - 2, largura, 2);
          ret(c, caixilho, u + largura * 0.5 - 1, v, 2, altura);

          if (comercial || tipo === 4) {
            ret(c, '#34455f', x, y, 2, 64);
            ret(c, '#455773', x + 2, y, 1, 64);
          } else {
            ret(c, '#354056', u, v + altura * 0.29, largura, 1.5);
          }

          if (tipo === 0 && apt % 2 === 0) {
            ret(c, '#505b70', x + 53, y + 43, 10, 7);
            ret(c, '#253147', x + 54, y + 44, 8, 5);
          }
        }

        ret(c, 'rgba(6,12,27,.29)', 0, y, 256, 3);
        ret(c, 'rgba(147,164,193,.09)', 0, y + 3, 256, 1);
      }

      c.restore();
    }
  });

  const t = acabamento(textura);
  t.wrapT = THREE.RepeatWrapping;
  return t;
}

// Vitrines, coberturas e pisos compartilham um segundo atlas.
function atlasDetalhes(semente: number): THREE.CanvasTexture {
  return acabamento(pinta(1024, 1024, c => {
    for (let id = 0; id < 16; id++) {
      c.save();
      c.translate((id % 4) * 256, Math.floor(id / 4) * 256);
      c.beginPath();
      c.rect(0, 0, 256, 256);
      c.clip();

      ret(c, '#273349', 0, 0, 256, 256);

      if (id < 4) {
        const portaria = id === 0;
        const loja = id === 1;
        const aberta = portaria || loja;

        ret(c, '#414c61', 0, 0, 256, 256);
        ret(c, '#1a253b', 0, 17, 256, 220);

        if (aberta) {
          const g = c.createLinearGradient(0, 23, 0, 233);
          g.addColorStop(0, loja ? '#a0815b' : '#9c815f');
          g.addColorStop(0.25, loja ? '#786247' : '#695944');
          g.addColorStop(0.78, '#403d3e');
          g.addColorStop(1, '#202a3d');
          c.fillStyle = g;
          c.fillRect(9, 26, 238, 202);

          for (let k = 0; k < 4; k++) {
            const x = 32 + k * 64;
            halo(c, x, 42, 68, 'rgba(255,201,128,.39)');
            ret(c, '#f4cf93', x - 10, 36, 20, 4);
          }

          if (loja) {
            for (let k = 0; k < 3; k++) {
              const y = 102 + k * 33;
              ret(c, '#392f2d', 18, y, 220, 6);
              for (let b = 0; b < 13; b++) {
                const n = semente * 123 + k * 31 + b * 13;
                const h = 5 + rnd(n) * 15;
                ret(c, escolhe(['#59473b', '#85704f', '#6c5943'], n + 1),
                  21 + b * 16, y - h, 11, h);
              }
            }
            ret(c, '#343543', 6, 183, 244, 45);
            ret(c, '#675649', 6, 180, 244, 5);
          } else {
            ret(c, '#303342', 20, 51, 54, 177);
            ret(c, '#494541', 24, 56, 46, 163);
            ret(c, '#2c303b', 174, 53, 58, 175);
            ret(c, '#56483c', 179, 60, 48, 158);
            ret(c, '#c9a375', 191, 87, 24, 5);
            ret(c, '#272e3c', 88, 53, 80, 175);
            ret(c, '#6e6253', 92, 58, 72, 164);
            ret(c, '#b3a18c', 123, 137, 3, 30);
            ret(c, '#b3a18c', 131, 137, 3, 30);
            ret(c, '#3a3940', 19, 170, 47, 51);
            for (let k = 0; k < 7; k++) {
              linha(c, '#293c3b', 5, 42, 175, 22 + k * 7,
                118 + rnd(k + 8) * 36);
            }
          }

          for (let k = 0; k <= 4; k++) {
            ret(c, '#1b2639', k * 64 - 3, 20, 6, 215);
            ret(c, '#485267', k * 64 - 1, 20, 1.5, 215);
          }
          ret(c, '#29364b', 0, 65, 256, 5);
        } else if (id === 2) {
          ret(c, '#303c51', 7, 25, 242, 204);
          for (let y = 27; y < 228; y += 7) {
            ret(c, '#1e2b40', 7, y, 242, 2);
            ret(c, '#465269', 7, y + 2, 242, 1);
          }
          ret(c, '#202b3e', 124, 26, 8, 204);
          ret(c, '#596276', 114, 181, 27, 8);
        } else {
          ret(c, '#101c30', 7, 25, 242, 205);
          for (let k = 0; k < 13; k++) {
            ret(c, '#344359', 10 + k * 19, 25, 5, 205);
          }
          ret(c, '#48556b', 6, 63, 244, 7);
          ret(c, '#48556b', 6, 174, 244, 7);
          ret(c, '#9c805c', 94, 34, 68, 4);
        }

        ret(c, '#111d31', 0, 0, 256, 15);
        ret(c, '#566077', 0, 235, 256, 9);
        ret(c, '#273348', 0, 244, 256, 12);
      } else if (id === 4 || id === 5) {
        ret(c, id === 4 ? '#3b4559' : '#455268', 0, 0, 256, 256);

        for (let j = 0; j < 32; j++) {
          for (let i = 0; i < 32; i++) {
            const n = i * 71 + j * 17 + semente;
            const onda = Math.sin(i * 0.42 + Math.sin(j * 0.35) * 2.1);
            const escura = id === 5 && onda > 0.42;
            ret(c, escura ? '#26374a' :
              `rgba(139,151,174,${0.025 + rnd(n) * 0.1})`,
              i * 8, j * 8, 7.4, 7.4);
          }
        }

        for (let k = 0; k <= 8; k++) {
          ret(c, 'rgba(15,25,42,.27)', k * 32, 0, 1, 256);
          ret(c, 'rgba(15,25,42,.27)', 0, k * 32, 256, 1);
        }

        c.strokeStyle = '#667084';
        c.lineWidth = 4;
        c.strokeRect(3, 3, 250, 250);
        c.strokeStyle = '#28364b';
        c.lineWidth = 2;
        c.strokeRect(8, 8, 240, 240);

        if (id === 4) {
          ret(c, '#252f43', 27, 27, 202, 202);
          for (const s of [-1, 1]) {
            const x = 128 + s * 109;
            halo(c, x, x, 43, 'rgba(227,157,77,.24)');
          }
        } else {
          for (let k = 0; k < 300; k++) {
            const n = k * 41 + semente;
            ret(c, 'rgba(10,26,39,.12)', rnd(n) * 256,
              rnd(n + 1) * 256, 2, 2);
          }
        }
      } else if (id === 6) {
        ret(c, '#303d53', 0, 0, 256, 256);
        for (let k = 0; k < 900; k++) {
          const n = k * 13.71 + semente;
          ret(c, `rgba(136,148,164,${rnd(n) * 0.12})`,
            rnd(n + 1) * 256, rnd(n + 2) * 256, 1.8, 1.8);
        }
        for (let k = 0; k <= 4; k++) {
          ret(c, '#263349', k * 64, 0, 2, 256);
          ret(c, '#263349', 0, k * 64, 256, 2);
        }
        c.strokeStyle = '#1b293e';
        c.lineWidth = 10;
        c.strokeRect(5, 5, 246, 246);
        for (const x of [21, 235]) {
          for (const y of [21, 235]) {
            disco(c, '#1a2638', x, y, 5);
            disco(c, '#49566a', x, y, 2);
          }
        }
      } else if (id === 7) {
        ret(c, '#58657b', 0, 0, 256, 256);
        c.strokeStyle = '#263349';
        c.lineWidth = 8;
        c.strokeRect(7, 7, 242, 242);
        disco(c, '#303e51', 128, 128, 108);
        disco(c, '#142238', 128, 128, 99);

        for (let k = 0; k < 7; k++) {
          c.save();
          c.translate(128, 128);
          c.rotate(k * TAU / 7);
          c.fillStyle = '#44546b';
          c.beginPath();
          c.moveTo(0, 0);
          c.bezierCurveTo(40, -16, 95, -5, 96, 27);
          c.quadraticCurveTo(48, 12, 0, 0);
          c.fill();
          c.restore();
        }

        for (let r = 22; r < 101; r += 13) {
          c.strokeStyle = '#68768a';
          c.lineWidth = 2;
          c.beginPath();
          c.arc(128, 128, r, 0, TAU);
          c.stroke();
        }
        disco(c, '#667287', 128, 128, 15);
      } else if (id === 8) {
        ret(c, '#647687', 0, 0, 256, 256);
        ret(c, '#263e51', 7, 7, 242, 242);
        ret(c, '#246070', 12, 12, 232, 232);
        const g = c.createLinearGradient(0, 0, 250, 250);
        g.addColorStop(0, '#285568');
        g.addColorStop(0.5, '#397e87');
        g.addColorStop(1, '#1b4b61');
        c.fillStyle = g;
        c.fillRect(15, 15, 226, 226);

        for (let k = 0; k < 90; k++) {
          const n = k * 7.39 + semente;
          const x = 18 + rnd(n) * 202;
          const y = 18 + rnd(n + 2) * 218;
          linha(c, 'rgba(159,220,215,.18)', 1.5, x, y,
            Math.min(238, x + rnd(n + 3) * 29), y + rnd(n + 5) * 5);
        }

        ret(c, '#799497', 18, 17, 58, 11);
        ret(c, '#597f86', 18, 29, 58, 10);
        ret(c, '#446f7f', 18, 40, 58, 9);
      } else if (id === 9) {
        ret(c, '#304050', 0, 0, 256, 256);
        disco(c, '#384c56', 128, 128, 117);
        c.strokeStyle = '#a99d75';
        c.lineWidth = 7;
        c.beginPath();
        c.arc(128, 128, 104, 0, TAU);
        c.stroke();
        c.strokeStyle = '#758382';
        c.lineWidth = 3;
        c.beginPath();
        c.arc(128, 128, 84, 0, TAU);
        c.stroke();
        ret(c, '#a4ab9e', 89, 71, 18, 114);
        ret(c, '#a4ab9e', 149, 71, 18, 114);
        ret(c, '#a4ab9e', 96, 119, 63, 18);
      } else if (id === 10) {
        ret(c, '#263a51', 0, 0, 256, 256);
        const g = c.createLinearGradient(0, 0, 0, 256);
        g.addColorStop(0, '#425970');
        g.addColorStop(0.3, '#2a4059');
        g.addColorStop(1, '#17263c');
        c.fillStyle = g;
        c.fillRect(0, 0, 256, 256);
        for (let k = 0; k <= 6; k++) {
          ret(c, '#68778a', k * 256 / 6 - 2, 0, 4, 256);
        }
        ret(c, '#8490a0', 0, 0, 256, 13);
        ret(c, '#36445b', 0, 14, 256, 8);
        ret(c, '#495a72', 0, 236, 256, 20);
      } else if (id === 11) {
        ret(c, '#364359', 0, 0, 256, 256);
        for (let j = 0; j < 12; j++) {
          for (let i = 0; i < 12; i++) {
            const x = i * 22;
            const y = j * 22;
            ret(c, '#626c7e', x, y, 21, 21);
            ret(c, '#222e43', x + 3, y + 3, 15, 15);
            linha(c, '#4c586d', 4, x + 3, y + 3, x + 18, y + 18);
          }
        }
      } else if (id === 12 || id === 14) {
        ret(c, '#202b40', 0, 0, 256, 256);
        ret(c, '#48546a', 4, 8, 248, 240);
        ret(c, '#273248', 8, 16, 240, 224);
        c.save();
        c.translate(128, 128);
        c.scale(1, 2.5);
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.font = '900 37px Poppins, sans-serif';
        c.fillStyle = '#131d31';
        c.fillText(id === 12 ? 'GALERIA' : 'LOJAS', 1, 3, 222);
        c.fillStyle = '#586276';
        c.fillText(id === 12 ? 'GALERIA' : 'LOJAS', 0, 0, 222);
        c.restore();
      } else if (id === 13) {
        for (let k = 0; k < 32; k++) {
          ret(c, '#334259', k * 8, 0, 8, 256);
          ret(c, '#506078', k * 8, 0, 2, 256);
          ret(c, '#1d2c42', k * 8 + 6, 0, 2, 256);
        }
        for (let k = 0; k < 4; k++) {
          ret(c, '#253349', 0, k * 64, 256, 3);
        }
      } else {
        ret(c, '#46566e', 0, 0, 256, 256);
        for (let k = 0; k < 20; k++) {
          ret(c, '#1f2e44', 9, k * 12 + 9, 238, 7);
          ret(c, '#647187', 9, k * 12 + 8, 238, 2);
        }
        ret(c, '#405169', 123, 5, 10, 246);
      }

      c.restore();
    }
  }));
}

function asfalto(semente: number): THREE.CanvasTexture {
  return acabamento(pinta(512, 512, c => {
    ret(c, '#151e30', 0, 0, 512, 512);

    for (let k = 0; k < 10500; k++) {
      const n = k * 13.1 + semente * 719;
      ret(c, `rgba(121,137,158,${rnd(n) * 0.065})`,
        rnd(n + 1) * 512, rnd(n + 2) * 512, 1.4, 1.4);
    }

    for (let lado = 0; lado < 4; lado++) {
      c.save();
      c.translate(256, 256);
      c.rotate(lado * Math.PI / 2);
      c.translate(-256, -256);

      ret(c, '#202a3b', 58, 50, 396, 9);
      ret(c, '#0d1728', 58, 56, 396, 5);

      for (let k = 0; k < 5; k++) {
        ret(c, 'rgba(154,146,116,.43)', 92 + k * 71, 0, 32, 1.8);
      }

      for (let k = 0; k < 5; k++) {
        ret(c, 'rgba(130,140,151,.35)', 75, 5 + k * 10, 13, 5);
      }

      ret(c, 'rgba(132,141,153,.3)', 96, 4, 2.5, 45);

      for (const x of [129, 382]) {
        ret(c, '#0c1626', x, 46, 15, 7);
        for (let k = 0; k < 5; k++) {
          ret(c, '#354056', x + k * 3, 46, 1.2, 7);
        }
      }

      c.restore();
    }

    halo(c, 63, 63, 79, 'rgba(212,140,71,.18)');
    halo(c, 449, 449, 79, 'rgba(212,140,71,.18)');

    for (const p of [[29, 165], [344, 482]]) {
      disco(c, '#202b3e', p[0], p[1], 8);
      disco(c, '#111c2e', p[0], p[1], 6);
      for (let k = -1; k <= 1; k++) {
        linha(c, '#2d394b', 1, p[0] - 4, p[1] + k * 3,
          p[0] + 4, p[1] + k * 3);
      }
    }
  }, true), true);
}

const detalhe = (id: number): UV => {
  const u = (id % 4) / 4;
  const v = 1 - (Math.floor(id / 4) + 1) / 4;
  const borda = 2.5 / 1024;
  return [2, u + borda, v + borda, u + 0.25 - borda, v + 0.25 - borda];
};

const fachada = (
  tipo: number,
  largura: number,
  andares: number,
  n: number
): UV => {
  const modulos = Math.max(1, Math.min(4, Math.round(largura / 1.78)));
  const inicio = inteiro(n + 4.17, 0, 4 - modulos);
  const piso = inteiro(n + 9.23, 0, 31);
  const a = tipo / 8 + inicio / 32;
  return [1, a + 0.001, piso / 32, a + modulos / 32 - 0.001,
    (piso + andares) / 32];
};

// Faces independentes permitem controlar a orientação e a luz de cada plano.
class BufferCidade {
  private pos: number[] = [];
  private uv: number[] = [];
  private cores: number[] = [];
  private indices: number[] = [];

  get triangulos(): number {
    return this.indices.length / 3;
  }

  face(
    pontos: Ponto[],
    tex: UV,
    cor: THREE.Color,
    base: number,
    topo: number
  ) {
    const i = this.pos.length / 3;
    const quatro = pontos.length === 4;

    for (let k = 0; k < pontos.length; k++) {
      const p = pontos[k];
      this.pos.push(p[0], p[1], p[2]);

      const alto = k >= 2;
      const fator = alto ? topo : base;
      this.cores.push(cor.r * fator, cor.g * fator, cor.b * fator);

      if (quatro) {
        this.uv.push(k === 0 || k === 3 ? tex[1] : tex[3],
          alto ? tex[4] : tex[2]);
      } else {
        this.uv.push(k === 0 ? tex[1] : k === 1 ? tex[3] :
          (tex[1] + tex[3]) * 0.5, alto ? tex[4] : tex[2]);
      }
    }

    this.indices.push(i, i + 1, i + 2);
    if (quatro) this.indices.push(i, i + 2, i + 3);
  }

  geometria(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.cores, 3));
    g.setIndex(this.indices);
    return g;
  }
}

const cacheCor = new Map<string, THREE.Color>();

function tinta(cor: string): THREE.Color {
  let c = cacheCor.get(cor);
  if (!c) {
    c = new THREE.Color(cor);
    cacheCor.set(cor, c);
  }
  return c;
}

const DX = [1, 0, -1, 0];
const DZ = [0, -1, 0, 1];
const LUZ_FACE = [0.92, 0.7, 0.58, 0.8];

class Construcao {
  buffers = [new BufferCidade(), new BufferCidade(), new BufferCidade()];
  lampadas: Luz[] = [];
  balizas: Luz[] = [];

  private x = 0;
  private z = 0;
  private giro = 0;

  constructor(
    readonly terreno: Terreno,
    readonly nivel: number
  ) {}

  get custo(): number {
    return this.buffers.reduce((s, g) => s + g.triangulos, 0)
      + (this.lampadas.length + this.balizas.length) * 2;
  }

  origem(x = 0, z = 0, giro = 0) {
    this.x = x;
    this.z = z;
    this.giro = giro & 3;
  }

  ponto(x: number, y: number, z: number): Ponto {
    const a = DX[this.giro];
    const b = DZ[this.giro];
    return [
      this.terreno.x + this.x + x * a - z * b,
      y,
      this.terreno.z + this.z + x * b + z * a
    ];
  }

  poligono(
    p: Ponto[],
    cor: string,
    tex: UV = SOLIDO,
    base = 1,
    topo = base
  ) {
    this.buffers[tex[0]].face(
      p.map(v => this.ponto(v[0], v[1], v[2])),
      tex, tinta(cor), base, topo
    );
  }

  parede(
    x: number, y: number, z: number,
    largura: number, altura: number, direcao: number,
    cor: string, tex: UV = SOLIDO,
    forca = 1, pe = 0.89
  ) {
    const d = direcao & 3;
    const a = DX[d] * largura * 0.5;
    const b = DZ[d] * largura * 0.5;
    const luz = LUZ_FACE[(d + this.giro) & 3] * forca;
    this.poligono([
      [x - a, y, z - b],
      [x + a, y, z + b],
      [x + a, y + altura, z + b],
      [x - a, y + altura, z - b]
    ], cor, tex, luz * pe, luz);
  }

  tampo(
    x: number, y: number, z: number,
    w: number, p: number,
    cor: string, tex: UV = SOLIDO, forca = 1
  ) {
    const a = w / 2;
    const b = p / 2;
    this.poligono([
      [x - a, y, z + b], [x + a, y, z + b],
      [x + a, y, z - b], [x - a, y, z - b]
    ], cor, tex, forca);
  }

  lados(
    x: number, y: number, z: number,
    w: number, h: number, p: number,
    cor: string, tex: UV = SOLIDO
  ) {
    this.parede(x, y, z + p / 2, w, h, 0, cor, tex);
    this.parede(x + w / 2, y, z, p, h, 1, cor, tex);
    this.parede(x, y, z - p / 2, w, h, 2, cor, tex);
    this.parede(x - w / 2, y, z, p, h, 3, cor, tex);
  }

  caixa(
    x: number, y: number, z: number,
    w: number, h: number, p: number,
    cor: string, topo = cor, fundo = false
  ) {
    this.lados(x, y, z, w, h, p, cor);
    this.tampo(x, y + h, z, w, p, topo);

    if (fundo) {
      const a = w / 2;
      const b = p / 2;
      this.poligono([
        [x - a, y, z - b], [x + a, y, z - b],
        [x + a, y, z + b], [x - a, y, z + b]
      ], cor, SOLIDO, 0.36);
    }
  }

  cilindro(
    x: number, y: number, z: number,
    r0: number, r1: number, h: number,
    lados: number, cor: string, topo: string,
    irregular = 0, n = 0
  ) {
    const baixo: Ponto[] = [];
    const alto: Ponto[] = [];

    for (let i = 0; i < lados; i++) {
      const a = i * TAU / lados;
      const f = 1 + (rnd(n + i * 11) - 0.5) * irregular;
      const dx = Math.sin(a) * f;
      const dz = Math.cos(a) * f;

      baixo.push([x + dx * r0, y, z + dz * r0]);
      alto.push([x + dx * r1, y + h, z + dz * r1]);
    }

    for (let i = 0; i < lados; i++) {
      const j = (i + 1) % lados;
      const a = (i + 0.5) * TAU / lados + this.giro * Math.PI / 2;
      const f = 0.76 + Math.cos(a + 0.63) * 0.22;

      if (r1 > 0) {
        this.poligono([baixo[i], baixo[j], alto[j], alto[i]],
          cor, SOLIDO, f * 0.79, f);
        this.poligono([[x, y + h, z], alto[i], alto[j]],
          topo, SOLIDO, 0.94 + rnd(n + i) * 0.06);
      } else {
        this.poligono([baixo[i], baixo[j], [x, y + h, z]],
          cor, SOLIDO, f * 0.8, f);
      }
    }
  }

  platibanda(w: number, p: number, y: number, h: number, cor: string) {
    const e = 0.14;
    const a = w / 2;
    const b = p / 2;

    this.lados(0, y, 0, w, h, p, cor);

    this.parede(0, y, b - e, w - 2 * e, h, 2, SOMBRA);
    this.parede(0, y, -b + e, w - 2 * e, h, 0, SOMBRA);
    this.parede(a - e, y, 0, p - 2 * e, h, 3, SOMBRA);
    this.parede(-a + e, y, 0, p - 2 * e, h, 1, SOMBRA);

    this.tampo(0, y + h, b - e / 2, w, e, MARFIM);
    this.tampo(0, y + h, -b + e / 2, w, e, MARFIM);
    this.tampo(a - e / 2, y + h, 0, e, p - 2 * e, MARFIM);
    this.tampo(-a + e / 2, y + h, 0, e, p - 2 * e, MARFIM);
  }
}

function arvore(
  g: Construcao,
  x: number, z: number, n: number, escala = 1
) {
  const h = (1.6 + rnd(n + 1) * 0.85) * escala;
  const r = (0.62 + rnd(n + 2) * 0.38) * escala;
  const cor = escolhe(['#24433f', '#28453f', '#243e42', '#2e4945'], n + 3);
  const claro = escolhe(['#38564c', '#365349', '#365354'], n + 4);

  g.cilindro(x, PISO, z, 0.105, 0.075, h, 5, '#423a39', '#443e3c');
  g.cilindro(x, PISO + h * 0.54, z, r * 0.38, r,
    r * 0.71, 7, '#192f34', cor, 0.35, n + 5);

  g.cilindro(x, PISO + h * 0.54 + r * 0.71, z,
    r * 1.015, r * 0.54, r * 0.82, 7, cor, claro, 0.35, n + 5);

  if (g.nivel >= 3) {
    const dx = (rnd(n + 7) - 0.5) * r;
    const dz = (rnd(n + 8) - 0.5) * r;
    g.cilindro(x + dx, PISO + h * 0.54 + r * 1.34,
      z + dz, r * 0.61, r * 0.29, r * 0.48, 6,
      claro, '#415b51', 0.38, n + 9);
  }
}

function mobiliario(g: Construcao, n: number) {
  const d = CALCADA / 2 - 0.38;

  for (const s of [-1, 1]) {
    const x = s * d;
    const z = s * d;
    const y = 1.5;
    g.lampadas.push(g.ponto(x, y, z));

    if (g.nivel >= 2) {
      g.caixa(x, PISO, z, 0.075, y - PISO, 0.075, '#465267');
      g.caixa(x, y + 0.055, z, 0.32, 0.085, 0.32, '#4a5667');
    }
  }

  if (g.nivel >= 2 && rnd(n + 381) < 0.39) {
    const s = rnd(n + 382) < 0.5 ? 1 : -1;
    const x = -s * 4.82;
    const z = s * 4.88;
    g.caixa(x, PISO, z, 1.12, 0.12, 1.12, CONCRETO, '#21383b');
    arvore(g, x, z, n + 383, 0.81);
  }
}

function praca(g: Construcao, n: number) {
  if (g.nivel === 0) return;

  const cantos = [
    [-3.28, -3.22], [3.22, -3.3],
    [-3.28, 3.2], [3.24, 3.24]
  ];

  for (let i = 0; i < cantos.length; i++) {
    const [x, z] = cantos[i];
    g.caixa(x, PISO, z, 3.25, 0.17, 3.1, PEDRA, '#253e3d');

    if (g.nivel >= 2 || i % 2 === 0) {
      arvore(g, x, z, n + 19 * i, 1.04 + rnd(n + i) * 0.33);
    }

    if (g.nivel >= 3) {
      g.cilindro(x + 0.77, PISO + 0.17, z + 0.66,
        0.59, 0.44, 0.49, 6, '#29423e', '#3c5548', 0.24, n + i);
    }
  }

  if (g.nivel >= 2) {
    g.cilindro(0, PISO, 0, 1.42, 1.42, 0.25, 12,
      '#657083', '#59687c');
    g.cilindro(0, PISO + 0.25, 0, 1.19, 1.19, 0.07, 12,
      '#314b5a', '#315d6c');
    g.cilindro(0, PISO + 0.32, 0, 0.32, 0.23, 0.46, 8,
      PEDRA, MARFIM);

    for (const s of [-1, 1]) {
      g.caixa(s * 3.38, PISO + 0.21, 0, 0.46, 0.12, 1.86,
        '#665044', '#78604d', true);
      g.caixa(s * 3.58, PISO + 0.33, 0, 0.09, 0.43, 1.86,
        '#635044');
      for (const a of [-1, 1]) {
        g.caixa(s * 3.38, PISO, a * 0.67, 0.32, 0.21, 0.12, METAL);
      }
    }
  }
}

function embasamento(
  g: Construcao, n: number, tipo: number,
  w: number, p: number, altura: number
) {
  const loja = tipo === 3 || tipo === 2 || tipo === 7;
  const garagem = tipo === 5 || tipo === 9;
  const recuo = g.nivel >= 2 ? 0.19 : 0;
  const a = w - recuo * 2;
  const b = p - recuo * 2;

  for (let d = 0; d < 4; d++) {
    const frente = d === 0;
    const largura = d % 2 === 0 ? a : b;
    const f = frente
      ? garagem ? 3 : loja ? 1 : 0
      : d === 2 ? 2 : rnd(n + 961 + d) < 0.24 ? 1 : 3;

    const x = -DZ[d] * (d % 2 === 0 ? b : a) / 2;
    const z = DX[d] * (d % 2 === 0 ? b : a) / 2;

    if (g.nivel >= 2 && largura > 5.4 && (frente || loja)) {
      for (let k = 0; k < 2; k++) {
        const desloca = (k - 0.5) * largura / 2;
        const t = k === 0 ? f : garagem ? 3 :
          loja ? (rnd(n + 465 + d) < 0.47 ? 2 : 1) : 2;
        g.parede(x + DX[d] * desloca, PISO, z + DZ[d] * desloca,
          largura / 2, altura, d, '#ffffff', detalhe(t),
          frente ? 1.05 : 0.79, 0.93);
      }
    } else {
      g.parede(x, PISO, z, largura, altura, d, '#ffffff',
        detalhe(f), frente ? 1 : 0.8, 0.9);
    }
  }

  if (g.nivel < 2) return;

  const y = PISO + altura;
  g.caixa(0, y - 0.17, 0, w + 0.14, 0.17, p + 0.14,
    CONCRETO, PEDRA, true);

  if (tipo === 3 || tipo === 2 || tipo === 7 || tipo === 0 || tipo === 6) {
    const largura = tipo === 0 ? w * 0.46 : w * 0.91;
    const x = tipo === 0 ? -w * 0.23 : 0;

    g.caixa(x, y - 0.46, p / 2 + 0.11, largura, 0.14, 0.78,
      tipo === 3 ? BRONZE : PEDRA, CONCRETO, true);
    g.parede(x, y - 0.44, p / 2 + 0.555,
      largura * 0.8, 0.065, 0, '#b89b71', SOLIDO, 0.95);
  }

  if (g.nivel >= 3 && (tipo === 6 || tipo === 0 || tipo === 2)) {
    for (const s of [-1, 1]) {
      g.caixa(s * (w / 2 - 0.25), PISO, p / 2 - 0.025,
        0.24, altura - 0.17, 0.25, PEDRA);
    }
  }
}

function corpo(
  g: Construcao, n: number, tipo: number,
  w: number, p: number, y: number, h: number, andares: number
) {
  const estilos = [0, 1, 2, 3, 4, 5, 4, 7, 0, 3];
  const estilo = estilos[tipo];

  for (let d = 0; d < 4; d++) {
    const largura = d % 2 === 0 ? w : p;
    const prof = d % 2 === 0 ? p : w;
    const x = -DZ[d] * prof / 2;
    const z = DX[d] * prof / 2;
    const lateral = d % 2 !== 0;
    const cega = lateral && (
      (tipo === 0 && d === 3) ||
      (tipo === 6 && d === 1) ||
      (tipo === 8 && d === 3)
    );

    const f = cega ? 6 : estilo;
    const cor = tipo === 2
      ? '#f0e5dc'
      : tipo === 1
        ? '#e2ecff'
        : '#edf1ff';

    const forca = 0.84 + rnd(n + d * 31.3 + 130) * 0.19;
    g.parede(x, y, z, largura, h, d, cor,
      fachada(f, largura, andares, n + d * 53.91),
      forca, h > 12 ? 0.72 : 0.83);
  }
}

function sacadas(
  g: Construcao, n: number,
  w: number, p: number, y: number,
  piso: number, andares: number, luxo: boolean
) {
  const limite = g.nivel >= 3 ? 18 : 8;
  const passo = Math.max(1, Math.ceil(andares / limite));
  const largura = w * (luxo ? 0.81 : 0.59);
  const lado = rnd(n + 67) < 0.5 ? -1 : 1;
  const x = luxo ? 0 : lado * w * 0.125;
  const profundidade = luxo ? 0.67 : 0.51;
  const z = p / 2 + profundidade / 2 - 0.055;
  const frente = p / 2 + profundidade - 0.055;

  for (let i = 0; i < andares; i += passo) {
    const v = y + i * piso + 0.065;
    const desloca = luxo && i % 4 >= 2 ? w * 0.046 : 0;

    g.caixa(x + desloca, v, z, largura, 0.125, profundidade,
      luxo ? MARFIM : PEDRA, CONCRETO, true);

    if (g.nivel >= 3 || i % 2 === 0) {
      g.parede(x + desloca, v + 0.125, frente, largura,
        Math.min(0.53, piso * 0.42), 0,
        '#dae6f6', detalhe(10), 0.9);
    }
  }

  if (g.nivel >= 3) {
    const h = andares * piso;
    const a = x - lado * (largura / 2 + 0.09);
    g.caixa(a, y, p / 2 + 0.115, 0.18, h, 0.38,
      luxo ? MARFIM : PEDRA);

    if (!luxo && w > 5) {
      const b = -lado * w * 0.365;
      const larguraPainel = w * 0.19;
      g.parede(b, y + 0.12, p / 2 + 0.075,
        larguraPainel, h - 0.24, 0,
        '#dbe4ef', fachada(6, larguraPainel, andares, n + 8));
    }
  }
}

function ornamentos(
  g: Construcao, n: number, tipo: number,
  w: number, p: number, y: number,
  h: number, andares: number
) {
  if (g.nivel < 2) return;

  const piso = h / andares;
  const topo = y + h;

  if (tipo === 0 || tipo === 8) {
    sacadas(g, n, w, p, y, piso, andares, tipo === 8);
  } else if (tipo === 1) {
    const qtd = g.nivel >= 3 ? 5 : 3;

    for (let i = 0; i < qtd; i++) {
      const x = (i / (qtd - 1) - 0.5) * (w - 0.25);
      g.caixa(x, y, p / 2 + 0.045, 0.095, h + 0.34, 0.2,
        '#4a607b', '#667b93');
    }

    g.caixa(0, topo - 0.26, 0, w + 0.26, 0.26, p + 0.26,
      '#415770', '#5b7088', true);

    if (g.nivel >= 3) {
      for (const s of [-1, 1]) {
        g.caixa(s * (w / 2 + 0.035), y, -p * 0.13,
          0.18, h, p * 0.15, '#32455f');
      }
    }
  } else if (tipo === 2) {
    g.caixa(0, topo - 0.39, 0, w + 0.24, 0.17, p + 0.24,
      PEDRA, MARFIM, true);
    g.caixa(0, topo - 0.22, 0, w + 0.48, 0.22, p + 0.48,
      '#60697e', '#788094', true);

    for (const s of [-1, 1]) {
      g.caixa(s * (w / 2 - 0.17), y, p / 2 + 0.055,
        0.29, h - 0.23, 0.23, '#626b7e');
    }

    if (g.nivel >= 3) {
      for (let i = 2; i < andares; i += 3) {
        g.caixa(0, y + i * piso - 0.11, 0,
          w + 0.16, 0.11, p + 0.16, PEDRA, MARFIM, true);
      }

      g.caixa(0, topo, p / 2 - 0.16, w * 0.42, 0.4, 0.33,
        PEDRA, MARFIM);
      g.caixa(0, topo + 0.4, p / 2 - 0.16,
        w * 0.47, 0.13, 0.43, MARFIM);
    }
  } else if (tipo === 3) {
    const largura = w * 0.76;
    const altura = Math.min(0.91, h * 0.52);
    g.caixa(0, topo - altura - 0.24, p / 2 + 0.07,
      largura, altura, 0.21, '#313d52', '#536176', true);
    g.parede(0, topo - altura - 0.24, p / 2 + 0.23,
      largura - 0.1, altura, 0, '#ffffff',
      detalhe(rnd(n + 60) < 0.5 ? 12 : 14));
    g.caixa(0, topo - 0.12, 0, w + 0.27, 0.12, p + 0.27,
      PEDRA, CONCRETO, true);
  } else if (tipo === 5) {
    const passo = g.nivel >= 3 ? 1 : 2;
    for (let i = 1; i <= andares; i += passo) {
      g.caixa(0, y + i * piso - 0.14, 0,
        w + 0.29, 0.14, p + 0.29, PEDRA, CONCRETO, true);
    }

    const largura = w * 0.18;
    g.caixa(-w * 0.31, y, p / 2 + 0.095,
      largura, h + 0.48, 0.42, '#45536a');
    g.parede(-w * 0.31, y + 0.12, p / 2 + 0.37,
      largura * 0.71, h - 0.2, 0, '#c6d6e6',
      fachada(6, largura, andares, n + 64));
  } else if (tipo === 6) {
    const x = w * 0.32;
    const largura = w * 0.24;
    g.caixa(x, y, p / 2 + 0.08, largura, h + 0.35, 0.39,
      PEDRA, MARFIM);
    g.parede(x, y + 0.13, p / 2 + 0.34,
      largura * 0.76, h - 0.2, 0,
      '#f1eee3', fachada(6, largura, andares, n + 33));

    for (let k = 1; k < andares; k += g.nivel >= 3 ? 1 : 2) {
      g.caixa(-w * 0.14, y + k * piso - 0.09,
        p / 2 + 0.105, w * 0.64, 0.09, 0.32,
        '#526078', '#6b7589', true);
    }
  } else if (tipo === 7) {
    for (const s of [-1, 1]) {
      g.caixa(s * w * 0.26, y, p / 2 + 0.07,
        0.21, h + 0.31, 0.28, '#655d66', '#80757a');
    }
    g.caixa(0, topo - 0.21, 0, w + 0.21, 0.21, p + 0.21,
      '#625a63', '#756c75', true);

    if (g.nivel >= 3) {
      const altura = Math.min(h * 0.68, 7.3);
      g.caixa(-w / 2 + 0.31, y + h - altura - 0.5,
        p / 2 + 0.17, 0.37, altura, 0.47, '#38455d', METAL, true);
      for (let i = 0; i < 3; i++) {
        g.parede(-w / 2 + 0.31, y + h - altura + i * 0.31,
          p / 2 + 0.47, 0.19, 0.085, 0, '#82745f');
      }
    }
  } else if (tipo === 9) {
    const a = w / 2;
    const b = p / 2;
    const cumeeira = topo + 0.76;

    g.poligono([
      [-a, topo, b], [0, cumeeira, b],
      [0, cumeeira, -b], [-a, topo, -b]
    ], '#c6d4e8', detalhe(13), 0.74);

    g.poligono([
      [0, cumeeira, b], [a, topo, b],
      [a, topo, -b], [0, cumeeira, -b]
    ], '#d7dfeb', detalhe(13), 0.94);

    g.poligono([[-a, topo, b], [a, topo, b], [0, cumeeira, b]],
      CONCRETO, SOLIDO, 0.84);
    g.poligono([[a, topo, -b], [-a, topo, -b], [0, cumeeira, -b]],
      CONCRETO, SOLIDO, 0.62);

    g.caixa(0, cumeeira - 0.04, 0, 0.19, 0.13, p + 0.12,
      '#526079');
  }
}

function cobertura(
  g: Construcao, n: number, tipo: number,
  w: number, p: number, y: number
) {
  if (tipo === 9 && g.nivel >= 2) return;

  g.tampo(0, y + 0.06, 0, w, p, '#e9efff', detalhe(6), 0.91);
  if (g.nivel < 1) return;

  if (g.nivel >= 2) {
    g.platibanda(w, p, y, tipo === 2 ? 0.27 : 0.21, CONCRETO);
  }

  const heliponto = tipo === 1 && y > 27 && w > 5.7 && p > 5.7
    && rnd(n + 700) < 0.2;
  const piscina = (tipo === 8 || tipo === 0) && w > 5.1 && p > 5
    && rnd(n + 701) < (tipo === 8 ? 0.67 : 0.11);

  if (heliponto && g.nivel >= 2) {
    const a = Math.min(w, p) * 0.8;
    g.lados(0, y, 0, a, 0.31, a, METAL);
    g.tampo(0, y + 0.31, 0, a, a, '#ffffff', detalhe(9));

    if (g.nivel >= 3) {
      for (const s of [-1, 1]) {
        for (const t of [-1, 1]) {
          g.caixa(s * a * 0.45, y + 0.31, t * a * 0.45,
            0.12, 0.1, 0.12, '#9e805d');
        }
      }
    }

    if (y > 21) {
      g.balizas.push(g.ponto(w * 0.4, y + 0.55, -p * 0.4));
    }
    return;
  }

  const mx = -w * 0.17;
  const mz = -p * 0.18;
  const mw = Math.min(w * 0.39, 2.9);
  const mp = Math.min(p * 0.37, 2.3);
  const mh = 0.63 + rnd(n + 703) * 0.58;
  const maquina = tipo !== 3 && (y > 8 || rnd(n + 704) < 0.57);

  if (maquina) {
    g.caixa(mx, y, mz, mw, mh, mp, '#46536a', '#526178');

    if (g.nivel >= 2) {
      g.caixa(mx, y + mh, mz, mw + 0.18, 0.12, mp + 0.18,
        PEDRA, '#647086');
      g.parede(mx, y + 0.15, mz + mp / 2 + 0.065,
        mw * 0.68, mh * 0.6, 0, '#dce4ee', detalhe(15));
    }
  }

  if (g.nivel >= 2 && piscina) {
    const pw = w * 0.59;
    const pp = p * 0.29;
    const z = p * 0.234;
    g.lados(0, y, z, pw + 0.19, 0.22, pp + 0.19, PEDRA);
    g.tampo(0, y + 0.22, z, pw + 0.19, pp + 0.19,
      '#e6f3fc', detalhe(8));

    if (g.nivel >= 3) {
      for (const s of [-1, 1]) {
        g.caixa(pw * 0.57, y + 0.06, z + s * pp * 0.25,
          0.33, 0.11, pp * 0.34, '#686e78', '#7d8187', true);
      }
    }
  }

  const tanque = tipo === 0 || tipo === 6 || tipo === 8 ||
    (tipo !== 1 && rnd(n + 705) < 0.32);

  if (g.nivel >= 2 && tanque) {
    const r = Math.min(w * 0.119, p * 0.13, 0.85);
    const x = w * 0.22;
    const z = -p * 0.18;
    const h = r * 1.28;
    const lados = g.nivel >= 3 ? 10 : 7;
    g.caixa(x, y, z, r * 1.83, 0.29, r * 1.83,
      '#38455a', '#526078');
    g.cilindro(x, y + 0.29, z, r * 0.8, r, h, lados,
      '#324d66', '#46637c');
    g.cilindro(x, y + 0.29 + h, z, r * 1.06, r * 0.95,
      0.13, lados, '#486780', '#54738a');

    if (g.nivel >= 3) {
      g.cilindro(x, y + 0.29 + h * 0.39, z,
        r * 0.93, r * 0.94, 0.08, lados,
        '#4b6880', '#526d85');
    }
  }

  if (g.nivel >= 2 && !piscina && (tipo === 1 || rnd(n + 706) < 0.61)) {
    const quantos = g.nivel >= 3 && w > 4.7 ? 2 : 1;
    const a = Math.min(0.91, w * 0.19, p * 0.2);

    for (let i = 0; i < quantos; i++) {
      const x = (i - (quantos - 1) / 2) * a * 1.34;
      const z = p * 0.23;
      g.lados(x, y, z, a, 0.38, a, '#56647a', detalhe(15));
      g.tampo(x, y + 0.38, z, a, a, '#e0e7f0', detalhe(7));
    }

    if (g.nivel >= 3 && w > 5.6) {
      g.caixa(-w * 0.3, y, p * 0.15,
        0.17, 0.13, p * 0.27, METAL, PEDRA);
      g.caixa(-w * 0.19, y, p * 0.285,
        w * 0.22, 0.13, 0.17, METAL, PEDRA);
    }
  }

  const antena = y > 15 && rnd(n + 707) < 0.37;
  const base = maquina ? y + mh + (g.nivel >= 2 ? 0.12 : 0) : y;
  const x = maquina ? mx : 0;
  const z = maquina ? mz : 0;

  if (antena && g.nivel >= 2) {
    const h = 1.3 + rnd(n + 708) * 2.1;
    g.caixa(x, base, z, 0.085, h, 0.085, '#69778c');
    if (g.nivel >= 3) {
      g.caixa(x, base + h * 0.62, z, 0.86, 0.07, 0.08, '#738095');
      g.caixa(x, base + h * 0.81, z, 0.53, 0.065, 0.08, '#738095');
    }
    if (y > 21) g.balizas.push(g.ponto(x, base + h + 0.09, z));
  } else if (y > 21) {
    g.balizas.push(g.ponto(x, base + 0.26, z));
  }
}

function predio(
  g: Construcao, n: number,
  x: number, z: number,
  largura: number, profundidade: number,
  giro: number, estreito: boolean
) {
  g.origem(x, z, giro);

  const dist = g.terreno.dist;
  const zona = Math.sin(g.terreno.x * 0.044 + 0.71)
    * Math.cos(g.terreno.z * 0.039 - 0.37);

  const residenciais = [0, 0, 0, 1, 2, 3, 4, 5, 6, 6, 7, 8, 9];
  const centrais = [0, 0, 1, 1, 1, 2, 4, 4, 5, 6, 7, 8];
  const baixos = [0, 2, 2, 3, 3, 5, 6, 7, 9, 9];

  let tipo = escolhe(estreito ? baixos :
    zona > 0.24 ? centrais : residenciais, n + 47);

  const horizonte = !estreito && dist > 0.65 && rnd(n + 501) < 0.135;
  const marco = horizonte && rnd(n + 502) < 0.22;

  if (horizonte) {
    tipo = escolhe([0, 1, 1, 4, 4, 6, 8], n + 503);
  }

  const w = largura;
  const p = profundidade;

  const piso = tipo === 1 ? 1.71 : tipo === 5 ? 1.27 :
    tipo === 2 ? 1.74 : tipo === 9 ? 1.93 : 1.53;
  const terreo = tipo === 3 || tipo === 9 ? 2.06 : 1.86;

  const fator = 0.87 + 0.29 * (1 - clamp(dist)) + zona * 0.13;
  const sorte = rnd(n + 3);
  const maximos = [22, 27, 8, 3, 27, 9, 15, 13, 25, 2];
  const minimos = [4, 5, 3, 1, 7, 3, 4, 3, 6, 1];

  let andares = Math.max(1, Math.round(
    (minimos[tipo] + (maximos[tipo] - minimos[tipo]) * sorte ** 1.68)
    * fator * (estreito ? 0.74 : 1)
  ));

  if (horizonte) {
    andares = marco
      ? inteiro(n + 504, 61, 84)
      : inteiro(n + 505, 25, 44);
  }

  const y = PISO + terreo;
  const h = piso * andares;
  const topo = y + h;

  if (g.nivel === 0) {
    corpo(g, n, tipo, w, p, PISO, h + terreo, andares + 1);
    g.tampo(0, topo, 0, w, p, '#e0e7f5', detalhe(6));
    return;
  }

  embasamento(g, n, tipo, w, p, terreo);

  if (tipo === 4 && andares >= 6 && g.nivel >= 2) {
    const a = Math.max(2, Math.floor(andares * 0.55));
    const b = Math.max(2, Math.floor(andares * 0.28));
    const c = andares - a - b;

    const niveis = [
      {andares: a, w, p},
      {andares: b, w: w * 0.81, p: p * 0.85},
      {andares: c, w: w * 0.63, p: p * 0.69}
    ];

    let base = y;

    for (let i = 0; i < niveis.length; i++) {
      const nivel = niveis[i];
      const altura = piso * nivel.andares;
      corpo(g, n + i * 243, tipo, nivel.w, nivel.p,
        base, altura, nivel.andares);
      base += altura;

      if (i < 2) {
        g.tampo(0, base + 0.06, 0, nivel.w, nivel.p,
          '#dbe4f4', detalhe(6));
        g.caixa(0, base - 0.14, 0, nivel.w + 0.19,
          0.14, nivel.p + 0.19, PEDRA, MARFIM, true);

        if (g.nivel >= 3) {
          g.platibanda(nivel.w, nivel.p, base, 0.19, PEDRA);
        }
      }
    }

    cobertura(g, n, tipo, w * 0.63, p * 0.69, topo);
  } else {
    corpo(g, n, tipo, w, p, y, h, andares);
    ornamentos(g, n, tipo, w, p, y, h, andares);
    cobertura(g, n, tipo, w, p, topo);
  }
}

function construir(t: Terreno, nivel: number): Construcao {
  const g = new Construcao(t, nivel);
  const n = t.n;

  if (nivel >= 1) {
    g.lados(0, 0, 0, CALCADA, PISO, CALCADA, '#455166');
  }

  g.tampo(0, PISO, 0, CALCADA, CALCADA,
    '#e4eaf6', detalhe(t.praca ? 5 : 4));

  if (t.praca) {
    praca(g, n);
  } else {
    const duplo = nivel >= 1 && rnd(n + 330) < 0.27;
    const giro = inteiro(n + 331, 0, 3);

    if (duplo) {
      for (let i = 0; i < 2; i++) {
        const a = n + i * 433.73;
        const s = i === 0 ? -1 : 1;
        const horizontal = giro % 2 === 0;
        const x = horizontal ? s * 2.47 : 0;
        const z = horizontal ? 0 : s * 2.47;
        const w = 3.55 + rnd(a + 1) * 0.55;
        const p = 6.2 + rnd(a + 2) * 2.3;
        predio(g, a, x, z, w, p, giro, true);
      }
    } else {
      const w = 6.25 + rnd(n + 1) * 2.45;
      const p = 6.38 + rnd(n + 2) * 2.34;
      const x = (rnd(n + 11) - 0.5) * 0.52;
      const z = (rnd(n + 12) - 0.5) * 0.52;
      predio(g, n, x, z, w, p, giro, false);
    }
  }

  g.origem();
  mobiliario(g, n);
  return g;
}

// O tamanho no plano da câmera segue a escala de cada instância.
function materialFrontal(
  mapa: THREE.Texture,
  cor: THREE.Color,
  nevoa: boolean,
  aditivo = false
): THREE.MeshBasicMaterial {
  const m = new THREE.MeshBasicMaterial({
    map: mapa,
    color: cor,
    transparent: true,
    depthWrite: false,
    fog: nevoa,
    blending: aditivo ? THREE.AdditiveBlending : THREE.NormalBlending
  });

  m.onBeforeCompile = shader => {
    shader.vertexShader = shader.vertexShader.replace(
      '#include <project_vertex>',
      `
      mat4 vistaInstancia = modelViewMatrix * instanceMatrix;
      vec4 mvPosition = vistaInstancia[3];
      vec2 tamanhoInstancia = vec2(
        length(vistaInstancia[0].xyz),
        length(vistaInstancia[1].xyz)
      );
      mvPosition.xy += position.xy * tamanhoInstancia;
      gl_Position = projectionMatrix * mvPosition;
      `
    );
  };

  m.customProgramCacheKey = () => 'cidade-plano-instanciado-v1';
  return m;
}

function texturaLampada(): THREE.CanvasTexture {
  return acabamento(pinta(64, 64, c => {
    c.clearRect(0, 0, 64, 64);

    const g = c.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.29, 'rgba(255,255,255,.98)');
    g.addColorStop(0.49, 'rgba(255,255,255,.75)');
    g.addColorStop(0.57, 'rgba(255,255,255,.26)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g;
    c.fillRect(0, 0, 64, 64);
  }));
}

function luzesInstanciadas(
  pontos: Luz[],
  mapa: THREE.Texture,
  cor: THREE.Color,
  tamanho: number
): THREE.InstancedMesh {
  const m = new THREE.InstancedMesh(
    new THREE.PlaneGeometry(1, 1),
    materialFrontal(mapa, cor, true, true),
    Math.max(1, pontos.length)
  );

  m.count = pontos.length;
  const o = new THREE.Object3D();
  o.scale.setScalar(tamanho);

  for (let i = 0; i < pontos.length; i++) {
    const p = pontos[i];
    o.position.set(p[0], p[1], p[2]);
    o.updateMatrix();
    m.setMatrixAt(i, o.matrix);
  }

  m.instanceMatrix.needsUpdate = true;
  m.frustumCulled = false;
  return m;
}

function farol(q: Marca): Sinal {
  const cor = COR[q];

  const grad = pinta(8, 128, c => {
    const d = c.createLinearGradient(0, 0, 0, 128);
    d.addColorStop(0, 'rgba(255,255,255,.12)');
    d.addColorStop(0.75, 'rgba(255,255,255,.5)');
    d.addColorStop(1, 'rgba(255,255,255,.95)');
    c.fillStyle = d;
    c.fillRect(0, 0, 8, 128);
  });

  const feixes = new THREE.InstancedMesh(
    new THREE.CylinderGeometry(0.2, 0.62, 25, 16, 1, true)
      .translate(0, 12.5, 0),
    new THREE.MeshBasicMaterial({
      color: new THREE.Color(cor).multiplyScalar(1.15),
      map: grad,
      transparent: true,
      opacity: 0.6,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      fog: false
    }),
    16
  );

  const tx = pinta(256, 256, c => {
    c.translate(128, 128);
    c.lineJoin = 'round';

    const forma = (r: number) => {
      c.beginPath();

      if (q === 'astra') {
        c.arc(0, 0, r * 0.88, 0, TAU);
      } else {
        const n = q === 'opus' ? 6 : 4;
        const a0 = q === 'opus' ? Math.PI / 6 : 0;

        for (let i = 0; i < n; i++) {
          const a = a0 + (i / n) * TAU;
          c.lineTo(Math.sin(a) * r, Math.cos(a) * r);
        }
        c.closePath();
      }

      if (q === 'astra') {
        c.moveTo(r * 1.28 * Math.cos(-0.3), r * 1.28 * Math.sin(-0.3));
        c.ellipse(0, 0, r * 1.28, r * 0.34, -0.3, 0, TAU);
      }
    };

    for (const [w, a] of [[52, 0.05], [38, 0.08], [26, 0.13], [18, 0.2]]) {
      c.strokeStyle = cor;
      c.globalAlpha = a;
      c.lineWidth = w;
      forma(74);
      c.stroke();
    }

    c.globalAlpha = 1;
    c.fillStyle = 'rgba(8,9,18,.9)';

    if (q !== 'astra') {
      forma(74);
      c.fill();
    } else {
      c.beginPath();
      c.arc(0, 0, 65, 0, 7);
      c.fill();
    }

    c.strokeStyle = cor;
    c.lineWidth = 13;
    forma(74);
    c.stroke();

    c.fillStyle = '#ffffff';
    for (const l of [-1, 1]) c.fillRect(l * 21 - 6, -24, 12, 32);
  });

  const simbolos = new THREE.InstancedMesh(
    new THREE.PlaneGeometry(1, 1),
    materialFrontal(tx, new THREE.Color(1.25, 1.25, 1.25), false),
    16
  );

  feixes.count = 0;
  simbolos.count = 0;
  feixes.frustumCulled = false;
  simbolos.frustumCulled = false;
  feixes.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  simbolos.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  feixes.renderOrder = 1;
  simbolos.renderOrder = 2;

  return {feixes, simbolos};
}

function pisoCidade(
  lado: number,
  semente: number
): [THREE.Mesh, THREE.Mesh] {
  const tamanho = lado * PASSO * 2.4;
  const fundo = new THREE.Mesh(
    new THREE.PlaneGeometry(tamanho, tamanho),
    new THREE.MeshBasicMaterial({color: '#10192a'})
  );

  fundo.rotation.x = -Math.PI / 2;
  fundo.position.y = -0.08;

  const extensao = (lado + 1) * PASSO;
  const geometria = new THREE.PlaneGeometry(extensao, extensao);
  const uv = geometria.getAttribute('uv');

  for (let i = 0; i < uv.count; i++) {
    uv.setXY(i,
      uv.getX(i) * (lado + 1) - 0.5,
      uv.getY(i) * (lado + 1) - 0.5
    );
  }

  const ruas = new THREE.Mesh(
    geometria,
    new THREE.MeshBasicMaterial({map: asfalto(semente)})
  );

  ruas.rotation.x = -Math.PI / 2;
  return [fundo, ruas];
}

export class Cidade {
  g = new THREE.Group();
  balizas: THREE.InstancedMesh;

  private carros: THREE.InstancedMesh;
  private farois: Record<Marca, Sinal>;
  private rotas: Rota[] = [];
  private alcance: number;

  constructor(
    lado = 15,
    semente = 3,
    limpa?: (x: number, z: number) => boolean
  ) {
    if (!Number.isInteger(lado) || lado < 1) {
      throw new RangeError('O lado da cidade deve ser um inteiro positivo.');
    }

    const N = lado * 26;
    const meio = (lado - 1) / 2;

    // Reserva os carros, o piso e todos os faróis simultaneamente.
    const fixos = N * 12 + 4 + 48 * (32 + 2);
    const disponivel = LIMITE - fixos;

    if (disponivel < 16) {
      throw new RangeError('Os carros e faróis excedem o orçamento da cidade.');
    }

    const terrenos: Terreno[] = [];

    for (let i = 0; i < lado; i++) {
      for (let j = 0; j < lado; j++) {
        const x = (i - meio) * PASSO;
        const z = (j - meio) * PASSO;
        const n = semente * 1000 + i * 71 + j * 13;

        if (limpa?.(x, z)) continue;

        const dist = Math.hypot(x, z) / (Math.max(1, meio) * PASSO);

        terrenos.push({
          x, z, n, dist,
          praca: rnd(n + 887.51) < 0.035
        });
      }
    }

    terrenos.sort((a, b) =>
      a.dist - b.dist || a.x - b.x || a.z - b.z
    );

    const maximo = Math.floor(disponivel / 16);
    if (terrenos.length > maximo) terrenos.length = maximo;

    if (terrenos.length >= 40 && !terrenos.some(t => t.praca)) {
      const i = Math.floor(terrenos.length * 0.31);
      terrenos[i].praca = true;
    }

    const lotes: THREE.BufferGeometry[][] = [[], [], []];
    const vermelhas: Luz[] = [];
    const amarelas: Luz[] = [];

    let saldo = disponivel;

    for (let i = 0; i < terrenos.length; i++) {
      const terreno = terrenos[i];
      const restantes = terrenos.length - i;
      const media = saldo / restantes;

      // Cada lote distante mantém pelo menos a silhueta e as fachadas.
      const maxLote = saldo - (restantes - 1) * 16;
      const fator = 1.13 + (1 - clamp(terreno.dist)) * 0.48;
      const cota = Math.min(maxLote, Math.max(16, Math.floor(media * fator)));

      let nivel = cota >= 290 ? 3 : cota >= 115 ? 2 : cota >= 38 ? 1 : 0;
      let lote = construir(terreno, nivel);

      while (nivel > 0 && lote.custo > cota) {
        nivel--;
        lote = construir(terreno, nivel);
      }

      if (lote.custo > maxLote) continue;

      saldo -= lote.custo;
      vermelhas.push(...lote.balizas);
      amarelas.push(...lote.lampadas);

      for (let k = 0; k < 3; k++) {
        if (lote.buffers[k].triangulos > 0) {
          lotes[k].push(lote.buffers[k].geometria());
        }
      }
    }

    // Luz e oclusão pintadas mantêm o fundo estável entre as cenas.
    const materiais = [
      new THREE.MeshBasicMaterial({vertexColors: true}),
      new THREE.MeshBasicMaterial({
        map: atlasFachadas(semente),
        vertexColors: true
      }),
      new THREE.MeshBasicMaterial({
        map: atlasDetalhes(semente),
        vertexColors: true
      })
    ];

    const nomes = ['Cidade · volumes', 'Cidade · fachadas', 'Cidade · detalhes'];

    for (let i = 0; i < lotes.length; i++) {
      const lista = lotes[i];
      if (lista.length === 0) continue;

      const geometria = mergeGeometries(lista, false);
      if (!geometria) {
        throw new Error('Falha ao reunir as geometrias da cidade.');
      }

      geometria.computeBoundingSphere();
      const m = new THREE.Mesh(geometria, materiais[i]);
      m.name = nomes[i];
      this.g.add(m);

      for (const parte of lista) parte.dispose();
    }

    const [fundo, ruas] = pisoCidade(lado, semente);
    fundo.name = 'Cidade · horizonte';
    ruas.name = 'Cidade · asfalto';
    this.g.add(fundo, ruas);

    const lampada = texturaLampada();

    this.balizas = luzesInstanciadas(
      vermelhas,
      lampada,
      new THREE.Color('#ff3030').multiplyScalar(2.2),
      0.55
    );

    const postes = luzesInstanciadas(
      amarelas,
      lampada,
      new THREE.Color('#ffb45e').multiplyScalar(2.4),
      0.46
    );

    this.balizas.name = 'Cidade · balizas';
    postes.name = 'Cidade · iluminação pública';
    this.g.add(this.balizas, postes);

    for (let i = 0; i < N; i++) {
      this.rotas.push({
        x: (Math.floor(rnd(i * 3.1) * (lado + 1)) - meio - 0.5) * PASSO,
        z: rnd(i * 5.7),
        dir: rnd(i * 7.3) < 0.5 ? 0 : 1,
        s: rnd(i * 9.1) < 0.5 ? 1 : -1,
        v: 5 + rnd(i * 2.2) * 5
      });
    }

    this.carros = new THREE.InstancedMesh(
      new THREE.BoxGeometry(0.5, 0.3, 1.5),
      new THREE.MeshBasicMaterial({color: '#ffffff'}),
      N
    );

    this.carros.name = 'Cidade · carros';
    this.carros.frustumCulled = false;
    this.carros.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.g.add(this.carros);
    this.alcance = lado * PASSO;

    this.rotas.forEach((r, i) => this.carros.setColorAt(
      i,
      r.s > 0
        ? new THREE.Color('#fff0cf').multiplyScalar(1.5)
        : new THREE.Color('#ff2a22').multiplyScalar(1.4)
    ));

    this.farois = {
      opus: farol('opus'),
      astra: farol('astra'),
      neon: farol('neon')
    };

    for (const q of MARCAS) {
      const f = this.farois[q];
      f.feixes.name = `Cidade · fachos ${q}`;
      f.simbolos.name = `Cidade · símbolos ${q}`;
      this.g.add(f.feixes, f.simbolos);
    }

    this.g.traverse(o => {
      o.castShadow = false;
    });

    this.aplica(0);
  }

  /** A parte fracionária de pontos controla a subida do último farol. */
  aplica(
    t: number,
    pontos: Record<Marca, number> = {opus: 0, astra: 0, neon: 0}
  ) {
    this.balizas.visible = true;

    const O = new THREE.Object3D();
    const A = this.alcance;

    this.rotas.forEach((r, i) => {
      const u = ((((r.z * A + t * r.v * r.s) % A) + A) % A) - A / 2;
      const f = r.x + r.s * 0.95;

      O.position.set(r.dir ? u : f, 0.35, r.dir ? f : u);
      O.rotation.set(0, r.dir ? Math.PI / 2 : 0, 0);
      O.updateMatrix();
      this.carros.setMatrixAt(i, O.matrix);
    });

    this.carros.instanceMatrix.needsUpdate = true;
    O.rotation.set(0, 0, 0);

    MARCAS.forEach((q, k) => {
      const f = this.farois[q];
      let quantidade = 0;

      for (let i = 0; i < 16; i++) {
        const e = clamp(pontos[q] - i);
        if (e <= 0.01) continue;

        const n = i * 3 + k;
        const an = n * 2.39996 + 0.7;
        const d = 7 + 9.2 * Math.sqrt(n);
        const x = (Math.round((Math.cos(an) * d) / PASSO - 0.5) + 0.5)
          * PASSO + (rnd(n * 5) - 0.5) * 2;
        const z = Math.sin(an) * d;
        const s = suave(e);

        O.position.set(x, 0, z);
        O.scale.set(1, s, 1);
        O.updateMatrix();
        f.feixes.setMatrixAt(quantidade, O.matrix);

        O.position.set(x, 25.5 * s + 1.5, z);
        O.scale.setScalar(
          6.4 * (0.4 + 0.6 * s)
          * (1 + 0.5 * Math.sin(Math.min(1, e) * Math.PI))
        );
        O.updateMatrix();
        f.simbolos.setMatrixAt(quantidade, O.matrix);
        quantidade++;
      }

      f.feixes.count = quantidade;
      f.simbolos.count = quantidade;
      f.feixes.instanceMatrix.needsUpdate = true;
      f.simbolos.instanceMatrix.needsUpdate = true;
    });
  }
}
