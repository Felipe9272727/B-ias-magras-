// A cidade em miniatura: prédios com janelas acesas, ruas, carros e os faróis das três marcas.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {clamp, COR, lerp, malha, Marca, mat, MARCAS, pinta, rnd, suave} from './base';
const PASSO = 15, RUA = 4.4;
const fachada = (s: number, quente: number) => pinta(256, 512, (c) => { c.fillStyle = '#0a0d1c'; c.fillRect(0, 0, 256, 512); for (let y = 0; y < 16; y++) for (let x = 0; x < 8; x++) { const n = s * 999 + y * 37 + x * 7.7, r = rnd(n); if (r < 0.52) { c.fillStyle = `rgba(90,110,170,${0.05 + rnd(n + 1) * 0.08})`; } else { const q = rnd(n + 2) < quente, l = 38 + rnd(n + 3) * 34; c.fillStyle = q ? `hsl(${32 + rnd(n + 4) * 14},85%,${l}%)` : `hsl(${205 + rnd(n + 4) * 25},55%,${l}%)`; } c.fillRect(x * 32 + 7, y * 32 + 8, 18, 17); } }, true);
export class Cidade {
  g = new THREE.Group(); private carros: THREE.InstancedMesh; private farois: Record<Marca, THREE.Group[]> = {opus: [], astra: [], neon: []}; private rotas: {x: number; z: number; dir: 0 | 1; s: number; v: number}[] = [];
  constructor(lado = 15, semente = 3, limpa?: (x: number, z: number) => boolean) {
    const tipos = [0.85, 0.5, 0.15].map((q, i) => { const m = fachada(i + semente, q); return new THREE.MeshStandardMaterial({color: '#3a415e', roughness: 0.55, metalness: 0.2, map: m, emissive: '#ffffff', emissiveMap: m, emissiveIntensity: 0.85}); }), geos: THREE.BufferGeometry[][] = [[], [], []], teto: THREE.BufferGeometry[] = [], luzes: [number, number, number, number][] = [], meio = (lado - 1) / 2;
    for (let i = 0; i < lado; i++) for (let j = 0; j < lado; j++) {
      const cx = (i - meio) * PASSO, cz = (j - meio) * PASSO, q = PASSO - RUA, dist = Math.hypot(cx, cz) / (meio * PASSO), n0 = semente * 1000 + i * 71 + j * 13; if (limpa?.(cx, cz)) continue;
      const cal = new THREE.BoxGeometry(q + 1, 0.16, q + 1); cal.translate(cx, 0.08, cz); teto.push(cal); const div = rnd(n0) < 0.45 ? 1 : 2;
      for (let a = 0; a < div; a++) for (let b = 0; b < div; b++) { const n = n0 + a * 5 + b * 3, l = q / div - 0.7 - rnd(n + 1) * 1.2, p = q / div - 0.7 - rnd(n + 2) * 1.2, h = (4 + rnd(n + 3) ** 2.4 * 34) * lerp(1.15, 0.55, clamp(dist)) * (div === 1 ? 1.15 : 0.85), x = cx + (a - (div - 1) / 2) * (q / div), z = cz + (b - (div - 1) / 2) * (q / div);
        const bg = new THREE.BoxGeometry(l, h, p), uv = bg.attributes.uv, nor = bg.attributes.normal; for (let v = 0; v < uv.count; v++) { const lat = Math.abs(nor.getY(v)) < 0.5, larg = Math.abs(nor.getX(v)) > 0.5 ? p : l; uv.setXY(v, lat ? (uv.getX(v) * Math.max(1, Math.round(larg / 1.05))) / 8 + Math.floor(rnd(n + 8) * 8) / 8 : 0.01, lat ? (uv.getY(v) * Math.max(2, Math.round(h / 1.15))) / 16 + Math.floor(rnd(n + 9) * 16) / 16 : 0.004); } bg.translate(x, h / 2 + 0.16, z); geos[Math.floor(rnd(n + 4) * 3)].push(bg);
        if (rnd(n + 5) < 0.55) { const k = new THREE.BoxGeometry(l * 0.4, 0.9, p * 0.35); k.translate(x + (rnd(n + 6) - 0.5) * l * 0.4, h + 0.6, z); teto.push(k); } if (h > 21) luzes.push([x, h + 1.4, z, 0]); }
      for (const [dx, dz] of [[-1, -1], [1, 1]]) luzes.push([cx + (dx * (q + 1.6)) / 2, 1.5, cz + (dz * (q + 1.6)) / 2, 1]);
    }
    geos.forEach((l, i) => { if (l.length) this.g.add(malha(mergeGeometries(l)!, tipos[i])); }); this.g.add(malha(mergeGeometries(teto)!, mat('#1b1f31', {r: 0.9})));
    const chao = malha(new THREE.PlaneGeometry(lado * PASSO * 2.4, lado * PASSO * 2.4), mat('#0b0d18', {r: 0.5, m: 0.1}), [0, 0, 0], [-Math.PI / 2, 0, 0]); this.g.add(chao);
    const O = new THREE.Object3D(); for (const tipo of [0, 1]) { const L = luzes.filter((l) => l[3] === tipo), m = new THREE.InstancedMesh(new THREE.SphereGeometry(tipo ? 0.17 : 0.2, 8, 6), new THREE.MeshBasicMaterial({color: tipo ? new THREE.Color('#ffb45e').multiplyScalar(2.4) : new THREE.Color('#ff3030').multiplyScalar(2.2)}), L.length); L.forEach((l, i) => { O.position.set(l[0], l[1], l[2]); O.updateMatrix(); m.setMatrixAt(i, O.matrix); }); m.frustumCulled = false; this.g.add(m); }
    const N = lado * 26; for (let i = 0; i < N; i++) this.rotas.push({x: (Math.floor(rnd(i * 3.1) * (lado + 1)) - meio - 0.5) * PASSO, z: rnd(i * 5.7), dir: rnd(i * 7.3) < 0.5 ? 0 : 1, s: rnd(i * 9.1) < 0.5 ? 1 : -1, v: 5 + rnd(i * 2.2) * 5}); this.carros = new THREE.InstancedMesh(new THREE.BoxGeometry(0.5, 0.3, 1.5), new THREE.MeshBasicMaterial({color: '#ffffff'}), N); this.carros.frustumCulled = false; this.g.add(this.carros); this.alcance = lado * PASSO;
    this.rotas.forEach((r, i) => this.carros.setColorAt(i, r.s > 0 ? new THREE.Color('#fff0cf').multiplyScalar(1.5) : new THREE.Color('#ff2a22').multiplyScalar(1.4)));
    for (const q of MARCAS) for (let i = 0; i < 26; i++) { const f = farol(COR[q]); f.visible = false; this.farois[q].push(f); this.g.add(f); }
  }
  private alcance: number;
  /** pontos: quantas lojas de cada marca já apareceram (aceita fração: a última ainda está subindo) */
  aplica(t: number, pontos: Record<Marca, number> = {opus: 0, astra: 0, neon: 0}) {
    const O = new THREE.Object3D(), A = this.alcance; this.rotas.forEach((r, i) => { const u = ((((r.z * A + t * r.v * r.s) % A) + A) % A) - A / 2, f = r.x + r.s * 0.95; O.position.set(r.dir ? u : f, 0.35, r.dir ? f : u); O.rotation.set(0, r.dir ? Math.PI / 2 : 0, 0); O.updateMatrix(); this.carros.setMatrixAt(i, O.matrix); }); this.carros.instanceMatrix.needsUpdate = true;
    MARCAS.forEach((q, k) => this.farois[q].forEach((f, i) => { const e = clamp(pontos[q] - i); f.visible = e > 0.01; if (!f.visible) return; const an = (k / 3) * Math.PI * 2 + 0.5 + (rnd(i * 3 + k) - 0.5) * (0.5 + i * 0.11), d = 9 + i * 3 + rnd(i + k * 7) * 6; f.position.set((Math.round((Math.cos(an) * d) / PASSO - 0.5) + 0.5) * PASSO + (rnd(i * 5 + k) - 0.5) * 2, 0, Math.sin(an) * d); f.scale.set(1, suave(e), 1); }));
  }
}
const farol = (cor: string) => { const g = new THREE.Group(), m = new THREE.MeshBasicMaterial({color: new THREE.Color(cor).multiplyScalar(1.5), transparent: true, opacity: 0.32, blending: THREE.AdditiveBlending, depthWrite: false, fog: false}), b = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.7, 34, 14, 1, true), m); b.position.y = 17; const c = new THREE.Mesh(new THREE.OctahedronGeometry(1.7, 0), new THREE.MeshBasicMaterial({color: new THREE.Color(cor).multiplyScalar(1.7), fog: false})); c.position.y = 35.5; g.add(b, c); return g; };
