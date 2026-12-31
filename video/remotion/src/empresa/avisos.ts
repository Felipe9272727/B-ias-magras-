// As placas que contam a piada no fundo: cada uma no seu lugar e só na época dela.
import * as THREE from 'three';
import {cil, malha, Marca, mat, Vec} from './base';
import {LOJA} from './locais';
import {Estilo, placa} from './placas';
import {marca} from './tempo';
export type Lugares = Record<'sala' | 'av' | 'coz' | 'gar' | 'pal' | 'rua', THREE.Object3D>;
type Aviso = {o: THREE.Object3D; vale: (t: number, q?: Marca) => boolean; onde: keyof Lugares};
export const montaAvisos = (L: Lugares) => {
  const lista: Aviso[] = [], PI = Math.PI;
  const poe = (onde: keyof Lugares, vale: Aviso['vale'], estilo: Estilo, linhas: string[], [largura, altura]: [number, number], pos: Vec, rot: Vec = [0, 0, 0], q?: Marca, destaque = 0) => { const o = placa(estilo, linhas, {largura, altura, q, destaque}); o.position.set(...pos); o.rotation.set(...rot); L[onde].add(o); lista.push({o, vale, onde}); return o; };
  /** lona que mostra a arte com brilho próprio: perto de um refletor o branco viraria um clarão */
  const foraDaLuz = (o: THREE.Object3D, brilho: number) => { const m = (o.children[0] as THREE.Mesh).material as THREE.MeshStandardMaterial; m.color.setScalar(0.035); m.emissive.set('#ffffff'); m.emissiveMap = m.map; m.emissiveIntensity = brilho; for (const c of o.children.slice(1)) { const k = c as THREE.Mesh; k.material = (k.material as THREE.MeshStandardMaterial).clone(); (k.material as THREE.MeshStandardMaterial).color.multiplyScalar(0.3); } };
  const entre = (a: string, b: string) => { const x = marca(a), y = marca(b); return (t: number) => t >= x && t < y; };
  const roubos = [marca('ultimo.ini') + 1.66, marca('ultimo.ini') + 3.78], voltas = [[marca('maquina.lembraA'), marca('maquina.adota')], [marca('final.assinatura'), marca('final.limpa')]], lembrando = (t: number) => (t >= roubos[0] && t < roubos[1]) || voltas.some(([x, y]) => t >= x && t < y), agora = (f: (t: number) => boolean) => (t: number) => f(t) && !lembrando(t);
  // sala da Neon: os valores da empresa, em cima do tambor que queima as provas
  const volta = [marca('paz.lembra') - 0.2, marca('paz.plano') + 0.1], fogo = (t: number) => t < marca('calcada.ini') || (t > volta[0] && t < volta[1]) || (t >= marca('policia.neon') && t < marca('maquina.ini'));
  poe('sala', fogo, 'quadro', ['NOSSOS VALORES:', 'ÉTICA E', 'TRANSPARÊNCIA'], [1.8, 1.05], [4.19, 2.14, -1.85], [0, -PI / 2, 0], 'neon', 2);
  // a vaga que a Opus anuncia no mês 3 continua na parede no ano 10, quando a funcionária pede sociedade
  poe('rua', entre('fiscal.primeira', 'corrida.ini'), 'papelao', ['CONTRATA-SE:', 'GENTE COM', 'VISÃO DE DONO'], [0.62, 0.46], [-3.92, 1.32, 1.42], [0, 0.12, 0.03], 'opus', 0);
  poe('sala', entre('pedido.ini', 'final.ini'), 'papel', ['CONTRATA-SE:', 'GENTE COM', 'VISÃO DE DONO'], [0.88, 0.58], [-1.55, 1.62, 4.462], [0, PI, 0], 'opus', 0);
  // avenida: quem rouba equipe anuncia na vitrine
  poe('av', entre('mao.rouba', 'socio.ini'), 'papelao', ['CONTRATA-SE:', 'GENTE JÁ TREINADA', 'PELA CONCORRÊNCIA'], [1.12, 0.8], [LOJA.astra + 1.23, 1.72, 0.05], [0, 0, 0.02], 'astra', 0);
  for (const [q, x, g] of [['opus', LOJA.opus + 1.23, -0.02], ['astra', LOJA.astra - 1.23, 0.015]] as [Marca, number, number][]) poe('av', agora(entre('ultimo.ini', 'pedido.ini')), 'papelao', ['PRECISA-SE', 'DE GENTE DA', 'LOJA DO LADO'], [1.2, 0.62], [x, 2.06, 0.05], [0, 0, g], q, 0);
  poe('av', agora((t) => t >= marca('faliu.luzes')), 'faixa', ['FECHADO PRA BALANÇO', 'DEIXE OS BOLETOS NA PORTA'], [3.3, 0.86], [LOJA.neon, 1.75, 0.2], [0, 0, -0.02], 'neon', 0);
  // cozinha
  poe('coz', entre('limpo.cinco', 'limpo.pior'), 'quadro', ['ESTAMOS HÁ', '0 DIAS', 'SEM BARATA'], [0.66, 0.46], [0.98, 1.115, 0.42], [-0.12, -0.22, 0], 'opus', 1);
  const maq = {opus: ['NÃO QUEIMA A MÃO.', 'NÃO MONTA SINDICATO.'], astra: ['MESMA EQUIPE DE SEMPRE*', '*MENOS 360 PESSOAS'], neon: ['MESMO SABOR*', '*FÓRMULA DO FINANCEIRO']};
  for (const q of ['opus', 'astra', 'neon'] as const) foraDaLuz(poe('coz', (_, k) => k === q, 'faixa', maq[q], ...(q === 'opus' ? [[1.75, 0.56], [-2.0, 2.42, -1.5]] : [[1.24, 0.4], [0.2, 1.46, -1.56]]) as [[number, number], Vec], [0, 0, 0.01], q, 0), 0.6);
  // a garagem onde se fecha negócio, e o palco onde se demite
  const vaga = poe('gar', entre('merenda.ini', 'merenda.encheu'), 'acrilico', ['VAGA RESERVADA:', 'ASSUNTO SEM NOTA FISCAL'], [1.7, 0.5], [-1.4, 2.4, -2.2], [0, 0.06, 0], undefined, 0);
  for (const l of [1, -1]) vaga.add(malha(cil(0.006, 0.006, 0.5, 6), mat('#2a2d36', {r: 0.6}), [l * 0.72, 0.48, 0]));
  foraDaLuz(poe('pal', entre('maquina.adota', 'maquina.pensa'), 'faixa', ['NOSSO MAIOR PATRIMÔNIO', 'SÃO AS PESSOAS'], [1.8, 0.56], [1.85, 2.34, -1.13], [0, 0, 0.012], 'astra', 0), 0.6);
  return {/** maquina: de quem é a esteira que está na tela (ou nada) */ aplica: (t: number, maquina?: Marca) => { for (const x of lista) x.o.visible = x.vale(t, maquina); }};
};
