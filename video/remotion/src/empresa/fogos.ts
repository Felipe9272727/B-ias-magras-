import * as THREE from 'three';
import { COR, rnd } from './base';

const MAX_FOGOS = 26;
const MAX_PARTES = 110;
const SUBIDA = 0.7;
const VIDA = 2.6;
const TAU = Math.PI * 2;
const ANGULO_AUREO = Math.PI * (3 - Math.sqrt(5));

const CORES = [
  new THREE.Color('#ffca62'),
  new THREE.Color('#fff1d9'),
  new THREE.Color(COR.opus),
  new THREE.Color(COR.astra),
  new THREE.Color(COR.neon),
];

const ESFERA = 0;
const ANEL = 1;
const SALGUEIRO = 2;
const DUPLA = 3;

interface Explosao {
  fase: number;
  semente: number;
  fim: number;
  intensidade: number;
}

function fracao(x: number): number {
  return x - Math.floor(x);
}

function aleatorio(i: number, j: number, canal: number): number {
  return rnd(7139 + i * 10007 + j * 73 + canal * 3);
}

const VERTICE = /* glsl */ `
  attribute vec4 aVoo;
  attribute vec4 aCor;
  attribute vec4 aDados;

  uniform vec4 uCiclo[${MAX_FOGOS}];

  varying vec2 vP;
  varying vec4 vForma;
  varying vec4 vLuz;
  varying float vModo;

  const float SUBIDA = ${SUBIDA.toFixed(3)};

  vec3 foguete(float t, float s) {
    float f = clamp(-t / SUBIDA, 0.0, 1.0);
    float altura = 24.0 + 5.0 * sin(s * 3.71);
    float rumo = s * 5.13;

    vec2 lateral = vec2(cos(rumo), sin(rumo));
    lateral *= f * (1.7 + 1.1 * cos(s * 2.32));

    float d = altura * f * (0.64 + 0.36 * f);

    return vec3(lateral.x, -d, lateral.y);
  }

  vec3 trajeto(
    float t,
    vec3 velocidade,
    float arrasto,
    float gravidade,
    float s
  ) {
    float expansao = 1.0 - exp(-arrasto * t);
    float queda = t * t;

    vec3 vento = vec3(
      0.29 + 0.055 * sin(s),
      -gravidade,
      0.085
    );

    return velocidade * expansao + vento * queda;
  }

  void main() {
    int id = int(aDados.x + 0.5);

    vec4 ciclo = uCiclo[id];

    float t = ciclo.x;
    float peso = ciclo.y;
    float clarao = ciclo.z;
    float s = ciclo.w;

    float parte = aDados.y;
    float acaso = aDados.z;
    float salgueiro = aDados.w;

    vModo = 0.0;
    vP = vec2(0.0);
    vForma = vec4(0.0);
    vLuz = vec4(0.0);

    gl_Position = vec4(2.0, 2.0, 2.0, 1.0);

    if (peso <= 0.0 || t >= 1.9) {
      return;
    }

    mat4 mv = modelViewMatrix * instanceMatrix;

    vec2 uvLocal = position.xy * 2.0;

    // Clarão e fumaça ocupam dois dos mesmos quadriláteros.
    if (t >= 0.0 && parte < 1.5) {
      vec3 centro = mv[3].xyz;

      if (centro.z >= -0.01) {
        return;
      }

      float raio;
      vec3 cor;

      if (parte < 0.5) {
        if (t > 0.76) {
          return;
        }

        vModo = 1.0;

        raio = 3.6 + 3.3 * (1.0 - exp(-7.0 * t));

        cor = mix(
          vec3(1.0, 0.79, 0.49),
          aCor.rgb,
          0.24
        );

        vLuz = vec4(cor, peso * clarao);
      } else {
        float surge = smoothstep(0.035, 0.29, t);
        float some = 1.0 - smoothstep(0.87, 1.90, t);

        if (surge * some < 0.001) {
          return;
        }

        vModo = 2.0;

        raio = 3.1 + 7.4 * (1.0 - exp(-1.48 * t));

        vec3 deriva = vec3(
          0.93 * t,
          0.66 * t,
          0.19 * t
        );

        centro += mat3(mv) * deriva;

        cor = mix(
          vec3(0.61, 0.57, 0.53),
          aCor.rgb,
          0.34
        );

        float iluminacao = 0.024 + 0.073 * exp(-2.6 * t);

        vLuz = vec4(
          cor,
          peso * surge * some * iluminacao
        );
      }

      vP = uvLocal;
      vForma = vec4(t, s, raio, 0.0);

      centro.xy += uvLocal * raio;

      gl_Position = projectionMatrix * vec4(centro, 1.0);
      return;
    }

    vec3 ponta;
    vec3 cauda;
    vec3 meio;

    vec3 cor = aCor.rgb;
    float energia;
    float largura;
    float fase = acaso * 71.37;

    if (parte > 1.5 && parte < 2.5) {
      // O último trecho da subida persiste depois do estouro.
      if (t > 0.22) {
        return;
      }

      float frente = min(t, 0.0);
      float fundo = max(-SUBIDA, t - 0.205);

      ponta = foguete(frente, s);
      cauda = foguete(fundo, s);
      meio = foguete(0.5 * (frente + fundo), s);

      cor = vec3(1.0, 0.63, 0.23);

      energia = 1.85
        * smoothstep(-SUBIDA, -0.635, t)
        * (1.0 - smoothstep(-0.012, 0.22, t));

      largura = 0.061;
    } else if (t < 0.0) {
      // Pequenas brasas desprendidas do foguete.
      if (parte > 19.5) {
        return;
      }

      float cicloBrasa = fract(acaso + (t + SUBIDA) * 2.45);
      float atraso = 0.34 * cicloBrasa;
      float nasce = t - atraso;

      if (nasce < -SUBIDA) {
        return;
      }

      vec3 desvio = vec3(
        sin(fase),
        -0.9 - 0.7 * acaso,
        cos(fase)
      );

      desvio *= atraso * (0.7 + 1.3 * acaso);

      ponta = foguete(nasce, s) + desvio;

      cauda = foguete(max(-SUBIDA, nasce - 0.018), s)
        + desvio * 1.12;

      meio = mix(cauda, ponta, 0.5);

      cor = mix(
        vec3(1.0, 0.32, 0.055),
        vec3(1.0, 0.82, 0.39),
        acaso
      );

      energia = 0.91
        * smoothstep(0.0, 0.07, cicloBrasa)
        * (1.0 - smoothstep(0.24, 1.0, cicloBrasa));

      largura = 0.034 + 0.021 * acaso;
    } else {
      float vida = aVoo.w;

      if (t >= vida) {
        return;
      }

      float idade = t / vida;

      float arrasto = mix(
        2.17 + 0.37 * acaso,
        1.89 + 0.24 * acaso,
        salgueiro
      );

      float gravidade = mix(
        1.82 + 0.37 * acaso,
        2.68 + 0.34 * acaso,
        salgueiro
      );

      float memoria = mix(
        min(t * 0.51, 0.205 + 0.075 * acaso + 0.075 * t),
        min(t * 0.72, 0.62 + 0.19 * acaso),
        salgueiro
      );

      float inicio = max(0.0, t - memoria);

      ponta = trajeto(t, aVoo.xyz, arrasto, gravidade, s);

      cauda = trajeto(
        inicio, aVoo.xyz, arrasto, gravidade, s
      );

      meio = trajeto(
        0.5 * (inicio + t),
        aVoo.xyz,
        arrasto,
        gravidade,
        s
      );

      float pulsa = 0.5 + 0.5 * sin(
        fase + t * (34.0 + 38.0 * acaso)
        + 1.35 * sin(fase * 0.71 + 13.0 * t)
      );

      float cintila = mix(
        1.0,
        0.29 + 0.91 * pulsa,
        smoothstep(0.16, 0.89, idade)
      );

      float acende = smoothstep(0.008, 0.105, t);
      float apaga = 1.0 - smoothstep(0.52, 1.0, idade);

      float calor = mix(
        exp(-0.51 * t),
        exp(-0.27 * t),
        salgueiro
      );

      energia = aCor.w * acende * apaga * calor * cintila;

      largura = mix(0.074, 0.113, acaso);
      largura *= mix(1.0, 0.84, salgueiro);
      largura *= 1.0 - 0.34 * idade;

      // O metal incandescente esfria para a cor da estrela.
      cor = mix(
        cor,
        vec3(1.0, 0.82, 0.57),
        0.23 * exp(-5.6 * t)
      );

      fase += t * (8.0 + 8.0 * acaso);
    }

    energia *= peso;

    if (energia < 0.002) {
      return;
    }

    vec3 a = (mv * vec4(cauda, 1.0)).xyz;
    vec3 b = (mv * vec4(ponta, 1.0)).xyz;
    vec3 m = (mv * vec4(meio, 1.0)).xyz;

    if (max(a.z, max(b.z, m.z)) >= -0.01) {
      return;
    }

    // A fita é construída no plano da câmera, em metros.
    bool perspectiva = projectionMatrix[2][3] < -0.5;

    vec2 inicio2 = a.xy;
    vec2 meio2 = m.xy;

    if (perspectiva) {
      inicio2 *= b.z / a.z;
      meio2 *= b.z / m.z;
    }

    vec2 delta = b.xy - inicio2;
    float comprimento = length(delta);

    vec2 eixo = comprimento > 0.0001
      ? delta / comprimento
      : vec2(1.0, 0.0);

    vec2 normal = vec2(-eixo.y, eixo.x);

    // A curvatura fica dentro da fita de apenas dois triângulos.
    float curva = dot(meio2 - inicio2, normal);

    curva = clamp(
      curva,
      -0.48 * comprimento,
       0.48 * comprimento
    );

    float margem = max(0.27, largura * 5.2);

    float x = mix(
      -margem,
      comprimento + margem,
      uvLocal.x * 0.5 + 0.5
    );

    float y = mix(
      min(0.0, curva) - margem,
      max(0.0, curva) + margem,
      uvLocal.y * 0.5 + 0.5
    );

    vec2 deslocamento = eixo * (x - comprimento)
      + normal * y;

    vec3 vertice = vec3(b.xy + deslocamento, b.z);

    if (perspectiva) {
      float u = clamp(x / max(comprimento, 0.0001), 0.0, 1.0);
      vertice *= mix(a.z / b.z, 1.0, u);
    }

    vP = vec2(x, y);
    vForma = vec4(comprimento, curva, largura, fase);
    vLuz = vec4(cor, energia);

    gl_Position = projectionMatrix * vec4(vertice, 1.0);
  }
`;

const FRAGMENTO = /* glsl */ `
  varying vec2 vP;
  varying vec4 vForma;
  varying vec4 vLuz;
  varying float vModo;

  float hash21(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
  }

  float ruido(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);

    f = f * f * (3.0 - 2.0 * f);

    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));

    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
  }

  void main() {
    vec3 luz;

    if (vModo > 1.5) {
      vec2 p = vP;
      float r2 = dot(p, p);

      if (r2 > 1.0) {
        discard;
      }

      float t = vForma.x;
      float s = vForma.y;

      vec2 q = p * 2.65 + vec2(s * 0.71, s * 1.37);

      q += vec2(-0.105, -0.19) * t;

      float n1 = ruido(q);
      float n2 = ruido(
        mat2(1.67, 1.18, -1.18, 1.67) * q
        + n1 * 0.69
        + vec2(0.19, -0.12) * t
      );

      float n3 = ruido(q * 4.37 + n2 * 0.83);

      float nuvem = 0.53 * n1 + 0.32 * n2 + 0.15 * n3;

      float borda = 1.0 - smoothstep(
        0.15,
        0.98,
        r2 + 0.41 * (0.54 - nuvem)
      );

      float densidade = smoothstep(0.25, 0.75, nuvem);
      float volume = borda * densidade;
      float centro = 0.62 + 0.38 * exp(-3.1 * r2);

      luz = vLuz.rgb * vLuz.a * volume * centro;
    } else if (vModo > 0.5) {
      float r2 = dot(vP, vP);

      if (r2 > 1.0) {
        discard;
      }

      float t = vForma.x;
      float raio = vForma.z;
      float d2 = r2 * raio * raio;

      float nucleo = 3.85 * exp(-d2 / 0.105);
      float coroa = 0.39 * exp(-d2 / 1.13);
      float halo = 0.092 * exp(-r2 * 5.3);

      float borda = 1.0 - smoothstep(0.64, 1.0, r2);

      vec3 quente = vec3(1.0, 0.91, 0.74);

      luz = vLuz.a * borda * (
        quente * nucleo * exp(-4.4 * t)
        + vLuz.rgb * (coroa + halo)
      );
    } else {
      float comprimento = vForma.x;
      float curva = vForma.y;
      float raio = vForma.z;
      float fase = vForma.w;

      vec2 p = vP;

      float u = clamp(
        p.x / max(comprimento, 0.0001),
        0.0,
        1.0
      );

      float arco = 4.0 * curva * u * (1.0 - u);

      float dx = p.x - u * comprimento;
      float dy = p.y - arco;

      float d2 = dx * dx + dy * dy;

      vec2 atePonta = p - vec2(comprimento, 0.0);
      float ponta2 = dot(atePonta, atePonta);

      // Preserva a energia dos filamentos menores que um pixel.
      float pixel = length(vec2(dFdx(p.x), dFdy(p.x)));

      float r = raio * (0.17 + 0.83 * u);
      float filtro = 0.39 * pixel;

      float rf2 = r * r + filtro * filtro;
      float rp2 = raio * raio + filtro * filtro;

      float cobertura = r * inversesqrt(rf2);
      float coberturaPonta = raio * inversesqrt(rp2);

      float perfil = exp(-d2 / rf2) * cobertura;

      float grao = 0.84 + 0.16 * sin(
        p.x * 25.0 + fase + sin(p.x * 8.7 + fase)
      );

      float filete = perfil
        * (0.075 + 0.925 * u)
        * grao;

      float brasa = exp(-ponta2 / (1.18 * rp2))
        * coberturaPonta * coberturaPonta;

      float penumbra = 0.105
        * exp(-d2 / (8.8 * rf2))
        * cobertura
        * (0.12 + 0.88 * u);

      float aureola = 0.115
        * exp(-ponta2 / (10.0 * rp2))
        * coberturaPonta;

      vec3 cor = vLuz.rgb;

      vec3 incandescente = mix(
        cor,
        vec3(1.0, 0.91, 0.72),
        0.18
      );

      luz = vLuz.a * (
        cor * (0.94 * filete + penumbra + aureola)
        + incandescente * (1.37 * brasa)
      );
    }

    float alfa = clamp(
      max(luz.r, max(luz.g, luz.b)),
      0.0,
      1.0
    );

    if (alfa < 0.00035) {
      discard;
    }

    gl_FragColor = vec4(luz, alfa);

    #include <colorspace_fragment>
  }
`;

export class Fogos {
  readonly g = new THREE.Group();

  private readonly malha: THREE.InstancedMesh;
  private readonly explosoes: Explosao[] = [];
  private readonly ciclos: THREE.Vector4[];
  private readonly periodo: number;

  constructor(n = 26) {
    const quantidade = Number.isFinite(n)
      ? Math.max(0, Math.min(MAX_FOGOS, Math.floor(n)))
      : MAX_FOGOS;

    const capacidade = quantidade * MAX_PARTES;

    this.periodo = Math.max(VIDA, quantidade * 0.317);

    this.ciclos = Array.from(
      { length: MAX_FOGOS },
      () => new THREE.Vector4(2, 0, 0, 0)
    );

    const geometria = new THREE.PlaneGeometry(1, 1);

    const voo = new Float32Array(capacidade * 4);
    const cor = new Float32Array(capacidade * 4);
    const dados = new Float32Array(capacidade * 4);

    geometria.setAttribute(
      'aVoo',
      new THREE.InstancedBufferAttribute(voo, 4)
    );

    geometria.setAttribute(
      'aCor',
      new THREE.InstancedBufferAttribute(cor, 4)
    );

    geometria.setAttribute(
      'aDados',
      new THREE.InstancedBufferAttribute(dados, 4)
    );

    const material = new THREE.ShaderMaterial({
      uniforms: {
        uCiclo: { value: this.ciclos },
      },
      vertexShader: VERTICE,
      fragmentShader: FRAGMENTO,
      blending: THREE.AdditiveBlending,
      premultipliedAlpha: true,
      transparent: true,
      depthTest: true,
      depthWrite: false,
      fog: false,
      toneMapped: false,
      side: THREE.FrontSide,
    });

    this.malha = new THREE.InstancedMesh(
      geometria,
      material,
      capacidade
    );

    this.malha.name = 'Fogos da virada';
    this.malha.frustumCulled = false;
    this.malha.castShadow = false;
    this.malha.receiveShadow = false;

    this.g.name = 'Fogos';
    this.g.frustumCulled = false;

    const matriz = new THREE.Matrix4();
    const direcao = new THREE.Vector3();
    const inclinacao = new THREE.Euler();

    let indice = 0;

    for (let i = 0; i < quantidade; i++) {
      const tipo = i % 4;

      const x = 150 * (
        fracao(
          0.5 + i * 0.2718281828
          + (aleatorio(i, 0, 1) - 0.5) * 0.073
        ) - 0.5
      );

      const y = 26 + 36 * fracao(
        0.43 + i * 0.4142135624
        + aleatorio(i, 0, 2) * 0.126
      );

      const z = -30 + 60 * aleatorio(i, 0, 3);

      matriz.makeTranslation(x, y, z);

      const semente = 1.7 + aleatorio(i, 0, 4) * 83;

      const fase = (
        1.045
        + this.periodo * fracao(
          i * 0.61803398875
          + (aleatorio(i, 0, 5) - 0.5) * 0.018
        )
      ) % this.periodo;

      const intensidade = 0.83 + 0.29 * aleatorio(i, 0, 6);

      const raioBase = 8.1 + 4.9 * aleatorio(i, 0, 7);

      const raio = raioBase * (
        tipo === SALGUEIRO ? 1.13 :
        tipo === ANEL ? 0.91 :
        1
      );

      const tom = tipo === SALGUEIRO
        ? 0
        : (2 + i * 3) % CORES.length;

      const segundoTom = [3, 4, 1, 2, 0][tom]!;

      const principal = CORES[tom]!;
      const secundaria = CORES[segundoTom]!;

      const rotacao = TAU * aleatorio(i, 0, 8);

      inclinacao.set(
        (aleatorio(i, 0, 9) - 0.5) * 1.10,
        (aleatorio(i, 0, 10) - 0.5) * 1.65,
        rotacao,
        'YXZ'
      );

      const estrelas = tipo === ANEL
        ? 76
        : MAX_PARTES - 3;

      const exteriores = tipo === DUPLA
        ? 73
        : estrelas;

      for (let parte = 0; parte < estrelas + 3; parte++) {
        const offset = indice * 4;
        const j = parte - 3;

        const a = aleatorio(i, parte, 11);
        const b = aleatorio(i, parte, 12);
        const c = aleatorio(i, parte, 13);
        const d = aleatorio(i, parte, 14);
        const e = aleatorio(i, parte, 15);

        const interna = tipo === DUPLA && j >= exteriores;

        const tinta = interna ? secundaria : principal;

        let vida = 1.35 + 0.51 * b;
        let escala = 1;
        let energia = 1;

        direcao.set(0, 0, 0);

        if (j >= 0) {
          if (tipo === ANEL) {
            const angulo = TAU * (j + 0.24 * (a - 0.5))
              / estrelas;

            direcao.set(
              Math.cos(angulo),
              Math.sin(angulo),
              (b - 0.5) * 0.055
            );

            direcao.applyEuler(inclinacao);

            escala = 0.971 + 0.058 * c;
            vida = 1.49 + 0.32 * d;
          } else if (tipo === SALGUEIRO) {
            // Três coroas lançam os ramos em alturas diferentes.
            const camada = j % 3;
            const posicao = Math.floor(j / 3);

            const totalCamada = Math.ceil(
              (estrelas - camada) / 3
            );

            const azimute = rotacao
              + TAU * (posicao + 0.32 * camada) / totalCamada
              + (a - 0.5) * 0.092;

            const elevacao = (
              camada === 0 ? 0.18 :
              camada === 1 ? 0.53 :
              0.83
            ) + (b - 0.5) * 0.24;

            const horizontal = Math.sqrt(
              Math.max(0, 1 - elevacao * elevacao)
            );

            direcao.set(
              Math.cos(azimute) * horizontal,
              elevacao,
              Math.sin(azimute) * horizontal
            );

            escala = 0.81 + 0.22 * c;
            vida = 1.69 + 0.205 * d;
          } else {
            const k = interna ? j - exteriores : j;

            const total = interna
              ? estrelas - exteriores
              : exteriores;

            const altura = 1 - 2 * (
              k + 0.5 + (a - 0.5) * 0.47
            ) / total;

            const horizontal = Math.sqrt(
              Math.max(0, 1 - altura * altura)
            );

            const azimute = k * ANGULO_AUREO
              + rotacao
              + (b - 0.5) * 0.115
              + (interna ? 1.71 : 0);

            direcao.set(
              Math.cos(azimute) * horizontal,
              altura,
              Math.sin(azimute) * horizontal
            );

            if (tipo === ESFERA) {
              // Variação radial dá volume também ao interior.
              escala = 0.48 + 0.59 * Math.cbrt(c);
            } else if (interna) {
              escala = 0.405 + 0.115 * c;
              vida *= 0.91;
            } else {
              escala = 0.89 + 0.155 * c;
            }
          }

          direcao.multiplyScalar(raio * escala);

          const luminancia = 0.2126 * tinta.r
            + 0.7152 * tinta.g
            + 0.0722 * tinta.b;

          energia = intensidade
            * (1.17 + 0.49 * d)
            / (0.48 + 0.52 * luminancia);

          if (tipo === SALGUEIRO) {
            energia *= 0.91;
          }

          if (interna) {
            energia *= 0.93;
          }
        }

        voo[offset] = direcao.x;
        voo[offset + 1] = direcao.y;
        voo[offset + 2] = direcao.z;
        voo[offset + 3] = vida;

        // Variações de temperatura entre estrelas do mesmo calibre.
        const calor = tipo === SALGUEIRO
          ? 0.055 + 0.19 * a
          : 0.012 + 0.075 * a;

        cor[offset] = tinta.r + (1 - tinta.r) * calor;
        cor[offset + 1] = tinta.g + (0.84 - tinta.g) * calor;
        cor[offset + 2] = tinta.b + (0.62 - tinta.b) * calor;
        cor[offset + 3] = energia;

        dados[offset] = i;
        dados[offset + 1] = parte;
        dados[offset + 2] = e;
        dados[offset + 3] = tipo === SALGUEIRO ? 1 : 0;

        this.malha.setMatrixAt(indice, matriz);

        indice++;
      }

      this.explosoes.push({
        fase,
        semente,
        fim: indice,
        intensidade,
      });
    }

    this.malha.count = indice;
    this.malha.instanceMatrix.needsUpdate = true;

    this.malha.boundingSphere = new THREE.Sphere(
      new THREE.Vector3(0, 34, 0),
      112
    );

    this.g.add(this.malha);

    this.aplica(0);
  }

  aplica(t: number, forca = 1): number {
    const quantidade = this.explosoes.length;

    const nivel = Number.isFinite(forca)
      ? Math.max(0, Math.min(1, forca))
      : 0;

    if (nivel === 0 || quantidade === 0 || !Number.isFinite(t)) {
      this.g.visible = false;
      this.malha.count = 0;
      return 0;
    }

    const limite = nivel * quantidade;
    const ativas = Math.min(quantidade, Math.ceil(limite));

    let soma = 0;
    let visiveis = 0;

    for (let i = 0; i < quantidade; i++) {
      const explosao = this.explosoes[i]!;
      const ciclo = this.ciclos[i]!;

      if (i >= ativas) {
        ciclo.set(2, 0, 0, explosao.semente);
        continue;
      }

      const peso = Math.min(1, limite - i);

      const instante = t + explosao.fase;

      const local = instante
        - this.periodo * Math.floor(instante / this.periodo);

      const idade = local - SUBIDA;

      if (local >= VIDA) {
        ciclo.set(2, 0, 0, explosao.semente);
        continue;
      }

      const clarao = idade >= 0
        ? Math.exp(-7.65 * idade)
        : 0;

      ciclo.set(
        idade,
        peso,
        clarao * explosao.intensidade,
        explosao.semente
      );

      visiveis = explosao.fim;

      if (idade >= 0) {
        const residual = 0.092
          * Math.exp(-2.45 * idade)
          * Math.max(0, 1 - idade / (VIDA - SUBIDA));

        soma += peso
          * explosao.intensidade
          * (0.96 * clarao + residual);
      }
    }

    this.malha.count = visiveis;
    this.g.visible = visiveis > 0;

    return 1 - Math.exp(-1.72 * soma);
  }
}
