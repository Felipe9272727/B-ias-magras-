// Os 8 atores de A CEIA em massinha 3D (os mesmos personagens do teatro de papel). Frente do boneco = +Z. Altura ~1,3.
import * as THREE from 'three';
import {caixa, caps, cil, clamp, esf, estrela, funde, grupo, lerp, malha, mat, Membro, noLugar, recorte, rnd, torno, toro, tuboCurvo, Vec, v3} from './massa';

export const IDS = ['haiku', 'sonnet', 'qwen', 'luna', 'mimo', 'glm', 'deepseek', 'minimax'] as const;
export type Id = (typeof IDS)[number];
export const CORES: Record<string, string> = {haiku: '#f08a3c', sonnet: '#9b6bd6', qwen: '#2fb5a8', luna: '#f0c23a', mimo: '#f07ba8', glm: '#5fae4b', deepseek: '#3f7fe0', minimax: '#e0483e', felipe: '#ffd23c'};
export const NOMES: Record<string, string> = {haiku: 'Haiku', sonnet: 'Sonnet', qwen: 'Qwen', luna: 'Luna', mimo: 'MiMo', glm: 'GLM', deepseek: 'DeepSeek', minimax: 'MiniMax', felipe: 'Felipe'};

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
export const CRANIO: Record<string, number[]> = {haiku: [0, 0.27, 0, 0.292, 0.29, 0.276], sonnet: [0, 0.285, -0.02, 0.322, 0.322, 0.318], qwen: [0, 0.275, 0, 0.32, 0.296, 0.296], luna: [0, 0.27, 0.02, 0.278, 0.278, 0.262], mimo: [0, 0.27, 0, 0.326, 0.284, 0.287], glm: [0, 0.272, -0.006, 0.345, 0.305, 0.308], deepseek: [0, 0.285, 0.055, 0.246, 0.246, 0.227], minimax: [0, 0.27, 0, 0.313, 0.278, 0.278], noel: [0, 0.29, 0, 0.31, 0.33, 0.31], felipe: [0, 0.275, 0, 0.29, 0.29, 0.278]};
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
    const casca = (baixo: boolean) => malha(new THREE.SphereGeometry(r * 1.135, 36, 18, 0, Math.PI * 2, baixo ? Math.PI / 2 : 0, Math.PI / 2), pele);
    this.ps = casca(false); this.pi = casca(true); this.tampa = grupo(this.ps, this.pi); this.olho.add(this.tampa);
    this.olho.scale.set(1, 1.16, 0.62);
    this.sob = caps(r * 0.17, r * 1.0, mat(corSob, {rug: 0.75}), [0, r * 1.62, r * 0.34], [0, 0, Math.PI / 2]);
    this.g = grupo(this.olho, this.sob); this.g.position.set(...p); this.g.rotation.y = giro * lado;
  }
  aplica(f: Rosto, olhar: [number, number], pisca: number) {
    const ps = Math.max(f.ps, pisca), pi = Math.max(f.pi, pisca * 0.35);
    this.ps.rotation.x = lerp(-1.25, 1.2, ps); this.pi.rotation.x = lerp(1.3, -1.15, pi);
    this.tampa.rotation.z = -this.lado * clamp(f.sa, -1, 1) * 0.3;
    this.pup.rotation.set(-olhar[1] * 0.5, olhar[0] * 0.62, 0); this.pup.scale.set(f.pup, f.pup, 1 + Math.max(0, 1 - f.pup) * 0.13);
    /* o brilho do olho some quando a palpebra passa por cima dele */
    { const cima = -this.ps.rotation.x, baixo = -this.pi.rotation.x, vis = (e: number, m: number) => clamp(Math.min(cima - e, e - baixo) / m); const g1 = vis(0.22 + olhar[1] * 0.5, 0.16), g2 = vis(-0.19 + olhar[1] * 0.5, 0.1); this.reflexo.visible = g1 > 0.02; this.r2.visible = g2 > 0.02; this.reflexo.scale.setScalar(Math.max(0.02, g1)); this.r2.scale.setScalar(Math.max(0.02, g2)); }
    const r = this.r; const alt = f.sh + (this.lado > 0 ? f.sd : -f.sd * 0.55);
    this.sob.position.y = r * (1.62 + alt * 0.42 - Math.max(0, ps - 0.2) * 0.35);
    this.sob.rotation.z = Math.PI / 2 - this.lado * f.sa * 0.55 + (this.lado > 0 ? f.sd * 0.18 : 0);
    if (this.sobM && this.cr) { const [cx, cy, cz, rx, ry, rz] = this.cr; const inc = -this.lado * f.sa * 0.55 + (this.lado > 0 ? f.sd * 0.18 : 0), y0 = this.px[1] + this.sob.position.y, x0 = this.px[0] + this.lado * r * 0.06; const V = (k: number, arco: number) => { const x = x0 + Math.cos(inc) * k * r * 0.78, y = Math.min(cy + ry * 0.86, y0 + Math.sin(inc) * k * r * 0.78 + arco * r); const q = 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2; return new THREE.Vector3(x, y, cz + rz * Math.sqrt(Math.max(0.06, q)) + r * 0.1); }; const a = V(-1, 0), c = V(1, 0), m = V(0, 0.16); this.sobM.set(a, m.multiplyScalar(2).addScaledVector(a, -0.5).addScaledVector(c, -0.5), c, r * 0.15, r * 0.15); }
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
export type Pose = {
  x: number; y: number; z: number; giro: number; agacha: number; frente: number; lado: number;
  cy: number; cp: number; cr: number; ox: number; oy: number; rosto: Rosto; fala: number;
  me: Vec; md: Vec; passo: number; anda: number; pula: number; vira: number; senta?: number; semSinal?: boolean; mundoE?: Vec; mundoD?: Vec; kE?: number; kD?: number; tam?: number;
  dedoE?: number; dedoD?: number; pe?: number; ergue?: number; piscaX?: number; arrX?: number; arrZ?: number; arrY?: number; vE?: Vec; vD?: Vec; obst?: [number, number, number, number][]; segE?: string | null; segD?: string | null;
};
export const POSE0: Pose = {x: 0, y: 0, z: 0, giro: 0, agacha: 0, frente: 0, lado: 0, cy: 0, cp: 0, cr: 0, ox: 0, oy: 0, rosto: R0, fala: 0, me: [0.34, 0.27, 0.1], md: [-0.34, 0.27, 0.1], passo: 0, anda: 0, pula: 0, vira: 0};

const QUADRIL = 0.2, OMBRO = 0.56, PESCOCO = 0.63;
export class Boneco {
  raiz = new THREE.Group(); tomba = new THREE.Group(); corpo = new THREE.Group(); tronco = new THREE.Group(); cab = new THREE.Group();
  maoE = new THREE.Group(); maoD = new THREE.Group(); peE!: THREE.Group; peD!: THREE.Group; olhos: Olho[] = []; boca!: Boca | Bico; boch: THREE.Mesh[] = []; gotas: THREE.Mesh[] = [];
  bE: Membro; bD: Membro; pE: Membro; pD: Membro; vivo: ((t: number, p: Pose) => void)[] = []; semente: number; rBraco = 0.05; larguraOmbro = 0.2; ombroY = OMBRO; ombros: [THREE.Mesh, number][] = []; escala = 1; soltos: THREE.Object3D[] = []; cracha?: (nome: string, k: number) => void; moles: {o: THREE.Object3D; r: THREE.Euler; f: number; y: number}[] = []; private dedos: {l: number; prox: THREE.Group; dist: THREE.Group; iprox: THREE.Group; idist: THREE.Group; pol: THREE.Group}[] = []; raioCab = 0.3; cheia: Record<string, boolean> = {};
  /** peça que balança com o movimento (orelha, topete, chapéu) */
  mole(o: THREE.Object3D, f = 1, y = 0) { this.soltos.push(o); this.moles.push({o, r: o.rotation.clone(), f, y}); return o; }
  constructor(public id: string) {
    this.semente = (id === 'felipe' ? 8 : Math.max(0, IDS.indexOf(id as Id))) * 7.3 + 1;
    const cfg = MONTA[id] ?? MONTA.qwen; const c = cfg(this);
    const mb = mat(c.braco, {pano: 0.5, rug: 0.8}), mp = mat(c.perna, {pano: 0.4, rug: 0.8});
    this.bE = new Membro(mb); this.bD = new Membro(mb); this.pE = new Membro(mp); this.pD = new Membro(mp);
    const mm = mat(c.mao, {rug: 0.6, pano: 0.25}), pata = id === 'qwen' || id === 'mimo' || id === 'minimax' ? mat(id === 'minimax' ? '#3a2a34' : '#ff9fb8', {rug: 0.6}) : null, papel = id === 'haiku' ? mat(c.mao, {rug: 0.9, chapado: true, relevo: 0.4}) : null;
    const punho = id === 'deepseek' ? mat('#d79a3c', {rug: 0.34, metal: 0.82, relevo: 0.5}) : id === 'haiku' || id === 'mimo' || id === 'felipe' ? null : mat(id === 'noel' ? '#fffaf2' : new THREE.Color(c.braco).offsetHSL(0, 0.02, 0.09).getStyle(), {rug: 0.9, pano: 0.8});
    const mao = (l: number) => {
      const g = grupo(esf(0.058, mm, [0, -0.004, 0], [1.06, 1.05, 0.74], [0, 0, 0], 22)); if (pata) g.add(esf(0.026, pata, [0, -0.008, -0.032], [1.15, 0.95, 0.5], [0, 0, 0], 14)); if (punho) g.add(toro(this.rBraco * 0.98, 0.019, punho, [0, 0.052, 0], [Math.PI / 2, 0, 0]));
      const seg = (r: number, h: number) => (papel ? malha(new THREE.ConeGeometry(r * 1.15, h + r * 2, 4), papel, [0, -h / 2 - r * 0.4, 0], [Math.PI, 0.78, 0], [1, 1, 0.55]) : caps(r, h, mm, [0, -h / 2, 0]));
      const dedo = (xs: number[]) => { const prox = grupo(...xs.map((x) => { const q = seg(0.0215, 0.03); q.position.x = x; return q; })); prox.position.set(0, -0.04, 0); const dist = grupo(...xs.map((x) => { const q = seg(0.0195, 0.024); q.position.x = x; return q; }), ...(pata ? xs.map((x) => esf(0.0125, pata, [x, -0.02, -0.013], [1, 1.1, 0.6], [0, 0, 0], 10)) : [])); dist.position.set(0, -0.032, 0); prox.add(dist); return [prox, dist]; };
      const [prox, dist] = dedo([l * 0.0, l * 0.037]), [iprox, idist] = dedo([-l * 0.037]); const pol = grupo(seg(0.0215, 0.034)); pol.position.set(-l * 0.046, 0.004, -0.006); g.add(prox, iprox, pol); for (const q of [prox, iprox, pol]) q.traverse((o) => { o.castShadow = false; }); this.dedos.push({l, prox, dist, iprox, idist, pol}); return g;
    };
    this.maoE.add(mao(1)); this.maoD.add(mao(-1));
    for (const l of [1, -1]) { const o = esf(this.rBraco * 1.14, mb, [0, 0, 0], [1, 1, 1], [0, 0, 0], 18); this.ombros.push([o, l]); this.corpo.add(o); }
    const pe = () => grupo(esf(0.105, mat(c.pe, {rug: 0.55}), [0, 0.052, 0.045], [0.86, 0.5, 1.28], [0, 0, 0], 24), id === 'noel' || id === 'haiku' ? grupo() : cil(0.1, 0.104, 0.024, mat(new THREE.Color(c.pe).multiplyScalar(0.6).getStyle(), {rug: 0.8}), [0, 0.013, 0.045], [0, 0, 0], 26)); const solado = (g: THREE.Group) => { const q = g.children[1] as THREE.Mesh; if (q.isMesh) q.scale.set(0.88, 1, 1.3); return g; }; this.peE = solado(pe()); this.peD = solado(pe());
    for (const s of [1, -1]) { const b = esf(0.1, c.pele, [s * c.boch[0], c.boch[1], c.boch[2]], [1, 0.95, 0.9], [0, 0, 0], 22); b.scale.setScalar(0.001); this.boch.push(b); this.cab.add(b); }
    for (let i = 0; i < 3; i++) { const g = malha(new THREE.SphereGeometry(0.022, 12, 10), mat('#9fd8ff', {rug: 0.05, relevo: 0, verniz: 1}), [0, 0, 0], [0, 0, 0], [0.8, 1.4, 0.7]); g.visible = false; this.gotas.push(g); this.cab.add(g); }
    this.raioCab = id === 'deepseek' ? 0.335 : id === 'mimo' || id === 'qwen' || id === 'glm' ? 0.315 : 0.3; const IRIS: Record<string, string> = {haiku: '#a8480f', sonnet: '#7a45c9', qwen: '#0f7f74', luna: '#a8701a', mimo: '#c23a72', glm: '#3f8a2c', deepseek: '#2a6fd0', minimax: '#a8331f', noel: '#3f78c0', felipe: '#6b3f1f'}; for (const o of this.olhos) o.assenta(id, SOB[id], IRIS[id], this.cab, [o.g.position.x, o.g.position.y, o.g.position.z], o.g.rotation.y);
    this.cab.position.y = PESCOCO; this.corpo.add(this.tronco, this.cab, this.maoE, this.maoD, this.bE.mesh, this.bD.mesh); this.tomba.add(this.corpo, this.peE, this.peD, this.pE.mesh, this.pD.mesh); this.raiz.add(this.tomba); this.raiz.scale.setScalar(this.escala);
    if (id === 'noel') for (const q of [this.peE, this.peD]) q.add(caixa(0.17, 0.02, 0.29, mat('#2f7fe0', {rug: 0.6}), [0, 0.006, 0.05], [0, 0, 0], 0.009), tuboCurvo([[-0.06, 0.03, 0.06], [0, 0.085, 0.12], [0.06, 0.03, 0.06]], [0.013, 0.013], mat('#ffd23c', {rug: 0.5}), 18, 8));
  }
  /** junta tudo que não se mexe sozinho na cabeça e no tronco (menos chamadas de desenho) */
  compacta() {
    const fora = new Set<THREE.Object3D>([...this.soltos, ...this.boch, ...this.gotas, ...this.olhos.map((o) => o.g), ...this.olhos.filter((o) => o.sobM).map((o) => o.sobM!.mesh), this.boca instanceof Boca ? this.boca.mesh : this.boca.g]);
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
    this.gotas.forEach((g, i) => { const ch = p.rosto.choro > 0.4 && this.olhos.length > 0, u = (t * (ch ? 0.85 : 0.55) + i * 0.37 + s) % 1, q = Math.sin(u * Math.PI); g.visible = p.rosto.suor > 0.4 || ch; if (ch) { const o = this.olhos[i % this.olhos.length], e = o.g.position, [cx, cy, cz, rx, ry, rz] = CRANIO[this.id] ?? CRANIO.mimo, x = e.x + Math.sign(e.x) * (i > 1 ? 0.035 : -0.005), y = e.y - o.r * 1.0 - u * 0.17; g.position.set(x, y, cz + rz * Math.sqrt(Math.max(0.05, 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)) + 0.014); g.scale.set(1.05 * q, 1.8 * q, 0.8 * q); } else { g.position.set((i - 1) * 0.17 + 0.05, 0.47 - u * 0.24, 0.235 + Math.sin(u * 3) * 0.035); g.scale.set(0.8 * q, 1.4 * q, 0.7 * q); } });
    // ---- braços: mão no alvo (perto do corpo ou num ponto da sala), cotovelo resolvido, sem atravessar cabeça, tronco nem mesa
    this.raiz.updateMatrix(); this.tomba.updateMatrix(); this.corpo.updateMatrix(); const X = new THREE.Matrix4().multiplyMatrices(this.raiz.matrix, this.tomba.matrix).multiply(this.corpo.matrix), Xi = X.clone().invert(); const esc = this.escala * (p.tam ?? 1);
    const lo = this.larguraOmbro, rb = this.rBraco; for (const [o, l] of this.ombros) o.position.set(l * lo, this.ombroY, 0); const LISO = (x: number) => { const q = clamp(x); return q * q * (3 - 2 * q); };
    const cc = new THREE.Vector3(0, 0.272, 0).applyEuler(this.cab.rotation).add(this.cab.position);
    const larguraY = (y: number) => (y < 0.1 || y > 0.66 ? 0 : (id0 === 'noel' ? 0.3 : 0.228) * Math.sqrt(Math.max(0, 1 - ((y - 0.35) / 0.32) ** 2)));
    const id0 = this.id; const forade = (v: THREE.Vector3, folga: number) => { const R = this.raioCab + folga; const d = v.clone().sub(cc); const m = d.length(); if (m < R) { if (m < 1e-3) d.set(0, 0, 1); v.copy(cc).addScaledVector(d.normalize(), R); } const L = larguraY(v.y) + folga * 0.8, h = Math.hypot(v.x, v.z); if (L > folga && h < L) { const q = h < 1e-3 ? 1 : L / h; if (h < 1e-3) v.z = L; else { v.x *= q; v.z *= q; } } };
    const acima = LISO((new THREE.Vector3(0, this.ombroY, 0).applyMatrix4(X).y - 0.62) / 0.1);
    const outras = (p.obst ?? []).map((o) => ({c: new THREE.Vector3(o[0], o[1], o[2]).applyMatrix4(Xi), r: o[3] / esc})); const vizinho = (v: THREE.Vector3, folga: number, k: number) => { if (k <= 0) return; for (const o of outras) { const d = v.clone().sub(o.c), m = d.length(), R = o.r + folga; if (m < R && m > 1e-3) v.addScaledVector(d, ((R - m) / m) * k); } };
    const foraMesa = (v: THREE.Vector3, r: number) => { const w = v.clone().applyMatrix4(X); const b = -1; void acima; if (b <= 0 || w.y > r) return; };
    let n = 0; for (const [m, alvo, mundo, kk, vel, mao, l, seg, aponta] of [[this.bE, p.me, p.mundoE, p.kE ?? 0, p.vE, this.maoE, 1, p.segE, p.dedoE ?? 0], [this.bD, p.md, p.mundoD, p.kD ?? 0, p.vD, this.maoD, -1, p.segD, p.dedoD ?? 0]] as [Membro, Vec, Vec | undefined, number, Vec | undefined, THREE.Group, number, string | null | undefined, number][]) {
      const A = new THREE.Vector3(l * lo, this.ombroY, 0); const H = new THREE.Vector3(alvo[0], alvo[1] + resp * 0.006 + Math.abs(pas) * 0.05 * k, alvo[2] - l * pas * 0.17 * k); const perto = 1 - clamp(kk);
      // mão perto do rosto: fica no queixo, a comida é que chega na boca (nunca tapa os olhos)
      const naCara = LISO((0.27 - Math.abs(H.x)) / 0.1) * LISO((H.z - 0.08) / 0.12) * LISO((1.16 - H.y) / 0.12); if (H.y > 0.72) H.y = lerp(H.y, 0.72 + (H.y - 0.72) * 0.18, naCara * perto);
      if (Math.abs(kk) > 0.001 && mundo) H.lerp(new THREE.Vector3(...mundo).applyMatrix4(Xi), 1).lerp(new THREE.Vector3(alvo[0], alvo[1], alvo[2]), 1 - kk);
      // alcance: passou do tamanho do braço, a mão para ali em vez de o braço virar mangueira
      const max = lerp(0.56, 0.72, clamp(kk)); { const D = H.clone().sub(A), d = D.length(), s0 = max * 0.88; if (d > s0) H.copy(A).addScaledVector(D, (s0 + (max - s0) * (1 - Math.exp(-(d - s0) / (max - s0)))) / d); }
      const livre = Math.max(perto, clamp(aponta)); vizinho(H, 0.075, livre); { const M = H.clone().sub(A).multiplyScalar(0.72).add(A), M0 = M.clone(); vizinho(M, 0.06, livre); H.add(M.sub(M0).multiplyScalar(1.1)); } forade(H, 0.055); foraMesa(H, 0.055);
      const D = H.clone().sub(A), d = Math.max(0.02, D.length()), dir = D.clone().divideScalar(d); const alto = LISO((dir.y + 0.35) / 0.8); const polo = new THREE.Vector3(l * lerp(0.85, 0.7, alto), lerp(-0.12, -0.7, alto), lerp(-0.5, 0.1, alto)); if (p.senta) polo.lerp(new THREE.Vector3(l * 0.5, -0.25, -0.85), 0.7 * clamp(p.senta) * perto * (1 - alto)); polo.addScaledVector(dir, -polo.dot(dir)).normalize();
      const L = Math.sqrt(0.43 * 0.43 + (d * 1.02) ** 2 - Math.min(0.43, d * 1.02) ** 2 + 0.0004), h = Math.sqrt(Math.max(0.0006, (L / 2) ** 2 - (d / 2) ** 2)); const C = A.clone().addScaledVector(D, 0.48).addScaledVector(polo, h); vizinho(C, 0.06, 1); forade(C, 0.045); foraMesa(C, 0.045);
      const eixo = new THREE.Vector3().crossVectors(dir, polo).normalize(); const fino = clamp(1.1 - Math.max(0, d - 0.42) * 0.6, 0.86, 1.1); m.dobra(A, C, H, eixo, rb * 1.12 * fino, rb * 1.0 * fino, rb * 0.84 * fino); mao.position.copy(H);
      // punho: segue o antebraço, atrasa um pouco com a velocidade e dobra até 40 graus para o objeto ficar na direção certa
      const ante = H.clone().sub(C).normalize(); const folga = clamp(0.5 - d * 0.62, 0.03, 0.4); const Qv = A.clone().lerp(H, 0.5).add(new THREE.Vector3(l * folga * 0.62, -folga * 0.6, -folga * 0.22)); const dv = H.clone().sub(Qv).normalize(); if (vel && !aponta) dv.addScaledVector(new THREE.Vector3(clamp(vel[0], -3, 3), clamp(vel[1], -3, 3), clamp(vel[2], -3, 3)), -0.07 * perto).normalize(); if (aponta > 0) dv.lerp(dir, aponta).normalize();
      const an = ante.angleTo(dv); if (an > 0.7) dv.lerp(ante, 1 - 0.7 / an).normalize();
      const y = dv.clone().negate(); const xr = new THREE.Vector3(1, l * 0.35, -l * 0.45); xr.addScaledVector(y, -xr.dot(y)).normalize(); const z = new THREE.Vector3().crossVectors(xr, y); mao.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(xr, y, z));
      const G = this.dedos[n++]; const cheia = !!seg || !!this.cheia[l > 0 ? 'E' : 'D']; const c0 = cheia ? 1 : lerp(0.42 + Math.sin(t * 0.9 + s + l) * 0.05, 0.22, clamp(kk)), ci = lerp(c0, 0.02, aponta), cd = lerp(c0, 1, aponta); G.prox.rotation.x = 0.12 + cd * 1.35; G.dist.rotation.x = 0.12 + cd * 1.45; G.iprox.rotation.x = 0.1 + ci * 1.35; G.idist.rotation.x = 0.08 + ci * 1.45; G.pol.rotation.set(0.25 + cd * 0.75, 0, -l * lerp(0.95, 0.25, cd));
    }
    // pernas: o pé que está no chão anda para trás na mesma velocidade em que o corpo vai para a frente (não desliza)
    for (const [m, pe, l] of [[this.pE, this.peE, 1], [this.pD, this.peD, -1]] as [Membro, THREE.Group, number][]) {
      let f = (p.passo + (l > 0 ? 0 : Math.PI)) % (Math.PI * 2); if (f < 0) f += Math.PI * 2; const ps = Math.PI / 11 / 2 / esc; const chao = f > Math.PI / 2 && f < Math.PI * 1.5; const u = chao ? (f - Math.PI / 2) / Math.PI : ((f + Math.PI / 2) % (Math.PI * 2)) / Math.PI; const pz = (chao ? ps * (1 - 2 * u) : -ps * Math.cos(u * Math.PI)) * k, py = chao ? 0 : Math.sin(u * Math.PI) ** 1.2 * 0.085 * k; const ponta = chao ? LISO((u - 0.72) / 0.28) * 0.5 - LISO((0.16 - u) / 0.16) * 0.28 : lerp(0.5, -0.28, LISO(u));
      const F = new THREE.Vector3(l * (0.105 + p.agacha * 0.05 - 0.025 * k), py + 0.03, pz); pe.position.set(F.x, py + Math.max(0, ponta) * 0.03 * k, pz); pe.rotation.set(ponta * k, l * 0.16 * (1 - k * 0.6), 0);
      const Q0 = new THREE.Vector3(l * 0.095 - Math.sin(p.passo) * 0.022 * k, QUADRIL + 0.05 - baixa, 0); const J0 = Q0.clone().lerp(F, 0.5).add(new THREE.Vector3(l * p.agacha * 0.1, 0, p.agacha * 0.13 + py * 0.9)), T0 = F.clone().add(new THREE.Vector3(0, 0.02, 0));
      // sentado: a coxa vai por cima do assento e o pé sobra para fora da borda, com a sola meio virada para a frente; o pezinho balança
      const st = clamp(p.senta ?? 0); if (st > 0) { const bal = Math.sin(t * 1.15 + s * 2 + (l > 0 ? 0 : 1.9)) * 0.1 + Math.sin(t * 2.7 + s + l) * 0.035 + (l < 0 ? p.pe ?? 0 : 0), er = l < 0 ? p.ergue ?? 0 : 0, ab = 0.128 + Math.sin(t * 0.43 + s + l) * 0.008; Q0.lerp(new THREE.Vector3(l * 0.1, 0.222, 0.06), st); J0.lerp(new THREE.Vector3(l * 0.122, 0.245 + er * 0.45, 0.2), st); T0.lerp(new THREE.Vector3(l * ab, 0.214 + er * 0.95, 0.292), st); pe.position.lerp(new THREE.Vector3(l * ab, 0.158 + er + bal * 0.03, 0.345), st); pe.rotation.x = lerp(pe.rotation.x, -1.02 + bal, st); pe.rotation.y = lerp(pe.rotation.y, l * 0.26, st); }
      m.set(Q0, J0, T0, 0.064, 0.054);
    }
    for (const f of this.vivo) f(t, p);
  }
}

const SOB: Record<string, string> = {haiku: '#8a3d0c', sonnet: '#2f1756', qwen: '#0f4a45', luna: '#8a5a12', mimo: '#7a2348', glm: '#2c5c22', deepseek: '#1f4a86', minimax: '#5e1a12', noel: '#fffaf2', felipe: '#2a1a16'};
type Cfg = {braco: string; perna: string; mao: string; pe: string; pele: THREE.Material; boch: Vec};
const feijao = (m: THREE.Material, larg = 1, prof = 0.9) => torno([[0.001, 0.13], [0.13, 0.145], [0.215, 0.23], [0.228, 0.36], [0.19, 0.5], [0.12, 0.605], [0.075, 0.655], [0.001, 0.67]], m, [0, 0, 0], [0, 0, 0], [larg, 1, prof]);
const doisOlhos = (b: Boneco, x: number, y: number, z: number, r: number, pele: THREE.Material, sob: string, giro = 0.28) => { for (const l of [1, -1]) { const o = new Olho(l, r, pele, sob, [l * x, y, z], giro); b.olhos.push(o); b.cab.add(o.g); } };

const MONTA: Record<string, (b: Boneco) => Cfg> = {
  // passarinho de origami: tudo facetado, com vinco claro nas dobras
  haiku: (b) => {
    const L = mat('#f28b3a', {rug: 0.9, chapado: true, relevo: 0.5}), E = mat('#d96f22', {rug: 0.9, chapado: true, relevo: 0.5}), C = mat('#ffb877', {rug: 0.9, chapado: true, relevo: 0.5});
    const vinco = (m: THREE.Mesh) => { const e = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 12), new THREE.LineBasicMaterial({color: '#ffe3c2', transparent: true, opacity: 0.75})); e.scale.setScalar(1.002); m.add(e); return m; };
    const cab = vinco(malha(new THREE.IcosahedronGeometry(0.3, 1), L, [0, 0.27, 0], [0.2, 0.31, 0], [1, 0.98, 0.94])); b.cab.add(cab);
    for (const [x, h, r, m] of [[0, 0.34, 0, C], [0.09, 0.24, -0.45, L], [-0.09, 0.24, 0.45, E]] as [number, number, number, THREE.Material][]) { const g = grupo(vinco(malha(new THREE.ConeGeometry(0.085, h, 4), m, [0, h * 0.42, 0], [0, Math.PI / 4, 0], [1, 1, 0.35]))); g.position.set(x * 0.8, 0.5, -0.03); g.rotation.set(-0.25, 0, r); b.cab.add(b.mole(g, 1.2, 0.6)); }
    b.tronco.add(vinco(malha(new THREE.CylinderGeometry(0.1, 0.25, 0.42, 6, 1), L, [0, 0.38, 0])), vinco(malha(new THREE.ConeGeometry(0.25, 0.13, 6), E, [0, 0.12, 0], [Math.PI, 0, 0])), vinco(malha(new THREE.ConeGeometry(0.15, 0.3, 3), C, [0, 0.4, 0.13], [0.24, Math.PI, 0], [1, 1, 0.3])));
    b.tronco.add(vinco(malha(new THREE.ConeGeometry(0.16, 0.5, 4), E, [0, 0.34, -0.3], [-1.1, Math.PI / 4, 0], [1, 1, 0.25])));
    const bico = new Bico('#ffd35e', [0, 0.2, 0.25], 0.075, 0.2, 4, true); b.boca = bico; b.cab.add(bico.g);
    const pal = mat('#ff9f52', {rug: 0.85}); doisOlhos(b, 0.118, 0.32, 0.222, 0.086, pal, '#8a3d0c');
    // asas de papel: triângulos dobrados do ombro até a mão
    for (const l of [1, -1]) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(27), 3)); const m = malha(g, mat('#f7a053', {rug: 0.9, chapado: true, dupla: true, relevo: 0})); m.frustumCulled = false; b.corpo.add(m);
      b.vivo.push((_t, p) => {
        const S = new THREE.Vector3(l * 0.12, 0.55, 0), S2 = new THREE.Vector3(l * 0.17, 0.27, -0.03), H = v3(l > 0 ? p.me : p.md); const M = S.clone().lerp(H, 0.5).add(new THREE.Vector3(l * 0.08, 0.03, -0.05)); const P = H.clone().lerp(S2, 0.45).add(new THREE.Vector3(l * 0.03, -0.09, -0.03));
        const a = g.attributes.position as THREE.BufferAttribute; [S, M, S2, M, P, S2, M, H, P].forEach((q, i) => a.setXYZ(i, q.x, q.y, q.z)); a.needsUpdate = true; g.computeVertexNormals();
      });
    }
    b.rBraco = 0.026; b.larguraOmbro = 0.13;
    return {braco: '#e07a2c', perna: '#d08a2a', mao: '#ffb877', pe: '#ffc94f', pele: pal, boch: [0.19, 0.19, 0.17]};
  },
  // poeta de boina, cabelo chanel e gola de babado
  sonnet: (b) => {
    const P = mat('#dcc9fb', {rug: 0.55}), H = mat('#4b2a7d', {rug: 0.5, pano: 0.5}), B = mat('#8d5bd0', {rug: 0.92, pano: 1}), J = mat('#6a3fb5', {rug: 0.9, pano: 0.9});
    b.cab.add(esf(0.292, P, [0, 0.28, 0.015], [1, 1, 0.96]));
    b.cab.add(malha(new THREE.SphereGeometry(0.318, 40, 28, 0, Math.PI * 2, 0, Math.PI * 0.44), H, [0, 0.285, -0.028], [-0.34, 0, 0], [1.02, 1.02, 1])); // franja/topo
    b.cab.add(malha(new THREE.SphereGeometry(0.325, 40, 28, Math.PI * 1.0, Math.PI, 0, Math.PI * 0.74), H, [0, 0.275, -0.012], [0, 0, 0], [1.03, 1.04, 0.95])); // nuca
    for (const l of [1, -1]) { const g = grupo(esf(0.12, H, [0, -0.13, 0], [0.62, 1.35, 1.05], [0, 0, 0], 24)); g.position.set(l * 0.272, 0.27, 0.02); g.rotation.z = l * 0.1; b.cab.add(b.mole(g, 0.7)); }
    const boina = grupo(esf(0.27, B, [0, 0, 0], [1.12, 0.42, 1.08]), cil(0.215, 0.225, 0.05, mat('#7a49bf', {rug: 0.9, pano: 0.9}), [0, -0.075, 0]), esf(0.022, B, [0, 0.12, 0]));
    b.cab.add(b.mole(funde(noLugar(grupo(boina), [0, 0, 0])), 0.28, 0.2)); { const g = b.moles[b.moles.length - 1]; g.o.position.set(0.045, 0.565, -0.03); g.r.set(-0.16, 0, -0.2); }
    const pena = tuboCurvo([[0, 0, 0], [0.05, 0.13, -0.01], [0.13, 0.25, -0.04], [0.25, 0.33, -0.09]], [0.012, 0.05, 0.045, 0.006], mat('#fff7ea', {rug: 0.8}), 26, 10); pena.scale.z = 0.35; b.cab.add(noLugar(pena, [0.2, 0.55, 0.05], [0, 0.2, -0.25], 1.1)); b.soltos.push(pena);
    b.vivo.push((t) => { pena.rotation.z = -0.25 + Math.sin(t * 2.1) * 0.05; });
    b.tronco.add(feijao(J)); for (let i = 0; i < 3; i++) b.tronco.add(esf(0.019, mat('#ffe08a', {rug: 0.3, metal: 0.5}), [0, 0.44 - i * 0.085, 0.2 + i * 0.006 - (i === 0 ? 0.03 : 0)], [1, 1, 0.6], [0, 0, 0], 14));
    for (let i = 0; i < 18; i++) { const a = (i / 18) * Math.PI * 2; b.tronco.add(esf(0.058, mat('#fffaf2', {rug: 0.85, pano: 0.5}), [Math.cos(a) * 0.15, 0.6 + (i % 2) * 0.018, Math.sin(a) * 0.14], [0.6, 0.62, 1.15], [0, -a + Math.PI / 2, 0], 14)); }
    doisOlhos(b, 0.112, 0.3, 0.232, 0.08, P, '#4b2a7d'); const bo = new Boca(0.292, [1, 1, 0.96], [0, 0.28, 0.015], 0.52); b.boca = bo; b.cab.add(bo.mesh);
    return {braco: '#6a3fb5', perna: '#3b2468', mao: '#dcc9fb', pe: '#2d1b4f', pele: P, boch: [0.185, 0.175, 0.175]};
  },
  // urso de moletom
  qwen: (b) => {
    const P = mat('#3fc9ba', {rug: 0.85, pano: 0.9}), M = mat('#1f8c82', {rug: 0.95, pano: 0.8}), I = mat('#ffbfa3', {rug: 0.8});
    b.cab.add(esf(0.302, P, [0, 0.275, 0], [1.06, 0.98, 0.98]));
    for (const l of [1, -1]) b.cab.add(esf(0.105, P, [l * 0.225, 0.505, -0.02], [1, 1, 0.62]), esf(0.066, I, [l * 0.23, 0.512, 0.036], [1, 1, 0.42]));
    b.cab.add(esf(0.125, mat('#eafffb', {rug: 0.8}), [0, 0.185, 0.225], [1.12, 0.82, 0.72]), esf(0.042, PRETO(), [0, 0.238, 0.312], [1.25, 0.85, 0.7], [0, 0, 0], 20));
    b.tronco.add(feijao(M, 1.06, 0.98), toro(0.125, 0.052, M, [0, 0.61, -0.015], [Math.PI / 2 - 0.16, 0, 0])); for (const l of [1, -1]) b.tronco.add(caps(0.0095, 0.14, mat('#f3fffd', {rug: 0.8}), [l * 0.055, 0.49, 0.176], [0.22, 0, l * 0.08]));
    b.tronco.add(caps(0.055, 0.12, mat('#187067', {rug: 0.95, pano: 0.7}), [0, 0.27, 0.195], [0, 0, Math.PI / 2], [1, 1, 0.4]));
    doisOlhos(b, 0.118, 0.33, 0.243, 0.076, P, '#0f4a45'); const bo = new Boca(0.125, [1.12, 0.82, 0.72], [0, 0.185, 0.225], 0.33, 1.45); b.boca = bo; b.cab.add(bo.mesh);
    return {braco: '#1f8c82', perna: '#176b63', mao: '#3fc9ba', pe: '#3fc9ba', pele: P, boch: [0.2, 0.185, 0.17]};
  },
  // lua crescente de pijama estrelado
  luna: (b) => {
    const P = mat('#ffdf6e', {rug: 0.5}), O = mat('#f3c43c', {rug: 0.55}), N = mat('#27336f', {rug: 0.95, pano: 0.9}), S = mat('#ffe48a', {rug: 0.4, brilha: '#ffcf40', brilho: 0.35});
    b.cab.add(esf(0.278, P, [0, 0.27, 0.02], [1, 1, 0.94]));
    const lua = tuboCurvo([[0.06, -0.005, -0.03], [-0.16, 0.04, -0.07], [-0.285, 0.2, -0.08], [-0.27, 0.42, -0.07], [-0.12, 0.575, -0.05], [0.09, 0.62, -0.02], [0.25, 0.56, 0.02]], [0.05, 0.1, 0.135, 0.14, 0.115, 0.066, 0.012], O, 54, 20); b.cab.add(lua);
    const pend = grupo(caps(0.004, 0.1, mat('#fff3c4'), [0, -0.05, 0]), estrela(0.055, 0.016, S, [0, -0.15, 0])); b.cab.add(noLugar(pend, [0.25, 0.55, 0.02])); b.soltos.push(pend); b.vivo.push((t, p) => { pend.rotation.z = Math.sin(t * 2.3) * 0.16 - p.cr; });
    for (const l of [1, -1]) b.cab.add(esf(0.046, mat('#ff9d5c', {rug: 0.7}), [l * 0.178, 0.185, 0.205], [1, 0.72, 0.4], [0, l * 0.6, 0], 18));
    b.tronco.add(feijao(N)); const EST: [number, number, number][] = [[0.09, 0.44, 0.02], [-0.1, 0.35, 0.03], [0.03, 0.25, 0.028], [0.15, 0.28, 0.018], [-0.05, 0.5, 0.016], [-0.15, 0.22, 0.018]];
    for (const [x, y, r] of EST) { const z = Math.sqrt(Math.max(0.002, 0.2 * 0.2 - x * x)) * 0.95; b.tronco.add(estrela(r * 1.15, 0.008, S, [x * 1.08, y, z * (y > 0.45 ? 0.72 : 1.02)], [0, Math.atan2(x, z), rnd(x) * 2])); }
    b.tronco.add(toro(0.1, 0.03, mat('#3a4aa0', {rug: 0.9, pano: 0.8}), [0, 0.61, 0], [Math.PI / 2, 0, 0]));
    doisOlhos(b, 0.104, 0.305, 0.222, 0.08, P, '#8a5a12'); const bo = new Boca(0.278, [1, 1, 0.94], [0, 0.27, 0.02], 0.5); b.boca = bo; b.cab.add(bo.mesh);
    return {braco: '#27336f', perna: '#27336f', mao: '#ffdf6e', pe: '#5866c9', pele: P, boch: [0.18, 0.17, 0.175]};
  },
  // gata de cachecol (no calor de 38 graus)
  mimo: (b) => {
    const P = mat('#fb93bb', {rug: 0.85, pano: 0.9}), I = mat('#ffd0e0', {rug: 0.8}), C = mat('#3f83e8', {rug: 0.95, pano: 1});
    b.cab.add(esf(0.296, P, [0, 0.27, 0], [1.1, 0.96, 0.97]));
    for (const l of [1, -1]) { const o = torno([[0.001, 0.26], [0.03, 0.235], [0.075, 0.13], [0.115, 0.0], [0.001, -0.02]], P, [0, 0, 0], [0, 0, 0], [1, 1, 0.5], 28), q = torno([[0.001, 0.2], [0.02, 0.18], [0.05, 0.09], [0.075, 0.0], [0.001, -0.01]], I, [0, 0.01, 0.036], [0, 0, 0], [1, 1, 0.4], 24); b.cab.add(noLugar(grupo(o, q), [l * 0.2, 0.455, -0.01], [0, l * 0.12, -l * 0.3])); b.mole(b.cab.children[b.cab.children.length - 1], 0.8, 0.5); for (let k = 0; k < 3; k++) b.cab.add(caps(0.0045, 0.2, mat('#5a2540', {relevo: 0}), [l * 0.315, 0.225 - k * 0.032, 0.16], [0, l * 0.55, Math.PI / 2 + l * (0.16 - k * 0.15)])); }
    b.cab.add(esf(0.026, mat('#c43c6e', {rug: 0.35}), [0, 0.232, 0.291], [1.3, 0.85, 0.7], [0, 0, 0], 16));
    b.tronco.add(feijao(P), esf(0.16, I, [0, 0.31, 0.118], [0.92, 1.12, 0.62])); b.tronco.add(toro(0.128, 0.055, C, [0, 0.605, 0], [Math.PI / 2, 0, 0]), caixa(0.1, 0.24, 0.04, C, [0.1, 0.47, 0.168], [-0.18, 0.12, 0.08], 0.018), caixa(0.104, 0.03, 0.042, mat('#cfe2ff', {rug: 0.95}), [0.106, 0.385, 0.187], [-0.18, 0.12, 0.08], 0.012));
    const rabo = new Membro(P); b.corpo.add(rabo.mesh); const pt = esf(0.036, I, [0, 0, 0], [1, 1, 1], [0, 0, 0], 16); b.corpo.add(pt); b.vivo.push((t) => { const w = Math.sin(t * 1.7) * 0.14; const F = new THREE.Vector3(0.26 + w * 0.6, 0.66, -0.3); rabo.set(new THREE.Vector3(0, 0.24, -0.18), new THREE.Vector3(0.34 - w, 0.16, -0.42), F, 0.042, 0.034); pt.position.copy(F); });
    doisOlhos(b, 0.12, 0.312, 0.236, 0.08, P, '#7a2348'); const bo = new Boca(0.296, [1.1, 0.96, 0.97], [0, 0.27, 0], 0.4, 0.92); b.boca = bo; b.cab.add(bo.mesh);
    return {braco: '#fb93bb', perna: '#fb93bb', mao: '#ffd0e0', pe: '#ffd0e0', pele: P, boch: [0.205, 0.175, 0.165]};
  },
  // coruja de óculos
  glm: (b) => {
    const P = mat('#62b34d', {rug: 0.9, pano: 0.8}), E = mat('#3f8232', {rug: 0.9, pano: 0.8}), C = mat('#eaf7c9', {rug: 0.85}), A = mat('#8a5a2c', {rug: 0.4, verniz: 0.5});
    b.cab.add(esf(0.3, P, [0, 0.265, 0], [1.1, 0.95, 0.94]));
    for (const l of [1, -1]) { b.cab.add(noLugar(torno([[0.001, 0.2], [0.022, 0.17], [0.065, 0.06], [0.1, -0.03], [0.001, -0.05]], E, [0, 0, 0], [0, 0, 0], [1, 1, 0.6], 24), [l * 0.215, 0.47, 0], [0, 0, -l * 0.42])); b.mole(b.cab.children[b.cab.children.length - 1], 0.8, 0.5); b.cab.add(esf(0.13, C, [l * 0.122, 0.3, 0.176], [1, 1.02, 0.4], [0, l * 0.3, 0], 28), toro(0.125, 0.0165, A, [l * 0.126, 0.302, 0.262], [0, l * 0.26, 0])); }
    b.cab.add(caps(0.011, 0.03, A, [0, 0.315, 0.292], [0, 0, Math.PI / 2]));
    b.tronco.add(feijao(P, 1.1, 1), esf(0.165, C, [0, 0.33, 0.128], [0.98, 1.12, 0.68])); for (let l = 0; l < 3; l++) for (let i = -1 - (l % 2 ? 0 : 0); i <= 1; i++) { const x = (i + (l % 2 ? 0.5 : 0)) * 0.085; if (Math.abs(x) > 0.11) continue; b.tronco.add(toro(0.034, 0.0075, mat('#a7cf7d', {rug: 0.9}), [x, 0.43 - l * 0.075, 0.226 + (l === 1 ? 0.014 : 0) - Math.abs(x) * 0.3], [0, 0, Math.PI], Math.PI)); }
    const bico = new Bico('#ffae3b', [0, 0.232, 0.26], 0.052, 0.13); b.boca = bico; b.cab.add(bico.g);
    doisOlhos(b, 0.122, 0.3, 0.248, 0.078, mat('#d9ecae', {rug: 0.8}), '#2c5c22', 0.24);
    return {braco: '#3f8232', perna: '#ffae3b', mao: '#62b34d', pe: '#ffae3b', pele: P, boch: [0.22, 0.15, 0.16]};
  },
  // mergulhador de escafandro de latão
  deepseek: (b) => {
    const L = mat('#d79a3c', {rug: 0.34, metal: 0.82, relevo: 0.5, verniz: 0.4}), L2 = mat('#a86f22', {rug: 0.42, metal: 0.8, relevo: 0.4}), P = mat('#bfe4ff', {rug: 0.5}), T = mat('#2f6fd6', {rug: 0.75, pano: 0.6});
    b.cab.add(esf(0.246, P, [0, 0.285, 0.055], [1, 1, 0.92]));
    b.cab.add(malha(new THREE.SphereGeometry(0.318, 44, 32, 0, Math.PI * 2, 0.74, Math.PI - 0.74), mat('#d79a3c', {rug: 0.34, metal: 0.82, relevo: 0.5, verniz: 0.4, dupla: true}), [0, 0.285, -0.005], [Math.PI / 2, 0, 0]));
    b.cab.add(toro(0.232, 0.034, L, [0, 0.285, 0.224])); for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2 + 0.3; b.cab.add(esf(0.0155, L2, [Math.cos(a) * 0.236, 0.285 + Math.sin(a) * 0.236, 0.256], [1, 1, 0.8], [0, 0, 0], 12)); }
    b.cab.add(cil(0.05, 0.06, 0.05, L2, [0, 0.61, -0.02]), cil(0.075, 0.075, 0.018, L, [0, 0.645, -0.02], [0, 0, 0], 8)); for (const l of [1, -1]) b.cab.add(cil(0.07, 0.07, 0.045, L, [l * 0.315, 0.285, -0.01], [0, 0, Math.PI / 2]), cil(0.045, 0.045, 0.06, L2, [l * 0.322, 0.285, -0.01], [0, 0, Math.PI / 2]));
    b.tronco.add(feijao(T, 1.06, 1), toro(0.15, 0.036, L, [0, 0.6, 0], [Math.PI / 2, 0, 0])); b.tronco.add(cil(0.066, 0.066, 0.03, L, [0, 0.36, 0.212], [Math.PI / 2, 0, 0]), cil(0.052, 0.052, 0.034, mat('#fffdf2', {rug: 0.3, relevo: 0}), [0, 0.36, 0.214], [Math.PI / 2, 0, 0]));
    const pont = grupo(caixa(0.006, 0.042, 0.004, mat('#d2322b', {relevo: 0}), [0, 0.018, 0], [0, 0, 0], 0.001)); b.tronco.add(noLugar(pont, [0, 0.36, 0.235])); b.soltos.push(pont); b.vivo.push((t, p) => { pont.rotation.z = Math.sin(t * 1.3) * 0.5 + (p.rosto.suor > 0.4 ? Math.sin(t * 31) * 0.5 - 1.2 : 0.4); });
    for (const l of [1, -1]) b.tronco.add(caps(0.06, 0.2, L2, [l * 0.075, 0.38, -0.235])); const bolhas = [0, 1, 2].map((i) => { const m = malha(new THREE.SphereGeometry(0.022 + i * 0.006, 14, 10), mat('#dff4ff', {rug: 0.03, relevo: 0, op: 0.55, verniz: 1})); m.castShadow = false; b.cab.add(m); b.soltos.push(m); return m; });
    b.vivo.push((t) => bolhas.forEach((m, i) => { const u = (t * 0.33 + i / 3) % 1; m.position.set(0.09 + Math.sin(u * 8 + i) * 0.035, 0.68 + u * 0.4, -0.02); m.scale.setScalar(Math.sin(u * Math.PI) * 1.05 + 0.001); }));
    doisOlhos(b, 0.09, 0.31, 0.243, 0.072, P, '#1f4a86', 0.2); const bo = new Boca(0.246, [1, 1, 0.92], [0, 0.285, 0.055], 0.46, 0.95); b.boca = bo; b.cab.add(bo.mesh);
    return {braco: '#2f6fd6', perna: '#2f6fd6', mao: '#e2ab52', pe: '#a86f22', pele: P, boch: [0.13, 0.2, 0.2]};
  },
  // raposa mestre de cerimônias
  minimax: (b) => {
    const P = mat('#ea5a34', {rug: 0.85, pano: 0.8}), W = mat('#fff3e6', {rug: 0.85, pano: 0.5}), J = mat('#c62f34', {rug: 0.85, pano: 0.9}), K = mat('#221a2c', {rug: 0.55, pano: 0.6});
    b.cab.add(esf(0.29, P, [0, 0.27, 0], [1.08, 0.96, 0.96])); for (const l of [1, -1]) b.cab.add(esf(0.15, W, [l * 0.145, 0.175, 0.13], [1.02, 0.86, 0.94], [0, 0, -l * 0.2], 28));
    b.cab.add(noLugar(torno([[0.001, 0.215], [0.03, 0.2], [0.075, 0.11], [0.125, 0.0], [0.001, -0.02]], W, [0, 0, 0], [0, 0, 0], [1, 1, 0.82], 32), [0, 0.198, 0.2], [Math.PI / 2 + 0.06, 0, 0]), esf(0.036, PRETO(), [0, 0.212, 0.408], [1.15, 0.9, 0.9], [0, 0, 0], 18));
    for (const l of [1, -1]) b.cab.add(noLugar(grupo(torno([[0.001, 0.25], [0.025, 0.225], [0.07, 0.12], [0.105, 0], [0.001, -0.02]], P, [0, 0, 0], [0, 0, 0], [1, 1, 0.5], 24), torno([[0.001, 0.19], [0.018, 0.17], [0.045, 0.09], [0.065, 0], [0.001, -0.01]], K, [0, 0.012, 0.034], [0, 0, 0], [1, 1, 0.4], 20)), [l * 0.225, 0.42, -0.01], [0, l * 0.15, -l * 0.42])); for (const l of [1, 2]) b.mole(b.cab.children[b.cab.children.length - l], 0.8, 0.5);
    const cart = grupo(cil(0.155, 0.145, 0.27, K, [0, 0.15, 0]), cil(0.255, 0.255, 0.022, K, [0, 0.015, 0]), cil(0.151, 0.15, 0.062, mat('#f3b92f', {rug: 0.6, pano: 0.6}), [0, 0.062, 0])); b.cab.add(noLugar(cart, [0.02, 0.51, -0.015], [-0.1, 0, -0.1]));
    b.tronco.add(feijao(J, 1.02, 0.95), esf(0.13, W, [0, 0.4, 0.105], [0.72, 1.35, 0.55]), esf(0.026, K, [0, 0.555, 0.17], [1, 1, 0.8], [0, 0, 0], 14)); for (const l of [1, -1]) b.tronco.add(noLugar(malha(new THREE.ConeGeometry(0.046, 0.085, 20), K), [l * 0.052, 0.555, 0.165], [0, 0, l * Math.PI / 2], [1, 1, 0.6]), esf(0.017, mat('#f3b92f', {rug: 0.3, metal: 0.6}), [l * 0.115, 0.34, 0.182], [1, 1, 0.6], [0, 0, 0], 12));
    const rabo = grupo(tuboCurvo([[0, 0, 0], [0.12, 0.02, -0.16], [0.27, 0.16, -0.24], [0.32, 0.34, -0.22]], [0.04, 0.09, 0.125, 0.09], P, 30, 18), tuboCurvo([[0.318, 0.32, -0.222], [0.325, 0.42, -0.21], [0.31, 0.52, -0.18]], [0.094, 0.066, 0.012], W, 16, 18)); b.corpo.add(noLugar(rabo, [0, 0.2, -0.16])); b.vivo.push((t) => { rabo.rotation.y = Math.sin(t * 1.5) * 0.2; rabo.rotation.z = Math.sin(t * 1.1) * 0.06; });
    doisOlhos(b, 0.114, 0.325, 0.232, 0.076, P, '#5e1a12'); const bo = new Boca(0.16, [1.25, 0.8, 1.25], [0, 0.165, 0.125], 0.42, 1.15); b.boca = bo; b.cab.add(bo.mesh);
    return {braco: '#c62f34', perna: '#221a2c', mao: '#fff3e6', pe: '#221a2c', pele: P, boch: [0.2, 0.17, 0.16]};
  },
};
MONTA.noel = (b) => {
  const P = mat('#f2b28e', {rug: 0.55}), R = mat('#cf2430', {rug: 0.85, pano: 0.9}), W = mat('#fffaf2', {rug: 0.95, pano: 0.8, relevo: 2.6}), K = mat('#26202b', {rug: 0.35, verniz: 0.6});
  b.cab.add(esf(0.285, P, [0, 0.28, 0], [1.02, 0.98, 0.95]), esf(0.056, mat('#e88a72', {rug: 0.45, verniz: 0.3}), [0, 0.235, 0.29], [1.15, 0.95, 0.95])); for (const l of [1, -1]) b.cab.add(esf(0.06, mat('#ee9079', {rug: 0.6}), [l * 0.172, 0.19, 0.2], [1, 0.75, 0.42], [0, l * 0.65, 0], 18));
  const barba = grupo(); for (let i = 0; i < 44; i++) { const a = (i / 44 - 0.5) * 3.7 + (rnd(i) - 0.5) * 0.12, k = (i % 4) / 3; const r = 0.262 - k * 0.055; barba.add(esf(0.066 - k * 0.006, W, [Math.sin(a) * r, 0.155 - k * 0.135 - Math.cos(a) * 0.035, Math.cos(a) * r * 0.95 + 0.028], [1, 1.12, 0.95], [0, 0, 0], 16)); } const bf = funde(barba); b.cab.add(bf); b.soltos.push(bf); for (const l of [1, -1]) b.cab.add(tuboCurvo([[0, 0.188, 0.306], [l * 0.07, 0.172, 0.312], [l * 0.15, 0.13, 0.272]], [0.034, 0.045, 0.012], W, 18, 12));
  b.cab.add(toro(0.242, 0.055, W, [0, 0.44, -0.012], [Math.PI / 2 - 0.12, 0, 0])); const go = grupo(tuboCurvo([[0, 0, 0], [0.01, 0.16, -0.03], [0.09, 0.29, -0.06], [0.23, 0.32, -0.05], [0.31, 0.24, -0.02]], [0.235, 0.17, 0.095, 0.05, 0.03], R, 36, 24), esf(0.06, W, [0.32, 0.215, -0.02], [1, 1, 1], [0, 0, 0], 20)); b.cab.add(noLugar(go, [0, 0.46, -0.02], [-0.1, 0, 0])); b.soltos.push(go); b.vivo.push((t, p) => { go.rotation.z = Math.sin(t * 1.7) * 0.03 - p.cr * 0.6; });
  b.tronco.add(torno([[0.001, 0.12], [0.17, 0.125], [0.275, 0.2], [0.3, 0.33], [0.262, 0.48], [0.17, 0.6], [0.08, 0.66], [0.001, 0.67]], R, [0, 0, 0], [0, 0, 0], [1, 1, 0.95]), toro(0.298, 0.034, K, [0, 0.3, 0], [Math.PI / 2, 0, 0]), caixa(0.12, 0.1, 0.03, mat('#e8b23c', {rug: 0.25, metal: 0.8}), [0, 0.3, 0.312], [0, 0, 0], 0.014), caixa(0.066, 0.05, 0.034, K, [0, 0.3, 0.314], [0, 0, 0], 0.008), caps(0.034, 0.17, W, [0, 0.47, 0.258], [-0.42, 0, 0], [1, 1, 0.7])); b.tronco.children[1].scale.set(1, 0.95, 1.25);
  for (const l of [1, -1]) b.tronco.add(cil(0.108, 0.118, 0.15, R, [l * 0.115, 0.135, 0]), toro(0.114, 0.024, W, [l * 0.115, 0.068, 0], [Math.PI / 2, 0, 0]));
  doisOlhos(b, 0.1, 0.32, 0.222, 0.07, P, '#fffaf2', 0.26); const bo = new Boca(0.29, [1, 1, 1], [0, 0.275, 0.026], 0.62, 0.72); b.boca = bo; b.cab.add(bo.mesh); bo.mesh.visible = false; b.vivo.push((t, p) => { bf.position.y = -clamp(p.fala) * 0.035; bf.position.z = clamp(p.fala) * 0.012; void t; });
  b.rBraco = 0.064; b.larguraOmbro = 0.225; b.escala = 1.34; return {braco: '#cf2430', perna: '#f2b28e', mao: '#fffaf2', pe: '#f2b28e', pele: P, boch: [0.18, 0.18, 0.18]};
};
// o Felipe (Cleiton): o único humano da laje. Regata, corrente, cabelo descolorido na ponta e óculos na testa
MONTA.felipe = (b) => {
  const P = mat('#d99b6c', {rug: 0.55}), H = mat('#2a1a16', {rug: 0.7, relevo: 2.2}), D = mat('#e9c25a', {rug: 0.7, relevo: 2}), R = mat('#ffd23c', {rug: 0.85, pano: 0.8}), V = mat('#2f9a45', {rug: 0.85, pano: 0.8}), O = mat('#e8b23c', {rug: 0.22, metal: 0.85, relevo: 0}), S = mat('#2f6fd0', {rug: 0.85, pano: 0.7});
  b.cab.add(esf(0.288, P, [0, 0.275, 0], [1, 1, 0.96]), esf(0.042, mat('#c98458', {rug: 0.5}), [0, 0.236, 0.283], [1.1, 0.9, 0.9])); for (const l of [1, -1]) b.cab.add(esf(0.062, P, [l * 0.285, 0.25, 0], [0.5, 1, 0.8]), esf(0.032, mat('#c98458', {rug: 0.6}), [l * 0.3, 0.25, 0.012], [0.4, 1, 0.8]), esf(0.046, mat('#e08a70', {rug: 0.7}), [l * 0.178, 0.185, 0.212], [1, 0.7, 0.4], [0, l * 0.6, 0], 18));
  b.cab.add(malha(new THREE.SphereGeometry(0.306, 36, 22, 0, Math.PI * 2, 0, Math.PI * 0.42), H, [0, 0.285, -0.03], [-0.3, 0, 0], [1.01, 1, 1])); const top = grupo(); for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 0.2 * Math.sqrt((i + 0.5) / 26); top.add(caps(0.034, 0.07, i % 3 ? D : H, [Math.cos(a) * r, 0.055 - r * 0.32, Math.sin(a) * r * 0.9 - 0.02], [Math.sin(a) * 0.7 + 0.25, 0, -Math.cos(a) * 0.7])); } b.cab.add(b.mole(noLugar(funde(top), [0, 0.545, 0.0]), 0.35, 0.3));
  for (const l of [1, -1]) b.cab.add(noLugar(esf(0.07, mat('#1b1826', {rug: 0.12, verniz: 1, relevo: 0}), [0, 0, 0], [1.15, 0.72, 0.34]), [l * 0.092, 0.475, 0.225], [-0.6, l * 0.3, 0])); b.cab.add(caps(0.009, 0.05, mat('#1b1826', {rug: 0.3}), [0, 0.482, 0.246], [0, 0, Math.PI / 2])); b.cab.add(esf(0.017, O, [0.31, 0.195, 0.02]));
  b.tronco.add(feijao(P), malha(new THREE.CylinderGeometry(0.205, 0.236, 0.26, 40, 1, true), mat('#ffd23c', {rug: 0.85, pano: 0.8, dupla: true}), [0, 0.365, 0], [0, 0, 0], [1.02, 1, 0.98]), torno([[0.001, 0.12], [0.13, 0.13], [0.222, 0.2], [0.238, 0.26], [0.001, 0.26]], S)); for (const l of [1, -1]) b.tronco.add(tuboCurvo([[l * 0.12, 0.48, 0.165], [l * 0.115, 0.6, 0.075], [l * 0.12, 0.5, -0.17]], [0.028, 0.03, 0.028], V, 20, 10)); b.tronco.add(toro(0.212, 0.013, V, [0, 0.492, 0], [Math.PI / 2, 0, 0])); b.tronco.children[b.tronco.children.length - 1].scale.set(0.98, 0.93, 1); b.tronco.add(tuboCurvo([[-0.1, 0.6, 0.08], [-0.05, 0.52, 0.185], [0, 0.49, 0.212], [0.05, 0.52, 0.185], [0.1, 0.6, 0.08]], [0.011, 0.011], O, 26, 8), esf(0.024, O, [0, 0.468, 0.222], [1, 1.2, 0.5]));
  for (const l of [1, -1]) b.tronco.add(cil(0.1, 0.112, 0.13, S, [l * 0.105, 0.135, 0]));
  doisOlhos(b, 0.104, 0.3, 0.226, 0.076, P, '#2a1a16'); const bo = new Boca(0.288, [1, 1, 0.96], [0, 0.275, 0], 0.5); b.boca = bo; b.cab.add(bo.mesh);
  return {braco: '#d99b6c', perna: '#d99b6c', mao: '#d99b6c', pe: '#2f7fe0', pele: P, boch: [0.185, 0.175, 0.17]};
};
export const FACES = Object.keys(CARAS);
