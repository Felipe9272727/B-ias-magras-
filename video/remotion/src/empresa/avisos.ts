// As placas que contam a piada no fundo: cada uma no seu lugar e só na época dela.
import * as THREE from 'three';
import {cil, malha, Marca, mat, Vec} from './base';
import {Estilo, placa} from './placas';
import {marca} from './tempo';
export type Lugares = Record<'sala' | 'av' | 'coz' | 'gar' | 'pal' | 'rua' | 'ter', THREE.Object3D>;
type Aviso = {o: THREE.Object3D; vale: (t: number, q?: Marca) => boolean; onde: keyof Lugares};
export const montaAvisos = (L: Lugares) => {
  const lista: Aviso[] = [], PI = Math.PI;
  const poe = (onde: keyof Lugares, vale: Aviso['vale'], estilo: Estilo, linhas: string[], [largura, altura]: [number, number], pos: Vec, rot: Vec = [0, 0, 0], q?: Marca, destaque = 0) => { const o = placa(estilo, linhas, {largura, altura, q, destaque}); o.position.set(...pos); o.rotation.set(...rot); L[onde].add(o); lista.push({o, vale, onde}); return o; };
  /** lona que mostra a arte com brilho próprio: perto de um refletor o branco viraria um clarão */
  const foraDaLuz = (o: THREE.Object3D, brilho: number) => { const m = (o.children[0] as THREE.Mesh).material as THREE.MeshStandardMaterial; m.color.setScalar(0.035); m.emissive.set('#ffffff'); m.emissiveMap = m.map; m.emissiveIntensity = brilho; for (const c of o.children.slice(1)) { const k = c as THREE.Mesh; k.material = (k.material as THREE.MeshStandardMaterial).clone(); (k.material as THREE.MeshStandardMaterial).color.multiplyScalar(0.3); } };
  const sempre = () => true, desde = (a: string) => { const x = marca(a); return (t: number) => t >= x; };
  poe('sala', (t) => t < marca('nome.pix'), 'quadro', ['BOLÃO DA VIRADA', 'OPUS: PAGO  ASTRA: PAGO', 'NEON: "MANDO JÁ"'], [1.8, 1.05], [4.19, 2.14, -1.85], [0, -PI / 2, 0], 'neon', 2);
  poe('sala', desde('nome.pix'), 'quadro', ['BOLÃO DA VIRADA', 'OPUS: PAGOU 2', 'NEON: 7 MIN ATRASADA'], [1.8, 1.05], [4.19, 2.14, -1.85], [0, -PI / 2, 0], 'neon', 2);
  poe('gar', desde('bilhete.pode'), 'papelao', ['VAGA 01:', 'DONA DO BILHETE', '(PROVISÓRIO)'], [1.3, 0.8], [-1.4, 2.25, -2.2], [0, 0.06, 0.02], 'astra', 1);
  const vaga = poe('gar', (t) => t < marca('bilhete.pode'), 'acrilico', ['VAGA RESERVADA:', 'CONVERSA PRIVADA'], [1.7, 0.5], [-1.4, 2.4, -2.2], [0, 0.06, 0], undefined, 0);
  for (const l of [1, -1]) vaga.add(malha(cil(0.006, 0.006, 0.5, 6), mat('#2a2d36', {r: 0.6}), [l * 0.72, 0.48, 0]));
  foraDaLuz(poe('pal', (t) => t < marca('vaza.ini'), 'faixa', ['LEILÃO DE HOJE:', '1 ASSINATURA'], [1.8, 0.56], [1.7, 2.02, -1.13], [0, 0, 0.012], 'astra', 0), 0.6);
  foraDaLuz(poe('pal', desde('vaza.ini'), 'faixa', ['LOTE DISPUTADO:', '1 OPUS'], [1.8, 0.56], [1.7, 2.02, -1.13], [0, 0, 0.012], 'opus', 0), 0.6);
  foraDaLuz(poe('ter', sempre, 'faixa', ['FELIZ ANO NOVO', 'PIX ATÉ AS 20h'], [2.3, 0.7], [-2.4, 0.42, -3.05], [0, 0, 0.012], 'opus', 0), 0.5);
  return {/** maquina: de quem é a esteira que está na tela (ou nada) */ aplica: (t: number, maquina?: Marca) => { for (const x of lista) x.o.visible = x.vale(t, maquina); }};
};
