// mar.ts
import * as THREE from 'three';
import {
  caixa, cil, esf, funde, grupo, malha, mat, recorte,
  clamp, lerp, rnd, suave,
} from './massa';
import type { Vec } from './massa';

const PI = Math.PI;
const TAU = PI * 2;
const NIVEL = -0.03;
const LUA = new THREE.Vector3(-12, 13, -44);

type Estado = {
  hora: number;
  clarao: number;
  cor: string;
};

type Uniformes = Record<string, THREE.IUniform>;

// -----------------------------------------------------------------------------
// Ondulação
//
// A fase cresce no sentido da praia. Uma coluna inteira da malha compartilha
// a mesma deformação lateral, inclusive as bolinhas da espuma.
// -----------------------------------------------------------------------------

type Coluna = {
  fase: number;
  k: number;
  frente: number;
  largura: number;
  detalhe: number;
  forca: number;
};

function coluna(x: number, t: number): Coluna {
  const a = Math.sin(x * 0.78 + t * 0.37);
  const b = Math.sin(x * 1.73 - t * 0.43 + 1.2);
  const c = Math.sin(x * 0.32 + t * 0.21 + 2.4);

  const fase = t * 1.53 + 0.29 * a + 0.13 * b + 0.24 * c;

  return {
    fase,
    k: 1.47 + 0.045 * c + 0.024 * a,
    frente:
      -3.4 +
      0.325 * Math.cos(fase - 0.48) +
      0.018 * Math.sin(x * 4.8 + t * 0.75) +
      0.009 * Math.sin(x * 9.3 - t * 0.81),
    largura: 0.105 + 0.019 * a + 0.012 * b,
    detalhe: x * 2.21 + t * 1.07 + b * 0.25,
    forca: 0.92 + 0.055 * a + 0.025 * b,
  };
}

function areia(z: number): number {
  return -0.45 * suave((-z - 3.4) / 2.6);
}

function quebra(z: number): number {
  return suave((z + 7.52) / 2.05) *
    (1 - suave((z + 4.52) / 0.99));
}

/**
 * O mesmo avaliador alimenta a API, a malha e a espuma tridimensional.
 * Os dois últimos canais do atributo recebem espuma e distância da orla.
 */
function superficie(
  c: Coluna,
  z: number,
  dados?: Float32Array,
  indice = 0,
): number {
  if (z <= -14) {
    if (dados) {
      dados[indice + 2] = 0;
      dados[indice + 3] = 10.6;
    }
    return NIVEL;
  }

  const d = c.frente - z;
  const piso = areia(z) + 0.008;

  if (d <= 0) {
    if (dados) {
      dados[indice + 2] = 0;
      dados[indice + 3] = d;
    }
    return piso;
  }

  const fase = c.fase - (z + 3.4) * c.k;
  const co = Math.cos(fase);
  const si = Math.sin(fase);

  const nasce = suave((z + 14) / 6.1);
  const cresce = suave((z + 10.3) / 4.3);
  const quebraAqui = quebra(z);
  const amplitude = nasce * (0.031 + 0.066 * cresce) * c.forca;

  // A segunda harmônica arredonda o vale e concentra a massa na crista.
  const perfil =
    0.76 * co +
    0.24 * (2 * co * co - 1) +
    0.135 * si * (1 - co);

  const miuda =
    Math.sin(c.detalhe - z * 2.36) * 0.0065 +
    Math.sin(c.detalhe * 0.53 - z * 3.71) * 0.0035;

  const crista = suave((co - 0.81) / 0.18);
  const rastro = suave((co - 0.39) / 0.55) * Math.max(0, si);
  const espuma = quebraAqui * (crista + 0.57 * rastro);

  const livre =
    NIVEL +
    amplitude * perfil +
    miuda * nasce +
    0.012 * quebraAqui * crista;

  const lamina = suave(d / 0.83);
  const borda = suave(d / c.largura) *
    (1 - suave((d - c.largura * 0.58) / (c.largura * 1.32)));

  const y =
    lerp(piso, Math.max(piso + 0.006, livre), lamina) +
    0.023 * borda;

  if (dados) {
    dados[indice + 2] = espuma;
    dados[indice + 3] = d;
  }

  return y;
}

export const alturaMar = (x: number, z: number, t: number): number => {
  if (z <= -14) return NIVEL;
  return superficie(coluna(x, t), z);
};

// -----------------------------------------------------------------------------
// Textura pequena e repetível.
//
// R e G são duas escalas independentes de ruído.
// B contém pequenas ilhas arredondadas para a espuma.
// A acrescenta o grão fino da massa.
// -----------------------------------------------------------------------------

let texturaCache: THREE.DataTexture | undefined;

function texturaAgua(): THREE.DataTexture {
  if (texturaCache) return texturaCache;

  const n = 256;
  const pixels = new Uint8Array(n * n * 4);

  function campo(cel: number, semente: number) {
    const valores = new Float32Array(cel * cel);

    for (let i = 0; i < valores.length; i++) {
      valores[i] = rnd(semente + i * 1.37);
    }

    return (x: number, y: number): number => {
      const u = x * cel / n;
      const v = y * cel / n;
      const a = Math.floor(u);
      const b = Math.floor(v);
      const ax = a % cel;
      const bx = (a + 1) % cel;
      const ay = (b % cel) * cel;
      const by = ((b + 1) % cel) * cel;
      const fx = u - a;
      const fy = v - b;
      const sx = fx * fx * (3 - 2 * fx);
      const sy = fy * fy * (3 - 2 * fy);

      return lerp(
        lerp(valores[ay + ax], valores[ay + bx], sx),
        lerp(valores[by + ax], valores[by + bx], sx),
        sy,
      );
    };
  }

  const a = campo(5, 31);
  const b = campo(13, 89);
  const c = campo(31, 143);
  const d = campo(67, 257);
  const e = campo(9, 419);
  const f = campo(23, 617);
  const g = campo(48, 941);
  const h = campo(103, 1319);

  const cel = 24;
  const centros: { x: number; y: number; r: number }[] = [];

  for (let i = 0; i < cel * cel; i++) {
    centros.push({
      x: 0.13 + 0.74 * rnd(i * 4.4 + 22),
      y: 0.13 + 0.74 * rnd(i * 4.4 + 23),
      r: 0.12 + 0.37 * rnd(i * 4.4 + 24),
    });
  }

  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const i = (y * n + x) * 4;
      const u = x * cel / n;
      const v = y * cel / n;
      const ix = Math.floor(u);
      const iy = Math.floor(v);
      let ilha = 0;

      for (let j = -1; j <= 1; j++) {
        for (let k = -1; k <= 1; k++) {
          const xx = (ix + k + cel) % cel;
          const yy = (iy + j + cel) % cel;
          const p = centros[yy * cel + xx];
          const dx = u - ix - k - p.x;
          const dy = v - iy - j - p.y;
          const dist = Math.sqrt(dx * dx + dy * dy);

          ilha = Math.max(ilha, suave((p.r - dist + 0.13) / 0.23));
        }
      }

      pixels[i] = Math.round(
        255 * (0.42 * a(x, y) + 0.3 * b(x, y) +
          0.19 * c(x, y) + 0.09 * d(x, y)),
      );
      pixels[i + 1] = Math.round(
        255 * (0.46 * e(x, y) + 0.34 * f(x, y) + 0.2 * g(x, y)),
      );
      pixels[i + 2] = Math.round(255 * ilha);
      pixels[i + 3] = Math.round(
        255 * (0.45 * g(x, y) + 0.55 * h(x, y)),
      );
    }
  }

  const tex = new THREE.DataTexture(pixels, n, n, THREE.RGBAFormat);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.generateMipmaps = true;
  tex.needsUpdate = true;

  texturaCache = tex;
  return tex;
}

// -----------------------------------------------------------------------------
// Materiais e paleta do entardecer.
// Todas as cores enviadas aos shaders já estão em espaço linear.
// -----------------------------------------------------------------------------

const paleta = {
  alto: ['#327eb1', '#393977', '#080e2b'],
  meio: ['#74b6d3', '#80518b', '#192859'],
  faixa: ['#edc99e', '#e57273', '#2f2a60'],
  horizonte: ['#ffdfa4', '#ffad68', '#67477f'],
  fundo: ['#286782', '#353f72', '#0d2047'],
  raso: ['#48a9a1', '#477d88', '#17616a'],
  espuma: ['#fff5d9', '#ffe2c9', '#c4e2ee'],
  terra: ['#446477', '#422f54', '#101832'],
  nuvem: ['#c0d1dc', '#b66f87', '#37365d'],
} as const;

type NomeCor = keyof typeof paleta;

const nomes = Object.keys(paleta) as NomeCor[];

const cores = Object.fromEntries(
  nomes.map(nome => [
    nome,
    paleta[nome].map(cor => new THREE.Color(cor)),
  ]),
) as Record<NomeCor, THREE.Color[]>;

function uniformes(): Uniformes {
  const u: Uniformes = {
    tempo: { value: 0 },
    noite: { value: 1 },
    poente: { value: 0 },
    lua: { value: LUA.clone() },
    clarao: { value: new THREE.Color(0, 0, 0) },
    textura: { value: texturaAgua() },
    farois: {
      value: [
        new THREE.Vector3(),
        new THREE.Vector3(),
        new THREE.Vector3(),
      ],
    },
  };

  for (const nome of nomes) {
    u[nome] = { value: cores[nome][2].clone() };
  }

  return u;
}

const cabecalho = /* glsl */ `
  uniform float tempo;
  uniform float noite;
  uniform float poente;
  uniform vec3 lua;
  uniform vec3 clarao;

  uniform vec3 alto;
  uniform vec3 meio;
  uniform vec3 faixa;
  uniform vec3 horizonte;
  uniform vec3 fundo;
  uniform vec3 raso;
  uniform vec3 espuma;
  uniform vec3 terra;
  uniform vec3 nuvem;

  uniform sampler2D textura;
`;

function estatico(raiz: THREE.Object3D): THREE.Group {
  raiz.traverse(o => {
    o.castShadow = false;
    o.receiveShadow = false;
  });

  const resultado = funde(raiz);

  resultado.traverse(o => {
    o.castShadow = false;
    o.receiveShadow = false;
  });

  return resultado;
}

function semSombra<T extends THREE.Object3D>(o: T): T {
  o.castShadow = false;
  o.receiveShadow = false;
  return o;
}

// -----------------------------------------------------------------------------
// Céu e atmosfera
// -----------------------------------------------------------------------------

function cupula(u: Uniformes): THREE.Mesh {
  const material = new THREE.ShaderMaterial({
    uniforms: u,
    side: THREE.BackSide,
    depthWrite: false,
    toneMapped: false,

    vertexShader: /* glsl */ `
      varying vec3 direcao;

      void main() {
        direcao = position;
        vec3 p = mat3(viewMatrix) * position;
        gl_Position = projectionMatrix * vec4(p, 1.0);
        gl_Position.z = gl_Position.w * 0.99999;
      }
    `,

    fragmentShader: cabecalho + /* glsl */ `
      varying vec3 direcao;

      void main() {
        vec3 d = normalize(direcao);
        float h = max(0.0, d.y);

        vec3 cor = mix(horizonte, faixa, smoothstep(0.0, 0.145, h));
        cor = mix(cor, meio, smoothstep(0.055, 0.345, h));
        cor = mix(cor, alto, smoothstep(0.22, 0.76, h));

        // Restos de luz quente a oeste, atrás do promontório.
        vec3 oeste = normalize(vec3(0.39, 0.028, -1.0));
        float sol = max(0.0, dot(d, oeste));
        float sol2 = sol * sol;
        float sol4 = sol2 * sol2;
        float sol8 = sol4 * sol4;
        float sol16 = sol8 * sol8;
        float sol32 = sol16 * sol16;

        cor += poente * (
          vec3(0.27, 0.071, 0.024) * sol8 +
          vec3(0.39, 0.19, 0.053) * sol32 * sol32
        ) * (1.0 - smoothstep(0.08, 0.5, h));

        vec3 dl = normalize(lua - cameraPosition);
        float distLua = length(d - dl);
        float aura = 1.0 / (1.0 + 155.0 * distLua * distLua);
        float halo = 1.0 / (1.0 + 820.0 * distLua * distLua);

        cor += (0.21 + 0.79 * noite) * (
          vec3(0.095, 0.119, 0.22) * aura +
          vec3(0.32, 0.29, 0.205) * halo
        );

        float faixaFogos = 1.0 - smoothstep(0.018, 0.42, h);
        cor += clarao * (0.03 + 0.12 * faixaFogos);

        // Grão muito discreto para quebrar as bandas do degradê.
        vec2 uv = d.xy * 2.5 + d.zz * vec2(0.19, 0.41);
        float grao = texture2D(textura, uv).a - 0.5;
        cor += grao * (0.0018 + cor * 0.012);

        gl_FragColor = vec4(max(cor, vec3(0.0)), 1.0);
      }
    `,
  });

  const ceu = semSombra(
    new THREE.Mesh(new THREE.SphereGeometry(57.8, 48, 26), material),
  );

  ceu.name = 'Cúpula do céu';
  ceu.frustumCulled = false;
  ceu.renderOrder = -1000;
  return ceu;
}

function estrelas(u: Uniformes): THREE.Mesh {
  const pos: number[] = [];
  const uv: number[] = [];
  const dados: number[] = [];
  const idx: number[] = [];

  const quinas = [
    [-1, -1], [1, -1], [1, 1], [-1, 1],
  ];

  for (let i = 0; i < 720; i++) {
    const s = i * 17.41;
    const az = (rnd(s + 2) - 0.5) * TAU;
    const y = 0.055 + 0.94 * rnd(s + 3);
    const r = Math.sqrt(1 - y * y);

    const dir = new THREE.Vector3(
      Math.sin(az) * r, y, -Math.cos(az) * r,
    );

    const lateral = new THREE.Vector3(Math.cos(az), 0, Math.sin(az));
    const vertical = lateral.clone().cross(dir).normalize();
    const centro = dir.clone().multiplyScalar(57.65);

    const brilho = Math.pow(rnd(s + 4), 3.2);
    const raio = 0.036 + 0.09 * brilho;
    const fase = TAU * rnd(s + 5);
    const tom = rnd(s + 6);
    const base = pos.length / 3;

    for (const [a, b] of quinas) {
      const p = centro.clone()
        .addScaledVector(lateral, a * raio)
        .addScaledVector(vertical, b * raio);

      pos.push(p.x, p.y, p.z);
      uv.push(a, b);
      dados.push(brilho, fase, tom);
    }

    idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('aEstrela', new THREE.Float32BufferAttribute(dados, 3));
  geo.setIndex(idx);

  const material = new THREE.ShaderMaterial({
    uniforms: u,
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    toneMapped: false,

    vertexShader: /* glsl */ `
      attribute vec3 aEstrela;
      uniform float tempo;
      uniform float noite;

      varying vec2 vUv;
      varying vec3 vCor;

      void main() {
        vUv = uv;

        float b = aEstrela.x;
        float f = aEstrela.y;
        float pulso =
          0.89 +
          0.075 * sin(tempo * (1.6 + b) + f) +
          0.035 * sin(tempo * 3.2 + f * 2.7);

        vec3 tinta = mix(
          vec3(0.65, 0.78, 1.0),
          vec3(1.0, 0.86, 0.63),
          aEstrela.z
        );

        float altura = smoothstep(0.05, 0.26, position.y / 57.65);
        vCor = tinta * (0.23 + b * 1.08) * pulso *
          altura * noite * noite;

        vec3 p = mat3(viewMatrix) * position;
        gl_Position = projectionMatrix * vec4(p, 1.0);
      }
    `,

    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vCor;

      void main() {
        float r2 = dot(vUv, vUv);
        float miolo = 1.0 - smoothstep(0.015, 0.26, r2);
        float brilho = 1.0 - smoothstep(0.025, 1.0, r2);
        float op = miolo * 0.77 + brilho * 0.23;

        gl_FragColor = vec4(vCor, op);
      }
    `,
  });

  material.forceSinglePass = true;

  const objeto = semSombra(new THREE.Mesh(geo, material));
  objeto.name = 'Estrelas';
  objeto.frustumCulled = false;
  objeto.renderOrder = -900;
  return objeto;
}

// -----------------------------------------------------------------------------
// Lua de massa modelada.
//
// As crateras são depressões na própria superfície. O pequeno anel de massa
// deslocada em volta de cada cavidade recebe a luz lateral.
// -----------------------------------------------------------------------------

function luaDeMassa(u: Uniformes): THREE.Mesh {
  const raio = 2.46;
  const geo = new THREE.SphereGeometry(1, 104, 72);
  const pos = geo.getAttribute('position');
  const pigmento = new Float32Array(pos.count);

  const crateras = [
    [-0.39, 0.27, 0.204, 0.066],
    [-0.22, 0.46, 0.092, 0.034],
    [-0.55, 0.055, 0.084, 0.034],
    [0.29, 0.37, 0.139, 0.051],
    [0.49, 0.23, 0.067, 0.025],
    [0.17, -0.10, 0.086, 0.028],
    [0.36, -0.37, 0.194, 0.068],
    [0.12, -0.46, 0.071, 0.031],
    [-0.28, -0.35, 0.125, 0.045],
    [-0.46, -0.49, 0.057, 0.020],
    [-0.035, 0.075, 0.052, 0.019],
    [0.65, -0.06, 0.076, 0.028],
    [-0.11, 0.68, 0.053, 0.019],
    [-0.70, -0.17, 0.065, 0.024],
  ].map(([x, y, r, h]) => ({
    x, y, z: Math.sqrt(1 - x * x - y * y), r, h,
  }));

  const direcao = new THREE.Vector3();

  for (let i = 0; i < pos.count; i++) {
    direcao.fromBufferAttribute(pos, i).normalize();

    const { x, y, z } = direcao;

    let deslocamento =
      0.0065 * Math.sin(x * 8 + y * 3) * Math.sin(y * 7 - z * 4) +
      0.0038 * Math.sin(z * 14 + x * 7);

    let mancha = 0;

    for (const p of crateras) {
      const dx = x - p.x;
      const dy = y - p.y;
      const dz = z - p.z;
      const q = Math.sqrt(dx * dx + dy * dy + dz * dz) / p.r;

      if (q >= 1.48) continue;

      const fundo = 1 - suave((q - 0.28) / 0.74);
      const labio = 1 - suave(Math.abs(q - 1.02) / 0.36);

      deslocamento += p.h * (labio * 0.28 - fundo);
      mancha += fundo * 0.82 + labio * 0.12;
    }

    const tamanho = raio * (1 + deslocamento);

    pos.setXYZ(
      i,
      x * tamanho,
      y * tamanho * 1.012,
      z * tamanho * 0.79,
    );

    pigmento[i] = clamp(mancha);
  }

  geo.setAttribute('aCratera', new THREE.BufferAttribute(pigmento, 1));
  geo.computeVertexNormals();
  geo.computeBoundingSphere();

  const material = new THREE.ShaderMaterial({
    uniforms: u,
    toneMapped: false,

    vertexShader: /* glsl */ `
      attribute float aCratera;

      varying vec3 vNormal;
      varying vec3 vMundo;
      varying vec3 vLocal;
      varying float vCratera;

      void main() {
        vec4 p = modelMatrix * vec4(position, 1.0);
        vNormal = normalize(mat3(modelMatrix) * normal);
        vMundo = p.xyz;
        vLocal = position;
        vCratera = aCratera;
        gl_Position = projectionMatrix * viewMatrix * p;
      }
    `,

    fragmentShader: cabecalho + /* glsl */ `
      varying vec3 vNormal;
      varying vec3 vMundo;
      varying vec3 vLocal;
      varying float vCratera;

      void main() {
        vec3 n = normalize(vNormal);
        vec3 v = normalize(cameraPosition - vMundo);
        vec3 l = normalize(vec3(-0.62, 0.74, 0.49));

        float luz = dot(n, l) * 0.5 + 0.5;
        float borda = 1.0 - max(0.0, dot(n, v));
        float gr = texture2D(textura, vLocal.xy * 0.57).a - 0.5;
        float massa = texture2D(textura, vLocal.xy * 0.14).r - 0.5;

        vec3 sombra = vec3(0.73, 0.555, 0.355);
        vec3 creme = vec3(1.42, 1.24, 0.84);
        vec3 cor = mix(sombra, creme, smoothstep(0.04, 0.95, luz));

        cor *= 1.0 - 0.24 * vCratera;
        cor += (gr * 0.065 + massa * 0.078) * vec3(1.0, 0.86, 0.59);
        cor += borda * borda * vec3(0.20, 0.18, 0.13);

        cor = mix(
          mix(faixa, cor, 0.58),
          cor,
          0.27 + 0.73 * noite
        );

        gl_FragColor = vec4(cor, 1.0);
      }
    `,
  });

  const lua = semSombra(new THREE.Mesh(geo, material));
  lua.name = 'Lua de massinha';
  lua.position.copy(LUA);
  lua.lookAt(0, 1.6, 4);
  lua.rotateZ(-0.14);

  return lua;
}

// -----------------------------------------------------------------------------
// Nuvens finas, trabalhadas como rolinhos de massa parcialmente sobrepostos.
// -----------------------------------------------------------------------------

function nuvens(u: Uniformes): THREE.Group {
  const material = new THREE.ShaderMaterial({
    uniforms: u,
    toneMapped: false,

    vertexShader: /* glsl */ `
      varying vec3 vNormal;
      varying vec3 vMundo;

      void main() {
        vec4 p = modelMatrix * vec4(position, 1.0);
        vMundo = p.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);
        gl_Position = projectionMatrix * viewMatrix * p;
      }
    `,

    fragmentShader: cabecalho + /* glsl */ `
      varying vec3 vNormal;
      varying vec3 vMundo;

      void main() {
        vec3 n = normalize(vNormal);
        vec3 l = normalize(lua - vMundo);
        vec3 v = normalize(cameraPosition - vMundo);

        float luz = max(0.0, dot(n, l));
        float borda = 1.0 - max(0.0, dot(n, v));
        float topo = smoothstep(-0.32, 0.86, n.y);

        float grao = texture2D(
          textura, vMundo.xy * vec2(0.19, 0.49)
        ).a - 0.5;

        vec3 cor = nuvem * (0.77 + 0.27 * topo);
        cor += mix(
          vec3(0.17, 0.092, 0.057),
          vec3(0.083, 0.097, 0.15),
          noite
        ) * (luz * 0.58 + borda * borda * 0.37);

        cor += grao * 0.018;
        cor += clarao * (0.08 + 0.08 * topo);

        gl_FragColor = vec4(cor, 1.0);
      }
    `,
  });

  const raiz = grupo();

  function banco(
    x: number,
    y: number,
    z: number,
    largura: number,
    altura: number,
    inclinacao: number,
    semente: number,
  ) {
    const g = grupo();
    const partes = [
      [-0.10, 0.00, 0.00, 0.85, 0.37],
      [-0.59, 0.07, 0.06, 0.42, 0.38],
      [-0.27, 0.27, 0.12, 0.33, 0.54],
      [0.065, 0.20, 0.15, 0.48, 0.51],
      [0.42, 0.055, 0.10, 0.44, 0.39],
      [0.75, -0.025, 0.05, 0.29, 0.195],
      [0.18, -0.31, -0.08, 0.64, 0.12],
    ];

    for (let i = 0; i < partes.length; i++) {
      const [px, py, pz, sx, sy] = partes[i];

      const m = esf(
        1,
        material,
        [
          px * largura,
          py * altura,
          pz * largura,
        ],
        [
          sx * largura,
          sy * altura * (0.85 + 0.28 * rnd(semente + i)),
          altura * (0.67 + 0.52 * rnd(semente + i * 7)),
        ],
        [
          0,
          0.055 * Math.sin(i * 3.1 + semente),
          inclinacao * 0.35,
        ],
        20,
      );

      g.add(m);
    }

    g.position.set(x, y, z);
    g.rotation.z = inclinacao;
    raiz.add(g);
  }

  banco(-18.3, 8.35, -36.8, 5.65, 0.67, 0.031, 17);
  banco(-5.85, 10.35, -38.9, 3.85, 0.45, -0.022, 61);
  banco(11.55, 7.85, -35.7, 5.85, 0.63, -0.039, 123);

  const r = estatico(raiz);
  r.name = 'Nuvens prateadas';
  return r;
}

// -----------------------------------------------------------------------------
// Costa distante
// -----------------------------------------------------------------------------

function perfil(valores: number[], u: number): number {
  const x = clamp(u) * (valores.length - 1);
  const i = Math.min(valores.length - 2, Math.floor(x));
  const k = x - i;

  const a = valores[Math.max(0, i - 1)];
  const b = valores[i];
  const c = valores[i + 1];
  const d = valores[Math.min(valores.length - 1, i + 2)];

  return 0.5 * (
    2 * b +
    (-a + c) * k +
    (2 * a - 5 * b + 4 * c - d) * k * k +
    (-a + 3 * b - 3 * c + d) * k * k * k
  );
}

function costa(u: Uniformes): THREE.Group {
  const material = new THREE.ShaderMaterial({
    uniforms: u,
    toneMapped: false,

    vertexShader: /* glsl */ `
      varying vec3 vNormal;
      varying vec3 vMundo;

      void main() {
        vec4 p = modelMatrix * vec4(position, 1.0);
        vMundo = p.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);
        gl_Position = projectionMatrix * viewMatrix * p;
      }
    `,

    fragmentShader: cabecalho + /* glsl */ `
      varying vec3 vNormal;
      varying vec3 vMundo;

      void main() {
        vec3 n = normalize(vNormal);
        vec3 l = normalize(lua - vMundo);

        float luaLateral = max(0.0, dot(n, l));
        float topo = max(0.0, n.y);
        float distancia = smoothstep(23.0, 43.0, -vMundo.z);

        vec2 uv = vMundo.xy * vec2(0.115, 0.21);
        float massa = texture2D(textura, uv).g - 0.5;

        vec3 cor = terra * (0.75 + 0.21 * topo + 0.09 * massa);
        cor += mix(meio, faixa, 0.19) *
          (0.085 + 0.17 * luaLateral * luaLateral);
        cor = mix(cor, faixa, 0.075 * distancia);

        float neblina = 1.0 - smoothstep(-0.15, 0.45, vMundo.y);
        cor = mix(cor, horizonte, 0.045 * neblina);

        cor += clarao * (0.017 + 0.046 * topo);
        gl_FragColor = vec4(cor, 1.0);
      }
    `,
  });

  const raiz = grupo();

  function morro(
    x0: number,
    x1: number,
    z: number,
    profundidade: number,
    alturas: number[],
    semente: number,
    nx: number,
    nz: number,
  ) {
    const pos: number[] = [];
    const uv: number[] = [];
    const idx: number[] = [];

    for (let j = 0; j <= nz; j++) {
      const v = j / nz;
      const q = v * 2 - 1;

      for (let i = 0; i <= nx; i++) {
        const a = i / nx;
        const x = lerp(x0, x1, a);
        const h = Math.max(0, perfil(alturas, a));

        const encosta = Math.pow(
          Math.max(0, 1 - q * q),
          0.78,
        );

        const dobra =
          0.039 * Math.sin(x * 2.3 + 1.5 * q + semente) +
          0.022 * Math.sin(x * 4.65 - q * 2.8 + semente) +
          0.011 * Math.sin(x * 9.3 + q * 3.1);

        const y =
          -0.19 +
          (h + 0.19) * encosta *
          (1 + dobra + 0.055 * Math.sin(q * 5 + x * 0.7));

        const pz =
          z +
          q * profundidade * (0.82 + 0.18 * Math.sin(PI * a)) +
          0.19 * Math.sin(0.85 * x + semente);

        pos.push(x, y, pz);
        uv.push(a, v);

        if (i < nx && j < nz) {
          const k = j * (nx + 1) + i;

          idx.push(
            k, k + nx + 1, k + 1,
            k + 1, k + nx + 1, k + nx + 2,
          );
        }
      }
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    geo.setIndex(idx);
    geo.computeVertexNormals();

    raiz.add(malha(geo, material));
  }

  morro(
    11.25, 29.75, -34.8, 3.15,
    [
      0, 0.21, 0.58, 0.93, 1.78, 2.61, 3.04,
      3.86, 4.25, 4.08, 3.65, 3.55, 3.02,
      2.32, 2.08, 1.54, 1.31, 0.64, 0.32, 0,
    ],
    19, 120, 19,
  );

  morro(
    16.5, 31.4, -31.8, 1.72,
    [0, 0.28, 0.63, 1.02, 1.59, 1.67, 1.39, 1.16, 0.91, 0.46, 0],
    53, 72, 13,
  );

  morro(
    3.23, 7.25, -26.95, 1.29,
    [0, 0.12, 0.29, 0.46, 0.79, 1.02, 1.11, 0.92, 0.66, 0.35, 0.14, 0],
    87, 64, 15,
  );

  morro(
    7.34, 7.96, -26.68, 0.38,
    [0, 0.12, 0.21, 0.18, 0.105, 0],
    111, 18, 8,
  );

  const resultado = estatico(raiz);
  resultado.name = 'Morro e ilha';
  return resultado;
}

// -----------------------------------------------------------------------------
// Água
// -----------------------------------------------------------------------------

const verticeAgua = /* glsl */ `
  attribute vec4 aMar;

  varying vec3 vMundo;
  varying vec4 vMar;

  void main() {
    vec4 p = modelMatrix * vec4(position, 1.0);
    vMundo = p.xyz;
    vMar = aMar;

    vec4 olho = viewMatrix * p;

    // A última parte do plano conserva sua posição aparente mesmo com a
    // câmera no fundo da praia e o plano de corte distante em 62.
    float dist = length(olho.xyz);
    olho.xyz *= min(1.0, 57.75 / max(dist, 0.001));

    gl_Position = projectionMatrix * olho;
  }
`;

const fragmentoAgua = cabecalho + /* glsl */ `
  uniform vec3 farois[3];

  varying vec3 vMundo;
  varying vec4 vMar;

  float quadrado(float x) {
    return x * x;
  }

  float faixaLuz(vec2 ray, vec2 alvo) {
    vec2 d = alvo / max(length(alvo), 0.001);
    return ray.x * d.y - ray.y * d.x;
  }

  float luzBarco(
    vec3 lampada,
    vec2 ray,
    float dist,
    float ondinha,
    float brilho
  ) {
    vec2 alvo = lampada.xz - cameraPosition.xz;
    float longe = length(alvo);
    float falta = longe - dist;

    float mascara =
      smoothstep(-0.09, 0.14, falta) *
      (1.0 - smoothstep(0.35, 3.25, falta));

    float lado = faixaLuz(ray, alvo) * dist +
      ondinha * (0.044 + 0.029 * max(falta, 0.0));

    float largura = 0.046 + 0.032 * clamp(falta, 0.0, 3.0);
    float eixo = 1.0 / (1.0 + quadrado(lado / largura));

    return mascara * eixo * eixo * (0.13 + 1.37 * brilho);
  }

  void main() {
    vec3 p = vMundo;
    vec2 delta = p.xz - cameraPosition.xz;
    float dist = max(0.001, length(delta));
    vec2 ray = delta / dist;

    float d = vMar.w;
    float bordaCosta = smoothstep(-0.026, 0.027, d);
    float longe = smoothstep(8.0, 43.0, -p.z);
    float rasoK = 1.0 - smoothstep(3.68, 9.7, -p.z);

    vec2 uvA = vec2(
      p.x * 0.102 + tempo * 0.009,
      p.z * 0.417 - tempo * 0.063
    );

    vec2 uvB = vec2(
      p.x * 0.226 - tempo * 0.016,
      p.z * 0.721 - tempo * 0.106
    );

    vec4 a = texture2D(textura, uvA);
    vec4 b = texture2D(textura, uvB);

    float r1 = a.r - 0.5;
    float r2 = b.g - 0.5;
    float fino = b.a - 0.5;

    float ondinha = r1 * 1.52 + r2 * 0.79 + fino * 0.31;
    float vento = 1.0 - 0.73 * longe;

    vec3 n = normalize(vec3(
      -vMar.x + (0.047 * r2 + 0.018 * fino) * vento,
      1.0,
      -vMar.y + (0.13 * r1 + 0.068 * r2) * vento
    ));

    vec3 vista = normalize(cameraPosition - p);
    float nv = clamp(dot(n, vista), 0.0, 1.0);
    float fresnel = 1.0 - nv;
    fresnel *= fresnel;
    fresnel *= fresnel;

    vec3 reflexo = reflect(-vista, n);
    float ceuY = max(0.0, reflexo.y);

    vec3 ceu = mix(
      horizonte,
      faixa,
      smoothstep(0.0, 0.18, ceuY)
    );

    ceu = mix(ceu, meio, smoothstep(0.08, 0.43, ceuY));

    vec3 cor = mix(fundo, raso, rasoK);
    cor *= 0.955 + 0.13 * r1 + 0.092 * r2 + 0.035 * fino;

    // Reflexão ambiente e luz atravessando as ondas verdes.
    cor = mix(cor, ceu, 0.085 + 0.22 * fresnel);

    float barriga = smoothstep(-0.035, 0.078, p.y);
    float translucencia = barriga * rasoK * bordaCosta;

    cor += mix(
      vec3(0.033, 0.109, 0.074),
      vec3(0.016, 0.077, 0.071),
      noite
    ) * translucencia;

    float linhas = smoothstep(0.11, 0.34, r1 + 0.52 * r2);
    cor += linhas * vento * vec3(0.012, 0.025, 0.033);

    // Os dois volumes da costa escurecem o reflexo do horizonte.
    float rz = min(-0.025, ray.y);
    float xMorro = cameraPosition.x +
      ray.x * (-34.8 - cameraPosition.z) / rz;
    float xIlha = cameraPosition.x +
      ray.x * (-26.95 - cameraPosition.z) / rz;

    float m1 =
      smoothstep(10.8, 14.4, xMorro + ondinha * 0.63) *
      (1.0 - smoothstep(25.0, 31.0, xMorro)) *
      smoothstep(14.0, 32.5, -p.z);

    float m2 = (
      1.0 - smoothstep(1.15, 2.38, abs(xIlha - 5.28 + ondinha * 0.3))
    ) * smoothstep(18.0, 26.2, -p.z);

    float costaK = max(m1, m2) * step(ray.y, -0.025);
    cor = mix(cor, terra, costaK * (0.42 + 0.15 * r1));

    // Caminho da lua, aberto em comprimento e partido em pequenos brilhos.
    vec2 alvoLua = lua.xz - cameraPosition.xz;
    float lateralLua = faixaLuz(ray, alvoLua);
    float frenteLua = smoothstep(0.72, 0.98, dot(ray, normalize(alvoLua)));

    float desvio =
      (0.066 * r1 + 0.032 * r2 + 0.011 * fino) * vento +
      n.x * 0.49;

    float eixoLua = lateralLua + desvio;
    float larguraLua = mix(0.074, 0.033, longe);

    float caminho = 1.0 /
      (1.0 + quadrado(eixoLua / larguraLua));
    float centro = 1.0 /
      (1.0 + quadrado(eixoLua / (larguraLua * 0.39)));

    float centelha = smoothstep(
      0.035,
      0.295,
      0.86 * r1 + 0.75 * r2 + 0.35 * fino +
      0.75 * n.z
    );

    float fio = smoothstep(
      0.115, 0.265,
      0.77 * r1 + r2 + 0.37 * fino
    );

    float forcaLua =
      frenteLua *
      (0.075 + 0.925 * noite) *
      (0.68 + 0.32 * smoothstep(3.0, 10.0, -p.z));

    float reflexoLua =
      forcaLua * (
        caminho * 0.16 +
        centro * 0.11 +
        caminho * caminho * centelha * 0.83 +
        centro * fio * 1.02
      );

    vec3 prata = mix(
      vec3(1.0, 0.81, 0.61),
      vec3(0.91, 0.94, 1.0),
      noite
    );

    cor += prata * reflexoLua;

    // Restos do poente na ondulação.
    vec2 oeste = normalize(vec2(0.39, -1.0));
    float poenteX = faixaLuz(ray, oeste);
    float brilhoSol = 1.0 /
      (1.0 + quadrado((poenteX + desvio) / 0.135));

    brilhoSol *= smoothstep(0.72, 0.98, dot(ray, oeste));
    cor += vec3(1.0, 0.42, 0.146) *
      poente * brilhoSol * (0.115 + 0.59 * centelha);

    // Reflexos das três lamparinas.
    float luzes = 0.0;

    luzes += luzBarco(farois[0], ray, dist, ondinha, centelha);
    luzes += luzBarco(farois[1], ray, dist, ondinha, centelha);
    luzes += luzBarco(farois[2], ray, dist, ondinha, centelha);

    cor += vec3(1.0, 0.48, 0.126) * luzes * (0.29 + 0.71 * noite);

    // Os fogos iluminam mais a água inclinada e os pequenos espelhos.
    float luzFogos =
      0.115 + 0.18 * fresnel +
      0.39 * centelha + 0.18 * fio;

    cor += clarao * luzFogos;

    // Crista revolvida, cauda de espuma e filete da última onda.
    float irregular = 0.46 * r1 + 0.65 * r2 + 0.16 * fino;
    float crista = vMar.z;

    float espumaCrista = smoothstep(
      0.43,
      0.78,
      crista + irregular * 0.71 + b.b * 0.16
    );

    float grumos = smoothstep(
      0.24,
      0.73,
      b.b + 0.42 * a.b + irregular
    );

    float espumaSolta =
      smoothstep(0.09, 0.54, crista) *
      grumos * 0.76;

    float bordaIrregular =
      d + r2 * 0.073 + r1 * 0.042;

    float espumaBorda =
      smoothstep(-0.009, 0.028, bordaIrregular) *
      (1.0 - smoothstep(0.093, 0.24, bordaIrregular));

    float renda =
      (1.0 - smoothstep(0.125, 0.39, d)) *
      smoothstep(0.012, 0.095, d) *
      grumos;

    float mascaraEspuma = clamp(
      max(
        max(espumaCrista, espumaSolta),
        max(espumaBorda, renda)
      ),
      0.0, 1.0
    );

    float sombraEspuma =
      smoothstep(0.17, 0.67, crista) *
      (1.0 - espumaCrista);

    cor *= 1.0 - 0.14 * sombraEspuma;

    vec3 branca = espuma * (
      0.85 + 0.13 * a.g + 0.11 * b.a +
      0.045 * n.z
    );

    branca += clarao * 0.29;
    branca += prata * reflexoLua * 0.15;

    cor = mix(cor, branca, mascaraEspuma * 0.95);

    // O plano calmo desaparece gradualmente na cor do horizonte.
    float nevoa = smoothstep(30.0, 55.0, -p.z);
    cor = mix(cor, horizonte * 0.68, nevoa * 0.49);

    // A parte mais rasa deixa aparecer a areia por baixo da lâmina.
    float opAgua = mix(
      0.47,
      0.995,
      smoothstep(0.02, 1.91, d)
    );

    opAgua = mix(opAgua, 0.987, mascaraEspuma);

    // Verniz de areia molhada contínuo com a lâmina.
    float limiteMolhado = -2.865 + r1 * 0.13 + r2 * 0.068;

    float molhado = 1.0 - smoothstep(
      limiteMolhado - 0.19,
      limiteMolhado,
      p.z
    );

    vec3 verniz = mix(
      vec3(0.092, 0.092, 0.102),
      vec3(0.022, 0.033, 0.071),
      noite
    );

    verniz += prata * reflexoLua * 0.43;
    verniz += ceu * (0.047 + 0.075 * fresnel);
    verniz += clarao * (0.09 + 0.12 * centelha);
    verniz += vec3(0.24, 0.11, 0.039) *
      poente * brilhoSol * (0.18 + centelha);

    cor = mix(verniz, cor, bordaCosta);

    float op = mix(
      molhado * (0.38 + 0.07 * a.g),
      opAgua,
      bordaCosta
    );

    if (op < 0.003) discard;

    gl_FragColor = vec4(max(cor, vec3(0.0)), op);
  }
`;

type GradeMar = {
  mesh: THREE.Mesh;
  aplica: (t: number) => void;
};

function gradeAgua(u: Uniformes): GradeMar {
  const metade: number[] = [0];

  for (let i = 1; i <= 100; i++) {
    metade.push(i * 0.08);
  }

  for (let i = 1; i <= 32; i++) {
    metade.push(8 + i * 0.25);
  }

  for (let i = 1; i <= 26; i++) {
    metade.push(16 + 39 * Math.pow(i / 26, 1.43));
  }

  const xs = [
    ...metade.slice(1).reverse().map(x => -x),
    ...metade,
  ];

  const zs: number[] = [];

  function trecho(a: number, b: number, n: number) {
    for (let i = 0; i < n; i++) {
      zs.push(lerp(a, b, i / n));
    }
  }

  trecho(-55, -14, 18);
  const inicioOnda = zs.length;
  trecho(-14, -8, 32);
  trecho(-8, -4.27, 47);
  trecho(-4.27, -2.69, 47);
  zs.push(-2.69);

  const nx = xs.length;
  const nz = zs.length;
  const total = nx * nz;

  const pos = new Float32Array(total * 3);
  const dados = new Float32Array(total * 4);
  const idx: number[] = [];

  for (let j = 0; j < nz; j++) {
    const z = zs[j];

    const limite = Math.min(
      1,
      Math.sqrt(Math.max(0, 57.65 * 57.65 - z * z)) / 55,
    );

    for (let i = 0; i < nx; i++) {
      const k = j * nx + i;

      pos[k * 3] = xs[i] * limite;
      pos[k * 3 + 1] = NIVEL;
      pos[k * 3 + 2] = z;

      dados[k * 4 + 3] = 10.6;

      if (i < nx - 1 && j < nz - 1) {
        idx.push(
          k, k + nx, k + 1,
          k + 1, k + nx, k + nx + 1,
        );
      }
    }
  }

  const geo = new THREE.BufferGeometry();

  const atributoPos = new THREE.BufferAttribute(pos, 3)
    .setUsage(THREE.DynamicDrawUsage);

  const atributoMar = new THREE.BufferAttribute(dados, 4)
    .setUsage(THREE.DynamicDrawUsage);

  geo.setAttribute('position', atributoPos);
  geo.setAttribute('aMar', atributoMar);
  geo.setIndex(idx);

  geo.boundingSphere = new THREE.Sphere(
    new THREE.Vector3(0, 0, -15),
    59,
  );

  const material = new THREE.ShaderMaterial({
    uniforms: u,
    vertexShader: verticeAgua,
    fragmentShader: fragmentoAgua,
    transparent: true,
    depthWrite: false,
    depthTest: true,
    side: THREE.FrontSide,
    toneMapped: false,
  });

  const mesh = semSombra(new THREE.Mesh(geo, material));
  mesh.name = 'Mar e areia molhada';
  mesh.frustumCulled = false;
  mesh.renderOrder = -10;

  const inversoX = new Float32Array(nx);
  const inversoZ = new Float32Array(nz);

  for (let i = 0; i < nx; i++) {
    inversoX[i] = 1 / (
      xs[Math.min(nx - 1, i + 1)] -
      xs[Math.max(0, i - 1)]
    );
  }

  for (let j = 0; j < nz; j++) {
    inversoZ[j] = 1 / (
      zs[Math.min(nz - 1, j + 1)] -
      zs[Math.max(0, j - 1)]
    );
  }

  function aplica(t: number) {
    for (let i = 0; i < nx; i++) {
      const c = coluna(xs[i], t);

      for (let j = inicioOnda; j < nz; j++) {
        const k = j * nx + i;

        pos[k * 3 + 1] = superficie(c, zs[j], dados, k * 4);
      }
    }

    // Diferenças centrais na grade irregular. As linhas do fundo permanecem
    // inteiramente planas e compartilham os vértices da região ondulada.
    for (let j = inicioOnda; j < nz; j++) {
      const anterior = Math.max(0, j - 1) * nx;
      const seguinte = Math.min(nz - 1, j + 1) * nx;

      for (let i = 0; i < nx; i++) {
        const k = j * nx + i;

        const esquerda = i === 0 ? k : k - 1;
        const direita = i === nx - 1 ? k : k + 1;

        dados[k * 4] = (
          pos[direita * 3 + 1] -
          pos[esquerda * 3 + 1]
        ) * inversoX[i];

        dados[k * 4 + 1] = (
          pos[(seguinte + i) * 3 + 1] -
          pos[(anterior + i) * 3 + 1]
        ) * inversoZ[j];
      }
    }

    atributoPos.needsUpdate = true;
    atributoMar.needsUpdate = true;
  }

  return { mesh, aplica };
}

// -----------------------------------------------------------------------------
// Espuma de massa em relevo.
//
// Uma única malha instanciada. Os grumos acompanham a posição analítica das
// cristas e diminuem até sumir antes que a próxima onda ocupe seu lugar.
// -----------------------------------------------------------------------------

function espumaDeMassa(u: Uniformes) {
  const material = new THREE.ShaderMaterial({
    uniforms: u,
    toneMapped: false,

    vertexShader: /* glsl */ `
      varying vec3 vNormal;
      varying vec3 vMundo;
      varying float vTom;

      void main() {
        vec4 p = instanceMatrix * vec4(position, 1.0);
        vec4 mundo = modelMatrix * p;

        mat3 im = mat3(instanceMatrix);
        vec3 escala2 = vec3(
          dot(im[0], im[0]),
          dot(im[1], im[1]),
          dot(im[2], im[2])
        );

        vec3 n = im * (normal / max(escala2, vec3(0.00000001)));

        vNormal = normalize(mat3(modelMatrix) * n);
        vMundo = mundo.xyz;
        vTom = 0.5 + 0.5 * sin(instanceMatrix[3].x * 73.67);

        gl_Position = projectionMatrix * viewMatrix * mundo;
      }
    `,

    fragmentShader: cabecalho + /* glsl */ `
      varying vec3 vNormal;
      varying vec3 vMundo;
      varying float vTom;

      void main() {
        vec3 n = normalize(vNormal);
        vec3 l = normalize(lua - vMundo);
        vec3 v = normalize(cameraPosition - vMundo);

        float luz = max(0.0, dot(n, l));
        float topo = max(0.0, n.y);
        float borda = 1.0 - max(0.0, dot(n, v));

        float gr = texture2D(
          textura, vMundo.xz * 2.6 + vMundo.yy * 0.7
        ).a - 0.5;

        vec3 cor = espuma * (
          0.60 + 0.21 * topo + 0.14 * luz +
          0.056 * vTom + 0.045 * gr
        );

        cor += vec3(0.075, 0.086, 0.091) * borda * borda;
        cor += clarao * (0.14 + 0.21 * topo);

        gl_FragColor = vec4(cor, 1.0);
      }
    `,
  });

  const geo = new THREE.SphereGeometry(1, 8, 6);
  const elementos: {
    x: number;
    r: number;
    lateral: number;
    s: number;
    tipo: number;
    fase: number;
    rot: number;
  }[] = [];

  function fileira(n: number, tipo: number, semente: number) {
    for (let i = 0; i < n; i++) {
      const s = semente + i * 11.13;
      const x = -11 + 22 * (i + rnd(s + 1) * 0.81) / n;

      const grupoK =
        0.57 +
        0.28 * Math.sin(x * 3.41 + tipo * 2.9) +
        0.15 * Math.sin(x * 7.21 + tipo);

      if (rnd(s + 2) > 0.48 + 0.52 * grupoK) continue;

      elementos.push({
        x,
        r: (tipo === 0 ? 0.021 : 0.031) +
          rnd(s + 3) * (tipo === 0 ? 0.037 : 0.057),
        lateral: rnd(s + 4),
        s: 0.71 + rnd(s + 5) * 0.76,
        tipo,
        fase: TAU * rnd(s + 6),
        rot: (rnd(s + 7) - 0.5) * 0.69,
      });
    }
  }

  fileira(241, 0, 100);
  fileira(215, 1, 3000);
  fileira(104, 2, 6000);

  const mesh = semSombra(
    new THREE.InstancedMesh(geo, material, elementos.length),
  );

  mesh.name = 'Espuma em relevo';
  mesh.frustumCulled = false;
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);

  const dummy = new THREE.Object3D();

  function aplica(t: number) {
    let quantidade = 0;

    for (const p of elementos) {
      const x = p.x + 0.017 * Math.sin(t * 1.04 + p.fase);
      const c = coluna(x, t);

      let z: number;
      let tamanho: number;
      let r: number;

      if (p.tipo === 0) {
        z = c.frente - 0.038 - p.lateral * 0.135;

        tamanho =
          0.78 +
          0.14 * Math.sin(c.fase + p.fase) +
          0.08 * Math.sin(t * 2.1 + p.fase);

        r = tamanho * p.r;
      } else {
        // A crista mais próxima do centro da zona de arrebentação.
        const n = Math.round(
          (c.fase + (5.52 - 3.4) * c.k) / TAU,
        );

        const zCrista = -3.4 + (c.fase - n * TAU) / c.k;

        z = zCrista +
          (p.tipo === 1
            ? (p.lateral - 0.54) * 0.285
            : -0.14 - p.lateral * 0.41);

        tamanho =
          quebra(zCrista) *
          suave((zCrista + 7.43) / 0.43) *
          (1 - suave((zCrista + 4.05) / 0.49));

        tamanho *= 0.85 + 0.15 * Math.sin(t * 1.57 + p.fase);

        r = p.r * tamanho * (p.tipo === 2 ? 0.66 : 1);
      }

      if (r < 0.0035) continue;

      const y = superficie(c, z);

      dummy.position.set(x, y - r * 0.14, z);
      dummy.rotation.set(
        0.05 * Math.sin(p.fase + t),
        p.rot,
        0.08 * Math.sin(p.fase),
      );

      dummy.scale.set(
        r * (1.13 + p.s * 0.33),
        r * (p.tipo === 0 ? 0.43 : 0.54),
        r * p.s,
      );

      dummy.updateMatrix();
      mesh.setMatrixAt(quantidade++, dummy.matrix);
    }

    mesh.count = quantidade;
    mesh.instanceMatrix.needsUpdate = true;
  }

  return { mesh, aplica };
}

// -----------------------------------------------------------------------------
// Embarcações
// -----------------------------------------------------------------------------

type Barco = {
  g: THREE.Group;
  x: number;
  z: number;
  giro: number;
  fase: number;
  escala: number;
  lampada: THREE.Vector3;
  halo: THREE.Sprite;
};

/**
 * Casco com proa e popa levantadas. Cada anel tem meia largura,
 * altura e meia boca próprias.
 */
function casco(
  aneis: [number, number, number][],
  material: THREE.Material,
  n = 28,
): THREE.Mesh {
  const pos: number[] = [];
  const uv: number[] = [];
  const idx: number[] = [];

  for (let j = 0; j < aneis.length; j++) {
    const [a, y, b] = aneis[j];

    for (let i = 0; i <= n; i++) {
      const ang = i / n * TAU;
      const co = Math.cos(ang);
      const si = Math.sin(ang);

      const x = a * co;
      const z = b * si * (1 - 0.26 * co * co);
      const ponta = Math.pow(Math.abs(co), 4);

      pos.push(
        x,
        y + ponta * (0.065 + 0.018 * co),
        z,
      );

      uv.push(i / n, j / (aneis.length - 1));

      if (j < aneis.length - 1 && i < n) {
        const k = j * (n + 1) + i;

        idx.push(
          k, k + n + 1, k + 1,
          k + 1, k + n + 1, k + n + 2,
        );
      }
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();

  return malha(geo, material);
}

function haste(
  a: Vec,
  b: Vec,
  raio: number,
  material: THREE.Material,
): THREE.Mesh {
  const p = new THREE.Vector3(...a);
  const q = new THREE.Vector3(...b);
  const eixo = q.clone().sub(p);
  const meio = p.clone().lerp(q, 0.5);

  const m = cil(
    raio,
    raio,
    eixo.length(),
    material,
    [meio.x, meio.y, meio.z],
    [0, 0, 0],
    8,
  );

  m.quaternion.setFromUnitVectors(
    new THREE.Vector3(0, 1, 0),
    eixo.normalize(),
  );

  return m;
}

let haloCache: THREE.DataTexture | undefined;

function texturaHalo(): THREE.DataTexture {
  if (haloCache) return haloCache;

  const n = 64;
  const dados = new Uint8Array(n * n * 4);

  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const dx = ((x + 0.5) / n - 0.5) * 2;
      const dy = ((y + 0.5) / n - 0.5) * 2;
      const r = Math.sqrt(dx * dx + dy * dy);
      const k = (y * n + x) * 4;

      const a = (1 - suave(r)) *
        (0.72 * Math.exp(-r * 5.7) + 0.28 * Math.exp(-r * 1.7));

      dados[k] = 255;
      dados[k + 1] = 255;
      dados[k + 2] = 255;
      dados[k + 3] = Math.round(a * 255);
    }
  }

  haloCache = new THREE.DataTexture(dados, n, n, THREE.RGBAFormat);
  haloCache.magFilter = THREE.LinearFilter;
  haloCache.minFilter = THREE.LinearFilter;
  haloCache.needsUpdate = true;

  return haloCache;
}

function barquinho(
  x: number,
  z: number,
  giro: number,
  escala: number,
  fase: number,
  tinta: string,
  tipo: number,
): Barco {
  const raiz = grupo();

  const madeira = mat('#67443b', { rug: 0.79, relevo: 0.75 });
  const cor = mat(tinta, { rug: 0.63, relevo: 0.86 });
  const claro = mat('#e8cda0', { rug: 0.71, relevo: 0.72 });
  const escuro = mat('#25273b', { rug: 0.77, relevo: 0.56 });

  const luz = new THREE.MeshBasicMaterial({
    color: new THREE.Color(2.8, 1.43, 0.36),
    toneMapped: false,
  });

  raiz.add(
    casco([
      [0.035, -0.104, 0.012],
      [0.29, -0.081, 0.062],
      [0.44, -0.024, 0.121],
      [0.52, 0.079, 0.155],
      [0.535, 0.117, 0.16],
    ], cor),

    casco([
      [0.532, 0.108, 0.159],
      [0.548, 0.123, 0.166],
      [0.547, 0.143, 0.166],
      [0.519, 0.151, 0.149],
      [0.50, 0.131, 0.134],
    ], claro),

    casco([
      [0.50, 0.131, 0.134],
      [0.42, 0.067, 0.114],
      [0.23, 0.046, 0.083],
      [0.005, 0.042, 0.003],
    ], escuro),
  );

  for (const xx of [-0.251, 0.045, 0.284]) {
    raiz.add(
      caixa(
        0.065, 0.025, 0.235,
        madeira,
        [xx, 0.135, 0],
        [0, 0, 0],
        0.009,
      ),
    );
  }

  const mx = tipo === 1 ? 0.15 : -0.11;
  const altura = tipo === 2 ? 0.58 : 0.73;
  const lampada = new THREE.Vector3(mx + 0.083, altura - 0.067, 0.025);

  raiz.add(
    haste([mx, 0.072, 0], [mx - 0.018, altura, 0], 0.013, madeira),
    haste(
      [mx - 0.021, altura - 0.018, 0],
      [mx + 0.096, altura - 0.018, 0],
      0.009, madeira,
    ),
    haste(
      [mx + 0.083, altura - 0.018, 0.025],
      [lampada.x, lampada.y, lampada.z],
      0.005, escuro,
    ),
    haste(
      [mx - 0.018, altura - 0.055, 0],
      [-0.43, 0.165, 0],
      0.0048, madeira,
    ),
    haste(
      [mx - 0.018, altura - 0.055, 0],
      [0.454, 0.169, 0],
      0.0048, madeira,
    ),
    esf(
      0.034, luz,
      [lampada.x, lampada.y, lampada.z],
      [0.86, 1.14, 0.86],
      [0, 0, 0],
      12,
    ),
    cil(
      0.034, 0.039, 0.016, escuro,
      [lampada.x, lampada.y + 0.038, lampada.z],
      [0, 0, 0],
      12,
    ),
  );

  if (tipo !== 2) {
    const cx = tipo === 0 ? 0.175 : -0.164;

    for (const dx of [-0.14, 0.14]) {
      for (const dz of [-0.105, 0.105]) {
        raiz.add(
          haste(
            [cx + dx, 0.125, dz],
            [cx + dx * 0.93, 0.345, dz * 0.94],
            0.008,
            madeira,
          ),
        );
      }
    }

    raiz.add(
      caixa(
        0.377, 0.047, 0.298,
        tipo === 0 ? cor : claro,
        [cx, 0.359, 0],
        [0, 0, -0.026],
        0.020,
      ),
    );
  }

  if (tipo === 1 || tipo === 2) {
    raiz.add(
      recorte(
        [[0, 0], [-0.158, -0.028], [-0.102, -0.076], [0, -0.081]],
        0.006,
        cor,
        [mx - 0.019, altura + 0.018, 0],
        [0.07, -0.13, 0.055],
      ),
    );
  }

  const g = estatico(raiz);
  g.name = `Barquinho ${tipo + 1}`;
  g.scale.setScalar(escala);

  const haloMaterial = new THREE.SpriteMaterial({
    map: texturaHalo(),
    color: new THREE.Color(1.0, 0.43, 0.092),
    transparent: true,
    opacity: 0.83,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    toneMapped: false,
  });

  const halo = new THREE.Sprite(haloMaterial);
  halo.position.copy(lampada);
  halo.scale.set(0.43, 0.43, 1);
  halo.renderOrder = 4;

  g.add(halo);

  return { g, x, z, giro, fase, escala, lampada, halo };
}

function navio(): THREE.Group {
  const raiz = grupo();

  const cascoAzul = mat('#252c43', { rug: 0.74, relevo: 0.36 });
  const pintura = mat('#7c4845', { rug: 0.77, relevo: 0.4 });
  const convés = mat('#838298', { rug: 0.81, relevo: 0.32 });

  const parteBaixa = casco([
    [0.04, -0.13, 0.01],
    [0.38, -0.08, 0.091],
    [0.53, 0.06, 0.162],
    [0.58, 0.15, 0.185],
  ], cascoAzul, 32);

  parteBaixa.scale.set(3.45, 1.32, 1.9);
  raiz.add(parteBaixa);

  const faixa = casco([
    [0.577, 0.142, 0.184],
    [0.585, 0.166, 0.187],
    [0.574, 0.18, 0.175],
    [0.04, 0.178, 0.01],
  ], pintura, 32);

  faixa.scale.set(3.45, 1.32, 1.9);
  raiz.add(faixa);

  raiz.add(
    caixa(0.68, 0.225, 0.45, convés, [-1.02, 0.362, 0], [0, 0, 0], 0.034),
    caixa(0.45, 0.16, 0.38, convés, [-1.095, 0.536, 0], [0, 0, 0], 0.026),
    caixa(0.52, 0.036, 0.43, cascoAzul, [-1.08, 0.627, 0], [0, 0, 0], 0.014),
    caixa(0.184, 0.29, 0.195, pintura, [-1.29, 0.713, 0], [0, 0, 0.11], 0.028),
    caixa(0.194, 0.065, 0.204, cascoAzul, [-1.307, 0.856, 0], [0, 0, 0.11], 0.018),
    haste([-0.68, 0.235, 0], [-0.68, 0.842, 0], 0.016, cascoAzul),
    haste([-0.87, 0.745, 0], [-0.47, 0.745, 0], 0.012, cascoAzul),
    haste([1.28, 0.24, 0], [1.28, 0.615, 0], 0.014, cascoAzul),
    haste([1.28, 0.575, 0], [1.66, 0.305, 0], 0.009, cascoAzul),
  );

  for (let i = 0; i < 3; i++) {
    raiz.add(
      caixa(
        0.481, 0.122, 0.43,
        i === 1 ? pintura : cascoAzul,
        [-0.261 + i * 0.532, 0.297, 0],
        [0, 0, 0],
        0.018,
      ),
    );
  }

  const g = estatico(raiz);
  g.position.set(-17.55, NIVEL, -40.6);
  g.rotation.y = -0.18;
  g.scale.setScalar(0.84);
  g.name = 'Navio distante';

  return g;
}

// -----------------------------------------------------------------------------
// Montagem
// -----------------------------------------------------------------------------

export class Mar {
  g: THREE.Group;

  private readonly u: Uniformes;
  private readonly agua: GradeMar;
  private readonly bolhas: ReturnType<typeof espumaDeMassa>;
  private readonly barcos: Barco[];
  private readonly cargueiro: THREE.Group;
  private readonly pontos: THREE.Mesh;

  constructor() {
    this.g = grupo();
    this.g.name = 'Mar, céu e horizonte';

    this.u = uniformes();

    this.pontos = estrelas(this.u);
    this.agua = gradeAgua(this.u);
    this.bolhas = espumaDeMassa(this.u);

    this.barcos = [
      barquinho(-5.68, -11.85, -0.24, 0.91, 0.37, '#a74d42', 0),
      barquinho(3.62, -10.42, 0.35, 0.82, 2.13, '#337b80', 1),
      barquinho(-1.22, -18.65, -0.43, 0.94, 4.28, '#b47c42', 2),
    ];

    this.cargueiro = navio();

    this.g.add(
      cupula(this.u),
      this.pontos,
      luaDeMassa(this.u),
      nuvens(this.u),
      costa(this.u),
      this.cargueiro,
      this.agua.mesh,
      this.bolhas.mesh,
      ...this.barcos.map(b => b.g),
    );

    this.aplica(0, {
      hora: 3,
      clarao: 0,
      cor: '#ffffff',
    });
  }

  aplica(t: number, e: Estado): void {
    const hora = clamp(e.hora, 1, 3);

    const tarde = suave(hora - 1);
    const noite = suave((hora - 1.985) / 0.845);
    const poente =
      suave((hora - 1.03) / 0.93) *
      (1 - suave((hora - 2.035) / 0.72));

    this.u.tempo.value = t;
    this.u.noite.value = noite;
    this.u.poente.value = poente;

    for (const nome of nomes) {
      const destino = this.u[nome].value as THREE.Color;
      const pal = cores[nome];

      destino.copy(pal[0])
        .lerp(pal[1], tarde)
        .lerp(pal[2], noite);
    }

    const flash = this.u.clarao.value as THREE.Color;

    flash.set(e.cor);
    flash.multiplyScalar(clamp(e.clarao) * 0.36);

    this.pontos.visible = noite > 0.012;

    this.agua.aplica(t);
    this.bolhas.aplica(t);

    const farois = this.u.farois.value as THREE.Vector3[];

    for (let i = 0; i < this.barcos.length; i++) {
      const b = this.barcos[i];
      const f = b.fase;

      const x = b.x +
        0.061 * Math.sin(t * 0.28 + f) +
        0.014 * Math.sin(t * 0.73 + f);

      const z = b.z +
        0.095 * Math.sin(t * 0.39 + f * 1.3);

      const y = alturaMar(x, z, t);
      const dx = 0.31 * b.escala;
      const dz = 0.17 * b.escala;

      const inclinacaoX = (
        alturaMar(x + dx, z, t) -
        alturaMar(x - dx, z, t)
      ) / (2 * dx);

      const inclinacaoZ = (
        alturaMar(x, z + dz, t) -
        alturaMar(x, z - dz, t)
      ) / (2 * dz);

      const balanco =
        0.019 * Math.sin(t * 1.47 + f) +
        0.009 * Math.sin(t * 0.79 + f * 2.2);

      b.g.position.set(
        x,
        y + 0.009 * Math.sin(t * 1.24 + f),
        z,
      );

      b.g.rotation.set(
        -Math.atan(inclinacaoZ) * 0.79 + balanco,
        b.giro + 0.072 * Math.sin(t * 0.31 + f),
        Math.atan(inclinacaoX) * 0.86 +
          0.027 * Math.sin(t * 1.08 + f * 1.4),
        'YXZ',
      );

      const lampada = farois[i];

      lampada.copy(b.lampada)
        .multiplyScalar(b.escala)
        .applyQuaternion(b.g.quaternion)
        .add(b.g.position);

      const halo = b.halo.material as THREE.SpriteMaterial;

      halo.opacity =
        (0.19 + 0.69 * noite) *
        (0.965 + 0.035 * Math.sin(t * 2.4 + f));

      const tamanhoHalo =
        0.39 + noite * 0.085 + 0.013 * Math.sin(t * 1.57 + f);

      b.halo.scale.set(tamanhoHalo, tamanhoHalo, 1);
    }

    this.cargueiro.position.y = NIVEL + 0.008 * Math.sin(t * 0.47);
    this.cargueiro.rotation.z = 0.0037 * Math.sin(t * 0.53 + 0.8);
    this.cargueiro.rotation.x = 0.0041 * Math.sin(t * 0.39 + 1.2);
  }
}
