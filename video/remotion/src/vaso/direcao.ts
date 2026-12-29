// A direção do filme: quem está onde, para onde olha, que cara faz, onde fica a câmera. Tudo puro (sem WebGL), para o 3D e a legenda usarem a mesma conta.
import * as THREE from 'three';
import {CARAS, IDS, Pose, POSE0, Punho, Rosto} from './atores';
import {CORPOS, Movel, separa, Vivo} from './colisao';
import {BANCO} from './cozinha';
import {clamp, lerp, rnd, suave, Vec} from './massa';
import {Camera, Luz, LUZ_CASA, misturaLuz} from './palco';
import {ASSENTO} from './sala';
import {boca, DUR, embalo, labio, Fala, falando, TL} from './tempo';
import {Curva, Trilha, TrilhaMao, Trocas, Valor} from './trilha';

const CH = Object.keys(CARAS.normal) as (keyof Rosto)[]; const paraV = (r: Rosto) => CH.map((k) => r[k]); const deV = (v: number[]) => { const r = {} as Rosto; CH.forEach((k, i) => (r[k] = v[i])); return r; };
const N = NaN; export const PI = Math.PI;
export const GENTE: string[] = [...IDS];
/** tamanho de cada um (o mesmo do boneco) */
export const TAM: Record<string, number> = {haiku: 1.12, glm: 1.04, deepseek: 0.99, qwen: 0.93, mimo: 0.9, luna: 0.72, sonnet: 1.5};
const angulo = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
/** quanto a cabeça vira para um alvo a este ângulo do corpo */
export const giroCab = (yaw: number) => clamp(yaw * 0.62, -0.82, 0.82);
export {angulo};
export const onda = (t: number, f: number, s = 0) => Math.sin(t * f + s);
export const PONTO: Record<string, Vec> = {vaso: [0, 1.75, -2.25], bola: [-0.5, 0.14, -1.55], porta: [2.5, 1.35, -2.3], janela: [-2.6, 1.8, -2.55]};
export type PoseX = Pose & {mundoE: Vec; mundoD: Vec; kE: number; kD: number; segE: string | null; segD: string | null};
export type Olhavel = string | Vec | ((t: number) => Vec);
export type PunhoF = Punho | ((t: number) => Punho) | null; type Lado = 'E' | 'D' | 'ED';
const TETO: Record<string, number> = {luna: 0.98};
/** mãos de quem está sentado: na ponta do braço da cadeira, sem tapar o crachá */
export const COLO: Vec = [0.17, 0.36, 0.3];
/** quanto o focinho, o bico ou o nariz sai do meio da cabeça */
const FOCINHO: Record<string, number> = {};
/** cara de descanso de cada um */
export const SOSSEGO: Record<string, string> = {haiku: 'normal', glm: 'desconfiado', deepseek: 'culpado', qwen: 'culpado', mimo: 'cheio', luna: 'triste', sonnet: 'desconfiado'};

export class AtorD {
  lugar = new Trilha([0, -9, 0, 0]); olhar = new Trilha([0, 1, 3]); peso = new Trilha([1]); cab = new Trilha([0, 0, 0]); rosto = new Trilha(paraV(CARAS.normal));
  agacha = new Trilha([0]); frente = new Trilha([0]); lado = new Trilha([0]); vira = new Trilha([0]); pula = new Trilha([0]);
  mE = new TrilhaMao([0.34, 0.27, 0.1]); mD = new TrilhaMao([-0.34, 0.27, 0.1]); dedoE = new Trilha([0]); dedoD = new Trilha([0]); private cts: number[] | null = null;
  segE = new Trocas<string | null>(null); segD = new Trocas<string | null>(null); enfeites = new Trocas<string[]>([]);
  andadas: {t0: number; t1: number; s: (t: number) => number; /** radianos do passo por metro andado */ r?: number}[] = []; extras: {t0: number; t1: number; entra?: number; sai?: number; f: (s: number, p: PoseX, t: number) => void}[] = [];
  /** como a mão está virada (punho num cabo, palma para um lado) e para onde olha o que ela mostra */
  punE = new Trocas<{f: PunhoF; d: number}>({f: null, d: 0.3}); punD = new Trocas<{f: PunhoF; d: number}>({f: null, d: 0.3}); mostraE = new Trocas<Olhavel | null>(null); mostraD = new Trocas<Olhavel | null>(null); caras: {t: number; c: string}[] = []; pende = new Trocas<number>(0);
  private mb: {t: number; p: PoseX}[] = []; private mr: {t: number; p: PoseX}[] = []; escala: number; tam = new Trilha([1]);
  private semente: number;
  /** trechos em que está em cima de um caixote: alto, mas em pé */
  caixas: {t0: number; t1: number}[] = []; noAlto(t: number) { return this.caixas.some((x) => t >= x.t0 && t < x.t1); }
  /** joga fora as contas guardadas: a cena pode perguntar uma posição enquanto ainda está sendo montada */
  esquece() { this.mb.length = this.mr.length = 0; this.cts = null; }
  constructor(public id: string, private D: Direcao) { this.escala = TAM[id] ?? 1; this.semente = (GENTE.indexOf(id) + 1) * 7.3; }
  /** último corte seco de marcação antes de t: nada de olhar para trás além dele */
  private corte(t: number) { if (!this.cts) this.cts = this.lugar.cortes().sort((a, b) => a - b); let r = 0; for (const c of this.cts) { if (c > t) break; r = c; } return r; }
  // ---------------------------------------------------------------- comandos (t em segundos do filme)
  em(t: number, p: Vec, giro = 0) { this.lugar.poe(t, [...p, giro], 0); return this; }
  vai(t: number, p: (number | null)[], giro: number | null = null, d = 0.6, e: Curva = 'suave') { this.lugar.poe(t, [...p.map((x) => x ?? N), giro ?? N], d, e); return this; }
  anda(t: number, pts: Vec[], o: {d?: number; vel?: number; giro?: number; e?: Curva} = {}) {
    const [x0, y0, z0, g0] = this.lugar.em(t); const P = [new THREE.Vector3(x0, y0, z0), ...pts.map((p) => new THREE.Vector3(...p))]; const c = new THREE.CatmullRomCurve3(P, false, 'centripetal'); const L = c.getLength(); const d = o.d ?? L / (o.vel ?? 1.5); const e = o.e ?? 'suave';
    const u = (tt: number) => { const x = clamp((tt - t) / d); return e === 'linear' ? x : lerp(x, suave(x), 0.75); }; const rumo = (k: number) => { const a = c.getPointAt(clamp(k - 0.02)), b = c.getPointAt(clamp(k + 0.03)); return Math.atan2(b.x - a.x, b.z - a.z); }, volta = (a: number) => Math.min(1, Math.abs(angulo(a)) / PI); const d0 = 0.28 + 0.42 * volta(rumo(0) - g0), d1 = 0.4 + (o.giro === undefined ? 0 : 0.34 * volta(o.giro - rumo(1)));
    this.lugar.poe(t, (tt) => { const k = u(tt); const p = c.getPointAt(k); let g = g0 + angulo(rumo(k) - g0) * suave((tt - t) / d0); if (o.giro !== undefined) g = g + angulo(o.giro - g) * suave((tt - t - d + 0.3 + (d1 - 0.4) * 0.6) / d1); return [p.x, p.y, p.z, g]; }, 0);
    this.andadas.push({t0: t, t1: t + d, s: (tt) => u(tt) * L, r: 11 / (Math.max(1, this.escala) * (1 + 0.3 * clamp((L / d - 1) / 1.2) * Math.min(1, this.escala) ** 3))}); return t + d;
  }
  olha(t: number, alvo: Olhavel, d = 0.42) { const D = this.D; if (d > 0) d = Math.max(d, 0.26); this.olhar.poe(t, typeof alvo === 'string' ? (tt) => D.ponto(alvo, tt, this) : alvo, d); return this; }
  cara(t: number, c: string | Partial<Rosto>, d = 0.24) { this.caras.push({t, c: typeof c === 'string' ? c : ''}); this.rosto.poe(t, paraV(typeof c === 'string' ? CARAS[c] ?? CARAS.normal : {...CARAS.normal, ...c}), d); return this; }
  mao(t: number, l: Lado, p: Vec, d = 0.4, e: Curva = 'suave') { this.punho(t, l, null, Math.min(d, 0.3)); if (l.includes('E')) { this.mE.poe(t, p, false, d, e); this.dedoE.poe(t, 0, Math.min(d, 0.3)); } if (l.includes('D')) { this.mD.poe(t, [l === 'ED' ? -p[0] : p[0], p[1], p[2]], false, d, e); this.dedoD.poe(t, 0, Math.min(d, 0.3)); } return this; }
  /** mão num ponto do mundo (o braço estica o quanto precisar) */
  pega(t: number, l: 'E' | 'D', p: Valor, d = 0.5, e: Curva = 'suave') { this.punho(t, l, null, Math.min(d, 0.3)); (l === 'E' ? this.mE : this.mD).poe(t, p, true, d, e); return this; }
  punho(t: number, l: Lado, f: PunhoF, d = 0.3) { if (l.includes('E')) this.punE.poe(t, {f, d}); if (l.includes('D')) this.punD.poe(t, {f, d}); return this; }
  /** fecha a mão num cabo da sala: p = meio do punho, eixo = direção do cabo (o polegar fica do lado positivo) */
  agarra(t: number, l: 'E' | 'D', f: (t: number) => {p: Vec; eixo: Vec}, o: {d?: number; raio?: number; e?: Curva} = {}) { const d = o.d ?? 0.4; this.pega(t, l, (tt) => f(tt).p, d, o.e); return this.punho(t, l, (tt) => ({eixo: f(tt).eixo, raio: o.raio}), Math.min(d, 0.35)); }
  /** encosta a palma num ponto da sala: n = para onde a palma olha, cima = para onde vão os dedos */
  apoia(t: number, l: 'E' | 'D', p: Valor, n: Vec | ((t: number) => Vec), o: {d?: number; cima?: Vec | ((t: number) => Vec); raio?: number; fecha?: number; e?: Curva} = {}) { const d = o.d ?? 0.4, v = (x: Vec | ((t: number) => Vec), tt: number) => (typeof x === 'function' ? x(tt) : x); this.pega(t, l, p, d, o.e); return this.punho(t, l, (tt) => ({palma: v(n, tt), cima: o.cima ? v(o.cima, tt) : undefined, raio: o.raio, fecha: o.fecha}), Math.min(d, 0.35)); }
  /** mão perto do corpo com a palma virada para um lado (direções do corpo: x para a esquerda dele, z para a frente) */
  palma(t: number, l: 'E' | 'D', p: Vec, n: Vec, cima: Vec, o: {d?: number; fecha?: number; e?: Curva} = {}) { const d = o.d ?? 0.36; this.mao(t, l, p, d, o.e); return this.punho(t, l, {palma: n, cima, corpo: true, fecha: o.fecha}, Math.min(d, 0.35)); }
  /** indicador para o alto: "presta atenção" */
  dedoAlto(t: number, l: 'E' | 'D' = 'D', d = 0.34, p?: Vec) { const s = l === 'E' ? 1 : -1; this.palma(t, l, p ?? [s * (this.id === 'mimo' ? 0.42 : 0.36), 0.74, 0.27], [0, 0.12, 1], [-s * 0.1, 1, 0.1], {d, e: 'mola'}); (l === 'E' ? this.dedoE : this.dedoD).poe(t + 0.05, 1, 0.16); return this; }
  /** o que está na mão mostra a frente para alguém, para a câmera ou para um ponto */
  mostra(t: number, l: Lado, q: Olhavel | null) { if (l.includes('E')) this.mostraE.poe(t, q); if (l.includes('D')) this.mostraD.poe(t, q); return this; }
  /** aponta de verdade: braço esticado no tamanho certo, dedo na direção do alvo e o corpo vira junto. Devolve o ator */
  aponta(t: number, alvo: Olhavel, o: {l?: 'E' | 'D'; d?: number; ate?: number; vira?: number; sacode?: number} = {}) {
    const D = this.D, {l = 'E', d = 0.32, ate = t + 60, vira = 0.55, sacode = 1} = o; const P = (tt: number): Vec => { const h = typeof alvo === 'string' ? D.ponto(alvo, tt, this) : typeof alvo === 'function' ? alvo(tt) : alvo; const v = typeof alvo === 'string' ? D.A[alvo] : undefined; if (!v) return h; const b = v.base(tt), eu = this.base(tt), k = suave((1.3 - Math.hypot(b.x - eu.x, b.z - eu.z)) / 0.35); return k > 0 ? [h[0] + Math.sin(b.giro) * 0.36 * k, h[1] - 0.27 * k, h[2] + Math.cos(b.giro) * 0.36 * k] : h; }; const L = l === 'E' ? 1 : -1;
    this.pega(t, l, (tt) => { const om = this.no(tt, [L * 0.2, 0.56, 0]), h = P(tt); const v = [h[0] - om[0], h[1] - 0.06 - om[1], h[2] - om[2]], m = Math.hypot(...v) || 1; const s = 0.53 * this.escala + Math.sin((tt - t) * 9) * 0.022 * sacode; return [0, 1, 2].map((i) => om[i] + (v[i] / m) * s); }, d, 'mola'); (l === 'E' ? this.dedoE : this.dedoD).poe(t, 1, 0.16);
    if (vira > 0) this.extra(t - 0.12, ate + 0.45, (s, p, tt) => { const h = P(tt); const yaw = angulo(Math.atan2(h[0] - p.x, h[2] - p.z) - p.giro); const k = suave(s / 0.36) * suave((ate + 0.45 - tt) / 0.45); p.giro += clamp(yaw * 0.6 - L * 0.12, -vira, vira) * k; p.frente += 0.1 * k; });
    return this;
  }
  segura(t: number, l: 'E' | 'D', o: string | null) { (l === 'E' ? this.segE : this.segD).poe(t, o); return this; }
  enfeita(t: number, ...o: string[]) { this.enfeites.poe(t, o); return this; }
  corpo(t: number, c: {agacha?: number; frente?: number; lado?: number; vira?: number; pula?: number}, d = 0.4, e: Curva = 'suave') { for (const k of Object.keys(c) as ('agacha' | 'frente' | 'lado' | 'vira' | 'pula')[]) this[k].poe(t, c[k]!, d, e); return this; }
  extra(t0: number, t1: number, f: (s: number, p: PoseX, t: number) => void, entra?: number, sai?: number) { this.extras.push({t0, t1, f, entra, sai}); return this; }
  /** zera o corpo no começo de uma cena ou plano */
  zera(t: number) { this.corpo(t, {agacha: 0, frente: 0, lado: 0, vira: 0, pula: 0}, 0); this.peso.poe(t, 1, 0); this.cab.poe(t, [0, 0, 0], 0); this.mE.poe(t, [0.34, 0.27, 0.1], false, 0); this.mD.poe(t, [-0.34, 0.27, 0.1], false, 0); this.dedoE.poe(t, 0, 0); this.dedoD.poe(t, 0, 0); this.segura(t, 'E', null); this.segura(t, 'D', null); this.punho(t, 'ED', null, 0); this.mostra(t, 'ED', null); this.pende.poe(t, 0); this.enfeita(t); this.cara(t, SOSSEGO[this.id] ?? 'normal', 0); return this; }
  // ---------------------------------------------------------------- avaliação
  base(t: number): PoseX {
    if (this.D.cru) { for (const m of this.mr) if (m.t === t) return m.p; return this.calcula(t, this.mr); }
    for (const m of this.mb) if (m.t === t) return m.p; const o = this.D.afasta(t)[this.id]; return this.calcula(t, this.mb, o);
  }
  /** a pose inteira; fim = onde o corpo tem de parar para não entrar em ninguém */
  private calcula(t: number, mb: {t: number; p: PoseX}[], fim?: Vec): PoseX {
    const [x0, y, z0, giro] = this.lugar.em(t), x = fim ? fim[0] : x0, z = fim ? fim[2] : z0; const p: PoseX = {...POSE0, x, y, z, giro, agacha: this.agacha.em(t)[0], frente: this.frente.em(t)[0], lado: this.lado.em(t)[0], vira: this.vira.em(t)[0], pula: this.pula.em(t)[0], mundoE: [0, 0, 0], mundoD: [0, 0, 0], kE: 0, kD: 0, segE: this.segE.em(t), segD: this.segD.em(t)};
    // o corpo entra na memória antes das mãos: uma mão pode perguntar onde está o próprio corpo (ou o de quem aponta de volta)
    mb.push({t, p}); if (mb.length > 60) mb.shift(); const E = this.mE.em(t), Q = this.mD.em(t); p.me = E.l as Vec; p.md = Q.l as Vec; p.mundoE = E.w as Vec; p.mundoD = Q.w as Vec; p.kE = E.k; p.kD = Q.k; p.dedoE = this.dedoE.em(t)[0]; p.dedoD = this.dedoD.em(t)[0];
    p.senta = p.y > 0.15 && !this.noAlto(t) ? 1 : 0; p.pende = this.pende.em(t);
    for (const a of this.andadas) if (t >= a.t0 && t < a.t1) { p.ritmo = a.r ?? 11; p.passo = a.s(t) * p.ritmo; p.anda = suave(clamp(Math.min((t - a.t0) / 0.24, (a.t1 - t) / 0.24))); }
    p.rosto = deV(this.rosto.em(t)); p.fala = labio(this.id, t); const k = falando(this.id, t);
    // boca aberta de susto fecha depois de um instante; quem fala mexe a boca de verdade em vez de falar de dentes cerrados
    { let u: {t: number; c: string} | null = null; for (const c of this.caras) if (c.t <= t && (!u || c.t >= u.t)) u = c; if (u && u.c === 'susto') { const w = suave((t - u.t - 1.1) / 0.5); p.rosto.abre = lerp(p.rosto.abre, 0.24, w); p.rosto.larg = lerp(p.rosto.larg, 0.4, w); p.rosto.sh = lerp(p.rosto.sh, 0.75, w); } if (k > 0) { p.rosto.abre = lerp(p.rosto.abre, Math.min(p.rosto.abre, 0.1), k); if (p.rosto.dente > 1) p.rosto.dente = lerp(p.rosto.dente, 0.7, clamp(k * 1.6)); p.rosto.larg = lerp(p.rosto.larg, clamp(p.rosto.larg, 0.42, 0.8), k); } }
    if (k > 0) { const s = this.id.length, voz = embalo(this.id, t); p.frente += 0.05 * k; p.lado += Math.sin(t * 2.1 + s) * 0.035 * k; p.pula += voz * 0.016 * k; p.cr += Math.sin(t * 1.7 + s) * 0.06 * k; p.cp += (Math.sin(t * 2.9) * 0.035 - voz * 0.075) * k; const bate = (voz * 0.045 + Math.sin(t * 3.3 + s) * 0.012) * k; p.me = [p.me[0], p.me[1] + bate, p.me[2]]; p.md = [p.md[0], p.md[1] + bate * 0.6, p.md[2]]; }
    { const s = this.semente; p.lado += (Math.sin(t * 0.61 + s) + 0.5 * Math.sin(t * 1.03 + s * 2)) * 0.016 * (1 - p.anda); p.frente += Math.sin(t * 0.47 + s * 3) * 0.012 * (1 - p.anda); }
    for (const e of this.extras) if (t >= e.t0 && t < e.t1) {
      const k = Math.min(e.entra ? suave((t - e.t0) / e.entra) : 1, e.sai ? suave((e.t1 - t) / e.sai) : 1); if (k >= 1) { e.f(t - e.t0, p, t); continue; }
      const a = {...p}; e.f(t - e.t0, p, t); for (const c of ['x', 'y', 'z', 'agacha', 'frente', 'lado', 'cy', 'cp', 'cr', 'ox', 'oy', 'pula', 'vira', 'kE', 'kD', 'fala'] as const) p[c] = lerp(a[c], p[c], k); p.giro = a.giro + angulo(p.giro - a.giro) * k; for (const c of ['me', 'md', 'mundoE', 'mundoD'] as const) p[c] = [0, 1, 2].map((i) => lerp(a[c][i], p[c][i], k)) as Vec;
    }
    // comida longe: o corpo vai junto (inclina e avança) até a mão alcançar
    if (p.vira < 0.3 && p.vira > -0.3) { let ax = 0, az = 0, ex = 0; for (const [w, k, L] of [[p.mundoE, p.kE, 1], [p.mundoD, p.kD, -1]] as [Vec, number, number][]) { const q = clamp(k); if (q < 0.01) continue; const S = this.escala * this.tam.em(t)[0]; const c = Math.cos(p.giro), s = Math.sin(p.giro), f = Math.sin(p.frente) * 0.56; const ox = p.x + (c * L * 0.2 + s * f) * S, oy = p.y + p.pula + (0.56 * Math.cos(p.frente) - p.agacha * 0.13) * S, oz = p.z + (-s * L * 0.2 + c * f) * S; const dx = w[0] - ox, dy = w[1] - oy, dz = w[2] - oz, H = Math.hypot(dx, dz) || 1; const m = 0.6 * S, quer = Math.sqrt(Math.max(0.01, m * m - Math.min(Math.abs(dy), m * 0.97) ** 2)); const sobra = H - quer, falta = 0.5 * (sobra + Math.sqrt(sobra * sobra + 0.0036)) * q; ax += (dx / H) * falta * falta; az += (dz / H) * falta * falta; ex += falta; }
      if (ex > 1e-3) { ax /= ex; az /= ex; const F = Math.hypot(ax, az), lim = 0.62 * (1 - Math.exp(-F / 0.62)), g = F > 1e-4 ? lim / F : 0; ax *= g; az *= g; const c = Math.cos(p.giro), s = Math.sin(p.giro); const fr = ax * s + az * c, la = ax * c - az * s; const inc = clamp(fr / 0.6, -0.2, 0.42), inl = clamp(la / 0.6, -0.3, 0.3); p.frente += inc; p.lado -= inl; const rf = fr - inc * 0.56, rl = la - inl * 0.56; p.x += s * rf + c * rl; p.z += c * rf - s * rl; } }
    if (fim) { p.x = fim[0]; p.z = fim[2]; }
    return p;
  }
  /** ponto do corpo em coordenadas do mundo (0,0.9,0 é o meio da cabeça) */
  no(t: number, l: Vec): Vec {
    const p = this.base(t); const e = 1 - p.agacha * 0.16 + clamp(p.pula, 0, 0.4) * 0.35, k = 1 / Math.sqrt(e); const v = new THREE.Vector3(l[0] * k, l[1] * e, l[2] * k).applyEuler(new THREE.Euler(p.frente, 0, p.lado)); v.y -= p.agacha * 0.24 * 0.55; v.applyAxisAngle(new THREE.Vector3(1, 0, 0), p.vira).multiplyScalar(this.escala * this.tam.em(t)[0]).applyAxisAngle(new THREE.Vector3(0, 1, 0), p.giro); return [v.x + p.x, v.y + p.y + p.pula, v.z + p.z];
  }
  /** direção do corpo (x para a esquerda dele, z para a frente) nas medidas da sala */
  dir(t: number, l: Vec): Vec { const p = this.base(t), v = new THREE.Vector3(...l).applyEuler(new THREE.Euler(p.frente, 0, p.lado)).applyAxisAngle(new THREE.Vector3(0, 1, 0), p.giro); return [v.x, v.y, v.z]; }
  cabeca(t: number): Vec { return this.no(t, [0, TETO[this.id] ?? 0.92, 0.04]); }
  pose(t: number): PoseX {
    const b = this.base(t); const p = {...b}; const ini = Math.max(this.corte(t), this.olhar.ultimoCorte(t), this.D.ultimoPlano(t)); const c = this.cabeca(t); const w = this.peso.em(t)[0]; const [ey, ep, er] = this.cab.em(t);
    const mira = (a: number[]) => { const dx = a[0] - c[0], dy = a[1] - c[1], dz = a[2] - c[2], H = Math.hypot(dx, dz); let yaw = H < 0.05 ? 0 : angulo(Math.atan2(dx, dz) - b.giro); if (Math.abs(yaw) > 1.9) yaw = Math.sign(yaw) * (PI - Math.abs(yaw)) * 1.37; return [clamp(yaw, -1.7, 1.7), clamp(Math.atan2(dy, Math.max(H, 0.12)), -0.95, 0.95)]; };
    // os olhos chegam primeiro e a cabeça vem atrás; numa virada grande a pálpebra pisca no caminho
    const u0 = t - ini, antes = u0 < 0.18 ? ini + (u0 * u0) / 0.36 : t - 0.09; const [yaw, pit] = this.olhar.em(t, mira), [yc, pc] = this.olhar.em(antes, mira); const vira = giroCab(yc);
    p.cy = b.cy + vira * w + ey; p.cp = b.cp - pc * 0.55 * w + ep; p.cr = b.cr + er - clamp((yaw - yc) * 0.22, -0.12, 0.12) * w; p.ox = b.ox + clamp((yaw - vira) / 0.55, -1, 1) * w; p.oy = b.oy + clamp((pit * 0.45) / 0.45, -1, 1) * w; p.piscaX = suave((Math.hypot(yaw - yc, pit - pc) - 0.16) / 0.3) * w;
    // arrasto: orelha, chapéu, cabelo e rabo reagem ao que o corpo acabou de fazer (mola amortecida sobre o passado)
    let ax = 0, az = 0, ay = 0; const mede = (tt: number) => { const q = this.base(tt), o = this.olhar.em(tt, mira); return [q.giro + giroCab(o[0]) * w, q.frente - o[1] * 0.4 * w + q.cp, q.lado + q.cr, q.y + q.pula - q.agacha * 0.16, q.x * Math.cos(b.giro) - q.z * Math.sin(b.giro), q.x * Math.sin(b.giro) + q.z * Math.cos(b.giro)]; };
    let v0 = mede(t); for (let i = 1; i <= 7; i++) { const tt = t - i * 0.045; if (tt < ini) break; const v1 = mede(tt), h = Math.exp(-i * 0.34) * Math.cos(i * 0.8) * clamp((tt - ini) / 0.045); const d = (j: number) => v0[j] - v1[j]; az += h * (angulo(d(0)) * 0.9 - d(2) * 0.8 + d(4) * 1.5); ax += h * (d(1) * 0.9 + d(5) * 1.5); ay += h * d(3) * 3; v0 = v1; }
    p.obst = []; const troncos: [number, number, number, number][] = []; if (b.y > -5) for (const o of Object.values(this.D.A)) { if (o === this) continue; const h = o.base(t); if (h.y < -5 || Math.hypot(h.x - b.x, h.z - b.z) > 1.6) continue; const cb = o.cabeca(t); p.obst.push([cb[0], cb[1] - 0.02, cb[2] - 0.02, 0.33 * o.escala]); const fc = o.no(t, [0, 0.79, 0.24]); troncos.push([...fc, 0.12 * o.escala]); for (const e of CORPOS[o.id].slice(0, o.id === 'sonnet' ? 3 : 2)) troncos.push([...o.no(t, e.p), e.r * 0.95 * o.escala]); }
    { const F = (FOCINHO[this.id] ?? 0.34) * this.escala; for (const o of p.obst) { const dx = o[0] - c[0], dz = o[2] - c[2], q = Math.hypot(dx, dz), R = o[3] + 0.07; if (q > F + R || q < 0.25 || Math.abs(o[1] - c[1]) > 0.35) continue; const m = Math.acos(clamp((q * q + F * F - R * R) / (2 * q * F), -1, 1)), aN = angulo(Math.atan2(dx, dz) - b.giro), la = Math.sign(aN) || 1, lim = aN - la * m, passa = la * (p.cy - lim); if (passa > 0) { p.cy = lim; p.ox = clamp(p.ox + (la * passa) / 0.55, -1, 1); } } }
    p.obst.push(...troncos);
    p.arrX = clamp(ax, -0.5, 0.5); p.arrZ = clamp(az, -0.5, 0.5); p.arrY = clamp(ay, -0.5, 0.5);
    const mv = Math.max(ini, t - 0.05); if (t - mv > 0.02) { const q = this.base(mv); const f = 1 / (t - mv); p.vE = [0, 1, 2].map((j) => (b.me[j] - q.me[j]) * f) as Vec; p.vD = [0, 1, 2].map((j) => (b.md[j] - q.md[j]) * f) as Vec; }
    // punho e objeto: a troca de um para o outro é macia, menos quando cai num corte
    const passa = (desde: number, d: number) => (desde <= ini + 0.03 ? 1 : suave((t - desde) / Math.max(0.12, d))); const val = (f: PunhoF) => (typeof f === 'function' ? f(t) : f); const pun = (T: Trocas<{f: PunhoF; d: number}>) => { const {a, b: q, t: d} = T.par(t); const u = passa(d, q.d); return !a.f && !q.f ? null : {a: u < 1 ? val(a.f) : null, b: val(q.f), u}; };
    p.punE = pun(this.punE); p.punD = pun(this.punD); const pega = (T: Trocas<string | null>) => { const {a, b: q, t: d} = T.par(t); return {a, b: q, u: passa(d, 0.22)}; }; p.trocaE = pega(this.segE); p.trocaD = pega(this.segD);
    const vista = (T: Trocas<Olhavel | null>, l: number): Vec | null => { const q = T.em(t); if (!q) return null; const m = this.no(t, [l * 0.3, 0.6, 0.35]), h = typeof q === 'string' ? this.D.ponto(q, t, this) : typeof q === 'function' ? q(t) : q; return [h[0] - m[0], h[1] - m[1], h[2] - m[2]]; }; p.mostraE = vista(this.mostraE, 1); p.mostraD = vista(this.mostraD, -1);
    return p;
  }
}

export type Est = {p: Vec; r?: Vec; s?: number | Vec; q?: [number, number, number, number]};
export type Coisa = {nome: string; id: string; t0: number; t1: number; f: (s: number, t: number) => Est | null};
export type Jorro = {t: number; /** ponto da sala, ou uma conta feita na hora (a gota nasce no copo, onde quer que ele esteja) */ p: Vec | ((t: number) => Vec); pena?: boolean; cor: string[]; n: number; vel: number; sobe: number; g: number; dur: number; tam: number; abre: number; s: number; paira?: number; luz?: number; fumo?: number; gota?: number};
export type PlanoF = (s: number, t: number) => Camera; type Plano = {t: number; f: PlanoF; liga: number; de?: number; q?: string; /** quem sai do quadro neste retrato */ fora?: string[]};
// telas que ocupam um lado do quadro: a câmera anda de lado para o rosto não ficar embaixo delas
const LADO: Record<string, number> = {};
const desvio = (t: number) => { let v = 0; for (const x of TL.telas) { const k = x.onde === 'baixo' ? 0 : x.tipo === 'meme' ? (x.id === 'coracao' ? 0.15 : -0.14) : LADO[x.tipo]; if (!k || t < x.t - 0.3 || t > x.t + x.dur + 0.5) continue; v += k * suave(clamp(Math.min((t - x.t + 0.3) / 0.55, (x.t + x.dur + 0.5 - t) / 0.6))); } const a = TL.telas.find((x) => x.tipo === 'mentira')?.t ?? 1e9, b = (TL.marcas['verdade.todos'] ?? 0) + 0.2; v += 0.08 * suave(clamp(Math.min((t - a + 0.6) / 0.7, (b - t) / 0.7))); return clamp(v, -0.18, 0.18); };
const misturaCam = (a: Camera, b: Camera, k: number): Camera => { const v = (x: Vec, y: Vec) => [0, 1, 2].map((i) => lerp(x[i], y[i], k)) as Vec; const dist = (c: Camera) => c.foco ?? Math.hypot(...([0, 1, 2].map((i) => c.pos[i] - c.alvo[i]) as Vec)); return {pos: v(a.pos, b.pos), alvo: v(a.alvo, b.alvo), fov: lerp(a.fov, b.fov, k), foco: lerp(dist(a), dist(b), k), abertura: lerp(a.abertura ?? 1, b.abertura ?? 1, k), rola: lerp(a.rola ?? 0, b.rola ?? 0, k)}; };

export class Direcao {
  A: Record<string, AtorD> = {}; planos: Plano[] = []; coisas: Coisa[] = []; jorros: Jorro[] = []; tremores: {t: number; d: number; f: number}[] = []; luzes: {t: number; d: number; l: Partial<Luz>; seco?: boolean}[] = []; ondas: {t: number; p: Vec; f: number}[] = []; raios: {t: number; d: number; de: number; para: number}[] = [];
  /** porta da rua (0 fechada, 1 aberta) */
  porta = new Trilha([0]);
  /** cômodo no ar, vaso ('inteiro' | 'quebra' | 'colado'), distância do caco até o buraco (9 = longe), giro do vaso, noite e palco sem ninguém */
  local = new Trocas<'sala' | 'cozinha' | 'quarto'>('sala');
  /** cozinha: geladeira, forno, louça na pia, farelo no chão, espuma · sala: mancha de cola, calombo no tapete, almofadas atrás da TV, penas no chão, etiqueta no vaso */
  coz = new Trilha([0, 0, 0, 0, 0]); bag = new Trilha([0, 0, 0, 0, 0]);
  /** o Vaso Dentuço: onde está, tamanho, giro e quantas peças já tem */
  dentuco = new Trocas<{p: Vec | ((t: number) => Vec); r?: Vec | ((t: number) => Vec); g?: number; e?: number; n: number} | null>(null); dentVivo = new Trilha([0]); /** piscadela de um olho só */ dentPisca = new Trilha([0]);
  vaso = new Trocas<string>('inteiro'); caco = new Trilha([9]); giraVaso = new Trilha([0]); noite = new Trocas<number>(0); vazio = new Trocas<boolean>(false); provas = new Trocas<number>(0);
  /** sala: bola (onde está), tubo de cola, ponta do tapete dobrada (0 a 1), enfeites do nicho da esquerda, vaso tombando na mão de alguém */
  bola = new Trocas<Vec | ((t: number) => Vec) | null>(null); tubo = new Trocas<boolean>(false); dobra = new Trilha([0]); nicho = new Trocas<boolean>(true); tomba = new Trilha([0]);
  /** cozinha: pote na mesa, no chão ou guardado; banco de quem depõe (undefined = no lugar, null = fora); cacos já jogados no forno */
  pote = new Trocas<'mesa' | 'chao' | 'some'>('mesa'); banco = new Trocas<Vec | null | undefined>(undefined); cacos = new Trocas<boolean>(true); carrinho = new Trocas<boolean>(true);
  /** os sons nascem junto com a gag: a mixagem lê esta lista */
  sons: {t: number; arq: string; vol: number}[] = [];
  som(t: number, arq: string, vol = 0.45) { this.sons.push({t, arq: arq.includes('/') ? arq : `sfx/${arq}`, vol}); }
  private ord = false; private mc = {t: -1, c: null as Camera | null};
  esquece() { for (const a of Object.values(this.A)) a.esquece(); for (const p of this.planos) p.fora = undefined; this.mf.clear(); this.mc = {t: -1, c: null}; }
  /** quem aparece: no close do goleiro, a caçula sentada no braço do sofá só entraria cortada pela borda; e no retrato de alguém ninguém fica na frente do rosto dele */
  visivel(q: string, t: number) { const y = this.A[q].lugar.em(t)[1]; return y > -5 && !this.vazio.em(t) && !this.ocultos.some((x) => x.q === q && t >= x.t0 && t < x.t1) && !(q === 'luna' && y > 0.45 && this.retratado(t) === 'qwen') && !this.escondidos(t).includes(q); }
  ocultos: {t0: number; t1: number; q: string}[] = [];
  /** some com alguém só para a câmera (o corpo continua no lugar) */
  tira(t0: number, t1: number, ...qs: string[]) { for (const q of qs) this.ocultos.push({t0, t1, q}); }
  /** num retrato, quem tapa o rosto de quem fala, ou vira um borrão colado na lente, sai do quadro pelo plano inteiro */
  escondidos(t: number): string[] {
    this.camera(t); let i = 0; for (let j = 0; j < this.planos.length; j++) { if (this.planos[j].t > t + 1e-6) break; i = j; } const p = this.planos[i]; if (!p?.q) return []; if (p.fora) return p.fora;
    p.fora = []; const q = p.q, fim = this.planos[i + 1]?.t ?? DUR, n = clamp(Math.ceil((fim - p.t) / 0.45), 2, 14), r: string[] = []; for (let k = 0; k <= n; k++) { const tt = lerp(p.t + 0.03, fim - 0.03, k / n), c = this.camera(tt); for (const x of GENTE) if (x !== q && !r.includes(x) && this.atrapalha(c, q, x, tt)) r.push(x); }
    this.camera(t); return (p.fora = r);
  }
  /** bolas que resumem um corpo: tronco, cabeça, orelhas, rabo e mãos */
  private esferas(o: AtorD, t: number): [Vec, number][] {
    const p = o.base(t), k = o.escala, h = o.id === 'luna' ? 1.2 : 1, L = CORPOS[o.id].map((e) => [o.no(t, e.p), e.r * k] as [Vec, number]); for (const l of [1, -1]) { L.push([o.no(t, [l * 0.2 * h, 0.63 + 0.56 * h, -0.02]), 0.085 * k]); if (o.id === 'luna') L.push([o.no(t, [l * 0.56, 1.0, -0.1]), 0.11 * k]); }
    L.push([o.no(t, [0.28, 0.5, -0.36]), 0.1 * k]); for (const [m, w, q] of [[p.me, p.mundoE, p.kE], [p.md, p.mundoD, p.kD]] as [Vec, Vec, number][]) { const a = o.no(t, m); L.push([[0, 1, 2].map((i) => lerp(a[i], w[i], clamp(q))) as Vec, 0.075 * k * (o.id === 'qwen' ? 1.5 : 1)]); } return L;
  }
  private atrapalha(c: Camera, q: string, x: string, t: number) {
    const a = this.A[q], o = this.A[x]; if (o.lugar.em(t)[1] < -5) return false; const kc = q === 'luna' ? 1.2 : 1, P = a.pose(t), e = a.escala * kc, g = P.giro + P.cy, b = a.no(t, [0, 0.63 + 0.27 * kc, 0]), V = (v: Vec) => new THREE.Vector3(...v); const rosto = ([[0.12, 0.05, 0.24], [-0.12, 0.05, 0.24], [0, -0.11, 0.3], [0.2, -0.06, 0.15], [-0.2, -0.06, 0.15]] as Vec[]).map(([l, y, z]) => new THREE.Vector3(b[0] + (Math.cos(g) * l + Math.sin(g) * z) * e, b[1] + y * e, b[2] + (Math.cos(g) * z - Math.sin(g) * l) * e));
    const C = V(c.pos), F = V(c.alvo).sub(C).normalize(), R = new THREE.Vector3(-F.z, 0, F.x).normalize(), U = new THREE.Vector3().crossVectors(R, F), tv = Math.tan((c.fov * PI) / 360), th = tv * 1.778; const vista = (s: THREE.Vector3) => { const d = s.clone().sub(C); return [d.dot(R), d.dot(U), d.dot(F)]; }; const B = vista(V(b)), rs = (0.32 * e) / B[2];
    for (const [s0, r] of this.esferas(o, t)) {
      const s = V(s0), m = vista(s); if (s.distanceTo(C) < r + 0.32) return true; if (m[2] < 0.05) continue;
      for (const h of rosto) { const d = h.clone().sub(C), u = s.clone().sub(C).dot(d) / d.lengthSq(); if (u > 0.03 && u < 0.97 && C.clone().addScaledVector(d, u).distanceTo(s) < r * 0.97) return true; }
      const rr = r / m[2]; if (m[2] < B[2] - 0.12 && (rs + rr - Math.hypot(m[0] / m[2] - B[0] / B[2], m[1] / m[2] - B[1] / B[2])) / (2 * rs) > 0.2) return true;
      if (m[2] < B[2] * 0.66 && (Math.abs(m[0] / m[2]) - rr) / th < 0.92 && (m[1] / m[2] + rr) / tv > -0.45 && (m[1] / m[2] - rr) / tv < 0.95) return true;
    }
    return false;
  }
  // ---------------------------------------------------------------- ninguém entra em ninguém
  /** quem pode encostar de verdade (abraço) e por quanto tempo; quem não sai do lugar; móvel que só existe num trecho */
  apertos: {t0: number; t1: number; ids: string[]; f: number}[] = []; fixos: {t0: number; t1: number; q: string}[] = []; moveis: (Movel & {t0: number; t1: number; livre?: string[]})[] = []; cru = false; private mf = new Map<number, Record<string, Vec>>();
  aperta(t0: number, t1: number, ids: string[], f = -0.08) { this.apertos.push({t0, t1, ids, f}); }
  fixa(t0: number, t1: number, ...qs: string[]) { for (const q of qs) this.fixos.push({t0, t1, q}); }
  /** onde cada corpo para neste instante: a marcação da cena mais o passo que falta para caber */
  afasta(t: number): Record<string, Vec> {
    const m = this.mf.get(t); if (m) return m; const antes = this.cru; this.cru = true; const V: Vivo[] = [], r: Record<string, Vec> = {};
    for (const a of Object.values(this.A)) { const p = a.base(t); r[a.id] = [p.x, p.y, p.z]; if (p.y < -5) continue; const parado = p.y > 0.05 || Math.abs(p.vira) > 0.5 || this.fixos.some((f) => f.q === a.id && t >= f.t0 && t < f.t1), k = a.tam.em(t)[0] * a.escala; V.push({q: a.id, x: p.x, z: p.z, dx: 0, dz: 0, peso: parado ? 0 : a.id === 'sonnet' ? 0.45 : 1, b: CORPOS[a.id].map((e) => { const n = a.no(t, e.p); return {x: n[0], y: n[1], z: n[2], r: e.r * k}; })}); }
    this.cru = antes; const ap = this.apertos.filter((x) => t >= x.t0 && t < x.t1); const lo = this.local.em(t), bc = this.banco.em(t) === undefined ? BANCO : this.banco.em(t); separa(V, lo, [...this.moveis.filter((x) => t >= x.t0 && t < x.t1), ...(lo === 'cozinha' && bc ? [{x: bc[0], z: bc[2], r: 0.23, topo: 0.66}] : [])], (a, b) => ap.find((x) => x.ids.includes(a) && x.ids.includes(b))?.f ?? 0.012);
    for (const v of V) r[v.q] = [v.x + v.dx, r[v.q][1], v.z + v.dz]; this.mf.set(t, r); if (this.mf.size > 160) this.mf.delete(this.mf.keys().next().value!); return r;
  }
  constructor() { for (const id of GENTE) { this.A[id] = new AtorD(id, this); } }
  // ---------------------------------------------------------------- pontos nomeados
  ponto(q: string, t: number, de?: AtorD): Vec {
    if (q === 'camera') { const c = this.camera(t); return [c.pos[0], c.pos[1], c.pos[2]]; }
    if (PONTO[q]) return PONTO[q];
    if (q === 'frente' && de) { const b = de.base(t); return [b.x + Math.sin(b.giro) * 3, b.y + 0.9, b.z + Math.cos(b.giro) * 3]; }
    return this.A[q].cabeca(t);
  }
  /** sentado no sofá (y e z trocáveis para o braço do sofá) */
  senta(q: string, t: number, x: number, o: {y?: number; z?: number; giro?: number} = {}) { const a = this.A[q], e = TAM[q]; a.zera(t).em(t, [x, (o.y ?? ASSENTO.y) - 0.165 * e, o.z ?? ASSENTO.z], o.giro ?? 0); a.mao(t, 'ED', COLO, 0); a.olha(t, 'frente', 0); return a; }
  emPe(q: string, t: number, p: Vec, giro = 0) { const a = this.A[q]; a.zera(t).em(t, p, giro); a.olha(t, 'frente', 0); return a; }
  some(q: string, t: number) { this.A[q].em(t, [0, -9, 0]); }
  // ---------------------------------------------------------------- câmera
  plano(t: number, f: PlanoF, liga = 0) { this.planos.push({t, f, liga}); this.ord = false; }
  /** corte opcional no meio de uma narração que começou em de: cai se a cena pôs outro plano nesse trecho */
  opcional(de: number) { this.planos[this.planos.length - 1].de = de; }
  /** tira os planos automáticos de um trecho para a gag ficar inteira */
  limpa(t0: number, t1: number) { this.planos = this.planos.filter((p) => p.t < t0 || p.t >= t1); this.ord = false; }
  /** nenhum plano relâmpago: dois cortes a menos de 0,45 s viram um só (vale o pedido mais específico, o que veio depois no código) */
  enxuga() {
    let P = this.planos.map((p, i) => ({p, i})); P = P.filter((x) => x.p.de === undefined || !P.some((y) => y.i > x.i && y.p.de === undefined && y.p.t >= x.p.de! - 0.3 && y.p.t <= x.p.t + 0.6)); P.sort((a, b) => a.p.t - b.p.t || a.i - b.i); const S: typeof P = [];
    for (const x of P) { const u = S[S.length - 1]; if (u && x.p.t - u.p.t < 0.45) { if (x.i > u.i) S[S.length - 1] = {p: {...x.p, t: u.p.t}, i: x.i}; } else S.push(x); } const n = this.planos.length - S.length; this.planos = S.map((x) => x.p); this.ord = false; return n;
  }
  /** câmera que viaja de um ponto a outro ao longo do plano, sem nunca parar de vez */
  viaja(t: number, a: Camera, b: Camera, d: number, liga = 0, e: Curva = 'linear') { this.plano(t, (s) => { const u = e === 'linear' ? s / d : suave(s / d) + Math.max(0, s - d) * 0.004; return misturaCam(a, b, e === 'linear' ? Math.min(u, 1.35) : u); }, liga); }
  /** retrato de alguém: dist, ang (0 = de frente para o boneco), alto = quanto acima da cabeça fica a lente */
  retrato(t: number, q: string, o: {dist?: number; ang?: number; alto?: number; fov?: number; mira?: Vec; empurra?: number; gira?: number; abertura?: number; segue?: number; quando?: number; rola?: number; liga?: number; livre?: boolean; /** o rosto fora do meio: -1 = borda esquerda, 1 = borda direita */ tela?: number} = {}) {
    const a = this.A[q]; const {dist = 1.75, fov = 30, mira = [0, -0.06, 0], empurra = 0.022, gira = 0.012, abertura = 1, segue = 0, quando = 0.35, rola = 0, liga = 0, tela = 0} = o; const t0 = t + quando; let ang = o.ang ?? 0.25, alto = o.alto ?? 0.05, visto = false;
    this.plano(t, (s, tt) => { const fixo = a.cabeca(t0); if (!visto) { visto = true; if (o.livre !== false) { const cy = a.pose(t + Math.max(quando, 0.6)).cy, dif = angulo(ang - cy); if (Math.abs(dif) > 0.62) ang = cy + Math.sign(dif) * 0.42; [ang, alto] = this.angLivre(q, t0, fixo, ang, dist * a.escala, alto, mira, fov, cy); } } let h = fixo; if (segue) { h = [0, 0, 0]; for (let i = -3; i <= 3; i++) { const c = a.cabeca(tt + i * 0.07); for (let j = 0; j < 3; j++) h[j] += c[j] / 7; } h = [0, 1, 2].map((j) => lerp(fixo[j], h[j], segue)) as Vec; } const g = a.base(t0).giro + ang + gira * s; const D = dist * a.escala * (1 - empurra * s); const w = tela * D * Math.tan((fov * PI) / 360) * 1.778, al: Vec = [h[0] + mira[0] - Math.cos(g) * w, h[1] + mira[1], h[2] + mira[2] + Math.sin(g) * w]; return {pos: [al[0] + Math.sin(g) * D, h[1] + alto, al[2] + Math.cos(g) * D], alvo: al, fov, foco: D * 0.93, abertura, rola}; }, liga); this.planos[this.planos.length - 1].q = q;
  }
  /** quanto de uma cabeça está tapado por outra e quanto do quadro uma cabeça mais perto ocupa */
  tapado(pos: Vec, alvo: Vec, fov: number, q: string, t: number) {
    const h = this.A[q].cabeca(t); const sub = (a: Vec, b: Vec): Vec => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mod = (v: Vec) => Math.hypot(...v), ang = (a: Vec, b: Vec) => Math.acos(clamp((a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / (mod(a) * mod(b) || 1), -1, 1));
    const s = sub(h, pos), ds = mod(s), eixo = sub(alvo, pos), rs = Math.asin(Math.min(0.99, (0.33 * this.A[q].escala) / ds)); const mv = (fov * PI) / 360, mh = Math.atan(Math.tan(mv) * 1.778); let tapa = 0, quadro = 0;
    for (const x of Object.keys(this.A)) { if (x === q) continue; const o = this.A[x]; if (o.lugar.em(t)[1] < -5) continue; const c = o.cabeca(t); const v = sub(c, pos), dv = mod(v); const R = 0.37 * o.escala; if (dv < R + 0.16) { quadro += 3; continue; } if (dv > ds - 0.05) continue; const r = Math.asin(Math.min(0.99, R / dv)); tapa = Math.max(tapa, clamp((rs + r - ang(s, v)) / (2 * rs))); const fora = ang(eixo, v) - r; if (fora < mh) quadro += Math.min(1, (r / mv) ** 2) * clamp((mh - fora) / (2 * r)); }
    return {tapa, quadro};
  }
  private angLivre(q: string, t: number, h: Vec, ang0: number, dist: number, alto: number, mira: Vec, fov: number, rosto: number): [number, number] {
    const altos = [alto, alto + 0.3]; let melhor: [number, number] = [ang0, alto], custo = 1e9; const giro = this.A[q].base(t).giro; const al: Vec = [h[0] + mira[0], h[1] + mira[1], h[2] + mira[2]];
    for (const alto of altos) for (let i = 0; i <= 14; i++) { const k = (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 0.13; const g = giro + ang0 + k; const p: Vec = [al[0] + Math.sin(g) * dist, h[1] + alto, al[2] + Math.cos(g) * dist]; const {tapa, quadro} = this.tapado(p, al, fov, q, t); let c = Math.abs(k) * 0.55 + (alto - altos[0]) * 0.7 + Math.max(0, Math.abs(angulo(ang0 + k - rosto)) - 0.6) * 3 + tapa * 4 + Math.max(0, quadro - 0.04) * 1.6; if (Math.abs(p[0]) > 3.6 || p[2] < -2.2) c += 6; if (c < custo - 1e-6) { custo = c; melhor = [ang0 + k, alto]; } }
    return melhor;
  }
  /** plano por cima do ombro: de quem ouve para quem fala */
  ombro(t: number, de: string, para: string, o: {lado?: number; fov?: number; abertura?: number; atras?: number; sobe?: number; abre?: number} = {}) {
    const {lado = 1, fov = 34, abertura = 1, atras = 0.85, sobe = 0.2, abre = 0.35} = o; this.plano(t, (s) => { const a = this.A[de].cabeca(t + 0.3), b = this.A[para].cabeca(t + 0.3); const dx = b[0] - a[0], dz = b[2] - a[2], L = Math.hypot(dx, dz) || 1; const ux = dx / L, uz = dz / L; const k = lado * (abre + s * 0.012); const pos: Vec = [a[0] - ux * atras + uz * k, a[1] + sobe, a[2] - uz * atras - ux * k]; if (pos[2] < -2.3) pos[2] = -2.3; return {pos, alvo: [b[0], b[1] - 0.04, b[2]], fov: fov - s * 0.25, foco: Math.hypot(pos[0] - b[0], pos[2] - b[2]) - 0.15, abertura}; });
  }
  /** corte de câmera e troca de marcação no mesmo quadro: encosta cada plano na troca de lugar mais próxima (até 0,2 s) */
  alinha() {
    const V: number[] = []; for (const q of Object.keys(this.A)) { const L = this.A[q].lugar; for (const t of L.cortes()) { const a = L.em(t - 1e-3), b = L.em(t + 1e-3); if (Math.max(a[1], b[1]) < -5) continue; if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) > 0.05) V.push(t); } }
    let n = 0; for (const p of this.planos) { let m = 0.2, x = p.t; for (const t of V) if (Math.abs(t - p.t) < m) { m = Math.abs(t - p.t); x = t; } if (x !== p.t) { p.t = x; n++; } } this.ord = false; return n;
  }
  /** ninguém troca de pose de uma vez no meio de um plano: só no corte de câmera, ao entrar em cena ou ao trocar de lugar */
  amacia() {
    let n = 0; const pl = this.planos.filter((p) => p.liga <= 0).map((p) => p.t); for (const a of Object.values(this.A)) { const muda = a.lugar.cortes().filter((t) => { const p = a.lugar.em(t - 2e-3), q = a.lugar.em(t + 2e-3); return p[1] < -5 || q[1] < -5 || Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) > 0.05; }); const pode = (t: number) => t < 0.05 || pl.some((x) => Math.abs(x - t) < 0.02) || muda.some((x) => Math.abs(x - t) < 0.004); const cola = (t: number) => { for (const x of pl) if (t - x <= 0.07 && x - t <= 0.045) return x; return t; }; for (const k of [a.mE, a.mD, a.agacha, a.frente, a.lado, a.vira, a.cab]) n += k.amacia(pode, cola); a.rosto.amacia(pode, cola, 0.12); a.olhar.amacia(pode, cola, 0.34, true); for (const e of a.extras) { e.t0 = cola(e.t0); e.t1 = Math.max(e.t0 + 0.02, cola(e.t1)); const d = Math.min(0.24, (e.t1 - e.t0) / 3); if (!pode(e.t0)) e.entra = d; if (!pode(e.t1)) e.sai = d; } }
    return n;
  }
  /** corte entre dois planos quase iguais do mesmo assunto parece defeito: o segundo chega bem mais perto, ou abre, como um corte de verdade */
  casa() {
    const sub = (a: Vec, b: Vec): Vec => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; const feito: string[] = []; this.camera(0);
    for (let i = 1; i < this.planos.length; i++) {
      const p = this.planos[i], t = p.t; if (p.liga > 0 || t >= TL.dur) continue; const a = this.camera(t - 0.02), b = this.camera(t + 0.02), va = sub(a.alvo, a.pos), vb = sub(b.alvo, b.pos), la = Math.hypot(...va), lb = Math.hypot(...vb);
      const g = (Math.acos(clamp((va[0] * vb[0] + va[1] * vb[1] + va[2] * vb[2]) / (la * lb), -1, 1)) * 180) / PI, ha = 2 * la * Math.tan((a.fov * PI) / 360), hb = 2 * lb * Math.tan((b.fov * PI) / 360), r = hb / ha; if (g > 17 || Math.hypot(...sub(a.alvo, b.alvo)) > 0.4 * Math.min(ha, hb) || r < 0.74 || r > 1.34) continue;
      const q = p.q, esc = q ? this.A[q].escala : 1, minimo = q ? 0.68 * esc : 0.95, perto = 0.66 / r, longe = 1.5 / r; let k = 0;
      const livre = (m: number, folga = 1) => { const pos: Vec = [b.alvo[0] - vb[0] * m, b.alvo[1] - vb[1] * m, b.alvo[2] - vb[2] * m]; if (Math.abs(pos[0]) > 3.6 || pos[2] < -2.2) return false; if (!q) return true; const {tapa, quadro} = this.tapado(pos, b.alvo, b.fov, q, t + 0.4); return tapa < 0.12 * folga && quadro < 0.16 * folga; };
      if (r <= 1.06 && hb * perto >= minimo) k = perto; else if (livre(longe)) k = longe; else if (hb * perto >= minimo * 0.94) k = perto; else if (minimo / hb <= 0.8) k = minimo / hb; else if (livre(longe, 2.6)) k = longe; else if (livre(1.38 / r, 2.6)) k = 1.38 / r; if (!k) { feito.push(`${t.toFixed(2)} ficou`); continue; }
      const f = p.f, h = q ? this.A[q].cabeca(t + 0.35) : null; p.f = (s, tt) => { const c = f(s, tt); const al: Vec = h && k < 1 ? [c.alvo[0], lerp(c.alvo[1], h[1] - 0.05, 0.75), c.alvo[2]] : k > 1 ? [c.alvo[0], c.alvo[1] - 0.05, c.alvo[2]] : c.alvo; return {...c, alvo: al, pos: [al[0] + (c.pos[0] - c.alvo[0]) * k, al[1] + (c.pos[1] - c.alvo[1]) * k, al[2] + (c.pos[2] - c.alvo[2]) * k], foco: c.foco ? c.foco * k : undefined}; };
      this.mc = {t: -1, c: null as unknown as Camera}; feito.push(`${t.toFixed(2)} x${k.toFixed(2)}`);
    }
    return feito;
  }
  /** último corte seco de câmera até t */
  ultimoPlano(t: number) { let r = 0; for (const p of this.planos) if (p.liga <= 0 && p.t <= t && p.t > r) r = p.t; return r; }
  treme(t: number, d = 0.4, f = 1) { this.tremores.push({t, d, f}); }
  /** de quem é o retrato que está no ar */
  retratado(t: number) { this.camera(t); let q: string | undefined; for (const p of this.planos) { if (p.t > t + 1e-6) break; q = p.q; } return q; }
  camera(t: number): Camera {
    if (this.mc.t === t && this.mc.c) return this.mc.c; if (!this.ord) { this.planos = this.planos.map((p, i) => ({p, i})).sort((a, b) => a.p.t - b.p.t || a.i - b.i).map((x) => x.p); this.ord = true; }
    let i = 0; for (let j = 0; j < this.planos.length; j++) { if (this.planos[j].t > t + 1e-6) break; i = j; } const p = this.planos[i]; let c = p.f(t - p.t, t); if (p.liga > 0 && t - p.t < p.liga && i > 0) { const o = this.planos[i - 1]; c = misturaCam(o.f(t - o.t, t), c, suave((t - p.t) / p.liga)); }
    // mão de câmera: um respiro bem pequeno, contínuo
    const r = 0.0045 * Math.hypot(c.pos[0] - c.alvo[0], c.pos[1] - c.alvo[1], c.pos[2] - c.alvo[2]); const pos: Vec = [c.pos[0] + r * (onda(t, 0.71) + 0.5 * onda(t, 1.37, 2)), c.pos[1] + r * (onda(t, 0.83, 1) + 0.5 * onda(t, 1.61, 4)), c.pos[2]]; const al: Vec = [...c.alvo];
    for (const x of this.tremores) { const u = (t - x.t) / x.d; if (u >= 0 && u < 1) { const f = x.f * 0.05 * (1 - u) ** 2; al[0] += onda(t, 71) * f; al[1] += onda(t, 83, 1) * f; pos[1] += onda(t, 77, 3) * f * 0.5; } }
    const dv = desvio(t); if (dv) { const F = [al[0] - pos[0], al[1] - pos[1], al[2] - pos[2]], L = Math.hypot(F[0], F[2]) || 1, d = c.foco ?? Math.hypot(...(F as Vec)), m = dv * (d > 3.4 ? 0.7 : 1) * 2 * Math.tan((c.fov * PI) / 360) * 1.778 * d; const rx = -F[2] / L, rz = F[0] / L; pos[0] -= rx * m; pos[2] -= rz * m; al[0] -= rx * m; al[2] -= rz * m; }
    c = {...c, pos, alvo: al}; this.mc = {t, c}; return c;
  }
  // ---------------------------------------------------------------- luz e cenário
  luz(t: number): Luz { let l: Luz = {...LUZ_CASA, pisca: 0}; for (const x of this.luzes) if (t >= x.t && t < x.t + x.d) { const k = x.seco ? 1 : clamp(Math.min((t - x.t) / 0.4, (x.t + x.d - t) / 0.4)); l = misturaLuz(l, {...l, ...x.l}, suave(k)); } return l; }
  /** escurecer ou clarear a tela toda (fusão com o preto) */
  raio(t: number) { let k = 1; for (const r of this.raios) if (t >= r.t) k = lerp(r.de, r.para, suave((t - r.t) / r.d)); return k; }
  coisa(nome: string, t0: number, t1: number, f: (s: number, t: number) => Est | null, id = '') { this.coisas.push({nome, id: id || nome, t0, t1, f}); }
  jorra(t: number, p: Jorro['p'], o: Partial<Omit<Jorro, 't' | 'p'>> = {}) { this.jorros.push({t, p, cor: ['#d99a45', '#a8611f'], n: 14, vel: 0.8, sobe: 1.4, g: 4.5, dur: 0.9, tam: 0.018, abre: 1, s: this.jorros.length * 7.7 + 1, ...o}); }
}
export {boca, clamp, DUR, lerp, rnd, suave, TL};
export type {Fala, Vec};
