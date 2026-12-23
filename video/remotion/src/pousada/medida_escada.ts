// Conferência da escada em números: perna curta demais, pé escorregando, sola dentro do degrau, tranco do quadril.
import * as THREE from 'three';
import {ELENCO} from './cena';
import {Gente} from './corpo';
import {ANDANCAS} from './escada';
const VE: Record<string, [number, number]> = {desce: [0, 5.5], espreita: [5.5, 9.6], sobe: [9.6, 14], persegue: [9.6, 14], dona: [14, 16], cozinheiro: [16, 18]};
import {alturaEsc, anda, ESC, X1} from './passada';
const mat = new THREE.MeshBasicMaterial(); const F = 60; const quem: Record<string, [string, string]> = {desce: ['fugitivo', 'Sprint_Loop'], espreita: ['vulto', 'Walk_Formal_Loop'], sobe: ['fugitivo', 'Sprint_Loop'], persegue: ['vulto', 'Jog_Fwd_Loop'], dona: ['dona', 'Walk_Loop'], cozinheiro: ['cozinheiro', 'Walk_Loop']};
const S: unknown[] = []; for (const [n, A] of Object.entries(ANDANCAS)) { const G = new Gente(ELENCO[quem[n][0]], mat, 1); let falta = [0, 0], desl = [0, 0], fura = [0, 0], tr = [0, 0]; const ant: Record<string, THREE.Vector3 | null> = {L: null, R: null}; let vq: number[] | null = null, pq: number[] | null = null;
  for (let i = 1; VE[n][0] + i / F < Math.min(VE[n][1], A.fim - 0.03); i++) { const t = VE[n][0] + i / F, f = anda(G, A, t, quem[n][1]); if (f > falta[0]) falta = [f, t]; const q = A.quadril(t); if (pq) { const v = q.map((x, e) => (x - pq![e]) * F); if (vq) { const j = Math.hypot(...v.map((x, e) => x - vq![e])); if (j > tr[0]) tr = [j, t]; } vq = v; } pq = q;
    (['L', 'R'] as const).forEach((l, k) => { const s = A.pe(k as 0 | 1, t), b = G.no(`toe.${l}`); if (s.apoia && Math.abs(s.ang) < 0.01) { const d = ant[l] ? b.distanceTo(ant[l]!) : 0; if (d > desl[0]) desl = [d, t]; ant[l] = b.clone(); } else ant[l] = null;
      if (b.z < ESC.z1 && b.x > ESC.x0 - 0.3 && b.x < X1 + 0.3) for (const r of [-0.1, 0.1, 0.25]) { const x = G.no(`foot.${l}`), g = s.g, c = Math.cos(s.ang), sn = Math.sin(s.ang), k2 = A.alt, px = x.x + Math.sin(g) * (r * c - 0.09 * sn) * k2, py = x.y - (0.09 * c + r * sn) * k2; const b1 = ESC.x0 + (Math.floor((px - ESC.x0) / ESC.piso) + 1) * ESC.piso, e = px > X1 ? 0 : Math.min(alturaEsc(px) - py, b1 - px); if (e > fura[0]) fura = [e, t]; } }); }
  S.push(`${n}: ${A.ini.toFixed(2)}-${A.fim.toFixed(2)}s | falta de perna ${(falta[0] * 100).toFixed(1)}cm em ${falta[1].toFixed(2)} | pe apoiado escorrega ${(desl[0] * 100).toFixed(2)}cm em ${desl[1].toFixed(2)} | sola dentro do degrau ${(fura[0] * 100).toFixed(1)}cm em ${fura[1].toFixed(2)} | tranco ${tr[0].toFixed(2)} em ${tr[1].toFixed(2)}`); }
console.log(S.join('\n')); console.log(JSON.stringify(Object.fromEntries(Object.entries(ANDANCAS).map(([n, A]) => [n, A.P.map((p) => [+p.t.toFixed(3), +p.c[0].toFixed(2), p.tipo])]))));
