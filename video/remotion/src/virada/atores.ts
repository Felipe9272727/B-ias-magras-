// Os 8 atores de A CEIA em massinha 3D (os mesmos personagens do teatro de papel). Frente do boneco = +Z. Altura ~1,3.
import * as THREE from 'three';
import {caixa, caps, cil, clamp, esf, estrela, funde, grupo, lerp, malha, mat, Membro, noLugar, recorte, rnd, torno, toro, tuboCurvo, Vec, v3} from './massa';

export const IDS = ['gpt', 'cla', 'gem', 'dee', 'qwe', 'mim'] as const;
export type Id = (typeof IDS)[number];
export const CORES: Record<string, string> = {gpt: '#2fae7a', cla: '#f0803c', gem: '#9a63e0', dee: '#3f86ea', qwe: '#f2c230', mim: '#f06fa6'};
export const NOMES: Record<string, string> = {gpt: 'ChatGPT', cla: 'Claude', gem: 'Gemini', dee: 'DeepSeek', qwe: 'Qwen', mim: 'MiMo'};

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
export const BRANCO = () => mat('#fffdf8', {rug: 0.22, relevo: 0, verniz: 0.8});
export const PRETO = () => mat('#17111f', {rug: 0.18, relevo: 0, verniz: 0.9});
/** crânio de cada um (centro e raios) para a sobrancelha assentar na pele, no boné ou na franja */
export const CRANIO: Record<string, number[]> = {};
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
    this.pup.rotation.set(-olhar[1] * 0.5, clamp(olhar[0], -0.8, 0.8) * 0.62, 0); this.pup.scale.set(f.pup, f.pup, 1 + Math.max(0, 1 - f.pup) * 0.21);
    /* o brilho do olho some quando a palpebra passa por cima dele */
    { const cima = -this.ps.rotation.x, baixo = -this.pi.rotation.x, vis = (e: number, m: number) => clamp(Math.min(cima - e, e - baixo) / m); const g1 = vis(0.22 + olhar[1] * 0.5, 0.16), g2 = vis(-0.19 + olhar[1] * 0.5, 0.1); this.reflexo.visible = g1 > 0.02; this.r2.visible = g2 > 0.02; this.reflexo.scale.setScalar(Math.max(0.02, g1)); this.r2.scale.setScalar(Math.max(0.02, g2)); }
    const r = this.r; const alt = f.sh + (this.lado > 0 ? f.sd : -f.sd * 0.55);
    this.sob.position.y = r * (1.62 + alt * 0.42 - Math.max(0, ps - 0.2) * 0.35);
    this.sob.rotation.z = Math.PI / 2 - this.lado * f.sa * 0.55 + (this.lado > 0 ? f.sd * 0.18 : 0);
    if (this.sobM && this.cr) { const [cx, cy, cz, rx, ry, rz] = this.cr; const inc = -this.lado * f.sa * 0.55 + (this.lado > 0 ? f.sd * 0.18 : 0), y0 = this.px[1] + this.sob.position.y, x0 = this.px[0] + this.lado * r * 0.06; const V = (k: number, arco: number) => { const x = x0 + Math.cos(inc) * k * r * 0.78, y = Math.min(cy + ry * 0.86, y0 + Math.sin(inc) * k * r * 0.78 + arco * r); const q = 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2; return new THREE.Vector3(x, y, cz + rz * Math.sqrt(Math.max(0.06, q)) + r * 0.1); }; const a = V(-1, 0), c = V(1, 0), m = V(0, 0.16); this.sobM.set(a, m.multiplyScalar(2).addScaledVector(a, -0.5).addScaledVector(c, -0.5), c, r * 0.15, r * 0.15); }
  }
}

// ---------------------------------------------------------------- boca desenhada (decalque que acompanha a curva do rosto)
export class Boca {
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
  dedoE?: number; dedoD?: number; palma?: number; pe?: number; ergue?: number; piscaX?: number; arrX?: number; arrZ?: number; arrY?: number; vE?: Vec; vD?: Vec; obst?: [number, number, number, number][]; segE?: string | null; segD?: string | null;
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
    const cfg = MONTA[id]; const c = cfg(this);
    const mb = mat(c.braco, {pano: 0.5, rug: 0.8}), mp = mat(c.perna, {pano: 0.4, rug: 0.8});
    this.bE = new Membro(mb); this.bD = new Membro(mb); this.pE = new Membro(mp); this.pD = new Membro(mp);
    const mm = mat(c.mao, {rug: 0.6, pano: 0.25}), pata = id === 'qwen' || id === 'mimo' || id === 'minimax' ? mat(id === 'minimax' ? '#3a2a34' : '#ff9fb8', {rug: 0.6}) : null, papel = id === 'haiku' ? mat(c.mao, {rug: 0.9, chapado: true, relevo: 0.4}) : null;
    const pn = PUNHO[id] === undefined ? new THREE.Color(c.braco).offsetHSL(0, 0.02, 0.09).getStyle() : PUNHO[id], punho = pn ? mat(pn, {rug: 0.9, pano: 0.8}) : null;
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
    this.raioCab = RAIO[id] ?? 0.3;  for (const o of this.olhos) o.assenta(id, SOB[id] ?? '#2a1a16', IRIS[id] ?? '#6b3f1f', this.cab, [o.g.position.x, o.g.position.y, o.g.position.z], o.g.rotation.y);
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
    this.boca.desenha(this.id === 'cla' && p.fala < 0.06 && p.rosto.abre < 0.07 ? {...p.rosto, larg: p.rosto.larg * 0.55, curva: p.rosto.curva * 0.75} : p.rosto, p.fala);
    for (const b of this.boch) b.scale.setScalar(Math.max(0.001, p.rosto.boch * (1 + Math.sin(t * 9 + s) * 0.05 * p.rosto.boch)));
    for (const m of this.moles) m.o.rotation.set(m.r.x - (p.arrX ?? 0) * m.f * 1.1 - (p.arrY ?? 0) * m.y, m.r.y, m.r.z + (p.arrZ ?? 0) * m.f * 1.1 + Math.sin(t * 1.3 + s + m.f) * 0.012 * m.f);
    this.gotas.forEach((g, i) => { const ch = p.rosto.choro > 0.4 && this.olhos.length > 0, u = (t * (ch ? 0.85 : 0.55) + i * 0.37 + s) % 1, q = Math.sin(u * Math.PI); g.visible = p.rosto.suor > 0.4 || ch; if (ch) { const o = this.olhos[i % this.olhos.length], e = o.g.position, [cx, cy, cz, rx, ry, rz] = CRANIO[this.id], x = e.x + Math.sign(e.x) * (i > 1 ? 0.035 : -0.005), y = e.y - o.r * 1.0 - u * 0.17; g.position.set(x, y, cz + rz * Math.sqrt(Math.max(0.05, 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)) + 0.014); g.scale.set(1.05 * q, 1.8 * q, 0.8 * q); } else { const [cx, cy, cz, rx, ry, rz] = CRANIO[this.id] ?? [0, 0.27, 0, 0.3, 0.3, 0.27], sg = i === 1 ? -1 : 1, x = cx + sg * rx * (0.76 + i * 0.05 + u * 0.05), y = cy + ry * (0.42 - u * 0.85); g.position.set(x, y, cz + rz * Math.sqrt(Math.max(0.05, 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2)) + 0.016); g.scale.set(0.8 * q, 1.4 * q, 0.7 * q); } });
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
      const G = this.dedos[n++]; const cheia = !!seg || !!this.cheia[l > 0 ? 'E' : 'D']; const c0 = cheia ? 1 : lerp(lerp(0.42 + Math.sin(t * 0.9 + s + l) * 0.05, 0.22, clamp(kk)), 0.03, clamp((p.palma ?? 0) * l)), ci = lerp(c0, 0.02, aponta), cd = lerp(c0, 1, aponta); G.prox.rotation.x = 0.12 + cd * 1.35; G.dist.rotation.x = 0.12 + cd * 1.45; G.iprox.rotation.x = 0.1 + ci * 1.35; G.idist.rotation.x = 0.08 + ci * 1.45; G.pol.rotation.set(0.25 + cd * 0.75, 0, -l * lerp(0.95, 0.25, cd));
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

export const IRIS: Record<string, string> = {};
export const PUNHO: Record<string, string | null> = {};
export const RAIO: Record<string, number> = {};
export const SOB: Record<string, string> = {};
export type Cfg = {braco: string; perna: string; mao: string; pe: string; pele: THREE.Material; boch: Vec};
export const feijao = (m: THREE.Material, larg = 1, prof = 0.9) => torno([[0.001, 0.13], [0.13, 0.145], [0.215, 0.23], [0.228, 0.36], [0.19, 0.5], [0.12, 0.605], [0.075, 0.655], [0.001, 0.67]], m, [0, 0, 0], [0, 0, 0], [larg, 1, prof]);
export const doisOlhos = (b: Boneco, x: number, y: number, z: number, r: number, pele: THREE.Material, sob: string, giro = 0.28) => { for (const l of [1, -1]) { const o = new Olho(l, r, pele, sob, [l * x, y, z], giro); b.olhos.push(o); b.cab.add(o.g); } };

/** a receita de cada personagem mora em elenco.ts */
export const MONTA: Record<string, (b: Boneco) => Cfg> = {};
export const FACES = Object.keys(CARAS);
