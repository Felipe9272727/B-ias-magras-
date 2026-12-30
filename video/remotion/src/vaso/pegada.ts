// Como a mão segura cada coisa. A palma é o lado -z da mão, os dedos apontam para -y e o polegar fica do lado de dentro do corpo.
export type Pegada = {
  /** cabo: punho em volta de um cilindro, polegar para cima · pinca: polegar na frente, dedos atrás · palma: encostado na palma */
  tipo: 'cabo' | 'pinca' | 'palma';
  /** raio do cabo, ou meia espessura do que encosta na palma (já na escala do filme) */
  raio: number;
  /** tamanho do objeto */
  e: number;
  /** pinça: do ponto onde os dedos apertam até o meio do objeto */
  h?: number;
  /** cabo: quanto o meio do objeto sobe acima do punho */
  sobe?: number;
  /** gira o objeto no próprio plano */
  gira?: number;
  /** cabo: fica em pé no mundo, não importa o que o braço faça */
  empe?: boolean;
  /** cabo: de ponta-cabeça (o esfregão com a bola para cima) · palma: o lado de cima do objeto fica para fora da mão */
  vira?: boolean;
};
export const PEGADA: Record<string, Pegada> = {
  cabo: {tipo: 'cabo', raio: 0.018, e: 1},
  suco: {tipo: 'cabo', raio: 0.066, e: 1.6, sobe: 0.075, empe: true},
  esfregao: {tipo: 'cabo', raio: 0.021, e: 1.2, sobe: 0.15, empe: true, vira: true},
  biscoito: {tipo: 'pinca', raio: 0.01, e: 1.25, h: 0.066},
  caco: {tipo: 'pinca', raio: 0.01, e: 1.12, h: 0.05, gira: 0.2},
  /** o mesmo caco na mão da mãe, já virado do jeito que ele encaixa no vaso de cabeça para baixo */
  cacoMae: {tipo: 'pinca', raio: 0.01, e: 1.12, h: 0.05, gira: Math.PI + 0.11},
  etiqueta: {tipo: 'pinca', raio: 0.004, e: 1.45, h: 0.095},
  prato: {tipo: 'pinca', raio: 0.01, e: 1, h: 0.098},
  esponja: {tipo: 'palma', raio: 0.03, e: 1.1},
  pano: {tipo: 'palma', raio: 0.03, e: 1},
  panoBola: {tipo: 'palma', raio: 0.03, e: 1.1},
  punhado: {tipo: 'palma', raio: 0.045, e: 1, vira: true},
};
/** a mãe é grande e a caçula é pequena: o objeto fica do mesmo tamanho na mão de qualquer um */
const guardada: Record<string, Pegada> = {}; export const pegadaDe = (nome: string | null | undefined, escala = 1): Pegada | null => { const p = nome ? PEGADA[nome] : undefined; if (!p) return null; const k = escala > 1.3 ? 0.66 : escala < 0.8 ? 1.2 : 1; if (k === 1) return p; return (guardada[`${nome}|${k}`] ??= {...p, e: p.e * k, raio: p.raio * k, h: p.h === undefined ? undefined : p.h * k, sobe: p.sobe === undefined ? undefined : p.sobe * k}); };
/** inclinação do que está na pinça: acompanha a curva dos dedos */
export const PINCA = 0.4;
/** onde fica o meio do objeto, a partir do punho: [ao longo dos dedos, para fora da palma]; S = 1.5 na luva do goleiro */
export const centroPega = (g: Pegada, S = 1): [number, number] => (g.tipo === 'cabo' ? [0.05 * S, 0.034 * S + g.raio] : g.tipo === 'pinca' ? [0.045 * S + (g.h ?? 0.06) * Math.cos(PINCA), 0.034 * S + (g.h ?? 0.06) * Math.sin(PINCA)] : [0.05 * S, 0.043 * S + g.raio]);
