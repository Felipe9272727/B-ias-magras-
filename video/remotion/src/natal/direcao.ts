// A direção do filme: quem está onde, para onde olha, que cara faz, onde fica a câmera. Tudo puro (sem WebGL), para o 3D e a legenda usarem a mesma conta.
import * as THREE from 'three';
import {CARAS, IDS, Pose, POSE0, Rosto} from './atores';
import {CAO0, PoseCao} from './caramelo';
import {BANQUINHOS, LUGARES, POS_PRATO} from './cenario';
import {clamp, lerp, rnd, suave, Vec} from './massa';
import {Camera, Luz, LUZ_CASA, LUZ_INTERROGA, LUZ_NOITE, LUZ_VELA, misturaLuz} from './palco';
import {boca, cenaEm, DUR, estadoEm, Fala, falando, TL} from './tempo';
import {Curva, Trilha, Trocas, Valor} from './trilha';

const CH = Object.keys(CARAS.normal) as (keyof Rosto)[]; const paraV = (r: Rosto) => CH.map((k) => r[k]); const deV = (v: number[]) => { const r = {} as Rosto; CH.forEach((k, i) => (r[k] = v[i])); return r; };
const N = NaN; export const PI = Math.PI;
const angulo = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
/** quanto a cabeça vira para um alvo a este ângulo do corpo */
export const giroCab = (yaw: number) => clamp(yaw * 0.62, -0.82, 0.82);
export {angulo};
export const onda = (t: number, f: number, s = 0) => Math.sin(t * f + s);
export type PoseX = Pose & {mundoE: Vec; mundoD: Vec; kE: number; kD: number; segE: string | null; segD: string | null};
export type Olhavel = string | Vec | ((t: number) => Vec);
const TETO: Record<string, number> = {luna: 0.96, noel: 1.02};
/** cara de descanso de cada um */
export const SOSSEGO: Record<string, string> = {haiku: 'feliz', sonnet: 'safado', qwen: 'normal', luna: 'normal', mimo: 'feliz', glm: 'tedio', deepseek: 'normal', minimax: 'desconfiado', noel: 'normal'};

export class AtorD {
  lugar = new Trilha([0, -9, 0, 0]); olhar = new Trilha([0, 1, 3]); peso = new Trilha([1]); cab = new Trilha([0, 0, 0]); rosto = new Trilha(paraV(CARAS.normal));
  agacha = new Trilha([0]); frente = new Trilha([0]); lado = new Trilha([0]); vira = new Trilha([0]); pula = new Trilha([0]);
  mE = new Trilha([0.34, 0.27, 0.1, 0, 0, 0, 0]); mD = new Trilha([-0.34, 0.27, 0.1, 0, 0, 0, 0]);
  segE = new Trocas<string | null>(null); segD = new Trocas<string | null>(null); enfeites = new Trocas<string[]>([]);
  andadas: {t0: number; t1: number; s: (t: number) => number}[] = []; extras: {t0: number; t1: number; f: (s: number, p: PoseX, t: number) => void}[] = [];
  private mb: {t: number; p: PoseX}[] = []; escala: number; tam = new Trilha([1]);
  constructor(public id: string, private D: Direcao) { this.escala = id === 'noel' ? 1.34 : 1; }
  // ---------------------------------------------------------------- comandos (t em segundos do filme)
  em(t: number, p: Vec, giro = 0) { this.lugar.poe(t, [...p, giro], 0); return this; }
  vai(t: number, p: (number | null)[], giro: number | null = null, d = 0.6, e: Curva = 'suave') { this.lugar.poe(t, [...p.map((x) => x ?? N), giro ?? N], d, e); return this; }
  anda(t: number, pts: Vec[], o: {d?: number; vel?: number; giro?: number; e?: Curva} = {}) {
    const [x0, y0, z0, g0] = this.lugar.em(t); const P = [new THREE.Vector3(x0, y0, z0), ...pts.map((p) => new THREE.Vector3(...p))]; const c = new THREE.CatmullRomCurve3(P, false, 'centripetal'); const L = c.getLength(); const d = o.d ?? L / (o.vel ?? 1.5); const e = o.e ?? 'suave';
    const u = (tt: number) => { const x = clamp((tt - t) / d); return e === 'linear' ? x : lerp(x, suave(x), 0.75); };
    this.lugar.poe(t, (tt) => { const k = u(tt); const p = c.getPointAt(k); const a = c.getPointAt(clamp(k - 0.02)), b = c.getPointAt(clamp(k + 0.03)); let g = Math.atan2(b.x - a.x, b.z - a.z); g = g0 + angulo(g - g0) * suave((tt - t) / 0.28); if (o.giro !== undefined) g = g + angulo(o.giro - g) * suave((tt - t - d + 0.3) / 0.4); return [p.x, p.y, p.z, g]; }, 0);
    this.andadas.push({t0: t, t1: t + d, s: (tt) => u(tt) * L}); return t + d;
  }
  olha(t: number, alvo: Olhavel, d = 0.42) { const D = this.D; this.olhar.poe(t, typeof alvo === 'string' ? (tt) => D.ponto(alvo, tt, this) : alvo, d); return this; }
  cara(t: number, c: string | Partial<Rosto>, d = 0.24) { this.rosto.poe(t, paraV(typeof c === 'string' ? CARAS[c] ?? CARAS.normal : {...CARAS.normal, ...c}), d); return this; }
  mao(t: number, l: 'E' | 'D' | 'ED', p: Vec, d = 0.4, e: Curva = 'suave') { if (l.includes('E')) this.mE.poe(t, [p[0], p[1], p[2], N, N, N, 0], d, e); if (l.includes('D')) this.mD.poe(t, [l === 'ED' ? -p[0] : p[0], p[1], p[2], N, N, N, 0], d, e); return this; }
  /** mão num ponto do mundo (o braço estica o quanto precisar) */
  pega(t: number, l: 'E' | 'D', p: Valor, d = 0.5, e: Curva = 'suave') { const v: Valor = typeof p === 'function' ? (tt) => [N, N, N, ...p(tt), 1] : [N, N, N, ...p, 1]; (l === 'E' ? this.mE : this.mD).poe(t, v, d, e); return this; }
  segura(t: number, l: 'E' | 'D', o: string | null) { (l === 'E' ? this.segE : this.segD).poe(t, o); return this; }
  enfeita(t: number, ...o: string[]) { this.enfeites.poe(t, o); return this; }
  corpo(t: number, c: {agacha?: number; frente?: number; lado?: number; vira?: number; pula?: number}, d = 0.4, e: Curva = 'suave') { for (const k of Object.keys(c) as ('agacha' | 'frente' | 'lado' | 'vira' | 'pula')[]) this[k].poe(t, c[k]!, d, e); return this; }
  extra(t0: number, t1: number, f: (s: number, p: PoseX, t: number) => void) { this.extras.push({t0, t1, f}); return this; }
  /** zera o corpo no começo de uma cena ou plano */
  zera(t: number) { this.corpo(t, {agacha: 0, frente: 0, lado: 0, vira: 0, pula: 0}, 0); this.peso.poe(t, 1, 0); this.cab.poe(t, [0, 0, 0], 0); this.mE.poe(t, [0.34, 0.27, 0.1, 0, 0, 0, 0], 0); this.mD.poe(t, [-0.34, 0.27, 0.1, 0, 0, 0, 0], 0); this.segura(t, 'E', null); this.segura(t, 'D', null); this.enfeita(t); this.cara(t, SOSSEGO[this.id] ?? 'normal', 0); return this; }
  // ---------------------------------------------------------------- avaliação
  base(t: number): PoseX {
    for (const m of this.mb) if (m.t === t) return m.p;
    const [x, y, z, giro] = this.lugar.em(t); const p: PoseX = {...POSE0, x, y, z, giro, agacha: this.agacha.em(t)[0], frente: this.frente.em(t)[0], lado: this.lado.em(t)[0], vira: this.vira.em(t)[0], pula: this.pula.em(t)[0], mundoE: [0, 0, 0], mundoD: [0, 0, 0], kE: 0, kD: 0, segE: this.segE.em(t), segD: this.segD.em(t)};
    // o corpo entra na memória antes das mãos: uma mão pode perguntar onde está o próprio corpo (ou o de quem aponta de volta)
    this.mb.push({t, p}); if (this.mb.length > 24) this.mb.shift(); const E = this.mE.em(t), Q = this.mD.em(t); p.me = [E[0], E[1], E[2]]; p.md = [Q[0], Q[1], Q[2]]; p.mundoE = [E[3], E[4], E[5]]; p.mundoD = [Q[3], Q[4], Q[5]]; p.kE = E[6]; p.kD = Q[6];
    for (const a of this.andadas) if (t >= a.t0 && t < a.t1) { p.passo = a.s(t) * 11; p.anda = clamp(Math.min((t - a.t0) / 0.16, (a.t1 - t) / 0.16)); }
    p.rosto = deV(this.rosto.em(t)); p.fala = boca(this.id, t); const k = falando(this.id, t); if (k > 0) { const s = this.id.length; p.frente += 0.05 * k; p.lado += Math.sin(t * 2.1 + s) * 0.035 * k; p.pula += p.fala * 0.012; p.cr += Math.sin(t * 1.7 + s) * 0.06 * k; p.cp += (Math.sin(t * 2.9) * 0.035 - p.fala * 0.05) * k; }
    for (const e of this.extras) if (t >= e.t0 && t < e.t1) e.f(t - e.t0, p, t);
    return p;
  }
  /** ponto do corpo em coordenadas do mundo (0,0.9,0 é o meio da cabeça) */
  no(t: number, l: Vec): Vec {
    const p = this.base(t); const e = 1 - p.agacha * 0.16 + clamp(p.pula, 0, 0.4) * 0.35, k = 1 / Math.sqrt(e); const v = new THREE.Vector3(l[0] * k, l[1] * e, l[2] * k).applyEuler(new THREE.Euler(p.frente, 0, p.lado)); v.y -= p.agacha * 0.24 * 0.55; v.applyAxisAngle(new THREE.Vector3(1, 0, 0), p.vira).multiplyScalar(this.escala * this.tam.em(t)[0]).applyAxisAngle(new THREE.Vector3(0, 1, 0), p.giro); return [v.x + p.x, v.y + p.y + p.pula, v.z + p.z];
  }
  cabeca(t: number): Vec { return this.no(t, [0, TETO[this.id] ?? 0.92, 0.04]); }
  pose(t: number): PoseX {
    const b = this.base(t); const p = {...b}; const c = this.cabeca(t); const w = this.peso.em(t)[0]; const [ey, ep, er] = this.cab.em(t); const a = this.olhar.em(t); const dx = a[0] - c[0], dy = a[1] - c[1], dz = a[2] - c[2]; const H = Math.hypot(dx, dz);
    let yaw = H < 0.05 ? 0 : angulo(Math.atan2(dx, dz) - b.giro); if (Math.abs(yaw) > 2.5) yaw = Math.sign(yaw) * (PI - Math.abs(yaw)) * 2.4; yaw = clamp(yaw, -1.7, 1.7); const pit = clamp(Math.atan2(dy, Math.max(H, 0.12)), -0.95, 0.95);
    const vira = giroCab(yaw); p.cy = b.cy + vira * w + ey; p.cp = b.cp - pit * 0.55 * w + ep; p.cr = b.cr + er; p.ox = b.ox + clamp((yaw - vira) / 0.55, -1, 1) * w; p.oy = b.oy + clamp((pit * 0.45) / 0.45, -1, 1) * w; return p;
  }
}

export class CaoD {
  lugar = new Trilha([0, 0, 0]); est = new Trilha([0, 1, 0, 0, 0, 1, 0, 0, 0, 0]); olhar = new Trilha([0, 1, 3]); peso = new Trilha([1]); andadas: {t0: number; t1: number; s: (t: number) => number}[] = []; enfeites = new Trocas<string[]>([]); vis = new Trocas<boolean>(true);
  constructor(private D: Direcao) {}
  em(t: number, x: number, z: number, giro = 0) { this.lugar.poe(t, [x, z, giro], 0); return this; }
  /** [deita, senta, cy, cp, cr, rabo, lingua, olho, farejo, late] */
  faz(t: number, o: {deita?: number; senta?: number; cy?: number; cp?: number; cr?: number; rabo?: number; lingua?: number; olho?: number; farejo?: number; late?: number}, d = 0.35, e: Curva = 'suave') { this.est.poe(t, ['deita', 'senta', 'cy', 'cp', 'cr', 'rabo', 'lingua', 'olho', 'farejo', 'late'].map((k) => (o as Record<string, number>)[k] ?? N), d, e); return this; }
  olha(t: number, alvo: Olhavel, d = 0.4) { const D = this.D; this.olhar.poe(t, typeof alvo === 'string' ? (tt) => D.ponto(alvo, tt) : alvo, d); return this; }
  anda(t: number, pts: [number, number][], o: {d?: number; vel?: number; giro?: number} = {}) {
    const [x0, z0, g0] = this.lugar.em(t); const c = new THREE.CatmullRomCurve3([new THREE.Vector3(x0, 0, z0), ...pts.map((p) => new THREE.Vector3(p[0], 0, p[1]))], false, 'centripetal'); const L = c.getLength(); const d = o.d ?? L / (o.vel ?? 1.3); const u = (tt: number) => { const x = clamp((tt - t) / d); return lerp(x, suave(x), 0.6); };
    this.lugar.poe(t, (tt) => { const k = u(tt); const p = c.getPointAt(k), a = c.getPointAt(clamp(k - 0.02)), b = c.getPointAt(clamp(k + 0.03)); let g = Math.atan2(b.x - a.x, b.z - a.z); g = g0 + angulo(g - g0) * suave((tt - t) / 0.3); if (o.giro !== undefined) g = g + angulo(o.giro - g) * suave((tt - t - d + 0.35) / 0.5); return [p.x, p.z, g]; }, 0);
    this.andadas.push({t0: t, t1: t + d, s: (tt) => u(tt) * L}); this.faz(t, {senta: 0, deita: 0}, 0.25); return t + d;
  }
  cabeca(t: number): Vec { const [x, z, g] = this.lugar.em(t); const e = this.est.em(t); const y = lerp(lerp(0.55, 0.62, e[1]), 0.15, e[0]), r = lerp(lerp(0.3, 0.17, e[1]), 0.36, e[0]); return [x + Math.sin(g) * r, y, z + Math.cos(g) * r]; }
  pose(t: number): PoseCao {
    const [x, z, giro] = this.lugar.em(t); const [deita, senta, cy, cp, cr, rabo, lingua, olho, farejo, late] = this.est.em(t); const p: PoseCao = {...CAO0, x, z, giro, deita, senta, cy, cp, cr, rabo, lingua, olho, farejo, late};
    for (const a of this.andadas) if (t >= a.t0 && t < a.t1) { p.passo = a.s(t) * 17; p.anda = clamp(Math.min((t - a.t0) / 0.15, (a.t1 - t) / 0.15)); }
    const w = this.peso.em(t)[0] * (1 - deita); if (w > 0.01) { const c = this.cabeca(t), a = this.olhar.em(t); const dx = a[0] - c[0], dy = a[1] - c[1], dz = a[2] - c[2], H = Math.hypot(dx, dz); p.cy += clamp(angulo(Math.atan2(dx, dz) - giro), -1.1, 1.1) * w; p.cp += clamp(-Math.atan2(dy, Math.max(0.2, H)), -0.7, 0.5) * w * (1 - farejo); } return p;
  }
}

export type Est = {p: Vec; r?: Vec; s?: number | Vec};
export type Coisa = {nome: string; id: string; t0: number; t1: number; f: (s: number, t: number) => Est | null};
export type Jorro = {t: number; p: Vec; cor: string[]; n: number; vel: number; sobe: number; g: number; dur: number; tam: number; abre: number; s: number; paira?: number; luz?: number};
export type PlanoF = (s: number, t: number) => Camera; type Plano = {t: number; f: PlanoF; liga: number};
const misturaCam = (a: Camera, b: Camera, k: number): Camera => { const v = (x: Vec, y: Vec) => [0, 1, 2].map((i) => lerp(x[i], y[i], k)) as Vec; const dist = (c: Camera) => c.foco ?? Math.hypot(...([0, 1, 2].map((i) => c.pos[i] - c.alvo[i]) as Vec)); return {pos: v(a.pos, b.pos), alvo: v(a.alvo, b.alvo), fov: lerp(a.fov, b.fov, k), foco: lerp(dist(a), dist(b), k), abertura: lerp(a.abertura ?? 1, b.abertura ?? 1, k), rola: lerp(a.rola ?? 0, b.rola ?? 0, k)}; };

export class Direcao {
  A: Record<string, AtorD> = {}; cao = new CaoD(this); planos: Plano[] = []; coisas: Coisa[] = []; jorros: Jorro[] = []; tremores: {t: number; d: number; f: number}[] = []; luzes: {t: number; d: number; l: Partial<Luz>}[] = []; pops: Record<string, number[]> = {}; trocaPratos: {t: number; p: string; v: number}[] = []; pratosFora: Coisa[] = []; curtos: number[] = []; mexe: {t0: number; t1: number; p: string; f: (s: number, t: number) => Est}[] = []; faixas: {t: number; d: number; k: number}[] = [];
  hora: ((t: number) => number | undefined) | null = null;
  /** trechos sem o ventilador de teto (câmera de cima) */
  semTeto: {t0: number; t1: number}[] = [];
  /** os sons nascem junto com a gag: a mixagem lê esta lista */
  sons: {t: number; arq: string; vol: number}[] = [];
  som(t: number, arq: string, vol = 0.45) { this.sons.push({t, arq: arq.includes('/') ? arq : `sfx/${arq}`, vol}); }
  private ord = false; private mc = {t: -1, c: null as Camera | null};
  constructor() { for (const id of [...IDS, 'noel']) this.A[id] = new AtorD(id, this); }
  // ---------------------------------------------------------------- pontos nomeados
  ponto(q: string, t: number, de?: AtorD): Vec {
    if (q === 'camera') { const c = this.camera(t); return [c.pos[0], c.pos[1], c.pos[2]]; }
    if (q === 'cao') return this.cao.cabeca(t);
    if (q.startsWith('prato:')) { const p = POS_PRATO[q.slice(6)]; return [p[0], p[1] + 0.12, p[2]]; }
    if (q === 'frente' && de) { const b = de.base(t); return [b.x + Math.sin(b.giro) * 3, b.y + 0.9, b.z + Math.cos(b.giro) * 3]; }
    return this.A[q].cabeca(t);
  }
  /** lugar de adulto (0 a 7, na ordem de IDS) ou banquinho das crianças */
  senta(q: string, t: number) { const i = IDS.indexOf(q as (typeof IDS)[number]); const l = LUGARES[i]; const a = this.A[q]; a.zera(t).em(t, [...l.p], l.giro); a.mao(t, 'ED', [0.23, 0.46, 0.36], 0); a.olha(t, [l.p[0] * 0.3, 0.9, 2.4], 0); return a; }
  banquinho(q: string, t: number, n: number) { const b = BANQUINHOS[n]; const a = this.A[q]; a.zera(t).em(t, [...b.p], b.giro); a.mao(t, 'ED', [0.15, 0.36, 0.33], 0); a.cara(t, 'triste', 0); a.olha(t, [-2.75, 0.4, 1.6], 0); return a; }
  some(q: string, t: number) { this.A[q].em(t, [0, -9, 0]); }
  // ---------------------------------------------------------------- câmera
  plano(t: number, f: PlanoF, liga = 0) { this.planos.push({t, f, liga}); this.ord = false; }
  /** câmera que viaja de um ponto a outro ao longo do plano, sem nunca parar de vez */
  viaja(t: number, a: Camera, b: Camera, d: number, liga = 0, e: Curva = 'linear') { this.plano(t, (s) => { const u = e === 'linear' ? s / d : suave(s / d) + Math.max(0, s - d) * 0.004; return misturaCam(a, b, e === 'linear' ? Math.min(u, 1.35) : u); }, liga); }
  /** retrato de alguém: dist, ang (0 = de frente para o boneco), alto = quanto acima da cabeça fica a lente */
  retrato(t: number, q: string, o: {dist?: number; ang?: number; alto?: number; fov?: number; mira?: Vec; empurra?: number; gira?: number; abertura?: number; segue?: number; quando?: number; rola?: number; liga?: number; livre?: boolean} = {}) {
    const a = this.A[q]; const {dist = 1.75, alto = 0.05, fov = 30, mira = [0, -0.06, 0], empurra = 0.022, gira = 0.012, abertura = 1, segue = 0, quando = 0.35, rola = 0, liga = 0} = o; const t0 = t + quando; let ang = o.ang ?? 0.25, visto = false;
    this.plano(t, (s, tt) => { const fixo = a.cabeca(t0); if (!visto) { visto = true; if (o.livre !== false) { const cy = a.pose(t + Math.max(quando, 0.6)).cy, dif = angulo(ang - cy); if (Math.abs(dif) > 0.62) ang = cy + Math.sign(dif) * 0.42; ang = this.angLivre(q, t0, fixo, ang, dist * a.escala, alto, mira, fov, cy); } } let h = fixo; if (segue) { h = [0, 0, 0]; for (let i = -3; i <= 3; i++) { const c = a.cabeca(tt + i * 0.07); for (let j = 0; j < 3; j++) h[j] += c[j] / 7; } h = [0, 1, 2].map((j) => lerp(fixo[j], h[j], segue)) as Vec; } const g = a.base(t0).giro + ang + gira * s; const D = dist * a.escala * (1 - empurra * s); const al: Vec = [h[0] + mira[0], h[1] + mira[1], h[2] + mira[2]]; return {pos: [al[0] + Math.sin(g) * D, h[1] + alto, al[2] + Math.cos(g) * D], alvo: al, fov, foco: D * 0.93, abertura, rola}; }, liga);
  }
  /** quanto de uma cabeça está tapado por outra e quanto do quadro uma cabeça mais perto ocupa */
  tapado(pos: Vec, alvo: Vec, fov: number, q: string, t: number) {
    const h = this.A[q].cabeca(t); const sub = (a: Vec, b: Vec): Vec => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mod = (v: Vec) => Math.hypot(...v), ang = (a: Vec, b: Vec) => Math.acos(clamp((a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / (mod(a) * mod(b) || 1), -1, 1));
    const s = sub(h, pos), ds = mod(s), eixo = sub(alvo, pos), rs = Math.asin(Math.min(0.99, (0.33 * this.A[q].escala) / ds)); const mv = (fov * PI) / 360, mh = Math.atan(Math.tan(mv) * 1.778); let tapa = 0, quadro = 0;
    for (const x of Object.keys(this.A)) { if (x === q) continue; const o = this.A[x]; if (o.lugar.em(t)[1] < -5) continue; const c = o.cabeca(t); const v = sub(c, pos), dv = mod(v); const R = 0.37 * o.escala; if (dv < R + 0.16) { quadro += 3; continue; } if (dv > ds - 0.05) continue; const r = Math.asin(Math.min(0.99, R / dv)); tapa = Math.max(tapa, clamp((rs + r - ang(s, v)) / (2 * rs))); const fora = ang(eixo, v) - r; if (fora < mh) quadro += Math.min(1, (r / mv) ** 2) * clamp((mh - fora) / (2 * r)); }
    return {tapa, quadro};
  }
  private angLivre(q: string, t: number, h: Vec, ang0: number, dist: number, alto: number, mira: Vec, fov: number, rosto: number) {
    let melhor = ang0, custo = 1e9; const giro = this.A[q].base(t).giro; const al: Vec = [h[0] + mira[0], h[1] + mira[1], h[2] + mira[2]];
    for (let i = 0; i <= 14; i++) { const k = (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 0.13; const g = giro + ang0 + k; const p: Vec = [al[0] + Math.sin(g) * dist, h[1] + alto, al[2] + Math.cos(g) * dist]; const {tapa, quadro} = this.tapado(p, al, fov, q, t); let c = Math.abs(k) * 0.55 + Math.max(0, Math.abs(angulo(ang0 + k - rosto)) - 0.6) * 3 + tapa * 4 + Math.max(0, quadro - 0.04) * 1.6; if (Math.abs(p[0]) > 4.2 || p[2] < -2.45) c += 6; if (p[1] < 0.72 && Math.abs(p[0]) < 2.4 && p[2] > -1.15 && p[2] < 0.25) c += 6; if (c < custo - 1e-6) { custo = c; melhor = ang0 + k; } }
    return melhor;
  }
  /** plano por cima do ombro: de quem ouve para quem fala */
  ombro(t: number, de: string, para: string, o: {lado?: number; fov?: number; abertura?: number; atras?: number; sobe?: number; abre?: number} = {}) {
    const {lado = 1, fov = 34, abertura = 1, atras = 0.85, sobe = 0.2, abre = 0.35} = o; this.plano(t, (s) => { const a = this.A[de].cabeca(t + 0.3), b = this.A[para].cabeca(t + 0.3); const dx = b[0] - a[0], dz = b[2] - a[2], L = Math.hypot(dx, dz) || 1; const ux = dx / L, uz = dz / L; const k = lado * (abre + s * 0.012); const pos: Vec = [a[0] - ux * atras + uz * k, a[1] + sobe, a[2] - uz * atras - ux * k]; if (pos[2] < -2.35) pos[2] = -2.35; return {pos, alvo: [b[0], b[1] - 0.04, b[2]], fov: fov - s * 0.25, foco: Math.hypot(pos[0] - b[0], pos[2] - b[2]) - 0.15, abertura}; });
  }
  /** corte de câmera e troca de marcação no mesmo quadro: encosta cada plano na troca de lugar mais próxima (até 0,2 s) */
  alinha() {
    const V: number[] = []; for (const q of Object.keys(this.A)) { const L = this.A[q].lugar; for (const t of L.cortes()) { const a = L.em(t - 1e-3), b = L.em(t + 1e-3); if (Math.max(a[1], b[1]) < -5) continue; if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) > 0.05) V.push(t); } }
    let n = 0; for (const p of this.planos) { let m = 0.2, x = p.t; for (const t of V) if (Math.abs(t - p.t) < m) { m = Math.abs(t - p.t); x = t; } if (x !== p.t) { p.t = x; n++; } } this.ord = false; return n;
  }
  treme(t: number, d = 0.4, f = 1) { this.tremores.push({t, d, f}); }
  camera(t: number): Camera {
    if (this.mc.t === t && this.mc.c) return this.mc.c; if (!this.ord) { this.planos = this.planos.map((p, i) => ({p, i})).sort((a, b) => a.p.t - b.p.t || a.i - b.i).map((x) => x.p); this.ord = true; }
    let i = 0; for (let j = 0; j < this.planos.length; j++) { if (this.planos[j].t > t + 1e-6) break; i = j; } const p = this.planos[i]; let c = p.f(t - p.t, t); if (p.liga > 0 && t - p.t < p.liga && i > 0) { const o = this.planos[i - 1]; c = misturaCam(o.f(t - o.t, t), c, suave((t - p.t) / p.liga)); }
    // mão de câmera: um respiro bem pequeno, contínuo
    const r = 0.0045 * Math.hypot(c.pos[0] - c.alvo[0], c.pos[1] - c.alvo[1], c.pos[2] - c.alvo[2]); const pos: Vec = [c.pos[0] + r * (onda(t, 0.71) + 0.5 * onda(t, 1.37, 2)), c.pos[1] + r * (onda(t, 0.83, 1) + 0.5 * onda(t, 1.61, 4)), c.pos[2]]; const al: Vec = [...c.alvo];
    for (const x of this.tremores) { const u = (t - x.t) / x.d; if (u >= 0 && u < 1) { const f = x.f * 0.05 * (1 - u) ** 2; al[0] += onda(t, 71) * f; al[1] += onda(t, 83, 1) * f; pos[1] += onda(t, 77, 3) * f * 0.5; } }
    c = {...c, pos, alvo: al}; this.mc = {t, c}; return c;
  }
  // ---------------------------------------------------------------- luz e cenário
  luz(t: number): Luz {
    const cor = (n: string): Luz => (n === 'noite' ? LUZ_NOITE : n === 'vela' ? LUZ_VELA : n === 'interroga' ? {...LUZ_INTERROGA, foco: [-2.75, 0.55, 1.5]} : n === 'breu' ? {...LUZ_VELA, vela: 0, casa: 0.012, lua: 1.1, expo: 0.9} : LUZ_CASA);
    const E = TL.estados; let i = 0; for (let j = 0; j < E.length; j++) if (E[j].t <= t + 1e-6) i = j; let ini = i; while (ini > 0 && E[ini - 1].luz === E[i].luz) ini--; const a = cor(E[Math.max(0, ini - 1)].luz), b = cor(E[i].luz), s = t - E[ini].t; let l: Luz = {...b};
    const dA = E[i].luz === 'vela' ? 1.6 : E[i].luz === 'interroga' ? 0.5 : 0; if (dA && a.noite === 0 && s < dA) l = misturaLuz(a, b, suave(s / dA));
    if (E[i].luz === 'casa' && E[ini].t > 0.1 && a.noite && s < 0.6) { const k = s < 0.07 ? 0.25 : s < 0.13 ? 0.9 : s < 0.19 ? 0.45 : 1 + 0.55 * (1 - suave((s - 0.19) / 0.4)); l = {...l, expo: l.expo * k}; }
    const prox = E.slice(i + 1).find((x) => x.luz !== E[i].luz); if (E[i].luz === 'casa' && prox && (prox.luz === 'noite' || prox.luz === 'breu')) { const f = prox.t - t; if (f < 0.42) { const k = f < 0.08 ? 0.2 : f < 0.16 ? 0.95 : f < 0.24 ? 0.4 : f < 0.32 ? 1 : 0.7; l = {...l, casa: l.casa * k, pisca: l.pisca * k, expo: l.expo * (0.55 + 0.45 * k)}; } }
    for (const x of this.luzes) if (t >= x.t && t < x.t + x.d) { const k = clamp(Math.min((t - x.t) / 0.5, (x.t + x.d - t) / 0.5)); l = misturaLuz(l, {...l, ...x.l}, suave(k)); } return l;
  }
  pratos(t: number): Record<string, number> { const e = estadoEm(t); const r: Record<string, number> = {}; for (const p of Object.keys(POS_PRATO)) r[p] = e.pratos[p] ?? 0; for (const x of this.trocaPratos) if (t >= x.t && x.t > e.t - 60 && x.t >= this.iniPratos(t)) r[x.p] = x.v; return r; }
  private iniPratos(t: number) { const c = cenaEm(t); let a = c.t0; for (const e of TL.estados) if (e.t <= t + 1e-6 && e.t >= c.t0 && e.luz === 'casa') a = e.t; return a; }
  /** o prato chega na mesa pulando */
  casaPrato(p: string): Vec { return POS_PRATO[p]; }
  globos: {t0: number; t1: number; balanca?: (t: number) => number; agito?: (t: number) => number}[] = [];
  globo(t: number) { for (const g of this.globos) if (t >= g.t0 && t < g.t1) return {on: true, balanca: g.balanca?.(t) ?? 0, agito: g.agito?.(t) ?? 0}; return {on: false, balanca: 0, agito: 0}; }
  raios: {t: number; d: number; de: number; para: number}[] = [];
  /** escurecer ou clarear a tela toda (fusão com o preto) */
  raio(t: number) { let k = 1; for (const r of this.raios) if (t >= r.t) k = lerp(r.de, r.para, suave((t - r.t) / r.d)); return k; }
  chega(p: string, t: number) { (this.pops[p] ??= []).push(t); }
  pop(p: string, t: number) { let k = 1; for (const x of this.pops[p] ?? []) if (t >= x - 9 && t < x + 0.9) { const u = (t - x) / 0.9; k = u <= 0 ? 0.0001 : Math.max(0.0001, 1 - Math.exp(-6.2 * u) * Math.cos(u * 11)); } return k; }
  coisa(nome: string, t0: number, t1: number, f: (s: number, t: number) => Est | null, id = '') { this.coisas.push({nome, id: id || nome, t0, t1, f}); }
  jorra(t: number, p: Vec, o: Partial<Omit<Jorro, 't' | 'p'>> = {}) { this.jorros.push({t, p, cor: ['#d99a45', '#a8611f'], n: 14, vel: 0.8, sobe: 1.4, g: 4.5, dur: 0.9, tam: 0.018, abre: 1, s: this.jorros.length * 7.7 + 1, ...o}); }
}
export {boca, clamp, DUR, lerp, rnd, suave, TL};
export type {Fala, Vec};
