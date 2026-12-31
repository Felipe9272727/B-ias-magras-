import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {caixa, cil, malha, pinta, rnd, Vec} from './base';

export function equipaSalao(): {
  palco: THREE.Group;
  fundo: THREE.Group;
  aplica: (t: number) => void;
} {
  const palco = new THREE.Group();
  const fundo = new THREE.Group();
  palco.name = 'Salão · palco';
  fundo.name = 'Salão · plateia';

  const PI = Math.PI;
  const TAU = 2 * PI;
  const origem: Vec = [0, 0, 0];
  const vertical = new THREE.Vector3(0, 1, 0);

  type Material = THREE.Material;
  type Lotes = Map<Material, THREE.BufferGeometry[]>;

  const lotesPalco: Lotes = new Map();
  const lotesFundo: Lotes = new Map();
  let lotes = lotesPalco;
  let matriz = new THREE.Matrix4();

  // Preenchimento frio muito discreto, sem acrescentar luzes à cena.
  function acabado(r: number, m: number, nivel: number) {
    const material = new THREE.MeshStandardMaterial({
      vertexColors: true,
      roughness: r,
      metalness: m,
      side: THREE.FrontSide,
    });

    material.onBeforeCompile = shader => {
      shader.uniforms.salaoAmbiente = {
        value: new THREE.Vector3(0.145, 0.205, 0.32)
          .multiplyScalar(nivel),
      };
      shader.fragmentShader =
        'uniform vec3 salaoAmbiente;\n' + shader.fragmentShader;
      shader.fragmentShader = shader.fragmentShader.replace(
        '#include <emissivemap_fragment>',
        `#include <emissivemap_fragment>
         totalEmissiveRadiance += vColor.rgb * salaoAmbiente;`,
      );
    };

    material.customProgramCacheKey = () => 'salao-ambiente-v1';
    return material;
  }

  const fosco = acabado(0.83, 0.035, 0.82);
  const metal = acabado(0.53, 0.38, 0.96);

  const sombraMapa = pinta(128, 128, c => {
    const h = c.createRadialGradient(64, 64, 0, 64, 64, 64);
    h.addColorStop(0, 'rgba(8,12,23,0.83)');
    h.addColorStop(0.33, 'rgba(8,12,23,0.64)');
    h.addColorStop(0.72, 'rgba(8,12,23,0.23)');
    h.addColorStop(1, 'rgba(8,12,23,0)');
    c.fillStyle = h;
    c.fillRect(0, 0, 128, 128);
  });

  const sombraMat = new THREE.MeshBasicMaterial({
    map: sombraMapa,
    transparent: true,
    depthWrite: false,
    opacity: 0.84,
    side: THREE.FrontSide,
  });

  const gradeMapa = pinta(256, 512, c => {
    c.fillStyle = '#303948';
    c.fillRect(0, 0, 256, 512);

    const circulo = (x: number, y: number, r: number, cor: string) => {
      c.beginPath();
      c.arc(x, y, r, 0, TAU);
      c.fillStyle = cor;
      c.fill();
    };

    circulo(128, 326, 108, '#222c3c');
    circulo(128, 326, 96, '#424b59');
    circulo(128, 326, 88, '#242e40');
    circulo(128, 326, 70, '#313b4b');
    circulo(128, 326, 35, '#1e2939');

    c.fillStyle = '#1d2737';
    c.beginPath();
    c.moveTo(32, 36);
    c.lineTo(224, 36);
    c.lineTo(201, 170);
    c.lineTo(55, 170);
    c.closePath();
    c.fill();
    c.fillStyle = '#374252';
    c.fillRect(77, 81, 102, 37);

    for (let y = 3; y < 512; y += 6) {
      for (let x = 3 + (y % 12 === 3 ? 3 : 0); x < 256; x += 6) {
        circulo(x, y, 1.85, 'rgba(12,19,29,0.72)');
      }
    }

    const v = c.createLinearGradient(0, 0, 256, 0);
    v.addColorStop(0, 'rgba(5,9,17,0.4)');
    v.addColorStop(0.46, 'rgba(100,117,143,0.08)');
    v.addColorStop(1, 'rgba(5,9,17,0.38)');
    c.fillStyle = v;
    c.fillRect(0, 0, 256, 512);
  });

  const gradeMat = new THREE.MeshStandardMaterial({
    map: gradeMapa,
    roughness: 0.83,
    metalness: 0.14,
    emissive: '#38465d',
    emissiveMap: gradeMapa,
    emissiveIntensity: 1.32,
  });

  const saidaMapa = pinta(512, 160, c => {
    c.fillStyle = '#123d39';
    c.fillRect(0, 0, 512, 160);
    c.strokeStyle = '#488275';
    c.lineWidth = 4;
    c.strokeRect(6, 6, 500, 148);

    c.fillStyle = '#8ab5a1';
    c.font = '800 86px Poppins';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('SAÍDA', 214, 85);

    c.lineWidth = 13;
    c.lineCap = 'square';
    c.strokeStyle = '#8ab5a1';
    c.beginPath();
    c.moveTo(396, 80);
    c.lineTo(468, 80);
    c.moveTo(439, 51);
    c.lineTo(468, 80);
    c.lineTo(439, 109);
    c.stroke();
  });

  const saidaMat = new THREE.MeshBasicMaterial({
    map: saidaMapa,
    color: '#82998f',
    toneMapped: true,
  });

  const monitorMapa = pinta(384, 224, c => {
    c.fillStyle = '#25384e';
    c.fillRect(0, 0, 384, 224);

    const h = c.createLinearGradient(0, 0, 0, 224);
    h.addColorStop(0, '#26384e');
    h.addColorStop(0.7, '#53647a');
    h.addColorStop(1, '#1a273a');
    c.fillStyle = h;
    c.fillRect(0, 0, 384, 224);

    c.fillStyle = '#203146';
    c.fillRect(49, 26, 286, 146);
    for (let y = 0; y < 4; y++) {
      for (let x = 0; x < 6; x++) {
        c.fillStyle = (x + y) % 2 ? '#40566a' : '#374d64';
        c.fillRect(64 + x * 45, 40 + y * 32, 23, 5);
      }
    }

    c.fillStyle = '#7b8691';
    c.beginPath();
    c.ellipse(192, 74, 19, 23, 0, 0, TAU);
    c.fill();
    c.fillStyle = '#172638';
    c.beginPath();
    c.ellipse(192, 124, 48, 35, 0, 0, TAU);
    c.fill();
    c.fillStyle = '#51464a';
    c.fillRect(142, 124, 100, 68);
    c.fillStyle = '#766365';
    c.fillRect(135, 120, 114, 7);

    c.strokeStyle = '#9eacb1';
    c.lineWidth = 2;
    for (const x of [26, 358]) {
      for (const y of [34, 190]) {
        c.beginPath();
        c.moveTo(x, y + (y < 100 ? 17 : -17));
        c.lineTo(x, y);
        c.lineTo(x + (x < 100 ? 23 : -23), y);
        c.stroke();
      }
    }

    c.fillStyle = '#b45b56';
    c.beginPath();
    c.arc(28, 16, 5, 0, TAU);
    c.fill();
    c.font = '700 13px "JetBrains Mono"';
    c.fillText('REC', 39, 21);
    c.fillStyle = '#9cabb1';
    c.fillText('25P', 313, 21);
    c.fillText('F4.0', 24, 214);
    c.fillText('1/50', 86, 214);

    for (let i = 0; i < 9; i++) {
      c.fillStyle = i < 6 ? '#71998c' : '#827c61';
      c.fillRect(337, 176 - i * 7, 6, 5);
      if (i < 7) c.fillRect(346, 176 - i * 7, 6, 5);
    }
  });

  const monitorMat = new THREE.MeshBasicMaterial({
    map: monitorMapa,
    color: '#8997a9',
    toneMapped: true,
  });

  const recs = Array.from({length: 3}, () =>
    new THREE.MeshBasicMaterial({
      color: '#b53135',
      toneMapped: true,
    }),
  );

  function local(p: Vec, r: Vec, desenha: () => void) {
    const anterior = matriz;
    const q = new THREE.Quaternion().setFromEuler(
      new THREE.Euler(r[0], r[1], r[2], 'YXZ'),
    );
    const m = new THREE.Matrix4().compose(
      new THREE.Vector3(...p),
      q,
      new THREE.Vector3(1, 1, 1),
    );
    matriz = anterior.clone().multiply(m);
    desenha();
    matriz = anterior;
  }

  function coloca(
    geo: THREE.BufferGeometry,
    cor: string,
    material: Material = fosco,
  ) {
    const g = geo.index ? geo.toNonIndexed() : geo;
    if (g !== geo) geo.dispose();

    g.applyMatrix4(matriz);

    if (!g.getAttribute('normal')) g.computeVertexNormals();

    const pos = g.getAttribute('position');
    const norm = g.getAttribute('normal');
    const cores = new Float32Array(pos.count * 3);
    const tinta = new THREE.Color(cor);
    const ilumina = material === fosco || material === metal;

    if (!g.getAttribute('uv')) {
      g.setAttribute(
        'uv',
        new THREE.BufferAttribute(new Float32Array(pos.count * 2), 2),
      );
    }

    for (let i = 0; i < pos.count; i++) {
      const k = ilumina
        ? 0.85
          + 0.12 * norm.getY(i)
          - 0.055 * norm.getX(i)
          - 0.025 * norm.getZ(i)
        : 1;

      cores[i * 3] = tinta.r * k;
      cores[i * 3 + 1] = tinta.g * k;
      cores[i * 3 + 2] = tinta.b * k;
    }

    g.setAttribute('color', new THREE.BufferAttribute(cores, 3));

    let lista = lotes.get(material);
    if (!lista) {
      lista = [];
      lotes.set(material, lista);
    }
    lista.push(g);
  }

  function bloco(
    p: Vec,
    d: Vec,
    cor: string,
    material: Material = fosco,
    r: Vec = origem,
  ) {
    local(p, r, () => coloca(caixa(...d), cor, material));
  }

  function redondo(
    p: Vec,
    d: Vec,
    raio: number,
    cor: string,
    material: Material = fosco,
  ) {
    local(p, origem, () => {
      coloca(new RoundedBoxGeometry(d[0], d[1], d[2], 1, raio), cor, material);
    });
  }

  function esfera(
    p: Vec,
    d: Vec,
    cor: string,
    material: Material = fosco,
    lados = 8,
    faixas = 5,
  ) {
    const g = new THREE.SphereGeometry(1, lados, faixas);
    g.scale(d[0], d[1], d[2]);
    g.translate(...p);
    coloca(g, cor, material);
  }

  function eixo(
    a: Vec,
    b: Vec,
    raio: number,
    cor: string,
    material: Material = metal,
    lados = 7,
    topo = raio,
    aberto = true,
  ) {
    const inicio = new THREE.Vector3(...a);
    const fim = new THREE.Vector3(...b);
    const vetor = fim.clone().sub(inicio);
    const comprimento = vetor.length();
    if (comprimento < 0.0001) return;

    const g = aberto
      ? new THREE.CylinderGeometry(topo, raio, comprimento, lados, 1, true)
      : cil(topo, raio, comprimento, lados);

    const q = new THREE.Quaternion().setFromUnitVectors(
      vertical,
      vetor.normalize(),
    );
    const p = inicio.add(fim).multiplyScalar(0.5);

    g.applyQuaternion(q);
    g.translate(p.x, p.y, p.z);
    coloca(g, cor, material);
  }

  function perfil(
    p: Vec,
    pontos: [number, number][],
    cor: string,
    material: Material = fosco,
    lados = 12,
  ) {
    const g = new THREE.LatheGeometry(
      pontos.map(([r, y]) => new THREE.Vector2(r, y)),
      lados,
    );
    g.translate(...p);
    coloca(g, cor, material);
  }

  function faces(
    pontos: number[],
    cor: string,
    material: Material = fosco,
  ) {
    if (!pontos.length) return;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pontos, 3));
    g.computeVertexNormals();
    coloca(g, cor, material);
  }

  function quad(
    destino: number[],
    a: Vec,
    b: Vec,
    c: Vec,
    d: Vec,
    doisLados = false,
  ) {
    destino.push(...a, ...b, ...c, ...a, ...c, ...d);
    if (doisLados) destino.push(...c, ...b, ...a, ...d, ...c, ...a);
  }

  function placa(
    p: Vec,
    largura: number,
    altura: number,
    material: Material,
    r: Vec = origem,
  ) {
    local(p, r, () => {
      coloca(new THREE.PlaneGeometry(largura, altura), '#ffffff', material);
    });
  }

  function sombra(
    x: number,
    y: number,
    z: number,
    largura: number,
    profundidade: number,
    angulo = 0,
  ) {
    local([x, y, z], [0, angulo, 0], () => {
      placa(origem, largura, profundidade, sombraMat, [-PI / 2, 0, 0]);
    });
  }

  function fio(
    pontos: Vec[],
    raio = 0.009,
    cor = '#252c38',
    segmentos = 16,
  ) {
    const caminho = new THREE.CatmullRomCurve3(
      pontos.map(p => new THREE.Vector3(...p)),
    );
    coloca(
      new THREE.TubeGeometry(caminho, segmentos, raio, 5, false),
      cor,
      fosco,
    );
  }

  function fechaLotes(destino: THREE.Group, conjuntos: Lotes) {
    conjuntos.forEach((lista, material) => {
      const geometria = mergeGeometries(lista, false);
      if (!geometria) {
        throw new Error('Falha ao reunir as geometrias do salão.');
      }

      geometria.computeBoundingSphere();
      const objeto = malha(geometria, material);
      objeto.castShadow = material === fosco || material === metal;
      objeto.receiveShadow = objeto.castShadow;
      objeto.name =
        material === fosco ? 'Superfícies foscas' :
        material === metal ? 'Ferragens' :
        material === sombraMat ? 'Sombras de contato' :
        material === monitorMat ? 'Visores' :
        material === saidaMat ? 'Saída' :
        material === gradeMat ? 'Grades acústicas' : 'REC';

      if (material === sombraMat) objeto.renderOrder = 1;
      destino.add(objeto);
      for (const g of lista) g.dispose();
    });
  }

  // Tablado e rodapés do palco.
  bloco([0, 0.008, -0.285], [10.76, 0.016, 2.47], '#433940');
  bloco([0, 0.012, 0.956], [10.78, 0.024, 0.025], '#756151', metal);
  bloco([0, 0.021, 0.904], [10.69, 0.009, 0.018], '#967d5c', metal);

  for (const s of [-1, 1]) {
    bloco([s * 3.54, 0.056, -0.33], [3.68, 0.08, 2.31], '#39343b');
    bloco([s * 3.54, 0.061, 0.833], [3.68, 0.075, 0.024], '#594b47');
    bloco([s * 3.54, 0.078, 0.849], [3.68, 0.013, 0.014], '#ab8b62', metal);
    bloco([s * 3.54, 0.031, 0.85], [3.68, 0.012, 0.015], '#272d39');
    bloco([s * 1.714, 0.065, -0.33], [0.025, 0.063, 2.31], '#806b58', metal);

    for (let i = 0; i < 5; i++) {
      bloco(
        [s * (2.05 + i * 0.72), 0.1, -0.32],
        [0.009, 0.008, 2.25],
        '#292d36',
      );
    }
  }

  sombra(0, 0.022, 0.52, 1.36, 0.88);

  // Ripas de diferentes profundidades sobre feltro acústico.
  const madeiras = ['#77574a', '#674f49', '#856453', '#71554b', '#604b48'];

  for (const s of [-1, 1]) {
    bloco([s * 4.345, 2.21, -1.548], [3.08, 4.22, 0.125], '#222d3e');

    for (let i = 0; i < 22; i++) {
      const n = i + (s > 0 ? 71 : 11);
      const x = s * (2.883 + i * 0.139);
      const cor = madeiras[Math.floor(rnd(n * 2.71) * madeiras.length)];
      const z = -1.422 + rnd(n * 7.13) * 0.027;
      const w = 0.088 + rnd(n * 3.74) * 0.014;

      bloco([x, 2.205, z], [w, 4.185, 0.105], cor);
      bloco(
        [x - 0.5 * w + 0.009, 2.205, z + 0.057],
        [0.012, 4.185, 0.009],
        '#927363',
      );

      if (i % 4 === 1) {
        bloco(
          [x + 0.018, 1.36 + rnd(n) * 0.6, z + 0.058],
          [0.007, 1.25, 0.009],
          '#513f3e',
        );
      }
    }

    for (const y of [0.16, 3.45, 4.315]) {
      bloco([s * 4.345, y, -1.336], [3.12, 0.055, 0.072], '#5e626b', metal);
    }
    bloco([s * 2.79, 2.21, -1.348], [0.056, 4.25, 0.12], '#8c775e', metal);
    bloco([s * 5.91, 2.21, -1.365], [0.07, 4.25, 0.12], '#545b69', metal);
  }

  // Bandeirolas de tecido com barra costurada.
  function bandeira(s: number) {
    const x = s * 3.015;
    const z = -0.69;

    local([x, 0.096, z], [0, -s * 0.12, 0], () => {
      sombra(0, 0.006, 0, 0.63, 0.48);

      perfil(origem, [
        [0, 0.005], [0.194, 0.005], [0.194, 0.031],
        [0.17, 0.049], [0.083, 0.061], [0.05, 0.095], [0, 0.095],
      ], '#716759', metal, 14);

      eixo([0, 0.058, 0], [0, 3.12, 0], 0.017, '#a18b68', metal, 10);
      eixo([0, 0.07, 0], [0, 0.24, 0], 0.031, '#73634f', metal, 10);
      esfera([0, 3.15, 0], [0.044, 0.063, 0.044], '#aa9067', metal);
      eixo([0, 3.026, 0], [s * 0.61, 3.026, 0], 0.012, '#a68c67', metal, 8, 0.012, false);

      const tecido: number[] = [];
      const costura: number[] = [];

      const ponto = (u: number, v: number): Vec => {
        const prega = Math.sin(u * TAU * 2.45 + v * 0.66);
        const onda = Math.sin(u * PI) * Math.sin(v * PI * 0.85);
        return [
          s * (0.034 + u * 0.543 + 0.023 * v * prega),
          2.998 - v * (2.21 + 0.16 * (1 - Math.abs(2 * u - 1))),
          0.045 + prega * (0.027 + v * 0.041) + onda * 0.052,
        ];
      };

      const cortes = [0, 0.025, 0.3, 0.65, 0.965, 1];
      for (let i = 0; i < 12; i++) {
        const u = i / 12;
        const w = (i + 1) / 12;
        for (let j = 0; j < cortes.length - 1; j++) {
          const a = cortes[j];
          const b = cortes[j + 1];
          quad(
            j === 0 || j === 4 || i === 11 ? costura : tecido,
            ponto(u, a), ponto(w, a), ponto(w, b), ponto(u, b), true,
          );
        }
      }

      faces(tecido, s < 0 ? '#354b65' : '#394d60');
      faces(costura, '#9b825f');

      for (const u of [0.08, 0.46, 0.84]) {
        const a = ponto(u, 0);
        eixo(
          [a[0], 3.035, 0], [a[0], 2.965, a[2]],
          0.013, '#856e51', metal, 6,
        );
      }
    });
  }

  bandeira(-1);
  bandeira(1);

  // Folhas arqueadas, com nervura central e duas faces.
  function vaso(s: number) {
    local([s * 3.89, 0.096, 0.265], [0, s * 0.24, 0], () => {
      sombra(0, 0.006, 0, 0.85, 0.69);

      perfil(origem, [
        [0, 0.007], [0.15, 0.007], [0.167, 0.023],
        [0.18, 0.075], [0.228, 0.409], [0.24, 0.43],
        [0.24, 0.463], [0.217, 0.47], [0.209, 0.436],
      ], '#575966', fosco, 16);

      perfil(origem, [
        [0.18, 0.074], [0.183, 0.083],
        [0.187, 0.105], [0.183, 0.111],
      ], '#947c60', metal, 16);

      eixo([0, 0.417, 0], [0, 0.437, 0], 0.211, '#403b39', fosco, 14, 0.211, false);

      const verdes = ['#456457', '#39584f', '#55735d', '#657c60', '#3a5956'];

      for (let i = 0; i < 18; i++) {
        const n = 100 + i * 7.41 + (s > 0 ? 51 : 0);
        const a = i * 2.39996 + rnd(n) * 0.23;
        const dx = Math.cos(a);
        const dz = Math.sin(a);
        const alto = 0.47 + rnd(n + 1) * 0.62;
        const fora = 0.13 + rnd(n + 2) * 0.29;
        const largura = 0.036 + rnd(n + 3) * 0.048;
        const queda = 0.15 + rnd(n + 4) * 0.28;
        const ladoA: number[] = [];
        const ladoB: number[] = [];

        const ponto = (u: number, lado: number): Vec => {
          const d = 0.028 + fora * u * u;
          const w = largura * Math.pow(Math.sin(PI * u), 0.74);
          const curva = 0.032 * Math.sin(u * PI) * Math.sin(a);
          return [
            dx * d - dz * (w * lado + curva),
            0.43 + alto * u - queda * u * u * u - Math.abs(lado) * w * 0.27,
            dz * d + dx * (w * lado + curva),
          ];
        };

        for (let j = 0; j < 5; j++) {
          const u = j / 5;
          const v = (j + 1) / 5;
          quad(ladoA, ponto(u, -1), ponto(u, 0), ponto(v, 0), ponto(v, -1), true);
          quad(ladoB, ponto(u, 0), ponto(u, 1), ponto(v, 1), ponto(v, 0), true);
        }

        faces(ladoA, verdes[i % verdes.length]);
        faces(ladoB, verdes[(i + 2) % verdes.length]);
      }
    });
  }

  vaso(-1);
  vaso(1);

  // Caixas acústicas em pedestais telescópicos.
  function caixaSom(s: number) {
    local([s * 4.92, 0.096, -0.02], [0, -s * 0.29, 0], () => {
      sombra(0, 0.006, 0, 1.12, 0.89);

      eixo([0, 0.074, 0], [0, 1.54, 0], 0.023, '#68717c', metal, 9);
      eixo([0, 0.2, 0], [0, 0.84, 0], 0.032, '#36404e', metal, 9);
      eixo([0, 0.77, 0], [0, 0.865, 0], 0.045, '#293443', metal, 9, 0.045, false);
      eixo([0, 0.816, 0], [0.075, 0.816, 0], 0.014, '#8a8c8c', metal, 6, 0.019, false);

      for (let j = 0; j < 3; j++) {
        const a = j * TAU / 3 + 0.35;
        const x = Math.cos(a) * 0.411;
        const z = Math.sin(a) * 0.411;
        eixo([0, 0.44, 0], [x, 0.035, z], 0.019, '#535e6d', metal, 7);
        eixo([0, 0.155, 0], [x * 0.72, 0.145, z * 0.72], 0.011, '#616b78', metal, 6);
        eixo([x * 0.91, 0.069, z * 0.91], [x, 0.022, z], 0.025, '#252e3a', fosco, 7, 0.027, false);
      }

      redondo([0, 1.658, 0], [0.456, 0.756, 0.396], 0.054, '#303a4b');
      bloco([0, 1.658, 0.195], [0.404, 0.694, 0.031], '#202b3b');
      placa([0, 1.658, 0.216], 0.381, 0.666, gradeMat);

      for (const lado of [-1, 1]) {
        bloco([lado * 0.207, 1.66, 0.188], [0.022, 0.654, 0.047], '#46505e', metal);
        bloco([lado * 0.226, 1.705, -0.018], [0.015, 0.185, 0.1], '#1e2937');
        bloco([lado * 0.236, 1.705, -0.018], [0.012, 0.122, 0.026], '#525c66', metal);
        for (const y of [1.355, 1.965]) {
          eixo(
            [lado * 0.176, y, 0.209], [lado * 0.176, y, 0.224],
            0.007, '#92918a', metal, 6, 0.007, false,
          );
        }
      }

      bloco([0, 1.346, 0.223], [0.068, 0.017, 0.009], '#777b7c', metal);
      fio([
        [0.08, 1.48, -0.204], [0.074, 1.15, -0.212],
        [0.032, 0.71, -0.095], [0.034, 0.19, -0.088],
        [0.13, 0.018, -0.19], [0.38, 0.013, -0.29],
      ], 0.009, '#252e3a', 13);
    });
  }

  caixaSom(-1);
  caixaSom(1);

  // Treliça triangular suspensa.
  const trelica = '#747e8c';
  const inicioTrave = -5.62;
  const passoTrave = 11.24 / 24;

  for (const [y, z] of [
    [4.215, -0.855], [4.215, -0.455], [4.558, -0.655],
  ]) {
    eixo([inicioTrave, y, z], [-inicioTrave, y, z], 0.028, trelica, metal, 9, 0.028, false);
  }

  for (let i = 0; i < 24; i++) {
    const a = inicioTrave + i * passoTrave;
    const b = a + passoTrave;
    const par = i % 2 === 0;

    for (const z of [-0.855, -0.455]) {
      eixo(
        [par ? a : b, 4.215, z],
        [par ? b : a, 4.558, -0.655],
        0.013, '#636f80', metal, 6,
      );
    }

    eixo(
      [a, 4.215, par ? -0.855 : -0.455],
      [b, 4.215, par ? -0.455 : -0.855],
      0.012, '#626d7d', metal, 6,
    );
  }

  for (const x of [-5.28, -2.25, 2.25, 5.28]) {
    eixo([x, 4.548, -0.655], [x, 4.99, -0.655], 0.008, '#687583', metal, 6);
    bloco([x, 4.558, -0.655], [0.092, 0.068, 0.085], '#515d6c', metal);
  }

  function refletor(x: number, i: number) {
    const y = 3.894 + (i % 2) * 0.045;
    const yaw = -x * 0.104;

    bloco([x, 4.19, -0.46], [0.096, 0.092, 0.083], '#45515f', metal);
    eixo([x, 4.19, -0.46], [x, 4.087, -0.46], 0.018, '#85909a', metal, 7);

    local([x, y, -0.46], [0, yaw, 0], () => {
      bloco([0, 0.197, 0], [0.363, 0.026, 0.045], '#535f6d', metal);
      for (const lado of [-1, 1]) {
        bloco([lado * 0.17, 0.098, 0], [0.023, 0.215, 0.045], '#505c6c', metal);
        eixo([lado * 0.144, 0, 0], [lado * 0.197, 0, 0], 0.029, '#828b91', metal, 8, 0.029, false);
      }

      local(origem, [0.82 + (i % 3) * 0.09, 0, 0], () => {
        eixo([0, 0, -0.191], [0, 0, 0.12], 0.108, '#344251', metal, 12, 0.145, false);
        eixo([0, 0, -0.199], [0, 0, -0.167], 0.116, '#252f40', metal, 12);
        eixo([0, 0, 0.105], [0, 0, 0.17], 0.152, '#697480', metal, 12);
        eixo([0, 0, 0.136], [0, 0, 0.174], 0.133, '#414e5c', metal, 12, 0.133, false);
        eixo([0, 0, 0.173], [0, 0, 0.182], 0.112, '#999485', fosco, 12, 0.112, false);

        for (let j = 0; j < 4; j++) {
          local(origem, [0, 0, j * PI / 2], () => {
            const aletas: number[] = [];
            quad(
              aletas,
              [-0.108, 0.127, 0.158],
              [0.108, 0.127, 0.158],
              [0.14, 0.229, 0.319],
              [-0.14, 0.229, 0.319],
              true,
            );
            faces(aletas, '#35414f', metal);
            eixo([-0.111, 0.13, 0.158], [0.111, 0.13, 0.158], 0.009, '#76818a', metal, 5);
          });
        }
      });
    });
  }

  [-4.72, -2.91, -1.05, 1.05, 2.91, 4.72].forEach(refletor);

  // Fiação presa ao piso com fita de tecido.
  for (const s of [-1, 1]) {
    fio([
      [s * 5.22, 0.111, -0.37],
      [s * 5.29, 0.109, -0.77],
      [s * 4.69, 0.11, -1.03],
      [s * 3.57, 0.109, -1.07],
      [s * 2.66, 0.109, -0.97],
      [s * 1.79, 0.108, -0.89],
      [s * 1.65, 0.031, -0.88],
      [s * 1.17, 0.028, -0.71],
      [s * 0.63, 0.028, -0.58],
    ], 0.009, '#212b37', 27);

    for (const x of [2.19, 3.52, 4.54]) {
      bloco(
        [s * x, 0.121, x < 3 ? -0.952 : -1.055],
        [0.078, 0.008, 0.172],
        '#555963', fosco, [0, s * 0.13, 0],
      );
    }
  }

  fio([
    [0.62, 0.028, -0.58], [0.83, 0.03, -0.28],
    [0.76, 0.03, 0.12], [0.57, 0.029, 0.39],
    [0.375, 0.028, 0.447],
  ], 0.008, '#2b303c', 14);
  bloco([0.79, 0.04, 0.018], [0.158, 0.008, 0.063], '#686369', fosco, [0, 0.19, 0]);

  fechaLotes(palco, lotesPalco);
  lotes = lotesFundo;

  // Fechamento do salão e continuação do piso existente.
  bloco([0, -0.055, 7.32], [12.8, 0.1, 0.64], '#423a43');
  for (const s of [-1, 1]) {
    bloco([s * 6.2, -0.055, 1.99], [0.4, 0.1, 10.02], '#393642');
    bloco([s * 6.435, 2.5, 2.95], [0.09, 5, 9.39], '#303b50');
  }

  bloco([0, 2.5, 7.665], [12.94, 5, 0.13], '#2b374d');
  bloco([0, 5.065, 2.94], [12.94, 0.13, 9.5], '#303c51');

  // Painéis acústicos com friso, embasamento e juntas rebaixadas.
  function painelParede(largura: number, seed: number) {
    const tecidos = ['#46536a', '#414e64', '#3a485e', '#475268'];
    const cor = tecidos[Math.floor(rnd(seed) * tecidos.length)];

    bloco([0, 2.52, 0.022], [largura - 0.04, 3.63, 0.041], '#263449');
    bloco([0, 2.51, 0.061], [largura - 0.083, 3.515, 0.049], cor);
    bloco([0, 0.435, 0.055], [largura - 0.032, 0.678, 0.07], '#343e51');
    bloco([0, 0.827, 0.097], [largura - 0.017, 0.047, 0.061], '#69707c', metal);
    bloco([0, 0.085, 0.097], [largura, 0.16, 0.087], '#242f41');

    for (const lado of [-1, 1]) {
      bloco(
        [lado * (largura / 2 - 0.048), 2.51, 0.092],
        [0.021, 3.51, 0.026],
        '#566479', metal,
      );
    }

    if (seed % 3 === 0) {
      for (let j = -1; j <= 1; j++) {
        bloco([j * 0.082, 2.55, 0.093], [0.014, 3.26, 0.014], '#344359');
      }
    }
  }

  for (const s of [-1, 1]) {
    for (let i = 0; i < 5; i++) {
      local(
        [s * (1.54 + i * 1.075), 0, 7.595],
        [0, PI, 0],
        () => painelParede(1.075, 30 + i + (s > 0 ? 10 : 0)),
      );
    }

    for (let i = 0; i < 8; i++) {
      local(
        [s * 6.387, 0, -1.108 + i * 1.149],
        [0, -s * PI / 2, 0],
        () => painelParede(1.149, 61 + i + (s > 0 ? 14 : 0)),
      );
    }

    bloco([s * 6.29, 4.541, 2.95], [0.182, 0.19, 9.31], '#4c596e');
    bloco([s * 6.18, 4.462, 2.95], [0.056, 0.047, 9.31], '#667183', metal);
    bloco([s * 6.226, 2.35, 7.407], [0.224, 4.7, 0.212], '#3c4b61');
  }

  bloco([0, 4.543, 7.46], [12.51, 0.19, 0.182], '#4c596e');
  bloco([0, 4.463, 7.354], [12.51, 0.045, 0.044], '#687388', metal);

  // Porta corta-fogo com duas folhas e barras antipânico.
  local([0, 0, 7.582], [0, PI, 0], () => {
    bloco([0, 1.251, 0.072], [2.107, 2.502, 0.137], '#192739');
    bloco([0, 2.451, 0.159], [2.165, 0.094, 0.104], '#667184', metal);
    bloco([0, 0.017, 0.173], [2.1, 0.034, 0.27], '#646c76', metal);

    for (const s of [-1, 1]) {
      const x = s * 0.49;
      bloco([x, 1.218, 0.148], [0.954, 2.371, 0.083], '#405267');
      bloco([x, 0.336, 0.197], [0.902, 0.532, 0.019], '#36465a');
      bloco([x, 0.15, 0.214], [0.892, 0.206, 0.018], '#687383', metal);

      bloco([s * 1.012, 1.22, 0.178], [0.084, 2.444, 0.121], '#6b7686', metal);
      bloco([s * 0.025, 1.224, 0.201], [0.025, 2.358, 0.023], '#78808a', metal);

      const janela = s * 0.61;
      bloco([janela, 1.729, 0.206], [0.205, 0.792, 0.033], '#74808e', metal);
      bloco([janela, 1.729, 0.231], [0.163, 0.746, 0.02], '#20354b');
      bloco([janela - 0.046, 1.729, 0.245], [0.023, 0.709, 0.01], '#486276');

      for (const a of [-1, 1]) {
        bloco([x + a * 0.343, 1.026, 0.238], [0.072, 0.153, 0.079], '#4c5a6b', metal);
      }
      bloco([x, 1.035, 0.283], [0.741, 0.069, 0.044], '#939598', metal);
      bloco([x, 1.008, 0.311], [0.649, 0.016, 0.014], '#545f6e', metal);

      for (const y of [0.32, 1.17, 2.147]) {
        eixo(
          [s * 0.962, y - 0.056, 0.219],
          [s * 0.962, y + 0.056, 0.219],
          0.019, '#89919b', metal, 7, 0.019, false,
        );
      }

      bloco([s * 0.703, 2.293, 0.224], [0.264, 0.076, 0.064], '#77818d', metal);
      eixo(
        [s * 0.69, 2.309, 0.265],
        [s * 0.41, 2.401, 0.25],
        0.012, '#88909b', metal, 6,
      );
    }

    bloco([0, 3.485, 0.062], [2.072, 1.779, 0.087], '#3a495e');
    bloco([0, 2.823, 0.152], [0.924, 0.322, 0.105], '#243e45', metal);
    placa([0, 2.823, 0.211], 0.866, 0.265, saidaMat);
    bloco([0, 2.628, 0.113], [0.784, 0.036, 0.048], '#365959', metal);
  });

  // Forro modular e difusores apagados.
  for (let i = 0; i <= 10; i++) {
    bloco([-6.15 + i * 1.23, 4.971, 2.965], [0.025, 0.048, 9.3], '#4c5a70', metal);
  }
  for (let i = 0; i <= 8; i++) {
    bloco([0, 4.969, -1.59 + i * 1.142], [12.51, 0.052, 0.025], '#4c5a70', metal);
  }

  for (const x of [-3.69, 0, 3.69]) {
    for (const z of [0.126, 3.552, 6.976]) {
      bloco([x, 4.913, z], [1.57, 0.108, 0.54], '#263549', metal);
      bloco([x, 4.864, z], [1.49, 0.043, 0.464], '#687584');

      for (let i = -3; i <= 3; i++) {
        bloco([x + i * 0.198, 4.835, z], [0.017, 0.031, 0.456], '#45536a', metal);
      }

      for (const s of [-1, 1]) {
        bloco([x, 4.834, z + s * 0.231], [1.51, 0.033, 0.019], '#566276', metal);
      }
    }
  }

  // Assento de cantos arredondados, com borda prensada.
  function assento(cor: string) {
    const contorno: [number, number][] = [
      [-0.164, -0.205], [0.164, -0.205],
      [0.213, -0.157], [0.213, 0.157],
      [0.17, 0.194], [-0.17, 0.194],
      [-0.213, 0.157], [-0.213, -0.157],
    ];

    const anel = (escala: number, y: number): Vec[] =>
      contorno.map(([x, z]) => [x * escala, y + z * 0.025, z * escala]);

    const baixo = anel(0.95, 0.419);
    const meio = anel(1, 0.441);
    const alto = anel(0.94, 0.467);
    const lateral: number[] = [];
    const tampo: number[] = [];

    for (let i = 0; i < 8; i++) {
      const j = (i + 1) % 8;
      quad(lateral, baixo[i], meio[i], meio[j], baixo[j]);
      quad(tampo, meio[i], alto[i], alto[j], meio[j]);
      tampo.push(0, 0.463, 0, ...alto[j], ...alto[i]);
      lateral.push(0, 0.419, 0, ...baixo[i], ...baixo[j]);
    }

    faces(lateral, '#2b384c');
    faces(tampo, cor);
  }

  function encosto(cor: string) {
    const frente: number[] = [];
    const borda: number[] = [];

    const ponto = (u: number, alto: boolean, verso: boolean): Vec => {
      const x = u * (alto ? 0.21 : 0.204);
      const y = (alto ? 0.862 : 0.654) - (alto ? 0.025 : 0.008) * u * u;
      const z = 0.219 + (alto ? 0.041 : 0) - 0.039 * u * u + (verso ? 0.031 : 0);
      return [x, y, z];
    };

    for (let i = 0; i < 4; i++) {
      const u = i * 0.5 - 1;
      const v = u + 0.5;
      const a = ponto(u, false, false);
      const b = ponto(u, true, false);
      const c = ponto(v, true, false);
      const d = ponto(v, false, false);
      const e = ponto(u, false, true);
      const f = ponto(u, true, true);
      const g = ponto(v, true, true);
      const h = ponto(v, false, true);

      quad(frente, a, b, c, d);
      quad(borda, e, h, g, f);
      quad(borda, b, f, g, c);
      quad(borda, a, d, h, e);
      if (i === 0) quad(borda, a, e, f, b);
      if (i === 3) quad(borda, d, c, g, h);
    }

    faces(frente, cor);
    faces(borda, '#354359');
  }

  function caderno(seed: number) {
    local(
      [-0.021, 0.478, -0.018],
      [0, (rnd(seed) - 0.5) * 0.6, 0],
      () => {
        bloco([0, 0.003, 0], [0.181, 0.016, 0.245], '#665244');
        bloco([0.004, 0.015, 0], [0.169, 0.012, 0.232], '#aaa493');
        bloco([-0.08, 0.023, 0], [0.012, 0.009, 0.236], '#74777a', metal);

        for (let i = 0; i < 5; i++) {
          bloco([0.008, 0.025, -0.069 + i * 0.029], [0.125, 0.004, 0.004], '#767f84');
        }

        eixo(
          [0.058, 0.034, -0.092], [0.085, 0.034, 0.065],
          0.006, '#38526a', metal, 6, 0.006, false,
        );
        eixo(
          [0.085, 0.034, 0.065], [0.089, 0.034, 0.087],
          0.006, '#99958b', metal, 6, 0.001, false,
        );
      },
    );
  }

  function bolsa(seed: number) {
    local(
      [0.006, 0.469, 0.012],
      [0, (rnd(seed) - 0.5) * 0.39, -0.045],
      () => {
        redondo([0, 0.119, 0], [0.322, 0.239, 0.152], 0.038, '#56464a');
        bloco([0, 0.148, -0.078], [0.29, 0.115, 0.027], '#67534c');
        bloco([0, 0.189, -0.096], [0.266, 0.018, 0.012], '#8d725c');
        bloco([0, 0.128, -0.101], [0.038, 0.058, 0.016], '#9a805f', metal);

        for (const z of [-0.047, 0.047]) {
          fio([
            [-0.099, 0.218, z],
            [-0.086, 0.318, z],
            [0, 0.349, z],
            [0.086, 0.318, z],
            [0.099, 0.218, z],
          ], 0.009, '#493e43', 8);
        }
      },
    );
  }

  function cadeira(x: number, z: number, seed: number, acessorio: number) {
    const angulo = (rnd(seed * 3.71) - 0.5) * 0.121;
    const px = x + (rnd(seed * 2.13) - 0.5) * 0.043;
    const pz = z + (rnd(seed * 1.57) - 0.5) * 0.065;
    const tecidos = ['#465974', '#43556e', '#394d68', '#4b5b71'];
    const cor = tecidos[Math.floor(rnd(seed * 6.1) * tecidos.length)];

    local([px, 0, pz], [0, angulo, 0], () => {
      sombra(0, 0.005, 0.01, 0.771, 0.741);

      assento(cor);
      encosto(cor);

      for (const s of [-1, 1]) {
        const a = s * 0.218;
        const b = s * 0.199;

        eixo([a, 0.027, -0.208], [a, 0.45, 0.064], 0.013, '#737f8c', metal, 6);
        eixo([a, 0.45, 0.064], [a, 0.819, 0.233], 0.013, '#7d8792', metal, 6);
        eixo([b, 0.026, 0.223], [b, 0.437, -0.159], 0.013, '#646f80', metal, 6);

        eixo(
          [a, 0.012, -0.218], [a, 0.069, -0.182],
          0.018, '#293442', fosco, 6, 0.017, false,
        );
        eixo(
          [b, 0.012, 0.237], [b, 0.065, 0.186],
          0.018, '#293442', fosco, 6, 0.017, false,
        );
        eixo(
          [s * 0.192, 0.287, -0.04], [s * 0.238, 0.287, -0.04],
          0.018, '#899098', metal, 6, 0.018, false,
        );

        eixo(
          [a, 0.431, 0.128], [a, 0.423, -0.158],
          0.009, '#59687b', metal, 5,
        );
      }

      eixo([-0.214, 0.154, -0.126], [0.214, 0.154, -0.126], 0.011, '#677586', metal, 6);
      eixo([-0.198, 0.14, 0.118], [0.198, 0.14, 0.118], 0.011, '#596879', metal, 6);

      if (acessorio === 1) caderno(seed);
      if (acessorio === 2) bolsa(seed);
    });
  }

  // As duas clareiras laterais acomodam os tripés e os operadores.
  for (let fila = 0; fila < 4; fila++) {
    for (const s of [-1, 1]) {
      for (let coluna = 0; coluna < 7; coluna++) {
        const x = s * (0.99 + coluna * 0.61);
        const z = 4.2 + fila * 0.821;

        if (fila <= 1 && (coluna === 2 || coluna === 3)) continue;
        if (fila === 1 && coluna === 4) continue;
        if (s < 0 && fila >= 2 && (coluna === 4 || coluna === 5)) continue;
        if (s < 0 && fila === 0 && coluna === 6) continue;

        const id = fila * 14 + (s > 0 ? 7 : 0) + coluna;
        const livro = [0, 8, 19, 27, 30, 43, 53].includes(id);
        const bagagem = [5, 15, 38, 49].includes(id);
        cadeira(x, z, 251 + id, livro ? 1 : bagagem ? 2 : 0);
      }
    }
  }

  // Câmeras com cabeça fluida, óptica, para-sol e retorno articulado.
  function cameraTV(x: number, z: number, altura: number, indice: number) {
    const yaw = PI + Math.atan2(x, z);
    const s = x > 0 ? 1 : -1;

    local([x, 0, z], [0, yaw, 0], () => {
      sombra(0, 0.006, 0, 1.36, 1.19);

      const topo = altura - 0.241;
      for (let i = 0; i < 3; i++) {
        const a = i * TAU / 3 + 0.52;
        const dx = Math.cos(a);
        const dz = Math.sin(a);
        const pe: Vec = [dx * 0.504, 0.026, dz * 0.504];
        const junta: Vec = [dx * 0.288, topo * 0.493, dz * 0.288];
        const inicio: Vec = [dx * 0.078, topo, dz * 0.078];

        eixo(inicio, junta, 0.025, '#586777', metal, 7, 0.021);
        eixo(junta, pe, 0.016, '#89939d', metal, 7, 0.013);

        eixo(
          [inicio[0] - dz * 0.033, topo - 0.025, inicio[2] + dx * 0.033],
          [junta[0] - dz * 0.033, junta[1], junta[2] + dx * 0.033],
          0.011, '#465465', metal, 6,
        );

        eixo(
          [junta[0] * 0.948, junta[1] + 0.044, junta[2] * 0.948],
          [junta[0] * 1.05, junta[1] - 0.044, junta[2] * 1.05],
          0.031, '#303e50', metal, 7, 0.031, false,
        );

        eixo(
          [dx * 0.481, 0.084, dz * 0.481],
          pe, 0.022, '#232e3d', fosco, 7, 0.027, false,
        );

        eixo(
          [0, 0.414, 0], [dx * 0.402, 0.338, dz * 0.402],
          0.011, '#677687', metal, 6,
        );

        sombra(pe[0], 0.007, pe[2], 0.159, 0.135);
      }

      eixo([0, 0.379, 0], [0, 0.445, 0], 0.046, '#465567', metal, 8, 0.046, false);
      eixo([0, topo - 0.052, 0], [0, topo + 0.025, 0], 0.107, '#303d4e', metal, 10, 0.116, false);
      eixo([0, topo + 0.025, 0], [0, topo + 0.058, 0], 0.087, '#7c8791', metal, 10, 0.087, false);
      bloco([0, topo + 0.096, 0], [0.181, 0.091, 0.224], '#3c495a', metal);
      bloco([0, topo + 0.15, 0], [0.208, 0.027, 0.312], '#727d8a', metal);

      eixo(
        [-0.115, topo + 0.093, 0], [0.115, topo + 0.093, 0],
        0.045, '#4d5c6e', metal, 9, 0.045, false,
      );

      eixo(
        [-s * 0.087, topo + 0.09, -0.046],
        [-s * 0.23, topo - 0.09, -0.492],
        0.013, '#737f8c', metal, 7,
      );
      eixo(
        [-s * 0.2, topo - 0.049, -0.399],
        [-s * 0.25, topo - 0.11, -0.559],
        0.021, '#273443', fosco, 7, 0.024, false,
      );

      local([0, altura, 0], [-0.035 + indice * 0.018, 0, 0], () => {
        redondo([0, 0.03, -0.038], [0.249, 0.244, 0.423], 0.026, '#344253');
        bloco([0, 0.032, -0.283], [0.205, 0.203, 0.091], '#273443');
        bloco([0, 0.036, -0.335], [0.173, 0.151, 0.021], '#425063');
        bloco([0, -0.064, -0.063], [0.264, 0.039, 0.33], '#526071', metal);

        for (const lado of [-1, 1]) {
          bloco([lado * 0.127, 0.046, -0.061], [0.019, 0.143, 0.228], '#273444');
          for (let j = 0; j < 5; j++) {
            bloco(
              [lado * 0.14, 0.075, -0.138 + j * 0.032],
              [0.011, 0.051, 0.012],
              '#58677a', metal,
            );
          }
          bloco([lado * 0.14, -0.006, -0.057], [0.012, 0.019, 0.115], '#78818a', metal);
        }

        for (const z0 of [-0.15, 0.098]) {
          bloco([0, 0.186, z0], [0.053, 0.091, 0.042], '#556374', metal);
        }
        bloco([0, 0.224, -0.021], [0.066, 0.043, 0.305], '#303e4e');
        bloco([0, 0.249, -0.021], [0.044, 0.011, 0.19], '#5e6877', metal);

        eixo([0, 0.036, 0.142], [0, 0.036, 0.376], 0.087, '#223140', metal, 14, 0.098, false);

        for (const [z0, r, w, cor] of [
          [0.173, 0.102, 0.038, '#687586'],
          [0.223, 0.108, 0.057, '#313e4e'],
          [0.284, 0.104, 0.027, '#7e8588'],
          [0.326, 0.111, 0.05, '#293646'],
        ] as [number, number, number, string][]) {
          eixo([0, 0.036, z0], [0, 0.036, z0 + w], r, cor, metal, 14);
        }

        eixo([0, 0.036, 0.368], [0, 0.036, 0.392], 0.102, '#172b3f', metal, 16, 0.102, false);
        eixo([0, 0.036, 0.393], [0, 0.036, 0.4], 0.079, '#29455d', metal, 16, 0.079, false);
        eixo([0, 0.036, 0.401], [0, 0.036, 0.407], 0.059, '#172e43', metal, 14, 0.059, false);
        esfera([-0.029, 0.071, 0.412], [0.018, 0.009, 0.005], '#7e9aab', metal, 7, 4);

        const capuz: number[] = [];
        const canto = (j: number, frente: boolean): Vec => {
          const sx = j === 0 || j === 3 ? -1 : 1;
          const sy = j < 2 ? -1 : 1;
          return [
            sx * (frente ? 0.16 : 0.114),
            0.036 + sy * (frente ? 0.127 : 0.111),
            frente ? 0.513 : 0.359,
          ];
        };

        for (let j = 0; j < 4; j++) {
          const k = (j + 1) % 4;
          quad(capuz, canto(j, false), canto(k, false), canto(k, true), canto(j, true), true);
        }
        faces(capuz, '#273747', metal);

        bloco([0, 0.17, 0.477], [0.33, 0.013, 0.142], '#354456', metal, [-0.13, 0, 0]);

        eixo([s * 0.096, 0.154, -0.028], [s * 0.243, 0.217, -0.008], 0.012, '#7b8792', metal, 7);
        local([s * 0.268, 0.222, 0.007], [-0.15, -s * 0.36, 0], () => {
          bloco(origem, [0.217, 0.143, 0.029], '#243343');
          bloco([0, 0, 0.014], [0.197, 0.12, 0.014], '#172737');
          placa([0, 0, 0.025], 0.185, 0.108, monitorMat);
          bloco([0, 0.077, 0.024], [0.216, 0.012, 0.062], '#334253');
        });

        bloco([0, 0.152, 0.153], [0.108, 0.054, 0.055], '#263242', metal);
        bloco([0, 0.159, 0.186], [0.074, 0.026, 0.018], '#ffffff', recs[indice]);

        eixo([-s * 0.103, 0.112, -0.206], [-s * 0.135, 0.308, -0.239], 0.005, '#627183', metal, 5);
      });

      fio([
        [-s * 0.111, altura + 0.018, -0.24],
        [-s * 0.172, altura - 0.16, -0.258],
        [-s * 0.117, altura - 0.353, -0.188],
        [-s * 0.057, 0.747, -0.091],
        [-s * 0.136, 0.105, -0.173],
        [-s * 0.32, 0.014, -0.365],
        [-s * 0.625, 0.014, -0.446],
      ], 0.008, '#202c3c', 19);
    });
  }

  cameraTV(-2.355, 4.335, 1.728, 0);
  cameraTV(2.405, 4.38, 1.614, 1);
  cameraTV(-3.784, 5.835, 1.91, 2);

  // Operadores em contraluz, com fones e mãos nos comandos.
  function operador(x: number, z: number, s: number, altura: number) {
    local([x, 0, z], [0, Math.atan2(x, z), 0], () => {
      sombra(0, 0.006, 0, 0.899, 0.651);

      const roupa = s > 0 ? '#263449' : '#28364a';
      const calca = '#202d40';
      const pele = '#594b4c';
      const ombro = altura - 0.314;
      const quadril = altura - 0.88;

      for (const lado of [-1, 1]) {
        const pe: Vec = [lado * 0.15, 0.074, lado * 0.08];
        const joelho: Vec = [lado * 0.115, 0.46, -0.068 + lado * 0.057];
        const bacia: Vec = [lado * 0.087, quadril, 0.009];

        esfera([pe[0], 0.057, pe[2] - 0.047], [0.083, 0.061, 0.153], '#1d2939', fosco, 7, 4);
        eixo(pe, joelho, 0.066, calca, fosco, 8, 0.079);
        eixo(joelho, bacia, 0.08, calca, fosco, 8, 0.102);
        esfera(joelho, [0.08, 0.083, 0.082], calca, fosco, 7, 4);
      }

      esfera([0, quadril, 0], [0.184, 0.15, 0.128], calca, fosco, 8, 5);
      eixo(
        [0, quadril - 0.035, 0.01], [0, ombro - 0.039, -0.055],
        0.173, roupa, fosco, 9, 0.213,
      );
      esfera([0, ombro - 0.063, -0.055], [0.249, 0.138, 0.152], roupa, fosco, 9, 5);

      eixo(
        [0, ombro - 0.025, -0.06], [0, ombro + 0.145, -0.097],
        0.068, pele, fosco, 8, 0.065,
      );

      const cabeca = ombro + 0.189;
      esfera([0, cabeca, -0.111], [0.109, 0.142, 0.119], pele, fosco, 9, 6);
      esfera([0, cabeca + 0.048, -0.088], [0.117, 0.111, 0.128], '#243042', fosco, 9, 5);
      esfera([0, cabeca - 0.012, -0.222], [0.026, 0.034, 0.031], '#594c50', fosco, 6, 4);

      if (s < 0) {
        esfera([0, cabeca + 0.105, -0.105], [0.124, 0.069, 0.131], '#35445a');
        bloco([0, cabeca + 0.087, -0.223], [0.194, 0.022, 0.141], '#36465b', fosco, [0.07, 0, 0]);
      } else {
        esfera([0.017, cabeca + 0.014, 0.033], [0.084, 0.093, 0.072], '#273345');
      }

      for (const lado of [-1, 1]) {
        esfera([lado * 0.11, cabeca + 0.005, -0.093], [0.028, 0.059, 0.047], '#475367', metal, 7, 4);

        const a: Vec = [lado * 0.207, ombro - 0.04, -0.06];
        const b: Vec = [
          lado * 0.256 - s * 0.056,
          ombro - 0.282,
          -0.197,
        ];
        const c: Vec = [
          -s * 0.183 + lado * 0.093,
          ombro - (lado === s ? 0.207 : 0.051),
          -0.412,
        ];

        eixo(a, b, 0.084, roupa, fosco, 8, 0.063);
        esfera(b, [0.066, 0.065, 0.067], roupa, fosco, 7, 4);
        eixo(b, c, 0.062, roupa, fosco, 8, 0.04);
        esfera(c, [0.044, 0.048, 0.06], pele, fosco, 7, 4);
      }

      fio([
        [-0.112, cabeca + 0.017, -0.093],
        [-0.107, cabeca + 0.125, -0.078],
        [0, cabeca + 0.166, -0.073],
        [0.107, cabeca + 0.125, -0.078],
        [0.112, cabeca + 0.017, -0.093],
      ], 0.011, '#4e5b6e', 10);

      fio([
        [s * 0.123, cabeca, -0.087],
        [s * 0.175, ombro + 0.03, -0.035],
        [s * 0.195, ombro - 0.23, 0.037],
        [s * 0.156, quadril + 0.014, 0.075],
      ], 0.006, '#222e40', 10);
    });
  }

  operador(-2.967, 4.944, -1, 1.847);
  operador(2.999, 4.977, 1, 1.758);

  // Vara de captação com contrapeso e suspensão.
  local([-4.686, 0, 4.104], [0, 0.018, 0], () => {
    sombra(0, 0.006, 0, 1.04, 0.867);

    for (let i = 0; i < 3; i++) {
      const a = 0.59 + i * TAU / 3;
      const x = 0.381 * Math.cos(a);
      const z = 0.381 * Math.sin(a);
      eixo([0, 0.332, 0], [x, 0.027, z], 0.015, '#677585', metal, 6);
      eixo([0, 0.123, 0], [x * 0.72, 0.113, z * 0.72], 0.009, '#536275', metal, 5);
      esfera([x, 0.025, z], [0.025, 0.023, 0.025], '#283547', fosco, 6, 4);
    }

    eixo([0, 0.068, 0], [0, 1.576, 0], 0.023, '#515e70', metal, 8);
    eixo([0, 1.517, 0], [0, 2.619, 0], 0.015, '#89929b', metal, 8);
    eixo([0, 1.481, 0], [0, 1.597, 0], 0.033, '#2b394c', metal, 8, 0.033, false);
    esfera([0, 2.61, 0], [0.069, 0.067, 0.061], '#586577', metal);

    const a: Vec = [-0.857, 2.668, 0.061];
    const b: Vec = [3.361, 2.382, -0.221];
    eixo(a, b, 0.017, '#738091', metal, 8, 0.011);
    eixo([-0.894, 2.673, 0.065], [-0.582, 2.651, 0.042], 0.053, '#384657', metal, 9, 0.053, false);

    eixo([3.258, 2.389, -0.214], [3.303, 2.277, -0.219], 0.012, '#737e8a', metal, 6);
    eixo([3.27, 2.3, -0.202], [3.411, 2.201, -0.294], 0.034, '#465567', metal, 8, 0.033, false);
    eixo([3.341, 2.252, -0.252], [3.531, 2.12, -0.374], 0.053, '#303e50', fosco, 9, 0.047, false);
    esfera([3.531, 2.12, -0.374], [0.048, 0.048, 0.048], '#354459', fosco, 8, 4);

    fio([
      [3.274, 2.296, -0.192], [3.106, 2.34, -0.152],
      [2.56, 2.387, -0.174], [1.42, 2.466, -0.104],
      [0.28, 2.562, -0.036], [0.048, 2.459, -0.03],
      [0.057, 1.39, -0.042], [0.073, 0.083, -0.086],
      [-0.261, 0.015, -0.167],
    ], 0.006, '#273446', 22);
  });

  // Bancada de apoio com garrafas de plástico fosco.
  local([5.581, 0, 5.485], [0, PI / 2, 0], () => {
    sombra(0, 0.006, 0, 2.76, 1.028);
    bloco([0, 0.815, 0], [2.42, 0.075, 0.671], '#65534f');
    bloco([0, 0.851, 0], [2.44, 0.025, 0.682], '#857166');
    bloco([0, 0.758, 0.294], [2.324, 0.081, 0.046], '#536071', metal);

    for (const s of [-1, 1]) {
      for (const t of [-1, 1]) {
        bloco([s * 1.071, 0.406, t * 0.252], [0.047, 0.769, 0.047], '#687585', metal);
        bloco([s * 1.071, 0.031, t * 0.252], [0.06, 0.062, 0.06], '#2a3748');
      }
      bloco([s * 1.071, 0.16, 0], [0.036, 0.043, 0.545], '#5a687a', metal);
    }
    bloco([0, 0.167, -0.244], [2.157, 0.039, 0.038], '#606e7d', metal);

    function garrafa(x: number, z: number, n: number) {
      const escala = 0.94 + rnd(611 + n) * 0.1;
      local([x, 0.865, z], [0, rnd(n) * TAU, 0], () => {
        sombra(0, 0.005, 0, 0.19, 0.153);
        const curva: [number, number][] = [
          [0, 0.005], [0.032, 0.005], [0.039, 0.014],
          [0.04, 0.035], [0.036, 0.043], [0.039, 0.055],
          [0.039, 0.164], [0.035, 0.177], [0.022, 0.195],
          [0.016, 0.202], [0.016, 0.225],
        ];

        perfil(
          origem,
          curva.map(([r, y]): [number, number] => [r, y * escala]),
          '#72909e', fosco, 10,
        );

        eixo(
          [0, 0.072 * escala, 0], [0, 0.139 * escala, 0],
          0.041, n % 3 ? '#8399a2' : '#688695', fosco, 10,
        );

        eixo(
          [0, 0.109 * escala, 0], [0, 0.12 * escala, 0],
          0.042, '#466b82', fosco, 10,
        );

        eixo(
          [0, 0.212 * escala, 0], [0, 0.235 * escala, 0],
          0.02, '#4a718b', fosco, 10, 0.02, false,
        );

        eixo(
          [0, 0.202 * escala, 0], [0, 0.208 * escala, 0],
          0.022, '#9ca5a3', fosco, 10,
        );
      });
    }

    for (let i = 0; i < 7; i++) {
      garrafa(
        -0.923 + (i % 4) * 0.153 + rnd(510 + i) * 0.029,
        -0.123 + Math.floor(i / 4) * 0.167 + rnd(540 + i) * 0.026,
        i + 1,
      );
    }

    garrafa(0.122, 0.097, 9);

    bloco([0.686, 0.878, -0.035], [0.69, 0.028, 0.423], '#465264', metal);
    bloco([0.686, 0.898, -0.035], [0.637, 0.015, 0.37], '#65717b', metal);

    for (let i = 0; i < 5; i++) {
      local(
        [0.458 + (i % 3) * 0.164, 0.909, -0.123 + Math.floor(i / 3) * 0.17],
        origem,
        () => {
          perfil(origem, [
            [0, 0], [0.033, 0], [0.045, 0.094],
            [0.047, 0.101], [0.041, 0.103], [0.03, 0.014], [0, 0.014],
          ], '#a49f94', fosco, 9);
        },
      );
    }
  });

  // Cabos da equipe, sempre atrás da área reservada à plateia.
  fio([
    [-2.97, 0.012, 4.91], [-3.45, 0.012, 5.006],
    [-3.894, 0.012, 5.183], [-4.32, 0.012, 5.04],
    [-4.525, 0.012, 4.584], [-4.937, 0.012, 4.326],
    [-5.512, 0.012, 4.41], [-6.129, 0.012, 4.562],
  ], 0.009, '#252f3e', 25);

  fio([
    [3.026, 0.012, 4.994], [3.535, 0.012, 5.143],
    [4.096, 0.012, 5.334], [4.819, 0.012, 5.258],
    [5.213, 0.012, 5.028], [5.893, 0.012, 4.983],
  ], 0.008, '#293442', 20);

  for (const [x, z, a] of [
    [-3.579, 5.049, 0.25],
    [-4.574, 4.55, -0.67],
    [-5.517, 4.419, 0.12],
    [3.58, 5.156, -0.32],
    [4.805, 5.255, 0.31],
  ]) {
    bloco([x, 0.026, z], [0.065, 0.008, 0.173], '#515967', fosco, [0, a, 0]);
  }

  fechaLotes(fundo, lotesFundo);

  // Cada luz deriva exclusivamente do instante absoluto do filme.
  const apagado = new THREE.Color('#421f2c');
  const aceso = new THREE.Color('#ed4141');

  function aplica(t: number) {
    for (let i = 0; i < recs.length; i++) {
      const periodo = 1.17 + i * 0.193;
      const ciclo = t / periodo + i * 0.317;
      const fase = ciclo - Math.floor(ciclo);
      const borda = Math.min(fase, 1 - fase);
      const u = Math.max(0, Math.min(1, (borda - 0.075) / 0.029));
      const intensidade = u * u * (3 - 2 * u);
      recs[i].color.copy(apagado).lerp(aceso, intensidade);
    }
  }

  aplica(0);
  return {palco, fundo, aplica};
}
