// O que todas as cenas usam: viagem de câmera, poses de descanso e gestos.
import {Camera, clamp, lerp, Marca, mix, onda, suave, vai, Vec} from './base';
import {ESPATULA, LUGAR} from './cenarios';
import {espelha, Exec, Pose} from './gente';
import {voz} from './tempo';
/** uma viagem de câmera de a até b, com começo e fim macios, mas nunca parada */
export const voo = (t: number, a: number, b: number, c0: Camera, c1: Camera): Camera => { const u = clamp((t - a) / (b - a)), k = lerp(u, suave(u), 0.55); return {pos: mix(c0.pos, c1.pos, k), alvo: mix(c0.alvo, c1.alvo, k), fov: lerp(c0.fov, c1.fov, k), rola: lerp(c0.rola ?? 0, c1.rola ?? 0, k)}; };
export const passa = (t: number, a: number, b: number, c: number, d: number) => vai(t, a, b) * (1 - vai(t, c, d));
export const cam = (pos: Vec, alvo: Vec, fov: number, rola = 0): Camera => ({pos, alvo, fov, rola});
/** na chapa: a esquerda mexe a espátula, a direita segura a nota (a Astra faz tudo no espelho) */
export const poseChapa = (q: Marca, t: number, alto: number, extra: Partial<Pose>): Pose => {
  const s = LUGAR[q], mx = onda(t * 1.9, s) * 0.03, mz = onda(t * 2.6, s + 4) * 0.035, W = mix([-0.17, 0.2, 0.34], [-0.23, 0.36, 0.36], alto), p: Pose = {x: s, z: -0.12, gira: 0, inclina: 0.05, E: [ESPATULA.W[0] + mx, ESPATULA.W[1], ESPATULA.W[2] + mz], dE: ESPATULA.d, pE: ESPATULA.p, mE: 'punho', fechaE: 0.95, D: [W[0], W[1] + onda(t * 1.5, s + 1) * 0.008, W[2]], dD: [0.12, 0.12, 0.98], pD: [0, 0.98, -0.12], mD: 'pinca', fechaD: 0.75, olho: 1};
  return {...(q === 'astra' ? espelha(p) : p), ...extra};
};
export const por = (e: Exec, p: Pose, t: number, k = 1) => { e.raiz.visible = true; e.raiz.scale.setScalar(k); e.aplica(p, t); };
type P = Partial<Pose>;
export const LADOS: P = {E: [0.25, -0.03, 0.09], D: [-0.25, -0.03, 0.09]};
export const COSTAS: P = {E: [0.07, 0.02, -0.18], D: [-0.07, 0, -0.19], dE: [-0.5, -0.8, -0.1], dD: [0.5, -0.8, -0.1], pE: [0, 0, 1], pD: [0, 0, 1]};
export const JUNTAS: P = {E: [0.078, 0.13, 0.235], D: [-0.078, 0.13, 0.235], dE: [-0.42, 0.62, 0.66], dD: [0.42, 0.62, 0.66], pE: [-0.9, -0.3, -0.2], pD: [0.9, -0.3, -0.2], fechaE: 0.1, fechaD: 0.1};
export const CINTURA: P = {E: [0.245, 0.07, 0.02], dE: [-0.45, -0.6, 0.6], pE: [-0.8, 0.2, -0.4], fechaE: 0.6, D: [-0.25, -0.03, 0.09], fechaD: 0.45};
export const DUAS_CINTURA: P = {E: [0.245, 0.07, 0.02], dE: [-0.45, -0.6, 0.6], pE: [-0.8, 0.2, -0.4], fechaE: 0.6, D: [-0.245, 0.07, 0.02], dD: [0.45, -0.6, 0.6], pD: [0.8, 0.2, -0.4], fechaD: 0.6};
const junta = (a: P, b: P): P => ({...a, ...b});
export const so = (p: P, l: 1 | -1): P => (l > 0 ? {E: p.E, dE: p.dE, pE: p.pE, mE: p.mE, fechaE: p.fechaE, pesoE: p.pesoE} : {D: p.D, dD: p.dD, pD: p.pD, mD: p.mD, fechaD: p.fechaD, pesoD: p.pesoD});
/** celular na palma, na altura do peito; alto 0..1 sobe do lado do corpo */
export const fone = (l: 1 | -1, t: number, alto = 1): P => { const W: Vec = mix([l * 0.25, -0.03, 0.09], [l * 0.15, 0.265 + onda(t * 1.7, 3) * 0.004, 0.285], alto), d: Vec = [l * -0.32 * alto, lerp(-0.9, 0.5, alto), lerp(0.3, 0.8, alto)], p: Vec = mix([-l, 0, 0.1], [0, 0.75, -0.65], alto); return l > 0 ? {E: W, dE: d, pE: p, mE: 'bandeja', fechaE: 0.25} : {D: W, dD: d, pD: p, mD: 'bandeja', fechaD: 0.25}; };
/** conversa: as duas mãos e a cabeça no gesto de quem está falando de verdade (a mão que segura alguma coisa continua segurando) */
const CONVERSA = ['f_fala1', 'f_firme', 'f_fala2', 'f_firme2'];
export const gesto = (l: 1 | -1, t: number, s = 0, k = 1, qual?: string): P => ({...so(LADOS, l), por: {id: qual ?? CONVERSA[s % 4], t: 1.4 + ((t + s * 1.3) % 6.4), k}});
/** mãos apoiadas no púlpito; uma delas sai para gesticular */
export const pulpito = (t: number, solta = 0, qual = 'f_firme'): P => ({E: [0.27, 0.205, 0.345], dE: [-0.12, -0.2, 0.97], pE: [0, -0.97, -0.2], fechaE: 0.45, D: [-0.27, 0.205, 0.345], dD: [0.12, -0.2, 0.97], pD: [0, -0.97, -0.2], fechaD: 0.45, pesoE: 1, pesoD: 1 - solta, por: {id: qual, t: 1.4 + (t % 6.4), k: solta}});
/** braço esticado para o lado, mão aberta mostrando */
export const aponta = (l: 1 | -1, k: number, alto = 0.42): P => { const W: Vec = mix([l * 0.25, -0.03, 0.09], [l * 0.6, alto, 0.2], k), d: Vec = mix([0, -0.95, 0.2], [l * 0.93, 0.06, 0.36], k), p: Vec = mix([-l, 0, 0.1], [l * -0.25, -0.35, 0.9], k); return l > 0 ? {E: W, dE: d, pE: p, fechaE: 0.12} : {D: W, dD: d, pD: p, fechaD: 0.12}; };
/** caixa de papelão nos dois braços (o objeto fica em (0, 0,16, 0,36) no espaço do tronco) */
export const CAIXA: P = {E: [0.205, 0.1, 0.3], D: [-0.205, 0.1, 0.3], dE: [-0.05, 0.05, 1], dD: [0.05, 0.05, 1], pE: [-1, 0, 0], pD: [1, 0, 0], fechaE: 0.12, fechaD: 0.12};
/** andando: d é a distância percorrida, em metros; o balanço dos braços e do quadril vem do passo capturado */
export const andar = (d: number, k = 1, leva = false, qual?: string): P => ({anda: d, passo: k, andar: qual, ...(leva ? CAIXA : LADOS)});
export const fala = (q: Marca, t: number): P => { const v = voz(q, t); return {boca: v, cabX: -0.03 * v}; };
export const veste = junta;
/** vira a cabeça para um ponto do mundo (corpo em x,z virado de gira) */
export const encara = (x: number, z: number, gira: number, alvo: [number, number], k = 1) => { let a = Math.atan2(alvo[0] - x, alvo[1] - z) - gira; a = Math.atan2(Math.sin(a), Math.cos(a)); return clamp(a, -1.15, 1.15) * k; };
