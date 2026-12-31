// O palco do especial: luz do céu, elenco e o despachante das tomadas.
import * as THREE from 'three';
import {Camera, Clima, Marca, MARCAS, Palco} from './base';
import {montaBolao} from './bolao';
import {Calcada, cedula, folha, maco, Sala} from './cenarios';
import {Cidade} from './cidade';
import {Exec} from './gente';
import {CID} from './palcos';
import {DUR} from './tempo';
export const monta = (p: Palco) => {
  const sala = new Sala(), rua = new Calcada(), cid = new Cidade(), terno = {} as Record<Marca, Exec>, avental = {} as Record<Marca, Exec>, notas = {} as Record<Marca, THREE.Object3D>; p.cena.add(sala.g, rua.g, cid.g);
  const topo = new THREE.DirectionalLight('#7f93ff', 0.9), ceu = new THREE.Group(); topo.position.set(40, 80, 30); ceu.add(topo, new THREE.HemisphereLight('#3b4aa0', '#ff9a4a', 0.5)); p.cena.add(ceu);
  for (const q of MARCAS) { terno[q] = new Exec(q); avental[q] = new Exec(q, true); notas[q] = cedula(); p.cena.add(terno[q].raiz, avental[q].raiz); }
  const parada = (): [Camera, Clima] => [{pos: [0, 2, 5], alvo: [0, 1, 0], fov: 40}, CID], filme = montaBolao({p, sala, rua, cid, ceu, terno, avental, notas, naMao: folha(), monte: maco(), fogoCena: parada, ruaCena: parada, soltas: []});
  // o vidro das cabeças reflete o ambiente com força própria
  p.cena.traverse((o) => { const m = (o as THREE.Mesh).material; if (m instanceof THREE.MeshPhysicalMaterial) { m.envMap = p.cena.environment; m.envMapIntensity = (m.userData.env as number | undefined) ?? 1.3; } });
  return (t0: number) => {
    const t = Math.min(t0, DUR - 0.001); sala.g.visible = rua.g.visible = cid.g.visible = ceu.visible = false;
    for (const q of MARCAS) for (const e of [terno[q], avental[q]]) { e.raiz.visible = false; e.raiz.scale.setScalar(1); }
    filme.esconde(); const r = t0 >= 20000 ? filme.capa(Math.round(t0 - 20000)) : filme.cena(t); p.desenha(r[0], r[1], t);
  };
};
