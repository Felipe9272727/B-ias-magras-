// A família de O VASO DA MÃE em massinha 3D: seis gatinhos irmãos e a mãe. Frente do boneco = +Z. Altura ~1,2 x escala.
import * as THREE from 'three';
import {caixa, caps, cil, clamp, esf, estrela, funde, grupo, lerp, malha, mat, Membro, noLugar, recorte, rnd, torno, toro, tuboCurvo, Vec, v3} from './massa';
import {centroPega, Pegada, pegadaDe, PINCA} from './pegada';

export const IDS = ['haiku', 'glm', 'deepseek', 'qwen', 'mimo', 'luna', 'sonnet'] as const; // do mais velho para a caçula, e a mãe
export type Id = (typeof IDS)[number];
export const CORES: Record<string, string> = {haiku: '#f08a3c', sonnet: '#9b6bd6', qwen: '#2fb5a8', luna: '#f0c23a', mimo: '#f07ba8', glm: '#5fae4b', deepseek: '#3f7fe0', minimax: '#e0483e'};
export const NOMES: Record<string, string> = {haiku: 'Haiku', sonnet: 'Sonnet', qwen: 'Qwen', luna: 'Luna', mimo: 'MiMo', glm: 'GLM', deepseek: 'DeepSeek', minimax: 'MiniMax'};

// ---------------------------------------------------------------- expressão do rosto (tudo número, para dar para misturar)
export type Rosto = {ps: number; pi: number; sh: number; sa: number; sd: number; pup: number; abre: number; larg: number; curva: number; dente: number; boch: number; suor: number; pisc: number; choro: number};
const R0: Rosto = {ps: 0.14, pi: 0, sh: 0, sa: 0, sd: 0, pup: 1, abre: 0, larg: 0.5, curva: 0.45, dente: 0, boch: 0, suor: 0, pisc: 0, choro: 0};
export const CARAS: Record<string, Rosto> = {
  normal: R0,
  feliz: {...R0, pi: 0.3, sh: 0.35, larg: 0.72, curva: 0.9, abre: 0.18},
  rindo: {...R0, ps: 0.16, pi: 0.45, sh: 0.6, larg: 0.85, curva: 1, abre: 0.8, dente: 1},
  susto: {...R0, ps: -0.12, sh: 1, sa: 0.25, pup: 0.55, abre: 0.85, larg: 0.32, curva: 0},
  bravo: {...R0, ps: 0.28, pi: 0.14, sh: -0.45, sa: -0.85, larg: 0.5, curva: -0.75},
  desconfiado: {...R0, ps: 0.36, pi: 0.26, sh: 0, sa: -0.2, sd: 0.9, larg: 0.36, curva: -0.25},
  triste: {...R0, ps: 0.3, sh: 0.2, sa: 0.9, larg: 0.42, curva: -0.85},
  culpado: {...R0, ps: 0.02, sh: 0.6, sa: 0.75, larg: 0.95, curva: 0.35, abre: 0.3, dente: 2, suor: 1, pup: 0.75},
  cheio: {...R0, ps: 0.1, sh: 0.55, sa: 0.3, larg: 0.3, curva: 0.05, boch: 1},
  safado: {...R0, ps: 0.34, pi: 0.3, sh: 0.1, sa: -0.45, larg: 0.7, curva: 0.85},
  emocao: {...R0, ps: 0.12, pi: 0.24, sh: 0.4, sa: 0.7, larg: 0.5, curva: 0.75, pup: 1.12},
  tedio: {...R0, ps: 0.43, pi: 0.1, larg: 0.36, curva: -0.15},
  dorme: {...R0, ps: 1, larg: 0.3, curva: 0.2},
  choro: {...R0, ps: 0.3, pi: 0.3, sh: 0.5, sa: 1, larg: 0.62, curva: -0.5, abre: 0.36, pup: 1.12, choro: 1},
};
export const mistura = (a: Rosto, b: Rosto, k: number) => { const r = {} as Rosto; for (const c of Object.keys(a) as (keyof Rosto)[]) r[c] = lerp(a[c], b[c], k); return r; };

// ---------------------------------------------------------------- olhos
const BRANCO = () => mat('#fffdf8', {rug: 0.22, relevo: 0, verniz: 0.8});
const PRETO = () => mat('#17111f', {rug: 0.18, relevo: 0, verniz: 0.9});
/** crânio de cada um (centro e raios) para a sobrancelha assentar na pele, no boné ou na franja */
export const CRANIO: Record<string, number[]> = {}; // cada cabeça anota o seu ao nascer
export class Olho {
  sobM: Membro | null = null; cr: number[] | null = null;
  /** troca a sobrancelha solta por uma de massinha que acompanha a curva da cabeça */
  assenta(id: string, corSob: string, corIris: string | null, cab: THREE.Group, p: Vec, giro: number) { this.cr = CRANIO[id] ?? null; if (this.cr) { this.sob.visible = false; this.sobM = new Membro(mat(corSob, {rug: 0.75})); this.sobM.mesh.castShadow = false; cab.add(this.sobM.mesh); this.px = p; this.giro = giro; } if (corIris) { const i = esf(this.r * 0.7, mat(corIris, {rug: 0.25, relevo: 0, verniz: 0.8}), [0, 0, this.r * 0.69], [1, 1.1, 0.42], [0, 0, 0], 24); i.castShadow = false; this.pup.add(i); } }
  px: Vec = [0, 0, 0]; giro = 0;
  g: THREE.Group; olho: THREE.Group; pup: THREE.Group; ps: THREE.Mesh; pi: THREE.Mesh; tampa: THREE.Group; sob: THREE.Mesh; reflexo: THREE.Mesh; r2: THREE.Mesh; brilho: THREE.MeshBasicMaterial;
  constructor(public lado: number, public r: number, pele: THREE.Material, corSob: string, p: Vec, giro = 0) {
    this.olho = grupo(esf(r, BRANCO(), [0, 0, 0], [1, 1, 1], [0, 0, 0], 28));
    this.pup = grupo(); const d = esf(r * 0.56, PRETO(), [0, 0, r * 0.79], [1, 1.12, 0.42], [0, 0, 0], 24);
    this.brilho = new THREE.MeshBasicMaterial({color: '#ffffff'});
    this.reflexo = malha(new THREE.SphereGeometry(r * 0.17, 12, 8), this.brilho, [-r * 0.2, r * 0.24, r * 0.99]); this.reflexo.castShadow = false;
    const r2 = malha(new THREE.SphereGeometry(r * 0.08, 10, 6), this.brilho, [r * 0.2, -r * 0.2, r * 0.98]); r2.castShadow = false;
    this.r2 = r2; this.pup.add(d, this.reflexo, r2); this.olho.add(this.pup);
    const casca = (baixo: boolean) => malha(new THREE.SphereGeometry(r * (baixo ? 1.09 : 1.12), 36, 18, 0, Math.PI * 2, baixo ? Math.PI / 2 : 0, Math.PI / 2), pele);
    this.ps = casca(false); this.pi = casca(true); this.tampa = grupo(this.ps, this.pi); this.olho.add(this.tampa);
    this.olho.scale.set(1, 1.16, 0.62);
    this.sob = caps(r * 0.17, r * 1.0, mat(corSob, {rug: 0.75}), [0, r * 1.62, r * 0.34], [0, 0, Math.PI / 2]);
    this.g = grupo(this.olho, this.sob); this.g.position.set(...p); this.g.rotation.y = giro * lado;
  }
  aplica(f: Rosto, olhar: [number, number], pisca: number) {
    const ps = Math.max(f.ps, pisca), pi = Math.max(f.pi, pisca * 0.35);
    this.ps.rotation.x = lerp(-1.25, 1.2, ps); this.pi.rotation.x = lerp(1.3, -1.15, pi);
    this.tampa.rotation.z = -this.lado * clamp(f.sa, -1, 1) * 0.3;
    this.pup.rotation.set(-olhar[1] * 0.5, olhar[0] * 0.62, 0); this.pup.scale.set(f.pup, f.pup, 1 + Math.max(0, 1 - f.pup) * 0.21);
    /* o brilho do olho some quando a palpebra passa por cima dele */
    { const cima = -this.ps.rotation.x, baixo = -this.pi.rotation.x, vis = (e: number, m: number) => clamp(Math.min(cima - e, e - baixo) / m); const g1 = vis(0.22 + olhar[1] * 0.5, 0.16), g2 = vis(-0.19 + olhar[1] * 0.5, 0.1); this.reflexo.visible = g1 > 0.02; this.r2.visible = g2 > 0.02; this.reflexo.scale.setScalar(Math.max(0.02, g1)); this.r2.scale.setScalar(Math.max(0.02, g2)); }
    const r = this.r; const alt = f.sh + (this.lado > 0 ? f.sd : -f.sd * 0.55);
    this.sob.position.y = r * (1.62 + alt * 0.42 - Math.max(0, ps - 0.2) * 0.35);
    this.sob.rotation.z = Math.PI / 2 - this.lado * f.sa * 0.55 + (this.lado > 0 ? f.sd * 0.18 : 0);
    if (this.sobM && this.cr) { const [cx, cy, cz, rx, ry, rz] = this.cr; const inc = -this.lado * f.sa * 0.55 + (this.lado > 0 ? f.sd * 0.18 : 0), y0 = this.px[1] + this.sob.position.y, x0 = this.px[0] + this.lado * r * 0.06; const V = (k: number, arco: number) => { const x = x0 + Math.cos(inc) * k * r * 0.78, y = Math.min(cy + ry * 0.86, y0 + Math.sin(inc) * k * r * 0.78 + arco * r); const q = 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2; return new THREE.Vector3(x, y, cz + rz * Math.sqrt(Math.max(0.06, q)) + r * 0.26); }; const a = V(-1, 0), c = V(1, 0), m = V(0, 0.16); this.sobM.set(a, m.multiplyScalar(2).addScaledVector(a, -0.5).addScaledVector(c, -0.5), c, r * 0.15, r * 0.15); }
  }
}

// ---------------------------------------------------------------- boca desenhada (decalque que acompanha a curva do rosto)
class Boca {
  cv = document.createElement('canvas'); tex: THREE.CanvasTexture; mesh: THREE.Mesh; ultimo = '';
  constructor(raio: number, esc: Vec, centro: Vec, alt: number, tam = 1, public tinta = '#2a1626') {
    this.cv.width = 640; this.cv.height = 512; this.tex = new THREE.CanvasTexture(this.cv); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4;
    const lar = 1.5 * tam, h = 1.2 * tam; // aberturas em radianos sobre a esfera do rosto
    const g = new THREE.SphereGeometry(raio * 1.006, 28, 22, Math.PI / 2 - lar / 2, lar, Math.PI / 2 + alt - h / 2, h);
    const p = g.attributes.uv; for (let i = 0; i < p.count; i++) p.setX(i, 1 - p.getX(i));
    const m = new THREE.MeshStandardMaterial({map: this.tex, transparent: true, roughness: 0.45, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, depthWrite: false});
    this.mesh = new THREE.Mesh(g, m); this.mesh.position.set(...centro); this.mesh.scale.set(...esc); this.mesh.rotation.y = 0; this.mesh.renderOrder = 3;
  }
  desenha(f: Rosto, fala: number) {
    const abre = clamp(Math.max(f.abre, fala * 0.95)), larg = f.larg - fala * 0.1 + (f.abre > 0.6 ? 0 : fala * 0.08), curva = f.curva;
    const k = [abre, larg, curva, f.dente].map((x) => x.toFixed(2)).join(); if (k === this.ultimo) return; this.ultimo = k;
    const x = this.cv.getContext('2d')!; x.setTransform(2, 0, 0, 2, 0, 0); x.clearRect(0, 0, 320, 256); x.lineCap = x.lineJoin = 'round';
    const L = 26 + larg * 104, cx = 160, cy = 112, c = curva * (18 + larg * 26);
    if (abre < 0.07) { x.strokeStyle = this.tinta; x.lineWidth = 13; x.beginPath(); x.moveTo(cx - L, cy - c * 0.55); x.quadraticCurveTo(cx, cy + c * 1.25, cx + L, cy - c * 0.55); x.stroke(); }
    else {
      const A = abre * 104; const cam = new Path2D();
      const y0 = cy - c * 0.5 - A * 0.16; const redonda = f.larg < 0.4 && f.abre > 0.5;
      if (redonda) cam.ellipse(cx, cy + 8, L * 0.92, A * 0.62, 0, 0, Math.PI * 2);
      else { cam.moveTo(cx - L, y0); cam.quadraticCurveTo(cx, y0 + c * 0.9 - 4, cx + L, y0); cam.bezierCurveTo(cx + L * 0.92, y0 + A * 0.95 + c * 0.5, cx + L * 0.45, y0 + A * 1.12 + c * 0.9, cx, y0 + A * 1.12 + c * 0.9); cam.bezierCurveTo(cx - L * 0.45, y0 + A * 1.12 + c * 0.9, cx - L * 0.92, y0 + A * 0.95 + c * 0.5, cx - L, y0); cam.closePath(); }
      x.save(); x.clip(cam); x.fillStyle = '#5b1328'; x.fillRect(0, 0, 320, 256);
      x.fillStyle = '#e8627a'; x.beginPath(); x.ellipse(cx, y0 + A * 1.2 + c * 0.9, L * 0.62, A * 0.5, 0, 0, Math.PI * 2); x.fill();
      if (f.dente > 1.5) { x.fillStyle = '#fffaf0'; x.fillRect(0, 0, 320, 256); x.strokeStyle = 'rgba(60,30,50,.55)'; x.lineWidth = 4; x.beginPath(); for (let i = -4; i <= 4; i++) { x.moveTo(cx + i * L * 0.26, 0); x.lineTo(cx + i * L * 0.26, 256); } x.moveTo(0, y0 + A * 0.6 + c * 0.6); x.quadraticCurveTo(cx, y0 + A * 0.72 + c * 1.05, 320, y0 + A * 0.6 + c * 0.6); x.stroke(); }
      else if (f.dente > 0.5 || abre > 0.35) { x.fillStyle = '#fffaf0'; x.beginPath(); x.moveTo(cx - L, y0 - 30); x.lineTo(cx + L, y0 - 30); x.lineTo(cx + L * 0.86, y0 + 8 + A * 0.12); x.quadraticCurveTo(cx, y0 + c * 0.9 + A * 0.24, cx - L * 0.86, y0 + 8 + A * 0.12); x.fill(); }
      x.restore(); x.strokeStyle = this.tinta; x.lineWidth = 9; x.stroke(cam);
    }
    this.tex.needsUpdate = true;
  }
}
class Bico {
  g: THREE.Group; baixo: THREE.Group;
  constructor(cor: string, p: Vec, r: number, h: number, lados = 24, chapado = false) {
    const m = mat(cor, {rug: 0.5, chapado}), m2 = mat(new THREE.Color(cor).multiplyScalar(0.78).getStyle(), {rug: 0.55, chapado});
    const c = (mm: THREE.Material, s: number) => { const x = malha(new THREE.ConeGeometry(r * s, h * s, lados), mm, [0, 0, h * s * 0.42], [Math.PI / 2, 0, 0], [1.15, 1, 0.62]); return x; };
    this.baixo = grupo(c(m2, 0.82)); this.baixo.position.y = -r * 0.24; const cima = c(m, 1); cima.position.y = r * 0.12; this.g = grupo(cima, this.baixo); this.g.position.set(...p);
  }
  desenha(f: Rosto, fala: number) { this.baixo.rotation.x = clamp(Math.max(f.abre * 0.8, fala)) * 0.75 + 0.02; }
}

// ---------------------------------------------------------------- o boneco
/** como a mão está virada: fechada num cabo (eixo, polegar para o lado positivo) ou com a palma para um lado (cima = para onde vão os dedos). Direções da sala, ou do corpo */
export type Punho = {eixo?: Vec; palma?: Vec; cima?: Vec; raio?: number; corpo?: boolean; fecha?: number};
/** de um jeito de segurar para o outro: a = antes, b = agora, u = quanto já virou */
export type MudaP = {a: Punho | null; b: Punho | null; u: number}; export type MudaS = {a: string | null; b: string | null; u: number};
export type Pose = {
  x: number; y: number; z: number; giro: number; agacha: number; frente: number; lado: number;
  cy: number; cp: number; cr: number; ox: number; oy: number; rosto: Rosto; fala: number;
  me: Vec; md: Vec; passo: number; /** radianos do passo por metro */ ritmo?: number; anda: number; pula: number; vira: number; senta?: number; semSinal?: boolean; mundoE?: Vec; mundoD?: Vec; kE?: number; kD?: number; tam?: number;
  dedoE?: number; dedoD?: number; pe?: number; ergue?: number; piscaX?: number; arrX?: number; arrZ?: number; arrY?: number; vE?: Vec; vD?: Vec; obst?: [number, number, number, number][]; segE?: string | null; segD?: string | null; rabo?: number; orelha?: number;
  punE?: MudaP | null; punD?: MudaP | null; trocaE?: MudaS; trocaD?: MudaS; mostraE?: Vec | null; mostraD?: Vec | null; pende?: number;
};
export const POSE0: Pose = {x: 0, y: 0, z: 0, giro: 0, agacha: 0, frente: 0, lado: 0, cy: 0, cp: 0, cr: 0, ox: 0, oy: 0, rosto: R0, fala: 0, me: [0.34, 0.27, 0.1], md: [-0.34, 0.27, 0.1], passo: 0, anda: 0, pula: 0, vira: 0};

const QUADRIL = 0.2, OMBRO = 0.56, PESCOCO = 0.63;
const OVAL: [number, number][] = Array.from({length: 14}, (_, i) => { const a = (i / 14) * Math.PI * 2; return [Math.cos(a) * (1 + 0.12 * Math.sin(a)), Math.sin(a)]; });
export class Boneco {
  raiz = new THREE.Group(); tomba = new THREE.Group(); corpo = new THREE.Group(); tronco = new THREE.Group(); cab = new THREE.Group();
  maoE = new THREE.Group(); maoD = new THREE.Group(); peE!: THREE.Group; peD!: THREE.Group; olhos: Olho[] = []; boca!: Boca | Bico; boch: THREE.Mesh[] = []; gotas: THREE.Mesh[] = [];
  bE: Membro; bD: Membro; pE: Membro; pD: Membro; vivo: ((t: number, p: Pose) => void)[] = []; semente: number; rBraco = 0.05; larguraOmbro = 0.2; ombroY = OMBRO; ombros: [THREE.Mesh, number][] = []; escala = 1; soltos: THREE.Object3D[] = []; cracha?: (nome: string, k: number) => void; moles: {o: THREE.Object3D; r: THREE.Euler; f: number; y: number}[] = []; private dedos: {l: number; prox: THREE.Group; dist: THREE.Group; iprox: THREE.Group; idist: THREE.Group; pol: THREE.Group}[] = []; raioCab = 0.3; raioT = 0.228; larg: [number, number] = [1, 0.95]; mangas: THREE.Group[] = []; orelhas: [THREE.Object3D, number][] = []; /** tamanho da mão: as luvas do goleiro são maiores */ garra = 1; /** saia: gira na cintura, ao contrário do tronco, para a barra não entrar no chão */ saia?: THREE.Group; /** cabeças e troncos dos vizinhos, nas medidas deste corpo */ outras: {c: THREE.Vector3; r: number}[] = []; /** voltas a mais que a conta de cada punho precisou para assentar */ voltas = [0, 0];
  /** peça que balança com o movimento (orelha, topete, chapéu) */
  mole(o: THREE.Object3D, f = 1, y = 0) { this.soltos.push(o); this.moles.push({o, r: o.rotation.clone(), f, y}); return o; }
  constructor(public id: string) {
    this.semente = Math.max(0, IDS.indexOf(id as Id)) * 7.3 + 1;
    const c = MONTA[id](this);
    const mb = mat(c.braco, {pano: 0.5, rug: 0.8}), mp = mat(c.perna, {pano: 0.4, rug: 0.8});
    this.bE = new Membro(mb); this.bD = new Membro(mb); this.pE = new Membro(mp); this.pD = new Membro(mp);
    const mm = mat(c.mao, {rug: 0.6, pano: 0.25}), pata = c.luva ? null : mat('#ff9fb8', {rug: 0.6}), papel = null as THREE.Material | null;
    const punho = c.punho ? mat(c.punho, {rug: 0.9, pano: 0.8}) : null;
    const mao = (l: number) => {
      const g = grupo(esf(0.058, mm, [0, -0.004, 0], [1.06, 1.05, 0.74], [0, 0, 0], 22)); if (pata) g.add(esf(0.026, pata, [0, -0.008, -0.032], [1.15, 0.95, 0.5], [0, 0, 0], 14)); if (punho) g.add(toro(this.rBraco * 0.98, 0.019, punho, [0, 0.052, 0], [Math.PI / 2, 0, 0]), esf(this.rBraco * 0.97, mb, [0, 0.05, 0], [1, 0.62, 1], [0, 0, 0], 18));
      const seg = (r: number, h: number) => (papel ? malha(new THREE.ConeGeometry(r * 1.15, h + r * 2, 4), papel, [0, -h / 2 - r * 0.4, 0], [Math.PI, 0.78, 0], [1, 1, 0.55]) : caps(r, h, mm, [0, -h / 2, 0]));
      const dedo = (xs: number[]) => { const prox = grupo(...xs.map((x) => { const q = seg(0.0215, 0.03); q.position.x = x; return q; })); prox.position.set(0, -0.04, 0); const dist = grupo(...xs.map((x) => { const q = seg(0.0195, 0.024); q.position.x = x; return q; }), ...(pata ? xs.map((x) => esf(0.0125, pata, [x, -0.02, -0.013], [1, 1.1, 0.6], [0, 0, 0], 10)) : [])); dist.position.set(0, -0.032, 0); prox.add(dist); return [prox, dist]; };
      const [prox, dist] = dedo([l * 0.0, l * 0.037]), [iprox, idist] = dedo([-l * 0.037]); const pol = grupo(seg(0.0215, 0.034)); pol.position.set(-l * 0.046, 0.004, -0.006); g.add(prox, iprox, pol); for (const q of [prox, iprox, pol]) q.traverse((o) => { o.castShadow = false; }); this.dedos.push({l, prox, dist, iprox, idist, pol}); return g;
    };
    for (const [m, l] of [[this.maoE, 1], [this.maoD, -1]] as [THREE.Group, number][]) { const g = mao(l); if (c.luva) { this.garra = 1.5; g.scale.setScalar(1.5); g.position.y = -0.02; g.add(cil(0.044, 0.052, 0.05, mat(c.luva, {rug: 0.7, pano: 0.4}), [0, 0.05, 0]), caixa(0.075, 0.05, 0.02, mat(c.luva, {rug: 0.7}), [0, -0.004, 0.04], [0, 0, 0], 0.009)); } m.add(g); }
    if (c.manga) { const mg = mat(c.manga, {rug: 0.9, pano: 0.8, dupla: true}); for (let i = 0; i < 2; i++) { const g = grupo(malha(new THREE.CylinderGeometry(0.063, 0.083, 0.13, 26, 1, true), mg, [0, -0.05, 0]), toro(0.081, 0.011, mat(c.barraManga ?? c.manga, {rug: 0.9, pano: 0.6}), [0, -0.112, 0], [Math.PI / 2, 0, 0])); this.mangas.push(g); this.corpo.add(g); } }
    for (const l of [1, -1]) { const o = esf(this.rBraco * (c.manga ? 1.32 : 1.14), c.manga ? mat(c.manga, {rug: 0.9, pano: 0.8, dupla: true}) : mb, [0, 0, 0], [1, 1, 1], [0, 0, 0], 18); this.ombros.push([o, l]); this.corpo.add(o); }
    const pe = () => { const sola = mat(c.sola ?? new THREE.Color(c.pe).multiplyScalar(0.6).getStyle(), {rug: 0.8}); const g = grupo(esf(0.105, mat(c.pe, {rug: 0.6, pano: 0.3}), [0, 0.062, 0.045], [0.86, 0.52, 1.28], [0, 0, 0], 24)); if (c.chinelo) { const t = mat(c.chinelo, {rug: 0.5, verniz: 0.3}); g.add(recorte(OVAL.map(([x, y]) => [x * 0.1, y * 0.158] as [number, number]), 0.018, t, [0, 0.006, 0.048], [Math.PI / 2, 0, 0], [1, 1, 1], true), tuboCurvo([[-0.082, 0.03, 0.03], [-0.04, 0.095, 0.1], [0, 0.085, 0.15], [0.04, 0.095, 0.1], [0.082, 0.03, 0.03]], [0.012, 0.014, 0.012], t, 24, 8)); } else { const q = cil(0.1, 0.104, 0.026, sola, [0, 0.013, 0.045], [0, 0, 0], 26); q.scale.set(0.9, 1, 1.32); g.add(q); if (c.meia) { g.add(cil(0.062, 0.066, 0.075, mat(c.meia, {rug: 0.95, pano: 0.8}), [0, 0.12, -0.006]), toro(0.062, 0.012, mat(c.barraMeia ?? c.meia, {rug: 0.95, pano: 0.8}), [0, 0.158, -0.006], [Math.PI / 2, 0, 0])); for (const z of [0.088, 0.122]) g.add(tuboCurvo([[-0.03, 0.098 - (z - 0.088) * 0.4, z], [0, 0.112 - (z - 0.088) * 0.5, z + 0.004], [0.03, 0.098 - (z - 0.088) * 0.4, z]], [0.006, 0.006], mat('#fffdf6', {rug: 0.8}), 10, 6)); } } return g; }; this.peE = pe(); this.peD = pe();
    for (const s of [1, -1]) { const b = esf(0.1, c.pele, [s * c.boch[0], c.boch[1], c.boch[2]], [1, 0.95, 0.9], [0, 0, 0], 22); b.scale.setScalar(0.001); this.boch.push(b); this.cab.add(b); }
    for (let i = 0; i < 3; i++) { const g = malha(new THREE.SphereGeometry(0.022, 12, 10), mat('#9fd8ff', {rug: 0.05, relevo: 0, verniz: 1}), [0, 0, 0], [0, 0, 0], [0.8, 1.4, 0.7]); g.visible = false; this.gotas.push(g); this.cab.add(g); }
    for (const o of this.olhos) o.assenta(id, c.sob, c.iris, this.cab, [o.g.position.x, o.g.position.y, o.g.position.z], o.g.rotation.y);
    this.cab.position.y = PESCOCO; this.corpo.add(this.tronco, this.cab, this.maoE, this.maoD, this.bE.mesh, this.bD.mesh); this.tomba.add(this.corpo, this.peE, this.peD, this.pE.mesh, this.pD.mesh); this.raiz.add(this.tomba); this.raiz.scale.setScalar(this.escala);
  }
  /** junta tudo que não se mexe sozinho na cabeça e no tronco (menos chamadas de desenho) */
  compacta() {
    const fora = new Set<THREE.Object3D>([...this.soltos, ...this.boch, ...this.gotas, ...this.olhos.map((o) => o.g), ...this.olhos.filter((o) => o.sobM).map((o) => o.sobM!.mesh), this.boca instanceof Boca ? this.boca.mesh : this.boca.g]);
    if (this.saia) { const s = this.saia, m = funde(s); fora.add(s.parent!); s.clear(); s.add(m); }
    for (const g of [this.cab, this.tronco]) { const fixos = g.children.filter((o) => !fora.has(o)); if (fixos.length < 2) continue; const q = new THREE.Group(); q.add(...fixos); g.add(funde(q)); }
    return this;
  }
  aplica(p: Pose, t: number) {
    const s = this.semente; const resp = Math.sin(t * 1.9 + s) + 0.25 * Math.sin(t * 3.8 + s); const pas = Math.sin(p.passo), k = p.anda;
    this.raiz.position.set(p.x, p.y + p.pula, p.z); this.raiz.rotation.y = p.giro; this.raiz.scale.setScalar(this.escala * (p.tam ?? 1)); this.tomba.rotation.set(p.vira, 0, 0);
    const baixa = p.agacha * 0.24 + Math.abs(Math.cos(p.passo)) * 0.03 * k; const estica = 1 + resp * 0.014 + (p.arrY ?? 0) * 0.09 - p.agacha * 0.16 + clamp(p.pula, 0, 0.4) * 0.35;
    this.corpo.position.set(-Math.sin(p.passo) * 0.022 * k, -baixa * 0.55, 0); this.corpo.scale.set(1 / Math.sqrt(estica), estica, 1 / Math.sqrt(estica));
    this.corpo.rotation.set(p.frente + 0.05 * k, pas * 0.13 * k, p.lado + pas * 0.075 * k);
    this.cab.rotation.set(p.cp + Math.sin(t * 0.9 + s) * 0.015 - p.frente * 0.55, p.cy + Math.sin(t * 0.53 + s * 2) * 0.03, p.cr - p.lado * 0.5 + Math.sin(t * 0.71 + s) * 0.014, 'YXZ');
    // olhos: piscada curta, a cada 3 a 5 s, diferente para cada um
    const ciclo = 3.1 + rnd(s) * 1.9; const fase = (t + s * 3.7) % ciclo; const pisca = fase < 0.16 ? Math.sin((fase / 0.16) * Math.PI) : 0;
    const mx = Math.sin(t * 0.37 + s * 5) * 0.06, my = Math.sin(t * 0.29 + s * 3) * 0.05;
    for (const o of this.olhos) o.aplica(p.rosto, [p.ox + mx, p.oy + my], o.lado > 0 ? Math.max(pisca, p.piscaX ?? 0, p.rosto.pisc) : Math.max(pisca, p.piscaX ?? 0) * (1 - p.rosto.pisc)); // pisc = piscadela de um olho só
    this.boca.desenha(p.rosto, p.fala);
    for (const b of this.boch) b.scale.setScalar(Math.max(0.001, p.rosto.boch * (1 + Math.sin(t * 9 + s) * 0.05 * p.rosto.boch)));
    for (const m of this.moles) m.o.rotation.set(m.r.x - (p.arrX ?? 0) * m.f * 1.1 - (p.arrY ?? 0) * m.y, m.r.y, m.r.z + (p.arrZ ?? 0) * m.f * 1.1 + Math.sin(t * 1.3 + s + m.f) * 0.012 * m.f);
    this.gotas.forEach((g, i) => { const ch = p.rosto.choro > 0.4 && this.olhos.length > 0, u = (t * (ch ? 0.85 : 0.55) + i * 0.37 + s) % 1, q = Math.sin(u * Math.PI); g.visible = p.rosto.suor > 0.4 || ch; if (ch) { const o = this.olhos[i % this.olhos.length], e = o.g.position, [cx, cy, cz, rx, ry, rz] = CRANIO[this.id], x = e.x + Math.sign(e.x) * (i > 1 ? 0.035 : -0.005), y = e.y - o.r * 1.0 - u * 0.17; g.position.set(x, y, cz + rz * Math.sqrt(Math.max(0.05, 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)) + 0.014); g.scale.set(1.05 * q, 1.8 * q, 0.8 * q); } else { g.position.set((i - 1) * 0.17 + 0.05, 0.47 - u * 0.24, 0.235 + Math.sin(u * 3) * 0.035); g.scale.set(0.8 * q, 1.4 * q, 0.7 * q); } });
    // ---- braços: mão no alvo (perto do corpo ou num ponto da sala), cotovelo resolvido, sem atravessar cabeça, tronco nem mesa
    this.raiz.updateMatrix(); this.tomba.updateMatrix(); this.corpo.updateMatrix(); const X = new THREE.Matrix4().multiplyMatrices(this.raiz.matrix, this.tomba.matrix).multiply(this.corpo.matrix), Xi = X.clone().invert(); const esc = this.escala * (p.tam ?? 1);
    const lo = this.larguraOmbro, rb = this.rBraco; for (const [o, l] of this.ombros) o.position.set(l * lo, this.ombroY, 0); const LISO = (x: number) => { const q = clamp(x); return q * q * (3 - 2 * q); };
    const cc = new THREE.Vector3(0, 0.272, 0).applyEuler(this.cab.rotation).add(this.cab.position);
    const larguraY = (y: number) => (y < 0.1 || y > 0.66 ? 0 : this.raioT * Math.sqrt(Math.max(0, 1 - ((y - 0.35) / 0.32) ** 2)));
    const forade = (v: THREE.Vector3, folga: number) => { const R = this.raioCab + folga; const d = v.clone().sub(cc); const m = d.length(); if (m < R) { if (m < 1e-3) d.set(0, 0, 1); v.copy(cc).addScaledVector(d.normalize(), R); } const L = larguraY(v.y) + folga * 0.8, h = Math.hypot(v.x, v.z); if (L > folga && h < L) { const q = h < 1e-3 ? 1 : L / h; if (h < 1e-3) v.z = L; else { v.x *= q; v.z *= q; } } };
    const outras = (this.outras = (p.obst ?? []).map((o) => ({c: new THREE.Vector3(o[0], o[1], o[2]).applyMatrix4(Xi), r: o[3] / esc})));
    // trecho do braço que entra em alguém sai pelo lado mais perto (o ombro não se mexe; mão que segura um ponto da sala também não)
    const desvia = (P: THREE.Vector3, Q: THREE.Vector3, wP: number, wQ: number, folga: number) => { const v = Q.clone().sub(P), vv = v.lengthSq() || 1e-6; for (const o of outras) { const u = clamp(o.c.clone().sub(P).dot(v) / vv), N = P.clone().addScaledVector(v, u), d = N.sub(o.c), m = d.length(), R = o.r + folga; if (m >= R || m < 1e-3) continue; const q = (R - m) / m, s2 = Math.max(0.35, (1 - u) ** 2 + u * u); P.addScaledVector(d, (q * (1 - u) * wP) / s2); Q.addScaledVector(d, (q * u * wQ) / s2); } };
    const dirL = (v: Vec, corpo?: boolean) => { const q = new THREE.Vector3(...v); return corpo ? q.normalize() : q.transformDirection(Xi); }; const base3 = (x: THREE.Vector3, y: THREE.Vector3, z: THREE.Vector3) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)), S = this.garra, V = THREE.Vector3;
    let n = 0; for (const [m, alvo, mundo, kk, vel, mao, l, muda, aponta, pun, mostra] of [[this.bE, p.me, p.mundoE, p.kE ?? 0, p.vE, this.maoE, 1, p.trocaE ?? {a: null, b: p.segE ?? null, u: 1}, p.dedoE ?? 0, p.punE ?? null, p.mostraE], [this.bD, p.md, p.mundoD, p.kD ?? 0, p.vD, this.maoD, -1, p.trocaD ?? {a: null, b: p.segD ?? null, u: 1}, p.dedoD ?? 0, p.punD ?? null, p.mostraD]] as [Membro, Vec, Vec | undefined, number, Vec | undefined, THREE.Group, number, MudaS, number, MudaP | null, Vec | null | undefined][]) {
      const A = new V(l * lo, this.ombroY, 0); const H = new V(alvo[0], alvo[1] + resp * 0.006 + Math.abs(pas) * 0.05 * k, alvo[2] - l * pas * 0.17 * k); const perto = 1 - clamp(kk);
      const pg = (s: string | null) => pegadaDe(s, this.escala), ga = muda.u < 1 ? pg(muda.a) : null, gb = pg(muda.b), us = muda.u, pa = pun && pun.u < 1 ? pun.a : null, pb = pun ? pun.b : null, up = pun ? pun.u : 1;
      // mão perto do rosto: fica no queixo, a comida é que chega na boca (nunca tapa os olhos)
      const naCara = LISO((0.27 - Math.abs(H.x)) / 0.1) * LISO((H.z - 0.08) / 0.12) * LISO((1.16 - H.y) / 0.12); if (H.y > 0.72) H.y = lerp(H.y, 0.72 + (H.y - 0.72) * 0.18, naCara * perto);
      if (kk !== 0 && mundo) { const solta = H.clone(); H.set(mundo[0], mundo[1], mundo[2]).applyMatrix4(Xi).lerp(solta, 1 - kk); }
      // alcance: passou do tamanho do braço, a mão para ali em vez de o braço virar mangueira
      const max = lerp(0.56, 0.72, clamp(kk)), livre = Math.max(perto, clamp(aponta));
      const braco = (H: THREE.Vector3) => {
        { const D = H.clone().sub(A), d = D.length(), s0 = max * 0.88; if (d > s0) H.copy(A).addScaledVector(D, (s0 + (max - s0) * (1 - Math.exp(-(d - s0) / (max - s0)))) / d); } forade(H, 0.055);
        for (let volta = 0; ; volta++) {
          const D = H.clone().sub(A), d = Math.max(0.02, D.length()), dir = D.clone().divideScalar(d); const alto = LISO((dir.y + 0.35) / 0.8); const polo = new V(l * lerp(0.85, 0.7, alto), lerp(-0.12, -0.7, alto), lerp(-0.5, 0.1, alto)); if (p.senta) polo.lerp(new V(l * 0.5, -0.25, -0.85), 0.7 * clamp(p.senta) * perto * (1 - alto)); polo.addScaledVector(dir, -polo.dot(dir)).normalize();
          const L = Math.sqrt(0.43 * 0.43 + (d * 1.02) ** 2 - Math.min(0.43, d * 1.02) ** 2 + 0.0004), h = Math.sqrt(Math.max(0.0006, (L / 2) ** 2 - (d / 2) ** 2)); const C = A.clone().addScaledVector(D, 0.48).addScaledVector(polo, h); forade(C, 0.045); const H0 = H.clone();
          for (let i = 0; i < 2; i++) { desvia(C, H, 0.6, livre, 0.062); desvia(A, C, 0, 1, 0.062); } forade(C, 0.045); { const M = C.clone().lerp(H, 0.55), M0 = M.clone(); forade(M, 0.05); M.sub(M0); C.addScaledVector(M, 0.9); H.addScaledVector(M, 0.5 * livre); }
          if (volta > 1 || H.distanceTo(H0) < 0.004) return {C, D, d, dir, polo};
        }
      };
      // o cabo atravessa a palma de lado a lado, com o polegar no lado positivo do eixo; os dedos saem o mais perto que der do antebraço
      const noCabo = (E: THREE.Vector3, f: THREE.Vector3) => { const y = f.clone().addScaledVector(E, -f.dot(E)); if (y.lengthSq() < 0.03) y.set(-l * 0.6, 0, 1).addScaledVector(E, -(E.z - l * 0.6 * E.x)); y.normalize().negate(); const x = E.clone().multiplyScalar(-l); return base3(x, y, new V().crossVectors(x, y)); };
      const naPalma = (N: THREE.Vector3, f: THREE.Vector3) => { const y = f.clone().addScaledVector(N, -f.dot(N)); if (y.lengthSq() < 0.03) y.set(0, 1, 0.3).addScaledVector(N, -(N.y + 0.3 * N.z)); y.normalize().negate(); const z = N.clone().negate(); return base3(new V().crossVectors(y, z), y, z); };
      const orienta = ({C, d, dir}: {C: THREE.Vector3; d: number; dir: THREE.Vector3}, H: THREE.Vector3) => {
        // punho solto: segue o antebraço, atrasa um pouco com a velocidade e dobra até 40 graus
        const ante = H.clone().sub(C).normalize(); const folga = clamp(0.5 - d * 0.62, 0.03, 0.4); const Qv = A.clone().lerp(H, 0.5).add(new V(l * folga * 0.62, -folga * 0.6, -folga * 0.22)); const dv = H.clone().sub(Qv).normalize(); if (vel && !aponta) dv.addScaledVector(new V(clamp(vel[0], -3, 3), clamp(vel[1], -3, 3), clamp(vel[2], -3, 3)), -0.07 * perto).normalize(); if (aponta > 0) dv.lerp(dir, aponta).normalize();
        const an = ante.angleTo(dv); if (an > 0.7) dv.lerp(ante, 1 - 0.7 / an).normalize();
        const y = dv.clone().negate(); const xr = new V(1, l * 0.35, -l * 0.45); xr.addScaledVector(y, -xr.dot(y)).normalize(); let q = base3(xr, y, new V().crossVectors(xr, y));
        const limita = (q1: THREE.Quaternion, lim: number) => { const f = new V(0, -1, 0).applyQuaternion(q1), a = ante.angleTo(f); return a > lim ? q1.clone().slerp(q, 1 - lim / a) : q1; };
        // com um objeto na mão: copo em pé no punho; coisa chata na pinça, de frente para quem ela mostra
        const comObj = (g: Pegada | null) => { if (!g || g.tipo === 'palma') return q; if (g.tipo === 'cabo') return limita(noCabo(dirL([0, 1, 0]), dv), 1.3); const N = mostra ? dirL(mostra) : new V(0, 0.06, 1).normalize(), u = new V(0, 1, 0).addScaledVector(ante, 0.45); const Yo = u.addScaledVector(N, -u.dot(N)); if (Yo.lengthSq() < 0.02) Yo.set(0, 1, 0).addScaledVector(N, -N.y); Yo.normalize(); return limita(base3(new V().crossVectors(Yo, N), Yo, N).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI - PINCA, 0, 0))), 1.45); };
        const comPunho = (k: Punho | null) => (!k ? null : limita(k.eixo ? noCabo(dirL(k.eixo, k.corpo), dv) : naPalma(dirL(k.palma ?? [0, 0, 1], k.corpo), k.cima ? dirL(k.cima, k.corpo) : dv), 1.7));
        const o = us < 1 ? comObj(ga).clone().slerp(comObj(gb), us) : comObj(gb); if (!pa && !pb) return o; const x = comPunho(pa) ?? o, w = comPunho(pb) ?? o; return up < 1 ? x.clone().slerp(w, up) : w;
      };
      // o que chega no ponto da sala é o meio do punho fechado, a palma ou o objeto da pinça, nunca o pulso
      const desce = S > 1 ? 0.02 : 0, noObj = (g: Pegada | null) => { if (!g) return new V(); const [a, f] = centroPega(g, S); return new V(0, -a - desce, -f); };
      const noPunho = (k: Punho | null, g: Pegada | null) => { if (!k) return noObj(g); if (k.eixo) { const [a, f] = centroPega({tipo: 'cabo', raio: (k.raio ?? 0.018) / esc, e: 1}, S); return new V(0, -a - desce, -f); } return new V(0, -0.045 * S - desce, -0.043 * S - (g ? g.raio * 2 : 0) - (k.raio ?? 0) / esc); };
      const centro = noPunho(pa, ga ?? gb).lerp(noPunho(pb, gb), up); if (!pa && !pb && us < 1) centro.copy(noObj(ga)).lerp(noObj(gb), us); const temC = centro.lengthSq() > 1e-6;
      const W = H.clone(); let r = braco(H), q = orienta(r, H); if (n === 0) this.voltas = [0, 0];
      // tres voltas bastam quase sempre; se o punho ainda está pulando entre duas respostas, segue amortecido até assentar
      if (temC && clamp(kk) > 0.01) { const mira = new V(), antes = new V(); for (let i = 0; i < 16; i++) { mira.copy(W).addScaledVector(centro.clone().applyQuaternion(q), -clamp(kk)); if (i > 2) { if (mira.distanceTo(antes) < 0.012) break; mira.lerp(antes, 0.6); this.voltas[n] = i; } antes.copy(mira); H.copy(mira); r = braco(H); q = orienta(r, H); } }
      if (gb && !pb && perto > 0.01) { const o = noObj(gb).applyQuaternion(q).add(H), o0 = o.clone(); forade(o, gb.tipo === 'pinca' ? 0.03 : gb.raio); if (o.distanceToSquared(o0) > 1e-6) { H.addScaledVector(o.sub(o0), us * perto); r = braco(H); q = orienta(r, H); } }
      const {C, d, dir, polo} = r; const eixo = new V().crossVectors(dir, polo).normalize(); const fino = clamp(1.1 - Math.max(0, d - 0.42) * 0.6, 0.86, 1.1); m.dobra(A, C, H, eixo, rb * 1.12 * fino, rb * 1.0 * fino, rb * 0.84 * fino); mao.position.copy(H); mao.quaternion.copy(q);
      { const g = this.mangas[n]; if (g) { const u = C.clone().sub(A).normalize(); g.position.copy(A); g.quaternion.setFromUnitVectors(new V(0, -1, 0), u); } }
      // dedos: fecham na medida do que seguram
      const G = this.dedos[n++]; const c0 = lerp(0.42 + Math.sin(t * 0.9 + s + l) * 0.05, 0.22, clamp(kk)), ci = lerp(c0, 0.02, aponta), cd = lerp(c0, 1, aponta); let F = [0.12 + cd * 1.35, 0.12 + cd * 1.45, 0.1 + ci * 1.35, 0.08 + ci * 1.45, 0.25 + cd * 0.75, -l * lerp(0.95, 0.25, cd)];
      const poe = (b: number[], w: number) => { F = F.map((x, i) => lerp(x, b[i], w * (1 - clamp(aponta)))); }; const punho = (raio: number) => { const w = clamp((raio / S - 0.018) / 0.046), a = lerp(0.95, 0.42, w), b = lerp(0.85, 0.68, w); return [a, b, a, b, lerp(1.35, 1.1, w), l * lerp(-0.1, 0.12, w)]; };
      const F0 = F, dedoObj = (g: Pegada | null) => (!g ? null : g.tipo === 'cabo' ? punho(g.raio) : g.tipo === 'pinca' ? [0.3, 0.22, 0.34, 0.2, 1.05, l * 0.42] : [0.42, 0.5, 0.42, 0.5, 0.75, -l * 0.3]);
      const dedoPun = (k: Punho | null, g: Pegada | null) => { if (!k) return null; if (k.eixo) return punho((k.raio ?? 0.018) / esc); if (g) return dedoObj(g); const f = k.fecha ?? 0.1; return [f + 0.06, f, f + 0.04, f, 0.3 + f * 0.5, -l * lerp(0.85, 0.4, clamp(f))]; };
      const mede = (x: number[] | null, w: number) => { if (x) poe(x, w); }; mede(dedoObj(ga), 1 - us); mede(dedoObj(gb), us); { const F1 = F; if (pa) mede(dedoPun(pa, ga ?? gb), 1); const Fa = F; F = pb ? F1 : F0; mede(dedoPun(pb, gb), 1); if (!pb && gb) F = F1; F = F.map((x, i) => lerp(Fa[i], x, up)); }
      G.prox.rotation.x = F[0]; G.dist.rotation.x = F[1]; G.iprox.rotation.x = F[2]; G.idist.rotation.x = F[3]; G.pol.rotation.set(F[4], 0, F[5]);
    }
    // pernas: o pé que está no chão anda para trás na mesma velocidade em que o corpo vai para a frente (não desliza)
    for (const [m, pe, l] of [[this.pE, this.peE, 1], [this.pD, this.peD, -1]] as [Membro, THREE.Group, number][]) {
      let f = (p.passo + (l > 0 ? 0 : Math.PI)) % (Math.PI * 2); if (f < 0) f += Math.PI * 2; const ps = Math.PI / (p.ritmo ?? 11) / 2 / esc; const chao = f > Math.PI / 2 && f < Math.PI * 1.5; const u = chao ? (f - Math.PI / 2) / Math.PI : ((f + Math.PI / 2) % (Math.PI * 2)) / Math.PI; const pz = (chao ? ps * (1 - 2 * u) : -ps * Math.cos(u * Math.PI)) * k, py = chao ? 0 : Math.sin(u * Math.PI) ** 1.2 * 0.085 * k; const ponta = chao ? LISO((u - 0.72) / 0.28) * 0.5 - LISO((0.16 - u) / 0.16) * 0.28 : lerp(0.5, -0.28, LISO(u));
      const F = new THREE.Vector3(l * (0.105 + p.agacha * 0.05 - 0.025 * k), py + 0.03, pz); pe.position.set(F.x, py + Math.max(0, ponta) * 0.03 * k, pz); pe.rotation.set(ponta * k, l * 0.16 * (1 - k * 0.6), 0);
      const Q0 = new THREE.Vector3(l * 0.095 - Math.sin(p.passo) * 0.022 * k, QUADRIL + 0.05 - baixa, 0); const J0 = Q0.clone().lerp(F, 0.5).add(new THREE.Vector3(l * p.agacha * 0.1, 0, p.agacha * 0.13 + py * 0.9)), T0 = F.clone().add(new THREE.Vector3(0, 0.02, 0));
      // sentado: a coxa vai por cima do assento e o pé sobra para fora da borda, com a sola meio virada para a frente; o pezinho balança
      const st = clamp(p.senta ?? 0); if (st > 0) { const bal = Math.sin(t * 1.15 + s * 2 + (l > 0 ? 0 : 1.9)) * 0.1 + Math.sin(t * 2.7 + s + l) * 0.035 + (l < 0 ? p.pe ?? 0 : 0), er = l < 0 ? p.ergue ?? 0 : 0, ab = 0.128 + Math.sin(t * 0.43 + s + l) * 0.008; Q0.lerp(new THREE.Vector3(l * 0.1, 0.222, 0.06), st); J0.lerp(new THREE.Vector3(l * 0.122, 0.245 + er * 0.45, 0.2), st); T0.lerp(new THREE.Vector3(l * ab, 0.214 + er * 0.95, 0.262), st); pe.position.lerp(new THREE.Vector3(l * ab, 0.158 + er + bal * 0.03, 0.345), st); pe.rotation.x = lerp(pe.rotation.x, -1.02 + bal, st); pe.rotation.y = lerp(pe.rotation.y, l * 0.26, st); const pd = clamp(p.pende ?? 0) * st; if (pd > 0) { /* adulto no banco alto: joelho dobrado, perna para baixo e o pé no descanso */ J0.lerp(new THREE.Vector3(l * 0.115, 0.235, 0.27), pd); T0.lerp(new THREE.Vector3(l * 0.112, 0.03 + er * 0.6, 0.265 + bal * 0.06), pd); pe.position.lerp(new THREE.Vector3(l * 0.112, -0.035 + er * 0.6, 0.262 + bal * 0.07), pd); pe.rotation.x = lerp(pe.rotation.x, 0.08 + bal * 0.5, pd); pe.rotation.y = lerp(pe.rotation.y, l * 0.14, pd); } }
      if (st <= 0 && l < 0 && p.ergue) { const e = p.ergue; pe.position.z += e * 0.36; pe.position.y += Math.abs(e) * 0.3; pe.rotation.x -= e * 0.7; T0.z += e * 0.36; T0.y += Math.abs(e) * 0.3; J0.z += e * 0.2; J0.y += Math.abs(e) * 0.1; }
      m.set(Q0, J0, T0, 0.064, 0.054);
    }
    for (const f of this.vivo) f(t, p);
  }
}

type Cfg = {braco: string; perna: string; mao: string; pe: string; pele: THREE.Material; boch: Vec; sob: string; iris: string; manga?: string; barraManga?: string; punho?: string; luva?: string; meia?: string; barraMeia?: string; sola?: string; chinelo?: string};
// ---------------------------------------------------------------- peças comuns da família
/** monta a saia presa na cintura (altura y); devolve onde pendurar as peças */
const fazSaia = (b: Boneco, y: number) => { const s = grupo(), g = grupo(s); s.position.y = -y; g.position.y = y; b.tronco.add(g); b.saia = s; b.vivo.push((_, p) => { g.rotation.set(-clamp(p.frente, -0.9, 0.9) * 0.84, 0, -clamp(p.lado, -0.5, 0.5) * 0.6); }); return s; };
const PELO = (c: string) => mat(c, {rug: 0.85, pano: 0.9}), PANO = (c: string, dupla = true) => mat(c, {rug: 0.92, pano: 0.75, relevo: 1.4, dupla}), CABELO = (c: string) => mat(c, {rug: 0.62, pano: 0.45, relevo: 1.8});
/** raio do tronco (feijão) em cada altura: toda roupa nasce dele e por isso assenta no corpo */
const CORPO: [number, number][] = [[0.13, 0.145], [0.215, 0.23], [0.228, 0.36], [0.19, 0.5], [0.12, 0.605], [0.075, 0.655]];
const _curva = new THREE.SplineCurve(CORPO.map(([r, y]) => new THREE.Vector2(r, y))).getPoints(120);
const perfil = (y: number) => { let m = _curva[0]; for (const q of _curva) if (Math.abs(q.y - y) < Math.abs(m.y - y)) m = q; return m.x; };
const tronco = (b: Boneco, m: THREE.Material, lx = 1, lz = 0.95) => { b.larg = [lx, lz]; b.raioT = 0.228 * Math.max(lx, lz) + 0.012; b.tronco.add(torno([[0.001, 0.13], ...CORPO, [0.001, 0.67]], m, [0, 0, 0], [0, 0, 0], [lx, 1, lz])); };
/** casca de pano entre duas alturas; phi 0 é a barriga */
const casca = (b: Boneco, y0: number, y1: number, folga: number, m: THREE.Material, phi0 = 0, phiL = Math.PI * 2) => { const n = Math.max(3, Math.round((y1 - y0) * 40)); const g = new THREE.LatheGeometry(Array.from({length: n + 1}, (_, i) => { const y = lerp(y0, y1, i / n); return new THREE.Vector2(perfil(y) + folga, y); }), 48, phi0, phiL); const x = malha(g, m, [0, 0, 0], [0, 0, 0], [b.larg[0], 1, b.larg[1]]); b.tronco.add(x); return x; };
/** bainha, gola ou elástico: rolinho de massa em volta do corpo */
const borda = (b: Boneco, y: number, folga: number, r: number, m: THREE.Material) => { const x = toro(perfil(y) + folga, r, m, [0, y, 0], [Math.PI / 2, 0, 0]); x.scale.set(b.larg[0], b.larg[1], 1.1); b.tronco.add(x); return x; };
/** ponto na superfície do tronco */
const noCorpo = (b: Boneco, az: number, y: number, folga = 0): Vec => { const r = perfil(y) + folga; return [Math.sin(az) * r * b.larg[0], y, Math.cos(az) * r * b.larg[1]]; };
const bermuda = (b: Boneco, m: THREE.Material, folga = 0.012, topo = 0.27, comp = 0.1) => { casca(b, 0.146, topo, folga, m); for (const l of [1, -1]) b.tronco.add(cil(0.1, 0.108, comp, m, [l * 0.103 * b.larg[0], 0.185 - comp / 2, 0]), toro(0.106, 0.011, m, [l * 0.103 * b.larg[0], 0.186 - comp, 0], [Math.PI / 2, 0, 0])); };
const camiseta = (b: Boneco, cor: string, gola: string, barra = 0.215, folga = 0.018) => { const m = PANO(cor); casca(b, barra, 0.632, folga, m); borda(b, barra + 0.004, folga, 0.011, m); borda(b, 0.618, folga * 0.8, 0.018, PANO(gola)); };
/** ponto na superfície da cabeça: az gira para os lados (+ = esquerda do boneco), el sobe */
const naCab = (b: Boneco, az: number, el: number, f = 1): Vec => { const [, cy, , rx, ry, rz] = CRANIO[b.id]; return [Math.sin(az) * Math.cos(el) * rx * f, cy + Math.sin(el) * ry * f, Math.cos(az) * Math.cos(el) * rz * f]; };
const risca = (b: Boneco, az0: number, el0: number, az1: number, el1: number, r: number, m: THREE.Material, f = 0.985) => b.cab.add(tuboCurvo([0, 0.25, 0.5, 0.75, 1].map((k) => naCab(b, lerp(az0, az1, k), lerp(el0, el1, k), f)), [r * 0.35, r, r * 0.8, r * 0.25], m, 20, 8));
const mecha = (b: Boneco, pts: [number, number, number][], raios: number[], m: THREE.Material) => { const x = tuboCurvo(pts.map(([a, e, f]) => naCab(b, a, e, f)), raios, m, 26, 12); b.cab.add(x); return x; };
/** touca de cabelo: cobre topo e nuca, deixa a testa livre para a sobrancelha */
const touca = (b: Boneco, m: THREE.Material, abre = 0.38, tomba = -0.42, f = 1.06, nuca = -0.42) => { const [, cy, , rx, ry, rz] = CRANIO[b.id]; const g = new THREE.SphereGeometry(1, 44, 30, 0, Math.PI * 2, 0, Math.PI * abre); g.rotateX(tomba); b.cab.add(malha(g, m, [0, cy, 0], [0, 0, 0], [rx * f, ry * f, rz * f])); if (nuca) for (let i = -3; i <= 3; i++) { const a = Math.PI + i * 0.5; const q = Math.abs(i) / 3; mecha(b, [[a, 0.6, 0.97], [a, 0.16, lerp(1.0, 0.95, q)], [a + (i % 2 ? 0.08 : -0.08), nuca + q * 0.3, 1.01]], [0.05, lerp(0.085, 0.062, q), 0.012], m); } };
type OpC = {s: Vec; pele: string; clara: string; dentro?: string; nariz?: string; palpebra?: string; sob: string; olho?: number; ox?: number; oy?: number; oreH?: number; oreW?: number; oreX?: number; oreI?: number; dobrada?: number; rosa?: string; foc?: number};
const cabeca = (b: Boneco, o: OpC) => {
  const P = PELO(o.pele), F = mat(o.clara, {rug: 0.82, pano: 0.6}), D = mat(o.dentro ?? '#ffb9c4', {rug: 0.8}); const [rx, ry, rz] = o.s.map((k) => 0.3 * k); CRANIO[b.id] = [0, 0.27, 0, rx, ry, rz]; b.raioCab = Math.max(rx, ry) * 0.97;
  b.cab.add(malha(new THREE.SphereGeometry(0.3, 44, 32), P, [0, 0.27, 0], [0, 0, 0], o.s));
  // focinho: bolota clara com o nariz em cima; a boca é desenhada nele
  const fk = o.foc ?? 1, fc: Vec = [0, 0.156, rz * 0.64], fs: Vec = [1.18 * fk, 0.8 * fk, 0.74]; b.cab.add(malha(new THREE.SphereGeometry(0.165, 40, 28), F, fc, [0, 0, 0], fs)); b.cab.add(esf(0.03, mat(o.nariz ?? '#d9637a', {rug: 0.3, verniz: 0.6, relevo: 0.3}), [0, fc[1] + 0.074 * fk, fc[2] + 0.108], [1.4, 0.86, 0.75], [-0.35, 0, 0], 20));
  const W = mat('#fffaf0', {rug: 0.5, relevo: 0}); for (const l of [1, -1]) for (let k = 0; k < 2; k++) b.cab.add(tuboCurvo([[l * 0.155 * fk, 0.172 - k * 0.036, fc[2] + 0.062], [l * rx * 0.82, 0.186 - k * 0.062, fc[2] + 0.052], [l * (rx * 0.98 + 0.035), 0.172 - k * 0.1, fc[2] - 0.02]], [0.0062, 0.0048, 0.0016], W, 18, 6));
  const R = mat(o.rosa ?? '#ff8f8f', {rug: 0.85}); for (const l of [1, -1]) { const az = l * 0.86; const p = naCab(b, az, -0.3, 0.965); b.cab.add(esf(0.05, R, p, [1, 0.72, 0.34], [0.3, az, 0], 20)); }
  for (const l of [1, -1]) for (const [a0, e0, a1, e1, f1, r0] of [[1.28, -0.12, 1.42, -0.3, 1.17, 0.052], [1.2, -0.36, 1.32, -0.58, 1.15, 0.046]]) b.cab.add(tuboCurvo([naCab(b, l * a0, e0, 0.9), naCab(b, l * lerp(a0, a1, 0.6), lerp(e0, e1, 0.5), 1.03), naCab(b, l * a1, e1, f1)], [r0, r0 * 0.8, 0.006], P, 16, 12)); // bochecha peluda
  // orelhas: atuam junto com o rosto (caem na culpa, viram para trás na raiva, sobem no susto)
  const H = o.oreH ?? 0.25, L = o.oreW ?? 0.118, X = o.oreX ?? 0.6, I = o.oreI ?? 0.34; for (const l of [1, -1]) {
    const dob = l < 0 ? o.dobrada ?? 0 : 0; const liso = (q: [number, number][]) => { if (!dob) return q; const s: [number, number][] = []; q.forEach((c, i) => { const d = q[i + 1]; if (!d) return s.push(c); for (let k = 0; k < 8; k++) s.push([lerp(c[0], d[0], k / 8), lerp(c[1], d[1], k / 8)]); }); return s; };
    const g = grupo(torno(liso([[0.001, H], [0.022, H * 0.94], [L * 0.52, H * 0.62], [L * 0.86, H * 0.28], [L, 0], [L * 0.9, -0.05], [0.001, -0.07]]), P, [0, 0, 0], [0, 0, 0], [1, 1, 0.52], 30), torno(liso([[0.001, H * 0.78], [0.016, H * 0.72], [L * 0.4, H * 0.42], [L * 0.62, H * 0.14], [L * 0.6, -0.01], [0.001, -0.02]]), D, [0, 0, L * 0.3], [0, 0, 0], [1, 1, 0.42], 26));
    // orelha dobrada: a metade de cima é a mesma orelha, só que tombada para a frente numa curva
    if (dob) g.children.forEach((c) => { const m = c as THREE.Mesh; m.updateMatrix(); const q = m.geometry.clone().applyMatrix4(m.matrix), v = q.attributes.position, y0 = H * 0.56, R = 0.024, F = 2.45; for (let i = 0; i < v.count; i++) { const d = v.getY(i) - y0; if (d <= 0) continue; const z = v.getZ(i), f = Math.min(d / R, F), s = Math.max(0, d - F * R); v.setY(i, y0 + (R - z) * Math.sin(f) + s * Math.cos(f)); v.setZ(i, R - (R - z) * Math.cos(f) + s * Math.sin(f)); } q.computeVertexNormals(); m.geometry = q; m.position.set(0, 0, 0); m.rotation.set(0, 0, 0); m.scale.set(1, 1, 1); });
    const p = naCab(b, Math.PI / 2 * l, Math.acos(X), 0.9); g.position.set(p[0], p[1], -0.015); g.rotation.set(-0.06, l * 0.18, -l * I); b.cab.add(b.mole(g, 0.7, 0.5)); b.orelhas.push([g, l]);
  }
  b.vivo.push((t, p) => { const r = p.rosto; const cai = clamp((p.orelha ?? 0) + Math.max(0, r.sa) * 0.55 + r.suor * 0.35 - Math.max(0, r.sh - 0.7), -0.25, 1), raiva = Math.max(0, -r.sa); const tique = Math.max(0, Math.sin(t * 0.83 + b.semente * 2) - 0.965) * 26; for (const [g, l] of b.orelhas) { g.rotation.z -= l * cai * 0.62; g.rotation.x -= cai * 0.12 + raiva * 0.35; g.rotation.y += l * raiva * 0.35; if (l > 0) g.rotation.z += Math.sin(t * 34) * 0.1 * clamp(tique); } });
  const r = o.olho ?? 0.082, x = o.ox ?? 0.122, y = o.oy ?? 0.318; const z = rz * Math.sqrt(1 - (x / rx) ** 2 - ((y - 0.27) / ry) ** 2) - r * 0.32; for (const l of [1, -1]) { const e = new Olho(l, r, o.palpebra ? PELO(o.palpebra) : P, o.sob, [l * x, y, z], 0.28); b.olhos.push(e); b.cab.add(e.g); }
  const bo = new Boca(0.165, fs, fc, 0.2, 1.22, '#3a1a26'); b.boca = bo; b.cab.add(bo.mesh); return P;
};
/** rabo: balança sozinho e engorda (arrepia) quando a mentira aperta */
const rabo = (b: Boneco, m: THREE.Material, ponta: THREE.Material, alt = 0.62, r = 0.042) => { const M = new Membro(m); b.corpo.add(M.mesh); const pt = esf(1, ponta, [0, 0, 0], [1, 1, 1], [0, 0, 0], 20); b.corpo.add(pt); b.vivo.push((t, p) => { const k = clamp(p.rabo ?? p.rosto.suor * 0.8), s = b.semente; const w = Math.sin(t * 1.6 + s) * 0.13 * (1 - k * 0.7) + Math.sin(t * 27) * 0.012 * k; const F = new THREE.Vector3(lerp(0.27, 0.1, k) + w * 0.6, alt + k * 0.2, -0.3), J = new THREE.Vector3(lerp(0.34, 0.12, k) - w, lerp(0.14, 0.3, k), -0.44), R = r * (0.9 + k * 1.15) + 0.02; for (let i = 0; i < 2; i++) for (const o of b.outras) for (const P of [F, J]) { const d = P.clone().sub(o.c), m = d.length(); if (m < o.r + R && m > 1e-3) { d.y *= 0.5; d.z = Math.min(d.z, 0.4 * Math.abs(d.x)); P.addScaledVector(d.normalize(), o.r + R - m); } } M.set(new THREE.Vector3(0, 0.24, -0.17), J, F, r * (1 + k * 0.6), r * (0.86 + k * 1.15)); pt.position.copy(F); pt.scale.setScalar(r * (0.9 + k * 1.15)); }); };
const ponto5 = (r: number, m: THREE.Material, miolo: THREE.Material) => { const g = grupo(); for (let i = 0; i < 5; i++) { const a = (i / 5) * Math.PI * 2; g.add(esf(r * 0.56, m, [Math.cos(a) * r * 0.62, Math.sin(a) * r * 0.62, 0], [1, 1, 0.4], [0, 0, 0], 12)); } g.add(esf(r * 0.42, miolo, [0, 0, r * 0.14], [1, 1, 0.5], [0, 0, 0], 12)); return g; };
const cola = (b: Boneco, g: THREE.Object3D, az: number, y: number, folga: number, inc = 0) => { g.rotation.order = 'YXZ'; b.tronco.add(noLugar(g, noCorpo(b, az, y, folga), [y > 0.4 ? -0.35 : 0, az, inc])); return g; };
const curativo = (b: Boneco, az: number, el: number, inc: number) => { const C = mat('#f0c79a', {rug: 0.7}), W = mat('#fff4e2', {rug: 0.8}); const g = grupo(caixa(0.1, 0.036, 0.012, C, [0, 0, 0], [0, 0, 0], 0.006), caixa(0.036, 0.038, 0.015, W, [0, 0, 0.001], [0, 0, 0], 0.005)); g.rotation.order = 'YXZ'; b.cab.add(noLugar(g, naCab(b, az, el, 1.012), [-el, az, inc])); };

const MONTA: Record<string, (b: Boneco) => Cfg> = {
  // HAIKU, 12: a mais velha, tigrada laranja, rabo de cavalo e jardineira; cara de quem ficou responsável pela casa
  haiku: (b) => {
    const P = cabeca(b, {s: [1.05, 0.99, 0.96], pele: '#f59a4a', clara: '#fff0dc', sob: '#7a3210', oreH: 0.26}), T = PELO('#cf6424'), H = CABELO('#8a3318'), J = PANO('#4472b8'), O = mat('#f2c14a', {rug: 0.28, metal: 0.7, relevo: 0.2}), S = PANO('#24a596');
    for (const l of [1, -1]) for (let k = 0; k < 2; k++) risca(b, l * (1.3 - k * 0.04), -0.02 - k * 0.24, l * (0.98 + k * 0.05), -0.05 - k * 0.2, 0.02, T);
    touca(b, H, 0.37, -0.46); for (const [a0, a1, e1, r] of [[-0.25, 0.32, 0.56, 0.05], [-0.25, 0.66, 0.42, 0.052], [-0.25, 1.02, 0.22, 0.05], [0.4, 1.36, 0.12, 0.052], [-0.6, -1.36, 0.12, 0.052], [-0.3, -0.66, 0.46, 0.052], [-0.3, -1.04, 0.24, 0.05]] as number[][]) mecha(b, [[a0, 1.12, 1.03], [lerp(a0, a1, 0.55), 0.86, 1.08], [a1, e1, 1.03]], [0.028, r, 0.008], H);
    const rc = grupo(toro(0.052, 0.03, S), tuboCurvo([[0, 0, 0], [0, 0.09, -0.1], [0, 0.03, -0.24], [0.01, -0.16, -0.28], [0.03, -0.36, -0.22]], [0.05, 0.1, 0.12, 0.085, 0.01], H, 40, 16)); b.cab.add(noLugar(rc, [0, 0.5, -0.215], [-0.35, 0, 0])); b.mole(rc, 1.3, 0.4); b.vivo.push(() => { const P = new THREE.Vector3(0.02, 0.2, -0.47).applyEuler(b.cab.rotation).add(b.cab.position); let k = 0, x = 0; for (const o of b.outras) { const q = clamp((o.r + 0.12 - P.distanceTo(o.c)) / 0.16); if (q > k) { k = q; x = Math.sign(P.x - o.c.x) || 1; } } rc.rotation.x -= k * 0.42; rc.rotation.z += x * k * 0.55; });
    tronco(b, P); camiseta(b, '#fff6e6', '#ff8f5a', 0.3, 0.014); for (const y of [0.36, 0.43, 0.5, 0.565]) casca(b, y, y + 0.022, 0.0215, PANO('#ff8f5a'));
    bermuda(b, J, 0.024, 0.34, 0.12); borda(b, 0.34, 0.026, 0.012, J); casca(b, 0.335, 0.49, 0.031, J, -0.62, 1.24); b.tronco.add(tuboCurvo([-0.62, -0.3, 0, 0.3, 0.62].map((a) => noCorpo(b, a, 0.49, 0.031)), [0.01, 0.01], J, 20, 8)); for (const l of [1, -1]) { b.tronco.add(tuboCurvo([noCorpo(b, l * 0.52, 0.48, 0.036), noCorpo(b, l * 0.62, 0.56, 0.034), [l * 0.125, 0.628, 0.0], noCorpo(b, Math.PI - l * 0.5, 0.5, 0.034), noCorpo(b, Math.PI - l * 0.3, 0.34, 0.03)], [0.02, 0.021, 0.02], J, 34, 8), esf(0.024, O, noCorpo(b, l * 0.52, 0.478, 0.05), [1, 1, 0.55], [-0.3, l * 0.5, 0], 16)); }
    casca(b, 0.375, 0.445, 0.037, PANO('#375fa0'), -0.27, 0.54); b.tronco.add(tuboCurvo([-0.27, 0, 0.27].map((a) => noCorpo(b, a, 0.445, 0.037)), [0.006, 0.006], mat('#ffd98a', {rug: 0.8}), 14, 6));
    rabo(b, P, T); b.escala = 1.12; return {braco: '#f59a4a', perna: '#f59a4a', mao: '#fff0dc', pe: '#fff6ea', sola: '#24a596', pele: P, boch: [0.2, 0.17, 0.165], sob: '#7a3210', iris: '#3f8f4a', manga: '#fff6e6', barraManga: '#ff8f5a', meia: '#ffffff', barraMeia: '#ff8f5a'};
  },
  // GLM, 11: o sabichão; óculos redondos, colete de lã, gravata-borboleta e risca no cabelo
  glm: (b) => {
    const P = cabeca(b, {s: [1.0, 1.02, 0.96], pele: '#8fce78', clara: '#f8fbe6', sob: '#2c5222', olho: 0.076, ox: 0.116, oreH: 0.23, oreW: 0.108}), H = CABELO('#2f5a34'), A = mat('#6b3a1e', {rug: 0.35, verniz: 0.5, relevo: 0.4}), L = PANO('#e0a63c'), M = PANO('#a8402f');
    touca(b, H, 0.37, -0.5); mecha(b, [[-0.55, 0.98, 1.03], [0.1, 0.86, 1.11], [0.72, 0.62, 1.05]], [0.045, 0.062, 0.016], H); mecha(b, [[-0.55, 1.05, 1.03], [0.35, 1.05, 1.11], [1.12, 0.5, 1.05]], [0.045, 0.066, 0.02], H); mecha(b, [[-0.62, 1.0, 1.02], [-0.85, 0.72, 1.07], [-1.1, 0.42, 1.03]], [0.035, 0.05, 0.016], H);
    { const e = b.olhos[0].g.position; for (const l of [1, -1]) b.cab.add(toro(0.104, 0.0145, A, [l * (e.x + 0.004), e.y, e.z + 0.052], [0, l * 0.26, 0]), tuboCurvo([[l * (e.x + 0.1), e.y + 0.02, e.z + 0.02], [l * 0.285, e.y + 0.02, 0.1], [l * 0.3, e.y, -0.02]], [0.0095, 0.0095], A, 12, 6)); b.cab.add(tuboCurvo([[-0.026, e.y + 0.012, e.z + 0.075], [0, e.y + 0.026, e.z + 0.084], [0.026, e.y + 0.012, e.z + 0.075]], [0.0115, 0.0115], A, 10, 8)); }
    tronco(b, P, 0.94, 0.92); camiseta(b, '#fbfaf3', '#fbfaf3', 0.23, 0.014); casca(b, 0.235, 0.545, 0.024, L); borda(b, 0.238, 0.024, 0.016, M); for (const l of [1, -1]) b.tronco.add(tuboCurvo([[0, 0.45, 0.212], noCorpo(b, l * 0.35, 0.535, 0.028), noCorpo(b, l * 1.1, 0.58, 0.022)], [0.013, 0.013], M, 16, 8)); for (let k = -2; k <= 2; k++) cola(b, malha(new THREE.OctahedronGeometry(0.036, 0), k % 2 ? PANO('#fff3d6', false) : PANO('#a8402f', false), [0, 0, 0], [0, 0, 0], [0.8, 1.15, 0.22]), k * 0.36, 0.35, 0.026);
    for (const l of [1, -1]) b.tronco.add(noLugar(malha(new THREE.ConeGeometry(0.05, 0.095, 22), M), [l * 0.055, 0.585, 0.158], [0, 0, l * Math.PI / 2], [1, 1, 0.55])); b.tronco.add(esf(0.026, M, [0, 0.585, 0.168], [1, 1.1, 0.8], [0, 0, 0], 14)); bermuda(b, PANO('#7a5236'), 0.012, 0.25, 0.11);
    rabo(b, P, PELO('#f8fbe6')); b.escala = 1.04; return {braco: '#fbfaf3', perna: '#8fce78', mao: '#8fce78', pe: '#5b3520', pele: P, boch: [0.19, 0.17, 0.165], sob: '#2c5222', iris: '#a5641e', punho: '#fbfaf3', meia: '#fbfaf3', barraMeia: '#a8402f'};
  },
  // DEEPSEEK, 10: o do plano; moletom vermelho, topete espetado, lápis na orelha
  deepseek: (b) => {
    const P = cabeca(b, {s: [1.08, 0.97, 0.97], pele: '#6b9df2', clara: '#eef5ff', sob: '#16316e', oreH: 0.25}), H = CABELO('#1f3d85'), V = PANO('#e14b3c'), V2 = PANO('#c23a30'), W = mat('#fffdf6', {rug: 0.8});
    touca(b, H, 0.34, -0.5); for (const [a, e, f, r] of [[0, 1.0, 1.5, 0.062], [-0.5, 0.92, 1.36, 0.056], [0.5, 0.92, 1.38, 0.056], [-0.95, 0.82, 1.22, 0.048], [0.95, 0.82, 1.22, 0.048], [2.2, 1.12, 1.34, 0.055], [-2.2, 1.12, 1.3, 0.055]] as number[][]) mecha(b, [[a, e + 0.12, 0.92], [a, e + 0.06, lerp(1, f, 0.45)], [a * 0.96, e, f]], [r * 1.15, r * 0.86, 0.006], H);
    for (const l of [1, -1]) for (const [a, e] of [[0.72, -0.12], [0.86, -0.02], [0.62, 0.0]]) b.cab.add(esf(0.0105, mat('#3f6fc8', {rug: 0.8}), naCab(b, l * a, e, 0.995), [1, 1, 0.5], [0, l * a, 0], 10));
    b.cab.add(noLugar(grupo(cil(0.013, 0.013, 0.2, mat('#ffc531', {rug: 0.4}), [0, 0, 0], [0, 0, 0], 6), cil(0.0145, 0.0145, 0.03, mat('#ff8fa6', {rug: 0.7}), [0, 0.112, 0]), malha(new THREE.ConeGeometry(0.013, 0.035, 10), mat('#f3d3a5'), [0, -0.117, 0], [Math.PI, 0, 0])), [0.318, 0.37, 0.05], [1.25, 0.1, 0.12]));
    tronco(b, P); casca(b, 0.2, 0.632, 0.026, V); borda(b, 0.2, 0.024, 0.02, V2); const cz = toro(0.142, 0.056, V, [0, 0.598, -0.04], [Math.PI / 2 - 0.3, 0, 0]); cz.scale.set(1, 1.05, 0.95); b.tronco.add(cz, esf(0.12, V, [0, 0.55, -0.2], [1.15, 0.95, 0.6], [0.3, 0, 0], 24)); for (const l of [1, -1]) b.tronco.add(tuboCurvo([[l * 0.05, 0.575, 0.19], [l * 0.058, 0.51, 0.222], [l * 0.05, 0.43, 0.247]], [0.0085, 0.0085], W, 14, 8), esf(0.013, W, [l * 0.05, 0.425, 0.249], [1, 1.4, 1], [0, 0, 0], 10));
    casca(b, 0.245, 0.36, 0.042, V2, -0.62, 1.24); b.tronco.add(tuboCurvo([-0.62, -0.3, 0, 0.3, 0.62].map((a) => noCorpo(b, a, 0.36, 0.042)), [0.01, 0.01], V2, 18, 8));
    bermuda(b, PANO('#2d3f63'), 0.012, 0.25, 0.115); rabo(b, P, PELO('#eef5ff')); b.escala = 0.99; return {braco: '#e14b3c', perna: '#6b9df2', mao: '#6b9df2', pe: '#2b2f3f', sola: '#f4f4f4', pele: P, boch: [0.205, 0.17, 0.165], sob: '#16316e', iris: '#2f63c9', punho: '#c23a30', meia: '#ffffff', barraMeia: '#e14b3c'};
  },
  // QWEN, 9: o goleiro que leva a culpa; luvas enormes, camisa 1, orelha dobrada e curativo
  qwen: (b) => {
    const P = cabeca(b, {s: [1.07, 0.96, 0.96], pele: '#48bfb0', clara: '#effffb', sob: '#0f4a45', dobrada: 1, oy: 0.314}), H = CABELO('#175e57'), V = '#d6ec4a', K = PANO('#26313d');
    touca(b, H, 0.4, -0.46); for (const [a0, a1, e1] of [[0.35, 1.34, 0.16], [0.3, 1.0, 0.3], [-0.3, -1.34, 0.16], [0.1, -0.42, 0.52], [0.05, -0.1, 0.5], [0.05, 0.26, 0.55], [0.15, 0.64, 0.45], [-0.1, -0.85, 0.42]] as number[][]) mecha(b, [[a0, 1.2, 1.02], [lerp(a0, a1, 0.6), 0.86, 1.09], [a1, e1, 1.03]], [0.03, 0.045, 0.008], H); curativo(b, -0.86, -0.08, 0.5);
    tronco(b, P); camiseta(b, V, '#26313d', 0.215); for (const l of [1, -1]) casca(b, 0.225, 0.56, 0.0215, K, l * 1.57 - 0.16, 0.32); const n1 = (z: number) => grupo(caps(0.017, 0.105, K, [0.004, 0, z]), caps(0.013, 0.03, K, [-0.022, 0.04, z], [0, 0, -0.9]), caps(0.0125, 0.052, K, [0.004, -0.062, z], [0, 0, Math.PI / 2])); b.tronco.add(noLugar(n1(0), [0, 0.42, 0.226], [-0.2, 0, 0], 1.15), noLugar(n1(0), [0, 0.42, -0.226], [0.2, Math.PI, 0], 1.3));
    bermuda(b, K, 0.012, 0.25, 0.11); rabo(b, P, PELO('#effffb')); b.escala = 0.93; return {braco: '#48bfb0', perna: '#48bfb0', mao: '#fffdf4', luva: '#ff7a2e', pe: '#ff7a2e', sola: '#26313d', pele: P, boch: [0.205, 0.17, 0.165], sob: '#0f4a45', iris: '#0f7f74', manga: V, barraManga: '#26313d', meia: '#26313d', barraMeia: V};
  },
  // MIMO, 8: só pensa em comida; redondo, camiseta listrada curta com a barriga de fora e farelo na boca
  mimo: (b) => {
    const P = cabeca(b, {s: [1.2, 0.95, 1.0], pele: '#fb93bb', clara: '#ffeef3', sob: '#7a2348', nariz: '#c43c6e', olho: 0.08, ox: 0.13, oreH: 0.21, oreX: 0.62, rosa: '#f45f8d', foc: 1.1}), H = CABELO('#a83a68'), Z = PANO('#3f7fd6');
    b.cab.add(tuboCurvo([[0, 0.53, 0.05], [0.0, 0.64, 0.08], [0.06, 0.7, 0.09], [0.115, 0.655, 0.095], [0.085, 0.61, 0.1], [0.055, 0.635, 0.1]], [0.05, 0.04, 0.034, 0.03, 0.022, 0.012], H, 44, 12)); b.soltos.push(b.cab.children[b.cab.children.length - 1]); mecha(b, [[0, 1.35, 1.0], [-0.3, 1.05, 1.06], [-0.55, 0.72, 1.02]], [0.035, 0.045, 0.01], H); mecha(b, [[0, 1.35, 1.0], [0.35, 1.08, 1.06], [0.6, 0.78, 1.02]], [0.035, 0.045, 0.01], H);
    const G = mat('#b9742c', {rug: 0.9, relevo: 2}); for (const [x, y, r] of [[0.13, 0.12, 0.012], [0.152, 0.148, 0.009], [-0.14, 0.105, 0.011], [0.1, 0.082, 0.009], [-0.155, 0.14, 0.008]]) { const q = Math.sqrt(Math.max(0.02, 1 - (x / 0.214) ** 2 - ((y - 0.156) / 0.145) ** 2)); b.cab.add(esf(r, G, [x, y, 0.192 + q * 0.122], [1, 1, 0.7], [0, 0, 0], 8)); }
    tronco(b, P, 1.24, 1.16); b.tronco.add(esf(0.2, mat('#ffeef3', {rug: 0.82, pano: 0.6}), [0, 0.29, 0.14], [0.98, 0.82, 0.72])); for (let i = 0; i < 7; i++) { const y = lerp(0.355, 0.63, i / 7); casca(b, y, lerp(0.355, 0.63, (i + 1) / 7) + 0.003, 0.026, PANO(i % 2 ? '#fff6ea' : '#f2b62e')); } borda(b, 0.357, 0.026, 0.013, PANO('#f2b62e')); borda(b, 0.618, 0.016, 0.019, PANO('#e0533f')); b.tronco.add(esf(0.012, mat('#e58aa8', {rug: 0.8}), [0, 0.272, 0.284], [1, 1.3, 0.4], [0, 0, 0], 10)); cola(b, esf(0.026, mat('#c8402c', {rug: 0.35, verniz: 0.4}), [0, 0, 0], [1.2, 0.85, 0.3]), 0.45, 0.46, 0.029);
    bermuda(b, Z, 0.012, 0.215, 0.1); borda(b, 0.212, 0.014, 0.017, Z); rabo(b, P, PELO('#ffeef3')); b.larguraOmbro = 0.232; b.escala = 0.9; return {braco: '#fb93bb', perna: '#fb93bb', mao: '#ffeef3', pe: '#e0533f', pele: P, boch: [0.225, 0.165, 0.17], sob: '#7a2348', iris: '#c23a72', manga: '#f2b62e', barraManga: '#fff6ea', meia: '#fff6ea', barraMeia: '#3f7fd6'};
  },
  // LUNA, 5: a caçula; cabeção, maria-chiquinha, vestido de estrelas e uma mochila maior que ela
  luna: (b) => {
    const P = cabeca(b, {s: [1.1, 1.0, 0.98], pele: '#ffd65c', clara: '#fffaea', sob: '#9a5c12', olho: 0.093, ox: 0.126, oy: 0.302, oreH: 0.18, oreW: 0.1, oreX: 0.5, oreI: 0.2, rosa: '#ff9d6b', foc: 0.88}), H = CABELO('#c9761c'), E = mat('#fff0a8', {rug: 0.45, brilha: '#ffd860', brilho: 0.18}), D = PANO('#9a7be0'), D2 = PANO('#7f5fce'), R = PANO('#e9473f', false), R2 = PANO('#c5342f', false);
    touca(b, H, 0.36, -0.42); for (const [a0, a1, e1] of [[0, -0.55, 0.5], [0, -0.18, 0.58], [0, 0.18, 0.58], [0, 0.55, 0.5]] as number[][]) mecha(b, [[a0, 1.25, 1.02], [a1 * 0.7, 0.88, 1.08], [a1, e1, 1.03]], [0.03, 0.05, 0.012], H);
    const xuxa: [THREE.Object3D, number][] = []; b.vivo.push(() => { for (const [g, l] of xuxa) { const P = new THREE.Vector3(l * 0.46, 0.36, -0.07).multiplyScalar(1.2).applyEuler(b.cab.rotation).add(b.cab.position); let k = 0; for (const o of b.outras) k = Math.max(k, clamp((o.r + 0.12 - P.distanceTo(o.c)) / 0.17)); g.rotation.z += l * k * 1.35; g.rotation.x -= k * 0.35; } });
    for (const l of [1, -1]) { const g = grupo(esf(0.04, mat('#ff5a7a', {rug: 0.3, verniz: 0.7, relevo: 0.2}), [0, 0, 0]), tuboCurvo([[l * 0.02, 0.0, 0], [l * 0.09, 0.055, -0.01], [l * 0.17, 0.0, -0.01], [l * 0.19, -0.1, 0]], [0.03, 0.062, 0.056, 0.008], H, 26, 14)); g.position.set(l * 0.325, 0.395, -0.06); b.cab.add(b.mole(g, 1.6, 1)); xuxa.push([g, l]); }
    tronco(b, P); casca(b, 0.33, 0.632, 0.02, D); borda(b, 0.618, 0.016, 0.02, PANO('#fff4d8')); const sa = fazSaia(b, 0.35); sa.add(torno([[0.242, 0.37], [0.262, 0.31], [0.298, 0.22], [0.325, 0.15], [0.318, 0.146], [0.25, 0.21], [0.22, 0.3]], D, [0, 0, 0], [0, 0, 0], [1, 1, 0.97])); borda(b, 0.345, 0.03, 0.015, D2); for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2; sa.add(esf(0.041, D2, [Math.sin(a) * 0.318, 0.148, Math.cos(a) * 0.309], [1, 0.62, 0.72], [0, a, 0], 12)); }
    for (const [a, y, r] of [[-0.42, 0.25, 0.034], [0.3, 0.22, 0.026], [0.85, 0.27, 0.032], [-1.05, 0.21, 0.026], [1.5, 0.22, 0.028], [-1.6, 0.27, 0.03], [2.4, 0.24, 0.03], [-2.4, 0.22, 0.03]]) { const q = 0.33 - (y - 0.15) * 0.42; sa.add(estrela(r, 0.008, E, [Math.sin(a) * q, y, Math.cos(a) * q * 0.97], [-0.42, a, a * 3])); } cola(b, estrela(0.05, 0.012, E), 0, 0.45, 0.026);
    const mo = grupo(caixa(0.36, 0.38, 0.2, R, [0, 0, 0], [0, 0, 0], 0.075), caixa(0.25, 0.17, 0.08, R2, [0, -0.07, -0.11], [0, 0, 0], 0.035), caixa(0.2, 0.014, 0.012, mat('#ffd24a', {rug: 0.4}), [0, -0.02, -0.152], [0, 0, 0], 0.005), toro(0.045, 0.014, R2, [0, 0.2, 0]), tuboCurvo([[-0.17, 0.1, -0.075], [0, 0.155, -0.085], [0.17, 0.1, -0.075]], [0.008, 0.008], mat('#ffd24a', {rug: 0.4}), 18, 6)); b.tronco.add(noLugar(mo, [0, 0.42, -0.325], [0.08, 0, 0])); for (const l of [1, -1]) b.tronco.add(tuboCurvo([[l * 0.12, 0.58, -0.24], [l * 0.135, 0.645, -0.05], [l * 0.14, 0.58, 0.12], [l * 0.165, 0.43, 0.175], [l * 0.225, 0.32, 0.06], [l * 0.17, 0.29, -0.24]], [0.024, 0.026, 0.024], R2, 40, 10));
    rabo(b, P, PELO('#fffaea'), 0.4, 0.036); b.cab.scale.setScalar(1.2); b.raioCab *= 1.2; b.escala = 0.72; return {braco: '#ffd65c', perna: '#ffd65c', mao: '#fffaea', pe: '#ff5a7a', sola: '#fff4d8', pele: P, boch: [0.205, 0.165, 0.165], sob: '#9a5c12', iris: '#a8641a', manga: '#9a7be0', barraManga: '#fff4d8', meia: '#ffffff', barraMeia: '#9a7be0'};
  },
  // SONNET, a mãe: coque com bobes, sombra no olho, vestido florido e avental; é quem interroga
  sonnet: (b) => {
    const P = cabeca(b, {s: [1.08, 1.0, 0.97], pele: '#b492ea', clara: '#f8f0ff', sob: '#3d2068', palpebra: '#8a5fd0', nariz: '#c94f86', olho: 0.082, oreH: 0.2, oreW: 0.106, rosa: '#f07ab0'}), H = CABELO('#4a2780'), B = mat('#ff7fae', {rug: 0.55, relevo: 1.6}), B2 = mat('#e85f93', {rug: 0.55}), O = mat('#f2c14a', {rug: 0.22, metal: 0.8, relevo: 0.1}), V = PANO('#e0576f'), A = PANO('#fff3dc'), A2 = PANO('#f0b94a');
    touca(b, H, 0.38, -0.44); for (const [a1, e1] of [[-1.08, 0.2], [1.08, 0.2], [-0.8, 0.42], [0.8, 0.42]]) mecha(b, [[a1 * 0.4, 1.1, 1.02], [a1 * 0.85, 0.75, 1.09], [a1, e1, 1.03]], [0.035, 0.055, 0.014], H); b.cab.add(esf(0.15, H, [0, 0.61, -0.12], [1.08, 0.86, 1], [0, 0, 0], 30), tuboCurvo([[-0.11, 0.6, -0.03], [0, 0.72, -0.02], [0.12, 0.63, -0.08], [0.06, 0.56, -0.22]], [0.02, 0.034, 0.03, 0.01], H, 26, 10));
    for (const [a, e, i] of [[-0.72, 0.76, 0.42], [0, 0.98, 0], [0.72, 0.76, -0.42]]) { const p = naCab(b, a, e, 1.13); const g = grupo(cil(0.05, 0.05, 0.13, B, [0, 0, 0], [0, 0, Math.PI / 2], 20)); for (const x of [-0.055, -0.018, 0.018, 0.055]) g.add(toro(0.05, 0.0085, B2, [x, 0, 0], [0, Math.PI / 2, 0])); g.add(cil(0.028, 0.028, 0.134, H, [0, 0, 0], [0, 0, Math.PI / 2])); b.cab.add(noLugar(g, p, [0, 0, i])); }
    for (const e of b.olhos) for (let k = 0; k < 3; k++) { const a = 0.42 + k * 0.34, R = e.r * 1.12; e.ps.add(tuboCurvo([[e.lado * Math.sin(a) * R, 0.004, Math.cos(a) * R], [e.lado * Math.sin(a + 0.1) * R * 1.17, 0.006 + k * 0.004, Math.cos(a + 0.1) * R * 1.2], [e.lado * Math.sin(a + 0.2) * R * 1.32, 0.026 + k * 0.006, Math.cos(a + 0.2) * R * 1.3]], [0.0085, 0.007, 0.002], mat('#2a1445', {rug: 0.5, relevo: 0}), 8, 6)); }
    for (const l of [1, -1]) { const g = grupo(esf(0.016, O, [0, 0, 0]), toro(0.034, 0.0085, O, [0, -0.045, 0], [0, 0.5, 0])); g.position.set(l * 0.318, 0.185, 0.045); b.cab.add(b.mole(g, 1.5, 0.6)); }
    tronco(b, P, 1.14, 1.06); casca(b, 0.33, 0.6, 0.02, V); const SAIA: [number, number][] = [[0.24, 0.385], [0.268, 0.31], [0.305, 0.2], [0.33, 0.09], [0.322, 0.082], [0.26, 0.2]]; const sa = fazSaia(b, 0.36); sa.add(torno(SAIA, V, [0, 0, 0], [0, 0, 0], [1.12, 1, 1.04])); const bs = toro(0.327, 0.014, PANO('#fff3dc'), [0, 0.088, 0], [Math.PI / 2, 0, 0]); bs.scale.set(1.12, 1.04, 1); sa.add(bs); borda(b, 0.598, 0.014, 0.02, PANO('#fff3dc'));
    const F = mat('#fff3dc', {rug: 0.8}), Mi = mat('#f2c14a', {rug: 0.6}); for (const [a, y] of [[1.15, 0.27], [1.45, 0.15], [1.9, 0.3], [2.3, 0.17], [2.8, 0.28], [-1.15, 0.24], [-1.5, 0.33], [-1.75, 0.16], [-2.3, 0.28], [-2.75, 0.15], [3.1, 0.14]]) { const q = lerp(0.34, 0.262, (y - 0.09) / 0.25); sa.add(noLugar(ponto5(0.032, F, Mi), [Math.sin(a) * q * 1.12, y, Math.cos(a) * q * 1.04], [-0.25, a, a * 2])); } for (const [a, y] of [[0.95, 0.47], [-0.95, 0.44], [2.5, 0.45], [-2.6, 0.48], [0.85, 0.56]]) cola(b, ponto5(0.028, F, Mi), a, y, 0.023);
    { const fr = (pts: [number, number][], m: THREE.Material, f0: number, fl: number) => malha(new THREE.LatheGeometry(new THREE.SplineCurve(pts.map(([x, y]) => new THREE.Vector2(x, y))).getPoints(20), 30, f0, fl), m, [0, 0, 0], [0, 0, 0], [1.12, 1, 1.04]); sa.add(fr([[0.258, 0.375], [0.284, 0.31], [0.321, 0.2], [0.338, 0.13]], A, -0.82, 1.64), fr([[0.341, 0.14], [0.346, 0.115]], A2, -0.82, 1.64), fr([[0.305, 0.275], [0.334, 0.19]], A2, -0.3, 0.6)); } casca(b, 0.375, 0.53, 0.032, A, -0.5, 1.0); borda(b, 0.375, 0.027, 0.016, A2); for (const l of [1, -1]) { b.tronco.add(tuboCurvo([0.53, 0.48, 0.43, 0.38].map((y) => noCorpo(b, l * 0.5, y, 0.032)), [0.01, 0.01], A2, 16, 8)); sa.add(tuboCurvo(([[0.262, 0.375], [0.286, 0.31], [0.323, 0.2], [0.343, 0.115]] as [number, number][]).map(([r, y]) => [Math.sin(l * 0.82) * r * 1.12, y, Math.cos(0.82) * r * 1.04] as Vec), [0.011, 0.011], A2, 20, 8)); } sa.add(noLugar(ponto5(0.042, V, Mi), [0, 0.232, 0.345], [-0.32, 0, 0]), tuboCurvo([-0.3, -0.1, 0.1, 0.3].map((a) => [Math.sin(a) * 0.309 * 1.12, 0.275, Math.cos(a) * 0.309 * 1.04] as Vec), [0.009, 0.009], PANO('#d8415f', false), 16, 8)); b.tronco.add(tuboCurvo([-0.5, -0.25, 0, 0.25, 0.5].map((a) => noCorpo(b, a, 0.53, 0.032)), [0.011, 0.011], A2, 18, 8)); for (const l of [1, -1]) b.tronco.add(tuboCurvo([noCorpo(b, l * 0.45, 0.525, 0.034), noCorpo(b, l * 0.65, 0.585, 0.03), [l * 0.125, 0.638, -0.02], noCorpo(b, Math.PI - l * 0.5, 0.52, 0.03)], [0.014, 0.014], A2, 28, 8), esf(0.06, A2, [l * 0.07, 0.375, -0.265], [1.2, 0.75, 0.5], [0, 0, l * 0.35], 18), tuboCurvo([[l * 0.02, 0.37, -0.265], [l * 0.05, 0.28, -0.3], [l * 0.075, 0.2, -0.33]], [0.014, 0.022, 0.018], A2, 14, 8));
    { const pr = mat('#fffdf6', {rug: 0.2, verniz: 0.8, relevo: 0}); for (let i = -4; i <= 4; i++) { const a = i * 0.24; b.tronco.add(esf(0.0165, pr, [Math.sin(a) * 0.17, 0.585 - Math.cos(a) * 0.03, Math.cos(a) * 0.155 + 0.012], [1, 1, 1], [0, 0, 0], 12)); } }
    rabo(b, P, PELO('#f8f0ff'), 0.58, 0.044); b.raioT = 0.285; b.larguraOmbro = 0.222; b.escala = 1.5; return {braco: '#b492ea', perna: '#b492ea', mao: '#f8f0ff', pe: '#b492ea', chinelo: '#1fa7b8', pele: P, boch: [0.2, 0.17, 0.165], sob: '#3d2068', iris: '#7a45c9', manga: '#d8415f', barraManga: '#fff3dc'};
  },
};
export const FACES = Object.keys(CARAS);
