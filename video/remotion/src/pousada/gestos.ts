// Gestos: cada personagem tem os seus para falar e para escutar. Medidas do corpo de altura 1: para fora, altura a partir do chão, para a frente.
import {clamp, lerp, rampa, rnd, V3} from './obra';
/** dobra dos três dedos (base, ponta), do indicador (base, ponta), dedão atravessado, dedão aberto */
export type Forma = [number, number, number, number, number, number];
export const F: Record<string, Forma> = {aberta: [0.12, 0.16, 0.04, 0.1, 0.05, 0.1], solta: [0.42, 0.55, 0.26, 0.4, 0.3, 0], punho: [1.45, 1.6, 1.45, 1.6, 1, 0], aponta: [1.45, 1.6, 0.02, 0.05, 0.95, 0], segura: [1.15, 1.35, 1.1, 1.3, 0.85, 0], pinca: [0.75, 0.8, 0.85, 0.95, 0.9, 0], joia: [1.45, 1.6, 1.45, 1.6, 0, 0.55], arma: [1.45, 1.6, 0.02, 0.05, 0, 0.5], concha: [0.35, 0.5, 0.3, 0.45, 0.2, 0]};
/** p = punho; d = para onde os dedos apontam; n = para onde a palma olha; c = cotovelo aberto (0 colado, 1 para fora) */
export type Mao = {p: V3; d: V3; n: V3; f: Forma; c?: number};
export type Gesto = {R?: Mao; L?: Mao; /** corpo para a frente */ lean?: number; /** corpo para o lado */ lado?: number; /** joelho dobrado */ baixa?: number; /** ombro encolhido */ om?: number; /** cabeça: lado, cima, tombada */ cab?: V3};
const s = Math.sin, m = (p: V3, d: V3, n: V3, f: Forma, c?: number): Mao => ({p, d, n, f, c}), dois = (x: Mao) => ({R: x, L: x});
const DENTRO: V3 = [-1, 0, 0], PEITO: V3 = [0, 0, -1];
// mãos de descanso, que se repetem em vários gestos
const quadril = () => m([0.3, 1.13, 0.03], [-0.6, -0.35, 0.7], [-1, 0, -0.35], F.solta, 1), apoio = (v = 0) => m([0.25, 1.17 + 0.03 * v, 0.29], [-0.35, 0.12, 0.93], [-0.75, 0.65, 0], F.concha, 0.25), bolso = () => m([0.25, 1.03, 0.1], [-0.12, -0.9, 0.4], DENTRO, F.solta, 0.45), braco = () => m([0.02, 1.24, 0.24], [-0.95, 0.12, 0.05], [0, 0.3, -1], F.solta, 0.35);
/** u = segundos desde que o gesto começou; v = força da voz agora (0 a 1), que dá a batida da mão */
export const G: Record<string, (u: number, v: number) => Gesto> = {
  /** sem mão marcada: os braços são os do clipe (corrida) */ livre: () => ({}),
  solto: (u) => ({...dois(m([0.3, 1.05, 0.07 + 0.01 * s(u * 1.1)], [-0.04, -0.93, 0.36], DENTRO, F.solta, 0.2))}),
  explica: (u, v) => ({R: m([0.31, 1.27 + 0.08 * v, 0.36], [0.1, 0.2 + 0.4 * v, 0.95], [-0.45, 0.88, 0.1], F.aberta), L: apoio(v), lean: 0.03 * v}),
  conta: (u, v) => ({R: m([0.18, 1.34 + 0.05 * v, 0.34], [-0.45, 0.1 - 0.2 * v, 0.88], [-0.3, -0.92, 0], F.pinca), L: m([0.14, 1.2, 0.3], [-0.6, 0.15, 0.78], [-0.2, 0.96, 0], F.aberta), lean: 0.04}),
  dedo: (u, v) => ({R: m([0.37, 1.42 + 0.06 * v, 0.27], [-0.04, 0.97, 0.12 + 0.3 * v], [-0.5, 0, 0.86], F.aponta, 0.35), L: quadril(), lean: 0.05, cab: [0, 0.08, 0.07]}),
  testa: (u) => ({R: m([0.42, 1.93, 0.1], [-0.72, 0.68, 0.06], [0.1, -0.1, 1], F.solta, 1), L: m([0.42, 1.3, 0.22], [0.6, 0.1, 0.75], [0, 0.95, 0.2], F.aberta, 0.4), lean: -0.11, cab: [0.2, 0.26 + 0.02 * s(u * 2), 0.18]}),
  peito: (u, v) => ({R: m([0.1, 1.37, 0.23], [-0.9, 0.4, 0.05], PEITO, F.aberta, 0.35), L: m([0.36, 1.26 + 0.06 * v, 0.28], [0.35, 0.2, 0.9], [-0.2, 0.95, 0], F.aberta), lean: 0.04 + 0.03 * v, cab: [0, 0.12, -0.13]}),
  abre: (u, v) => ({...dois(m([0.43, 1.33 + 0.1 * v, 0.27], [0.6, 0.35 + 0.3 * v, 0.68], [-0.1, 0.85, 0.45], F.aberta, 0.4)), lean: -0.05, cab: [0, 0.12, 0]}),
  lapela: () => ({...dois(m([0.17, 1.34, 0.21], [-0.45, 0.85, 0.05], PEITO, F.segura, 0.55)), lean: -0.05, cab: [0, 0.1, 0]}),
  costas: (u) => ({...dois(m([0.09, 1.1, -0.22], [-0.8, -0.45, -0.1], [0, -0.1, -1], F.solta, 0.6)), lean: -0.04, baixa: 0.012 + 0.012 * s(u * 2), cab: [0, 0.1, 0]}),
  barriga: (u, v) => ({...dois(m([0.13, 1.14 + 0.02 * v, 0.24], [-0.93, -0.12, 0.2], PEITO, F.aberta, 0.55)), lean: -0.05}),
  calma: (u, v) => ({...dois(m([0.27, 1.34 - 0.09 * v, 0.42], [-0.05, 0.3 - 0.15 * v, 0.95], [0, -0.85, 0.5], F.aberta, 0.35)), lean: 0.02, cab: [0.08 * s(u * 3), 0, 0]}),
  suor: (u) => ({R: m([0.4, 1.9, 0.12 - 0.03 * s(u * 2.5)], [-0.6, 0.78, 0.05], [-0.3, 0, -0.95], F.solta, 0.9), L: bolso(), lean: -0.04, cab: [0, 0.08, 0.1]}),
  cintura: () => ({R: quadril(), L: quadril(), lado: 0.04, cab: [0, 0.04, -0.1]}),
  mao_quadril: () => ({L: quadril(), lado: -0.05, cab: [0, 0.03, 0.1]}),
  continencia: () => ({R: m([0.43, 1.86, 0.12], [-0.62, 0.78, 0.04], [-0.3, -0.45, 0.85], F.aberta, 1), L: bolso(), lean: -0.04, cab: [0, 0.08, 0]}),
  pistola: (u, v) => ({...dois(m([0.23, 1.28 + 0.07 * v, 0.4], [0.05, 0.12 + 0.45 * v, 0.95], DENTRO, F.arma, 0.3)), lean: 0.07, lado: -0.04}),
  anota: (u) => ({R: m([0.09 + 0.025 * s(u * 6), 1.31 - 0.01 * s(u * 1.3), 0.3], [-0.45, -0.3, 0.84], [-0.5, -0.85, 0], F.pinca, 0.35), L: m([0.16, 1.2, 0.27], [-0.75, 0.05, 0.66], [0, 1, 0], F.aberta, 0.2), lean: 0.04, cab: [0, -0.24, 0]}),
  boceja: (u) => ({...dois(m([0.44, 1.8 + 0.03 * s(u * 1.6), 0.02], [-0.1, 0.95, -0.25], [-0.2, 0, 1], F.punho, 1)), lean: -0.1, cab: [0, 0.24, 0.12]}),
  ombros: (u, v) => ({...dois(m([0.41, 1.3 + 0.03 * v, 0.26], [0.75, 0.12, 0.62], [0, 0.98, 0.12], F.aberta, 0.15)), om: 1, lado: 0.04, cab: [0, 0.04, 0.2]}),
  coca: (u) => ({R: m([0.42, 1.93 + 0.012 * s(u * 9), -0.02], [-0.55, 0.83 + 0.05 * s(u * 9), 0], [-0.8, -0.55, 0], F.concha, 1), L: bolso(), lado: -0.03, cab: [-0.08, 0.04, -0.18]}),
  chapeu: (u) => ({R: m([0.43, 1.92, 0.08], [-0.45, 0.88, 0.05], [-0.8, -0.45, 0.2], F.pinca, 1), L: quadril(), lean: 0.07 + 0.02 * s(u * 2), cab: [0, -0.1, 0.1]}),
  floreio: (u, v) => ({R: m([0.43 + 0.05 * s(u * 2.2), 1.36 + 0.09 * Math.cos(u * 2.2), 0.36], [0.55, 0.3 + 0.25 * s(u * 2.2), 0.78], [-0.1, 0.95, 0.2], F.aberta, 0.4), L: quadril(), lean: 0.05 + 0.03 * v, lado: 0.04, cab: [0, 0.07, 0.1]}),
  truque: (u) => ({R: m([0.36, 1.33, 0.34], [-0.1, 0.92, 0.38], [-0.35, -0.2, 0.9], [0.6, 0.7 + 0.2 * s(u * 8), 0.7 + 0.15 * s(u * 8), 0.8, 0.9, 0], 0.3), L: apoio(), cab: [0.08, 0.06, -0.08]}),
  xale: () => ({...dois(m([0.12, 1.34, 0.23], [-0.55, 0.8, 0.05], PEITO, F.segura, 0.4)), lean: 0.04, cab: [0, 0.08, 0.13]}),
  tsc: (u) => ({R: m([0.35, 1.4, 0.32], [0.28 * s(u * 6), 0.97, 0.1], [0, -0.1, 1], F.aponta, 0.3), L: quadril(), lean: 0.06, cab: [0.1 * s(u * 6), 0, 0]}),
  bochechas: (u) => ({...dois(m([0.09, 1.37, 0.27], [-0.18, 0.92, 0.3], DENTRO, F.aberta, 0.5)), lado: 0.05 * s(u * 2.4), cab: [0, 0.08, 0.12 * s(u * 2.4)]}),
  nuca: (u) => ({R: m([0.35, 1.8, -0.13], [-0.8, 0.35 + 0.05 * s(u * 5), -0.45], [-0.35, 0, 0.93], F.concha, 1), L: bolso(), lado: -0.04, cab: [0.18 + 0.04 * s(u * 2.5), -0.1, -0.1]}),
  cachecol: () => ({...dois(m([0.12, 1.38, 0.21], [-0.35, 0.9, 0], PEITO, F.segura, 0.35)), lean: -0.03, baixa: 0.02, cab: [0, -0.06, 0]}),
  polegar: () => ({R: m([0.32, 1.32, 0.38], [-0.3, 0.1, 0.95], DENTRO, F.joia, 0.35), L: bolso(), lado: -0.05, cab: [0, 0.05, 0.1]}),
  cruza: () => ({R: m([0.0, 1.31, 0.25], [-0.97, 0.22, -0.05], [0, -0.1, -1], F.solta, 0.55), L: m([0.02, 1.24, 0.2], [-0.95, 0.1, 0.1], [0, 0.1, -1], F.solta, 0.55), lean: -0.04, cab: [0, 0.02, 0.07]}),
  queixo: () => ({R: m([0.13, 1.45, 0.27], [-0.25, 0.95, 0.05], PEITO, F.concha, 0.15), L: m([-0.02, 1.2, 0.24], [-0.95, 0.12, 0.1], [0, 0.9, -0.4], F.solta, 0.3), cab: [0.04, -0.02, 0.1]}),
  tempora: (u) => ({R: m([0.42, 1.8, 0.09], [-0.5, 0.86, 0.02 * s(u * 5)], [-0.75, -0.45, 0], F.aponta, 0.8), L: braco(), cab: [0, 0.12, -0.1]}),
  esconde: () => ({...dois(m([0.12, 1.13, 0.27], [-0.94, 0.05, 0.12], PEITO, F.aberta, 0.35)), lean: 0.07, baixa: 0.03, cab: [0, -0.04, 0]}),
  olhos: (u) => ({...dois(m([0.23, 1.5 + 0.012 * s(u * 6), 0.27], [-0.35, 0.93, 0.02], [-0.3, 0, -0.95], F.punho, 0.35)), lean: 0.08, baixa: 0.03 + 0.01 * s(u * 6), cab: [0, -0.14, 0]}),
  susto: (u) => ({...dois(m([0.43, 1.52 + 0.006 * s(u * 22), 0.24], [0.2, 0.96, 0.05], [-0.1, 0, 1], F.aberta, 0.35)), om: 0.6, lean: -0.15, baixa: 0.04, cab: [0, 0.05, 0]}),
  punhos: (u, v) => ({...dois(m([0.34, 1.1 + 0.04 * v, 0.14], [-0.05, -0.62, 0.78], DENTRO, F.punho, 0.55)), om: 0.4, lean: 0.13, cab: [0.03 * s(u * 5), -0.03, 0]}),
  briga: (u, v) => ({R: m([0.31, 1.46 + 0.05 * s(u * 7), 0.34], [-0.1, 0.96, 0.15 + 0.12 * s(u * 7)], [-0.5, 0, -0.85], F.punho, 0.3), L: m([0.34, 1.1, 0.12], [-0.05, -0.6, 0.8], DENTRO, F.punho, 0.55), lean: 0.16 + 0.04 * v, cab: [0.05 * s(u * 5), 0, 0]}),
  palmas: (u) => { const a = Math.abs(s(u * 7)); return {...dois(m([0.07 + 0.12 * a, 1.36, 0.33], [-0.1, 0.72, 0.68], DENTRO, F.aberta, 0.35)), baixa: 0.015 * a, cab: [0, 0.08, 0]}; },
  triste: () => ({...dois(m([0.24, 1.02, 0.08], [-0.05, -0.97, 0.2], DENTRO, F.solta, 0.05)), lean: 0.1, baixa: 0.02, cab: [0, -0.3, 0.05]}),
  /** pendurado pela gola, nadando no ar */ preso: (u) => ({R: m([0.4, 1.36 + 0.17 * s(u * 10), 0.36 + 0.06 * Math.cos(u * 10)], [0.12, 0.25 + 0.55 * s(u * 10), 0.85], [-0.1, -0.95, 0.2], F.aberta, 0.55), L: m([0.4, 1.36 - 0.17 * s(u * 10), 0.36 - 0.06 * Math.cos(u * 10)], [0.12, 0.25 - 0.55 * s(u * 10), 0.85], [-0.1, -0.95, 0.2], F.aberta, 0.55), cab: [0.16 * s(u * 5), 0.06, 0.05 * s(u * 5)]}),
  segurando: () => ({L: quadril(), lean: -0.07, cab: [0, 0.05, 0.08]}),
  alavanca: (u) => { const k = rampa(u, 0.35, 0.6); return {R: m([0.36, lerp(1.86, 1.38, k), 0.46], [-0.05, lerp(0.7, 0.1, k), 0.9], [0, lerp(0.2, -0.9, k), 0.6], F.segura, 0.3), L: apoio(), lean: 0.08, baixa: 0.04 * k}; },
  embala: (u) => ({R: m([0.0, 1.22, 0.29], [-0.92, 0.15, 0.2], [0, 0.85, -0.5], F.concha, 0.3), L: m([0.0, 1.3, 0.29], [-0.92, 0.15, 0.2], [0, 0.6, -0.8], F.concha, 0.3), lado: 0.07 * s(u * 2.4), cab: [0, -0.2, 0.15 * s(u * 2.4)]}),
  sorrateiro: (u) => ({R: m([0.2, 1.38 + 0.04 * s(u * 4.5), 0.36], [-0.05, -0.55, 0.83], [0, -0.8, -0.55], F.concha, 0.25), L: m([0.2, 1.38 - 0.04 * s(u * 4.5), 0.36], [-0.05, -0.55, 0.83], [0, -0.8, -0.55], F.concha, 0.25)}),
  apavorado: (u) => ({R: m([0.5, 1.76 + 0.06 * s(u * 10), 0.12], [0.3, 0.94, 0.1], [-0.2, 0, 1], F.aberta, 0.9), L: m([0.5, 1.76 - 0.06 * s(u * 10), 0.12], [0.3, 0.94, 0.1], [-0.2, 0, 1], F.aberta, 0.9)}),
  tateia: (u) => ({R: m([0.22 + 0.07 * s(u * 3.4), 1.42, 0.5], [0, 0.6, 0.8], [0, -0.55, 0.83], F.aberta, 0.35), L: m([0.22 + 0.07 * s(u * 3.4 + 2), 1.38, 0.5], [0, 0.6, 0.8], [0, -0.55, 0.83], F.aberta, 0.35)}),
  /** duas mãos no chapéu, para tirar */ tira: (u) => ({...dois(m([0.33, 1.84 + 0.05 * rampa(u, 0.25, 0.45), 0.1], [-0.12, 0.95, 0.2], [-1, 0, 0], F.segura, 0.9)), lean: 0.03, cab: [0, 0.04, 0]}),
  /** duas mãos para a frente e para cima, pondo o chapéu no outro */ poe: () => ({...dois(m([0.25, 1.78, 0.42], [-0.08, 0.72, 0.68], [-0.9, -0.35, 0], F.aberta, 0.6)), lean: 0.12, cab: [0, 0.14, 0]}),
  abraca: (u) => ({...dois(m([0.27, 1.27 + 0.01 * s(u * 3), 0.46], [-0.7, 0.05, 0.7], [-0.75, 0, -0.65], F.concha, 0.5)), lean: 0.1, cab: [0.05, 0.02, 0.16]}),
  escudo: (u) => ({...dois(m([0.66, 1.42 + 0.012 * s(u * 9), 0.08], [0.95, 0.28, 0.12], [0, 0, 1], F.aberta, 0.35)), lean: -0.02, baixa: 0.03, om: 0.25, cab: [0, 0.03, 0]}),
  parou: () => ({R: m([0.34, 1.5, 0.3], [0.05, 0.95, 0.2], [0, 0.05, 1], F.aberta, 0.4), L: m([0.33, 1.2, 0.24], [0.2, 0.35, 0.9], [-0.2, 0.9, 0], F.aberta, 0.3), lean: -0.12, baixa: 0.04, om: 0.8, cab: [0, 0.04, 0]}),
  /** braço esticado, dedo na cara de alguém */ acusa: (u) => { const j = Math.max(0, s(u * 4.4)) ** 3; return {R: m([0.13, 1.5 + 0.06 * j, 0.64 + 0.08 * j], [-0.03, 0.05 + 0.12 * j, 1], [0, -1, 0], F.aponta, 0.4), L: quadril(), lean: 0.05 + 0.08 * j, cab: [0.05 * s(u * 2.2), 0.02 - 0.05 * j, 0.05]}; },
  /** tchauzinho com a mão do lado do rosto */ tchau: (u) => ({R: m([0.5 + 0.03 * s(u * 8), 1.6, 0.24], [0.42 * s(u * 8), 0.93, 0.08], [0, 0, 1], F.aberta, 0.45), L: quadril(), lado: -0.04, cab: [0, 0.05, 0.09 * s(u * 4)]}),
  assobia: (u) => ({...dois(bolso()), lean: -0.06, lado: 0.04 * s(u * 3), cab: [0, 0.18, 0.09 * s(u * 3)]}),
};
const FALA: Record<string, string[]> = {sonnet: ['abre', 'peito', 'explica', 'conta'], glm: ['dedo', 'explica', 'lapela', 'conta'], mimo: ['calma', 'barriga', 'explica', 'abre'], haiku: ['pistola', 'explica', 'mao_quadril', 'conta'], luna: ['ombros', 'explica', 'abre', 'peito'], deepseek: ['floreio', 'truque', 'abre', 'conta'], gemma: ['tsc', 'xale', 'explica', 'bochechas'], qwen: ['explica', 'polegar', 'cachecol', 'ombros'], dono: ['barriga', 'explica', 'dedo'], vulto: ['solto']};
const OUVE: Record<string, string[]> = {sonnet: ['cintura', 'cruza', 'mao_quadril', 'solto'], glm: ['queixo', 'solto', 'lapela', 'cintura'], mimo: ['barriga', 'solto', 'mao_quadril', 'cintura'], haiku: ['cintura', 'solto', 'mao_quadril', 'cruza'], luna: ['solto', 'cruza', 'solto', 'boceja'], deepseek: ['mao_quadril', 'cruza', 'solto', 'queixo'], gemma: ['xale', 'bochechas', 'cintura', 'solto'], qwen: ['cachecol', 'solto', 'cruza', 'solto'], dono: ['barriga', 'solto', 'cintura'], vulto: ['solto']};
const HUMOR: Record<string, string> = {surpresa: 'susto', medo: 'susto', brava: 'punhos', chora: 'olhos', triste: 'triste', culpa: 'nuca', feliz: 'palmas'}; const PENSA = ['queixo', 'tempora', 'cruza'], PENSA_L = ['queixo', 'tempora', 'mao_quadril'];
export type Estado = {q: string; /** relógio do filme, para o mesmo boneco não repetir a pose em toda cena */ T: number; t: number; fala?: {t: number; d: number; pensa?: boolean; n: number; env?: string}; humor?: {t: number; c: string}; ordem?: {t: number; n: string}; bojo?: boolean; quieto?: boolean; /** mão direita com objeto: quem gesticula é a esquerda */ cheia?: boolean};
/** a pose muda nas pausas da voz, nunca no meio de uma palavra: segundos em que cada gesto da fala começa */
const guarda = new Map<string, number[]>(); const trocas = (d: number, env: string | undefined, pensa?: boolean): number[] => {
  const k = `${d}|${pensa ? 1 : 0}|${env ?? ''}`; let r = guarda.get(k); if (r) return r; r = [0]; const bom = pensa ? 3.4 : 2.6, som = (x: number) => { if (!env) return 0; let a = 0; for (let i = -2; i <= 2; i++) a += Number(env[Math.round(x * 20) + i] ?? 0); return a / 45; };
  for (;;) { const c = r[r.length - 1]; if (c + bom > d - 0.8) break; let me = c + bom, mn = 9; for (let x = c + bom - 0.8; x <= c + bom + 0.8; x += 0.05) { const v = som(x) + 0.12 * Math.abs(x - c - bom); if (v < mn) { mn = v; me = x; } } r.push(me); } guarda.set(k, r); return r;
};
/** gesto da hora e quando ele começou */
export const qual = (e: Estado): {n: string; t: number} => {
  if (e.ordem) return e.ordem; const h = e.q.charCodeAt(0) + e.q.length * 3;
  if (e.fala) { const T = trocas(e.fala.d, e.fala.env, e.fala.pensa); let k = 0; while (k < T.length - 1 && e.t - e.fala.t >= T[k + 1]) k++; const L = e.fala.pensa ? (e.q === 'mimo' ? PENSA_L : PENSA) : FALA[e.q] ?? FALA.vulto; return {n: L[(h + e.fala.n + k) % L.length] + (e.cheia || (h + e.fala.n + k * 2) % 3 === 0 ? '~' : ''), t: e.fala.t + T[k]}; }
  if (e.humor && HUMOR[e.humor.c] && e.t - e.humor.t < 2.1) return {n: HUMOR[e.humor.c], t: e.humor.t};
  const P = 4.4 + 1.8 * rnd(h), f = 5 * rnd(h + 5), k = Math.floor((e.T + f) / P), t = k * P - f - (e.T - e.t); if (e.quieto) return {n: 'solto', t}; if (e.bojo && k % 2) return {n: 'esconde', t}; const L = OUVE[e.q] ?? OUVE.vulto; return {n: L[(h + k + Math.floor(3 * rnd(k + h))) % L.length] + (rnd(k * 1.3 + h) < 0.4 ? '~' : ''), t};
};
export type MaoP = Mao & {k: number; c: number}; export type Postura = {/** gestos que estão se misturando agora (para medir) */ nomes: string; R: MaoP; L: MaoP; lean: number; lado: number; baixa: number; om: number; cab: V3};
const PENDE = m([0.3, 1.05, 0.07], [-0.04, -0.93, 0.36], DENTRO, F.solta, 0.2), JANELA = 0.6, LONGA = 1.0, ATRASO = 0.07;
/** gestos com mão atrás do corpo (a volta é maior, então a troca é mais demorada) e com braço cruzado na frente (na troca o braço abre antes, para um não atravessar o outro) */
const ATRAS = new Set(Object.keys(G).filter((n) => { const x = G[n](0, 0); return [x.R, x.L].some((y) => y && y.p[2] < -0.1); })), CRUZADO = new Set(Object.keys(G).filter((n) => { const x = G[n](0, 0); return [x.R, x.L].some((y) => y && y.p[0] < 0.08 && y.p[2] > 0.05); })), puro = (n: string) => (n.endsWith('~') ? n.slice(0, -1) : n);
/** empurra a mão para fora da cabeça e do tronco; na frente do corpo ela para embaixo do queixo */
const livra = (x: MaoP) => {
  const p = x.p, na = Math.max(0, 0.27 - Math.abs(p[0] + x.d[0] * 0.1)) / 0.27, teto = 1.64 - 0.2 * Math.max(0, x.d[1]); if (na > 0) p[1] = Math.min(p[1], lerp(2.3, teto, rampa(na, 0, 0.3) * rampa(p[2], 0.04, 0.16)));
  for (const a of [0, 0.12, 0.22]) { const q = [p[0] + x.d[0] * a, p[1] + x.d[1] * a - 1.96, p[2] + x.d[2] * a - 0.03], r = Math.hypot(q[0] / 0.3, q[1] / 0.36, q[2] / 0.31); if (r < 1 && r > 0.01) { p[0] += (Math.sign(q[0] || 1) * (1 - r)) * 0.3; } }
  if (p[1] > 0.95 && p[1] < 1.58) { const r = Math.hypot(p[0] / 0.23, p[2] / 0.18); if (r < 1) { const e = r < 0.05 ? [1, 0] : [p[0] / 0.23 / r, p[2] / 0.18 / r]; p[0] += e[0] * 0.23 * (1 - r); p[2] += e[1] * 0.18 * (1 - r); } }
};
/** mistura os gestos de quase meio segundo: a mão acelera, faz um arco e freia; os dedos chegam um tiquinho depois do punho */
export const postura = (de: (t: number) => Estado, t: number, v = 0): Postura => {
  // as últimas trocas de gesto, da mais velha para a mais nova, com o instante exato em que cada gesto entrou; cada troca tem a sua duração
  const HOR = LONGA + ATRASO, igual = (x: {n: string; t: number}, y: {n: string; t: number}) => x.n === y.n && Math.abs(x.t - y.t) < 1e-3, peso = (u: number) => { const x = clamp(u); return x - Math.sin(2 * Math.PI * x) / (2 * Math.PI); };
  const L: {n: string; t: number; em: number; a: number; b: number}[] = []; let at = qual(de(t)), x0 = 0; for (let x = 0.04; x <= HOR + 1e-6; x += 0.04) { const g = qual(de(t - x)); if (igual(g, at)) { x0 = x; continue; } let p = x0, q = x; for (let i = 0; i < 10; i++) { const m = (p + q) / 2; if (igual(qual(de(t - m)), at)) p = m; else q = m; } L.unshift({...at, em: t - (p + q) / 2, a: 0, b: 0}); at = g; x0 = x; } L.unshift({...at, em: -1e9, a: 1, b: 1}); for (let i = L.length - 2; i > 0; i--) if (L[i + 1].em - L[i].em < 0.06) L.splice(i, 1);
  for (let i = 1; i < L.length; i++) { const D = ATRAS.has(puro(L[i].n)) || ATRAS.has(puro(L[i - 1].n)) ? LONGA : JANELA, a = peso((t - L[i].em) / D), b = peso((t - L[i].em - ATRASO) / D); for (let k = 0; k < i; k++) { L[k].a *= 1 - a; L[k].b *= 1 - b; } L[i].a = a; L[i].b = b; }
  const lista = L, ta = 1, tb = 1, quem = de(t).q, fase = quem.charCodeAt(0) * 0.7 + quem.length * 1.3; let abre = 0.03;
  const vazia = (): MaoP => ({p: [0, 0, 0], d: [0, 0, 0], n: [0, 0, 0], f: [0, 0, 0, 0, 0, 0], c: 0, k: 0}); const r: Postura = {nomes: '', R: vazia(), L: vazia(), lean: 0, lado: 0, baixa: 0, om: 0, cab: [0, 0, 0]}, kb = {R: 0, L: 0}; let mx = 0;
  for (const c of lista) { const w = c.a / ta, w2 = c.b / tb, vira = c.n.endsWith('~'), f = G[vira ? c.n.slice(0, -1) : c.n]; if (!f) throw new Error(`gesto que não existe: ${c.n}`); const x0 = f(t - c.t + (puro(c.n) === 'acusa' ? fase : 0), v), x: Gesto = vira ? {...x0, R: x0.L, L: x0.R, lado: -(x0.lado ?? 0), cab: x0.cab ? [-x0.cab[0], x0.cab[1], -x0.cab[2]] : undefined} : x0; mx = Math.max(mx, w); if (CRUZADO.has(puro(c.n))) abre = Math.max(abre, 0.03 + 0.1 * Math.min(1, 4 * w)); if (w > 0.001) r.nomes += `${c.n}:${w.toFixed(2)} `; r.lean += w * (x.lean ?? 0); r.lado += w * (x.lado ?? 0); r.baixa += w * (x.baixa ?? 0); r.om += w * (x.om ?? 0); for (let e = 0; e < 3; e++) r.cab[e] += w * (x.cab?.[e] ?? 0); for (const l of ['R', 'L'] as const) { const y = x[l] ?? (c.n === 'livre' ? undefined : PENDE), z = r[l]; if (!y) continue; z.k += w; kb[l] += w2; z.c += w * (y.c ?? 0.3); const cil = [Math.atan2(y.p[2], y.p[0]), y.p[1], Math.hypot(y.p[0], y.p[2])]; for (let e = 0; e < 3; e++) { z.p[e] += w * cil[e]; z.d[e] += w2 * y.d[e]; z.n[e] += w2 * y.n[e]; } for (let e = 0; e < 6; e++) z.f[e] += w2 * y.f[e]; } }
  const arco = 4 * mx * (1 - mx); for (const l of ['R', 'L'] as const) { const z = r[l], k = z.k || 1, j = kb[l] || 1; if (z.k < 1e-4 || kb[l] < 1e-4) { z.k = 0; z.d = [0, -1, 0]; z.n = [-1, 0, 0]; z.f = [...F.solta]; continue; } z.c /= k; for (let e = 0; e < 3; e++) { z.p[e] /= k; z.d[e] /= j; z.n[e] /= j; } for (let e = 0; e < 6; e++) z.f[e] /= j; z.p = [Math.cos(z.p[0]) * z.p[2] + 0.008 * Math.sin(t * 0.9 + (l === 'R' ? 1 : 2.6)), z.p[1] + 0.012 * Math.sin(t * 1.9 + (l === 'R' ? 0 : 0.7)), Math.sin(z.p[0]) * z.p[2]]; const dl = Math.hypot(...z.d); if (dl < 0.2) z.d = [0, 0.3, 0.95]; else z.d = z.d.map((q, e) => q / dl + 0.05 * Math.sin(t * (1.2 + 0.3 * e) + e * 2)) as V3; { const w = Math.abs(Math.atan2(z.p[2], z.p[0])), k = clamp(1.25 - w) * rampa(0.4 - Math.hypot(z.p[0], z.p[2]), 0, 0.08) * rampa(-z.d[0], 0.45, 0.85); if (k > 0) { const q: V3 = [lerp(z.d[0], -0.04, k), lerp(z.d[1], -0.9, k), lerp(z.d[2], 0.42, k)], n = Math.hypot(...q) || 1; z.d = [q[0] / n, q[1] / n, q[2] / n]; z.n = [lerp(z.n[0], -1, k), lerp(z.n[1], 0, k), lerp(z.n[2], 0, k)]; } } z.p[0] += abre * clamp(arco); z.p[2] += 0.04 * clamp(arco) * rampa(z.p[2], 0, 0.12); livra(z); }
  return r;
};
