// Mede quanto custa cada parte do quadro (só para o CI): desliga uma coisa por vez e cronometra.
import React, {useEffect, useRef, useState} from 'react';
import {continueRender, delayRender} from 'remotion';
import * as THREE from 'three';
import {Boneco, IDS, POSE0} from './atores';
import {Cenario, LUGARES} from './cenario';
import {LUZ_CASA, Palco} from './palco';

export const Medida: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null); const [h] = useState(() => delayRender('medida', {timeoutInMilliseconds: 230000}));
  useEffect(() => {
    const t0 = performance.now(); const p = new Palco(ref.current!, 960, 540); const at = IDS.map((id) => new Boneco(id)); at.forEach((b, i) => { p.cena.add(b.raiz); b.aplica({...POSE0, x: LUGARES[i].p[0], y: 0.2, z: LUGARES[i].p[2], giro: LUGARES[i].giro}, 0); }); const c = new Cenario(); p.cena.add(c.g); c.aplica(0, {}); p.ilumina(LUZ_CASA, 0);
    const gl = p.r.getContext(); const px = new Uint8Array(4); const cam = {pos: [0, 2.05, 7.4] as [number, number, number], alvo: [0, 1, -0.9] as [number, number, number], fov: 36}; const um = (f: () => void) => { f(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }; const q = () => p.desenha(cam, 0.5);
    const mede = (n: string, f = q) => { um(f); const v: number[] = []; for (let i = 0; i < 2; i++) { const a = performance.now(); um(f); v.push(performance.now() - a); } console.error(`MEDIDA ${n}: ${Math.min(...v).toFixed(0)} ms | chamadas ${p.r.info.render.calls} | tri ${p.r.info.render.triangles}`); };
    const dbg = gl.getExtension('WEBGL_debug_renderer_info'); console.error('MEDIDA gpu ' + (dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?') + ' montagem ' + (performance.now() - t0).toFixed(0));
    mede('tudo'); const R = (p as unknown as {rt: Record<string, THREE.WebGLRenderTarget>}).rt; const so = () => { p.r.setRenderTarget(R.cena); p.r.clear(); p.r.render(p.cena, p.cam); }; mede('so a cena', so);
    p.r.shadowMap.autoUpdate = false; mede('cena com sombra congelada', so); p.chave.castShadow = false; mede('cena sem sombra', so); p.chave.castShadow = true; p.r.shadowMap.autoUpdate = true;
    const env = p.cena.environment; p.cena.environment = null; mede('cena sem ambiente', so); p.cena.environment = env; p.arvore.visible = p.arvore2.visible = p.vela.visible = p.foco.visible = p.lua.visible = p.frente.visible = false; mede('cena so chave+ceu', so); p.arvore.visible = p.arvore2.visible = p.vela.visible = p.foco.visible = p.lua.visible = p.frente.visible = true;
    const orig = new Map<THREE.Mesh, THREE.Material>(); const troca = (f: (m: THREE.MeshPhysicalMaterial) => THREE.Material) => { const cache = new Map<THREE.Material, THREE.Material>(); p.cena.traverse((o) => { const x = o as THREE.Mesh; if (x.isMesh && (x.material as THREE.MeshPhysicalMaterial).isMeshPhysicalMaterial) { const m = x.material as THREE.MeshPhysicalMaterial; orig.set(x, m); if (!cache.has(m)) cache.set(m, f(m)); x.material = cache.get(m)!; } }); }; const volta = () => { orig.forEach((m, x) => (x.material = m)); orig.clear(); };
    troca((m) => new THREE.MeshStandardMaterial({color: m.color, roughness: m.roughness, metalness: m.metalness, map: m.map, bumpMap: m.bumpMap, bumpScale: m.bumpScale, side: m.side})); mede('cena material padrao', so); volta(); troca((m) => new THREE.MeshStandardMaterial({color: m.color, roughness: m.roughness, metalness: m.metalness, map: m.map, side: m.side})); mede('cena padrao sem relevo', so); volta(); troca((m) => new THREE.MeshLambertMaterial({color: m.color, map: m.map, side: m.side})); mede('cena lambert', so); volta();
    const s1 = new THREE.WebGLRenderTarget(960, 540, {type: THREE.HalfFloatType, depthTexture: new THREE.DepthTexture(960, 540)}); mede('cena sem msaa', () => { p.r.setRenderTarget(s1); p.r.clear(); p.r.render(p.cena, p.cam); });
    const passe = (p as unknown as {passe: (n: string, d: string | null, u?: Record<string, unknown>) => void}).passe.bind(p); mede('passe ao', () => passe('ao', 'ao')); mede('passe foco', () => passe('foco', 'foco')); mede('passe final', () => passe('final', null));
    at.forEach((b) => (b.raiz.visible = false)); mede('cena sem atores', so); at.forEach((b) => (b.raiz.visible = true)); c.g.visible = false; mede('cena so atores', so); continueRender(h);
  }, []);
  return <canvas ref={ref} style={{width: 960, height: 540}} />;
};
