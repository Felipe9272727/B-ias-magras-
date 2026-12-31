// terracoPecas.ts
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {foto, malha, pinta, rnd, type Vec} from './base';

const PI = Math.PI;
const TAU = PI * 2;
const H = PI / 2;

type Lote = {
  material: THREE.MeshStandardMaterial;
  geometrias: THREE.BufferGeometry[];
  sombra: boolean;
  recebe: boolean;
};

type Triangulo = (a: Vec, b: Vec, c: Vec, cor: string) => void;

function madeiraVelha(): THREE.CanvasTexture {
  return pinta(1536, 768, c => {
    c.fillStyle = '#b39478';
    c.fillRect(0, 0, 1536, 768);

    for (let j = 0; j < 8; j++) {
      const y = j * 96;
      const s = 2100 + j * 101;
      const tom = 128 + Math.floor(rnd(s) * 32);

      c.save();
      c.beginPath();
      c.rect(0, y, 1536, 96);
      c.clip();

      c.fillStyle = `rgb(${tom + 32},${tom + 5},${tom - 17})`;
      c.fillRect(0, y, 1536, 96);

      const nos: [number, number, number][] = [];

      for (let n = 0; n < 3; n++) {
        nos.push([
          120 + rnd(s + 1 + n) * 1296,
          y + 18 + rnd(s + 9 + n) * 60,
          6 + rnd(s + 19 + n) * 11
        ]);
      }

      for (let i = 0; i < 112; i++) {
        const k = s * 100 + i * 7;
        const yy = y + rnd(k) * 100 - 2;
        const x0 = rnd(k + 1) * 1900 - 390;
        const comprimento = 80 + rnd(k + 2) * 1250;
        const fase = rnd(k + 3) * TAU;

        c.beginPath();

        for (let p = 0; p <= 48; p++) {
          const x = x0 + comprimento * p / 48;
          let v = yy + Math.sin(x * 0.008 + fase) * 1.6
            + Math.sin(x * 0.024 + fase * 2) * 0.55;

          for (const [nx, ny, raio] of nos) {
            const dx = (x - nx) / (raio * 3.5);
            const dy = (yy - ny) / (raio * 1.1);
            v += Math.exp(-dx * dx - dy * dy) * raio
              * (yy < ny ? -0.68 : 0.68);
          }

          if (p === 0) c.moveTo(x, v);
          else c.lineTo(x, v);
        }

        c.lineWidth = 0.35 + rnd(k + 4) * 1.55;
        c.strokeStyle = rnd(k + 5) < 0.67
          ? `rgba(48,31,25,${0.035 + rnd(k + 6) * 0.17})`
          : `rgba(233,206,162,${0.04 + rnd(k + 6) * 0.13})`;
        c.stroke();
      }

      for (const [nx, ny, raio] of nos) {
        for (let p = 5; p > 0; p--) {
          c.beginPath();
          c.ellipse(
            nx, ny, raio * p * 0.53, raio * p * 0.17,
            -0.035, 0, TAU
          );
          c.strokeStyle = `rgba(64,39,27,${0.09 + (5 - p) * 0.045})`;
          c.lineWidth = 1.3;
          c.stroke();
        }

        c.fillStyle = 'rgba(56,37,28,0.34)';
        c.beginPath();
        c.ellipse(nx, ny, raio * 0.74, raio * 0.28, 0, 0, TAU);
        c.fill();
      }

      for (let i = 0; i < 290; i++) {
        const k = 50000 + j * 1000 + i * 3;
        c.fillStyle = i % 3 === 0
          ? 'rgba(236,217,185,0.12)'
          : 'rgba(54,34,26,0.095)';
        c.fillRect(
          rnd(k) * 1536, y + rnd(k + 1) * 96,
          1 + rnd(k + 2) * 26, 0.65
        );
      }

      c.fillStyle = 'rgba(38,26,24,0.2)';
      c.fillRect(0, y, 1536, 2);
      c.fillRect(0, y + 94, 1536, 2);
      c.restore();
    }
  });
}

function tapeteAntigo(): THREE.CanvasTexture {
  return pinta(1216, 960, c => {
    const w = 1216;
    const h = 960;

    function losango(
      x: number, y: number, a: number, b: number,
      fundo: string, borda: string, esp: number
    ): void {
      c.beginPath();
      c.moveTo(x, y - b);
      c.lineTo(x + a, y);
      c.lineTo(x, y + b);
      c.lineTo(x - a, y);
      c.closePath();
      c.fillStyle = fundo;
      c.fill();
      c.lineWidth = esp;
      c.strokeStyle = borda;
      c.stroke();
    }

    function estrela(
      x: number, y: number, raio: number, cor: string
    ): void {
      c.beginPath();
      for (let i = 0; i < 16; i++) {
        const a = i * PI / 8;
        const r = raio * (i % 2 === 0 ? 1 : 0.48);
        const px = x + Math.cos(a) * r;
        const py = y + Math.sin(a) * r;
        if (i === 0) c.moveTo(px, py);
        else c.lineTo(px, py);
      }
      c.closePath();
      c.fillStyle = cor;
      c.fill();
    }

    c.clearRect(0, 0, w, h);

    // Franjas curtas, com algumas falhas.
    for (let i = 0; i < 228; i++) {
      const y = 14 + i * 4.08;
      for (const lado of [-1, 1]) {
        const s = 61000 + i * 5 + lado;
        if (rnd(s) < 0.085) continue;
        const x = lado < 0 ? 33 : w - 33;
        c.strokeStyle = rnd(s + 1) > 0.5 ? '#9d896c' : '#786853';
        c.lineWidth = 1.5 + rnd(s + 2) * 1.8;
        c.beginPath();
        c.moveTo(x, y);
        c.lineTo(
          x + lado * (12 + rnd(s + 3) * 19),
          y + (rnd(s + 4) - 0.5) * 7
        );
        c.stroke();
      }
    }

    c.save();
    c.beginPath();
    c.moveTo(29, 12);
    for (let i = 0; i <= 48; i++) {
      c.lineTo(29 + i * 24.1, 12 + rnd(62000 + i) * 4);
    }
    c.lineTo(1187, 945);
    for (let i = 48; i >= 0; i--) {
      c.lineTo(29 + i * 24.1, 944 + rnd(62100 + i) * 5);
    }
    c.closePath();
    c.clip();

    c.fillStyle = '#463a3d';
    c.fillRect(0, 0, w, h);

    const bordas: [number, string][] = [
      [5, '#9f7957'], [12, '#513d38'], [22, '#a4845f'],
      [28, '#293c43'], [76, '#9a7656'], [83, '#6a3933'],
      [96, '#b0936d'], [103, '#333f45'], [111, '#743f37']
    ];

    for (const [d, cor] of bordas) {
      c.fillStyle = cor;
      c.fillRect(29 + d, 12 + d, 1158 - d * 2, 936 - d * 2);
    }

    for (let i = 0; i < 20; i++) {
      const x = 83 + i * 55.25;
      for (const y of [64, 896]) {
        losango(x, y, 22, 17, '#8b5141', '#aa8960', 3);
        estrela(x, y, 10, '#c0a376');
      }
    }

    for (let i = 0; i < 14; i++) {
      const y = 122 + i * 55;
      for (const x of [81, 1135]) {
        losango(x, y, 17, 22, '#75453d', '#ad8a64', 3);
        estrela(x, y, 9, '#b79b72');
      }
    }

    c.save();
    c.beginPath();
    c.rect(142, 125, 932, 710);
    c.clip();

    for (let j = -1; j < 12; j++) {
      for (let i = -1; i < 15; i++) {
        const x = 145 + i * 76 + (j % 2) * 38;
        const y = 128 + j * 66;
        losango(x, y, 20, 24, '#75423a', '#9d654e', 2);
        estrela(x, y, 12, '#ac805c');
        losango(x + 38, y + 3, 5, 9, '#444b48', '#8c634b', 1.5);
      }
    }

    for (const x of [141, 1075]) {
      for (const y of [125, 835]) {
        losango(x, y, 210, 176, '#31454a', '#b38b61', 12);
        losango(x, y, 164, 138, '#6e413a', '#a8825b', 5);
        estrela(x, y, 115, '#ae805a');
      }
    }

    c.translate(608, 480);

    for (let i = 0; i < 8; i++) {
      c.save();
      c.rotate(i * PI / 4);
      losango(0, -217, 47, 95, '#35464b', '#ac8056', 8);
      losango(0, -218, 25, 54, '#9a5c45', '#b69b6b', 4);
      c.restore();
    }

    losango(0, 0, 300, 249, '#283e45', '#b28a65', 12);
    losango(0, 0, 266, 218, '#394d4d', '#633b36', 11);
    losango(0, 0, 234, 186, '#703e38', '#af8b61', 7);

    for (let i = 0; i < 12; i++) {
      const a = i * TAU / 12;
      estrela(Math.cos(a) * 146, Math.sin(a) * 116, 19, '#ab805c');
    }

    estrela(0, 0, 138, '#b28b60');
    estrela(0, 0, 114, '#30434a');
    estrela(0, 0, 71, '#955b45');
    estrela(0, 0, 36, '#bba179');
    c.restore();

    // Trama, desbotamento e áreas gastas.
    for (let i = 0; i < 960; i += 2) {
      c.fillStyle = i % 4 === 0
        ? 'rgba(29,24,26,0.10)'
        : 'rgba(206,175,142,0.075)';
      c.fillRect(0, i, w, 1);
    }

    for (let i = 0; i < 1216; i += 3) {
      c.fillStyle = 'rgba(40,35,35,0.07)';
      c.fillRect(i, 0, 1, h);
    }

    for (let i = 0; i < 94; i++) {
      const s = 63000 + i * 4;
      const x = rnd(s) * w;
      const y = rnd(s + 1) * h;
      const r = 16 + rnd(s + 2) * 118;
      const grad = c.createRadialGradient(x, y, 0, x, y, r);
      grad.addColorStop(0, i % 4 === 0
        ? 'rgba(34,29,30,0.19)'
        : 'rgba(175,150,122,0.15)');
      grad.addColorStop(1, 'rgba(121,104,87,0)');
      c.fillStyle = grad;
      c.fillRect(x - r, y - r, 2 * r, 2 * r);
    }

    for (let i = 0; i < 11500; i++) {
      const s = 66000 + i * 3;
      c.fillStyle = i % 3 === 0
        ? 'rgba(211,181,146,0.18)'
        : 'rgba(31,28,30,0.15)';
      c.fillRect(rnd(s) * w, rnd(s + 1) * h, 1 + rnd(s + 2) * 5, 1);
    }

    c.restore();
  });
}

function texturaPorta(): THREE.CanvasTexture {
  return pinta(640, 1280, c => {
    const fundo = c.createLinearGradient(0, 0, 640, 1280);
    fundo.addColorStop(0, '#526363');
    fundo.addColorStop(0.5, '#425458');
    fundo.addColorStop(1, '#334246');
    c.fillStyle = fundo;
    c.fillRect(0, 0, 640, 1280);

    for (let i = 0; i < 2600; i++) {
      const s = 102000 + i * 5;
      c.fillStyle = i % 3 === 0
        ? 'rgba(173,173,150,0.09)'
        : 'rgba(22,30,34,0.115)';
      c.fillRect(
        rnd(s) * 640, rnd(s + 1) * 1280,
        0.6 + rnd(s + 2) * 2.3, 1 + rnd(s + 3) * 16
      );
    }

    for (let i = 0; i < 100; i++) {
      const s = 117000 + i * 4;
      const x = rnd(s) * 640;
      const y = rnd(s + 1) * 1280;
      c.strokeStyle = 'rgba(161,167,154,0.2)';
      c.lineWidth = 0.6 + rnd(s + 2) * 1.1;
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(x + 4 + rnd(s + 3) * 34, y - 5);
      c.stroke();
    }

    for (let i = 0; i < 280; i++) {
      const s = 118000 + i * 5;
      const x = rnd(s) * 640;
      const y = i < 160
        ? 1280 - Math.pow(rnd(s + 1), 2) * 86
        : rnd(s + 1) * 1280;
      const xx = i < 160 ? x : (i % 2 === 0 ? 1 : 639)
        + (i % 2 === 0 ? 1 : -1) * rnd(s + 2) * 16;
      c.fillStyle = i % 2 === 0 ? '#75513e' : '#855d45';
      c.fillRect(xx, y, 1 + rnd(s + 3) * 6, 2 + rnd(s + 4) * 9);
    }

    c.fillStyle = '#263437';
    c.fillRect(153, 247, 340, 194);
    c.fillStyle = '#b1a788';
    c.fillRect(148, 241, 340, 194);
    c.strokeStyle = '#4b514b';
    c.lineWidth = 4;
    c.strokeRect(156, 249, 324, 178);

    c.strokeStyle = '#374344';
    c.lineWidth = 10;
    c.beginPath();
    c.moveTo(180, 338);
    c.lineTo(213, 338);
    c.lineTo(213, 314);
    c.lineTo(246, 314);
    c.lineTo(246, 290);
    c.lineTo(279, 290);
    c.stroke();

    c.fillStyle = '#374344';
    c.font = '900 43px Poppins, sans-serif';
    c.textAlign = 'center';
    c.fillText('07', 389, 328);
    c.font = '800 33px Poppins, sans-serif';
    c.fillText('ESCADA', 318, 392);

    for (const x of [169, 467]) {
      for (const y of [262, 414]) {
        c.fillStyle = '#655f51';
        c.beginPath();
        c.arc(x, y, 4, 0, TAU);
        c.fill();
      }
    }

    for (let i = 0; i < 28; i++) {
      const s = 120000 + i * 3;
      c.fillStyle = 'rgba(76,45,33,0.16)';
      c.fillRect(
        153 + rnd(s) * 330, 434, 1 + rnd(s + 1) * 3,
        4 + Math.pow(rnd(s + 2), 3) * 68
      );
    }
  });
}

function manchasLaje(): THREE.CanvasTexture {
  return pinta(2112, 1152, c => {
    c.clearRect(0, 0, 2112, 1152);
    c.scale(192, 192);
    c.translate(5.5, 3.4);

    function sombra(
      x: number, z: number, rx: number, rz: number,
      op: number, ang = 0
    ): void {
      c.save();
      c.translate(x, z);
      c.rotate(ang);
      c.scale(rx, rz);
      const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, `rgba(14,16,22,${op})`);
      g.addColorStop(0.53, `rgba(17,20,25,${op * 0.68})`);
      g.addColorStop(1, 'rgba(17,19,24,0)');
      c.fillStyle = g;
      c.fillRect(-1, -1, 2, 2);
      c.restore();
    }

    function umidade(
      x: number, z: number, rx: number, rz: number, s: number
    ): void {
      c.save();
      c.translate(x, z);
      c.scale(rx, rz);
      c.beginPath();

      for (let i = 0; i <= 64; i++) {
        const a = TAU * i / 64;
        const r = 0.81 + Math.sin(a * 3 + s) * 0.1
          + Math.sin(a * 7 + s * 0.31) * 0.075
          + (rnd(s + i % 64) - 0.5) * 0.14;
        const px = Math.cos(a) * r;
        const py = Math.sin(a) * r;
        if (i === 0) c.moveTo(px, py);
        else c.lineTo(px, py);
      }

      c.closePath();
      c.fillStyle = 'rgba(27,38,38,0.23)';
      c.fill();
      c.strokeStyle = 'rgba(28,34,35,0.14)';
      c.lineWidth = 0.018;
      c.stroke();
      c.restore();

      for (let i = 0; i < 48; i++) {
        const k = s + 100 + i * 4;
        const a = rnd(k) * TAU;
        const d = 0.67 + rnd(k + 1) * 0.53;
        sombra(
          x + Math.cos(a) * d * rx,
          z + Math.sin(a) * d * rz,
          0.012 + rnd(k + 2) * 0.12,
          0.009 + rnd(k + 3) * 0.07,
          0.12
        );
      }
    }

    function risco(
      pontos: [number, number][], largura: number, op: number
    ): void {
      c.beginPath();
      pontos.forEach(([x, z], i) => {
        if (i === 0) c.moveTo(x, z);
        else c.lineTo(x, z);
      });
      c.lineCap = 'round';
      c.lineJoin = 'round';
      c.lineWidth = largura;
      c.strokeStyle = `rgba(17,20,24,${op})`;
      c.stroke();
    }

    for (let i = 0; i < 12; i++) {
      const d = i * 0.012;
      c.strokeStyle = `rgba(16,19,24,${0.027 * (1 - i / 13)})`;
      c.lineWidth = 0.032;
      c.strokeRect(-2.04 - d, -1.57 - d, 4.08 + d * 2, 3.7 + d * 2);
    }

    sombra(-4, -2.16, 1.48, 1.1, 0.42);
    sombra(-2.35, -2.47, 1, 0.67, 0.55);
    sombra(2.4, -2.5, 1.08, 0.74, 0.57);
    sombra(4.04, -2.32, 1.36, 0.76, 0.34);
    sombra(-4.25, -0.26, 1.29, 1.05, 0.58, -0.65);
    sombra(-3.47, 0.73, 0.89, 0.85, 0.4, -0.65);
    sombra(-2.51, -0.43, 0.64, 0.5, 0.51, 0.11);
    sombra(2.74, -0.27, 0.86, 0.51, 0.25, 0.33);
    sombra(2.44, 0.81, 0.42, 0.36, 0.33);

    for (const [x, z, r] of [
      [-2.48, -1.36, 0.25], [2.35, -1.47, 0.255],
      [4.8, -2.36, 0.29], [-4.76, 1.73, 0.32],
      [4.49, 1.73, 0.34]
    ]) {
      sombra(x, z, r * 1.66, r * 1.37, 0.64);
      sombra(x + 0.035, z + 0.018, r * 1.07, r, 0.63);
    }

    for (const x of [-4.6, -3.4]) {
      for (const z of [-2.8, -1.6]) {
        sombra(x, z, 0.22, 0.18, 0.62);
      }
    }

    for (const x of [-5.24, 5.24]) {
      for (let i = 0; i < 14; i++) {
        sombra(x, -3 + i * 0.43, 0.28, 0.56, 0.24);
      }
    }

    for (let i = 0; i < 26; i++) {
      sombra(-5.2 + i * 0.42, -3.04, 0.54, 0.24, 0.3);
    }

    umidade(2.48, 0.79, 0.58, 0.39, 130100);
    umidade(3.78, -1.54, 0.74, 0.42, 130500);
    umidade(-3.82, -1.73, 0.82, 0.45, 130900);
    umidade(-2.42, -1.6, 0.53, 0.31, 131300);
    umidade(4.47, 1.61, 0.58, 0.36, 131700);
    umidade(-4.76, 1.86, 0.41, 0.29, 132100);

    risco([[3.92, -1.61], [3.62, -1.12], [3.55, -0.58],
      [3.34, 0.11], [2.86, 0.56], [2.47, 0.81]], 0.047, 0.15);
    risco([[3.95, -1.61], [3.67, -1.08], [3.59, -0.55],
      [3.37, 0.13], [2.86, 0.58], [2.51, 0.84]], 0.015, 0.19);

    for (let i = 0; i < 420; i++) {
      const s = 134000 + i * 4;
      const x = rnd(s) * 10.6 - 5.3;
      const z = rnd(s + 1) * 5.6 - 3.08;
      if (Math.abs(x) < 2.04 && z > -1.57 && z < 2.13) continue;
      sombra(x, z, 0.008 + rnd(s + 2) * 0.042,
        0.006 + rnd(s + 3) * 0.025, 0.13);
    }
  });
}

function escorridos(): THREE.CanvasTexture {
  return pinta(2048, 192, c => {
    c.clearRect(0, 0, 2048, 192);

    const g = c.createLinearGradient(0, 0, 0, 192);
    g.addColorStop(0, 'rgba(25,29,35,0.36)');
    g.addColorStop(0.21, 'rgba(31,36,38,0.04)');
    g.addColorStop(0.7, 'rgba(35,41,40,0.02)');
    g.addColorStop(1, 'rgba(29,34,33,0.32)');
    c.fillStyle = g;
    c.fillRect(0, 0, 2048, 192);

    for (let i = 0; i < 310; i++) {
      const s = 138000 + i * 5;
      const x = rnd(s) * 2048;
      const y = 5 + Math.pow(rnd(s + 1), 2) * 170;
      const w = 0.5 + rnd(s + 2) * 5;
      const v = c.createLinearGradient(0, 0, 0, y);

      v.addColorStop(0, i % 7 === 0
        ? 'rgba(73,47,32,0.29)'
        : 'rgba(32,42,40,0.21)');
      v.addColorStop(1, 'rgba(37,44,42,0)');

      c.fillStyle = v;
      c.fillRect(x, 0, w, y);
    }
  });
}

export function equipaTerraco(): THREE.Group {
  const raiz = new THREE.Group();
  raiz.name = 'Terraço • acabamento';

  const lotes: Lote[] = [];

  function lote(
    material: THREE.MeshStandardMaterial,
    sombra = true,
    recebe = true
  ): Lote {
    const l: Lote = {material, geometrias: [], sombra, recebe};
    lotes.push(l);
    return l;
  }

  function material(
    r: number, m: number,
    extra: THREE.MeshStandardMaterialParameters = {}
  ): THREE.MeshStandardMaterial {
    return new THREE.MeshStandardMaterial({
      color: 0xffffff,
      vertexColors: true,
      roughness: r,
      metalness: m,
      ...extra
    });
  }

  const ferro = lote(material(0.57, 0.38));
  const fosco = lote(material(0.84, 0.035));
  const madeira = lote(material(0.79, 0.025, {map: madeiraVelha()}));
  const reboco = lote(foto('reboco', {
    cor: '#93918a', r: 0.94, esc: 1.25, rel: 0.65
  }));

  const tecido = lote(material(0.98, 0, {
    map: tapeteAntigo(),
    alphaTest: 0.38
  }), false);

  const sujeira = lote(material(0.98, 0, {
    map: manchasLaje(),
    transparent: true,
    depthWrite: false
  }), false);

  const parede = lote(material(0.96, 0, {
    map: escorridos(),
    transparent: true,
    depthWrite: false
  }), false);

  const vidro = lote(material(0.49, 0.21, {
    transparent: true,
    opacity: 0.38,
    depthWrite: false
  }), false);

  const lampadas = lote(material(0.56, 0.04, {
    emissive: new THREE.Color('#ffb466'),
    emissiveIntensity: 0.42
  }), false);

  const porta = lote(material(0.72, 0.27, {
    map: texturaPorta()
  }));

  const garrafas = lote(material(0.46, 0.12, {
    transparent: true,
    opacity: 0.62,
    depthWrite: false
  }), false);

  const grafite = '#363e49';
  const escuro = '#242b33';
  const preto = '#191f27';
  const zinco = '#889095';
  const aluminio = '#a7a9a5';
  const bronze = '#a27c53';
  const ferrugem = '#76503c';
  const borracha = '#272b30';

  let espaco = new THREE.Matrix4();

  function local(
    x: number, y: number, z: number,
    giro: number, montar: () => void,
    rx = 0, rz = 0
  ): void {
    const anterior = espaco;
    const m = new THREE.Matrix4().makeRotationFromEuler(
      new THREE.Euler(rx, giro, rz, 'YXZ')
    );
    m.setPosition(x, y, z);
    espaco = anterior.clone().multiply(m);
    montar();
    espaco = anterior;
  }

  function adiciona(
    l: Lote, origem: THREE.BufferGeometry,
    cor: string, transformacao?: THREE.Matrix4
  ): void {
    const g = origem.index ? origem.toNonIndexed() : origem;

    if (g !== origem) origem.dispose();

    g.clearGroups();

    if (transformacao) g.applyMatrix4(transformacao);
    g.applyMatrix4(espaco);

    const n = g.getAttribute('position').count;

    if (!g.getAttribute('normal')) g.computeVertexNormals();

    if (!g.getAttribute('uv')) {
      g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2));
    }

    if (!g.getAttribute('color')) {
      const c = new THREE.Color(cor);
      const dados = new Float32Array(n * 3);

      for (let i = 0; i < n; i++) {
        dados[3 * i] = c.r;
        dados[3 * i + 1] = c.g;
        dados[3 * i + 2] = c.b;
      }

      g.setAttribute('color', new THREE.BufferAttribute(dados, 3));
    }

    l.geometrias.push(g);
  }

  function transforma(
    x: number, y: number, z: number,
    rx = 0, ry = 0, rz = 0
  ): THREE.Matrix4 {
    const m = new THREE.Matrix4().makeRotationFromEuler(
      new THREE.Euler(rx, ry, rz, 'YXZ')
    );
    m.setPosition(x, y, z);
    return m;
  }

  function bloco(
    l: Lote, cor: string,
    x: number, y: number, z: number,
    a: number, b: number, d: number,
    rx = 0, ry = 0, rz = 0
  ): void {
    adiciona(l, new THREE.BoxGeometry(a, b, d), cor,
      transforma(x, y, z, rx, ry, rz));
  }

  function plano(
    l: Lote, cor: string,
    x: number, y: number, z: number,
    a: number, b: number,
    rx = 0, ry = 0, rz = 0
  ): void {
    adiciona(l, new THREE.PlaneGeometry(a, b), cor,
      transforma(x, y, z, rx, ry, rz));
  }

  function cilindro(
    l: Lote, cor: string,
    x: number, y: number, z: number,
    cima: number, baixo: number, altura: number,
    lados = 10, rx = 0, rz = 0, aberto = false
  ): void {
    adiciona(
      l, new THREE.CylinderGeometry(cima, baixo, altura, lados, 1, aberto),
      cor, transforma(x, y, z, rx, 0, rz)
    );
  }

  function disco(
    l: Lote, cor: string,
    x: number, y: number, z: number,
    r: number, lados = 10, rx = -H
  ): void {
    adiciona(l, new THREE.CircleGeometry(r, lados), cor,
      transforma(x, y, z, rx));
  }

  function anel(
    l: Lote, cor: string,
    x: number, y: number, z: number,
    dentro: number, fora: number, lados = 24,
    rx = 0
  ): void {
    adiciona(l, new THREE.RingGeometry(dentro, fora, lados), cor,
      transforma(x, y, z, rx));
  }

  function haste(
    l: Lote, cor: string, a: Vec, b: Vec,
    raio: number, lados = 7, aberto = true
  ): void {
    const p = new THREE.Vector3(...a);
    const q = new THREE.Vector3(...b);
    const direcao = q.clone().sub(p);
    const comprimento = direcao.length();

    if (comprimento < 0.0001) return;

    const rot = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0), direcao.normalize()
    );
    const m = new THREE.Matrix4().makeRotationFromQuaternion(rot);
    m.setPosition(p.lerp(q, 0.5));

    adiciona(
      l, new THREE.CylinderGeometry(raio, raio, comprimento, lados, 1, aberto),
      cor, m
    );
  }

  function tubo(
    l: Lote, cor: string, pontos: Vec[],
    raio: number, trechos: number, lados = 6
  ): void {
    const curva = new THREE.CatmullRomCurve3(
      pontos.map(p => new THREE.Vector3(...p)), false, 'centripetal'
    );
    adiciona(l, new THREE.TubeGeometry(curva, trechos, raio, lados, false), cor);
  }

  function perfil(
    l: Lote, cor: string, x: number, y: number, z: number,
    pontos: [number, number][], lados = 12
  ): void {
    const g = new THREE.LatheGeometry(
      pontos.map(([r, h]) => new THREE.Vector2(r, h)), lados
    );
    adiciona(l, g, cor, transforma(x, y, z));
  }

  function faces(l: Lote, montar: (tri: Triangulo) => void): void {
    const pos: number[] = [];
    const cores: number[] = [];
    const tinta = new THREE.Color();

    montar((a, b, c, cor) => {
      pos.push(...a, ...b, ...c);
      tinta.set(cor);
      for (let i = 0; i < 3; i++) {
        cores.push(tinta.r, tinta.g, tinta.b);
      }
    });

    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(cores, 3));
    g.computeVertexNormals();
    adiciona(l, g, '#ffffff');
  }

  function tabua(
    x: number, y: number, z: number,
    a: number, b: number, d: number,
    cor: string, s: number,
    rx = 0, ry = 0, rz = 0
  ): void {
    const g = new THREE.BoxGeometry(a, b, d);
    const uv = g.getAttribute('uv');
    const linha = Math.min(7, Math.floor(rnd(s) * 8));
    const tamanho = Math.min(0.985, 0.23 + a * 0.218);
    const ini = rnd(s + 1) * (1 - tamanho);
    const inverte = rnd(s + 2) > 0.5;

    for (let i = 0; i < uv.count; i++) {
      const u = uv.getX(i);
      const v = uv.getY(i);
      uv.setXY(
        i, ini + (inverte ? 1 - u : u) * tamanho,
        (linha + 0.018 + v * 0.964) / 8
      );
    }

    adiciona(madeira, g, cor, transforma(x, y, z, rx, ry, rz));
  }

  // A laje permanece visível em volta do deque.
  plano(sujeira, '#ffffff', 0, 0.005, -0.4, 11, 6, -H);
  plano(parede, '#ffffff', 0, 0.378, -3.074, 10.49, 0.738);

  for (const lado of [-1, 1]) {
    plano(parede, '#ffffff', lado * 5.274, 0.378, -0.275,
      5.62, 0.738, 0, -lado * H);
  }

  // Deque com juntas desencontradas e fixações embutidas.
  const tonsDeck = [
    '#b9a593', '#c3b2a1', '#b39e8c', '#ad9c8d',
    '#c6b19a', '#af9f92', '#b9a99d', '#b8a18e'
  ];

  const cortes = [-0.94, 0.41, 1.22, -0.32, -1.28, 0.78, 0.07];

  for (let i = 0; i < 20; i++) {
    const z = -1.57 + (i + 0.5) * 0.185;
    const s = 150000 + i * 17;
    const junta = cortes[i % cortes.length] + (rnd(s) - 0.5) * 0.11;
    const largura = 0.174 + rnd(s + 1) * 0.003;

    for (let j = 0; j < 2; j++) {
      const ini = j === 0 ? -2.04 : junta + 0.005;
      const fim = j === 0 ? junta - 0.005 : 2.04;
      const altura = 0.026 + rnd(s + 2 + j) * 0.0014;
      const tom = tonsDeck[Math.min(7, Math.floor(rnd(s + 4 + j) * 8))];

      tabua((ini + fim) / 2, altura / 2 + 0.001, z,
        fim - ini, altura, largura, tom, s + j * 71);

      for (const x of [ini + 0.033, fim - 0.033]) {
        if (Math.abs(x) < 0.99 && Math.abs(z - 0.2) < 0.81) continue;

        for (const dz of [-0.051, 0.051]) {
          disco(ferro, i % 4 === 0 ? '#655b50' : '#55524c',
            x, altura + 0.0052, z + dz, 0.0058, 6);
        }
      }
    }
  }

  plano(tecido, '#e0d9cf', 0, 0.036, 0.2, 1.9, 1.5, -H, -0.026);

  // Guarda-corpo baixo, com vidro encaixado em sapatas.
  function guarda(
    x: number, z: number, comprimento: number,
    base: number, paineis: number, giro: number
  ): void {
    local(x, 0, z, giro, () => {
      const passo = comprimento / paineis;

      bloco(ferro, '#667078', 0, base + 0.012, 0,
        comprimento, 0.024, 0.055);
      bloco(ferro, '#929a9d', 0, 0.985, 0,
        comprimento + 0.025, 0.026, 0.039);

      for (let i = 0; i <= paineis; i++) {
        const xx = -comprimento / 2 + passo * i;

        bloco(ferro, grafite, xx, (base + 0.986) / 2, 0,
          0.035, 0.986 - base, 0.047);
        bloco(ferro, zinco, xx, base + 0.023, 0,
          0.084, 0.046, 0.085);
      }

      for (let i = 0; i < paineis; i++) {
        const xx = -comprimento / 2 + passo * (i + 0.5);
        const h = 0.964 - base - 0.032;

        bloco(vidro, i % 3 === 0 ? '#66888e' : '#72959d',
          xx, base + 0.032 + h / 2, 0, passo - 0.044, h, 0.012);

        bloco(ferro, '#788c91', xx, 0.965, 0.001,
          passo - 0.047, 0.009, 0.016);
      }
    });
  }

  guarda(0, -3.218, 10.68, 0.816, 10, 0);

  for (const lado of [-1, 1]) {
    bloco(ferro, '#5b6570', lado * 5.4, 0.766, -0.245,
      0.285, 0.032, 5.685);
    guarda(lado * 5.4, -0.245, 5.675, 0.783, 5, H);
  }

  // Reforços e saída de água da caixa existente.
  for (const y of [1.365, 1.745, 2.18, 2.545]) {
    cilindro(ferro, '#596268', -4, y, -2.2,
      0.862, 0.862, 0.037, 34, 0, 0, true);
    bloco(ferro, '#8f8d82', -4, y, -1.331, 0.112, 0.057, 0.025);
    for (const dx of [-0.033, 0.033]) {
      cilindro(ferro, '#aaa79a', -4 + dx, y, -1.311,
        0.01, 0.01, 0.016, 6, H);
    }
  }

  for (const z of [-2.8, -1.6]) {
    haste(ferro, '#505963', [-4.6, 0.17, z], [-3.4, 1.23, z], 0.022);
    haste(ferro, '#515a65', [-3.4, 0.17, z], [-4.6, 1.23, z], 0.022);
    bloco(ferro, grafite, -4, 1.255, z, 1.42, 0.094, 0.082);
  }

  for (const x of [-4.6, -3.4]) {
    for (const z of [-2.8, -1.6]) {
      bloco(ferro, '#535b62', x, 0.026, z, 0.19, 0.052, 0.19);
      cilindro(ferro, '#61676a', x, 0.098, z,
        0.064, 0.075, 0.105, 8);
    }
  }

  tubo(ferro, '#768183', [
    [-3.25, 1.57, -2.2], [-3.12, 1.57, -2.2],
    [-3.035, 1.49, -2.2], [-3.035, 1.25, -2.2],
    [-3.035, 0.29, -2.2], [-3.07, 0.18, -2.25],
    [-3.17, 0.145, -2.44], [-3.21, 0.145, -2.92]
  ], 0.043, 22, 8);

  for (const y of [0.36, 0.69, 1.23, 1.45]) {
    cilindro(ferro, '#a19c8a', -3.035, y, -2.2,
      0.054, 0.054, 0.049, 10);
  }

  cilindro(ferro, bronze, -3.035, 0.92, -2.2,
    0.068, 0.068, 0.14, 8);
  haste(ferro, bronze, [-3.035, 0.92, -2.16],
    [-3.035, 0.92, -2.055], 0.018, 8);

  anel(ferro, '#9a4c3c', -3.035, 0.92, -2.045, 0.075, 0.09, 16);

  for (let i = 0; i < 3; i++) {
    const a = i * TAU / 3;
    haste(ferro, '#8c4537', [-3.035, 0.92, -2.046],
      [-3.035 + Math.cos(a) * 0.081, 0.92 + Math.sin(a) * 0.081, -2.046],
      0.007, 5);
  }

  // Tubulação horizontal junto à face interna da mureta.
  for (let i = 0; i < 2; i++) {
    const y = 0.225 + i * 0.104;
    const z = -3.005 + i * 0.008;
    const r = i === 0 ? 0.026 : 0.018;

    haste(ferro, i === 0 ? '#737b7d' : '#636d75',
      [-3.22, y, z], [3.73, y, z], r, 8, false);

    for (let j = 0; j < 9; j++) {
      const x = -3.06 + j * 0.815;
      haste(ferro, '#92938b', [x - 0.018, y, z],
        [x + 0.018, y, z], r + 0.007, 8, false);
    }
  }

  for (let i = 0; i < 7; i++) {
    const x = -2.92 + i * 1.035;
    bloco(ferro, '#59636c', x, 0.277, -3.042,
      0.031, 0.196, 0.067);
  }

  // Ventilador de pás curvas, recuado atrás da grade.
  function ventilador(
    x: number, y: number, z: number, r: number, topo = false
  ): void {
    local(x, y, z, 0, () => {
      cilindro(ferro, '#343d45', 0, 0, 0,
        r * 1.045, r * 1.045, 0.035, 28, H);
      disco(fosco, '#151e26', 0, 0, 0.022, r * 0.978, 28, 0);
      anel(ferro, '#989e9c', 0, 0, 0.027, r * 0.965, r * 1.045, 28);
      anel(ferro, '#555f65', 0, 0, 0.033, r * 0.905, r * 0.963, 28);

      faces(ferro, tri => {
        function p(rad: number, ang: number, h: number): Vec {
          return [Math.cos(ang) * r * rad, Math.sin(ang) * r * rad, h];
        }

        for (let j = 0; j < 7; j++) {
          const a = j * TAU / 7 + 0.17;
          const a0 = p(0.18, a, 0.035);
          const a1 = p(0.56, a + 0.05, 0.04);
          const a2 = p(0.86, a + 0.28, 0.044);
          const b2 = p(0.83, a + 0.63, 0.036);
          const b1 = p(0.49, a + 0.48, 0.033);
          const b0 = p(0.18, a + 0.38, 0.032);

          tri(a0, a1, b1, '#535e64');
          tri(a0, b1, b0, '#46545d');
          tri(a1, a2, b2, '#667076');
          tri(a1, b2, b1, '#58656c');
        }
      });

      for (let j = 0; j < 5; j++) {
        const rr = r * (0.31 + j * 0.145);
        anel(ferro, j === 4 ? '#889093' : '#778287',
          0, 0, 0.057, rr - 0.0045, rr + 0.0045, 28);
      }

      for (let j = 0; j < 4; j++) {
        const a = j * PI / 4 + 0.12;
        const dx = r * 0.95 * Math.cos(a);
        const dy = r * 0.95 * Math.sin(a);
        haste(ferro, '#8a9294', [-dx, -dy, 0.062],
          [dx, dy, 0.062], 0.0055, 5);
      }

      cilindro(ferro, '#626e76', 0, 0, 0.057,
        r * 0.212, r * 0.24, 0.033, 14, H);
      cilindro(ferro, '#929998', 0, 0, 0.081,
        r * 0.122, r * 0.14, 0.017, 12, H);
      cilindro(ferro, '#454d52', 0, 0, 0.095,
        0.012, 0.012, 0.014, 6, H);
    }, topo ? -H : 0);
  }

  function condensadora(
    x: number, z: number, a: number, h: number,
    d: number, existente: boolean, giro: number
  ): void {
    local(x, 0, z, giro, () => {
      const pe = existente ? 0 : 0.093;
      const teto = pe + h;
      const frente = d / 2;
      const meio = pe + h / 2;
      const cor = existente ? '#888f98' : '#8c9699';

      if (!existente) {
        for (const xx of [-a * 0.35, a * 0.35]) {
          bloco(ferro, '#4e5860', xx, 0.043, 0,
            0.11, 0.086, d + 0.09);
          for (const zz of [-d * 0.38, d * 0.38]) {
            bloco(fosco, borracha, xx, 0.087, zz,
              0.125, 0.025, 0.115);
          }
        }
        bloco(ferro, cor, 0, meio, 0, a, h, d);
      }

      bloco(ferro, '#a0a5a4', 0, teto + 0.013, 0,
        a + 0.034, 0.026, d + 0.032);
      bloco(ferro, '#5c666d', 0, pe + 0.028, frente + 0.011,
        a + 0.009, 0.055, 0.022);

      for (const lado of [-1, 1]) {
        bloco(ferro, '#a0a4a1', lado * (a / 2 - 0.019), meio, frente + 0.014,
          0.039, h - 0.028, 0.028);
      }

      const raio = Math.min(h * 0.392, a * 0.265);
      const eixo = -a * 0.154;

      bloco(ferro, '#68737c', eixo, meio, frente + 0.008,
        raio * 2.21, raio * 2.21, 0.016);
      ventilador(eixo, meio + 0.012, frente + 0.025, raio);

      const painelX = a * 0.327;
      const painelA = a * 0.245;
      bloco(ferro, '#5a6670', painelX, meio, frente + 0.014,
        painelA, h * 0.82, 0.025);
      bloco(ferro, '#929b9c', painelX, meio, frente + 0.03,
        painelA - 0.021, h * 0.786, 0.012);

      for (let i = 0; i < 11; i++) {
        const yy = pe + h * (0.24 + i * 0.041);
        bloco(ferro, '#39444c', painelX, yy, frente + 0.041,
          painelA * 0.72, 0.012, 0.011);
        bloco(ferro, '#a4aaa7', painelX, yy + 0.008, frente + 0.05,
          painelA * 0.76, 0.009, 0.018, -0.28);
      }

      bloco(ferro, '#454f57', painelX, pe + h * 0.787, frente + 0.045,
        painelA * 0.67, 0.063, 0.015);
      bloco(fosco, '#ab9b75', painelX - 0.033, pe + h * 0.787, frente + 0.056,
        0.058, 0.036, 0.008);

      for (let i = 0; i < 3; i++) {
        bloco(fosco, '#67757b', painelX + 0.029, pe + h * 0.787 + (i - 1) * 0.009,
          frente + 0.057, 0.039, 0.004, 0.009);
      }

      for (const xx of [-a * 0.447, a * 0.447]) {
        for (const yy of [pe + 0.071, teto - 0.071]) {
          cilindro(ferro, '#5e666a', xx, yy, frente + 0.036,
            0.012, 0.012, 0.017, 6, H);
        }
      }

      if (existente) {
        ventilador(0, 0.795, 0, 0.262, true);
      } else {
        for (let i = 0; i < 8; i++) {
          bloco(ferro, '#626e73', 0.035, teto + 0.034, -0.19 + i * 0.049,
            a * 0.7, 0.014, 0.021);
        }
      }
    });
  }

  condensadora(2.4, -2.5, 1.3, 0.75, 0.8, true, 0);
  condensadora(-2.335, -2.48, 1.065, 0.675, 0.69, false, 0.047);

  // Duto retangular com curva de noventa graus.
  function duto(): void {
    const y = 0.392;
    const metade = 0.167;
    const alt = 0.306;
    const cx = 4.022;
    const cz = -1.99;
    const raio = 0.405;

    bloco(ferro, '#737f87', 3.527, y, cz - raio,
      1.01, alt, metade * 2);
    bloco(ferro, '#7d878c', cx + raio, y, -1.475,
      metade * 2, alt, 1.03);

    faces(ferro, tri => {
      function ponto(i: number, offset: number, dy: number): Vec {
        const a = -H + H * i / 7;
        return [
          cx + Math.cos(a) * (raio + offset),
          y + dy,
          cz + Math.sin(a) * (raio + offset)
        ];
      }

      for (let i = 0; i < 7; i++) {
        const a = ponto(i, -metade, alt / 2);
        const b = ponto(i, metade, alt / 2);
        const c = ponto(i + 1, metade, alt / 2);
        const d = ponto(i + 1, -metade, alt / 2);
        const e = ponto(i, -metade, -alt / 2);
        const f = ponto(i, metade, -alt / 2);
        const g = ponto(i + 1, metade, -alt / 2);
        const h = ponto(i + 1, -metade, -alt / 2);

        tri(a, d, c, '#8a9498');
        tri(a, c, b, '#8a9498');
        tri(e, f, g, '#606b71');
        tri(e, g, h, '#606b71');
        tri(b, c, g, '#7a868d');
        tri(b, g, f, '#7a868d');
        tri(a, e, h, '#68747e');
        tri(a, h, d, '#68747e');
      }
    });

    for (const x of [3.104, 3.44, 3.79, 4.008]) {
      bloco(ferro, '#a0a4a3', x, y, cz - raio,
        0.029, alt + 0.02, metade * 2 + 0.023);
    }

    for (const z of [-1.97, -1.65, -1.3, -0.99]) {
      bloco(ferro, '#9ba1a1', cx + raio, y, z,
        metade * 2 + 0.027, alt + 0.022, 0.032);
    }

    for (let i = 1; i < 7; i += 2) {
      const a = -H + H * i / 7;
      bloco(ferro, '#9ba2a2',
        cx + Math.cos(a) * raio, y, cz + Math.sin(a) * raio,
        metade * 2 + 0.024, alt + 0.019, 0.023, 0, -a);
    }

    bloco(ferro, '#49565f', cx + raio, y, -0.945,
      0.364, 0.33, 0.048);
    bloco(fosco, preto, cx + raio, y, -0.916,
      0.31, 0.273, 0.015);

    for (let i = 0; i < 7; i++) {
      bloco(ferro, '#879397', cx + raio, y - 0.111 + i * 0.037, -0.896,
        0.315, 0.018, 0.036, -0.39);
    }

    for (const [x, z] of [[3.36, -2.395], [4.427, -1.46]]) {
      bloco(ferro, grafite, x, 0.117, z, 0.105, 0.234, 0.108);
      bloco(ferro, '#606b71', x, 0.022, z, 0.244, 0.044, 0.215);
    }

    haste(ferro, '#a5a7a2', [3.08, 0.555, -2.537],
      [4.021, 0.555, -2.537], 0.008, 5);
    haste(ferro, '#a5a7a2', [4.574, 0.555, -1.98],
      [4.574, 0.555, -0.984], 0.008, 5);
  }

  duto();

  // Pequena casa de acesso, voltada para o centro do terraço.
  local(-4.32, 0, -0.34, 0.65, () => {
    bloco(reboco, '#ffffff', 0, 1.315, 0, 1.42, 2.63, 1.02);
    bloco(ferro, '#515b63', 0, 2.641, 0, 1.52, 0.075, 1.13);
    bloco(ferro, '#7b8588', 0, 2.688, 0, 1.55, 0.025, 1.15);
    bloco(ferro, '#4d565e', 0, 0.185, 0.516, 1.424, 0.37, 0.035);

    bloco(ferro, '#29343b', 0, 1.494, 0.531, 1.018, 2.054, 0.062);
    bloco(ferro, '#46565b', 0, 1.495, 0.57, 0.902, 1.975, 0.029);
    plano(porta, '#ffffff', 0, 1.495, 0.59, 0.894, 1.965);

    for (const lado of [-1, 1]) {
      bloco(ferro, '#737e80', lado * 0.483, 1.485, 0.586,
        0.057, 2.068, 0.081);
      bloco(ferro, '#9a9a8c', lado * 0.479, 1.493, 0.632,
        0.014, 2.018, 0.012);
    }

    bloco(ferro, '#778184', 0, 2.508, 0.586, 1.035, 0.066, 0.083);
    bloco(ferro, '#8c9390', 0, 0.495, 0.615, 1.04, 0.049, 0.18);
    bloco(ferro, '#58676d', 0, 2.571, 0.653,
      1.16, 0.038, 0.32, 0.085);
    bloco(ferro, '#8f9999', 0, 2.538, 0.812, 1.17, 0.036, 0.026);

    for (const y of [0.744, 1.49, 2.255]) {
      bloco(ferro, grafite, -0.422, y, 0.609, 0.085, 0.119, 0.031);
      cilindro(ferro, '#90938a', -0.454, y, 0.636,
        0.017, 0.017, 0.125, 8);
    }

    bloco(ferro, '#343d41', 0.348, 1.462, 0.607,
      0.088, 0.212, 0.029);
    cilindro(ferro, '#a6a18d', 0.348, 1.5, 0.646,
      0.031, 0.031, 0.062, 10, H);
    haste(ferro, '#b4ac96', [0.348, 1.5, 0.677],
      [0.197, 1.5, 0.677], 0.017, 8, false);
    cilindro(ferro, '#8c928a', 0.348, 1.411, 0.63,
      0.018, 0.018, 0.022, 8, H);
    disco(fosco, preto, 0.348, 1.411, 0.647, 0.006, 7, 0);

    bloco(ferro, '#26343b', 0, 0.838, 0.606, 0.62, 0.272, 0.028);

    for (let i = 0; i < 8; i++) {
      bloco(ferro, '#607274', 0, 0.728 + i * 0.031,
        0.628, 0.568, 0.017, 0.04, -0.34);
    }

    for (const x of [-0.3, 0.3]) {
      bloco(ferro, '#818987', x, 0.838, 0.633, 0.022, 0.273, 0.04);
    }

    bloco(ferro, '#48545c', -0.603, 1.71, 0.557,
      0.118, 0.205, 0.085);
    bloco(ferro, '#78847e', -0.603, 1.71, 0.607,
      0.096, 0.178, 0.023);
    bloco(fosco, '#313c42', -0.603, 1.733, 0.626,
      0.064, 0.064, 0.018);
    cilindro(ferro, '#9f7653', -0.603, 1.733, 0.643,
      0.017, 0.017, 0.018, 8, H);

    haste(ferro, grafite, [-0.603, 1.81, 0.546],
      [-0.603, 2.565, 0.546], 0.012, 6);

    // Patamar e três degraus com bordas antiderrapantes.
    bloco(reboco, '#ffffff', 0, 0.231, 0.771,
      1.204, 0.462, 0.527);

    bloco(ferro, '#626e75', 0, 0.475, 0.779,
      1.22, 0.027, 0.52);

    for (let i = 0; i < 3; i++) {
      const z = 1.154 + i * 0.254;
      const h = 0.358 - i * 0.119;

      bloco(reboco, '#ffffff', 0, h / 2, z,
        1.15, h, 0.254);
      bloco(ferro, '#6b777d', 0, h + 0.009, z,
        1.17, 0.018, 0.261);
      bloco(ferro, '#9a947c', 0, h + 0.023, z + 0.104,
        1.166, 0.012, 0.046);

      for (let j = 0; j < 3; j++) {
        bloco(fosco, '#414b50', 0, h + 0.023, z - 0.079 + j * 0.049,
          1.076, 0.01, 0.012);
      }
    }

    for (const lado of [-1, 1]) {
      const x = lado * 0.574;

      for (const [z, y, topo] of [
        [0.671, 0.469, 1.327],
        [1.017, 0.463, 1.326],
        [1.729, 0.118, 0.983]
      ]) {
        haste(ferro, '#67747a', [x, y, z], [x, topo, z], 0.021, 8);
        bloco(ferro, '#939998', x, y + 0.022, z,
          0.087, 0.044, 0.092);
      }

      tubo(ferro, '#8a9698', [
        [x, 1.326, 0.578], [x, 1.326, 0.923],
        [x, 1.308, 1.048], [x, 1.014, 1.665],
        [x, 0.978, 1.773], [x, 0.891, 1.797]
      ], 0.027, 13, 8);

      haste(ferro, '#68767b', [x, 0.923, 1.018],
        [x, 0.571, 1.727], 0.014, 6);
      haste(ferro, '#68767b', [x, 0.923, 0.671],
        [x, 0.923, 1.018], 0.014, 6);
    }
  });

  // Caixotes vazados, com cantoneiras e alças recortadas.
  function caixote(
    x: number, y: number, z: number,
    a: number, d: number, h: number, giro: number, s: number
  ): void {
    local(x, y, z, giro, () => {
      const tons = ['#c9b398', '#bca284', '#c0ac92', '#aa947e'];

      function tom(k: number): string {
        return tons[Math.min(3, Math.floor(rnd(s + k) * 4))];
      }

      for (let i = 0; i < 4; i++) {
        tabua(0, 0.018, -d / 2 + (i + 0.5) * d / 4,
          a - 0.023, 0.031, d / 4 - 0.008, tom(i), s + i);
      }

      for (const lado of [-1, 1]) {
        for (const ponta of [-1, 1]) {
          const xx = lado * (a / 2 - 0.043);
          const zz = ponta * (d / 2 - 0.043);
          tabua(xx, h / 2, zz,
            h, 0.053, 0.053, tom(11), s + 18, 0, 0, H);
        }

        const zz = lado * (d / 2 - 0.013);

        for (let i = 0; i < 3; i++) {
          const yy = 0.052 + i * (h - 0.104) / 2;
          tabua(0, yy, zz, a, 0.086, 0.025, tom(i + 8), s + i + 32);
        }

        const xx = lado * (a / 2 - 0.013);

        for (let i = 0; i < 2; i++) {
          tabua(xx, 0.052 + i * (h - 0.104) / 2, 0,
            d - 0.052, 0.086, 0.025, tom(i + 23), s + i + 49, 0, H);
        }

        for (const ponta of [-1, 1]) {
          const comp = (d - 0.185) / 2;
          tabua(xx, h - 0.053, ponta * (0.066 + comp / 2),
            comp, 0.087, 0.025, tom(25), s + 29 + ponta, 0, H);
        }

        tabua(xx, h - 0.019, 0,
          0.146, 0.02, 0.025, tom(25), s + 31, 0, H);

        for (const ponta of [-1, 1]) {
          for (const yy of [0.053, h - 0.052]) {
            cilindro(ferro, '#605a50', ponta * (a / 2 - 0.043),
              yy, lado * (d / 2 + 0.005), 0.007, 0.007, 0.011, 6, H);
          }
        }
      }

      const diagonal = Math.sqrt((a - 0.13) ** 2 + (h - 0.105) ** 2);

      tabua(0, h / 2, d / 2 + 0.012, diagonal, 0.047, 0.019,
        '#ac967c', s + 70, 0, 0, Math.atan2(h - 0.105, a - 0.13));

      for (const lado of [-1, 1]) {
        bloco(ferro, '#77776a', lado * (a / 2 - 0.027),
          0.049, d / 2 + 0.014, 0.053, 0.089, 0.016);
      }
    });
  }

  caixote(-2.51, 0.008, -0.43, 0.688, 0.515, 0.358, -0.123, 154000);
  caixote(-2.49, 0.371, -0.442, 0.594, 0.447, 0.324, 0.083, 154200);

  // Folhas em duas águas, com nervura e pontas em arco.
  function vaso(
    x: number, z: number, r: number, h: number,
    altura: number, s: number, cor: string, folhas: number
  ): void {
    local(x, 0.007, z, rnd(s) * TAU, () => {
      cilindro(fosco, '#4b4540', 0, 0.023, 0,
        r * 0.79, r * 0.75, 0.046, 12);

      perfil(fosco, cor, 0, 0, 0, [
        [r * 0.64, 0.036], [r * 0.76, 0.052],
        [r * 0.94, h * 0.78], [r * 0.956, h * 0.91],
        [r, h * 0.93], [r, h],
        [r * 0.88, h], [r * 0.85, h * 0.875]
      ], 14);

      cilindro(fosco, '#38352e', 0, h * 0.892, 0,
        r * 0.871, r * 0.871, 0.018, 14);

      anel(fosco, '#90755e', 0, h + 0.0045, 0,
        r * 0.889, r * 0.99, 14, -H);

      cilindro(ferro, '#5e5e54', 0, h * 0.31, 0,
        r * 0.836, r * 0.827, 0.021, 14, 0, 0, true);

      for (let i = 0; i < 7; i++) {
        const a = rnd(s + i * 3 + 10) * TAU;
        const d = r * (0.24 + rnd(s + i * 3 + 11) * 0.52);
        cilindro(fosco, i % 2 === 0 ? '#695846' : '#514a39',
          Math.cos(a) * d, h * 0.922, Math.sin(a) * d,
          0.013, 0.018, 0.014, 5);
      }

      const verdes = [
        ['#355b4a', '#486b50', '#253f35'],
        ['#476c51', '#63805a', '#304b39'],
        ['#386256', '#4e7660', '#29463c'],
        ['#5c734c', '#7b8859', '#3f5036'],
        ['#49634b', '#627955', '#334836']
      ];

      faces(fosco, tri => {
        for (let i = 0; i < folhas; i++) {
          const k = s + 100 + i * 11;
          const a = i * 2.399963 + rnd(k) * 0.44;
          const sin = Math.sin(a);
          const cos = Math.cos(a);
          const externa = i < folhas * 0.57;
          const alc = r * (externa ? 1.1 + rnd(k + 1) * 0.8 : 0.36 + rnd(k + 1) * 0.86);
          const alta = altura * (externa
            ? 0.43 + rnd(k + 2) * 0.42
            : 0.7 + rnd(k + 2) * 0.34);
          const dobra = alta * (externa ? 0.42 : 0.13);
          const largura = r * (0.106 + rnd(k + 3) * 0.126);
          const curva = (rnd(k + 4) - 0.5) * r * 0.68;
          const base = r * (0.08 + rnd(k + 5) * 0.38);
          const paleta = verdes[Math.min(4, Math.floor(rnd(k + 6) * 5))];
          const seca = rnd(k + 7) < 0.105;

          function ponto(t: number, lado: number): Vec {
            const d = base + alc * (0.22 * t + 0.78 * t * t);
            const v = largura * Math.pow(Math.max(0, Math.sin(PI * t)), 0.63);
            const l = curva * t * t + lado * v;
            const yy = h * 0.89 + alta * Math.sin(t * 1.47)
              - dobra * t ** 3 + (lado === 0 ? v * 0.38 : 0);
            return [cos * d - sin * l, yy, sin * d + cos * l];
          }

          function folhaTri(a0: Vec, b0: Vec, c0: Vec, tinta: string): void {
            tri(a0, b0, c0, tinta);
            tri(c0, b0, a0, seca ? '#514730' : paleta[2]);
          }

          for (let j = 0; j < 4; j++) {
            const t0 = j / 4;
            const t1 = (j + 1) / 4;
            const m0 = ponto(t0, 0);
            const m1 = ponto(t1, 0);
            const e0 = ponto(t0, -1);
            const e1 = ponto(t1, -1);
            const d0 = ponto(t0, 1);
            const d1 = ponto(t1, 1);
            const c1 = seca ? '#887344' : paleta[0];
            const c2 = seca ? '#9a8350' : paleta[1];

            if (j > 0) {
              folhaTri(m0, e0, m1, c1);
              folhaTri(m0, m1, d0, c2);
            }
            if (j < 3) {
              folhaTri(e0, e1, m1, c1);
              folhaTri(d0, m1, d1, c2);
            }
          }
        }
      });
    });
  }

  vaso(-2.48, -1.36, 0.245, 0.332, 0.65, 160000, '#89604b', 17);
  vaso(2.35, -1.47, 0.249, 0.368, 0.69, 161000, '#626d68', 19);
  vaso(4.8, -2.36, 0.283, 0.405, 0.83, 162000, '#815b45', 18);
  vaso(-4.76, 1.73, 0.298, 0.445, 0.88, 163000, '#6a6256', 20);
  vaso(4.49, 1.73, 0.315, 0.421, 0.94, 164000, '#845943', 21);

  // Mesa dobrável de ripas, com ferragens articuladas.
  local(2.735, 0, -0.254, -0.315, () => {
    for (let i = 0; i < 7; i++) {
      tabua(0, 0.738, (i - 3) * 0.092,
        1.025, 0.032, 0.085,
        i % 3 === 0 ? '#c2ac91' : '#b29b80', 167000 + i * 4);
    }

    for (const lado of [-1, 1]) {
      const z = lado * 0.252;

      bloco(ferro, '#747b79', 0, 0.696, z,
        0.946, 0.046, 0.038);

      haste(ferro, '#8e9694', [-0.416, 0.039, z - 0.014],
        [0.346, 0.692, z - 0.014], 0.021, 8);
      haste(ferro, '#788487', [0.416, 0.039, z + 0.014],
        [-0.346, 0.692, z + 0.014], 0.021, 8);

      cilindro(ferro, '#a9a899', 0, 0.395, z,
        0.036, 0.036, 0.089, 10, H);
      cilindro(ferro, '#555f64', 0, 0.395, z + lado * 0.051,
        0.015, 0.015, 0.015, 6, H);

      for (const ponta of [-1, 1]) {
        bloco(fosco, borracha, ponta * 0.416, 0.025, z,
          0.089, 0.05, 0.061);
        bloco(ferro, grafite, ponta * 0.346, 0.681, z,
          0.079, 0.069, 0.073);
      }
    }

    for (const lado of [-1, 1]) {
      haste(ferro, '#6c797e', [lado * 0.318, 0.121, -0.252],
        [lado * 0.318, 0.121, 0.252], 0.014, 7);
      bloco(ferro, '#505c63', lado * 0.444, 0.708, 0,
        0.04, 0.027, 0.595);
    }

    // Garrafa de vidro verde, sem rótulo.
    local(-0.254, 0.76, -0.072, 0.16, () => {
      cilindro(fosco, '#32453b', 0, 0.014, 0,
        0.049, 0.046, 0.028, 12);

      perfil(garrafas, '#436b50', 0, 0, 0, [
        [0.038, 0.003], [0.05, 0.012], [0.052, 0.032],
        [0.052, 0.185], [0.048, 0.21], [0.03, 0.238],
        [0.021, 0.253], [0.019, 0.318], [0.023, 0.322],
        [0.023, 0.335], [0.016, 0.335], [0.016, 0.311]
      ], 14);

      cilindro(fosco, '#384b35', 0, 0.082, 0,
        0.045, 0.045, 0.122, 12);
      cilindro(ferro, '#9b8159', 0, 0.316, 0,
        0.022, 0.022, 0.012, 12, 0, 0, true);
      disco(fosco, '#1d2b27', 0, 0.327, 0, 0.014, 12);
    });

    function copo(x: number, z: number, cheio: boolean): void {
      local(x, 0.762, z, 0, () => {
        perfil(garrafas, '#a7babb', 0, 0, 0, [
          [0.029, 0.002], [0.036, 0.006], [0.038, 0.018],
          [0.044, 0.113], [0.044, 0.12], [0.039, 0.12],
          [0.039, 0.108], [0.032, 0.019]
        ], 12);

        cilindro(ferro, '#899995', 0, 0.007, 0,
          0.035, 0.033, 0.014, 12);
        anel(ferro, '#a2b0ac', 0, 0.124, 0,
          0.039, 0.044, 12, -H);

        if (cheio) {
          cilindro(fosco, '#865a37', 0, 0.04, 0,
            0.035, 0.032, 0.047, 12);
          disco(fosco, '#a47746', 0, 0.068, 0, 0.034, 12);

          bloco(garrafas, '#a8b4ae', -0.008, 0.072, 0.003,
            0.024, 0.023, 0.025, 0.17, 0.61, 0.23);
        }
      });
    }

    copo(0.064, 0.108, true);
    copo(0.275, -0.102, false);

    bloco(fosco, '#a39a80', 0.294, 0.761, 0.14,
      0.152, 0.009, 0.117, 0, 0.18);
    bloco(fosco, '#b4a98e', 0.289, 0.772, 0.135,
      0.146, 0.007, 0.109, 0, 0.115);
    bloco(fosco, '#807660', 0.289, 0.78, 0.166,
      0.139, 0.005, 0.009, 0, 0.115);

    cilindro(ferro, bronze, -0.085, 0.766, -0.174,
      0.021, 0.021, 0.016, 10);
    disco(fosco, '#665844', -0.085, 0.779, -0.174, 0.015, 10);
  });

  // Ralo assentado na região úmida.
  local(2.44, 0.007, 0.81, 0.094, () => {
    bloco(ferro, '#515e65', 0, 0.009, 0, 0.297, 0.018, 0.285);
    bloco(fosco, preto, 0, 0.022, 0, 0.255, 0.01, 0.245);

    for (let i = 0; i < 9; i++) {
      bloco(ferro, i % 3 === 0 ? '#768083' : '#89918e',
        (i - 4) * 0.027, 0.032, 0, 0.013, 0.017, 0.24);
    }

    for (const lado of [-1, 1]) {
      bloco(ferro, '#8a928f', lado * 0.134, 0.028, 0,
        0.022, 0.026, 0.285);
      bloco(ferro, '#8a928f', 0, 0.028, lado * 0.13,
        0.254, 0.026, 0.021);

      for (const ponta of [-1, 1]) {
        disco(ferro, '#494f50', lado * 0.133, 0.046,
          ponta * 0.118, 0.007, 6);
      }
    }
  });

  // Cabos de alimentação e conduítes flexíveis.
  tubo(fosco, '#242c36', [
    [-2.809, 0.365, -2.14], [-2.89, 0.229, -2.016],
    [-2.937, 0.034, -1.892], [-3.05, 0.023, -1.671],
    [-3.237, 0.023, -1.499], [-3.16, 0.024, -1.27],
    [-3.044, 0.025, -1.206], [-2.976, 0.024, -1.089],
    [-3.151, 0.025, -0.87], [-3.486, 0.026, -0.682],
    [-3.638, 0.238, -0.546]
  ], 0.012, 32, 5);

  tubo(fosco, '#333b42', [
    [2.946, 0.29, -2.092], [3.084, 0.158, -1.994],
    [3.136, 0.027, -1.85], [3.204, 0.024, -1.62],
    [3.529, 0.023, -1.506], [3.755, 0.021, -1.726],
    [3.828, 0.025, -2.112], [3.895, 0.174, -2.44]
  ], 0.014, 26, 6);

  tubo(fosco, '#202832', [
    [3.906, 0.21, -2.493], [3.981, 0.049, -2.346],
    [4.105, 0.026, -1.986], [4.075, 0.022, -1.514],
    [3.908, 0.023, -1.12], [3.795, 0.021, -0.765],
    [3.908, 0.024, -0.496], [4.278, 0.026, -0.417],
    [4.637, 0.024, -0.62], [4.986, 0.025, -0.518],
    [5.243, 0.193, -0.312]
  ], 0.011, 30, 5);

  tubo(ferro, '#65737a', [
    [2.986, 0.539, -2.135], [3.151, 0.524, -2.01],
    [3.294, 0.45, -1.939], [3.377, 0.18, -1.937],
    [3.448, 0.115, -2.114], [3.467, 0.112, -2.657],
    [3.454, 0.23, -2.99]
  ], 0.025, 20, 7);

  for (const [x, z] of [[-3.048, -1.677], [3.205, -1.618], [4.09, -1.51]]) {
    bloco(ferro, '#778084', x, 0.026, z,
      0.069, 0.049, 0.02, 0, 0.32);
  }

  // Varais laterais. O ponto mais interno fica fora do enquadramento das cabeças.
  function poste(x: number, z: number, h: number, base: number): void {
    const meio = (base + h) / 2;
    cilindro(ferro, '#515c64', x, meio, z,
      0.021, 0.028, h - base, 8);
    cilindro(ferro, '#8b8f89', x, h - 0.037, z,
      0.032, 0.032, 0.042, 8);
    cilindro(ferro, '#4e5962', x, h + 0.006, z,
      0.026, 0.033, 0.044, 8);

    bloco(ferro, '#59646b', x, base + 0.022, z,
      0.145, 0.044, 0.145);
    cilindro(ferro, '#737e83', x, base + 0.087, z,
      0.038, 0.055, 0.105, 8);
  }

  function cordao(
    a: Vec, b: Vec, flecha: number, quant: number, s: number
  ): void {
    const inicio = new THREE.Vector3(...a);
    const fim = new THREE.Vector3(...b);
    const controle = inicio.clone().lerp(fim, 0.5);
    controle.y -= flecha * 2;

    const curva = new THREE.QuadraticBezierCurve3(inicio, controle, fim);
    const cabo = new THREE.TubeGeometry(curva, 16, 0.008, 5, false);
    adiciona(fosco, cabo, '#272b31');

    for (let i = 0; i < quant; i++) {
      const k = s + i * 7;
      const t = (i + 0.57 + (rnd(k) - 0.5) * 0.14) / quant;
      const p = curva.getPoint(t);
      const pendente = 0.037 + rnd(k + 1) * 0.067;
      const dx = (rnd(k + 2) - 0.5) * 0.015;
      const dz = (rnd(k + 3) - 0.5) * 0.013;
      const x = p.x + dx;
      const z = p.z + dz;
      const y = p.y - pendente;
      const acesa = rnd(k + 4) > 0.19;

      haste(fosco, '#282c32', [p.x, p.y, p.z], [x, y, z], 0.005, 5);
      cilindro(ferro, '#524c41', x, y - 0.012, z,
        0.017, 0.021, 0.034, 7, 0, 0, true);
      cilindro(ferro, '#88744e', x, y - 0.031, z,
        0.02, 0.02, 0.011, 7, 0, 0, true);

      const escala = 0.88 + rnd(k + 5) * 0.19;
      const contorno: [number, number][] = [
        [0, -0.098], [0.019, -0.091], [0.029, -0.074],
        [0.027, -0.055], [0.015, -0.038], [0.014, -0.033]
      ];

      perfil(acesa ? lampadas : fosco,
        acesa ? '#c6a577' : '#857e6c', x, y, z,
        contorno.map(([r, yy]): [number, number] => [
          r * escala, (yy + 0.033) * escala - 0.033
        ]), 7);
    }
  }

  for (const lado of [-1, 1]) {
    const a: Vec = [lado * 1.864, lado < 0 ? 2.108 : 2.036, -3.129];
    const b: Vec = [lado * (lado < 0 ? 2.951 : 3.093),
      lado < 0 ? 2.267 : 2.213, -1.092];
    const c: Vec = [lado * 3.584, lado < 0 ? 2.327 : 2.295, 2.253];

    poste(a[0], a[2], a[1] + 0.038, 0.817);
    poste(b[0], b[2], b[1] + 0.038, 0.008);
    poste(c[0], c[2], c[1] + 0.038, 0.008);

    cordao(a, b, 0.385, 6, lado < 0 ? 172000 : 173000);
    cordao(b, c, 0.432, 8, lado < 0 ? 174000 : 175000);

    tubo(fosco, '#272e36', [
      [b[0], b[1] - 0.02, b[2]],
      [b[0] + lado * 0.032, 1.875, b[2] + 0.008],
      [b[0] + lado * 0.034, 0.994, b[2] + 0.005],
      [b[0] + lado * 0.03, 0.167, b[2]],
      [b[0] + lado * 0.112, 0.03, b[2] - 0.074],
      [b[0] + lado * 0.175, 0.024, b[2] - 0.36]
    ], 0.006, 12, 5);

    for (const y of [0.31, 1.16, 1.93]) {
      cilindro(ferro, '#787c75', b[0], y, b[2],
        0.034, 0.034, 0.015, 8, 0, 0, true);
    }
  }

  // Pequenos reparos de tinta e ferrugem nas ferragens.
  for (const [x, z, a] of [
    [2.4, -2.5, 1.3], [-2.335, -2.48, 1.065]
  ]) {
    const frente = z + (x > 0 ? 0.4 : 0.345);
    const y0 = x > 0 ? 0 : 0.093;

    for (let i = 0; i < 6; i++) {
      const s = 178000 + i * 5 + (x > 0 ? 100 : 0);
      const xx = x + (rnd(s) - 0.5) * a * 0.84;

      bloco(fosco, i % 3 === 0 ? ferrugem : '#626767',
        xx, y0 + 0.029, frente + 0.029,
        0.012 + rnd(s + 1) * 0.037, 0.006 + rnd(s + 2) * 0.012,
        0.006);
    }
  }

  // Uma malha por material, com atributos uniformes e sem índices.
  const nomes = [
    'Ferragens e máquinas',
    'Borracha, cerâmica e vegetação',
    'Madeira',
    'Alvenaria',
    'Tapete',
    'Umidade e contato',
    'Escorridos',
    'Vidro fumê',
    'Lâmpadas',
    'Porta de acesso',
    'Garrafa e copos'
  ];

  let triangulos = 0;

  for (let i = 0; i < lotes.length; i++) {
    const l = lotes[i];
    if (l.geometrias.length === 0) continue;

    const geometria = mergeGeometries(l.geometrias, false);

    if (!geometria) {
      throw new Error(`Falha ao unir a geometria do terraço: ${nomes[i]}`);
    }

    for (const g of l.geometrias) g.dispose();
    l.geometrias.length = 0;

    geometria.computeBoundingBox();
    geometria.computeBoundingSphere();

    triangulos += geometria.getAttribute('position').count / 3;

    const objeto = malha(geometria, l.material);
    objeto.name = nomes[i];
    objeto.castShadow = l.sombra;
    objeto.receiveShadow = l.recebe;

    if (l === sujeira || l === parede) objeto.renderOrder = 1;
    if (l === vidro) objeto.renderOrder = 2;
    if (l === garrafas) objeto.renderOrder = 3;

    raiz.add(objeto);
  }

  raiz.userData.triangulos = triangulos;
  raiz.userData.malhas = raiz.children.length;

  return raiz;
}
