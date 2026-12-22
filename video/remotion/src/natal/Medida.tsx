// Mede quanto custa cada parte do quadro (só para o CI): desliga uma coisa por vez e cronometra.
import React, {useEffect, useRef, useState} from 'react';
import {continueRender, delayRender} from 'remotion';
import * as THREE from 'three';
import {Boneco, IDS, POSE0} from './atores';
import {Cenario, LUGARES} from './cenario';
import {LUZ_CASA, LUZ_NOITE, Palco} from './palco';

export const Medida: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null); const [h] = useState(() => delayRender('medida', {timeoutInMilliseconds: 230000}));
  useEffect(() => {
    const t0 = performance.now(); const p = new Palco(ref.current!, 960, 540); const at = IDS.map((id) => new Boneco(id)); at.forEach((b, i) => { p.cena.add(b.raiz); b.aplica({...POSE0, x: LUGARES[i].p[0], y: 0.2, z: LUGARES[i].p[2], giro: LUGARES[i].giro}, 0); }); const c = new Cenario(); p.cena.add(c.g); c.aplica(0, {}); p.ilumina(LUZ_CASA, 0);
    const gl = p.r.getContext(); const px = new Uint8Array(4); const cam = {pos: [0, 2.05, 7.4] as [number, number, number], alvo: [0, 1, -0.9] as [number, number, number], fov: 36}; const um = (f: () => void) => { f(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }; const q = () => p.desenha(cam, 0.5);
    const mede = (n: string, f = q) => { um(f); const v: number[] = []; for (let i = 0; i < 2; i++) { const a = performance.now(); um(f); v.push(performance.now() - a); } console.error(`MEDIDA ${n}: ${Math.min(...v).toFixed(0)} ms | chamadas ${p.r.info.render.calls} | tri ${p.r.info.render.triangles}`); };
    const dbg = gl.getExtension('WEBGL_debug_renderer_info'); console.error('MEDIDA gpu ' + (dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?') + ' montagem ' + (performance.now() - t0).toFixed(0));
    mede('tudo'); const R = (p as unknown as {rt: Record<string, THREE.WebGLRenderTarget>}).rt; const passe = (p as unknown as {passe: (n: string, d: string | null, u?: Record<string, unknown>) => void}).passe.bind(p); let alvo = R.cena; const so = () => { p.r.info.reset(); p.r.setRenderTarget(alvo); p.r.clear(); p.r.render(p.cena, p.cam); passe('claro', null, {img: alvo.texture}); };
    mede('so a cena', so); p.r.shadowMap.autoUpdate = false; mede('cena sombra congelada', so); p.r.shadowMap.autoUpdate = true; for (const n of [0, 2]) { const s1 = new THREE.WebGLRenderTarget(960, 540, {type: THREE.HalfFloatType, samples: n, depthTexture: new THREE.DepthTexture(960, 540)}); alvo = s1; mede('cena msaa ' + n, so); } alvo = R.cena;
    mede('passe ao', () => { passe('ao', 'ao'); passe('claro', null, {img: R.ao.texture}); }); mede('passe foco', () => { passe('foco', 'foco'); passe('claro', null, {img: R.foco.texture}); }); mede('passe final', () => passe('final', null));
    at.forEach((b) => (b.raiz.visible = false)); mede('cena sem atores', so); at.forEach((b) => (b.raiz.visible = true)); c.g.visible = false; mede('cena so atores', so); c.g.visible = true; p.ilumina(LUZ_NOITE, 0); mede('noite tudo'); continueRender(h);
  }, []);
  return <canvas ref={ref} style={{width: 960, height: 540}} />;
};
