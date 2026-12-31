// fogo.ts
import * as THREE from 'three';
import { clamp, malha, pinta, rnd } from './base';

const PI = Math.PI;
const TAU = 2 * PI;

// Ruído periódico compartilhado pelas chamas e pelo desgaste da lata.
const TAM = 128;
const dadosRuido = new Uint8Array(TAM * TAM * 4);

for (let i = 0; i < TAM * TAM; i++) {
  dadosRuido[i * 4] = Math.floor(rnd(731 + i * 1.371) * 255);
  dadosRuido[i * 4 + 1] = Math.floor(rnd(2531 + i * 2.713) * 255);
  dadosRuido[i * 4 + 2] = Math.floor(rnd(9137 + i * 3.117) * 255);
  dadosRuido[i * 4 + 3] = 255;
}

const ruidoGPU = new THREE.DataTexture(
  dadosRuido,
  TAM,
  TAM,
  THREE.RGBAFormat,
  THREE.UnsignedByteType
);

ruidoGPU.wrapS = THREE.RepeatWrapping;
ruidoGPU.wrapT = THREE.RepeatWrapping;
ruidoGPU.minFilter = THREE.LinearFilter;
ruidoGPU.magFilter = THREE.LinearFilter;
ruidoGPU.generateMipmaps = false;
ruidoGPU.needsUpdate = true;

function ruido(
  u: number,
  v: number,
  nx: number,
  ny: number
): number {
  const x = u * nx;
  const y = v * ny;
  const ix = Math.floor(x);
  const iy = Math.floor(y);
  const fx = x - ix;
  const fy = y - iy;
  const sx = fx * fx * (3 - 2 * fx);
  const sy = fy * fy * (3 - 2 * fy);
  const x0 = ((ix % nx) + nx) % nx;
  const x1 = (x0 + 1) % nx;
  const y0 = iy & 127;
  const y1 = (iy + 1) & 127;

  const a = dadosRuido[((x0 & 127) + y0 * TAM) * 4];
  const b = dadosRuido[((x1 & 127) + y0 * TAM) * 4];
  const c = dadosRuido[((x0 & 127) + y1 * TAM) * 4];
  const d = dadosRuido[((x1 & 127) + y1 * TAM) * 4];

  return ((a + (b - a) * sx) * (1 - sy) +
    (c + (d - c) * sx) * sy) / 255;
}

function macio(x: number): number {
  const t = clamp(x);
  return t * t * (3 - 2 * t);
}

// -----------------------------------------------------------------------------
// Chamas, fumaça e partículas
// -----------------------------------------------------------------------------

const ruidoGLSL = /* glsl */ `
  uniform sampler2D ruidoMapa;

  vec2 ruido2(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);

    return texture2D(
      ruidoMapa,
      (i + f + 0.5) / 128.0
    ).rg * 2.0 - 1.0;
  }

  vec2 fbm3(vec2 p) {
    mat2 giro = mat2(0.84, 0.54, -0.54, 0.84);

    vec2 n = 0.57 * ruido2(p);
    p = giro * p * 2.08 + vec2(17.3, 8.7);
    n += 0.28 * ruido2(p);
    p = giro * p * 2.04 + vec2(5.1, 21.8);
    n += 0.15 * ruido2(p);

    return n;
  }
`;

const verticeFogo = /* glsl */ `
  uniform float tempo;
  uniform float altura;
  uniform float raio;
  uniform float forca;

  attribute vec3 sorte;

  varying vec2 vP;
  varying float vCamada;
  varying float vAlpha;
  varying float vTom;

  void main() {
    float id = position.z;

    vec3 centro = modelViewMatrix[3].xyz;
    float escala = length(modelViewMatrix[1].xyz);
    vec3 cima = normalize(modelViewMatrix[1].xyz);
    vec3 frente = normalize(-centro);

    vec3 direita = cross(cima, frente);

    if (dot(direita, direita) < 0.0001) {
      direita = modelViewMatrix[0].xyz;
    }

    direita = normalize(direita);
    vec3 normal = normalize(cross(direita, cima));

    vec3 pos = centro;

    vCamada = id;
    vP = position.xy;
    vAlpha = 1.0;
    vTom = sorte.x;

    if (id < 1.5) {
      // Três lâminas em profundidades diferentes.
      float largura = raio * (1.22 + 0.10 * min(forca, 1.4));
      largura *= mix(0.67, 1.0, smoothstep(0.1, 0.39, forca));

      float lateral = abs(id);
      float curva = sin(tempo * 3.1 + id * 3.7);

      float x = position.x * largura * (1.0 - lateral * 0.16);
      x += id * raio * 0.115;
      x += curva * raio * 0.055 * position.y;

      float y = position.y * altura * 1.09;
      y *= 1.0 - lateral * 0.115;

      float z = id * raio * 0.44;

      pos += escala * (
        direita * x +
        cima * y +
        normal * z
      );
    } else if (id < 2.5) {
      // A fumaça fica atrás da frente luminosa.
      float h = position.y;
      float largura = raio * (1.08 + 0.98 * h);
      float deriva = raio * (
        0.35 * h +
        0.24 * sin(tempo * 0.68 + h * 4.1) * h
      );

      float y = altura * 0.30 +
        h * (altura * 0.85 + raio * 3.05);

      pos += escala * (
        direita * (position.x * largura + deriva) +
        cima * y -
        normal * raio * 0.67
      );
    } else {
      // Fragmentos de papel com fases independentes.
      float vida = 1.85 + sorte.x * 2.35;
      float ciclo = tempo / vida + sorte.y;
      float u = fract(ciclo);
      float volta = floor(ciclo);

      float a = sorte.z * 6.2831853 + volta * 2.39996;
      float fase = a + u * (1.1 + sorte.x * 1.9);

      float d = raio * (
        0.28 + sorte.y * 0.50 + u * (0.80 + sorte.z)
      );

      float x = cos(fase) * d +
        sin(tempo * 1.42 + a) * raio * u * 0.37;

      float z = sin(fase) * d;

      float y = u * (
        altura * 1.25 + raio * (2.4 + sorte.x * 2.4)
      );

      y += raio * 0.08 * sin(tempo * 2.1 + a) * u;

      vec3 deslocamento = (
        modelViewMatrix * vec4(x, y, z, 0.0)
      ).xyz;

      float giro = a + tempo * (0.55 + sorte.y * 1.15);
      float dobra = cos(a * 1.7 + tempo * (1.2 + sorte.z));

      vec2 p = vec2(position.x, position.y * 2.0 - 1.0);

      p.x *= 0.69 + 0.25 * p.y * (sorte.y - 0.5);
      p.y += 0.16 * position.x * sorte.z;

      p.x *= 0.18 + 0.82 * abs(dobra);

      float cg = cos(giro);
      float sg = sin(giro);
      p = mat2(cg, sg, -sg, cg) * p;

      float tamanho = raio * (0.022 + 0.041 * sorte.x);
      tamanho *= 1.0 - u * 0.30;

      pos += deslocamento;
      pos.xy += p * tamanho * escala;

      vAlpha = smoothstep(0.01, 0.13, u) *
        (1.0 - smoothstep(0.65, 1.0, u));

      vAlpha *= smoothstep(
        0.03,
        0.42,
        forca - sorte.z * 0.16
      );

      vTom = 0.35 + 0.65 * abs(dobra);
    }

    gl_Position = projectionMatrix * vec4(pos, 1.0);
  }
`;

const fragmentoChama = /* glsl */ `
  uniform float tempo;
  uniform float forca;

  varying vec2 vP;
  varying float vCamada;

  ${ruidoGLSL}

  void main() {
    float h = vP.y;
    float camada = vCamada;
    float lateral = abs(camada);

    float t = tempo * (1.08 + 0.105 * forca);
    float semente = camada * 19.73;

    float x = vP.x;

    // A deformação sobe em velocidades diferentes da chama.
    vec2 n = fbm3(vec2(
      x * 2.10 + semente + 0.13 * sin(t * 1.6),
      h * 2.65 - t * 1.78 + semente * 0.39
    ));

    x += n.x * (0.075 + 0.37 * h);
    x += h * h * (
      0.095 * sin(t * 2.27 + camada * 1.7) +
      0.047 * sin(t * 4.13 + camada)
    );

    vec2 p = vec2(
      x * 5.25 + semente * 0.83,
      h * 4.18 - t * 3.07
    ) + n * 0.82;

    vec2 fino = 0.68 * ruido2(p) +
      0.32 * ruido2(p * 2.17 + vec2(9.2, 14.8));

    float v = h +
      n.y * (0.055 + h * 0.245) +
      fino.y * (0.027 + h * 0.115);

    float pulso = 0.035 * sin(t * 5.4 + camada * 2.9);

    float eixo = x +
      0.052 * sin(h * 7.2 - t * 2.4 + semente) +
      0.067 * camada;

    float central = (0.935 + pulso - v) * 0.43 -
      abs(eixo);

    float esq = (
      0.69 + 0.105 * sin(t * 2.8 + semente) - v
    ) * 0.34 - abs(
      x + 0.435 - h * 0.18 +
      n.y * 0.085
    );

    float dir = (
      0.615 + 0.13 * sin(t * 3.17 + 2.1 + semente) - v
    ) * 0.39 - abs(
      x - 0.405 + h * 0.105 -
      n.x * 0.075
    );

    float base = 0.745 - abs(x) - v * 1.68;

    float campo = max(
      max(central, base),
      max(esq, dir)
    );

    // A erosão abre vazios entre as línguas.
    campo += fino.x * (0.040 + h * 0.105);
    campo += n.x * 0.030;

    float chama = smoothstep(-0.036, 0.035, campo);

    float borda = 1.0 - smoothstep(
      0.0,
      0.155,
      abs(campo)
    );

    float halo = 1.0 - smoothstep(
      -0.025,
      0.19,
      -campo
    );

    float recorte = smoothstep(0.0, 0.025, h) *
      (1.0 - smoothstep(0.895, 1.0, h)) *
      (1.0 - smoothstep(0.82, 1.0, abs(vP.x)));

    float calor = clamp(
      0.70 - v * 0.76 +
      campo * 1.02 +
      fino.y * 0.085 -
      lateral * 0.095,
      0.0,
      1.0
    );

    vec3 vermelho = vec3(0.87, 0.026, 0.002);
    vec3 laranja = vec3(1.62, 0.247, 0.009);
    vec3 ouro = vec3(1.93, 0.835, 0.075);
    vec3 nucleo = vec3(2.10, 1.66, 0.61);

    vec3 cor = mix(
      vermelho,
      laranja,
      smoothstep(0.015, 0.43, calor)
    );

    cor = mix(
      cor,
      ouro,
      smoothstep(0.39, 0.76, calor)
    );

    cor = mix(
      cor,
      nucleo,
      smoothstep(0.73, 1.0, calor)
    );

    float intensidade = mix(
      0.20,
      1.0,
      smoothstep(0.09, 0.55, forca)
    );

    intensidade *= 0.94 + 0.06 * min(forca, 2.0);

    float peso = mix(0.79, 0.345, lateral);

    vec3 luz = cor * chama;
    luz += vec3(0.43, 0.049, 0.002) *
      (halo * 0.24 + borda * 0.12);

    float alpha = recorte * peso * intensidade;

    if (alpha * (chama + halo) < 0.002) discard;

    gl_FragColor = vec4(luz, alpha);

    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

const fragmentoAr = /* glsl */ `
  uniform float tempo;
  uniform float forca;

  varying vec2 vP;
  varying float vCamada;
  varying float vAlpha;
  varying float vTom;

  ${ruidoGLSL}

  void main() {
    if (vCamada > 2.5) {
      vec2 p = vec2(vP.x, vP.y * 2.0 - 1.0);

      float corte = max(
        abs(p.x) + 0.15 * p.y,
        abs(p.y) + 0.17 * p.x
      );

      corte += 0.18 * abs(p.x + p.y * 0.6);

      float a = 1.0 - smoothstep(0.81, 1.03, corte);
      a *= vAlpha;

      if (a < 0.018) discard;

      vec3 papel = mix(
        vec3(0.011, 0.008, 0.007),
        vec3(0.115, 0.083, 0.061),
        vTom * (0.65 + p.y * 0.22)
      );

      gl_FragColor = vec4(papel, 0.91 * a);
    } else {
      float h = vP.y;
      float x = vP.x;
      float t = tempo * 0.53;

      vec2 n = fbm3(vec2(
        x * 2.65 + 7.3,
        h * 3.3 - t
      ));

      x += n.x * (0.21 + 0.27 * h);

      float bruma = ruido2(
        vec2(x * 5.1, h * 6.0 - t * 1.55) +
        n * 0.71
      ).x;

      float largura = 0.28 + 0.30 * h + n.y * 0.14;

      float volume = 1.0 - smoothstep(
        0.0,
        max(0.07, largura),
        abs(x)
      );

      volume *= smoothstep(0.03, 0.32, h);
      volume *= 1.0 - smoothstep(0.55, 1.0, h);
      volume *= 1.0 - smoothstep(0.80, 1.0, abs(vP.x));

      float densidade = clamp(
        0.52 + n.y * 0.75 + bruma * 0.29,
        0.0,
        1.0
      );

      float a = volume * densidade *
        (0.105 + 0.045 * min(forca, 1.5));

      if (a < 0.002) discard;

      vec3 cor = mix(
        vec3(0.046, 0.032, 0.026),
        vec3(0.014, 0.016, 0.021),
        smoothstep(0.05, 0.65, h)
      );

      gl_FragColor = vec4(cor, a);
    }

    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

function laminas(ids: number[]): THREE.BufferGeometry {
  const pos: number[] = [];
  const sorte: number[] = [];
  const indices: number[] = [];

  for (const id of ids) {
    const k = pos.length / 3;
    const a = rnd(117 + id * 13.91);
    const b = rnd(251 + id * 17.73);
    const c = rnd(379 + id * 23.49);

    pos.push(
      -1, 0, id,
       1, 0, id,
       1, 1, id,
      -1, 1, id
    );

    for (let j = 0; j < 4; j++) {
      sorte.push(a, b, c);
    }

    indices.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('sorte', new THREE.Float32BufferAttribute(sorte, 3));
  g.setIndex(indices);

  return g;
}

export class Fogo {
  g = new THREE.Group();
  luz = new THREE.PointLight('#ff8a3a', 3, 9, 1.3);

  private readonly tempo = { value: 0 };
  private readonly altura = { value: 0.30 };
  private readonly potencia = { value: 1 };

  private readonly fagulhas: THREE.InstancedMesh;
  private readonly auxiliar = new THREE.Object3D();
  private readonly direcao = new THREE.Vector3();
  private readonly vertical = new THREE.Vector3(0, 1, 0);
  private readonly cor = new THREE.Color();

  constructor(private readonly raio: number) {
    const uniforms = {
      tempo: this.tempo,
      altura: this.altura,
      forca: this.potencia,
      raio: { value: raio },
      ruidoMapa: { value: ruidoGPU }
    };

    const chama = new THREE.Mesh(
      laminas([-1, 0, 1]),
      new THREE.ShaderMaterial({
        uniforms,
        vertexShader: verticeFogo,
        fragmentShader: fragmentoChama,
        blending: THREE.AdditiveBlending,
        transparent: true,
        depthWrite: false,
        depthTest: true,
        toneMapped: false,
        fog: false,
        side: THREE.FrontSide
      })
    );

    chama.name = 'Línguas de fogo';
    chama.frustumCulled = false;
    chama.renderOrder = 2;

    const ar = new THREE.Mesh(
      laminas([2, ...Array.from({ length: 15 }, (_, i) => i + 3)]),
      new THREE.ShaderMaterial({
        uniforms,
        vertexShader: verticeFogo,
        fragmentShader: fragmentoAr,
        transparent: true,
        depthWrite: false,
        depthTest: true,
        toneMapped: false,
        fog: false,
        side: THREE.FrontSide
      })
    );

    ar.name = 'Fumaça e cinzas suspensas';
    ar.frustumCulled = false;
    ar.renderOrder = 1;

    this.fagulhas = new THREE.InstancedMesh(
      new THREE.OctahedronGeometry(1, 0),
      new THREE.MeshBasicMaterial({
        color: 0xffffff,
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        toneMapped: false,
        fog: false
      }),
      48
    );

    this.fagulhas.name = 'Fagulhas';
    this.fagulhas.frustumCulled = false;
    this.fagulhas.renderOrder = 3;
    this.fagulhas.instanceMatrix.setUsage(THREE.DynamicDrawUsage);

    this.luz.castShadow = true;
    this.luz.shadow.mapSize.set(512, 512);
    this.luz.shadow.camera.far = 7;
    this.luz.shadow.bias = -0.003;
    this.luz.shadow.radius = 5;
    this.luz.position.set(0, 0.2, 0.32);

    this.g.add(ar, chama, this.fagulhas, this.luz);
    this.aplica(0, 1);
  }

  aplica(t: number, forca: number): void {
    const f = Math.max(0, forca);

    this.tempo.value = t;
    this.potencia.value = f;

    const h = f <= 0.3
      ? 0.105 + 0.195 * clamp((f - 0.1) / 0.2)
      : 0.30 + 0.45 * clamp((f - 0.3) / 1.7);

    this.altura.value = h;

    const r = this.raio;
    const o = this.auxiliar;
    const quantidade = 6 + 42 * clamp((f - 0.1) / 1.45);

    for (let i = 0; i < this.fagulhas.count; i++) {
      const vida = 0.69 + rnd(79 + i * 3.73) * 1.45;
      const ciclo = t / vida + rnd(124 + i * 11.17);
      const u = ciclo - Math.floor(ciclo);
      const n = 7913 + i * 83.17 + Math.floor(ciclo) * 17.39;

      const a = rnd(n) * TAU;
      const giro = (0.75 + rnd(n + 1) * 2.15) *
        (rnd(n + 2) > 0.5 ? 1 : -1);

      const ang = a + giro * u;
      const d0 = r * (0.09 + 0.59 * rnd(n + 3));
      const abertura = r * (0.30 + rnd(n + 4) * 1.38);

      const d = d0 + abertura * u * u;
      const dd = 2 * abertura * u;

      const alcance = (h + r * (1.1 + f * 1.65)) *
        (0.56 + 0.92 * rnd(n + 5));

      const vento = r * (0.16 + rnd(n + 6) * 0.31);
      const fase = a + u * 4.3;

      const x = Math.cos(ang) * d +
        vento * u * Math.sin(fase);

      const z = Math.sin(ang) * d +
        r * 0.17 * u * Math.cos(fase * 0.8);

      const y = alcance * (1.22 * u - 0.22 * u * u);

      o.position.set(x, y, z);

      this.direcao.set(
        Math.cos(ang) * dd -
          Math.sin(ang) * d * giro +
          vento * (Math.sin(fase) + 4.3 * u * Math.cos(fase)),
        alcance * (1.22 - 0.44 * u),
        Math.sin(ang) * dd +
          Math.cos(ang) * d * giro +
          r * 0.17 * (
            Math.cos(fase * 0.8) -
            3.44 * u * Math.sin(fase * 0.8)
          )
      ).normalize();

      o.quaternion.setFromUnitVectors(this.vertical, this.direcao);

      const ativo = clamp(quantidade - i);
      const fim = 1 - macio((u - 0.57) / 0.43);
      const inicio = macio(u / 0.065);

      const tamanho = r * (0.0065 + rnd(n + 7) * 0.0125) *
        (1 - 0.54 * u) * ativo * Math.sqrt(inicio * fim);

      const comprimento = 1.6 + rnd(n + 8) * 3.6;

      o.scale.set(
        tamanho,
        tamanho * comprimento,
        tamanho * 0.81
      );

      o.updateMatrix();
      this.fagulhas.setMatrixAt(i, o.matrix);

      const brilho = (0.8 + rnd(n + 9) * 1.9) *
        (0.85 + 0.15 * Math.sin(t * 18 + a)) *
        inicio * fim;

      this.cor.setRGB(
        brilho * 1.52,
        brilho * (0.105 + 0.51 * (1 - u) ** 2),
        brilho * (0.008 + 0.069 * (1 - u) ** 3)
      );

      this.fagulhas.setColorAt(i, this.cor);
    }

    this.fagulhas.instanceMatrix.needsUpdate = true;

    if (this.fagulhas.instanceColor) {
      this.fagulhas.instanceColor.needsUpdate = true;
    }

    this.luz.intensity = (3.3 + forca * 2.7) *
      (0.84 + 0.1 * Math.sin(t * 13) +
        0.06 * Math.sin(t * 29 + 2));

    this.luz.position.x = Math.sin(t * 7) * 0.03;
  }
}

// -----------------------------------------------------------------------------
// Geometria agrupada por material
// -----------------------------------------------------------------------------

class Pele {
  private readonly pos: number[] = [];
  private readonly uv: number[] = [];
  private readonly cores: number[] = [];
  private readonly indices: number[] = [];

  ponto(
    x: number,
    y: number,
    z: number,
    u = 5 / 6,
    v = 0.25,
    r = 1,
    g = r,
    b = r
  ): number {
    const i = this.pos.length / 3;

    this.pos.push(x, y, z);
    this.uv.push(u, v);
    this.cores.push(r, g, b);

    return i;
  }

  tri(a: number, b: number, c: number): void {
    this.indices.push(a, b, c);
  }

  quad(a: number, b: number, c: number, d: number): void {
    this.indices.push(a, b, c, a, c, d);
  }

  geometria(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();

    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.cores, 3));
    g.setIndex(this.indices);
    g.computeVertexNormals();
    g.computeBoundingSphere();

    return g;
  }
}

// -----------------------------------------------------------------------------
// Tinta antiga, aço exposto e fuligem
// -----------------------------------------------------------------------------

function tintaLata(): THREE.CanvasTexture {
  const W = 1536;
  const H = 512;

  const tx = pinta(W, H, c => {
    const imagem = c.createImageData(W, H);
    const px = imagem.data;

    for (let j = 0; j < H; j++) {
      const v = 1 - j / (H - 1);

      for (let i = 0; i < W; i++) {
        const u = i / W;
        const k = (j * W + i) * 4;

        const largo = ruido(u, v + 1.51, 12, 5);
        const manchas = ruido(u, v + 4.16, 33, 13);
        const medio = ruido(u, v + 7.81, 79, 31);
        const fino = ruido(u, v + 0.47, 127, 96);
        const grao = dadosRuido[
          (((j & 127) * TAM + (i & 127)) * 4) + 1
        ] / 255;

        const vertical = ruido(
          u + (largo - 0.5) * 0.011,
          v + 8.31,
          94,
          4
        );

        const friso = Math.min(
          Math.abs(v - 0.17 / 0.52),
          Math.abs(v - 0.35 / 0.52)
        );

        const ressalto = 1 - macio(friso / 0.026);

        const desgaste = 0.34 * largo +
          0.32 * manchas +
          0.21 * medio +
          0.13 * fino +
          0.11 * (grao - 0.5);

        const pe = 1 - macio(v / 0.235);
        const boca = macio((v - 0.84) / 0.16);

        const lasca = desgaste +
          0.088 * pe +
          0.069 * ressalto +
          0.052 * boca;

        const ferrugem = macio((lasca - 0.604) / 0.085);
        const aco = macio((lasca - 0.577) / 0.034) *
          (1 - macio((lasca - 0.614) / 0.055));

        const variacao = (largo - 0.5) * 21 +
          (manchas - 0.5) * 18 +
          (fino - 0.5) * 10 +
          (grao - 0.5) * 13;

        let r = 103 + variacao;
        let g = 112 + variacao;
        let b = 117 + variacao;

        r += aco * 31;
        g += aco * 29;
        b += aco * 23;

        r += (111 + medio * 29 - r) * ferrugem;
        g += (48 + medio * 28 - g) * ferrugem;
        b += (23 + fino * 23 - b) * ferrugem;

        const escorrido = macio((vertical - 0.62) / 0.26) *
          macio((v - 0.20) / 0.40) *
          (0.4 + manchas * 0.6);

        r *= 1 - 0.155 * escorrido;
        g *= 1 - 0.22 * escorrido;
        b *= 1 - 0.255 * escorrido;

        const limite = 0.90 -
          0.105 * largo -
          0.145 * Math.pow(vertical, 3) -
          0.055 * medio;

        const fuligem = macio((v - limite) / 0.165) *
          (0.68 + 0.23 * manchas + 0.09 * grao);

        r += (27 + fino * 11 - r) * fuligem;
        g += (24 + fino * 10 - g) * fuligem;
        b += (24 + fino * 9 - b) * fuligem;

        const sujeira = pe * (0.10 + 0.26 * largo);

        px[k] = r * (1 - sujeira);
        px[k + 1] = g * (1 - sujeira);
        px[k + 2] = b * (1 - sujeira);
        px[k + 3] = 255;
      }
    }

    c.putImageData(imagem, 0, 0);

    // Riscos que atravessam a pintura.
    c.lineCap = 'round';

    for (let i = 0; i < 245; i++) {
      const n = 4100 + i * 9.73;
      const x = rnd(n) * W;
      const y = rnd(n + 1) * H;
      const l = 2 + 58 * rnd(n + 2) ** 3;
      const a = (rnd(n + 3) - 0.5) * 1.43;

      c.beginPath();
      c.moveTo(x, y);
      c.quadraticCurveTo(
        x + l * 0.53,
        y + l * a * 0.35 + rnd(n + 4) * 2,
        x + l,
        y + l * a
      );

      c.lineWidth = 0.35 + rnd(n + 5) * 1.02;
      c.strokeStyle = i % 3 === 0
        ? 'rgba(184,168,140,0.29)'
        : 'rgba(39,30,25,0.32)';

      c.stroke();
    }

    for (let i = 0; i < 76; i++) {
      const n = 8300 + i * 7.31;
      const x = rnd(n) * W;
      const y = rnd(n + 1) * 37;
      const l = 18 + 142 * rnd(n + 2) ** 2;

      const grad = c.createLinearGradient(x, y, x, y + l);
      grad.addColorStop(0, 'rgba(16,13,12,0.31)');
      grad.addColorStop(1, 'rgba(23,17,13,0)');

      c.strokeStyle = grad;
      c.lineWidth = 0.65 + rnd(n + 3) * 3.8;
      c.beginPath();
      c.moveTo(x, y);
      c.bezierCurveTo(
        x + 1.2,
        y + l * 0.27,
        x - 2.4,
        y + l * 0.69,
        x + rnd(n + 4) * 4 - 2,
        y + l
      );
      c.stroke();
    }
  });

  tx.wrapS = THREE.RepeatWrapping;
  tx.anisotropy = 2;

  return tx;
}

// -----------------------------------------------------------------------------
// Documentos
// -----------------------------------------------------------------------------

function atlasPapel(): THREE.CanvasTexture {
  const W = 384;
  const H = 544;

  const tx = pinta(W * 3, H * 2, c => {
    const fundos = [
      '#b7b1a3',
      '#aca99f',
      '#b3a58a',
      '#aaa18d',
      '#a99a80',
      '#c2baaa'
    ];

    for (let folha = 0; folha < 6; folha++) {
      const ox = (folha % 3) * W;
      const oy = Math.floor(folha / 3) * H;
      const seed = 310 + folha * 137.1;

      c.save();
      c.translate(ox, oy);
      c.beginPath();
      c.rect(0, 0, W, H);
      c.clip();

      c.fillStyle = fundos[folha];
      c.fillRect(0, 0, W, H);

      const verniz = c.createLinearGradient(0, 0, W, H);
      verniz.addColorStop(0, 'rgba(83,54,24,0.055)');
      verniz.addColorStop(0.45, 'rgba(255,233,189,0.032)');
      verniz.addColorStop(1, 'rgba(70,42,18,0.10)');
      c.fillStyle = verniz;
      c.fillRect(0, 0, W, H);

      for (let i = 0; i < 2200; i++) {
        const n = seed + i * 3.137;
        c.fillStyle = i % 2
          ? 'rgba(71,48,25,0.062)'
          : 'rgba(241,229,203,0.104)';

        c.fillRect(
          rnd(n) * W,
          rnd(n + 1) * H,
          0.4 + rnd(n + 2) * 1.8,
          0.4 + rnd(n + 3) * 1.15
        );
      }

      if (folha < 5) {
        const esquerda = 35 + folha * 1.5;
        const direita = W - 33;

        c.fillStyle = 'rgba(35,35,33,0.76)';
        c.fillRect(esquerda, 35, 26, 25);

        c.fillStyle = fundos[folha];
        c.fillRect(esquerda + 5, 41, 16, 3);
        c.fillRect(esquerda + 5, 47, 10, 3);
        c.fillRect(esquerda + 5, 53, 13, 2);

        c.fillStyle = 'rgba(44,42,37,0.76)';
        c.fillRect(esquerda + 36, 36, 125 + folha * 8, 7);
        c.fillRect(esquerda + 36, 49, 91 + folha * 6, 4);

        c.font = '700 12px "JetBrains Mono", monospace';
        c.textAlign = 'right';
        c.fillText(
          `${42 + folha * 17} / 0${folha + 1}`,
          direita,
          55
        );

        c.fillRect(esquerda, 74, direita - esquerda, 1.8);

        c.fillStyle = 'rgba(42,39,34,0.82)';
        c.fillRect(esquerda, 91, 145 + rnd(seed) * 91, 9);

        for (let linha = 0; linha < 29; linha++) {
          const n = seed + linha * 19.37;
          const y = 119 + linha * 12.1;

          if (linha === 7 || linha === 17 || linha === 24) {
            continue;
          }

          if (
            (folha === 1 || folha === 3) &&
            linha >= 9 && linha <= 15
          ) {
            c.strokeStyle = 'rgba(54,47,39,0.45)';
            c.lineWidth = 1;
            c.strokeRect(esquerda, y - 4, direita - esquerda, 12.1);

            for (let q = 0; q < 3; q++) {
              const x = esquerda + 113 + q * 66;
              c.fillStyle = 'rgba(47,42,36,0.44)';
              c.fillRect(x, y - 4, 0.9, 12.1);
              c.fillRect(
                x + 7,
                y,
                12 + rnd(n + q) * 28,
                3
              );
            }

            c.fillRect(esquerda + 6, y, 65 + rnd(n) * 31, 3);
            continue;
          }

          const fim = linha % 8 === 6
            ? direita - 64 - rnd(n + 1) * 80
            : direita - rnd(n + 2) * 16;

          let x = esquerda + (linha % 8 === 0 ? 14 : 0);
          let palavra = 0;

          while (x < fim - 6 && palavra < 25) {
            const q = n + palavra * 5.39;
            const l = Math.min(fim - x, 7 + rnd(q) * 35);

            c.fillStyle = `rgba(39,36,31,${0.46 + rnd(q + 1) * 0.26})`;

            c.fillRect(x, y, l, 2.1 + rnd(q + 2) * 1.2);

            if (l > 13) {
              c.fillRect(x + 2, y - 1.3, l * 0.54, 0.9);
            }

            x += l + 3.6 + rnd(q + 3) * 4;
            palavra++;
          }
        }

        c.fillStyle = 'rgba(41,37,31,0.45)';
        c.fillRect(esquerda, 494, direita - esquerda, 1.1);
        c.fillRect(esquerda, 506, 68, 3);
        c.fillRect(direita - 34, 506, 34, 3);

        // Carimbo com falhas de tinta.
        if (folha !== 1) {
          c.save();

          c.translate(
            199 + (rnd(seed + 51) - 0.5) * 36,
            245 + rnd(seed + 52) * 119
          );

          c.rotate(-0.34 + 0.13 * rnd(seed + 53));
          c.globalAlpha = 0.68;
          c.strokeStyle = '#852c24';
          c.fillStyle = '#852c24';
          c.lineWidth = 4.2;
          c.strokeRect(-127, -29, 254, 58);
          c.lineWidth = 1.25;
          c.strokeRect(-120, -22, 240, 44);

          c.textAlign = 'center';
          c.textBaseline = 'middle';
          c.font = '900 37px Poppins, sans-serif';
          c.fillText('SIGILOSO', 0, 1, 225);

          c.globalAlpha = 0.28;
          c.fillStyle = fundos[folha];

          for (let i = 0; i < 310; i++) {
            const n = seed + 1700 + i * 3.43;
            c.fillRect(
              rnd(n) * 254 - 127,
              rnd(n + 1) * 58 - 29,
              0.7 + rnd(n + 2) * 3,
              0.6 + rnd(n + 3) * 1.8
            );
          }

          c.restore();
        }

        if (folha >= 3) {
          const imagem = c.getImageData(ox, oy, W, H);
          const px = imagem.data;

          for (let y = 0; y < H; y++) {
            for (let x = 0; x < W; x++) {
              const u = x / W;
              const v = y / H;
              const k = (y * W + x) * 4;

              const a = ruido(u, v + folha, 12, 17);
              const b = ruido(u, v + 2.6, 46, 65);
              const d = ruido(u, v + 3.7, 113, 101);

              const direita = (1 - u) *
                (0.73 + v * 1.24);

              const alto = v * (1.58 - u * 0.92);
              const baixo = (1 - v) * (0.81 + u * 1.6);
              const esquerda = u * (0.95 + (1 - v) * 1.5);

              const distancia = folha === 3
                ? Math.min(direita, alto + 0.025, baixo + 0.065)
                : Math.min(direita, alto, baixo, esquerda);

              const irregular = distancia -
                0.041 * a -
                0.019 * b -
                0.009 * d;

              const torra = 1 - macio((irregular - 0.012) / 0.115);
              const carvao = 1 - macio((irregular + 0.005) / 0.036);
              const borda = 1 - macio((irregular + 0.029) / 0.021);

              let r = px[k];
              let g = px[k + 1];
              let azul = px[k + 2];

              r += (117 + a * 22 - r) * torra;
              g += (62 + b * 20 - g) * torra;
              azul += (27 + b * 13 - azul) * torra;

              r += (32 + b * 17 - r) * carvao;
              g += (24 + b * 13 - g) * carvao;
              azul += (20 + b * 10 - azul) * carvao;

              px[k] = r + (19 + d * 14 - r) * borda;
              px[k + 1] = g + (15 + d * 11 - g) * borda;
              px[k + 2] = azul + (13 + d * 9 - azul) * borda;
            }
          }

          c.putImageData(imagem, ox, oy);
        }
      }

      c.restore();
    }
  });

  tx.anisotropy = 4;
  return tx;
}

let texturaDocumentos: THREE.CanvasTexture | undefined;

function materialDocumento(): THREE.MeshStandardMaterial {
  if (!texturaDocumentos) {
    texturaDocumentos = atlasPapel();
  }

  return new THREE.MeshStandardMaterial({
    map: texturaDocumentos,
    vertexColors: true,
    roughness: 0.96,
    metalness: 0,
    side: THREE.FrontSide
  });
}

interface Folha {
  x: number;
  y: number;
  z: number;
  giro: number;
  largura: number;
  comprimento: number;
  variante: number;
  seed: number;
  tom: number;
  dentro?: boolean;
}

function documento(pele: Pele, f: Folha): void {
  const dentro = f.dentro === true;
  const nx = dentro ? 6 : 8;
  const ny = dentro ? 8 : 10;

  const ca = Math.cos(f.giro);
  const sa = Math.sin(f.giro);
  const seed = f.seed;

  const cantoX = rnd(seed + 2) > 0.5 ? 1 : -1;
  const cantoZ = rnd(seed + 3) > 0.5 ? 1 : -1;

  const larguraDobra = 0.28 + rnd(seed + 4) * 0.26;
  const curva = 0.009 + rnd(seed + 5) * 0.035;

  const grade: number[][] = [];

  for (let j = 0; j <= ny; j++) {
    const linha: number[] = [];

    for (let i = 0; i <= nx; i++) {
      const u = i / nx;
      const v = j / ny;
      const a = u * 2 - 1;
      const b = 1 - v * 2;

      let x = a * f.largura * 0.5;
      let z = b * f.comprimento * 0.5;

      const ponta = Math.max(
        0,
        (a * cantoX + b * cantoZ) * 0.5 -
          (1 - larguraDobra)
      ) / larguraDobra;

      const outra = Math.max(
        0,
        (-a * cantoX + b * cantoZ) * 0.5 - 0.63
      ) / 0.37;

      const borda = Math.pow(
        Math.max(Math.abs(a), Math.abs(b)),
        5
      );

      let y = curva * ponta * ponta +
        0.008 * outra * outra;

      y += 0.0018 * borda *
        (1 + Math.sin(seed + a * 3.1 + b * 2.2));

      y += 0.0013 * (
        1 + Math.sin(a * 3.5 + seed) *
        Math.cos(b * 3 + seed * 0.7)
      );

      const recuo = ponta * ponta * curva * 0.42;
      x -= cantoX * recuo;
      z -= cantoZ * recuo;

      if (f.variante >= 3) {
        const perda = rnd(seed + i * 7.91 + j * 17.71);
        const fator = dentro ? 0.085 : 0.054;

        if (i === nx) {
          x -= f.largura * fator * perda;
        }

        if (j === ny) {
          z += f.comprimento * fator * perda;
        }

        if (f.variante === 4) {
          if (i === 0) x += f.largura * fator * perda;
          if (j === 0) z -= f.comprimento * fator * perda;
        }

        y += borda * perda * (dentro ? 0.004 : 0.003);
      }

      if (dentro) {
        y *= 0.34;
        y += 0.005 * (1 + Math.sin(seed + a * 4 + b * 3));
        y += 0.006 * Math.abs(a * b);
      }

      const tx = (f.variante % 3 + 0.009 + u * 0.982) / 3;
      const ty = 1 - (
        Math.floor(f.variante / 3) + 0.009 + (1 - v) * 0.982
      ) / 2;

      const sombra = f.tom * (
        1 - 0.045 * borda - 0.045 * outra
      );

      linha.push(pele.ponto(
        f.x + ca * x + sa * z,
        f.y + y,
        f.z - sa * x + ca * z,
        tx,
        ty,
        sombra,
        sombra * 0.985,
        sombra * 0.955
      ));
    }

    grade.push(linha);
  }

  for (let j = 0; j < ny; j++) {
    for (let i = 0; i < nx; i++) {
      const a = grade[j][i];
      const b = grade[j][i + 1];
      const c = grade[j + 1][i + 1];
      const d = grade[j + 1][i];

      if ((i + j) % 2 === 0) {
        pele.quad(a, b, c, d);
      } else {
        pele.tri(a, b, d);
        pele.tri(b, c, d);
      }
    }
  }
}

function papelAmassado(
  pele: Pele,
  x: number,
  z: number,
  r: number,
  seed: number
): void {
  const base = new THREE.IcosahedronGeometry(1, 1);
  const pos = base.getAttribute('position');
  const pontos: THREE.Vector3[] = [];

  const giro = rnd(seed) * TAU;
  const ca = Math.cos(giro);
  const sa = Math.sin(giro);

  let minimo = Infinity;

  for (let i = 0; i < pos.count; i++) {
    const a = pos.getX(i);
    const b = pos.getY(i);
    const c = pos.getZ(i);

    const amasso = 0.84 +
      0.14 * Math.sin(a * 7 + b * 3.7 + seed) +
      0.105 * Math.cos(b * 8.3 - c * 6.1 + seed * 0.7) +
      0.065 * Math.sin(c * 11 - a * 5);

    const px = (a * amasso + 0.065 * b * c) * r;
    const py = b * amasso * r * 0.83;
    const pz = (c * amasso + 0.07 * a * b) * r * 0.94;

    const p = new THREE.Vector3(
      x + ca * px + sa * pz,
      py,
      z - sa * px + ca * pz
    );

    minimo = Math.min(minimo, py);
    pontos.push(p);
  }

  for (let i = 0; i < pontos.length; i += 3) {
    const a = pontos[i];
    const b = pontos[i + 1];
    const c = pontos[i + 2];

    const tom = 0.48 + rnd(seed + i * 2.33) * 0.31;
    const risco = rnd(seed + i * 7.97) > 0.72;

    const u = risco
      ? (0.11 + rnd(seed + i) * 0.71) / 3
      : 5 / 6;

    const v = risco
      ? 0.60 + rnd(seed + i + 1) * 0.31
      : 0.25;

    const k = pele.ponto(
      a.x, a.y - minimo + 0.008, a.z,
      u, v, tom, tom * 0.97, tom * 0.92
    );

    pele.ponto(
      b.x, b.y - minimo + 0.008, b.z,
      u + 0.026, v + 0.017,
      tom * 0.89, tom * 0.87, tom * 0.82
    );

    pele.ponto(
      c.x, c.y - minimo + 0.008, c.z,
      u + 0.007, v + 0.046,
      tom, tom * 0.97, tom * 0.92
    );

    pele.tri(k, k + 1, k + 2);
  }

  base.dispose();
}

// -----------------------------------------------------------------------------
// Sombras de contato
// -----------------------------------------------------------------------------

let mapaContato: THREE.CanvasTexture | undefined;

function contato(
  pele: Pele,
  x: number,
  z: number,
  largura: number,
  comprimento: number,
  giro: number,
  redondo: boolean
): void {
  const ca = Math.cos(giro);
  const sa = Math.sin(giro);

  const ponto = (a: number, b: number): number => {
    const px = a * largura * 0.5;
    const pz = b * comprimento * 0.5;

    return pele.ponto(
      x + ca * px + sa * pz,
      0.004,
      z - sa * px + ca * pz,
      (redondo ? 0.5 : 0) + (a + 1) * 0.249,
      (1 - b) * 0.5
    );
  };

  const a = ponto(-1, 1);
  const b = ponto(1, 1);
  const c = ponto(1, -1);
  const d = ponto(-1, -1);

  pele.quad(a, b, c, d);
}

function malhaContato(pele: Pele): THREE.Mesh {
  if (!mapaContato) {
    mapaContato = pinta(512, 256, c => {
      const imagem = c.createImageData(512, 256);
      const px = imagem.data;

      for (let j = 0; j < 256; j++) {
        for (let i = 0; i < 512; i++) {
          const x = ((i % 256) + 0.5) / 128 - 1;
          const y = (j + 0.5) / 128 - 1;

          const d = i < 256
            ? Math.pow(Math.abs(x) ** 9 + Math.abs(y) ** 9, 1 / 9)
            : Math.sqrt(x * x + y * y);

          const a = i < 256
            ? (1 - macio((d - 0.72) / 0.28)) * 0.38
            : (1 - macio((d - 0.50) / 0.49)) * 0.67;

          const k = (j * 512 + i) * 4;
          px[k] = 4;
          px[k + 1] = 3;
          px[k + 2] = 3;
          px[k + 3] = Math.round(a * 255);
        }
      }

      c.putImageData(imagem, 0, 0);
    });
  }

  const m = new THREE.Mesh(
    pele.geometria(),
    new THREE.MeshBasicMaterial({
      map: mapaContato,
      transparent: true,
      depthWrite: false,
      toneMapped: false,
      side: THREE.FrontSide
    })
  );

  m.name = 'Sombra de contato';
  m.renderOrder = -2;

  return m;
}

// -----------------------------------------------------------------------------
// Corpo estampado da lata
// -----------------------------------------------------------------------------

const SETORES = 96;
const ROTACAO_LATA = -0.405;

type Perfil = [number, number, number];

function deformacao(a: number, y: number): number {
  const t = y / 0.52;

  const ondula =
    0.00125 * Math.sin(a * 3 + t * 3.7) +
    0.00084 * Math.sin(a * 7 - t * 4.2 + 0.8) +
    0.00053 * Math.sin(a * 13 + t * 7.4);

  const amassado = (
    angulo: number,
    altura: number,
    largura: number,
    alcance: number,
    fundo: number
  ): number => {
    const dx = 2 * Math.sin((a - angulo) * 0.5) / largura;
    const dy = (y - altura) / alcance;
    const d = dx * dx + dy * dy;
    return fundo * (0.32 * d - 1) * Math.exp(-d);
  };

  return ondula +
    amassado(-0.49, 0.254, 0.31, 0.078, 0.021) +
    amassado(0.87, 0.419, 0.27, 0.052, 0.015) +
    amassado(2.47, 0.214, 0.36, 0.061, 0.017) +
    amassado(-2.12, 0.386, 0.30, 0.069, 0.014) +
    amassado(0.24, 0.135, 0.16, 0.029, 0.0065);
}

function raioLata(a: number, y: number): number {
  return 0.235 + 0.035 * y / 0.52 + deformacao(a, y);
}

function construirLata(aco: Pele, fogo: Pele): void {
  const perfil: Perfil[] = [
    [0.000, -0.0040, 0.47],
    [0.002,  0.0010, 0.65],
    [0.006,  0.0045, 0.84],
    [0.011,  0.0042, 0.95],
    [0.016,  0.0000, 0.73],
    [0.024,  0.0000, 0.88],

    [0.056,  0.0000, 0.96],
    [0.072,  0.0000, 0.97],
    [0.088,  0.0000, 0.98],
    [0.104,  0.0000, 0.99],
    [0.120,  0.0000, 1.00],

    [0.145,  0.0000, 1.00],
    [0.156, -0.0010, 0.78],
    [0.161,  0.0017, 0.86],
    [0.166,  0.0067, 1.02],
    [0.170,  0.0085, 1.10],
    [0.174,  0.0068, 1.04],
    [0.179,  0.0018, 0.90],
    [0.184, -0.0008, 0.80],
    [0.192,  0.0000, 0.97],

    [0.220,  0.0000, 1.00],
    [0.248,  0.0000, 1.00],
    [0.274,  0.0000, 1.00],
    [0.302,  0.0000, 1.00],
    [0.329,  0.0000, 0.98],

    [0.336, -0.0010, 0.78],
    [0.341,  0.0017, 0.86],
    [0.346,  0.0067, 1.02],
    [0.350,  0.0085, 1.10],
    [0.354,  0.0068, 1.04],
    [0.359,  0.0018, 0.91],
    [0.364, -0.0008, 0.79],
    [0.371,  0.0000, 0.96],

    [0.395,  0.0000, 1.00],
    [0.420,  0.0000, 1.00],
    [0.445,  0.0000, 0.97],
    [0.470,  0.0000, 0.94],
    [0.489,  0.0000, 0.91],
    [0.496,  0.0000, 0.82],

    // A chapa continua pela borda enrolada até a face interna.
    [0.498,  0.0050, 1.01],
    [0.502,  0.0105, 1.24],
    [0.508,  0.0120, 1.40],
    [0.514,  0.0100, 1.53],
    [0.519,  0.0050, 1.58],
    [0.520, -0.0010, 1.46],
    [0.517, -0.0070, 1.16],
    [0.512, -0.0105, 0.95],
    [0.505, -0.0100, 0.71],
    [0.497, -0.0065, 0.58],

    [0.474, -0.0060, 0.47],
    [0.444, -0.0060, 0.39],
    [0.410, -0.0060, 0.36],
    [0.379, -0.0060, 0.34],
    [0.350, -0.0060, 0.30],
    [0.325, -0.0060, 0.24]
  ];

  const linhas: number[][] = [];

  for (let j = 0; j < perfil.length; j++) {
    const [y, extra, tom] = perfil[j];
    const linha: number[] = [];

    for (let i = 0; i <= SETORES; i++) {
      const u = i / SETORES;
      const a = ROTACAO_LATA + TAU * u;

      const alto = macio((y - 0.463) / 0.057);

      const yy = y + alto * (
        0.00105 * Math.sin(5 * a + 1.7) +
        0.00062 * Math.sin(11 * a)
      );

      const r = raioLata(a, y) + extra;

      const variacao = 1 +
        0.035 * Math.sin(a * 7 + y * 19) +
        0.019 * Math.sin(a * 19 - y * 12);

      const k = variacao * tom;

      linha.push(aco.ponto(
        Math.sin(a) * r,
        yy,
        Math.cos(a) * r,
        u,
        clamp(y / 0.52),
        k,
        k * 0.99,
        k * 0.98
      ));
    }

    linhas.push(linha);
  }

  // Cada abertura substitui um trecho real da parede.
  for (let j = 0; j < perfil.length - 1; j++) {
    for (let i = 0; i < SETORES; i++) {
      const local = i % 16;

      if (j >= 6 && j < 10 && local >= 6 && local < 10) {
        continue;
      }

      aco.quad(
        linhas[j][i],
        linhas[j][i + 1],
        linhas[j + 1][i + 1],
        linhas[j + 1][i]
      );
    }
  }

  const fundo = aco.ponto(0, 0, 0, 0.5, 0.01, 0.28);

  for (let i = 0; i < SETORES; i++) {
    aco.tri(fundo, linhas[0][i + 1], linhas[0][i]);
  }

  for (let f = 0; f < 6; f++) {
    const meio = f * 16 + 8;
    const a0 = ROTACAO_LATA + TAU * meio / SETORES;
    const y0 = 0.088;
    const r0 = raioLata(a0, y0);

    const quadrado: [number, number][] = [];

    for (let x = -2; x < 2; x++) quadrado.push([x, -2]);
    for (let y = -2; y < 2; y++) quadrado.push([2, y]);
    for (let x = 2; x > -2; x--) quadrado.push([x, 2]);
    for (let y = 2; y > -2; y--) quadrado.push([-2, y]);

    const fora: number[] = [];
    const aneis: number[][] = [[], [], []];
    const brasas: number[] = [];

    const luzCentro = fogo.ponto(
      Math.sin(a0) * (r0 - 0.024),
      y0 - 0.002,
      Math.cos(a0) * (r0 - 0.024),
      0, 0,
      2.75, 0.365, 0.012
    );

    for (let k = 0; k < quadrado.length; k++) {
      const [dx, dy] = quadrado[k];
      const ang = Math.atan2(dy, dx);
      const cx = Math.cos(ang);
      const cy = Math.sin(ang);

      fora.push(linhas[8 + dy][meio + dx]);

      const perfis: [number, number, number][] = [
        [0.0230,  0.0000, 0.75],
        [0.0195,  0.0017, 1.08],
        [0.0185, -0.0075, 0.31]
      ];

      for (let j = 0; j < perfis.length; j++) {
        const [raio, recuo, tom] = perfis[j];
        const a = a0 + cx * raio / r0;
        const y = y0 + cy * raio;
        const r = raioLata(a, y) + recuo;

        aneis[j].push(aco.ponto(
          Math.sin(a) * r,
          y,
          Math.cos(a) * r,
          (a - ROTACAO_LATA) / TAU,
          y / 0.52,
          tom * 1.14,
          tom * 0.84,
          tom * 0.66
        ));
      }

      const a = a0 + cx * 0.021 / r0;
      const y = y0 + cy * 0.021;
      const r = raioLata(a, y) - 0.015;

      const brilho = 0.48 + rnd(813 + f * 71 + k * 2.9) * 0.78;

      brasas.push(fogo.ponto(
        Math.sin(a) * r,
        y,
        Math.cos(a) * r,
        0, 0,
        brilho * 1.43,
        brilho * 0.104,
        brilho * 0.003
      ));
    }

    const faixas = [fora, ...aneis];

    for (let k = 0; k < 16; k++) {
      const prox = (k + 1) % 16;

      for (let j = 0; j < faixas.length - 1; j++) {
        aco.quad(
          faixas[j][k],
          faixas[j][prox],
          faixas[j + 1][prox],
          faixas[j + 1][k]
        );
      }

      fogo.tri(luzCentro, brasas[k], brasas[prox]);
    }
  }
}

// -----------------------------------------------------------------------------
// Cinza, carvão e brasas no interior
// -----------------------------------------------------------------------------

function alturaCinza(a: number, r: number): number {
  return 0.351 +
    0.005 * Math.sin(a * 3 + r * 27) +
    0.0035 * Math.cos(a * 7 - r * 18) +
    0.004 * Math.sin(r * 47);
}

function carvao(
  pele: Pele,
  x: number,
  y: number,
  z: number,
  r: number,
  seed: number
): void {
  const giro = rnd(seed) * TAU;
  const altura = r * (0.47 + rnd(seed + 1) * 0.41);
  const topo = pele.ponto(
    x + r * 0.12,
    y + altura,
    z - r * 0.07,
    5 / 6, 0.25,
    0.11, 0.095, 0.082
  );

  const base: number[] = [];
  const meio: number[] = [];

  for (let j = 0; j < 5; j++) {
    const a = giro + j * TAU / 5;

    const rr = r * (0.73 + rnd(seed + j * 4.2 + 3) * 0.39);
    const dx = Math.sin(a) * rr;
    const dz = Math.cos(a) * rr * 0.81;

    const tom = 0.034 + rnd(seed + j * 8.43) * 0.083;

    base.push(pele.ponto(
      x + dx,
      y - r * 0.16,
      z + dz,
      5 / 6, 0.25,
      tom * 0.54,
      tom * 0.43,
      tom * 0.39
    ));

    meio.push(pele.ponto(
      x + dx * 0.78,
      y + altura * (0.42 + rnd(seed + j + 7) * 0.32),
      z + dz * 0.78,
      5 / 6, 0.25,
      tom * 1.21,
      tom * 1.03,
      tom * 0.96
    ));
  }

  for (let j = 0; j < 5; j++) {
    const k = (j + 1) % 5;

    pele.quad(base[j], base[k], meio[k], meio[j]);
    pele.tri(topo, meio[j], meio[k]);
  }
}

function brasa(
  pele: Pele,
  x: number,
  y: number,
  z: number,
  largura: number,
  comprimento: number,
  giro: number,
  seed: number
): void {
  const ca = Math.cos(giro);
  const sa = Math.sin(giro);
  const intensidade = 0.55 + rnd(seed) * 1.59;

  const centro = pele.ponto(
    x, y + 0.0025, z,
    0, 0,
    intensidade * 1.67,
    intensidade * (0.17 + rnd(seed + 1) * 0.31),
    intensidade * 0.012
  );

  const contorno: number[] = [];

  for (let j = 0; j < 6; j++) {
    const a = j * TAU / 6;
    const r = 0.65 + rnd(seed + j * 2.37 + 5) * 0.41;

    const px = Math.sin(a) * largura * r;
    const pz = Math.cos(a) * comprimento * r;

    contorno.push(pele.ponto(
      x + ca * px + sa * pz,
      y,
      z - sa * px + ca * pz,
      0, 0,
      intensidade * 0.51,
      intensidade * 0.035,
      intensidade * 0.002
    ));
  }

  for (let j = 0; j < 6; j++) {
    pele.tri(centro, contorno[j], contorno[(j + 1) % 6]);
  }
}

function construirInterior(papel: Pele, fogo: Pele): void {
  const lados = 36;
  const faixas = 6;
  const grade: number[][] = [];

  const centro = papel.ponto(
    0, 0.351, 0,
    5 / 6, 0.25,
    0.15, 0.13, 0.113
  );

  for (let j = 1; j <= faixas; j++) {
    const linha: number[] = [];

    for (let i = 0; i < lados; i++) {
      const seed = 1300 + j * 127 + i * 7.91;
      const a = i * TAU / lados;

      const r = j === faixas
        ? raioLata(a, 0.35) - 0.003
        : 0.255 * j / faixas + (rnd(seed) - 0.5) * 0.014;

      const y = alturaCinza(a, r) +
        (rnd(seed + 1) - 0.5) * 0.009;

      const tom = 0.095 + rnd(seed + 2) * 0.155;

      linha.push(papel.ponto(
        Math.sin(a) * r,
        y,
        Math.cos(a) * r,
        5 / 6, 0.25,
        tom,
        tom * 0.94,
        tom * 0.91
      ));
    }

    grade.push(linha);
  }

  for (let i = 0; i < lados; i++) {
    const k = (i + 1) % lados;

    papel.tri(centro, grade[0][i], grade[0][k]);

    for (let j = 0; j < faixas - 1; j++) {
      papel.quad(
        grade[j][i],
        grade[j + 1][i],
        grade[j + 1][k],
        grade[j][k]
      );
    }
  }

  for (let i = 0; i < 39; i++) {
    const n = 1700 + i * 13.39;
    const a = rnd(n) * TAU;
    const d = Math.sqrt(rnd(n + 1)) * 0.224;

    carvao(
      papel,
      Math.sin(a) * d,
      alturaCinza(a, d) - 0.001,
      Math.cos(a) * d,
      0.009 + rnd(n + 2) * 0.019,
      n
    );
  }

  for (let i = 0; i < 7; i++) {
    const n = 2600 + i * 29.71;
    const a = i * TAU / 7 + 0.16 + (rnd(n) - 0.5) * 0.19;
    const d = 0.139 + rnd(n + 1) * 0.037;

    documento(papel, {
      x: Math.sin(a) * d,
      y: 0.366 + (i % 3) * 0.004,
      z: Math.cos(a) * d,
      giro: a + (rnd(n + 2) - 0.5) * 0.52,
      largura: 0.073 + rnd(n + 3) * 0.035,
      comprimento: 0.104 + rnd(n + 4) * 0.034,
      variante: i % 3 === 0 ? 3 : 4,
      seed: n,
      tom: 0.23 + rnd(n + 5) * 0.22,
      dentro: true
    });
  }

  for (let i = 0; i < 49; i++) {
    const n = 3100 + i * 14.73;
    const a = rnd(n) * TAU;
    const d = Math.sqrt(rnd(n + 1)) * 0.226;

    const centroQuente = d < 0.105;
    const y = centroQuente
      ? 0.369 + rnd(n + 2) * 0.008
      : alturaCinza(a, d) + 0.012 + rnd(n + 2) * 0.006;

    brasa(
      fogo,
      Math.sin(a) * d,
      y,
      Math.cos(a) * d,
      0.0024 + rnd(n + 3) * 0.0067,
      0.006 + rnd(n + 4) * 0.015,
      rnd(n + 5) * TAU,
      n
    );
  }
}

// -----------------------------------------------------------------------------
// Tambor
// -----------------------------------------------------------------------------

export function tambor(): THREE.Group {
  const g = new THREE.Group();
  g.name = 'Tambor de incineração';

  const aco = new Pele();
  const papel = new Pele();
  const fogo = new Pele();
  const sombra = new Pele();

  construirLata(aco, fogo);
  construirInterior(papel, fogo);

  contato(sombra, 0, 0, 0.67, 0.67, 0, true);

  const corpo = malha(
    aco.geometria(),
    new THREE.MeshStandardMaterial({
      map: tintaLata(),
      vertexColors: true,
      roughness: 0.65,
      metalness: 0.36,
      side: THREE.FrontSide
    })
  );

  corpo.name = 'Chapa queimada e borda enrolada';

  const interior = malha(
    papel.geometria(),
    materialDocumento()
  );

  interior.name = 'Cinza, carvão e documentos queimados';

  const incandescente = new THREE.Mesh(
    fogo.geometria(),
    new THREE.MeshBasicMaterial({
      vertexColors: true,
      toneMapped: false,
      side: THREE.FrontSide
    })
  );

  incandescente.name = 'Brasas e respiros';

  g.add(
    corpo,
    interior,
    incandescente,
    malhaContato(sombra)
  );

  return g;
}

// -----------------------------------------------------------------------------
// Documentos espalhados pelo piso
// -----------------------------------------------------------------------------

interface Lugar {
  x: number;
  z: number;
  raio: number;
}

export function restos(): THREE.Group {
  const g = new THREE.Group();
  g.name = 'Restos de documentos';

  const papel = new Pele();
  const sombra = new Pele();
  const lugares: Lugar[] = [];

  for (let i = 0; i < 26; i++) {
    const seed = 5100 + i * 79.317;
    const bola = i === 3 || i === 8 || i === 14 ||
      i === 19 || i === 24;

    const escala = 0.87 + rnd(seed + 1) * 0.19;
    const largura = 0.21 * escala;
    const comprimento = 0.297 * escala;
    const raio = bola ? 0.073 : 0.176 * escala;

    let x = 0;
    let z = 0;
    let melhorX = 0;
    let melhorZ = 0;
    let melhorFolga = -Infinity;

    // Distribuição determinística com espaço para as pontas.
    for (let tentativa = 0; tentativa < 52; tentativa++) {
      const n = seed + tentativa * 103.713;
      const a = i * 2.39996323 +
        (rnd(n + 2) - 0.5) * 1.24 +
        tentativa * 1.61803399;

      const distancia = Math.sqrt(
        0.55 ** 2 + rnd(n + 3) * (2.4 ** 2 - 0.55 ** 2)
      );

      const px = Math.cos(a) * distancia;
      const pz = -0.2 + Math.sin(a) * distancia * 0.79;

      let folga = Math.min(
        Math.hypot(px, pz + 0.2) - 0.55,
        Math.hypot(px, pz) - 0.32 - raio,
        Math.hypot(px, pz - 0.92) - 0.32 - raio
      );

      for (const anterior of lugares) {
        folga = Math.min(
          folga,
          Math.hypot(px - anterior.x, pz - anterior.z) -
            raio - anterior.raio - 0.012
        );
      }

      if (folga > melhorFolga) {
        melhorFolga = folga;
        melhorX = px;
        melhorZ = pz;
      }

      if (folga > 0.012) break;
    }

    x = melhorX;
    z = melhorZ;

    lugares.push({ x, z, raio });

    const giro = rnd(seed + 7) * TAU;

    if (bola) {
      const r = 0.041 + rnd(seed + 8) * 0.019;

      papelAmassado(papel, x, z, r, seed);

      contato(
        sombra,
        x + 0.003,
        z + 0.004,
        r * 3.08,
        r * 2.74,
        giro,
        true
      );

      continue;
    }

    const sorte = rnd(seed + 10);

    const variante = sorte < 0.28
      ? 3
      : sorte < 0.42
        ? 4
        : Math.floor(rnd(seed + 11) * 2.999);

    documento(papel, {
      x,
      y: 0.008 + rnd(seed + 12) * 0.0014,
      z,
      giro,
      largura,
      comprimento,
      variante,
      seed,
      tom: 0.67 + rnd(seed + 13) * 0.25
    });

    contato(
      sombra,
      x + 0.002,
      z + 0.003,
      largura * 1.18,
      comprimento * 1.13,
      giro,
      false
    );
  }

  const folhas = malha(
    papel.geometria(),
    materialDocumento()
  );

  folhas.name = 'Papéis sigilosos, queimados e amassados';

  g.add(folhas, malhaContato(sombra));

  return g;
}
