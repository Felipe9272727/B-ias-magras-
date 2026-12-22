// Mede quanto custa cada parte do quadro (só para o CI): desliga uma coisa por vez e cronometra.
import React, {useEffect, useRef, useState} from 'react';
import {continueRender, delayRender} from 'remotion';
import {Boneco, IDS, POSE0} from './atores';
import {Cenario, LUGARES} from './cenario';
import {vestir} from './figurino';
import {LUZ_CASA, LUZ_NOITE, Palco} from './palco';

export const Medida: React.FC = () => {
  const ref = useRef<HTMLDivElement>(null); const [h] = useState(() => delayRender('medida', {timeoutInMilliseconds: 230000}));
  useEffect(() => {
    for (const [L, A, am] of [[1280, 720, 0], [1920, 1080, 0]]) {
      const cv = document.createElement('canvas'); cv.style.width = '480px'; ref.current!.appendChild(cv);
      const t0 = performance.now(); const p = new Palco(cv, L, A, 2048, am); const at = IDS.map((id) => vestir(new Boneco(id))); at.forEach((b, i) => { p.cena.add(b.raiz); b.aplica({...POSE0, x: LUGARES[i].p[0], y: 0.2, z: LUGARES[i].p[2], giro: LUGARES[i].giro}, 0); }); const c = new Cenario(); p.cena.add(c.g); c.aplica(0, {}); p.ilumina(LUZ_CASA, 0);
      const gl = p.r.getContext(); const px = new Uint8Array(4); const cam = {pos: [0, 2.05, 7.4] as [number, number, number], alvo: [0, 1, -0.9] as [number, number, number], fov: 36}; const q = () => { p.desenha(cam, 0.5); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); };
      const mede = (n: string) => { q(); const v: number[] = []; for (let i = 0; i < 3; i++) { const a = performance.now(); q(); v.push(performance.now() - a); } console.error(`MEDIDA ${A}p ${n}: ${Math.min(...v).toFixed(0)} ms | chamadas ${p.r.info.render.calls} | tri ${p.r.info.render.triangles}`); };
      const dbg = gl.getExtension('WEBGL_debug_renderer_info'); console.error(`MEDIDA ${A}p gpu ` + (dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?') + ' montagem ' + (performance.now() - t0).toFixed(0));
      mede('tudo'); p.r.shadowMap.autoUpdate = false; mede('sombra congelada'); p.r.shadowMap.autoUpdate = true; at.forEach((b) => (b.raiz.visible = false)); mede('sem atores'); at.forEach((b) => (b.raiz.visible = true)); c.g.visible = false; mede('so atores'); c.g.visible = true; p.ilumina(LUZ_NOITE, 0); mede('noite');
      p.r.dispose(); p.r.forceContextLoss(); cv.remove();
    }
    continueRender(h);
  }, []);
  return <div ref={ref} />;
};
